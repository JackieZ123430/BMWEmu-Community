"""Run an already-prepared G-series instrument. Local ports are those
announced by this session's private runner, never supplied by a browser."""
from pathlib import Path
import time, os, struct, socket, threading, subprocess, uuid, traceback
# 3317 006_016_000 physical ADC18, calibrated in half-degree steps.
# Outside the calibrated range clamp the input to the last valid sample.
_MID_NTC=(
    839,838,836,835,834,833,832,831,830,829,828,827,826,825,824,823,822,821,
    820,819,818,816,813,811,809,807,805,803,801,799,797,795,793,791,789,787,
    785,783,781,779,776,773,770,767,763,760,757,754,751,748,745,742,739,736,
    733,730,727,724,721,718,715,712,708,705,702,699,696,693,690,687,684,680,
    675,671,667,663,659,655,651,647,642,637,633,628,623,619,614,609,604,600,
    595,591,586,582,577,573,568,564,559,555,550,545,540,535,529,524,519,514,
    509,504,499,494,489,484,478,473,468,463,458,453,448,444,439,434,430,425,
    421,416,411,407,402,398,393,388,384,379,375,370,365,361,357,353,348,344,
    340,336,332,328,324,320,316,312,307,303,299,295,291,287,283,279,275,271,
    268,264,261,257,253,250,246,243,239,236,232,229,225,221,218,214,211,207,
    205)
def mid_thermistor(temp):
    return _MID_NTC[max(0,min(180,round((temp+40)*2)))]
def start(engine,cls,profile):
    env=dict(os.environ,HMIEMU_WORK=profile['runtime'],HMIEMU_PYTHON=str(cls.PYTHON),
             HMIEMU_SAME_PYTHON='1',HMIEMU_QEMU=str(cls.QEMU),HMIEMU_RUN_LIMIT='0',
             HMIEMU_DEV_BOARDLOG='0',HMIEMU_RENDER_STATS='1',PYTHONUNBUFFERED='1',
             HMIEMU_FRAME_SHM='idemu_kombi_'+uuid.uuid4().hex)
    env.pop('IDEMU_MID_IRC',None)
    if profile['family']=='g30-mid':
        env['IDEMU_MID_IRC']='1'
        # MID ADC15 and 17 monitor the supply. ADC5/6 monitor outputs,
        # channel 18 is the thermistor. Use the MID diagnostic operating
        # ranges on 27, 28 and 31 instead of tying every pin to supply.
        env['MINIKSS_ADC']='31'
        env['MINIKSS_ADCVAL']='250'
        env['MINIKSS_ADCCH']='18=%x,5=20,6=20,27=220,28=16a,31=1f2'%mid_thermistor(engine.values['outside'])
    env.pop('IDEMU_KI6_COUNTS',None)
    env.pop('IDEMU_PAIR_CLK',None)
    if profile['family']=='g30-high' and getattr(engine,'ki_counters',None):
        env['IDEMU_PAIR_CLK']='1'
    if getattr(engine,'ki_counters',None):env['IDEMU_KI6_COUNTS']=engine.ki_counters
    env['PATH']=cls.BIN+os.pathsep+env['PATH']
    command=[str(cls.PYTHON),'-B','-m','hmiemu','run',profile['family'],'--raw-pictures','--json','--work',profile['runtime']]
    if getattr(engine,'ki_wire',None) and (Path(__file__).parent/'lan6.py').is_file():
        env['IDEMU_G6_MAPPING']=engine.ki_wire
        command[2:4]=[str(Path(__file__).parent/'lan6.py')]
    ev=Path.cwd()/'desktop-events.jsonl'
    error=Path.cwd()/'desktop-stderr.txt'
    engine.events_file=ev.open('w',encoding='utf8')
    engine.error_file=error.open('w',encoding='utf8')
    engine.control_update6=threading.Event()
    engine.p=subprocess.Popen(command,cwd=profile['core'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=engine.error_file,
        text=True,encoding='utf8',creationflags=subprocess.CREATE_NO_WINDOW)
    engine.started=time.monotonic()
    threading.Thread(target=engine.read_events,args=(engine.p,engine.stop_event,engine.events_file,engine.error_file),
                     name='Kombi.GSS',daemon=True).start()
    threading.Thread(target=feed,args=(engine,cls,profile['family']),name='Kombi.KSS',daemon=True).start()

def feed(e,cls,family):
    """Send original family messages with the OEM counters and PCAN callbacks.
    Disabling one message stops that sender only, including on a clock catch-up.
    """
    sock=cls.udp_socket()
    try:
        settings=cls.load_controls(family)
        specs={s['name']:s for s in settings['messages']}
        # The 3317 table specifies a minimum of 5 for 2C3. MID actually
        # requires the full 8-byte PCAN payload to maintain eCall status.
        # At 5 the PCAN rolling callback is skipped and 299 times out.
        mid=family=='g30-mid'
        # The station identity is part of 3317's normal 380 receiver.
        # Use the existing HMIEmu definition and Message implementation.
        if mid and 'vehicle_number_380' not in specs:
            for template in cls.load_controls('g30-high')['messages']:
                if template['name']=='vehicle_number_380':
                    specs['vehicle_number_380']=template
                    break
        lengths={0x349:5,0x202:2,0x0df:2,0x3d8:2 if mid else 8,0x2fc:7 if mid else 8,0x2c3:8}
        # The bench supplies EPS, brake and eCall status channels. For
        # DSC and transmission monitoring, the original PCAN adapter has no
        # rolling callback. Use the same Message class as the OEM speed PDU.
        # Never change a Check Control entry here. The recipient alone
        # decides which events to publish after a missing message.
        def supervision(ident,initial,did):
            spec=dict(name='status_%03X'%ident,length=5,init=initial,
                      counter=dict(start_bit=8,length=4,min=0,max=14),
                      checksum=dict(algorithm='bmw-crc8',byte=0,data_id=did))
            return cls.Message(settings,spec,{})
        dsc=supervision(0x293,'00A0FEFF14','0x004c')
        egs=supervision(0x1a0,'0010FEFF14','0x00f1')
        messages={}; previous={};due={};last_misc=0;counter=0
        last_turn=None;last_bc=None;last_stalk=0;calibrated=False
        def emit(ident,data):
            if ident in lost:return
            if ident in lengths:
                n=lengths[ident];data=data[:n].ljust(n,b'\xff')
            if mid and ident==0x1a1:
                # 3317 velocity 1A1. Rolling indication and actual speed
                # travel in one PDU. Use the PCAN counter and checksum.
                if int.from_bytes(data[2:4],'little')>=0x33:
                    data=data[:4]+b'\x11'
                data=e.native.apply(ident,data)
            elif ident not in (0x1a1,0x293,0x1a0):data=e.native.apply(ident,data)
            sock.sendto(cls.pack_can(ident,data,ext=ident>0x7ff),('127.0.0.1',port))
            address=f'{ident:03X}'
            e.last_can[address]=data.hex().upper()
            e.emitted[address]=e.emitted.get(address,0)+1
        while e.p.poll() is None and not e.stop_event.is_set():
            if not e.ports:e.stop_event.wait(.02);continue
            port=e.ports['can'][0]['port']
            v=e.values;lost=e.pcan_jobs
            now=time.monotonic();on=v['ignition']=='ON';live=on and v['engine_running']
            # Separate terminal and drive state. The bench's active 03C
            # uses upper nibble 5 and vehicle state A. Leave counters and
            # CRC to the BMW callback, including when terminal 15 is off.
            state={'OFF':1,'ACC':5,'ON':10}[v['ignition']]
            group={'OFF':1,'ACC':1,'ON':5}[v['ignition']]
            params={'network_management_510':{},'vehicle_state_03C':{'vehicle_state':state,'counter_high':group},
                   'speed_1A1':{'speed':v['speed'] if on else 0},
                   'engine_0F3':{'rpm':v['rpm'] if live else 0,'engine_state':2 if live else 0}}
            if 'vehicle_number_380' in specs:params['vehicle_number_380']={}
            for key,values in params.items():
                if key not in messages or previous.get(key)!=values:
                    old=messages.get(key)
                    msg=cls.Message(settings,specs[key],values)
                    if old is not None:msg.n=old.n
                    previous[key]=values;messages[key]=msg
                if now>=due.get(key,0):
                    msg=messages[key]
                    emit(int(msg.m['id'],16),msg.next())
                    due[key]=now+specs[key]['cycle_ms']/1000
            if not on:calibrated=False
            if on and e.clock_ready and not calibrated and 0x39e not in lost:
                # BMWCluster V11.8.9. One time/date telegram per terminal cycle.
                t=time.localtime()
                emit(0x39e,bytes([t.tm_hour,t.tm_min,t.tm_sec,t.tm_mday,
                     t.tm_mon*16+15,t.tm_year&255,t.tm_year>>8,0xF2]))
                calibrated=True
            if mid and live and now>=due.get('engine_032',0):
                # Original PCAN engine running template #1. The callback
                # maintains its alive counter and checksum on every send.
                emit(0x032,bytes.fromhex('1EF4020000FCFFFF'))
                due['engine_032']=now+.075
            if now-last_misc>=.074:
                percent=max(0,min(100,v['fuel']))
                raw=round(0x2500-percent*.01*(0x2500-0x200))
                emit(0x349,struct.pack('<HH4B',raw,raw,4,4,4,4))
                oil=max(-8,min(170,v['oil']));water=max(-40,min(150,v['coolant']))
                emit(0x2c4,bytes([0x8b,0xff,int(oil+8),0xcd,0x5d,0x37,0xcd,counter&255]))
                emit(0x3f9,bytes([0,0,0,0,int(water+48),int(oil+48),0,0]))
                gmode={'comfort_plus':'comfort','eco_plus':'eco'}.get(v['drive_mode'],v['drive_mode'])
                for ident,data in cls.extra_frames(dict(v,drive_mode=gmode),counter):
                    if ident!=0x5c0:emit(ident,data)
                if on:
                    emit(0x2a7,bytes.fromhex('00F0FEFF14'))
                    emit(0x36e,bytes.fromhex('00F0FEFF14'))
                    emit(0x2c3,bytes.fromhex('02FEFFFFFFFEFFFF'))
                    if 0x293 not in lost:emit(0x293,dsc.next())
                    if 0x1a0 not in lost:emit(0x1a0,egs.next())
                counter+=1;last_misc=now
            turn=v['turn_signal']
            bc=now<e.bc_until
            if now-last_stalk>.3 or turn!=last_turn or last_bc!=bc:
                emit(0x1f6,cls.TURN_FRAMES[turn])
                emit(0x1ee,bytes([0x40 if bc else 0,0xfc]))
                last_turn=turn;last_bc=bc;last_stalk=now
            # A changed driving value wakes the producer immediately.
            # The family message definitions retain their own cycle times.
            e.control_update6.wait(.004)
            e.control_update6.clear()
    except Exception as ex:
        traceback.print_exc()
        e.event.emit({'event':'feed_error','text':repr(ex),'pid':e.p.pid})
    finally:sock.close()
