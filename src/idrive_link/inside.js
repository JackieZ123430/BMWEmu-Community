  /* idrive-link.ui */
  function attachIDrive(){
    const cicHU=!solo&&environment==='bmw-cic-high';
    const fHU=cicHU||!solo&&['nbt-evo-id4-full-lab','nbt','hu-nbt'].includes(environment);
    const M='m5',I='i8',H='g30-high',F15='x5-f15-id5',G30='better-nbt-g30',ID6='better-nbt-f30';
    const evo=!solo&&[F15,G30,ID6].includes(environment),id6=environment===ID6;
    const baseLine=root('div','dl-profile'),badgeHU=root('span','dl-vehicle');
    let picked=null,source='',pending=false,manual=false,started=false,ageStart=0,statsAt=0,fps=0,frames=0,oldSeq=0;
    const pageButtons=[],aux=[];
    if(solo){faces.both.hidden=faces.hu.hidden=true;bezelBox.hidden=true}
    const timer=root('output','dl-metric');
    const group=(box,key,title,list,fn)=>{
      const g=root('div','dl-group');g.setAttribute('role','group');g.setAttribute('aria-label',title);
      for(const [val,name] of list){
        const b=button(name,()=>fn(val));g.append(b);b.dataset[key]=val;
        pageButtons.push([b,key,val]);
      }
      box.append(g);return g
    };
    const targetFor=(c,t)=>t==='m'?M:c==='G'?H:F;
    function touch(key,value){
      if(!picked||pending)return;
      picked[key]=value;
      if(!manual||key==='theme'){options.value=targetFor(picked.chassis,picked.theme);manual=false}
      sync(state);paint(state);
    }
    const ap=button('应用并重启中控',()=>applyProfile(false),'dl-apply k6-accent');
    const undo=button('恢复原配置',()=>applyProfile(true),'dl-restore');
    ap.title='仅重启当前模拟主机。原始镜像、音乐库和车机存档都会保留。';
    undo.title='恢复当前模拟主机的初始底盘和仪表主题，并重新启动';
    const hint=root('span','dl-info');
    hint.setAttribute('role','status');
    hint.title='仅更换仪表时无需重启中控';
    top.classList.add('dl-compact');
    if(evo){
      baseLine.append(badgeHU);
      group(baseLine,'chassis','选择底盘',[['F','F 系'],['G','G 系']],v=>touch('chassis',v));
      group(baseLine,'theme','选择仪表主题',[['standard','标准仪表'],['m','M 主题']],v=>touch('theme',v));
      baseLine.append(ap,undo,hint);top.prepend(baseLine);
      options.addEventListener('change',()=>{manual=true;sync(state)});
    }
    const same=m=>m?.profile&&picked&&m.profile.chassis===picked.chassis&&m.profile.theme===picked.theme;
    async function applyProfile(factory){
      if(!state||pending||!state.instance||!picked||!options.value)return;
      const spec=factory?'factory':{chassis:picked.chassis,theme:picked.theme,kind:options.value};
      pending=true;changing=true;++rejectOld;clearImage();sync(state);paint(state);
      try{
        const result=await IDE.api('/api/input/f-meter'+base,{body:{revision:state.revision,expected:state.instance,profile:spec}});
        if(done)return;
        if(result.restart){
          put(info,'底盘已应用，正在启动车机和仪表');
          if(lan&&typeof window.Garage?.reconnect==='function'){window.Garage.reconnect(result.env);return}
          await IDE.refreshState?.().catch(()=>{});
          if(!done)IDE.go('execucao/'+encodeURIComponent(result.env));
        }else if(result.meter){source='';paint({...result.meter,profile:result.profile,instance:state.instance})}
      }catch(e){if(!done)issue(e)}
      finally{pending=false;changing=false;if(!done){paint(state);requestStatus(200)}}
    }
    const strip=root('div','dl-strip');
    strip.setAttribute('aria-label','联动数据');
    const barTag=root('b','dl-tag','输入'),velocity=root('strong'),speedUnit=root('small','','km/h');
    const speedLine=root('span','dl-speed');speedLine.append(velocity,speedUnit);
    const gearNow=root('b','dl-gear'),message=root('span','dl-data'),alarm=root('span','dl-alarm');
    const bodyNow=root('span','dl-body'),health=root('span','dl-health');
    const analog=root('span','dl-analog');analog.hidden=true;
    strip.append(barTag,speedLine,gearNow,message,bodyNow,alarm,health,analog);
    dock.append(strip);switcher.insertBefore(timer,pin);
    const goSettings=button('仪表设置',()=>openPanel('display'),'dl-short');
    switcher.insertBefore(goSettings,pin);
    function openPanel(key){
      collapse(false);tab(key);buttons[key].scrollIntoView({block:'nearest',inline:'center'});
      if(zoom)enlarge(false);
    }
    const dash=page('display','仪表设置'),wheel=page('wheel','方向盘'),hybrid=page('power','动力与电量'),
          assist=page('assist','巡航与辅助'),seat=page('seats','座椅与安全带'),sound=page('sound','音频与 FM'),
          sonar=page('pdc','倒车雷达');
    for(const key of ['drive','display','wheel','power','body','seats','assist','eco','sound','pdc','bus'])nav.append(buttons[key]);
    const multi=(box,name,pairs,cls='k6-wide')=>{
      const g=row(box,name,cls);
      for(const [label,fn,key] of pairs){
        const b=button(label,fn);g.append(b);if(key)b.dataset.act=key;
      }
      return g;
    };
    const action=k=>['next','prev','play','pause','toggle'].includes(k)&&desktopPane.key(k)?undefined:command({button:k});
    const fdb=root('div','dl-feedback k6-wide');
    const fSpeed=root('b'),fRpm=root('b'),fSrc=root('span'),fGear=root('span');
    fdb.append(root('span','','仪表信号回读'),fSpeed,fRpm,fGear,fSrc);drive.prepend(fdb);
    // Keep only drive modes the selected instrument can distinguish.
    // The compatibility aliases still work for imported control presets.
    function fold(owner,name,key){
      const details=root('details','dl-extra k6-wide'),grid=root('div','dl-subgrid');
      details.dataset.section=key;details.append(root('summary','',name),grid);
      owner.append(details);return grid
    }
    const extraDrive=fold(drive,'更多控制','drive');
    extraDrive.append(fdb,detail);
    const tacho=range(extraDrive,'throttle','加速踏板',0,100,1,'%');
    range(extraDrive,'steering','方向盘角度',-720,720,1,'°');
    switches(extraDrive,'换挡提示',[['shift_auto','随转速'],['shift_flash','闪烁']]);
    multi(extraDrive,'顺序换挡',[
      ['降挡',()=>set({gear:current('gear')==='S'?'S':'M',gear_number:Math.max(1,(current('gear_number')||1)-1)})],
      ['升挡',()=>set({gear:current('gear')==='S'?'S':'M',gear_number:Math.min(8,(current('gear_number')||1)+1)})],
      ['归零',()=>set({speed:0,rpm:0,throttle:0,gear:'P',shift_auto:true})]
    ],'');
    const extraModes=select(extraDrive,'drive_mode','模拟模式',[['comfort_plus','舒适+'],['eco_plus','ECO PRO+']]);
    multi(extraDrive,'启动与复位',[
      ['迎宾启动',()=>animated('welcome'),'welcome'],
      ['灯光自检',()=>action('lamp_test'),'lamp_test'],
      ['回到怠速',()=>set({terminal:85,gear:'P',speed:0,rpm:800,throttle:0,drive_mode:'comfort',power_auto:true,loss:[]})],
      ['关闭点火',()=>set({terminal:0,gear:'P',speed:0,rpm:0})]
    ]);
    let cinematic=false;
    const animated=k=>{cinematic=true;return action(k)};
    const powerLine=multi(extraDrive,solo?'仪表电源':'双屏电源',[
      ['关闭（带动画）',()=>animated('goodbye'),'goodbye'],
      ['开启（带动画）',()=>animated('wake'),'wake']
    ]);
    const powerHint=root('span','dl-state');powerLine.append(powerHint);
    const unitName=({'bmw-cic-high':'CIC','nbt-evo-id4-full-lab':'ID4',[F15]:'ID5',[G30]:'ID5',[ID6]:'ID6'})[environment]||'车机';
    const actualUnit=root('span','dl-current-model');
    actualUnit.setAttribute('aria-label','当前车机和仪表');
    switcher.insertBefore(actualUnit,timer);
    const activeBody=m=>m.profile?.resource?.model||(m.profile?.applied&&m.profile?.actual?.BAUREIHE)||'';
    function syncVersion(m){
      const kind=m.kind,ev=kind===I;
      const label=({[F]:'F 系 6WB',[M]:'F90 M5',[I]:'i8 I12',[H]:'G30 高配','g30-mid':'G30 中配'})[kind]||'';
      const unit=solo?'仅仪表':[unitName,activeBody(m)].filter(Boolean).join(' ');
      put(actualUnit,[unit,label].filter(Boolean).join(' · '));
      k6Hide(actualUnit,!kind);
      k6Prop(actualUnit,'title',solo?'仪表独立运行':unit+' · '+(label||'未连接仪表'));
      k6Prop(pair.dataset,'cluster',kind||'');
      k6Prop(pair.dataset,'unit',solo?'solo':unitName.toLowerCase());
      put(buttons.power,ev?'动力与电量':'动力');
      k6Prop(buttons.power,'title',ev?'动力与电量':'动力');
      if(buttons.power.getAttribute('aria-label')!==buttons.power.title)buttons.power.setAttribute('aria-label',buttons.power.title);
      console6.classList.toggle('electric181',ev);
      for(const item of electricOnly)k6Hide(item,!ev);
      for(const item of fuelOnly213)k6Hide(item,ev);
      const fuel213=fuelItems213.lastElementChild.children;
      put(fuel213[5],ev?'平均能耗':'平均油耗');
      put(fuel213[6],ev?'当前能耗':'瞬时油耗');
      put(tripItems.lastElementChild.children[1],ev?'能耗显示':'油耗显示');
      k6Hide(energyInfo,!ev);
      put(energyInfo,ev?'i8 I12 · 功率、能量回收和纯电续航':'');
      const dataLabel=ev?'能量流':'功率模拟';
      put(powerButtons.parentElement.firstElementChild,dataLabel);
      put(powerButtons.firstElementChild,ev?'回收 40%':'负载 −40%');
      if(pagesDisplay[2][1]!==dataLabel){
        pagesDisplay[2][1]=dataLabel;
        put(dataView234.lastElementChild.children[2],dataLabel)
      }
    }
    const direct=describe(dash,'','dl-lead');
    const pagesDisplay=[['standard','常规'],['journey','行程'],['power','能量流'],['guide','导航'],['assist','驾驶辅助']];
    const panelLayout=[['wide','宽双屏'],['compact','仪表优先'],['single','单仪表']];
    const viewLayout=select(dash,'view_layout','双屏布局',panelLayout);
    const dataView234=select(dash,'view_page','数据内容',pagesDisplay);
    const wheelBox=root('div','dl-wheel k6-wide');
    const wheelTitle=root('strong'),wheelChoice=root('span'),wheelControl=root('div','dl-nav');
    wheelBox.append(wheelTitle,wheelChoice,wheelControl);wheel.append(wheelBox);
    wheelBox.hidden=true;
    let editing=null,viewSignature='';
    const drawWheel=()=>{
      wheelBox.hidden=!editing;
      if(!editing)return;
      const layout=editing.tab===1;
      put(wheelTitle,layout?'页面布局':'显示内容');
      put(wheelChoice,(layout?panelLayout:pagesDisplay).find(([key])=>key===editing[layout?'view_layout':'view_page'])?.[1]||'');
    };
    select(dash,'layout','显示布局',[['classic','标准'],['focus','简洁'],['data','个性化']]);
    select(dash,'distance_unit','里程单位',[['km','km'],['mi','mi']]);
    select(dash,'range_unit','数字车速',[['km','km/h'],['mi','mph']]);
    const instrumentItems=switches(dash,'组合仪表',[['magnifier','刻度高亮'],['show_speed','数字车速'],['show_mode','驾驶模式'],['show_mdrive','M Drive'],['guide','导航引导']],'k6-wide');
    const fuelItems213=switches(dash,'行车信息',[['show_range','总续航'],['show_dest','目的地距离'],['show_eta','到达时间'],['show_date','日期'],['show_avg_speed','平均车速'],['show_average','平均能耗'],['show_instant','当前能耗']],'k6-wide');
    switches(dash,'个性化',[['show_sign','交通标志'],['show_sign_detail','附加标志'],['show_dsc','DSC 展现'],['show_shiftlamp','换挡指示灯'],['show_shift','换挡指示'],['show_overspeed','超速'],['show_route','路线总览']],'k6-wide');
    const tripItems=switches(dash,'车载电脑',[['show_distance','我的行程'],['show_energy','能耗显示'],['show_eco','电池状态'],['show_combined','平均数据'],['show_engine','发动机温度'],['show_efficient','EfficientDynamics']],'k6-wide');
    select(dash,'analog_clock','时间样式',[[false,'数字'],[true,'指针']]);
    switches(dash,'数据栏',[['panel','显示'],['trip_view','行程页'],['show_clock','时钟'],['show_temp','温度'],['show_power','功率']]);
    const linkStatus=describe(dash);
    const cicKeys=[];
    if(cicHU){
      // Keep web preferences separate from the actual CIC information-display word.
      const local=root('details','dl-extra k6-wide');
      local.append(root('summary','','网页布局与单位'));
      for(const node of [...dash.querySelectorAll('.k6-row')]){
        const label=node.querySelector('.k6-key')?.textContent;
        if(['组合仪表','行车信息','个性化','车载电脑'].includes(label))node.hidden=true;
        else local.append(node)
      }
      const menu=row(dash,'信息显示','k6-wide cicInformation');
      for(const [key,label,bit] of [
        ['show_mdrive','M 动态驾驶控制系统',0x100],['guide','导航系统',0x400],
        ['show_range','可达里程',2],['show_speed','数字式车速表',0x200],
        ['show_dest','离目的地的距离',16],['show_eta','到达时间',32],
        ['show_average','平均能耗',4],['show_avg_speed','平均速度',8],
        ['show_sign','限速信息',64],['show_date','日期',128]
      ]){
        const b=button(label,()=>set({[key]:b.getAttribute('aria-pressed')!=='true'}));
        b.dataset.setting=key;menu.append(b);cicKeys.push([b,bit])
      }
      dash.append(linkStatus,local);
      buttons.pdc.hidden=true;
      const terminal=[...drive.querySelectorAll('.k6-row')].find(r=>r.querySelector('label')?.textContent==='点火开关');
      if(terminal)terminal.hidden=true;
      const driveLabel=modeSwitch.querySelector('label');
      if(driveLabel)put(driveLabel,'仪表模式');
    }
    const rawBox=root('details','dl-more k6-wide');const rawLine=root('pre');
    rawBox.append(root('summary','','中控写入与仪表回传'),rawLine);dash.append(rawBox);
    const ret=root('div','dl-lead');wheel.append(ret);
    const keyGroups=[
      ['滚轮',[['up2','上滚两格'],['up','上滚'],['ok','确定'],['down','下滚'],['down2','下滚两格']]],
      ['方向',[['left','左拨'],['right','右拨'],['back','返回'],['option','选项'],['menu','菜单']]],
      ['多媒体',[['phone','电话'],['voice','语音'],['source','音源'],['volup','音量＋'],['voldown','音量－'],['mute','静音']]],
      ['显示',[['bc','BC'],['settings','仪表设置'],['nav','导航'],['map','地图'],['trip','行程页']]]
    ];
    const wheelFn=(k)=>{
      if(k==='settings'){
        editing=editing?null:{tab:0,view_page:current('view_page')||'standard',view_layout:current('view_layout')||'wide'};
        drawWheel();return;
      }
      if(editing&&['right','left','down','up','up2','down2','ok','back','menu'].includes(k)){
        if(k==='ok'){set({view_page:editing.view_page,view_layout:editing.view_layout,panel:true});editing=null}
        else if(k==='back'||k==='menu')editing=null;
        else if(k==='left'||k==='right')editing.tab=k==='right'?1:0;
        else{
          const layout=editing.tab===1,arr=layout?panelLayout:pagesDisplay,id=layout?'view_layout':'view_page';
          const step={up:-1,up2:-2,down:1,down2:2}[k];
          editing[id]=arr[(arr.findIndex(e=>e[0]===editing[id])+step+arr.length)%arr.length][0];
        }
        drawWheel();return
      }
      if((k==='right'||k==='left')&&desktopPane.key(k==='right'?'next':'prev'))return;
      if(k==='trip')return set({trip_view:!current('trip_view'),panel:true});
      if(k==='voice')return action('voice');
      return action(k)
    };
    for(const [key,name] of [['left','内容'],['right','布局'],['up','上一项'],['down','下一项'],['ok','保存'],['back','退出']])wheelControl.append(button(name,()=>wheelFn(key)));
    for(const [label,keys] of keyGroups)multi(wheel,label,keys.map(([k,text])=>[text,()=>wheelFn(k),k]));
    const keyText=describe(wheel);
    const fuelOnly213=[
      range(hybrid,'fuel','燃油量',0,100,1,'%'),
      range(hybrid,'range_km','燃油续航',0,1999,1,'km'),
      range(hybrid,'coolant','水温',-40,150,1,'°C'),
      range(hybrid,'oil','机油温度',-8,170,1,'°C'),
      range(hybrid,'consumption','瞬时油耗',0,99.9,.1,'L/100'),
      range(hybrid,'outside','车外温度',-40,60,1,'°C')
    ];
    for(const n of fuelOnly213){n.hidden=true;n.dataset.fuel213='1';
      const e=n.querySelector('input[type=range]');
      if(e){e.id+='-power';n.querySelector('label').htmlFor=e.id}}
    const energyInfo=describe(hybrid,'','dl-lead');
    const autoPower=switches(hybrid,'自动模式',[['power_auto','功率随踏板'],['electric_auto','续航随电量']]);
    range(hybrid,'power','功率调节',-100,100,1,'%');
    const batteryRow=range(hybrid,'battery','电池电量',0,100,1,'%');
    const energyEstimate=describe(hybrid,'','k6-hint');
    energyEstimate.dataset.energy='charge';
    const evRange=range(hybrid,'electric_km','纯电续航',0,9999,1,'km');
    const simEnergy=fold(hybrid,'模拟能量参数','energy');
    range(simEnergy,'charge_target','电量保持',0,100,1,'%');
    range(simEnergy,'econtrol_level','准备进度',0,100,1,'%');
    switches(simEnergy,'模拟进度',[['econtrol_auto','准备进度随电量']]);
    const powerButtons=multi(hybrid,'能量流',[
      ['回收 40%',()=>set({power:-40})],['滑行',()=>set({power:0})],['输出 65%',()=>set({power:65})],
      ['跟随踏板',()=>set({power_auto:true})],['取消保持',()=>set({charge_target:101})]
    ]);
    const electricHint=describe(simEnergy);
    const electricOnly=[batteryRow,energyEstimate,evRange,simEnergy.parentElement,powerButtons.lastElementChild,
      autoPower.lastElementChild.lastElementChild,tripItems.lastElementChild.children[2]];
    for(const n of electricOnly){n.dataset.electric181='1';n.hidden=true}
    console6.controls181={
      rearLeft:()=>set({door_rl:!current('door_rl')}),
      rearRight:()=>set({door_rr:!current('door_rr')}),
      hood:()=>set({hood:!current('hood')}),
      leftTurn:()=>set({turn_signal:current('turn_signal')==='left'?'off':'left'}),
      rightTurn:()=>set({turn_signal:current('turn_signal')==='right'?'off':'right'}),
      trunk:()=>set({trunk:!current('trunk')}),
      highBeam:()=>set({headlight:current('headlight')==='high'?'off':'high'}),
      hazard:()=>set({turn_signal:current('turn_signal')==='hazard'?'off':'hazard'}),
      beam:()=>set({headlight:current('headlight')==='low'?'off':'low'}),
      door:()=>set({door_fl:!current('door_fl')}),
      close:()=>set({door_fl:false,door_rl:false,door_rr:false,hood:false,trunk:false}),
      belt:()=>set({belt_fl:!current('belt_fl')}),
      brake:()=>set({brake:!current('brake')}),
      flash:()=>action('flash'),bc:()=>command({bc:true}),
      welcome:()=>animated('welcome'),lamp:()=>action('lamp_test')
    };
    const seatModes=['逐座调节','全灭','后排已系＋总灯','右后已系＋总灯','总灯闪烁','基线'];
    const seats=row(seat,'各座位','k6-wide'),seatKeys=[[0,'主驾'],[2,'左后'],[3,'后中'],[4,'右后']].map(([i,name])=>{
      const b=button(name,()=>{const n=current('belts')||0,j=i*2;set({belts:(n&~(3<<j))|((((n>>j)&3)+1)%3<<j),seatpreset:0})});
      seats.append(b);return [b,name,i]
    });
    select(seat,'seatpreset','座位预设',seatModes.map((v,k)=>[k,v]),'k6-wide');
    multi(seat,'全车',[['全车未系',()=>set({belts:337})],['全车已系',()=>set({belts:674})],['所有座位空置',()=>set({belts:0})],['关闭全部车门',()=>set({door_fl:false,door_rl:false,door_rr:false,hood:false,trunk:false})]]);
    describe(seat,'逐座点击可切换空座、未系和已系。主驾状态同时送入支持安全带输入的中控。');
    select(body,'auto_hold','自动驻车',[[0,'关闭'],[1,'待命'],[2,'保持中']]);
    switches(body,'灯光与胎压',[['auto_beam','自动远光'],['tyre_warning','胎压警告']]);
    multi(body,'灯光操作',[['闪灯',()=>action('flash')],['灯光自检',()=>action('lamp_test')]],'');
    for(const [k,name] of [['fl','左前'],['fr','右前'],['rl','左后'],['rr','右后']])range(body,'pressure_'+k,name+'胎压',0,5,.1,'bar');
    switches(eco,'行程累计',[['trip_auto','跟随车速'],['trip_view','显示行程页']]);
    range(eco,'trip_km','行程里程',0,999999.9,.1,'km');
    range(eco,'average','平均油耗',0,99.9,.1,'L/100');
    range(eco,'avg_speed','平均车速',0,330,.1,'km/h');
    multi(eco,'行程操作',[['清零行程',()=>action('zero')],['固定里程',()=>set({trip_auto:false})],['随车速累计',()=>set({trip_auto:true})]]);
    select(eco,'service','保养状态',[[0,'正常'],[1,'将到期'],[2,'已到期'],[3,'不可用']]);
    const modes=['关闭','LIM 限速','定速','跟车','辅助驾驶','辅助增强'];
    const assistReady=()=>[69,85].includes(current('terminal'));
    const chooseAssist=opts=>{
      if(assistReady())set(opts?{assist:opts,cruise:current('cruise')||80}:{assist:0});
    };
    // Preserve the selected mode (including OFF) when editing only the target.
    const targetSpeed=n=>{
      if(assistReady()&&Number.isFinite(n))set({cruise:Math.max(30,Math.min(210,Math.round(n))),assist:current('assist')||0});
    };
    const choices=multi(assist,'模式',modes.map((label,n)=>[label,()=>chooseAssist(n?((current('assist')&120)|n):0)]));
    const q=()=>current('assist')||0;
    const keys=multi(assist,'控制',[
      ['模式选择',()=>chooseAssist((q()&120)|128|(((q()&7)%5)+1))],
      ['确定',()=>chooseAssist(q()&127)],
      ['暂停',()=>chooseAssist((q()^8)&127)],
      ['车距',()=>chooseAssist((q()&79)|((((q()>>4)+1)&3)<<4))],
      ['前车',()=>chooseAssist((q()^64)&127)]
    ]);
    const cruiseRange=range(assist,'cruise','设定速度',30,210,1,'km/h');
    const [cruiseSlide,cruiseField]=cruiseRange.querySelectorAll('input');
    cruiseSlide.oninput=()=>{cruiseField.value=cruiseSlide.value;targetSpeed(+cruiseSlide.value)};
    cruiseField.onchange=()=>{
      if(cruiseField.value===''){cruiseField.value=cruiseSlide.value;return}
      cruiseSlide.value=cruiseField.value;cruiseField.value=cruiseSlide.value;
      targetSpeed(+cruiseSlide.value)
    };
    const adjustCruise=multi(assist,'速度',[...[-10,-1,1,10].map(n=>[(n>0?'＋':'−')+Math.abs(n),()=>targetSpeed((current('cruise')||80)+n)]),['SET',()=>targetSpeed(current('speed'))]],'');
    const cruiseReadout=root('output','xm-target');cruiseReadout.setAttribute('aria-label','目标车速');
    adjustCruise.insertBefore(cruiseReadout,adjustCruise.children[2]);
    const cruiseKeys=[...adjustCruise.querySelectorAll('button')];
    cruiseKeys.forEach((b,i)=>b.dataset.cruise=['minus10','minus1','plus1','plus10','set'][i]);
    cruiseKeys[4].title='设为当前车速，限 30 至 210 km/h';
    select(assist,'traffic','横向来车',[[0,'无'],[1,'左侧'],[2,'右侧'],[3,'双侧']]);
    const cruiseNote=describe(assist);
    const xmPath=(path,key,revision=state?.revision)=>'/api/'+path+base+'&revision='+encodeURIComponent(revision||'')+(key==null?'':'&key='+encodeURIComponent(key));
    const xmIndex=(key)=>IDE.api(xmPath('run/f-xm-index',key));
    const txPause=[['seats','座位','3C0'],['cruise','巡航','1C3'],['parking','驻车','36F'],['distance','里程','2BB'],['ahb','自动远光','36A'],['extras','补充信号','647'],['bc','BC 键','1EE'],['water','水温','2C4'],['oil','油温','3F9']];
    for(const [key,name,id] of txPause){
      const b=button(name,()=>{const values=new Set(current('loss')||[]);values.has(key)?values.delete(key):values.add(key);set({loss:[...values]})});
      b.dataset.pause=key;
      const no=root('small');b.append(no);faults.push([b,no,key,id,id]);lossGrid.append(b);
    }
    const meterInfo=describe(diag);
    const data236={link,roundtrip,nativeTraffic,feedback,clockInfo,canlog,connection,lossGrid,meterInfo,wirelist,eventLog,
      bodyhint,fuelhint,direct};
    for(const [k,n] of Object.entries(data236))if(n)n.dataset.ctl236=k;
    const help236=(node,anchor)=>{
      const sync=()=>{
        const v=node.textContent.trim();
        if(v&&anchor.getAttribute('title')!==v)anchor.setAttribute('title',v)
      };
      anchor.addEventListener('pointerenter',sync);
      anchor.addEventListener('focus',sync);
    };
    help236(bodyhint,buttons.body);help236(fuelhint,buttons.eco);
    help236(direct,buttons.display);
    const xmRates={
      seats:[describe(seat),[['3C0','座位'],['647','逐座状态']]],
      assist:[describe(assist),[['1C3','巡航'],['647','辅助参数']]],
      body:[describe(body),[['2FC','车门'],['0CA','转向'],['36A','自动远光'],['36F','驻车']]],
      eco:[describe(eco),[['2BB','里程'],['2C4','动力数据']]]
    };
    function reportInputs(m){
      const view=xmRates[nowTab];
      if(!view)return;
      const [label,ids]=view,c=m.can||{},pause=c.disabled||[],seen=c.rx||{};
      const rates=ids.map(([id,title])=>{
        const hz=c.rate?.received?.[id];
        const summary=pause.includes(id)?'已停发':hz>0?oneD(hz)+' Hz':seen[id]?'暂无新数据':'等待读取';
        return title+' '+id+' '+summary
      });
      put(label,'仪表读取频率  ·  '+rates.join('  ·  '));
      label.title='仅统计模拟仪表从总线读取报文的频率。647 是模拟器补充参数，警告灯和原车显示由仪表程序决定。';
    }
    function localSources(version){
      const h=IDE.h,light=active,labelOf=put,prop=(el,k,v)=>{if(el[k]!==v)el[k]=v};
      const ui=(key,text)=>root('span','dl-'+key,text);
      const action=(text,cb,cls='')=>button(text,cb,cls);
      const group=(...items)=>h('div',{class:'dl-player-row'},...items);
      const container=root('div','dl-player k6-wide');
      let playCommand=null,playerOn=false,level='',stopMusic=null;
      const session=new AbortController(),mediaSignal=session.signal;
      const dead=()=>done||!onBus||mediaSignal.aborted||version!==state?.revision;
      const bound=url=>{
        const u=new URL(url,location.href);
        u.searchParams.set('revision',version);
        return u
      };
      container.onkeydown=ev=>ev.stopPropagation();
      /* xm-local-sources */
      return {
        version,
        mount(){sound.insertBefore(container,localAudioSlot)},
        stop(){
          session.abort();stopMusic?.();playCommand=null;playerOn=false;
          container.remove()
        },
        poll(m){
          if(dead())return;
          if(nowTab==='sound'&&!collapsed&&!document.hidden&&typeof localMusic8==='function'){localMusic8();localBluetooth(true)}
          const next=m.values?.volume+'-'+m.values?.muted;
          if(level&&level!==next&&playerOn&&!m.aux?.media&&!writing)playCommand?.({action:'level'});
          if(!writing)level=next;
        },
        key(k){
          if(dead()||!playerOn||!playCommand)return false;
          playCommand({action:k});return true
        },
        linked(){return !dead()&&playerOn}
      }
    }
    // The upstream music and Bluetooth controls have private queues,
    // cover art, and search timers. Give each meter its own lifetime.
    let mediaView=null;
    const desktopPane={
      stop(){mediaView?.stop();mediaView=null},
      poll(m){
        if(!m.kind||!m.revision||!m.profile?.version){this.stop();return}
        if(mediaView&&mediaView.version!==m.revision)this.stop();
        if(!mediaView&&(nowTab!=='sound'||collapsed||document.hidden||lan))return;
        if(mediaView?.version!==m.revision){
          this.stop();mediaView=localSources(m.revision);mediaView.mount()
        }
        if(m.values)mediaView.poll(m)
      },
      key(k){return mediaView?.key(k)||false},
      linked(){return mediaView?.linked()||false}
    };
    const radioText=describe(sound,'','dl-lead');
    const audioButtons=multi(sound,'播放控制',[
      ['音源',()=>action('source')],['上一首',()=>action('prev')],['播放 / 暂停',()=>action('toggle')],['下一首',()=>action('next')],['静音',()=>action('mute')]
    ]);
    range(sound,'volume','音量',0,100,1,'%');
    const fmButtons=multi(sound,'调频收音',[
      ['上一台',()=>command({tune:-1})],['下一台',()=>command({tune:1})]
    ]);
    const fm=root('input');fm.type='number';fm.min='87.5';fm.max='108';fm.step='.1';fm.setAttribute('aria-label','FM 频率');
    fm.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')fm.blur()};
    fm.onchange=()=>command({tune:Math.round(+fm.value*10)*100});
    fmButtons.prepend(fm,root('small','','MHz'));
    const fmCard=root('div','k6-wide xm-fm');
    fmCard.setAttribute('role','group');fmCard.setAttribute('aria-label','FM 电台资料');
    const fmName=root('b'),fmRds=root('span'),fmText=root('div'),fmStamp=root('small');
    fmName.dataset.xm='fm-name';fmRds.dataset.xm='fm-rds';fmText.dataset.xm='fm-text';fmStamp.dataset.xm='fm-asof';
    const fmHead=root('div','xm-fm-head');fmHead.append(fmName,fmRds);
    fmCard.append(fmHead,fmText,fmStamp);sound.append(fmCard);
    const stationList=row(sound,'可接收','k6-wide xm-stations'),savedStations=row(sound,'收藏','k6-wide xm-stations');
    stationList.dataset.xm='fm-stations';savedStations.dataset.xm='fm-saved';
    function fmList(box,empty){
      let previous='',selected=null;
      return (list,khz)=>{
        const signature=JSON.stringify(list);
        if(previous!==signature){
          previous=signature;selected=null;
          box.replaceChildren(...(list.length?list.map(([k,n])=>{
            const b=button(oneD(k/1000)+' '+(n||''),()=>command({tune:k}));
            b.dataset.khz=String(k);return b
          }):[root('small','',empty)]));
        }
        if(list.length&&selected!==khz){
          selected=khz;
          list.forEach(([k],i)=>active(box.children[i],k===khz));
        }
      }
    }
    const drawStations=fmList(stationList,'暂无电台列表'),drawSaved=fmList(savedStations,'暂无 FM 收藏');
    let fmTime=0,fmWhen='';
    function paintFM(radio){
      const valid=Number.isFinite(radio?.khz),r=radio||{};
      const status=r.stale?'上次读数':r.active?'当前调频':valid?'上次选频':'等待读取';
      const label=valid?[status,oneD(r.khz/1000)+' MHz',r.name,r.local?'本机电台':''].filter(Boolean).join('  ·  '):'FM '+status;
      put(fmName,label);
      put(fmRds,r.rds===true?'RDS 开':r.rds===false?'RDS 关':'RDS 未报告');
      put(fmText,r.rds&&r.text?r.text:'');fmText.hidden=!fmText.textContent;
      if(fmTime!==r.asof){
        fmTime=r.asof;
        const dt=new Date(fmTime*1000);
        fmWhen=fmTime>0&&Number.isFinite(dt.getTime())?dt.toLocaleString('zh-CN',{hour12:false}):'';
      }
      const bench=Number.isFinite(r.benchKHz)?'台架选频 '+oneD(r.benchKHz/1000)+' MHz':'';
      const old=r.stale||r.origin!=='实时台架'||Date.now()-fmTime*1000>30000;
      const time=fmWhen?(old?'上次同步 ':'已同步 ')+fmWhen:'暂无台架同步时间';
      put(fmStamp,[r.origin,bench,time].filter(Boolean).join('  ·  '));
      if(valid&&document.activeElement!==fm)fm.value=oneD(r.khz/1000);
      drawStations(r.stations||[],r.khz);drawSaved(r.saved||[],r.khz);
    }
    const sourceHint=describe(sound);
    for(const [k,n] of Object.entries({sourceHint,radioText,audioButtons:audioButtons.parentElement,fmButtons:fmButtons.parentElement,fmCard,stationList:stationList.parentElement,savedStations:savedStations.parentElement})){
      if(n)n.dataset.ctl236=k
    }
    help236(sourceHint,buttons.sound);
    range(seat,'climate_left','左侧温度',16,28,.5,'°C');
    range(seat,'climate_right','右侧温度',16,28,.5,'°C');
    const localAudioSlot=document.createComment('local audio controls');
    sound.append(localAudioSlot);
    function xmAudio(){
      const panel=root('details','k6-wide xm-tools xm-audio');
      const title=root('summary','','主机声音回执'),picker=root('select'),controls=root('div','xm-control');
      const toggles=root('div','xm-control'),note=root('div','k6-hint'),wire=root('div','k6-hint xm-receipt');
      const cue=button('试听所选',()=>preview(picker.value));
      const touch=button('试听触摸',()=>preview('26')),welcome=button('试听迎宾',()=>preview('49'));
      const stop=button('停止试听',()=>silence('已停止试听'));
      cue.dataset.xm='preview';stop.dataset.xm='stop';
      picker.setAttribute('aria-label','XM 参考录音');
      controls.append(picker,cue,stop);toggles.append(touch,welcome);
      const compare=root('details','xm-compare');
      compare.append(root('summary','','参考录音 · XM'),root('div','k6-hint','手动试听仅在电脑播放，不会替代车机的触摸音或雷达音。'),controls,toggles,note);
      panel.append(title,wire);if(!lan)panel.append(compare);sound.append(panel);
      const buttons=[cue,touch,welcome,picker];
      const labels={'0':'安全提示','1':'CWA','2':'WA','3':'ETC 成功','4':'ETC 失败','5':'ETC 停止','6':'ETC 失败 2',
        '7':'普通提示','9':'重要提示','10':'紧急提示','13':'倒挡提示','16':'提示音示例','26':'触摸反馈','33':'泊车提醒',
        '36':'驾驶接管 3','37':'驾驶接管 2','38':'驾驶接管 1','40':'辅助驾驶启用','41':'辅助驾驶退出','42':'辅助驾驶可用',
        '43':'泊车辅助可用','44':'泊车辅助启用','45':'泊车辅助完成','46':'泊车辅助异常','49':'迎宾',
        'PDC_Front_Loop':'前部雷达 · 单次','PDC_Rear_Loop':'后部雷达 · 单次','TIK':'转向灯亮','TOK':'转向灯灭',
        'TIK_Short':'转向灯亮 · 短','TOK_Short':'转向灯灭 · 短'};
      let player=null,index=null,pulling=false,asking=false,stamp=0,currentRev='',retry=0;
      const enabled=()=>!lan&&onBus&&!done&&!document.hidden&&nowTab==='sound'&&!collapsed&&panel.open&&compare.open;
      const level=()=>current('muted')?0:Math.min(1,Math.max(0,(+current('volume')||0)/100));
      function silence(text){
        if(player){
          const p=player;player=null;p.onended=p.onerror=null;
          p.pause();p.removeAttribute('src');p.load()
        }
        stop.disabled=true;if(text)put(note,text);
      }
      function preview(id,manual=true){
        if(!enabled()||!index?.has(id))return;
        if(!level()){silence('当前音量为零或已静音');return}
        silence();
        const p=player=new Audio();stop.disabled=false;p.volume=level();
        const label=labels[id]||index.get(id);
        p.onended=()=>{if(p===player)silence(manual?'试听结束 · '+label:'')};
        p.onerror=()=>{if(p===player)silence('本地提示音暂不可用')};
        p.src=xmPath('run/f-xm-prompt',id);
        p.play().then(()=>{if(p===player&&manual)put(note,'试听中 · '+label)})
        .catch(()=>{if(p===player)silence('未能开始试听，请检查当前页面的声音权限')});
      }
      function visibility(){if(document.hidden)silence()}
      function disable(){
        for(const b of buttons)b.disabled=!index;
        if(!player)stop.disabled=true
      }
      disable();
      async function list(){
        if(asking||index||lan||!onBus||Date.now()<retry)return;
        asking=true;put(note,'正在读取 XM 参考录音');
        try{
          const d=await xmIndex('audio');
          if(done)return;
          index=new Map(d.clips);
          picker.replaceChildren(...d.clips.map(([id,name])=>{
            const n=root('option','',(/^\d+$/.test(id)?id.padStart(2,'0')+'  ':'')+(labels[id]||name));
            n.value=id;return n
          }));
          picker.value=index.has('16')?'16':picker.value;
          put(note,index.size+' 段 XM 参考录音 · 仅手动试听')
        }catch(e){retry=Date.now()+5000;put(note,e.message||'本机提示音库暂不可用')}
        finally{asking=false;disable()}
      }
      async function observe(){
        if(pulling||done||!onBus||document.hidden||performance.now()<stamp)return;
        pulling=true;stamp=performance.now()+680;
        try{
          joinParking();
          const data=await ctx.vehicleParking.read();
          if(done)return;
          const p=data.parking;
          put(wire,['网页监听 '+(p?.listeners??0),
            '雷达音流 '+(p?.voice?(p.voice.direction==='front'?'前方':'后方'):'无')].join('  ·  '))
        }catch(e){put(wire,e.message||'主机回执暂不可用')}
        finally{pulling=false}
      }
      panel.ontoggle=()=>{if(panel.open){observe();if(compare.open)list()}else silence()};
      compare.ontoggle=()=>{if(enabled())list();else silence()};
      document.addEventListener('visibilitychange',visibility);
      return {poll(m){
        if(currentRev!==m.revision){currentRev=m.revision;silence()}
        if(player){player.volume=level();if(!player.volume||!enabled())silence()}
        if(panel.open&&nowTab==='sound'&&!collapsed){if(enabled())list();observe()}
      },stop(){
        silence();document.removeEventListener('visibilitychange',visibility)
      }}
    }
    const xmPlayer=solo?{stop(){}}:xmAudio();
    if(solo){
      for(const el of [buttons.wheel,buttons.sound,buttons.pdc,viewLayout,rawBox])if(el)el.hidden=true;
      dock.classList.add('dl-solo');
    }
    const pdc=root('details','k6-wide');
    sonar.append(pdc);const pdcInfo=describe(sonar);
    pdcInfo.dataset.ctl236='pdcInfo';
    let pdcData=null,pdcAt=0,pdcBusy=false,pdcAgain=false,pdcSerial=0,lastVolume=null;
    const speaker=Object.create(ctx);
    const joinParking=()=>{if(!ctx.vehicleParking)selectTab('cicVehicle145',false)};
    const issuePDC=async(k,v)=>{
      const scope=state?.revision;
      pdcSerial++;
      try{
        joinParking();if(k==='sensors')await xmPark.original();
        if(done||scope!==state?.revision||!onBus)return;
        await ctx.pdcIssue?.(k,v)
      }
      catch(e){put(pdcInfo,e.message||'雷达控制失败')}
      finally{if(!done&&scope===state?.revision){pdcSerial++;pdcAt=0;pullPdc(true)}}
    };
    speaker.pdcIssue=issuePDC;
    const renderPDC=solo?()=>{}:parking157(pdc,issuePDC,speaker);
    function xmParking(){
      const panel=root('details','k6-wide xm-tools xm-park');
      const title=root('summary','','扩展场景 · 28 分区换算为 8 探头');
      const callouts=root('div','k6-hint','前后各 8 区，左右各 6 区。按最近障碍换算，主机实际接收前后各 4 路。');
      const note=root('div','k6-hint xm-receipt'),areas=root('div','xm-control'),knobs=root('div','xm-zones');
      const edit=root('div','xm-control'),steps=root('div','xm-control'),presets=root('div','xm-control');
      const guide=root('div','xm-control'),readout=root('div','k6-hint'),bar=root('input'),cm=root('input');
      const region=[['前方',0,8],['后方',8,8],['左侧',16,6],['右侧',22,6]];
      const scenes=[
        ['前方墙面',0,{0:68,1:62,2:49,3:38,7:38,6:49,5:62,4:68}],
        ['后方墙面',1,{8:80,9:64,10:49,11:38,15:38,14:49,13:64,12:80}],
        ['左后立柱',1,{8:41,9:21,10:59}],['右后立柱',1,{12:41,13:21,14:59}],
        ['前后夹车',1,{2:61,3:42,6:61,7:42,10:45,11:26,14:45,15:26}],
        ['两侧窄位',2,{16:66,17:51,18:43,19:43,20:51,21:66,22:54,23:32,24:24,25:24,26:32,27:54}]];
      let side=1,which=-1,zones=Array(28).fill(0),path=-1,revision='',sending=null,scheduled=0,valid=false;
      let queue=[],version=0,last=0,redraw=0;
      const whole=button('整排调节',()=>{which=-1;draw()});
      const rows=region.map(([name],i)=>{
        const b=button(name,()=>{side=i;which=-1;mount()});b.dataset.area=i;areas.append(b);return b
      });
      const change=()=>{if(panel.open)pullPdc(true)};
      panel.ontoggle=change;
      const stat=n=>n?n+' cm':'无';
      function draw(){
        for(const [i,[name,start,n]] of region.entries()){
          const set=zones.slice(start,start+n).filter(Boolean);
          active(rows[i],i===side);put(rows[i],name+' · '+stat(set.length?Math.min(...set):0));
        }
        const [name,start,count]=region[side];
        for(const b of knobs.children){
          const id=Number(b.dataset.zone);
          active(b,id===which);b.dataset.hit=zones[id]?'1':'0';
          put(b.lastElementChild,stat(zones[id]))
        }
        active(whole,which<0);
        const n=which<0?Math.min(...zones.slice(start,start+count).map(x=>x||255)):zones[which];
        if(document.activeElement!==bar)bar.value=n===255?0:n;
        if(document.activeElement!==cm)cm.value=n===255?0:n;
        for(const b of guide.querySelectorAll('button'))active(b,Number(b.dataset.guide)===path);
        put(readout,name+' · '+(which<0?'整排':knobs.querySelector('[data-zone="'+which+'"]')?.firstElementChild?.textContent||'')+'  ·  0 表示无障碍物')
      }
      function mount(){
        const [,start,count]=region[side];
        knobs.replaceChildren(...Array.from({length:count},(_,i)=>{
          const id=start+i,b=button('',()=>{which=id;draw()});
          const title=side<2?(i<4?'左':'右')+(i%4+1):['前 1','前 2','中 1','中 2','后 1','后 2'][i];
          b.dataset.zone=id;b.append(root('span','',title),root('small'));return b
        }));
        draw()
      }
      function flush(){
        clearTimeout(scheduled);scheduled=0;
        if(sending||!queue.length||done||!onBus||!state?.revision||revision!==state.revision)return;
        const body=queue.shift(),at=version,scope=revision;last=performance.now();
        sending=IDE.api(xmPath('input/f-xm-park',null,scope),{body})
          .then(d=>{
            if(!done&&scope===state?.revision&&at===version&&!queue.length)paintParking(d,true)
          }).catch(e=>{
            if(!done&&scope===state?.revision)put(note,e.message||'泊车模块未接收')
          }).finally(()=>{
            sending=null;
            if(done)return;
            if(queue.length)flush();else if(scope===state?.revision){pdcSerial++;pdcAt=0;pullPdc(true)}
          })
      }
      function send(body,final=true){
        if(done||!onBus||busy()||!valid||revision!==state?.revision)return;
        // Each command contains the complete current state of one control.
        // Keep at most one pending 28-zone sample and one pending guide.
        queue=queue.filter(p=>('zones' in p)!==('zones' in body));
        queue.push(body);++version;++pdcSerial;
        if(!sending){
          const delay=final?0:Math.max(0,55-(performance.now()-last));
          if(delay&&!scheduled)scheduled=setTimeout(flush,delay);
          else if(!delay)flush()
        }
      }
      function adjust(n,final=true){
        const val=Math.max(0,Math.min(250,Math.round(Number(n)||0)));
        const [,start,count]=region[side];
        if(which<0)zones.fill(val,start,start+count);else zones[which]=val;
        cm.value=bar.value=val;
        if(final){cancelAnimationFrame(redraw);redraw=0;draw()}
        else if(!redraw)redraw=requestAnimationFrame(()=>{redraw=0;if(!done)draw()});
        send({zones:zones.slice()},final)
      }
      for(const el of [cm,bar]){
        el.type=el===bar?'range':'number';el.min=0;el.max=250;el.step=1;
        el.setAttribute('aria-label',el===bar?'障碍物距离滑块':'障碍物距离（厘米）');
        el.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')el.blur()};
        el.onchange=()=>adjust(el.value)
      }
      bar.oninput=()=>adjust(bar.value,false);
      edit.append(bar,cm,root('span','','cm'));
      for(const [name,value] of [['无',0],['远 120',120],['中 70',70],['近 40',40],['极近 20',20]]){
        const b=button(name,()=>adjust(value));b.dataset.cm=value;steps.append(b)
      }
      for(const [i,[name,s,fields]] of scenes.entries()){
        const b=button(name,()=>{side=s;which=-1;zones=Object.assign(Array(28).fill(0),fields);mount();send({zones:zones.slice()})});
        b.dataset.scene=i;presets.append(b)
      }
      const clear=button('清空全部',()=>{zones.fill(0);draw();send({zones:zones.slice()})});clear.dataset.scene='clear';presets.append(clear);
      for(const [direction,title,map] of [
        ['left-right','分区左右镜像',i=>i<16?i^4:i<22?i+6:i-6],
        ['front-back','分区前后镜像',i=>i<16?i^8:i<22?37-i:49-i]
      ]){
        const b=button(title,()=>{
          if(!valid||busy()||revision!==state?.revision)return;
          zones=zones.map((_,i)=>zones[map(i)]);
          draw();send({zones:zones.slice()})
        });
        b.dataset.mirror=direction;presets.append(b)
      }
      const park=button('回到 P 挡',async()=>{
        if(pdcData?.gear===1)await issuePDC('reverse',false);
        if(revision===state?.revision&&onBus)set({gear:'P',speed:0,rpm:current('terminal')===85?800:0})
      });
      park.dataset.xm='park';steps.append(park);
      guide.append(root('span','','轨迹线'));
      for(const [i,name] of [[0,'关闭'],[1,'向左'],[2,'回正'],[3,'向右'],[-1,'跟随车机']]){
        const b=button(name,()=>send({guide:i}));b.dataset.guide=i;
        b.setAttribute('aria-label',i===0?'关闭轨迹线':'轨迹'+name);guide.append(b)
      }
      const help=root('div','k6-hint','轨迹仅用于模拟倒车影像。选择“跟随车机”可恢复原车菜单设置。');
      panel.append(title,callouts,areas,knobs,readout,edit,steps,presets,guide,help,note);
      areas.append(whole);sonar.append(panel);panel.hidden=lan;mount();
      function paintParking(d,own=false){
        if(!d||done||(!own&&(scheduled||sending||queue.length)))return;
        if(!Array.isArray(d.sensors)||d.sensors.length!==8)return;
        valid=true;revision=state?.revision;
        const exact=Array.isArray(d.xmZones)&&d.xmZones.length===28;
        if(exact)zones=d.xmZones.slice();
        else if(d.xmAwaiting){
          put(note,'正在同步车机探头读数');
          draw();return
        }else{
          // A legacy sample has no independent side readings. Expand the
          // eight front/rear pairs only, then leave the twelve sides unset.
          zones=[0,0,1,1,3,3,2,2,4,4,5,5,7,7,6,6].map(i=>d.sensors[i]===255?0:Math.max(1,d.sensors[i])).concat(Array(12).fill(0))
        }
        path=d.xmGuide??-1;
        const out=d.sensors.map(x=>x===255?'—':x).join(' / ');
        const camera=d.camera?.active?(d.camera?.displayed?'模拟影像已合成':'倒车影像工作中'):'倒车影像未打开';
        put(note,(exact?'28 区已换算':'当前为 8 探头输入')+' · 车机探头 '+out+' cm · '+camera);
        draw()
      }
      const invalidate=()=>{
        clearTimeout(scheduled);cancelAnimationFrame(redraw);scheduled=redraw=0;
        queue=[];version++;pdcSerial++;valid=false
      };
      return {paint:paintParking,original(){invalidate();return sending},stop:invalidate,
        changed(m){if(m.revision!==revision){
          invalidate();revision=m.revision;zones.fill(0);path=-1;pdcData=null;pdcAt=0;draw()
        }}}
    }
    const xmPark=solo?{stop(){}}:xmParking();
    let prevFeedback=null;
    function wrapFeedback(){
      const cb=ctx.pdcFeedback;
      if(!cb||cb===prevFeedback||!speaker.pdcFeedback)return;
      prevFeedback=ctx.pdcFeedback=(d)=>{cb(d);if(!done&&nowTab==='pdc')speaker.pdcFeedback(d)};
    }
    async function pullPdc(force=false){
      if(done||solo||nowTab!=='pdc'||!onBus||(!force&&(document.hidden||collapsed||Date.now()-pdcAt<600)))return;
      if(pdcBusy){if(force)pdcAgain=true;return}
      const scope=state?.revision,serial=pdcSerial;
      pdcBusy=true;pdcAt=Date.now();
      try{
        joinParking();wrapFeedback();
        // Use only the same controller's recent successful read. Never cache a forced acknowledgement.
        const data=(!force&&ctx.vehicleParking?.freshParking?.(environment,180,state?.instance))||await IDE.api('/api/run/f-parking'+base);
        if(done||!data?.parking||scope!==state?.revision||serial!==pdcSerial||nowTab!=='pdc')return;
        pdcData=data.parking;renderPDC(pdcData,{terminal:current('terminal')});xmPark.paint(pdcData);
        put(pdcInfo,(pdcData.active?'雷达工作中':'雷达待机')+'  ·  '+(pdcData.sensors?.length||0)+' 个区域  ·  与中控共用挡位和距离');
      }catch(e){if(!done)put(pdcInfo,e.message||'雷达暂不可用')}
      finally{
        pdcBusy=false;
        if(pdcAgain){pdcAgain=false;pullPdc(true)}
      }
    }
    let wheelText='';
    const namesByKey=Object.fromEntries(keyGroups.flatMap(x=>x[1]));
    const oneD=n=>Number(n||0).toFixed(1);
    const modeNames={comfort:'舒适',comfort_plus:'舒适+',eco:'ECO PRO',eco_plus:'ECO PRO+',sport:'运动',sport_plus:'运动+'};
    const dataShown=(v,m)=>{
      k6Hide(strip,!v?.panel||face==='hu'||face==='hud');
      if(strip.hidden)return;
      const mi=v.distance_unit==='mi',unit=mi?'mi':'km',scl=mi?.621371:1;
      const rate=v.range_unit==='mi'?.621371:1,rateLabel=v.range_unit==='mi'?'mph':'km/h';
      const rounded=n=>Math.round((n||0)*scl);
      const more=[],alerts=[];
      const motor=v.power_auto?(m.aux?.modelPower??v.throttle):v.power;
      put(velocity,String(Math.round(v.speed*rate)));put(speedUnit,rateLabel);k6Hide(speedLine,!v.show_speed);
      put(gearNow,v.gear+(['D','S','M'].includes(v.gear)?v.gear_number:''));
      k6Prop(strip.dataset,'style',v.layout);strip.classList.toggle('dl-m',m.kind===M);
      if(v.view_page==='power'){
        more.push(m.kind===I?(motor<0?'回收 ':'输出 ')+Math.abs(motor)+'%':'功率 '+motor+'%');
        if(m.kind===I)more.push('电量 '+v.battery+'%','纯电 '+rounded(v.electric_km)+' '+unit);
        else more.push('踏板 '+v.throttle+'%');
      }else if(v.view_page==='guide'){
        const nav=m.head?.nav||m.head?.navigation||m.head?.guidance;
        more.push(!v.guide?'引导关闭':nav?.dist!=null?'下个路口 '+nav.dist+' '+(['km','mi','','m','yd','ft'][nav.unit]||''):'未收到路线引导');
      }else if(v.view_page==='assist'){
        more.push(...[modes[v.assist&7]||'驾驶辅助关闭',v.auto_hold?'AUTO H':'',v.auto_beam?'自动远光':''].filter(Boolean));
      }else if(v.trip_view){
        if(v.show_distance)more.push('行程 '+oneD(v.trip_km*scl)+' '+unit);
        if(v.show_avg_speed)more.push('平均 '+oneD(v.avg_speed*rate)+' '+rateLabel);
        if(v.show_average)more.push('平均 '+oneD(v.average)+' L/100 km');
        if(v.show_instant)more.push('瞬时 '+oneD(v.instant_l100??v.consumption)+' L/100 km');
        if(v.show_average&&v.trip_auto&&Number.isFinite(v.fuel_used_l))more.push('本程用油 '+v.fuel_used_l.toFixed(2)+' L');
        if(v.show_range)more.push('续航 '+rounded(v.range_km)+' '+unit);
        if(v.show_engine)more.push('水温 '+v.coolant+' °C');
      }else{
        if(v.show_mode)more.push(modeNames[driveDisplay(v.drive_mode,m.kind)]);
        more.push(v.rpm+' rpm');
        if(v.show_range)more.push('续航 '+rounded(v.range_km)+' '+unit);
        if(v.show_temp)more.push(v.outside+' °C');
        if(v.show_eco&&m.kind===I){
          more.push('电量 '+v.battery+'%','纯电 '+rounded(v.electric_km)+' '+unit);
          if(v.charge_target<=100)more.push('保持 '+v.charge_target+'%');
        }
        if(v.show_power&&(m.kind===I||!v.power_auto||v.layout==='data'))more.push(m.kind===I&&motor<0?'回收 '+Math.abs(motor)+'%':'功率 '+motor+'%');
        if(v.layout==='data'){
          if(v.show_distance)more.push('行程 '+oneD(v.trip_km*scl)+' '+unit);
          if(v.show_average)more.push(oneD(v.average)+' L/100 km');
          if(v.show_avg_speed)more.push('平均 '+oneD(v.avg_speed*rate)+' '+rateLabel);
          if(v.show_instant)more.push('瞬时 '+oneD(v.instant_l100??v.consumption)+' L/100 km');
          if(v.show_engine)more.push('水温 '+v.coolant+' °C');
          if(v.show_mdrive&&m.kind===M&&m.profile?.actual?.M_VEHICLE===1)more.push('换挡速度 '+v.drivelogic);
          more.push('总计 '+rounded(v.odometer)+' '+unit);
        }
      }
      const trip=m.head?.navigation||m.head?.guidance||m.head?.nav;
      if(trip&&v.guide){
        if(v.show_route&&trip.road)more.push(trip.road);
        if(v.show_dest&&trip.remainingKm!=null)more.push('距目的地 '+rounded(trip.remainingKm)+' '+unit);
        if(v.show_eta&&trip.eta)more.push('到达 '+trip.eta);
      }
      if(v.show_shiftlamp&&v.shift_flash)alerts.push('换挡提示');
      if(v.assist&7)alerts.push(modes[v.assist&7]+' '+Math.round(v.cruise*rate)+' '+rateLabel+(v.assist&8?' 暂停':'')+((v.assist&7)>=3?' · '+(1+((v.assist>>4)&3))+' 档':'')+(v.assist&64?' 前车':''));
      if(v.traffic)alerts.push(['','左侧来车','右侧来车','两侧来车'][v.traffic]);
      if(v.brake||v.auto_hold)alerts.push(v.brake?'驻车制动':v.auto_hold===2?'自动驻车':'AUTO H');
      if(v.auto_beam)alerts.push('自动远光');
      if(v.tyre_warning)alerts.push('胎压低');
      if(v.service)alerts.push(['','保养将到期','保养到期','无保养数据'][v.service]);
      const unbuckled=[0,4,6,8].filter(n=>((v.belts>>n)&3)===1).length;
      if(unbuckled)alerts.push('未系 '+unbuckled+' 座');
      const doors=['door_fl','door_rl','door_rr','hood','trunk'].filter(k=>v[k]).length;
      if(doors)alerts.push('开启 '+doors+' 处');
      put(message,more.slice(0,v.layout==='focus'?2:20).join('   ·   '));put(alarm,alerts.join('   ·   '));
      k6Hide(alarm,!alerts.length);
      const now=new Date(),minutes=now.getMinutes(),hours=now.getHours();
      const digits=String(hours).padStart(2,'0')+':'+String(minutes).padStart(2,'0');
      const date=v.show_date&&(v.layout==='data'||v.trip_view)?(now.getMonth()+1)+'月'+now.getDate()+'日 ':'';
      put(health,date+(v.show_clock&&!v.analog_clock?digits:''));
      k6Hide(analog,!(v.analog_clock&&v.show_clock));
      if(!analog.hidden&&analog.title!==digits){
        analog.title=digits;analog.setAttribute('aria-label',digits);
        analog.style.setProperty('--min',minutes*6+'deg');
        analog.style.setProperty('--hr',((hours%12)*30+minutes*.5)+'deg');
      }
      k6Hide(bodyNow,true);
    };
    function currentProfile(p){
      const m=p.theme==='m',g=p.chassis==='G';
      const model=p.resource?.model||p.actual?.BAUREIHE;
      const name=g?(model||((id6&&m)?'F90':'G30')):'F15';
      return name+' · '+(m?(id6?'M 主题':'M 仪表模式'):'标准仪表')
    }
    let titled=null;
    function applyTitle(){
      if(!titled||done||!evo||lan)return;
      const bar=top.closest('.run-page')?.querySelector('.rb-env');
      if(!bar)return;
      const detail=bar.querySelector(':scope > .muted.small');
      const title=detail?.previousElementSibling;
      if(!title||title.tagName!=='SPAN')return;
      const id=id6?'ID6':'ID5',model=titled.resource?.model||titled.actual?.BAUREIHE;
      if(!model)return;
      const carName=model==='F90'?'BMW M5':model==='G30'?'BMW 5 系':'BMW X5';
      const caption=carName+' '+model+' · '+id;
      put(title,caption);put(detail,titled.theme==='m'?(id6?'M 主题':'M 仪表模式'):'标准仪表');
      const nav=document.getElementById('nav-run-name');
      if(nav&&IDE.state?.running===environment)put(nav,caption);
    }
    const titleOff=!lan&&evo&&typeof IDE.on==='function'?IDE.on('state',applyTitle):null;
    function sync(m){
      if(done||!m)return;
      if(fHU){
        for(const o of options.options)o.hidden=o.disabled=!['6wb','i8'].includes(o.value);
        if(options.selectedOptions[0]?.disabled)options.value='6wb';
      }
      const p=m.profile;
      const isNew=!!p?.version;
      if(evo){
        k6Hide(baseLine,!isNew);
        if(p){
          titled=p.applied&&p.custom?p:null;applyTitle();
          const change=(m.instance||'')+'/'+p.chassis+'/'+p.theme;
          if(!picked||source!==change){picked={...p};source=change;manual=false}
          for(const [b,key,v] of pageButtons){
            active(b,picked[key]===v);k6Disable(b,busy()||pending);
          }
          const changed=!same(m);
          put(badgeHU,id6?'ID6':'ID5');
          put(hint,pending?'正在切换中控':p.reason||p.pending?'正在连接 '+(names[p.pending]||'仪表'):changed?
            currentProfile(p)+'  →  '+currentProfile({theme:picked.theme,chassis:picked.chassis}):'');
          if(p.reason)put(hint,p.reason);
          k6Hide(ap,!changed&&!pending);k6Disable(ap,pending||busy()||writing||!m.instance);
          k6Hide(undo,!p.custom||pending||changed);k6Disable(undo,busy()||writing||!m.instance);
          if(changed)k6Hide(boot,true);
          top.classList.toggle('dl-dirty',changed);
        }
      }
      syncVersion(m);
      if(!solo)desktopPane.poll(m);
      if(!isNew){k6Hide(strip,true);pair.classList.remove('dl-sleep','dl-fade');cinematic=false;return}
      const pixels213=m.screens?.cluster;
      if(m.state==='on'&&Number.isFinite(pixels213?.visible)&&face!=='hud'){
        timer.hidden=false;
        put(timer,pixels213.age>1.5?'仪表画面保持':m.fps>0?'仪表 '+oneD(m.fps)+' 新帧/秒':'仪表画面保持');
        k6Prop(timer,'title','原生分辨率下，相邻完整画面 RGB 不同才计一帧。网页最近接收 '+oneD(fps)+' 帧/秒。');
      }else{
        k6Prop(timer,'title','网页最近接收的仪表帧数，包含内容相同的画面。');
        if(m.state==='on'&&statsAt&&performance.now()-statsAt>2600)put(timer,'仪表画面保持')
      }
      const phase=m.aux?.wakeTo,term=m.values?.terminal;
      if(m.kind&&term!=null){
        if(phase!=null)cinematic=true;
        // ACC is radio-ready. A pending shutdown is not a terminal-off signal.
        const sleeping=cinematic&&term===0&&phase!==85;
        pair.classList.toggle('dl-fade',cinematic);
        pair.classList.toggle('dl-sleep',sleeping);
        k6Hide(powerLine.children[0],phase===0||term===0&&phase==null);
        k6Hide(powerLine.children[1],phase===85||term>=69&&phase==null);
        put(powerHint,phase===0?'正在关闭双屏':phase===85?'正在唤醒双屏':
          term===0?'已关闭':term===65?'附件已开启':term===69?'已点火':'已启动');
        if(phase==null&&term>=69)cinematic=false;
      }
      k6Hide(faces.hud,m.kind===I||solo&&!m.screens?.hud);
      if((m.kind===I||solo&&!m.screens?.hud)&&face==='hud')show(solo?'cluster':'both');
      if(!solo&&m.kind===I&&m.state!=='error'&&!(fault&&Date.now()<lastAction)){
        const rec=m.i8?.spi;
        put(info,m.state==='on'?'i8 · I12  ·  CAN '+Object.keys(m.can?.rx||{}).length+' 路  ·  '+(m.i8?.link?.drive?.received?'图形处理器已接收':'原厂系统初始化'):'i8 · I12  ·  正在启动双处理器  '+Math.floor(m.seconds||0)+' 秒');
      }
      k6Hide(goSettings,!collapsed&&!zoom);
      const summary=m.kind&&m.state==='on'&&!(fault&&Date.now()<lastAction);
      top.classList.toggle('dl-ready',!!summary);
      k6Prop(title,'title',summary?info.textContent:'选择联动仪表');
      if(!solo){xmPark.changed(m);xmPlayer.poll(m)}
      if(m.kind&&m.values&&collapsed){syncLayout(m.revision,m.values.view_layout);dataShown(m.values,m)}
      if(m.profile?.pending&&!m.kind)put(info,'中控就绪后自动启动 '+(names[m.profile.pending]||'仪表'));
      if(!m.kind){oldSeq=0;fps=0;frames=0;timer.hidden=true}
    }
    function syncLayout(revision,layout){
      const signature=revision+'|'+layout;
      if(signature!==viewSignature){
        if(!viewSignature.startsWith(revision+'|')){editing=null;drawWheel()}
        viewSignature=signature;
        k6Prop(pair.dataset,'presentation',layout||'wide');
        if(solo)return;
        if(layout==='single'&&face==='both')show('cluster');
        else if(layout!=='single'&&face==='cluster')show('both');
      }
    }
    function updateAdvanced(m){
      if(!m?.values||!m?.profile?.version)return;
      const v=m.values,p=m.profile,st=m.settings;
      console6.update181?.(v);
      syncLayout(m.revision,v.view_layout);
      // Pinned vehicle controls still receive current values while another sheet is open.
      if(nowTab!=='drive'&&console6.classList.contains('dashboard179')){
        for(const render of items.get(pages.drive)||[])render(v)
      }
      k6Hide(mileage,false);k6Hide(rate,false);k6Hide(odo,false);k6Hide(temp,false);k6Hide(belts,false);
      if(nowTab==='drive'||console6.classList.contains('dashboard179')){
        k6Hide(extraModes,m.kind===I);
        k6Hide(modePlus,m.kind===I);
        const fb=m.feedback||{};
        const speed=fb.speed==null?'—':oneD(fb.speed);
        put(fSpeed,speed+' km/h');
        put(fRpm,(fb.rpm==null?'—':Math.round(fb.rpm))+' rpm');
        put(fGear,v.shift_auto&&v.shift_level?'换挡灯 '+v.shift_level+' / 15':'');
        put(fSrc,fb.channel||'连接中');
        k6Prop(fdb,'title','读取仪表处理器之间的报文。仪表按本车编码修正车速。');
      }
      k6Hide(mag,true);
      put(bodyhint,'车身与灯光共用一组输入。开门、驻车与转向信号会随仪表一起切换。');
      put(fuelhint,solo?'里程、续航随本地行驶信号更新。':'行车电脑数据同步到已订阅的中控。原厂仪表的可见项目取决于该车型。');
      dataShown(v,m);
      if(m.kind===I){
        put(detail,'i8 的驾驶模式为舒适、运动和 ECO PRO。');
      }
      if(nowTab==='wheel'){
        put(ret,'方向盘  ·  '+names[m.kind]);
        put(keyText,(m.aux?.latest?'最近按键   '+(namesByKey[m.aux.latest]||m.aux.latest)+'   ·   ':'')+'旋钮控制中控，BC 发送至当前仪表。语音键发送 PTT 按下与松开。');
      }
      reportInputs(m);
      if(solo){
        const board=m.kind===I?'i8 I12':names[m.kind]||'仪表';
        put(detail,board+' · 车速、转速和挡位由仪表处理。');
      }
      if(nowTab==='seats'){
        seatKeys.forEach(([b,t,i])=>{const j=(v.belts>>(2*i))&3;put(b,t+' · '+['空座','未系','已系'][j]);active(b,j===2);b.classList.toggle('dl-warning',j===1)});
      }
      if(nowTab==='power'&&m.kind===I){
        put(energyEstimate,m.kind===I?'电量 '+v.battery+'%   ·   纯电续航 '+v.electric_km+' km':'');
        put(electricHint,m.kind===I?'模拟目标 '+(v.charge_target>100?'已关闭':v.charge_target+'%')+'   ·   进度 '+v.econtrol_level+'%':'');
      }
      if(nowTab==='assist'){
        const n=v.assist||0,ready=assistReady(),speed=v.cruise||80;
        [...choices.children].forEach((b,i)=>{active(b,(n&7)===i);b.disabled=!ready});
        const [mode,commit,pause,gap,front]=keys.children;
        mode.disabled=!ready;active(mode,n&128);commit.disabled=!ready||!(n&128);pause.disabled=!ready||!(n&7);gap.disabled=front.disabled=!ready||(n&7)<3;
        active(pause,n&8);active(front,n&64);put(pause,n&8?'恢复':'暂停');put(gap,'车距 '+(1+((n>>4)&3))+' 档');
        cruiseSlide.disabled=cruiseField.disabled=!ready;
        if(!v.cruise&&document.activeElement!==cruiseField){cruiseSlide.value=cruiseField.value='80'}
        cruiseKeys.forEach((b,i)=>{b.disabled=!ready||(i<2?speed<=30:i<4?speed>=210:!(v.speed>=30&&v.speed<=210))});
        put(cruiseReadout,speed+' km/h');
        put(cruiseNote,!ready?'点火或启动后可调节':modes[n&7]+(n&128?' · 选择中':n&8?' · 暂停':n?'  ·  '+speed+' km/h':'')+'   ·   显示模拟，不会自动改变输入车速');
      }
      const mDriveEnabled=m.kind===M&&p?.actual?.M_VEHICLE===1;
      k6Hide(instrumentItems.lastElementChild.children[3],!mDriveEnabled);
      if(nowTab==='display'){
        if(cicHU){
          const word=parseInt(st?.values?.['702'],16);
          for(const [b,bit] of cicKeys){
            const valid=Number.isFinite(word);
            active(b,valid&&!!(word&bit));
            b.setAttribute('aria-pressed',String(valid&&!!(word&bit)));
            k6Disable(b,!valid||writing||busy()||(!st?.cicMenu&&[64,1024].includes(bit)));
          }
        }
        const from=st?.recent?.slice().reverse().find(r=>r.origin==='hu');
        put(direct,solo?'仅仪表 · 使用本地车辆信号':(actualUnit.textContent||names[m.kind]||'')+'   ·   '+(from?'中控写入 '+from.at+'  '+from.fn:'已连接中控'));
        const memory=m.presentation;
        put(linkStatus,cicHU?'与 CIC「设置 › 信息显示」同步。实际显示内容取决于当前仪表。':(memory?.error|| (memory?.writing?'保存中':memory?.known?'已保存到当前驾驶模式':'更改后按驾驶模式保存'))+'   ·   原厂画面按车型显示。数据栏可单独隐藏。');
        if(rawBox.open)put(rawLine,JSON.stringify({中控写入:st?.received||0,当前报文:st?.values,收发计数:st?.traffic,最近操作:st?.recent,仪表发送:m.most?.settingsTx,仪表回复:m.most?.settingsRx,启动编码:p?.actual},null,2));
      }
      if(nowTab==='sound'){
        const radio=m.radio,media=m.head?.media||{};
        const fmInfo=radio?.khz?'FM '+oneD(radio.khz/1000)+' MHz'+(radio.stale?'（上次读数）':''):radio?.stale?'FM 等待读取':'';
        put(radioText,[media.source,media.title,media.artist,fmInfo,v.muted?'静音':'音量 '+v.volume+'%'].filter(Boolean).join('   ·   '));
        paintFM(radio);
        [...audioButtons.children].forEach((b,i)=>b.hidden=!!(i>0&&i<4&&!m.aux?.media&&!desktopPane.linked()));
        put(sourceHint,m.aux?.media?'使用当前中控的前排音源、空调和音量。台架仅同步电台文字，收藏随车机更新。':'音源键打开中控媒体菜单。FM 只同步电台文字，音量控制网页提示音。温度为模拟读数。');
      }
      if(nowTab==='pdc')pullPdc();
      if(nowTab==='bus'){
        const seen=m.i8?.spi;
        put(meterInfo,(seen?'I12   ·   '+seen.records+' 条消息   ·   CAN 处理器 '+oneD(seen.speed)+' km/h '+(seen.rpm||0)+' rpm  ·  图形处理器已接收 '+(m.i8?.link?.drive?.received||0)+' 条   ·   溢出 '+m.i8.overflow+'   ·   ':'')+
          '图像编码 '+oneD(m.aux?.encMs)+' ms   ·   647 仅供模拟器使用。报文回读与原厂界面是否显示分开记录。');
      }
      const val=v.muted?0:v.volume;
      if(!m.aux?.media&&lastVolume!==val){if(lastVolume!=null)ctx.pdcVolume?.(val);lastVolume=val}
    }
    const records=[];
    // Present a decoded JPEG at its original resolution. Scaling a changing
    // 1920px image directly in a half-width <img> can block Chromium's UI.
    const surface=root('canvas','dl-native');
    surface.hidden=true;
    surface.setAttribute('role','img');
    display.after(surface);
    let raster,disabled=false;
    function fallback(){
      surface.hidden=true;surface.width=1;surface.height=1;
      display.style.visibility='';display.removeAttribute('aria-hidden');
    }
    function present(){
      const w=display.naturalWidth,h=display.naturalHeight;
      if(disabled||!w||!h||face==='hu')return;
      try{
        if(!raster)raster=surface.getContext('2d',{alpha:false,desynchronized:true});
        if(!raster||raster.isContextLost?.()){fallback();return}
        if(surface.width!==w||surface.height!==h){
          surface.width=w;surface.height=h;
          surface.setAttribute('aria-label',face==='hud'?'原厂抬头显示':'原厂仪表画面')
        }
        raster.drawImage(display,0,0);
        if(surface.hidden){display.style.visibility='hidden';display.setAttribute('aria-hidden','true');surface.hidden=false}
      }catch(e){disabled=true;fallback()}
    }
    const visibility=new MutationObserver(()=>{if(display.hidden)fallback()});
    visibility.observe(display,{attributes:true,attributeFilter:['hidden']});
    function frameRead(){
      if(done||display.hidden||document.hidden||!state?.kind)return;
      const now=performance.now();
      present();
      if(!ageStart||state.revision!==wheelText||now-statsAt>2400){
        ageStart=now;frames=0;wheelText=state.revision;fps=0;timer.hidden=true;records.length=0;
      }
      if(seq!==oldSeq&&seq){
        oldSeq=seq;frames++;records.push([now,seq]);if(records.length>720)records.splice(0,180);
        if(now-ageStart>1500){
          fps=1000*(frames-1)/(now-ageStart);ageStart=now;frames=1;
          if(!Number.isFinite(state?.screens?.cluster?.visible)||face==='hud'){
            timer.hidden=false;put(timer,(face==='hud'?'HUD':'仪表')+'接收 '+oneD(fps)+' 帧/秒')
          }
        }
      }
      statsAt=now;
    }
    display.addEventListener('load',frameRead);
    Object.defineProperty(display,'frameHistory',{get:()=>records.slice()});
    return {sync,update:updateAdvanced,stop(){
      desktopPane.stop();xmPark.stop();xmPlayer.stop();frameQueue.stop();display.removeEventListener('load',frameRead);
      titleOff?.();visibility.disconnect();surface.remove();
    }};
  }
  const dlUI=attachIDrive();
  // A pending JPEG may be superseded. Never replace an image that Chromium
  // is still decoding on every arrival, since that can starve the load event.
  function createFrameQueue(){
    let decoding=false,pending=null,drainTask=0,assigned=0,loaded=0,received=0;
    let replaced=0,timeouts=0,errors=0,latest=0,lastMs=0,worstMs=0;
    function clearPending(){
      if(pending)URL.revokeObjectURL(pending.url);
      pending=null
    }
    function assign(number,url){
      const previous=oldURL;
      seq=number;oldURL=url;decoding=true;assigned=performance.now();
      display.src=url;if(display.hidden)display.hidden=false;if(!note.hidden)note.hidden=true;frameErrors=0;
      if(previous)URL.revokeObjectURL(previous)
    }
    function receive(number,url){
      received++;latest=number||0;
      if(decoding&&performance.now()-assigned>1800){timeouts++;decoding=false}
      if(pending){replaced++;clearPending()}
      if(decoding||drainTask)pending={number:latest,url};
      else assign(latest,url)
    }
    function complete(ev){
      if(!decoding||done||display.hidden)return;
      decoding=false;
      if(ev.type==='load'){
        loaded++;lastMs=Math.round((performance.now()-assigned)*10)/10;
        worstMs=Math.max(worstMs,lastMs)
      }else errors++;
      if(pending&&!drainTask)drainTask=setTimeout(()=>{
        drainTask=0;
        if(done||display.hidden||!pending){clearPending();return}
        const image=pending;pending=null;assign(image.number,image.url)
      },0)
    }
    function reset(){
      clearTimeout(drainTask);clearPending();decoding=false;
      drainTask=assigned=loaded=received=replaced=timeouts=errors=latest=lastMs=worstMs=0;
    }
    display.addEventListener('load',complete);
    display.addEventListener('error',complete);
    Object.defineProperty(display,'imageFlow',{get:()=>({
      received,loaded,replaced,timeouts,errors,latest,decoding,waiting:pending?1:0,lastMs,worstMs
    })});
    return {receive,reset,since:()=>pending?pending.number:seq,stop(){
      reset();
      display.removeEventListener('load',complete);display.removeEventListener('error',complete)
    }}
  }
  const frameQueue=createFrameQueue();
  /* /idrive-link.ui */
