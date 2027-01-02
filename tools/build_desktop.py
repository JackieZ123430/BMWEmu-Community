"""Build a portable archive on the target OS with a pinned CPython distribution."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from desktop import VERSION

PYTHON = '3.12.16'
BUILD = '20261215'
# astral-sh/python-build-standalone install_only_stripped archives, including their licenses.
DIGESTS = {
    'aarch64-apple-darwin':'608715a9847420a9928bdf8d2fb8138b85fdd688880a5f957c25513160597255',
    'aarch64-unknown-linux-gnu':'377068f63325422b75679c9c1b3f9a73d5630ea545b289cfe4bc6b969dfd1c20',
    'x86_64-apple-darwin':'c6383b7e07bfda82bde259e716b1a66b57e794601bc883c4a60a14d5685fa995',
    'x86_64-pc-windows-msvc':'51ce1061f62891598a63d3adefd55d4e6381ac82f2d2dbc7fe352511789831da',
    'x86_64-unknown-linux-gnu':'482ab7e324d42b0701f9ae88a8a86e9591b84a9a89d69e91d760796474609aad',
}
SYSTEMS = {'win32':('Windows','pc-windows-msvc'), 'darwin':('macOS','apple-darwin'),
           'linux':('Linux','unknown-linux-gnu')}
ARCHES = {'amd64':'x86_64','x86_64':'x86_64','arm64':'aarch64','aarch64':'aarch64'}


def python_runtime(target, folder, archive):
    name = f'cpython-{PYTHON}+{BUILD}-{target}-install_only_stripped.tar.gz'
    url = f'https://github.com/astral-sh/python-build-standalone/releases/download/{BUILD}/{name}'
    if not archive:
        archive = folder.parent / name
        subprocess.run(['curl','-fsSL','--retry','3','-o',str(archive),url], check=True)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGESTS[target]:
        raise ValueError('CPython archive digest mismatch')
    with tarfile.open(archive) as tar:
        tar.extractall(folder, filter='data')
    (folder/'PYTHON-SOURCE.txt').write_text(url + '\nSHA-256  ' + DIGESTS[target] + '\n', 'utf8')


def sources(dest):
    paths = subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().strip('\0').split('\0')
    for rel in paths:
        if rel.startswith(('desktop/','src/','tests/','docs/','licenses/')) or rel in (
                'BMWEmu.py','README.md','README.zh-CN.md','LICENSE','NOTICE','CITATION.cff','CHANGELOG.md',
                'SECURITY.md','CONTRIBUTING.md','tools/check_tree.py','tools/test_native.py'):
            dst = dest / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, dst)


def launchers(dest):
    if os.name == 'nt':
        # Build inside the release staging directory, keeping objects outside the project.
        for src,out,extra in [('desktop/windows.cpp','BMWEmu.exe',['user32.lib']),
                              ('src/idrive_link/cluster_window.cpp','src/idrive_link/BMWEmu-Cluster.exe',
                               ['/SUBSYSTEM:WINDOWS','user32.lib','gdi32.lib','shell32.lib'])]:
            subprocess.run(['cl.exe','/nologo','/O2','/MT','/EHsc','/std:c++17','/utf-8',
                            str(dest/src),'/Fe:'+str(dest/out),'/link',*extra], cwd=dest.parent,check=True)
        return 'BMWEmu.exe'
    command = 'BMWEmu.command' if sys.platform=='darwin' else 'BMWEmu'
    entry = dest/command
    entry.write_text('''#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$root/python/bin/python3" -E -s -B -X utf8 "$root/BMWEmu.py" "$@"
''', 'utf8')
    entry.chmod(0o755)
    if sys.platform == 'darwin':
        app = dest/'BMWEmu.app/Contents'
        (app/'MacOS').mkdir(parents=True)
        import plistlib
        with (app/'Info.plist').open('wb') as stream:
            plistlib.dump(dict(CFBundleIdentifier='org.bmwemu.desktop',CFBundleExecutable='BMWEmu',
                                CFBundleName='BMWEmu',CFBundlePackageType='APPL',
                                CFBundleVersion=VERSION,CFBundleShortVersionString=VERSION),stream)
        binary=app/'MacOS/BMWEmu'
        binary.write_text('''#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/../../.." && pwd)
exec "$root/BMWEmu.command" "$@"
''', 'utf8')
        binary.chmod(0o755)
    return command


def package(options):
    osname,suffix = SYSTEMS[sys.platform]
    machine = ARCHES[platform.machine().lower()]
    arch = 'arm64' if machine == 'aarch64' else 'x64'
    label = f'BMWEmu-{VERSION}-{osname}-{arch}'
    dest = options.out.resolve()
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        stage = tmp / label
        stage.mkdir()
        sources(stage)
        python_runtime(machine+'-'+suffix, stage, options.python_archive)
        cmd = launchers(stage)
        unpack = tmp / 'test extracted'
        unpack.mkdir()
        if sys.platform=='linux':
            result = dest / (label+'.tar.gz')
            with tarfile.open(result,'w:gz',compresslevel=5) as tar:
                tar.add(stage,arcname=label)
            with tarfile.open(result) as tar:
                tar.extractall(unpack,filter='data')
        elif sys.platform=='darwin':
            result = dest / (label+'.zip')
            subprocess.run(['ditto','-c','-k','--keepParent',str(stage),str(result)],check=True)
            subprocess.run(['ditto','-x','-k',str(result),str(unpack)],check=True)
        else:
            result = dest / (label+'.zip')
            with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
                for p in stage.rglob('*'):
                    if p.is_file():
                        z.write(p,p.relative_to(tmp))
            with zipfile.ZipFile(result) as z:
                z.extractall(unpack)
        app = unpack / label
        exe = app / cmd
        py = app / ('python/python.exe' if os.name=='nt' else 'python/bin/python3')
        if not (app/'python/LICENSE.txt').is_file() and not list((app/'python').rglob('LICENSE*')):
            raise ValueError('Missing Python licenses')
        def run(*args):
            subprocess.run(list(map(str,args)),check=True,cwd=unpack,timeout=70)
        run(exe,'--version')
        run(exe,'--self-test')
        run(py,'-B','-s','-c','import tkinter,platform; print(platform.machine(),tkinter.Tcl().eval("info patchlevel"))')
        if options.gui_test:
            run(py,'-B','-s','-X','utf8',ROOT/'tools/test_launcher.py',app)
        if sys.platform=='darwin':
            run(app/'BMWEmu.app/Contents/MacOS/BMWEmu','--version')
        if options.engine:
            external = options.engine.resolve()
            run(exe,'--check','--runtime',external)
            run(py,'-B','-s','-X','utf8',app/'tools/test_native.py',app,external)
        print(label, result.stat().st_size,hashlib.sha256(result.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--engine',type=Path)
    parser.add_argument('--gui-test',action='store_true')
    parser.add_argument('--python-archive',type=Path)
    parser.add_argument('--out',type=Path,default=ROOT/'dist')
    package(parser.parse_args())
