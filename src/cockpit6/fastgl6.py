"""G30/F90 render-process accelerators. The instruction stream, programs,
textures, blend state, geometry and requested draw order remain authoritative.
The caches are local to the running context and never contain saved frames.
"""
from pathlib import Path
import hashlib,sys,os,struct,mmap
from collections import OrderedDict

VERSIONS={
    'vivgl.py':'37f462de7c51dcb7d617ad59982319bd0a7bf9532391853124bf853deaa081ff',
    'vivrender.py':'103b5a86ccc74e86e346fe299d261f186ea6ff72324d085022c2a2bf209676e0',
    'liverender.py':'337c4674fa13dee5ff8d6ce2652877dae8a0ac3908f9a7e2aa5d0faf33eab67a'}
STREAM='2e76e856862c781106a4d96402aa60db198e8bd3e8ce878f7e1a7476826c1997'

def candidate(argv,path):
    if os.name!='nt' or os.environ.get('IDEMU_GL6_CACHE','1')!='1':return False
    if len(argv)<6 or argv[1]!='-B' or argv[3]!='render':return False
    try:
        if Path(argv[2]).resolve()!=path.resolve() or path.name!='g_stream.py':return False
        if hashlib.sha256(path.read_bytes()).hexdigest()!=STREAM:return False
        p=Path(argv[5])
        return p.name=='liverender.py' and all(hashlib.sha256((p.parent/f).read_bytes()).hexdigest()==v for f,v in VERSIONS.items())
    except (OSError,ValueError):return False

def meter():
    s=os.environ.get('IDEMU_KI6_COUNTS','')
    if len(s)==32 and all(c in '0123456789abcdef' for c in s):
        try:
            b=mmap.mmap(-1,20480,tagname='Local\\IDEmu-KSS6-'+s)
            if b[:4]==b'CAN6':return b
            b.close()
        except OSError:pass

def install(gl):
    # Code, state and buffers are changed by a single reader of the original
    # ordered GPU stream. Never cache a draw or memoize a framebuffer.
    base=gl.GlGpu
    if getattr(base,'_cache6',False):return
    class Cached(base):
        _cache6=True
        def __init__(self,opt):
            self._programs6=OrderedDict()
            self._meshes6=OrderedDict()
            self._held6=0
            self._stats6=[0]*5
            self._census6=meter()
            self._pcs6=None
            self._reads6=None
            self._ver6=None
            super().__init__(opt)
        def shader(self,pc):
            # A call may reach a subroutine outside the normal 512 slots.
            # Decline to cache such a program, even if the entry itself fits.
            if self._pcs6 is not None and not 0<=pc<512:self._pcs6=False
            return super().shader(pc)
        def program(self,vs,ve,ps,pe,ins,outs,out):
            stats=self._stats6
            stats[0]+=1
            if not stats[0]%128 and self._census6:
                struct.pack_into('<5I',self._census6,32,*(x&0xffffffff for x in stats))
            if self._ver6!=self.codever:
                self._words6=self.st[0x3000:0x3800].tobytes()
                self._ver6=self.codever
            key=(vs,ve,ps,pe,tuple(ins),tuple(outs),out,self._words6)
            cache=self._programs6
            result=cache.get(key)
            if result is not None:
                cache.move_to_end(key)
                stats[1]+=1
                return result
            self._pcs6=True
            try:
                result=super().program(vs,ve,ps,pe,ins,outs,out)
                if self._pcs6 and result is not None:
                    cache[key]=result
                    if len(cache)>192:cache.popitem(False)
                return result
            finally:self._pcs6=None
        def read(self,address,n):
            value=super().read(address,n)
            if self._reads6 is not None:
                self._reads6.append((address,n,value))
            return value
        def geometry(self,w):
            # Only bytes and registers used by the pinned vertex decoder.
            # Interleaved data and overlapping GPU ranges use the same reader
            # on a cache hit as on a miss. Changes invalidate before the draw.
            regs=self.st[0x180:0x210].tobytes()
            key=(tuple(w),regs)
            cache=self._meshes6
            last=cache.get(key)
            if last is not None:
                reads,geo,sz=last
                if all(self.read(a,n)==data for a,n,data in reads):
                    cache.move_to_end(key)
                    self._stats6[2]+=1
                    return geo
                self._held6-=sz
                del cache[key]
            reads=self._reads6=[]
            try:geo=super().geometry(w)
            finally:self._reads6=None
            if geo is not None and reads and all(type(data) is bytes for _,_,data in reads):
                sz=geo[1].nbytes+geo[2].nbytes+sum(len(data) for _,_,data in reads)
                if sz<192*1024:
                    cache[key]=(reads,geo,sz)
                    self._held6+=sz
                    while len(cache)>192 or self._held6>3*1024*1024:
                        self._held6-=cache.popitem(False)[1][2]
            self._stats6[3]=self._held6//1024
            self._stats6[4]=len(self._programs6)
            return geo
    gl.GlGpu=Cached

# The MID and HIGH clusters use packed RGB with flipped rows. A writer
# consumes its view synchronously before reusing its own scratch surface.
import threading
NATIVE_RGB=((720,1920,3),(480,1280,3))
_scratch=threading.local()
def payload(name, rgb, w, h):
    import numpy as np
    shape = (h,w,3)
    if (name != 'cluster' or shape not in NATIVE_RGB or type(rgb) is not np.ndarray
            or rgb.dtype != np.uint8 or rgb.shape != shape):
        return np.ascontiguousarray(rgb).tobytes()
    if rgb.flags.c_contiguous:
        return memoryview(rgb).cast('B')
    if rgb.strides != (-3*w,3,1):
        return np.ascontiguousarray(rgb).tobytes()
    buf = getattr(_scratch,'cluster',None)
    if buf is None or buf.shape != shape:
        buf = _scratch.cluster = np.empty(shape, dtype=np.uint8)
    np.copyto(buf, rgb, casting='no')
    return memoryview(buf).cast('B')


def main():
    path=Path(__file__).resolve().parent.parent/'idrive_link'
    sys.path.insert(0,str(path))
    import g_stream
    if sys.argv[1]!='render':raise ValueError('renderer arguments')
    pipe=sys.argv[2]
    sys.argv=sys.argv[3:]
    script=Path(sys.argv[0])
    sys.path.insert(0,str(script.parent))
    try:
        import vivgl
        install(vivgl)
    except (SystemExit,ImportError,AttributeError,OSError):
        # Keep the launcher's existing software fallback.
        pass
    g_stream.render(pipe,script,publish_rgb=payload)
if __name__=='__main__':main()
