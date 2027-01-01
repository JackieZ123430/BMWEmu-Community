"""Share XM's desktop media controls with a single live BMWEmu view.
Opening the sound panel does not open a device, select a track or change audio.
"""
import threading
from . import profiles
LOCK=threading.RLock()

def local(h):
    from g60_bluetooth import local_client
    if local_client(h):return True
    # Isolated testing also uses a loopback-only server. Require an exact
    # match to the listener, Host, same-site origin and no proxy headers.
    peer=h.client_address[0]
    addr,port=h.server.server_address[:2]
    hdr=h.headers
    name=hdr.get('Host','').lower()
    return (addr in ('127.0.0.1','::1') and peer==addr and
            name in ('127.0.0.1:'+str(port),'localhost:'+str(port),'[::1]:'+str(port)) and
            hdr.get('Origin','http://'+name)=='http://'+name and
            hdr.get('Sec-Fetch-Site','same-origin') in ('none','same-origin') and
            not any(k in hdr for k in ('Forwarded','X-Forwarded-For','X-Real-IP')))

def player(rt):
    from player8 import Player
    av=getattr(rt,'audio4',None)
    if not av or not hasattr(av,'lib') or not hasattr(av,'pc'):
        return Player()
    from local8 import LibrarySource
    class Native(LibrarySource):
        def __init__(self,source):
            self.lib=av.lib
            self.settings=av.conf
            self.warning=''
            self.selected=source
        def close(self):pass
        def tick(self):pass
        def adjust(self,*a):pass
        def snapshot(self):
            with av.lock:return super().snapshot()
        def command(self,op,p):
            if op=='load':
                return self.load(p) # LibrarySource validates chooser type and volume.
            if op=='eject':av.command(dict(action='eject',kind=self.selected));return
            if op=='track' and not any(x.get('id')==p.get('id') for x in self.rows(self.selected)):
                raise ValueError('曲目已变更，请刷新列表')
            if op not in ('play','pause','toggle','prev','next','seek','track'):raise ValueError('无效的播放操作')
            av.command(dict(action=op,id=p.get('id'),ms=p.get('value')))
    class Head(Player):
        def _silence(self):
            # The service owns its library, PC session and audio zones.
            self.pc=self.local=None
            super()._silence()
        def _select(self,kind):
            if kind not in ('windows','usb','disc'):raise ValueError('未知的播放来源')
            av.command(dict(action='source',value=kind))
            self.source=kind
            self.pc=av.pc if kind=='windows' else None
            self.local=Native(kind) if kind!='windows' else None
        def request(self,payload=None,cover=''):
            with self.lock,av.lock:
                if self.source:
                    now=av.lib.source.get('front')
                    if now!=self.source:
                        self._silence()
                        if now in ('usb','disc','windows'):
                            self.source=now
                            self.pc=av.pc if now=='windows' else None
                            self.local=None if self.pc else Native(now)
                return super().request(payload,cover)
    return Head()

class CicSession:
    """Give the existing MOST USB service the selected local song and cover."""
    def __init__(self,src):
        self.src=src
        self.guard=src.lock
    def snapshot(self):
        d,image=self.src._read()
        return dict(d,app='BMWEmu',state=d.get('state','idle'))
    def send(self,op):
        if op.startswith('seek '):return self.src._op('seek',dict(value=int(op[5:])))
        return self.src._op(op,{})
    def select_track(self,key):self.src._op('track',dict(id=key))

class Desktop:
    def __init__(self,meter):
        self.meter=meter
        self.av=getattr(meter.rt,'audio4',None)
        self.pc=self.bt=None
        self.usb=getattr(meter.rt,'_usb_windows',None)
        self.previous=None
        self.closed=False
        self.lock=threading.RLock()
    def connect_cic(self):
        usb=self.usb
        if not usb or self.previous:return
        old=self.previous=usb.media
        src=self.pc
        channel=CicSession(src)
        def read():
            with channel.guard:
                if not self.closed and src.local and src.source in ('usb','disc'):
                    info,photo=src._read()
                    if info.get('active'):
                        usb.pc=channel
                        return dict(info,app='BMWEmu'),photo
            return old()
        usb.media=read
    def music(self,d,cover):
        with self.lock:
            if self.closed:raise ValueError('本次仪表已退出')
            if not self.pc:
                if d is None or d.get('action')=='disconnect':return dict(connected=False,source='',state='idle')
                if d.get('action')!='connect':raise ValueError('请先连接音源')
                self.pc=player(self.meter.rt)
                self.connect_cic()
            if d and d.get('action')=='level':
                vals=self.meter.public.get('values') or {}
                if not self.av:
                    self.pc.bench({'ram':'volume'},(0,vals.get('volume',37),vals.get('muted',False)))
                d=None
            report=self.pc.request(d,cover)
            if self.usb and isinstance(getattr(self.usb,'pc',None),CicSession):
                report['vehicleSource']='CIC USB1'
            return report
    def bluetooth(self,d):
        with self.lock:
            if self.closed:raise ValueError('本次仪表已退出')
            if self.av and getattr(self.av,'bt',None):self.bt=self.av.bt
            if self.bt is None and d is None:
                return dict(devices=[],status='idle',reconnect=False,selected='',retryIn=0)
            if self.bt is None:
                from g60_bluetooth import Bluetooth
                self.bt=Bluetooth()
                if self.av:
                    with self.av.lock:self.av.bt=self.bt
            if d is None:return self.bt.report()
            out=self.bt.command(d)
            if self.av:
                if d.get('action')=='open':self.av.command(dict(action='source',value='bt'))
                if d.get('action')=='stop' and self.av.lib.source.get('front')=='bt':
                    self.av.command(dict(action='source',value='windows'))
            return out
    def close(self):
        with self.lock:
            if self.closed:return
            self.closed=True
            if self.previous:self.usb.media=self.previous
            try:
                if self.bt and not self.av:self.bt.close()
            finally:
                if self.pc:self.pc.close()

def install(server):
    h=server.H
    original=h.api
    from cockpit6 import host6
    def api(self,method,path,q):
        if path not in ('input/f-music','input/f-bluetooth'):return original(self,method,path,q)
        if not local(self):raise server.ApiError('仅限本机使用电脑音频',403)
        if method not in ('GET','POST') or q.get('env') not in profiles.ALL or set(q)-{'env','revision','cover'}:
            raise server.ApiError('无效的音频请求',400)
        rt=server.APP.need_rt(q['env'])
        with host6._lock:
            obj=host6._live
            if not obj or obj.rt is not rt or obj.closing.is_set() or rt.state!='running' or q.get('revision')!=obj.revision:
                raise server.ApiError('仪表已切换',409)
            with LOCK:
                if not hasattr(obj,'desktop'):obj.desktop=Desktop(obj)
                owner=obj.desktop
        try:
            data=self._body() if method=='POST' else None
            if method=='POST' and (not isinstance(data,dict) or not isinstance(data.get('action'),str)):
                raise ValueError('缺少操作')
            if path=='input/f-music':return owner.music(data,q.get('cover',''))
            return owner.bluetooth(data)
        except (ValueError,TypeError,KeyError) as exc:raise server.ApiError(str(exc),400)
        except (ImportError,RuntimeError,OSError) as exc:
            raise server.ApiError('本机音频未就绪 · '+type(exc).__name__,503)
    h.api=api
