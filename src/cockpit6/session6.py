"""The ID6 runtime owns a single set of disposable instrument processors."""
import ctypes as ct
from ctypes import wintypes as wt
import os, subprocess as sp, sys, time, threading
from pathlib import Path
try:
    from .link6 import Wire, COMMAND, STATE, config, ROOT, fresh_name
except ImportError:
    from link6 import Wire, COMMAND, STATE, config, ROOT, fresh_name

def job_for(proc):
    # The child waits for the first command before starting any more processes.
    # Closing this non-inherited handle also tears them down if BMWEmu crashes.
    k=ct.WinDLL('kernel32',use_last_error=True)
    k.CreateJobObjectW.argtypes=[ct.c_void_p,ct.c_wchar_p]
    k.CreateJobObjectW.restype=wt.HANDLE
    k.SetInformationJobObject.argtypes=[wt.HANDLE,ct.c_int,ct.c_void_p,wt.DWORD]
    k.AssignProcessToJobObject.argtypes=[wt.HANDLE,wt.HANDLE]
    k.CloseHandle.argtypes=[wt.HANDLE]
    job=k.CreateJobObjectW(None,None)
    if not job: raise ct.WinError(ct.get_last_error())
    limits=ct.create_string_buffer(144 if ct.sizeof(ct.c_void_p)==8 else 112)
    wt.DWORD.from_buffer(limits,16).value=0x2000
    if not k.SetInformationJobObject(job,9,limits,len(limits)) or not k.AssignProcessToJobObject(job,int(proc._handle)):
        err=ct.get_last_error(); k.CloseHandle(job)
        raise ct.WinError(err)
    return lambda:k.CloseHandle(job)

class Session:
    def __init__(self,kind,initial):
        if kind not in ('6wb','m5','g30-mid','g30-high'):raise ValueError('此仪表不可用')
        self.kind=kind; self.closed=False
        self.wire=Wire(fresh_name())
        self.start=time.monotonic();self.process=self.shutdown=None
        self.lock=threading.RLock()
        try:
            conf=config()
            root=Path(conf['scratch'])/kind
            root.mkdir(exist_ok=True,parents=True)
            with (root/'worker.log').open('wb') as log:
                self.process=sp.Popen([conf['python'],'-B','-u',str(ROOT/'worker.py'),kind,self.wire.tag],
                    stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,cwd=root,
                    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
                        PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1'),
                    creationflags=sp.CREATE_NO_WINDOW)
            self.shutdown=job_for(self.process)
            self.send(initial)
        except Exception:
            self.close()
            raise
    def send(self,values):
        with self.lock:
            if not self.closed:self.wire.publish(COMMAND,dict(values=values,heartbeat=time.monotonic()))
    def status(self):
        with self.lock:
            if self.closed:return dict(state='off')
            s=self.wire.get(STATE) or dict(state='boot')
            code=self.process.poll()
            if code is not None:s.update(state='error',code=code)
            s.update(kind=self.kind,seconds=round(time.monotonic()-self.start,1),screens={k:self.wire.info(k) for k in ('cluster','hud')})
            return s
    def image(self,display,since=0):
        with self.lock:
            if not self.closed:return self.wire.image_reuse(display,since)
    def close(self):
        with self.lock:
            if self.closed:return
            self.closed=True
            try:
                self.wire.publish(COMMAND,dict(stop=True))
                if self.process and self.process.poll() is None:
                    try:self.process.wait(1.8)
                    except sp.TimeoutExpired:pass
            finally:
                if self.shutdown:self.shutdown()
                if self.process and self.process.poll() is None:
                    self.process.kill()
                    try:self.process.wait(1)
                    except sp.TimeoutExpired:pass
                self.wire.close()
