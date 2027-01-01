"""MOST E0 remote properties shared by one guest HMI and the active instrument."""
import collections, threading, time, struct
from .peripherals import Peripheral
from . import selection as sel
from .profiles import CIC, ALL, ID6, IN_USE

# CKombiSelection[0x23006dc] u16. CKombiSelection2[0x230b99c]
# u32,u16,u8<=15,u8<=31,4xu8. Availability[0x230baf8] u32,u16,6xu8.
# The continuation bytes are preserved as sent by HmiMain3D.
SIZES = {0x702:2,0xca7:12,0xca8:12,0x516:1}
WRITABLE = (0x702,0xca7,0x516)
PUBLISH = (0x504,0x509,0x510,0x511,0x512)

class Settings:
    def __init__(self,rt):
        self.rt = rt
        self.peripheral=Peripheral(rt)
        self.lock = threading.RLock()
        self.peer = None
        self.local = {}
        self.raw = {0x702:bytes.fromhex('7ffe'), 0xca7:sel.put(bytes.fromhex('4000000040000000ffffffff'),0xca7,sel.DEFAULTS),
                    0xca8:bytes.fromhex('ffffffffffffffffffffffff'),0x516:b'\0'}
        self.actions = collections.deque(maxlen=25)
        self.traffic = collections.Counter()
        self.seq = self.changed = 0
        self.last = None
        self.display = None
        self.recipient = None
        self.source = 'defaults'
        self.started = time.time()
        self.write = {}
        self.options=sel.DEFAULTS.copy()
        # Only the currently attached display consumes these edits. Keep
        # field names, not a copy of a full HU menu that may already be old.
        self.pending_options=set()
        # ID6 sends a sparse Vehicle.C1E set. Distance and speed are
        # independent and zero means "leave current setting intact".
        self.units=bytes.fromhex('000000000000010001000000')
        self.units_seen=collections.deque(maxlen=12)

    def report(self):
        with self.lock:
            return dict(seq=self.seq, source=self.source, received=self.changed,cicMenu=self.rt.id==CIC,
                values={**{f'{n:03X}':d.hex() for n,d in self.raw.items()},'05.C1E':self.units.hex()},
                traffic=dict(self.traffic), units=list(self.units_seen), recent=list(self.actions)[-7:], last=self.last)

    def record(self,src,func,data,op=0):
        self.seq += 1
        self.source = src
        old = self.raw.get(func,b'')
        normalized=sel.normalize(old,data) if src=='hu' and func==0xca7 else data
        self.raw[func] = normalized
        delta = bytes(a ^ b for a,b in zip(old,data))
        self.last = dict(seq=self.seq, origin=src, fn='%03X'%func, value=data.hex(),
                         diff=delta.hex(), op=op, at=time.strftime('%H:%M:%S'))
        if normalized!=data:self.last['status']=normalized.hex()
        self.actions.append(self.last)
        if src=='hu':
            self.changed += 1
        self.write[func] = self.seq
        if func==0x516 and data[0] in (0,1) and self.units[8]!=data[0]+1:
            self.units=self.units[:8]+bytes([data[0]+1])+self.units[9:]
            self.last['paired']='05.C1F.'+self.units.hex()
            return 0xc1f
        if func not in sel.FIELDS:return None
        changes=sel.get(normalized,func,old,cic=self.rt.id==CIC)
        if 'show_combined' in changes:
            changes['show_avg_speed']=changes['show_average']=changes['show_combined']
        elif 'show_avg_speed' in changes or 'show_average' in changes:
            changes['show_combined']=changes.get('show_avg_speed',self.options['show_avg_speed']) and changes.get('show_average',self.options['show_average'])
        self.options.update(changes)
        if src=='hu':self.pending_options.update(changes)
        other=0x702 if func==0xca7 else 0xca7
        paired=sel.put(self.raw[other],other,changes,cic=self.rt.id==CIC)
        if self.raw[other]!=paired:
            self.raw[other]=paired
            self.write[other]=self.seq
            self.last['paired']=('%03X'%other)+'.'+paired.hex()
            return other
        return None

    def take_options_locked(self):
        # The last committed value wins even when a panel write arrived
        # after an HU write but before the next vehicle sample.
        changes={k:self.options[k] for k in self.pending_options}
        self.pending_options.clear()
        return changes

    def copy_options_locked(self,values):
        values.update(self.options)
        values['distance_unit']='mi' if self.units[6]==2 else 'km'
        values['range_unit']='mi' if self.units[8]==2 else 'km'

    def configure_locked(self,changes):
        # Return deferred notifications. A bridge callback may itself
        # read settings, so do not publish while owning this lock.
        notify=set()
        for func in sel.FIELDS:
            data=sel.put(self.raw[func],func,changes,cic=self.rt.id==CIC)
            if data==self.raw[func]:continue
            other=self.record('panel',func,data)
            notify.add(func)
            if other:notify.add(other)
        return notify

    def configure(self,changes):
        with self.lock:notify=self.configure_locked(changes)
        for func in sorted(notify):self.notify(func)

    @staticmethod
    def valid_write(func,data):
        return (func in WRITABLE and len(data)==SIZES[func] and
                (func!=0x516 or data[0]<=3) and
                (func!=0xca7 or (data[6]<=15 and data[7]<=31)))

    def accept(self, func, data, source='hu', op=0):
        data = bytes(data)
        if not self.valid_write(func,data):return False
        with self.lock:
            other=self.record(source,func,data,op)
        if other:self.notify(other)
        return True

    def set_flag(self, func, offset, mask, value, origin='panel'):
        with self.lock:
            data = bytearray(self.raw[func])
            data[offset] = (data[offset] | mask) if value else (data[offset] & ~mask)
            if data == self.raw[func]:
                return
            if not self.valid_write(func,data):
                raise ValueError('仪表选项无效')
            other=self.record(origin,func,bytes(data))
        if other:self.notify(other)
        self.notify(func)

    def set_units(self,patch,origin='panel',m=None):
        if len(patch)!=12:return
        with self.lock:
            old=self.units
            data=bytes(b if b else a for a,b in zip(old,patch))
            speed_changed=patch[8] in (1,2) and self.raw[0x516][0]!=patch[8]-1
            if origin=='panel' and old==data and not speed_changed:return
            self.seq+=1
            self.source=origin
            if origin=='hu':self.changed+=1
            self.units=data
            self.units_seen.append(bytes(patch).hex())
            self.last=dict(seq=self.seq,origin=origin,fn='05.C1E',value=bytes(patch).hex(),status=data.hex(),
                diff=bytes(a^b for a,b in zip(old,data)).hex(),op=m.op if m else 0,at=time.strftime('%H:%M:%S'))
            self.actions.append(self.last)
            if speed_changed:
                self.raw[0x516]=bytes((data[8]-1,))
                self.write[0x516]=self.seq
        if self.peer and self.rt.id!=CIC:
            self.notify(0xc1f)
            if m and m.op==2:self.peer.send_most(type(m)(m.src,m.dst,5,0,0xc1e,12,data))
        if speed_changed:self.notify(0x516)

    def notify(self,func):
        if self.rt.id==CIC and func==0xca7:return
        with self.lock:
            peer = self.peer
            data = self.units if func==0xc1f else self.raw[func]
        if peer is None:return
        if func==0xc1f:
            if self.rt.id!=CIC:
                count=peer.publish(5,func,data,0)
                with self.lock:self.traffic['statusC1F']+=int(count or 0)
        elif self.rt.id == CIC:
            self.cic_send(func,data)
        else:
            peer.publish(0xe0,func,data,0)

    def cic_send(self,fn,data):
        from fseries_cc.pdc_control import cic_packet
        self.rt.most_send(cic_packet(0xe0,0,fn,bytes(data)))

    def receive(self,fn,op,data,m=None):
        if fn not in SIZES and fn not in (0x505,0x515):
            return
        with self.lock:
            self.traffic['%03X.%d'%(fn,op)] += 1
        if fn==0x505 and op in (0,2,6) and data:
            with self.lock:
                self.actions.append(dict(seq=self.seq,origin='hu',fn='505',op=op,value=data[:32].hex(),at=time.strftime('%H:%M:%S')))
            return
        if fn not in SIZES or op not in (0,1,2):return
        if op in (0,2):
            if not self.accept(fn,data,op=op):
                with self.lock:
                    self.traffic['unsupported']+=1
                    self.actions.append(dict(seq=self.seq,origin='hu-format',fn='%03X'%fn,op=op,value=data[:32].hex(),at=time.strftime('%H:%M:%S')))
                return
        payload = self.raw[fn]
        if m is None:
            self.cic_send(fn,payload)
            return
        if op in (1,2):
            self.peer.send_most(type(m)(m.src,m.dst,0xe0,0,fn,12,payload))
        if op in (0,2):
            recipient = self.peer.subs.get((0xe0,0),{}).get(fn)
            if op==0 or m.src!=recipient:
                self.notify(fn)

    def bind(self):
        if self.rt.id == CIC:
            peer = getattr(self.rt,'zbe',None)
            if peer is None or peer is self.peer:return
            self.peer = peer
            self.peripheral.bind(peer)
            prior = peer._other
            def cic(h):
                r=prior(h)
                if len(h)>=12 and h[6:8]==b'\xe0\0':
                    self.receive(int.from_bytes(h[8:10],'big'),h[10],bytes(h[12:]))
                elif len(h)>=12:
                    self.peripheral.receive(h[6],h[7],int.from_bytes(h[8:10],'big'),h[10],bytes(h[12:]))
                return r
            peer._other = cic
            return
        peer = getattr(getattr(self.rt,'v850',None),'bridge',None)
        if peer is None or peer is self.peer:return
        self.peer = peer
        self.peripheral.bind(peer)
        status = peer.car.status_for
        orig = peer.on_most
        def prop(fb,inst,fn):
            if (fb,inst)==(0xe0,0):
                if fn in self.raw:return self.raw[fn]
                local=self.local.get(fn)
                if local is not None:return local
            if (fb,inst,fn)==(5,0,0xc1f):return self.units
            if (fb,inst,fn)==(5,0,0xc7a) and self.rt.id==ID6:
                cfg = IN_USE.get(self.rt.id,{})
                if cfg.get('custom') and cfg.get('chassis')=='G':
                    return bytes([8,5] if cfg['theme']=='m' else [5,3])+bytes(6)
            value=self.peripheral.props.get((fb,inst,fn))
            if value is not None:return value
            return status(fb,inst,fn)
        def tap(m):
            result=orig(m)
            if (m.fblock,m.inst)==(5,0):
                if m.func==1 and m.op==0 and len(m.data)==5:
                    n=int.from_bytes(m.data[3:5],'big')
                    if n in (0xc1e,0xc1f,0xc12,0x22d):self.traffic['subscribe%03X'%n]+=1
                elif m.func==0xc1f and m.op==1:
                    self.peer.send_most(type(m)(m.src,m.dst,5,0,0xc1f,12,self.units))
                elif m.func in (0xc11,0xc00):
                    self.traffic['prior%03X'%m.func]+=1
            if (m.fblock,m.inst,m.func)==(5,0,0xc1e):
                if m.op in (0,2) and len(m.data)==12:self.set_units(m.data,'hu',m)
                elif m.op==1:self.peer.send_most(type(m)(m.src,m.dst,5,0,0xc1e,12,self.units))
            if (m.fblock,m.inst)==(0xe0,0):
                if m.func==1 and m.op==0 and len(m.data)==5:
                    n = int.from_bytes(m.data[3:5],'big')
                    if n in SIZES:self.traffic['subscribe%03X'%n]+=1
                elif m.func!=1:self.receive(m.func,m.op,bytes(m.data),m)
            elif (m.fblock,m.inst)==(64,1):self.peripheral.receive(64,1,m.func,m.op,bytes(m.data))
            return result
        peer.car.status_for=prop
        peer.on_most=tap

    def register(self,kind):
        self.bind()
        with self.lock:
            self.display=kind
            initial=0x702 not in self.write
            if initial:self.raw[0x702]=sel.put(bytes.fromhex('7ffe'),0x702,self.options,cic=self.rt.id==CIC)
            self.last_trip=None
            self.forwarded={}
        if initial:self.notify(0x702)

    def clear(self):
        with self.lock:
            self.local={}
            self.display=None

    def update(self,v):
        # The CID uses the external display, tank range and travel-data properties
        # independently. Overlay only these values while a cluster is paired.
        if not self.display:return
        trip = max(0, min(65532,int(v['trip_km'])))
        range_km = int(v['range_km'])
        spd = int(round(v['avg_speed']*10))
        avg = int(round(v['average']*10))
        now=time.time()
        start=v.get('trip_started',self.started)
        dt=max(0,round(now-start))
        timekey=(trip,range_km,spd,avg,v['fuel'],int(start),dt//60)
        if timekey!=self.last_trip:
            self.last_trip=timekey
            t=time.localtime(start)
            self.local={
                0x504:struct.pack('>HHHB',0,range_km,0,0),
                0x509:struct.pack('>HHHHHBB',0,spd,spd,avg,avg,1,1),
                0x510:struct.pack('>HHBBBB',0,t.tm_year,t.tm_mday,t.tm_hour,t.tm_min,t.tm_mon),
                0x511:struct.pack('>HHBHh',0,min(2399,dt//3600),dt//60%60,trip,0),
                0x512:struct.pack('>HBBBBBH',0,0,round(v['fuel']*.62),0,0,0,range_km)}
            if self.peer is not None and self.rt.id!=CIC:
                for fn,payload in self.local.items():
                    if self.forwarded.get(fn)!=payload:
                        self.peer.publish(0xe0,fn,payload,0)
                        self.forwarded[fn]=payload
        with self.lock:
            # The HU may write during trip publication. Use one revision
            # for both the human-readable flags and the board words.
            self.copy_options_locked(v)
            v['kombisel']=int.from_bytes(self.raw[0x702],'big')
            v['kombisel2']=self.raw[0xca7].hex()
            v['speed_unit']=self.raw[0x516][0]
            v['selection_revision']=self.seq

def attach(rt):
    if rt.id not in ALL:return
    obj=getattr(rt,'idrive_settings',None)
    if obj is None:obj=rt.idrive_settings=Settings(rt)
    obj.bind()
    return obj
