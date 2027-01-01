"""Host peripherals for the SH-4 JingleDevCtrl. The only request input here is MOST E0.722."""
from .sh_board import Board
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
class Cic(Board):
 def __init__(self,debug=False):
    super().__init__((HERE/'CIC/CicHighEceUsaRoot').read_bytes(),debug)
    self.obj=self.malloc(0x2000);self.ki=self.malloc(0x5800)
    self.ev=self.malloc(0x300);self.dr=self.malloc(0x400);self.wp=self.malloc(0x6000)
    self.others=self.malloc(0x800);self.most=[];self.log=[];self.events=[]
    self.put(self.ki+16,0xe0,1);self.put(self.ki+84,0,1)
    self.queue=[];self.clock=0;self.timers={};self.owners={}
    self.put(0x84b73cc,0x84aaad4) # QNX empty string
    self.amreg=set()
    self.operations={}
    self.put(self.others+28,0xf0000100);self.hook(0xf0000100,1)
    self.fields(self.ki+0x3fdc,0x18c,(1,),'read')
    self.fields(self.ki+0x4198,0x18c,(3,1,3,3,1,1),'send')
    self.fields(self.wp+0x1bb8,0x1bc,(1,3,3,1),'setup')
    self.fields(self.wp+0x1dd4,0x1bc,(1,),'command')
    for p in (0x8074464,0x8074524,0x8047300,0x8074538,0x807454c):self.hook(p,self.malloc)
    for p in (0x8074198,0x8074588,0x8046c8c,0x80741e8,0x8074574):self.hook(p,self.release)
    for p in (0x8046378,0x8047a54):self.hook(p,lambda dst,src,n,*_:self.write(dst,self.read(src,n))or dst)
    self.hook(0x8047178,lambda p,x,n,*_:self.write(p,bytes([x&255])*n)or p)
    self.hook(0x80479e4,lambda p,*_:len(self.string(p,512)))
    for p in (0x8070150,0x80700fc,0x806b200,0x8063360,0x80a4340,0x807c530,0x806d288,
              0x8270064,0x8270e00,0x81c9d9c,0x80cb4a4,0x80ca9fc,0x806c2e8,
              0x808b4c0):self.hook(p)
    for p in (0x82d5518,0x82d6050,0x81685ac,0x82d5eac,0x82d5e70):self.hook(p,0)
    for p in (0x8070740,0x807067c,0x8074d84):self.hook(p,self.report)
    for p in (0x8074cd8,0x807c050):self.hook(p,self.error)
    self.hook(0x81c6e80,self.ki);self.hook(0x80e15d0,self.others)
    self.hook(0x81f9958,self.wp);self.hook(0x80ca97c,self.dr)
    self.hook(0x82711dc,self.subscribe)
    self.hook(0x806fefc);self.hook(0x806c6d4)
    self.hook(0x80705b8,self.report)
    self.hook(0x80caa74,lambda _,src,x,y:self.amreg.add(self.get(src)) or 0)
    self.hook(0x8048118,lambda p,*_:self.post(p))
    for addr,attr in ((0x80caad4,0),(0x80cab54,1),(0x80cab14,3)):
        self.hook(addr,lambda dr,src,sink,_,k=attr:self.post(('am',src-28,self.get(src),self.get(sink),k)))
    self.hook(0x826eede,self.transmit)
    self.hook(0x808b3dc,self.timer)
    self.hook(0x808b570,self.arm)
    self.hook(0x808b4c0,self.cancel)
    self.hook(0x82060ac,0) # optional text file test playback, no test script on this bench
 def timer(self,p,who,*_):
    self.write(p,bytes(16));self.put(p,who)
    self.owners[p]=who;return 0
 def arm(self,p,ms,*_):
    if p not in self.owners:raise ValueError('timer owner')
    self.timers[p]=self.clock+ms;self.events.append((self.clock,'timer',p,ms));return 0
 def cancel(self,p,*_):self.timers.pop(p,None);return 0
 def wave_map(self):
    # Run the vendor's WavePlayer directory constructor against a host map.
    # Record every key/value pair at std::map::insert, including absent files.
    result={}
    def insert(root,key,node,*_):
        result[self.get(key,1)]=(self.string(self.get(node+12)),self.get(node+8),self.get(node+32))
        return 1
    current=self.hooks.copy()
    try:
        for pc in (0x81d86fc,0x806e378,0x80623a4,0x80583a0,0x80719d8,0x80498b0):self.hook(pc)
        self.hook(0x806ec40,lambda p,s,*_:self.put(p,s) or p)
        self.hook(0x804807c,lambda p,s,*_:self.put(p,self.get(s)) or p)
        self.hook(0x820d654,insert)
        dst=self.malloc(0x90)
        self.call(0x820d690,dst)
        self.release(dst)
        return result
    finally:self.hooks=current
 def error(self,n,p,q,_):raise RuntimeError('CIC assertion %s:%d %s'%(self.string(p),n,self.string(q)))
 def report(self,_,fmt,x,y):
    if not self.debug:return 0
    s=self.string(fmt,320)
    args=self.args(s.count('%')+2)[2:]
    self.log.append([s]+[self.string(z)or z for z in args])
    return 0
 def subscribe(self,p,*_):
    self.most.append(['notification',self.get(p+16,1),self.get(p+84,1),self.args(5)[1:]])
    return 1
 def fields(self,p,offset,kinds,service):
    self.operations[p]=(service,offset,len(kinds))
    self.put(p+0x160,len(kinds))
    self.put(p+0x164,self.malloc(8))
    for j,k in enumerate(kinds):
        q=p+offset+j*24
        ref=self.malloc(32);self.put(ref+4,k);self.put(ref+8,65535)
        self.put(q+12,ref);self.put(q,self.others)
 def post(self,x):self.queue.append(x);return 0
 def transmit(self,p,*_):
    service,offset,count=self.operations[p]
    fields=[]
    for j in range(count):
        q=p+offset+j*24;kind=self.get(self.get(q+12)+4)
        n={1:1,3:2}[kind]
        fields.append(self.get(q+20,n).to_bytes(n,'big'))
    if service=='send':self.most.append(['send',0x723,0,b''.join(fields).hex()])
    else:self.post((service,*[int.from_bytes(x,'big')for x in fields]))
    return 1
 def init(self):
    self.call(0x820a470,1,0xffff) # C++ static initialization of the request object
    self.call(0x82036fc,self.obj)
 def connect(self):
    self.put(self.ev+20,11);self.put(self.ev+24,0xe000,2)
    self.call(0x82082d8,self.obj+0xc8,self.ev)
    self.put(self.dr+0xdc,2);self.put(self.dr+100,1)
    self.put(self.ev+28,0xc0000005)
    for j in range(self.get(self.obj+188)):
        proc=self.get(self.get(self.obj+196)+4*j)
        self.call(0x820921c,proc+56,self.ev)
    self.call(0x8202e74,self.obj,self.ev)
 def feed(self,x):
    self.put(self.ev+20,1);self.put(self.ev+24,0xe000,2);self.put(self.ev+26,0x722,2)
    self.put(self.ki+0x3fdc+0x18c+0x10,x,1)
    self.call(0x8202e74,self.obj,self.ev)
