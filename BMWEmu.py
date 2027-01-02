"""BMWEmu release entry point. Telemetry checks work without the VM engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from desktop import COPYRIGHT, LICENSE_NAME, VERSION, license_text, native

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
RUNTIME_FILES = ('one.py', 'start.py', 'ui/index.html', 'ui/run.js', 'ui/idx.js', 'ui/util.js', 'ui/app.js',
                 'g60_api.py', 'profiles.json', 'cockpit6/sources.json', 'idrive_link/sources.json')


def sources():
    return sorted(p.relative_to(SRC) for p in SRC.rglob('*')
                  if (p.suffix in {'.py', '.css', '.js', '.cpp'}
                      or (os.name == 'nt' and p == SRC / 'idrive_link/BMWEmu-Cluster.exe')) and p.is_file())


def digest(path):
    if not path.is_file():
        return None
    data = path.read_bytes()
    return hashlib.sha256(data if path.suffix == '.exe' else data.replace(b'\r\n', b'\n')).hexdigest()


def validate(runtime):
    if runtime == ROOT or runtime == SRC:
        raise ValueError('Use a separate BMWEmu runtime.')
    missing = [f for f in RUNTIME_FILES if not (runtime / f).is_file()]
    if missing:
        raise ValueError('Missing BMWEmu files: ' + ', '.join(missing))
    for rel in sources():
        dest = runtime / rel
        if dest.resolve() != dest or (dest.exists() and not dest.is_file()):
            raise ValueError(f'Unexpected path in runtime: {rel}')


def copy_file(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
        name = Path(tmp.name)
    try:
        shutil.copyfile(src, name)
        os.replace(name, dest)
    finally:
        name.unlink(missing_ok=True)


def backup_and_install(runtime, changes):
    with socket.socket() as sock:
        sock.settimeout(0.4)
        if sock.connect_ex(('127.0.0.1', 8765)) == 0:
            raise ValueError('Stop the local service on port 8765 before installation.')
    backup = Path(tempfile.mkdtemp(dir=runtime, prefix='.bmwemu-backup-'))
    created = []
    for rel in changes:
        if (runtime / rel).exists():
            copy_file(runtime / rel, backup / rel)
        else:
            created.append(rel)
    (backup / 'created.json').write_text(json.dumps([r.as_posix() for r in created]), 'utf8')
    print('Backup:', backup)
    written = []
    try:
        for rel in changes:
            copy_file(SRC / rel, runtime / rel)
            written.append(rel)
            if digest(SRC / rel) != digest(runtime / rel):
                raise OSError(f'Verification failed: {rel}')
    except BaseException:
        for rel in reversed(written):
            if rel in created:
                (runtime / rel).unlink(missing_ok=True)
            else:
                copy_file(backup / rel, runtime / rel)
        raise
    print('Installed and verified:', len(changes))


def listen():
    sys.path.insert(0, str(SRC))
    from idrive_link.beam_input import GameInput, decode
    from idrive_link.game_link import translate
    with GameInput() as feed:
        print('127.0.0.1 |', feed.transport, '| Ctrl+C to stop', flush=True)
        while True:
            buf = feed.read()
            if buf is None:
                time.sleep(.003)
                continue
            record = decode(buf)
            if record:
                v = translate(record)
                print(f"{feed.port} | {len(buf)} B | {v['speed']} km/h | {v['rpm']} rpm | {v['gear']}", flush=True)


def main():
    if len(sys.argv) == 1:
        from desktop.launcher import open_window
        return open_window(ROOT)
    parser = argparse.ArgumentParser(description=__doc__,
        epilog=f'Original BMWEmu contributions {COPYRIGHT} · {LICENSE_NAME}')
    parser.add_argument('--version', action='version', version='BMWEmu ' + VERSION)
    parser.add_argument('--no-browser', action='store_true', help='Keep the browser closed on startup')
    group = parser.add_mutually_exclusive_group(required=True)
    for flag, help_text in [
        ('license', 'Print the copyright notices and license terms'),
        ('self-test', 'Run local tests without firmware or a game'),
        ('listen', 'Monitor the local BetterCAN stream without driving any VM'),
        ('check', 'Compare local sources against the target BMWEmu runtime'),
        ('install', 'Back up and update integration sources in a stopped runtime'),
        ('start', 'Start a BMWEmu runtime with matching integration sources')]:
        group.add_argument('--' + flag, action='store_true', help=help_text)
    parser.add_argument('--runtime', type=Path, default=os.getenv('BMWEMU_RUNTIME'))
    opts = parser.parse_args()
    if opts.license:
        print(license_text(ROOT))
        return 0
    if opts.self_test:
        suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
        if not suite.countTestCases():
            raise ValueError('Missing tests')
        return int(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
    if opts.listen:
        return listen()
    if not opts.runtime:
        parser.error('Set --runtime PATH or BMWEMU_RUNTIME to your BMWEmu directory.')
    target = opts.runtime.resolve(strict=True)
    sys.path.insert(0, str(SRC))
    if not (target / 'one.py').exists() and native.compatible(target):
        if opts.install:
            parser.error('The native engine runs directly. Use --start instead of --install.')
        if opts.start:
            return native.start(target, opts.no_browser)
        native.inventory(target)
        return 0
    validate(target)
    if opts.start and os.name != 'nt':
        parser.error('This cockpit uses Win32. Select the native engine folder on macOS or Linux.')
    from idrive_link.shell import resources
    resources(target / 'ui', 'compatibility-check')
    if not any((target / 'ui/cockpit139').glob('vm-*.png')):
        print('Warning: existing runtime has no head-unit thumbnail set.')
    files = sources()
    changes = [r for r in files if digest(target / r) != digest(SRC / r)]
    print(f'{len(files)} integration sources | {len(changes)} differences')
    if changes:
        if opts.install:
            backup_and_install(target, changes)
            return 0
        for name in changes:
            print('Changed or missing:', name)
        return 1
    if opts.start:
        python = os.getenv('BMWEMU_PYTHON') or sys.executable
        args = [python, '-X', 'utf8', 'start.py']
        if opts.no_browser:
            args.append('--no-browser')
        return subprocess.call(args, cwd=target)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
