"""PCM device with completion from WaveOut. The controller alone decides when to play or stop."""
import ctypes as C
import io,wave,hashlib,time
class Format(C.Structure):
 _pack_=1
 _fields_=[('tag',C.c_uint16),('channels',C.c_uint16),('rate',C.c_uint32),('avg',C.c_uint32),('align',C.c_uint16),('bits',C.c_uint16),('extra',C.c_uint16)]
class Buffer(C.Structure):
 _fields_=[('data',C.c_void_p),('length',C.c_uint32),('recorded',C.c_uint32),('user',C.c_size_t),('flags',C.c_uint32),('loops',C.c_uint32),('next',C.c_void_p),('reserved',C.c_size_t)]
def extract(b):
 with wave.open(io.BytesIO(b))as f:
    c=f.getnchannels();r=f.getframerate();w=f.getsampwidth()
    assert f.getcomptype()=='NONE' and c in (1,2) and w==2
    pcm=f.readframes(f.getnframes())
    assert len(pcm)==c*w*f.getnframes()
    return c,r,w,pcm
class Out:
 def __init__(self,win=False,emit=None):
    self.win=win;self.emit=emit;self.records=[]
    self.handle=C.c_void_p()
    self.dev=C.windll.winmm if win else None
    self.buf=None;self.t0=None;self.ready=False;self.clock=0;self.fmt=None
    self.config=None;self.repeats=0;self.loop=False
    self.router=None;self.headers=[]
 def check(self,fn,*args):
    er=getattr(self.dev,'waveOut'+fn)(*args)
    if er:raise OSError(er,'waveOut'+fn)
 def open(self,channels,rate,w):
    fmt=(channels,rate,w)
    if self.ready and fmt==self.fmt:return
    if self.ready:self.close()
    self.fmt=fmt
    if self.dev:
        step=channels*w; f=Format(1,channels,rate,step*rate,step,w*8,0)
        self.check('Open',C.byref(self.handle),-1,C.byref(f),0,0,0)
    self.ready=True
 def configure(self,path,b,repeats=0):
    # WavePlayer gives the count of additional plays, with 0xffff for "until Stop".
    if type(repeats)!=int or not 0<=repeats<=0xffff:raise ValueError('WavePlayer repeat field')
    # A WavePlayer setup can update RepeatCount on an active sample without
    # a separate Stop/Play. Release the device loop at its next sample boundary.
    if self.t0 is not None and self.config is not None and self.config[0]==path:
        if self.loop and repeats==0:self.break_loop()
    self.repeats=repeats;self.loop=repeats==0xffff
    c,r,w,pcm=extract(b)
    self.open(c,r,w)
    self.config=(path,b,pcm,r*c*w)
 def break_loop(self):
    if self.dev:self.check('BreakLoop',self.handle)
    _,_,pcm,bps=self.config
    period=1000*len(pcm)/bps
    self.length=period*(1+int((self.clock-self.t0)//period))
    self.records[-1]['loopRelease']=self.clock
 def enqueue(self,pcm):
    storage=C.create_string_buffer(pcm)
    h=Buffer(C.addressof(storage),len(pcm),0,0,0,0,None,0)
    self.check('PrepareHeader',self.handle,C.byref(h),C.sizeof(h))
    self.headers.append((storage,h))
    self.check('Write',self.handle,C.byref(h),C.sizeof(h))
 def collect(self):
    while self.headers and self.headers[0][1].flags&1:
        storage,h=self.headers.pop(0)
        self.check('UnprepareHeader',self.handle,C.byref(h),C.sizeof(h))
 def start(self):
    if self.t0 is not None:raise RuntimeError('output busy')
    if self.router:
        self.router.begin(self)
        self.router.sent_at=self.clock
    if not self.ready or not self.config:raise RuntimeError('output not configured')
    path,b,pcm,bps=self.config
    if self.dev and self.router:self.enqueue(pcm)
    elif self.dev:
        self.pcm=C.create_string_buffer(pcm)
        flags=0x0c if self.repeats else 0
        count=0xffffffff if self.loop else self.repeats+1
        self.buf=h=Buffer(C.addressof(self.pcm),len(pcm),0,0,flags,count,None,0)
        self.check('PrepareHeader',self.handle,C.byref(h),C.sizeof(h))
        self.check('Write',self.handle,C.byref(h),C.sizeof(h))
    self.t0=self.clock
    self.length=float('inf') if self.loop else 1000*len(pcm)*(self.repeats+1)/bps
    self.records.append(dict(device='winmm' if self.dev else 'capture',path=path,start=self.t0,bytes=len(pcm),pcm=hashlib.sha256(pcm).hexdigest(),out='pending'))
    self.records[-1].update(repeats=self.repeats)
    if self.emit:self.emit('start',pcm if self.router else b)
 def poll(self,ms):
    self.clock=ms
    if self.t0 is None:return False
    if self.router:
        if self.dev:self.collect()
        for _ in range(64):
            chunk=self.router.pump(ms,100 if self.dev else 0)
            if not chunk:break
            if self.dev:self.enqueue(chunk)
        if not self.router.finished:return False
        if self.dev:
            if self.headers:return False
        elif (ms-self.t0)*self.config[3]<1000*self.router.produced:return False
    elif self.dev:
        if not self.buf.flags&1:return False
    elif ms-self.t0<self.length:return False
    self.end(False)
    return True
 def end(self,reset=True):
    if self.t0 is None:return
    if self.dev:
        if reset:self.check('Reset',self.handle)
        if self.router:self.collect()
        else:
            self.check('UnprepareHeader',self.handle,C.byref(self.buf),C.sizeof(self.buf))
            self.buf=None;self.pcm=None
    if self.router:
        self.router.drop()
        self.records[-1]['a2i']=self.router.metrics()
        self.config=None
    self.records[-1].update(stop=self.clock,out='interrupted' if reset else 'done')
    self.t0=None
    if self.emit:self.emit('stop',None)
 def close(self):
    self.end()
    if self.dev and self.ready:self.check('Close',self.handle)
    self.ready=False
    self.handle=C.c_void_p()
