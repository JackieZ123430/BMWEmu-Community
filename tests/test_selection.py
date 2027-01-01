"""Compatibility and file reference tests without proprietary data."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from idrive_link import firmware_sources as fw, profiles


class Selection(unittest.TestCase):
    def test_cluster_filter(self):
        for env in (profiles.CIC, profiles.ID4, 'nbt', 'hu-nbt'):
            self.assertEqual(profiles.supported(env), ('6wb', 'i8'))
        for env in (profiles.ID5, profiles.G30, profiles.ID6):
            self.assertEqual(profiles.supported(env), profiles.KINDS)
        self.assertEqual(profiles.supported(None, solo=True), profiles.KINDS)

    def test_swfl_reference(self):
        item = fw.evo_items({'id': profiles.ID4})[0]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            sample = folder / 'swfl_0000271a.bin.001_060_001'
            sample.touch()
            with self.assertRaises(ValueError):
                fw.validate(item, str(sample))
            sample.write_bytes(b'test fixture only')
            self.assertEqual(fw.validate(item, str(sample)), str(sample))
            for name in ('swfl_0000271a.bin.001_060_002', 'swfk_0000271a.bin.001_060_001',
                         'swfl_00002720.bin.001_060_001'):
                wrong = folder / name
                wrong.write_bytes(b'test fixture only')
                with self.assertRaises(ValueError):
                    fw.validate(item, str(wrong))
