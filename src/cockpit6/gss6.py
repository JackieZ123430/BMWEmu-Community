"""Read KSS -> display traffic in the original two-processor simulator.
The diagnostic channel is observational. Never use submitted values as feedback.
"""
from pathlib import Path
import time

_REV=bytes(int(format(i,'08b')[::-1],2) for i in range(256))
class DisplayLink:
    def __init__(self,profile):
        self.path=Path(profile['runtime'])/profile['family']/'run'/'link.in'
        self.mid=profile['family']=='g30-mid'
        self.start_ns=time.time_ns()
        self.reset()
    def reset(self):
        self.last=None
        self.records=0
        self.pos=0
        self.seq=-1
        self.part=b''
        self.buffer=bytearray()
        self.values={}
        self.counts={}
        self.frames=0
        self.path_id=None
    def record(self,i,d):
        self.records+=1
        # KSS gear output. Two words are present on HIGH, split across
        # records on MID. Retain the actual first word, including invalid
        # and blank states. No value is derived from a control or 3FD.
        if self.mid and i in (0x1906,0x1907,0x1b7c,0x1c63,0x1c2a,0x1c2b) and len(d) in (1,2):
            key='spi%04X'%i
            self.values[key]=int.from_bytes(d,'little',signed=i in (0x1c2a,0x1c2b))
            self.counts[key]=self.counts.get(key,0)+1
        if self.mid and i==0x1208 and len(d)==2:
            self.values['gearWord']=int.from_bytes(d,'little')
            self.counts['gearWord']=self.counts.get('gearWord',0)+1
        if not self.mid and i==0x18d0 and len(d)==11:
            self.values['gearWord']=int.from_bytes(d[1:3],'big')
            self.counts['gearWord']=self.counts.get('gearWord',0)+1
        if self.mid:
            if i not in (0x190b,0x190c) or len(d)!=2:return
            num=int.from_bytes(d,'little')
            key='v10' if i==0x190b else 'rpm'
        else:
            if i not in (0x1690,0x16a0) or len(d)!=3:return
            num=int.from_bytes(d[1:],'big')
            key='v10' if i==0x1690 else 'rpm'
        self.counts[key]=self.counts.get(key,0)+1
        self.values[key]=num
    def mid_packet(self,b):
        b=b.translate(_REV)
        end=1+(b[0]&127)
        if end>62:return
        j=1
        while j+3<=end:
            size=b[j+2]
            if not size or j+3+size>end:break
            self.record(int.from_bytes(b[j:j+2],'big'),b[j+3:j+3+size])
            j+=3+size
    def high_packet(self,b):
        b=b''.join(b[i:i+4][::-1] for i in range(0,len(b),4))
        if b[2]==self.seq or b[1]>57:return
        self.seq=b[2]
        j=3;end=3+b[1]
        while j+4<=end:
            size=b[j+1]
            if not size or j+4+size>end:break
            if b[j+2]==0x14:self.buffer.extend(b[j+4:j+4+size])
            j+=4+size
        a=self.buffer
        while len(a)>=6:
            pos=a.find(b'\xba\xbe')
            if pos<0:del a[:-1];break
            del a[:pos]
            if len(a)<6:break
            size=int.from_bytes(a[2:4],'big')>>2
            if size>4096:del a[:2];continue
            n=(6+size+4)&~3
            if len(a)<n:break
            self.record(int.from_bytes(a[4:6],'big'),a[6:6+size])
            del a[:n]
    def update(self):
        try:
            st=self.path.stat()
            if st.st_mtime_ns<self.start_ns and self.path_id is None:return {}
            if st.st_size<self.pos or self.path_id not in (None,st.st_ino):self.reset()
            self.path_id=st.st_ino
            if st.st_size>self.pos:
                with self.path.open('rb') as f:
                    f.seek(self.pos);raw=f.read(524288)
                k=raw.rfind(b'\n')+1
                self.pos+=k
                for line in raw[:k].splitlines():
                    if not line.startswith(b'x '):continue
                    if len(line)>64:self.part=b'';continue
                    try:b=bytes.fromhex(line[2:].decode('ascii'))
                    except ValueError:self.part=b'';continue
                    if len(b)!=16:self.part=b'';continue
                    self.part+=b
                    if len(self.part)<64:continue
                    if self.mid:self.mid_packet(self.part)
                    else:self.high_packet(self.part)
                    self.part=b''
                    self.frames+=1;self.last=time.monotonic()
        except OSError:
            pass
        return dict(running=bool(self.last),stamp=self.last,
                    stats=dict(linkFrames=self.frames,records=self.records,**self.values),
                    counts=self.counts.copy())
