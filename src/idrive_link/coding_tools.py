"""HU editor: feature sets drawn exclusively from each loaded firmware dictionary."""
from pathlib import Path
import json,os,re,subprocess

GROUPS={
 '启动与触控':dict(STARTUP_TYPE='启动动画类型',STARTUP_EMBLEM='开机标志',HMI_ID_VERSION='iDrive 界面版本',HMI_MAIN_MENU_VERSION='主菜单样式',SETUP_WIZARD='首次设置向导',CID_TOUCH='中控触摸',CID_HMI_TOUCH='触摸界面',CID_TOUCH_PROXIMITY='接近感应',CID_HMI_ACTIVATION_VIA_TOUCH='触摸唤醒',ZBE_TOUCH='旋钮触控板',ZBE_TOUCH_SPELLER='触控板手写',ZBE_TOUCH_INTERACTIVE_MAP='触控板地图操作',ZBE_TOUCH_BROWSER='触控板浏览器',ACOUSTIC_TOUCH_FEEDBACK='触摸提示音',GESTURE_CAMERA='手势摄像头',GESTURE_CAMERA_DEFAULT_STATE='手势默认状态',GESTURE_CAMERA_TWO_GESTURE='双指手势',GESTURE_CAMERA_ENABLE_SPEECH_CTRL='手势激活语音',COMPASS='指南针',PANORAMA_DISPLAY='全景显示屏'),
 '手机与媒体':dict(CARPLAY_SWT='CarPlay 功能开关',CARPLAY_FULLSCREEN='CarPlay 全屏',MIRRORING='屏幕镜像',ENT_MIRACAST_SUPPORT='Miracast 投屏',A4A='车载应用',A4A_ANDROID='安卓应用',A4A_WIRELESS_IOS='无线 iOS 应用',A4A_WIRELESS_ANDROID='无线安卓应用',WLAN_AP='无线热点',WLAN_CLIENT='无线网络客户端',WLAN_WIFI_DIRECT='无线直连',WLAN_STATUS='无线网络状态',WLAN_SIGNAL_STRENGTH='无线信号强度',BLUETOOTH_HANDSET='蓝牙听筒',BLUETOOTH_2ND_HFP='第二部蓝牙电话',ENT_COVERFLOW='专辑封面浏览',ENT_COVERFLOW_USB='USB 封面浏览',ENT_BTAS_IAP_COVERART='蓝牙 iAP 封面',ENT_BTAS_BROWSING_COVER='蓝牙浏览封面',ENT_MC_COVER='媒体封面',CDMM_GLOBAL_COVER='全局封面',USB_AVAILABLE='USB 设备',CDMM_USB_PORTS='USB 接口数量',ENT_VIDEO_SUPPORT='视频支持',ENT_MC_VIDEO_SUPPORT='媒体视频',ENT_GRACENOTE_USB='USB 曲目识别'),
 '仪表与 HUD':dict(HEADUP_DISPLAY='抬头显示菜单',HUD_VERBAUT='装配抬头显示',HUD_ACTIVATION='HUD 启用',HUD_RES='HUD 显示规格',HUD_GENERATION='HUD 代际',HUD_AUFLOESUNG='HUD 分辨率',HUD_TURNSIGNAL='转向灯',HUD_ENTERTAINMENTLIST='媒体列表',HUD_DISTANCE_INFO='车距信息',HUD_M='M 视图',HUD_SPEEDCONTROL='速度控制',HUD_SPORTANZEIGE_ENABLE='运动显示',HUD_ROTATION='旋转角度',HUD_POSITION='位置',HUD_SLIDE_HOEHE='高度调节',HUD_SLIDE_HELLIGKEIT='亮度调节',HUD_SLIDE_ROTATION='旋转调节',HUD_CB_SPEEDLIMITINFO='限速信息',HUD_STAND_NAVIGATION='静止导航显示',NAVI_HUD_AVAILABLE='导航投射',JUNCTION_VIEW_HUD='路口放大图',MICROMAP_KOMBI='仪表小地图',KOMBI_RES='仪表显示规格',KOMBI_AUFLOESUNG='仪表分辨率',KI_KOMBI_VARIANT='仪表型号'),
 '泊车与车辆':dict(PDC_SENSOR_VORN='前雷达',PDC_SENSOR_HINTEN='后雷达',PDC_GENERATION='雷达代际',PDC_3D='三维雷达显示',PDC_FLANKENSCHUTZ='侧面防护',PDC_DIRECTION='雷达方向',AUTO_PDC='自动泊车雷达',CAMERA_SYSTEM='摄像头系统',ICAM2_CAMERA_SELECTOR='摄像头选择',REVERSE_GONG='倒车提示音',DRIVE_RECORDER='行车记录仪',RDC='胎压监测',RDC_DRUCK_TEMP='胎压与温度',OELSTANDSMENUE='机油液位菜单',SERVICE_HISTORY='保养记录',CONDITION_CHECK='车辆检查',M_MENUE='M 菜单',MDRIVE='M Drive',M_LAPTIMER='M 圈速计时',DRIVE_EXPERIENCE='驾驶体验',MM_SPORT_MODE_AVAILABILITY='运动模式',MM_EFFICIENT_MODE_AVAILABILITY='节能模式',MM_CINEMA_MODE_AVAILABILITY='影院模式',MM_WELLBEING_MODE_AVAILABILITY='放松模式',MM_EXPRESSIVE_MODE_AVAILABILITY='悦动模式',MM_SILENT_MODE_AVAILABILITY='静谧模式'),
 '音响与后排':dict(AUDIO_SYSTEM='音响系统',HIGH_END_AUDIO_MENUE='高级音响菜单',HIGH_END_AUDIO_B_AND_W='宝华韦健',SOUND_SIGNAL_SET='提示音方案',TIME_OUT_GONG='提示音时长',RSE='后排娱乐类型',OE_RSE_ENABLED='原厂后排娱乐',ENT_RSE_EXT_OPTIONS='后排扩展选项',RSE_BLUETOOTH='后排蓝牙',RSE_DISPLAY_SIZE='后排显示尺寸',RSE_DISPLAY_RES='后排分辨率',RSE_BRIGHTNESS='后排亮度',RSE_COLOR_DEPTH='后排色深',RSE_SERVING_SETTINGS='后排媒体共享',RSE_NO_REMOTECONTROL='后排无遥控器',RSE_MAX_VOLUME_ON='后排开机音量',SEAT_REAR_MASSAGE='后排按摩'),
 '地区与导航':dict(language='车机语言',COUNTRY='国家 / 地区',RADIO_COUNTRY='收音机制式',DEFAULT_WEG_EINHEIT='里程单位',DEFAULT_DRUCK_EINHEIT='胎压单位',DEFAULT_ZEIT_EINHEIT='时间制式',DEFAULT_DATUM='日期格式',DEFAULT_TEMPERATUR='温度单位',NAVI_VARIANTE='导航区域',NAVI_SHOW_GEOCORDINATES='显示经纬度',NAVI_GEO_COORDINATE_INPUT='坐标输入',SYSTEM_GPS_RECEIVER='GPS 接收器',GPS_FROM_NAVI='导航 GPS',LANGUAGE_CHINESE_SIMPLIFIED='简体中文选项',LANGUAGE_CHINESE_TRADITIONAL='繁体中文选项',LANGUAGE_ENGLISH_UK='英式英语选项',LANGUAGE_GERMAN='德语选项',BAUREIHE='车系',GETRIEBETYP='变速箱类型',GEARBOX_TYPE='变速箱类型',LCI='中期改款')
}
EVO={'better-nbt-f30','better-nbt-g30','x5-f15-id5'}
SECTIONS={
    'Audio, tuner, traffic':'音频、调谐器与交通信息','Display and picture-in-picture':'显示与画中画','EfficientDynamics':'高效动力',
    'Vehicle (EXBOX)':'车辆（EXBOX）','Driving modes (FES)':'驾驶模式（FES）','HMI':'人机界面','Head-up display':'抬头显示',
    'Instrument cluster':'仪表盘','Languages':'语言','Navigation':'导航','Other':'其他','Driver assistance (SARAH)':'驾驶辅助（SARAH）',
    'System settings':'系统设置','Phone, telematics, online':'电话、远程通信与在线服务','Touch Command':'后排触控',
    'Screens and dimming':'屏幕与亮度','Audio and broadcast':'音频与广播','Connectivity and phone apps':'互联与手机应用',
    'Entertainment':'娱乐','HMI and speech':'界面与语音','Cluster and head-up display':'仪表与抬头显示','Navigation and maps':'导航与地图',
    'Parking and cameras':'泊车与摄像头','System configuration':'系统配置','Telematics and services':'远程通信与服务',
    'Bootloader':'启动程序','Driving experience':'驾驶体验','Entertainment and audio':'娱乐与音频','Climate':'空调',
    'Comfort':'舒适功能','Driver assistance':'驾驶辅助','Electric vehicle':'电动车','Instrument cluster and ICC':'仪表与 ICC',
    'Lights':'灯光','Seats':'座椅','Vehicle':'车辆','HMI and touch':'界面与触控','Hardware':'硬件','Head unit hardware':'车机硬件',
    'Lifecycle and power':'生命周期与电源','MINI modes':'MINI 模式','Network':'网络','Speech':'语音','Vehicle information':'车辆信息'
}

def annotate(server,eid,data):
    env=server.APP.load_env(eid)
    params={p['name']:p for p in data['params']}
    order=[]
    for group,fields in GROUPS.items():
        for key,cn in fields.items():
            if key not in params:continue
            p=params[key]
            p.update(popular=group,cn=cn,originalLabel=p['label'],label=cn)
            order.append(key)
    data['popular_order']=list(dict.fromkeys(order+list(data['popular_order'])))
    data['popular_groups']=list(dict.fromkeys(params[n]['popular'] for n in data['popular_order'] if n in params and params[n].get('popular')))
    if eid in EVO:
        for name,rows in server.codegen.load_dict().items():
            if name in params:
                f=rows[0]
                params[name]['position']=f"{f['blk']:04X} · Byte {f['byte']} · 0x{f['mask']:02X}"
    elif env.get('kind')=='mgu7':
        for name,f in server.coding7.fields(env).items():
            if name in params:params[name]['position']=f"HU +{f['pos']} · 0x{f['mask']:02X}"
    elif env.get('kind')=='mgu22':
        for name,f in server.coding8.load().items():
            if name in params:params[name]['position']=f"ID {f['id']}"
    for g in data['groups']:
        if g.get('label') in SECTIONS:g['cn']=SECTIONS[g['label']]
    return data

def capture(server,eid,body):
    env=server.APP.load_env(eid)
    if env.get('kind')!='mgu7' or env.get('role','hu')!='hu':raise ValueError('只支持 ID7 中控')
    m=server.coding7
    try:
        raw=m.parse_hu_capture(body['hex'])
        schema,_=m.load()
        diff=m.hu_capture_overrides(raw,schema)
    except ValueError as ex:raise ValueError('采集文件与当前 ID7 中控字典不匹配，必须为有效的 4144 字节 rawcodingdata') from ex
    change={}
    for p in server.APP.coding_info(eid)['params']:
        key=p['name']
        value=diff.get(key,p['factory'])
        if value!=p['value'] and value is not None and (not p['options'] or any(o['value']==value for o in p['options'])):change[key]=value
    return {'changes':change}

def psdz():
    return Path(os.getenv('BMWEMU_DATA_HOME') or Path.home()/'BMWEmu'/'Data')

def header(path):
    with path.open('rb') as f:h=f.readline(128).strip()
    if h.startswith(b'S00A0000') and len(h)==24:
        r=bytes.fromhex(h[2:].decode('ascii'))
        if len(r)==11 and sum(r)%256==255:
            return 'cafd_'+r[3:7].hex()+'.caf.'+'_'.join(f'{i:03}' for i in r[7:10])

def locations(server,eid):
    env=server.APP.load_env(eid)
    root=Path(server.APP.env_dir(eid)).resolve()
    selected=server.catalog.load_settings().get('psdz_path')
    database=Path(selected) if selected else psdz()/'psdzdata'
    data=database.parent
    ref=None
    result={}
    def put(key,label,file,local=False):
        path=Path(file).resolve()
        if local and not path.is_relative_to(root):return
        if path.is_file() or path.is_dir():
            result[key]={'key':key,'label':label,'name':path.name,'path':str(path)}
    put('environment','当前虚拟机配置',root/'env.json',True)
    if eid in EVO:
        ref='cafd_00001ef6.caf.006_048_013'
        put('schema','固件编码元数据',root/'coding_meta.json',True)
    elif env.get('kind')=='mgu7':
        profile=root/'id7-cafd-profile.json'
        if profile.is_file():ref=json.loads(profile.read_text('utf8')).get('caFdReference')
        put('schema','ID7 固件编码字典',server.coding7.path())
    elif env.get('kind')=='mgu22':
        put('schema','ID8 固件编码字典',server.coding8.path())
    elif env.get('kind')=='ccc':
        for module,title in [('Host','主机'),('Appl','应用'),('E_Audio','音频'),('Gateway','网关'),('Tuner','调谐器')]:
            put('ccc-'+module,'CCC '+title+'编码 XML',root/'local-runtime/e60-ccc/tffs0/data'/('CCC_'+module+'_Coding.xml'),True)
    if ref and re.fullmatch(r'cafd_[0-9a-f]{8}\.caf\.\d{3}_\d{3}_\d{3}',ref):
        put('definition','E-Sys 参考定义',database/'swe/cafd'/ref)
        ncd='CAFD_'+ref[5:13].upper()+'_'+ref[-11:]+'.ncd'
        for key,path,label in [('local',root/ncd,'环境内 NCD'),('sample',data/'CAF'/ncd,'E-Sys 同版本 NCD · 独立文件')]:
            try:
                if path.is_file() and path.resolve().parent==path.parent.resolve() and header(path)==ref:put(key,label,path,key=='local')
            except (OSError,ValueError,UnicodeError):pass
    put('caf','E-Sys 工作目录',data/'CAF')
    return result

def locate(server,eid,body):
    entries=locations(server,eid)
    if body is not None:
        item=entries.get(body.get('key'))
        if item is None:raise ValueError('文件位置不存在')
        path=Path(item['path'])
        args=[str(Path(os.environ['SystemRoot'])/'explorer.exe')]
        if path.is_file():args.append('/select,')
        subprocess.Popen(args+[str(path)],close_fds=True)
    return {'files':list(entries.values())}
