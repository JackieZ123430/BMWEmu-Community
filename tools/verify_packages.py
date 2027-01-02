"""Audit release archives without executing their contents, then write a hash manifest."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

root = Path(__file__).resolve().parents[1]
assets = Path(sys.argv[1])
revision = sys.argv[2]
version = sys.argv[3]
targets = {'Windows-x64': 'BMWEmu.exe', 'macOS-x64': 'BMWEmu.app/Contents/MacOS/BMWEmu',
           'macOS-arm64': 'BMWEmu.app/Contents/MacOS/BMWEmu',
           'Linux-x64': 'BMWEmu', 'Linux-arm64': 'BMWEmu'}
expected = {}
for name in subprocess.check_output(['git','ls-tree','--name-only','-r',revision],cwd=root).decode().splitlines():
    if name.startswith(('src/','desktop/','docs/','licenses/','tests/')) or name in (
            'LICENSE','NOTICE','CITATION.cff','README.md','README.zh-CN.md','CHANGELOG.md','BMWEmu.py','SECURITY.md',
            'CONTRIBUTING.md', 'tools/test_native.py', 'tools/check_tree.py'):
        expected[name] = subprocess.check_output(['git','show',revision+':'+name],cwd=root)
assert 'BMWEmu.py' in expected and 'desktop/native.py' in expected
manifest=[]
for label,entry in sorted(targets.items()):
    folder='BMWEmu-'+version+'-'+label
    f = assets / (folder+('.tar.gz' if label.startswith('Linux') else '.zip'))
    assert f.is_file() and f.stat().st_size > 1_000_000, f
    with (tarfile.open(f) if label.startswith('Linux') else zipfile.ZipFile(f)) as ar:
        if isinstance(ar,zipfile.ZipFile):
            assert ar.testzip() is None
            names=ar.namelist()
            read=ar.read
        else:
            names=ar.getnames()
            def read(n):
                return ar.extractfile(n).read()
        assert all(n.split('/')[0] == folder and '..' not in n.split('/') for n in names)
        for name, data in expected.items():
            assert read(folder+'/'+name) == data, (label,name)
        assert folder+'/'+entry in names
        assert any(n.startswith(folder+'/python/') and '/LICENSE' in n for n in names)
        assert not any(n.endswith(('.qcow2','.vhd','.img','.ncd','.pem.key','profiles.json','runtime.local.json')) for n in names)
        if label.startswith('Windows'):
            for n in ('BMWEmu.exe','src/idrive_link/BMWEmu-Cluster.exe','python/python.exe'):
                data=read(folder+'/'+n)
                offset=int.from_bytes(data[60:64],'little')
                assert data[:2] == b'MZ' and data[offset:offset+6] == b'PE\0\0\x64\x86'
        else:
            data=read(folder+'/python/bin/python3.12')
            if label.startswith('macOS'):
                assert data[:4] == b'\xcf\xfa\xed\xfe'
                assert int.from_bytes(data[4:8],'little') == (0x100000c if label.endswith('arm64') else 0x1000007)
                assert (ar.getinfo(folder+'/'+entry).external_attr>>16) & 0o111
            else:
                assert data[:4] == b'\x7fELF'
                assert int.from_bytes(data[18:20],'little') == (183 if label.endswith('arm64') else 62)
                assert ar.getmember(folder+'/'+entry).mode & 0o111
    digest=hashlib.sha256(f.read_bytes()).hexdigest()
    manifest.append(f'{digest}  {f.name}\n')
    print('Verified',label,len(expected),'project files',f.stat().st_size,digest)
assert len(list(assets.iterdir())) == len(targets)
(assets/'SHA256SUMS.txt').write_text(''.join(manifest),encoding='ascii')
