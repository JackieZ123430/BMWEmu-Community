"""Reverse-camera endpoint for the CIC and ID4 emulators.
Only active on an HMI camera request. Does not open any capture device.
"""
from collections import Counter,deque
import time,threading
from .pdc_master import RVC

E2=(226,2,0x675)
SRC=(215,1,0x62)
SNK=(216,1,0xc05)
BRT=(216,1,0x302)
CNT=(216,1,0x303)
CMD=(226,2,0x674)
CALLS={(215,1,0x60),(215,1,0x61),(216,1,0xc01),(216,1,0xc02)}
class Camera:
 def __init__(self,rt,cic,packet,gen2=False):
  self.rt=rt;self.cic=cic;self.packet=packet;self.gen2=gen2
  self.channels={}
  self.registry=None;self.jobs=deque(maxlen=28);self.received={}
  # The CIC gauges cold-start at 0%, not the EVO midpoint. D8 carries
  # raw brightness 20 and contrast 50 for this position.
  self.bri=self.con=0 if cic else 50
  self.mask=0;self.zoom=1
  self.prev=None;self.enabled=False;self.out=Counter()
  self.readFrame=getattr(rt,'frame_bytes',None)
  self.readSeq=getattr(rt,'frame_seq',None)
  self.key=None;self.plane=None
  self.retry=0.;self.revision=0;self.composite=None;self.cached=None
  self.viewLock=threading.Lock()
  self.hooked=False;self.lastError=''
 def observe(self,m):
  if m.op==6 and (m.fblock,m.inst,m.func) in CALLS and len(m.data)<=16:
   self.jobs.append(m)
 def result(self,b,m):
  payload=bytes(m.data[:2] if m.fblock==216 else m.data)
  reply=type(m)(m.src,m.dst,m.fblock,m.inst,m.func,14,payload)
  b.send_most(reply)
  self.out['%02x.%03x.reply'%(m.fblock,m.func)]+=1
 def cic_send(self,key,payload,op=12):
  v=bytearray.fromhex(self.packet(*key,bytes(payload)))
  v[10]=op
  self.rt.most_send(v.hex())
 def data(self,b,key,ops):
  for op in ops:
   if self.cic:
    n,s=getattr(b,'seen',{}).get((*key,op),(0,''))
    if self.received.get((*key,op),0)==n:continue
    payload=bytes.fromhex(s)
   else:
    item=getattr(b,'seen',{}).get(key,{})
    n=item.get('n',0)
    if item.get('op')!=op or n==self.received.get((*key,op),0):continue
    payload=bytes(item.get('data',b''))
   self.received[(*key,op)]=n
   return payload
  return None
 def feed(self,bus,m,dist):
  b=bus if self.cic else getattr(bus,'bridge',bus)
  if b is not self.registry:
   self.registry=b;self.received.clear();self.prev=None;self.route=False
   if not self.cic and hasattr(b,'register_devices') and E2[:2] not in b.subs:
    b.register_devices([E2[:2]])
  on=bool(m.display and m.active and m.bits&RVC)
  if on and self.gen2 and not self.route and hasattr(b,'register_devices'):
   needed=[key for key in (SRC[:2],SNK[:2]) if key not in b.subs]
   if needed:b.register_devices(needed)
   self.route=True
  refresh=False
  if self.cic:
   for k in CALLS:
    raw=self.data(b,k,[6])
    if raw is not None and on:
     self.cic_send(k,raw[:2] if k[0]==216 else raw,14)
     self.out['%02x.%03x.reply'%(k[0],k[2])]+=1
     refresh=True
  else:
   while self.jobs:
    msg=self.jobs.popleft()
    if on or self.enabled or msg.func==0x61:
     self.result(b,msg);refresh=True
  v=self.data(b,CMD,[0,2])
  if on and v is not None and len(v)>=5:
   self.mask=v[1]&7
   if not self.cic:
    # RearViewControl uses different zero-points for the two settings.
    # CHmiApp calculates percentages as 2*(contrast-50) and 2*(brightness-20).
    if 50<=v[2]<=100:self.con=2*(v[2]-50)
    if 20<=v[3]<=70:self.bri=2*(v[3]-20)
   if v[4] in (1,3):self.zoom=v[4]
   refresh=True
  for k in (BRT,CNT):
   val=self.data(b,k,[0,2])
   if on and val and val[0]<=100:
    value=val[0]
    if self.cic:value=max(0,min(100,2*(value-(20 if k==BRT else 50))))
    if k==BRT:self.bri=value
    else:self.con=value
    refresh=True
  self.enabled=on
  mode=int(on);src=mode*3
  status=(on,self.mask,self.bri,self.con,self.zoom)
  now=time.monotonic()
  if self.prev!=status or refresh or (self.retry and now>=self.retry):
   # Sink settings belong to D8 on CIC and E2 on ID4.
   updates={SRC:([0,0,src] if self.cic else [0,0,src,0,0]),SNK:[src,mode],
            E2:[mode,0,self.mask,0 if self.cic else 50+self.con//2,0 if self.cic else 20+self.bri//2,self.zoom,mode]}
   if on:
    updates[BRT]=[20+self.bri//2 if self.cic else self.bri]
    updates[CNT]=[50+self.con//2 if self.cic else self.con]
   if on or self.prev is not None:
    for k,raw in updates.items():
     if self.cic:self.cic_send(k,raw)
     elif hasattr(bus,'emit'):bus.emit(k,bytes(raw),True)
     else:
      payload=bytes(raw)
      self.channels[k]=payload
      if b.publish(k[0],k[2],payload,k[1]):b.car._sent[k]=payload
     self.out['%02x.%03x'%(k[0],k[2])]+=1
   self.retry=now+.35 if on and status!=self.prev else 0.
   self.prev=status
  self.present((self.cic,tuple(dist[4:]),*status[1:],self.gen2) if on else None)
 def present(self,key):
  if self.key==key:return
  with self.viewLock:
   self.key=key;self.cached=None;self.composite=None;self.lastError=''
   if key and not self.hooked and self.readSeq and self.readFrame:
    self.hooked=True
    self.rt.frame_bytes=self.frame
    self.rt.frame_seq=self.seq
   if not key:self.plane=None
   self.revision+=1
 def seq(self):
  n=self.readSeq()
  return (n+self.revision) if n else n
 def frame(self):
  # The mobile and desktop readers can overlap a camera or screen change.
  # Do not hold the state lock while reading the HMI or rendering the image.
  for _ in range(2):
   rev=self.revision
   f=self.readFrame()
   if not f:return f
   n,w,h,raw=f
   with self.viewLock:
    if rev!=self.revision:continue
    key=self.key
    hd=self.gen2 and (w,h)==(1920,720)
    if not key or (not hd and (w,h)!=((1440,540) if self.gen2 else (1280,480))):return n+rev,w,h,raw
    last=self.cached
    if last and last[:3]==(n+rev,w,h):return last
    scene=self.plane
   used=False;error=''
   try:
    from .pdc_scene import render,insert
    if not scene or scene[0]!=(key,hd):scene=(key,hd),render(*key,hd=hd)
    raw,used=insert(raw,self.cic,scene[1],self.gen2,hd)
   except Exception as e:error=type(e).__name__
   with self.viewLock:
    if rev!=self.revision:continue
    if self.cached and self.cached[0]>n+rev:return self.cached
    self.plane=scene
    self.composite=used
    self.lastError=error
    self.cached=n+rev,w,h,raw
    return self.cached
  # A continuous slider drag can outpace both attempts. Pass through the
  # current HMI instead of replaying an obsolete camera view or its status.
  f=self.readFrame()
  return (f[0]+rev,*f[1:]) if f else f
 def status(self):
  return dict(active=self.enabled,mask=self.mask,brightness=self.bri,contrast=self.con,zoom=self.zoom,
              simulated=True,external=self.gen2,displayed=self.composite,error=self.lastError,events=dict(self.out))
 def close(self):
  self.enabled=False;self.present(None)
  if self.hooked:
   if self.rt.frame_bytes==self.frame:self.rt.frame_bytes=self.readFrame
   if self.rt.frame_seq==self.seq:self.rt.frame_seq=self.readSeq
  self.jobs.clear();self.plane=None;self.cached=None
