"""One parking endpoint per running F-series HMI, wired to its own MOST transport."""
from pathlib import Path
import collections,os,re,struct,time,traceback
from .pdc_audio import CARS,CURVES,Source,scale
from .pdc_master import Master,RVC
from .pdc_pick import Picker
from .pdc_video import Camera

BASE_SEQ=610000000
PARK=(0xc0,3)
EMPTY=(255,)*8

def cic_packet(fb,inst,fn,payload):
 return (struct.pack('>HHHBBHBB',12+len(payload),512,258,fb,inst,fn,12,1)+payload).hex()

def evo_banks(dist):
 # GEN2 order, with the side transducers tied to the corresponding corner.
 for off in (0,4):
  a,b,c,d=dist[off:off+4]
  yield bytes((255,a,a,b,255,d,d,c))

def expedite(bridge):
 # Do not let startup subscriptions overtake a ParkMaster confirmation.
 # The pump retains its rate, coalescing keys and FIFO order of all methods.
 cv=getattr(bridge,'_cv',None)
 if cv is None:return
 with cv:
  pending=getattr(bridge,'_pending',None)
  if not pending or not hasattr(pending,'move_to_end'):return
  for k in ((0xe2,2,0x675,None),(0xd8,1,0xc05,None),(0xd7,1,0x62,None),
            (0xc0,3,0xc27,None),(0xc0,3,0xc6a,None),(0xc0,3,0xc60,None)):
   if k in pending:pending.move_to_end(k,last=False)

class Parking:
 def __init__(self,rt,web):
  self.rt=rt;self.web=web
  self.cic=rt.id=='bmw-cic-high'
  self.av=rt.id in ('nbt-evo-id4-full-lab','better-nbt-f30')
  self.src=Source(rt.id)
  # Use the actual boot volume. The G30 and F90 use the G-series USS
  # calibration here, kept separate from the displayed car identifier.
  model=((getattr(rt,'most_high_report',None) or {}).get('vehicle_resources') or {}).get('model')
  self.car_model=self.src.model
  if rt.id=='better-nbt-f30' and model in ('G30','F90'):
   self.car_model=model
   self.src.model='G30'
  self.gear=0;self.restore=0;self.term=69;self.manual=False
  self.dist=EMPTY;self.live=False
  self.levels=(0,)*8;self.request=(0,)*4;self.voiced=None
  self.voice=None;self.pcm=b'';self.error=False;self.next_try=0.
  self.serial=BASE_SEQ+int.from_bytes(os.urandom(4),'big')%280000000
  self.events=collections.Counter();self.acks={};self.tx=collections.Counter()
  self.hw=None;self.last=None;self.watched=();self.initial=False;self.retry=0.
  self.enrolled=False;self.pending=0.;self.channels={};self.old=None
  self.edits=0
  self.master=Master(rt.id!='nbt-evo-id4-full-lab',self.cic)
  legacy=self.cic or not self.master.gen2
  self.picker=Picker(rt,self.cic) if legacy else None
  self.camera=Camera(rt,self.cic,cic_packet,self.master.gen2)
  self.force=False;self.sentMaster=None
 def attached(self):
  a=getattr(self.rt,'audio4',None)
  return (a,a.suite.parts.get('park')) if a and hasattr(a,'suite') else (None,None)
 def command(self,d):
  if not isinstance(d,dict) or set(d)!={'key','value'}:raise ValueError('雷达参数无效')
  k,v=d['key'],d['value']
  if k=='sensors':
   if not isinstance(v,list) or len(v)!=8 or any(type(n)!=int or not(0<=n<=250 or n==255)for n in v):raise ValueError('雷达需要 8 个距离值')
  elif k=='camera':
   if type(v)!=bool or not self.master.gen2:raise ValueError('原车摄像机选择无效')
  elif k=='pick':
   if not self.picker or type(v)!=int or v<0 or v>=(7 if self.cic else 8):raise ValueError('无效的雷达按钮')
  elif k=='view':
   if v is not True:raise ValueError('雷达画面指令无效')
  elif k=='terminal' and self.cic:
   if type(v)!=int or v not in (0,65,69,85):raise ValueError('点火状态无效')
  elif k not in ('button','reverse') or type(v)!=bool:raise ValueError('雷达操作无效')
  self.tick()
  if k=='camera':
   self.master.set_camera(v)
   self.force=True
  elif k=='pick':
   if not self.live or not self.master.display:raise ValueError('请先显示雷达')
   self.picker.add(v)
  elif k=='view':
   if not self.live:raise ValueError('请先打开 PDC')
   self.master.request()
   self.force=True
  elif k=='terminal':
   self.term=v
   if v<69:self.manual=False;self.gear=0
  elif k=='reverse':
   if v and self.term not in (69,85):raise ValueError('请先点火')
   if (self.gear==1)!=v:
    if v:self.restore=self.gear if 0<=self.gear<16 else 0
    gear=1 if v else self.restore
    if self.cic:self.gear=gear
    else:self.rt.can.set_signal('gear_position',gear)
    self.manual=False
  elif self.av:
   a,z=self.attached()
   if not z:raise ValueError('正在连接泊车模块')
   with a.lock:z.command(dict(action='park',key=k,value=v))
  elif k=='sensors':self.dist=tuple(v)
  else:
   if self.term not in (69,85):raise ValueError('请先点火')
   if self.gear==1:raise ValueError('请先退出 R 挡')
   self.manual=not self.manual
  self.edits+=1
  self.tick()
 def read(self,now):
  if self.av:
   a,z=self.attached()
   if not z:self.live=False;self.term=0;return
   # Only take the vehicle values. Never copy a music library or hold the
   # audio service lock while running the original parking audio processor.
   if not a.lock.acquire(False):return
   try:
    self.term=int(a.controls.vehicle.term)
    self.dist=tuple(z.dist);self.gear=z.gear;self.manual=z.manual
    self.live=bool(z.on and self.term in (69,85))
    b=a.bus.bridge
    self.watched=tuple(sorted(b.subs.get(PARK,{})))
    self.initial=bool(z.report)
    m=self.master
    m.update(b,self.live,self.gear)
    if self.initial and (self.force or self.sentMaster!=m.version or m.getEvent):
     z.emit(m.fn,m.state(),True)
     self.sentMaster=m.version;self.force=False
    if not self.initial:self.sentMaster=None
    if self.camera and self.initial:self.camera.feed(a.bus,m,self.dist)
    if self.initial:expedite(b)
   finally:a.lock.release()
   return
  if self.cic:
   power=getattr(self.rt,'_cic_power',None)
   z=getattr(self.rt,'zbe',None)
   if power and power.read()[1]:
    self.term=0;self.gear=0;self.enrolled=False;self.pending=0.;self.last=None
   ready=bool(z and z.configured)
   self.watched=tuple(sorted(z.subs.get(PARK,()))) if ready else ()
  else:
   bridge=getattr(getattr(self.rt,'v850',None),'bridge',None)
   can=getattr(self.rt,'can',None)
   if not bridge or not can:self.live=False;return
   self.term=int(can.get_signal('terminal_state'))
   gear=int(can.get_signal('gear_position'))
   if self.gear==1 and gear!=1:self.manual=False
   self.gear=gear
   self.watched=tuple(sorted(bridge.subs.get(PARK,{})))
   ready=bool(self.watched)
  if self.term not in (69,85):self.manual=False
  self.live=self.term in (69,85) and (self.gear==1 or self.manual)
  self.initial=ready and bool(self.watched)
  if not ready:return
  self.master.update(z if self.cic else bridge,self.live,self.gear)
  self.force|=self.sentMaster!=self.master.version or self.master.getEvent
  if self.cic:
   if self.term==0:return
   if not self.enrolled:
    self.rt.most_send('000c0701000100000102c003')
    self.rt.most_send('000c0701000100000102e202')
    self.enrolled=True;self.pending=now+.17
    return
   if now<self.pending:return
   self.camera.feed(z,self.master,self.dist)
  else:
   self.camera.feed(bridge,self.master,self.dist)
   if self.live:expedite(bridge)
  state=(self.live,self.gear,self.watched,self.dist if self.live else EMPTY)
  retry=bool(self.retry and now>=self.retry)
  if self.last==state and not retry and not self.force:return
  changed=not self.last or self.last[:3]!=state[:3]
  if self.cic:self.send_cic(changed,state[3])
  else:
   self.send_evo(bridge,changed,state[3])
   expedite(bridge)
  if changed:self.retry=now+.54 if self.live else 0.
  elif retry:self.retry=0.
  self.last=state;self.force=False
  if self.master:self.sentMaster=self.master.version
 def send_cic(self,changed,dist):
  def emit(fn,data,fb=192,inst=3):
   self.rt.most_send(cic_packet(fb,inst,fn,bytes(data)))
   self.tx['%03x'%fn]+=1
  if changed:emit(0xc06,[self.master.capabilities])
  if changed or self.force:emit(0xc22,self.master.state())
  if changed:
   emit(0xc27,[160 if self.live else 0])
   emit(0x22c,[self.gear],5,0)
  for i in (0,1):emit(0xc25+i,(255,*dist[4*i:4*i+4],255))
 def send_evo(self,bridge,changed,dist):
  # ID5 firmware may subscribe to either generation. Return the same values
  # to a later MOST Get and to the car's 4 Hz change publisher.
  car=bridge.car
  if self.hw is not car:
   self.hw=car;self.old=car.status_for
   previous=self.old
   def status(fb,inst,fn):
    if (fb,inst)==PARK and fn in self.channels:return self.channels[fn]
    val=self.camera.channels.get((fb,inst,fn))
    if val is not None:return val
    return previous(fb,inst,fn)
   self.status=status;car.status_for=status
  on=int(self.live)
  f,r=evo_banks(dist)
  values={0xc06:b'\x01',0xc22:bytes([on,on]),0xc60:struct.pack('>HBHB',on,on,on,0),
          0xc6a:self.master.state(),0xc27:bytes([160*on]),
          0xc25:bytes([255,*dist[:4],255]),0xc26:bytes([255,*dist[4:],255]),0xcbb:f,0xcba:r}
  self.channels=values
  for fn,data in values.items():
   if fn in self.watched and (changed or fn in (0xc25,0xc26,0xcba,0xcbb) or self.force and fn==0xc6a):
    if bridge.publish(192,fn,data,3):
     car._sent[192,3,fn]=data
     self.tx['%03x'%fn]+=1
 def release(self):
  if self.voice:self.events['stops']+=1
  self.voice=None;self.pcm=b'';self.acks.clear()
 def update(self,now):
  self.read(now)
  if self.picker:self.picker.tick(now,self.live and self.master.display)
  levels,four=scale(self.src.model,self.dist if self.live else EMPTY)
  self.levels=levels;self.request=four
  if four==self.voiced:return
  if not any(four) and not self.src.engine:
   self.release();self.voiced=four;return
  voice,pcm=self.src.output(four)
  if voice is None:self.release()
  elif not self.voice or any(self.voice[k]!=voice[k] for k in ('index','pause','pcmSha256')):
   self.release()
   self.serial=self.serial+1 if self.serial<999999999 else BASE_SEQ
   self.voice=dict(voice,seq=self.serial);self.pcm=pcm;self.events['requests']+=1
  else:self.voice.update(voice)
  self.voiced=four
 def tick(self):
  now=time.monotonic()
  if now<self.next_try:return
  try:
   self.update(now);self.error=False
  except Exception:
   self.release();self.voiced=None;self.next_try=now+1.
   if not self.error:
    self.error=True
    try:
     with (Path(self.rt.logd)/'parking-audio.log').open('a',encoding='utf-8') as f:traceback.print_exc(file=f)
    except OSError:pass
 def snapshot(self):
  # An abrupt Wi-Fi disconnect may deliver neither page-hide nor 'ended'.
  # BrowserOut owns the heartbeat and expires vanished audio sessions.
  if self.acks and self.web:
   with self.web.lock:
    self.web.readers()
    for sid in list(self.acks):
     if sid not in self.web.sessions:self.acks.pop(sid,None)
  return dict(master=self.master.status(),pick=self.picker.status() if self.picker else None,
              camera=self.camera.status() if self.camera else None,active=self.live,manual=self.manual,gear=self.gear,terminal=self.term,
              front=min(self.dist[:4]),rear=min(self.dist[4:]),sensors=list(self.dist),
              subscribed=self.initial,subscriptions=['%03x'%x for x in self.watched],tx=dict(self.tx),
              levels=list(self.levels),request=list(self.request),model=self.car_model,curveModel=self.src.model,
              limits=CURVES[self.src.model]['limit'],steady=CURVES[self.src.model]['steady'],
              voice=dict(self.voice) if self.voice else None,events=dict(self.events),
              listeners=len(self.acks),error=self.error,changes=self.edits)
 def buffer(self,seq):
  if not self.voice or seq!=self.voice['seq']:return b''
  self.events['reads']+=1
  return self.pcm
 def ack(self,p):
  if set(p)!={'op','seq','sid'} or type(p['sid'])!=str or not re.fullmatch('[a-f0-9]{16}',p['sid']) or p['op'] not in ('started','error','ended'):raise ValueError('雷达声音回执无效')
  if not self.voice or p['seq']!=self.voice['seq']:return
  if p['op']=='started':
   if len(self.acks)>=10 or p['sid'] in self.acks:return
   self.acks[p['sid']]=p['seq']
  else:self.acks.pop(p['sid'],None)
  self.events[p['op']]+=1
 def close(self):
  if self.hw and self.hw.status_for is self.status:self.hw.status_for=self.old
  if self.picker:self.picker.stop()
  if self.camera:self.camera.close()
  self.release();self.src.close()
