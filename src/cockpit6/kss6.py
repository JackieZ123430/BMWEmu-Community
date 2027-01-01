"""Local BO03 007_003_005 ports, at the native scheduler boundary.

The two processors and the stock second display window handle the tachometer,
speedometer, fuel scales and gear. The bench supplies vehicle data absent from
blank EEPROM.
"""
import time, os, struct
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_RA
from link6 import COMMAND, BOARD6
from signals6 import merge

def u16(i):return struct.pack('>H',round(i)&65535)
def records(v):
    losses=v['loss']
    mode=v.get('chassis_mode') or {'comfort':3,'eco':7,'sport':4,'sport_plus':5,'comfort_plus':2,'eco_plus':7}[v['drive_mode']]
    lang=v.get('language',11)
    odo=v.get('odometer',45230)
    km=v.get('range_km',380)
    level=v['fuel']
    rate=v.get('consumption',7.5)
    dist=round(km)
    pia=v.get('pia',0x3ffe)|(0x4000 if v.get('magnifier',True) else 0)
    data={
        0xf6:u16(pia), 0x00:bytes([int(v['headlight']!='off')]),
        0xee:b'\x01', 0xe7:bytes([lang]),
        0x4c:struct.pack('>hB',round(v['outside']*10),0),
        0x50:struct.pack('>BII',0,round(odo),0),
    }
    if 'mode' not in losses:data[0x6e]=bytes([mode,0])
    if 'fuel' not in losses:
        data.update({0x18:u16(dist),0x19:u16(km),0x11:u16(rate*100),0x12:u16(rate*100),0xfc:u16(level*10)})
    if 'temp' not in losses:data[0xfe]=u16(v['oil'])
    # BO03 settings + native RX v1
    unit_range=2 if v.get('range_unit')=='mi' else 1
    unit_distance=2 if v.get('distance_unit')=='mi' else 1
    data[0xeb]=bytes([unit_range])
    data[0xee]=bytes([unit_distance])
    if unit_distance==2 and 0x18 in data:
        # 0x19 stays in kilometres, 0x18 uses the display distance unit.
        data[0x18]=u16(int.from_bytes(data[0x18],'big')/1.609344)
    pia=int.from_bytes(data[0xf6],'big')
    for field,mask in (('magnifier',0x4000),('show_speed',0x0200)):
        if field in v:pia=(pia|mask) if v[field] else (pia&~mask)
    data[0xf6]=u16(pia)
    return data

def coding300c(v,raw):
    # BO03 007.003.005: the FES list contains up to 14 (mode, option)
    # nibbles at 15:29. Keep the car's own complete coding, adjusting
    # only the existing position-7 ECO entry for the chosen FES profile.
    if raw is None or len(raw)!=40:return None
    if v.get('drive_mode') not in ('eco','eco_plus') or 'mode' in v.get('loss',()):return raw
    for i in range(15,29):
        pos,opt=raw[i]>>4,raw[i]&15
        if not 1<=pos<=7 or not 1<=opt<=12:break
        if pos==7:
            if opt not in (6,7):break
            new=0x77 if v['drive_mode']=='eco_plus' else 0x76
            if raw[i]==new:break
            return raw[:i]+bytes([new])+raw[i+1:]
    return raw

def coding3000(v,raw):
    """Preserve all unknown bytes in the last real Blk3000. Never invent it."""
    if raw is None or len(raw)!=34:return None
    out=bytearray(raw)
    dual=(v.get('range_unit','km')!=v.get('distance_unit','km'))
    enabled=v.get('show_speed',bool(v.get('pia',0x3ffe)&0x0200))
    out[19]=1  # allow the original F6.14 zoom selector
    out[24]=(2 if dual else 1) if enabled else 0
    return bytes(out)

def install(uc,w,sx,todo,frame=None):
    if os.environ.get("F10_KSS"):return
    tick=0x8005d898 # DRAWCONTROLLER_TaskBodyLoopBody, before HmiScheduler_Process
    router=0x80065670 # PDURouter_receive_callback
    slot=0x1b001800 # two short records on the emulator's own peripheral page
    pending=[]; cache={}; latest={};current={}
    state=[0,None,0,0]; ids={};last_clock=[0]
    regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_RA)
    diag=bool(os.environ.get('F_KSS_TRACE'))
    def info():
        def rd(p,n=1):return int.from_bytes(uc.mem_read(p,n),'little')
        return dict(draw=rd(0x4a8824,4),eq=rd(0x868b1e),pre=rd(0x8686d8),post=rd(0x868844),
                    hmi=rd(0x4a8b44,4),accept=rd(0x4a8a14,4),lang=rd(0x634fbe),
                    fontOffset=rd(0x4cfbd4,4),blk=rd(0xf9ba98,2),timeLang=rd(0x9e46d6),clock=cache.get(0x32,b'').hex(),
                    task=rd(0x868898),issue=issue.copy(),ipcRecv=rd(0xfb7104,4),ipcFail=rd(0x4a8b60,4),
                    tLast=rd(0xf6bd90,4),sent13=ids.get('13',0),sent92=ids.get('92',0),sent55=ids.get('55',0))
    # The firmware chooses a font bank once, when it receives the
    # Blk3008 coding group. Preserve units, date and all non-language bits.
    # E7 changes a text collection only. The PIA language is one-based.
    config3008=[None]
    issue={}
    def log_issue(cpu,address,size,user):
        issue.update(n=issue.get('n',0)+1,caller='%08X'%(cpu.reg_read(UC_MIPS_REG_RA)&0xffffffff),
                     line=cpu.reg_read(UC_MIPS_REG_A1)&65535,code=cpu.reg_read(UC_MIPS_REG_A2)&65535)

    uc.hook_add(UC_HOOK_CODE,log_issue,begin=sx(0x8005ad10),end=sx(0x8005ad10))
    config3000=[None]
    config300c=[None]
    rx6={}
    def publish6(cpu,v,t,source):
        diagnostics=info()
        diagnostics.update(rx6)
        diagnostics['publishSource']=source
        # Draw age and incoming telemetry are independent. Never convert an
        # RX update into an indication that the guest completed a new frame.
        if frame is not None and hasattr(frame,'read_scanout'):
            diagnostics.update(frame.read_scanout(t))
        message6=dict(running=True,stats=diagnostics,gear=cpu.mem_read(0x5aea10,4).hex(),pdu=dict(latest),
            counts=dict(ids),stamp=t)
        w.publish(BOARD6,message6)
    def point(cpu,address,size,user):
        if not pending:
            if state[1] is not None:
                for reg,r in zip(regs,state[1]):cpu.reg_write(reg,r)
                state[1]=None
                return
            if int.from_bytes(cpu.mem_read(0x4a8b44,4),'little')!=5:return
            if frame is not None:frame()
            cmd=w.get(COMMAND)
            if 'values' not in cmd:return
            v=merge(cmd['values']);current.update(v)
            t=time.monotonic()
            refresh=t-state[0]>=1.2
            if refresh:state[0]=t
            rx6['drawAt']=t
            if t-state[2]>.065:
                state[2]=t
                publish6(cpu,v,t,'draw')
            msgs=records(v)
            if config300c[0] is not None:
                msgs[0xb6]=coding300c(v,config300c[0])
            cfg=coding3000(v,config3000[0])
            if cfg is not None:msgs[0xaf]=cfg
            # Re-send only when the native coding packet was observed.
            if config3008[0] is not None:
                msgs[0xb3]=config3008[0]
            for key in list(cache):
                if key not in msgs:
                    cache.pop(key)
            for key,data in msgs.items():
                if (refresh and key not in (0xb3,0xaf,0xb6)) or data!=cache.get(key):
                    cache[key]=data
                    pending.append((key,data))
            if not pending:return
            state[1]=[cpu.reg_read(reg) for reg in regs]
        key,data=pending.pop(0)
        cpu.mem_write(slot,data+b'\0')
        cpu.reg_write(UC_MIPS_REG_A0,key)
        cpu.reg_write(UC_MIPS_REG_A1,sx(0x80000000+slot))
        cpu.reg_write(UC_MIPS_REG_A2,len(data))
        cpu.reg_write(UC_MIPS_REG_RA,sx(tick))
        todo.append(('instrument',router))
        cpu.emu_stop()
    uc.hook_add(UC_HOOK_CODE,point,begin=sx(tick),end=sx(tick))
    observed=(0x01,0x02,0x03,0x04,0x12,0x13,0x15,0x18,0x2d,0x2e,0x30,0x31,0x32,0x3c,0x4c,0x50,
              0x51,0x52,0x55,0x59,0x5d,0x62,0x63,0x67,0x68,0x69,0x6a,0x6e,0x79,0x7b,0x81,0x8a,0x92,0xc5,0xe2,0xe3,0xe7,0xb3,0xf6,0xfb,0xfc,0xfe)
    # BO03 .005 native HUD traffic. Count profile/coding blocks without
    # copying their contents. Keep raw short state bytes and any validity byte.
    hud_sizes = {0xb7:84, 0xc9:3, 0xe4:1, 0xe5:1, 0xe6:1,
                 0x123:1, 0x126:8, 0x127:1, 0x128:3, 0x129:1, 0x132:73}
    def incoming(cpu,address,size,user):
        if cpu.reg_read(UC_MIPS_REG_RA)&0xffffffff==tick:return
        ident=cpu.reg_read(UC_MIPS_REG_A0)&65535
        sz=cpu.reg_read(UC_MIPS_REG_A2)&65535
        if ident in (0x13,0x92) and sz!=(5 if ident==0x13 else 3):return
        if ident==0xb6:
            if sz!=41:return
            config300c[0]=bytes(cpu.mem_read(cpu.reg_read(UC_MIPS_REG_A1)&0x1fffffff,40))
            cache[ident]=coding300c(current,config300c[0])
        if ident==0xaf:
            if sz!=35:return
            config3000[0]=bytes(cpu.mem_read(cpu.reg_read(UC_MIPS_REG_A1)&0x1fffffff,34))
            if ident in cache:
                # Rebase subsequent native coding transfers, preserving changes
                # to unrelated configuration fields even during a new session.
                cache[ident]=coding3000(current,config3000[0])
        if ident in hud_sizes and ident not in cache:
            expected = hud_sizes[ident]
            if sz in (expected, expected + 1):
                key = '%02X' % ident
                ids[key] = ids.get(key, 0) + 1
                if expected <= 8:
                    ptr = cpu.reg_read(UC_MIPS_REG_A1) & 0x1fffffff
                    latest[key] = bytes(cpu.mem_read(ptr, sz)).hex()
            return
        if not 1<=sz<=81 or (ident not in observed and ident not in cache):return
        buf=bytes(cpu.mem_read(cpu.reg_read(UC_MIPS_REG_A1)&0x1fffffff,sz))
        key='%02X'%ident
        ids[key]=ids.get(key,0)+1
        if ident in (0x13,0x92):
            # A command, a DRAW call or a malformed packet cannot be a reading.
            stamp6=time.monotonic()
            prior6=rx6.get('rx'+key+'At')
            if prior6 is not None:rx6['rx'+key+'GapMs']=round((stamp6-prior6)*1000,2)
            rx6['rx'+key+'At']=stamp6
            raw6=buf.hex()
            changed6=latest.get(key)!=raw6
            latest[key]=raw6
            if changed6 and state[2] and current:
                publish6(cpu,current,stamp6,'rx'+key)
        elif len(buf)<=14:latest[key]=buf.hex()
        if ident==0xb3 and sz==3:
            lang=current.get('language',11)-1
            config3008[0]=bytes([(buf[0]&0xc0)|(lang&0x3f),buf[1]])
            cache[ident]=config3008[0]
        if ident==0xe7 and sz==2:
            cache[ident]=bytes([current.get('language',11)])
        value=cache.get(ident)
        if value is None or len(value)+1!=sz:return
        cpu.mem_write(slot+128,value+b'\0')
        cpu.reg_write(UC_MIPS_REG_A1,sx(0x80000000+slot+128))
    uc.hook_add(UC_HOOK_CODE,incoming,begin=sx(router),end=sx(router))
