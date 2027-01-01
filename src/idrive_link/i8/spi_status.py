"""Read the local I12 KSS's own SPI messages before the display model.

A received event is neither a proven screen popup nor a complete CC list.
The two event types and their sequence numbers are intentionally separate.
"""
from collections import deque


class Reports:
    sizes = {0x079c:49, 0x079d:85, 0x10af:64}

    def __init__(self):
        self.fragments = {}
        self.recent = deque(maxlen=10)
        self.count = self.rejected = self.bc_presses = 0
        self.bc_down = False
        self.bc_samples = 0
        self.bc_last = None
        self.bc_gap = self.bc_max_gap = 0.
        self.last = {}
        self.last_packet = self.max_pause = self.max_pending = 0
        self.pending = None

    def progress(self, now, advanced, pending):
        # Measured at the worker's poll interval. Count a stall only if
        # GSS is still queuing traffic for the original KSS master.
        self.pending = pending
        self.max_pending = max(self.max_pending, pending or 0)
        if self.last_packet and pending:
            self.max_pause = max(self.max_pause, now - self.last_packet)
        if advanced:
            self.last_packet = now

    def observe(self, key, value, at):
        if key == 0x10de and len(value) == 1:
            if self.bc_last is not None and at > self.bc_last:
                self.bc_gap = at - self.bc_last
                self.bc_max_gap = max(self.bc_max_gap, self.bc_gap)
            self.bc_last = at
            self.bc_samples += 1
            down = bool(value[0] & 0x40)
            if down and not self.bc_down:
                self.bc_presses += 1
            self.bc_down = down
            return
        final = key | 0x80
        if final not in self.sizes:
            return
        size = self.sizes[final]
        message = self.fragments.pop(final, b'') + value
        if key != final:
            if len(message) < size:
                self.fragments[final] = message
            else:
                self.rejected += 1
            return
        if len(message) != size:
            self.rejected += 1
            return
        ident = int.from_bytes(message[:2], 'little')
        # 10AF includes the CC header twice for an active message. Keep
        # the independently observed bytes so the consumer can check them.
        name = '%04X' % final
        self.count += 1
        event = dict(n=self.count, at=round(at, 3), key=name, id=ident,
                     head=message[:10].hex())
        if final == 0x079d:
            # This is the observed list fragment, not an assertion that
            # these are the only active faults or that a popup was drawn.
            values = (int.from_bytes(message[i:i+2], 'little') for i in range(0,84,2))
            event.update(ids=[v for v in values if v not in (0,0xfffe,0xffff)],
                         tail=message[84])
        self.last[name] = event
        self.recent.append(event)

    def status(self, now=None):
        age = now-self.last_packet if now is not None and self.last_packet else None
        return dict(events=self.count, rejected=self.rejected,
                    recent=list(self.recent), last=self.last.copy(),
                    ageMs=round(1000*age) if age is not None else None,
                    peakPending=self.max_pending, maxQueuedPauseMs=round(1000*self.max_pause),
                    bcPresses=self.bc_presses, bcDown=self.bc_down,
                    bcSamples=self.bc_samples, bcSampleGapMs=round(1000*self.bc_gap),
                    bcMaxGapMs=round(1000*self.bc_max_gap))


class BCButton:
    """Time 1EE edges against KSS feedback, never synthesize 10DE.

    The HU pulse lasts 160 ms. The I12 KSS can sample the switch at
    intervals over 300 ms in this virtual board's clock domain. Keep an
    independent release edge between consecutive short requests.
    """
    def __init__(self, slow=5):
        self.requests = deque(maxlen=8)
        self.input = self.down = False
        self.since = -1.
        self.sent = -1.
        self.baseline = self.started = self.expired = 0
        # Never send a long press for a short HU pulse. At the virtual
        # board's default 5x divider, 840 ms is 168 ms of KSS clock.
        self.limit = min(.84, max(.24, .168*slow))
        self.last_hold = None
        self.timeouts = 0

    def update(self, now, pressed, lost, reports):
        if lost:
            self.input = bool(pressed)
            self.requests.clear()
            self.down = False
            self.sent = -1.
            return
        if pressed and not self.input:
            if len(self.requests) < self.requests.maxlen:
                self.requests.append(now)
            else:
                self.expired += 1
        self.input = bool(pressed)
        while self.requests and now-self.requests[0] > 1.5:
            self.requests.popleft()
            self.expired += 1
        edge = False
        if self.down:
            held = now-self.since
            seen = reports.bc_presses > self.baseline
            if (held >= .12 and seen) or held >= self.limit:
                self.last_hold = round(held*1000)
                if not seen:self.timeouts += 1
                self.down = False
                self.since = now
                edge = True
        elif self.requests and now-self.since >= .18:
            # Wait briefly for a backed-up bus, with a bounded expiry.
            if not reports.bc_down and (reports.pending or 0) <= 12:
                self.requests.popleft()
                self.since = now
                self.baseline = reports.bc_presses
                self.started += 1
                self.down = edge = True
        interval = .038 if self.down else .098
        if edge or now-self.sent >= interval:
            self.sent = now
            return bytes((0x40 if self.down else 0,0xfc))

    def status(self):
        return dict(started=self.started, expired=self.expired, timeouts=self.timeouts,
                    lastHoldMs=self.last_hold, limitMs=round(1000*self.limit),
                    pending=len(self.requests), down=self.down)
