"""One virtual car, one authoritative set of inputs. No physical bus driver."""
import math,struct,time
from .signals6 import merge,drop_ids
from .netg import head_data

CIC='bmw-cic-high'
ID4='nbt-evo-id4-full-lab'
ID5='x5-f15-id5'
G30='better-nbt-g30'
ID6='better-nbt-f30'
MODELS={CIC:('6wb',),ID4:('6wb',),ID5:('6wb',),
        G30:('g30-mid','g30-high','m5','6wb'),ID6:('6wb','g30-mid','g30-high','m5')}
TERMINALS=(0,65,69,85)
GEARS=('P','R','N','D','S','M')
MODES=('comfort','sport','eco','sport_plus','eco_plus','comfort_plus')
SIGNALS={'speed':'vehicle_speed','rpm':'engine_rpm','consumption':'fuel_consumption',
         'coolant':'coolant_temp','outside':'outside_temp','odometer':'odometer',
         'door_fl':'door_driver','door_rl':'door_rear_driver',
         'door_rr':'door_rear_passenger','hood':'hood_open','trunk':'trunk_open',
         'belt_fl':'seatbelt_driver','brake':'parking_brake',
         'steering':'steering_angle','throttle':'accelerator_pos'}
LIMITS=dict(speed=(0,300),rpm=(0,8000),fuel=(0,100),oil=(-8,170),coolant=(-40,130),
            outside=(-40,60),odometer=(0,999999),range_km=(0,1999),consumption=(0,40),
            gear_number=(1,8),drivelogic=(1,3),backlight=(0,255),shift_level=(0,15),
            steering=(-720,720),throttle=(0,100))
PICK=dict(terminal=TERMINALS,drive_mode=MODES,turn_signal=('off','left','right','hazard'),
          gear=GEARS,headlight=('off','position','low','high'))
FLAGS=set('door_fl door_rl door_rr hood trunk belt_fl brake fog_front fog_rear shift_flash selfcheck magnifier'.split())
LOSSES=('speed','rpm','gear','fuel','terminal','mode','doors','temp','turn','lamps','network','eps','abs_unit','dsc','ecall','egs','ecall2','acsm','icm','sas','vdm')
def checked(data):
    if not isinstance(data,dict) or not data:raise ValueError('仪表输入为空')
    out={}
    for k,x in data.items():
        if k in LIMITS:
            a,b=LIMITS[k]
            if type(x) in (float,int) and a<=x<=b:
                out[k]=round(x,1) if k in ('consumption','outside') else round(x)
                continue
        elif k in PICK and type(x)==type(PICK[k][0]) and x in PICK[k]:out[k]=x;continue
        elif k in FLAGS and type(x) is bool:out[k]=x;continue
        elif k=='loss' and type(x) is list and len(x)<=len(LOSSES) and all(i in LOSSES for i in x):
            out[k]=list(dict.fromkeys(x));continue
        raise ValueError('该仪表输入无效或超出范围')
    return out

def online(rt):
    event=getattr(rt,'stop_ev',None)
    return rt.state=='running' and not (event and event.is_set())

def getbus(rt):
    return None if rt.id==CIC else getattr(rt,'can',None)

def read_can(bus,name,default):
    try:
        n=bus.get_signal(name)
        if type(n) in (int,float,bool) and math.isfinite(n):return n
    except (KeyError,AttributeError):pass
    return default

class Car:
    def __init__(self,rt,kind,controller):
        self.rt=rt;self.kind=kind;self.c=controller
        self.cic=rt.id==CIC
        self.values=merge(dict(terminal=69,odometer=45230,consumption=7.5,range_km=380,belt_fl=True,
            brake=False,steering=0,throttle=0,magnifier=True,selfcheck=False))
        self.bc=0;self.announced=set();self.next_head=0;self.head={}
        self.last_gear=0;self.submitted=None
    def sample(self):
        # The registry replaces failed controllers. Never read a retired rack.
        if self.c.closed or getattr(self.rt,'_factory_kombi',self.c) is not self.c:
            from fseries_cc import controller
            self.c=controller(self.rt)
        v=self.values
        bus=getbus(self.rt)
        if self.cic:
            with self.c.lock:
                p=self.c.parking
                if p:
                    if p.term!=v['terminal']:v['rpm']=800 if p.term==85 else 0
                    v['terminal']=p.term
                    gear=p.gear
                else:gear=0
        elif bus:
            v['terminal']=int(read_can(bus,'terminal_state',v['terminal']))
            gear=int(read_can(bus,'gear_position',0))
            for k,n in SIGNALS.items():
                x=read_can(bus,n,v[k])
                if k in FLAGS:v[k]=bool(x)
                else:
                    a,b=LIMITS[k]
                    v[k]=round(max(a,min(b,x)),1) if k in ('consumption','outside') else round(max(a,min(b,x)))
            v['fuel']=round(max(0,min(100,read_can(bus,'fuel_level',31)*100/62)))
            mode=int(read_can(bus,'driving_mode',0))
            if 0<=mode<len(MODES):v['drive_mode']=MODES[mode]
            if read_can(bus,'hazard',0):v['turn_signal']='hazard'
            elif read_can(bus,'turn_left',0):v['turn_signal']='left'
            elif read_can(bus,'turn_right',0):v['turn_signal']='right'
            else:v['turn_signal']='off'
            if read_can(bus,'headlight_high',0):v['headlight']='high'
            elif read_can(bus,'headlight_low',0):v['headlight']='low'
            elif v['headlight']!='position':v['headlight']='off'
        else:gear=GEARS.index(v['gear'])
        if gear!=3 or v['gear'] not in ('S','M'):
            if 0<=gear<len(GEARS):v['gear']=GEARS[gear]
        v['ignition']='ON' if v['terminal']>=69 else 'ACC' if v['terminal'] else 'OFF'
        v['engine_running']=v['terminal']==85 or (v['rpm']>0 and v['terminal']>=69)
        return dict(v)
    def _cic_send(self,f,i,n,payload):
        from fseries_cc.pdc_control import cic_packet
        if (f,i) not in self.announced:
            self.rt.most_send(bytes((0,12,7,1,0,1,0,0,1,2,f,i)).hex())
            self.announced.add((f,i))
        self.rt.most_send(cic_packet(f,i,n,bytes(payload)))
    def _cic_apply(self,d):
        p=self.c.parking
        if 'terminal' in d:
            t=d['terminal']
            if t<69:p.command(dict(key='terminal',value=t))
            self._cic_send(5,0,0x220,[0,0,int(t!=0),int(t>=69),int(t==85),0,0,0])
            self._cic_send(0xd1,2,0x430,[0 if t==0 else 4 if t==65 else 3])
            self._cic_send(0xd1,2,0x432,[int(t>0)])
            if t>=69:p.command(dict(key='terminal',value=t))
        if 'drive_mode' in d:
            self._cic_send(5,0,0xc73,bytes.fromhex(('03010101','04020201','07040104','05020202','08040104','02010301')[MODES.index(d['drive_mode'])]))
        if 'rpm' in d:self._cic_send(5,0,0xcbe,struct.pack('>H',d['rpm']))
        if 'gear' in d:
            g=min(3,GEARS.index(d['gear']))
            if (p.gear==1)!=(g==1):p.command(dict(key='reverse',value=g==1))
            p.gear=g
            if g!=1:p.restore=g
            p.force=True
            self._cic_send(5,0,0x22c,[g])
    def apply(self,data):
        d=checked(data);v=self.sample()
        if self.kind!='6wb' and set(d)&{'selfcheck','magnifier'}:raise ValueError('仅适用于 F 系 6WB')
        if 'rpm' in d and d['rpm'] and 'terminal' not in d and v['terminal']!=85:d['terminal']=85
        if 'terminal' in d:
            if d['terminal']!=85:d['rpm']=0
            elif 'rpm' not in d:d['rpm']=max(800,v['rpm'])
            if d['terminal']<69:d.update(speed=0,gear='P')
        if d.get('gear')=='R' and d.get('terminal',v['terminal'])<69:raise ValueError('请先点火')
        if self.cic:
            with self.c.lock:self._cic_apply(d)
        else:
            bus=getbus(self.rt)
            if not bus:raise ValueError('主机 CAN 尚未启动')
            av=getattr(self.rt,'audio4',None)
            ctrl=getattr(getattr(av,'controls',None),'vehicle',None)
            changes={}
            for k,n in (('terminal','terminal_state'),('drive_mode','driving_mode')):
                if k in d:
                    x=MODES.index(d[k]) if k=='drive_mode' else d[k]
                    if ctrl:
                        with av.lock:ctrl.change(n,x)
                    else:changes[n]=x
            for k,n in SIGNALS.items():
                if k in d:changes[n]=int(d[k]) if k in FLAGS else d[k]
            if 'gear' in d:changes['gear_position']=min(3,GEARS.index(d['gear']))
            if 'fuel' in d:changes.update(fuel_level=d['fuel']*.62,fuel_level_2=d['fuel']*.62)
            if 'headlight' in d:changes.update(headlight_low=int(d['headlight'] in ('high','low')),headlight_high=int(d['headlight']=='high'))
            if 'turn_signal' in d:changes.update(turn_left=int(d['turn_signal']=='left'),turn_right=int(d['turn_signal']=='right'),hazard=int(d['turn_signal']=='hazard'))
            for n,x in changes.items():bus.set_signal(n,x)
        self.values.update(d)
        return self.sample()

    def detach(self):
        pass

    def snapshot(self):
        s=self.sample()
        now=time.monotonic()
        s.update(bc=now<self.bc)
        if self.kind!='6wb':
            if now>=self.next_head:
                self.next_head=now+.25
                try:self.head=head_data(self.rt)
                except (KeyError,AttributeError,IndexError,TypeError,ValueError,ImportError):self.head={}
            s['head']=self.head
        return s
