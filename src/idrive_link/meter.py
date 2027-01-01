"""Extend the existing single-cluster owner. Keep its close and revision checks."""
import time, io, collections
from cockpit6 import host6 as host, netg, signals6
from . import controls,profiles,channels
from .session import Session
from .settings import SIZES

class Most(host.HostMost):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.selection={}
        self.send_after=0
        self.sent_settings={}
        self.replies={}
    def tick(self):
        super().tick()
        now=time.monotonic()
        if now<self.send_after or self.closed or not self.peer:return
        self.send_after=now+.075
        obj=self.rt.idrive_settings
        # Keep SET and board STATUS separate. A board rejection must not
        # overwrite the request pending on the simulated head unit.
        with obj.lock:
            current=[(n,obj.raw[n],rev) for n,rev in obj.write.items() if self.selection.get(n)!=rev]
        with self.lock:
            for n,data,rev in current:
                # BO03 supports CKombiSelection, not CKombiSelection2
                # (op=15, 03 00 00). Only send the translated older word.
                if n==0xca7:
                    self.selection[n]=rev
                    continue
                if self._put('selectionToBoard',224,0,n,2,data):
                    self.selection[n]=rev
                    self.sent_settings['%03X'%n]=data.hex()
    def _from_board(self,item):
        dev,fb,inst,fn,op,payload=item
        if (fb,inst)==(224,0) and fn in SIZES:
            self.replies['%03X'%fn]=dict(op=op,data=payload[:32].hex())
            self._note('selectionFromBoard',item)
            return
        super()._from_board(item)

def feedback(kind,status,values):
    """Read only the processor's output, never substitute commands for feedback."""
    result={'speed':None,'rpm':None,'channel':''}
    board=status.get('board',{})
    stats=board.get('stats',{})
    if kind=='6wb':
        pdu=board.get('pdu',{})
        result['channel']='6WB · 13 / 92'
        for field,code,scale in [('speed','13',.1),('rpm','92',10)]:
            try:n=int(pdu[code][:4],16)
            except (KeyError,TypeError,ValueError):continue
            if n<65530:result[field]=round(n*scale,1)
    elif kind=='i8':
        # The graphics link sends ACKs for the drive packets independently
        # of the slower CAN processor. Do not present the target as feedback.
        accepted=(status.get('link') or {}).get('accepted')
        spi=accepted or status.get('spi') or {}
        result.update(speed=spi.get('speed'),rpm=spi.get('rpm'),
                      channel=('I12 · GSS 已接收' if accepted else 'I12 · KSS')+' · 109F / 10C5')
    else:
        result['channel']='G30 · 190B / 190C' if kind=='g30-mid' else 'G 系 · 1690 / 16A0'
        if 'v10'in stats:result['speed']=round(stats['v10']/10,1)
        if 'rpm'in stats:result['rpm']=stats['rpm']
    for name in ('speed','rpm'):
        if name in values.get('loss',()) or result[name] is not None and not (0<=result[name]<=(18000 if name=='rpm' else 450)):
            result[name]=None
    return result

class Meter(host.Meter):
    def __init__(self,rt,kind):
        self.extra_rx={}
        self.issued=collections.Counter()
        self.key_time=0
        self.latest_event=None
        self.previous_frame={}
        self.timings=collections.deque(maxlen=120)
        super().__init__(rt,kind)
    def startup_retry(self):
        old=self.s
        result=super().startup_retry()
        if result and old is not self.s:
            self.last_drive_sample=None
        return result
    def readback(self,status,values,now):
        super().readback(status,values,now)
        d=self.public
        d['can']['disabled']=sorted('%03X'%i for i in channels.paused(self.kind,values,signals6.drop_ids))
        d['head']=values.get('head',{})
        if self.kind=='6wb':
            try:d['head']=netg.head_data(self.rt)
            except (KeyError,AttributeError,ValueError,TypeError,IndexError):pass
            d['most']['settingsTx']=self.f.sent_settings.copy()
            d['most']['settingsRx']=self.f.replies.copy()
            more=status.get('board',{}).get('pdu',{})
            d['board']['pdu'].update({k:b for k,b in more.items() if k in ('F6','4C','50','11','6E','32')})
        if self.kind=='i8':
            d['ethernet']=None
            d['i8']=dict(link=status.get('link',{}),spi=status.get('spi',{}),scene=status.get('actual',{}),
                         accepted=status.get('accepted',{}),overflow=status.get('overflow',0),
                         running=status.get('board',{}).get('running',False))
        d['feedback']=feedback(self.kind,status,values)
        d['aux']=dict(keys=dict(self.issued),latest=self.latest_event,modelPower=values.get('model_percent'),
                      wakeTo=self.car.wake_to if self.car.welcome_at else None,
                      encMs=round(sum(self.timings.copy())/max(1,len(self.timings)),2),
                      media=bool(getattr(self.rt,'audio4',None)))
        d['settings']=self.car.settings.report()
        d['radio']=self.car.settings.peripheral.status()
        d['presentation']=self.car.profile.status()
    def command(self,d):
        if set(d) not in ({'revision','button'},{'revision','tune'}):
            return super().command(d)
        with self.lock:
            if self.closing.is_set() or not host.online(self.rt) or d['revision']!=self.revision:
                raise ValueError('仪表已切换，请重新操作')
            key=d.get('button','tune')
            if type(key)!=str:raise ValueError('按键无效')
            wheel={'up':-1,'down':1,'up2':-2,'down2':2}
            keys={'ok':8,'left':11,'right':12,'phone':6,'source':4,'menu':1,'back':2,'option':3,'nav':7,'map':17 if self.rt.id==profiles.G30 else 5}
            if key=='voice':key=self.car.settings.peripheral.voice()
            elif key=='tune':self.car.settings.peripheral.tune(d.get('tune'))
            elif key in wheel:self.rt.rotor(wheel[key])
            elif key in keys:
                code=keys[key]
                self.rt.key(code,1)
                try:time.sleep(.072)
                finally:self.rt.key(code,0)
            elif key=='bc':
                return super().command({'revision':self.revision,'bc':True})
            elif key in ('volup','voldown','mute'):
                s=self.car.sample()
                self.car.apply({'muted':not s['muted']} if key=='mute' else {'volume':max(0,min(100,s['volume']+(2 if key=='volup' else -2)))})
            elif key in ('next','prev','toggle','play','pause'):
                av=getattr(self.rt,'audio4',None)
                if av and hasattr(av,'command'):av.command(dict(action=key))
                else:raise ValueError('当前音源由原厂媒体菜单控制')
            else:self.car.special(key)
            self.issued[key]+=1
            self.latest_event=key
            values=self.car.snapshot()
            self.s.send(values)
            self.public=dict(self.public,values={k:values[k] for k in self.car.values},
                             aux=dict(self.public.get('aux',{}),latest=key,
                                      wakeTo=self.car.wake_to if self.car.welcome_at else None))
            return self.public
    def release(self):
        try:super().release()
        finally:
            desktop=getattr(self,'desktop',None)
            if desktop:desktop.close()
    def drive_feedback(self,revision,values):
        """Read the latest processor sample without rebuilding diagnostics."""
        if self.revision!=revision or self.closing.is_set():return
        now=time.monotonic()
        sample=getattr(self,'last_drive_sample',None)
        session=self.s
        if self.kind=='6wb':
            # The FR receiver publishes each change on its own seqlock.
            # Use a recent native PDU directly, without waiting for the
            # slower worker diagnostics round trip. Commands never qualify.
            from cockpit6.link6 import BOARD6
            with session.lock:
                if session.closed or self.s is not session:return
                board=session.wire.get(BOARD6)
            if (board and board.get('running') and board.get('pdu') and
                    0<=time.monotonic()-board.get('stamp',0)<=.32 and
                    self.s is session and self.revision==revision and not self.closing.is_set()):
                return feedback(self.kind,{'board':board},values)
        if sample is None or sample[1] is not session or now-sample[0]>.035:
            with session.lock:
                if session.closed:return
                from cockpit6.link6 import STATE
                status=session.wire.get(STATE)
            if not status or status.get('state')!='on':return
            sample=(now,session,status)
            self.last_drive_sample=sample
        return feedback(self.kind,sample[2],values)

    def wait_picture(self,display,since):
        # One outstanding screen request per view. Never hold the
        # command, encoder or shutdown lock while waiting for the board.
        session=self.s
        if not since:return True
        end=time.monotonic()+.225
        while not self.closing.is_set():
            if self.s is not session:return True
            with session.lock:
                if session.closed:return False
                sample=session.wire.info(display)
            if sample['seq'] and sample['seq']!=since:return True
            if time.monotonic()>=end:return False
            # The most recent picture may be static. Back off, while
            # keeping the worst additional input-to-image delay under 10 ms.
            age=sample.get('age') or 0
            time.sleep(.003 if age<.13 else .009)
        return False
    def image(self,display,since,small):
        if self.closing.is_set() or not self.wait_picture(display,since):return (204,b'')
        with self.pixlock:
            if self.closing.is_set():return (204,b'')
            cache=self.previous_frame.get((display,small))
            seq=cache[0] if cache else since
            p=self.s.image(display,seq)
            if p:
                start=time.perf_counter()
                num,im=p
                if small and im.width>1056:
                    from PIL import Image
                    im=im.resize((1056,round(1056*im.height/im.width)),Image.Resampling.BILINEAR)
                out=io.BytesIO()
                im.save(out,format='JPEG',quality=85 if small else 92,subsampling=2 if small else 1,optimize=False)
                cache=self.previous_frame[display,small]=(num,out.getvalue())
                self.timings.append((time.perf_counter()-start)*1000)
            if not cache or cache[0]==since:return (204,b'')
            return 200,cache[1],'image/jpeg',{'X-Meter-Seq':str(cache[0]),'Cache-Control':'no-store'}

def install():
    controls.install()
    host.Session=Session
    host.Meter=Meter
    host.HostMost=Most
    host.Car=controls.Car
    host.MODELS.update({eid:profiles.supported(eid) for eid in profiles.ALL})
    host.models=lambda rt:profiles.choices(rt.id,getattr(rt,'cluster_only',False)) if rt.id in profiles.ALL else []
