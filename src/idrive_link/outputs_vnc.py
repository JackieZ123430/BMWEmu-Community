"""Read-only, VM-scoped loopback screen channels. RFB 3.3/3.7/3.8, Raw."""
import io
import socket
import socketserver
import struct
import threading
import time
from PIL import Image

PORTS={'host':5901,'cluster':5902,'hud':5903}
FMT=struct.Struct('>BBBBHHHBBBxxx')
DEFAULT=(32,24,0,1,255,255,255,16,8,0)

def pixel_format(fmt):
    bits,depth,big,true,*rgb=fmt
    if bits not in (8,16,32) or not 0<depth<=bits or big>1 or true!=1:
        raise ValueError('unsupported pixel format')
    used=0
    for m,s in zip(rgb[:3],rgb[3:]):
        mask=m<<s
        if not m or m&(m+1) or mask>>bits or mask&used:raise ValueError('bad masks')
        used|=mask
    return fmt

def pixels(im,fmt):
    bits,depth,big,true,r,g,b,x,y,z=fmt
    if bits==32 and not big and (r,g,b,y)==(255,255,255,8) and {x,z}=={0,16}:
        return im.tobytes('raw','BGRX' if x==16 else 'RGBX')
    import numpy as np
    rgb=np.asarray(im)
    out=np.zeros(rgb.shape[:2],dtype=np.uint32)
    for i,(maximum,shift) in enumerate(((r,x),(g,y),(b,z))):
        out|=((rgb[:,:,i].astype(np.uint32)*maximum+127)//255)<<shift
    return out.astype(('>' if big else '<')+'u'+str(bits//8)).tobytes()

class Viewer(socketserver.BaseRequestHandler):
    def handle(self):
        conn=self.request
        conn.settimeout(10)
        conn.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        src=self.server
        with src.mutex:
            if src.dead.is_set() or len(src.peers)>=4:return
            src.peers.add(conn)
        try:self.serve(src,conn)
        except (OSError,EOFError,ValueError,struct.error):pass
        finally:
            with src.mutex:src.peers.discard(conn)

    def serve(self,src,conn):
        def take(n):
            buf=bytearray()
            while len(buf)<n:
                part=conn.recv(n-len(buf))
                if not part:raise EOFError
                buf.extend(part)
            return bytes(buf)
        send=conn.sendall
        send(b'RFB 003.008\n')
        version=take(12)
        if version==b'RFB 003.003\n':send(struct.pack('>I',1))
        elif version in (b'RFB 003.007\n',b'RFB 003.008\n'):
            send(b'\x01\x01')
            if take(1)!=b'\x01':return
            if version==b'RFB 003.008\n':send(bytes(4))
        else:return
        take(1)
        fmt=DEFAULT
        w,h=src.size
        name=('BMWEmu / '+src.display+' / '+src.rt.id).encode()
        send(struct.pack('>HH',w,h)+FMT.pack(*fmt)+struct.pack('>I',len(name))+name)
        last=0
        while not src.dead.is_set():
            conn.settimeout(60)
            tag=take(1)[0]
            conn.settimeout(8)
            if tag==0:
                take(3);fmt=pixel_format(FMT.unpack(take(16)))
            elif tag==2:
                count=struct.unpack('>xH',take(3))[0]
                if count>1024:return
                take(4*count)
            elif tag==3:
                inc,x,y,rw,rh=struct.unpack('>BHHHH',take(9))
                x2=min(w,x+rw);y2=min(h,y+rh)
                if x>=x2 or y>=y2:return
                delay=last+1/30-time.monotonic()
                if delay>0 and src.dead.wait(delay):return
                last=time.monotonic()
                image=src.frame()
                if image is None or src.dead.is_set():return
                if image.size!=(w,h):return
                if (x,y,x2,y2)!=(0,0,w,h):image=image.crop((x,y,x2,y2))
                raw=pixels(image,fmt)
                send(struct.pack('>BBHHHHHi',0,0,1,x,y,x2-x,y2-y,0))
                send(raw)
                src.sent+=1
            elif tag==4:take(7)
            elif tag==5:take(5)
            elif tag==6:
                n=struct.unpack('>xxxI',take(7))[0]
                if n>1048576:return
                take(n)
            else:return

class Channel(socketserver.ThreadingTCPServer):
    daemon_threads=True
    block_on_close=False
    def __init__(self,hub,display,rt,revision,port):
        self.hub,self.rt,self.display,self.revision=hub,rt,display,revision
        self.dead=threading.Event()
        self.mutex=threading.Lock()
        self.read_lock=threading.Lock()
        self.peers=set()
        self.sent=0
        self.cached=None
        self.seq=None
        im=self.frame()
        if im is None:raise ValueError('画面尚未就绪，请等该显示屏出图后再开启')
        self.size=im.size
        super().__init__(('127.0.0.1',port),Viewer)

    def server_bind(self):
        if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()

    def active(self):
        rt,revision=self.hub.source(self.display)
        return rt is self.rt and revision==self.revision

    def frame(self):
        with self.read_lock:
            if not self.active():return None
            if self.display=='host':
                if hasattr(self.rt,'frame_bytes'):
                    if self.cached is not None and hasattr(self.rt,'frame_seq') and self.rt.frame_seq()==self.seq:return self.cached
                    f=self.rt.frame_bytes()
                    if not f:return None
                    seq,w,h,raw=f
                    im=Image.frombytes('RGB',(w,h),raw)
                else:
                    data,seq=self.rt.screen_png()
                    if not data:return None
                    im=Image.open(io.BytesIO(data)).convert('RGB')
            else:
                # Use a private raw frame. The Web JPEG encoder reuses its PIL buffer.
                host=self.hub.ctrl.host
                with host._lock:
                    m=host._live
                    if not m or m.rt is not self.rt or m.revision!=self.revision:return None
                    session=m.s
                with session.lock:
                    if session.closed:return None
                    found=session.wire.image(self.display,self.seq or 0)
                if not found:return self.cached
                seq,im=found
            self.seq,self.cached=seq,im
            return im

    def close(self):
        self.dead.set()
        with self.mutex:
            for s in self.peers:
                try:s.shutdown(socket.SHUT_RDWR)
                except OSError:pass
        self.shutdown()
        self.server_close()
        self.cached=None

class Displays:
    def __init__(self,app,closing):
        self.app=app
        self.ctrl=app.pair_controller
        self.closing=closing
        self.lock=threading.Lock()
        self.channels={}
        from .game_link import GameLink
        self.game=GameLink(self)
        threading.Thread(target=self.watch,daemon=True,name='BMWEmu display owner').start()

    def source(self,display):
        with self.app.lock:
            ids=self.app.running_ids()
            if len(ids)>1:return None,''
            rt=self.ctrl.solo or (self.app.runtime_for(ids[0]) if ids else None)
            if not rt:return None,''
            if display=='host':return (None,'') if rt is self.ctrl.solo else (rt,'')
            with self.ctrl.host._lock:
                m=self.ctrl.host._live
                if m and m.rt is rt and not m.closing.is_set():return rt,m.revision
            return None,''

    def watch(self):
        while not self.closing.wait(.5):
            self.game.watch()
            with self.lock:
                for key,s in list(self.channels.items()):
                    if not s.active():self.channels.pop(key).close()

    def close(self):
        self.game.close()
        with self.lock:
            for s in self.channels.values():s.close()
            self.channels.clear()

    def api(self,request=None):
        with self.lock:
            if request is not None:
                key=request.get('display')
                if key not in PORTS or type(request.get('enable'))!=bool:raise ValueError('无效通道')
                rt,rev=self.source(key)
                old=self.channels.get(key)
                if request['enable']:
                    if not rt or rt.id!=request.get('env'):raise ValueError('该虚拟机的显示通道当前不可用')
                    port=request.get('port',PORTS[key])
                    if type(port)!=int or not 1024<=port<=65535:raise ValueError('端口范围为 1024–65535')
                    if old:raise ValueError('此通道已打开，请先关闭')
                    try:s=Channel(self,key,rt,rev,port)
                    except OSError as err:raise ValueError('无法开启本机显示端口 '+str(port)+'，请检查端口占用') from err
                    self.channels[key]=s
                    threading.Thread(target=s.serve_forever,args=(.1,),daemon=True,name='BMWEmu '+key).start()
                elif old:
                    if old.rt.id!=request.get('env'):raise ValueError('当前显示源已更换')
                    self.channels.pop(key).close()
            result=[]
            for key,port in PORTS.items():
                rt,rev=self.source(key)
                s=self.channels.get(key)
                result.append(dict(display=key,available=bool(rt),env=rt.id if rt else '',port=s.server_address[1] if s else port,
                    enabled=bool(s),size=s.size if s else None,clients=len(s.peers) if s else 0,frames=s.sent if s else 0))
            return {'channels':result}
