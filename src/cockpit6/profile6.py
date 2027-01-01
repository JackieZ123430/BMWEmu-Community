"""Profile settings transported on the local IC HIGH user data channel.
Port 0x13 in the F90 display image, signal descriptors at file 0x9511484.
Leave speed, engine rpm, coding and live traffic to both original CPUs.
"""
import mmap, os, struct, time, uuid

def body(key,data):
    c=0
    for b in data+b'\0':
        c^=b
        for _ in range(8):c=((c<<1)^(0x1d if c&128 else 0))&255
    frame=struct.pack('>HHHB',0xbabe,(len(data)+1)*4,key,c)+data+b'\0'
    return frame.ljust((len(frame)+3)&~3,b'\xff')

def byte(key,num):return body(key,bytes([num]))

class VehicleProfile:
    def __init__(self,kind):
        self.m=kind=='m5'
        self.name='IDEMU_IC_'+uuid.uuid4().hex
        self.buf=mmap.mmap(-1,4096,tagname=self.name)
        os.environ['IDEMU_IC_PROFILE']=self.name
        self.slots={};self.limit={};self.seq=0;self.start=time.monotonic()
    def end(self):
        if os.environ.get('IDEMU_IC_PROFILE')==self.name:os.environ.pop('IDEMU_IC_PROFILE',None)
        self.buf.close()
    def info(self):
        connected,ready,sent,synced=struct.unpack_from('<IIII',self.buf)
        return dict(piaLocal=connected,piaReady=ready,piaSent=sent,linkSynced=synced)
    def publish(self,lane,content,now,period=4.):
        if self.slots.get(lane)==content and now<self.limit[lane]:return
        if not content or len(content)>48 or len(content)%4:raise ValueError('PIA user data size')
        offset=128+96*lane
        self.seq=(self.seq+2) & 0xfffffffe or 2
        struct.pack_into('<I',self.buf,offset,self.seq-1)
        struct.pack_into('<I',self.buf,offset+8,len(content))
        self.buf[offset+16:offset+16+len(content)]=content
        struct.pack_into('<I',self.buf,offset,self.seq)
        self.slots[lane]=content
        self.limit[lane]=now+period
    def update(self,v):
        now=time.monotonic()
        miles=v.get('distance_unit')=='mi'
        mph=v.get('range_unit')=='mi'
        self.publish(0,byte(0xc60,1+miles)+byte(0xd20,1+mph)+byte(0xd30,1+miles),now,2.)
        # IC_HIGH PIA. Bit 12 selects SpeedDigital. Bit 1 enables guidance.
        select=0x9667 if self.m else 0x1667
        if not v.get('show_speed',True):select&=~0x1000
        if not v.get('guide',True):select&=~2
        self.publish(1,body(0xc20,select.to_bytes(2,'big'))+byte(0xcd0,2),now,2.)
        # The test EEPROM has no odometer or driving profile. Use the common
        # simulated vehicle for distance, remaining range and air temperature.
        # All writes go to the currently running display process only.
        def number(key,x,size=4):
            return body(key,max(0,min(int(x),(1<<(8*size))-1)).to_bytes(size,'big'))
        km=v.get('odometer',0)
        distance=v.get('range_km',0)
        mi=lambda x:round(x/1.609344)
        range_data=(number(0x280,distance)+number(0x290,mi(distance))+
                    number(0x300,distance)+number(0x310,mi(distance)))
        self.publish(2,range_data,now,1.5)
        self.publish(3,number(0x3c0,km)+number(0x3e0,mi(km)),now,4.)
        c=v.get('outside',22)
        self.publish(4,body(0x640,struct.pack('>h',round(c*10)))+
                        body(0x650,struct.pack('>h',round(c*1.8+32))),now,4.)
        t=time.localtime()
        fields=struct.pack('>HBBBBBB',t.tm_year,t.tm_mon,t.tm_mday,t.tm_hour,t.tm_min,0,1)
        self.publish(5,body(0x980,fields),now,8.)
