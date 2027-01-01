"""Import adapter for the dynamically linked QNX build. No vehicle decisions."""
from .cpu import *
def bind(c):
    m=c.x.dyn
    def cstr(p):
        r=c.read(p,64)
        while 0 not in r:
            if len(r)>4096:raise ValueError(p)
            r+=c.read(p+len(r),64)
        return r.split(b'\0')[0]
    def copy(p,q,l,w):
        if l:c.set(p,c.read(q,l))
        return p
    def compare(a,b):return int(a>b)-int(a<b)
    def atom(p,n,*_,d=1):
        v=c.get(p);c.put(p,v+n*d);return v
    def fail(name):
        def unmapped(p,q,r,s):raise RuntimeError(('QNX import',name,hex(c.r(14))))
        return unmapped
    errno=c.malloc(16)
    funcs={'memcpy':copy,'memmove':copy,'malloc':c.malloc,'free':c.release,'__get_errno_ptr':lambda *args:errno,
     'calloc':lambda n,z,*_:c.malloc(n*z),'strlen':lambda p,*_:len(cstr(p)),
     'strcmp':lambda p,q,*_:compare(cstr(p),cstr(q)),'strncmp':lambda p,q,n,_:compare(cstr(p)[:n],cstr(q)[:n]),
     'memset':lambda p,q,l,_:c.set(p,bytes([q&255])*l) or p,
     'memcmp':lambda p,q,l,_:compare(c.read(p,l),c.read(q,l)),
     'strcpy':lambda p,q,*_:c.set(p,cstr(q)+b'\0') or p,
     'strncpy':lambda p,q,l,_:c.set(p,cstr(q)[:l].ljust(l,b'\0'))or p,
     'atomic_add_value':atom,'atomic_sub_value':lambda *args:atom(*args,d=-1)}
    funcs.update(atomic_add=atom,atomic_sub=funcs['atomic_sub_value'])
    port=0x13100000;c.m.mem_map(port,0x1000,u.UC_PROT_EXEC|u.UC_PROT_READ)
    for i in range(0,m['DT_PLTRELSZ'],8):
        got,ind=struct.unpack('<II',c.x.rd(m['DT_JMPREL']+i,8))
        name=c.x.string(m['DT_STRTAB']+c.x.word(m['DT_SYMTAB']+(ind>>8)*16))
        c.put(got,port+i);c.hook(port+i,funcs.get(name,fail(name)))
