"""Rehearse installation only in temporary directories."""
from pathlib import Path
import io
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import BMWEmu as cli


class Release(unittest.TestCase):
    def test_license_does_not_require_runtime(self):
        output = io.StringIO()
        with patch.object(sys, 'argv', ['BMWEmu.py', '--license']), patch.object(sys, 'stdout', output):
            self.assertEqual(cli.main(), 0)
        for name in ('NOTICE', 'LICENSE'):
            self.assertIn((cli.ROOT / name).read_text(encoding='utf8').strip(), output.getvalue())

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for marker in cli.RUNTIME_FILES:
            path = self.root / marker
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(b'local state')
        self.old = self.root / 'idrive_link' / 'game_link.py'
        self.old.write_bytes(b'old')
        self.new = self.root / 'idrive_link' / 'game_targets.py'

    def test_overlay(self):
        cli.validate(self.root)
        files = cli.sources()
        self.assertGreater(len(files), 0)
        with patch('socket.socket.connect_ex', return_value=1):
            cli.backup_and_install(self.root, files)
        for f in files:
            self.assertEqual(cli.digest(self.root / f), cli.digest(cli.SRC / f))
        for marker in cli.RUNTIME_FILES:
            self.assertEqual((self.root / marker).read_bytes(), b'local state')
        backup = next(self.root.glob('.bmwemu-backup-*'))
        self.assertEqual((backup / 'idrive_link/game_link.py').read_bytes(), b'old')

    def test_rollback(self):
        copy = cli.copy_file
        def fault(src, dest):
            if dest.name == 'garage.js':
                raise OSError('interrupted')
            copy(src, dest)
        files = [self.old.relative_to(self.root), self.new.relative_to(self.root), Path('idrive_link/garage.js')]
        with patch('socket.socket.connect_ex', return_value=1), patch.object(cli, 'copy_file', fault):
            with self.assertRaisesRegex(OSError, 'interrupted'):
                cli.backup_and_install(self.root, files)
        self.assertFalse(self.new.exists())
        self.assertEqual(self.old.read_bytes(), b'old')

    def test_unrelated_directory_and_live_port(self):
        with self.assertRaises(ValueError):
            cli.validate(self.root / 'ui')
        with patch('socket.socket.connect_ex', return_value=0):
            with self.assertRaises(ValueError):
                cli.backup_and_install(self.root, cli.sources())
        self.assertFalse(self.new.exists())
