"""Connected Jingle ECU. Inputs and outputs are MOST frames. No CC identifier is an audio input."""
from .jac_gate import Audio
from .arm_port import *
from .speaker import Out
class Runtime(Audio):
 def __init__(self,n='id4',win=False,emit=None,debug=False,online=True):
    assert n=='id4'
    super().__init__(n,debug)
    assert sha(self.x.b)=='5b23848c9e8408bc8fec4c563397eba92069685d8d1132f574de11e18934224f'
    self.samples=assets(n)
    self.clock=0;self.timers={};self.owners={};self.out=Out(win,emit);self.events=[]
    self.queue=collections.deque()
    self.dr=self.malloc(0x300);self.wp=self.malloc(0x300);self.live=False
    self.put(0x4eefbc,0x4e2278) # QNX empty string singleton
    self.put(0x4fdd90,2)        # ARM ldrex/strex CPU feature
    # libc, TLS, event ports.
    for p,h in ((0x125b50,0x10001),(0x104aa4,0),(0x10e98c,self.malloc),(0x408dbc,self.malloc(4)),
                (0x3f9e4c,self.release),(0x3f9e50,self.malloc),(0x1052b4,self.malloc),(0x104ac0,self.release)):
        self.hook(p,h)
    self.hook(self.x.word(0x497660+12),lambda p,*_:self.post(p))
    self.hook(0x131fcc,self.timer_init)
    self.hook(0x131cb4,self.cancel)
    self.hook(0x131d30,self.arm)
    self.call(0x34b0c8,0x4fb8dc)
    self.call(0x3077a4)
    self.call(0x3bfd54)
    self.hook(0x30f030)
    self.hook(0x30e5e8)
    self.ports=[]
    for inst in range(2):
        b=self.malloc(0x4000)
        self.put(b+4,0xe0,1);self.put(b+0x31,inst,1)
        self.call(0x3b92c4,b+0x2af0)
        self.call(0x3b9ad0,b+0x2c48)
        self.ports.append(b)
    self.hook(0x27eeb0,lambda r,i,*_: self.ports[i])
    self.hook(0x310420,self.transmit)
    self.hook(0x35cadc,self.dr)
    self.hook(0x3ac980,self.wp)
    self.hook(0x35ca30,lambda *args:self.qnx.setdefault('register',[]).append(args) or 0)
    for p,k in ((0x35c904,3),(0x35c874,4),(0x35c7e4,6)):
        self.hook(p,lambda x,y,z,w,c=k:self.post(('audio',y,z,c,w)))
    self.hook(0x3ac830,lambda x,y,z,w:self.post(('setup',self.get(z),self.get(z+4,2),self.get(w),self.get(w+4,2),self.args(5)[4])))
    self.hook(0x3ac8e0,lambda x,y,z,w:self.post(('command',self.get(z))))
    self.call(0x260ba8,0x4f570c,0x474547)
    self.index=self.malloc(256);label=self.malloc(32);key=self.malloc(32)
    self.set(key,b'WPGong\x00')
    self.call(0x10d9d8,label,key)
    self.call(0x2613d4,self.index)
    assert self.call(0x2628e8,0,0,label,self.index)==1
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
    v=self.get(self.obj+0xe0)
    for j in range(v,self.get(self.obj+0xe4),4):
        self.call(0x282c84,self.get(j)+0x3c,self.event)
    self.live=True;self.drain()
 def wave_event(self,typ,op,value=None):
    self.put(self.event+32,typ);self.put(self.event+28,op)
    if value is not None:self.put(self.wp+0x6c,value)
    self.call(0x281fe0,self.obj+0xec,self.event)
 def drain(self):
    for _ in range(256):
        if not self.queue:return
        e=self.queue.popleft()
        if type(e)==int:
            slot=self.get(e)
            self.call({0x497660:0x27de0c,0x497be0:0x27de48}[slot],self.obj,e)
            self.release(e);continue
        self.events.append((self.clock,*e))
        if e[0]=='audio':
            _,who,src,attribute,sink=e
            if not self.out.ready or not self.live or sink!=1:raise RuntimeError('no speaker sink')
            if not any(z[2]==src for z in self.qnx.get('register',())):raise RuntimeError('unregistered source')
            self.put(self.event+32,0x80000000+attribute);self.put(self.event+40,0x80000000+attribute)
            self.put(self.event+0x50,src);self.put(self.dr+0x9c,self.event)
            self.call(0x282c84,who,self.event)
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
    if (fb,inst,fn,op)!=(0xe0,0,0x722,0xc) or len(payload)!=1:return
    assert self.get(self.obj+0xa40)==self.ports[inst]
    self.events.append((self.clock,'rx',fn,op,payload.hex()))
    self.feed(payload[0]);self.drain()
 def close(self):
    self.out.close()
    self.player.drop()
