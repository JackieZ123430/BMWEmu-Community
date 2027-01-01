"""Private transport for the two emulator processes. QNX still owns tun0,
UDP, TCP, service discovery and the original head unit's SOME/IP clients.
No guest RAM, physical network interfaces or external connections are mapped.
"""
import hashlib,mmap,os,secrets,struct,time
from pathlib import Path

def private_volumes(cmd,env,root,alt,work=None):
    # Only the two raw volumes mounted at the fixed OMAP5 addresses.
    # The QNX boot ROM, shim image, external drives and snapshots are untouched.
    for n in ('A','B'):env.pop('IDEMU_KI6_SD'+n,None)
    if '-incoming' in cmd or os.getenv('IDEMU_G6_COW','1')!='1':return cmd
    authorized={('A',0x60000000):(0x1e000000,(root/'sda.img',)),
                ('B',0x01000000):(0x3f000000,(root/'sdb.img',alt))}
    if work:
        manual=work/'one-iba-sda.img'
        if manual.is_file() and not manual.is_symlink() and manual.resolve().parent==work.resolve():
            authorized['A',0x60000000]=(0x1e000000,(root/'sda.img',manual))
    remove=set()
    files={}
    for i,part in enumerate(cmd):
        if i<1 or cmd[i-1]!='-device' or not part.startswith('loader,file='):continue
        fn,sep,addr=part[12:].rpartition(',addr=')
        if not sep:continue
        try:number=int(addr,0)
        except ValueError:continue
        for (unit,start),(size,allowed) in authorized.items():
            if start!=number:continue
            p=Path(fn.replace(',,',','))
            if not p.is_absolute():continue
            length=p.stat().st_size
            size_ok=length==size or (unit=='A' and len(allowed)>1 and p.resolve()==allowed[1].resolve() and
                    4096<=length<size and length%512==0)
            if not size_ok:continue
            if not any(p.resolve()==f.resolve() for f in allowed):continue
            if unit in files:return cmd
            files[unit]=str(p)
            remove.update((i-1,i))
    for n,f in files.items():env['IDEMU_KI6_SD'+n]=f
    return [arg for i,arg in enumerate(cmd)if i not in remove]

def start(rt,cmd,kwargs):
    from .link6 import config
    rt._ki6_map=''
    if os.name!='nt' or os.getenv('IDEMU_G6_SERIAL')=='1':return cmd
    report=getattr(rt,'most_high_report',None) or {}
    if not (report.get('ethernet') or {}).get('enabled'):return cmd
    info=config().get('headAdapter') or {}
    try:
        exe=Path(info['path'])
        if not exe.is_absolute() or exe.name!='qemu-system-arm.exe' or exe.stat().st_size>64*1024**2:return cmd
        with exe.open('rb')as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:return cmd
        if not Path(info['bin']).is_dir():return cmd
        if '-M' not in cmd or cmd[cmd.index('-M')+1]!='omap5-uevm':return cmd
        temp=secrets.token_hex(16)
        e=dict(kwargs.get('env') or os.environ)
        e['IDEMU_KI6_CARD']=temp
        if info.get('cow')==1:
            from .onboard import VOLUME_EVO
            cmd=private_volumes(cmd,e,Path(rt.img),Path(VOLUME_EVO),Path(rt.run))
        e['PATH']=info['bin']+os.pathsep+e.get('PATH','')
        kwargs['env']=e
        rt._ki6_map=temp
        return [str(exe),*cmd[1:]]
    except (KeyError,TypeError,AttributeError,OSError):return cmd

SIZE=262144
L=struct.Struct('<I')
def read(m,n):return L.unpack_from(m,n*4)[0]
def write(m,n,v):L.pack_into(m,n*4,v&0xffffffff)

def run(peer,tag):
    if os.name!='nt' or not isinstance(tag,str) or len(tag)!=32 or any(ch not in '0123456789abcdef' for ch in tag):return False
    with mmap.mmap(-1,SIZE,tagname='Local\\IDEmu-card6-'+tag)as b:
        if b[:8]!=b'KI6Q2IP!' or read(b,2)!=2:return False
        # Discard stale frames after a processor restart. Each process only
        # writes its own producer/consumer positions. Data precedes the index.
        write(b,7,read(b,6))
        peer.stat['opens']+=1
        peer.stat['card']=2
        peer.live=True
        peer.report(True)
        try:
            while read(b,2)==2:
                did=False
                r=read(b,7)
                for _ in range(48):
                    if ((read(b,6)-r)&0xffffffff) not in range(1,49):break
                    o=131072+(r%48)*2048
                    n=L.unpack_from(b,o)[0]
                    if 20<=n<=1500:peer.from_hu(b[o+4:o+4+n])
                    else:peer.stat['malformed']+=1
                    r=(r+1)&0xffffffff
                    write(b,7,r)
                    did=True
                peer.pendingHI=max(peer.pendingHI,peer.pending.qsize())
                w=read(b,4)
                for _ in range(min(48,peer.pending.qsize())):
                    if ((w-read(b,5))&0xffffffff)>=48:break
                    p=peer.pending.get_nowait()
                    if not 20<=len(p)<=1500:continue
                    o=4096+(w%48)*2048
                    b[o+4:o+4+len(p)]=p
                    L.pack_into(b,o,len(p))
                    w=(w+1)&0xffffffff
                    write(b,4,w)
                    peer.observe(p,'ki')
                    did=True
                for k,idx in (('tunRx',8),('tunDrop',9),('tunTx',10),('tunOver',11),
                              ('tunBeat',12),('tunPhase',13),('tunWrites',14),
                              ('tunPoll',15),('tunReads',16)):
                    peer.stat[k]=read(b,idx)
                peer.stat['rxBacklog']=(w-read(b,5))&0xffffffff
                peer.stat['txBacklog']=(read(b,6)-r)&0xffffffff
                peer.report()
                if not did:time.sleep(.003)
        finally:
            peer.live=False
            peer.report(True)
    return True
