"""Jacinto AudioProcess, executed in the same ARM domain as CPJingleDevCtrl.
The only audio data crossing the boundary are CHWPlayerIOAmpRouter writes to
a volatile A2I device. POSIX reads are local to the extracted factory filesystem.
"""
import collections,hashlib,io,struct
# Addresses of the same methods in the two original AudioProcess images.
B4={0x26a434:0x26147c,0x3c9754:0x3adeb0,0x3cb294:0x3af87c,0x3ca968:0x3af034,
    0x3cc07c:0x3b0664,0x3cb030:0x3af618,0x3cb060:0x3af648,0x3cb090:0x3af678,
    0x3cb0c0:0x3af6a8,0x3cc42c:0x3b0a14,0x3cc478:0x3b0a60,0x3cc4c4:0x3b0aac,
    0x3cc298:0x3b0880,0x3ca8cc:0x3aef98,0x4d6e30:0x4cfdf8,0x118658:0x10eac4}
def dyn(a):
    if hasattr(a.x,'dyn'):return a.x.dyn
    return {k.entry.d_tag:k.entry.d_val for k in next(a.x.e.iter_segments('PT_DYNAMIC')).iter_tags()}
class Port:
 def __init__(self,a):
    self.a=a
    self.va=B4.__getitem__ if a.env=='id4' else lambda p:p
    self.files={};self.ops=collections.deque(maxlen=80);self.opened=None
    self.shadow=None;self.packets=0;self.produced=0;self.released=0
    self.states=[];self.finished=False;self.running=False
    self.pcm=bytearray()
    if a.env=='id4':
        ports={'stat64':0x40c314,'open':0x3f15d8,'read':0x3f160c,'close':0x3f066c}
        for q in (0x3f874c,0x3f8750,0x3f8760,0x3f88d8):a.hook(q)
    else:
        m=dyn(a);ports={}
        for i in range(0,m['DT_PLTRELSZ'],8):
            got,ind=struct.unpack('<II',a.x.rd(m['DT_JMPREL']+i,8))
            name=a.x.string(m['DT_STRTAB']+a.x.word(m['DT_SYMTAB']+(ind>>8)*16))
            if 'pthread_mutex' in name:a.hook(a.get(got))
            ports[name]=a.get(got)
    for k,f in [('open',self.file_open),('stat64',self.stat),('read',self.file_read),('close',self.file_close)]:
        a.hook(ports[k],f)
    a.hook(self.va(0x118658),a.malloc)
    cfg=a.malloc(0xe0)
    self.call(0x26a434,cfg)
    # A single immutable factory WPGong pool is shared by the wave controller.
    a.set(cfg+0x40,a.read(a.index,0x80))
    self.ctrl=c=a.malloc(0x200)
    a.put(c+0x14,cfg);a.put(c+0x18,1,1)
    a.put(c+0xd0,c)
    a.hook(0x2fae98 if a.env=='id4' else 0x312538,self.callback)
    self.params=a.malloc(40)
    self.hw=h=a.malloc(0x100)
    self.client=dev=a.malloc(0x100)
    self.buf=a.malloc(16384)
    a.put(h,self.va(0x4d6e30));a.put(h+0x38,dev);a.put(h+0x34,2)
    a.put(dev,dev+0x10)
    for slot,fn in [(0x14,self.acquire),(0x18,0),(0x20,0),(0x28,self.write),(0x30,0),(0x34,0)]:
        stub=a.stop+0x80+slot
        a.put(dev+0x10+slot,stub);a.hook(stub,fn)
    a.hook(self.va(0x3cc07c),self.notify)
 def callback(self,ctrl,event,*_):
    if ctrl!=self.ctrl:raise RuntimeError('foreign WavePlayer event')
    self.ops.append((self.a.clock,'WavePlayerCtrl',event))
    return 0
 def call(self,p,*args):return self.a.call(self.va(p),*args)
 def lookup(self,p):
    path=self.a.read(p,160).split(b'\0')[0].decode('ascii')
    if not path.startswith('/data/mm/wave/') or '..' in path:return path,None
    return path,self.a.samples.get(path.rsplit('/',1)[-1])
 def stat(self,p,b,*_):
    path,data=self.lookup(p)
    if data is None:return -1
    self.a.put(b+8,len(data),8)
    return 0
 def file_open(self,p,flags,*_):
    path,data=self.lookup(p)
    if data is None or flags!=0:return -1
    fd=next(i for i in range(3,64) if i not in self.files)
    self.files[fd]=io.BytesIO(data);self.opened=path
    self.ops.append((self.a.clock,'open',path,len(data)))
    return fd
 def file_read(self,fd,p,size,*_):
    if fd not in self.files:return -1
    part=self.files[fd].read(size)
    if part:self.a.set(p,part)
    return len(part)
 def file_close(self,fd,*_):
    if fd not in self.files:return -1
    self.files.pop(fd).close();return 0
 def notify(self,hw,k,error,*_):
    if hw!=self.hw or error:raise RuntimeError(('A2I event',k,error))
    self.states.append(k)
    self.ops.append((self.a.clock,'hw',k,self.produced))
    if k==1:self.finished=True
    return 0
 def acquire(self,dev,dst,length,*_):
    if dev!=self.client or not 0<self.room<=16384:raise ValueError('A2I acquire')
    self.a.put(dst,self.buf);self.a.put(length,self.room)
    return 0
 def write(self,dev,src,size,flags):
    if dev!=self.client or src!=self.buf or size>self.room:raise ValueError('A2I packet')
    chunk=self.a.read(src,size);self.pcm.extend(chunk)
    self.digest.update(chunk);self.packets+=1;self.produced+=size
    return 0
 def drop(self):
    a=self.a
    if self.running and not self.finished:
        a.call(a.get(a.get(self.hw)+0x20),self.hw)
    self.running=False
    w=a.get(self.ctrl+0xc8)
    if w:
        a.put(self.hw+0x8c,0)
        a.call(a.get(a.get(w)+4),w)
        a.put(self.ctrl+0xc8,0)
    self.shadow=None
 def setup(self,out,mode,index,kind,count,pause):
    a=self.a
    # These fields come straight from the guest's DMMWavePlayer request.
    p=self.params
    a.put(p,mode);a.put(p+4,index,2)
    a.put(p+8,kind);a.put(p+12,count,2);a.put(p+16,pause,2)
    if out.t0 is None:self.drop()
    self.ops.append((a.clock,'config',mode,index,kind,count,pause))
    rc=self.call(0x3c9754,self.ctrl,p,p+8,p+16)
    if rc:return rc
    if not a.get(self.ctrl+0xc8) or not self.opened:raise RuntimeError('WavePlayer did not load a sample')
    if out.t0 is None:
        self.shadow=(self.opened,count)
        out.router=self
    else:
        # Reconfiguration operates on the live sound set, including the
        # remaining sample count. Never restart the wave to release a loop.
        was_open=out.loop
        out.repeats=count
        out.loop=self.available()==0xffffffffffffffff
        if was_open and not out.loop:
            out.records[-1]['loopRelease']=a.clock
            self.released=self.available()
            if getattr(out,'stream',None) is not None:out.web.stop_loop(out.stream)
    return 0
 def available(self):
    a=self.a
    n=self.call(0x3ca8cc,a.get(self.ctrl+0xc8))
    return n|(a.r(1)<<32)
 def begin(self,out):
    a=self.a;h=self.hw
    if self.running or not self.shadow:raise RuntimeError('A2I not configured')
    self.running=True;self.states=[];self.finished=False
    self.produced=self.packets=self.released=0;self.digest=hashlib.sha256()
    self.pcm.clear()
    w=a.get(self.ctrl+0xc8)
    # Wave file metadata was parsed by CFileSoundStream, not the host.
    ss=a.get(w+0x10);stream=a.get(ss+0x28)
    size=a.get(stream+8);rate=a.get(stream+12);channels=a.get(ss+0x10);step=a.get(ss+0x24)
    if not (0<size<=2097152 and channels in (1,2) and step==2 and 8000<=rate<=96000):
        raise ValueError(('A2I format',size,channels,step,rate))
    a.put(h+0x50,channels);a.put(h+0x54,step);a.put(h+0x48,1)
    for ptr,conv,offset in [(0x3cb030,0x3cc42c,0x64),(0x3cb060,0x3cc478,0x5c),(0x3cb090,0x3cc4c4,0x6c)]:
        if not self.call(conv,self.call(ptr,w),h+offset):raise ValueError('A2I device format')
    a.put(h+0x58,self.call(0x3cc298,self.call(0x3cb0c0,w)))
    self.call(0x3cb294,h,w)  # preparePlayback -> HWPlayer event
    if self.states!=[0]:raise RuntimeError(('A2I prepare',self.states))
    path,count=self.shadow
    avail=self.available()
    out.loop=avail==0xffffffffffffffff;out.repeats=count
    first=self.pull(size if out.loop else min(avail,2097152))
    if not first:raise RuntimeError('empty A2I frame')
    out.open(channels,rate,step)
    out.config=(path,b'',first,channels*step*rate)
    self.sent_at=None
    self.frame_time=len(first)*1000/out.config[3]
    self.first_size=len(first)
    self.ongoing=not self.finished
 def pull(self,maximum):
    if not self.running:raise RuntimeError('A2I stopped')
    self.pcm.clear()
    while not self.finished and len(self.pcm)<maximum:
        self.room=min(16384,maximum-len(self.pcm))
        last=len(self.pcm)
        again=self.call(0x3ca968,self.hw)  # doPlayback -> A2I_Client_Out_Write
        if not self.finished and (not again or last==len(self.pcm)):raise RuntimeError('A2I stalled')
    data=bytes(self.pcm);self.pcm.clear()
    self.ops.append((self.a.clock,'send',len(data),self.produced,self.finished))
    return data
 def pump(self,ms,lead_ms):
    # Backpressure only. CHWPlayerIOAmpRouter determines all PCM, pauses,
    # repeats and final write flags. No inference from the name or CC-ID.
    if self.finished or self.sent_at is None:return b''
    bps=self.a.out.config[3]
    target=(ms-self.sent_at+lead_ms)*bps//1000
    if self.produced>target:return b''
    return self.pull(32768)
 def metrics(self):
    return dict(driver='CHWPlayerIOAmpRouter',packets=self.packets,bytes=self.produced,
                sha256=self.digest.hexdigest(),events=self.states[:],tailAtRelease=self.released)
