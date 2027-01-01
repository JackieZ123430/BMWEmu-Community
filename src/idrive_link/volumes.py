"""Open the paired F-series head unit's two factory volumes copy-on-write.

The same OMAP5 emulator already ships with the isolated G-series setups.
No network card or Ethernet configuration is requested on an F-series HU.
The original loader remains the fallback for all other configurations.
"""
import hashlib
import os
from pathlib import Path

_ENGINE='1bd4b6d2a55057d1c9278d45da31c2b6a3662b9152ea83cc825cc83a46a3bced'
_STOCK='036aeff346494284c5f4a240b35110ddaf85b948e62936228f43d38c427162fc'
_SUPPORTED={'x5-f15-id5','better-nbt-f30'}

def adapt(rt,argv,kwargs,adapter,imgs,map_volumes):
    if (rt.id not in _SUPPORTED or not argv or any(k in argv for k in ('-incoming','-loadvm','-snapshot'))
            or os.getenv('IDEMU_V850_EXTERNAL') or os.getenv('IDEMU_G6_SERIAL')=='1'):
        return argv
    if os.getenv('IDEMU_F_COW','1')!='1' or os.getenv('IDEMU_G6_COW','1')!='1':
        return argv
    report=getattr(rt,'most_high_report',{}) or {}
    if not report.get('enabled') or (report.get('ethernet') or {}).get('enabled') or getattr(rt,'_ki6_map',''):
        return argv
    if '-M' not in argv or argv[argv.index('-M')+1:][:1]!=['omap5-uevm']:
        return argv
    # Never silently swap an arbitrary QEMU binary for a different build.
    stock=Path(argv[0])
    if (not stock.is_absolute() or stock.name.lower()!='qemu-system-arm.exe' or
            not stock.is_file() or adapter.get('cow')!=1 or not adapter.get('path') or not adapter.get('bin')):
        return argv
    exe=Path(adapter['path'])
    dll=Path(adapter['bin'])
    if (adapter.get('sha256')!=_ENGINE or not exe.is_absolute() or not dll.is_absolute()
            or not dll.is_dir() or exe.name!='qemu-system-arm.exe'
            or not exe.is_file() or exe.stat().st_size!=8428032):
        return argv
    env=dict(kwargs.get('env') or os.environ)
    if any(k.upper() in ('IDEMU_KI6_CARD','IDEMU_KI6_SDA','IDEMU_KI6_SDB') for k in env):
        return argv
    with stock.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=_STOCK:return argv
    with exe.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=_ENGINE:return argv
    # card6 validates the address, size, raw format and paths of SDA and
    # SDB. Require both before changing any command-line argument.
    short=map_volumes(list(argv),env,Path(rt.img),Path(imgs),Path(rt.run))
    if len(short)+4!=len(argv) or not all(env.get('IDEMU_KI6_SD'+n) for n in ('A','B')):
        return argv
    if 'IDEMU_KI6_CARD' in env or short[0]!=argv[0]:return argv
    env['PATH']=str(dll)+os.pathsep+env.get('PATH','')
    argv=[str(exe),*short[1:]]
    kwargs['env']=env
    rt._idrive_cow=True
    return argv

def install():
    if os.name!='nt':return
    from cockpit6 import card6,onboard,link6
    old=getattr(card6,'start',None)
    if old is None or getattr(old,'_idrive_volumes',False):return
    def launch(rt,cmd,kwargs):
        rt._idrive_cow=False
        argv=old(rt,cmd,kwargs)
        env=kwargs.get('env') or {}
        if (getattr(rt,'_ki6_map','') and env.get('IDEMU_KI6_SDA') and env.get('IDEMU_KI6_SDB')):
            rt._idrive_cow=True
        if rt.id not in _SUPPORTED:return argv
        try:
            argv=adapt(rt,argv,kwargs,link6.config().get('headAdapter') or {},
                         onboard.VOLUME_EVO,card6.private_volumes)
        except (OSError,AttributeError,KeyError,TypeError,ValueError,IndexError):
            pass
        from .f15_scene import attach
        return attach(rt,argv,kwargs,onboard.VOLUME_EVO)
    launch._idrive_volumes=True
    card6.start=launch
