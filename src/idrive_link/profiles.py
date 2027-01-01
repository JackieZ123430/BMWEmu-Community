"""Per-head-unit preferences. Apply only to the volatile MOST launch image."""
from pathlib import Path
import json, os, threading, hashlib, time
from cockpit6.vehicle6 import CIC, ID4, ID5, G30, ID6

KINDS = ('6wb', 'g30-mid', 'g30-high', 'm5', 'i8')
F_KINDS = ('6wb','i8')
def supported(eid,solo=False):
    if not solo and eid in (CIC,ID4,'nbt','hu-nbt'):return F_KINDS
    return KINDS
ALL = (CIC, ID4, ID5, G30, ID6)
EVO = (ID5, G30, ID6)
BASE = Path(__file__).resolve().parent.parent
LOCK = threading.RLock()
IN_USE = {}
PROOF = {}

def init(base):
    global BASE
    BASE = Path(base).resolve()

def defaults(eid):
    # The stock G30 / ID5 image already carries KI variant 6. Preserve it
    # until the driver chooses an explicit profile.
    group = 'G' if eid == G30 else 'F'
    kind = 'm5' if eid == G30 else '6wb'
    return dict(chassis=group, theme='m' if eid == G30 else 'standard', kind=kind, custom=False)

def path(eid):
    if eid not in ALL:
        raise ValueError('没有此车机的联动配置')
    return BASE / 'cockpit-settings' / (eid+'.json')

def valid(eid, d):
    if not isinstance(d,dict) or set(d) != {'chassis','theme','kind','custom'}:
        return False
    if d['kind'] not in supported(eid) or d['theme'] not in ('standard','m') or type(d['custom']) != bool:
        return False
    return d['chassis'] in (('F','G') if eid==ID6 else ('G',) if eid==G30 else ('F',))

def get(eid):
    p = path(eid)
    try:
        d = json.loads(p.read_bytes())
        if valid(eid,d):
            return d
    except (ValueError, OSError):
        pass
    return defaults(eid)

def put(eid, d):
    if not valid(eid, d):
        raise ValueError('底盘或仪表选项无效')
    with LOCK:
        p = path(eid)
        p.parent.mkdir(exist_ok=True)
        if p.parent.resolve()!=p.parent:
            raise ValueError('仪表偏好目录不是独立目录')
        if p.exists() and (p.resolve()!=p or p.stat().st_nlink>1):
            raise ValueError('配置文件有其他引用')
        # No firmware or the user's env.json is touched.
        tmp = p.with_name('.idrive-%x.tmp'%time.monotonic_ns())
        try:
            with tmp.open('xb') as f:
                f.write((json.dumps(d, ensure_ascii=False, indent=2)+'\n').encode())
            os.replace(tmp,p)
        finally:
            tmp.unlink(missing_ok=True)

def select(eid, kind):
    if kind:
        with LOCK:
            d = get(eid)
            if d['kind'] != kind:
                put(eid, dict(d,kind=kind))

def choices(eid,solo=False):
    d = get(eid)
    first = d['kind']
    return [first] + [k for k in supported(eid,solo) if k != first]

def destination(eid, chassis, theme, kind):
    if eid not in EVO or chassis not in ('F','G') or theme not in ('standard','m') or kind not in KINDS:
        raise ValueError('底盘、主题或仪表无效')
    dest = ID6 if eid == ID6 else G30 if chassis=='G' else ID5
    return dest, dict(chassis=chassis,theme=theme,kind=kind,custom=True)

def coding(eid,d):
    if eid not in EVO or not d['custom']:
        return {}
    m = int(d['theme']=='m')
    # A chassis selection really changes BAUREIHE. Changing just the cluster
    # does not silently change the base car, audio or installed packages.
    variant = 6 if m else (0 if eid==ID5 else 1)
    return dict(BAUREIHE='G30' if d['chassis']=='G' else 'F15',
                M_VEHICLE=m, M_VEHICLE_35UP=m, KI_KOMBI_VARIANT=variant,
                KI_TAFEL_KONFIGURATION=1, KI_BRIGHTNESS=1, LOUPE_TACHO_KOMBI=1,
                DRIVE_MODE_KOMBI=1, KOMBIGUIDING_SCHALTBAR=1, KI_DISP_CB_M_FAHRDYNAMIK=m,
                KI_DISP_CB_LUPE_TACHO=1, KI_DISP_CB_SPEED_DIGITAL=1, KI_DISP_CB_CLOCK=1,
                KI_DISP_CB_BC=1, KI_DISP_CB_FAHRMODUSANSICHT=1,
                KI_DISP_CB_BC_RANGE_ENABLE=1, KI_DISP_CB_BC_AVERAGE_SPEED_CONS_ENABLE=1,
                KI_DISP_CB_MOTOR_TEMP_BC_ENABLE=1)

def launch_coding(eid,d):
    # Keep the installed G stack on B011 v2 by default. The explicit
    # MOST option and MOST-only instruments still use 702 + CA7.
    if os.getenv('IDEMU_V850_EXTERNAL'):return {}
    opts=coding(eid,d)
    menu=os.getenv('IDEMU_CLUSTER_MENU','').lower()
    if (opts and eid in EVO and d.get('custom') and d.get('chassis')=='G'
            and (menu=='most' or (d.get('kind') in ('6wb','i8') and menu!='ethernet'))):
        opts=dict(opts,KOMBI_CIC=0)
    if (eid==G30 and d.get('custom') and d.get('theme')=='m'
            and not os.getenv('IDEMU_V850_EXTERNAL')):
        # The 007_051_002 brand data has scene_ID5.pbw only under bmw/id5.
        # bmwm has ID6L widgets but no ID5 scene. Use BMW ID5 on G30,
        # retaining M mode, M menus, the real IC_HIGH_M and its own variant.
        opts=dict(opts,BAUREIHE='G30',HMI_BRAND='bmw',M_VEHICLE=1,
                  M_VEHICLE_35UP=1,HYBRID=0,EFF_DYN_TYPE_HYBRID=0)
    if f15_m_brand(eid,d):
        # The ID6 M resources and the original F15 vehicle coexist in the
        # supplied EVO volume. Preserve the user's F-series selection.
        opts=dict(opts,BAUREIHE='F15',HMI_BRAND='bmw_m',M_VEHICLE=1,
                  M_VEHICLE_35UP=1,KI_KOMBI_VARIANT=6)
    if f90_brand(eid,d):
        # A hot-swapped cluster must not turn an M head unit back into
        # standard BMW the next time that head unit starts.
        opts=dict(opts,BAUREIHE='F90',HMI_BRAND='bmw_m',M_VEHICLE=1,
                  M_VEHICLE_35UP=1,HYBRID=0,EFF_DYN_TYPE_HYBRID=0)
    return opts

def f15_m_brand(eid,d):
    from cockpit6 import onboard
    return (eid==ID6 and d.get('custom') and d.get('chassis')=='F'
            and d.get('theme')=='m' and onboard.enabled(eid)
            and hasattr(onboard,'VOLUME_EVO') and hasattr(onboard,'_series'))

def f90_brand(eid,d):
    from cockpit6 import onboard
    return (eid==ID6 and d.get('custom') and d.get('chassis')=='G'
            and d.get('theme')=='m' and onboard.enabled(eid)
            and hasattr(onboard,'VOLUME_EVO') and hasattr(onboard,'_series'))

def install_resources():
    # Preserve the ID6 M head-unit volume for all hot-swapped clusters.
    # The firmware loader and snapshot key share this process-local selector.
    import functools
    from cockpit6 import onboard
    original=getattr(onboard,'_series',None)
    if not original or getattr(original,'_f90_link',False):return
    @functools.wraps(original)
    def series(eid):
        if eid==ID6:
            d=get(eid)
            if f90_brand(eid,d):return 'F90'
            if f15_m_brand(eid,d):return 'F15'
        return original(eid)
    series._f90_link=True
    onboard._series=series
    # Preserve the G endpoint across hot swaps and subsequent cold boots,
    # including a previous session which finished on a MOST-only board.
    is_g=getattr(onboard,'is_g',None)
    if is_g and not getattr(is_g,'_keep_g',False):
        @functools.wraps(is_g)
        def paired_g(eid):
            if eid in EVO:
                cfg=get(eid)
                if cfg['custom'] and cfg['chassis']=='G':return True
            return is_g(eid)
        paired_g._keep_g=True
        onboard.is_g=paired_g

def rewrite(raw,opts):
    from idemu import codegen
    if len(raw)%6:
        raise ValueError('原始 coding.tab 长度不正确')
    rows = [raw[n:n+6] for n in range(0,len(raw),6)]
    added = {}
    for name,value in opts.items():
        cell,count,warn = codegen.build_table({name:value})
        if warn or count!=1 or len(cell)!=6 or not cell[4]:
            raise ValueError('无法匹配编码 '+name)
        positions = [i for i,b in enumerate(rows) if b[:5]==cell[:5]]
        if positions:
            for n in positions:
                rows[n] = cell
        else:
            positions = [len(rows)]
            rows.append(cell)
        added[name] = {'value':value,'offset':positions[-1]*6,'raw':cell.hex()}
    # Check the resulting table using the actual ordered masks, including
    # any later entries touching the same byte.
    fields = {}
    for b in rows:
        fields[b[:4]]=(fields.get(b[:4],0) & ~b[4]) | b[5]
    for name,proof in added.items():
        b = bytes.fromhex(proof['raw'])
        if fields[b[:4]] & b[4] != b[5]:
            raise ValueError('存在冲突的仪表编码 '+name)
    return b''.join(rows), added

def install(base, nbt):
    init(base)
    install_resources()
    from cockpit6 import onboard
    onboard.prepare_profiles()
    import evo_profile
    original = evo_profile.clean
    key = nbt.snapshot_key
    def clean(files, vehicle_id):
        edits = original(files, vehicle_id)
        if vehicle_id not in EVO or os.getenv('IDEMU_V850_EXTERNAL'):
            return edits
        d = get(vehicle_id)
        opts = launch_coding(vehicle_id,d)
        PROOF.pop(vehicle_id,None)
        if opts:
            mode,stamp,old = files['/coding.tab']
            new,rows = rewrite(old,opts)
            files['/coding.tab'] = mode,stamp,new
            PROOF[vehicle_id] = dict(rows=rows, sha256=hashlib.sha256(new).hexdigest())
            edits = [*edits,'BMWEmu '+d['chassis']+' '+d['theme']+' '+PROOF[vehicle_id]['sha256'][:16]]
        IN_USE[vehicle_id] = d
        return edits
    def signature(rt):
        s = key(rt)
        if rt.id in EVO:
            values = launch_coding(rt.id,get(rt.id))
            if values:
                s += '-cluster-'+hashlib.sha256(json.dumps(values,sort_keys=True).encode()).hexdigest()[:14]
        return s
    evo_profile.clean = clean
    nbt.snapshot_key = signature
