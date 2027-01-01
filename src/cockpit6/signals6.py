"""F-series and G-series bus input for the two OEM instrument programs."""
import struct
DEFAULTS=dict(ignition='ON',engine_running=False,speed=0,rpm=0,gear='P',gear_number=1,drivelogic=1,
 drive_mode='comfort',fuel=65,coolant=90,oil=90,shift_level=0,shift_flash=False,turn_signal='off',
 headlight='off',fog_front=False,fog_rear=False,backlight=218,
 door_fl=False,door_rl=False,door_rr=False,hood=False,trunk=False,
 bc=False,loss=[],outside=22)
def merge(vals):
    return {**DEFAULTS,**vals}
def drop_ids(kind,v):
    assignments={'speed':(0x1a1,),'rpm':(0xf3,),'gear':(0x3fd,),
          'fuel':(0x349,),'terminal':((0x12f,) if kind=='6wb' else (0x03c,)),
          'mode':((0x3a7,) if kind=='6wb' else (0x3d8,)),
          'doors':(0x2fc,),'temp':(0x2c4,0x3f9),'turn':(0x1f6,),
          'lamps':(0x21a,0x224),'network':(0x510,)}
    if kind=='6wb':assignments.update(vdm=(0x33b,),acsm=(0xd7,),icm=(0x30d,),sas=(0x31c,),ecall2=(0xc1,),eps=(0x2a7,),ecall=(0x2c3,),abs_unit=(0x36e,))
    if kind in ('g30-high','g30-mid','m5'):
        assignments.update(eps=(0x2a7,),abs_unit=(0x36e,),dsc=(0x293,),ecall=(0x2c3,),egs=(0x1a0,))
    return {i for k in v['loss'] for i in assignments.get(k,())}
def bo_frames(v):
    gear={'P':0x20,'R':0x40,'N':0x60,'D':0x80,'S':0x81,'M':0x82}[v['gear']]
    digit=v['gear_number'] if v['gear'] in ('M','S') else 0
    on=v['ignition']=='ON'
    # BO03 007.003.005 maps 5 to vehicle state 1 (asleep). 8 is state 3
    # (KL-R): FR terminal bits 0x07, as distinct from 0x0f with KL15 on.
    t={'OFF':1,'ACC':8 if v.get('bo03_005') else 5,'ON':10}[v['ignition']]
    rpm=round(v['rpm']/10) if v['engine_running'] and on else 0
    speed=round(v['speed']*64) if on else 0
    bo03=v.get('bo03_005',False)
    # This BO03 accepts position 7 for the blue layout. Its ECO name
    # comes from the FES option in Blk300C. Position 8 falls back to Comfort.
    m={'comfort':3,'sport':4,'sport_plus':5,'eco':7,'comfort_plus':2,'eco_plus':7 if bo03 else 8}[v['drive_mode']]
    fuel=round(0x2500-(v['fuel']/100)*(0x2500-0x0200))
    lamps={'off':0,'position':1,'low':4,'high':6}[v['headlight']]
    lamps|=(32 if v['fog_front'] else 0)|(64 if v['fog_rear'] else 0)
    doors=(4 if v['door_fl'] else 0)|(64 if v['door_rl'] else 0)|(16 if v['door_rr'] else 0)
    # BO03 007.003.005, ST_COSP_FU_ENG, transmitted through the FR.
    # The DME supplies the 3-state display range and the 0..200 EDA value.
    # 0xC1 retains the upper two fields and selects the HMI default range.
    # Use the existing power model. 100 is coast, not a speed/RPM sample.
    if bo03:
        demand=v.get('model_percent',v.get('power',v.get('throttle',0)))
        eda=100+max(-100,min(100,round(demand))) if on and v['engine_running'] else 100
        scale=0xc1
    else:
        # I12 and legacy fixtures share this frame builder.
        eda,scale=0x37,0xcd
    return {
      0x510:bytes.fromhex('0000000000000010'),
      0x12f:bytes([0,0x80,0x80|t,0xdd,0xf1,1,0x30,6]),
      0x1a1:struct.pack('<BBHB',0,0xc0,speed,0x91),
      0xf3:(rpm<<12).to_bytes(3,'little')+bytes([0,0,0,0,0]),
      0x3fd:bytes([0,digit<<4,gear,0,255]),
      0x3a7:bytes([0,0,0,0,m,0,0,0]),
      0x349:struct.pack('<HH4B',fuel,fuel,4,4,4,4),
      0x2c4:bytes([0x8b,0xff,int(v['oil']+8),0xcd,0x5d,eda,scale,0]),
      0x3f9:bytes([0,0,0,0,int(v['coolant']+48),int(v['oil']+48),0,0]),
      0x21a:bytes([lamps,0,0xf7]),
      0x224:bytes([255,255,0 if v['headlight']=='off' else 0x10 if v['headlight']=='position' else 0x11,0xfd if v['headlight']=='high' else 0xfc,255,255,255,255]),
      0x202:bytes([v['backlight']]),
      0x1f6:bytes.fromhex(dict(off='00D0',left='11E1',right='21E1',hazard='31E1')[v['turn_signal']]),
      0x2fc:bytes([doors,(4 if v['hood'] else 0)|(32 if v['trunk'] else 0),0,0,0,0,0,1 if v['trunk'] else 0]),
      0x1ee:bytes([0x40 if v['bc'] else 0,0xfc]),
    }
def schedule(v):
    standard={0x510:(100,0,''),0x12f:(100,30000,'!a1!k44'),0x1a1:(20,50000,'!a1!kA9'),
              0xf3:(20,70000,'!a1!kA6'),0x3fd:(20,90000,'!a1!k39'),0x3a7:(200,200000,'')}
    lines=[]
    for j,(ident,data) in enumerate(bo_frames(v).items()):
        ms,delta,s=standard.get(ident,(100,50000*j,''))
        lines.append(f'{ident:03X}={data.hex().upper()}/{50000*ms}+{delta}{s}\n')
    return ''.join(lines)
