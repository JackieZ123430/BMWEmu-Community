"""A firmware-requested reset is distinct from an idle display or slow PC."""
import time
from pathlib import Path

class ResetGuard:
    evidence=(('q_ser0.txt',b'WDGM RequestReset','GSS'),
              ('k_log.txt',b'firmware asks for a reset','KSS'))
    def __init__(self,profile):
        self.folder=Path(profile['runtime'])/profile['family']/'run'
        self.offset={}
        self.live=False
        self.last=None
        self.request=None
        self.next_check=0.
        self.since=0.
        self.last_signal={}
        self.request_at=0.
        self.frozen=False
    def delta(self,baseline):
        found=None
        for name,signature,kind in self.evidence:
            path=self.folder/name
            try:
                st=path.stat()
                ident,n,tail=self.offset.get(name,(st.st_ino,0,b''))
                if st.st_ino!=ident or n>st.st_size:
                    n=0
                    tail=b''
                if baseline:
                    n=st.st_size
                    tail=b''
                if n<st.st_size:
                    with path.open('rb') as src:
                        src.seek(n)
                        data=src.read(65536)
                    n+=len(data)
                    block=tail+data
                    if signature in block:found=kind
                    tail=block[1-len(signature):]
                self.offset[name]=(st.st_ino,n,tail)
            except (FileNotFoundError,PermissionError):
                self.offset.pop(name,None)
            except OSError:pass
        return found
    def poll(self,board,frame,values,now=None):
        now=time.monotonic() if now is None else now
        if now<self.next_check:return None
        self.next_check=now+.52
        stats=board.get('stats') or {}
        if not self.live and not (stats.get('records') and frame):return None
        watching=bool(self.live and values.get('ignition')=='ON' and not values.get('loss'))
        # Establish the offset after this processor pair is up. An old log
        # or a reset during an intentional power cycle is never a request.
        kind=self.delta(not watching)
        self.live=True
        progress=(stats.get('linkFrames'),stats.get('records'),frame)
        if not watching:
            self.request=None
            self.frozen=False
            self.last_signal.clear()
        if progress!=self.last or not watching:
            self.since=now
            self.last=progress
        if kind and not self.request:
            self.request=kind
            self.since=now
            self.request_at=now
        # GPIO, PIA and unrelated frames may keep moving after a reset.
        # Observe the actual motion records as well as total IPC traffic.
        # Never substitute commanded values for data read off the bus.
        reads=board.get('counts',{})
        for name in ('rpm','v10'):
            count=reads.get(name)
            old=self.last_signal.get(name)
            if count is not None and (not old or count!=old[0]):
                self.last_signal[name]=(count,now)
        def stale(name,target,tolerance):
            item=self.last_signal.get(name)
            observed=stats.get(name)
            return (item and now-item[1]>=1.55 and observed is not None and
                    target is not None and abs(target-observed)>tolerance)
        rpm=values.get('rpm') if values.get('engine_running') else None
        kmh=values.get('speed')
        # An indicated speed can legitimately exceed wheel speed slightly.
        self.frozen=bool(watching and self.request and (
            stale('rpm',rpm,75) or stale('v10',None if kmh is None else kmh*10,40)))
        if self.request and now-self.request_at>=3 and all(
                name in self.last_signal and now-self.last_signal[name][1]<1.55
                for name in ('rpm','v10')):
            self.request=None
        if self.request and (now-self.since>=2. or (self.frozen and now-self.request_at>=1.55)):
            return self.request
        return None
