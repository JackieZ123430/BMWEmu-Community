"""Generation-specific adapters. All outputs stay inside the selected virtual vehicle."""
from __future__ import annotations

IDC8 = {'bmw-g60-540i-xdrive','bmw-m3-g80-lci'}
IDX = {'bmw-ix3-na5-idx','bmw-m760e-g70-idx'}
GEARS = ('P','R','N','D','S','M')
LABELS = {
    'meter':'联动仪表', 'can':'虚拟 CAN', 'id8':'ID8 原厂双屏',
    'idx':'iDrive X 车辆输入', 'cic':'CIC · MOST', 'signals':'虚拟信号 · 无原厂车速写入'
}

def destination(rt,meter):
    if rt is None:return ''
    if meter is not None:return 'meter'
    if rt.id in IDC8:return 'id8' if callable(getattr(rt,'send_cmd',None)) else ''
    if rt.id in IDX:return 'idx' if callable(getattr(rt,'control',None)) else ''
    if rt.id=='bmw-cic-high' and callable(getattr(rt,'most_send',None)):return 'cic'
    bus=getattr(rt,'can',None)
    if callable(getattr(bus,'get_signal',None)) and callable(getattr(bus,'set_signal',None)):return 'can'
    if rt.id in ('e60-ccc','id7-lab-hu') or (getattr(rt,'env',None) or {}).get('kind') in ('ccc','mgu7'):
        return 'signals'
    return ''

def id8_fields(v):
    gear=GEARS.index(v['gear'])+1
    drive=dict(kmh=min(v['speed'],330),rpm=min(round(v['rpm']/10)*10,7500),
               gear=gear,stage=v['gear_number'] if gear>=4 else 0,
               ignition={0:0,65:1,69:2,85:2}[v['terminal']])
    for name,src,lo,hi in [('oil','oil',50,150),('water','coolant',0,150),('fuel','fuel',0,100)]:
        if src in v:drive[name]=min(hi,max(lo,v[src]))
    body=dict(turn=('off','left','right','hazard').index(v['turn_signal']),
              headlights=('off','position','low','high').index(v['headlight']),
              parking=int(v['brake']),cruise=v['cruise'],
              doors=sum(int(v[k])<<i for i,k in zip((0,2,3,4,5),('door_fl','door_rl','door_rr','hood','trunk'))))
    return drive,body

def idx_fields(v,phev):
    # The pure EV has no engine rpm, automatic gear stage or oil-temperature input.
    out=dict(speed=min(220,v['speed']),pwf={0:2,65:5,69:7,85:10}[v['terminal']])
    if phev:
        out.update(gear=GEARS.index(v['gear']),stage=v['gear_number'],rpm=v['rpm'])
        for key in ('fuel','coolant','oil'):
            if key in v:out[key]=v[key]
    return out

class Target:
    def __init__(self,rt,route):
        self.rt=rt
        self.route=route
        self.saved={}
        self.recent={}
        self.signals={}
        if route=='cic':
            from cockpit6.vehicle6 import Car
            from fseries_cc import controller
            self.car=Car(rt,'6wb',controller(rt))
        elif route in ('can','signals'):
            if route=='can':self.bus=rt.can
            else:
                from idemu.canbus import CanBus
                # In-memory table only. No socket, no physical CAN interface.
                self.bus=CanBus()

    def changed(self,values,present):
        dirty={}
        for k,x in values.items():
            if k in present and present[k]!=x:
                self.saved.setdefault(k,present[k])
                dirty[k]=x
        return dirty

    def write(self,v):
        if self.route=='id8':
            import g60_api as g
            target,body=id8_fields(v)
            with g.lock:
                live=g.get(self.rt)
                changes=self.changed(target,live['target'])
                if changes:g.run(self.rt,changes)
                for k,x in self.changed(body,live['body']).items():g.run(self.rt,{k:x})
        elif self.route=='idx':
            changes=self.changed(idx_fields(v,self.rt.g70),self.rt.drive)
            if changes:self.rt.control(dict(action='drive',values=changes))
        elif self.route=='cic':
            # Reuse the native MOST and PDC path without starting a second instrument.
            data={k:v[k] for k in ('terminal','gear','rpm','drive_mode') if k in v}
            current=self.car.sample()
            changes=self.changed(data,current)
            if changes:self.car.apply(changes)
        else:
            from .game_link import hu_signals
            observed={}
            for name,x in hu_signals(v).items():
                try:old=self.bus.get_signal(name)
                except (KeyError,ValueError):continue
                if not isinstance(old,(int,float)):continue
                if old!=x:
                    self.saved.setdefault(name,old)
                    self.bus.set_signal(name,x)
                observed[name]=self.bus.get_signal(name)
            if 'vehicle_speed' not in observed:raise ValueError('该车机没有虚拟车速输入')
            self.signals=observed
        if self.route not in ('can','signals'):self.signals=dict(v)
        self.recent=v

    def restore(self):
        saved=self.saved
        if saved:
            if self.route=='id8':
                import g60_api as g
                with g.lock:
                    data={k:x for k,x in saved.items() if k in g.limits}
                    if data:g.run(self.rt,data)
                    for k,x in saved.items():
                        if k in g.body:g.run(self.rt,{k:x})
            elif self.route=='idx':self.rt.control(dict(action='drive',values=dict(saved)))
            elif self.route=='cic':self.car.apply(dict(saved))
            else:
                for k,x in saved.items():self.bus.set_signal(k,x)
        self.saved={};self.recent={};self.signals={}
