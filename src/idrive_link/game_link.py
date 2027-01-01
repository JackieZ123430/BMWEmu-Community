"""BeamNG Better CAN -> virtual BMW signals, scoped to one VM and one instrument instance."""
import os, threading, time, subprocess
from pathlib import Path
from .beam_input import GameInput, decode
from .game_targets import Target, destination, LABELS

def limit(x,a,b):
    return round(max(a,min(b,x)))

def translate(d):
    ignition=d['ignition']
    terminal=(0,65,69,85)[ignition]
    if ignition>=2 and d['engineRunning']:terminal=85
    gear=d['gearLetter']
    left,right=d['signalL'],d['signalR']
    values=dict(terminal=terminal,gear='P' if terminal<69 else 'D' if gear=='E' else gear,
        gear_number=limit(d['gearIndex'],1,8) if gear in 'DSME' else 1,
        speed=limit(abs(d['speedKmh']),0,330) if terminal>=69 else 0,
        rpm=limit(d['rpm'],0,8000) if terminal==85 else 0,
        throttle=limit(d['throttleInput'],0,100),brake=bool(d['parkingBrake']),
        turn_signal='hazard' if d['hazard'] or left and right else 'left' if left else 'right' if right else 'off',
        headlight='high' if d['highBeam'] else 'low' if d['lowBeam'] else 'off',
        fog_front=bool(d['fog']),hood=bool(d['hoodOpen']),trunk=bool(d['trunkOpen']))
    for suffix in ('fl','rl','rr'):values['door_'+suffix]=bool(d['door'+suffix.upper()])
    mode={1:'comfort',2:'sport',3:'sport_plus',7:'eco'}.get(d['driveMode'])
    if mode:values['drive_mode']=mode
    if 'steeringDeg' in d:values['steering']=limit(d['steeringDeg'],-720,720)
    if d['fuel']>=0:values['fuel']=limit(d['fuel'],0,100)
    if d['oilTemp']>=-40:values['oil']=limit(d['oilTemp'],-8,170)
    if d['waterTemp']>=-40:values['coolant']=limit(d['waterTemp'],-40,150)
    target=d['cruiseControlTarget']
    values['cruise']=limit(target,30,210) if d['cruiseControlActive'] and target>=30 else 0
    return values

def hu_signals(v):
    from cockpit6.vehicle6 import SIGNALS,GEARS,MODES
    r={name:int(v[k]) for k,name in SIGNALS.items() if k in v}
    r.update(terminal_state=v['terminal'],gear_position=min(3,GEARS.index(v['gear'])),
             headlight_low=int(v['headlight']!='off'),headlight_high=int(v['headlight']=='high'),
             turn_left=int(v['turn_signal']=='left'),turn_right=int(v['turn_signal']=='right'),
             hazard=int(v['turn_signal']=='hazard'))
    if 'drive_mode' in v:r['driving_mode']=MODES.index(v['drive_mode'])
    if 'fuel' in v:r['fuel_level']=r['fuel_level_2']=v['fuel']*.62
    return r

class Receiver:
    """A silent/paused game returns ownership after 0.8 s. No inputs before a valid frame."""
    def __init__(self,rt,meter,rev):
        self.rt,self.meter,self.rev=rt,meter,rev
        self.route=destination(rt,meter)
        if not self.route:raise ValueError('当前环境不支持 BetterCAN')
        self.target=None if meter else Target(rt,self.route)
        self.bus=getattr(rt,'can',None)
        self.stop=threading.Event()
        self.saved={}
        self.recent={}
        self.frames=self.rate=self.port=self.size=self.dropped=0
        self.stamp=0.
        self.sample=None
        self.error=''
        self.reader=GameInput()
        self.reader.__enter__()
        self.worker=threading.Thread(target=self.listen,daemon=True,name='BMWEmu Better CAN')
        try:self.worker.start()
        except BaseException:
            self.reader.__exit__()
            raise

    def valid(self):
        from cockpit6.vehicle6 import online
        m=self.meter
        return online(self.rt) and (m and not m.closing.is_set() and not m.released or
                m is None and self.bus is getattr(self.rt,'can',None))

    def update(self,values):
        m=self.meter
        if m:
            with m.lock:
                if not self.valid():return
                self.rev=m.revision
                present=m.car.values
                for key in (*values,'assist'):
                    if key in present:self.saved.setdefault(key,present[key])
                if values!=self.recent or any(present.get(k)!=v for k,v in values.items()):
                    m.command(dict(revision=self.rev,values=values))
                self.recent=values
        else:
            self.target.write(values)

    def restore(self):
        if not self.meter:
            if self.valid():self.target.restore()
            return
        if not self.saved:return
        if self.valid():
            if self.meter:
                with self.meter.lock:
                    if self.valid():
                        self.meter.command(dict(revision=self.meter.revision,values=self.saved))
        self.recent={};self.saved={}

    def listen(self):
        try:
            start=time.monotonic();count=0;last_tick=None;last_port=0
            while not self.stop.is_set() and self.valid():
                latest=None
                for _ in range(48):
                    packet=self.reader.read()
                    if packet is None:break
                    d=decode(packet)
                    if d is None:self.dropped+=1;continue
                    port=self.reader.port
                    now=time.monotonic()
                    if last_port!=port:
                        if last_port and now-self.stamp<.8:continue
                        last_port=port;last_tick=None
                    if last_tick is not None and now-self.stamp<.8:
                        delta=(d['time']-last_tick)&0xffffffff
                        if delta==0 or (delta>0x80000000 and last_tick-d['time']<1000):continue
                    last_tick=d['time']
                    self.frames+=1;count+=1
                    latest=d;self.port=port;self.size=len(packet)
                    self.stamp=now
                now=time.monotonic()
                if latest is not None and not self.stop.is_set():
                    v=translate(latest)
                    self.update(v)
                    self.sample={k:v[k] for k in ('gear','speed','rpm','turn_signal')}
                elif self.sample and now-self.stamp>=.8:
                    self.restore();self.sample=None
                if now-start>=1:
                    self.rate=round(count/(now-start));start=now;count=0
                self.stop.wait(.003)
        except Exception as e:
            self.error=str(e) or type(e).__name__
        finally:
            self.reader.__exit__()
            try:self.restore()
            except Exception as e:self.error=str(e)
            self.sample=None

    def close(self):
        self.stop.set()
        self.worker.join(1)
        if self.worker.is_alive():raise ValueError('正在结束仪表输入，请稍后重试')

class GameLink:
    def __init__(self,hub):
        self.hub=hub
        self.rx=self.win=None
        self.window_source=None
        self.lock=threading.Lock()
        self.viewer=Path(__file__).with_name('BMWEmu-Cluster.exe')
        self.error=''

    def current(self):
        rt,rev=self.hub.source('cluster')
        m=None
        if rt:
            host=self.hub.ctrl.host
            with host._lock:
                m=host._live
                if not m or m.rt is not rt or m.revision!=rev or m.closing.is_set():return None,None,''
        else:rt,_=self.hub.source('host')
        return rt,m,rev

    @staticmethod
    def tag(m):
        if m:
            with m.lock:
                if not m.closing.is_set() and not m.released:return m.s.wire.tag
        return ''

    def stop_window(self):
        if self.win is not None:
            if self.win.poll() is None:
                self.win.terminate()
                self.win.wait(timeout=1)
            self.win=self.window_source=None

    def disconnect(self):
        if self.rx:
            self.rx.close()
            self.error=self.rx.error
            self.rx=None

    def close(self):
        with self.lock:
            self.stop_window();self.disconnect()

    def open_window(self,m,rev):
        tag=self.tag(m)
        if not tag:raise ValueError('当前没有仪表画面源')
        if not self.viewer.is_file():raise ValueError('未安装本机仪表窗口')
        self.win=subprocess.Popen([str(self.viewer),tag,str(os.getpid())],close_fds=True)
        self.window_source=(m,rev)

    def cleanup(self,rt,m,rev):
        if self.rx and (rt is not self.rx.rt or self.rx.meter is not m or not self.rx.worker.is_alive()):
            self.disconnect()
        if self.win and (self.window_source!=(m,rev) or self.win.poll() is not None):
            reopen=m is not None and self.window_source[0] is m and self.window_source[1]!=rev
            self.stop_window()
            if reopen:
                try:self.open_window(m,rev)
                except (ValueError,OSError) as e:self.error=str(e)

    def watch(self):
        if not (self.rx or self.win):return
        with self.lock:self.cleanup(*self.current())

    def api(self,req):
        with self.lock:
            rt,m,rev=self.current()
            self.cleanup(rt,m,rev)
            env=rt.id if rt else ''
            from cockpit6.vehicle6 import online
            route=destination(rt,m)
            ok=bool(route and online(rt))
            if req is not None:
                if not rt or req.get('env')!=env or req.get('revision')!=rev:raise ValueError('显示源已切换，请重新打开')
                on=req.get('enable')
                if type(on)!=bool:raise ValueError('无效开关')
                if req.get('action')=='beamng':
                    self.error=''
                    if on and not self.rx:
                        if not ok:raise ValueError('请先启动支持驾驶输入的虚拟机')
                        try:self.rx=Receiver(rt,m,rev)
                        except OSError as ex:raise ValueError(str(ex)) from ex
                    if not on:self.disconnect()
                elif req.get('action')=='window':
                    if not on:self.stop_window()
                    elif not self.win:
                        self.open_window(m,rev)
                else:raise ValueError('无效的连接操作')
            r=self.rx
            signals=(r.target.signals if r.target else r.recent) if r and r.sample else {}
            return dict(env=env,revision=rev,available=ok,meter=bool(m),window=bool(self.win),
                route=route,label=LABELS.get(route,''),signals=signals,transport=getattr(r.reader,'transport','') if r else '',
                enabled=bool(r),sample=r.sample if r else None,error=r.error if r else self.error,
                port=r.port if r else 0,frames=r.frames if r else 0,rate=r.rate if r else 0,
                size=r.size if r else 0,dropped=r.dropped if r else 0)
