"""Remember layout and content for each HU / cluster / drive mode combination."""
from . import profiles, selection
import json, os, time
from pathlib import Path

LAYOUTS=('wide','compact','single')
PAGES=('standard','journey','power','guide','assist')
BOOLEANS=selection.OPTIONS | {'show_clock','show_power','show_temp','trip_view','panel'}
ENUMS={'layout':selection.LAYOUTS,'view_layout':LAYOUTS,'view_page':PAGES}
DEFAULTS={**selection.DEFAULTS,'show_clock':True,'show_power':True,'show_temp':True,
          'trip_view':False,'panel':True,'view_layout':'wide','view_page':'standard'}
FIELDS=set(DEFAULTS)
def clean(d):
    if not isinstance(d,dict):return {}
    return {k:v for k,v in d.items() if (k in BOOLEANS and type(v)==bool) or (k in ENUMS and v in ENUMS[k])}

class Memory:
    def __init__(self,eid,kind):
        self.path=profiles.path(eid).with_suffix('.displays.json')
        profile=profiles.get(eid)
        self.vehicle=(profile['chassis'],profile['theme'],kind)
        self.current=None
        self.error=None
        self.store={}
        self.due=0
        self.changed=False
        self.saved=0
        self.fallback=None
        if self.path.exists():
            try:
                if self.path.resolve()!=self.path or self.path.stat().st_nlink>1 or self.path.stat().st_size>900000:
                    raise ValueError()
                src=json.loads(self.path.read_bytes())
                if src.get('format')!=1 or not isinstance(src.get('items'),dict):raise ValueError()
                self.store={k:clean(v) for k,v in src['items'].items() if len(k)<=120}
            except (OSError,ValueError,AttributeError):
                self.error='原布局文件无法读取，保留该文件'
    def mode(self,values):
        return '.'.join((*self.vehicle,values['drive_mode'],values['m_view']))
    def pick(self,values):
        mode=self.mode(values)
        if self.current==mode:return None
        if self.fallback is None:self.fallback={k:values.get(k,v) for k,v in DEFAULTS.items()}
        self.current=mode
        if mode in self.store:return {**self.fallback,**self.store[mode]}
        return None
    def remember(self,values):
        if self.error or not self.current:return
        data=clean(values)
        if data and self.store.get(self.current)!=data:
            self.store[self.current]=data
            self.changed=True
            self.due=time.monotonic()+.5
    def save(self,final=False):
        if not self.changed or self.error or (not final and time.monotonic()<self.due):return
        p=self.path
        tmp=p.with_name(p.name+'.'+str(os.getpid())+'.'+str(time.monotonic_ns())+'.tmp')
        try:
            p.parent.mkdir(exist_ok=True)
            if p.resolve()!=p or (p.exists() and p.stat().st_nlink!=1):raise ValueError()
            with tmp.open('xb') as f:
                f.write(json.dumps(dict(format=1,items=self.store),separators=(',',':')).encode())
            os.replace(tmp,p)
            self.changed=False
            self.saved+=1
        except (OSError,ValueError):
            self.error='布局未能保存，当前会话继续使用'
    def status(self):
        return dict(mode=self.current,known=self.current in self.store,writing=self.changed,edits=self.saved,error=self.error)
