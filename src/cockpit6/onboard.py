"""A paired Ethernet endpoint, loaded only into the disposable NBT shim."""
import hashlib,os
from pathlib import Path
EVO={'better-nbt-f30','better-nbt-g30','x5-f15-id5'}
def enabled(eid):
    return (eid in EVO and os.getenv('IDEMU_COCKPIT_NET','1')!='0' and not any(
            os.getenv(k) for k in ('IDEMU_V850_EXTERNAL','IDEMU_DATA_CHANNEL','IDEMU_MOST_CLIENT','IDEMU_MOST_SERVER')))
def is_g(eid):
    import sys
    profiles=sys.modules.get('idrive_link.profiles')
    if profiles is None:return eid=='better-nbt-g30'
    d=profiles.get(eid)
    return d.get('chassis')=='G' and d.get('kind') in ('m5','g30-mid','g30-high')
def attach(files,eid):
    if not enabled(eid) or not is_g(eid):return False
    payload=Path(__file__).with_name('enet6.arm').read_bytes()
    if not payload.startswith(b'\x7fELF') or len(payload)>32768:return False
    bm,bt,b=files['/boot.sh']
    rm,rt,r=files['/rc.sh']
    agent=b'ksh /fs/shim/agent.sh > /dev/null 2>&1 &'
    start=b'echo done > /dev/shmem/start_net.done'
    if b.count(agent)!=1 or r.count(start)!=1 or '/enet6' in files:return False
    # UART5 is unused when the optional raw data channel is disabled. All
    # MOST, CAN/GPS, display and serial console channels remain independent.
    dev=b'devc-sernuke -N -u5 -E -F -b921600 -c48000000/13 0x4806A000^2,104 > /dev/null 2>&1 &'
    launch=(b'waitfor /dev/ser5 3\n'
            b'/fs/shim/enet6 > /dev/shmem/ki6.log 2>&1 &\n'
            b'waitfor /dev/shmem/ki6.ready 3\n')
    # The disposable guest image only has rules for the real car's VLAN.
    # Restrict the paired virtual endpoint to these service ports. Keep
    # the original rules, validate in the guest, never touch host networking.
    from .vlan6 import RULES,START
    launch+=START
    files['/ki6.conf']=(0o100644,bt,RULES)
    files['/enet6']=(0o100755,bt,payload)
    files['/boot.sh']=(bm,bt,b.replace(agent,dev))
    daemon=b'/opt/sys/bin/someip_sddaemon -c /etc/someip/someip.conf > /dev/null 2>&1 &'
    if r.count(daemon)==1:
        # Bound restart of the guest SD service. A new one is never started
        # until the former one has exited. This affects only this emulated pair.
        r=r.replace(daemon,b'( for KI_try in 1 2 3; do '+daemon[:-1]+b'; echo "$KI_try $?" >> /dev/shmem/ki6-sd.exit; sleep 1; done ) &')
    files['/rc.sh']=(rm,rt,r.replace(start,launch+start))
    return dict(enabled=True,vlan=73,network=hashlib.sha256(RULES+START).hexdigest(),sha256=hashlib.sha256(payload).hexdigest())
def connect(rt,w):
    from .lan6 import REQ
    info=(getattr(rt,'most_high_report',None) or {}).get('ethernet')
    if not enabled(rt.id) or not info or not info.get('enabled'):return
    p=Path(rt.run)/'ser1.sock.port'
    if p.is_file() and not p.is_symlink() and p.stat().st_size<16:
        try:port=int(p.read_text('ascii').strip())
        except (ValueError,OSError):return
        if 1024<=port<=65535:w.publish(REQ,dict(port=port,card=getattr(rt,'_ki6_map','')))

def prepare_profiles():
    # The existing chassis picker builds both the ordered coding.tab and
    # its verification rows from coding(). Keep them in sync, including the
    # startup decision and snapshot signature when changing MID vs HIGH.
    import sys,functools
    profiles=sys.modules.get('idrive_link.profiles')
    if profiles is None:return
    old=getattr(profiles,'coding',None)
    if not old or getattr(old,'_enet6',False):return
    @functools.wraps(old)
    def paired(eid,d):
        opts=old(eid,d)
        if eid not in EVO or not enabled(eid) or not isinstance(d,dict):return opts
        kind=d.get('kind')
        if d.get('chassis')!='G':return opts
        if not d.get('custom'):
            # Restore the original G30 Ethernet setting only on a virtual
            # G-series cluster. The stock model remains G30.
            return dict(opts,KOMBI_CIC=3) if kind in ('g30-mid','g30-high','m5') else opts
        if kind in ('g30-mid','g30-high','m5'):
            opts=dict(opts,KOMBI_CIC=3,KI_KOMBI_VARIANT={'g30-mid':3,'g30-high':1,'m5':6}[kind])
        if d.get('theme')=='m' and kind=='m5':
            opts=dict(opts,BAUREIHE='F90',HMI_BRAND='bmw_m',M_VEHICLE=1,M_VEHICLE_35UP=1,
                      HYBRID=0,EFF_DYN_TYPE_HYBRID=0)
        elif d.get('theme')=='standard':
            opts=dict(opts,BAUREIHE='G30',HMI_BRAND='bmw',M_VEHICLE=0,M_VEHICLE_35UP=0)
        return opts
    paired._enet6=True
    profiles.coding=paired

def _series(eid):
    if eid!='better-nbt-f30':return ''
    import sys
    profiles=sys.modules.get('idrive_link.profiles')
    if not profiles:return ''
    d=profiles.get(eid)
    if not d.get('custom') or d.get('chassis')!='G':return ''
    return 'F90' if d.get('theme')=='m' and d.get('kind')=='m5' else 'G30'

def vehicle_key(eid):
    key=('-evoro-'+VOLUME_HASH[:14]) if _series(eid) else ''
    if enabled(eid) and is_g(eid):
        from .vlan6 import RULES,START
        key+='-cc2-card-'+hashlib.sha256(RULES+START).hexdigest()[:12]
    return key

def vehicles(rt,cmd):
    # Replace only this process's read-only resource volume. Keep the
    # original disk for F15, and retain every original runtime overlay.
    kind=_series(rt.id)
    if not kind:return cmd,None
    img=Path(VOLUME_EVO)
    if not img.is_file() or img.stat().st_size!=VOLUME_SIZE:
        raise ValueError('EVO 原厂车型资源盘不完整')
    out=list(cmd)
    indexes=[i for i,v in enumerate(cmd) if isinstance(v,str) and
             v.startswith('loader,file=') and v.split(',addr=')[0].replace(chr(92),'/').endswith('/sdb.img')]
    if len(indexes)!=1:raise ValueError('EVO 数据盘装载点发生变化')
    i=indexes[0]
    out[i]='loader,file='+img.as_posix().replace(',',',,')+',addr='+out[i].split(',addr=',1)[1]
    return out,dict(model=kind,size=img.stat().st_size,sha256=VOLUME_HASH)

VOLUME_EVO=os.getenv('BMWEMU_EVO_VOLUME') or str(Path(__file__).with_name('EVO-F90.img'))
VOLUME_HASH='26462aed265cdbbbb9517f910b3f70a2003da560832f641323f52cd3c1c2a365'
VOLUME_SIZE=1056964608
