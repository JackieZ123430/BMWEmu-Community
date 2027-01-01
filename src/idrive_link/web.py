"""Inject a small adapter into the current desktop cockpit, leaving upstream files intact."""
import json, threading
from pathlib import Path
ROOT=Path(__file__).resolve().parent
START='/* cockpit6-start */'
END='/* cockpit6-end */'
MARK='/* idrive-link.ui */'

import re
def public_desktop(js):
    """Keep the runtime's original controls and route its parking UI independently."""
    def cut(begin,end,replacement=''):
        nonlocal js
        if begin not in js:return
        left=js.index(begin)
        right=js.index(end,left+len(begin))
        js=js[:left]+replacement+js[right:]

    def omit(*markers):
        nonlocal js
        js='\n'.join(line for line in js.splitlines() if not any(s in line for s in markers))

    cut("const cc=page('cc',","diag=page('bus',","const ")
    cut('const msg=describe(cc,','const link=describe(diag,')
    cut('const g=m.cc?.cluster;', "if(nowTab==='bus')readings(m);")
    js=js.replace('k6Hide(own,!f);','').replace("['cc','故障','5C0'],",'')
    js=js.replace("['door_fr','右前'],",'').replace(",['belt_fr','乘客']",'')
    js=js.replace('const cm=m.cc||{},traffic=', 'const traffic=')
    js=js.replace("m.cc?.cluster?.subscribed?'以太网 · 检查控制已订阅':",'')
    omit("(cm.cluster?'")
    if 'function createCicVehicle145(' in js:
        cut('const cicCC150 = (function()', 'async function cicTimed151(')
        cut('function factorySpeaker(', 'function createCicVehicle145(', """
function parkingSpeaker(env,post,owner) {
  const sid=Array.from(crypto.getRandomValues(new Uint8Array(8)),n=>n.toString(16).padStart(2,'0')).join('');
  let audio,enabled=false,closed=false,update=()=>{},active=false;
  const can=()=>enabled&&!closed&&!document.hidden&&audio?.state==='running';
  const control=(op,seq=0)=>post({audio:{op,sid,seq}});
  const pdc=parkingOutput46(env,owner,()=>audio,can,control,ms=>update(ms));
  owner.pdcRepaint=pdc.paint;
  const off=()=>{enabled=false;pdc.stop();control('leave').catch(()=>{});pdc.paint()};
  owner.pdcToggle=()=>{
    if(can()){off();return}
    if(!audio)audio=new (window.AudioContext||window.webkitAudioContext)();
    enabled=true;pdc.unlock();
    audio.resume().then(()=>{if(!closed){pdc.paint();update(10)}}).catch(off);
  };
  return {wake(fn){update=fn},speed:()=>active?100:550,
    report(data){active=!!data.parking?.active;if(can())control('listen').catch(()=>{});pdc.report(data,can())},
    off,close(){if(closed)return;off();closed=true;pdc.close();audio?.close().catch(()=>{})}};
}
""")
        js=js.replace('factorySpeaker(root,env,post,ctx.screenSeq,ctx)','parkingSpeaker(env,post,ctx)')
        cut('function catalog(){\n    if(!request)request=fetch(', 'function schedule(ms)')
        omit('await catalog();')
        cut('const d={action,value,parameter,entries},listener=speaker.listener();','}finally{busy=false;schedule(55)}',
            "throw Error('不支持此操作');")
        cut("""'<section><div class="c145-top"><h3>检查控制""","root.querySelector('style').textContent=", "'';\n  ")
        cut('const byId=new Map(),drive=new Map(),size=8;', "root.querySelector('style').textContent+=",
            "let disposed=false,busy=false,shown=false;\n  ")
        cut('const can=()=>!disposed&&shown&&ready&&run', 'function el(tag,cls,text)')
        cut("function msg(text='',error=false){\n    ui.message.","/* cockpit6-start */","""
  const drive=new Map();
  function paint(){for(const b of drive.values())b.disabled=busy||!ctx.running()}
  function status(s){
    bridge.status(s);
    if(!id4){show152(s);show154(s)}
    paint();
  }
  async function refresh(){
    try {
      const data=await bridge.read();
      if(disposed)return;
      bookStatus62(data.manual);
      for(const m of data.modes||[]){
        if(drive.has(m.id))continue;
        const b=button(m.name,async()=>{
          busy=true;paint();
          try{await bridge.send(env,{action:'mode',value:m.id});
              for(const [name,el] of drive)el.setAttribute('aria-pressed',String(name===m.id))}
          catch(e){IDE.toast(e.message,'error')}finally{busy=false;paint()}
        });
        drive.set(m.id,b);ui.modes.append(b)
      }
      paint()
    }catch(e){if(!disposed)IDE.toast(e.message,'error')}
  }
  return {show(){shown=true;status(ctx.status());refresh()},hide(){shown=false},
    onStatus:status,destroy(){disposed=true;bridge.destroy();root.remove()}};
}

""")
        cut('const oldCC=family===', 'q = q.then(() => {')
        cut('if(ccKey&&body.val===0)sent.then(', 'return sent.catch(e=>{if(ccKey)')
        js=js.replace("if(ccKey)oldCC.cancelDetail();",'').replace('ctx.vehicleCC','ctx.vehicleParking')
        js=js.replace("id4Vehicle?'检查控制':'车辆'","id4Vehicle?'泊车设置':'车辆'")
        js=js.replace('/api/run/f-cc','/api/run/f-parking').replace('/api/input/f-cc','/api/input/f-parking')
    if '// Begin G60 CC-ID' in js:
        cut('// Begin G60 CC-ID','let bodyState={};')
        cut('const faultButtons=[[42,','const pauseNames=')
        cut('lampFaults.forEach(', 'labelOf(busExtras,')
        cut('const ccCount=mgu[4]', 'const layouts=')
        omit('checkHuNotice(d,','showCC(v.body,','warnings.forEach((b,i)=>light(b,!!(mask', 'const faultList=')
        js=js.replace("'方向盘','检查控制','信号诊断'","'方向盘','保养','信号诊断'")
        js=js.replace("'steering','check','signals'","'steering','service','signals'")
        js=js.replace("SOME/IP · 检查控制已订阅","SOME/IP · 已连接").replace("SOME/IP · 检查控制离线","SOME/IP · 离线")
        js=js.replace("'右前 · 副驾',","").replace("['主驾','副驾','左后','后中','右后']","['主驾','左后','后中','右后']")
        js=js.replace("(bodyState.doors||0)^(1<<i)","((bodyState.doors||0)&~2)^(1<<(i?i+1:0))")
        js=js.replace("(s.doors||0)&(1<<i)","(s.doors||0)&(1<<(i?i+1:0))")
        js=js.replace("pos=i*2;","pos=(i?i+1:0)*2;").replace("beltValue(s)>>(2*i)","beltValue(s)>>(2*(i?i+1:0))")
        js=js.replace("s.belts||0;","(s.belts||0)&~12;").replace("belts:341","belts:337").replace("belts:682","belts:674")
        js=js.replace("'故障 5C0',","").replace("bodyState.canPause||0)^(1<<i)","bodyState.canPause||0)^(1<<(i>=6?i+1:i))")
        js=js.replace("s.canPause&(1<<i)","s.canPause&(1<<(i>=6?i+1:i))")
        js=re.sub(r"\+\(s\.canPause&64\?'　5C0[^']*':''\)","",js)
    js=js.replace('故障提示音 · 当前浏览器','提示音 · 当前浏览器').replace('故障提示音','提示音')
    js=js.replace("target=v.target;mask=v.faults;", "target=v.target;")
    js=js.replace('warnings=[],cuts=[]','cuts=[]')
    return js

def check_input(path,data):
    if not isinstance(data,dict):return
    if path=='input/g60-bench':
        if set(data)&{'cc','faults','customCC','ack','ccid','confirmCC','confirm','confirmHu'}:
            raise ValueError('不支持此操作')
        for key,mask in [('doors',2),('belts',12),('canPause',64)]:
            if key in data and (type(data[key]) is not int or data[key]&mask):
                raise ValueError('无效的车辆控制')
    if path.startswith('input/') and (set(data)&{'seatbelt_passenger','door_passenger'} or
              any(data.get(n) in ('seatbelt_passenger','door_passenger') for n in ('signal','name','key'))):
        raise ValueError('不支持此输入')

def media_ui(js):
    """Reuse the local player and Bluetooth components from this BMWEmu build."""
    a=js.index('const localMusic8=(()=>{')
    b=js.index("const speaker=action('RAM 音频'",a)
    media=js[a:b]
    if 'const localBluetooth=(()=>{' not in media:raise ValueError('missing audio component')
    media=media.replace("&&location.port==='8765'",'')
    media=media.replace("if(!local||!['bmw-m3-g80-lci','bmw-g60-540i-xdrive'].includes(environment))return ()=>{};",
                        "if(!local)return ()=>{};")
    for endpoint in ('music','bluetooth'):
        pattern="IDE.runURL('/api/input/g60-"+endpoint+"',environment)"
        if media.count(pattern)!=1:raise ValueError('missing local '+endpoint)
        media=media.replace(pattern,"IDE.runURL('/api/input/f-"+endpoint+"',environment)")
    media=media.replace("const u=new URL(url,location.href);","const u=new URL(bound(url),location.href);")
    media=media.replace("fetch(url,{cache:", "fetch(bound(url),{cache:")
    for call in ('fetch(u,{cache:', 'fetch(bound(url),{cache:'):
        if media.count(call)!=1:raise ValueError('media request guard unavailable')
        media=media.replace(call,call.replace('{cache:', '{signal:mediaSignal,cache:'))
    media=media.replace("async function run(body){","async function run(body){if(dead())return;")
    media=media.replace("sections[6].prepend(box);","container.append(box);")
    media=media.replace("sections[6].append(row,group(note));","container.append(row,group(note));")
    media=media.replace("R.status?.state==='running'",'ctx.running()')
    media=media.replace("source=d.source||'';enabled=!!d.connected;", "source=d.source||'';enabled=!!d.connected;playerOn=enabled;")
    media=media.replace('paint({});','playCommand=issue;stopMusic=()=>{backlog.length=0;clear()};paint({});')
    media=media.replace('phase!==status','(status!==true&&phase!==status)')
    media=media.replace('d.mirror?.published?', 'd.vehicleSource?" · "+d.vehicleSource:d.mirror?.published?')
    return media

def transform(js,mobile=False):
    if MARK in js:return js
    a=js.index(START);b=js.index(END,a)
    mid=js[a:b]
    def sub(k,v):
        nonlocal mid
        if mid.count(k)!=1:
            raise ValueError('cockpit6 UI anchor '+repr(k[:60])+' count='+str(mid.count(k)))
        mid=mid.replace(k,v,1)

    # F/G share three channels. A null peer column must never be treated
    # as an empty CAN ID. Neither vehicle-specific list belongs on the i8.
    sub("  const faults=[];", """  const faults=[];
  const fPause={eps:'2A7',abs_unit:'36E',ecall:'2C3',ecall2:'0C1',acsm:'0D7',icm:'30D',sas:'31C',vdm:'33B'};
  const fBench=describe(diag,'F 系 6WB 的 30D、31C、33B 使用按报文结构推导的台架值，未做原车录制确认。');
  fBench.dataset.fBench='1';fBench.hidden=true;""")
    sub("    ['eps','转向助力',null,'2A7']", """    ['ecall2','紧急救援 2','0C1',null],['acsm','碰撞安全','0D7',null],
    ['icm','底盘协调','30D',null],['sas','辅助驾驶','31C',null],['vdm','纵向动态显示','33B',null],
    ['eps','转向助力',null,'2A7']""")
    sub("""    for(const [button,n,key,a,g]of faults){
      if(a===null){
        button.hidden=!hasG;
        if(!hasG)continue;
      }
      const pause=current('loss')?.includes(key);active(button,pause);const hit=(f?a:g).split(' / ').some(x=>observedMissing.includes(x));
      put(n,pause?(hit?'已停发':'停发中'):hit?(isRx?'读取中断':'发送中断'):f?a:g);""",
        """    k6Hide(fBench,!f);
    for(const [button,n,key,a,g]of faults){
      const id=f?(fPause[key]||a):hasG?g:(a===null||g===null?null:g);
      k6Hide(button,!id);k6Disable(button,!id);
      if(!id)continue;
      const pause=current('loss')?.includes(key);active(button,pause);
      const hit=id.split(' / ').some(x=>observedMissing.includes(x));
      put(n,pause?(hit?'已停发':'停发中'):hit?(isRx?'读取中断':'发送中断'):id);""")
    sub("'m5':'F90 · M5'","'m5':'M 主题 · F90 M5','i8':'i8 · I12 混动'")
    sub("'g30-high':'G30 · 6WB'","'g30-high':'标准仪表 · G30 6WB'")
    sub("'F 系 · 6WB'","'标准仪表 · F 系 6WB'")
    sub("'g30-mid':'G30 · IC Mid'","'g30-mid':'G30 · 标准 IC Mid'")
    sub("  bezelBox.before(pad);","  style.textContent+='\\n'+"+json.dumps((ROOT/'look.css').read_text('utf8'),ensure_ascii=False)+";\n  bezelBox.before(pad);")
    sub("const lan=!!window.Garage, base='?env='+encodeURIComponent(environment);",
        """const solo=!!ctx.clusterOnly;
  const lan=!!window.Garage, base='?env='+encodeURIComponent(environment)+(solo?'&solo='+encodeURIComponent(ctx.clusterOnly):'');""")
    sub("let face='both',collapsed=", "let face=solo?'cluster':'both',collapsed=")
    sub("let face=solo?'cluster':'both',collapsed=pref('collapsed')==='1'", "let face=solo?'cluster':'both',collapsed=!solo&&pref('collapsed')==='1'")
    sub("const was=face;face=which;", "if(solo&&(which==='both'||which==='hu'))which='cluster';const was=face;face=which;")
    sub("pair.dataset.face='both';active(faces.both,true);", "pair.dataset.face=face;active(faces[face],true);")
    sub("key='cockpit6.'+environment+'.'+key;", "key='cockpit6.'+(solo?'instrument.':'')+environment+'.'+key;")
    sub("const label=!ctx.running()", "const label=solo?(broken?(m.reason||'连接中断'):ready?'独立仪表运行中':'正在启动仪表'):!ctx.running()")
    sub("passSelf.hidden=!!g;","k6Hide(passSelf,solo||g);")
    sub("b.dataset.panel=key;", "b.dataset.panel=key;body.dataset.sheet=key;")
    sub("function select(box,k,name,values,cls=''){", """function driveDisplay(mode,kind){
    return kind==='i8'?({eco_plus:'eco',comfort_plus:'comfort',sport_plus:'sport'}[mode]||mode):mode;
  }
  function select(box,k,name,values,cls=''){""")
    sub("select(drive,'drive_mode','驾驶模式'", "const modeSwitch=select(drive,'drive_mode','驾驶模式'")
    sub("const gear=range(drive,'gear_number'", "const modePlus=modeSwitch.lastElementChild.lastElementChild;\n  const gear=range(drive,'gear_number'")
    sub("put(hud,status?.width?status.width+", "put(hud,status?.width?'仪表源 '+status.width+")
    sub("'车速',0,300,1","'车速',0,330,1")
    sub("'水温',-40,130,1","'水温',-40,150,1")
    sub("'瞬时油耗',0,40,.1","'瞬时油耗',0,99.9,.1")
    # Paint only the active sheet. tab() always refreshes its controls on entry.
    # Avoid changing DOM attributes and storing the same preference on every
    # slider event, controller reply, and background poll.
    sub("const active=(n,v)=>n.setAttribute('aria-pressed',String(!!v));",
        """const active=(n,v)=>{const flag=String(!!v);if(n.getAttribute('aria-pressed')!==flag)n.setAttribute('aria-pressed',flag)};
  const k6Prop=(n,key,v)=>{if(n[key]!==v)n[key]=v};
  const k6Hide=(n,v)=>k6Prop(n,'hidden',!!v),k6Disable=(n,v)=>k6Prop(n,'disabled',!!v);""")
    sub("()=>collapse(!collapsed)","()=>{collapse(!collapsed);if(!collapsed&&state)tab(nowTab)}")
    sub("gear.hidden=!['D','S','M'].includes(v.gear);logic.hidden=shift.hidden=m.kind!=='m5';",
        "k6Hide(gear,!['D','S','M'].includes(v.gear));k6Hide(logic,m.kind!=='m5');k6Hide(shift,m.kind!=='m5');")
    sub("badge.dataset.state=m.state;","k6Prop(badge.dataset,'state',m.state);")
    sub("boot.disabled=busy()||writing||!options.value;","k6Disable(boot,busy()||writing||!options.value);")
    sub("boot.hidden=onBus&&m.kind===options.value&&!broken;","k6Hide(boot,onBus&&m.kind===options.value&&!broken);")
    sub("shut.disabled=changing||writing;shut.hidden=toggle.hidden=dock.hidden=!onBus;",
        "k6Disable(shut,changing||writing);k6Hide(shut,solo||!onBus);k6Hide(toggle,!onBus);k6Hide(dock,!onBus);")
    sub("options.disabled=busy()||m.models.length<2;","k6Disable(options,busy()||m.models.length<2);")
    sub("collapsed=hide;pref('collapsed',hide?'1':'0');console6.hidden=hide||!onBus;",
        "if(collapsed!==hide){collapsed=hide;pref('collapsed',hide?'1':'0')}\n    if(console6.hidden!==(hide||!onBus))console6.hidden=hide||!onBus;")
    sub("const items=[],pages={},buttons={},listeners=[],editors=new Set();",
        """const items=new Map(),pages={},buttons={},listeners=[],editors=new Set();
  function bindControl(box,render){
    const sheet=box.closest('.k6-sheet')||box;
    if(!items.has(sheet))items.set(sheet,[]);
    items.get(sheet).push(render)
  }""")
    for render in ("s=>active(b,s[k]===value)","s=>active(b,s[k])","s=>{"):
        sub("items.push("+render,"bindControl(box,"+render)
    sub("bindControl(box,s=>active(b,s[k]===value))", "bindControl(box,s=>active(b,(k==='drive_mode'?driveDisplay(s[k],state?.kind):s[k])===value))")
    sub("for(const render of items)render(v);","for(const render of items.get(pages[nowTab])||[])render(v);")
    sub("if(state)update(state);","if(state)update({...state,values:{...state.values,...inflight,...tune}});")
    sub("mag.hidden=own.hidden=mileage.hidden=rate.hidden=odo.hidden=temp.hidden=!f;",
        "k6Hide(own,!f);\n    if(!m.profile?.version)mag.hidden=mileage.hidden=rate.hidden=odo.hidden=temp.hidden=!f;")
    sub("belts.hidden=environment==='bmw-cic-high';","if(!m.profile?.version)belts.hidden=environment==='bmw-cic-high';")
    sub("clockInfo.hidden=!hasTime;","""clockInfo.hidden=!hasTime&&!f;
    if(f){
      const ratio=v=>Number.isFinite(v)?(100*v).toFixed(1)+'%':'采样中';
      const fr=seenBus.clockStalled?'时钟暂停':ratio(seenBus.observedRatio);
      const mp=seenBus.graphicsStalled?'时钟暂停':ratio(seenBus.graphicsRatio);
      put(clockInfo,'仪表时钟  ·  功能处理器 '+fr+'  ·  图形处理器 '+mp+'  ·  100% 表示与实际时间同步');
    }""")
    sub("out.kssScale.toFixed(2)+'×'","(100*out.kssScale).toFixed(1)+'%'")
    sub("out.gssScale.toFixed(2)+'×'","(100*out.gssScale).toFixed(1)+'%'")
    sub("1.00× 表示与实际时间同步","100% 表示与实际时间同步")
    for hint in ('bodyhint','fuelhint'):
        sub("put("+hint+",","if(!m.profile?.version)put("+hint+",")
    sub("put(detail,f?","if(m.kind!=='i8'||!m.profile?.version)put(detail,f?")
    sub("setTimeout(pump,65)","setTimeout(pump,12)")
    sub("setTimeout(pump,28)","setTimeout(pump,8)")
    # Both controls may change during the same animation callback. Drain
    # once at the end of this task, including the final input after a drag.
    sub("function pumpMotion(){","let motionQueued=false;\n  function pumpMotion(){")
    sub("if(ms<=1){pumpTimer=0;void pump()}","""if(ms<=1){
      pumpTimer=0;
      if(!motionQueued){
        motionQueued=true;
        queueMicrotask(()=>{motionQueued=false;void pump()})
      }
    }""")
    sub("let wait=slow?110:66;","let wait=slow?34:12;")
    if "if(selected==='cluster'&&t<fastUntil)wait=slow?34:22;" in mid:
        sub("if(selected==='cluster'&&t<fastUntil)wait=slow?34:22;","")
    sub("selected==='hud'?210:Math.max(wait,96)","selected==='hud'?20:(slow?8:4)")
    sub("Math.max(9,wait-","Math.max(3,wait-")
    # Both adaptive and older desktops reset the sequence here. Keep
    # their idle and transport state resets intact.
    sub("++watch;seq=0;","++watch;frameQueue.reset();seq=0;")
    if "if(selected==='cluster')wait=period;" in mid:
        sub("if(selected==='cluster')wait=period;",
            "if(selected==='cluster')wait=lan?period:slow?30:12;")
    sub("+'&since='+seq+'&small='","+'&since='+frameQueue.since()+'&small='")
    sub("""const previous=oldURL;oldURL=url;display.src=url;
      display.hidden=false;note.hidden=true;seq=next||0;frameErrors=0;
      if(previous)URL.revokeObjectURL(previous);""","frameQueue.receive(next,url);")
    sub("if(nowTab==='bus')readings(m);","if(nowTab==='bus')readings(m);\n    dlUI.update(m);")
    sub("    if(!onBus)return;\n    note.hidden=","    dlUI.sync(m);\n    if(!onBus)return;\n    note.hidden=")
    sub("note.hidden=!!oldURL&&!broken&&frameErrors<3;","k6Hide(note,oldURL&&!broken&&frameErrors<3);")
    adapter=(ROOT/'inside.js').read_text('utf8')
    adapter=adapter.replace('/* xm-local-sources */', 'const localMusic8=()=>{},localBluetooth=()=>{};' if mobile else media_ui(js))
    sub("  tab('drive');dock.hidden=",adapter+"\n  tab('drive');dock.hidden=")
    sub("done=true;clearTimeout(pumpTimer);","done=true;dlUI.stop();clearTimeout(pumpTimer);")
    sub("!onBus?1850:nowTab==='bus'&&!collapsed?470:760","!onBus?1000:!collapsed&&['bus','display','pdc'].includes(nowTab)?360:565")
    mid+="  IDE.mountInstrument=mountKombi6;\n"
    result=js[:a]+mid+js[b:]
    return public_desktop(result)

def install(server,base):
    """Bind the original desktop handler in-process. No new listener."""
    import atexit,hashlib
    from . import shell,startup
    if getattr(server,'_unified_cockpit_ui',None):return
    ui=Path(base)/'ui'
    run=Path(getattr(server,'_idrive_reference_js',None) or ui/'run.js')
    inputs=(run,ui/'index.html',ui/'coding.js',ui/'app.js',ui/'util.js',ROOT/'inside.js',ROOT/'look.css',
            ROOT/'garage.js',ROOT/'garage.css',ROOT/'shell.py',ROOT/'web.py')
    def signature():
        return tuple((s.st_mtime_ns,s.st_size) for s in (p.stat() for p in inputs))
    def prepare():
        # Create one coherent set before publishing a changed index/signature.
        sig=signature()
        tag=hashlib.sha256(repr(sig).encode()).hexdigest()[:16]
        code=transform(run.read_text('utf8')).replace('.app:has(.g60-', '.app:not(.singleShell):has(.g60-').replace('grid.clientWidth<1150','grid.clientWidth<750').encode()
        contents=shell.resources(ui,tag)
        contents['coding.js']=((ui/'coding.js').read_bytes(),'application/javascript')
        contents['run.js']=(code,'application/javascript')
        if signature()!=sig:raise ValueError('页面源在生成期间发生变化')
        return sig,contents
    sig,contents=prepare()
    lock=threading.Lock()
    closing=threading.Event()
    parent=startup.attach(server,server.H,server.APP,closing)
    group_file=Path(base)/'cockpit-settings'/'vm-groups.json'
    group_lock=threading.Lock()
    def vm_groups(body=None):
        import os,re,tempfile
        from . import profiles,controls
        with group_lock:
            state=json.loads(group_file.read_text('utf8')) if group_file.exists() else dict(revision=0,groups=[])
            if body is None:return state
            if not isinstance(body,dict) or body.get('revision')!=state['revision']:
                raise server.ApiError('虚拟机组已更新，请刷新后重试',409)
            groups=body.get('groups')
            if not isinstance(groups,list) or len(groups)>500:raise server.ApiError('虚拟机组数量无效',400)
            ids=set()
            for g in groups:
                if not isinstance(g,dict) or set(g)!={'id','name','env','kind','mode','theme','chassis','coding','values'}:
                    raise server.ApiError('虚拟机组字段不完整',400)
                if not all(isinstance(g[k],str) and 0<len(g[k])<=160 for k in ('id','name','env','mode','kind','theme','chassis')):
                    raise server.ApiError('组名称或标识无效',400)
                if (g['id'] in ids or not g['name'].strip() or not re.fullmatch(r'[A-Za-z0-9_-]+',g['env'])
                    or g['mode'] not in startup.MODES or g['kind'] not in profiles.KINDS
                    or g['chassis'] not in ('F','G') or g['theme'] not in ('m','standard')
                    or (g['mode']!='host' and g['env'] not in profiles.ALL)):
                    raise server.ApiError('虚拟机组配置无效',400)
                if g['mode']=='both' and g not in state['groups'] and (
                    g['kind'] not in profiles.supported(g['env']) or
                    (profiles.supported(g['env'])==profiles.F_KINDS and g['chassis']!='F')):
                    raise server.ApiError('该车机仅支持 F 系 6WB 或 i8 I12',400)
                ids.add(g['id'])
                if not isinstance(g['values'],dict) or not set(g['values'])<={'distance_unit','range_unit','show_speed','show_clock','show_temp','guide'}:
                    raise server.ApiError('仪表设置无效',400)
                if g['values']:controls.validate(g['values'])
                if not isinstance(g['coding'],dict) or not all(isinstance(v,(str,int)) and len(str(v))<100 and len(k)<160 for k,v in g['coding'].items()):
                    raise server.ApiError('车机编码无效',400)
            result=dict(groups=groups,revision=state['revision']+1)
            group_file.parent.mkdir(exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=group_file.parent,mode='w',encoding='utf8',delete=False) as f:
                json.dump(result,f,ensure_ascii=False,indent=2)
            os.replace(f.name,group_file)
            return result
    from . import coding_tools,outputs_vnc,firmware_sources
    firmware_sources.install(server,base)
    displays=outputs_vnc.Displays(server.APP,closing)
    class UnifiedPage(parent):
        def _body(self,*args,**kwargs):
            result=super()._body(*args,**kwargs)
            try:check_input(getattr(self,'_cockpit_path',''),result)
            except ValueError as exc:raise server.ApiError(str(exc),400) from exc
            return result
        def api(self,method,path,q):
            self._cockpit_path=path
            if path in ('run/f-cc','run/f-cc-pcm','input/f-cc'):
                raise server.ApiError('未找到此接口',404)
            if path in ('run/f-parking','run/f-parking-pcm','input/f-parking'):
                path=path.replace('f-parking','f-cc')
            import re
            route=re.fullmatch(r'env/([a-z0-9-]+)/(coding|coding-files|capture-preview|firmware)',path)
            if path in ('display-channels','game-link') or route:
                if self.client_address[0] not in ('127.0.0.1','::1'):raise server.ApiError('仅限本机',403)
                if method=='POST' and (self.headers.get('Origin')=='null' or self.headers.get_content_type()!='application/json'):
                    raise server.ApiError('需要本机 JSON 请求',403)
            if path=='game-link' and not q:
                return displays.game.api(self._body() if method=='POST' else None)
            if path=='display-channels' and not q:
                return displays.api(self._body() if method=='POST' else None)
            if route:
                eid,op=route.groups()
                if op=='firmware' and not q and method in ('GET','POST'):
                    return firmware_sources.handle(server,eid,self._body() if method=='POST' else None)
                if op=='coding-files' and not q:
                    return coding_tools.locate(server,eid,self._body() if method=='POST' else None)
                if op=='capture-preview' and method=='POST' and not q:
                    return coding_tools.capture(server,eid,self._body())
                if op=='coding' and method=='GET':
                    return coding_tools.annotate(server,eid,super().api(method,path,q))
            if path=='vm-groups' and not q:
                if method=='GET':return vm_groups()
                if method=='POST':return vm_groups(self._body())
            return super().api(method,path,q)
        def static(self,path):
            nonlocal sig,contents
            raw=path.partition('?')[0]
            if raw.startswith('/one-ui/'):raw=raw[len('/one-ui'):]
            name='index.html' if raw in ('','/') else raw.removeprefix('/')
            if name=='cic-ccid.json':return self._send(404,b'', 'text/plain')
            if name not in contents:return super().static(path)
            with lock:
                try:
                    if signature()!=sig:
                        sig,contents=prepare()
                except (OSError,ValueError):
                    # Keep the last complete page if a live edit is incomplete.
                    import traceback
                    traceback.print_exc()
                data,mime=contents[name]
            return self._send(200,data,mime+'; charset=utf-8',
                              {'X-IDEmu-Cockpit':'1','Cache-Control':'no-cache'})
    def release():
        closing.set()
        displays.close()
        server.APP.pair_controller.close_solo()
    server.H=UnifiedPage
    server._unified_cockpit_ui=release
    atexit.register(release)
