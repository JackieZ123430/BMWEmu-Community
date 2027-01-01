"""Instrument-only child. All traffic is local to the running BMWEmu vehicle."""
import sys, os, time, traceback, subprocess as sp, struct, socket
from pathlib import Path
from link6 import BOARD6, ROOT, config, Wire, STATE, COMMAND
from signals6 import DEFAULTS, bo_frames, schedule, drop_ids, merge

class SixWB:
    def __init__(self,wire,c):
        self.wire=wire; self.cfg=c
        self.previous={};self.children=[]
        self.folder=Path(c['bo'])/'runtime/bmw-6wb'
        use10=bool(os.environ.get('F10_KSS'))
        self.bo03_005=not use10
        if use10:self.folder=Path(c['f10'])
        self.d=Path.cwd()
        sys.path.insert(0,c['hmi'])
        from hmiemu.families.bmw_6wb import recipe
        self.r=r=recipe.for_work(str(self.folder))
        r.MIPS_OPTS=list(r.MIPS_OPTS)
        if not use10:r.MIPS_OPTS[r.MIPS_OPTS.index('--fake-cause')+1]='80005720,8000A2D0,8000CD24,8000D004,8000D564'
        if not use10:r.MIPS_OPTS[r.MIPS_OPTS.index('--mep')+1]='8019A4B8:80FB6F64'
        r.MIPS_OPTS.append('--exits')
        if not use10:
            r.MIPS_STEP=120
            r.FR_IPC_STEP=5000
    def start(self,v):
        r=self.r
        with socket.socket() as sk:
            sk.bind(('127.0.0.1',0))
            port=sk.getsockname()[1]
        fr=[str(ROOT/'run_fr6.exe'),r.FR_IMAGE,r.FR_ARGS[0],str(10**15)]+r.FR_ARGS[1:]
        schedule_path=self.d/'car.txt'
        self.update(v)
        tables = schedule(dict(v,bo03_005=self.bo03_005))
        if not os.environ.get('F10_KSS'):
            # F25 trace, 130 frames, Data ID 92. The BO03 2C3 receiver
            # copies one counter byte. Its 1 s refresh is a bench interval.
            tables += '2A7=00F0FEFF14/4000000+950000!a1!k92\n2C3=00/50000000+975000!a0\n36E=00F0FEFF15/8000000+1025000!a1!k93\n0C1=00/50000000+3025000!a0\n0D7=00FF/10000000+1325000!a0\n30D=00F0FEFF14/8000000+1225000!a1!kD7\n31C=00F0FEFFFFFFFFFF/8000000+1425000!a1!kE0\n33B=000000000000/10000000+1525000!a1!k6B\n'
            # 0D7 body and interval match F25. 30D shares 2A7 framing and
            # 31C forwards byte 2. The latter two use bench idle values,
            # not a claim of a vehicle trace. 33B uses a six-byte idle probe
            # derived from BO03, not the MINI warning example. FR runs counters.
        schedule_path.write_text(tables,encoding='ascii')
        py=self.cfg['python']
        mc=[py,'-B','-u',str(ROOT/'board_mips.py'),str(10**13)]+r.MIPS_FILES+r.MIPS_OPTS+[
            '--ipc-sock','%d:%d:%s'%(port,r.MIPS_STEP*r.MIPS_SPEED,r.MIPS_IPC_FROM),
            '--frames',str(self.d),'--frames-ms','72','--frames-only',','.join(r.DISPLAYS.values())]
        common=dict(os.environ,PYTHONPATH=os.pathsep.join([self.cfg['hmi'],str(Path(self.cfg['hmi'])/'hmiemu/run')]),
                    ID6_CAN_MAPPING=self.wire.tag)
        if not os.environ.get('F10_KSS'):
            common.setdefault('IDEMU_F6_IPC','shared')
        fe=dict(r.FR_ENV,HUD_IPC='%d:%d:%d'%(port,r.FR_IPC_FROM,r.FR_IPC_STEP),HUD_CAN_FILE=str(schedule_path))
        if r.FR_IMAGE=='fr_flat.bin':
            fe.update(HUD_POKE='@6000000,31ff8=00',HUD_HASH_HALF='BDC04')
        me=dict(r.MIPS_ENV,MIPS_CAN_FILE=str(schedule_path))
        if (ROOT/'inic6.py').is_file() and not os.environ.get('IDEMU_NO_F6_MOST'):
            me.update(INSTRUMENT_MOST='1',MIPS_INIC_MHP='1',MIPS_INIC_REG='',MIPS_INIC_ANS='')
        for name,cmd,extra in [('fr',fr,fe),('mips',mc,me)]:
            with (self.d/(name+'.log')).open('wb') as log:
                child=sp.Popen(cmd,cwd=self.folder,env={**common,**extra},stdin=sp.DEVNULL,
                            stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
                self.children.append((name,child))
    def update(self,v):
        lost=drop_ids('6wb',v)
        frames=bo_frames(dict(v,bo03_005=self.bo03_005))
        if not os.environ.get('F10_KSS'):
            frames.update({0x2a7:bytes.fromhex('00F0FEFF14'),0x0d7:b"\x00\xff",0x30d:bytes.fromhex("00F0FEFF14"),0x31c:bytes.fromhex("00F0FEFFFFFFFFFF"),0x33b:bytes(6),0x2c3:bytes(1),0x0c1:bytes(1),0x36e:bytes.fromhex("00F0FEFF15")})
        for ident,data in frames.items():
            if ident in lost:data=b''
            if self.previous.get(ident)!=data:
                self.wire.can(ident,data)
                self.previous[ident]=data
    def packet(self,ident,tx=0):
        # Native bytes copied at C_CAN IF reads and transmissions.
        pos=9*1024*1024+16*(int(ident,16)+2048*tx)
        for _ in range(4):
            seq,n,data=struct.unpack_from('<II8s',self.wire.mem,pos)
            if not seq or not 1<=n<=8:return ''
            if not seq&1 and seq==struct.unpack_from('<I',self.wire.mem,pos)[0]:
                return data[:n].hex().upper()
        return ''
    def check(self):
        for name,p in self.children:
            if p.poll() is not None:raise RuntimeError('%s exit %s'%(name,p.returncode))
        rx,tx=self.wire.buses()
        b=self.wire.get(BOARD6)
        start=9*1024*1024+65536
        stamp,cfg,addr,hi,lo,mb,out,inp=struct.unpack_from('<8I',self.wire.mem,start)
        if stamp and not stamp&1 and stamp==struct.unpack_from('<I',self.wire.mem,start)[0]:
            b.setdefault('stats',{}).update(frTick=hi*2**32+lo,mb=mb,out=out,inp=inp)
            put,take,_,_,_,reject=struct.unpack_from('<6I',self.wire.mem,start+32)
            resets=struct.unpack_from('<I',self.wire.mem,start+100)[0]
            b['stats'].update(restarts=resets,waiting=(put-take)%60,rejected=reject)
        return dict(sent={f'{i:03X}':self.packet(f'{i:03X}') if d else '' for i,d in self.previous.items()},
                    last_tx={k:self.packet(k,1) for k in tx},rx=rx,tx=tx,board=b)
    def stop(self):
        for _,p in self.children:
            if p.poll() is None:p.terminate()
        for _,p in self.children:
            try:p.wait(.35)
            except sp.TimeoutExpired:pass

class ICFailure(RuntimeError):
    pass
class MFive:
    def __init__(self,wire,c):
        self.wire=wire;self.error=None;self.maps={};self.last={};self.prev={}
        self.profile=c[c['picked']+'_profile']
        self.ki_profile=None
        self.counter=None
        self.copy_scratch={}
        self.car_model=c['picked']
        self.tx={};self.can_last={};self.phase='booting'
        sys.path.insert(0,c['m5'])
        import web_engine as mw
        self.mw=mw
        self.engine=mw.Engine(self.event,seconds=0)
        self.engine.emitted={}
        self.engine.read_events=self.read_events
        # Both HIGH variants return UNKNOWN_METHOD to B011/9.
        # MID 006: an extra UDP CBS/8 reader stalls further B011 queries.
        # The original HU retains its own TCP 7/8 and subscriptions.
        # Avoid only supplemental UDP maintenance reads for this variant.
        self.engine.unavailable={(0xb011,9)} if self.profile['family']=='g30-high' else {(0xb011,8),(0xb011,9)}
        from netg import Ethernet
        self.net=Ethernet(self.engine)
        from gss6 import DisplayLink
        self.display_link=DisplayLink(self.profile)
        from reset6 import ResetGuard
        self.guard=ResetGuard(self.profile)
        self.engine.clock_ready=False
    def read_events(self,p,stopped,events_file,error_file):
        import json
        try:
            for line in p.stdout:
                try:e=json.loads(line)
                except ValueError:continue
                if e.get('event')=='ports':self.engine.ports=e
                if e.get('event') in ('ports','error','state') and events_file.tell()<262144:
                    events_file.write(line);events_file.flush()
                self.event(e)
        except Exception:
            traceback.print_exc()
            self.error='仪表帧接收失败'
        finally:
            stopped.set()
            events_file.close();error_file.close()
    def start(self,v):
        # Use one profile writer. The integrated UI may have created its own.
        if self.profile['family']=='g30-high' and not os.environ.get('IDEMU_IC_PROFILE') and not getattr(self,'pia',None):
            from profile6 import VehicleProfile
            self.ki_profile=VehicleProfile(self.car_model)
        self.update(v)
        import driveg
        if os.name=='nt':
            from canread6 import KssCounts
            self.counter=KssCounts()
            if self.profile['family']=='g30-high':
                from clocks6 import Pair
                self.clocks=Pair(self.counter.buf)
            elif self.profile['family']=='g30-mid':
                from clocks6 import MidClock
                self.clocks=MidClock(self.counter.buf)
            self.engine.ki_counters=self.counter.name
        self.engine.ki_wire=self.wire.tag
        driveg.start(self.engine,self.mw,self.profile)
    def event(self,e):
        if e.get('event')=='can' and e.get('dir')=='tx':
            ident=str(e.get('id','')).upper().zfill(3)
            self.tx[ident]=1+self.tx.get(ident,0)
            self.can_last[ident]=e.get('data','')
        if e.get('event')=='state':
            self.phase=e.get('state','')
            if self.phase=='stopped' and (self.tx or self.maps or 'processor' in str(e) or 'graphics' in str(e)):
                self.error='仪表处理器异常退出'
                from pathlib import Path
                root=Path(self.profile['runtime'])/self.profile['family']/'run'
                for k in ('kss.txt','gss.txt'):
                    try:
                        with (root/k).open('rb') as fh:line=fh.read(2048)
                    except OSError:continue
                    if any(term in line.lower() for term in (b'jit buffer',b'cannot set up guest memory',b'could not allocate',b'cannot allocate memory')):
                        self.error='仪表启动失败，Windows 可用提交内存不足'
                        break
        if e.get('event') in ('feed_error','error'):
            print(e);self.error='仪表数据传输失败'
        if e.get('event')!='frame' or not e.get('shared'):return
        from multiprocessing.shared_memory import SharedMemory
        display=e['display']; name=e['shared']
        if display not in ('cluster','hud'):return
        old=self.maps.get(display)
        if not old or old[0]!=name:
            if old:old[1].close()
            try:self.maps[display]=(name,SharedMemory(name=name,create=False))
            except FileNotFoundError:return
        block=self.maps[display][1]
        magic,w,h,n,seq=struct.unpack_from('<4sIIII',block.buf)
        if magic!=b'HMSF' or not w or not h or seq&1 or self.last.get(display)==(n,seq):return
        # The producer publishes a seqlock. Stage into a reusable surface
        # before acknowledging it. Never publish an incomplete source frame.
        from link6 import LIMIT
        size=w*h*3
        if not size or size>LIMIT[display] or size>len(block.buf)-20:return
        data=self.copy_scratch.get(display)
        if data is None or len(data)!=size:
            data=self.copy_scratch[display]=bytearray(size)
        memoryview(data)[:]=block.buf[20:20+size]
        if seq!=struct.unpack_from('<I',block.buf,16)[0]:return
        self.wire.frame(display,w,h,3,data,n)
        self.last[display]=(n,seq)
    def update(self,v):
        lost=drop_ids('m5',v)
        if lost!=set(self.engine.pcan_jobs):
            self.engine.pcan_jobs={i:{'due':float('inf')} for i in lost}
        prev=getattr(self.engine,'values',None) or {}
        self.engine.values=v
        if self.counter and self.profile['family']=='g30-mid' and self.counter.buf:
            from driveg import mid_thermistor
            struct.pack_into('<I',self.counter.buf,80,mid_thermistor(v['outside']))
        signal6=getattr(self.engine,'control_update6',None)
        if signal6 and (prev.get('rpm')!=v['rpm'] or prev.get('speed')!=v['speed']):
            signal6.set()
        self.net.tick(v)
        if self.ki_profile:self.ki_profile.update(v)
        pia=self.ki_profile or getattr(self,'pia',None)
        if pia and self.profile['family']=='g30-high':
            from profile6 import byte
            # PIA.0x13/08 (C90). Language comes from the Chinese head unit.
            pia.publish(6,byte(0xc90,v.get('language',11)),time.monotonic(),5.)
        if v.get('bc'):self.engine.bc_until=time.monotonic()+.08
    def check(self):
        if self.engine.p.poll() is not None:
            try:
                with Path('desktop-stderr.txt').open('rb') as fh:
                    fh.seek(max(0,os.fstat(fh.fileno()).st_size-4096))
                    tail=fh.read()
            except OSError:tail=b''
            if b'WinError 32' in tail and b'link.in' in tail:
                raise ICFailure('仪表运行文件正被占用（link.in），请关闭占用同一仪表的其他进程')
            raise ICFailure(self.error or '仪表处理器已退出（代码 %s）'%self.engine.p.returncode)
        if self.error: raise ICFailure(self.error)
        board=self.display_link.update()
        if self.ki_profile:board.setdefault('stats',{}).update(self.ki_profile.info())
        if board.get('running') and (self.tx or self.maps):self.engine.clock_ready=True
        census=self.counter.read() if self.counter else {}
        if census:
            board.setdefault('stats',{}).update(**census.pop('gl',{}),canRead=sum(census['rx'].values()),
                                                canPut=sum(census['accepted'].values()))
        if hasattr(self,'clocks'):
            board.setdefault('stats',{}).update(self.clocks.sample(
                self.engine.clock_ready and bool(board.get('stats',{}).get('records')) and 'cluster' in self.last))
        reset=self.guard.poll(board,self.wire.info('cluster')['seq'],self.engine.values)
        return dict(**census,reset=reset,ethernet=self.net.stats(),board=board,emitted=self.engine.emitted.copy(),tx=self.tx.copy(),
                    last_tx=self.can_last.copy(),phase=self.phase,
                    sent={k:('' if int(k,16) in self.engine.pcan_jobs else d) for k,d in self.engine.last_can.copy().items()})
    def stop(self):
        if self.counter:
            self.counter.close()
            self.counter=None
        if self.ki_profile:
            self.ki_profile.end()
            self.ki_profile=None
        self.net.close()
        self.engine.stop_event.set()
        try:self.engine.power('off')
        except OSError:pass
        if self.engine.p:
            try:self.engine.p.wait(.35)
            except sp.TimeoutExpired:pass

def main(kind,tag):
    w=Wire(tag);c=config()
    board=None;last=0
    try:
        deadline=time.monotonic()+8
        while True:
            cmd=w.get(COMMAND)
            if cmd:break
            if time.monotonic()>deadline:raise RuntimeError('host start timed out')
            time.sleep(.025)
        if cmd.get('stop'):return
        b=SixWB if kind=='6wb' else MFive
        c['picked']=kind
        board=b(w,c)
        v=merge(cmd['values'])
        board.start(v)
        while True:
            nextcmd=w.get(COMMAND)
            if nextcmd:cmd=nextcmd
            t=time.monotonic()
            if cmd.get('stop') or t-cmd['heartbeat']>20:break
            v=merge(cmd['values'])
            board.update(v)
            if t-last>=.28:
                detail=board.check()
                ready=bool(detail.get('board',{}).get('running')) if kind=='6wb' else bool(w.info('cluster')['seq'])
                w.publish(STATE,dict(state='on' if ready else 'boot',**detail))
                last=t
            w.wait_control()
    except BaseException as e:
        w.publish(STATE,dict(state='error',reason=str(e) if isinstance(e,ICFailure) else type(e).__name__))
        raise
    finally:
        if board is not None:board.stop()
        w.close()
if __name__=='__main__':main(*sys.argv[1:])
