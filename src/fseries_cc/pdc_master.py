"""Original Parkmaster request / reply state. Audio stays on when only the menu closes."""
import struct
PARK=(0xc0,3)
PDC,TOP,RVC,PMA,ACTIVE,INDUCTIVE,REV_ASSIST=1,2,4,8,32,0x400,0x1000

class Master:
 def __init__(self,gen2=True,cic=False):
  self.gen2=gen2 and not cic
  self.cic=cic
  self.fn=0xc22 if cic else 0xc6a if gen2 else 0xc60
  self.cmd=0xc05 if cic else 0xd05 if gen2 else 0xc67
  self.capabilities=PDC|PMA|INDUCTIVE|REV_ASSIST|RVC if self.gen2 else PDC|PMA|TOP|RVC|(0 if cic else ACTIVE)
  self.active=self.display=self.reopen=False
  self.bits=self.received=self.fetched=self.closed=self.changed=0
  self.online=self.lastControl=None
  self.version=0
  self.getEvent=False
  self.auto=self.cta=0
  self.gear=0
 def state(self):
  if self.cic:return bytes([self.bits,int(self.display)])
  flags=bytes([self.auto,self.cta,0,0,0,0,0] if self.gen2 else [self.auto])
  return struct.pack('>HBH',self.bits,int(self.display),self.capabilities if self.active else 0)+flags
 def set_camera(self,value):
  if not self.active or not self.display or not self.gen2:raise ValueError('先显示雷达')
  bits=self.bits|RVC if value else self.bits&~RVC
  if self.bits!=bits:self.version+=1;self.bits=bits
 def request(self):
  self.reopen=True
 def update(self,bridge,active,gear=0):
  seen=getattr(bridge,'seen',{})
  if self.cic:
   n,s=seen.get((*PARK,self.cmd,0),(0,''))
   fetch=seen.get((*PARK,self.fn,1),(0,''))[0]
   raw=bytes.fromhex(s) if n!=self.received else b''
   self.getEvent=False
  else:
   req=seen.get((*PARK,self.cmd),{})
   query=seen.get((*PARK,self.fn),{})
   n=req.get('n',0);fetch=query.get('n',0)
   raw=bytes(req.get('data',b'')) if n!=self.received and req.get('op')==0 else b''
   self.getEvent=fetch!=self.fetched and query.get('op')==1
  self.fetched=fetch
  active=bool(active)
  before=self.state()
  refresh=self.reopen or (active and self.gear!=1 and gear==1)
  self.gear=gear
  if active!=self.active or self.online is not bridge or refresh:
   if active!=self.active or self.online is not bridge:self.bits=PDC if active else 0
   self.online=bridge;self.active=active;self.display=active
   self.lastControl=None;self.reopen=False
  elif active and raw:
   if self.cic and len(raw)==2:
    screen,selected=raw
    self.lastControl=(selected,screen,None)
    self.select(selected,screen==1,screen==0)
   elif not self.cic and len(raw)==(22 if self.gen2 else 12):
    selected,screen,reason=struct.unpack_from('>HBB',raw,1)
    self.lastControl=(selected,screen,reason)
    if self.display and screen in (1,2):
     if raw[7] in (0,1):self.auto=raw[7]
     if self.gen2 and raw[10] in (0,1):self.cta=raw[10]
    self.select(selected,screen==2,screen==0 and reason==1)
  self.received=n
  if refresh or before!=self.state():self.version+=1
 def select(self,selected,show,hide):
  if not self.display:return
  if hide:
   # MenuOffTimer GETs the state again after leaving the HMI. Keep the
   # sensors and audio alive, never replay the old display request on GET.
   self.display=False
   self.closed+=1
  elif show:
   # TOP is the stock return route from rear view to the ultrasonic display.
   bits=PDC|(selected & self.capabilities & ~TOP)
   if self.gen2:
    # GEN2 does not have an RVC selector in the PDC-only view. The
    # dashboard controls that module, the original HMI owns its overlays.
    bits=(bits & ~RVC)|(self.bits & RVC)
   if bits!=self.bits:
    self.bits=bits;self.changed+=1
 def status(self):
  return dict(menu=self.display,modes=self.bits,available=self.capabilities if self.active else 0,
              dismissed=self.closed,selected=self.changed,received=self.received,gets=self.fetched,
              auto=self.auto,cta=self.cta,last=self.lastControl)
