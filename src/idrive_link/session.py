"""Run all five original clusters under the lifetime of the BMWEmu session."""
import os, time, threading, subprocess
from pathlib import Path
from cockpit6 import session6
from cockpit6.link6 import Wire, fresh_name, config
from .profiles import KINDS

ROOT = Path(__file__).resolve().parent

class Session(session6.Session):
    def __init__(self, kind, initial):
        if kind not in KINDS:
            raise ValueError('未安装该仪表')
        self.kind = kind
        self.closed = False
        self.wire = Wire(fresh_name())
        self.start = time.monotonic()
        self.process = self.shutdown = None
        self.lock = threading.RLock()
        try:
            cfg = config()
            root = Path(cfg['scratch']) / ('I12' if kind == 'i8' else kind)
            root.mkdir(exist_ok=True, parents=True)
            log = root / 'link-worker.log'
            if log.exists() and (log.resolve() != log or log.stat().st_nlink > 1):
                raise ValueError('日志目录与运行目录不匹配')
            with log.open('wb') as output:
                self.process = subprocess.Popen(
                    [cfg['python'], '-B', '-u', str(ROOT/'worker_link.py'), kind, self.wire.tag],
                    stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, cwd=root,
                    env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONUTF8='1',
                             PYTHONDONTWRITEBYTECODE='1', IDEMU_COCKPIT_ROOT=str(session6.ROOT)),
                    creationflags=subprocess.CREATE_NO_WINDOW)
            self.shutdown = session6.job_for(self.process)
            self.send(initial)
        except BaseException:
            self.close()
            raise
