"""BMWEmu G-series instrument video. Deliver Vivante commands to the existing
renderer in memory. Do not generate a second set of .part, .chk or .rgb files.
The engine and all simulator images stay untouched.
"""
from pathlib import Path
import os, sys, time, threading, queue
SCRIPT = Path(__file__).resolve()

def attach():
    import driveg
    import subprocess
    class Launcher:
        def __getattr__(self,k):return getattr(subprocess,k)
        def Popen(self,args,*a,**kw):
            if (args[1:5] == ['-B','-m','hmiemu','run'] and
                    args[5] in ('g30-mid','g30-high') and os.name=='nt' and
                    os.environ.get('IDEMU_G_SPOOL')!='files'):
                args = [args[0],'-B',str(SCRIPT),'start',*args[4:]]
            return subprocess.Popen(args,*a,**kw)
    driveg.subprocess=Launcher()

def verify(source):
    seq=[
        'if os.path.exists(f):\n            t0 = pc(); buf = buf[o:] + take_chunk(f, KEEP)',
        '        time.sleep(0.02)',
        '        if os.path.exists(os.path.join(spool, \'end\'))',
    ]
    return all(source.count(s)==1 for s in seq)

def start():
    sys.path.insert(0, os.getcwd())
    from hmiemu.run.proc import Children
    from hmiemu.cli import main
    from hmiemu import run_cmd
    code = Path(run_cmd.RUN_DIR)/'run'/'liverender.py'
    if verify(code.read_text('utf8')):
        old = Children.start
        def child(kids,name,argv,env=None,**kw):
            if name in ('function processor','graphics unit') and os.environ.get('IDEMU_G_TRIAL'):
                argv=[os.environ['IDEMU_G_TRIAL'],*argv[1:]]
            if name=='function processor' and '-icount' in argv:
                scale=int(os.environ.get('IDEMU_FAMILY_SHIFT','2'))
                if scale==0:
                    i=argv.index('-icount')
                    argv=argv[:i]+argv[i+2:]
                if 2<=scale<=5:
                    argv=list(argv)
                    argv[argv.index('-icount')+1]='shift=%s,sleep=%s'%(scale,os.environ.get('IDEMU_G_SLEEP','on'))
            if name=='spool' and Path(argv[1]).name=='spool.py':
                kids.stream_pipe=argv[2]
                return None
            if name=='renderer' and hasattr(kids,'stream_pipe'):
                argv = [argv[0],'-B',str(SCRIPT),'render',kids.stream_pipe,*argv[1:],
                        '--interval','0.009','--png-interval','86400']
            return old(kids,name,argv,env=env,**kw)
        Children.start=child
    return main()

def render(name,script,publish_rgb=None):
    sys.path.insert(0,str(script.parent))
    from spool import WindowsPipe
    # Keep pipe draining independent of GPU draw calls. Block on a full
    # queue instead of dropping commands (every draw may depend on state).
    items = queue.Queue(maxsize=16)
    def transfer():
        link=None
        try:
            link=WindowsPipe(name)
            partial=bytearray()
            sent=time.perf_counter()
            while True:
                size = link.ready()
                if size<0:break
                if size:
                    data=os.read(link.fd,min(size,1<<20))
                    if not data:break
                    partial.extend(data)
                if partial and (len(partial)>=1<<20 or time.perf_counter()-sent>.0025):
                    items.put(partial)
                    partial=bytearray()
                    sent=time.perf_counter()
                elif not size:
                    time.sleep(.00075)
            if partial:items.put(partial)
        finally:
            if link is not None:os.close(link.fd)
            items.put(None)
    threading.Thread(target=transfer,daemon=True,name='Vivante input').start()
    def receive():
        data=items.get()
        if data is None:return None
        while len(data)<2<<20 and not items.empty():
            part=items.get()
            if part is None:
                items.put(None)
                break
            data.extend(part)
        return data
    text = script.read_text('utf8')
    assert verify(text)
    text = text.replace('if os.path.exists(f):\n            t0 = pc(); buf = buf[o:] + take_chunk(f, KEEP)',
                        'piece = receive()\n        if piece is not None:\n            t0 = pc(); buf = buf[o:] + piece')
    text = text.replace("        if os.path.exists(os.path.join(spool, 'end'))", "        if piece is None or os.path.exists(os.path.join(spool, 'end'))")
    # All native RGB row lengths are a multiple of four. Ask OpenGL for
    # exactly what the shared surface stores, without an unused alpha plane.
    if os.environ.get('IDEMU_RGB','on')=='on':
        text = text.replace('px = np.zeros((v[2], v[1], 4), np.uint8)', 'px = np.empty((v[2], v[1], 3), np.uint8)')
        text = text.replace('v[1], v[2], 0x1908, 0x1401, px.ctypes.data','v[1], v[2], 0x1907, 0x1401, px.ctypes.data')
    scope=dict(__file__=str(script),__name__='__main__',receive=receive)
    # Only the version-checked streaming launcher supplies this helper.
    # The writer still decides which frame to publish under its own lock.
    line='data = np.ascontiguousarray(rgb).tobytes()'
    if publish_rgb is not None and text.count(line)==1:
        scope['publish_rgb']=publish_rgb
        text=text.replace(line,'data = publish_rgb(name,rgb,w,h)')
    exec(compile(text,str(script),'exec'),scope)

if __name__=='__main__':
    mode=sys.argv.pop(1)
    if mode=='start':sys.exit(start())
    if mode=='render':
        pipe=sys.argv[1];sys.argv=sys.argv[2:]
        render(pipe,Path(sys.argv[0]))
