"""Passive reassembly of the two instrument TCP streams for link diagnostics."""
import collections, time
class Stream6:
    def __init__(self):
        self.n=None
        self.b=bytearray()
        self.ooo={}
        self.duplicates=self.restarts=self.gaps=self.bad=0
        self.total=0
        self.started=0
        self.waiting=0
    def read(self,seq,flags,data):
        if flags&2:
            self.n=(seq+1)&0xffffffff
            self.b.clear()
            self.ooo.clear()
            self.waiting=0
            self.restarts+=1
            seq=self.n
        if self.n is None:self.n=seq
        if not data:return b''
        if len(self.ooo)>64:self.ooo.clear()
        out=bytearray()
        while data:
            delta=((seq-self.n+0x80000000)&0xffffffff)-0x80000000
            if delta>0:
                self.gaps+=1
                self.ooo[seq]=data
                break
            if delta<0:
                self.duplicates+=1
                data=data[-delta:]
            if data:
                self.b.extend(data)
                self.n=(self.n+len(data))&0xffffffff
                self.total+=len(data)
            seq=self.n
            data=self.ooo.pop(seq,None)
        while len(self.b)>=16:
            size=int.from_bytes(self.b[4:8],'big')+8
            if size<16 or size>2097152 or self.b[12]!=1:
                self.bad+=1
                self.b.clear()
                self.waiting=0
                break
            self.waiting=size
            if len(self.b)<size:break
            out.extend(self.b[:size])
            del self.b[:size]
            self.waiting=0
        return bytes(out)
    def report(self):
        return {'received':self.total,'buffer':len(self.b),'size':self.waiting,'reopen':max(0,self.restarts-1),
                'dup':self.duplicates,'gap':self.gaps,'invalid':self.bad}
