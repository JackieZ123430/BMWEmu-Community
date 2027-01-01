"""Small SH-4 user-mode board for the local CIC executable. No application policy."""
import struct,collections
MASK=0xffffffff
def sx(v,n=32):
 m=1<<(n-1)
 return (v&(m-1))-(v&m)
class Board:
 def __init__(self,b,debug=False):
    self.b=b;self.low=0x8040000
    self.mem=bytearray(0xd00000)
    self.seg=[]
    assert b[:7]==b'\x7fELF\x01\x01\x01' and b[18]==42
    for j in range(struct.unpack_from('<H',b,44)[0]):
        k,o,a,_,n,s,f,t=struct.unpack_from('<8I',b,struct.unpack_from('<I',b,28)[0]+32*j)
        if k==1:
            assert self.low<=a<=self.low+0x600000-s
            self.seg.append((a,a+s))
            self.write(a,b[o:o+n])
    self.brk=self.low+0x620000;self.end=self.low+0xcb0000
    self.r=[0]*16;self.gbr=0;self.t=0;self.macl=0;self.mach=0
    self.hooks={};self.debug=debug;self.history=collections.deque(maxlen=35)
    self.reuse={};self.size={};self.pc=0;self.pr=0
    self.trace=collections.deque(maxlen=45);self.steps=0
    self.guard=0xfffffff0
 def hook(self,p,fn=0):self.hooks[p]=fn
 def idx(self,p,n):
    k=p-self.low
    if k<0 or k+n>len(self.mem):raise ValueError('SH memory %08x (%d) at %08x PR=%08x'%(p,n,self.pc,self.pr))
    return k
 def get(self,p,n=4):
    i=self.idx(p,n)
    if n==1:return self.mem[i]
    return struct.unpack_from('<I'if n==4 else '<H',self.mem,i)[0]
 def put(self,p,x,n=4):
    i=self.idx(p,n)
    if n==1:self.mem[i]=x&255
    else:struct.pack_into('<I'if n==4 else '<H',self.mem,i,x&(MASK if n==4 else 65535))
 def read(self,p,n):
    i=self.idx(p,n);return bytes(self.mem[i:i+n])
 def write(self,p,data):
    i=self.idx(p,len(data));self.mem[i:i+len(data)]=data
 def string(self,p,n=153):
    if not self.low<=p<self.low+len(self.mem)-n:return ''
    v=self.read(p,n).split(b'\0')[0]
    return v.decode('ascii') if v and all(t in (9,10,13) or 32<=t<127 for t in v) else ''
 def malloc(self,n,*_):
    k=(max(n,1)+15)&~15
    if self.reuse.get(k):p=self.reuse[k].pop()
    else:
        p=self.brk
        if p+k>self.end-0x10000:raise MemoryError('SH heap: %x'%k)
        self.brk+=k
    self.size[p]=k;self.write(p,bytes(k));return p
 def release(self,p,*_):
    if p in self.size:self.reuse.setdefault(self.size.pop(p),[]).append(p)
    return 0
 def args(self,n=4):
    return self.r[4:4+min(4,n)]+[self.get(self.r[15]+4*j)for j in range(n-4)]
 def call(self,start,*args):
    r=self.r;self.pr=self.guard
    r[15]=self.end-0x100
    for j,x in enumerate(args):
        if j<4:r[j+4]=x&MASK
        else:self.put(r[15]+4*(j-4),x)
    target=None;pc=start
    for _ in range(170000):
        if pc==self.guard:return r[0]
        self.pc=pc;self.steps+=1
        if self.debug:self.history.append(pc)
        if pc in self.hooks:
            h=self.hooks[pc]
            res=h(*r[4:8]) if callable(h)else h
            if res is None:raise RuntimeError('empty SH peripheral at %08x'%pc)
            r[0]=res&MASK;pc=self.pr;continue
        o=self.get(pc,2);j=o>>12;n=o>>8&15;m=o>>4&15;f=o&15;b=o&255;z=o&0xf0ff
        nxt=pc+2 if target is None else target
        target=None
        if j==1:self.put(r[n]+4*f,r[m])
        elif j==5:r[n]=self.get(r[m]+4*f)
        elif j==7:r[n]=(r[n]+sx(b,8))&MASK
        elif j==9:r[n]=sx(self.get(pc+4+b*2,2),16)&MASK
        elif j in (10,11):
            if j==11:
                self.pr=pc+4
                if self.debug:self.trace.append((pc,pc+4+sx(o,12)*2))
            target=pc+4+sx(o,12)*2
        elif j==13:r[n]=self.get(((pc+4)&~3)+4*b)
        elif j==14:r[n]=sx(b,8)&MASK
        elif j==6:
            v=r[m]
            if f in (0,1,2,4,5,6):
                width=1<<(f&3)
                r[n]=sx(self.get(v,width),width*8)&MASK
                if f>=4 and m!=n:r[m]=(v+width)&MASK
            elif f==3:r[n]=v
            elif f==7:r[n]=v^MASK
            elif f==8:r[n]=(v&0xffff0000)|((v&255)<<8)|(v>>8&255)
            elif f==9:r[n]=((v<<16)|(v>>16))&MASK
            elif f==10:
                t=-v-self.t;r[n]=t&MASK;self.t=int(t<0)
            elif f==11:r[n]=(-v)&MASK
            elif f==12:r[n]=v&255
            elif f==13:r[n]=v&65535
            elif f==14:r[n]=sx(v,8)&MASK
            else:r[n]=sx(v,16)&MASK
        elif j==2 and f!=3 and f!=7:
            if f<7:
                width=1<<(f&3)
                if f>=4:r[n]=(r[n]-width)&MASK
                self.put(r[n],r[m],width)
            elif f==8:self.t=int(not(r[n]&r[m]))
            elif f==9:r[n]&=r[m]
            elif f==10:r[n]^=r[m]
            elif f==11:r[n]|=r[m]
            elif f==12:self.t=int(any(((r[n]^r[m])>>(8*i)&255)==0 for i in range(4)))
            elif f==13:r[n]=((r[m]<<16)|(r[n]>>16))&MASK
            elif f==14:self.macl=(r[n]&65535)*(r[m]&65535)
            else:self.macl=(sx(r[n],16)*sx(r[m],16))&MASK
        elif j==3 and f not in (1,4,9):
            x,y=r[n],r[m]
            if f==0:self.t=int(x==y)
            elif f==2:self.t=int(x>=y)
            elif f==3:self.t=int(sx(x)>=sx(y))
            elif f==6:self.t=int(x>y)
            elif f==7:self.t=int(sx(x)>sx(y))
            elif f in (5,13):
                t=x*y if f==5 else sx(x)*sx(y)
                self.macl=t&MASK;self.mach=(t>>32)&MASK
            elif f in (8,10,11):
                t=x-y-(self.t if f==10 else 0);r[n]=t&MASK
                if f==10:self.t=int(t<0)
                if f==11:self.t=int(((x^y)&(t^x))>>31&1)
            else:
                t=x+y+(self.t if f==14 else 0);r[n]=t&MASK
                if f==14:self.t=int(t>MASK)
                if f==15:self.t=int(((x^t)&(y^t))>>31&1)
        elif j==8 and n in (0,1,4,5,8,9,11,13,15):
            if n<8:
                w=1<<(n&1);addr=r[m]+w*f
                if n<4:self.put(addr,r[0],w)
                else:r[0]=sx(self.get(addr,w),w*8)&MASK
            elif n==8:self.t=int(r[0]==(sx(b,8)&MASK))
            elif self.t==int(n in(9,13)):
                dst=pc+4+2*sx(b,8)
                if n<=11:nxt=dst
                else:target=dst
        elif j==12 and n!=3:
            if n==7:r[0]=((pc+4)&~3)+b*4
            elif n<7:
                w=1<<(n&3);p=self.gbr+b*w
                if n<4:self.put(p,r[0],w)
                else:r[0]=sx(self.get(p,w),8*w)&MASK
            else:
                v=r[0]if n<12 else self.get(self.gbr+r[0],1)
                if n&3==0:self.t=int(not (v&b))
                else:
                    v=(0,v&b,v^b,v|b)[n&3]
                    if n<12:r[0]=v
                    else:self.put(self.gbr+r[0],v,1)
        elif j==0 and f in (4,5,6):self.put((r[n]+r[0])&MASK,r[m],1<<(f-4))
        elif j==0 and f in (12,13,14):
            w=1<<(f-12);r[n]=sx(self.get((r[m]+r[0])&MASK,w),8*w)&MASK
        elif j==0 and f==7:self.macl=(r[n]*r[m])&MASK
        elif z in (0x400b,0x402b,0x0003,0x0023):
            target=r[n] if j else (pc+4+r[n])&MASK
            if not b&32:
                self.pr=pc+4
                if self.debug:self.trace.append((pc,target))
        elif z==0x4022:r[n]-=4;self.put(r[n],self.pr)
        elif z==0x4026:self.pr=self.get(r[n]);r[n]+=4
        elif z==0x002a:r[n]=self.pr
        elif z==0x402a:self.pr=r[n]
        elif z==0x001a:r[n]=self.macl
        elif z==0x000a:r[n]=self.mach
        elif z==0x0029:r[n]=self.t
        elif z==0x4010:r[n]=(r[n]-1)&MASK;self.t=int(r[n]==0)
        elif z==0x4011:self.t=int(sx(r[n])>=0)
        elif z==0x4015:self.t=int(sx(r[n])>0)
        elif z in (0x4008,0x4018,0x4028):r[n]=(r[n]<<(2,8,16)[b>>4])&MASK
        elif z in (0x4009,0x4019,0x4029):r[n]>>=(2,8,16)[b>>4]
        elif z in (0x4000,0x4020,0x4004,0x4024):
            t=r[n]>>31;r[n]=(r[n]<<1)&MASK
            if b&4:r[n]|=self.t if b&32 else t
            self.t=t
        elif z in (0x4001,0x4021,0x4005,0x4025):
            t=r[n]&1
            r[n]=(sx(r[n])>>1)&MASK if b==0x21 else r[n]>>1
            if b&4:r[n]|=(self.t if b&32 else t)<<31
            self.t=t
        elif j==4 and f in (12,13):
            if sx(r[m])>=0:r[n]=(r[n]<<(r[m]&31))&MASK
            else:r[n]=((sx(r[n])if f==12 else r[n])>>(((-r[m])&31) or 32))&MASK
        elif o==9:pass
        elif o==11:target=self.pr
        elif o in (8,24):self.t=o>>4
        else:raise ValueError('SH instruction %04x at %08x PR=%08x'%(o,pc,self.pr))
        pc=nxt
    raise RuntimeError('SH execution timeout at %08x'%self.pc)
