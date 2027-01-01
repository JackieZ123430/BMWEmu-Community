"""User-mode ARM ELF execution. An emulated heap, call stack and host peripheral boundaries."""
from .arm_port import *
sys.path.insert(0,str(D/'deps'))
import unicorn as u
from unicorn.arm_const import *
sys.path.remove(str(D/'deps'))
class CPU:
 def __init__(self,obj,debug=False):
    self.x=obj
    self.m=m=u.Uc(u.UC_ARCH_ARM,u.UC_MODE_ARM)
    for addr,off,n,sz,flags in obj.seg:
        start=addr&~0xfff
        end=(addr+sz+0xfff)&~0xfff
        m.mem_map(start,end-start,((flags&4)>>2)|(flags&2)|((flags&1)<<2))
        m.mem_write(addr,obj.b[off:off+n])
    self.brk=0x10000000
    self.free={};self.allocs={}
    self.stack=0x12100000-0x100
    self.stop=0x13000000
    m.mem_map(self.brk,0x2100000,u.UC_PROT_READ|u.UC_PROT_WRITE)
    m.mem_map(self.stop,0x1000,u.UC_PROT_EXEC|u.UC_PROT_READ)
    m.reg_write(UC_ARM_REG_C1_C0_2,m.reg_read(UC_ARM_REG_C1_C0_2)|0xf00000)
    m.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    self.error=None;self.trace=[];self.log=[];self.hooks={}
    self.debug=debug
    def invalid(cpu,kind,a,n,val,_):
        self.error=(kind,hex(a),n,hex(val));return False
    m.hook_add(u.UC_HOOK_MEM_INVALID,invalid)
    self.recent=collections.deque(maxlen=24)
    if debug:
        def trace(cpu,pc,sz,_):self.recent.append('%x'%pc)
        m.hook_add(u.UC_HOOK_BLOCK,trace)
 def malloc(self,z,*_):
    z=(max(z,1)+15)&~15
    if self.free.get(z):p=self.free[z].pop()
    else:p=self.brk;self.brk+=z
    if self.brk>=0x11f00000:raise MemoryError(str(z))
    self.allocs[p]=z
    self.set(p,bytes(z))
    return p
 def release(self,p,*_):
    if p in self.allocs:self.free.setdefault(self.allocs.pop(p),[]).append(p)
    return 0
 def r(self,i):return self.m.reg_read(UC_ARM_REG_R0+i if i<13 else (UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC)[i-13])
 def args(self,count=4):
    sp=self.r(13)
    return [self.r(k)if k<4 else self.get(sp+4*(k-4))for k in range(count)]
 def read(self,p,n):return bytes(self.m.mem_read(p,n))
 def get(self,p,n=4):return int.from_bytes(self.read(p,n),'little')
 def set(self,p,b):self.m.mem_write(p,bytes(b))
 def put(self,p,v,n=4):self.set(p,(v&((1<<(n*8))-1)).to_bytes(n,'little'))
 def hook(self,addr,fn=0,observe=False):
    if addr in self.hooks:self.m.hook_del(self.hooks.pop(addr))
    def callback(cpu,pc,size,_):
        a=self.args()
        if self.debug and self.debug>1:self.trace.append((hex(self.r(14)),hex(addr),[hex(v)for v in a]))
        val=fn(*a) if callable(fn)else fn
        if not observe:
            if val is not None:cpu.reg_write(UC_ARM_REG_R0,val&0xffffffff)
            cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
    self.hooks[addr]=self.m.hook_add(u.UC_HOOK_CODE,callback,None,addr,addr)
 def call(self,start,*args,budget=500000):
    for i in range(13):self.m.reg_write(UC_ARM_REG_R0+i,0)
    self.m.reg_write(UC_ARM_REG_SP,self.stack)
    self.m.reg_write(UC_ARM_REG_LR,self.stop)
    for i,v in enumerate(args):
        if i<4:self.m.reg_write(UC_ARM_REG_R0+i,v)
        else:self.put(self.stack+(i-4)*4,v)
    self.error=None
    try:
        self.m.emu_start(start,self.stop,count=budget)
        if self.m.reg_read(UC_ARM_REG_PC)!=self.stop:raise RuntimeError('budget')
    except Exception as err:
        print('fault',hex(start),'pc',hex(self.m.reg_read(UC_ARM_REG_PC)),'lr',hex(self.m.reg_read(UC_ARM_REG_LR)),self.error,[hex(self.r(i))for i in range(8)],str(err))
        print('recent',' '.join(self.recent))
        print('log',self.log[-3:]);raise
    return self.r(0)
