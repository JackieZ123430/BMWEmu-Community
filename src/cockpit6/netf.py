"""In-process MOST router for one local CIC / NBT runtime and one BO03 board."""
import collections
import struct
import sys
import threading
import time

if __package__:
    from .inic6 import MASTER, TERMINAL, TO_BOARD, FROM_BOARD, Ring, transport
else:
    from inic6 import MASTER, TERMINAL, TO_BOARD, FROM_BOARD, Ring, transport


class HostMost:
    """tick runs in the owning session. Guest callbacks never wait for a reply."""
    def __init__(self, rt, wire):
        self.rt = rt
        self.cic = rt.id == 'bmw-cic-high'
        self.tx, self.rx = Ring(wire, TO_BOARD), Ring(wire, FROM_BOARD)
        self.lock = threading.RLock()
        self.closed = False
        self.final = None
        self.peer = self.binding = None
        self.registered = False
        self.asked = set()
        self.advertised = set()
        self.cfg_due = self.query_due = 0
        self.cfg_ticket = self.query_ticket = None
        self.last_registry = {}
        self.nav_request = self.nav_address = self.nav_sent = None
        self.nav_last = 0
        self.fktids = b''
        self.pending = collections.deque()
        self.listeners = {}
        self.listener_requests={}
        self.notice_src=None
        self.counts = collections.Counter(huToBoard=0, boardToHu=0, registryGet=0,
                                          configTx=0, queryTx=0, queryRx=0)
        self.last = {}
        self.ki_requests = {}
        self.clock_at = 0
        self.clock_read = None
        self.clock_check = 0
        self.clock_override = None
        self.clock_skip = 0
        self.clock8 = None

    def start(self):
        self.tick()
        return self

    def _note(self, key, item):
        self.counts[key] += 1
        dev, fb, inst, fn, op, data = item
        self.last[key] = '%04X %02X.%02X.%03X.%X %s' % (
            dev, fb, inst, fn, op, data[:64].hex())

    def _put(self, key, fb, inst, fn, op, data=b''):
        item = (MASTER, fb, inst, fn, op, data)
        if self.tx.put(*item):
            self._note(key, item)
            return True
        self.counts['dropped'] += 1
        return False

    def _unbind(self):
        if self.binding:
            obj, name, previous, wrapper = self.binding
            # Do not unwind a newer AV or parking listener.
            if getattr(obj, name) is wrapper:
                setattr(obj, name, previous)
        self.peer = self.binding = None
        self.registered = False
        self.pending.clear()
        self.ki_requests.clear()
        self.clock_at=self.clock_check=0
        self.listeners.clear()
        self.listener_requests.clear()
        self.notice_src=None
        self.nav_request = self.nav_address = self.nav_sent = None
        self.nav_last = 0

    def _bind(self, peer):
        if peer is self.peer:
            return
        if self.peer is not None:
            self._unbind()
        if peer is None:
            return
        # hud113.attach installs a lambda that resolves term.incoming on every
        # call. Hook there, inside the existing observers, not above f_service.
        term = getattr(peer, 'hud113', None)
        obj = term if term is not None else peer
        name = '_other' if self.cic else 'incoming' if term is not None else 'on_most'
        previous = getattr(obj, name)
        if self.cic:
            def receive(h):
                if len(h)>=12 and h[6:8]==bytes((224,0)) and self._ki(peer,int.from_bytes(h[8:10],'big'),h[10],bytes(h[12:]),None):return
                result = previous(h)             # CIC records and observes, never answers 82
                if len(h) >= 12 and h[6:8] == b'\x82\x00':
                    fn = int.from_bytes(h[8:10], 'big')
                    self._request(peer, fn, h[10], bytes(h[12:]), None)
                elif len(h) >= 12 and h[6:10] == b'\x52\x00\x0c\xff':
                    self._nav_response(peer, h[10], bytes(h[12:]), None)
                return result
        else:
            def receive(m, *args):
                if (m.fblock,m.inst)==(224,0) and self._ki(peer,m.func,m.op,bytes(m.data),m):return
                if (m.fblock, m.inst) == TERMINAL:
                    if self._request(peer, m.func, m.op, bytes(m.data), m):
                        if term is not None:
                            with term.lock:
                                term._record(m)    # retain the native diagnostic tap
                        return
                elif (m.fblock, m.inst) == (0x52, 0):
                    if m.func == 0xcff and m.op in (12, 15):
                        self._nav_response(peer, m.op, bytes(m.data), m)
                    elif m.op in (0, 1, 2):
                        self._learn(peer, m)
                return previous(m, *args)
        self.peer = peer
        self.binding = obj, name, previous, receive
        setattr(obj, name, receive)

    def _learn(self, peer, m):
        with self.lock:
            if (self.peer is peer and m.dst == peer.device_id and m.src != m.dst
                    and 0 < m.src < 0xffff and m.src != 0x2000):
                self.nav_address = (m.src, m.dst, type(m))

    def _nav_destination(self):
        if self.cic:
            return (0, 0x102, None) if self.peer.configured else None
        if self.nav_address:
            return self.nav_address
        # Restored sessions retain the CID's navigation subscriptions. Only a
        # single unambiguous listener is usable. 0x2000 is the NWMS proxy.
        own = self.peer.device_id
        candidates = set(self.peer.subs.get((0x52, 0), {}).copy().values())
        candidates.difference_update((0, 0x2000, own, 0xffff))
        cls = getattr(sys.modules.get(type(self.peer).__module__), 'MostMessage', None)
        if len(candidates) == 1 and cls is not None:
            return candidates.pop(), own, cls

    def _send_nav(self, now):
        if self.nav_request is None or self.peer is None:
            return
        if self.nav_sent is not None:
            if now - self.nav_last > 15:
                self.nav_request = self.nav_sent = None
                self.counts['navExpired'] += 1
            return
        dest = self._nav_destination()
        if dest is None:
            return
        target, source, message = dest
        _, fb, inst, fn, op, data = self.nav_request
        self.nav_last = now
        self.nav_sent = dest
        if self.cic:
            hdr = struct.pack('>HHHBBHBB', len(data)+12, 512, source, fb, inst, fn, op, 1)
            self.rt.most_send((hdr + data).hex())
        else:
            self.peer.send_most(message(target, source, fb, inst, fn, op, data))
        self._note('boardToHu', (target, fb, inst, fn, op, data))
        self.counts['navForwarded'] += 1

    def _nav_response(self, peer, op, data, msg):
        with self.lock:
            if self.peer is not peer or self.nav_sent is None or op not in (12, 15):
                return
            target, source, _ = self.nav_sent
            if msg is not None and (msg.src, msg.dst) != (target, source):
                return
            if not 0 < len(data) <= 258:
                return
            if self._put('huToBoard', 0x52, 0, 0xcff, op, data):
                self.nav_request = self.nav_sent = None
                self.counts['navReturn'] += 1

    # BO03 3e5b / ADConfig_CKombiInterface. Pass the original messages
    # through its own MOST handler and keep the existing HU controller for
    # all properties not supplied by the board. A GET has a single owner.
    def _ki(self,peer,fn,op,data,m):
        if not (fn in (0x504,0x509,0x510,0x511,0x512,0x514,0x515,0x518) and op==1
                or fn in (0x503,0x505,0x508) and op==0):
            return False
        if len(data)>258:return False
        with self.lock:
            if self.closed or self.peer is not peer or not self.fktids:return False
            if fn in self.ki_requests or (fn==0x515 and self.clock_read is not None):return False
            if not self._put('kiRequest',224,0,fn,op,data):return False
            if op==1:
                dst=(0,0x102,None) if m is None else (m.src,m.dst,type(m))
                self.ki_requests[fn]=(time.monotonic()+6,dst)
            elif fn==0x508 and len(data)==10:
                # A manual setting from the driver takes precedence.
                try:
                    h,mi,s,d,mo,y,mode=struct.unpack('>5BHB',data[2:])
                    import datetime
                    stamp=datetime.datetime(y,mo,d,h,mi,s)
                    self.clock_override=stamp.timestamp()-time.time()
                    self.clock_skip=time.monotonic()+8
                except (ValueError,OverflowError,OSError):pass
            return True
    def _ki_return(self,item):
        dev,fb,inst,fn,op,data=item
        if dev!=MASTER or op not in (12,15):return False
        call=self.ki_requests.pop(fn,None)
        if call:
            _,(target,source,typ)=call
            if self.cic:
                hdr=struct.pack('>HHHBBHBB',12+len(data),512,source,fb,inst,fn,op,1)
                self.rt.most_send((hdr+data).hex())
            else:self.peer.send_most(typ(target,source,fb,inst,fn,op,data))
            self._note('kiReply' if op==12 else 'kiRefused',item)
            return True
        if fn==0x515 and self.clock_read is not None:
            self._note('clockStatus' if op==12 and len(data)>=10 else 'clockError',item)
            self.clock_read=None
            return True
        if fn==0x508 and op==15:
            self._note('clockError',item)
            return True
        return False
    def time_report(self,packet):
        if not packet or len(packet)!=16:return
        try:self.clock8=bytes.fromhex(packet)
        except ValueError:pass
    def _clock(self,now):
        if not self.clock8:return
        if not self.fktids or not self.peer or now<self.clock_skip:return
        if self.clock_read is not None and now-self.clock_read>6:
            self.clock_read=None;self.counts['clockTimeout']+=1
        if self.clock_check and now>=self.clock_check and 0x515 not in self.ki_requests:
            if self._put('clockRead',224,0,0x515,1):
                self.clock_read=now;self.clock_check=0
        if now<self.clock_at:return
        # _TimeDate_Set has a two-byte handle before hh mm ss dd mm yyyy mode.
        # Synchronize the virtual RTC once at link up and at minute changes.
        # Readback is tracked independently of the GET and the 2F8 CAN data.
        t=time.localtime(time.time()+(self.clock_override or 0))
        # An instrument with a functioning RTC is left alone.
        q=self.clock8
        if (q[0]==t.tm_hour and q[1]==t.tm_min and q[2]<60 and q[3]==t.tm_mday
                and q[4]>>4==t.tm_mon and int.from_bytes(q[5:7],'little')==t.tm_year):
            self.clock_at=now+max(2,60-t.tm_sec)
            return
        d=struct.pack('>H5BHB',0,t.tm_hour,t.tm_min,t.tm_sec,t.tm_mday,t.tm_mon,t.tm_year,0)
        if self._put('clockSync',224,0,0x508,0,d):
            self.clock_at=now+max(3,60-t.tm_sec)
            self.clock_check=now+1.5
    def _request(self, peer, fn, op, data, message):
        with self.lock:
            # HUD Notification.Set carries a listener, not a navigation provider.
            # This includes registrations reconstructed from a saved session.
            if (message is not None and op in (0, 1, 2, 6)
                    and (fn, op) != (1, 0) and self.nav_address is None):
                self._learn(peer, message)
            if self.closed or peer is not self.peer or not self.fktids or op not in (0, 1, 2, 6):
                return False
            # Once owned, never route the same request to the fallback HUD.
            mode = transport(fn, op, len(data))
            if mode is None or (mode != 'control' and self.rx._get(16) != 2):
                self.counts['unsupported'] += 1
                return True
            if len(self.pending) >= 256:
                self.counts['overload'] += 1
                return True
            notice=fn==1 and op==0 and len(data)>=5 and len(data)%2==1
            # Listener addresses belong to two separate, local MOST rings.
            # The INIC of the virtual car is the master on the instrument side.
            rewrite=(data[:1]+struct.pack('>H',MASTER)+data[3:]) if notice else data
            if not self._put('huToBoard', *TERMINAL, fn, op, rewrite):
                return True
            now = time.monotonic()
            if message is None:
                address = (0, 0x102, None)
            else:
                address = (message.src, message.dst, type(message))
            if notice:
                self.notice_src=address
                self.counts['subscription']+=1
                for i in range(3, len(data), 2):
                    prop = int.from_bytes(data[i:i+2], 'big')
                    if data[0] == 1:
                        self.listeners[prop] = (int.from_bytes(data[1:3], 'big'), *address[1:])
                        self.listener_requests[prop]=now
                        if prop == 0xc02:
                            self.counts['adjustSubscribe'] += 1
                    else:
                        self.listeners.pop(prop, None)
                        self.listener_requests.pop(prop,None)
            elif op in (1,2,6):
                self.pending.append((now + 15, fn, op, address))
                if fn == 0xc02 and op == 1:
                    self.counts['adjustGet'] += 1
            else:
                self.counts['write']+=1
            return True

    def _resubscribe(self,peer):
        # The HU can finish its subscription before a dashboard is attached.
        # Restore only the requested properties that are still present.
        subs=peer.subs.get(TERMINAL,{})
        if not isinstance(subs, dict):return
        active=list(subs.copy().items())[:128]
        if not self.cic:
            cls = getattr(sys.modules.get(type(peer).__module__), 'MostMessage', None)
            if not cls:return
        for fn,dev in active:
            if not isinstance(fn,int) or not isinstance(dev,int) or fn in self.listeners or not (0<fn<4096 and 0<=dev<=65535):continue
            data=struct.pack('>BHH',1,dev,fn)
            msg=None if self.cic else cls(peer.device_id,dev,*TERMINAL,1,0,data)
            if self._request(peer,1,0,data,msg):
                self.counts['restored']+=1

    def _reply(self, item):
        dev, fb, inst, fn, op, data = item
        if not self.fktids and dev == MASTER and fn == 0 and op == 12 and data and self.counts['queryTx']:
            self.fktids = data
            self._note('queryRx', item)
            return
        if self.peer is None or op not in (9, 11, 12, 13, 14, 15):
            self._note('unmatched', item)
            return
        dest = None
        for entry in self.pending:
            _, requested, request_op, address = entry
            if requested != fn or dev not in (MASTER, address[0]):
                continue
            if (op in (9, 11, 13, 14) and request_op != 6) or (op == 12 and request_op == 6):
                continue
            self.pending.remove(entry)
            dest = address
            break
        if dest is None and fn==1 and self.notice_src and dev==MASTER and op in (12,15):
            dest=self.notice_src
            if len(data)>=3 and data[1:3]==struct.pack('>H',MASTER):
                data=data[:1]+struct.pack('>H',dest[0])+data[3:]
        if dest is None and op in (12,15):
            listener = self.listeners.get(fn)
            if listener and dev in (MASTER, listener[0]):
                dest = listener
                self.listener_requests.pop(fn,None)
                self._note('property' if op==12 else 'propertyError',item)
        if dest is None:
            self._note('unmatched', item)
            return
        # Keep the normal delivery path and counters for every reply.
        # ID6 CPxyHUD_Terminal::CAdjustHUD reads three bytes in a Status.
        if fn == 0xc02 and op in (12, 15):
            if op == 12:
                key = 'adjustStatus3' if len(data) == 3 else 'adjustOtherLength'
            else:
                key = 'adjustError41' if data == b'\x41' else 'adjustOtherError'
            self.counts[key] += 1
        target, source, message = dest
        if self.cic:
            if len(data) > 500:
                self._note('cicOversize', item)
                return
            hdr = struct.pack('>HHHBBHBB', 12 + len(data), 512, source, fb, inst, fn, op, 1)
            self.rt.most_send((hdr + data).hex())
        else:
            self.peer.send_most(message(target, source, fb, inst, fn, op, data))
        self._note('boardToHu', item)

    def _provider(self, key):
        if self.cic or self.peer is None:
            return None
        term = getattr(self.peer, 'hud113', None)
        if key not in getattr(term, 'registered', ()) and key not in self.peer.subs:
            return None
        if key not in ((0x05, 0), (0x52, 0), (0xcd, 1), (0xcd, 3), (0xd1, 2), (0xe1, 0)):
            return None
        return getattr(getattr(self.peer, 'car', None), 'status_for', None)

    def _from_board(self, item):
        dev, fb, inst, fn, op, data = item
        if (fb, inst) == TERMINAL:
            self._reply(item)
            return
        if fb == 224:
            if inst==0 and self._ki_return(item):return
            return
        if dev != MASTER:
            self._note('otherTarget', item)
            return
        if fb == 2 and fn == 0xa01 and op == 1 and len(data) >= 2:
            key = tuple(data[:2])
            self.asked.add(key)
            self._note('registryGet', item)
            # Announce only registered local providers. No 52.CFF success,
            # HUD command, audio or PDC response is invented here.
            now = time.monotonic()
            if self._provider(key) and now - self.last_registry.get(key, -100) > 1:
                if self._put('registryStatus', 2, 0, fn, 12, MASTER.to_bytes(2, 'big') + data[:2]):
                    self.advertised.add(key)
                    self.last_registry[key] = now
            return
        self._note('boardRequest', item)
        if (fb, inst, fn, op, len(data)) == (0x52, 0, 0xcff, 2, 6):
            # The board proposes the size. Only its actual head unit may
            # accept or reject it; never convert a SetGet into an empty OK.
            if self.nav_sent is None:
                if self.nav_request is None:
                    self.counts['navAsked'] += 1
                self.nav_request = item
            return
        provider = self._provider((fb, inst))
        if provider is None:
            return
        if op in (1, 2):
            functions = [fn]
        elif fn == 1 and op == 0 and len(data) >= 5 and data[0] == 1:
            functions = [int.from_bytes(data[i:i+2], 'big') for i in range(3, len(data)-1, 2)]
        else:
            return
        for f in functions:
            value = provider(fb, inst, f)
            if value is not None:
                self._put('providerStatus', fb, inst, f, 12, bytes(value))

    def _register(self):
        peer = self.peer
        if not self.fktids or self.registered or peer is None:
            return
        if self.cic:
            if not peer.configured:
                return
            present = TERMINAL in peer.subs or any(k[:2] == TERMINAL for k in peer.seen.copy())
            if not present:
                self.rt.most_send('000c07010001000001028200')
        else:
            devices = getattr(getattr(peer, 'hud113', None), 'registered', ())
            if not (devices or peer.subs or getattr(peer, 'hello', None) is not None):
                return
            present = TERMINAL in devices or TERMINAL in peer.subs
            if not present:
                peer.register_devices([TERMINAL])
        self.registered = True
        if present:self._resubscribe(peer)
        self.counts['registrationFound' if present else 'registrationSent'] += 1

    def _discovery(self, now):
        if self.fktids:
            return
        # Boot can take ten seconds or more. Start the retry clock only when
        # the INIC took the previous message, never queue duplicates at boot.
        taken = self.tx._get(36)
        if self.cfg_ticket is not None and taken >= self.cfg_ticket:
            self.cfg_ticket = None
            self.cfg_due = now + min(30, 2 ** min(5, self.counts['configTx']))
        if self.query_ticket is not None and taken >= self.query_ticket:
            self.query_ticket = None
            self.query_due = now + min(30, 3 * 2 ** min(4, self.counts['queryTx'] - 1))
        if not self.asked and self.cfg_ticket is None and now >= self.cfg_due:
            if self._put('configTx', 2, 0, 0xa00, 12, b'\x01'):
                self.cfg_ticket = self.tx._get(4)
        if (self.asked or self.counts['configTx'] >= 2) and self.query_ticket is None and now >= self.query_due:
            if self._put('queryTx', *TERMINAL, 0, 1):
                self.query_ticket = self.tx._get(4)

    def tick(self):
        with self.lock:
            if self.closed:
                return
            peer = (getattr(self.rt, 'zbe', None) if self.cic else
                    getattr(getattr(self.rt, 'v850', None), 'bridge', None))
            self._bind(peer)
            now = time.monotonic()
            while self.pending and self.pending[0][0] <= now:
                self.pending.popleft()
                self.counts['expired'] += 1
            for fn,when in list(self.listener_requests.items()):
                if now-when>=15:
                    del self.listener_requests[fn]
                    self.counts['subscriptionTimeout']+=1
            for _ in range(128):
                item = self.rx.pop()
                if item is None:
                    break
                self._from_board(item)
            self._discovery(now)
            self._register()
            for fn,(deadline,_) in list(self.ki_requests.items()):
                if now>deadline:
                    self.ki_requests.pop(fn,None);self.counts['kiExpired']+=1
            self._clock(now)
            self._send_nav(now)

    def stats(self):
        with self.lock:
            if self.final is not None:
                return self.final
            def keys(pairs):
                return ['%02X/%02X' % p for p in sorted(pairs)]
            return dict(ready=bool(self.fktids) and not self.closed,
                        attached=self.peer is not None, registered=self.registered,
                        mhp=self.rx._get(16) == 2, mhpRx=self.rx._get(20),
                        mhpDropped=self.rx._get(24), fktids=self.fktids.hex(),
                        registry=keys(self.asked), advertised=keys(self.advertised),
                        nav='sent' if self.nav_sent else 'noAddress' if self.nav_request else 'idle',
                        pending=len(self.pending)+len(self.listener_requests), counts=dict(self.counts), last=self.last.copy(),
                        toBoard=self.tx.stats(), fromBoard=self.rx.stats())

    def close(self):
        with self.lock:
            self.closed = True
            self._unbind()
            self.final = self.stats()
