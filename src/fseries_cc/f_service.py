"""Parking, reversing camera and parking audio for the local runtime."""
import re,threading,time,traceback
from pathlib import Path
from .mars_browser import BrowserOut
from .pdc_control import Parking,BASE_SEQ,CARS
LOCK=threading.Lock()
# Older runtime dispatchers route parking through these shared resource names.
ROUTES=('run/f-cc','run/f-cc-pcm','input/f-cc')
NAMES={'bmw-cic-high':'cic','nbt-evo-id4-full-lab':'id4','x5-f15-id5':'id5',
       'better-nbt-g30':'id5','better-nbt-g30-second':'id5','better-nbt-f30':'id5'}
def running(rt):
    stop=getattr(rt,'stop_ev',None)
    return getattr(rt,'state','')=='running' and not (stop is not None and stop.is_set())

def available(rt):
    return running(rt)
def controller(rt):
    if getattr(rt,'cluster_only',False):return rt._factory_kombi
    if getattr(rt,'id','') not in NAMES or not running(rt):raise ValueError('请先启动车机')
    with LOCK:
        obj=getattr(rt,'_factory_kombi',None)
        if obj is None or obj.closed:
            obj=Controller(rt)
            rt._factory_kombi=obj
            obj.start()
        return obj

class Controller:

 def __init__(self,rt):
    self.rt=rt
    self.closed=self.error=False
    self.lock=threading.RLock()
    self.web=BrowserOut()
    self.parking=Parking(rt,self.web) if rt.id in CARS else None
    self.peer=None
 def start(self):
    self.task=threading.Thread(target=self.run,name='Kombi-'+self.rt.id,daemon=True)
    self.task.start()

 def attach_camera(self):
    b=getattr(getattr(self.rt,'v850',None),'bridge',None)
    if not self.parking or not self.parking.camera or not b:return
    if self.peer is not b:
        self.detach()
        original=b.on_most
        def receive(m):
            ret=original(m)
            if not self.closed and self.parking and self.parking.camera:
                self.parking.camera.observe(m)
            return ret
        self.peer=b;self.sound_rx=receive;self.original_rx=original
        b.on_most=receive

 def detach(self):
    if self.peer and self.peer.on_most is self.sound_rx:
        self.peer.on_most=self.original_rx
    self.peer=None
 def run(self):
    due=time.monotonic()
    try:
        while running(self.rt) and not self.closed:
            with self.lock:

                self.attach_camera()
                if self.parking:self.parking.tick()
            due+=.05
            delta=due-time.monotonic()
            if delta>0:time.sleep(delta)
            elif delta<-.25:due=time.monotonic()
    except Exception:
        self.error=True
        try:
            with (Path(self.rt.logd)/'factory-kombi.log').open('a',encoding='utf8') as f:traceback.print_exc(file=f)
        except OSError:pass
    finally:
        with self.lock:
            self.closed=True
            self.detach()

            if self.parking:self.parking.close()
 def command(self,d):
    with self.lock:
        self.ensure()
        if set(d)=={'parking'} and self.parking:
            self.parking.command(d['parking'])
            return self.status()

        raise ValueError('只接受泊车控制')
 def ensure(self):
    if self.error:raise ValueError('原厂仪表运行异常')
    if self.closed or not running(self.rt):raise ValueError('车机已停止')
 def manual62(self):
    # Do not export run paths, vehicle data or errors. Only the book actually
    # attached for this running ID5 may be described as available.
    env=getattr(self.rt,'id','')
    if env not in ('x5-f15-id5','better-nbt-g30'):return {}
    meta=getattr(self.rt,'most_high_report',None)
    book=meta.get('manual') if isinstance(meta,dict) else None
    if not isinstance(book,dict):return {'manual':None}
    expected='79279499_f15-f16-f85' if env=='x5-f15-id5' else '79271861_f90-g30-g31'
    if book.get('enabled') is True and book.get('book')==expected and book.get('locale')=='zh-cn':
        return {'manual':dict(enabled=True,book=expected,locale='zh-cn')}
    return {'manual':{'enabled':False}}
 def status(self):
    with self.lock:
        self.ensure()

        return dict(ready=True,parking=self.parking.snapshot() if self.parking else None,
                    **self.manual62(),**self.web.report())
 def audio(self,param):
    with self.lock:
        self.ensure()
        if self.parking and isinstance(param,dict) and type(param.get('seq'))==int and param['seq']>=BASE_SEQ:
            self.parking.ack(param)
            return dict(ok=True)
        if self.parking and isinstance(param,dict) and param.get('op')=='leave' and isinstance(param.get('sid'),str):
            self.parking.acks.pop(param['sid'],None)

        self.web.control(param)
        return self.web.report()
def api(rt,method,path,q,data):
    if q.get('env')!=rt.id or rt.id not in NAMES:raise ValueError('车机型号不匹配')
    if method=='GET' and path=='run/f-cc-pcm':
        if set(q) not in ({'env','seq'},{'env','seq','part'},{'env','seq','prefetch'}) or not re.fullmatch('[1-9][0-9]{0,8}',str(q['seq'])):raise ValueError('无效的声音序号')
        if 'prefetch' in q and q['prefetch']!='1':raise ValueError('无效的预加载选项')
        if 'part' in q and not re.fullmatch('[1-9][0-9]{0,8}',str(q['part'])):raise ValueError('无效的音频缓冲')
        c=getattr(rt,'_factory_kombi',None)
        if not c or c.closed or not running(rt):return (204,b'')
        if int(q['seq'])>=BASE_SEQ:
            if 'part' in q:raise ValueError('雷达声音缓冲无效')
            with c.lock:
                pcm=c.parking.buffer(int(q['seq'])) if c.parking and not c.closed else b''
            return (200,pcm,'audio/x-pcm',{'Cache-Control':'no-store'}) if pcm else (204,b'')

        return (204,b'')
    if set(q)!={'env'}:raise ValueError('无效的车机参数')
    if method=='GET' and path=='run/f-cc':
        if not running(rt):return dict(ready=False,active=None,rows=[])
        return controller(rt).status()
    if method=='POST' and path=='input/f-cc' and isinstance(data,dict):
        if set(data)=={'audio'}:return controller(rt).audio(data['audio'])
        return controller(rt).command(data)

    raise ValueError('无效的泊车请求')
