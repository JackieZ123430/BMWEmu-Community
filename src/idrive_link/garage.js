  const carIDs={
    cic:'bmw-cic-high', id4:'nbt-evo-id4-full-lab', id5:'x5-f15-id5', g5:'better-nbt-g30', id6:'better-nbt-f30'
  };
  const boardNames={'6wb':'F 系 6WB','g30-mid':'G30 Mid','g30-high':'G30 High',m5:'M5 F90',i8:'i8 I12'};
  const fOnly=e=>!!e&&(['cic','nbt','hu_nbt','hu-nbt'].includes((e.kind||'').toLowerCase())||[carIDs.cic,carIDs.id4,'nbt','hu-nbt'].includes(e.id)||/^ID4$/i.test(e.evo_slot||'')||/^id4/i.test(e.coding?.hmi_version||''));
  const compatibleBoards=e=>Object.entries(boardNames).filter(([k])=>!fOnly(e)||k==='6wb'||k==='i8');
  const bootModes={both:'车机 + 仪表',cluster:'仅仪表',host:'仅主机'};
  const generation=id=>({[carIDs.cic]:'cic',[carIDs.id4]:'id4',[carIDs.id5]:'id5',[carIDs.g5]:'id5',[carIDs.id6]:'id6'})[id];
  function caption(pair){
    if(!pair||pair.mode==='off')return '';
    const hu=(generation(pair.env)||'').toUpperCase();
    return [pair.host?hu:'',pair.kind?boardNames[pair.kind]:''].filter(Boolean).join('  ·  ');
  }
  const pairToken=s=>({expected:s.instance,revision:s.revision});
  const equalPair=(x,y)=>x&&y&&x.instance===y.instance&&x.revision===y.revision&&x.mode===y.mode;
  const rememberKey='pair.garage.v2';
  function choiceFor(p){
    const known=!!(p&&p.mode!=='off'&&p.mode!=='external');
    let saved={};
    try{saved=JSON.parse(localStorage.getItem(rememberKey)||'{}')||{}}catch(_){}
    return {
      mode:known?p.mode:Object.hasOwn(bootModes,saved.mode)?saved.mode:'both',
      generation:known?generation(p.env):['cic','id4','id5','id6'].includes(saved.generation)?saved.generation:'id6',
      chassis:(known?p.profile?.chassis:saved.chassis)==='G'?'G':'F',
      theme:(known?p.profile?.theme:saved.theme)==='m'?'m':'standard',
      kind:known?(p.kind||p.profile?.kind||'6wb'):Object.hasOwn(boardNames,saved.kind)?saved.kind:'6wb'
    }
  }
  function encodeChoice(selection){
    const {generation:g,mode,kind}=selection;
    const evo=g==='id5'||g==='id6';
    const chassis=evo?selection.chassis:'F',theme=evo?selection.theme:'standard';
    return {mode,env:g==='id5'&&chassis==='G'?carIDs.g5:carIDs[g],chassis,theme,kind}
  }
  function showPair(s){if(s.mode==='external'){IDE.go('catalog');return}IDE.go(s.mode==='cluster'?'instrument':s.mode==='off'?'ambientes':'execucao/'+encodeURIComponent(s.env))}
  async function updatePair(previous,command,choice=null){
    const current=await api('/api/candidate/status');
    if(!equalPair(previous,current))throw Error('当前实例已变化，请刷新启动状态。');
    const response=await post('/api/candidate/'+command,{...pairToken(current),...(choice||{})});
    await IDE.refreshState();
    return response
  }
  function instrumentOnly(root){
    const pair=IDE.state.pair;
    if(!pair||pair.mode!=='cluster'){
      root.append(h('a',{href:'#/ambientes'},'返回启动页'));return {}
    }
    let live=true,stopping=false;
    const env=pair.env,token=pair.instance;
    const page=h('section',{class:'page wide run-page pair-single'});
    const grid=h('div',{class:'pair-placeholder'});
    const bezel=h('div',{class:'bmw-bezel plain',hidden:true});
    const badge=h('span',{class:'muted small'},boardNames[pair.kind]||'');
    const stop=h('button',{class:'btn danger',type:'button','data-action':'stop-meter',onclick:async()=>{
      if(stopping||!live)return;
      stopping=stop.disabled=true;
      try{
        const current=await api('/api/candidate/status');
        if(current.instance!==token)throw Error('当前仪表已切换，请刷新。');
        await updatePair(current,'stop');
        if(live)IDE.go('ambientes')
      }catch(e){toastErr(e)}finally{stopping=stop.disabled=false}
    }},'停止仪表');
    page.append(h('div',{class:'run-bar'},h('div',{class:'rb-env'},h('span',null,'仅仪表'),badge),
                h('div',{class:'spacer'}),h('a',{class:'btn',href:'#/ambientes/both','data-pair-add':'host'},'加开主机'),stop),grid);
    grid.append(bezel);root.append(page);
    const ctx={clusterOnly:token,running:()=>live&&IDE.state.pair?.instance===token};
    const panel=IDE.mountInstrument({environment:env,grid,bezelBox:bezel,ctx,selectTab(){},R:{tabs:{}}});
    const off=IDE.on('state',()=>{
      if(!live)return;
      const s=IDE.state.pair;
      if(s?.instance!==token){
        if(!stopping)IDE.go('ambientes');
        return
      }
      badge.textContent=boardNames[s.kind]||''
    });
    return {unmount(){live=false;off();panel?.destroy()}}
  }

  IDE.views.instrument={mount:instrumentOnly};
  // Small monochrome symbols. No icon font, third-party assets or external URLs.
  const vector139 = {
    plus:'M12 4v16M4 12h16',
    info:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 11v5M12 7.5v.3',
    garage:'M3 20V8L12 3l9 5v12M6 20v-9h12v9M6 14h12M6 17h12',
    wheel:'M3 12a9 9 0 1 0 18 0 9 9 0 0 0-18 0M3.3 10c5-2 12-2 17.4 0M4 12c4 0 6 2.5 6 8.6M20 12c-4 0-6 2.5-6 8.6M11 12h2',
    both:'M2 5h9v13H2zM14 5h8v13h-8zM5 15h3M16.5 15h3',
    cluster:'M3 17a10 10 0 1 1 18 0M12 14l4-5M10.5 15.5a1.5 1.5 0 1 0 3 0 1.5 1.5 0 1 0-3 0',
    host:'M2 5h20v13H2zM8 21h8M12 18v3M5 9h5M5 12h3',
    library:'M3 4h7v7H3zM14 4h7v7h-7zM3 15h7v6H3zM14 15h7v6h-7z',
    tools:'M3 6h11M18 6h3M3 12h4M11 12h10M3 18h11M18 18h3M14 4h4v4h-4zM7 10h4v4H7zM14 16h4v4h-4z',
    power:'M12 2v10M6.5 5.5a9 9 0 1 0 11 0',
    flash:'M13 2 4 14h7l-1 8 10-13h-8z',
    turn:'M4 12h16M14 6l6 6-6 6',
    down:'m6 9 6 6 6-6',
    upRight:'M5 19 19 5M6 5h13v13',
    folder:'M3 5h7l2 2h9v12H3z',
    search:'M3 10a7 7 0 1 0 14 0 7 7 0 1 0-14 0M15.3 15.3 21 21',
    vehicle:'M3 12l3-7h12l3 7v6H3zM5 18v2M19 18v2M4 11h16M6 14h2M16 14h2',
    cogs:'M12 3a9 9 0 1 0 .01 0M12 8a4 4 0 1 0 .01 0M12 3v2M12 19v2M3 12h2M19 12h2',
    console:'M3 5h18v14H3zM7 9l3 3-3 3M13 15h4',
    pulse:'M2 12h4l3-8 5 16 3-8h5',
    check:'m5 12 4 4L19 6',
    go:'M7 4.5 20 12 7 19.5Z',
    stop:'M5 5h14v14H5z',
    close:'M5 5l14 14M5 19 19 5',
    keyboard:'M2.5 5.5h19v13h-19zM6 10h.5m3.5 0h.5m3.5 0h.5m3.5 0h.5M8 14h8',
    sound:'M9 17V6l11-3v12M4 18.5a2.5 2 0 1 0 5 0 2.5 2 0 1 0-5 0M15 16a2.5 2 0 1 0 5 0 2.5 2 0 1 0-5 0',
    panel:'M3 4h18v16H3zM10 4v16M5.5 8h2M5.5 12h2',
    more:'M5 12h.1M12 12h.1M19 12h.1'
  };
  function pict139(name,size=18){
    const n=document.createElementNS('http://www.w3.org/2000/svg','svg');
    Object.entries({width:size,height:size,viewBox:'0 0 24 24',stroke:'currentColor',fill:'none','stroke-width':1.75,'stroke-linejoin':'round','stroke-linecap':'round','aria-hidden':'true',focusable:'false',class:'pict139'}).forEach(([k,v])=>n.setAttribute(k,v));
    const p=document.createElementNS(n.namespaceURI,'path');p.setAttribute('d',vector139[name]);n.append(p);
    return n
  }
  const box139=(cls,...items)=>h('div',{class:cls},...items);
  const txt139=(cls,v)=>h('span',{class:cls},v);
  const act139=(cls,title,icon,fn)=>h('button',{class:cls,type:'button',onclick:fn},pict139(icon),txt139('',title));

  // Keep the actual controls and their event handlers. This file arranges each view after it mounts.
  const local153=['127.0.0.1','localhost'].includes(location.hostname);
  const lab153=local153&&location.port==='18762';
  const one153=(host,sel)=>host.querySelector(sel);
  const all153=(host,sel)=>Array.from(host.querySelectorAll(sel));
  const el153=(tag,cls,text)=>{
    const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n
  };
  const div153=(cls,...kids)=>{const n=el153('div',cls);n.append(...kids);return n};
  const button153=(text,icon,fn,cls='')=>{
    const b=el153('button',cls);b.type='button';if(icon)b.append(pict139(icon,16));
    b.append(el153('span','',text));b.addEventListener('click',fn);return b
  };
  function wrap153(view,post){
    const item=IDE.views[view];if(!item||typeof item.mount!=='function')return;
    const fn=item.mount;
    item.mount=function(host,...args){
      const state=fn.call(this,host,...args);
      let done;
      try{done=post(host,...args)}catch(e){console.error('layout '+view,e)}
      if(typeof done==='function'){
        const obj=state||{},off=obj.unmount;
        obj.unmount=function(...xs){try{done()}finally{off?.apply(this,xs)}};
        return obj
      }
      return state
    }
  }
  const focus153=(n)=>{if(!n)return;n.scrollIntoView({block:'nearest',inline:'nearest'});n.focus({preventScroll:true})};
  const label153={nev:'ID4 · NEV 伪装车',bmwi:'ID4 · BMW i8',i3:'ID4 · BMW i3',mini:'ID4 · MINI',rr:'ID4 · Rolls-Royce',id4:'ID4 · BMW',f5:'ID5 · X5 F15',g5:'ID5 · G30',id6:'ID6 · BMW',cic:'CIC · BMW',ccc:'CCC · BMW',ee82:'CIC · ActiveE',ee82b:'CIC · ActiveE 2013',rr04:'CIC · RR04'};
  const liveKey153=()=>document.documentElement.dataset.profile153||'';
  function header153(){
    document.documentElement.classList.add('st153');
    document.title='BMWEmu';
    document.addEventListener('keydown',ev=>{
      if((ev.ctrlKey||ev.metaKey)&&ev.key.toLowerCase()==='k'&&!ev.altKey){
        ev.preventDefault();ev.stopImmediatePropagation();search153()
      }
    },true)
  }
  let scanCurrent153=()=>[];
  function search153(){
    if(document.querySelector('#quick153'))return;
    const dlg=el153('dialog','quick153');dlg.id='quick153';dlg.setAttribute('aria-label','快速查找功能');
    const input=el153('input');input.type='search';input.placeholder='查找界面、车型、功能或按键';input.autocomplete='off';input.setAttribute('aria-label',input.placeholder);
    const list=div153('hits153');list.setAttribute('role','list');
    const close=button153('关闭','close',()=>dlg.close());
    const head=div153('query153',pict139('search',18),input,close);
    const items=scanCurrent153();
    for(const a of all153(document,'.singleShell .sidebar .nav a[href]'))if(!a.hidden)items.push([a.textContent.trim(),'导航',()=>a.click()]);
    const files=document.getElementById('files-folder');
    if(files)items.push(['文件目录','工具',()=>files.click()]);
    const newVM=document.querySelector('.vmNavNew');
    if(newVM)items.push(['新建虚拟机','导航',()=>newVM.click()]);
    const rows=all153(document,'.vmLine[data-group]');
    for(const row of rows)items.push([row.querySelector('strong').textContent,'虚拟机组',()=>{row.selectVM();row.focus()}]);
    for(const e of rows.length?[]:all153(document,'.env-card')){
      const b=e.querySelector('h3,b'),a=e.querySelector('a');if(!b)continue;
      items.push([[b.textContent.trim(),e.querySelector('small')?.textContent||''].join(' ').trim(),'全部环境',()=>{
        const f=document.querySelector('.singleLibrary .findCar input');if(f){f.value='';f.dispatchEvent(new Event('input'))}
        if(e.closest('details'))e.closest('details').open=true;
        e.closest('.env-grid')?.dispatchEvent(new CustomEvent('bmPick',{detail:e.dataset.id}))
      }])
    }
    let pos=0,nodes=[];
    const choose=i=>{
      pos=Math.max(0,Math.min(nodes.length-1,i));
      nodes.forEach((b,k)=>b.classList.toggle('hot153',pos===k));nodes[pos]?.scrollIntoView({block:'nearest'})
    };
    function render(){
      list.replaceChildren();nodes=[];
      const words=input.value.trim().toLowerCase().split(/\s+/);
      const hits=items.filter(([label,group])=>words.every(w=>(label+' '+group).toLowerCase().includes(w)));
      for(const [label,group,go]of hits.slice(0,65)){
        const b=button153(label,null,()=>{dlg.close();go()});b.append(el153('small','',group));list.append(b);nodes.push(b)
      }
      if(!nodes.length)list.append(el153('p','','没有符合条件的项目'));choose(0)
    }
    input.addEventListener('input',render);
    dlg.addEventListener('keydown',e=>{
      e.stopPropagation();if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();choose(pos+(e.key==='ArrowDown'?1:-1))}
      if(e.key==='Enter'&&e.target===input){e.preventDefault();nodes[pos]?.click()}
    });
    dlg.addEventListener('click',e=>{if(e.target===dlg)dlg.close()});dlg.addEventListener('close',()=>dlg.remove(),{once:true});
    dlg.append(head,list);document.body.append(dlg);dlg.showModal();render();input.focus()
  }
  function gallery153(key,name){
    const dlg=el153('dialog','photo153'),heading=div153('section153',el153('h2','',(key==='ee82'?'CIC · ':'ID4 · ')+name),button153('关闭','close',()=>dlg.close()));
    const content=div153('photos153');
    for(const k of key==='ee82'?[key,key+'-menu',key+'-history',key+'-car']:key==='i3'?[key,key+'-car',key+'-status']:[key,key+'-car']){
      const img=el153('img');img.src='cockpit139/'+k+'.png';img.alt=name+' · '+(({ee82:'eDRIVE 电驱系统','ee82-menu':'主菜单','ee82-history':'能耗历史','i3-car':'eDRIVE 电驱系统'})[k]||(k===key?'主菜单':'车辆状态'));
      img.addEventListener('error',()=>img.remove());content.append(img)
    }
    dlg.append(heading,content);
    document.body.append(dlg);dlg.addEventListener('close',()=>dlg.remove(),{once:true});dlg.addEventListener('click',e=>{if(e.target===dlg)dlg.close()});dlg.showModal()
  }
  function installShell(host){
    const shell=host.closest('.pair-app'),header=shell.querySelector('.pair-header');
    const aside=el153('aside','sidebar');
    aside.innerHTML="\n  <a class=\"brand\" href=\"#/ambientes\" aria-label=\"BMWEmu – home\">\n    <svg class=\"logo\" viewBox=\"0 0 32 32\" width=\"34\" height=\"34\" aria-hidden=\"true\">\n      <defs><linearGradient x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#5ab0ff\"/><stop offset=\"1\" stop-color=\"#0a64d6\"/></linearGradient></defs>\n      <rect x=\"1\" y=\"1\" width=\"30\" height=\"30\" rx=\"8\" fill=\"url(#lg1)\"/>\n      <circle cx=\"16\" cy=\"16\" r=\"9\" fill=\"rgba(255,255,255,.16)\" stroke=\"#fff\" stroke-width=\"1.6\"/>\n      <circle cx=\"16\" cy=\"16\" r=\"4\" fill=\"#fff\"/>\n      <circle cx=\"16\" cy=\"7.4\" r=\"1.6\" fill=\"#fff\"/>\n    </svg>\n    <span class=\"brand-t\"><span class=\"bn\">BMWEmu</span><small>整车电子仿真</small></span>\n  </a>\n  <div class=\"nav-sec\" data-i18n>Emulator</div>\n  <nav class=\"nav\" aria-label=\"Main\">\n    <a href=\"#/ambientes\" data-route=\"ambientes\"><span class=\"nv-ic\" data-ic=\"layers\"></span><span data-i18n>Environments</span></a>\n    <a href=\"#/execucao\" data-route=\"execucao\" hidden><span class=\"nv-ic\" data-ic=\"car\" ></span><span data-i18n>Head unit</span> <small></small><span class=\"live-dot\"></span></a>\n  </nav>\n  <div class=\"nav-sec\" data-i18n>Tools</div>\n  <nav class=\"nav\" aria-label=\"Tools\">\n    <a href=\"#/estatisticas\" data-route=\"estatisticas\"><span class=\"nv-ic\" data-ic=\"activity\" ></span><span data-i18n>Advanced statistics</span></a>\n    <a href=\"#/coding\" data-route=\"coding\" hidden><span class=\"nv-ic\" data-ic=\"gear\" ></span><span data-i18n>Coding</span></a>\n  </nav>\n  <div class=\"side-foot\">\n    <div class=\"side-links\"><button type=\"button\" class=\"link-btn\"><span class=\"sl-ic\" data-ic=\"folder\"></span><span class=\"sl-t\" data-i18n>Files folder…</span></button>\n      </div></div>";
    aside.setAttribute('aria-label','BMWEmu');
    const lang=document.querySelector('#ui-lang');
    lang.classList.add('lang-sel');
    aside.querySelector('.side-foot').append(lang);
    aside.querySelectorAll('[data-ic]').forEach(el=>{el.innerHTML=IDE.icon(el.dataset.ic,16)});

    aside.querySelector('[data-route=ambientes]').classList.add('active');
    aside.querySelector('.brand small').remove();
    aside.querySelector('.brand svg').innerHTML='<g fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"><path d="M5 23a12 12 0 1 1 22 0M6 13l2 1m8-7v2m10 4-2 1M16 20l5-7"/><circle cx="16" cy="20" r="1.5"/></g>';
    aside.querySelectorAll('.nav-sec').forEach(n=>n.remove());
    const about=button153('关于 BMWEmu','info',()=>{
      const d=el153('dialog','simpleDialog kdAbout');
      d.setAttribute('aria-label','关于 BMWEmu');
      const close=button153('关闭','close',()=>d.close(),'btn');
      const link=el153('a','','PolyForm Noncommercial 1.0.0');
      link.href='https://polyformproject.org/licenses/noncommercial/1.0.0';link.target='_blank';link.rel='noopener noreferrer';
      d.append(div153('dialogHeading',el153('h2','','BMWEmu'),close),
        el153('p','','BMWEmu 将车机、原厂仪表和虚拟车辆信号整合到同一个驾驶舱。'),
        el153('p','','主项目限非商业用途。单独授权的组件遵循各自的许可条款。固件由使用者在本地提供。'),
        link,el153('p','','参考与致谢 · IDEmu 车机仿真、HMIEmu 仪表仿真、NBT EVO Toolkit 编码释义。'),el153('pre','','Required Notice: Copyright 2026 IDEmu contributors\nRequired Notice: Copyright HMIEmu contributors'));
      d.append(el153('p','','本项目与 BMW AG 无隶属关系，未获其背书。'));
      d.addEventListener('close',()=>d.remove(),{once:true});document.body.append(d);d.showModal();
    },'kdAboutButton');
    about.title='关于 BMWEmu';about.setAttribute('aria-label',about.title);
    const envName=aside.querySelector('[data-route=ambientes] span:last-child');
    envName.removeAttribute('data-i18n');envName.textContent='虚拟机组';
    aside.querySelector('[data-route=ambientes]').parentElement.prepend(aside.querySelector('[data-route=ambientes]'));
    const folderText=aside.querySelector('.sl-t');
    aside.querySelector('.sl-ic').innerHTML=IDE.icon('folder',18);
    folderText.removeAttribute('data-i18n');folderText.textContent='文件目录';
    aside.querySelector('.link-btn').onclick=()=>document.querySelector('#files-folder').click();
    for(const a of aside.querySelectorAll('a'))a.title=a.textContent.trim();
    aside.querySelector('[data-route=coding]').hidden=false;
    const runLink=aside.querySelector('[data-route=execucao]');
    runLink.querySelectorAll('small,.live-dot').forEach(n=>n.remove());
    shell.classList.add('app','singleShell');header.before(aside);

    const nav=aside.querySelector('[aria-label=Main]')||aside.querySelector('.nav');
    const home=aside.querySelector('[data-route=ambientes]');
    nav.append(runLink);
    home.href='#/catalog';
    aside.querySelector('.brand').href=home.href;
    runLink.querySelector('span:last-of-type').removeAttribute('data-i18n');
    runLink.querySelector('span:last-of-type').textContent='驾驶舱';
    const search=button153('快速查找','search',search153,'sideSearch');
    search.title='快速查找 (Ctrl + K)';search.setAttribute('aria-label','快速查找');
    aside.querySelector('.side-links').prepend(search);
    const newGroup=button153('新建虚拟机','plus',()=>{
      if(document.querySelector('.bmFlow .newVM'))document.querySelector('.bmFlow .newVM').click();
      else {sessionStorage.setItem('bm.create','1');IDE.go('catalog')}
    },'vmNavNew');
    home.after(newGroup);
    newGroup.title='新建虚拟机';newGroup.setAttribute('aria-label',newGroup.title);
    search.append(el153('kbd','','Ctrl K'));

    aside.querySelector('.side-links').append(about);
    const update=()=>{
      const route=document.body.dataset.view;
      const active=({catalog:'ambientes',novo:'ambientes',instrument:'execucao'})[route]||route;
      runLink.hidden=!IDE.state.running&&IDE.state.pair?.mode!=='cluster'&&active!=='execucao';
      runLink.href=IDE.state.pair?.mode==='cluster'?'#/instrument':'#/execucao/'+encodeURIComponent(IDE.state.running||'');
      for(const a of aside.querySelectorAll('[data-route]')){
        const on=active===a.dataset.route;
        a.classList.toggle('active',on);
        if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')
      }
    };
    IDE.on('state',update);
    new MutationObserver(()=>{host.scrollTop=0;update()}).observe(document.body,{attributes:true,attributeFilter:['data-view']});
    update();
  }
  function libraryView(host){
    const grid=host.querySelector('.env-grid'),page=grid.parentElement,head=page.querySelector('.page-head');
    page.classList.add('singleLibrary','bmFlow');
    grid.hidden=true;
    const heading=head.querySelector('h1'),add=head.lastElementChild;
    const input=el153('input');input.type='search';input.placeholder='搜索车机或版本';input.setAttribute('aria-label',input.placeholder);
    let wizard=null;
    const back=button153('返回',null,()=>{if(wizard)wizard.back();else if(family){family='';input.value='';render()}else returnHome()},'btn');
    const solo=button153('仅仪表',null,()=>configure(null),'btn');
    head.prepend(back);head.append(div153('findCar',pict139('search',17),input),solo,add);
    const list=div153('bmList');
    let selected='';
    const trail=el153('nav','bmTrail');trail.setAttribute('aria-label','新建虚拟机进度');
    page.append(trail,list);
    function steps(at,soloMode=false){
      trail.replaceChildren();
      ['车机','系统版本','仪表盘','配置','确认创建'].forEach((label,i)=>{
        if(soloMode&&i<2)return;
        const item=button153(label,null,()=>{
          if(i<2){wizard=null;if(!i)family='';input.value='';render()}
          else wizard?.go(i)
        },'bmStep');
        item.disabled=i>=at;item.dataset.done=String(i<at);
        if(i===at)item.setAttribute('aria-current','step');
        item.prepend(el153('b','',i<at?'✓':String(i+1-(soloMode?2:0)).padStart(2,'0')));
        trail.append(item)
      })
    }
    const displayName=v=>String(v||'').replace(/^(\d+)_(\d+)_/,'$1.$2″  ').replace(/(\d+)x(\d+)/,'$1 × $2');
    const langName=v=>({auto:'跟随界面',zh_CN:'中文（简体）',de_DE:'德语',en_GB:'英语（英国）',en_US:'英语（美国）',ja_JP:'日语',fr_FR:'法语',it_IT:'意大利语'}[v]||v);
    const unitName=v=>({metric:'公制',imperial:'英制'}[v]||v);
    function selectRow(row){
      selected=row.dataset.group;
      list.querySelector('.chosen')?.classList.remove('chosen');row.classList.add('chosen')
    }
    let family='',chosen='',dialog=null,waiting=false;
    const current=()=>all153(grid,'.env-card').find(n=>n.dataset.id===chosen);
    const families=['CCC','CIC','NBT Evo','MGU','MGU22','iDrive X'];
    function describe(e){
      const version=({ccc:'CCC',cic:'CIC High',mgu7:'ID7',mgu22:'ID8',idx:'iDrive X'})[e.kind]||
        (e.id===carIDs.id4?'ID4':e.evo_slot||e.name.match(/\bID[456]\b/i)?.[0]?.toUpperCase()||
        (String(e.coding?.hmi_version).startsWith('id5')?'ID5':'ID6'));
      const type=({ccc:'CCC',cic:'CIC',mgu7:'MGU',mgu22:'MGU22',idx:'iDrive X'})[e.kind]||'NBT Evo';
      return {e,type,version}
    }
    let creating=false,groups=[],loaded=false,serverStore=false,revision=0,problem='';
    const key='bmwemu.groups.v1';
    const create=button153('新建虚拟机','plus',()=>{wizard=null;creating=true;family='';input.value='';render()},'btn primary');
    const original=button153('从固件新建',null,()=>add.click(),'btn');
    const sourceBtn=button153('固件来源','folder',showSources,'btn fwOpen');
    create.classList.add('newVM');add.hidden=true;head.append(sourceBtn,original,create);
    if(sessionStorage.getItem('bm.create')){sessionStorage.removeItem('bm.create');creating=true}
    function returnHome(){
      wizard=null;creating=false;family='';input.value='';render();list.scrollTop=0
    }
    const shots={ccc:'ccc',cic:'cic',mgu7:'id7',mgu22:'id8',idx:'idx'};
    function shot(e){
      return ({'bmw-m3-g80-lci':'id8-xm','bmw-m760e-g70-idx':'idx-g70',[carIDs.id4]:'id4',[carIDs.id5]:'id5-f15',[carIDs.g5]:'id5-g30',[carIDs.id6]:'id6'})[e.id]||shots[e.kind]||''
    }
    function picture(key,label){
      const frame=div153('vmPreview'),img=el153('img');
      frame.dataset.shot=key;
      img.alt=label;img.loading='lazy';img.decoding='async';
      img.onerror=()=>{frame.hidden=true};
      if(key){img.src='cockpit139/vm-'+key+'.png';frame.append(img)}else frame.hidden=true;
      return frame
    }
    const codes={zh:'zh_CN',en:'en_GB',de:'de_DE',fr:'fr_FR',it:'it_IT',ja:'ja_JP',ru:'ru_RU',es:'es_ES',tr:'tr_TR',pt:'pt_BR'};
    function optionsEditor(d,e,editing){
      const changes={...editing?.coding},values={...editing?.values};
      const section=div153('vmOptions'),meter=el153('details','vmOptions'),controls=div153('vmFields');
      const boardPreview=div153('vmSlot');
      meter.append(el153('summary','','仪表配置'),controls);
      function field(target,label,choices,value,fn){
        const sel=el153('select');sel.setAttribute('aria-label',label);
        for(const [k,v] of choices)sel.add(new Option(v,String(k),false,String(value)===String(k)));
        sel.onchange=()=>fn(sel.value);
        target.append(div153('vmField',el153('span','',label),sel));return sel
      }
      for(const [k,label,choices] of [['distance_unit','里程单位',[['km','km'],['mi','mi']]],['range_unit','续航单位',[['km','km'],['mi','mi']]],['show_clock','时钟'],['show_speed','数字车速'],['show_temp','温度'],['guide','导航指引']]){
        field(controls,label,[['','默认'],...(choices||[['true','开启'],['false','关闭']])],values[k]??'',v=>{if(!v)delete values[k];else values[k]=choices?v:v==='true'})
      }
      if(e){
        const details=el153('details','vmOptions'),body=div153('vmCoding'),count=el153('summary','','车机 CAFD · 默认');
        const desc=div153('vmHint');
        const current=e.coding||{};
        desc.textContent=[langName(current.language),current.country,unitName(current.units),displayName(current.display)].filter(Boolean).join('   ·   ');
        const sync=()=>{const n=Object.keys(changes).length;section.dataset.pending=n;const b=d.querySelector('.vmTabs button:nth-child(2) span');if(b)b.textContent='车机 CAFD'+(n?' · '+n:'');count.textContent='车机 CAFD · '+(n?'自定义 '+n+' 项':'默认')};
        sync();details.append(count,body);section.append(div153('bmwFileActions',desc,filesButton(e.id)),details);
        let pending=false;
        details.ontoggle=async()=>{
          if(!details.open||pending)return;
          pending=true;body.textContent='读取当前编码…';
          try{
            if(['ccc','cic','idx'].includes(e.kind)||e.id===carIDs.id4)throw Error('无可用参数表');
            const data=await api('/api/env/'+encodeURIComponent(e.id)+'/coding');
            if(!data.params?.length)throw Error('空参数表');
            const search=el153('input');search.type='search';search.placeholder='搜索 CAFD 参数';
            const rows=div153('vmParamList'),filter=el153('select','bmwFilter'),total=el153('small','bmwTotal');
            filter.setAttribute('aria-label','编码分组');
            const byName=new Map(data.params.map(p=>[p.name,p]));
            const popular=data.popular_order.map(n=>byName.get(n)).filter(Boolean);
            filter.add(new Option('常用 · '+popular.length,'popular'));
            filter.add(new Option('全部 · '+data.params.length,'all'));
            filter.add(new Option('本组自定义','changes'));
            for(const group of data.popular_groups)filter.add(new Option(IDE.t(group),'p:'+group));
            for(const group of data.groups)filter.add(new Option('CAFD · '+(group.cn||IDE.t(group.label)),'g:'+group.id));
            search.placeholder='按中文、原名、参数位置搜索';
            function entry(p,target,title){
              const selected=Object.hasOwn(changes,p.name)?changes[p.name]:null;
              const set=v=>{if(v===''||v===null)delete changes[p.name];else changes[p.name]=v;sync()};
              if(p.options?.length){
                const opts=p.options.map(o=>[o.value,IDE.t(o.label||o.raw||String(o.value))]);
                const label=opts.find(o=>o[0]===p.value)?.[1]??p.value??'—';
                opts.unshift(['','默认 · '+label]);
                if(p.name==='language')opts.splice(1,0,['auto','跟随界面']);
                field(target,title,opts,selected??'',v=>set(!v?'':p.virtual||p.name==='language'?v:Number(v)))
              }else{
                const n=el153('input');n.type='number';n.min='0';n.max=String(p.max);n.placeholder='默认 · '+(p.value??'—');n.value=selected??'';
                n.onchange=()=>{if(!n.checkValidity()){n.reportValidity();n.value=changes[p.name]??'';return}set(n.value===''?'':Number(n.value))};
                target.append(div153('vmField',el153('span','',title),n))
              }
              const line=target.lastChild;line.dataset.param=p.name;
              line.title=[p.name,p.originalLabel,p.desc,p.gloss113?.description].filter(Boolean).join(' · ');
              const keyText=[p.name,p.position].filter(Boolean).join('  ·  ');
              if(keyText!==title)line.firstChild.append(el153('small','bmwToken',keyText));
              line.classList.toggle('bmwChanged',Object.hasOwn(changes,p.name));
              line.addEventListener('change',()=>line.classList.toggle('bmwChanged',Object.hasOwn(changes,p.name)))
            }
            function renderParams(){
              const term=search.value.trim().toLowerCase();
              const key=filter.value;
              const items=term?data.params.filter(p=>[p.name,p.cn,p.label,p.originalLabel,p.group,p.position,IDE.t(p.label),p.desc,p.gloss113?.name,p.gloss113?.cn].join(' ').toLowerCase().includes(term)):
                key==='popular'?popular:key==='all'?data.params:data.params.filter(p=>key==='changes'?Object.hasOwn(changes,p.name):key==='p:'+p.popular||key==='g:'+p.group);
              total.textContent=items.length+' 项';
              rows.replaceChildren();rows.scrollTop=0;
              if(!items.length)rows.append(el153('p','vmHint','没有匹配的参数'));
              let cursor=0;
              function batch(){
                rows.querySelector('.bmwMore')?.remove();
                const stop=Math.min(items.length,cursor+160);
                for(;cursor<stop;cursor++){
                  const p=items[cursor];entry(p,rows,p.cn||p.gloss113?.cn||IDE.t(p.label)||p.name)
                }
                if(cursor<items.length)rows.append(button153('继续加载（余 '+(items.length-cursor)+' 项）',null,batch,'btn bmwMore'))
              }
              batch()
            }
            let timer;search.oninput=()=>{clearTimeout(timer);timer=setTimeout(renderParams,120)};
            filter.onchange=()=>{search.value='';renderParams()};
            body.replaceChildren(div153('vmParamSearch',filter,search,total,button153('恢复默认',null,()=>{for(const k of Object.keys(changes))delete changes[k];sync();renderParams()},'btn')),
              rows,el153('p','vmHint','默认沿用当前环境值。自定义编码在启动时确认写入，使用此车机的其他组也会受影响。'));
            sync();renderParams()
          }catch(err){body.textContent='当前车机未提供可编辑的 CAFD 参数表，沿用原配置。';pending=false}
        }
      }
      d.append(section,meter);
      return {boardPreview,changes,values,update(mode,kind){
        meter.hidden=!['both','cluster'].includes(mode);
        boardPreview.hidden=meter.hidden;
        if(!meter.hidden&&boardPreview.dataset.model!==kind){boardPreview.dataset.model=kind;boardPreview.replaceChildren(picture(kind,boardNames[kind]))}
      }}
    }
    async function applyCoding(g){
      if(!Object.keys(g.coding||{}).length)return true;
      const url='/api/env/'+encodeURIComponent(g.env)+'/coding';
      const data=await api(url),changes={};
      for(const [name,wanted] of Object.entries(g.coding)){
        const p=data.params.find(x=>x.name===name);
        const value=name==='language'&&wanted==='auto'?codes[document.querySelector('#ui-lang').value]:wanted;
        if(!p||value==null||(p.options?.length?!p.options.some(o=>o.value===value):!Number.isInteger(value)||value<0||value>p.max))throw Error('编码不适用：'+name);
        if(p.value!==value)changes[name]=value
      }
      const fields=Object.keys(changes);
      if(!fields.length)return true;
      if(IDE.state.running||IDE.state.pair?.mode==='cluster')throw Error('应用组编码前请先停止当前虚拟机。');
      if(!confirm('将写入 '+g.name+' 使用的车机环境，共用该环境的组也会受到影响。继续吗？\n'+fields.map(k=>k+' → '+changes[k]).join('\n')))return false;
      await post(url+'/flash',{changes});
      for(let i=0;i<180;i++){
        await new Promise(r=>setTimeout(r,750));
        const result=await api(url+'/flash');
        if(result.state==='done')return true;
        if(result.state==='error')throw Error(result.error||'编码失败')
      }
      throw Error('编码尚未完成，请查看编码页。')
    }
    async function enterGroup(g,s){
      rememberActive(g,s);
      showPair(s);
      if(g.mode==='host'||!Object.keys(g.values||{}).length)return;
      for(let i=0;i<150;i++){
        const now=await api('/api/candidate/status');
        if(now.instance!==s.instance||now.mode!==g.mode||now.kind!==g.kind)return;
        if(now.meter==='error')throw Error(now.reason||'仪表启动失败');
        if(now.revision&&now.meter!=='boot'){
          const params=new URLSearchParams({env:now.env});
          if(now.mode==='cluster')params.set('solo',now.instance);
          await post('/api/input/f-meter?'+params,{revision:now.revision,values:g.values});return
        }
        await new Promise(r=>setTimeout(r,800))
      }
      throw Error('仪表未就绪，配置未应用。')
    }
    const activeKey='bmwemu.activeGroup';
    function rememberActive(g,s){
      if(s?.env===g.env&&s.instance)localStorage.setItem(activeKey,JSON.stringify({id:g.id,instance:s.instance}))
    }
    function activeRow(rows,s){
      if(!s||s.mode==='off')return;
      const choices=rows.filter(g=>g.env===s.env&&((g.mode==='cluster')===(s.mode==='cluster')));
      let active;try{active=JSON.parse(localStorage.getItem(activeKey))}catch(_){}
      return (s.instance&&s.instance===active?.instance&&choices.find(g=>g.id===active.id))||
        choices.find(g=>g.mode===s.mode&&g.kind===s.kind)||choices.find(g=>g.mode===s.mode)||
        choices.find(g=>g.id==='env:'+s.env)||choices[0]
    }
    async function stopGroup(g,seen){
      if(waiting)return;
      waiting=true;list.inert=true;
      try{
        const live=await api('/api/candidate/status');
        if(live.env!==g.env||!equalPair(seen,live)||activeRow(groupRows(),live)?.id!==g.id)throw Error('当前虚拟机已变化，列表已更新。');
        if(live.mode==='external')await post('/api/env/'+encodeURIComponent(g.env)+'/stop',{});
        else await post('/api/candidate/stop',pairToken(live));
        localStorage.removeItem(activeKey)
      }catch(err){toastErr(err)}
      finally{waiting=false;list.inert=false;await IDE.refreshState().catch(toastErr);if(page.isConnected)render()}
    }
    function groupRows(){
      const overrides=new Set(groups.map(g=>g.id));
      const defaults=IDE.state.envs.filter(e=>!overrides.has('env:'+e.id)).map(e=>({
        id:'env:'+e.id,name:e.name,env:e.id,mode:'host',kind:'6wb',original:true
      }));
      return [...groups,...defaults]
    }
    async function writeGroups(next){
      if(serverStore){
        const saved=await post('/api/vm-groups',{revision,groups:next});
        revision=saved.revision;
      }else{
        const old=JSON.parse(localStorage.getItem(key)||'[]');
        if(JSON.stringify(old)!==JSON.stringify(groups))throw Error('其他页面已更改虚拟机组，请刷新。');
        localStorage.setItem(key,JSON.stringify(next))
      }
      groups=next
    }
    async function readGroups(){
      try{
        const r=await fetch('/api/vm-groups',{cache:'no-store'});
        const local=JSON.parse(localStorage.getItem(key)||'[]');
        if(r.status===404){groups=local}
        else{
          if(!r.ok)throw Error('无法读取虚拟机组');
          const data=await r.json();
          serverStore=true;revision=data.revision;groups=data.groups;
          if(local.length){
            const pending=local.filter(g=>!groups.some(x=>x.id===g.id));
            if(pending.length)await writeGroups([...pending,...groups]);
            if(local.every(g=>groups.some(x=>JSON.stringify(x)===JSON.stringify(g))))localStorage.removeItem(key)
          }
        }
        loaded=true
      }catch(err){problem=err.message}
      if(page.isConnected)render()
    }
    function renderGroups(tokens){
      if(problem){list.append(el153('p','bmMessage',problem));return}
      if(!loaded)return;
      const labels=div153('vmLine vmLabels');
      for(const text of ['名称','车机系统','显示规格','语言','仪表盘','操作'])labels.append(el153('span','',text));
      list.append(labels);
      const rows=groupRows(),live=IDE.state.pair,running=activeRow(rows,live);
      for(const group of rows){
        const active=group===running;
        const e=IDE.envById(group.env),soloMode=group.mode==='cluster';
        const desc=e?describe(e):null;
        const hu=soloMode?'—':desc?desc.version.startsWith(desc.type)?desc.version:desc.type+' · '+desc.version:'环境缺失';
        const boardKey=active?live.kind:group.mode==='host'?'':group.kind;
        const meter=boardNames[boardKey]||'—';
        if(!tokens.every(t=>[group.name,e?.name,e?.chassis,hu,meter].join(' ').toLowerCase().includes(t)))continue;
        const row=div153('vmLine');row.dataset.group=group.id;
        const edit=button153('配置',null,()=>configure(soloMode?null:e,group),'btn');
        const launch=active?button153('停止',null,()=>stopGroup(group,live),'btn vmStop'):button153('启动','go',()=>launchGroup(group),'btn primary');
        launch.disabled=(!active&&!soloMode&&e?.build?.state!=='ready'&&!IDE.isRunning(group.env))||waiting;
        edit.disabled=!e&&!soloMode;
        const actions=div153('vmActions',edit,launch);
        if(active){
          row.classList.add('vmCurrent');
          const enter=button153('驾驶舱',null,()=>IDE.go(soloMode?'instrument':'execucao/'+encodeURIComponent(group.env)),'btn vmEnter');
          actions.prepend(enter)
        }
        const title=el153('strong','',group.name);title.title=group.name;
        const thumb=picture(soloMode?group.kind:e?shot(e):'',group.name);
        const info=e?.coding||{};
        const lang=soloMode?'':langName(group.coding?.language||info.language);
        const screen=soloMode?'':displayName(info.display);
        const board=div153('vmBoard',el153('span','',meter));
        if(boardKey&&!soloMode)board.prepend(picture(boardKey,meter));
        row.append(div153('vmIdentity',thumb,title),el153('span','vmHU',hu),el153('span','vmSize',screen||'—'),el153('span','vmLocale',lang||'—'),board,actions);
        if(!boardKey&&group.mode==='host'&&generation(group.env)){
          const plus=button153('添加仪表',null,()=>{edit.click();dialog?.querySelector('[data-choice=both]')?.click()},'vmAddBoard');
          board.replaceChildren(plus)
        }
        row.tabIndex=0;
        row.selectVM=()=>selectRow(row);
        row.onclick=row.selectVM;
        row.ondblclick=ev=>{if(!ev.target.closest('button'))edit.click()};
        row.onkeydown=ev=>{
          if(ev.target!==row)return;
          if(ev.key==='Enter'){ev.preventDefault();edit.click()}
          if(['ArrowDown','ArrowUp'].includes(ev.key)){
            ev.preventDefault();const next=ev.key==='ArrowDown'?row.nextElementSibling:row.previousElementSibling;
            if(next?.selectVM){next.selectVM();next.focus()}
          }
        };
        row.onfocus=row.selectVM;
        list.append(row)
      }
      if(selected)[...list.children].find(x=>x.dataset.group===selected)?.selectVM();
      if(list.childElementCount===1)list.append(el153('p','bmEmpty','没有匹配的虚拟机组'))
    }
    async function launchGroup(g){
      if(waiting)return;
      const id=g.env,mode=g.mode,kind=g.kind;
      if(mode==='both'&&fOnly(IDE.envById(id))&&!['6wb','i8'].includes(kind)){configure(IDE.envById(id),g);return}
      waiting=true;list.inert=true;
      try{
        await IDE.refreshState();
        if(!page.isConnected)return;
        if(!await applyCoding(g))return;
        const now=IDE.state.pair;
        if(g.original||(!generation(id)&&mode==='host')){
          if(IDE.isRunning(id)){IDE.go('execucao/'+encodeURIComponent(id));return}
          if(IDE.state.running||IDE.state.running_envs?.length||now?.mode==='cluster')throw Error('请先停止当前虚拟机。');
          await post('/api/env/'+encodeURIComponent(id)+'/start',{});
          await IDE.refreshState();rememberActive(g,IDE.state.pair);IDE.go('execucao/'+encodeURIComponent(id));return
        }
        if(!now||now.mode==='external')throw Error('请先停止当前车机。');
        const same=now.env===id&&((now.mode==='cluster')===(mode==='cluster'));
        if(same&&mode===now.mode&&(mode==='host'||kind===now.kind&&now.meter!=='error')){await enterGroup(g,now);return}
        if(now.mode!=='off'&&!same&&!window.confirm('切换组将关闭当前虚拟机，继续吗？'))return;
        if(same&&now.mode==='both'&&mode==='host'&&!window.confirm('关闭当前仪表盘，保留车机运行？'))return;
        const live=same?now.profile:null;
        const chassis=live?.chassis||g.chassis||(id===carIDs.g5?'G':'F');
        const theme=live?.theme||g.theme||(id===carIDs.g5?'m':'standard');
        const next=await updatePair(now,'start',{mode,env:id,chassis,theme,kind});
        if(page.isConnected)await enterGroup(g,next)
      }catch(err){toastErr(err)}finally{waiting=false;list.inert=false;if(page.isConnected)render()}
    }

    function render(){
      if(wizard)return;
      sourceBtn.hidden=false;
      const versions=new Map();
      for(const e of IDE.state.envs){
        const row=describe(e),key=row.type+'|'+row.version;
        const priority=(e.build?.state==='ready'?4:0)+(e.id===carIDs.id5?2:0)+(shot(e)?1:0);
        if(!versions.has(key)||versions.get(key).priority<priority)versions.set(key,{...row,priority})
      }
      const rows=[...versions.values()].sort((a,b)=>a.version.localeCompare(b.version));
      if(!rows.some(r=>r.type===family))family='';
      const tokens=input.value.trim().toLowerCase().split(/\s+/);
      const filtered=rows.filter(({type,version})=>tokens.every(t=>[type,version].join(' ').toLowerCase().includes(t)));
      page.classList.remove('configuring');input.closest('.findCar').hidden=false;trail.hidden=!creating;
      if(creating)steps(family?1:0);
      page.classList.toggle('choosing',creating);
      page.classList.toggle('pickingVersion',!!family);
      heading.textContent=family?family+' · 选择版本':'选择车机';
      back.hidden=!creating;solo.hidden=original.hidden=!creating||!!family;create.hidden=creating;
      input.placeholder=creating?'搜索车机或版本':'搜索虚拟机组';
      input.setAttribute('aria-label',input.placeholder);
      document.querySelector('.vmNavNew')?.classList.toggle('selected',creating);
      if(!creating){heading.textContent='虚拟机组';list.replaceChildren();renderGroups(tokens);return}
      list.replaceChildren();
      if(!family){
        for(const type of families){
          const matches=filtered.filter(r=>r.type===type);
          if(!matches.length)continue;
          const versions=[...new Set(matches.map(r=>r.version))].sort().join('   /   ');
          const b=button153(type,null,()=>{family=type;input.value='';render();list.querySelector('button')?.focus({preventScroll:true})},'bmChoice');
          b.dataset.family=type;
          b.append(el153('span','bmSub',versions===type?'':versions),el153('span','bmArrow','›'));
          b.prepend(picture(shot(matches[0].e),type));list.append(b)
        }
      }else{
        for(const {e,version} of filtered.filter(r=>r.type===family).sort((a,b)=>a.version.localeCompare(b.version))){
          const pick=button153(version,null,()=>configure(e),'bmChoice');
          pick.dataset.env=e.id;pick.prepend(picture(shot(e),version));
          pick.append(el153('span','bmSub',displayName(e.coding?.display)),el153('span','bmArrow','›'));
          list.append(pick)
        }
      }
      if(!list.children.length)list.append(div153('bmEmpty',el153('span','','没有匹配的车机'),button153('清除搜索',null,()=>{input.value='';render();input.focus()},'btn')))
    }
    input.oninput=render;
    input.onkeydown=ev=>{if(['Enter','ArrowDown'].includes(ev.key)){ev.preventDefault();list.querySelector('.vmLine[data-group],button')?.focus()}};
    list.onkeydown=ev=>{
      if(ev.key==='Escape'&&(creating||wizard)){back.click();return}
      const items=all153(list,'.bmChoice'),n=items.indexOf(ev.target);
      if(n>=0&&['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(ev.key)){
        const columns=Math.max(1,items.filter(b=>b.offsetTop===items[0].offsetTop).length);
        const jump={ArrowUp:-columns,ArrowDown:columns,ArrowLeft:-1,ArrowRight:1}[ev.key];
        ev.preventDefault();items[n+jump]?.focus()
      }
    };
    grid.addEventListener('bmPick',ev=>{
      const e=IDE.envById(ev.detail);if(!e)return;
      wizard=null;creating=true;input.value='';family=describe(e).type;render();configure(e)
    });
    const home=document.querySelector('.singleShell .sidebar [data-route=ambientes]');
    home?.addEventListener('click',returnHome);
    const identity=()=>{const s=IDE.state.pair;return [s?.env,s?.mode,s?.kind,s?.instance,s?.revision].join('/')};
    let lastPair=identity();
    const stateOff=IDE.on('state',()=>{const next=identity();if(next===lastPair)return;lastPair=next;if(!creating&&!waiting)render()});
    const mo=new MutationObserver(render);mo.observe(grid,{childList:true});render();readGroups();
    function sourceForm(env){
      const box=div153('fwEditor'),db=el153('input','fwDb'),summary=el153('span','fwInfo');
      const rows=div153('fwRows'),target=el153('select','fwTarget'),count=el153('span','fwInfo');
      const result=el153('output','fwResult'),dbMsg=el153('output','fwResult');
      const labels={os:'系统',hmi:'界面',brand:'品牌资源',app:'应用',data:'数据',kernel:'内核',boot:'引导'};
      const select=(label,fn,cls='')=>button153(label,null,fn,'btn '+cls);
      const local=IDE.state.settings?.psdz_path||'';
      db.value=local;db.placeholder='选择包含 mainseries 和 swe 的 psdzdata 目录';db.setAttribute('aria-label','PSdZData 目录');
      let loaded=local,request=0,changes={},record=null;
      const msg=(node,s,err=false)=>{node.textContent=s;node.classList.toggle('fwError',err)};
      const refreshDb=()=>summary.textContent=loaded?(IDE.state.settings?.psdz_ok?'已连接':'目录不可用'):'未指定';
      refreshDb();
      let cancelBrowse,folderCache;
      function browse(mode,start,title,after,item=null){
        cancelBrowse?.();
        return new Promise(resolve=>{
          const panel=div153('fwBrowser'),where=el153('input','fwLocation'),entries=div153('fwEntries');
          const done=value=>{panel.remove();cancelBrowse=null;resolve(value)};
          cancelBrowse=()=>done();
          const up=select('上一级',()=>open(parent)),go=select('转到',()=>open(where.value));
          const use=select('选择此目录',()=>done(current),'primary fwUseDir');
          const close=select('取消',()=>done());
          const label=el153('strong','',title);
          where.setAttribute('aria-label','本机文件夹路径');where.spellcheck=false;where.oninput=()=>{use.disabled=where.value!==current};
          let parent='',current='',epoch=0;
          use.hidden=mode!=='dir';use.disabled=true;
          panel.append(label,div153('fwLine',where,go,up,use,close),entries);
          after.after(panel);
          where.onkeydown=ev=>{if(ev.key==='Enter'){ev.preventDefault();ev.stopPropagation();open(where.value)}};
          panel.onkeydown=ev=>{if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();done()}};
          async function open(path){
            const check=++epoch;
            use.disabled=up.disabled=true;
            where.value=path||'~';entries.textContent='正在读取目录…';
            try{
              const pathname=where.value.trim();
              const data=folderCache?.path===pathname&&performance.now()-folderCache.when<20000&&where.value!==current
                ?folderCache.data:await api('/api/fs/list?path='+encodeURIComponent(pathname));
              if(check!==epoch||!panel.isConnected)return;
              if(folderCache?.data!==data)folderCache={path:data.path,when:performance.now(),data};
              current=where.value=data.path;parent=data.parent;up.disabled=!parent;use.disabled=false;
              const prefix=item?(item.prefix+'_'+item.id+'.bin.').toLowerCase():'';
              const files=data.entries.filter(f=>f.dir?(!item||!/^swf[kl]_[0-9a-f]{8}_/i.test(f.name)||f.name.toLowerCase().startsWith(item.prefix+'_'+item.id+'_')):(item&&f.size&&f.name.toLowerCase().startsWith(prefix)&&
                /^\d{3}_\d{3}_\d{3}$/.test(f.name.slice(prefix.length))&&(!item.version||f.name.slice(prefix.length)===item.version)));
              files.sort((a,b)=>a.dir-b.dir||(a.dir?a.name.localeCompare(b.name):b.name.localeCompare(a.name)));
              entries.replaceChildren();
              if(!files.length)entries.textContent=item?'此目录没有匹配的软件包。':'没有下级目录。';
              let at=0;
              function batch(){
                const stop=Math.min(at+100,files.length);
                for(;at<stop;at++){
                  const f=files[at],full=current.replace(/[\\/]+$/,'')+(current.includes('\\')?'\\':'/')+f.name;
                  const opt=select(f.name,()=>f.dir?open(full):done(full),f.dir?'fwDir':'fwMatch');
                  if(f.dir)opt.prepend(pict139('folder',15));
                  else opt.append(el153('small','',(f.size/1048576).toFixed(1)+' MiB'));
                  entries.append(opt)
                }
                if(at<files.length){const more=select('继续显示',()=>{more.remove();batch()});entries.append(more)}
              }
              batch();entries.scrollTop=0
            }catch(e){if(check===epoch)entries.textContent='目录无法打开，请检查路径。'}
          }
          open(start);where.focus({preventScroll:true});panel.scrollIntoView({block:'nearest'})
        })
      }
      const browseDb=select('选择目录',async()=>{
        try{const path=await browse('dir',db.value,'选择本机 PSdZData',dbRow);if(path){db.value=path;msg(dbMsg,'点击保存目录后使用此数据库。')}}catch(e){msg(dbMsg,e.message,true)}
      });
      async function setDb(path){
        if(Object.keys(changes).length){msg(dbMsg,'请先保存或重置下方的文件选择。',true);return}
        if(!path&&!loaded){msg(dbMsg,'请先选择目录。',true);return}
        box.inert=true;
        try{
          const r=await post('/api/settings',{psdz_path:path});
          if(!r.ok)throw Error('目录无效，请选择同时包含 mainseries 和 swe/swfl 的 psdzdata 目录。');
          IDE.catalog=null;loaded=db.value=path;await IDE.refreshState();refreshDb();
          msg(dbMsg,path?'已保存本机目录。':'已解除关联，文件保留在原处。');
          clear.hidden=!path;await load()
        }catch(e){msg(dbMsg,e.message,true)}finally{box.inert=false}
      }
      const clear=select('解除关联',()=>setDb(''));clear.hidden=!local;
      const saveDb=select('保存目录',()=>db.value.trim()?setDb(db.value.trim()):msg(dbMsg,'请先选择目录。',true),'primary');
      const dbHead=div153('fwHead',el153('h2','','PSdZData'),summary);
      const dbRow=div153('fwLine',db,browseDb,saveDb,clear);
      box.append(dbHead,dbRow,dbMsg);
      const choices=(env?[env]:IDE.state.envs).filter(e=>!['ccc','idx'].includes(e.kind));
      if(!choices.length){box.append(el153('p','fwInfo','此环境使用独立镜像，没有可替换的 SWFL 项。'));return box}
      for(const e of choices){
        const v=describe(e).version;
        target.add(new Option(env?v:([v,e.name].join('   ·   ')),e.id))
      }
      const current=IDE.state.pair?.env;
      if(!env&&choices.some(e=>e.id===current))target.value=current;
      target.setAttribute('aria-label','选择固件对应的本机环境');target.hidden=!!env;
      let selected=target.value;
      target.onchange=()=>{
        if(Object.keys(changes).length&&!confirm('切换车机会放弃未保存的文件选择，继续切换？')){target.value=selected;return}
        selected=target.value;load()
      };
      const note=el153('p','fwInfo');
      const save=select('保存文件选择',async()=>{
        const id=selected;
        box.inert=true;
        try{
          const data=await post(url(id),{revision:record.revision,paths:changes});
          if(id===selected){paint(data);msg(result,'选择已保存，重新构建时使用。现有镜像保持不变。')}
          await IDE.refreshState()
        }catch(e){msg(result,e.message,true)}finally{box.inert=false}
      },'primary fwSave');
      const reset=select('重置选择',()=>load());
      const bar=div153('fwFoot',result,reset,save);
      const url=id=>'/api/env/'+encodeURIComponent(id)+'/firmware';
      box.append(div153('fwHead',el153('h2','','单独选择 SWFL'),target,count),note,rows,bar);
      function paint(data){
        cancelBrowse?.();record=data;changes={};rows.replaceChildren();msg(result,'');save.disabled=true;
        count.textContent=data.items.filter(it=>it.found).length+' / '+data.items.length+' 已定位';
        note.textContent=(data.shared?'本代车机共用软件包。':'同一车机的虚拟机组共用来源。')+' 仅保存本机引用，手选优先，重新构建时生效。';
        for(const it of data.items){
          const label=div153('fwName',el153('strong','',labels[it.role]||it.prefix.toUpperCase()),el153('code','',it.id));
          const path=el153('input','fwPath');path.value=it.path||'';path.title=path.value;
          const name=it.prefix+'_'+it.id+'.bin.'+(it.version||'xxx_xxx_xxx');
          path.placeholder=name;path.setAttribute('aria-label',name);path.spellcheck=false;
          const opt=el153('select','fwVersion');opt.setAttribute('aria-label',it.id+' 数据库版本');
          opt.add(new Option('数据库版本',''));
          for(const f of it.options||[])opt.add(new Option(f.version,f.path));
          opt.hidden=opt.length===1;
          const status=el153('span','fwInfo',it.found?(it.source==='manual'?'手选':(it.path?.split('.').pop()||'就绪')):'待选择');
          function choose(v){
            if(path.value!==(v||''))path.value=v||'';path.title=path.value;
            if(v===(it.path||''))delete changes[it.key];else changes[it.key]=v;
            status.textContent=Object.hasOwn(changes,it.key)?(v===null?'自动':'待保存'):(it.found?'就绪':'待选择');
            save.disabled=!Object.keys(changes).length;
            const changedVersion=!data.shared&&data.items.some(i=>changes[i.key]&&i.path&&changes[i.key].split('.').pop()!==i.path.split('.').pop());
            msg(result,changedVersion?'选择了不同版本，实际兼容性由构建器检查。':'')
          }
          path.oninput=()=>choose(path.value);path.onchange=()=>choose(path.value.trim());
          opt.onchange=()=>{if(opt.value)choose(opt.value);opt.selectedIndex=0};
          const pick=select('选文件',async()=>{
            try{
              const start=path.value?path.value.replace(/[\\/][^\\/]+$/,''):loaded?loaded+'/swe/'+it.prefix:'';
              const file=await browse('file',start,'选择 '+name,row,it);
              if(file)choose(file)
            }catch(e){msg(result,e.message,true)}
          },'fwPick');
          const row=div153('fwLine fwFile',label,path,opt,status,pick);row.dataset.role=it.key;
          if(it.source==='manual')row.append(select('自动',()=>choose(null)));
          rows.append(row)
        }
      }
      async function load(){
        cancelBrowse?.();const version=++request;
        rows.replaceChildren();record=null;changes={};save.disabled=true;count.textContent='读取中…';msg(result,'');
        try{
          const data=await api(url(selected));
          if(version===request)paint(data)
        }catch(e){if(version===request){count.textContent='';msg(result,e.message,true)}}
      }
      load();return box
    }
    function showSources(){
      const old=creating;
      wizard={back(){wizard=null;creating=old;render()}};
      page.classList.add('configuring');page.classList.remove('choosing');
      back.hidden=false;trail.hidden=solo.hidden=original.hidden=sourceBtn.hidden=create.hidden=input.closest('.findCar').hidden=true;
      heading.textContent='固件来源';list.replaceChildren(sourceForm(null));list.scrollTop=0
    }
    function inlineSources(e){
      const details=el153('details','fwDetail');details.append(el153('summary','','固件来源 · PSdZData / SWFL'));
      details.ontoggle=()=>{if(details.open&&details.childElementCount===1)details.append(sourceForm(e))};
      return details
    }
    function configure(e,editing=null){
      chosen=e?.id||'';
      const meterOnly=!e,capable=meterOnly||!!generation(e.id);
      const d=editing?showDialog('编辑虚拟机组','bmAsk'):el153('section','bmAsk vmWizard');
      const version=e?describe(e).version:'';
      const unit=e?(version.startsWith(family)?version:family+' · '+version):'仅仪表';
      if(!editing){
        d.close=()=>{wizard=null;render()};
        d.append(div153('dialogHeading'));
      }
      const status=IDE.state.pair;
      const same=status?.env===chosen&&status?.mode!=='cluster';
      const live=same?status.profile:null;
      let mode=editing?.mode||(meterOnly?'cluster':capable?'':'host');
      let kind=editing?.kind||live?.kind||(chosen===carIDs.g5?'m5':'6wb');
      const boards=compatibleBoards(e),incompatible=!boards.some(([key])=>key===kind);
      if(incompatible)kind='6wb';
      const summary=el153('div','bmSummary',editing?e?.name||'':unit);
      const form=div153('bmQuestion'),models=div153('bmModels'),note=el153('p','bmMessage');
      note.setAttribute('role','status');
      if(incompatible&&editing?.mode==='both')note.textContent='此车机仅支持 F 系 6WB 或 i8 I12。请重新选择仪表盘并保存。';
      const submit=button153('启动',null,start,'btn primary');
      const cancel=button153('取消',null,()=>d.close(),'btn');
      if(e)d.append(summary);
      if(e&&capable){
        form.append(el153('span','vmPrompt','仪表盘'));
        for(const [key,label] of [['host','不添加'],['both','添加仪表盘']]){
          const option=el153('label'),radio=el153('input');
          radio.type='radio';radio.name='vmBoardChoice';radio.dataset.choice=key;radio.value=key;
          radio.onchange=()=>{mode=key;paint()};option.append(radio,el153('span','',label));form.append(option)
        }
        d.append(form)
      }
      if(!capable)d.append(el153('p','bmHint','此版本暂不支持联动仪表盘。'));
      const meterSelect=el153('select','vmMeterSelect');
      if(capable){
        for(const [key,label] of boards)meterSelect.append(new Option(label,key));
        meterSelect.value=kind;meterSelect.setAttribute('aria-label','仪表型号');
        meterSelect.onchange=()=>{kind=meterSelect.value;paint()};
        models.append(el153('span','','仪表型号'),meterSelect);d.append(models)
      }
      const editor=optionsEditor(d,e,editing);
      const images=div153('vmImages');
      if(e)images.append(picture(shot(e),editing?e.name:unit));
      images.append(editor.boardPreview);
      d.querySelector('.dialogHeading').after(images);
      d.append(note,div153('bmActions',cancel,submit));
      const name=el153('input','vmName');
      name.maxLength=80;name.placeholder='虚拟机组名称';name.setAttribute('aria-label',name.placeholder);
      let typed=!!editing;
      name.oninput=()=>{typed=true};
      const defaultName=()=>[editing?e?.name:e?unit:'',mode==='host'?'':boardNames[kind]].filter(Boolean).join(' + ');
      name.value=editing?.name||'';
      d.append(name);
      const footer=d.querySelector('.bmActions');d.append(footer);
      if(editing){
        if(e)footer.prepend(button153('管理车机',null,()=>{d.close();manage()},'btn'));
        if(!editing.original){
          footer.prepend(button153(editing.id.startsWith('env:')?'恢复默认':'移除组',null,async()=>{
            if(waiting||!confirm('移除此组的配置？原车机环境、镜像和存档均保留。'))return;
            waiting=true;d.inert=true;
            try{await writeGroups(groups.filter(g=>g.id!==editing.id));d.close();returnHome()}
            catch(err){note.textContent=err.message}finally{waiting=false;d.inert=false}
          },'btn'))
        }
      }
      const tabs=div153('vmTabs'),general=div153('vmPage'),coding=d.querySelector('div.vmOptions'),instrument=d.querySelector(':scope > details.vmOptions');
      const caption=div153('vmNameRow',el153('span','','组名称'),name);
      if(!editing){
        // All pages share the same inputs, including CAFD overrides and the pending group name.
        const preview=el153('aside','vmSelection');
        const content=div153('vmContent'),body=div153('vmWorkspace',preview,content);
        const instrumentPage=div153('vmPhase'),settings=div153('vmPhase'),review=div153('vmPhase');
        const boardList=div153('vmBoards'),report=div153('vmReview');
        const title=el153('h2'),choiceLabel=el153('strong','vmPicked');
        preview.append(el153('strong','',unit),images,choiceLabel);
        instrumentPage.append(form,boardList);
        if(!capable)instrumentPage.append(d.querySelector('.bmHint'));
        for(const [key,label] of boards){
          const b=button153(label,null,()=>{kind=key;mode=meterOnly?'cluster':'both';paint()},'vmBoardPick');
          b.prepend(picture(key,label));b.dataset.board=key;boardList.append(b)
        }
        const options=coding.querySelector('details');
        if(e)settings.append(inlineSources(e),coding);
        settings.append(instrument);
        review.append(caption,report);
        const prev=button153('返回',null,()=>wizard.back(),'btn');
        const advance=button153('继续',null,()=>go(stage+1),'btn primary vmContinue');
        const panels=[instrumentPage,settings,review];
        content.append(title,...panels,note,footer);
        footer.replaceChildren(button153('取消',null,returnHome,'btn'),prev,advance,submit);
        d.replaceChildren(body);list.replaceChildren(d);page.classList.add('configuring');
        input.closest('.findCar').hidden=original.hidden=solo.hidden=sourceBtn.hidden=true;
        let stage=2;
        function go(n){
          if(n>2&&!mode)return;
          stage=n;steps(n,meterOnly);list.scrollTop=0;
          heading.textContent='新建虚拟机组';
          title.textContent=[meterOnly?'选择仪表盘':capable?'是否添加仪表盘？':'车机模式','编码与显示','确认虚拟机组'][n-2];
          panels.forEach((panel,i)=>panel.hidden=i!==n-2);
          note.textContent='';advance.hidden=n===4;submit.hidden=n!==4;
          advance.querySelector('span').textContent=n===2?'继续配置':'核对配置';
          if(n===3){
            if(options)options.open=true;
            instrument.open=true
          }
          if(n===4){
            const count=o=>Object.keys(o).length?'自定义 '+Object.keys(o).length+' 项':'默认';
            report.replaceChildren();
            for(const [key,val] of [['车机系统',unit],['仪表盘',mode==='host'?'不添加':boardNames[kind]],['车机 CAFD',e&&count(editor.changes)],['仪表配置',mode!=='host'&&count(editor.values)]]){
              if(val)report.append(div153('vmFact',el153('span','',key),el153('strong','',val)))
            }
          }
          title.tabIndex=-1;title.focus({preventScroll:true})
        }
        wizard={go,advance,boardList,choiceLabel,back:()=>stage===2?d.close():go(stage-1)};
        paint();go(2);return
      }
      if(e)coding.prepend(inlineSources(e));
      const panes=[['常规',general],['车机 CAFD'+(Object.keys(editor.changes).length?' · '+Object.keys(editor.changes).length:''),coding],['仪表配置',instrument]];
      function activate(index){
        panes.forEach(([label,node],i)=>{
          node.hidden=i!==index;
          tabs.children[i].setAttribute('aria-selected',String(i===index));
          tabs.children[i].tabIndex=i===index?0:-1;node.setAttribute('role','tabpanel');
          if(i===index){const details=node.matches('details')?node:node.querySelector('details.vmOptions');if(details)details.open=true}
        })
      }
      panes.forEach(([label,node],i)=>{
        const b=button153(label,null,()=>activate(i),'vmTab');b.setAttribute('role','tab');tabs.append(b);
        node.classList.add('vmPage')
      });
      tabs.setAttribute('role','tablist');tabs.children[1].hidden=!e;
      tabs.onkeydown=ev=>{
        if(!['ArrowRight','ArrowLeft','Home','End'].includes(ev.key))return;
        const options=[...tabs.children].filter(t=>!t.hidden),i=options.indexOf(ev.target),n=options.length;
        const next=options[ev.key==='Home'?0:ev.key==='End'?n-1:(i+n+(ev.key==='ArrowRight'?1:-1))%n];
        ev.preventDefault();next.click();next.focus()
      };
      general.append(images);
      for(const item of [summary,d.querySelector('.bmHint'),form,models])if(item?.parentElement===d)general.append(item);
      general.append(caption);d.append(tabs,general,coding,instrument,note,footer);
      function paint(){
        models.hidden=!['both','cluster'].includes(mode);editor.update(mode,kind);
        for(const b of form.querySelectorAll('input'))b.checked=b.dataset.choice===mode;
        caption.hidden=!mode;name.hidden=!mode;
        if(editing){tabs.children[2].hidden=models.hidden;activate(0)}
        else{
          wizard.advance.disabled=!mode||waiting;
          wizard.boardList.hidden=models.hidden;
          wizard.choiceLabel.textContent=models.hidden?'':boardNames[kind];
          for(const b of wizard.boardList.children)b.setAttribute('aria-pressed',String(b.dataset.board===kind))
        }
        if(!typed&&mode){
          const base=defaultName().slice(0,70);let title=base,i=2;
          while(groupRows().some(g=>g.name===title))title=base+' ('+(i++)+')';
          name.value=title
        }
        submit.disabled=!mode||waiting;
        submit.querySelector('span').textContent=editing?'保存':'创建虚拟机组'
      }
      async function start(){
        if(waiting||submit.disabled)return;
        const value=name.value.trim();
        if(!value){note.textContent='请输入虚拟机组名称';if(editing)activate(0);name.focus();return}
        if(groupRows().some(g=>g.id!==editing?.id&&g.name===value)){
          note.textContent='该名称已使用，请给新组换个名称。';if(editing)activate(0);name.focus();name.select();return
        }
        const id=e?.id||carIDs.id6;
        const group={id:editing?.id||crypto.randomUUID(),name:value,env:id,mode,kind,coding:editor.changes,values:mode==='host'?{}:editor.values,
          chassis:fOnly(e)?'F':editing?.chassis||live?.chassis||(id===carIDs.g5?'G':'F'),
          theme:fOnly(e)?'standard':editing?.theme||live?.theme||(id===carIDs.g5?'m':'standard')};
        waiting=true;d.inert=true;
        try{
          await writeGroups([group,...groups.filter(g=>g.id!==group.id)]);
          d.close();returnHome();
        }catch(err){note.textContent=err.message}finally{waiting=false;d.inert=false}
      }
      d.addEventListener('cancel',ev=>{if(waiting)ev.preventDefault()});
      paint();d.showModal()
    }
    function showDialog(title,cls){
      const d=dialog=el153('dialog','simpleDialog '+cls);d.setAttribute('aria-label',title);
      const close=button153('关闭','close',()=>d.close(),'btn');close.setAttribute('aria-label','关闭');
      d.append(div153('dialogHeading',el153('h2','',title),close));
      d.onclick=ev=>{if(ev.target===d)d.close()};
      d.addEventListener('close',()=>{d.remove();if(dialog===d)dialog=null},{once:true});
      document.body.append(d);return d
    }
    function manage(){
      const card=current();if(!card)return;
      const d=showDialog(card.querySelector('h3').textContent,'manageDialog');
      const meta=card.querySelector('.kv').cloneNode(true);meta.hidden=false;d.append(meta);
      const boot=card.querySelector('.env-boot');
      const actions=div153('manageActions');
      for(const orig of [...card.querySelectorAll('.env-actions > *')].slice(1)){
        const action=orig.cloneNode(true);
        action.onclick=e=>{e.preventDefault();d.close();orig.click()};
        actions.append(action)
      }
      if(boot){
        const copy=boot.cloneNode(true);
        const native=boot.querySelector('input'),cb=copy.querySelector('input');
        if(cb&&native){cb.checked=native.checked;cb.onchange=()=>{d.close();native.click()}}
        copy.querySelectorAll('button').forEach((b,i)=>{
          if(!i&&(IDE.state.running||IDE.state.running_envs?.length||IDE.state.pair?.mode==='cluster'))b.disabled=true;
          b.onclick=()=>{d.close();boot.querySelectorAll('button')[i].click()}
        });
        d.append(copy)
      }
      if(actions.childElementCount)d.append(actions);d.showModal()
    }
    return ()=>{stateOff?.();document.querySelector('.vmNavNew')?.classList.remove('selected');home?.removeEventListener('click',returnHome);mo.disconnect();dialog?.close()}
  }
  header153();
  if(!document.querySelector('.singleShell'))installShell(document.getElementById('view'));wrap153('catalog',libraryView);
  IDE.views.envs=IDE.views.catalog;

  function run153(host,eid){
    eid=eid||IDE.state.running;
    const page=one153(host,'.run-page');if(!page)return;
    if(eid==='e60-ccc')page.classList.add('cccNative');
    if(!page.classList.contains('pair-single')){
      page.classList.add('stockRun');
      const profile=page.querySelector('.k6-bar .dl-profile');
      const theme=profile?.querySelector('[data-theme]')?.closest('.dl-group');
      if(theme){
        const more=button153('高级',null,()=>{
          theme.hidden=!theme.hidden;
          more.setAttribute('aria-expanded',String(!theme.hidden));
        },'bmMore');
        more.setAttribute('aria-expanded','false');theme.hidden=true;theme.before(more);
      }
      // CIC nests both the ignition keys and PDC in the display card.
      // Keep the original nodes and event handlers as the display moves into the dock.
      const cic=page.querySelector('.display-card > .cicbar157');
      const parking=page.querySelector('.display-card > details.pdc157')||cic?.querySelector(':scope > details.pdc157');
      const controls=page.querySelector('.run-left > .ctrl-card');
      if(parking && controls){
        const row=div153('driveTools');
        controls.before(row);
        row.append(controls,cic||parking);
        if(cic){
          page.classList.add('bmwCic');
          // The firmware UI looks up details and updates all of its own buttons on every tick.
          const keys=div153('bmwCicKeys');
          keys.append(...cic.querySelectorAll(':scope > div'));
          cic.prepend(keys);
          cic.querySelector('.quick').setAttribute('aria-label','车内功能');
        }
        const dock=page.querySelector('.k6-dock'),bar=page.querySelector('.k6-bar');
        if(dock && bar){
          let expanded=false;
          const fit=()=>{
            const height=Math.floor(innerHeight-dock.getBoundingClientRect().bottom-21);
            page.style.setProperty('--toolsHeight',Math.max(320,height)+'px');
            if(!expanded && bar.classList.contains('dl-ready') && innerWidth>=1600 && height>=460){
              for(const box of [page.querySelector('.k6-chassis .dl-extra'),parking.querySelector('.p-edit')])if(box)box.open=true;
              expanded=true;
            }
          };
          const size=new ResizeObserver(fit);
          size.observe(dock);size.observe(bar);
          window.addEventListener('resize',fit);
          return ()=>{size.disconnect();window.removeEventListener('resize',fit)}
        }
      }
      return;
    }
    const solo=page.classList.contains('pair-single');
    if(!solo&&!Object.values(carIDs).includes(eid))return;
    const q=sel=>page.querySelector(sel);
    const bar=q('.run-bar'),dock=q('.k6-dock'),meter=q('.k6-chassis'),top=q('.k6-bar'),switcher=q('.k6-switch');
    const grid=q('.run-grid'),ctrl=q('.ctrl-card'),media=q('.display-card'),tabs=q('.tabs-card'),stack=q('.run-left');
    if(!bar||(!solo&&!(stack&&ctrl&&media&&tabs)))return;
    const controller=new AbortController(),signal=controller.signal;
    page.classList.add('cockpit153');
    const head=div153('session153'),settings=div153('options153'),slot=document.createComment('normal session header');
    const topLinks=div153('links153');
    const model=el153('strong','model153'),barEnv=bar.querySelector('.rb-env');
    const tag=el153('span','trim153');
    if(!solo&&barEnv){barEnv.before(model);barEnv.after(tag)}
    const config=button153('底盘与仪表','tools',()=>unfold(settings.hidden),'config153');
    const configHead=div153('section153',el153('b','','当前配置'),topLinks,button153('收起','close',()=>unfold(false)));
    function unfold(flag){
      settings.hidden=!flag;config.setAttribute('aria-expanded',String(flag));
      if(flag)settings.querySelector('select')?.focus({preventScroll:true})
    }
    settings.id='settings153';config.setAttribute('aria-controls','settings153');
    bar.before(slot,head,settings);head.append(bar);
    const stop=bar.querySelector('button.danger-o,button.danger,button[data-action=stop-meter]');

    if(top||topLinks.childElementCount){
      if(stop)stop.before(config);else bar.append(config);
      settings.append(configHead);if(top)settings.append(top);unfold(false)
    }else settings.hidden=true;
    function updateName(){
      if(!barEnv||solo)return;
      const key=eid==='bmw-cic-high'?(document.documentElement.dataset.cic161||liveKey153()):lab153?liveKey153():'',name=({f02:'CIC · BMW F02',ee82b:'CIC · ActiveE E82E 2013',ee82:'CIC · ActiveE E82E 2010',rr04:'CIC · Rolls-Royce'}[key]||label153[key]||barEnv.querySelector('span')?.textContent||barEnv.textContent||eid);
      if(model.textContent!==name)model.textContent=name;
      const desc=barEnv.querySelector('.muted')?.textContent||'';
      if(tag.textContent!==desc)tag.textContent=desc;
      model.title=[name,desc].filter(Boolean).join(' · ')
    }
    document.addEventListener('cic-model161',updateName,{signal});
    updateName();
    const moName=new MutationObserver(updateName);
    if(barEnv&&!solo){moName.observe(barEnv,{childList:true,subtree:true,characterData:true});moName.observe(document.documentElement,{attributes:true,attributeFilter:['data-profile153']})}
    if(lab153)document.documentElement.removeAttribute('data-profile153');
    if(lab153&&!solo){
      fetch('/perf61/status',{cache:'no-store',signal}).then(r=>r.json()).then(d=>{
        if(!signal.aborted&&d.eid===eid)document.documentElement.dataset.profile153=d.profile||({'nbt-evo-id4-full-lab':'id4','bmw-cic-high':'cic','e60-ccc':'ccc','better-nbt-f30':'id6','better-nbt-g30':'g5','x5-f15-id5':'f5'}[eid]||'')
      }).catch(()=>{})
    }
    // Run in one work area. Keep the factory controls, their individual states and handlers.
    const buttons=(el,s)=>el?all153(el,s):[];
    const ctl=(title,fn,cls='')=>button153(title,null,fn,cls);
    const meterNav=meter?.querySelector('.k6-tabs'),tabNav=tabs?.querySelector('.tabbar');
    const panels=buttons(meterNav,'button[data-panel]'),tools=buttons(tabNav,'button[data-tab]');
    const pairedTop=top?.querySelector('.k6-connect');
    const expand=buttons(top,'button').find(n=>/^(收起控制|仪表控制)$/.test(n.textContent));
    const range=div153('ops178'),lines=div153('toolbox178'),tbar=div153('native178');
    const avNav=div153('avNav178'),screens=div153('single178'),body=div153('live178'),inside=div153('natural178');
    const rootCtl=solo?div153('run-left'):stack;
    const outer=solo?div153('run-grid solo178'):grid;
    if(solo){meter.before(outer);outer.append(rootCtl)}
    outer.classList.add('deck153');page.classList.add('opsPage178');
    const bezel=q('.bmw-bezel');
    if(!solo){
      const pad=Array.from(media.childNodes).find(x=>x.nodeType===8&&x.nodeValue==='original head unit position');
      if(pad)screens.append(pad);
      if(bezel&&media.contains(bezel))screens.append(bezel);
      grid.before(screens);grid.append(ctrl)
    }
    // Offer real actions on a bookmarked, stopped host without replacing a running instance.
    if(!solo&&screens){
      const gen=generation(eid),known=IDE.envById(eid);
      const banner=div153('launch182'),msg=el153('span','',known?.name||eid);
      const key=el153('select');key.setAttribute('aria-label','启动时搭配的仪表');
      for(const [k,v]of compatibleBoards(known)){const opt=el153('option','',v);opt.value=k;key.append(opt)}
      const pick=choiceFor(IDE.state.pair);
      key.value=eid===carIDs.g5?'g30-high':pick.kind||'6wb';
      let pending=false;
      async function start182(mode){
        if(pending||!stop.hidden)return;
        const prior=IDE.state.pair;
        if(!prior||prior.mode!=='off'){IDE.go('ambientes');return}
        pending=true;msg.textContent='正在启动…';
        for(const n of buttons(banner,'button,select'))n.disabled=true;
        try{
          if(gen){
            const v={generation:gen==='g5'?'id5':gen,mode,kind:key.value,chassis:eid===carIDs.g5?'G':'F',theme:key.value==='m5'?'m':'standard'};
            const next=await updatePair(prior,'start',encodeChoice(v));
            if(!signal.aborted)showPair(next)
          }else{
            await IDE.post('/api/env/'+encodeURIComponent(eid)+'/start',{});await IDE.refreshState();
            if(!signal.aborted)IDE.go('execucao/'+encodeURIComponent(eid))
          }
        }catch(e){msg.textContent=e.message||'车机启动失败'}
        finally{pending=false;for(const n of buttons(banner,'button,select'))n.disabled=false}
      }
      banner.append(msg);
      if(gen)banner.append(key,ctl('启动双屏',()=>start182('both')));
      banner.append(ctl('仅启动中控',()=>start182('host')));
      const change=el153('a','','其它配置');change.href='#/ambientes';banner.append(change);
      screens.before(banner);banner.hidden=true;
      const sync=()=>{
        banner.hidden=!(stop?.hidden&&known);page.classList.toggle('off182',!banner.hidden);
        if(!banner.hidden&&!pending&&IDE.state.pair?.mode&&IDE.state.pair.mode!=='off')msg.textContent='已有实例在运行，选择配置后切换'
      };
      const watch=new MutationObserver(sync);if(stop)watch.observe(stop,{attributes:true,attributeFilter:['hidden']});
      signal.addEventListener('abort',()=>watch.disconnect(),{once:true});sync();
    }


    const mid=div153('center179 run-left'),rightBox=div153('ops178'),rightTop=div153('toolbox178');
    const paneR=div153('live178'),contentR=div153('natural178');
    if(meterNav){meterNav.classList.add('direct178');meterNav.setAttribute('aria-label','仪表与车辆');lines.append(meterNav)}
    if(tabNav){tabNav.classList.add('direct178');tabNav.setAttribute('aria-label','中控工具');tbar.append(tabNav)}
    if(!solo){
      rightTop.append(avNav,tbar);contentR.append(media,tabs);paneR.append(contentR);
      rightBox.append(rightTop,paneR);mid.append(rightBox);grid.insertBefore(mid,ctrl);
    }
    const info=dock?.querySelector('.dl-strip'),meterStats=div153('stats178');
    const pinned=div153('pinned179'),board=div153('board179');
    if(meter){
      meter.classList.add('dashboard179');
      const sheets=buttons(meter,':scope > .k6-sheet');
      inside.append(...sheets);
      if(info){meterStats.append(info);inside.append(meterStats)}
      body.append(inside);range.append(pinned,lines,body);meter.append(range);rootCtl.append(meter);
    }
    const navTitles={drive:'行驶',display:'仪表设置',wheel:'方向盘',power:'动力电量',body:'车身灯光',seats:'安全带·温度',assist:'巡航辅助',eco:'里程油耗',sound:'音频 FM',pdc:'倒车雷达',bus:'CAN 诊断'};
    const toolTitles={cicVehicle145:eid==='bmw-cic-high'?'车辆':'泊车设置',carplayVM:'CarPlay',logs:'日志',hud113:'抬头显示',gps:'GPS',v850:'V850',can:'CAN'};
    const label=(b,x)=>{if(!x)return;const title=b.textContent.trim();b.title=title;b.setAttribute('aria-label',title);b.textContent=x};
    for(const b of panels){
      label(b,navTitles[b.dataset.panel]);
      if(b.dataset.panel==='seats'){
        b.title='座椅与安全带、左右温度';
        b.setAttribute('aria-description','可调节主驾和副驾温度')
      }
    }
    for(const b of tools)label(b,toolTitles[b.dataset.tab]);
    for(const b of buttons(bar,'a.btn')){
      if(b.getAttribute('href')?.startsWith('#/estatisticas'))label(b,'性能');
      if(b.getAttribute('href')?.startsWith('#/coding'))label(b,'编码')
    }
    const drive=inside.querySelector('.k6-sheet[data-sheet=drive]'),extra=drive?.querySelector('.dl-extra');
    const extraRows=buttons(extra,'.dl-subgrid > .k6-row');
    if(extra&&drive){
      extra.open=true;
      for(const row of extraRows)row.classList.add('assistRow178');
      for(const n of buttons(drive,'.k6-key')){
        const name=n.textContent,el=n.parentElement;el.dataset.item178=name;
        if(['双屏电源','仪表电源','启动与复位'].includes(name))el.classList.add('powerRow178');
      }
    }
    if(drive){
      // A native details element has its own content box. Let the original rows take
      // part in the same two-column grid as the rest of the driving controls.
      if(extra){
        const sub=extra.querySelector('.dl-subgrid');
        if(sub)extra.before(...Array.from(sub.children));
        extra.hidden=true
      }
      const fixed=['点火开关','挡位','车速','转速','驾驶模式','顺序换挡'];
      for(const name of fixed){
        const r=buttons(drive,'.k6-row').find(x=>x.dataset.item178===name);
        if(r)pinned.append(r)
      }
      for(const n of buttons(drive,'.dl-feedback,.k6-hint'))meterStats.append(n);
      const onAll=buttons(drive,'.k6-row').find(x=>x.dataset.item178==='快捷操作');
      if(onAll)drive.prepend(onAll);
    }
    for(const row of buttons(inside,'.k6-sheet:not([data-sheet=drive])>.k6-row')){
      const label=row.querySelector(':scope>.k6-key')?.textContent;
      if(label)row.dataset.item236=label;
    }
    const avSlots=new Map();
    if(pinned.firstChild){
      const acc=buttons(pinned.firstChild,'button').find(b=>b.textContent==='附件');
      if(acc){acc.title='ACC · 附件档，收音机待机';acc.textContent='ACC'}
    }
    let id='',leftId='',paired=null,wanted='',raf=0,autoRear188=false;
    function rearSpace188(show){
      if(show===autoRear188)return;
      if(show&&(!paired||solo||outer.dataset.wide179||!page.classList.contains('expanded179')))return;
      if(!show&&outer.dataset.wide179!=='host'){autoRear188=false;return}
      const bar=widg.find(w=>w.scope==='host');
      if(!bar)return;
      bar.widen.click();autoRear188=show;
    }
    const stats=info?ctl('回读',()=>{leftId='telemetry';page.dataset.left179='stats';body.scrollTop=0;meterNav.classList.add('quiet178');stats.setAttribute('aria-pressed','true');resizeLater()}):null;
    if(stats){stats.title='联动数据和仪表信号回读';meterNav.append(stats)}
    const activeMeter=()=>panels.find(n=>n.getAttribute('aria-pressed')==='true')||panels[0];
    const currentTool=()=>tools.find(n=>n.classList.contains('on'))||tools[0];
    const serverPanel=()=>media?.querySelector('.id4-audio');
    function useMeter(b,viaClick=false){
      if(!paired){unfold(true);return}
      if(!b)return;
      if(meter.hidden&&expand&&!expand.hidden)expand.click();
      if(meter.hidden){unfold(true);return}
      if(!viaClick&&b.getAttribute('aria-pressed')!=='true'){b.click();return}
      if(leftId!==b.dataset.panel)body.scrollTop=0;
      leftId=b.dataset.panel;page.dataset.left179='meter';meterNav.classList.remove('quiet178');
      stats?.setAttribute('aria-pressed','false');resizeLater()
    }
    function useTool(b,viaClick=false){
      if(!b)return;
      if(!viaClick&&!b.classList.contains('on')){b.click();return}
      const k=b.dataset.tab;if(id!==k)paneR.scrollTop=0;
      rearSpace188(false);id=k;page.dataset.area='tools';tabNav.classList.remove('quiet178');
      for(const b of avSlots.values())b.setAttribute('aria-pressed','false');
      serverPanel()?.av178?.show('compact');resizeLater()
    }
    function useAV(key){
      if(!avSlots.has(key)&&!(key==='air'&&serverPanel()&&!serverPanel().av178))key=avSlots.keys().next().value;
      if(!key)return useTool(currentTool());
      if(id!==key)paneR.scrollTop=0;
      if(id!==key)rearSpace188(key==='rear');
      wanted=key;id=key;page.dataset.area=key==='quick'?'quick':'av';tabNav?.classList.add('quiet178');
      for(const [k,b]of avSlots)b.setAttribute('aria-pressed',String(k===key));
      if(key==='park5'){
        const box=media.querySelector(':scope > details');if(box)box.open=true
      }else if(key!=='console'){
        const api=serverPanel()?.av178;
        if(api)api.show(key==='quick'?'compact':key)
      }
      resizeLater()
    }
    function addAV(k,name,caption){
      if(avSlots.has(k))return;
      const b=ctl(name,()=>useAV(k));b.dataset.media=k;
      b.title=caption||name;b.setAttribute('aria-label',caption||name);avSlots.set(k,b);avNav.append(b)
    }
    // These are the exact same physical inputs and vehicle settings used by the individual pages.
    const fast181=div153('fast181'),hot181=div153('hot181'),dirs181=div153('dir181'),car181=div153('car181');
    const pins181=new Map();let parkSource181=null,parkWatch181;
    function driveKey181(code,label){
      const key=ctrl.querySelector('[data-code="'+code+'"]');if(!key)return;
      let down=false;
      const btn=ctl(label,e=>{if(e.detail===0){ctrl.hw181?.(code,true);ctrl.hw181?.(code,false)}});
      btn.setAttribute('aria-label','快捷 · '+label);btn.dataset.shortcut=String(code);
      const release=()=>{if(!down)return;down=false;ctrl.hw181?.(code,false);btn.classList.remove('held178')};
      btn.addEventListener('pointerdown',e=>{
        if(!e.isPrimary||e.button!==0||down)return;
        e.preventDefault();btn.setPointerCapture(e.pointerId);down=true;btn.classList.add('held178');ctrl.hw181?.(code,true)
      });
      for(const type of ['pointerup','pointercancel','lostpointercapture'])btn.addEventListener(type,release);
      window.addEventListener('blur',release,{signal});signal.addEventListener('abort',release,{once:true});
      hot181.append(btn)
    }
    if(!solo){
      for(const [c,name]of [[1,'主菜单'],[2,'返回'],[3,'选项'],[4,'媒体'],[6,'电话'],[17,'地图'],[5,eid==='x5-f15-id5'||eid==='bmw-cic-high'?'收音机':'地图'],[7,'导航']])driveKey181(c,name);
      for(const [k,text]of [['left','← 左'],['up','↑ 上'],['down','↓ 下'],['right','右 →']]){
        const key=ctl(text,()=>ctrl.tilt181?.(k));key.setAttribute('aria-label','拨动 · '+text);dirs181.append(key)
      }
      fast181.append(hot181,dirs181,car181);contentR.insertBefore(fast181,tabs);
      for(const [k,title]of [['pdc','PDC'],['reverse','挂入 R 挡'],['brake','驻车制动'],['bc','BC 键'],
         ['leftTurn','左转灯'],['rightTurn','右转灯'],['hazard','双闪'],['flash','闪灯'],
         ['beam','近光灯'],['highBeam','远光灯'],['welcome','迎宾'],['lamp','灯光自检'],
         ['door','主驾门'],['trunk','后备厢'],['close','关全车门'],['belt','主驾安全带'],
         ['rearLeft','左后门'],['rearRight','右后门'],['hood','引擎盖']]){
        if(!meter&&!['pdc','reverse'].includes(k))continue;
        const b=ctl(title,()=>{
          if(k==='pdc'||k==='reverse'){
            const n=parkSource181?.[k==='pdc'?'power':'reverse'];
            if(n&&!n.disabled)n.click()
          }else if(paired&&meter?.controls181?.[k])meter.controls181[k]()
        });
        b.setAttribute('aria-label','常用 · '+title);b.hidden=true;
        if(['rearLeft','rearRight','hood'].includes(k))b.dataset.moreDoor='1';
        car181.append(b);pins181.set(k,b)
      }
      if(meter)meter.update181=v=>{
        const flags={rearLeft:v.door_rl,rearRight:v.door_rr,hood:v.hood,leftTurn:v.turn_signal==='left',rightTurn:v.turn_signal==='right',hazard:v.turn_signal==='hazard',beam:v.headlight==='low',highBeam:v.headlight==='high',trunk:v.trunk,door:v.door_fl,belt:v.belt_fl,brake:v.brake};
        for(const [k,on] of Object.entries(flags)){
          const b=pins181.get(k);if(b&&b.getAttribute('aria-pressed')!==String(!!on))b.setAttribute('aria-pressed',String(!!on))
        }
      };
    }
    function refreshKeys181(){
      if(!ctrl)return;
      const park=serverPanel()?.av178?.park||Array.from(media.querySelectorAll('details')).find(d=>d.park181)?.park181;
      for(const [k,b]of pins181){
        const needed=k==='pdc'||k==='reverse'?!!park:!!(paired&&meter?.controls181?.[k]);
        if(b.hidden===needed)b.hidden=!needed
      }
      if(park===parkSource181)return;
      parkSource181=park;parkWatch181?.disconnect();if(!park)return;
      const sync=()=>{
        for(const [k,n]of [['pdc',park.power],['reverse',park.reverse]]){
          const b=pins181.get(k);if(!b||!n)continue;
          const label=n.textContent.trim();
          if(b.querySelector('span').textContent!==label)b.querySelector('span').textContent=label;
          b.disabled=n.disabled;b.setAttribute('aria-label','常用 · '+label);
        }
      };
      parkWatch181=new MutationObserver(sync);sync();
      for(const n of [park.power,park.reverse])if(n)parkWatch181.observe(n,{childList:true,subtree:true,attributes:true,attributeFilter:['disabled']})
    }
    signal.addEventListener('abort',()=>parkWatch181?.disconnect(),{once:true});


    function buildAV(){
      if(!media)return;
      const panel=serverPanel(),api=panel?.av178;
      if(api&&avNav.dataset.bound!=='1'){
        avNav.replaceChildren();avSlots.clear();addAV('quick','常用','常用操作');
        const labels={music:'媒体库',keys:'电源',air:'空调',phone:'手机',drivers:'驾驶员',manual:'手册',park:'泊车',maps:'地图',rear:'后排',eco4:'节能',aux:'主机'};
        for(const [k,title]of api.choices)addAV(k,labels[k]||title,title);
        avNav.dataset.bound='1';
        if(['quick','av'].includes(page.dataset.area))useAV(wanted);else if(page.dataset.area==='tools')api.show('compact')
      }else if(!api&&!avSlots.size){
        addAV('quick','常用','常用操作');
        if(panel)addAV('music','媒体库','媒体与音量');
        else if(media.querySelector(':scope > details')&&['x5-f15-id5','better-nbt-g30'].includes(eid))addAV('park5','泊车场景');
        else if(Array.from(media.children).some(x=>!x.matches('.card-title,.bmw-bezel,style,script')))addAV('console','车机控制')
      }
      avNav.hidden=!avSlots.size;refreshKeys181();
    }
    function refresh(){
      const on=!!dock&&!dock.hidden,was=paired;paired=on;
      page.classList.toggle('paired153',on);screens.hidden=on;
      if(meterNav)meterNav.hidden=!on;
      if(stats)stats.hidden=!on;
      if(switcher){
        const inDock=!on||dock.classList.contains('k6-zoom');
        if(inDock&&switcher.parentNode!==dock)dock.prepend(switcher);
        if(!inDock&&switcher.parentNode!==bar)bar.insertBefore(switcher,bar.querySelector('.spacer')||null);
      }
      if(on!==was){
        if(on&&!meter.hidden)useMeter(activeMeter());
        if(!solo&&!page.dataset.area)useAV(wanted||'quick');
      }
      page.classList.toggle('expanded179',!!(on&&meter&&!meter.hidden));
      if(on&&!meter.hidden&&!page.dataset.left179)useMeter(activeMeter());
      if(!solo)rootCtl.hidden=!on||meter.hidden;
      refreshKeys181();
      // A brief disconnection or a profile refresh must not take focus from either
      // display. Keep pending selections and the original error details in the panel.
      const problem=top?.querySelector('.k6-error:not([hidden])')?.textContent.trim()||'';
      const unsaved=!!(top?.classList.contains('dl-dirty')||top?.querySelector('.dl-dirty'));
      config.classList.toggle('warn187',!!problem||unsaved);
      config.title=problem||(unsaved?'底盘与仪表有未应用的设置':'选择底盘、主题和联动仪表');
      resizeLater()
    }
    for(const b of panels)b.addEventListener('click',()=>useMeter(b,true),{signal});
    for(const b of tools)b.addEventListener('click',()=>useTool(b,true),{signal});
    if(switcher)for(const b of buttons(switcher,'.dl-short'))b.addEventListener('click',()=>useMeter(activeMeter()),{signal});
    if(media){
      media.addEventListener('media178',buildAV,{signal});
      media.addEventListener('open178',e=>useAV(e.detail),{signal})
    }
    if(expand)expand.addEventListener('click',()=>{if(!meter.hidden&&paired)useMeter(activeMeter())},{signal});
    const layoutWatch=new MutationObserver(()=>{buildAV();refresh()});
    if(dock)layoutWatch.observe(dock,{attributes:true,attributeFilter:['hidden','class']});
    if(meter)layoutWatch.observe(meter,{attributes:true,attributeFilter:['hidden']});
    if(media)layoutWatch.observe(media,{childList:true});
    if(top){layoutWatch.observe(top,{attributes:true,attributeFilter:['class']});const info=top.querySelector('.k6-info');if(info)layoutWatch.observe(info,{attributes:true,attributeFilter:['class']})}
    if(top)document.addEventListener('pointerdown',e=>{if(!settings.hidden&&!settings.contains(e.target)&&!config.contains(e.target)&&!top.querySelector('.dl-dirty'))unfold(false)},{signal,capture:true});
    document.addEventListener('keydown',e=>{
      if(e.key==='Escape'&&!settings.hidden){unfold(false);config.focus();return}
      if(['PageUp','PageDown'].includes(e.key)&&!e.target.closest('input,select,textarea,dialog,[contenteditable=true]')){
        const panel=widg.find(p=>p.root.contains(e.target))||widg.find(p=>!p.el.hidden);
        if(panel&&!panel.el.hidden){e.preventDefault();panel.turn(e.key==='PageDown'?1:-1)}
      }
    },{signal});
    const rightTabs=new Map();
    if(ctrl){
      const ctlHead=ctrl.querySelector('.card-title'),help=ctrl.querySelector('.ctrl-side'),pad=ctrl.querySelector('.zbe113');
      if(ctlHead&&help){
        const tip=help.querySelector('.kbd-tip');
        if(tip&&tip.parentNode!==help)help.append(tip);
        for(const d of buttons(help,'details'))if(!d.querySelector('button,input,select'))d.hidden=true;
        function player(key){
          ctrl.dataset.hand=key;
          for(const [k,b]of rightTabs)b.setAttribute('aria-pressed',String(k===key));
        }
        ctlHead.replaceChildren();
        for(const [k,label,ok] of [['rotor','旋钮',true],['pad','触控板',pad],['help','键盘',tip]]){
          if(!ok)continue;
          const b=ctl(label,()=>player(k));ctlHead.append(b);rightTabs.set(k,b)
        }
        player('rotor');
        if(pad){
          const note=div153('touchOff178',el153('span','','手写板将在车机启用触控时显示'));
          help.append(note)
        }
        const move=div153('arrows178');
        const turnKey=(n,name)=>{
          const btn=ctl(name,ev=>{if(!ev.detail)ctrl.step178?.(n)});
          let timer=0,tid=0;
          const end=()=>{clearTimeout(timer);clearInterval(tid);btn.classList.remove('held178')};
          btn.addEventListener('pointerdown',e=>{
            if(e.button!==0||!e.isPrimary)return;
            e.preventDefault();btn.setPointerCapture(e.pointerId);end();btn.classList.add('held178');
            ctrl.step178?.(n);timer=setTimeout(()=>{tid=setInterval(()=>ctrl.step178?.(n),112)},390);
          });
          for(const type of ['pointercancel','lostpointercapture','pointerup'])btn.addEventListener(type,end);
          signal.addEventListener('abort',end,{once:true});window.addEventListener('blur',end,{signal});return btn
        };
        let held=false;
        const enter=ctl('确认',e=>{if(e.detail===0){ctrl.enter178?.(true);ctrl.enter178?.(false)}});
        const release=()=>{if(held)ctrl.enter178?.(false);held=false;enter.classList.remove('held178')};
        enter.addEventListener('pointerdown',e=>{
          if(e.button!==0||!e.isPrimary)return;
          e.preventDefault();enter.setPointerCapture(e.pointerId);held=true;enter.classList.add('held178');ctrl.enter178?.(true)
        });
        for(const type of ['pointercancel','lostpointercapture','pointerup'])enter.addEventListener(type,release);
        window.addEventListener('blur',release,{signal});signal.addEventListener('abort',release,{once:true});
        move.append(turnKey(-1,'↶ 左转'),enter,turnKey(1,'右转 ↷'));ctrl.append(move);
      }
    }
    const widg=[];
    function pager(parent,surface,content,name){
      const pages=div153('pageBtns178'),index=el153('span','','1/1');
      const back=ctl('上页',()=>turn(-1)),next=ctl('下页',()=>turn(1));
      back.setAttribute('aria-label',name+'上页');next.setAttribute('aria-label',name+'下页');
      const scope=parent===mid?'host':'meter';
      const widen=ctl('加宽',()=>{
        autoRear188=false;
        const large=outer.dataset.wide179===scope;
        if(large)delete outer.dataset.wide179;else outer.dataset.wide179=scope;
        widen.querySelector('span').textContent=large?'加宽':'恢复并排';
        surface.scrollTop=0;resizeLater()
      });
      widen.setAttribute('aria-label',name+'操作区切换宽度');
      pages.append(widen,back,index,next);pages.hidden=true;
      parent.append(pages);
      let stops=[0];
      function turn(delta){
        const t=surface.scrollTop;
        const y=delta>0?stops.find(v=>v>t+1):[...stops].reverse().find(v=>v<t-1);
        if(y!==undefined)surface.scrollTop=y;paint()
      }
      function paint(){
        const t=surface.scrollTop,limit=surface.scrollHeight-surface.clientHeight;
        const here=stops.reduce((m,v,j)=>Math.abs(t-v)<Math.abs(t-stops[m])?j:m,0);
        back.disabled=t<1;next.disabled=limit-t<1;
        index.textContent=(here+1)+'/'+stops.length;
        pages.hidden=stops.length===1&&outer.dataset.wide179!==scope;
        for(const b of [back,next,index])b.hidden=stops.length===1;
        widen.hidden=!page.classList.contains('expanded179')||solo;
      }
      function update(){
        const h=surface.clientHeight,limit=surface.scrollHeight-h;
        const allowance=pages.hidden?0:pages.offsetHeight;
        stops=[0];
        if(h>32&&limit>(outer.dataset.wide179===scope?3:allowance+3)){
          const step=Math.max(30,h-35);
          const count=Math.ceil(limit/step);
          for(let i=1;i<=count;i++)stops.push(Math.min(limit,i*step))
        }
        paint()
      }
      const observer=new ResizeObserver(resizeLater);
      observer.observe(surface);observer.observe(content);
      surface.addEventListener('scroll',paint,{signal,passive:true});
      widg.push({root:parent,el:pages,update,turn,observer,widen,scope})
    }
    function reflow(){
      raf=0;if(!page.isConnected||signal.aborted)return;
      if(!solo&&meter&&page.dataset.area==='quick'&&pins181.has('rearLeft')&&paneR.clientHeight>0){
        const base=pins181.get('belt'),first=pins181.get('door');
        if(base&&!base.hidden&&first&&!first.hidden){
          const v=paneR.getBoundingClientRect(),rect=base.getBoundingClientRect();
          // Use the first four vehicle rows to measure spare height, independent of the extra row.
          const gap=parseFloat(getComputedStyle(car181).rowGap)||0;
          const inset=Math.ceil(parseFloat(getComputedStyle(fast181).paddingBottom)||0)+2;
          const space=v.bottom-(rect.bottom+paneR.scrollTop)-inset;
          car181.classList.toggle('doors234',space>=rect.height+gap&&rect.height>0)
        }
      }
      for(const w of widg)w.update()
    }
    function resizeLater(){if(!raf)raf=requestAnimationFrame(reflow)}
    if(meter)pager(rootCtl,body,inside,'仪表');
    if(!solo)pager(mid,paneR,contentR,'车机');
    document.addEventListener('keydown',e=>{
      if(e.key==='Escape'&&outer.dataset.wide179&&!document.querySelector('dialog[open]')){
        widg.find(w=>w.scope===outer.dataset.wide179)?.widen.click()
      }
    },{signal});
    window.addEventListener('resize',resizeLater,{signal});
    const selectWatch=new MutationObserver(records=>{
      for(const r of records){
        const b=r.target;if(b.getAttribute(r.attributeName)!=='true'||r.oldValue==='true')continue;
        if(b.dataset.panel&&paired)useMeter(b,true);
        if(b.dataset.tab)useTool(b,true)
      }
    });
    for(const n of [meterNav,tabNav])if(n)selectWatch.observe(n,{subtree:true,attributes:true,attributeOldValue:true,attributeFilter:['aria-pressed','aria-selected']});
    const search178=()=>{
      const out=[];
      if(paired)for(const b of panels){
        const key=b.dataset.panel,title=b.title;
        out.push([title,'仪表与车辆',()=>useMeter(b)]);
        const sheet=buttons(meter,'.k6-sheet').find(n=>n.dataset.sheet===key);
        if(!sheet)continue;
        const seen=new Set();
        for(const n of [...buttons(sheet,'.k6-key,summary,button'),...(key==='drive'?buttons(pinned,'.k6-key,button'):[])]){
          if(n.closest('[data-electric181][hidden]'))continue;
          const name=n.textContent.trim();
          if(!name||seen.has(name)||name.length>70)continue;seen.add(name);
          out.push([name,title,()=>{
            useMeter(b);for(let a=n;a&&a!==sheet;a=a.parentElement)if(a.tagName==='DETAILS')a.open=true;
            requestAnimationFrame(()=>focus153(n.matches('button,summary')?n:n.parentElement.querySelector('button,input,select')||n))
          }])
        }
      }
      for(const b of tools)out.push([b.title||b.textContent,'中控工具',()=>useTool(b)]);
      for(const [k,b] of avSlots)out.push([b.title||b.textContent,'车机与媒体',()=>useAV(k)]);
      for(const [k,b] of rightTabs)out.push([b.textContent,'iDrive',()=>b.click()]);
      if(config.isConnected)out.push(['底盘与仪表配置','当前主机',()=>unfold(true)]);
      return out
    };
    // A narrow client keeps both banks of direct controls. Only the working sheet changes.
    const narrow255=matchMedia('(max-width:980px), (max-height:549px)');
    if(!solo){
      const choose255=(part,reset=false)=>{
        if(!narrow255.matches)return;
        const v=part==='meter'&&!rootCtl.hidden?'meter':'host';
        if(outer.dataset.sheet255!==v||reset){
          outer.dataset.sheet255=v;
          if(reset)(v==='host'?paneR:body).scrollTop=0
        }
        outer.removeAttribute('data-hand255');
        resizeLater()
      };
      const link255=()=>{
        const small=narrow255.matches;
        if(small){
          if(meter&&pinned.parentElement===range)inside.prepend(pinned);
          choose255('host')
        }else{
          if(meter&&pinned.parentElement===inside)range.prepend(pinned);
          delete outer.dataset.sheet255;delete outer.dataset.hand255
        }
        resizeLater()
      };
      narrow255.addEventListener('change',link255,{signal});
      lines.addEventListener('click',e=>{if(e.target.closest('button'))choose255('meter',true)},{signal});
      rightTop.addEventListener('click',e=>{if(e.target.closest('button'))choose255('host',true)},{signal});
      ctrl.querySelector(':scope>.card-title')?.addEventListener('click',e=>{
        if(!narrow255.matches||!e.target.closest('button'))return;
        const k=ctrl.dataset.hand;
        if(outer.dataset.hand255===k)delete outer.dataset.hand255;
        else outer.dataset.hand255=k;
        resizeLater()
      },{signal});
      document.addEventListener('keydown',e=>{
        if(e.key==='Escape'&&outer.dataset.hand255){delete outer.dataset.hand255;resizeLater()}
      },{signal});
      lines.addEventListener('focusin',()=>choose255('meter'),{signal});
      rightTop.addEventListener('focusin',()=>choose255('host'),{signal});
      media?.addEventListener('open178',()=>choose255('host',true),{signal});
      link255()
    }


    buildAV();refresh();scanCurrent153=search178;
    return ()=>{controller.abort();moName.disconnect();layoutWatch.disconnect();selectWatch.disconnect();for(const w of widg)w.observer.disconnect();cancelAnimationFrame(raf);if(scanCurrent153===search178)scanCurrent153=()=>[]}
  }
  wrap153('run',run153);wrap153('instrument',run153);

  function toolWindow(title,cls){
    const d=el153('dialog','simpleDialog bmwTools '+cls);
    d.setAttribute('aria-label',title);
    const done=button153('关闭','close',()=>d.close(),'btn');done.setAttribute('aria-label','关闭');
    d.append(div153('dialogHeading',el153('h2','',title),done));
    d.addEventListener('close',()=>d.remove(),{once:true});
    d.addEventListener('keydown',ev=>ev.stopPropagation());
    document.body.append(d);d.showModal();return d
  }
  function filesButton(eid){
    return button153('文件位置',null,async()=>{
      const d=toolWindow('编码文件与 E-Sys','bmwFiles');
      const url='/api/env/'+encodeURIComponent(eid)+'/coding-files';
      const note=el153('p','bmwMsg','正在读取文件位置…');d.append(note);
      try{
        const data=await api(url);
        note.textContent=IDE.envById(eid)?.name||eid;
        for(const f of data.files){
          const caption=el153('small','',f.path);caption.title=f.path;
          const show=button153(f.key==='caf'?'打开目录':'打开位置',null,async()=>{
            try{await post(url,{key:f.key});note.textContent='已在资源管理器中定位 '+f.name}
            catch(e){note.textContent=e.message}
          },'btn');
          show.dataset.file=f.key;
          const copy=button153('复制路径',null,async()=>{
            try{await navigator.clipboard.writeText(f.path);copy.lastChild.textContent='已复制'}catch{note.textContent=f.path}
          },'btn');
          d.append(div153('bmwFile',div153('bmwPath',el153('strong','',f.label),caption),copy,show))
        }
        d.append(el153('p','bmwMsg','当前配置保存在 env.json。E-Sys 读取 NCD，CAFD 提供参数定义。独立 NCD 与虚拟机不自动同步。'))
      }catch(e){note.textContent=e.message}
    },'btn bmwLocate')
  }
  function displayPanel(eid,which){
    const names={host:'车机',cluster:'仪表',hud:'HUD'};
    const dlg=toolWindow(names[which]+'显示输出','bmwPorts');
    dlg.dataset.display=which;
    const hint=el153('p','bmwMsg',IDE.envById(eid)?.name||eid);
    const list=div153('bmwChannelList'),err=el153('p','bmwError');
    dlg.append(hint);
    let direct,info;
    function updateWindow(s){
      info=s;
      direct.disabled=!s.meter||s.env!==eid;
      direct.lastChild.textContent=s.window?'关闭窗口':'打开低延迟窗口';
      direct.classList.toggle('primary',!s.window)
    }
    if(which==='cluster'){
      direct=button153('打开低延迟窗口',null,async()=>{
        if(!info||busy)return;
        busy=true;direct.disabled=true;err.textContent='';
        try{updateWindow(await post('/api/game-link',{action:'window',enable:!info.window,env:eid,revision:info.revision}))}
        catch(e){err.textContent=e.message}finally{busy=false}
      },'btn bmwDirect');
      direct.disabled=true;
      dlg.append(div153('bmwChannel bmwShared',div153('bmwPath',el153('strong','','本机直显 · 共享内存'),
        el153('small','','仅显示原厂仪表画面。双击或 F11 全屏，T 置顶，Esc 退出。')),direct))
    }
    dlg.append(list,err,el153('p','bmwMsg','VNC 仅本机只读 · RFB / Raw。游戏端使用上方地址和端口。停止虚拟机时自动关闭。'));
    const labels={host:'车机 VNC',cluster:'仪表 VNC',hud:'HUD VNC'};
    const controls={};let busy=false;
    function draw(data){
      for(const item of data.channels){
        if(item.display!==which)continue;
        const key=item.display,ready=item.available&&item.env===eid;
        if(!controls[key]){
          const port=el153('input');port.type='number';port.min='1024';port.max='65535';port.value=item.port;port.setAttribute('aria-label',labels[key]+'端口');
          const note=el153('small');
          const copy=button153('复制地址',null,async()=>{
            try{await navigator.clipboard.writeText('127.0.0.1:'+port.value);copy.lastChild.textContent='已复制';setTimeout(()=>copy.lastChild.textContent='复制地址',1400)}
            catch{err.textContent='127.0.0.1:'+port.value}
          },'btn');
          const toggle=button153('开启',null,async()=>{
            if(busy)return;
            if(!port.reportValidity())return;
            busy=true;list.inert=true;err.textContent='';
            try{draw(await post('/api/display-channels',{display:key,env:eid,enable:!controls[key].enabled,port:Number(port.value)}))}
            catch(e){err.textContent=e.message}finally{list.inert=false;busy=false}
          },'btn');
          toggle.dataset.output=key;port.required=true;
          controls[key]={note,copy,port,toggle};
          list.append(div153('bmwChannel',div153('bmwPath',el153('strong','',labels[key]),note),div153('bmwPort',el153('code','','127.0.0.1 :'),port),copy,toggle))
        }
        const c=controls[key];
        c.enabled=item.enabled;c.port.disabled=item.enabled||!ready;
        if(item.enabled)c.port.value=item.port;
        c.toggle.disabled=!ready;c.copy.disabled=!item.enabled||!ready;
        c.toggle.lastChild.textContent=item.enabled?'关闭':'开启';
        c.toggle.classList.toggle('primary',!item.enabled&&ready);
        c.note.textContent=!ready?'当前无信号源':item.enabled?item.size.join(' × ')+' · '+item.clients+' 个连接 · '+item.frames+' 帧':'未开启'
      }
    }
    let task=0;
    async function refresh(){
      if(!dlg.open)return;
      if(!busy)try{
        const [data,game]=await Promise.all([api('/api/display-channels'),direct?api('/api/game-link'):null]);
        if(!busy&&dlg.open){draw(data);if(game)updateWindow(game)}
      }catch(e){err.textContent=e.message}
      if(dlg.open)task=setTimeout(refresh,1200)
    }
    dlg.addEventListener('close',()=>clearTimeout(task),{once:true});refresh()
  }
  function cockpitDesktop(host,eid){
    const page=host.querySelector('.run-page,.idx-main');if(!page)return;
    eid=eid||IDE.state.running||IDE.state.pair?.env;
    if(!eid)return;
    page.classList.add('bmwCockpit');
    const idx=page.matches('.idx-main'),bar=page.querySelector('.run-bar,.idx-actions'),profile=page.querySelector('.k6-bar');
    if(!bar)return;
    const stream=(key,title,icon)=>{
      const b=button153(title,icon,()=>displayPanel(eid,key),'btn bmwStream');
      b.dataset.screen=key;return b
    };
    const hu=stream('host','车机 VNC','host'),dash=stream('cluster','仪表 VNC','wheel'),hud=stream('hud','HUD VNC',null);
    dash.title='独立仪表窗口 · 本机低延迟直显 / VNC';
    let gameState,stopped=false,pending=false,timer;
    const beam=button153('BeamNG','vehicle',async()=>{
      if(pending||!gameState)return;
      pending=true;beam.disabled=true;
      try{
        const s=await post('/api/game-link',{action:'beamng',enable:!gameState.enabled,env:eid,revision:gameState.revision});
        showSource(s);
        IDE.toast(s.enabled?'BetterCAN · '+s.label+' · '+s.transport:'BetterCAN 已断开，已返回手动输入')
      }catch(e){IDE.toast(e.message,'error')}finally{pending=false;beam.disabled=!gameState.available}
    },'btn bmwGame');
    beam.disabled=true;
    beam.setAttribute('aria-label','BeamNG · BetterCAN');
    const showSource=s=>{
      if(stopped||s.env!==eid)return;
      if(s.error&&!gameState?.error)IDE.toast(s.error,'error');
      gameState=s;
      beam.disabled=!s.available;
      beam.setAttribute('aria-pressed',String(s.enabled));
      beam.dataset.route=s.route||'';
      beam.dataset.feed=s.sample?'live':s.enabled?'armed':'off';
      beam.lastChild.textContent=s.sample?'BeamNG · '+(s.rate?s.rate+' Hz':'已连接'):s.enabled?'BeamNG · 待信号':s.route==='signals'?'BeamNG · 信号':'BeamNG';
      beam.title=s.error||([s.label,s.transport].filter(Boolean).join(' · ')+' · '+(!s.available?'需要支持虚拟驾驶输入的车机或仪表':
         s.sample?'Better CAN · UDP '+s.port+' · '+s.size+' B · '+s.sample.speed+' km/h · '+s.sample.rpm+' rpm · '+s.sample.gear+' 挡 · 点击断开':
         s.enabled?'Better CAN · 等待 4444 / 4446 有效信号，当前为手动输入。点击断开':'连接 BetterCAN · BeamNG 车辆信号'));
      dash.hidden=hud.hidden=!s.meter;
      dash.classList.toggle('bmwWindowOn',s.window)
    };
    async function refreshSource(){
      if(stopped)return;
      try{if(!pending){const s=await api('/api/game-link');if(!pending)showSource(s)}}
      catch{beam.disabled=true;beam.lastChild.textContent='BeamNG';beam.dataset.feed='off';beam.title='无法获取 Better CAN 连接状态'}
      if(!stopped)timer=setTimeout(refreshSource,gameState?.enabled?450:1100)
    }
    const coding=button153('车机编码','tools',()=>IDE.go('coding/'+encodeURIComponent(eid)),'btn bmwCoding');
    const actions=div153('bmwActions');
    if(profile&&!page.classList.contains('pair-single')){
      const fold=button153('底盘与仪表','cogs',()=>{
        const open=page.classList.toggle('bmwSetup');
        fold.setAttribute('aria-expanded',String(open));window.dispatchEvent(new Event('resize'))
      },'btn bmwSetupButton');
      fold.setAttribute('aria-expanded','false');actions.append(fold);
      profile.classList.add('bmwProfile')
    }
    if(!idx&&!page.classList.contains('pair-single'))actions.append(coding);
    if(!page.classList.contains('pair-single'))actions.append(hu);
    actions.append(dash,hud,beam);refreshSource();
    const stop=bar.querySelector('button.idx-halt,button.danger-o,button.danger,button[data-action=stop-meter]');
    if(stop)stop.before(actions);else bar.append(actions);
    const codes=bar.querySelectorAll('a[href*="coding"]');for(const b of codes)b.hidden=true;
    const panels=[
      ['.k6-chassis','驾驶输入','wheel'],
      ['.driveTools>.ctrl-card','iDrive 控制器','cogs'],
      ['.driveTools .pdc157','倒车雷达','vehicle'],
      ['.tabs-card','诊断与外设','pulse']
    ];
    for(const [selector,name,icon] of panels){
      const panel=page.querySelector(selector);if(!panel)continue;
      panel.classList.add('bmwPanel');
      if(panel.matches('details')){
        panel.querySelector('summary')?.prepend(pict139(icon,16));
      }else if(selector.includes('.ctrl-card')){
        panel.querySelector('.card-title')?.prepend(pict139(icon,16))
      }else panel.prepend(div153('bmwTitle',pict139(icon,16),el153('strong','',name)))
    }
    const home=button153('虚拟机组',null,()=>IDE.go('catalog'),'bmwReturn');
    if(idx)bar.querySelector('.idx-link')?.remove();
    bar.prepend(home);
    const off=()=>{stopped=true;clearTimeout(timer);for(const d of document.querySelectorAll('.bmwPorts'))d.close()};
    return off
  }
  function codingDesktop(host,requested){
    const page=host.querySelector('.coding-page');
    if(!page)return;
    const id=requested||IDE.state.running||IDE.state.envs[0]?.id;if(!id)return;
    const actions=page.querySelector('.page-head .row');
    const picker=el153('select','bmwEnvPicker');picker.setAttribute('aria-label','编码环境');
    for(const e of IDE.state.envs)picker.add(new Option(e.name,e.id,false,id===e.id));
    picker.onchange=()=>{
      if(page.querySelector('.cod-bar .btn.primary:enabled')&&!confirm('放弃本页待处理的编码更改，切换到其他环境？')){
        picker.value=id;return
      }
      IDE.go('coding/'+encodeURIComponent(picker.value))
    };
    actions?.prepend(picker,filesButton(id));
    const back=button153('返回驾驶舱','wheel',()=>IDE.go('execucao/'+encodeURIComponent(id)),'btn');
    if(IDE.state.running===id)actions?.prepend(back);
    if(IDE.state.envs.some(e=>e.id===id&&e.kind==='mgu7')){
      const file=el153('input');file.type='file';file.hidden=true;
      file.onchange=async()=>{
        const f=file.files[0];file.value='';if(!f)return;
        try{
          if(f.size!==4144)throw Error('请选择 4144 字节的 ID7 中控 rawcodingdata');
          const hex=Array.from(new Uint8Array(await f.arrayBuffer()),v=>v.toString(16).padStart(2,'0')).join('');
          const result=await post('/api/env/'+encodeURIComponent(id)+'/capture-preview',{hex});
          const n=Object.keys(result.changes).length;
          if(!n){IDE.toast('当前值与采集文件一致');return}
          if(confirm('将 '+n+' 项差异加入待处理更改？同名项采用采集值，确认刷写前不会修改环境。')){
            page.dispatchEvent(new CustomEvent('bmw-capture',{detail:result.changes}))
          }
        }catch(e){toastErr(e)}
      };
      actions?.append(file,button153('导入 ID7 采集',null,()=>file.click(),'btn'))
    }
  }
  wrap153('coding',codingDesktop);
  wrap153('run',cockpitDesktop);wrap153('instrument',cockpitDesktop);
