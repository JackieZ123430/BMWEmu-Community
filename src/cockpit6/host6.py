"""Local session manager for the instrument belonging to the active head unit."""
import atexit,io,re,threading,time,traceback,collections
from .session6 import Session
from .vehicle6 import Car,MODELS,online
from .netf import HostMost
from .signals6 import drop_ids

_lock=threading.RLock()
_live=None
def models(rt):return list(MODELS.get(rt.id,()))
def stop_for(rt=None):
    global _live
    with _lock:
        if _live and (rt is None or rt is _live.rt):
            current=_live;_live=None
            current.close()
atexit.register(stop_for)

def _public_g(e):
    # Return link state and warnings only. No ports, files, navigation, media
    # contents, addresses, internal handles, or raw screenshots in status.
    out={n:e[n] for n in ('state','tx','rx','ok','errors','timeouts','answers','sdTx','sdRx',
          'subscribed','lastRxMs','lastReplyMs','ignored','pending') if n in e}
    out['services']=sorted(e.get('services',{}))
    if e.get('wire'):out['wire']=e['wire']
    out['guidance']=e.get('ric',{}).get('state','waiting')
    out['requests']=e.get('head',{}).get('requests',{})
    out['bc']={k:r.get('value') for k,r in e.get('bc',{}).items() if 'value' in r}
    return out

def _public_f(m):
    out={k:m[k] for k in ('ready','attached','registered','mhp','mhpRx','mhpDropped','registry','advertised','nav',
        'pending','counts','toBoard','fromBoard') if k in m}
    # Addresses and function/operation only. No content, titles or coordinates.
    out['headers']={k:v.split(' ')[1] for k,v in m.get('last',{}).items() if ' ' in v}
    return out

class Meter:
    def __init__(self,rt,kind):
        from fseries_cc import controller
        self.rt=rt;self.kind=kind;self.revision=str(time.monotonic_ns())
        self.lock=threading.RLock();self.pixlock=threading.Lock()
        self.closing=threading.Event();self.pix={};self.released=False
        self.car=Car(rt,kind,controller(rt))
        value=self.car.snapshot()
        self.s=Session(kind,value)
        self.recoveries=0
        from .diag6 import Monitor
        self.diagnosis=Monitor(kind)
        self.f=None;self.stats={};self.hist=collections.deque(maxlen=20)
        self.reference=None;None;self.drops={};self.rate={};self.fps=0
        self.public=dict(kind=kind,revision=self.revision,state='boot',models=models(rt),values=self.car.sample(),screens={})
        try:
            if kind=='6wb':self.f=HostMost(rt,self.s.wire).start()
            elif kind in ('m5','g30-mid','g30-high'):
                from . import onboard
                onboard.connect(rt,self.s.wire)
            self.t=threading.Thread(target=self.loop,daemon=True,name='BMWEmu.Kombi.'+kind)
            self.t.start()
        except BaseException:
            self.release()
            raise
    def event(self,t,text):
        self.hist.appendleft(dict(time=time.strftime('%H:%M:%S'),text=text))
    def readback(self,status,values,now):
        f=status.get('board',{})
        ether=status.get('ethernet',{})
        if self.kind in ('m5','g30-mid','g30-high'):
            from .lan6 import INFO
            comm=self.s.wire.get(INFO)
            if comm:ether=dict(ether,wire=comm)
        frames=status.get('screens',{})
        cluster212=frames.get('cluster',{})
        seq=cluster212.get('seq',0)
        if 'visible'in cluster212:seq=cluster212['visible']*2
        tx=status.get('tx',{});rx=status.get('rx',{})
        emitted=status.get('emitted',{})
        if self.reference is None:self.reference=(now,seq,rx,tx,emitted)
        elif now-self.reference[0]>=1:
            then,oldseq,oldrx,oldtx,oldem=self.reference
            dt=now-then
            def changes(current,old):return {i:round((n-old.get(i,0))/dt,1) for i,n in current.items() if n!=old.get(i,0)}
            self.rate={'received':changes(rx,oldrx),'transmitted':changes(tx,oldtx),'sent':changes(emitted,oldem)}
            self.fps=round(max(0,seq-oldseq)/2/dt,1)
            self.reference=(now,seq,rx,tx,emitted)
        diagnosis=self.diagnosis.update(status,drop_ids(self.kind,values),now)
        stalled=bool(diagnosis.get('clockStalled'))
        if self.kind=='6wb' and stalled!=getattr(self,'clock_stalled',False):
            self.clock_stalled=stalled
            if status['state']=='on':self.event(now,'仪表时钟暂停' if stalled else '仪表时钟恢复')
        for state,ids in self.diagnosis.drain():
            rx_seen=diagnosis.get('source')=='rx'
            what=('仪表未再读取 ' if rx_seen else '未再发出 ') if state=='missing' else ('仪表恢复读取 ' if rx_seen else '恢复发出 ')
            self.event(now,what+'、'.join(ids))
        self.public=dict(kind=self.kind,revision=self.revision,models=models(self.rt),state=status['state'],
            seconds=status['seconds'],screens=frames,fps=self.fps,recoveries=self.recoveries,
            values={k:values[k] for k in self.car.values},can=dict(rx=rx,tx=tx,emitted=emitted,accepted=status.get('accepted',{}),rate=self.rate,diagnosis=diagnosis,
                    packets=status.get('sent',{}),last=status.get('last_tx',{}),
                    disabled=sorted('%03X'%i for i in drop_ids(self.kind,values))),
            board=dict(
                    age=round(max(0,now-f['stamp']),2) if f.get('stamp') else None,stats=f.get('stats',{}),reports=f.get('reports',0),counts=f.get('counts',{}),
                    pdu={k:v for k,v in f.get('pdu',{}).items() if k in ('13','92','E2','18','12','FC','FE','E4','E5','E6','127','128','129','6A')}),
            most=_public_f(self.f.stats()) if self.f else None,ethernet=_public_g(ether) if not self.f else None,
            events=list(self.hist))
    @staticmethod
    def no_start(status):
        if status.get('state')!='boot' or not status.get('tx'):return False
        b=(status.get('board') or {}).get('stats') or {}
        if not b.get('linkSynced') or b.get('records'):return False
        if status.get('screens',{}).get('cluster',{}).get('seq'):return False
        # A few handshake packets with no decoded record is the early
        # failure. Some versions repeat transport frames indefinitely.
        # Allow longer for the latter, including on heavily loaded hosts.
        age=status.get('seconds',0)
        return age>=(52 if b.get('linkFrames',999)<=6 else 92)
    def startup_retry(self):
        # A lost inter-processor startup exchange leaves a live KSS looping
        # on IPC_COM_READY. Only retry that processor pair, never the HU.
        s=self.stats
        if self.kind not in ('g30-high','m5','g30-mid') or self.f:return False
        reset=s.get('reset') if s.get('state')=='on' else None
        if reset not in ('GSS','KSS'):reset=None
        if not reset and s.get('state')=='on':return False
        r=s.get('reason')or ''
        oom=s.get('state')=='error' and '可用提交内存不足' in r
        busy=s.get('state')=='error' and '仪表运行文件正被占用' in r and self.recoveries==0
        stalled=self.no_start(s)
        if not (stalled or oom or reset or busy) or self.closing.is_set():return False
        v=self.car.snapshot()
        if (reset or stalled) and (v.get('ignition')!='ON' or v.get('loss')):return False
        if self.recoveries>=2:
            if reset or stalled:
                label=reset+' 请求复位后通信中断' if reset else '处理器握手超时'
                s.update(state='error',reason=label+'，已达到仪表重连上限')
            return False
        from .diag6 import Monitor
        from . import onboard
        reason='仪表运行文件正被占用' if busy else reset+' 请求复位，仪表通信已停' if reset else ('处理器握手超时' if stalled else '仪表启动时内存不足')
        self.recoveries+=1
        self.event(time.monotonic(),reason+'，单独重连仪表第 '+str(self.recoveries)+' 次')
        self.reference=None
        self.rate={};self.fps=0;self.stats={}
        self.diagnosis=Monitor(self.kind)
        self.public=dict(kind=self.kind,revision=self.revision,state='boot',models=models(self.rt),
                         values=self.car.sample(),screens={},events=list(self.hist))
        with self.pixlock:
            self.pix.clear()
            for name in ('previous_frame','timings'):
                cache=getattr(self,name,None)
                if cache is not None:cache.clear()
            self.s.close()
        if self.closing.wait(1.9 if oom else .42) or not online(self.rt):return True
        with self.pixlock:
            self.s=Session(self.kind,v)
            onboard.connect(self.rt,self.s.wire)
        self.revision=str(time.monotonic_ns())
        self.public=dict(self.public,revision=self.revision)
        return True
    def loop(self):
        try:
            last=last_send=0
            previous=None
            while not self.closing.is_set() and online(self.rt):
                now=time.monotonic()
                with self.lock:
                    if self.closing.is_set():break
                    if self.f:self.f.tick()
                    if now-last>.22:
                        self.stats=self.s.status()
                        if self.f and self.stats.get('state')=='on' and hasattr(self.f,'time_report'):
                            self.f.time_report(self.stats.get('last_tx',{}).get('2F8'))
                        if self.startup_retry():
                            previous=None
                            last=last_send=0
                            continue
                        if self.stats.get('state')=='error':
                            self.public=dict(self.public,state='error',reason=self.stats.get('reason') or '仪表处理器已退出')
                            break
                    try:v=self.car.snapshot()
                    except ValueError:
                        if not self.car.c.closed:raise
                        continue
                    if previous!=v or now-last_send>=1.2:
                        self.s.send(v);previous=v;last_send=now
                    if now-last>.22:
                        self.readback(self.stats,v,now);last=now
                self.closing.wait(.033)
        except Exception:
            traceback.print_exc()
            self.public=dict(self.public,state='error',reason='仪表通信异常，请重新连接仪表')
        finally:
            self.release()
    def command(self,d):
        with self.lock:
            if self.closing.is_set() or not online(self.rt):raise ValueError('仪表已关闭')
            if d.get('revision')!=self.revision:raise ValueError('当前仪表已切换')
            before=self.car.values.get('loss',[])
            if set(d)=={'values','revision'}:
                s=self.car.apply(d['values'])
                if before!=s['loss']:
                    self.event(time.monotonic(),'停止发送  '+'  '.join('%03X'%n for n in sorted(drop_ids(self.kind,s))) if s['loss'] else '已恢复全部 CAN 发送')
            elif set(d)=={'bc','revision'} and d['bc'] is True:
                self.car.bc=time.monotonic()+.16
            else:raise ValueError('无效的仪表操作')
            v=self.car.snapshot()
            self.s.send(v)
            self.public=dict(self.public,values={k:v[k] for k in self.car.values})
            return self.public
    def image(self,display,since,small):
        if self.closing.is_set():return (204,b'')
        with self.pixlock:
            if self.closing.is_set():return (204,b'')
            old=self.pix.get((display,small))
            answer=self.s.image(display,old[0] if old else since)
            if answer:
                num,im=answer
                if small and im.width>1056:
                    from PIL import Image
                    im=im.resize((1056,round(1056*im.height/im.width)),Image.Resampling.BILINEAR)
                buf=io.BytesIO()
                im.save(buf,format='JPEG',quality=84 if small else 92,subsampling=2 if small else 0)
                old=self.pix[display,small]=(num,buf.getvalue())
            if not old or old[0]==since:return (204,b'')
            return 200,old[1],'image/jpeg',{'X-Meter-Seq':str(old[0]),'Cache-Control':'no-store'}
    def release(self):
        with self.lock:
            if self.released:return
            self.closing.set()
            try:
                if self.f:self.f.close()
            finally:
                try:self.car.detach()
                finally:
                    self.s.close()
                    self.released=True
    def close(self):
        self.closing.set()
        if threading.current_thread() is not self.t:self.t.join(2.5)
        self.release()

def api(rt,method,path,q,data):
    global _live
    if q.get('env')!=rt.id or not models(rt):raise ValueError('车机型号不匹配')
    if method=='GET' and path=='run/f-screen':
        if set(q)!={'env','display','since','small','revision'} or q['display'] not in ('cluster','hud') or q['small'] not in ('0','1') or not re.fullmatch('[0-9]{1,10}',str(q['since'])):
            raise ValueError('画面请求无效')
        with _lock:bound=_live
        if not bound or bound.rt is not rt or bound.revision!=q['revision'] or not online(rt):return 204,b''
        return bound.image(q['display'],int(q['since']),q['small']=='1')
    if set(q)!={'env'}:raise ValueError('车机参数无效')
    with _lock:
        current=_live if _live and _live.rt is rt else None
        off=dict(state='off',kind='',revision='',models=models(rt),screens={})
        if method=='GET' and path=='run/f-meter':return current.public if current and online(rt) else off
        if method!='POST' or path!='input/f-meter' or not isinstance(data,dict):raise ValueError('仪表请求无效')
        if not online(rt):raise ValueError('请先启动车机')
        if set(data)=={'select','revision'}:
            kind=data['select']
            if kind!='' and kind not in models(rt):raise ValueError('当前主机没有该仪表')
            if data['revision']!=(current.revision if current else ''):raise ValueError('当前仪表已切换')
            if current and kind==current.kind and not current.closing.is_set():return current.public
            stop_for()
            if not kind:return off
            _live=Meter(rt,kind)
            return _live.public
        if not current:raise ValueError('请先开启仪表')
        return current.command(data)
