# Generated from the matching adapter in build_id5.py
"""Local Jab API boundary. Execute the original CPJingleDevCtrl/CPJingleProcessor code."""
from .cpu import *
class Audio(CPU):
 def __init__(self,n='id5',debug=False):
    super().__init__(Obj(n),debug)
    self.env=n
    self.obj=self.malloc(0x2000)
    self.event=self.malloc(0x100)
    self.most=[]
    self.qnx={}
    # Host-side ports and shell services, outside the emulated controller.
    def report(_,fmt,v,w):
        fmt=self.x.string(fmt,224)
        self.log.append([fmt]+[self.x.string(t) or t for t in self.args(9)[2:2+fmt.count('%')]])
        return 0
    for p in (0x11c264,0x11c338,0x11c428):self.hook(p,report)
    def trap(line,unit,*_):raise RuntimeError('factory assertion %s:%d'%(self.x.string(unit),line))
    self.hook(0x1178fc,trap)
    self.hook(0x10e8f0,self.malloc)
    self.hook(0x10ddd0,self.release)
    for p in (0x12eed0,0x31cf00,0x33da40,0x3e3860,0x13c308,0x13c45c,
              0x28a5d8,0x28bd48,0x13c8c4,0x1df314,0x13d448,0x28a7c8,0x28a720,0x28abcc,0x1df0b0,0x1def54,0x1b90b0,0x288c30,
              0x3c8424,0x317d80,0x3c821c,0x3747c4,0x3742f4,0x3742ec,0x1172c8):
        self.hook(p)
    # No coding service connected. Let initCodingValues use both factory defaults.
    self.hook(0x1e055c,0)
    self.hook(0x1e0ba8,0xfb)
    self.hook(0x1e0e8c,6)
    self.hook(0x1e04e0,0)
    self.hook(0x28a870,self.proxy)
    self.hook(0x33dbc4)
    self.hook(0x33ee40)
    def notify(base,*_):
        self.most.append(['notification',self.get(base+4,1),self.get(base+0x31,1),self.args(5)[1:]])
        return 1
    self.hook(0x33f1c8,notify)
 def proxy(self,owner,inst,*_):
    p=self.malloc(0x4000);self.put(p+4,0xE0,1);self.put(p+0x31,inst,1)
    for off,ty in ((0x2c18,1),(0x2d70,3),(0x2d88,1),(0x2da0,3),(0x2db8,3),(0x2dd0,1),(0x2de8,1)):
        h=self.malloc(32);self.put(h,ty);self.put(h+4,0xffff if ty==3 else 0xff);self.put(p+off+12,h)
    return p
 def begin(self):
    self.call(0x28ae1c,self.obj)
    self.put(self.event+0x18,11)
    self.call(0x2898d4,self.obj,self.event)
 def feed(self,request):
    p=self.get(self.obj+0xa48)
    self.put(p+0x2c18+16,request,1)
    self.put(self.event+0x18,1)
    self.put(self.event+0x1e,0x722,2)
    self.call(0x2898d4,self.obj,self.event)
