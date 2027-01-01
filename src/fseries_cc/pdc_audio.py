"""PDC request adapters for the SH-4 CIC and ARM NBT-Evo AudioProcess.

Distances are evaluated by the F02 PDC, F15 PMA or G30 USS curve exported from
the matching parking software. Only the four pairs of sensor inputs are wired
here. The head unit chooses the sound set, direction, balance and pause.
All samples stay in the firmware directory. No browser sound library.
"""
from pathlib import Path
import hashlib,io,json,struct
from . import speaker
BASE=Path(__file__).resolve().parent
CURVES=json.loads((BASE/'pdc-levels.json').read_text('utf-8'))
CARS={'bmw-cic-high':('F02',0),'nbt-evo-id4-full-lab':('F15',4),
      'x5-f15-id5':('F15',5),'better-nbt-g30':('G30',5),'better-nbt-f30':('F15',5)}
INPUTS=(0,1,1,0,2,3,3,2)

def require(test,reason):
 if not test:raise RuntimeError(reason)

def scale(model,dist):
 config=CURVES[model]
 if len(dist)!=8 or any(type(cm)!=int or not 0<=cm<=255 for cm in dist):raise ValueError('雷达距离无效')
 eight=tuple(config['levels'][i][cm] if cm<=config['limit'][i] else 0 for cm,i in zip(dist,INPUTS))
 return eight,tuple(max(eight[i:i+2]) for i in range(0,8,2))

def clip(pcm,rate,start,end,names):
 require(len(pcm)%2==0 and 0<=start<end<=len(pcm) and not ((start|end)&1),'PDC audio boundaries')
 require(rate in (22050,44100) and any(pcm),'PDC sample format')
 return dict(rate=rate,channels=1,frames=len(pcm)//2,loopStart=start//2,loopEnd=end//2,
             pcmSha256=hashlib.sha256(pcm).hexdigest(),sources=list(names)),pcm

class ReadWaves:
 def __init__(self,a):
  self.a=a;self.files={};self.pcm={}
  self.cfg=a.malloc(0x600);self.stream=a.malloc(0x90)
  d=a.malloc(48)
  a.put(self.stream+8,d);a.put(d+20,0xf0001400)
  a.hook(0xf0001400,self.write)
  a.hook(0x8074184,a.malloc);a.hook(0x80741fc,a.release)
  a.hook(0x804746c,a.malloc(8))
  a.hook(0x804785c,lambda p,s,*_:a.write(p,a.read(s,12))or p)
  a.hook(0x8046538,lambda p,s,n,*_:int(a.read(p,n)!=a.read(s,n)))
  a.hook(0x80473a8,self.read)
  a.hook(0x8046ed8,lambda fd,n,wh,_:self.files[fd].seek(n if n<0x80000000 else n-0x100000000,wh))
  a.hook(0x804777c,lambda fd,*_:self.files.pop(fd).close() or 0)
 def read(self,fd,p,n,_):
  data=self.files[fd].read(n)
  if data:self.a.write(p,data)
  return len(data)
 def write(self,o,p,n,_):
  self.value=self.a.read(p,n);return n
 def parse(self,blob):
  a=self.a
  fd=4
  self.files[fd]=io.BytesIO(blob)
  self.value=None
  a.put(self.stream+40,0)
  rc=a.call(0x81e0ed0,self.cfg,fd,self.stream)
  require(rc==1 and self.value,'CIC WavePlayer read')
  return self.value


class CicAudio:
 def __init__(self):
  from .cic_gate import Cic
  a=self.a=Cic()
  # Capture the six additional Start / Loop / End entries from the guest's
  # std::list inserts during construction of its WavePlayer directory.
  extra=[];hook=a.hook
  def attach(pc,fn=0):
   if pc==0x80583a0:fn=lambda obj,k,*_:extra.append(a.string(a.get(k))) or 0
   return hook(pc,fn)
  a.hook=attach
  try:directory=a.wave_map()
  finally:del a.hook
  require(len(extra)==6,'CIC PDC directory')
  self.sets={}
  reader=ReadWaves(a)
  for j,index in enumerate((1,17)):
   path,duration,rate=directory[index]
   names=tuple(Path(n).name for n in [path]+extra[3*j:3*j+3])
   parts=[]
   for n in names:
    require(n.startswith('PDCBeep') and n.endswith('.wav'),'CIC wave entry')
    data=(BASE/'CIC'/n).read_bytes()
    pcm=bytes(reader.parse(data))
    require(speaker.extract(data)==(1,rate,2,pcm),'CIC PCM integrity')
    parts.append(pcm)
   self.sets[index]=(rate,names,parts)
  self.req=a.malloc(48);self.setup=a.malloc(24)
  self.gap=a.malloc(0x600)
 def request(self,four):
  a=self.a;o=self.req;t=self.setup
  a.call(0x81f9394,t)
  a.call(0x81fbb34,o,*four)
  if not a.call(0x81f74e0,o):return None
  a.call(0x81f933c,t,o)
  pause,index,pulse,repeats=struct.unpack('<HBBH',a.read(t,6))
  require(index in self.sets and repeats==65535,'CIC PDC request')
  return index,pause,*struct.unpack('bb',a.read(o+9,2))
 def play(self,index,pause):
  rate,names,(single,begin,loop,tail)=self.sets[index]
  if pause:
   # CHBGWavePlayer::createSilence initializes its own constant-byte
   # stream. The transport expands the stream only after verifying its
   # content type, committed byte count and the applied millisecond value.
   a=self.a;obj=self.gap;stream=obj+0x138
   a.put(obj+64,rate)
   a.call(0x81e0d94,obj,pause)
   length=a.get(stream+28)
   require(a.get(obj+0x174,2)==pause and a.get(stream+40)==1 and
           length==a.get(stream+36) and 0<length<=131072 and not length%2,
           'CIC silence stream')
   pcm=single+a.read(stream+44,1)*length
   return clip(pcm,rate,0,len(pcm),names[:1])
  return clip(begin+loop+tail,rate,len(begin),len(begin)+len(loop),names[1:])
 def close(self):
  self.a.hooks.clear()
  self.a=None

class EvoAudio:
 def __init__(self,k):
  if k==4:
   from .jac_runtime import Runtime
   f,g,h=0x10d9d8,0x2613d4,0x2628e8
   self.addr=0x279788,0x275bdc,0x277718
  else:
   from .jac_runtime5 import Runtime
   f,g,h=0x1175d4,0x26a400,0x26b8a0
   self.addr=0x2845ac,0x281ec0,0x282fe0
  # PDC and Jingle are separate mixer clients. Never rebind CC's live player.
  a=self.a=Runtime(debug=False,online=False)
  label=a.malloc(32);key=a.malloc(32);index=a.malloc(256)
  a.set(key,b'WPPDC\x00')
  a.call(f,label,key);a.call(g,index)
  require(a.call(h,0,0,label,index)==1,'WPPDC sound set')
  a.set(a.get(a.player.ctrl+0x14)+0x40,a.read(index,0x80))
  self.req=a.malloc(48)
 def request(self,four):
  a=self.a;o=self.req;make,enabled,gap=self.addr
  a.call(make,o,*four)
  if not a.call(enabled,o):return None
  idx=a.get(o+8,1)
  require(idx in (40,41),'WPPDC request')
  return idx,a.call(gap,o),*struct.unpack('bb',a.read(o+9,2))
 def play(self,index,pause):
  a=self.a;r=a.player;p=r.params
  r.drop();r.ops.clear()
  # WPPDC uses DMM playtime (u32), not the Jingle repeat count (u16).
  def configure(ms):
   a.set(p,struct.pack('<IIIIH',1,index,2,ms,pause))
   require(r.call(0x3c9754,r.ctrl,p,p+8,p+16)==0,'WPPDC configure')
  try:
   configure(0xffffffff)
   w=a.get(r.ctrl+0xc8);h=r.hw;ss=a.get(w+0x10)
   rate=a.get(a.get(ss+40)+12)
   require(rate==44100 and a.get(ss+4) in (1,2),'WPPDC sound format')
   names=[Path(t[2]).name for t in r.ops if t[1]=='open']
   require(len(names)==4 and all(n.startswith('BMW_PDC_') for n in names),'WPPDC file group')
   r.running=True;r.states=[];r.finished=False
   r.produced=r.packets=r.released=0;r.digest=hashlib.sha256();r.pcm.clear()
   # Use CHWPlayerIOAmpRouter's format conversion for both sound layouts.
   a.put(h+0x50,r.call(0x3cb030,w));a.put(h+0x54,r.call(0x3cb060,w));a.put(h+0x48,1)
   for ptr,conv,off in ((0x3cb030,0x3cc42c,0x64),(0x3cb060,0x3cc478,0x5c),(0x3cb090,0x3cc4c4,0x6c)):
    require(r.call(conv,r.call(ptr,w),h+off),'WPPDC device format')
   a.put(h+0x58,r.call(0x3cc298,r.call(0x3cb0c0,w)))
   r.call(0x3cb294,h,w)
   require(r.states==[0],'WPPDC device start')
   def length(ptr):
    n=a.get(a.get(ss+ptr)+8)
    require(0<n<=131072 and not n%2,'WPPDC section')
    return n
   if a.get(ss+4)==1:
    n=length(40)+a.get(ss+52)
    require(0<n<=131072,'WPPDC period')
    pair=r.pull(n*2)
    require(len(pair)==n*2 and pair[:n]==pair[n:],'WPPDC repeated interval')
    return clip(pair[:n],rate,0,n,names[:1])
   intro,body,end=map(length,(40,44,48))
   buf=r.pull(intro+body*2)
   require(len(buf)==intro+body*2 and buf[intro:intro+body]==buf[intro+body:],'WPPDC steady interval')
   configure(0)
   ending=r.pull(body*2+end+64)
   require(r.finished and r.states==[0,1] and len(ending)>=end,'WPPDC native release')
   return clip(buf[:intro+body]+ending[-end:],rate,intro,intro+body,names[1:])
  finally:
   r.drop()
   a.events.clear();a.log.clear()
 def close(self):
  a=self.a
  try:a.close()
  finally:
   a.hooks.clear();a.m=None;self.a=None

class Source:
 def __init__(self,eid):
  self.model,self.variant=CARS[eid];self.engine=None
  self.cache={}
 def output(self,four):
  if self.engine is None:
   self.engine=EvoAudio(self.variant) if self.variant else CicAudio()
  req=self.engine.request(four)
  if not req:return None,b''
  idx,pause,fade,bal=req
  key=(idx,pause)
  if key not in self.cache:
   self.cache[key]=self.engine.play(*key)
  data,pcm=self.cache[key]
  return dict(data,index=idx,pause=pause,fade=fade,balance=bal,direction='front' if idx in (1,40) else 'rear'),pcm
 def close(self):
  if self.engine:self.engine.close()
  self.engine=None;self.cache.clear()
