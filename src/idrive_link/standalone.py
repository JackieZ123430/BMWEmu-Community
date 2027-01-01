"""Local vehicle for a cluster-only session. Uses the normal Meter and worker.

"""
import threading
from types import SimpleNamespace
from cockpit6 import host6
from idemu.canbus import CanBus
from . import profiles, settings


class _Selector:
    """The CIC vehicle adapter reads terminal and selector from this interface."""
    def __init__(self):
        self.term = 85
        self.gear = self.restore = 0
        self.force = False

    def command(self, d):
        if d['key'] == 'terminal':
            self.term = d['value']
        elif d['key'] == 'reverse':
            self.gear = 1 if d['value'] else 0
        else:
            raise ValueError('仅仪表模式没有主机泊车界面')


class Standalone:
    cluster_only = True
    meter_buttons = frozenset(('bc','wake','welcome','goodbye','flash','lamp_test','zero'))
    hu_values = frozenset(('volume','muted','climate_left','climate_right','welcome_silent'))

    def __init__(self, eid):
        if eid not in profiles.ALL:
            raise ValueError('未知仪表环境')
        self.id = eid
        self.stop_ev = threading.Event()
        self.state = 'running'
        self.idrive_pending = ''
        self._factory_kombi = SimpleNamespace(lock=threading.RLock(),closed=False,
            parking=_Selector() if eid==profiles.CIC else None)
        self.idrive_settings = settings.Settings(self)
        # Do not start CanBus. Only its signal store is needed. The normal
        # instrument worker still runs the physical board's CAN scheduler.
        self.can = CanBus(tcp_port=None, rec_dir=str(profiles.BASE))
        for key, value in (('terminal_state',85),('engine_rpm',800),('vehicle_speed',0),
                           ('driving_mode',0),('gear_position',0)):
            self.can.set_signal(key, value)

    def most_send(self, payload):
        # CIC's legacy vehicle adapter broadcasts alongside its local update.
        # There is no destination, response or transport in this mode.
        return None

    def key(self, *args):
        raise ValueError('仅仪表模式没有中控按键')
    rotor = key

    def validate_meter(self, data):
        """Call inside host6._lock, before handing a POST to cockpit6.api."""
        if self.state != 'running' or self.stop_ev.is_set():
            raise ValueError('仪表会话已关闭')
        active = host6._live
        if active is not None and active.rt is not self:
            raise ValueError('仪表属于另一会话')
        if not isinstance(data, dict) or 'profile' in data or 'expected' in data:
            raise ValueError('仅仪表模式不加载中控配置')
        if 'button' in data and (not isinstance(data['button'], str) or data['button'] not in self.meter_buttons):
            raise ValueError('仅仪表模式不提供中控按键和音源控制')
        if 'tune' in data or ('values' in data and
            (not isinstance(data['values'], dict) or self.hu_values.intersection(data['values']))):
            raise ValueError('该控制需要连接中控')

    def decorate_meter(self, result):
        if not isinstance(result, dict):
            return result
        return dict(result, clusterOnly=True, head={}, radio=None,
                    aux=dict(result.get('aux') or {}, media=False))

    def close(self):
        with host6._lock:
            if self.state == 'stopped':
                return
            self.state = 'stopping'
            self.stop_ev.set()
            try:
                host6.stop_for(self)
            finally:
                with self._factory_kombi.lock:
                    self._factory_kombi.closed = True
                self.idrive_settings.clear()
                self.state = 'stopped'
