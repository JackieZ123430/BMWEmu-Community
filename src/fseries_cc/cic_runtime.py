"""CIC High, stock SH-4 controller on local QNX event and WavePlayer ports."""
from .cic_gate import Cic,HERE
import hashlib
from .speaker import Out
class Runtime(Cic):
 def __init__(self,debug=False,win=False,emit=None,online=True):
    super().__init__(debug)
    if hashlib.sha256(self.b).hexdigest()!='cec9f93fdb8a4728cf8bf9b2e1b1a744c4bc37febbc3e6c6b130a843cd79b76f':raise ValueError('CIC SH-4 release')
    self.waves=self.wave_map()
    self.out=Out(win,emit);self.live=False
    self.init();self.drain()
    if online:self.connect()
 def connect(self):
    self.out.open(1,22050,2)
    self.live=True;super().connect();self.drain()
 def receive(self,fb,inst,fn,op,payload):
    if (fb,inst,fn,op)!=(224,0,0x722,12) or len(payload)!=1:return
    self.events.append((self.clock,'rx',fn,op,payload.hex()))
    self.feed(payload[0]);self.drain()
 def wave_status(self,value):
    self.put(self.ev+20,1);self.put(self.ev+26,0x201,2)
    self.put(self.wp+0x1dd4+0x1bc+16,value,1)
    self.call(0x82082d8,self.obj+0xc8,self.ev)
 def tick(self,ms):
    self.clock=ms
    if self.out.poll(ms):
        self.wave_status(0);self.drain()
    for p,due in list(self.timers.items()):
        if due<=ms and self.timers.get(p)==due:
            del self.timers[p]
            owner=self.owners[p];self.put(self.ev+20,p)
            slot=self.get(self.get(owner)+8)
            self.events.append((ms,'timeout',p,slot))
            self.call(slot,owner,self.ev);self.drain()
 def drain(self):
    for _ in range(256):
        if not self.queue:return
        e=self.queue.pop(0)
        if type(e)==int:
            handler={0x8443a64:0x8202f64,0x84434e8:0x8202ee8}[self.get(e)]
            self.call(handler,self.obj,e);self.release(e)
            continue
        self.events.append((self.clock,*e))
        if e[0]=='am':
            _,who,src,sink,op=e
            if not self.out.ready or not self.live or src not in self.amreg or sink!=0:raise RuntimeError('no CIC speaker')
            self.put(self.dr+0xec,2);self.put(self.dr+0x108,src);self.put(self.ev+28,0x80000000+op)
            self.call(0x820921c,who,self.ev)
        elif e[0]=='setup':
            _,index,repeats,vol,sink=e
            path,msec,rate=self.waves[index]
            if not path.startswith('/usr/wave/') or '/' in path[10:]:raise ValueError('CIC WavePlayer path')
            b=(HERE/'CIC'/path[10:]).read_bytes()
            self.out.configure(path,b,repeats)
            if self.out.fmt[1]!=rate:raise ValueError('CIC WavePlayer format')
        elif e[0]=='command':
            if e[1]==2:self.out.start()
            elif e[1]==0:self.out.end()
            else:raise ValueError('CIC WavePlayer command')
            if not getattr(self.out,'pending',False):self.wave_status(e[1])
        else:raise ValueError('CIC IPC port')
    raise RuntimeError('CIC IPC overrun')
 def close(self):self.out.close()
