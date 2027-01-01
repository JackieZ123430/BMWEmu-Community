"""I12 display inputs for the virtual car, using the normal 64-byte SPI
connection. Never writes the firmware or device. KSS and GSS readback stay
distinct so a graphics update is never counted as a processed CAN request.
"""
from pathlib import Path
import time,struct
from datetime import datetime
MODE_IDS={'comfort':2,'sport':4,'sport_plus':4,'eco':7}
OFFSET=18432
MILES_PER_KM=1/1.609344
# 2375, coding block 3005 at 109B8C. 640D8 interpolates the active
# sender, 64970 normalizes it against 80 units. The last 4 units are
# outside the calibrated span. Keep the two raw channels independent.
TANK_CAPACITY=80
TANK_MARKS=(0,4,12,22,32,42,52,62,70,76)
TANK_ACTIVE=(5500,4250,3400,2800,2280,1820,1390,1050,850,680)
TANK_SECONDARY=(4650,4573,4283,4098,3939,3689,3366,3025,2792,2680)
def u16(n):return struct.pack('<H',max(0,min(65535,round(n))))
def u32(n):return struct.pack('<I',max(0,min(4294967295,round(n))))
def pack(data):
    b=bytearray()
    for num,value in data.items():
        if type(value) is int:value=bytes((value,))
        b.extend((len(value),num>>8,num&255))
        b.extend(value)
    if len(b)>62:raise ValueError('I12 packet length')
    out=bytes([len(b)])+b+b'\xff'*(62-len(b))
    return out+bytes([255-(sum(out)&255)])

def settings(row):
    """2376: independent speed (HMI #73) and distance (#74) selectors."""
    mph=row.get('range_unit')=='mi'
    mi=row.get('distance_unit')=='mi'
    return {0x10e7:1+int(mph),0x10e3:1+int(mi)}

# Carry the 0702 preferences on 11D6, plus I12-specific shift and sign.
# The SPI acknowledgement confirms delivery only. This I12 coding keeps
# the two lower range figures visible independently of the BC menu.
PIA_FLAGS={'show_shift':0x1,'show_range':0x2,'show_average':0x4,'show_avg_speed':0x8,
           'show_dest':0x10,'show_eta':0x20,'show_sign':0x40,
           'show_date':0x80,'show_speed':0x200,'show_mode':0x800,'show_instant':0x1000}

def instrument_menu(row):
    value=0x7ffe
    for name,mask in PIA_FLAGS.items():
        if row.get(name,True):value|=mask
        else:value&=~mask
    return value

def transmission(row):
    """Use the same gear, selector and program on both virtual buses."""
    mode=row.get('gear','P') if row.get('ignition','ON')=='ON' else 'P'
    num=min(9,max(0,int(row.get('gear_number') or 0))) if mode in ('S','M','D') else 0
    return num,{'P':1,'R':2,'N':3}.get(mode,4),{'S':1,'M':2}.get(mode,0)

def gear_message(row):
    """3FD, DLC 5. The existing CAN encoder supplies the counter and CRC."""
    num,selector,program=transmission(row)
    return bytes([0,num<<4,selector<<5|program,0,255])

def fuel_message(percent):
    """Inverse I12 sender curve. The original KSS decides reserve, range
    and check-control messages. No warning IDs or texts are overridden.
    """
    units=min(TANK_MARKS[-1],max(0,float(percent)*TANK_CAPACITY/100))
    idx=next(i for i in range(1,len(TANK_MARKS)) if units<=TANK_MARKS[i])
    frac=(units-TANK_MARKS[idx-1])/(TANK_MARKS[idx]-TANK_MARKS[idx-1])
    def code(series):
        return round(series[idx-1]+frac*(series[idx]-series[idx-1]))
    # 58886 unpacks two little-endian halfwords and one status byte.
    # In this coding the first sender's volume table is zero throughout.
    return struct.pack('<HHB',code(TANK_SECONDARY),code(TANK_ACTIVE),4)

def virtual_body_distance(row):
    """Use the same simulated car distance on the paired I12 input.
    Item 0 is the initial request. Only for the desktop model's local
    memory bus. The firmware evaluates its own service record.
    """
    distance=int(row.get('odometer',45230))
    if not 0<=distance<=999999:raise ValueError('I12 virtual distance')
    value=struct.pack('<I',distance)
    return bytes((0x48,0))+value+bytes((value[0]^value[2],value[1]^value[3]))

def gear_state(row,stage,serial):
    """Display-model status. 2375:32B20, 2376:5A4A58, 39BE20 and 39C070.

    The display consumes 14 bytes, including the same selector, program
    and gear as 3FD. The I12 automatic profile is 40/00/00. The final
    byte is the rotating display packet number, separate from CAN.
    """
    num,selector,program=transmission(row)
    running=(row.get('ignition','ON')=='ON' and row.get('engine_running',True)
             and row.get('rpm',0)>0 and 'rpm' not in row.get('loss',()))
    return bytes((0xb4,0xfa,stage,0x40,0,0,0,num,selector,program,2 if running else 0,0,0,serial&255))

def first_group4(stream):
    """Wait for the original graphics processor to start group 4."""
    start=stream.tell()
    data=stream.read(65536)
    limit=len(data)//64*64
    if limit!=len(data):stream.seek(start+limit)
    for offset in range(0,limit,64):
        packet=data[offset:offset+64]
        if packet[0]>62 or sum(packet)&255!=255:continue
        pos=1
        while pos+2<=packet[0]:
            end=pos+3+packet[pos]
            if end>packet[0]+1:break
            if packet[pos:pos+5]==b'\x07\x04\x81\xb4\xfa':return True
            pos=end
    return False

class Dispatch:
    def __init__(self,folder,bus):
        self.folder=Path(folder)
        self.bus=bus
        self.track=None
        self.mask=0
        self.resume=0
        self.seq=[0]*4
        self.last=[None]*4
        self.when=[-100.]*4
        self.input={}
        # Remember a bounded window of drive packets until GB returns 0xD0.
        # Slot offsets +4/+8 are exclusively written by the SPI controller.
        self.sent=[None]*512
        self.recent_units=[None]*32
        self.unit_selection=None
        self.last_clock=0
        self.last_trip=0
        self.probe=None
        self.gear_stream=None
        self.gear_ready=False
        self.gear_native=False
        self.gear_stage=0
        self.gear_sent=None
        self.menu_history=[None]*512
    def sync(self,now):
        if self.track is None:
            try:self.track=(self.folder/'accepted.tsv').open('rb',buffering=0)
            except FileNotFoundError:return
        while True:
            pos=self.track.tell()
            line=self.track.readline()
            if not line:return
            if not line.endswith(b'\n'):
                self.track.seek(pos)
                return
            ms,source,v,mask=line.split()
            old=self.mask
            self.mask=int(mask,16)
            if old!=15 and self.mask==15:self.resume=now+.16
    def emit(self,n,fields,now,interval):
        raw=pack(fields)
        if raw==self.last[n] and now-self.when[n]<interval:return
        base=OFFSET+n*128
        seq=(self.seq[n]+2)&0xfffffffe or 2
        if n==0:
            def number(key,scale):
                if key not in fields:return None
                return round(int.from_bytes(fields[key],'little')*scale,1)
            self.sent[seq//2&511]=(seq,number(0x109f,.1),number(0x10c5,10),now)
            self.menu_history[seq//2&511]=(seq,fields.get(0x11d6))
        if n==2 and 0x10e7 in fields and 0x10e3 in fields:
            self.recent_units[seq//2&31]=(seq,fields[0x10e7],fields[0x10e3])
        struct.pack_into('<I',self.bus,base,seq-1)
        self.bus[base+32:base+96]=raw
        struct.pack_into('<I',self.bus,base,seq)
        self.seq[n]=seq
        self.when[n]=now
        self.last[n]=raw
    def update_gear(self,now,row):
        # The local video hardware model does not supply the optional
        # display checksum peripheral. Leave the real 0481 response and all
        # diagnostics untouched. Supply just the display-model 0480 status
        # where the virtual KSS does not produce it. Start on the first
        # independent 0481, before the slower speed and range startup.
        if self.gear_native or 'gear' in row.get('loss',()):
            if self.gear_sent is not None:
                self.emit(3,{},now,0)
                self.gear_sent=None
            return
        if not self.gear_ready:
            if self.gear_stream is None:
                try:self.gear_stream=(self.folder/'kb.in').open('rb',buffering=0)
                except FileNotFoundError:return
            if not first_group4(self.gear_stream):return
            self.gear_ready=True
            self.gear_stream.close()
            self.gear_stream=None
        # Mode 2 is the normal initialization message. Wait for the
        # transport acknowledgement before entering mode 3 (running).
        if self.gear_stage!=3:
            count=struct.unpack_from('<I',self.bus,OFFSET+3*128+8)[0]
            self.gear_stage=3 if count>=2 else 2
        packet=gear_state(row,self.gear_stage,self.seq[3]//2)
        if self.gear_sent==packet[:-1] and now-self.when[3]<.035:return
        self.emit(3,{0x0480:packet},now,0.)
        self.gear_sent=packet[:-1]
    def update(self,now,row):
        if self.probe is None:self.update_gear(now,row)
        if self.mask!=15:self.sync(now)
        if self.mask!=15 or now<self.resume:return
        active=row.get('ignition','ON')=='ON'
        running=active and bool(row.get('engine_running',True)) and row.get('rpm',0)>0
        loss=set(row.get('loss',()))
        pct=round(max(-100,min(100,row.get('model_percent',row.get('throttle',0))))) if active else 0
        speed=round(float(row['speed'])*10) if active else 0
        rpm=round(float(row['rpm'])/10) if running else 0
        f={}
        if 'terminal' not in loss:f.update({0x1181:0x82 if active else 0x83,0x11c0:int(running)})
        if 'mode' not in loss:f[0x1088]=MODE_IDS.get(row.get('mode'),2)
        if 'extras' not in loss:f[0x10ea]=100+pct
        if 'speed' not in loss:
            f.update({0x109f:u16(speed),0x10a0:u16(speed*MILES_PER_KM),0x10f6:u16(speed),0x11bd:u16(speed)})
        if 'rpm' not in loss:f[0x10c5]=u16(rpm)
        # 11D6 carries preferences. The actual gear arrives separately
        # through group 4 and observes loss of the virtual 3FD feed.
        f[0x11d6]=u16(instrument_menu(row))
        # The virtual KSS has no battery-backed RTC and repeatedly
        # publishes 2000-01-01. Keep the local vehicle clock on the
        # existing periodic drive frame without adding an SPI transaction.
        when=datetime.now()
        f[0x10b7]=struct.pack('<H6B',when.year,when.month,when.day,when.hour,when.minute,when.second,1)
        self.emit(0,f,now,.028)
        if now-self.last_clock>=.10:
            self.last_clock=now
            g={}
            if 'temp' not in loss:
                t=float(row.get('outside',22.0))
                g.update({0x1085:struct.pack('<h',round(t*10)),0x1086:struct.pack('<h',round(t*1.8+32))})
            if 'distance' not in loss:
                odo=row.get('odometer',45230);trip=row.get('trip_km',0)
                g.update({0x10dc:u32(odo),0x10dd:u32(odo*MILES_PER_KM),0x11ba:u32(trip*10),0x11bb:u32(trip*10*MILES_PER_KM)})
            self.emit(1,g,now,1.3)
        units=settings(row)
        if units!=self.unit_selection or now-self.last_trip>=.10:
            self.last_trip=now
            self.unit_selection=units
            # The speed callback (0x202e90) reads 0x109f/10a0. Odometer,
            # trip and both range figures (0x200870, 0x20befc, 0x2080c0,
            # 0x208228) select a separate set of km/mi pairs.
            j=units.copy()
            if 'fuel' not in loss:
                distance=row.get('range_km',380)
                ev=row.get('electric_km',55)
                j.update({0x10a3:u32(distance),0x10a4:u32(distance*MILES_PER_KM),0x10a5:u32(ev),0x10a6:u32(ev*MILES_PER_KM),
                          0x108d:u16(row.get('consumption',7.5)*10)})
            self.emit(2,j,now,1.9)
        if self.probe is not None:self.emit(3,self.probe,now,.8)
        self.input=dict(speed=speed/10 if 'speed' not in loss else None,rpm=rpm*10 if 'rpm' not in loss else None,mode=f.get(0x1088),power=pct)
    def status(self):
        result=dict(target=self.input,connected=bool(struct.unpack_from('<I',self.bus,16)[0]))
        result['gearSource']='KSS' if self.gear_native else 'display model' if self.gear_sent is not None else 'idle'
        result['gearStage']=self.gear_stage
        for n,key in enumerate(('drive','time','range','test' if self.probe is not None else 'gear')):
            seq,ack,count=struct.unpack_from('<III',self.bus,OFFSET+n*128)
            result[key]=dict(submitted=seq//2,ack=ack//2,received=count)
            if n==0 and count and ack:
                packet=self.sent[ack//2&511]
                if packet and packet[0]==ack:
                    result['accepted']=dict(sequence=ack//2,speed=packet[1],rpm=packet[2],sentAt=round(packet[3],3))
                    menu=self.menu_history[ack//2&511]
                    if menu and menu[0]==ack and menu[1] is not None:
                        result['acceptedMenu']='%04X'%int.from_bytes(menu[1],'little')
            if n==2 and count and ack:
                packet=self.recent_units[ack//2&31]
                if packet and packet[0]==ack:
                    result['acceptedUnits']=dict(sequence=ack//2,speed='mph' if packet[1]==2 else 'km/h',
                                                 distance='mi' if packet[2]==2 else 'km')
        return result
    def close(self):
        if self.track is not None:self.track.close()
        if self.gear_stream is not None:self.gear_stream.close()
