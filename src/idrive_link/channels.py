"""Vehicle inputs for the BMWEmu memory bus. Nothing is sent to a car.
The supplementary layouts follow pace8/link/{assist_can,body_codec,travel_can}.h.
647 is a VM record, never presented as a native BMW acknowledgement.
"""
import os, struct, time
SEAT = (0xdddd,0xc6da,0xc412,0x5212,0x7b69,0x2222)
PAUSE = {'seats':(0x3c0,), 'cruise':(0x1c3,), 'ahb':(0x36a,), 'extras':(0x647,),
         'distance':(0x2bb,), 'parking':(0x36f,), 'bc':(0x1ee,), 'lamps':(0x202,),
         'turn':(0xca,), 'water':(0x2c4,), 'oil':(0x3f9,)}
KIND_IDS = {'i8':{'terminal':(0x12f,0x3c),'mode':(0x3a7,),'network':(0x510,0x380)}}

def crc(data, initial=0, finish=0):
    v=initial
    for x in data:
        v ^= x
        for _ in range(8):
            v=((v<<1) ^ (0x1d if v&128 else 0))&255
    return v^finish

def supplemental(v,counter=0):
    pack=v.get('belts',2)&~12
    seats=SEAT[v.get('seatpreset',0)]
    opts=v.get('assist',0)
    speed=v.get('cruise',0)
    c=counter%15
    mode=opts & 7
    cruise=bytearray((0,0x40|c,0,0,0xc0,0,2,0))
    if mode:
        raw=(speed or 80)<<4
        if opts & 8:cruise[3]=0x11;raw|=10
        elif mode==1:cruise[3]=0x30;cruise[4]=0xc8;raw|=10
        else:cruise[2]=0x80;cruise[3]=0x11;raw|=11
        struct.pack_into('<H',cruise,6,raw)
    cruise[0]=crc(b'\x31\x00'+cruise[1:])
    sim=bytearray((0,0xd0|c,pack&255,pack>>8,opts,speed,0x47,1))
    sim[0]=crc(b'\x47\x06'+sim[1:])
    cm=int(v.get('road_cm',0)) & 65535
    road=bytes((0xf0|c,cm&255,cm>>8,0xf2))
    hold=v.get('brake',False) or v.get('auto_hold')==2
    park=bytes((0xf0|c,0x38,0,0x14 if hold else 0x15))
    turn={'off':0,'left':3,'right':4,'hazard':8}[v.get('turn_signal','off')]
    return {
        0x3c0: bytes((0x11,seats>>8,seats&255,0xfd,255,255,255,255)),
        0x1c3: bytes(cruise),
        0x36a: bytes((2 if v.get('auto_beam') else 0,))*8,
        0x647: bytes(sim),
        0x36f: bytes((crc(b'\xc9'+park,255,255),))+park,
        0x2bb: bytes((crc(road,255,0xde),))+road,
        0xca: bytes((255,255,0x11 if turn else 0,turn,255,255,255,255))
    }

def paused(kind,v,base):
    names=v['loss']
    if kind=='i8':
        raw={**v,'loss':[n for n in names if n not in KIND_IDS[kind]]}
    else:raw=v
    ids=set(base(kind,raw))
    for n in names:
        ids.update(PAUSE.get(n,()))
        ids.update(KIND_IDS.get(kind,{}).get(n,()))
    return ids

def connect(worker,kind):
    orig_drop=worker.drop_ids
    worker.drop_ids=lambda _kind,v:paused(kind,v,orig_drop)
    if kind=='6wb':
        import signals6
        before=worker.bo_frames
        def expanded(v):
            counter=int(time.monotonic()*10)%15
            return {**before(v),**supplemental(v,counter)}
        signals6.bo_frames=worker.bo_frames=expanded
        # BO03 originally sampled video RAM only once per 72 ms. Leave the
        # CPU's emulated clock and scheduler alone and sample the latest buffer.
        class LocalProcess:
            def __getattr__(self,k):
                import subprocess
                return getattr(subprocess,k)
            def Popen(self,args,*a,**kw):
                import subprocess
                if '--frames-ms' in args:
                    args=list(args)
                    args[args.index('--frames-ms')+1]='24'
                return subprocess.Popen(args,*a,**kw)
        worker.sp=LocalProcess()
    else:
        from g_stream import attach
        attach()
        old=worker.MFive
        class GSeries(old):
            def event(self,e):
                if os.environ.get('IDEMU_TRACE_CLOCK') and e.get('event')=='log' and 'renderer' in str(e):
                    print('video',str(e)[:350],flush=True)
                return super().event(e)
            def __init__(self,w,cfg):
                super().__init__(w,cfg)
                prev=self.mw.extra_frames
                def extra(v,counter):
                    yield from prev(v,counter)
                    yield from supplemental(v,counter).items()
                self.mw.extra_frames=extra
        worker.MFive=GSeries
