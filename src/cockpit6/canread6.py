"""One private read-only view of KSS CAN peripheral telemetry per dashboard.
Only two counts per standard ID cross the boundary. No CAN payloads are copied.
"""
import mmap, os, struct, uuid

class KssCounts:
    def __init__(self):
        self.name=uuid.uuid4().hex
        # Two short, single-writer mirrors outside the controller counters.
        # The original processors can still open the first 20 KiB alone.
        size=20480+2*65536  # SPI6
        self.buf=mmap.mmap(-1,size,tagname='Local\\IDEmu-KSS6-'+self.name)
        self.buf[:4]=b'CAN6'
        struct.pack_into('<I',self.buf,8,size)
    def close(self):
        if self.buf:
            self.buf.close()
            self.buf=None
    def read(self):
        if not self.buf or self.buf[4:8]!=b'\1\0\0\0':return {}
        def sample(off):
            return {format(i,'03X'):count for i,count in enumerate(struct.unpack_from('<2048I',self.buf,off)) if count}
        gl=dict(zip(('drawCalls','programHits','geometryHits','meshKB','programs'),struct.unpack_from('<5I',self.buf,32)))
        return dict(mailbox=True,accepted=sample(4096),rx=sample(12288),gl=gl)
