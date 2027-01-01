"""One private controller for paired, HU only and independent cluster starts."""
from __future__ import annotations
import os
import secrets
import threading

from . import START_LOCK, _boot_meter, profiles

MODES = ('both', 'cluster', 'host')
SOLO_ROUTES = frozenset(('run/f-screen','run/f-meter','input/f-meter'))
POSE = ('terminal','speed','rpm','gear','gear_number','drive_mode','throttle','steering','drivelogic',
        'trip_auto','trip_km','odometer','average','consumption')


def target(data):
    if (not isinstance(data,dict) or set(data) !=
            {'expected','revision','mode','env','chassis','theme','kind'}):
        raise ValueError('启动参数不完整')
    mode, eid, kind = (data[k] for k in ('mode','env','kind'))
    if (mode not in MODES or eid not in profiles.ALL or kind not in profiles.KINDS
            or not all(isinstance(v,str) for v in data.values())):
        raise ValueError('启动方式、车机或仪表型号无效')
    if kind not in profiles.supported(eid,mode=='cluster'):
        raise ValueError('此车机只支持 F 系 6WB 和 i8 I12')
    if eid in profiles.EVO:
        dest, profile = profiles.destination(eid,data['chassis'],data['theme'],kind)
        if dest != eid:
            raise ValueError('底盘与车机不匹配')
    else:
        profile = dict(profiles.defaults(eid),kind=kind)
        if (data['chassis'],data['theme'])!=(profile['chassis'],profile['theme']):
            raise ValueError('此代车机不支持切换底盘或主题')
    return mode,eid,profile


class Controller:
    """A standalone runtime never goes into app.runtimes or claims a live HU."""
    def __init__(self,app,server,closing):
        import cockpit6, parking_owner
        from cockpit6 import host6
        self.app,self.error,self.closing = app,server.ApiError,closing
        self.host,self.owner = host6,parking_owner.status
        self.api = lambda *args,**kwargs: cockpit6.api(*args,**kwargs)
        self.solo = None

    def _runtime(self):
        owner = self.owner(self.app)
        if owner['count']>1 or (self.solo and owner['count']):
            raise self.error('运行实例冲突，已保留原有进程',409)
        rt = self.solo or (self.app.runtime_for(owner['env']) if owner['count'] else None)
        if rt and rt is not self.solo and rt.id not in profiles.ALL:
            raise self.error('其他车机正在运行',409)
        return rt, owner

    def _bound(self,rt):
        meter = self.host._live
        if meter and meter.rt is not rt:
            raise self.error('仪表已由其他实例使用',409)
        return meter

    def status(self):
        with self.app.lock,self.host._lock:
            owner=self.owner(self.app)
            # The normal catalog also supports CCC, ID7, ID8 and other HUs.
            # Their original state page remains readable. Pair commands must
            # never retire an unrelated runtime, including a busy multi-HU set.
            if owner['count'] and (owner['count']!=1 or owner['env'] not in profiles.ALL):
                return dict(mode='external',env=owner['env'],instance='',revision='',kind='',
                    host=True,state=owner['state'],meter='off',reason='',profile=None,pid=os.getpid())
            rt,owner=self._runtime()
            active=self._bound(rt)
            pending=getattr(rt,'idrive_pending','')
            solo=rt is not None and rt is self.solo
            profile=(rt.solo_profile if solo else profiles.get(rt.id) if rt else None)
            mode=('cluster' if solo else 'both' if active or pending else 'host' if rt else 'off')
            public=active.public if active else {}
            return dict(mode=mode, env=rt.id if rt else '', instance=rt.solo_instance if solo else owner['instance'],
                        revision=active.revision if active else '',kind=active.kind if active else pending,
                        host=not solo and bool(rt),state=public.get('state','boot') if solo else owner['state'],
                        meter=public.get('state','boot' if pending else 'off'),reason=getattr(rt,'idrive_error',''),
                        profile=profile, pid=os.getpid())

    def _verify(self,request):
        if self.closing.is_set():
            raise self.error('服务正在关闭',503)
        old=self.status()
        if old['mode']=='external':
            raise self.error('其他主机正在运行，请在全部环境中管理该实例',409)
        if request.get('expected')!=old['instance'] or request.get('revision')!=old['revision']:
            raise self.error('运行实例已变化，请重新选择启动方式',409)
        return old

    def _retire(self,rt):
        if rt is None:return
        with self.host._lock:
            self._bound(rt)
            rt.idrive_pending=''
        if rt is self.solo:
            rt.close()
            self.solo=None
        else:
            self.app.stop(rt.id)
            if self.app.running_ids():
                raise self.error('主机仍在退出，请稍后再试',409)

    def close_solo(self):
        with START_LOCK,self.app.lock:
            if self.solo:self._retire(self.solo)

    def stop(self,request):
        if not isinstance(request,dict) or set(request)!={'expected','revision'}:
            raise ValueError('停止参数无效')
        with START_LOCK,self.app.lock:
            self._verify(request)
            self._retire(self._runtime()[0])
            return self.status()

    def _pose(self,rt,kind):
        with self.host._lock:
            old=self._bound(rt)
            if old and old.kind==kind:
                v=old.public.get('values',{})
                return {k:v[k] for k in POSE if k in v}
        return {}

    def _solo_start(self,eid,profile,pose):
        from .standalone import Standalone
        rt=Standalone(eid)
        self.solo=rt
        rt.solo_instance=secrets.token_hex(16)
        rt.solo_profile=profile.copy()
        if pose:rt.idrive_last=pose
        try:
            with self.host._lock:
                self._bound(rt)
                rt.idrive_join_pose=(profile['kind'],pose) if pose else None
                try:
                    self.api(rt,'POST','input/f-meter',{'env':eid},{'revision':'','select':profile['kind']})
                finally:
                    rt.idrive_join_pose=None
        except BaseException:
            self._retire(rt)
            raise

    def _host_start(self,eid,profile,mode,pose):
        saved=profiles.get(eid)
        profiles.put(eid,profile)
        try:
            self.app.start(eid,cold=True)
            rt=self.app.need_rt(eid)
            rt.cluster_suppressed=mode=='host'
            if pose:rt.idrive_last=pose
            if mode=='both':
                rt.idrive_pending=profile['kind']
                threading.Thread(target=_boot_meter,args=(self.app,rt,profile['kind'],pose),
                                 name='Pair.InstrumentStart',daemon=True).start()
        except BaseException:
            profiles.put(eid,saved)
            raise

    def start(self,request):
        mode,eid,profile=target(request)
        kind=profile['kind']
        with START_LOCK,self.app.lock:
            old=self._verify(request)
            rt=self._runtime()[0]
            if mode!='cluster' and self.app.build_info(eid)['state']!='ready':
                raise self.error('车机镜像未就绪',409)
            config=old.get('profile') or {}
            if mode=='cluster' and rt is self.solo and rt and old['env']==eid:
                if old['kind']!=kind or old['meter']=='error':
                    with self.host._lock:
                        self._bound(rt)
                        self.api(rt,'POST','input/f-meter',{'env':eid},{'revision':old['revision'],'select':kind})
                rt.solo_profile=profile.copy()
                return self.status()
            if (old['host'] and old['env']==eid and mode!='cluster'
                    and profiles.launch_coding(eid,config)==profiles.launch_coding(eid,profile)):
                # Joining an already started head unit should not reboot that unit.
                with self.host._lock:
                    current=self._bound(rt)
                    if old['revision']!=(current.revision if current else ''):
                        raise self.error('仪表已变化',409)
                    rt.cluster_suppressed=mode=='host'
                    if mode=='host':
                        rt.idrive_pending=''
                        if current:self.host.stop_for(rt)
                    elif not current and not self.host.online(rt):
                        if getattr(rt,'idrive_pending','')!=kind:
                            rt.idrive_pending=kind
                            threading.Thread(target=_boot_meter,args=(self.app,rt,kind),
                                             name='Pair.InstrumentJoin',daemon=True).start()
                    elif not current or current.kind!=kind or current.public.get('state')=='error':
                        rt.idrive_pending=''
                        self.api(rt,'POST','input/f-meter',{'env':eid},{'revision':old['revision'],'select':kind})
                    profiles.put(eid,profile)
                return self.status()
            # Mismatched identity or generation requires a fresh controller.
            pose=self._pose(rt,kind) if rt and old['kind']==kind else {}
            self._retire(rt)
            try:
                if mode=='cluster':self._solo_start(eid,profile,pose)
                else:self._host_start(eid,profile,mode,pose)
            except Exception:
                if not self.app.running_ids() and self.solo is None and old['mode']!='off':
                    if old['mode']=='cluster':self._solo_start(old['env'],config,pose)
                    else:self._host_start(old['env'],config,old['mode'],pose)
                raise
            return self.status()

    def solo_api(self,method,path,query,body):
        # No fallback to the HU route for a delayed command from the old page.
        if path not in SOLO_ROUTES:
            raise self.error('仅仪表模式未运行主机',409)
        q=dict(query)
        token=q.pop('solo',None)
        with self.app.lock:
            rt=self.solo
            if not rt or token!=rt.solo_instance or q.get('env')!=rt.id or self.closing.is_set():
                raise self.error('独立仪表实例已变化',409)
            if path=='run/f-screen':
                if method!='GET':raise self.error('画面请求无效',400)
                # Let the frame wait complete without holding the control lock.
            else:
                with self.host._lock:
                    self._bound(rt)
                    if method=='POST':
                        rt.validate_meter(body)
                        if body.get('select')=='':
                            raise self.error('请使用停止仪表退出',409)
                    result=self.api(rt,method,path,q,body)
                    if method=='POST' and body.get('select'):
                        rt.solo_profile=dict(rt.solo_profile,kind=body['select'])
                    return rt.decorate_meter(result)
        return self.api(rt,method,path,q,body)


def attach(server,handler,app,closing):
    modes=Controller(app,server,closing)
    app.pair_controller=modes
    class Local(handler):
        def api(self,method,path,q):
            if closing.is_set():raise server.ApiError('服务正在退出',503)
            if path=='candidate/status' and method=='GET' and not q:
                return modes.status()
            if path in ('candidate/start','candidate/stop') and method=='POST' and not q:
                try:
                    return (modes.start if path.endswith('/start') else modes.stop)(self._body())
                except ValueError as e:raise server.ApiError(str(e),400)
            if 'solo' in q:
                try:return modes.solo_api(method,path,q,self._body() if method=='POST' else {})
                except ValueError as e:raise server.ApiError(str(e),400)
            if modes.solo and (path in SOLO_ROUTES or path.startswith(('input/','candidate/stop-car')) or
                               (method=='POST' and path.startswith('env/'))):
                raise server.ApiError('当前在仅仪表模式，请从启动页切换',409)
            if path=='state' and method=='GET':
                result=super().api(method,path,q)
                if isinstance(result,dict):
                    result=dict(result,pair=modes.status())
                return result
            return super().api(method,path,q)
    return Local
