"""Local Jab API boundary. Execute the original CPJingleDevCtrl/CPJingleProcessor code."""
from .cpu import *
class Audio(CPU):
 def __init__(self,n='id4',debug=False):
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
    for p in (0x112618,0x1126ec,0x1127dc):self.hook(p,report)
    def trap(line,unit,*_):raise RuntimeError('factory assertion %s:%d'%(self.x.string(unit),line))
    self.hook(0x10dd00,trap)
    self.hook(0x105200,self.malloc)
    self.hook(0x104ab4,self.release)
    for p in (0x1258e0,0x305828,0x326368,0x3c13a4,0x131a10,0x131b64,
              0x27ed68,0x27fde0,0x131fcc,0x1cda80,0x132b50,0x1cd7bc,0x1cd81c,0x1cd734,0x1a83c8,0x27d728,
              0x3acb88,0x3006e0,0x3ac980,0x35cfac,0x35cadc,0x35cad4,0x10d6cc):
        self.hook(p)
    # No coding service connected. Let initCodingValues use both factory defaults.
    self.hook(0x1ce9c4,0)
    self.hook(0x1cee98,0xfb)
    self.hook(0x1cee1c,6)
    self.hook(0x1ce850,0)
    self.hook(0x27eeb0,self.proxy)
    self.hook(0x3264ec)
    self.hook(0x327768)
    def notify(base,*_):
        self.most.append(['notification',self.get(base+4,1),self.get(base+0x31,1),self.args(5)[1:]])
        return 1
    self.hook(0x327af0,notify)
 def proxy(self,owner,inst,*_):
    p=self.malloc(0x4000);self.put(p+4,0xe0,1);self.put(p+0x31,inst,1)
    for off,ty in ((0x2c18,1),(0x2d70,3),(0x2d88,1),(0x2da0,3),(0x2db8,3),(0x2dd0,1),(0x2de8,1)):
        h=self.malloc(32);self.put(h,ty);self.put(h+4,0xffff if ty==3 else 0xff);self.put(p+off+12,h)
    return p
 def begin(self):
    self.call(0x27f22c,self.obj)
    self.put(self.event+0x18,11)
    self.call(0x27e108,self.obj,self.event)
 def feed(self,request):
    p=self.get(self.obj+0xa40)
    self.put(p+0x2c18+16,request,1)
    self.put(self.event+0x18,1)
    self.put(self.event+0x1e,0x722,2)
    self.call(0x27e108,self.obj,self.event)
