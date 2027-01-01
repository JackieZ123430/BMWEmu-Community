"""No firmware, production ports, drivers or BeamNG installation required."""
from pathlib import Path
import socket
import sys
import threading
import time
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from fixture import frame
from idrive_link import game_link
from idrive_link.beam_input import decode, GameInput
from idrive_link.game_targets import destination, idx_fields, id8_fields
from idrive_link.game_link import translate


class Telemetry(unittest.TestCase):
    def test_layouts(self):
        for size in (665, 680):
            v = translate(decode(frame(size)))
            self.assertEqual([v[k] for k in ('speed', 'rpm', 'coolant', 'oil', 'fuel', 'cruise')],
                             [117, 2640, 93, 102, 61, 100])
            self.assertEqual(v.get('steering'), -84 if size == 680 else None)
            self.assertEqual(v['turn_signal'], 'left')
            self.assertTrue(v['door_fl'] and v['hood'])

    def test_strict_header(self):
        self.assertIsNone(decode(b''))
        for size, rev, sig in [(665, 197, 473), (680, 204, 488)]:
            for index in (12, 14, rev, sig, sig + 4):
                buf = bytearray(frame(size))
                buf[index] = 254
                self.assertIsNone(decode(bytes(buf)))
            self.assertIsNone(decode(frame(size)[:-1]))
            self.assertIsNone(decode(frame(size, speed=float('nan'))))

    def test_drive(self):
        driving = translate(decode(frame(speed=385, rpm=8500)))
        drive, body = id8_fields(driving)
        self.assertEqual((drive['kmh'], drive['rpm'], drive['stage'], body['doors']), (330, 7500, 4, 17))
        self.assertNotIn('rpm', idx_fields(driving, False))
        self.assertEqual(idx_fields(driving, False)['speed'], 220)
        stopped = translate(decode(frame(speed=0, gear=b'P', rpm=800)))
        self.assertEqual(id8_fields(stopped)[0]['kmh'], 0)
        self.assertEqual(translate(decode(frame(speed=-6, gear=b'R')))['speed'], 6)
        self.assertEqual(translate(decode(frame(gear=b'E')))['gear'], 'D')

    def test_routes(self):
        self.assertEqual(destination(NS(id='bmw-cic-high', most_send=print), None), 'cic')
        self.assertEqual(destination(NS(id='e60-ccc'), None), 'signals')
        self.assertEqual(destination(NS(id='id7-lab-hu'), None), 'signals')
        self.assertEqual(destination(NS(id='bmw-m3-g80-lci', send_cmd=print), None), 'id8')
        self.assertEqual(destination(NS(id='bmw-ix3-na5-idx', control=print), None), 'idx')
        self.assertEqual(destination(NS(id='unknown'), None), '')
        self.assertEqual(destination(NS(id='test'), object()), 'meter')

    def test_udp_read(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as rx, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as tx:
            rx.bind(('127.0.0.1', 0))
            rx.settimeout(1)
            feed = GameInput()
            feed.sockets = [(rx, rx.getsockname()[1])]
            for size in (665, 680):
                tx.sendto(frame(size), rx.getsockname())
                self.assertEqual(decode(feed.read())['speedKmh'], 117)

    def test_newest_and_timeout(self):
        class Input:
            port = 4446
            def __enter__(self):
                self.packets = iter([frame(tick=2), frame(tick=4, speed=0), frame(tick=3), frame(tick=4)])
            def read(self):
                return next(self.packets, None)
            def __exit__(self):
                pass
        restored = threading.Event()
        actual = []
        target = NS(write=actual.append, restore=restored.set)
        with patch.object(game_link, 'GameInput', Input), patch.object(game_link, 'Target', return_value=target), \
                patch.object(game_link.Receiver, 'valid', return_value=True):
            rx = game_link.Receiver(NS(id='e60-ccc'), None, '')
            try:
                self.assertTrue(restored.wait(2))
                self.assertEqual(rx.frames, 2)
                self.assertEqual([v['speed'] for v in actual], [0])
                self.assertFalse(rx.error)
            finally:
                rx.close()
