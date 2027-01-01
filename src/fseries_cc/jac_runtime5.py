# Generated from the matching adapter in build_id5.py
"""Connected Jingle ECU. Inputs and outputs are MOST frames. No CC identifier is an audio input."""
from .jac_gate5 import Audio
from .arm_port import *
from .speaker import Out
class Runtime(Audio):
 def __init__(self,n='id5',win=False,emit=None,debug=False,online=True):
    assert n=='id5'
    super().__init__(n,debug)
    assert sha(self.x.b)=='bc1a5bb78f62acb59fd29114fcf05da5693975a796f0e9a52e42837125e1b8df'
    self.samples=assets(n)
    self.clock=0;self.timers={};self.owners={};self.out=Out(win,emit);self.events=[]
    self.queue=collections.deque()
    self.dr=self.malloc(0x300);self.wp=self.malloc(0x300);self.live=False
    self.put(0x4fe3ac,0x4e6f4c) # QNX empty string singleton
    from .libq import bind;bind(self)        # ARM ldrex/strex CPU feature
    # libc, TLS, event ports.
    for p,h in ((0x12f140,0x10001),(0x10ddc0,0),(0x118520,self.malloc),
                (0x10e9a4,self.malloc),(0x10eb68,self.release)):
        self.hook(p,h)
    self.hook(self.x.word(0x49bf50+12),lambda p,*_:self.post(p))
    self.hook(0x13c8c4,self.timer_init)
    self.hook(0x13c5ac,self.cancel)
    self.hook(0x13c628,self.arm)
    self.hook(0x2f1674);self.hook(0x2f169c)
    self.call(0x31ee7c)
    self.call(0x3e20f8)
    self.hook(0x326708)
    self.hook(0x325cc0)
    self.ports=[]
    for inst in range(2):
        b=self.malloc(0x4000)
        self.put(b+4,0xE0,1);self.put(b+0x31,inst,1)
        self.call(0x3d4f2c,b+0x2af0)
        self.call(0x3d5738,b+0x2c48)
        self.ports.append(b)
    self.hook(0x28a870,lambda r,i,*_: self.ports[i])
    self.hook(0x327af8,self.transmit)
    self.hook(0x3742f4,self.dr)
    self.hook(0x3c821c,self.wp)
    self.hook(0x374248,lambda *args:self.qnx.setdefault('register',[]).append(args) or 0)
    for p,k in ((0x37411c,3),(0x37408c,4),(0x373ffc,6)):
        self.hook(p,lambda x,y,z,w,c=k:self.post(('audio',y,z,c,w)))
    self.hook(0x3c80cc,lambda x,y,z,w:self.post(('setup',self.get(z),self.get(z+4,2),self.get(w),self.get(w+4,2),self.args(5)[4])))
    self.hook(0x3c817c,lambda x,y,z,w:self.post(('command',self.get(z))))
    self.call(0x26a304,0x505e20,0x479077)
    self.index=self.malloc(256);label=self.malloc(32);key=self.malloc(32)
    self.set(key,b'WPGong\x00')
    self.call(0x1175d4,label,key)
    self.call(0x26a400,self.index)
    assert self.call(0x26b8a0,0,0,label,self.index)==1
    from .a2i import Port
    self.player=Port(self)
    self.begin()
    self.drain()
    if online:self.connect()
 def post(self,e):self.queue.append(e);return 0
 def transmit(self,p,op,*_):
    # Use the six original typed MOST fields written by the receipt routine.
    fields=[]
    for i in range(6):
        q=p+0x128+24*i;ty=self.get(self.get(q+12))
        assert self.get(q+8)&4
        fields.append(self.get(q+20).to_bytes({1:1,3:2}[ty],'big'))
    self.most.append(['send',self.get(p+0x12,2),op,b''.join(fields).hex()])
    return 1
 def timer_init(self,p,owner,*_):self.owners[p]=owner;return p
 def cancel(self,p,*_):self.timers.pop(p,None);return 0
 def arm(self,p,ms,reset,_):
    assert p in self.owners
    self.timers[p]=self.clock+ms
    self.events.append((self.clock,'timer',p,ms));return 0
 def tick(self,ms):
    self.clock=ms
    if self.out.poll(ms):
        self.wave_event(0xc0000000,0x202,3)
        self.drain()
    for p,due in list(self.timers.items()):
        if due<=ms and self.timers.get(p)==due:
            del self.timers[p]
            owner=self.owners[p];self.put(self.event+24,p)
            slot=self.get(self.get(owner)+8)
            self.events.append((ms,'timeout',p,slot))
            self.call(slot,owner,self.event)
            self.drain()
 def connect(self):
    # Report availability only after the output device can accept real PCM.
    self.out.open(1,44100,2)
    self.put(self.dr+0x94,2);self.put(self.dr+0x80,1,1)
    self.put(self.event+32,0xc0000000)
    v=self.get(self.obj+0xe8)
    for j in range(v,self.get(self.obj+0xec),4):
        self.call(0x28ec2c,self.get(j)+0x3c,self.event)
    self.live=True;self.drain()
 def wave_event(self,typ,op,value=None):
    self.put(self.event+32,typ);self.put(self.event+28,op)
    if value is not None:self.put(self.wp+0x6c,value)
    self.call(0x28df88,self.obj+0xf4,self.event)
 def drain(self):
    for _ in range(256):
        if not self.queue:return
        e=self.queue.popleft()
        if type(e)==int:
            slot=self.get(e)
            self.call({0x49bf50:0x289448,0x49c4d0:0x289484}[slot],self.obj,e)
            self.release(e);continue
        self.events.append((self.clock,*e))
        if e[0]=='audio':
            _,who,src,attribute,sink=e
            if not self.out.ready or not self.live or sink!=1:raise RuntimeError('no speaker sink')
            if not any(z[2]==src for z in self.qnx.get('register',())):raise RuntimeError('unregistered source')
            self.put(self.event+32,0x80000000+attribute);self.put(self.event+40,0x80000000+attribute)
            self.put(self.event+0x50,src);self.put(self.dr+0x9c,self.event)
            self.call(0x28ec2c,who,self.event)
        elif e[0]=='setup':
            rc=self.player.setup(self.out,*e[1:])
            self.wave_event(0x80000001,0x201 if rc else 0x200)
        elif e[0]=='command':
            command=e[1]
            if command==0:self.out.start()
            elif command==1:self.out.end()
            else:raise RuntimeError('unsupported WavePlayer command')
            self.wave_event(0x80000000,0x200)
            if not getattr(self.out,'pending',False):self.wave_event(0xc0000000,0x202,5 if self.out.t0 is not None else 3)
    raise RuntimeError('IPC overrun')
 def receive(self,fb,inst,fn,op,payload):
    if (fb,inst,fn,op)!=(0xE0,0,0x722,0xc) or len(payload)!=1:return
    assert self.get(self.obj+0xa48)==self.ports[inst]
    self.events.append((self.clock,'rx',fn,op,payload.hex()))
    self.feed(payload[0]);self.drain()
 def close(self):
    self.out.close()
    self.player.drop()
