"""One set of controls for CIC, ID4, ID5 and ID6. Shared between clusters."""
import time, math, threading
from cockpit6 import vehicle6 as v6
from .settings import attach
from .travel import Journey
from . import selection, panels
from .channels import PAUSE

PRESETS=(0,0,672,512,0,0)
# Translate the XM shortcut to the native drive modes in each direction.
MY_MODES={'personal':'comfort','sport':'sport','efficient':'eco','relax':'comfort_plus',
          'expressive':'sport_plus','silent':'eco_plus'}
DRIVE_TO_MY={v:k for k,v in MY_MODES.items()}
BOUNDS={'power':(-100,100),'battery':(0,100),'electric_km':(0,9999),'charge_target':(0,101),'econtrol_level':(0,100),
    'cruise':(0,210),'belts':(0,1023),'seatpreset':(0,5),'service':(0,3),'assist':(0,255),
    'traffic':(0,3),'auto_hold':(0,2),'trip_km':(0,999999.9),'average':(0,99.9),
    'avg_speed':(0,330),'climate_left':(16,28),'climate_right':(16,28),'volume':(0,100),
    'pressure_fl':(0,5),'pressure_fr':(0,5),'pressure_rl':(0,5),'pressure_rr':(0,5)}
BOOL={'electric_auto','power_auto','trip_auto','trip_view','tyre_warning','auto_beam',
      'welcome_silent','guide','show_clock','show_speed','show_range','show_average',
      'show_temp','show_mode','show_power','show_distance','show_eco','panel','auto_flash','muted'}
ENUM={'my_mode':tuple(MY_MODES),'hybrid':('hybrid','electric','econtrol'),'m_view':('road','sport','track'),
      'mode_setup':('efficient','sport','sport_plus'),'range_unit':('km','mi'),'distance_unit':('km','mi'),
      'layout':selection.LAYOUTS}
DEFAULTS=dict(my_mode='personal',power=0,power_auto=True,battery=65,electric_km=55,electric_auto=True,charge_target=101,
    cruise=0,belts=2,seatpreset=0,service=0,assist=0,traffic=0,auto_hold=0,trip_km=0.0,
    trip_auto=True,trip_view=False,average=7.5,avg_speed=47,tyre_warning=False,auto_beam=False,
    welcome_silent=False,hybrid='hybrid',m_view='road',mode_setup='efficient',layout='classic',
    range_unit='km',distance_unit='km',guide=True,show_clock=True,show_speed=True,show_range=True,show_average=True,
    show_temp=True,show_mode=True,show_power=True,show_distance=True,show_eco=True,panel=True,
    auto_flash=False,climate_left=22,climate_right=22,volume=50,muted=False,
    pressure_fl=2.4,pressure_fr=2.4,pressure_rl=2.5,pressure_rr=2.5)
BOOL.update(panels.BOOLEANS|{'econtrol_auto','shift_auto'})
ENUM.update(panels.ENUMS)
DEFAULTS.update(panels.DEFAULTS)
DEFAULTS.update(econtrol_auto=True,econtrol_level=65,shift_auto=True)
# Never extend the host's global CAN definitions on disk.
WIDER={'speed':(0,330),'coolant':(-40,150),'consumption':(0,99.9)}
LOSSES=tuple(dict.fromkeys((*v6.LOSSES,*PAUSE)))

def validate(data):
    if not isinstance(data,dict) or not data:
        raise ValueError('仪表参数为空')
    core,extra={},{}
    for k,x in data.items():
        if k in BOUNDS or k in WIDER:
            a,b=BOUNDS.get(k) or WIDER[k]
            if type(x) not in (int,float) or not a<=x<=b:raise ValueError('数值超出仪表范围')
            if k.startswith('climate_'):x=round(x*2)/2
            elif k.startswith('pressure_') or k in ('trip_km','average','avg_speed','consumption'):x=round(x,1)
            else:x=round(x)
            (core if k in WIDER else extra)[k]=x
        elif k in BOOL:
            if type(x)!=bool:raise ValueError('开关参数无效')
            extra[k]=x
        elif k in ENUM:
            if x not in ENUM[k]:raise ValueError('显示选项无效')
            extra[k]=x
        elif k=='loss':
            if not isinstance(x,list) or len(x)>len(LOSSES) or any(n not in LOSSES for n in x):
                raise ValueError('停发选项无效')
            extra[k]=list(dict.fromkeys(x))
        else:
            core.update(v6.checked({k:x}))
    if 'cruise' in extra and 0<extra['cruise']<30:raise ValueError('巡航范围为 30 至 210 km/h，0 表示关闭')
    opts=extra.get('assist',0)
    if (opts&7)>5 or (opts and not opts&7):raise ValueError('驾驶辅助模式无效')
    if extra.get('belts',0)&12:raise ValueError('该座位不在模拟范围内')
    if 'belts' in extra and any((extra['belts']>>i)&3==3 for i in (0,4,6,8)):
        raise ValueError('座位状态无效')
    return core,extra

class Car(v6.Car):
    def __init__(self,rt,kind,controller):
        super().__init__(rt,kind,controller)
        self.settings=attach(rt)
        self.settings.register(kind)
        self.values.update(DEFAULTS)
        stash=getattr(rt,'idrive_last',None)
        if stash:
            # Keep the car running across swaps. Layout and page belong
            # to the target display, and MOST already owns its selections.
            self.values.update({k:val for k,val in stash.items() if k in self.values
                                and k not in panels.FIELDS and k not in
                                ('loss','selfcheck','bc','range_unit','distance_unit')})
        self.now=time.monotonic()
        self.journey=getattr(rt,'idrive_journey',None) or Journey(self.values)
        self.journey.sample(self.values,0)
        self.start_trip=getattr(rt,'idrive_trip_start',time.time())
        self.return_light=None
        self.welcome_at=0
        self.wake_to=85
        self.aux_expire=0
        self.previous_select=-1
        self.saved_lights=None
        self.wheel=None
        self.base_limits={}
        self._mode_limit=None
        self._limits(True)
        self.last_pressure=None
        self.belt_state=None
        self.values['belts'] &= ~12
        self.stats={}
        self.motion=0
        self.last_sampled=None
        self.last_monotonic=None
        self.profile=panels.Memory(rt.id,kind)
        self._recent_speed=None
        self._model_time=self.now
        self._demand=0.0
        self._last_shift=None
        self._hold_shift=0
        self._changing_mode=False
        # Read the actual CAN mode before selecting the first profile.
        self.sample()
        # A new HU and Standalone both start with their own CAN defaults.
        # Use normal control validation and the real CAN/MOST adapter before
        # the first board snapshot. Never replay user actions.
        pending=getattr(rt,'idrive_join_pose',None)
        if pending:
            rt.idrive_join_pose=None
            if pending[0]==kind and pending[1]:
                self.apply(pending[1])

    def _remember_native_locked(self):
        if self.settings.pending_options and self.profile.current:
            self.values.update(self.settings.take_options_locked())
            self.profile.remember(self.values)

    def _mode(self):
        if self._changing_mode:return
        s=self.values
        cfg=self.settings
        # Standalone changes live in memory. Do not load or save them
        # under the chassis and theme of the last paired head unit.
        solo=getattr(self.rt,'solo_profile',None) if getattr(self.rt,'cluster_only',False) else None
        if solo:
            self.profile.vehicle=(solo['chassis'],solo['theme'],self.kind)
        if cfg.seq==self.previous_select and self.profile.current==self.profile.mode(s):return
        notify=()
        with cfg.lock:
            unpaired={}
            if self.profile.current is None:
                # A menu change made without a display takes precedence
                # over the restored profile, only for the fields edited.
                s.update(cfg.options)
                unpaired=cfg.take_options_locked()
            else:
                # Persist edits against the outgoing mode, even if a
                # units SET or an unrelated panel edit arrived after them.
                self._remember_native_locked()
            preset=self.profile.pick(s)
            if preset is not None:
                if unpaired:
                    preset.update(unpaired)
                    if 'show_avg_speed' in unpaired or 'show_average' in unpaired:
                        preset['show_combined']=preset['show_avg_speed'] and preset['show_average']
                s.update(preset)
                notify=cfg.configure_locked(preset)
            self.previous_select=cfg.seq
            cfg.copy_options_locked(s)
            if unpaired:self.profile.remember(s)
        for func in sorted(notify):cfg.notify(func)

    def _limits(self, extend):
        bus=v6.getbus(self.rt)
        if not bus:return
        # Match the existing six-mode ID6 adapter on the privately owned
        # CAN signal of ID4/5. Other sessions or larger enums stay untouched.
        mode=getattr(bus,'_signals',{}).get('driving_mode')
        if extend and mode and isinstance(getattr(mode,'enum',None),dict):
            old=mode.enum
            if '4' not in old or '5' not in old or (mode.max is not None and mode.max<5):
                expanded={'4':'ECO PRO+','5':'COMFORT+',**old}
                self._mode_limit=(mode,old,mode.max,expanded,expanded.copy())
                mode.enum=expanded
                mode.max=max(5,mode.max or 0)
        elif not extend and self._mode_limit:
            obj,old,limit,ours,saved=self._mode_limit
            if mode is obj and obj.enum is ours and ours==saved:
                obj.enum=old
                if obj.max==5:obj.max=limit
            self._mode_limit=None
        for k,(a,b) in WIDER.items():
            sg=getattr(bus,'_signals',{}).get(v6.SIGNALS[k])
            if not sg:continue
            if extend:
                self.base_limits[k]=sg.max
                sg.max=max(b,sg.max or 0)
            elif k in self.base_limits and sg.max==b:
                sg.max=self.base_limits[k]

    def _apply_pressures(self):
        s=self.values
        bus=v6.getbus(self.rt)
        if bus:
            for pos in ('fl','fr','rl','rr'):
                name='tire_pressure_'+pos
                if name in getattr(bus,'_signals',{}):
                    bus.set_signal(name,1.0 if pos=='fl' and s['tyre_warning'] else s['pressure_'+pos])

    def apply(self,data):
        core,extra=validate(data)
        if 'terminal' in core or 'gear' in core or 'rpm' in core or 'speed' in core:
            self.welcome_at=0
        if self.kind!='6wb' and 'selfcheck' in core:raise ValueError('该仪表没有 6WB 自检输入')
        s=self.values
        if 'seatpreset' in extra and extra['seatpreset']:
            extra['belts']=PRESETS[extra['seatpreset']]
        elif 'belts' in extra:extra['seatpreset']=0
        if 'belts' in extra:
            extra['belts'] &= ~12
            core['belt_fl']=bool(extra['belts']&2)
        elif 'belt_fl' in core:
            extra.update(belts=(s['belts']&~15)|(2 if core['belt_fl'] else 1),seatpreset=0)
        if 'view_page' in extra:extra['trip_view']=extra['view_page']=='journey'
        elif 'trip_view' in extra:extra['view_page']='journey' if extra['trip_view'] else 'standard'
        if 'power' in extra:extra.setdefault('power_auto',False)
        if 'econtrol_level' in extra:extra.setdefault('econtrol_auto',False)
        if extra.get('econtrol_auto',s['econtrol_auto']):
            extra['econtrol_level']=extra.get('battery',s['battery'])
        if 'shift_level' in core or 'shift_flash' in core:extra.setdefault('shift_auto',False)
        if 'electric_km' in extra:extra.setdefault('electric_auto',False)
        if extra.get('electric_auto',s['electric_auto']):
            extra['electric_km']=(extra.get('battery',s['battery'])*85+50)//100
        if 'cruise' in extra:
            if not extra['cruise']:extra['assist']=0
            elif 'assist' not in extra and not s['assist']:extra['assist']=2
        if 'assist' in extra and extra['assist'] and not extra.get('cruise',s['cruise']):
            extra['cruise']=80
        if 'my_mode' in extra:
            if 'drive_mode' in core and core['drive_mode']!=MY_MODES[extra['my_mode']]:
                raise ValueError('驾驶模式和快捷模式不一致')
            core['drive_mode']=MY_MODES[extra['my_mode']]
        if 'mode_setup' in extra:
            core.setdefault('drive_mode',{'efficient':'eco','sport':'sport','sport_plus':'sport_plus'}[extra['mode_setup']])
        if 'm_view' in extra:
            core.setdefault('drive_mode',{'road':'comfort','sport':'sport','track':'sport_plus'}[extra['m_view']])
        if 'hybrid' in extra:
            core.setdefault('drive_mode','eco' if extra['hybrid']=='electric' else 'comfort')
            if extra['hybrid']=='electric':core.setdefault('rpm',0)
        if 'speed' in core and core['speed']>0 and 'terminal' not in core and s['terminal']<69:
            core['terminal']=85
        av=getattr(self.rt,'audio4',None)
        if av and hasattr(av,'command'):
            for k in ('climate_left','climate_right','volume','muted'):
                if k not in extra:continue
                if k.startswith('climate_'):av.command(dict(action='climate',key=k[8:],value=extra[k]))
                else:av.command(dict(action='volume' if k=='volume' else 'mute',value=extra[k]))
        if core:
            # The base implementation samples before and after the CAN
            # write. Never load a transient (new drive, old M view) pair.
            self._changing_mode='m_view' in extra
            try:super().apply(core)
            finally:self._changing_mode=False
        if 'm_view' in extra:s['m_view']=extra['m_view']
        if 'm_view' in extra or 'drive_mode' in core:self._mode()
        if extra.get('trip_km')==0:self.start_trip=time.time()
        s.update(extra)
        self.journey.seed(s,data)
        if any(k.startswith('pressure_') or k=='tyre_warning' for k in extra):self._apply_pressures()
        if 'layout' in extra or not selection.OPTIONS.isdisjoint(extra):
            self.settings.configure(extra)
        if 'range_unit' in extra or 'distance_unit' in extra:
            patch=bytearray(12)
            for key,idx in [('range_unit',8),('distance_unit',6)]:
                if key in extra:patch[idx]=2 if extra[key]=='mi' else 1
            self.settings.set_units(patch)
        current=self.sample()
        if not panels.FIELDS.isdisjoint(extra):self.profile.remember(current)
        return current

    def sample(self):
        data=super().sample()
        t=time.monotonic()
        dt=t-self.now
        self.now=t
        s=self.values
        if self.journey.sample(s,dt):
            bus=v6.getbus(self.rt)
            if bus:bus.set_signal('odometer',s['odometer'])
        if self.cic and s['terminal']<69:
            s['speed']=s['rpm']=0
        av=getattr(self.rt,'audio4',None)
        if av and hasattr(av,'conf') and av.lock.acquire(False):
            try:
                s['volume']=av.conf.get('volume',s['volume'])
                s['muted']=av.conf.get('mute',s['muted'])
                climate=getattr(getattr(av,'controls',None),'c',{})
                for pos in ('left','right'):
                    if pos in climate:s['climate_'+pos]=climate[pos]
            finally:av.lock.release()
        s['my_mode']=DRIVE_TO_MY.get(s['drive_mode'],'personal')
        self._mode()
        self.profile.save()
        if self.belt_state!=s['belt_fl']:
            self.belt_state=s['belt_fl']
            if bool(s['belts']&2)!=self.belt_state:
                s['belts']=(s['belts']&~3)|(2 if self.belt_state else 1)
        s['belts'] &= ~12
        return dict(s)

    def snapshot(self):
        if self.welcome_at and time.monotonic()>=self.welcome_at:
            self.welcome_at=0
            self.apply({'terminal':self.wake_to,'gear':'P','speed':0,'rpm':800 if self.wake_to else 0})
        if self.return_light and time.monotonic()>self.aux_expire:
            old,self.return_light=self.return_light,None
            self.apply(old)
        s=super().snapshot()
        s.update(road_cm=round(self.journey.cm)%65536,trip_started=int(self.start_trip))
        # Keep telemetry independent of how often the UI reads the state.
        now=time.monotonic()
        if self._recent_speed is None:self._recent_speed=s['speed']
        elapsed=now-self._model_time
        if elapsed>=.075:
            accel=(s['speed']-self._recent_speed)/3.6/max(.1,elapsed)
            request=s['throttle'] if s['throttle'] else min(76,s['speed']*.19)+accel*9.
            if s['brake'] and s['speed']:request=-35
            if s['terminal']<69:request=0
            target=max(-100,min(100,request))
            self._demand+=(target-self._demand)*min(1.,elapsed*4)
            self._model_time=now;self._recent_speed=s['speed']
        s['model_percent']=round(self._demand) if s['power_auto'] else s['power']
        if s['shift_auto']:
            stage=s['gear_number']
            if self._last_shift is not None and stage>self._last_shift:self._hold_shift=now+.6
            self._last_shift=stage
            active=now>=self._hold_shift and s['gear'] in ('M','S') and stage<8 and s['terminal']>=69
            s['shift_level']=max(0,min(15,(s['rpm']-4000)//180)) if active else 0
            s['shift_flash']=active and s['rpm']>=6700
        self.settings.update(s)
        if self.kind=='6wb' and 0x702 in self.settings.write:
            s['pia']=s['kombisel'] & 0xbfff
        if s.get('layout')=='data' and not s.get('show_shiftlamp'):
            s.update(shift_flash=False,shift_level=0)
        if 'guide' in s and not s['guide'] and s.get('head'):
            s['head']={**s['head'],'guidance':None,'navigation':None,'nav':None}
        return s

    def special(self,key):
        if key in ('welcome','goodbye','wake'):
            # Step through ACC while the car and both displays enter or
            # leave standby. Direct ignition and drive input take priority.
            self.apply(dict(terminal=0 if key=='welcome' else 65,speed=0,rpm=0,gear='P'))
            self.wake_to=0 if key=='goodbye' else 85
            self.welcome_at=time.monotonic()+(1.3 if key=='welcome' else .85 if key=='goodbye' else .65)
        elif key in ('lamp_test','flash'):
            if not self.return_light:
                self.return_light={n:self.values[n] for n in ('turn_signal','headlight','fog_front','fog_rear','shift_flash','shift_level','shift_auto')}
            self.aux_expire=time.monotonic()+(1.8 if key=='lamp_test' else .33)
            self.apply(dict(headlight='high',turn_signal='hazard',fog_front=True,fog_rear=True,shift_flash=True,shift_level=15) if key=='lamp_test' else {'headlight':'high'})
        elif key=='zero':self.apply(dict(trip_km=0,average=0,avg_speed=0))
        else:raise ValueError('未知的车机操作')

    def detach(self):
        try:
            if self.return_light and v6.online(self.rt):self.apply(self.return_light)
            if self.welcome_at and v6.online(self.rt):
                self.apply(dict(terminal=self.wake_to,gear='P',speed=0,rpm=800 if self.wake_to else 0))
            # Atomically end ownership of pending menu edits. Subsequent
            # SETs remain queued for the next display, including during I/O.
            with self.settings.lock:
                self._remember_native_locked()
                self.rt.idrive_last=self.values.copy()
                self.settings.clear()
            self.profile.save(final=True)
            self.rt.idrive_trip_start=self.start_trip
            self.rt.idrive_journey=self.journey
            self._limits(False)
        finally:super().detach()

def install():
    v6.LIMITS.update(WIDER)
