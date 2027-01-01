from pathlib import Path
import sys,os,json,threading,time,socket
from types import SimpleNamespace as NS
if not __debug__:
    raise SystemExit("Run without -O")
root=Path(sys.argv[1]).resolve(strict=True)
os.chdir(root)
sys.path.insert(0,str(root))
# Resolve engine modules and the runtime's local instrument data in place.
# Exercise the three public adapter modules directly from this checkout.
from types import ModuleType
pkg = ModuleType('release_adapter')
pkg.__path__ = [str(Path(__file__).resolve().parents[1] / 'src' / 'idrive_link')]
sys.modules[pkg.__name__] = pkg
import one,g60_api
from idemu.canbus import CanBus
from release_adapter import game_link as game,game_targets as tgt
from release_adapter.beam_input import GameInput,decode
from fixture import frame
from cockpit6 import vehicle6 as veh
from idrive_link.controls import validate
def check(rt,initial):
    dest=tgt.destination(rt,None)
    tx=tgt.Target(rt,dest)
    for n in [665,680]:
        v=game.translate(decode(frame(n)))
        tx.write(v)
        if dest=='id8':
            assert rt._g60['target']['kmh']==117 and rt._g60['body']['doors']==17
            assert rt._g60['target']['stage']==4 and rt._g60['body']['headlights']==2
        elif dest in ('can','signals'):assert tx.bus.get_signal('vehicle_speed')==117
        elif dest=='idx':assert rt.drive['speed']==117
        else:assert tx.car.values['rpm']==2640
        tx.write(game.translate(decode(frame(n,2,7,b'R',930))))
        if dest=='id8':assert rt._g60['target']['gear']==2 and rt._g60['target']['stage']==0
        if dest=='cic':assert rt._factory_kombi.parking.gear==1
        tx.write(game.translate(decode(frame(n,3,0,b'P',800))))
        if dest=='id8':assert rt._g60['target']['kmh']==0
        tx.restore()
        if dest=='id8':assert g60_api.bench_snapshot(rt)==initial,(initial,g60_api.bench_snapshot(rt))
        if dest=='idx':assert rt.drive==initial
        if dest=='can':assert rt.can.get_signal('vehicle_speed')==initial
    print(rt.id,dest,'665 + 680, D / R / P, restore invoked')
for eid in tgt.IDC8:
    commands=[]
    rt=NS(id=eid,logd=str(root/'environments'/eid/'logs'),state='running',send_cmd=commands.append)
    check(rt,g60_api.bench_snapshot(rt))
    assert commands and all(c.startswith(('Z','V')) for c in commands)
for eid in tgt.IDX:
    cls=one.na5.runtime_cls()
    rt=object.__new__(cls);rt.id=eid;rt.g70='g70' in eid
    rt.drive_link=None
    rt._cmd_lock=threading.RLock();rt._demand98=NS(input=lambda *_:None)
    rt.drive=dict(speed=0.0,soc=80,power=0,pwf=10,target=85)
    if rt.g70:rt.drive.update(fuel=75,rpm=0,gear=0,stage=1,coolant=92,oil=100,km=0,meter=0,mode=1000,hybrid=17)
    packets=[];rt._send=packets.append;rt._select_instrument=lambda **_:None;rt.state='running'
    check(rt,dict(rt.drive));assert packets and all(len(x)==16 for x in packets)
for eid in (veh.ID4,veh.ID5,veh.ID6,veh.G30):
    bus=CanBus()
    check(NS(id=eid,can=bus,state='running'),bus.get_signal('vehicle_speed'))
for eid in ('e60-ccc','id7-lab-hu'):
    check(NS(id=eid,can=None,state='running'),None)
from idrive_link.standalone import _Selector
history=[]
rt=NS(id=veh.CIC,state='running',most_send=history.append,_factory_kombi=NS(closed=False,lock=threading.RLock(),parking=_Selector()))
check(rt,None);assert history
for n in (665,680):
    for gear in b'DPRSMNE':
        validate(game.translate(decode(frame(n,gear=bytes([gear])))))
print('Common cluster command schema: D P R S M N E OK')
