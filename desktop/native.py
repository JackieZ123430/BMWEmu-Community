"""Start a locally installed head-unit engine without modifying its sources."""
from pathlib import Path
import os
import re
import sys
import threading

HERE = Path(__file__).resolve().parent


def compatible(root):
    return all((root / name).is_file() for name in (
        'idemu/__init__.py', 'idemu/server.py', 'idemu/web/index.html', 'idemu/canbus.py'))


def inventory(root):
    if not compatible(root):
        raise ValueError('Choose a runtime root containing idemu/server.py and idemu/web/index.html.')
    suffix = '.exe' if os.name == 'nt' else ''
    for tool in ('qemu-system-arm', 'glhost'):
        binary = root / 'bin' / (tool + suffix)
        print(f'NBT Evo · {tool}:', 'present' if binary.is_file() else 'not found in bin/')
    print('Native head unit · local engine found. Guest firmware is checked by the engine.')


class Link:
    """Bind game input to the current emulated CAN bus only."""
    def __init__(self):
        self.lock = threading.RLock()
        self.rx = None

    def close(self):
        with self.lock:
            if self.rx:
                self.rx.close()
                self.rx = None

    def status(self, rt, enabled=None):
        from idrive_link.game_link import Receiver
        from idrive_link.game_targets import destination
        from cockpit6.vehicle6 import online
        with self.lock:
            if self.rx and (self.rx.rt is not rt or not self.rx.worker.is_alive() or not self.rx.valid()):
                self.close()
            available = bool(rt and online(rt) and destination(rt, None) == 'can')
            if enabled is False:
                self.close()
            elif enabled is True and not self.rx:
                if not available:
                    raise ValueError('Start a compatible virtual CAN head unit first.')
                self.rx = Receiver(rt, None, '')
            return dict(available=available, enabled=bool(self.rx),
                        rate=self.rx.rate if self.rx else 0,
                        sample=self.rx.sample if self.rx else None)


def handler(server, link):
    # The engine keeps its loopback host/origin checks and owns the VM lifecycle.
    class Native(server.H):
        def static(self, path):
            if path in ('', '/', '/index.html'):
                source = (Path(server.WEB) / 'index.html').read_text('utf8')
                source = re.sub(r'(?i)(?<=>)idemu(?: better)?(?=[ <])', 'BMWEmu', source).replace(
                    '</body>', '<script src="/bmwemu-native.js"></script></body>')
                return self._send(200, source, 'text/html; charset=utf-8')
            if path == '/bmwemu-native.js':
                return self._send(200, (HERE / 'native.js').read_bytes(), 'application/javascript')
            return super().static(path)

        def api(self, method, path, query):
            if path != 'bmwemu/game-link':
                return super().api(method, path, query)
            enabled = None
            if method == 'POST':
                enabled = self._body().get('enabled')
                if type(enabled) is not bool:
                    raise ValueError('Expected a boolean enabled field.')
            try:
                return link.status(server.APP.rt, enabled)
            except OSError as e:
                raise server.ApiError(str(e), 409) from e
    return Native


def start(root, no_browser=False, port=8765):
    inventory(root)
    if sys.platform.startswith('linux'):
        os.environ.setdefault('IDEMU_NO_SNAPSHOT', '1')
    if sys.platform == 'darwin':
        os.environ['PATH'] = '/opt/homebrew/bin:/usr/local/bin:' + os.environ.get('PATH', '')
    os.chdir(root)
    sys.path.insert(0, str(root))
    from idemu import server
    if not hasattr(server.H, '_foreign') or not hasattr(server.H, 'api'):
        raise ValueError('Incompatible engine web API.')
    original = server.H
    link = Link()
    server.H = handler(server, link)
    try:
        server.serve(host='127.0.0.1', port=port, open_browser=not no_browser)
    finally:
        link.close()
        server.H = original
    return 0
