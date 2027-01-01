"""Private control and packet channel for one pair of 6WB / head unit endpoints."""
import collections
import ctypes
import struct


MASTER = 0x100                         # recipe.MIPS_NET_ON / MhpPeer.me
TERMINAL = (0x82, 0)
TO_BOARD, FROM_BOARD = 10 << 20, 11 << 20
SIZE = (1 << 20) - 64
HEADER = struct.Struct('<HBBHBH')      # peer, FBlock, instance, FktID, op, data size
WORD = struct.Struct('<I')
MAX_PICTURE = 60 * 1024


class Ring:
    """One writer, one reader, each publishes its own aligned offset last.

    The two Win64 processes share ordinary cacheable memory. Publish with a
    single aligned DWORD store (no temporary zero as with pack_into). No live
    ctypes/memoryview exports survive a call, so Wire.close stays possible.
    """
    def __init__(self, wire, base):
        self.mem = wire.mem
        self.base = base
        if base not in (TO_BOARD, FROM_BOARD) or len(self.mem) < base + SIZE + 64:
            raise ValueError('6WB MOST mapping bounds')

    def _get(self, field):
        return WORD.unpack_from(self.mem, self.base + field)[0]

    def _set(self, field, value):
        ctypes.c_uint32.from_buffer(self.mem, self.base + field).value = value

    def bump(self, field):
        self._set(field, self._get(field) + 1)

    def _read(self, start, size):
        i = self.base + 64
        n = min(size, SIZE - start)
        return self.mem[i+start:i+start+n] + self.mem[i:i+size-n]

    def put(self, dev, fb, inst, fn, op, data=b''):
        if not (0 <= dev <= 0xffff and 0 <= fb <= 255 and 0 <= inst <= 255 and
                0 <= fn < 4096 and 0 <= op < 16 and len(data) <= 65535):
            self.bump(12)
            return False
        start, end = self._get(0), self._get(32)
        size = HEADER.size + len(data)
        if max(start, end) >= SIZE or size >= SIZE - ((start - end) % SIZE):
            self.bump(8)                 # drop newest without touching unread data
            return False
        raw = HEADER.pack(dev, fb, inst, fn, op, len(data)) + data
        i, n = self.base + 64, min(size, SIZE - start)
        self.mem[i+start:i+start+n] = raw[:n]
        if n < size:
            self.mem[i:i+size-n] = raw[n:]
        self.bump(4)
        self._set(0, (start + size) % SIZE)
        return True

    def pop(self):
        start, end = self._get(32), self._get(0)
        if start == end:
            return None
        size = (end - start) % SIZE
        if max(start, end) < SIZE and size >= HEADER.size:
            dev, fb, inst, fn, op, n = HEADER.unpack(self._read(start, HEADER.size))
            if HEADER.size + n <= size and fn < 4096 and op < 16:
                data = self._read((start + HEADER.size) % SIZE, n)
                self.bump(36)
                self._set(32, (start + HEADER.size + n) % SIZE)
                return dev, fb, inst, fn, op, data
        self.bump(40)
        if end < SIZE:
            self._set(32, end)
        return None

    def stats(self):
        return dict(sent=self._get(4), taken=self._get(36), full=self._get(8),
                    invalid=self._get(12) + self._get(40),
                    queuedBytes=(self._get(0) - self._get(32)) % SIZE)


def transport(fn, op, size):
    # Calls need the packetizer's back connection. Bitmap calls have a
    # dedicated connection, and are refused inside a packetizer record.
    if op == 6:
        if fn == 0xc05:
            return 'bitmap' if 0 < size <= MAX_PICTURE else None
        return 'batch' if size <= 400 else None
    return 'control' if size <= 258 else None


class InicPort:
    """LiveFile-compatible endpoint. Called only by the board's MediaLB loop."""
    def __init__(self, wire, mhp=None):
        self.inbox, self.outbox = Ring(wire, TO_BOARD), Ring(wire, FROM_BOARD)
        self.mhp = mhp
        self.packets = collections.deque()
        self.packet_bytes = 0
        self.outbox._set(16, 2 if mhp is not None else 1)
        self.taken = 0

    def sent(self, target, fblock, instance, function, operation, payload=''):
        try:
            fields = (target, fblock, instance, function, operation)
            return self.outbox.put(*(int(w, 16) for w in fields), bytes.fromhex(payload))
        except (ValueError, TypeError):
            self.outbox.bump(12)
            return False

    def _drain_packet(self):
        peer = self.mhp
        if not self.packets or any(v['st'] in ('request', 'block') for v in peer.con.values()):
            return
        mode, fn, op, data = self.packets.popleft()
        self.packet_bytes -= len(data)
        if mode == 'batch':
            peer.send_batch(struct.pack('>HH', fn << 4 | op, len(data)) + data)
        else:
            peer.send_message((*TERMINAL, fn, op), data, frame_size=1006, prio=2)

    def next(self):
        peer = self.mhp
        if peer is not None:
            if peer.received:
                for ident, fn, op, data in peer.received:
                    self.outbox.put(peer.me, ident[0], ident[1], fn, op, data)
                    self.outbox.bump(20)
                peer.received.clear()
            if self.packets:
                self._drain_packet()
        item = self.inbox.pop()
        if item is None:
            return None
        dev, fb, inst, fn, op, data = item
        self.taken += 1
        mode = transport(fn, op, len(data)) if (fb, inst) == TERMINAL else 'control'
        if mode == 'control':
            return ['%x' % v for v in item[:5]] + [data.hex()]
        # A held packet transfer must not stall configuration or control.
        if (peer is None or dev != peer.me or mode is None or len(self.packets) >= 256
                or self.packet_bytes + len(data) > SIZE):
            self.outbox.bump(24)
        else:
            self.packets.append((mode, fn, op, data))
            self.packet_bytes += len(data)
            self._drain_packet()
        return None
