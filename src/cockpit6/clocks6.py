"""Clock information for the two processors of the local virtual cluster."""
import struct,time

class Pair:
    def __init__(self,buf):
        self.buf=buf
        self.before=None
        self.seq=0
        self.started=None
        self.rate=None
        self.interval=None
        self.io=None
        self.last_defer=None
        self.fast_samples=0
        # Cycle lengths are in 1/16 ns, not a claim about physical MHz.
        # Let the two firmware images complete their original boot exchange
        # before enabling the calibrated operating point. The last value
        # limits idle advance against the peer, with a bounded catch-up.
        self.target=(186,50,82)
    def configure(self,period):
        if period==self.rate:return
        # The two processors pick up this generation at their next timer.
        self.seq+=2
        m=self.buf
        struct.pack_into('<I',m,64,self.seq-1)
        struct.pack_into('<III',m,68,*period)
        struct.pack_into('<I',m,64,self.seq)
        self.rate=period
        self.before=self.interval=self.io=None
        self.__dict__.pop('last_io6',None)
        self.__dict__.pop('q_detail6',None)
        self.last_defer=None
        self.fast_samples=0
    def sample(self,ready,now=None):
        if now is None:now=time.monotonic()
        m=self.buf
        a,b=struct.unpack_from('<12I',m,128),struct.unpack_from('<12I',m,192)
        stats=struct.unpack_from('<12I',m,256)
        if not a[1] or not b[1]:return {}
        if ready and self.started is None:self.started=now
        if ready and self.started is not None and now-self.started>=8:
            self.configure(self.target)
        settled=a[0]==b[0]==self.seq
        if settled:
            if not self.before:self.before=(now,a,b)
            dt=now-self.before[0]
            if dt>=1.25:
                result={}
                for label,cur,prev in [('kss',a,self.before[1]),('gss',b,self.before[2])]:
                    def delta(i):return (cur[i]-prev[i])&0xffffffff
                    result[label+'Scale']=round(delta(4)/1000/dt,3)
                    result[label+'Mips']=round(delta(9)/1e6/dt,1)
                result['timerIRQ']=round(((a[8]-self.before[1][8])&0xffffffff)/dt,1)
                self.before=(now,a,b)
                if self.io:
                    result['mmio']=[round(((n-o)&0xffffffff)/dt)for n,o in zip(stats,self.io)]
                self.io=stats
                result['idleDefers']=round(((b[11]-(self.last_defer if self.last_defer is not None else b[11]))&0xffffffff)/dt)
                self.last_defer=b[11]
                g=struct.unpack_from('<16I',m,320)
                if hasattr(self,'last_io6'):
                    result['ioRetries']=[round(((g[j]-self.last_io6[j])&0xffffffff)/dt)for j in (0,8)]
                result['ioStats']=[g[:5],g[8:13]]
                self.last_io6=g
                clocks=struct.unpack_from('<12I',m,384)
                if hasattr(self,'q_detail6'):
                    result['renderWork']=[round(((x-y)&0xffffffff)/dt)for x,y in zip(clocks,self.q_detail6)]
                self.q_detail6=clocks
                result['spiCache']=[list(struct.unpack_from('<11I',m,i)) for i in (512,576)]
                self.interval=result
                # Do not let an unusually fast host overrun the timer.
                # Slow hosts stay at the tested rate. No input is retimed.
                self.fast_samples=(self.fast_samples+1 if result['kssScale']>1.035 else 0)
                if self.rate and self.fast_samples>=3:
                    k,g,gap=self.rate
                    self.target=(max(128,round(k/max(1.04,result['kssScale']))),g,gap)
                    self.fast_samples=0
        return dict(kssMs=a[4],gssMs=b[4],kssQ=a[1],gssQ=b[1],
                    phaseMs=b[2]-a[2] if settled and self.seq else None,
                    clockGen=self.seq if settled else -1,**(self.interval or {}))


class MidClock:
    # MID boots Linux on an independent graphics clock. Only regulate the
    # KSS from elapsed guest time. It must complete startup at its default.
    def __init__(self,buf):
        self.buf=buf
        self.before=None
        self.interval={}
        self.started=None
        self.samples=[]
        self.seq=0
        self.target=128
    def adjust_mid(self,q):
        if self.target==q:return
        self.target=q
        self.seq+=2
        # No GSS regulation on this family. The Linux clock remains native.
        struct.pack_into('<I',self.buf,64,self.seq-1)
        struct.pack_into('<III',self.buf,68,q,0,0)
        struct.pack_into('<I',self.buf,64,self.seq)
        self.before=None
        self.samples.clear()
    def sample(self,ready,now=None):
        if now is None:now=time.monotonic()
        cur=struct.unpack_from('<12I',self.buf,128)
        if not cur[1] or not ready:
            self.before=self.started=None
            self.samples.clear()
            self.interval={}
            return {}
        if self.started is None:self.started=now
        if cur[0]!=self.seq or cur[1]!=self.target:return {}
        if self.before is None:self.before=(now,cur)
        dt=now-self.before[0]
        if dt>=1.25:
            def rate(i):return ((cur[i]-self.before[1][i])&0xffffffff)/dt
            scale=rate(4)/1000
            self.interval=dict(kssScale=round(scale,3),kssMips=round(rate(9)/1e6,1),
                               timerIRQ=round(rate(8),1))
            self.before=(now,cur)
            # Trim sustained drift in small steps. Never catch up time
            # lost to a suspension or force new frames into the display.
            if .35<scale<1.75 and dt<3:self.samples.append(scale)
            else:self.samples.clear()
            if len(self.samples)>=4 and now-self.started>=8:
                a=sorted(self.samples[-4:])
                self.samples.clear()
                middle=(a[1]+a[2])*.5
                if not .935<=middle<=1.035:
                    ratio=max(.88,min(1.14,.983/middle))
                    self.adjust_mid(max(128,min(192,round(self.target*ratio))))
        return dict(kssMs=cur[4],kssQ=cur[1],clockGen=cur[0],**self.interval)
