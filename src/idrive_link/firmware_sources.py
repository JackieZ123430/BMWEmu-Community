"""User-supplied PSdZData / SWFL references. Never embed payloads in the app."""
import hashlib, json, os, re, tempfile
from pathlib import Path

PACKED=('cic','mgu7','mgu22')
ROLES={'os':'0000271a','hmi':'00002720','brand':'00002719'}
RX=re.compile(r'(swfl|swfk)_([0-9a-f]{8})\.bin\.(\d{3}_\d{3}_\d{3})',re.I)
ID4={'os':'001_060_001','hmi':'001_060_001','brand':'001_056_001'}

def local(value):
    if not isinstance(value,str) or not value or value.startswith(('\\\\','//')) or '\x00' in value:
        raise ValueError('请选择本机的完整文件路径')
    file=Path(value)
    if not file.is_absolute() or not file.is_file() or not file.stat().st_size:
        raise ValueError('文件不存在或为空，请重新选择')
    return file

def validate(item,value):
    f=local(value)
    match=RX.fullmatch(f.name)
    if not match or match[1].lower()!=item['prefix'] or match[2].lower()!=item['id']:
        raise ValueError('文件不匹配，要求 '+item['prefix']+'_'+item['id']+'.bin.*')
    if item.get('version') and match[3]!=item['version']:
        raise ValueError('版本不匹配，要求 '+item['version'])
    return str(f)

def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as tmp:
        json.dump(data,tmp,ensure_ascii=False,indent=2)
    try:os.replace(tmp.name,path)
    finally:Path(tmp.name).unlink(missing_ok=True)

def revision(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()

def references(server,kind):
    path=server._fwroot/(kind+'.json')
    return json.loads(path.read_text('utf8')) if path.is_file() else {}

def packages(server,kind,psdz=None):
    refs=references(server,kind)
    result=server._package_status(kind,psdz)
    for it in result['items']:
        it.setdefault('prefix','swfl')
        it['key']=it['prefix']+'_'+it['id']
        path=refs.get(it['key'])
        if path:
            it.update(path=path,source='manual',found=False,size=0)
            try:
                validate(it,path)
                it.update(found=True,size=Path(path).stat().st_size)
            except (ValueError,OSError):pass
    result['have']=sum(bool(i['found']) for i in result['items'])
    result['ok']=bool(result['items']) and result['have']==len(result['items'])
    return result

def build_root(server,kind):
    # A private link tree lets the original builders consume individual files.
    # Do not silently copy a multi-GB package across disks.
    if kind not in PACKED or not references(server,kind):return server._effective_psdz(kind)
    items=packages(server,kind)['items']
    if not all(i['found'] for i in items):raise ValueError('固件尚未配齐，检查固件来源')
    files=[Path(validate(it,it['path'])) for it in items]
    key=revision([(str(f),f.stat().st_size,f.stat().st_mtime_ns) for f in files])[:24]
    root=server._fwroot/'links'/key
    if os.name=='nt' and files[0].drive.lower()!=root.drive.lower():
        root=Path(files[0].anchor)/'BMWEmu-Local'/'links'/key
    for it,f in zip(items,files):
        target=root/'swe'/it['prefix']/it['file']
        if target.exists() and target.samefile(f):continue
        target.parent.mkdir(parents=True,exist_ok=True)
        try:target.symlink_to(f)
        except OSError:
            try:os.link(f,target)
            except OSError as e:raise ValueError('无法为固件创建本机链接，请检查目录权限和跨盘链接支持') from e
    return str(root)

def install(server,base):
    server._fwroot=Path(base)/'cockpit-settings'/'firmware-local'
    server._package_status=server.catalog.package_status
    server._effective_psdz=server.catalog.effective_psdz
    server.catalog.package_status=lambda kind,psdz=None:packages(server,kind,psdz)
    server.catalog.effective_psdz=lambda kind:build_root(server,kind)

def evo_items(env):
    items=[]
    for role,sid in ROLES.items():
        path=(env.get('swfl') or {}).get(role) or ''
        old=RX.fullmatch(Path(path).name)
        if role=='brand' and old and old[2].lower() in ('00002716','00002718'):sid=old[2].lower()
        version=ID4[role] if env['id']=='nbt-evo-id4-full-lab' else ''
        item=dict(key=role,role=role,id=sid,prefix='swfl',version=version,path=path,found=False)
        try:
            validate(item,path)
            item['found']=True
        except (ValueError,OSError):pass
        items.append(item)
    return items

def handle(server,eid,body=None):
    app=server.APP
    with app.lock:
        env=app.load_env(eid)
        kind=env.get('kind')
        packed=kind in PACKED
        if not packed and not ('os' in (env.get('swfl') or {}) or kind in ('nbt','evo','nbtevo',None,'')):
            raise server.ApiError('该车机使用独立镜像，未开放 SWFL 重建',400)
        db=server.catalog.load_settings().get('psdz_path')
        items=packages(server,kind)['items'] if packed else evo_items(env)
        before=references(server,kind) if packed else (env.get('swfl') or {})
        stamp=revision([eid,before,db,[(it['key'],it.get('version')) for it in items]])
        if body is not None:
            if not isinstance(body,dict) or body.get('revision')!=stamp:
                raise server.ApiError('固件来源已变化，请重新加载',409)
            if app.is_running(eid) or (packed and any(app.env_kind(x)==kind and app.is_running(x) for x in app.runtimes)):
                raise server.ApiError('请先停止使用此固件的虚拟机',409)
            if any(b.get('state')=='building' and (x==eid or packed and app.env_kind(x)==kind) for x,b in app.builds.items()) or app.flash_status(eid).get('state') in ('flashing','running'):
                raise server.ApiError('构建或刷写中，请稍后保存',409)
            known={it['key']:it for it in items}
            changes=body.get('paths')
            if not isinstance(changes,dict) or not changes or not changes.keys()<=known.keys():
                raise server.ApiError('软件包角色无效',400)
            next_refs=dict(before)
            try:
                for key,value in changes.items():
                    if packed and value is None:next_refs.pop(key,None)
                    else:next_refs[key]=validate(known[key],value)
            except (ValueError,OSError) as e:raise server.ApiError(str(e),400) from e
            if next_refs!=before:
                if packed:atomic(server._fwroot/(kind+'.json'),next_refs)
                else:
                    # Preserve unknown keys and the pre-change paths for rollback.
                    file=Path(app.env_dir(eid))/'env.json'
                    original=json.loads(file.read_text('utf-8-sig'))
                    if original.get('swfl',{})!=before:raise server.ApiError('环境已变化，请重新加载',409)
                    atomic(server._fwroot/(eid+'.previous.json'),before)
                    original['swfl']=next_refs
                    atomic(file,original)
            return handle(server,eid)
        if db and server.catalog.psdz_ok(db):
            for it in items:
                if it['prefix']=='swfl':
                    it['options']=[f for f in server.catalog.swfl_files(db,it['id']) if f['size'] and
                        (not it.get('version') or f['version']==it['version'])]
        return dict(revision=stamp,shared=packed,items=items)
