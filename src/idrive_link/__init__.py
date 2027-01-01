"""BMWEmu driver controls. Local-only instruments for CIC/ID4/ID5/ID6."""
import os, threading, time
from . import profiles, settings

VERSION='2026.12.29.2'
START_LOCK=threading.RLock()

def _profile(rt):
    if getattr(rt,'cluster_only',False):
        return dict(**rt.solo_profile,version=VERSION,canSwitch=False,clusterOnly=True,
                    applied=False,sha='',actual={},resource={},privateVolumes=False,
                    ethernet=False,pending='',reason='')
    d=profiles.get(rt.id)
    proof=profiles.PROOF.get(rt.id)
    rep=getattr(rt,'most_high_report',{}) or {}
    confirmed=bool(proof and rep.get('enabled') and any(proof['sha256'][:16] in str(x) for x in rep.get('menu_edits',[])))
    return dict(**d,version=VERSION,canSwitch=rt.id in profiles.EVO,
                applied=confirmed,sha=proof['sha256'][:16] if confirmed else '',
                actual={k:v['value'] for k,v in proof['rows'].items() if k in ('BAUREIHE','KI_KOMBI_VARIANT','M_VEHICLE','KOMBI_CIC','HMI_BRAND')} if confirmed else {},
                resource=rep.get('vehicle_resources') or {},
                privateVolumes=bool(getattr(rt,'_idrive_cow',False)),
                ethernet=bool((rep.get('ethernet') or {}).get('enabled')) if isinstance(rep.get('ethernet'),dict) else False,
                pending=getattr(rt,'idrive_pending',''),
                reason=getattr(rt,'idrive_error',''))

def _boot_meter(app,rt,kind,pose=None):
    from cockpit6 import host6 as host
    try:
        deadline=time.monotonic()+180
        while getattr(rt,'idrive_pending','')==kind and time.monotonic()<deadline:
            if app.runtime_for(rt.id) is not rt or rt.state in ('stopped','error','failed'):return
            if host.online(rt):
                with host._lock:
                    if getattr(rt,'idrive_pending','')!=kind or host._live:return
                    # Restrict hand-over to this one creation. A later attach
                    # to an already running head unit must read its current bus.
                    rt.idrive_join_pose=(kind,pose) if pose else None
                    try:
                        host.api(rt,'POST','input/f-meter',{'env':rt.id},{'revision':'','select':kind})
                    finally:
                        rt.idrive_join_pose=None
                return
            time.sleep(.35)
        if getattr(rt,'idrive_pending','')==kind:rt.idrive_error='车机启动超过三分钟'
    except Exception as err:
        if getattr(rt,'idrive_pending','')==kind:
            rt.idrive_error='仪表启动失败，'+type(err).__name__
    finally:
        # A superseded waiter cannot clear another board's pending launch.
        with host._lock:
            if getattr(rt,'idrive_pending','')==kind:rt.idrive_pending=''

def change(server,rt,d):
    from cockpit6 import host6 as host
    import parking_owner
    app=server.APP
    with START_LOCK,app.lock:
        origin=parking_owner.status(app)
        if (origin.get('instance')!=d['expected'] or origin.get('env')!=rt.id or not host.online(rt)
            or app.runtime_for(rt.id) is not rt):
            raise ValueError('车机已切换，请刷新控制栏')
        with host._lock:
            old=host._live
            if d['revision']!=(old.revision if old and old.rt is rt else ''):
                raise ValueError('仪表已切换，请刷新控制栏')
        if rt.id not in profiles.EVO:raise ValueError('当前主机没有 F/G 编码选项')
        if bool(os.getenv('IDEMU_V850_EXTERNAL')):raise ValueError('外部 V850 模式不应用模拟编码')
        if d['profile']=='factory':
            dest,target=rt.id,profiles.defaults(rt.id)
        else:
            spec=d['profile']
            if not isinstance(spec,dict) or set(spec)!={'chassis','theme','kind'}:
                raise ValueError('仪表配置无效')
            dest,target=profiles.destination(rt.id,**spec)
        if app.build_info(dest)['state']!='ready':
            raise ValueError('目标车机镜像未就绪')
        prev=profiles.get(dest)
        launch=profiles.launch_coding(dest,target)
        active=profiles.PROOF.get(rt.id,{}).get('rows',{})
        matches=not launch or (_profile(rt)['applied'] and
            all(active.get(k,{}).get('value')==v for k,v in launch.items()))
        if dest==rt.id and profiles.launch_coding(dest,prev)==launch and matches:
            if getattr(rt,'cluster_suppressed',False) and not old:
                profiles.put(dest,target)
                return dict(restart=False,env=dest,meter=host.api(rt,'GET','run/f-meter',{'env':dest},{}),profile=_profile(rt))
            status=host.api(rt,'POST','input/f-meter',{'env':dest},{'revision':d['revision'],'select':target['kind']})
            profiles.put(dest,target)
            return dict(restart=False,env=dest,meter=status,profile=_profile(rt))
        host_only=bool(getattr(rt,'cluster_suppressed',False) and not old)
        rt.idrive_pending=''
        app.stop(rt.id)
        if app.running_ids():raise ValueError('原车机仍在关闭')
        try:
            profiles.put(dest,target)
            app.start(dest,cold=True)
            new=app.need_rt(dest)
            new.cluster_suppressed=host_only
            new.idrive_pending='' if host_only else target['kind']
            if not host_only:threading.Thread(name='BMWEmu.CockpitStart',target=_boot_meter,args=(app,new,target['kind']),daemon=True).start()
        except Exception:
            profiles.put(dest,prev)
            if not app.running_ids():app.start(rt.id,cold=True)
            raise
        return dict(restart=True,env=dest,profile=_profile(new),owner=parking_owner.status(app))

def install(server,base,nbt):
    import cockpit6,parking_owner
    from . import meter,volumes
    if getattr(server,'_idrive_link',None):return
    profiles.install(base,nbt)
    volumes.install()
    meter.install()
    from . import web
    web.install(server,base)
    from . import media
    media.install(server)
    from . import xm_console
    xm_console.install(server,base)
    original=cockpit6.api
    def api(rt,method,path,q,data):
        if path=='input/f-meter' and method=='POST' and isinstance(data,dict) and set(data)=={'revision','profile','expected'}:
            if getattr(rt,'cluster_only',False):raise ValueError('仅仪表模式不支持车机编码')
            if q!={'env':rt.id}:raise ValueError('车机参数无效')
            return change(server,rt,data)
        result=original(rt,method,path,q,data)
        if path!='run/f-screen' and isinstance(result,dict):
            if method=='POST' and isinstance(data,dict) and 'select' in data:
                rt.idrive_pending=''
                if getattr(rt,'cluster_only',False):
                    if data['select']:rt.solo_profile=dict(rt.solo_profile,kind=data['select'])
                else:
                    rt.cluster_suppressed=not bool(data['select'])
                    if data['select']:profiles.select(rt.id,data['select'])
            # Shallow copy. Readers never edit the session's public state.
            result=dict(result,profile=_profile(rt),settings=rt.idrive_settings.report() if hasattr(rt,'idrive_settings') else None)
            if result.get('state')=='on' and result.get('values') and path in ('run/f-meter','input/f-meter'):
                from cockpit6 import host6 as host
                active=host._live
                if isinstance(active,meter.Meter) and active.rt is rt:
                    recent=active.drive_feedback(result.get('revision'),result['values'])
                    if recent:result['feedback']=recent
            if getattr(rt,'cluster_only',False):
                result['instance']=rt.solo_instance
            elif rt.id in profiles.EVO:
                owner=parking_owner.status(server.APP)
                result['instance']=owner['instance'] if owner['env']==rt.id else ''
        return result
    cockpit6.api=api
    server._idrive_link=VERSION
