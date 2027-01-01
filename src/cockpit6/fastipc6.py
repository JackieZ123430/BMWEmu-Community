"""Optional Windows BO03 exchange using the existing session's private tag."""
from pathlib import Path
import ctypes as C
import os
class Exchange:
    def __init__(self,lib,conn,tag,reader=None):
        self.lib=lib
        self.conn=conn
        self.fd=conn.fileno()
        self.rx=C.c_void_p()
        self.length=C.c_uint32()
        self.stream=reader
        self.draining=False
        self.data=b''
        self.pos=0
        self.ctx=None
        if not 0<=self.fd<2**31:
            raise OSError('IPC socket is outside the original FR range')
        # These validations are all before the map is claimed.
        self.call=lib.f6_exchange
        self.call.restype=C.c_int
        self.call.argtypes=[C.c_void_p, C.c_size_t, C.c_char_p, C.c_uint32, C.POINTER(C.c_void_p), C.POINTER(C.c_uint32)]
        lib.f6_close.restype=None
        lib.f6_close.argtypes=[C.c_void_p,C.c_int]
        lib.f6_open.restype=C.c_void_p
        lib.f6_open.argtypes=[C.c_char_p,C.c_int]
        self.tick_fn=getattr(lib,'f6_time_exchange',None)
        if self.tick_fn is not None:
            self.tick_fn.restype=C.c_int64
            self.tick_fn.argtypes=[C.c_void_p,C.c_size_t,C.c_uint32,C.POINTER(C.c_void_p),C.POINTER(C.c_uint32)]
        self.ctx=lib.f6_open(tag.encode('ascii'),0)
        if not self.ctx:raise OSError('fast transport unavailable')
    def sendall(self,b):
        if self.pos!=len(self.data) or len(b)>0xffffffff:
            raise RuntimeError('6WB unconsumed bytes or oversized IPC message')
        if self.draining:return self.conn.sendall(b)
        if self.call(self.ctx,self.fd,b,len(b),self.rx,self.length):
            raise RuntimeError('6WB exchange stopped. A partially sent step must not be replayed.')
        self._accept(b)
    def time_step(self,step):
        # An empty outgoing T does not imply an empty incoming packet.
        if self.draining or self.tick_fn is None:
            self.sendall(b'T'+step.to_bytes(4,'big'))
            return None
        if not 0<=step<=0xffffffff or self.pos!=len(self.data):
            raise RuntimeError('6WB invalid stamp or unconsumed packet')
        stamp=self.tick_fn(self.ctx,self.fd,step,self.rx,self.length)
        if stamp>=0:return stamp
        if stamp!=-2:raise RuntimeError('6WB step terminated before peer confirmation')
        self._accept(b'T'+step.to_bytes(4,'big'))
        return None
    def _accept(self,b):
        self.data=C.string_at(self.rx,self.length.value)
        self.pos=0
        if len(self.data)<5 or len(b)<5 or self.data[-5:]!=b[-5:]:
            self.draining=True
            if self.stream is None:self.stream=self.conn.makefile('rb')
            self.lib.f6_close(self.ctx,0)
            self.ctx=None
    def read(self,n):
        pos=self.pos
        if self.draining and pos==len(self.data):return self.stream.read(n)
        if n<0 or pos+n>len(self.data):raise RuntimeError('6WB incomplete IPC input')
        self.pos=pos+n
        return self.data[pos:self.pos]
    def close(self):
        if self.ctx:
            self.lib.f6_close(self.ctx,1)
            self.ctx=None
    def __del__(self):
        if getattr(self,'ctx',None):self.close()
def prepare(sock,reader,lag):
    if lag or os.environ.get('IDEMU_F6_IPC')!='shared':return None
    try:
        dll=C.CDLL(str(Path(__file__).resolve().with_suffix('.dll')))
        return Exchange(dll,sock,os.environ['ID6_CAN_MAPPING'],reader)
    except (KeyError,AttributeError,OSError,UnicodeError,ValueError):
        return None
