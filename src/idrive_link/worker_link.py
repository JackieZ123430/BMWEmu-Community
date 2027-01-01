"""Dedicated interpreter. Standard BMWEmu worker, with I12 and extended bus signals."""
from pathlib import Path
import sys, json, os
root = Path(__file__).resolve().parent
service = Path(os.environ['IDEMU_COCKPIT_ROOT']).resolve()
sys.path[:0] = [str(service), str(service.parent), str(root)]
import worker

def run(kind, tag):
    cfg = worker.config()
    if kind == 'i8':
        from i8 import Module
        cfg['i12_images'] = json.loads((root/'sources.json').read_bytes())['images']
        cfg['i12_scratch'] = str(Path.cwd())
        worker.config = lambda: cfg
        worker.MFive = Module
    else:
        from channels import connect
        connect(worker, kind)
    worker.main(kind, tag)

if __name__ == '__main__':
    run(*sys.argv[1:])
