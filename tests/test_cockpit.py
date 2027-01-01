"""Community controls, transport selection and isolation from older runtimes."""
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from cockpit6 import signals6, vehicle6, netg
from idrive_link import controls, channels, game_link, game_targets, web
from idrive_link.beam_input import decode, FMT
from fixture import frame


class CommunityTests(unittest.TestCase):
    def test_telemetry_preserves_other_doors(self):
        for size in (665,680):
            doors = {name: field[1] for name, field in FMT[str(size)].items() if name.startswith('door')}
            self.assertEqual(doors, {'doorFL': 16, 'doorRL': 18, 'doorRR': 19})
            packet=bytearray(frame(size))
            packet[16:20]=bytes([1,0,1,1])
            a=game_link.translate(decode(packet))
            packet[17]=1
            b=game_link.translate(decode(packet))
            self.assertEqual(a,b)
            self.assertEqual((b['speed'], b['rpm'], b['gear']),(117,2640,'D'))
            self.assertTrue(b['door_fl'] and b['door_rr'] and b['door_rl'])
            self.assertNotIn('door_fr',b)
            self.assertEqual(game_targets.id8_fields(b)[1]['doors'] & 15,13)
            self.assertEqual(signals6.bo_frames(signals6.merge(b))[0x2fc][0],84)

    def test_seat_positions(self):
        for unsupported in [{'belt_fr':True},{'door_fr':True},{'belts':4},{'belts':8},{'relay':True}]:
            with self.assertRaises(ValueError):
                controls.validate(unsupported)
        for value in (0,2,337,674):
            controls.validate({'belts':value})
            self.assertEqual(channels.supplemental({'belts':value}),
                             channels.supplemental({'belts':value|12}))
        self.assertNotIn('door_fr',vehicle6.SIGNALS)
        self.assertNotIn('belt_fr',vehicle6.SIGNALS)

    def test_runtime_boundary(self):
        for body in ({'cc':12,'on':1},{'faults':1},{'ack':0},{'doors':2},{'belts':12},{'canPause':64}):
            with self.assertRaises(ValueError):
                web.check_input('input/g60-bench',body)
        for body in ({'doors':13},{'belts':674},{'gear':2},{'canPause':128}):
            web.check_input('input/g60-bench',body)
        self.assertNotIn(0x5c0,signals6.bo_frames(signals6.merge({})))

    def test_g_series_services(self):
        self.assertEqual(set(netg.PORT),{netg.RIC,netg.LIST,netg.BC})
        conn=netg.Ethernet.__new__(netg.Ethernet)
        conn.closed=False
        conn.key=None
        conn._reset()
        conn._inputs({'head':{'nav':{'road':'Example'}}})
        self.assertEqual(conn.head['nav']['road'],'Example')
        self.assertNotIn('sink',conn.stats())
