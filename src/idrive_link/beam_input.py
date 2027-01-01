"""Read only the locally installed BeamNG 4444 / 4446 telemetry feed. No transmit or UDP port sharing."""
from __future__ import annotations
import ctypes as c
from pathlib import Path
import os,struct,math,socket

# Little endian. 680 = current BMW_CAN.lua, 665 = legacy packed BetterCan.
FMT={'665': {'bmwProtocolRevision': ['B', 197],
         'cruiseControlActive': ['B', 49],
         'cruiseControlTarget': ['f', 50],
         'doorFL': ['B', 16],
         'doorRL': ['B', 18],
         'doorRR': ['B', 19],
         'driveMode': ['B', 73],
         'engineRunning': ['B', 15],
         'fog': ['B', 40],
         'fuel': ['f', 54],
         'gearIndex': ['B', 13],
         'gearLetter': ['c', 12],
         'hazard': ['B', 43],
         'highBeam': ['B', 38],
         'hoodOpen': ['B', 21],
         'ignition': ['B', 14],
         'lowBeam': ['B', 39],
         'oilTemp': ['f', 62],
         'parkingBrake': ['B', 22],
         'pdc28Magic': ['I', 473],
         'pdc28Revision': ['I', 477],
         'rpm': ['f', 8],
         'signalL': ['B', 41],
         'signalR': ['B', 42],
         'speedKmh': ['f', 4],
         'throttleInput': ['B', 70],
         'time': ['I', 0],
         'trunkOpen': ['B', 20],
         'waterTemp': ['f', 58]},
 '680': {'bmwProtocolRevision': ['B', 204],
         'cruiseControlActive': ['B', 49],
         'cruiseControlTarget': ['f', 52],
         'doorFL': ['B', 16],
         'doorRL': ['B', 18],
         'doorRR': ['B', 19],
         'driveMode': ['B', 75],
         'engineRunning': ['B', 15],
         'fog': ['B', 40],
         'fuel': ['f', 56],
         'gearIndex': ['B', 13],
         'gearLetter': ['c', 12],
         'hazard': ['B', 43],
         'highBeam': ['B', 38],
         'hoodOpen': ['B', 21],
         'ignition': ['B', 14],
         'lowBeam': ['B', 39],
         'oilTemp': ['f', 64],
         'parkingBrake': ['B', 22],
         'pdc28Magic': ['I', 488],
         'pdc28Revision': ['I', 492],
         'rpm': ['f', 8],
         'signalL': ['B', 41],
         'signalR': ['B', 42],
         'speedKmh': ['f', 4],
         'steeringDeg': ['f', 260],
         'throttleInput': ['B', 72],
         'time': ['I', 0],
         'trunkOpen': ['B', 20],
         'waterTemp': ['f', 60]}}
FORMATS={int(length):[(name,struct.Struct('<'+kind),off)for name,(kind,off) in fields.items()] for length,fields in FMT.items()}
def decode(data):
    fields=FORMATS.get(len(data))
    if not fields:return
    # Check the version and marker in this mod's PDC28 extension before interpreting it.
    offs=FMT[str(len(data))]
    if data[offs['bmwProtocolRevision'][1]]!=1 or struct.unpack_from('<I',data,offs['pdc28Magic'][1])[0]!=0x38324450:return
    record={n:s.unpack_from(data,i)[0] for n,s,i in fields}
    if record['pdc28Revision']!=1:return
    if record['gearLetter'] not in (b'P',b'R',b'N',b'D',b'S',b'M',b'E'):return
    if record['ignition']>3 or record['engineRunning']>1:return
    if record['gearIndex']>24 and not (record['gearLetter']==b'R' and record['gearIndex']==255):return
    if not (-400<=record['speedKmh']<1200 and 0<=record['rpm']<=40000 and -1<=record['fuel']<=110):return
    if any(isinstance(x,float) and not math.isfinite(x) for x in record.values()):return
    record['gearLetter']=record['gearLetter'].decode('ascii')
    return record
class Header(c.Structure):
    _fields_=[('sec',c.c_long),('usec',c.c_long),('length',c.c_uint),('wire',c.c_uint)]
class Filter(c.Structure):
    _fields_=[('count',c.c_uint),('code',c.c_void_p)]
class GameInput:
    """Scoped to 127.0.0.1 port 4444 / 4446. No configurable interfaces, remote capture, stored packets or send path."""
    def __init__(self):
        self.handle=None;self.dll=None;self.sockets=[];self.cursor=0
    def __enter__(self):
        self.transport='Npcap'
        try:
            if os.name=='nt':return self._open_loopback()
        except OSError:
            self.__exit__()
        return self._open_udp()
    def _open_udp(self):
        # Bind exclusively and only on IPv4 loopback. Never steal a game's occupied port.
        for port in (4446,4444):
            sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            try:
                if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
                sock.bind(('127.0.0.1',port));sock.setblocking(False)
                self.sockets.append((sock,port))
            except OSError:sock.close()
        if not self.sockets:raise OSError('本机 4444 和 4446 都不可用，请检查端口占用或 Npcap 回环组件')
        self.transport='UDP '+', '.join(str(p) for _,p in self.sockets)
        return self
    def _open_loopback(self):
        p=Path(os.environ['SystemRoot'])/'System32/Npcap'
        if not (p/'wpcap.dll').is_file():raise OSError('未找到本机 Npcap 回环组件')
        with os.add_dll_directory(str(p)):
            self.dll=lib=c.CDLL(str(p/'wpcap.dll'))
        def setup(name,ret,*args):
            fn=getattr(lib,'pcap_'+name);fn.restype=ret;fn.argtypes=args;return fn
        h=c.c_void_p;num=c.c_int;cs=c.c_char_p
        setup('close',None,h)
        setup('create',h,cs,cs)
        for attr in ('set_snaplen','set_immediate_mode','set_timeout','set_promisc'):
            setup(attr,num,h,num)
        setup('activate',num,h);setup('datalink',num,h);setup('setnonblock',num,h,num,cs)
        setup('compile',num,h,c.POINTER(Filter),cs,num,c.c_uint)
        setup('setfilter',num,h,c.POINTER(Filter));setup('freecode',None,c.POINTER(Filter))
        setup('next_ex',num,h,c.POINTER(c.POINTER(Header)),c.POINTER(c.c_void_p))
        err=c.create_string_buffer(256)
        port=self.handle=lib.pcap_create(b'\\Device\\NPF_Loopback',err)
        if not port:raise OSError('本机游戏回环不可用')
        try:
            if any(fn(port,v)<0 for fn,v in ((lib.pcap_set_snaplen,800),(lib.pcap_set_promisc,0),
                    (lib.pcap_set_timeout,32),(lib.pcap_set_immediate_mode,1))) or lib.pcap_activate(port)<0:
                raise OSError('本机回环未启用或当前用户不可用')
            self.header={0:4,1:14,12:0,101:0,108:4}.get(lib.pcap_datalink(port))
            if self.header is None:raise OSError('不支持当前回环格式')
            b=Filter()
            # Payload sizes and extension signature are fixed by the installed game protocol.
            sig=b'ip and src host 127.0.0.1 and dst host 127.0.0.1 and (udp dst port 4444 or udp dst port 4446) and ((udp[4:2]=688 and udp[496:4]=0x50443238) or (udp[4:2]=673 and udp[481:4]=0x50443238))'
            if lib.pcap_compile(port,c.byref(b),sig,1,0xffffffff)<0:raise OSError('无法筛选本机游戏数据')
            try:
                if lib.pcap_setfilter(port,c.byref(b))<0:raise OSError('本机游戏筛选未生效')
            finally:lib.pcap_freecode(c.byref(b))
            if lib.pcap_setnonblock(port,1,err)<0:raise OSError('本机游戏异步接收不可用')
            return self
        except BaseException:
            self.__exit__();raise
    def read(self):
        if self.sockets:
            for i in range(len(self.sockets)):
                sock,self.port=self.sockets[self.cursor]
                self.cursor=(self.cursor+1)%len(self.sockets)
                try:packet,peer=sock.recvfrom(65535)
                except (BlockingIOError,ConnectionResetError):continue
                if peer[0]=='127.0.0.1':return packet
            return
        h=c.POINTER(Header)();data=c.c_void_p()
        status=self.dll.pcap_next_ex(self.handle,c.byref(h),c.byref(data))
        if status==0:return
        if status<0:raise OSError('游戏回环连接中断')
        offset=self.header
        length=h.contents.length
        if not (offset+28<=length<=800):return b''
        ip=c.string_at(data.value+offset,length-offset)
        if ip[0]>>4!=4 or ip[9]!=17 or ip[12:20]!=b'\x7f\0\0\1'*2:return b''
        off=(ip[0]&15)*4
        if off<20 or off+8>len(ip):return b''
        dst,n=struct.unpack_from('!HH',ip,off+2)
        if dst in (4444,4446) and n-8 in FORMATS and len(ip)>=off+n:
            self.port=dst
            return ip[off+8:off+n]
        return b''
    def __exit__(self,*a):
        for sock,_ in self.sockets:sock.close()
        self.sockets.clear()
        if self.handle:self.dll.pcap_close(self.handle);self.handle=None
