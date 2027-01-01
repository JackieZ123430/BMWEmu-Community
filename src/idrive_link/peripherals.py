"""Reuse BMWEmu's simulated tuner, wheel and AV services without touching a PC audio device."""
import time, types, threading, struct
from .profiles import CIC, ID4, ID6

def _fm_snapshot(radio):
    """Copy FM data under the tuner's lock. Never read the bench or its files here."""
    khz=radio.last[1]
    table=radio.stations(1)
    def label(k):
        station=table.get(k)
        return station[0] if station else ''
    def valid(k):
        return type(k) in (int,float) and 87500<=k<=108000 and k%100==0
    stations=tuple((int(k),label(k)) for k in sorted(table)[:32] if valid(k))
    saved=tuple((int(k),label(k)) for b,k in getattr(radio,'presets',())[:32] if b==1 and valid(k))
    selected=table.get(khz) or ()
    rds=getattr(radio,'rds',None)
    stamp=getattr(radio,'stamps',{}).get(1)
    bench=getattr(radio,'bench_khz',{}).get(1)
    local=khz in getattr(radio,'local',{}).get(1,{}) and khz not in getattr(radio,'maps',{}).get(1,{})
    # Metadata is already bounded by Tuner. Its second field can be radio
    # text or a joined artist/title. Never infer a track from the station name.
    return dict(khz=khz,stations=stations,saved=saved,rds=rds,name=label(khz),
                text=selected[1] if rds and len(selected)>1 else '',local=local,
                origin=getattr(radio,'origins',{}).get(1,''),
                asof=stamp if type(stamp)==int and stamp>0 else 0,
                benchKHz=int(bench) if valid(bench) else None)

class Peripheral:
    def __init__(self,rt):
        self.rt=rt
        self.lock=threading.RLock()
        self.props={(21,2,0x512):b'\x00'}
        self.sent=0;self.subscribers=0;self.announced=set()
        self.bridge=None; self.routed=1
        self.radio=None
        self._last_fm=None
        self.source='local'
        self.last_key=''
    def bind(self,bridge):
        self.bridge=bridge
        self._last_fm=None
        av=getattr(self.rt,'audio4',None)
        self.radio=getattr(getattr(av,'suite',None),'tuner',None)
        native=self.radio is not None
        if not native and self.rt.id not in (ID4,ID6):
            from id6_av.radio4 import Tuner
            self.radio=Tuner(types.SimpleNamespace(rt=self.rt,bus=self))
            self.source='MOST'
            self.radio.publish(False)
        elif native:self.source='AV'
        if self.rt.id!=CIC and hasattr(bridge,'CORE_DEVICES'):
            more=((21,2),)+(((64,1),) if self.source=='MOST' else ())
            bridge.CORE_DEVICES=tuple(dict.fromkeys(bridge.CORE_DEVICES+more))
    def emit(self,key,data,force=False):
        fb,i,n=key
        if self.props.get(key)==data and not force:return 0
        self.props[key]=bytes(data)
        if self.bridge is None:return 0
        if self.rt.id==CIC:
            if not force:return 0
            from fseries_cc.pdc_control import cic_packet
            if (fb,i) not in self.announced:
                self.rt.most_send(bytes((0,12,7,1,0,1,0,0,1,2,fb,i)).hex())
                self.announced.add((fb,i))
            self.rt.most_send(cic_packet(fb,i,n,bytes(data)))
            count=0
        else:count=self.bridge.publish(fb,n,bytes(data),i)
        self.sent+=1
        self.subscribers+=count or 0
        return count
    def voice(self):
        self.last_key='ptt'
        try:
            n=self.emit((21,2,0x512),b'\x01',True)
            time.sleep(.105)
        finally:self.emit((21,2,0x512),b'\x00',True)
        return 'PTT' if n else 'PTT · 未订阅'
    def receive(self,fb,i,fn,op,d):
        if (fb,i)==(64,1) and self.source=='MOST' and self.radio:
            with self.lock:
                if fn==1 and self.rt.id==CIC and len(d)>=5:
                    n=int.from_bytes(d[-2:],'big')
                    prop=self.props.get((fb,i,n))
                    if prop:self.emit((fb,i,n),prop,True)
                elif op in (0,2,6) and fn!=1:
                    try:self.radio.handle(fn,op,d)
                    except (IndexError,ValueError,KeyError):pass
    def tune(self,desired):
        radio=self.radio
        if not radio:raise ValueError('FM 尚未连接')
        if type(desired)!=int or not (desired in (-1,1) or (87500<=desired<=108000 and desired%100==0)):
            raise ValueError('FM 调谐范围 87.5 至 108.0 MHz')
        av=getattr(self.rt,'audio4',None)
        with getattr(av,'lock',self.lock):
            if desired in (-1,1):
                if radio.b!=1:radio.tune(1,radio.last[1])
                radio.step(desired,True)
            else:radio.tune(1,desired)
    def status(self):
        out=dict(mode=self.source,sent=self.sent,subscriptions=self.subscribers,ptt=self.last_key)
        radio=self.radio
        if radio:
            av=getattr(self.rt,'audio4',None)
            lock=getattr(av,'lock',self.lock)
            snap=None
            if lock.acquire(False):
                try:
                    snap=_fm_snapshot(radio)
                    out.update(stale=False,active=radio.b==1 and
                               (self.source=='MOST' or getattr(getattr(av,'bus',None),'routed',None)==1))
                    self._last_fm=(radio,snap)
                finally:lock.release()
            else:
                # Keep controls mounted during AV work. Never synthesize an
                # acknowledgement or current routing from the last sample.
                out['stale']=True
                cached=self._last_fm
                if cached is not None and cached[0] is radio:snap=cached[1]
            if snap is not None:
                out.update(snap)
                for field in ('stations','saved'):
                    out[field]=[list(s) for s in snap[field]]
        return out
