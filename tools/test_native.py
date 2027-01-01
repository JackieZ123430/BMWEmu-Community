"""Drive an external engine's real in-memory CAN bus, with no firmware or guest."""
from pathlib import Path
from http.server import ThreadingHTTPServer
from types import SimpleNamespace
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import json
import os
import socket
import sys
import threading
import time
from unittest.mock import patch

base = Path(sys.argv[1]).resolve()
engine = Path(sys.argv[2]).resolve()
sys.path[:0] = [str(base), str(base / 'src'), str(base / 'tests'), str(engine)]
os.chdir(engine)
from desktop.native import Link, handler, compatible
from fixture import frame
from idemu import server
from idemu.canbus import CanBus
from idrive_link.beam_input import GameInput

assert compatible(engine)
link = Link()
bus = CanBus()
initial = bus.get_signal('vehicle_speed')
server.APP = SimpleNamespace(rt=SimpleNamespace(id='native-nbt', can=bus, state='running'))
http = ThreadingHTTPServer(('127.0.0.1', 0), handler(server, link))
http.daemon_threads = True
worker = threading.Thread(target=http.serve_forever, daemon=True)
worker.start()
url = 'http://127.0.0.1:%d/' % http.server_port
api = url + 'api/bmwemu/game-link'

def status(enabled=None):
    body = None if enabled is None else json.dumps(dict(enabled=enabled)).encode()
    with urlopen(Request(api, data=body, headers={'Content-Type':'application/json'}), timeout=3) as resp:
        return json.load(resp)

def read_ok(speed):
    until = time.monotonic()+3
    while time.monotonic() < until:
        info = status()
        if info['sample'] and info['sample']['speed'] == speed and bus.get_signal('vehicle_speed') == speed:
            return
        time.sleep(.02)
    raise AssertionError((info, speed, bus.get_signal('vehicle_speed')))

# Use an ephemeral port so this test never competes with a running game.
def enter(feed):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('127.0.0.1', 0))
    sock.setblocking(False)
    feed.sockets = [(sock, sock.getsockname()[1])]
    feed.transport = 'Loopback test'
    return feed

try:
    with urlopen(url,timeout=3) as r:
        page = r.read()
        assert b'BMWEmu' in page and b'bmwemu-native.js' in page
    with urlopen(url+'bmwemu-native.js',timeout=3) as r:
        assert b'BeamNG' in r.read()
    assert status()['available']
    try:
        urlopen(Request(api,headers={'Origin':'https://example.invalid'}),timeout=3)
        raise AssertionError('Unexpected cross-site request')
    except HTTPError as exc:
        assert exc.code == 403
    with patch.object(GameInput,'__enter__',enter), socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as tx:
        assert status(True)['enabled']
        addr = link.rx.reader.sockets[0][0].getsockname()
        for tick,(size,speed) in enumerate([(665,38),(680,72),(680,0),(665,60)],1):
            tx.sendto(frame(size,tick=tick,speed=speed), addr)
            read_ok(speed)
            print('Native loopback',size,'bytes, bus speed',speed)
        until = time.monotonic()+3
        while status()['sample'] and time.monotonic() < until:
            time.sleep(.03)
        assert bus.get_signal('vehicle_speed') == initial
        assert not status(False)['enabled']
        print('Native web adapter, virtual CAN and timeout recovery OK')
finally:
    link.close()
    http.shutdown()
    http.server_close()
    worker.join(2)
