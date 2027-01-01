"""Join the emulated QNX IPv4 interface to just one virtual cluster.
The original station (.99) is kept separate. Only virtual VLAN 73 frames
cross this link. No host tunnel adapter, routing or multicast sockets.
"""
import collections,os,queue,runpy,select,socket,struct,sys,threading,time

HU=bytes((160,48,199,119))
KI=bytes((160,48,199,96))
GRP=bytes((239,192,255))
MAC=bytes.fromhex('020000000077')
VLAN=73
REQ=10*1024*1024
INFO=REQ+32768
tag=struct.pack('>HH',0x8100,VLAN)
def accept(p,src,dst):
    return (20<=len(p)<=1500 and p[0]>>4==4 and 20<=4*(p[0]&15)<=len(p)
            and int.from_bytes(p[2:4],'big')==len(p) and p[9] in (1,6,17)
            and p[12:16]==src and (p[16:20]==dst or p[16:19]==GRP))
def frame(p):
    return b'\x7e'+p.replace(b'\x7d',b'\x7d\x5d').replace(b'\x7e',b'\x7d\x5e')+b'\x7e'
def packet(r):
    return r.replace(b'\x7d\x5e',b'\x7e').replace(b'\x7d\x5d',b'\x7d')
def simplify(d,cap=40):
    return dict(collections.Counter(d).most_common(cap))
class Peer:
    def __init__(self,gw,wire):
        self.gw=gw
        self.wire=wire
        self.pending=queue.Queue(maxsize=68)
        self.stat=collections.Counter()
        self.sd=collections.Counter()
        self.data=collections.Counter()
        self.opt6={}
        self.replies6=collections.Counter()
        self.trace=collections.deque(maxlen=14)
        self.find=collections.Counter()
        self.offer=collections.Counter()
        self.oracle={}
        self.tcp6=collections.deque(maxlen=14)
        try:from .stream6 import Stream6
        except ImportError:from stream6 import Stream6
        self.sequence6={'hu':Stream6(),'ki':Stream6()}
        self.pendingHI=0
        self.prev_ki=self.last_ki=self.last_hu=0
        self.interval=collections.deque(maxlen=12)
        self.flows=collections.Counter()
        self.hints={}
        self.live=False
        self.last=-1
        self.tail=b''
        self.lastUpdate=0
        self.mac=None
    def inject(self,b):
        p=self.gw.qemu_port
        if p and 1024<=p<=65535:
            try:
                self.gw.eth.sendto(b,('127.0.0.1',p))
                return True
            except OSError:pass
        self.stat['missed']+=1
        return False
    def from_ki(self,f):
        if len(f)<18 or f[12:14]!=b'\x81\0' or int.from_bytes(f[14:16],'big')&4095!=VLAN:return False
        typ=f[16:18];p=f[18:]
        if typ==b'\x08\x06' and len(p)>=28 and p[:8]==bytes.fromhex('0001080006040001') and p[24:28]==HU and p[14:18]==KI:
            self.mac=f[6:12]
            if self.live and self.inject(self.mac+MAC+tag+typ+p[:6]+b'\0\2'+MAC+HU+p[8:18]):
                self.stat['arp']+=1
            return True
        if typ!=b'\x08\0' or len(p)<20 or p[12:16]!=KI:return False
        p=p[:int.from_bytes(p[2:4],'big')]
        self.mac=f[6:12]
        direct=p[16:20]==HU
        if accept(p,KI,HU) and self.live:
            try:self.pending.put_nowait(p)
            except queue.Full:self.stat['overrun']+=1
        return direct
    def from_hu(self,p):
        if not accept(p,HU,KI):
            self.stat['invalid']+=1
            return
        if p[16:19]==GRP:
            dst=b'\x01\0\x5e'+bytes([p[17]&127])+p[18:20]
        else:dst=self.mac or self.gw.cluster_mac or b'\xff'*6
        if self.inject(dst+MAC+tag+b'\x08\0'+p):
            self.observe(p,'hu')
    def receive(self,b):
        parts=(self.tail+b).split(b'\x7e')
        self.tail=parts.pop()
        if len(self.tail)>3100:self.tail=b''
        for a in parts:
            if a:self.from_hu(packet(a))
    def observe(self,p,d):
        self.stat[d]+=1
        now=time.monotonic()
        self.last=now
        o=(p[0]&15)*4
        if len(p)<o+8 or int.from_bytes(p[6:8],'big')&8191:return
        sp,dp=struct.unpack_from('>HH',p,o)
        if p[9]==6:
            self.stat[d+'Tcp']+=1
            if len(p)<o+20:return
            size=(p[o+12]>>4)*4
            if size<20:return
        elif p[9]==17:size=8
        else:return
        q=p[o+size:]
        pin=dp if d=='hu' or p[16:19]==GRP else sp
        if len(self.flows)<80:
            self.flows['%s:%s:%d'%(d,'udp' if p[9]==17 else 'tcp',pin)]+=1
        if pin==30501 and p[9]==6:
            seq,ack=struct.unpack_from('>II',p,o+4)
            self.tcp6.append([d,p[o+13],seq,ack,len(q),q[:16].hex() if len(q)>=16 and q[:2] in (b'\xb0\x11',b'\xff\xff') else ''])
            q=self.sequence6[d].read(seq,p[o+13],q)
        if min(sp,dp)==0 or len(q)<16:return
        if q[:4]==b'\xff\xff\x81\0' and len(q)>=24 and (sp in (30490,30491) or dp in (30490,30491)):
            self.stat[d+'SD']+=1
            n=min(len(q)-24,int.from_bytes(q[20:24],'big'))
            for j in range(24,24+n-15,16):
                et=q[j];svc=q[j+4:j+6].hex().upper()
                self.sd['%s%02X:%s'%(d,et,svc)]+=1
                if d=='hu' and et==0:self.find[svc]+=1
                if d=='ki' and et==1:
                    self.offer[svc]+=1
                    if svc=='B011':
                        if self.prev_ki:self.interval.append(round(now-self.prev_ki,2))
                        self.prev_ki=now
                if len(self.hints)<60:self.hints['%s%02X:%s'%(d,et,svc)]=q[j+6:j+16].hex()
                if svc in ('B011','B005','B00A') and et in (1,6,7):
                    idx='%s%02X:%s'%(d,et,svc)
                    # SOME/IP service addresses, event group and validity only.
                    # No private contents of any media or navigation event.
                    self.opt6[idx]=[sp,dp,p[19],q[j:j+16].hex(),q[24+n:24+n+56].hex()]
                    if et==7:self.replies6[idx+('+' if any(q[j+9:j+12]) else '-')]+=1
                if et in (6,7):self.stat[d+'Sub']+=1
            return
        for _ in range(12):
            if len(q)<16 or q[12]!=1:break
            size=int.from_bytes(q[4:8],'big')+8
            if size<16 or size>len(q):break
            service,method,client,typ,rc=q[:2].hex().upper(),q[2:4].hex().upper(),q[8:12],q[14],q[15]
            name='%s %s.%s %02X/%02X'%(d,service,method,typ,rc)
            if typ==2 and service in ('B011','B005','B00A'):
                self.opt6['ntf:'+service]=[sp,dp,p[19],method,('TCP' if p[9]==6 else 'UDP')]
            self.data[name]+=1
            self.trace.append(name)
            if typ in (0,1):
                self.stat[d+'Request']+=1
                if typ==0:
                    if len(self.oracle)>255:self.oracle.clear()
                    self.oracle[(d,service,method,client)]=now
            elif typ in (128,129):
                k=('hu' if d=='ki' else 'ki',service,method,client)
                sent=self.oracle.pop(k,None)
                if sent!=None:
                    self.stat[d+('Answer' if rc==0 and typ==128 else 'Error')]+=1
            elif typ==2:self.stat[d+'Event']+=1
            q=q[size:]
    def report(self,force=False):
        now=time.monotonic()
        if not force and now-self.lastUpdate<.35:return
        self.lastUpdate=now
        self.wire.publish(INFO,dict(counters=dict(self.stat),connected=self.live,sd=simplify(self.sd,65),requests=simplify(self.data),
              find=sorted(self.find)[:96],offers=sorted(self.offer)[:96],common=sorted(self.find.keys()&self.offer.keys())[:64],
              tcp6=list(self.tcp6),stream={k:v.report()for k,v in self.sequence6.items()},
              interval=list(self.interval),peak=self.pendingHI,
              lastMsec=[round(1000*(now-x)) if x else None for x in (self.prev_ki,self.last_ki,self.last_hu)],flows=simplify(self.flows,28),hints=dict(self.hints),
              options=dict(self.opt6),subscriptions=dict(self.replies6),trace=list(self.trace),age=None if self.last<0 else round(1000*(now-self.last))))
    def start(self):
        threading.Thread(target=self.link,name="Kombi.QNX",daemon=True).start()
    def loop(self,s):
        self.live=True;self.stat['opens']+=1;self.tail=b''
        self.report(True)
        while True:
            self.report()
            if select.select([s],[],[],.012 if self.pending.empty() else 0)[0]:
                b=s.recv(8192)
                if not b:break
                self.receive(b)
            self.pendingHI=max(self.pendingHI,self.pending.qsize())
            for _ in range(min(2,self.pending.qsize())):
                p=self.pending.get_nowait()
                w=frame(p)
                # QNX's serial ISR must drain the emulated UART between bursts.
                for i in range(0,len(w),64):
                    s.sendall(w[i:i+64])
                    time.sleep(.003)
                self.observe(p,'ki')
    def link(self):
        while True:
            request=self.wire.get(REQ)
            if not (request and self.gw.qemu_port):
                time.sleep(.18)
                continue
            if request.get('card'):
                import card6
                if card6.run(self,request['card']):continue
            p=request.get('port')
            if type(p)!=int or not 1024<=p<=65535:return
            try:
                with socket.create_connection(('127.0.0.1',p),1.6) as s:
                    s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                    self.loop(s)
            except OSError:self.stat['disconnected']+=1
            finally:
                self.live=False
                self.report(True)
            time.sleep(.7)
def gss_mem(cmd):
    """Use the memory range from this cluster's ATAG_MEM. The simulated
    DDR starts at 0x10000000 and the kernel declares exactly 512 MiB.
    Leave other boards and unknown / customised layouts alone."""
    if '-m' not in cmd or cmd[cmd.index('-m')+1] not in ('1G','1024','1024M'):return cmd
    from pathlib import Path
    for word in cmd:
        if word.startswith('loader,file=') and ',addr=0x10000100' in word:
            f=Path(word.split(',addr=')[0][12:])
            if f.name!='atags.bin':continue
            try:
                with f.open('rb') as fh: hdr=fh.read(44)
            except OSError:continue
            if len(hdr)!=44 or struct.unpack_from('<4I',hdr,20)!=(4,0x54410002,0x20000000,0x10000000):continue
            a=list(cmd)
            a[cmd.index('-m')+1]='512M'
            return a
    return cmd
def cap_jit(board,cmd):
    # A high-end host may default to 1 GiB of committed TCG memory per
    # CPU even before either instrument has drawn its first pixel.
    amount={'function processor':32, 'graphics unit':96}.get(board)
    if not amount or '-accel' in cmd or '-tb-size' in cmd or '-M' not in cmd:return cmd
    if cmd[cmd.index('-M')+1].split(',')[0] not in ('minikss','minidig'):return cmd
    # KSS and the graphics processor must count instructions together.
    # A real-time GSS combined with an instruction-counted KSS can run the
    # GSS watchdog out while the KSS is servicing the previous request.
    cmd=list(cmd)
    midclock6=board=='graphics unit' and 'g30-mid' in sys.argv
    if midclock6:
        # The mid panel depends on its Linux display clock. Keep the board
        # default. The high panel uses instruction clocks on both CPUs.
        if '-icount' in cmd:
            i=cmd.index('-icount')
            del cmd[i:i+2]
    elif 'gseries' not in os.path.basename(str(cmd[0])).lower():
        clock='shift=%d,sleep=off'%(3 if board=='function processor' else 1)
        if '-icount' in cmd:cmd[cmd.index('-icount')+1]=clock
        else:cmd.extend(['-icount',clock])
    if board=='graphics unit':cmd=gss_mem(cmd)
    return [cmd[0],'-accel','tcg,tb-size='+str(amount),*cmd[1:]]
def g_devices6():
    # Check the pinned local build before use. The stock backend remains
    # usable if the optional optimized devices are not installed.
    import hashlib
    from pathlib import Path
    from link6 import config
    meta=config().get('processor6Mid' if 'g30-mid' in sys.argv else 'processor6') or {}
    try:
        p=Path(meta['path'])
        if not p.is_absolute() or p.name!='gseries.exe' or p.stat().st_size>64*1024**2:return
        with p.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()==meta['sha256']:return str(p)
    except (OSError,KeyError,ValueError):pass
def coded_processor6(command):
    # These private, version-bound NVM defaults select an automatic
    # transmission. The original set-up image and its instructions stay
    # intact. A different release or configuration keeps its own coding.
    import hashlib
    from pathlib import Path
    from link6 import config
    cfg=config()
    for kind,entry in cfg.get('transmission',{}).items():
        profile=cfg.get(kind+'_profile')
        if not profile:continue
        source=Path(profile['runtime'])/profile['family']/'k_image.bin'
        needle='loader,file='+str(source)+','
        for i,x in enumerate(command):
            if not str(x).startswith(needle):continue
            target=Path(entry['path'])
            if target.name!='k_image.bin' or not target.is_absolute():return command
            try:
                if source.stat().st_size!=1572864 or target.stat().st_size!=1572864:return command
                image=bytearray(source.read_bytes())
                if hashlib.sha256(image).hexdigest()!=entry['base']:return command
                off=entry['offset']
                if off!=0x12a56a or image[off]!=0x44:return command
                image[off]|=1
                if hashlib.sha256(image).hexdigest()!=entry['coded'] or image!=target.read_bytes():return command
                out=list(command)
                out[i]=str(x).replace(needle,'loader,file='+str(target)+',',1)
                return out
            except (OSError,KeyError,TypeError,ValueError):return command
    return command

def mid_storage(command,env,cfg):
    """IC MID 006 uses two NvM records in a serial EEPROM. The simulator
    initializes its own new store once. Never change a source image or
    rewrite an existing vehicle's EEPROM."""
    import binascii,hashlib
    from pathlib import Path
    profile=cfg.get('g30-mid_profile') or {}
    spec=cfg.get('midEeprom6') or {}
    if (not env or profile.get('version')!='006_016_000' or
            spec.get('version')!=profile['version'] or profile.get('family')!='g30-mid' or
            spec.get('station')!='HMIEMU7'):return
    root=Path(profile['runtime'])/'g30-mid'
    origin=root/'k_image.bin'
    if not any(str(x).startswith('loader,file='+str(origin)+',') for x in command):return
    default=env.get('MINIKSS_EEPROM') or ''
    path=root/'state'/'eep.bin'
    if (not root.is_absolute() or root.resolve()!=root or
            (root/'run'/default).resolve()!=path or path.resolve()!=path):return
    seed=origin.read_bytes()
    if (len(seed)!=0x180000 or hashlib.sha256(seed).hexdigest()!=spec.get('base')
            or seed[0x167372]!=0x44 or seed[0x167928:0x16792f]!=b'\xff'*7):return
    name='idemu-mid-006016-at.bin'
    private=path.with_name(name)
    if private.resolve()!=private or private.is_symlink():return
    if not private.exists():
        data=bytearray(path.read_bytes()) if path.exists() else bytearray(b'\xff'*65536)
        # Respect a pre-existing coding on an initialized machine.
        if len(data)!=65536 or data[0x27f7:0x2dd5]!=b'\xff'*0x5de:return
        def record(pos,payload):
            receipt=binascii.crc_hqx(payload,65535).to_bytes(2,'little')
            data[pos:pos+len(payload)+4]=b'\x5a'+payload+receipt+b'\x5a'
        coding=bytearray(seed[0x16735c:0x16792f])
        coding[0x16]|=1
        coding[-7:]=spec['station'].encode('ascii')
        record(0x27f7,seed[0x16732a:0x16732d])
        record(0x27fe,coding)
        with private.open('xb') as f:
            f.write(data)
    if private.stat().st_size!=65536 or private.stat().st_nlink!=1:
        raise RuntimeError('Incomplete private IC MID EEPROM')
    # The existing QEMU EEPROM option uses a relative path on Windows.
    env['MINIKSS_EEPROM']=os.path.join(os.path.dirname(default),name)

def wait_renderer6(name,timeout=3.5):
    if os.name!='nt' or not isinstance(name,str) or not name.startswith('\\\\.\\pipe\\hmiemu-') or not name.endswith('.gpu3d'):return
    import ctypes
    check=ctypes.WinDLL('kernel32',use_last_error=True).WaitNamedPipeW
    check.argtypes=(ctypes.c_wchar_p,ctypes.c_uint32)
    check.restype=ctypes.c_int
    stop=time.monotonic()+timeout
    while True:
        if check(name,1):return
        if time.monotonic()>=stop:raise RuntimeError('MID display receiver did not initialize')
        time.sleep(.006)

def launch():
    sys.path.insert(0,os.getcwd())
    from link6 import Wire
    from hmiemu.ports import someip_gw
    from hmiemu.run.proc import Children
    fast_device=g_devices6()
    spawn=Children.start
    def bounded(kids,name,argv,*args,**kw):
        command=cap_jit(name,argv)
        if name in ('function processor','graphics unit') and fast_device and os.path.basename(str(command[0])).lower()=='qemu-system-arm.exe':
            command=[fast_device,*command[1:]]
        if name=='function processor':
            command=coded_processor6(command)
            if 'g30-mid' in sys.argv:
                from link6 import config
                mid_storage(command,args[0] if args else kw.get('env'),config())
        if name=='renderer':
            import fastgl6
            if fastgl6.candidate(command,peer):
                command=[*command[:2],fastgl6.__file__,*command[3:]]
        if name=='graphics unit' and 'g30-mid' in sys.argv and getattr(kids,'stream_pipe',None):
            # The GPU backend opens its output exactly once, before the
            # first draw. Wait for the existing receiver without consuming
            # the pipe. HIGH has a separate four-second power-on delay.
            wait_renderer6(kids.stream_pipe)
        item=spawn(kids,name,command,*args,**kw)
        if name in ('function processor','graphics unit','renderer') and item is not None:
            from speed6 import prefer_fast_cores
            prefer_fast_cores(item.p)
        return item
    Children.start=bounded
    root=someip_gw.Gateway
    wire=Wire(os.environ.pop('IDEMU_G6_MAPPING'))
    class Station(root):
        def __init__(self,*args,**kw):
            super().__init__(*args,**kw)
            self.nbt=Peer(self,wire)
            self.nbt.start()
        def _from_cluster(self,b):
            if not self.nbt.from_ki(b):return super()._from_cluster(b)
    someip_gw.Gateway=Station
    if 'hmiemu.run_cmd' in sys.modules:
        sys.modules['hmiemu.run_cmd'].Gateway=Station
    # The companion's Windows Vivante pipe remains the renderer. Load its
    # existing launcher after the network endpoint rather than opening a
    # second renderer or switching to file-spooled commands.
    from pathlib import Path
    peer=Path(__file__).resolve().parent.parent/'idrive_link/g_stream.py'
    if (peer.is_file() and os.name=='nt' and os.environ.get('IDEMU_G_SPOOL')!='files'
            and len(sys.argv)>2 and sys.argv[2] in ('g30-mid','g30-high')):
        sys.argv=[str(peer),'start',*sys.argv[1:]]
        runpy.run_path(str(peer),run_name='__main__')
        return
    sys.argv[0]='hmiemu'
    runpy.run_module('hmiemu',run_name='__main__',alter_sys=True)
if __name__=='__main__':launch()
