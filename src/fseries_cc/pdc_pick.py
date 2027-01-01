"""Route CIC and ID4 toolbar taps to the original rotary controller.
No command is confirmed without a matching highlight in the native frame.
"""
from collections import deque
import time

class Picker:
 def __init__(self,rt,cic):
  self.rt=rt;self.cic=cic;self.readFrame=getattr(rt,"frame_bytes",None);self.edit=False
  self.queue=deque(maxlen=6)
  self.due=0.;self.expires=0.;self.down=False;self.step=None
  self.pressed=self.skipped=0
  self.error=''
 def find(self):
  self.edit=False
  f=self.readFrame()
  if not f or f[1:3]!=(1280,480):return -1
  rgb=f[3]
  x=150 if self.cic else 156
  peak=0;best=-1
  # Native orange focus stripe surrounds the glyph. Ignore red distance
  # segments, warning text, dashboard cards and the stationary controller.
  for i in range(7 if self.cic else 8):
   n=0
   for y in range(69+i*50,117+i*50,3):
    start=(1280*y+x)*3
    b=rgb[start:start+60*3]
    n+=sum(1 for r,g,v in zip(b[0::3],b[1::3],b[2::3]) if r>137 and g>=24 and 20*r>31*g and 5*r>9*v)
   if n>peak:best=i;peak=n
  if peak<62:return -1
  if best in ((2,3) if self.cic else (3,4)):
   count=0
   for y in range(69+best*50,117+best*50,2):
    start=(1280*y+234)*3
    b=rgb[start:start+104*3]
    count+=sum(1 for r,g,v in zip(b[0::3],b[1::3],b[2::3]) if r>137 and g>=24 and 20*r>31*g and 5*r>9*v)
   self.edit=count>=70
  return best
 def add(self,row):
  if len(self.queue)>=self.queue.maxlen:raise ValueError('左栏操作过快')
  self.queue.append(row);self.error=''
 def stop(self):
  self.queue.clear();self.step=None;self.expires=0.
  if self.down:
   self.down=False;self.rt.key(8,0)
 def tick(self,now,visible):
  if not visible:
   if self.queue or self.down:self.stop()
   return
  if now<self.due:return
  if self.down:
   self.down=False;self.rt.key(8,0)
   self.due=now+.21
   return
  if not self.queue:return
  if not self.expires:self.expires=now+1.12
  if now>=self.expires:
   self.skipped+=1;self.error='未定位到该按钮，请等原车左栏显示后再点'
   self.stop();return
  current=self.find();target=self.queue[0]
  self.due=now+.05
  if current==target:
   self.queue.popleft();self.step=None;self.expires=0.
   self.rt.key(8,1);self.pressed+=1;self.down=True;self.due=now+.085
  elif self.edit and self.step is None:
   # An orange numeric popover consumes rotary input. Complete that
   # edit first so a tap on a different icon never changes the value.
   self.rt.key(8,1);self.down=True;self.due=now+.085
  elif current>=0 and self.step is None:
   self.rt.rotor(target-current)
   self.step=current;self.due=now+.11
 def status(self):
  return dict(queued=len(self.queue),ok=self.pressed,missed=self.skipped,error=self.error)
