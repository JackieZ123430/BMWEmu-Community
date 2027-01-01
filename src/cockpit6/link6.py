"""Local BMWEmu display connector. A writer owns each slot. No sockets or paths from the UI."""
import json, mmap, struct, time, os, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LENGTH = 12 * 1024 * 1024
COMMAND = 0
STATE = 32768
CAN = 65536
BOARD6=98304
RX6=114688
TX6=122880
FRAMES = {'cluster': 131072, 'hud': 8*1024*1024}
LIMIT = {'cluster': FRAMES['hud']-FRAMES['cluster']-64, 'hud': 10*1024*1024-FRAMES['hud']-64}
# uint32 sequence, width, height, format, monotonic creation time, source number
HDR = struct.Struct('<IIIIdQ')
def fresh_name():
    return 'Local\\IDEmu_K6_'+secrets.token_hex(16)
def config():
    return json.loads((ROOT/'sources.json').read_text('utf-8'))

# The 32 bytes between the normal header and the pixels are reserved by
# both readers and writers. Alternate two committed records so readers
# can still retrieve the last one while the next slot is being prepared.
_VISIBLE_212=struct.Struct('<IIII')
def _slot212(pos,seq):
    return pos+32+((seq&2)<<3)
def _visible212(mem,pos,seq):
    tag,packed,count,last=_VISIBLE_212.unpack_from(mem,_slot212(pos,seq))
    return (count,last) if tag==0x52474232 and packed==seq and seq else (0,0)
def _new_rgb212(w,pos,width,height,fmt,data):
    seq,ow,oh,ofmt,_,_=HDR.unpack_from(w.mem,pos)
    count,last=_visible212(w.mem,pos,seq)
    if not seq or seq&1 or not last or (width,height,fmt)!=(ow,oh,ofmt):
        return count+1,0
    import ctypes as C
    if not hasattr(w,'_diff212'):
        try:
            fn=C.CDLL(str(ROOT/'rgbdelta212.dll')).different
            fn.argtypes=[C.c_void_p,C.c_void_p,C.c_size_t,C.c_uint]
            fn.restype=C.c_int
        except (OSError,AttributeError):fn=None
        w._diff212=fn
    if w._diff212:
        source=data
        if not isinstance(data,bytes):
            try:source=C.byref(C.c_char.from_buffer(data))
            except (BufferError,TypeError):source=bytes(data)
        diff=w._diff212(C.byref(C.c_char.from_buffer(w.mem,pos+64)),source,len(data),fmt)
    else:
        # Exact portable path. BO03 stores XBGR, byte zero is padding.
        prev=w.mem[pos+64:pos+64+len(data)]
        raw=bytes(data)
        diff=prev!=raw and (fmt==3 or any(prev[k::4]!=raw[k::4]for k in (1,2,3)))
    return (count+1,0) if diff else (count,last)

class Wire:
    def __init__(self, tag):
        if not tag.startswith('Local\\IDEmu_K6_') or not tag[15:].isalnum():
            raise ValueError('local display name')
        self.mem=mmap.mmap(-1,LENGTH,tagname=tag)
        self.tag=tag
        self.seq={}
        self._images6={}
        self.wake=None
        if os.name=='nt':
            # The producer and the command consumer open the same auto-reset
            # event. No polling boost, no machine-wide timer resolution change.
            import ctypes as C
            from ctypes import wintypes as T
            a=C.WinDLL('kernel32',use_last_error=True)
            a.CreateEventW.argtypes=[C.c_void_p,T.BOOL,T.BOOL,T.LPCWSTR]
            a.CreateEventW.restype=T.HANDLE
            a.WaitForSingleObject.argtypes=[T.HANDLE,T.DWORD]
            a.WaitForSingleObject.restype=T.DWORD
            a.SetEvent.argtypes=a.CloseHandle.argtypes=[T.HANDLE]
            self.kernel=a
            self.wake=a.CreateEventW(None,False,False,tag+'_command')
    def wait_control(self,ms=25):
        if self.wake and self.kernel.WaitForSingleObject(self.wake,ms) in (0,258):return
        time.sleep(ms/1000)
    def close(self):
        if self.wake:
            self.kernel.CloseHandle(self.wake)
            self.wake=None
        self.mem.close()
    def begin(self,addr):
        seq=(self.seq.get(addr,0)+2) & 0xfffffffe or 2
        self.seq[addr]=seq
        struct.pack_into('<I',self.mem,addr,seq-1)
        return seq
    def publish(self,pos,item):
        raw=json.dumps(item,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
        if len(raw)>(16376 if pos==BOARD6 else 32000): raise ValueError('State exceeds the connector limit')
        seq=self.begin(pos)
        struct.pack_into('<I',self.mem,pos+4,len(raw))
        self.mem[pos+8:pos+8+len(raw)]=raw
        struct.pack_into('<I',self.mem,pos,seq)
        if pos==COMMAND and self.wake:self.kernel.SetEvent(self.wake)
    def get(self,pos):
        for _ in range(4):
            seq,n=struct.unpack_from('<II',self.mem,pos)
            if not seq or n==0:return {}
            if seq&1 or n>32000:continue
            raw=self.mem[pos+8:pos+8+n]
            if seq==struct.unpack_from('<I',self.mem,pos)[0]:
                return json.loads(raw)
        return {}
    def can(self,ident,data):
        if not 0<=ident<2048 or len(data)>8:raise ValueError('CAN')
        pos=CAN+16*ident
        seq=self.begin(pos)
        struct.pack_into('<I8s',self.mem,pos+4,len(data),data)
        struct.pack_into('<I',self.mem,pos,seq)
    def frame(self,display,width,height,fmt,data,n=0):
        if width<=0 or height<=0 or fmt not in (3,4) or len(data)!=width*height*fmt or len(data)>LIMIT[display]:
            raise ValueError((display,width,height,fmt,len(data)))
        pos=FRAMES[display]
        count212,last212=_new_rgb212(self,pos,width,height,fmt,data)
        # One naturally aligned sequence word, separate from all metadata.
        # pack_into() on the entire header can transiently set it to zero.
        import ctypes as C
        seq=(self.seq.get(pos,0)+2)&0xfffffffe or 2
        self.seq[pos]=seq
        publish220=C.c_uint32.from_buffer(self.mem,pos)
        publish220.value=seq-1
        struct.pack_into('<IIIdQ',self.mem,pos+4,width,height,fmt,time.monotonic(),n)
        self.mem[pos+64:pos+64+len(data)]=data
        _VISIBLE_212.pack_into(self.mem,_slot212(pos,seq),0x52474232,seq,count212&0xffffffff,last212 or seq)
        publish220.value=seq
        del publish220
    def info(self,display):
        pos=FRAMES[display];m=self.mem
        # A frame can be in flight for several milliseconds under load. The
        # heartbeat must refer only to complete frames, with its original age.
        for _ in range(3):
            seq=struct.unpack_from('<I',m,pos)[0]
            if seq&1:break
            header=HDR.unpack_from(m,pos)
            count,last=_visible212(m,pos,seq)
            if seq==header[0]==struct.unpack_from('<I',m,pos)[0]:
                keep=(header,count,last)
                self.__dict__.setdefault('_seen220',{})[display]=keep
                break
        else:seq=1
        if seq&1:
            keep=getattr(self,'_seen220',{}).get(display)
            if keep is None:
                # First observation coincides with a write. The previous
                # committed RGB slot is valid even when its timestamp is not.
                for _ in range(4):
                    seq=struct.unpack_from('<I',m,pos)[0]
                    count,last=_visible212(m,pos,seq&~1)
                    if seq==struct.unpack_from('<I',m,pos)[0]:break
                keep=((seq&~1,0,0,0,0,0),count,last)
        (seq,w,h,c,stamp,n),count,last=keep
        fields={'visible':count,'visibleSeq':last} if last else {}
        return dict(**fields,seq=seq,width=w,height=h,fmt=c,age=round(max(0,time.monotonic()-stamp),2) if stamp else None,source=n)
    def fetch(self,display,since=0):
        m=self.mem; pos=FRAMES[display]
        for _ in range(4):
            seq,w,h,c,stamp,n=HDR.unpack_from(m,pos)
            if not seq or seq==since:return
            if (seq&1) or c not in (3,4) or not (0<w*h*c<=LIMIT[display]):continue
            data=m[pos+64:pos+64+w*h*c]
            if struct.unpack_from('<I',m,pos)[0]==seq:
                return seq,w,h,c,data
    def buses(self):
        # Native FR controller mailbox read and transmit counters.
        def read(pos):
            counters=struct.unpack_from('<2048I',self.mem,pos)
            return {f'{ident:03X}':n for ident,n in enumerate(counters) if n}
        return read(RX6),read(TX6)
    def image_reuse(self,display,since=0):
        # Called only with the frame cache lock held, until JPEG output has
        # finished. Each display has its own private RGB destination.
        from PIL import Image
        pos=FRAMES[display];m=self.mem
        for _ in range(3):
            seq,w,h,c,_,_=HDR.unpack_from(m,pos)
            if not seq or seq==since:return
            if seq&1 or c not in (3,4) or not 0<w*h*c<=LIMIT[display]:continue
            _,last212=_visible212(m,pos,seq)
            if last212 and last212==since:
                if seq==struct.unpack_from('<I',m,pos)[0]:return
                continue
            im=self._images6.get(display)
            if im is None or im.size!=(w,h):
                im=Image.new('RGB',(w,h))
                self._images6[display]=im
            with memoryview(m)[pos+64:pos+64+w*h*c] as pixels:
                im.frombytes(pixels,'raw','RGB' if c==3 else 'XBGR',0,1)
            if seq==struct.unpack_from('<I',m,pos)[0]:return last212 or seq,im
    def image(self,display,since=0):
        from PIL import Image
        f=self.fetch(display,since)
        if not f:return
        seq,w,h,c,raw=f
        if c==3:im=Image.frombytes('RGB',(w,h),raw)
        else:
            # Native BO03 video RAM is RGBA as a 32 bit little-endian word.
            im=Image.frombytes('RGB',(w,h),raw,'raw','XBGR',0,1)
        return seq,im
