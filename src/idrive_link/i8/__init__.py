"""BMW I12 FPK — two original programs on local virtual controllers; no vehicle or LAN access."""
from pathlib import Path
import collections, ctypes as ct, hashlib, json, mmap, msvcrt, os, struct, subprocess as sp, sys, threading, time, traceback, uuid
from .state_input import Dispatch, fuel_message, gear_message, virtual_body_distance
from .spi_status import BCButton, Reports
try:
    from ..scheduling import prefer_fast_cores
    from ..channels import supplemental, PAUSE
except ImportError:
    from scheduling import prefer_fast_cores
    from channels import supplemental, PAUSE

HERE=Path(__file__).resolve().parent
hold=' '.join('B060%04X=80/C0'%i for i in range(0x610,0x630,4))+' B0600284=500/10500 B0C00004=80000000/80000000 B0A00248=100/100 B0600180=70000/70000 B0C00044=80000000/80000000 B0B40004=10000/10000 B0B40014=10000/10000 B0C000C4=80000000/80000000 B0C00084=80000000/80000000 B0600180=F0000/F0000 B0600384=100/ffffffff B06001ac=1f0b0b/ffffffff B0A08318=1000/1000 B0412034=90200/ffffffff'
# P3.12 is active low. Its released level is high. Holding it low requests the test menu.
k=dict(MINIKSS_SLOW='5',MINIKSS_ADC='31',MINIKSS_ADCVAL='200',MINIKSS_UART='b0728000:153',MINIKSS_UARTDONE='1',MINIKSS_EEPROM='eep.bin',MINIKSS_EEPU='2',MINIKSS_WFLASH='wf.bin',MINIKSS_R5C15='1',MINIKSS_HOLD=hold,MINIKSS_CANBASE='808400',MINIKSS_CANIRQ='62',MINIKSS_CAN='can',MINIKSS_LINK='ks',MINIKSS_LINKWAIT='0',MINIKSS_LOG='0',MINIKSS_LINKU='1',MINIKSS_RDYBIT='28',MINIKSS_RDYPIN='3.30',MINIKSS_LINKRAW='1',MINIKSS_LINKFAST='1',MINIKSS_LINKMSB='1',MINIKSS_LINKEDGE='1',MINIKSS_LINKHOLD='1',MINIKSS_RDYINV='1',MINIKSS_REQ='3.29',MINIKSS_RDY='1.0',MINIKSS_RAM='1A00000:200000',MINIKSS_SPIDELAY='1')
g=dict(EMERALD_LINK='link',EMERALD_CAN='gcan',EMERALD_LOADCLR='1',EMERALD_PPIEDGE='1')
SIZE=256+65536*4+0x800000+1280*480*4
WIDTH,HEIGHT=1280,480
IMAGES={'flash.bin':'a3ce014656e9491e1f9f09341efb6d0cef984899a5859679b4a63f2687c575b7',
        'k_image.bin':'a6988ad93491d9caa63d02d653d464eecf945f3d4e648e7b57ca712c20fa03f1'}

def check_files(directory):
    for n,expected in IMAGES.items():
        with (directory/n).open('rb')as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=expected:raise RuntimeError('i8 原厂镜像版本不匹配 '+n)

class Module:
    def __init__(self,wire,config):
        self.w=wire
        self.c=config
        self.directory=Path(config['i12_images'])
        self.scratch=Path(config['i12_scratch'])
        self.tag='Local\\IDEmu_I12_'+uuid.uuid4().hex
        self.shutdown=threading.Event()
        self.stop_errors=[]
        self.children=[]
        self.channels=[]
        self.ring=collections.deque(maxlen=300)
        self.ready=False
        self.value={}
        self.sent={}
        self.rx={}
        self.tx={}
        self.actual={}
        self.history=collections.Counter()
        self.reports=Reports()
        self.slow=os.environ.get('I12_KSS_SLOW','5')
        self.bc=BCButton(float(self.slow))
        self.body_status=(self.scratch.resolve()==HERE.parent.parent/'isolate/logs/I12'
                          and os.getenv('I12_BODY_STATUS','1')=='1')
        self.body_count=0
        self.display_can=collections.Counter()
        self.frames=0
        self.bus=None;self.sequence=0;self.overrun=0
        self.boot=self.mem=self.monitor=self.lock=self.model=self.rxlog=None
        self.delay=float(os.environ.get('I12_BOOT_DELTA','2.4'))
        self.test=os.environ.get('I12_PROBE')=='1'
        self.trace=None
        self.reader_error=None
    def start(self,v):
        check_files(self.directory)
        d=self.scratch
        d.mkdir(parents=True,exist_ok=True)
        if d.resolve()!=d or d.is_symlink():raise RuntimeError('i8 运行目录异常')
        self.lock=(d/'exclusive').open('a+b')
        self.lock.seek(0)
        try:msvcrt.locking(self.lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            self.lock.close();self.lock=None
            raise RuntimeError('i8 仪表已启动')
        self.cwd=d
        for n in ('accepted.tsv','kb.in','kb.out','drain.out','ks.in','ks.out','link.in','link.out','can.in','can.out','gcan.0.in','gcan.0.out','gcan.1.in','gcan.1.out'):
            dest=d/n
            if dest.exists() and (dest.resolve()!=dest or dest.stat().st_nlink>1):raise RuntimeError('i8 运行文件异常')
            dest.write_bytes(b'')
        self.mem=mmap.mmap(-1,SIZE,tagname=self.tag)
        self.bus=mmap.mmap(-1,65536,tagname=self.tag+'_bus')
        name='Arges.dll' if os.getenv('I12_RENDERER')=='base' else 'ArgesV2.dll'
        try:self.renderer=ct.CDLL(str(HERE/name))
        except OSError:
            if name=='Arges.dll':raise
            name='Arges.dll'
            self.renderer=ct.CDLL(str(HERE/name))
        self.renderer_name=name
        self.renderer.display_fpk.argtypes=[ct.c_char_p,ct.c_uint32,ct.c_void_p,ct.c_uint32,ct.c_int,ct.c_void_p]
        self.renderer.instrument_state.argtypes=[ct.c_void_p]
        sys.path.insert(0,self.c['hmi'])
        from hmiemu.ports.can_feed import checked
        self.checked=checked
        self.v=dict(v); self.lost=set()
        self.model=Dispatch(d,self.bus)
        self.feed=(d/'can.in').open('ab',buffering=0)
        self.gcan=[]
        for n in range(2):
            port=(d/('gcan.%d.in'%n)).open('ab',buffering=0)
            self.gcan.append(port)
            self.channels.append(port)
        self.status_source=(d/'can.out').open('rb',buffering=0)
        self.spi=(d/'kb.out').open('rb',buffering=0)
        self.return_stream=(d/'kb.in').open('rb',buffering=0)
        self.return_progress=(d/'drain.out').open('rb',buffering=0)
        self.fields={}; self.changes={}; self.comms=0
        self.channels.extend([self.feed,self.status_source,self.spi,self.return_stream,self.return_progress])
        self.starttime=time.perf_counter()
        self.env={**{key:v for key,v in os.environ.items() if not key.startswith(('GSS_','KSS_','EMERALD_','MINIKSS_','KOMBI_'))},
            'PATH':str(Path(self.c['m5'])/'bin')+';'+os.environ['PATH'],
            # Reverse SPI carries periodic display status in addition to
            # control replies. A twelve-frame window let ~200 ms of KSS
            # backlog also stop the independent live model inputs.
            'I12_LOCAL_BUS':self.tag+'_bus','GSS_FRAME':self.tag,'GSS_FRAMED':'1','GSS_QUEUE':'1024','GSS_RECOVER':'1','GSS_PART_US':'250',
            'GSS_IDLE_US':'4700','GSS_BOOT_MS':'1550','EMERALD_CSDELAY':'85','GSS_MODEL_INPUT':'1','KOMBI_QUIET':'1',
            # Keep the two-packet boot handshake master-led. Afterwards,
            # wake KSS for received messages even if it has no CAN report
            # to send. Otherwise a paused transmitter stops both directions.
            'KSS_FRAMED':'1','KSS_REQ_ONLY':'1','KSS_AFTER':'1','KSS_PACE':'1','KSS_PART_US':'340'}
        if self.test:self.env.update(KSS_ACCEPT='1',GSS_ACCEPT='1')
        self.aux=os.environ.get('I12_AUX','1')=='1'
        self.run_kss()
        if self.test:
            self.trace=(d/'frames.tsv').open('w',encoding='utf8',buffering=1)
            self.trace.write('t\tseq\tframe\tflip\ttick\tms\tkmh\trpm\tmode\tpointer\tscale\tmarks\tsport\teco\tpower\ttach\tmask\treads\tready\twrites\n')
            self.channels.append(self.trace)
        self.monitor=threading.Thread(target=self.loop,name='BMWEmu.i12-display',daemon=True)
        self.monitor.start()
        self.boot=threading.Thread(target=self.drive,name='BMWEmu.i12-bus',daemon=True); self.boot.start()
    def load(self,stem,address):
        return 'loader,file='+(self.directory/(stem+'.bin')).as_posix()+',addr='+address+',force-raw=on'
    def spawn(self,b,board,env,args):
        cmd=[str(HERE/'i12.exe'),'-M',board,'-display','none','-monitor','none']+args
        with (self.cwd/(b+'.txt')).open('wb')as log:
            p=sp.Popen(cmd,stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,cwd=self.cwd,creationflags=sp.CREATE_NO_WINDOW,env={**self.env,**env})
        self.children.append((b,p))
        prefer_fast_cores(p)
    def run_gss(self):
        self.spawn('g','emerald',g,['-serial','file:ser0.log','-serial','file:ser1.log','-device',self.load('flash','0xE0000000'),'-D','g.log'])
    def run_kss(self):
        self.spawn('k','minikss',{**k,'MINIKSS_SLOW':self.slow},['-serial','none','-device',self.load('k_image','0x1000000'),'-device','loader,addr=0x1000000,cpu-num=0','-D','k.log','-icount','shift=2,sleep=on'])
    def update(self,v):
        self.v=v
    def elapsed(self):return time.perf_counter()-self.starttime
    def drive(self):
        try:
            from signals6 import bo_frames
            tick=0;step=0;init=False
            angle='comfort'
            while not self.shutdown.is_set():
                t=self.elapsed()
                if t>=self.delay and not init:
                    self.run_gss()
                    init=True
                v=self.v
                active=v['ignition']=='ON'
                s=round(max(0,min(330,v['speed']))*64) if active else 0
                r=int(max(0,min(9500,v['rpm']))/10) if active and v.get('engine_running',True) else 0
                if 'mode' not in v.get('loss',()):angle=v.get('drive_mode','comfort')
                aliases={'eco_plus':'eco','sport_plus':'sport','comfort_plus':'comfort'}
                self.model.update(t,dict(v,mode=aliases.get(angle,angle)))
                buf=[]
                lost=set(v.get('loss',()))
                quiet={i for x in lost for i in PAUSE.get(x,())}
                def emit(ident,data,name):
                    if name in lost or ident in quiet:return
                    address='%03X'%ident
                    self.history[address]+=1
                    self.sent[address]=data
                    if isinstance(data,str):data=bytes.fromhex(data)
                    self.sent[address]=data.hex().upper()
                    buf.append((ident,data))
                if t>.1:
                    if tick%10==0:emit(0x510,'5010FFFFFFFFFFFF','network')
                    if tick%5==1:emit(0x12f,self.checked(('00808BDDF1013006' if active else '008085DDF1013006' if v['ignition']=='ACC' else '008081DDF1013006'),0x44,(tick//5)%15),'terminal')
                    if tick%10==2:emit(0x380,'484d49454d5537','network')
                    if tick%5==4:emit(0x03c,self.checked(('0000000000010a00' if active else '0000000000010500' if v['ignition']=='ACC' else '0000000000010100'),0xc5,(tick//5)%15),'terminal')
                    if (self.body_status and self.aux and tick%25==3 and active
                            and not lost.intersection(('distance','network')) and 0x5c0 not in quiet):
                        emit(0x5c0,virtual_body_distance(v),'distance')
                        self.body_count+=1
                if t>5.8 and tick%2==1:
                    emit(0x1a1,self.checked('00c0'+struct.pack('<H',s).hex()+'91',0xa9,step%15),'speed')
                    emit(0xf3,self.checked('00'+struct.pack('<H',r<<4).hex()+('20' if r else '00')+'00000000',0xa6,step%15),'rpm')
                    if t>6.1 and self.aux:
                        emit(0x3fd,self.checked(gear_message(v).hex(),0x39,step%15),'gear')
                    step+=1
                if t>6.1 and self.aux:
                    extra=bo_frames(dict(v,drive_mode=aliases.get(angle,angle)))
                    for ident,group,slot in ((0x202,'lamps',0),(0x1f6,'turn',1),(0x21a,'lamps',2),(0x2fc,'doors',3),(0x349,'fuel',3),(0x2c4,'temp',4),(0x3f9,'temp',4),(0x3a7,'mode',2)):
                        if tick%5!=slot:continue
                        data=fuel_message(v['fuel']) if ident==0x349 else extra[ident]
                        emit(ident,data,group)
                    state=self.bc.update(t,v.get('bc',False),0x1ee in quiet,self.reports)
                    if state is not None:emit(0x1ee,state,'bc')
                    if tick%5==2:
                        for key,blob in supplemental(v,tick//5).items():emit(key,blob,'aux')
                if buf:
                    head=struct.unpack_from('<I',self.bus,4)[0]
                    display=bytearray()
                    for ident,data in buf:
                        # GSS has its own virtual C_CAN inputs (2376, 16ABD0
                        # and 16ABF0). SPI alone cannot refresh their timers.
                        # Feed identical packets, respecting missing signals.
                        if ident in (0x0f3,0x3fd):
                            display.extend(('%03X %s\n'%(ident,data.hex())).encode('ascii'))
                            self.display_can['%03X'%ident]+=1
                        if (self.sequence-head)&0xffffffff>=1024:
                            self.overrun+=1;continue
                        struct.pack_into('<HBB8sI',self.bus,32768+16*(self.sequence&1023),ident,len(data),0,data,0)
                        self.sequence=(self.sequence+1)&0xffffffff
                    struct.pack_into('<I',self.bus,0,self.sequence)
                    if display:
                        for port in self.gcan:port.write(display)
                tick+=1
                self.shutdown.wait(max(.001,min(.02,tick*.02-self.elapsed())))
        except Exception as e:
            self.reader_error=repr(e);traceback.print_exc()
    def loop(self):
        dest=ct.create_string_buffer(WIDTH*HEIGHT*3)
        meta=ct.create_string_buffer(32);state=ct.create_string_buffer(24)
        seq0=0;mark=-1
        raw=ct.create_string_buffer(SIZE)
        addr=ct.addressof(raw)
        source=ct.addressof(ct.c_char.from_buffer(self.mem))
        off=256+65536*4+0x800000
        try:
            while not self.shutdown.is_set():
                head=struct.unpack_from('<16I',self.mem)
                magic,seq,count,frame,flips,ms,n,clr,skip,*extra=head
                if magic!=0x384b5046 or seq&1 or seq==seq0 or count<3000:
                    self.shutdown.wait(.003);continue
                t0=self.elapsed()
                if mark==frame:
                    ct.memmove(addr,source,256+min(count,65536)*4)
                    ct.memmove(addr+off,source+off,SIZE-off)
                else:ct.memmove(addr,source,SIZE)
                if seq!=struct.unpack_from('<I',self.mem,4)[0] or seq!=struct.unpack_from('<I',raw,4)[0]:
                    mark=-1;continue
                mark=frame
                seq0=seq
                copied=self.elapsed()
                ret=self.renderer.display_fpk(raw,SIZE,dest,len(dest),0,meta)
                if ret<0:raise RuntimeError('仪表显存帧错误')
                self.renderer.instrument_state(state)
                draws,skips,un,tri,pos,sc,flag1,flag=struct.unpack('<4i2f2I',meta)
                marks,sport,eco,pct,tach,mask=struct.unpack('<5fI',state)
                if not (mask==15 and flag==3 and draws>=45 and not skips and not un and n>=20):continue
                now=self.elapsed()
                self.frames+=1
                self.actual=dict(cursor=pos,scale=sc,alpha=marks,sport=sport,eco=eco,power=pct,tach=tach,frame=frame,seq=seq//2)
                self.ready=True
                self.w.frame('cluster',WIDTH,HEIGHT,3,memoryview(dest).cast('B'),seq//2)
                self.ring.append((now,frame,seq//2,ms,(copied-t0)*1000,(now-copied)*1000,
                                  (self.elapsed()-now)*1000))
                if self.trace:
                    v=self.v
                    self.trace.write('\t'.join(map(str,(round(now,4),seq//2,frame,flips,ms,round((now-t0)*1000,3),v['speed'],v['rpm'],v['drive_mode'],pos,sc,marks,sport,eco,pct,tach,mask,n,flag,self.frames)))+'\n')
        except Exception as e:
            self.reader_error=repr(e);traceback.print_exc()
    def timing(self,recent,now):
        # Sequence counts come from screen.h. A changed 2D display plane
        # can be a new frame even when the 3D draw number stays unchanged.
        result=dict(renderer=self.renderer_name,published=self.frames,samples=len(recent))
        if len(recent)<2:return result
        first,last=recent[0],recent[-1]
        span=last[0]-first[0]
        if span<=0:return result
        def bounds(data):
            v=sorted(data)
            return [round(v[len(v)//2],2),round(v[int(.95*len(v))],2),round(v[-1],2)]
        result.update(seconds=round(span,3),ageMs=round(1000*(now-last[0])),
                      sourceHz=round((last[2]-first[2])/span,2),
                      sceneHz=round((last[1]-first[1])/span,2),
                      renderedHz=round((len(recent)-1)/span,2),
                      sourceClockRate=round(((last[3]-first[3])&0xffffffff)/1000/span,3),
                      skipped=max(0,(last[2]-first[2])-(len(recent)-1)),
                      intervalMs=bounds((b[0]-a[0])*1000 for a,b in zip(recent,recent[1:])))
        for i,name in enumerate(('copyMs','renderMs','sendMs'),4):
            result[name]=bounds(r[i] for r in recent)
        return result
    def read_spi(self):
        start=self.spi.tell()
        count=self.comms
        data=self.spi.read(65536)
        if len(data)%64:self.spi.seek(start+len(data)//64*64)
        for o in range(0,len(data)-63,64):
            b=data[o:o+64]
            if b[0]>62 or sum(b)&255!=255:continue
            self.comms+=1
            i=1
            while i+2<=b[0]:
                length=b[i]; end=i+length+3
                if end>b[0]+1:break
                key=b[i+1:i+3].hex()
                if key in ('071c','079c','071d','079d','102f','10af','10de'):
                    self.reports.observe(int(key,16),b[i+3:end],self.elapsed())
                if key=='0480' and length==14:
                    self.model.gear_native=True
                    self.fields[key]=b[i+3:end].hex()
                if key=='10b7' and length==8:
                    self.fields[key]=b[i+3:end].hex()
                if key in ('109f','10c5','10a0','10f6','11bd','1181','1088','10ea','11c0',
                           '10a3','10a4','10a5','10a6','11a4','11a5','11a6','11a7',
                           '10de','10e5','11d6','11d7','10dc','10dd','11ba','11bb') and length in (1,2,4):
                    value=int.from_bytes(b[i+3:end],'little')
                    if self.fields.get(key)!=value:self.changes[key]=round(self.elapsed(),3)
                    self.fields[key]=value
                i=end
        # The reverse stream is a FIFO of fixed-size 64-byte packets.
        # Read its consumer offset and current EOF, never Windows' cached
        # directory size. This telemetry is independent of the visible gauges.
        self.return_progress.seek(0)
        raw=self.return_progress.read(4)
        reverse=None
        if len(raw)==4:
            reverse=max(0,self.return_stream.seek(0,2)-int.from_bytes(raw,'little'))//64
        now=self.elapsed()
        self.reports.progress(now, self.comms!=count, reverse)
        # The CAN processor updates raw travel speed separately from the
        # rounded digital-speed field. Preserve both and do not substitute
        # the accepted graphics request for either CAN-side observation.
        return dict(records=self.comms,reverse_pending=reverse,fields=self.fields.copy(),last_change=self.changes.copy(),
                    gss_emitted=self.display_can.copy(),fuel349_sent=self.sent.get('349'),
                    reports=self.reports.status(now),bcControl=self.bc.status(),
                    pairedBody=dict(enabled=self.body_status,submitted=self.body_count),kssSlow=self.slow,
                    speed=self.fields['109f']/10 if '109f' in self.fields else None,
                    travel_speed=self.fields['11bd']/10 if '11bd' in self.fields else None,
                    pointer_speed=self.fields['10f6']/10 if '10f6' in self.fields else None,
                    rpm=10*self.fields['10c5'] if '10c5' in self.fields else None)
    def check(self):
        if self.reader_error:raise RuntimeError(self.reader_error)
        for name,p in self.children:
            if p.poll()!=None:raise RuntimeError('i8 '+name+' 已退出 '+str(p.returncode))
        for line in self.status_source:
            parts=line.split()
            if len(parts)==3:
                key=parts[1].decode('ascii','ignore').upper().zfill(3)
                self.tx[key]=self.tx.get(key,0)+1
        rx=struct.unpack_from('<4096I',self.bus,1024)
        self.rx={f'{i:03X}':q for i,q in enumerate(rx[2048:])if q}
        accepted={f'{i:03X}':q for i,q in enumerate(rx[:2048])if q}
        t=self.elapsed(); recent=[r for r in self.ring.copy() if t-r[0]<4]
        hz=(len(recent)-1)/(recent[-1][0]-recent[0][0]) if len(recent)>1 else 0.
        actual=self.actual
        spi=self.read_spi()
        spi['timing']=self.timing(recent,t)
        return dict(link=self.model.status(),spi=spi,overflow=self.overrun,accepted=accepted,phase='running' if self.ready else 'booting',actual=actual,
          emitted=self.history.copy(),tx=self.tx.copy(),sent=self.sent.copy(),rx=self.rx.copy(),
          board=dict(running=self.ready,program='I12',mask=self.model.mask,rate=round(hz,2),frames=self.frames))
    def stop(self):
        self.shutdown.set()
        for handle in (self.boot,self.monitor):
            if handle and handle.is_alive():handle.join(1.5)
        for name,p in self.children:
            if p.poll() is None:p.terminate()
        for name,p in self.children:
            try:p.wait(1)
            except sp.TimeoutExpired:p.kill()
        for f in self.channels:f.close()
        if self.model:self.model.close()
        if self.mem:self.mem.close()
        if self.bus:self.bus.close()
        if self.lock:self.lock.close()
