"""Local XM controls shared with the private CIC and NBT test vehicles.
The eight vehicle sensors and camera remain the car's own parking endpoint.
The XM preview samples are read lazily and are never sent to a host device here.
"""
from pathlib import Path
import hashlib, io, json, math, re, threading, time, wave
from functools import lru_cache

# G09 order: front and rear count from each outside in toward the centre.
# Three fore/aft side cells share the closest corresponding corner transducer.
SECTORS = ((0,1,16,17,18),(2,3),(6,7),(4,5,22,23,24),
           (8,9,19,20,21),(10,11),(14,15),(12,13,25,26,27))

def project(zones):
    if type(zones) is not list or len(zones)!=28 or any(type(n) is not int or not 0<=n<=250 for n in zones):
        raise ValueError('需要 28 个分区的距离，每项 0 到 250 厘米')
    return [min(zones[n] or 255 for n in group) for group in SECTORS]

def validate_guide(n):
    if type(n) is not int or n not in (-1,0,1,2,3):
        raise ValueError('无效的泊车轨迹')
    return n

def trajectory(side,d,guide):
    """Circular rear-axle path, offset to each side, in camera metres."""
    curvature=(guide-2)*.205
    radius=side*.885
    if not curvature:return radius,d
    theta=curvature*d
    return (1-math.cos(theta))/curvature+radius*math.cos(theta), (1/curvature-radius)*math.sin(theta)

def simulated_video(render):
    """Extend only the existing simulated rear camera. The HU composes its own controls."""
    def picture(cic,rear,mask,bri,con,zoom,gen2=False,guide=-1):
        if guide==-1:return render(cic,rear,mask,bri,con,zoom,gen2)
        validate_guide(guide)
        if guide==2:return render(cic,rear,mask|6,bri,con,zoom,gen2)
        im=render(cic,rear,mask&~6,bri,con,zoom,gen2)
        if not guide:return im
        from PIL import Image,ImageDraw
        w,h=im.size
        zoomed=zoom==3
        # Match the field of view and distortion of fseries_cc.pdc_scene.
        f=w*(.91 if zoomed else .465)
        tilt=1.015 if zoomed else .48
        a,b=math.sin(tilt),math.cos(tilt)
        layer=Image.new('RGBA',(w*2,h*2))
        draw=ImageDraw.Draw(layer)
        def view(x,z):
            z+=.165
            d=max(.22,z*b+.86*a)
            px=f*x/d
            py=f*(.86*b-z*a)/d
            fac=1/(1+.061*min((px*px+py*py)/(f*f),5))
            return round(2*(w*.5+px*fac)),round(2*(h*.52+py*fac))
        for side in (-1,1):
            for col,lo,hi in [((238,63,43),.02,.33),((249,197,38),.33,.77),((71,230,105),.77,3.5)]:
                pts=[view(*trajectory(side,lo+(hi-lo)*i/28,guide)) for i in range(29)]
                x,z=trajectory(side,hi,guide)
                t=(guide-2)*.205*hi
                pts.append(view(x-side*.23*math.cos(t),z+side*.23*math.sin(t)))
                draw.line(pts,(37,50,40),9,joint='curve')
                draw.line(pts,col,6,joint='curve')
        layer=layer.resize(im.size,Image.Resampling.LANCZOS)
        im.paste(layer,mask=layer.getchannel('A'))
        return im
    picture.xm_simulation=True
    return picture

_video_lock=threading.Lock()

def set_guide(camera,n):
    """The extension is keyed to one camera and exists only in the candidate process."""
    from fseries_cc import pdc_scene
    validate_guide(n)
    if not camera:raise ValueError('没有可用的倒车影像')
    if not hasattr(camera,'xm_guide'):
        with _video_lock:
            if not getattr(pdc_scene.render,'xm_simulation',False):
                pdc_scene.render=simulated_video(pdc_scene.render)
        original=camera.present
        def present(k):
            if k is not None and len(k)==7 and camera.xm_guide>=0:
                k=(*k,camera.xm_guide)
            return original(k)
        camera.xm_guide=-1
        camera.present=present
    camera.xm_guide=n
    if camera.key is not None:camera.present(camera.key[:7])

def parking_command(ctrl,d):
    if type(d) is not dict or len(d)!=1 or not set(d)<= {'zones','guide'}:
        raise ValueError('泊车操作无效')
    with ctrl.lock:
        ctrl.ensure()
        p=ctrl.parking
        if not p:raise ValueError('当前主机没有泊车模块')
        if 'zones' in d:
            sensors=project(d['zones'])
            p.command(dict(key='sensors',value=sensors))
            p.xm_zones=list(d['zones'])
            # With AV, command() may return before the nonblocking reader
            # acquires the audio lock. Preserve the last edit until observed.
            p.xm_wait_until=time.monotonic()+1.8
        else:set_guide(p.camera,d['guide'])
        if not hasattr(p,'xm_snapshot'):
            p.xm_snapshot=p.snapshot
            def snapshot():
                s=p.xm_snapshot()
                z=getattr(p,'xm_zones',None)
                # External changes, including the normal eight sliders, win.
                # Never claim that a parked 8-cell sample resolves all 28.
                if z is not None and s['sensors']==project(z):
                    p.xm_wait_until=0
                    s['xmZones']=list(z)
                elif z is not None and time.monotonic()<getattr(p,'xm_wait_until',0):
                    s['xmAwaiting']=True
                s['xmGuide']=getattr(p.camera,'xm_guide',-1)
                return s
            p.snapshot=snapshot
            original=p.command
            def command(d):
                result=original(d)
                if d.get('key')=='sensors':
                    p.xm_zones=None
                    p.xm_wait_until=0
                return result
            p.command=command
        return p.snapshot()

# The XML-free index and PCM are supplied by the user's existing XM installation.
# No filenames or asset paths are accepted from the client.
@lru_cache(maxsize=2)
def _bank(base,stamp):
    db=json.loads((base/'ram8-bank.json').read_bytes())
    if tuple(db.get(k) for k in ('version','rate','ch','sampleBytes'))!=(1,24000,2,2):
        raise ValueError('XM 音库格式不匹配')
    clips={}
    for ident,name in db['ids'].items():
        if ident.isdecimal() and re.fullmatch(r'BMWID8_[A-Za-z0-9_]+\.wav',name) and name in db['files']:
            clips[ident]=name
    for name in ('PDC_Front_Loop','PDC_Rear_Loop','TIK','TIK_Short','TOK','TOK_Short'):
        key='BMWID8_'+name+'.wav'
        if key in db['files']:clips[name]=key
    return clips,db['files']

def bank(base):
    return _bank(base,(base/'ram8-bank.json').stat().st_mtime_ns)

def prompt(base,code):
    clips,files=bank(base)
    if code not in clips:raise ValueError('未知的 XM 提示音')
    d=files[clips[code]]
    start=d['offset'];size=d['frames']*4
    if not 0<size<=24000*4*15 or start<0:raise ValueError('提示音长度无效')
    with (base/'ram8-bank.pcm').open('rb') as f:
        f.seek(start);raw=f.read(size)
    if len(raw)!=size or hashlib.sha256(raw).hexdigest()!=d['pcm_hash']:
        raise ValueError('XM 提示音校验失败')
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setparams((2,2,24000,0,'NONE','not compressed'))
        w.writeframes(raw)
    return out.getvalue()


def install(server,base):
    from . import media,profiles
    from cockpit6 import host6
    root=Path(base)
    h=server.H
    old=h.api
    if getattr(old,'xm_console',False):return
    def api(self,method,path,q):
        if path not in ('run/f-xm-prompt','run/f-xm-index','input/f-xm-park'):
            return old(self,method,path,q)
        if not media.local(self):raise server.ApiError('此功能限本机使用',403)
        write=path=='input/f-xm-park'
        expected={'env','revision'} if write else {'env','revision','key'}
        if method!=('POST' if write else 'GET') or set(q)!=expected or q.get('env') not in profiles.ALL:
            raise server.ApiError('请求无效',400)
        rt=server.APP.need_rt(q['env'])
        body=self._body() if write else None
        key=q.get('key')
        try:
            with host6._lock:
                obj=host6._live
                if not obj or obj.rt is not rt or obj.closing.is_set() or rt.state!='running' or q['revision']!=obj.revision:
                    raise server.ApiError('仪表已切换',409)
                if write:
                    from fseries_cc import controller
                    return parking_command(controller(rt),body)
            if path=='run/f-xm-prompt':
                return (200,prompt(root,key),'audio/wav',{'Cache-Control':'private, no-store'})
            if key=='audio':
                names,_=bank(root)
                return dict(clips=[[i,name[7:-4]] for i,name in names.items()])
            raise ValueError('目录无效')
        except (TypeError,ValueError,KeyError) as e:
            raise server.ApiError(str(e),400)
        except (ImportError,RuntimeError,OSError) as e:
            raise server.ApiError('本地资源暂不可用 · '+type(e).__name__,503)
    api.xm_console=True
    h.api=api
