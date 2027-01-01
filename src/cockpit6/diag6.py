"""Listen to observed mailbox reads and actual virtual CAN send counts.
The monitor never transmits data, selects a warning, or modifies the ECU.
"""
class Monitor:
    def __init__(self,kind):
        self.kind=kind
        self.read=kind=='6wb'
        self.last={}
        self.states={}
        self.first={}
        self.previous={}
        self.changes=[]
        self._reset_clock()
    def _reset_clock(self):
        self._fr=None
        self._host=None
        self._origin=None
        self._ratio=None
        self._resets=None
        self._mp=None
        self._mporigin=None
        self._mpwall=None
        self._graphics=None
    def _timestamp(self,status,host):
        # A guest bus period is not measured by a Windows rendering timer.
        # Use only an observed, monotonic FR timer. Missing snapshots keep
        # the last sample, and a frozen timer is a separate diagnostic.
        if self.read:
            stats=(status.get('board') or {}).get('stats') or {}
            raw=stats.get('frTick')
            resets=stats.get('restarts')
            if type(raw)==int and raw>=0:
                if (self._fr is None or raw<self._fr or
                    (resets is not None and self._resets is not None and resets!=self._resets)):
                    self.previous.clear();self.first.clear();self.last.clear();self.states.clear()
                    self._reset_clock()
                    self._origin=(host,raw)
                    self._host=host
                    self._ratio=None
                if resets is not None:self._resets=resets
                if self._fr!=raw:
                    self._host=host
                    self._fr=raw
                    h,t=self._origin
                    if host-h>=4.:
                        self._ratio=round((raw-t)/50000000/(host-h),4)
                        self._origin=(host,raw)
            if self._fr is not None:
                mp=stats.get('blocks53')
                # A separate count, never inferred from FR ticks or from FPS.
                if type(mp)==int and mp>=0 and self._mp!=mp:
                    if self._mp is None or mp<self._mp:
                        self._mporigin=(host,mp)
                        self._graphics=None
                    self._mpwall=host
                    self._mp=mp
                    gh,gt=self._mporigin
                    if host-gh>=4.:
                        self._graphics=round((mp-gt)/9600000/(host-gh),4)
                        self._mporigin=(host,mp)
                gpaused=self._mpwall is not None and host-self._mpwall>2.
                stalled=host-self._host>2.
                return self._fr/50000000,dict(timeSource='frTick',clockStalled=stalled,
                    clockAge=round(max(0.,host-self._host),3),
                    graphicsStalled=gpaused,graphicsRatio=None if gpaused else self._graphics,
                    observedRatio=None if stalled else self._ratio)
        return host,dict(timeSource='monotonic',clockStalled=False)
    def update(self,status,cut,now):
        # Only the IF transfer by the instrument firmware proves a read.
        # Older optional processors do not publish that counter.
        src='rx' if self.read or status.get('mailbox') else 'emitted'
        if getattr(self,'source',None)!=src:
            self.source=src
            self.last.clear();self.states.clear();self.first.clear();self.previous.clear()
        counts=status.get(src) or {}
        stop={('%03X'%n if type(n)==int else n) for n in cut}
        if status.get('state')!='on' or self.kind=='i8':
            self.last.clear();self.previous.clear();self.first.clear();self.states.clear()
            self._reset_clock()
            return {}
        now,clock=self._timestamp(status,now)
        changed={}
        accepted=status.get('accepted') or {}
        submitted=status.get('emitted') or {}
        for k in (set(self.previous)|set(counts)|set(accepted)|stop):
            if k not in ('1A1','0F3','3FD','03C','12F','510','349','3A7','3D8','2FC','5C0','2C4','3F9','1F6','21A','224','2A7','36E','293','2C3','1A0','0C1','0D7','30D','31C','33B'):continue
            v=counts.get(k,0)
            self.first.setdefault(k,now)
            last=self.last.get(k)
            if v>0 and v!=self.previous.get(k):
                last=now
                self.last[k]=now
            self.previous[k]=v
            age=now-(last if last is not None else self.first[k])
            # At least three missed opportunities on the two 1 Hz F channels.
            # Keep the existing host-clock guard for older snapshots.
            deadline=3.0 if self.read and k in ('0C1','2C3') and self._fr is not None else 1.6
            state=('waiting' if last is None else 'active')
            if age>deadline and (last is not None or k in stop or accepted.get(k)):state='missing'
            prev=self.states.get(k)
            if prev!=state and (prev=='missing' or state=='missing'):
                changed.setdefault(state,[]).append(k)
            self.states[k]=state
        for state,ls in changed.items():
            self.changes.append((state,sorted(ls)))
        missing=sorted(k for k,v in self.states.items() if v=='missing')
        return dict(source=src,missing=missing,**clock,
                    # These are bus observations, not Check Control / DTC entries.
                    controller='6WB' if self.read else ('C_CAN' if status.get('mailbox') else None),
                    noRead=sorted(i for i in missing if i in accepted and i not in counts),
                    onlySent=sorted(i for i in submitted if i not in accepted and i not in counts) if status.get('mailbox') else [],commanded=sorted(stop.intersection(missing)),
                    unexpected=sorted(set(missing)-stop),stillActive=sorted(stop-set(missing)),
                    tracked=sorted(self.states))
    def drain(self):
        items,self.changes=self.changes,[]
        return items
