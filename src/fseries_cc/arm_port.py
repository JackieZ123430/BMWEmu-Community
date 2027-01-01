"""Read only the ELF32 load segments and dynamic imports needed by QNX AudioProcess."""
import collections,hashlib,struct,re,sys
from pathlib import Path as P
D=P(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def assets(n):return {p.name:p.read_bytes()for p in (D/('jac-'+n)).glob('*.wav')}
class Obj:
 def __init__(self,n):
    self.b=b=(D/('jac-'+n)/'0a-AudioProcess').read_bytes()
    if b[:6]!=b'\x7fELF\x01\x01' or b[18]!=40:raise ValueError('ARM ELF')
    self.seg=[]
    self.dyn={}
    for j in range(struct.unpack_from('<H',b,44)[0]):
        k,o,a,_,z,s,f,t=struct.unpack_from('<8I',b,struct.unpack_from('<I',b,28)[0]+32*j)
        if k==1:self.seg.append((a,o,z,s,f))
        elif k==2:
            names={2:'DT_PLTRELSZ',5:'DT_STRTAB',6:'DT_SYMTAB',23:'DT_JMPREL'}
            for tag,val in struct.iter_unpack('<II',b[o:o+z]):
                if tag in names:self.dyn[names[tag]]=val
 def rd(self,p,l):
    for a,o,z,_,_ in self.seg:
        if a<=p<a+z:return self.b[p-a+o:p-a+o+l]
    return b''
 def word(self,p):return int.from_bytes(self.rd(p,4),'little')
 def string(self,p,n=90):
    s=self.rd(p,n).split(b'\0')[0]
    return s.decode('ascii') if len(s)>=3 and re.fullmatch(rb'[\x20-\x7e\r\n\t]+',s) else ''
