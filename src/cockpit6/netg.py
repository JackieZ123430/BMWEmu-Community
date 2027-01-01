"""ID6 virtual car <-> HMIEmu G-series SOME/IP gateway, exclusively on loopback.

head_data runs in BMWEmu. The worker owns Ethernet and the HMIEmu imports.
Only packets received from this run can create offers and replies.
"""
import math
import socket
import struct
import time

LOCAL = '127.0.0.1'
RIC, BC, LIST = 0xB006, 0xB00A, 0xB00E
PORT = {RIC: 30502, BC: 30504, LIST: 30502}
GET = {
    (BC, 1): ('scalingDistance', 5), (BC, 2): ('unitDistance', 10),
    (BC, 3): ('counterDistanceCoasting', 15), (BC, 4): ('counterDistanceEDrive', 15),
    (BC, 5): ('counterMSA', 15),
}
HEADER = struct.Struct('>HHIHHBBBB')


def _text(s, n=64):
    return s.split('\0', 1)[0][:n].encode('utf8', 'replace').decode() if isinstance(s, str) else ''


def _navigation(rt):
    # A native guidance feed takes precedence when a runtime implements one.
    eth = getattr(rt, 'eth_kombi', None)
    if isinstance(eth, dict) and eth.get('active') and type(eth.get('direction')) is int:
        unit = {'km': 0, 'mi': 1, 'm': 3, 'yd': 4, 'ft': 5}.get(eth.get('unit'))
        if unit is not None and eth.get('distance') is not None:
            return dict(source='eth_kombi', dir=eth['direction'], unit=unit,
                        dist=_text(str(eth['distance']), 16), road=_text(eth.get('road'), 40))
    gps = getattr(rt, 'gps', None)
    route = getattr(gps, 'route', None)
    if route is None or getattr(gps, 'mode', '') != 'route' or not getattr(gps, 'fix', False):
        return None
    from idemu.cluster import next_turn
    turn = next_turn(route, gps.route_dist)
    if turn:
        # No road name is available from GPX geometry. Do not substitute the file name.
        direction = {'left': 6, 'right': 7, 'uturn': 8 if turn['angle'] < 0 else 9}
        return dict(source='gps', dir=direction[turn['dir']], dist=str(turn['dist_m']),
                    unit=3, road='', angle=turn['angle'])


def head_data(rt):
    """Small, JSON-only snapshot. Never call the AV aggregate or copy HUD bitmaps."""
    out = {}
    nav = _navigation(rt)
    if nav:
        out['nav'] = nav
    bridge = getattr(getattr(rt, 'v850', None), 'bridge', None)
    seen = getattr(bridge, 'seen', {})
    requests = {f'{f:03X}': row['n'] for f in (0x203, 0x204, 0x300, 0x302, 0x509)
                if (row := seen.get((0xE0, 0, f)))}
    if requests:
        out['requests'] = requests
    hud = getattr(bridge, 'hud113', None)
    if hud is not None and hud.lock.acquire(False):
        try:
            out['hud'] = dict(seq=hud.seq, enabled=hud.enabled(), selection=hud.props.get(0xC01, b'')[:8].hex(),
                              text=[_text(node['text'], 40) for node in hud.nodes.values()
                                    if node.get('visible') and node.get('text')][:4])
        finally:
            hud.lock.release()
    av = getattr(rt, 'audio4', None)
    if av is not None and hasattr(av, 'lib') and av.lock.acquire(False):
        try:
            src = av.lib.source.get('front')
            routed = getattr(getattr(av, 'bus', None), 'routed', None)
            tuner = getattr(getattr(av, 'suite', None), 'tuner', None)
            if routed == 1 and tuner:
                band = tuner.b
                freq = tuner.last[band]
                name, info = tuner.stations(band).get(freq, ('', ''))
                src = 'FM' if band == 1 else 'AM'
                row = dict(title=name, artist=info if tuner.rds else '')
            elif src == 'windows':
                row = av.pc.current
            else:
                # Chosen row only. Building a playlist can walk thousands of entries.
                rows = av.lib.rows.get(src, ())
                i = av.lib.chosen.get('front', 0)
                row = rows[i] if 0 <= i < len(rows) else {}
            out['media'] = dict(source=_text(src, 18), state=_text(row.get('state'), 18),
                                title=_text(row.get('title')), artist=_text(row.get('artist')),
                                muted=bool(av.conf.get('mute')), volume=av.conf.get('volume'))
            if routed == 1 and tuner:
                out['media']['khz'] = freq
        finally:
            av.lock.release()
    return out


def _sd_entries(data):
    """Validate both arrays. Resolve option runs by index, including the second run."""
    if len(data) < 12:
        raise ValueError('short SD')
    length = int.from_bytes(data[4:8], 'big')
    p = 8 + length
    if length % 16 or p + 4 > len(data) or int.from_bytes(data[p:p+4], 'big') != len(data) - p - 4:
        raise ValueError('SD array length')
    options = []
    p += 4
    while p < len(data):
        if p + 4 > len(data):
            raise ValueError('short SD option')
        n, kind = struct.unpack_from('>HB', data, p)
        if n < 1 or p + 3 + n > len(data):
            raise ValueError('SD option length')
        option = None
        if kind == 4 and n == 9 and data[p+4:p+8] == b'\x7f\0\0\1':
            option = struct.unpack_from('>BH', data, p+9)
        options.append(option)
        p += 3 + n
    rows = []
    for p in range(8, length+8, 16):
        kind, i, j, count, svc, instance, major = struct.unpack_from('>BBBBHHB', data, p)
        ttl = int.from_bytes(data[p+9:p+12], 'big')
        detail = int.from_bytes(data[p+12:p+16], 'big')
        endpoints = {}
        for start, num in ((i, count >> 4), (j, count & 15)):
            if num and start + num > len(options):
                raise ValueError('SD option index')
            for opt in options[start:start+num]:
                if opt and opt[1]:
                    endpoints[opt[0]] = opt[1]
        rows.append((kind, svc, instance, major, ttl, detail, endpoints))
    return rows


class Ethernet:
    """One local client for a single announced cluster. Call tick from MFive.update."""
    def __init__(self, engine):
        from hmiemu.ports import display_sink, someip_gate, endpoints
        self.sd, self.gate = display_sink, someip_gate
        self.udp_socket = endpoints.udp_socket
        self.engine = engine
        self.key = self.sock = None
        self.closed = False
        self.session = self.sd_session = 0
        self._reset()

    def _reset(self):
        self.offers, self.pending, self.due, self.subs = {}, {}, {}, {}
        self.ric = dict(state='waiting')
        self.result = dict(tx=0, rx=0, sdTx=0, sdRx=0, answers=0, ok=0, errors=0,
                           ignored=0, timeouts=0, bc={}, events={}, last=None)
        self.head, self.last_bc = {}, False
        self.find_at = self.call_at = 0.
        self.last_rx = self.last_answer = None
        self.nav_done = self.nav_pending = None
        self.commit = False
        self.nav_was_active = False

    def _disconnect(self):
        for s in (self.sock,):
            if s:
                s.close()
        self.key = self.sock = None

    def close(self):
        self.closed = True
        if self.sock and self.ric['state'] == 'open' and RIC in self.offers:
            try:
                self._request(RIC, 7, time.monotonic(), struct.pack('>I', self.gate.HANDLE))
            except OSError:
                pass
        self._disconnect()
        self._reset()

    def _bind(self):
        ports = self.engine.ports or {}
        ip = ports.get('someip') or {}
        sd = ip.get('sd_port')
        if not sd or ip.get('address', LOCAL) != LOCAL:
            if self.key:
                self._disconnect()
                self._reset()
            return False
        udp = ip.get('ports', {})
        key = (sd, tuple(udp.get(str(v)) for v in PORT.values()))
        if key != self.key:
            self._disconnect()
            self._reset()
            self.sock = self.udp_socket()
            self.key = key
            self.sd_port, self.udp = sd, dict(zip(PORT, key[1]))
        return True

    def _send_sd(self, msg):
        self.sock.sendto(msg, (LOCAL, self.sd_port))
        self.result['tx'] += 1
        self.result['sdTx'] += 1

    def _sid(self):
        self.sd_session = self.sd_session % 65535 + 1
        return self.sd_session

    def _discover(self, now):
        if now >= self.find_at:
            entries = b''.join(struct.pack('>BBBBHHB', 0, 0, 0, 0, svc, 0xffff, 0xff) + b'\xff'*7
                               for svc in PORT)
            self._send_sd(self.sd.sd_message(entries, session=self._sid()))
            self.find_at = now + (10 if self.offers else 2)
        for svc in (RIC, LIST):
            if svc not in self.offers or now < self.due.get(('sub', svc), 0):
                continue
            if svc == LIST and not self.head.get('media'):
                continue
            ent = struct.pack('>BBBBHHB', 6, 0, 0, 16, svc, 1, 1) + b'\0\0\x1e\0\0\0\1'
            opt = struct.pack('>HBB4sBBH', 9, 4, 0, socket.inet_aton(LOCAL), 0, 17, self.sock.getsockname()[1])
            self._send_sd(self.sd.sd_message(ent, opt, self._sid()))
            self.due['sub', svc] = now + 10

    def _drop_offer(self, svc):
        self.offers.pop(svc, None)
        self.subs.pop(svc, None)
        self.due.pop(('sub', svc), None)
        for sid, (service, *_) in list(self.pending.items()):
            if service == svc:
                del self.pending[sid]
        if svc == RIC:
            self.ric = dict(state='waiting')
            self.nav_done = self.nav_pending = None
            self.nav_was_active = self.commit = False
            self.due.pop('ric', None)
        elif svc == BC:
            self.result['bc'].clear()
            for key in GET:
                if key[0] == svc:
                    self.due.pop(key, None)
        self.result['events'].pop(f'{svc:04X}', None)

    def _service_discovery(self, body, now):
        for kind, svc, inst, major, ttl, detail, eps in _sd_entries(body):
            if kind == 1:
                if not ttl:
                    self._drop_offer(svc)
                    continue
                if svc not in PORT or inst != 1:
                    continue
                # Only ports in the local run announcement are usable. No address from SD is dialled.
                self.offers[svc] = (now + ttl, dict(instance=inst, major=major, minor=detail, ttl=ttl,
                                                    udp=eps.get(17), tcp=eps.get(6)))
            elif (kind == 7 and inst == 1 and detail & 65535 == 1 and svc in self.offers
                  and ('sub', svc) in self.due and major == self.offers[svc][1]['major']):
                if svc in (RIC, LIST):
                    self.subs[svc] = (now + ttl, ttl)
                    self.due['sub', svc] = now + (min(10, ttl * .5) if ttl else 30)

    def _request(self, svc, method, now, payload=b'', tag=None):
        self.session = sid = self.session % 65535 + 1
        major = self.offers[svc][1]['major']
        if svc == RIC and method == 1:
            msg = self.gate.create_request(sid)
        elif svc == RIC and method == 4:
            msg = self.gate.initialize_request(sid)
        else:
            msg = HEADER.pack(svc, method, 8+len(payload), self.gate.CLIENT_ID, sid, 1, major, 0, 0) + payload
        self.sock.sendto(msg, (LOCAL, self.udp[svc]))
        self.pending[sid] = (svc, method, now, tag)
        self.result['tx'] += 1
        self.call_at = now + .04

    def _reply(self, msg, port, now):
        svc, method, size, client, sid, proto, version, typ, code = HEADER.unpack_from(msg)
        if proto != 1 or size < 8 or size+8 != len(msg):
            raise ValueError('invalid SOME/IP length/version')
        body = msg[16:]
        if port == self.sd_port and (svc, method, typ, code) == (0xffff, 0x8100, 2, 0):
            self._service_discovery(body, now)
            self.result['sdRx'] += 1
        elif self.udp.get(svc) == port and svc in self.offers and version == self.offers[svc][1]['major']:
            if typ == 2 and method >= 0x8000:
                self.result['events'][f'{svc:04X}'] = dict(method=f'{method:04X}', raw=body[:64].hex(), size=len(body))
            else:
                req = self.pending.get(sid)
                if typ not in (0x80, 0x81) or client != self.gate.CLIENT_ID or not req or req[:2] != (svc, method):
                    raise ValueError('unmatched response')
                del self.pending[sid]
                success = typ == 0x80 and code == 0
                item = dict(service=f'{svc:04X}', method=f'{method:04X}', session=sid,
                            rc=code, type=typ, size=len(body), raw=body[:96].hex(),
                            truncated=len(body)>96, ms=round((now-req[2])*1000))
                self.last_answer = now
                self.result['last'] = item
                self.result['answers'] += 1
                self.result['ok' if success else 'errors'] += 1
                if not success:
                    self.result['lastError'] = item
                if svc == RIC:
                    self._ric_reply(method, body, success, req[3], code, now)
                elif (svc, method) in GET:
                    if success and svc == BC and len(body) in (1, 2, 4):
                        item['value'] = int.from_bytes(body, 'big')
                    self.result['bc'][GET[svc, method][0]] = item
                    if not success:
                        self.due[svc, method] = now + 60
        else:
            raise ValueError('unannounced endpoint')
        self.result['rx'] += 1
        self.last_rx = now

    def _receive(self, now):
        for _ in range(16):
            try:
                data, (address, port) = self.sock.recvfrom(65536)
            except BlockingIOError:
                break
            try:
                if address != LOCAL or len(data) < 16:
                    raise ValueError('peer')
                self._reply(data, port, now)
            except (ValueError, struct.error):
                self.result['ignored'] += 1
        for svc, (expires, _) in list(self.offers.items()):
            if now >= expires:
                self._drop_offer(svc)
        for sid, (svc, method, sent, tag) in list(self.pending.items()):
            if now-sent >= 3:
                del self.pending[sid]
                self.result['timeouts'] += 1

    def _ric_reply(self, method, body, success, tag, code, now):
        self.ric['rc'] = code
        if not success:
            if code == 0x21:
                self.ric = dict(state='create', rc=code)
                self.nav_done = self.nav_pending = None
                self.commit = False
            elif method == 4 and self.commit:
                self.commit = False
                self.ric['commit'] = 'rejected'
            elif tag and tag[0] == 'text':
                self.ric['text'] = 'rejected'
                self.nav_pending = None
            return
        self.due['ric'] = 0
        if method == 1 and body[:4] == struct.pack('>I', self.gate.HANDLE):
            self.ric.update(state='initialize', handle=self.gate.HANDLE, modelBytes=len(body)-4,
                            modelsRaw=body[4:516].hex())
        elif method == 4:
            self.ric['state'] = 'open'
            if self.commit:
                self.commit = False
                self.ric['commit'] = 'accepted'
        elif tag and tag[0] == 'text':
            if method == 2:
                self.nav_pending = tag[1]
            elif method == 3:
                self.nav_done, self.nav_pending = tag[1], None
                self.commit = True
                self.ric['text'] = 'accepted'
                self.ric['textValue'] = tag[1]

    def _guidance(self, now):
        if RIC not in self.offers or not self.udp[RIC] or self.offers[RIC][1]['major'] != 1:
            return False
        if self.ric['state'] == 'waiting':
            self.ric['state'] = 'create'
        if now < self.due.get('ric', 0) or any(req[0] == RIC for req in self.pending.values()):
            return False
        state = self.ric['state']
        if state in ('create', 'initialize') or self.commit:
            self._request(RIC, 1 if state == 'create' else 4, now)
        else:
            turn = self.head.get('nav')
            if not turn and not self.nav_was_active:
                return False
            if self.ric.get('text') == 'rejected':
                return False
            text = (turn.get('road') or turn.get('dist') or '') if turn else ''
            text = _text(text, 40).encode('utf-16-be')[:80].decode('utf-16-be', 'ignore')
            if self.nav_done == text:
                self.nav_was_active = bool(turn)
                return False
            # Text is a resource, not a claim that the HMI rendered a maneuver.
            self.nav_was_active = True
            self._resource(now, 3, b'\0\0' + self.gate.ric_string(text), self.nav_pending == text, ('text', text))
        self.due['ric'] = now + 3
        return True

    def _resource(self, now, kind, member, checked, tag):
        model = struct.pack('>IB', kind << 24, kind)
        body = struct.pack('>I', self.gate.HANDLE) + model
        if checked:
            body += struct.pack('>II', len(model)+len(member), kind+1) + model + member
        self._request(RIC, 3 if checked else 2, now, body, tag)

    def _poll(self, now):
        if now < self.call_at or self._guidance(now):
            return
        pending = {req[:2] for req in self.pending.values()}
        for key, (_, interval) in GET.items():
            svc, method = key
            if key in getattr(self.engine,'unavailable',()):continue
            if not self.udp[svc] or svc not in self.offers or key in pending or now < self.due.get(key, 0):
                continue
            self._request(svc, method, now)
            self.due[key] = now + interval
            return

    def _inputs(self, values):
        head = values.get('head') or {}
        current, old = head.get('requests', {}), self.head.get('requests', {})
        if current.get('509') != old.get('509'):
            self.due.pop((BC, 1), None)


        if values.get('bc') and not self.last_bc:
            self.due.pop((BC, 1), None)
        self.last_bc = values.get('bc')
        self.head = head

    def tick(self, v):
        if self.closed:
            return
        now = time.monotonic()
        try:
            if not self._bind():
                return
            self._inputs(v)
            self._receive(now)
            self._discover(now)
            self._poll(now)
        except OSError as exc:
            self.result['socketError'] = str(exc)[:100]

    def stats(self):
        now = time.monotonic()
        services = {f'{s:04X}': info for s, (expire, info) in self.offers.items() if expire > now}
        return dict(self.result, bc=dict(self.result['bc']),
                    events=dict(self.result['events']), state='off' if self.closed else 'waiting' if not self.key else
                    'connected' if services and self.last_answer is not None and now-self.last_answer < 10 else
                    'discovered' if services else 'discovering',
                    services=services, ric=dict(self.ric), pending=len(self.pending),
                    subscribed=[f'{s:04X}' for s, (until, ttl) in self.subs.items() if ttl and now < until],
                    lastRxMs=round((now-self.last_rx)*1000) if self.last_rx is not None else None,
                    lastReplyMs=round((now-self.last_answer)*1000) if self.last_answer is not None else None,
                    head=self.head)
