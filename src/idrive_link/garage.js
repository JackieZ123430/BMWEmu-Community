
  // Translate BMWEmu labels when views render. Names, paths and coding values stay original.
  const bmwLabels = {
    "虚拟机组": ["VM groups","Grupos de VMs","Grupos de VM","Groupes de VM","VM-Gruppen","Gruppi VM","Sanal makine grupları","Группы ВМ","仮想マシングループ"],
    "新建虚拟机": ["New VM","Nova VM","Nueva VM","Nouvelle VM","Neue VM","Nuova VM","Yeni sanal makine","Создать ВМ","仮想マシンを作成"],
    "驾驶舱": ["Cockpit","Cockpit","Cabina","Poste de conduite","Cockpit","Abitacolo","Kokpit","Кокпит","コックピット"],
    "快速查找": ["Quick search","Busca rápida","Búsqueda rápida","Recherche rapide","Schnellsuche","Ricerca rapida","Hızlı arama","Быстрый поиск","クイック検索"],
    "版权与声明": ["Copyright and notices","Direitos autorais e avisos","Derechos de autor y avisos","Droits d’auteur et mentions","Urheberrecht und Hinweise","Copyright e avvisi","Telif hakkı ve bildirimler","Авторские права и уведомления","著作権と通知"],
    "关于 BMWEmu": ["About BMWEmu","Sobre o BMWEmu","Acerca de BMWEmu","À propos de BMWEmu","Über BMWEmu","Info su BMWEmu","BMWEmu hakkında","О BMWEmu","BMWEmu について"],
    "文件目录": ["Files","Arquivos","Archivos","Fichiers","Dateien","File","Dosyalar","Файлы","ファイル"],
    "固件来源": ["Firmware sources","Fontes de firmware","Fuentes de firmware","Sources du firmware","Firmware-Quellen","Origini firmware","Yazılım kaynakları","Источники прошивки","ファームウェアの選択"],
    "搜索虚拟机组": ["Search VM groups","Buscar grupos de VMs","Buscar grupos de VM","Rechercher un groupe de VM","VM-Gruppen suchen","Cerca gruppi VM","Sanal makine grubu ara","Поиск групп ВМ","仮想マシングループを検索"],
    "名称": ["Name","Nome","Nombre","Nom","Name","Nome","Ad","Имя","名前"],
    "车机系统": ["Head unit","Central multimídia","Unidad principal","Unité centrale","Headunit","Unità principale","Ana ünite","Головное устройство","ヘッドユニット"],
    "显示规格": ["Display","Tela","Pantalla","Écran","Display","Schermo","Ekran","Экран","ディスプレイ"],
    "语言": ["Language","Idioma","Idioma","Langue","Sprache","Lingua","Dil","Язык","言語"],
    "仪表盘": ["Cluster","Painel","Cuadro","Combiné","Kombiinstrument","Quadro","Gösterge","Приборы","メーター"],
    "操作": ["Actions","Ações","Acciones","Actions","Aktionen","Azioni","İşlemler","Действия","操作"],
    "配置": ["Configure","Configurar","Configurar","Configurer","Einrichten","Configura","Ayarla","Настроить","設定"],
    "添加仪表": ["Add cluster","Adicionar painel","Añadir cuadro","Ajouter un combiné","Kombi hinzufügen","Aggiungi quadro","Gösterge ekle","Добавить приборы","メーターを追加"],
    "启动": ["Start","Iniciar","Iniciar","Démarrer","Starten","Avvia","Başlat","Запустить","起動"],
    "停止": ["Stop","Parar","Detener","Arrêter","Stoppen","Arresta","Durdur","Остановить","停止"],
    "没有匹配的虚拟机组": ["No matching VM groups","Nenhum grupo encontrado","No se encontraron grupos","Aucun groupe trouvé","Keine passenden VM-Gruppen","Nessun gruppo trovato","Grup bulunamadı","Группы не найдены","一致するグループがありません"],
    "搜索车机或版本": ["Search head units or versions","Buscar central ou versão","Buscar unidad o versión","Rechercher une unité ou une version","Headunit oder Version suchen","Cerca unità o versione","Ünite veya sürüm ara","Поиск устройства или версии","ヘッドユニットまたはバージョンを検索"],
    "选择车机": ["Select a head unit","Selecionar central","Elegir unidad principal","Sélectionner une unité","Headunit wählen","Scegli unità principale","Ana ünite seç","Выбор устройства","ヘッドユニットを選択"],
    "选择版本": ["Select a version","Escolher versão","Elegir versión","Choisir une version","Version wählen","Scegli versione","Sürüm seç","Выбор версии","バージョンを選択"],
    "车机": ["Head unit","Central","Unidad","Unité","Headunit","Unità","Ana ünite","Устройство","ヘッドユニット"],
    "系统版本": ["Version","Versão","Versión","Version","Version","Versione","Sürüm","Версия","バージョン"],
    "确认创建": ["Review","Revisar","Revisar","Vérifier","Prüfen","Verifica","İncele","Проверка","確認"],
    "仅仪表": ["Cluster only","Só painel","Solo cuadro","Combiné seul","Nur Kombi","Solo quadro","Yalnız gösterge","Только приборы","メーターのみ"],
    "仅主机": ["Head unit only","Só central","Solo unidad","Unité seule","Nur Headunit","Solo unità","Yalnız ana ünite","Только устройство","ヘッドユニットのみ"],
    "返回": ["Back","Voltar","Volver","Retour","Zurück","Indietro","Geri","Назад","戻る"],
    "取消": ["Cancel","Cancelar","Cancelar","Annuler","Abbrechen","Annulla","İptal","Отмена","キャンセル"],
    "继续": ["Continue","Continuar","Continuar","Continuer","Weiter","Continua","Devam","Далее","次へ"],
    "保存": ["Save","Salvar","Guardar","Enregistrer","Speichern","Salva","Kaydet","Сохранить","保存"],
    "常规": ["General","Geral","General","Général","Allgemein","Generale","Genel","Общие","一般"],
    "跟随界面": ["Match interface","Seguir interface","Usar idioma de la interfaz","Langue de l’interface","Wie Oberfläche","Come interfaccia","Arayüzle aynı","Как в интерфейсе","画面の言語と同じ"],
    "新建虚拟机组": ["New VM group","Novo grupo de VMs","Nuevo grupo de VM","Nouveau groupe de VM","Neue VM-Gruppe","Nuovo gruppo VM","Yeni makine grubu","Новая группа ВМ","仮想マシングループの作成"],
    "编辑虚拟机组": ["Edit VM group","Editar grupo de VMs","Editar grupo de VM","Modifier le groupe","VM-Gruppe bearbeiten","Modifica gruppo VM","Grubu düzenle","Правка группы ВМ","グループを編集"],
    "是否添加仪表盘？": ["Add an instrument cluster?","Adicionar um painel?","¿Añadir un cuadro?","Ajouter un combiné ?","Kombiinstrument hinzufügen?","Aggiungere un quadro?","Gösterge eklensin mi?","Добавить приборную панель?","メーターを追加しますか？"],
    "不添加": ["None","Nenhum","Ninguno","Aucun","Ohne","Nessuno","Yok","Нет","なし"],
    "选择仪表盘": ["Choose a cluster","Escolher painel","Elegir cuadro","Choisir un combiné","Kombiinstrument wählen","Scegli quadro","Gösterge seç","Выбор приборов","メーターを選択"],
    "仪表型号": ["Cluster model","Modelo do painel","Modelo de cuadro","Modèle du combiné","Kombi-Modell","Modello quadro","Gösterge modeli","Модель приборов","メーターの種類"],
    "继续配置": ["Continue","Continuar","Continuar","Continuer","Weiter","Continua","Devam","Далее","設定へ"],
    "核对配置": ["Review settings","Revisar ajustes","Revisar ajustes","Vérifier les réglages","Einstellungen prüfen","Verifica impostazioni","Ayarları incele","Проверить","設定を確認"],
    "创建虚拟机组": ["Create group","Criar grupo","Crear grupo","Créer le groupe","Gruppe erstellen","Crea gruppo","Grup oluştur","Создать группу","グループを作成"],
    "组名称": ["Group name","Nome do grupo","Nombre del grupo","Nom du groupe","Gruppenname","Nome gruppo","Grup adı","Имя группы","グループ名"],
    "管理车机": ["Manage head unit","Gerenciar central","Gestionar unidad","Gérer l’unité","Headunit verwalten","Gestisci unità","Üniteyi yönet","Управление устройством","ユニットを管理"],
    "移除组": ["Remove group","Remover grupo","Quitar grupo","Retirer le groupe","Gruppe entfernen","Rimuovi gruppo","Grubu kaldır","Удалить группу","グループを削除"],
    "编码与显示": ["Coding and display","Codificação e tela","Codificación y pantalla","Codage et écran","Codierung und Display","Codifica e schermo","Kodlama ve ekran","Кодирование и экран","コーディングと表示"],
    "确认虚拟机组": ["Review VM group","Revisar grupo","Revisar grupo","Vérifier le groupe","VM-Gruppe prüfen","Verifica gruppo","Grubu incele","Проверка группы ВМ","グループの確認"],
    "仪表配置": ["Cluster settings","Ajustes do painel","Ajustes del cuadro","Réglages du combiné","Kombi-Einstellungen","Impostazioni quadro","Gösterge ayarları","Настройки приборов","メーター設定"],
    "默认": ["Default","Padrão","Predeterminado","Par défaut","Standard","Predefinito","Varsayılan","По умолчанию","既定"],
    "开启": ["On","Ligado","Activado","Activé","Ein","Attivo","Açık","Вкл.","オン"],
    "关闭": ["Off","Desligado","Desactivado","Désactivé","Aus","Disattivo","Kapalı","Выкл.","オフ"],
    "里程单位": ["Distance unit","Unidade de distância","Unidad de distancia","Unité de distance","Streckeneinheit","Unità distanza","Mesafe birimi","Ед. расстояния","距離の単位"],
    "续航单位": ["Range unit","Unidade de autonomia","Unidad de autonomía","Unité d’autonomie","Reichweiteneinheit","Unità autonomia","Menzil birimi","Ед. запаса хода","航続距離の単位"],
    "时钟": ["Clock","Relógio","Reloj","Horloge","Uhr","Orologio","Saat","Часы","時計"],
    "数字车速": ["Digital speed","Velocidade digital","Velocidad digital","Vitesse numérique","Digitaltacho","Velocità digitale","Dijital hız","Цифровая скорость","デジタル速度"],
    "温度": ["Temperature","Temperatura","Temperatura","Température","Temperatur","Temperatura","Sıcaklık","Температура","温度"],
    "导航指引": ["Route guidance","Orientação de rota","Guía de ruta","Guidage","Zielführung","Guida percorso","Rota rehberi","Ведение по маршруту","経路案内"],
    "车机模式": ["Head unit mode","Modo da central","Modo de unidad","Mode de l’unité","Headunit-Modus","Modalità unità","Ünite modu","Режим устройства","ユニットモード"],
    "文件位置": ["File location","Local do arquivo","Ubicación del archivo","Emplacement du fichier","Dateipfad","Percorso file","Dosya konumu","Путь к файлу","ファイルの場所"],
    "搜索 CAFD 参数": ["Search CAFD parameters","Buscar parâmetros CAFD","Buscar parámetros CAFD","Rechercher un paramètre CAFD","CAFD-Parameter suchen","Cerca parametri CAFD","CAFD parametresi ara","Поиск параметров CAFD","CAFD パラメーターを検索"],
    "常用": ["Favorites","Favoritos","Favoritos","Favoris","Favoriten","Preferiti","Favoriler","Избранное","よく使う項目"],
    "全部": ["All","Todos","Todos","Tous","Alle","Tutti","Tümü","Все","すべて"],
    "恢复默认": ["Reset","Restaurar","Restablecer","Réinitialiser","Zurücksetzen","Ripristina","Sıfırla","Сбросить","リセット"],
    "编码": ["Coding","Codificação","Codificación","Codage","Codierung","Codifica","Kodlama","Кодирование","コーディング"],
    "接口语言": ["Interface language","Idioma da interface","Idioma de la interfaz","Langue de l’interface","Sprache der Oberfläche","Lingua interfaccia","Arayüz dili","Язык интерфейса","表示言語"],
    "F 系 6WB": ["F-series 6WB","Série F 6WB","Serie F 6WB","Série F 6WB","F-Serie 6WB","Serie F 6WB","F serisi 6WB","F-серия 6WB","F 系 6WB"],
    "当前实例已变化，请刷新启动状态。": ["The active VM has changed. Refresh the status."],
    "返回启动页": ["Back to home"],
    "当前仪表已切换，请刷新。": ["The cluster changed. Refresh this page."],
    "停止仪表": ["Stop cluster"],
    "加开主机": ["Start head unit"],
    "ID4 · NEV 伪装车": ["ID4 · NEV prototype"],
    "快速查找功能": ["Quick search"],
    "查找界面、车型、功能或按键": ["Search pages, vehicles, features or buttons"],
    "导航": ["Navigation"],
    "工具": ["Tools"],
    "全部环境": ["All environments"],
    "没有符合条件的项目": ["No matches"],
    "eDRIVE 电驱系统": ["eDRIVE"],
    "主菜单": ["Main menu"],
    "能耗历史": ["Energy history"],
    "车辆状态": ["Vehicle status"],
    "BMWEmu 将车机、原厂仪表和虚拟车辆信号整合到同一个驾驶舱。": ["BMWEmu connects the head unit, factory instrument cluster and vehicle signals in a single cockpit."],
    "主项目限非商业用途。单独授权的组件遵循各自的许可条款。固件由使用者在本地提供。": ["Noncommercial use only. Separate licenses apply to third-party components. Supply your own firmware locally."],
    "参考与致谢 · IDEmu 车机仿真、HMIEmu 仪表仿真、NBT EVO Toolkit 编码释义。": ["Credits · IDEmu for head units, HMIEmu for clusters and NBT EVO Toolkit for coding descriptions."],
    "本项目与 BMW AG 无隶属关系，未获其背书。": ["This project is independent of BMW AG and is not endorsed by BMW AG."],
    "新建虚拟机进度": ["New VM progress"],
    "公制": ["Metric"],
    "英制": ["Imperial"],
    "从固件新建": ["New from firmware"],
    "自定义 ": ["Custom · "],
    " 项": [""],
    "读取当前编码…": ["Reading current coding…"],
    "无可用参数表": ["No parameters available"],
    "空参数表": ["Empty parameter list"],
    "编码分组": ["Coding categories"],
    "本组自定义": ["Custom values"],
    "按中文、原名、参数位置搜索": ["Search by name, description or address"],
    "没有匹配的参数": ["No matching parameters"],
    "继续加载（余 ": ["Load more ("],
    " 项）": [" remaining)"],
    "默认沿用当前环境值。自定义编码在启动时确认写入，使用此车机的其他组也会受影响。": ["Current settings are used by default. Confirm changes at startup. All groups sharing this head unit will use the new coding."],
    "当前车机未提供可编辑的 CAFD 参数表，沿用原配置。": ["This head unit has no editable CAFD parameters. Its existing settings will be kept."],
    "编码不适用：": ["Coding unavailable · "],
    "应用组编码前请先停止当前虚拟机。": ["Stop the VM before applying group settings."],
    "将写入 ": ["Write changes to "],
    " 使用的车机环境，共用该环境的组也会受到影响。继续吗？\n": ["? Other groups using the same head unit will be affected.\n"],
    "编码失败": ["Coding failed"],
    "编码尚未完成，请查看编码页。": ["Coding incomplete. See the coding page."],
    "仪表启动失败": ["Failed to start cluster"],
    "仪表未就绪，配置未应用。": ["Cluster not ready. Settings were not applied."],
    "当前虚拟机已变化，列表已更新。": ["The current VM changed. The list has been updated."],
    "其他页面已更改虚拟机组，请刷新。": ["Another page modified the groups. Refresh this page."],
    "无法读取虚拟机组": ["Unable to load VM groups"],
    "环境缺失": ["Missing environment"],
    "请先停止当前虚拟机。": ["Stop the current VM first."],
    "请先停止当前车机。": ["Stop the current head unit first."],
    "切换组将关闭当前虚拟机，继续吗？": ["Switching groups will stop the current VM. Continue?"],
    "关闭当前仪表盘，保留车机运行？": ["Stop the cluster and keep the head unit running?"],
    "没有匹配的车机": ["No matching head units"],
    "清除搜索": ["Clear search"],
    "系统": ["System"],
    "界面": ["Interface"],
    "品牌资源": ["Brand assets"],
    "应用": ["Applications"],
    "数据": ["Data"],
    "内核": ["Kernel"],
    "引导": ["Boot"],
    "选择包含 mainseries 和 swe 的 psdzdata 目录": ["Choose the PSdZData folder containing mainseries and swe"],
    "PSdZData 目录": ["PSdZData folder"],
    "已连接": ["Connected"],
    "目录不可用": ["Folder unavailable"],
    "未指定": ["Not set"],
    "上一级": ["Up one level"],
    "转到": ["Go"],
    "选择此目录": ["Select folder"],
    "本机文件夹路径": ["Local folder path"],
    "正在读取目录…": ["Reading folder…"],
    "此目录没有匹配的软件包。": ["No matching packages in this folder."],
    "没有下级目录。": ["No subfolders."],
    "继续显示": ["Show more"],
    "目录无法打开，请检查路径。": ["Cannot open this folder. Check the path."],
    "选择目录": ["Select folder"],
    "选择本机 PSdZData": ["Select local PSdZData"],
    "点击保存目录后使用此数据库。": ["Save the folder to use this database."],
    "请先保存或重置下方的文件选择。": ["Save or reset your file selection first."],
    "请先选择目录。": ["Choose a folder first."],
    "目录无效，请选择同时包含 mainseries 和 swe/swfl 的 psdzdata 目录。": ["Select a PSdZData folder containing mainseries and swe/swfl."],
    "已保存本机目录。": ["Local folder saved."],
    "已解除关联，文件保留在原处。": ["Unlinked. Local files were kept."],
    "解除关联": ["Unlink"],
    "保存目录": ["Save folder"],
    "此环境使用独立镜像，没有可替换的 SWFL 项。": ["This environment uses a standalone image with no selectable SWFL files."],
    "选择固件对应的本机环境": ["Select a local environment"],
    "切换车机会放弃未保存的文件选择，继续切换？": ["Discard the unsaved file selection and switch head units?"],
    "保存文件选择": ["Save selection"],
    "选择已保存，重新构建时使用。现有镜像保持不变。": ["Saved for the next build. The current image is unchanged."],
    "重置选择": ["Reset selection"],
    "单独选择 SWFL": ["Select individual SWFL files"],
    " 已定位": [" located"],
    "本代车机共用软件包。": ["Head units in this generation share a package."],
    "同一车机的虚拟机组共用来源。": ["Groups using this head unit share these sources."],
    " 仅保存本机引用，手选优先，重新构建时生效。": [" Local references only. Manual selections take priority at the next build."],
    " 数据库版本": [" Database version"],
    "数据库版本": ["Database version"],
    "手选": ["Manual"],
    "就绪": ["Ready"],
    "待选择": ["Select file"],
    "自动": ["Automatic"],
    "待保存": ["Pending"],
    "选择了不同版本，实际兼容性由构建器检查。": ["Version mismatch. Compatibility will be checked during the build."],
    "选文件": ["Choose file"],
    "选择 ": ["Choose "],
    "读取中…": ["Loading…"],
    "此车机仅支持 F 系 6WB 或 i8 I12。请重新选择仪表盘并保存。": ["Only F-series 6WB and i8 I12 are supported. Select a compatible cluster and save."],
    "此版本暂不支持联动仪表盘。": ["This version does not support a paired cluster."],
    "移除此组的配置？原车机环境、镜像和存档均保留。": ["Remove this group? The head unit, images and saved data will be kept."],
    "请输入虚拟机组名称": ["Enter a group name"],
    "该名称已使用，请给新组换个名称。": ["Name already in use. Choose a different name."],
    "高级": ["Advanced"],
    "车内功能": ["Vehicle features"],
    "底盘与仪表": ["Chassis and cluster"],
    "当前配置": ["Current configuration"],
    "收起": ["Collapse"],
    "启动时搭配的仪表": ["Cluster at startup"],
    "正在启动…": ["Starting…"],
    "车机启动失败": ["Head unit failed to start"],
    "启动双屏": ["Start both displays"],
    "仅启动中控": ["Start head unit only"],
    "其它配置": ["Other configurations"],
    "已有实例在运行，选择配置后切换": ["An instance is running. Choose another configuration to switch."],
    "仪表与车辆": ["Vehicle and cluster"],
    "中控工具": ["Head unit tools"],
    "行驶": ["Driving","Condução","Conducción","Conduite","Fahren","Guida","Sürüş","Езда","走行"],
    "仪表设置": ["Cluster settings","Ajustes do painel","Ajustes del cuadro","Réglages du combiné","Kombi-Einstellungen","Impostazioni quadro","Gösterge ayarları","Настройки приборов","メーター設定"],
    "方向盘": ["Wheel","Volante","Volante","Volant","Lenkrad","Volante","Direksiyon","Руль","ステアリング"],
    "动力电量": ["Power and battery"],
    "车身灯光": ["Lights"],
    "安全带·温度": ["Belts and temperature"],
    "巡航辅助": ["Cruise and assistance"],
    "里程油耗": ["Trip and economy"],
    "音频 FM": ["FM audio"],
    "倒车雷达": ["Parking sensors","Sensores","Sensores","Radars","Parkhilfe","Sensori","Park sensörü","Парктроник","駐車センサー"],
    "CAN 诊断": ["CAN diagnostics"],
    "车辆": ["Vehicle"],
    "泊车设置": ["Parking settings"],
    "日志": ["Logs"],
    "抬头显示": ["Head-up display"],
    "座椅与安全带、左右温度": ["Seat belts and climate"],
    "可调节主驾和副驾温度": ["Adjust driver and passenger temperature"],
    "性能": ["Performance"],
    "双屏电源": ["Dual display power"],
    "仪表电源": ["Cluster power"],
    "启动与复位": ["Start and reset"],
    "点火开关": ["Ignition","Ignição","Encendido","Contact","Zündung","Accensione","Kontak","Зажигание","イグニッション"],
    "挡位": ["Gear","Marcha","Marcha","Rapport","Gang","Marcia","Vites","Передача","ギア"],
    "车速": ["Speed","Velocidade","Velocidad","Vitesse","Tempo","Velocità","Hız","Скорость","車速"],
    "转速": ["RPM","RPM","RPM","Régime","Drehzahl","Giri","Devir","Обороты","回転数"],
    "驾驶模式": ["Drive mode","Modo","Modo","Mode","Fahrmodus","Modalità","Mod","Режим","走行モード"],
    "顺序换挡": ["Sequential shift"],
    "快捷操作": ["Shortcuts"],
    "附件": ["Accessory"],
    "ACC · 附件档，收音机待机": ["ACC · Radio standby"],
    "回读": ["Feedback"],
    "联动数据和仪表信号回读": ["Linked data and cluster feedback"],
    "快捷 · ": ["Shortcut · "],
    "选项": ["Options"],
    "媒体": ["Media"],
    "电话": ["Phone"],
    "地图": ["Map"],
    "收音机": ["Radio"],
    "← 左": ["← Left"],
    "↑ 上": ["↑ Up"],
    "↓ 下": ["↓ Down"],
    "右 →": ["Right →"],
    "拨动 · ": ["Tilt · "],
    "挂入 R 挡": ["Reverse"],
    "驻车制动": ["Parking brake"],
    "BC 键": ["BC button"],
    "左转灯": ["Left indicator"],
    "右转灯": ["Right indicator"],
    "双闪": ["Hazards"],
    "闪灯": ["Flash"],
    "近光灯": ["Low beams"],
    "远光灯": ["High beams"],
    "迎宾": ["Welcome"],
    "灯光自检": ["Lamp test"],
    "主驾门": ["Driver door"],
    "后备厢": ["Trunk"],
    "关全车门": ["Close all doors"],
    "主驾安全带": ["Driver belt"],
    "左后门": ["Left rear door"],
    "右后门": ["Right rear door"],
    "引擎盖": ["Hood"],
    "常用操作": ["Quick controls"],
    "媒体库": ["Media library"],
    "电源": ["Power"],
    "空调": ["Climate"],
    "手机": ["Phone"],
    "驾驶员": ["Driver"],
    "手册": ["Manual"],
    "泊车": ["Parking"],
    "后排": ["Rear"],
    "节能": ["Eco"],
    "主机": ["Head unit"],
    "媒体与音量": ["Media and volume"],
    "泊车场景": ["Parking scenes"],
    "车机控制": ["Head unit controls"],
    "底盘与仪表有未应用的设置": ["Unsaved chassis and cluster settings"],
    "选择底盘、主题和联动仪表": ["Select chassis, theme and cluster"],
    "旋钮": ["Controller"],
    "触控板": ["Touchpad"],
    "键盘": ["Keyboard"],
    "手写板将在车机启用触控时显示": ["The writing pad appears when touch input is enabled."],
    "确认": ["Confirm"],
    "↶ 左转": ["↶ Rotate left"],
    "右转 ↷": ["Rotate right ↷"],
    "上页": ["Previous"],
    "下页": ["Next"],
    "加宽": ["Widen"],
    "恢复并排": ["Side by side"],
    "操作区切换宽度": ["Change control panel width"],
    "仪表": ["Cluster","Painel","Cuadro","Combiné","Kombiinstrument","Quadro","Gösterge","Приборы","メーター"],
    "车机与媒体": ["Head unit and media"],
    "底盘与仪表配置": ["Chassis and cluster settings"],
    "当前主机": ["Current head unit"],
    "编码文件与 E-Sys": ["Coding files and E-Sys"],
    "正在读取文件位置…": ["Locating files…"],
    "打开目录": ["Open folder"],
    "打开位置": ["Show in folder"],
    "已在资源管理器中定位 ": ["Located in Explorer · "],
    "复制路径": ["Copy path"],
    "已复制": ["Copied"],
    "当前配置保存在 env.json。E-Sys 读取 NCD，CAFD 提供参数定义。独立 NCD 与虚拟机不自动同步。": ["The current settings are in env.json. E-Sys reads NCD files. CAFD describes the parameters. Standalone NCD files do not sync automatically."],
    "显示输出": ["Display output"],
    "关闭窗口": ["Close window"],
    "打开低延迟窗口": ["Open low-latency window"],
    "本机直显 · 共享内存": ["Local display · Shared memory"],
    "仅显示原厂仪表画面。双击或 F11 全屏，T 置顶，Esc 退出。": ["Factory cluster only. Double-click or F11 for fullscreen, T to stay on top, Esc to exit."],
    "VNC 仅本机只读 · RFB / Raw。游戏端使用上方地址和端口。停止虚拟机时自动关闭。": ["Read-only local VNC · RFB / Raw. Use the address and port above. Stops with the VM."],
    "车机 VNC": ["Head unit VNC","VNC da central","VNC de unidad","VNC unité","Headunit VNC","VNC unità","Ünite VNC","VNC устройства","車載機 VNC"],
    "仪表 VNC": ["Cluster VNC","VNC do painel","VNC de cuadro","VNC combiné","Kombi VNC","VNC quadro","Gösterge VNC","VNC приборов","メーター VNC"],
    "端口": ["Port"],
    "复制地址": ["Copy address"],
    "当前无信号源": ["No source"],
    " 个连接 · ": [" connections · "],
    " 帧": [" frames"],
    "未开启": ["Off"],
    "独立仪表窗口 · 本机低延迟直显 / VNC": ["Cluster window · Direct display / VNC"],
    "BetterCAN 已断开，已返回手动输入": ["BetterCAN disconnected. Manual input restored."],
    "BeamNG · 待信号": ["BeamNG · Waiting"],
    "BeamNG · 信号": ["BeamNG · Active"],
    "需要支持虚拟驾驶输入的车机或仪表": ["Select a head unit or cluster with driving inputs."],
    " 挡 · 点击断开": [" gear · Click to disconnect"],
    "Better CAN · 等待 4444 / 4446 有效信号，当前为手动输入。点击断开": ["BetterCAN · Waiting for data on 4444 / 4446. Manual input active. Click to disconnect."],
    "连接 BetterCAN · BeamNG 车辆信号": ["Connect BetterCAN · BeamNG telemetry"],
    "无法获取 Better CAN 连接状态": ["BetterCAN connection unavailable"],
    "车机编码": ["Head unit coding"],
    "驾驶输入": ["Driving inputs","Comandos","Controles","Commandes","Fahreingaben","Comandi","Sürüş","Управление","運転操作"],
    "iDrive 控制器": ["iDrive controller"],
    "诊断与外设": ["Diagnostics and peripherals"],
    "编码环境": ["Coding environment"],
    "放弃本页待处理的编码更改，切换到其他环境？": ["Discard unsaved coding changes and switch environments?"],
    "返回驾驶舱": ["Back to cockpit"],
    "请选择 4144 字节的 ID7 中控 rawcodingdata": ["Select a 4,144-byte ID7 rawcodingdata file"],
    "当前值与采集文件一致": ["Captured data matches the current values."],
    "将 ": ["Add "],
    " 项差异加入待处理更改？同名项采用采集值，确认刷写前不会修改环境。": [" changes? Imported values replace pending edits. Nothing is written until confirmed."],
    "导入 ID7 采集": ["Import ID7 capture"],
    "添加仪表盘": ["Add cluster","Adicionar painel","Añadir cuadro","Ajouter un combiné","Kombi hinzufügen","Aggiungi quadro","Gösterge ekle","Добавить приборы","メーターを追加"],
    "虚拟机组名称": ["Group name","Nome do grupo","Nombre del grupo","Nom du groupe","Gruppenname","Nome gruppo","Grup adı","Имя группы","グループ名"],
    "副驾门": ["Passenger door"],
    "副驾安全带": ["Passenger belt"],
    "右前门": ["Front passenger door"],
    "检查控制": ["Check Control"],
    "打开文件夹": ["Open folder"],
    "双屏": ["Both","Ambas","Ambas","Les deux","Beide","Entrambi","İkisi","Оба","両画面"],
    "中控": ["Center display","Tela central","Pantalla central","Écran central","Zentraldisplay","Schermo centrale","Orta ekran","Центр. экран","センター画面"],
    "悬浮": ["Pin","Fixar","Fijar","Épingler","Anheften","Fissa","Sabitle","Закрепить","固定"],
    "放大": ["Expand","Ampliar","Ampliar","Agrandir","Vergrößern","Espandi","Büyüt","Развернуть","拡大"],
    "舒适": ["Comfort","Conforto","Confort","Confort","Komfort","Comfort","Konfor","Комфорт","コンフォート"],
    "运动": ["Sport","Esporte","Sport","Sport","Sport","Sport","Spor","Спорт","スポーツ"],
    "前方": ["Front","Frente","Delante","Avant","Vorne","Davanti","Ön","Спереди","前方"],
    "后方": ["Rear","Traseira","Detrás","Arrière","Hinten","Dietro","Arka","Сзади","後方"],
    "无": ["None","Nenhum","Ninguno","Aucun","Keine","Nessuno","Yok","Нет","なし"],
    "远": ["Far","Longe","Lejos","Loin","Fern","Lontano","Uzak","Далеко","遠"],
    "中": ["Mid","Médio","Medio","Moyen","Mittel","Medio","Orta","Средне","中"],
    "近": ["Near","Perto","Cerca","Proche","Nah","Vicino","Yakın","Близко","近"],
    "标准仪表": ["Standard cluster"],
    "G30 高配": ["G30 High"],
    "G30 中配": ["G30 Mid"],
    "仪表画面保持": ["Last cluster frame"],
    "仪表画面": ["Cluster display"],
    "输入": ["Input"],
    "动力": ["Power"],
    "座椅与安全带": ["Seats & belts"],
    "车身与灯光": ["Body & lights"],
    "巡航与辅助": ["Cruise & assist"],
    "音频与 FM": ["Audio & FM"],
    "点火": ["Ignition on"],
    "停车": ["Park"],
    "挂 R 挡": ["Reverse"],
    "低速行驶": ["Low speed"],
    "高速行驶": ["High speed"],
    "运动+": ["Sport+"],
    "舒适+": ["Comfort+"],
    "更多控制": ["More controls"],
    "仪表信号回读": ["Cluster feedback"],
    "车速、转速和挡位由仪表处理。实际显示取决于当前仪表固件。": ["The cluster processes speed, RPM and gear. Readouts depend on its firmware."],
    "加速踏板": ["Throttle"],
    "方向盘角度": ["Steering angle"],
    "换挡提示": ["Shift lights"],
    "随转速": ["Auto"],
    "闪烁": ["Flash"],
    "降挡": ["Downshift"],
    "升挡": ["Upshift"],
    "归零": ["Reset"],
    "模拟模式": ["Simulation"],
    "迎宾启动": ["Welcome"],
    "回到怠速": ["Idle"],
    "关闭点火": ["Ignition off"],
    "关闭（带动画）": ["Switch off"],
    "开启（带动画）": ["Switch on"],
    "已点火": ["Ignition on"],
    "iDrive 触控板": ["iDrive touchpad"],
    "进入原车搜索或手写输入页后启用": ["Available during search or handwriting input"],
    "未点火": ["Ignition off"],
    "打开 PDC": ["Enable PDC"],
    "关闭 PDC": ["Disable PDC"],
    "点火后可开启": ["Switch on ignition first"],
    "开启网页声音": ["Enable audio"],
    "网页声音已开": ["Audio on"],
    "正在连接雷达": ["Connecting to PDC"],
    "雷达音量": ["PDC volume"],
    "手机扫码": ["QR code"],
    "前方墙面": ["Front wall"],
    "后方墙面": ["Rear wall"],
    "前后夹车": ["Between cars"],
    "前方贴近": ["Close in front"],
    "左侧贴墙": ["Left wall"],
    "右侧贴墙": ["Right wall"],
    "左后角障碍": ["Rear left"],
    "右后角障碍": ["Rear right"],
    "前方立柱": ["Front post"],
    "后方立柱": ["Rear post"],
    "狭窄车位": ["Tight space"],
    "全部清空": ["Clear all"],
    "逐个调节探头": ["Individual sensors"],
    "0–250 cm · 按驾驶员视角排列": ["0–250 cm · Driver view"],
    "前左外": ["FL outer"],
    "前左内": ["FL inner"],
    "前右外": ["FR outer"],
    "前右内": ["FR inner"],
    "后左外": ["RL outer"],
    "后左内": ["RL inner"],
    "后右外": ["RR outer"],
    "后右内": ["RR inner"],
    "左右镜像": ["Mirror"],
    "前后互换": ["Swap ends"],
    "靠近 10 cm": ["10 cm closer"],
    "远离 10 cm": ["10 cm farther"],
    "车位 1": ["Slot 1"],
    "车位 2": ["Slot 2"],
    "车位 3": ["Slot 3"],
    "保存当前距离": ["Save distances"],
    "车位可在 CIC、ID4、ID5、ID6 共用": ["Shared across CIC, ID4, ID5 and ID6"],
    "模拟 CarPlay": ["CarPlay"],
    "用户手册": ["User manual"],
    "暂无挂载回执": ["Mount unconfirmed"],
    "没有收到挂载回执": ["Mount unconfirmed"],
    "按住": ["Hold"],
    "输入值": ["Input"],
    "恢复": ["Restore"],
    "仪表启动中": ["Starting cluster"],
    "驾驶": ["Drive"],
    "正在连接": ["Connecting"],
    "行车信息": ["Trip info"],
    "总续航": ["Range"],
    "语言选择": ["Language"],
    "车速、转速和挡位": ["Speed, RPM and gear"],
    "续航": ["Range"],
    "G 系": ["G-series"],
    "F 系": ["F-series"],
    "已启动": ["Running"],
    "已关闭": ["Off"],
    "已停止": ["Stopped"],
    "挂 R 挡自动开启": ["Auto in reverse"],
    "挂 R 挡或打开 PDC": ["Select R or enable PDC"],
    "未挂载": ["Not mounted"],
    "切换仪表": ["Change cluster"],
    "车机与仪表": ["Head unit and cluster"],
    "车辆信号": ["Vehicle signals"],
    "模式": ["Mode"],
    "全屏": ["Fullscreen"],
    "挂入 R 挡自动开启": ["Auto in reverse"],
    "仪表模式": ["Cluster mode"],
    "行驶信息与中控使用同一组输入。切换挡位后，仪表按原车逻辑显示。": ["The cluster and head unit use the same driving inputs. Gear changes follow the cluster firmware."],
    "点火设定": ["Ignition setting"],
    "空调 22°": ["Climate 22°"],
    "开启后排": ["Enable rear displays"],
    "双屏遥控": ["Remote control"],
    "车机未接收请求": ["Head unit did not respond"],
    "旧版": ["Legacy"],
    "等待 Windows 播放": ["Waiting for Windows audio"],
    "上一首": ["Previous track"],
    "下一首": ["Next track"],
    "播放": ["Play"],
    "RAM 音频": ["RAM audio"],
    "原厂仪表": ["Factory cluster"],
    "保养": ["Service"],
    "信号诊断": ["Signal diagnostics"]
  };
  const bmwLocales = ['en','pt','es','fr','de','it','tr','ru','ja'];
  const localeNames = new Map();
  function bmLanguage(code) {
    if(!code)return '';
    if(code==='auto')return bmText('跟随界面');
    try{
      const locale=IDE.locale();
      if(!localeNames.has(locale))localeNames.set(locale,new Intl.DisplayNames([locale],{type:'language'}));
      return localeNames.get(locale).of(code.replace('_','-')) || code;
    }catch{return code}
  }
  function bmText(key) {
    const lang=IDE.lang();
    if(lang==='zh')return key;
    const entry=bmwLabels[key];
    if(!entry)return key;
    // Defer shared terms to the runtime's existing language packs.
    return entry[bmwLocales.indexOf(lang)] ?? IDE.t(entry[0]);
  }
  // Older runtimes replace these CAFD labels with their Chinese descriptions.
  // Keep identifiers and option values untouched, including when filtering.
  const bmCodingTerms = {
    "车机语言": "Head unit language",
    "专辑封面浏览": "Entertainment Coverflow",
    "USB 封面浏览": "Entertainment Coverflow USB",
    "保养记录": "Service history",
    "指南针": "Compass",
    "后排扩展选项": "Entertainment Rear screens EXT Options",
    "蓝牙 iAP 封面": "Entertainment Btas IAP Coverart",
    "原厂后排娱乐": "OE Rear screens Enabled",
    "媒体封面": "Entertainment MC Cover",
    "媒体视频": "Entertainment MC Video Support",
    "手势摄像头": "Gesture Camera",
    "USB 曲目识别": "Entertainment Gracenote USB",
    "USB 接口数量": "Media USB Ports",
    "后排媒体共享": "Rear screens Serving Settings",
    "后排按摩": "Seat Rear Massage",
    "中期改款": "Facelift (LCI)",
    "双指手势": "Gesture Camera TWO Gesture",
    "iDrive 界面版本": "Head-unit family",
    "手势默认状态": "Gesture Camera Default State",
    "首次设置向导": "Setup wizard",
    "M 菜单": "M menu",
    "手势激活语音": "Gesture Camera Enable Speech Ctrl",
    "蓝牙浏览封面": "Entertainment Btas Browsing Cover",
    "CarPlay 全屏": "CarPlay full screen",
    "后排无遥控器": "Rear screens NO Remotecontrol",
    "高级音响菜单": "High-end audio menu",
    "后排娱乐类型": "Rear screens",
    "后排蓝牙": "Rear screens Bluetooth",
    "机油液位菜单": "Oil level menu",
    "触摸提示音": "Touch sound",
    "触控板地图操作": "Controller Touch Interactive MAP",
    "触控板手写": "Controller Touch Speller",
    "触控板浏览器": "Controller Touch Browser",
    "车载应用": "Apps (A4A)",
    "后排亮度": "Rear screens Brightness",
    "主菜单样式": "Main menu style",
    "胎压监测": "Tyre pressure menu (RDC)",
    "侧面防护": "PDC Flankenschutz",
    "USB 设备": "USB Available",
    "前雷达": "PDC Sensor Vorn",
    "雷达代际": "PDC Generation",
    "雷达方向": "PDC Direction",
    "后雷达": "PDC Sensor Hinten",
    "抬头显示菜单": "Head-up display menu",
    "摄像头系统": "Camera System",
    "启动动画类型": "Startup screen",
    "开机标志": "Startup logo",
    "三维雷达显示": "PDC 3D",
    "摄像头选择": "ICAM2 Camera Selector",
    "自动泊车雷达": "Auto PDC",
    "胎压与温度": "Tyre values shown",
    "收音机制式": "Radio Country",
    "提示音时长": "Time OUT Gong",
    "后排开机音量": "Rear screens MAX Volume ON",
    "倒车提示音": "Reverse chime",
    "提示音方案": "Sound Signal SET",
    "音响系统": "Audio system",
    "安卓应用": "Android apps",
    "全局封面": "Media Global Cover",
    "无线 iOS 应用": "Wireless iOS",
    "无线安卓应用": "Wireless Android",
    "蓝牙听筒": "Bluetooth Handset",
    "第二部蓝牙电话": "Bluetooth 2ND HFP",
    "导航 GPS": "GPS from navigation",
    "无线网络状态": "Wlan Status",
    "无线信号强度": "Wlan Signal Strength",
    "无线直连": "Wlan Wifi Direct",
    "无线网络客户端": "Wlan Client",
    "无线热点": "Wlan AP",
    "CarPlay 功能开关": "Carplay SWT",
    "车系": "Chassis",
    "日期格式": "Date format",
    "里程单位": "Distance unit",
    "胎压单位": "Pressure unit",
    "温度单位": "Temperature unit",
    "时间制式": "Time format",
    "变速箱类型": "Gearbox",
    "旋钮触控板": "Controller Touch",
    "屏幕镜像": "Screen mirroring",
    "接近感应": "Screen Touch Proximity",
    "中控触摸": "Screen Touch",
    "触摸唤醒": "Screen HMI Activation VIA Touch",
    "后排色深": "Rear screens Color Depth",
    "后排分辨率": "Rear screens Display RES",
    "后排显示尺寸": "Rear screens Display Size",
    "显示经纬度": "Show coordinates",
    "M 圈速计时": "M lap timer",
    "坐标输入": "Enter coordinates",
    "导航区域": "Navigation variant",
    "GPS 接收器": "GPS receiver",
    "国家 / 地区": "Country",
    "德语选项": "Language German",
    "英式英语选项": "Language English UK",
    "简体中文选项": "Language Chinese Simplified",
    "繁体中文选项": "Language Chinese Traditional",
    "驾驶体验": "Driving experience",
    "车辆检查": "Vehicle check",
    "触摸界面": "Screen HMI Touch",
    "运动显示": "Head-up Sportanzeige Enable",
    "媒体列表": "Head-up Entertainmentlist",
    "车距信息": "Head-up Distance Info",
    "M 视图": "Head-up M",
    "转向灯": "Head-up Turnsignal",
    "旋转角度": "Head-up Rotation",
    "位置": "Head-up Position",
    "HUD 启用": "Head-up Activation",
    "速度控制": "Head-up Speedcontrol",
    "导航投射": "Navigation Head-up Available",
    "路口放大图": "Junction View Head-up",
    "装配抬头显示": "Head-up Verbaut",
    "HUD 显示规格": "Head-up RES",
    "HUD 代际": "Head-up Generation",
    "HUD 分辨率": "Head-up Aufloesung",
    "检查控制消息": "Head-up CB CCM",
    "限速信息": "Head-up CB Speedlimitinfo",
    "静止导航显示": "Head-up Stand Navigation",
    "亮度调节": "Head-up Slide Helligkeit",
    "高度调节": "Head-up Slide Hoehe",
    "旋转调节": "Head-up Slide Rotation",
    "仪表小地图": "Micromap Cluster",
    "仪表显示规格": "Cluster RES",
    "仪表分辨率": "Cluster Aufloesung",
    "仪表型号": "Cluster Cluster Variant",
    "启动与触控": "Startup and touch",
    "手机与媒体": "Phone and media",
    "仪表与 HUD": "Cluster and HUD",
    "泊车与车辆": "Parking and vehicle",
    "音响与后排": "Audio and rear seats",
    "地区与导航": "Region and navigation"
  };
  const bmRuntimeText=IDE.t;
  IDE.t=function(text,vars) {
    if(IDE.lang()!=='zh' && typeof text==='string' && Object.hasOwn(bmCodingTerms,text))
      text=bmCodingTerms[text];
    return bmRuntimeText(text,vars);
  };
  // Some local engines build new control groups after the cockpit has mounted.
  // Read translated UI labels only, never replace a canvas, value or log line.
  function bmCockpitLocale(page) {
    if(IDE.lang()==='zh')return ()=>{};
    function label(node) {
      const raw=node.data;
      if(!raw || raw.length>128 || !/[\u4e00-\u9fff]/.test(raw))return;
      const key=raw.trim();
      let out=Object.hasOwn(bmwLabels,key)?bmText(key):key;
      if(key===out&&key.includes(' · ')){
        out=key.split(/\s+·\s+/).map(part=>Object.hasOwn(bmwLabels,part)?bmText(part):
          part.replace(/^续航 (?=\d)/,bmText('续航')+' ')).join(' · ');
      }
      if(out===key || node.parentElement?.closest('code,pre,textarea,script,style,svg,[contenteditable],.run-log,.id8-music,.rb-env > :not(.muted)'))return;
      node.data=raw.replace(key,()=>out);
    }
    function apply(n) {
      if(n.nodeType===3){label(n);return}
      if(n.nodeType!==1||n.matches('canvas,img,svg,video,style,script,input,textarea'))return;
      const nodes=document.createTreeWalker(n,NodeFilter.SHOW_TEXT);
      while(nodes.nextNode())label(nodes.currentNode);
    }
    const observer=new MutationObserver(batch=>{
      for(const m of batch){
        if(m.type==='characterData')label(m.target);
        else for(const n of m.addedNodes)apply(n);
      }
    });
    apply(page);
    observer.observe(page,{subtree:true,childList:true,characterData:true});
    return ()=>observer.disconnect();
  }
  function bmEnvName(name) {
    if(IDE.lang()==='zh')return name;
    if(name==='BMW X5 F15 · ID4 中文全功能')return 'BMW X5 F15 · ID4 (zh-CN)';
    if(name==='ID7 P18 469 独立试验')return 'ID7 P18 469 · Lab';
    return name;
  }
  const carIDs={
    cic:'bmw-cic-high', id4:'nbt-evo-id4-full-lab', id5:'x5-f15-id5', g5:'better-nbt-g30', id6:'better-nbt-f30'
  };
  const boardNames={get '6wb'(){return bmText('F 系 6WB')},'g30-mid':'G30 Mid','g30-high':'G30 High',m5:'M5 F90',i8:'i8 I12'};
  const fOnly=e=>!!e&&(['cic','nbt','hu_nbt','hu-nbt'].includes((e.kind||'').toLowerCase())||[carIDs.cic,carIDs.id4,'nbt','hu-nbt'].includes(e.id)||/^ID4$/i.test(e.evo_slot||'')||/^id4/i.test(e.coding?.hmi_version||''));
  const compatibleBoards=e=>Object.entries(boardNames).filter(([k])=>!fOnly(e)||k==='6wb'||k==='i8');
  const bootModes={get both(){return bmText('车机')+' + '+bmText('仪表盘')},get cluster(){return bmText('仅仪表')},get host(){return bmText('仅主机')}};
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
    if(!equalPair(previous,current))throw Error(bmText('当前实例已变化，请刷新启动状态。'));
    const response=await post('/api/candidate/'+command,{...pairToken(current),...(choice||{})});
    await IDE.refreshState();
    return response
  }
  function instrumentOnly(root){
    const pair=IDE.state.pair;
    if(!pair||pair.mode!=='cluster'){
      root.append(h('a',{href:'#/ambientes'},bmText('返回启动页')));return {}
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
        if(current.instance!==token)throw Error(bmText('当前仪表已切换，请刷新。'));
        await updatePair(current,'stop');
        if(live)IDE.go('ambientes')
      }catch(e){toastErr(e)}finally{stopping=stop.disabled=false}
    }},bmText('停止仪表'));
    page.append(h('div',{class:'run-bar'},h('div',{class:'rb-env'},h('span',null,bmText('仅仪表')),badge),
                h('div',{class:'spacer'}),h('a',{class:'btn',href:'#/ambientes/both','data-pair-add':'host'},bmText('加开主机')),stop),grid);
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
    const dlg=el153('dialog','quick153');dlg.id='quick153';dlg.setAttribute('aria-label',bmText('快速查找功能'));
    const input=el153('input');input.type='search';input.placeholder=bmText('查找界面、车型、功能或按键');input.autocomplete='off';input.setAttribute('aria-label',input.placeholder);
    const list=div153('hits153');list.setAttribute('role','list');
    const close=button153(IDE.t('Close'),'close',()=>dlg.close());
    const head=div153('query153',pict139('search',18),input,close);
    const items=scanCurrent153();
    for(const a of all153(document,'.singleShell .sidebar .nav a[href]'))if(!a.hidden)items.push([a.textContent.trim(),bmText('导航'),()=>a.click()]);
    const files=document.getElementById('files-folder');
    if(files)items.push([bmText('文件目录'),bmText('工具'),()=>files.click()]);
    const newVM=document.querySelector('.vmNavNew');
    if(newVM)items.push([bmText('新建虚拟机'),bmText('导航'),()=>newVM.click()]);
    const rows=all153(document,'.vmLine[data-group]');
    for(const row of rows)items.push([row.querySelector('strong').textContent,bmText('虚拟机组'),()=>{row.selectVM();row.focus()}]);
    for(const e of rows.length?[]:all153(document,'.env-card')){
      const b=e.querySelector('h3,b'),a=e.querySelector('a');if(!b)continue;
      items.push([[b.textContent.trim(),e.querySelector('small')?.textContent||''].join(' ').trim(),bmText('全部环境'),()=>{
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
      if(!nodes.length)list.append(el153('p','',bmText('没有符合条件的项目')));choose(0)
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
    const dlg=el153('dialog','photo153'),heading=div153('section153',el153('h2','',(key==='ee82'?'CIC · ':'ID4 · ')+name),button153(IDE.t('Close'),'close',()=>dlg.close()));
    const content=div153('photos153');
    for(const k of key==='ee82'?[key,key+'-menu',key+'-history',key+'-car']:key==='i3'?[key,key+'-car',key+'-status']:[key,key+'-car']){
      const img=el153('img');img.src='cockpit139/'+k+'.png';img.alt=name+' · '+(({ee82:bmText('eDRIVE 电驱系统'),'ee82-menu':bmText('主菜单'),'ee82-history':bmText('能耗历史'),'i3-car':bmText('eDRIVE 电驱系统')})[k]||(k===key?bmText('主菜单'):bmText('车辆状态')));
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
    lang.setAttribute('aria-label',bmText('接口语言'));
    document.title='BMWEmu · '+bmText('驾驶舱');
    lang.classList.add('lang-sel');
    aside.querySelector('.side-foot').append(lang);
    aside.querySelectorAll('[data-ic]').forEach(el=>{el.innerHTML=IDE.icon(el.dataset.ic,16)});

    aside.querySelector('[data-route=ambientes]').classList.add('active');
    aside.querySelector('.brand small').remove();
    aside.querySelector('.brand svg').innerHTML='<g fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"><path d="M5 23a12 12 0 1 1 22 0M6 13l2 1m8-7v2m10 4-2 1M16 20l5-7"/><circle cx="16" cy="20" r="1.5"/></g>';
    aside.querySelectorAll('.nav-sec').forEach(n=>n.remove());
    const about=button153(bmText('关于 BMWEmu'),'info',()=>{
      const d=el153('dialog','simpleDialog kdAbout');
      d.setAttribute('aria-label',bmText('关于 BMWEmu'));
      const close=button153(IDE.t('Close'),'close',()=>d.close(),'btn');
      const notices=el153('a','',bmText('版权与声明'));
      notices.href='https://github.com/JackieZ123430/BMWEmu-Community/blob/main/NOTICE';
      notices.target='_blank';notices.rel='noopener noreferrer';
      const link=el153('a','','PolyForm Noncommercial 1.0.0');
      link.href='https://polyformproject.org/licenses/noncommercial/1.0.0';link.target='_blank';link.rel='noopener noreferrer';
      d.append(div153('dialogHeading',el153('h2','','BMWEmu'),close),
        el153('p','',bmText('BMWEmu 将车机、原厂仪表和虚拟车辆信号整合到同一个驾驶舱。')),
        el153('p','',bmText('主项目限非商业用途。单独授权的组件遵循各自的许可条款。固件由使用者在本地提供。')),
        link,' · ',notices,el153('p','',bmText('参考与致谢 · IDEmu 车机仿真、HMIEmu 仪表仿真、NBT EVO Toolkit 编码释义。')),el153('pre','','Required Notice: Copyright 2027 JackieZ123430\nRequired Notice: Copyright 2026 IDEmu contributors\nRequired Notice: Copyright HMIEmu contributors'));
      d.append(el153('p','',bmText('本项目与 BMW AG 无隶属关系，未获其背书。')));
      d.addEventListener('close',()=>d.remove(),{once:true});document.body.append(d);d.showModal();
    },'kdAboutButton');
    about.title=bmText('关于 BMWEmu');about.setAttribute('aria-label',about.title);
    const envName=aside.querySelector('[data-route=ambientes] span:last-child');
    envName.removeAttribute('data-i18n');envName.textContent=bmText('虚拟机组');
    aside.querySelector('[data-route=ambientes]').parentElement.prepend(aside.querySelector('[data-route=ambientes]'));
    const folderText=aside.querySelector('.sl-t');
    aside.querySelector('.sl-ic').innerHTML=IDE.icon('folder',18);
    folderText.removeAttribute('data-i18n');folderText.textContent=bmText('文件目录');
    aside.querySelector('.link-btn').onclick=()=>document.querySelector('#files-folder').click();
    const codingLabel=aside.querySelector('[data-route=coding] [data-i18n]');
    if(codingLabel){
      codingLabel.removeAttribute('data-i18n');
      codingLabel.textContent=bmText('编码');
    }
    for(const a of aside.querySelectorAll('a'))a.title=IDE.t(a.textContent.trim());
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
    runLink.querySelector('span:last-of-type').textContent=bmText('驾驶舱');
    runLink.title=bmText('驾驶舱');
    const search=button153(bmText('快速查找'),'search',search153,'sideSearch');
    search.title=(bmText('快速查找')+' (Ctrl + K)');search.setAttribute('aria-label',bmText('快速查找'));
    aside.querySelector('.side-links').prepend(search);
    const newGroup=button153(bmText('新建虚拟机'),'plus',()=>{
      if(document.querySelector('.bmFlow .newVM'))document.querySelector('.bmFlow .newVM').click();
      else {sessionStorage.setItem('bm.create','1');IDE.go('catalog')}
    },'vmNavNew');
    home.after(newGroup);
    newGroup.title=bmText('新建虚拟机');newGroup.setAttribute('aria-label',newGroup.title);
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
    const input=el153('input');input.type='search';input.placeholder=bmText('搜索车机或版本');input.setAttribute('aria-label',input.placeholder);
    let wizard=null;
    const back=button153(bmText('返回'),null,()=>{if(wizard)wizard.back();else if(family){family='';input.value='';render()}else returnHome()},'btn');
    const solo=button153(bmText('仅仪表'),null,()=>configure(null),'btn');
    head.prepend(back);head.append(div153('findCar',pict139('search',17),input),solo,add);
    const list=div153('bmList');
    let selected='';
    const trail=el153('nav','bmTrail');trail.setAttribute('aria-label',bmText('新建虚拟机进度'));
    page.append(trail,list);
    function steps(at,soloMode=false){
      trail.replaceChildren();
      [bmText('车机'),bmText('系统版本'),bmText('仪表盘'),bmText('配置'),bmText('确认创建')].forEach((label,i)=>{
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
    const langName=bmLanguage;
    const unitName=v=>({metric:bmText('公制'),imperial:bmText('英制')}[v]||v);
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
    const create=button153(bmText('新建虚拟机'),'plus',()=>{wizard=null;creating=true;family='';input.value='';render()},'btn primary');
    const original=button153(bmText('从固件新建'),null,()=>add.click(),'btn');
    const sourceBtn=button153(bmText('固件来源'),'folder',showSources,'btn fwOpen');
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
      meter.append(el153('summary','',bmText('仪表配置')),controls);
      function field(target,label,choices,value,fn){
        const sel=el153('select');sel.setAttribute('aria-label',label);
        for(const [k,v] of choices)sel.add(new Option(v,String(k),false,String(value)===String(k)));
        sel.onchange=()=>fn(sel.value);
        target.append(div153('vmField',el153('span','',label),sel));return sel
      }
      for(const [k,label,choices] of [['distance_unit',bmText('里程单位'),[['km','km'],['mi','mi']]],['range_unit',bmText('续航单位'),[['km','km'],['mi','mi']]],['show_clock',bmText('时钟')],['show_speed',bmText('数字车速')],['show_temp',bmText('温度')],['guide',bmText('导航指引')]]){
        field(controls,label,[['',bmText('默认')],...(choices||[['true',bmText('开启')],['false',bmText('关闭')]])],values[k]??'',v=>{if(!v)delete values[k];else values[k]=choices?v:v==='true'})
      }
      if(e){
        const details=el153('details','vmOptions'),body=div153('vmCoding'),count=el153('summary','',(bmText('车机')+' CAFD · '+bmText('默认')));
        const desc=div153('vmHint');
        const current=e.coding||{};
        desc.textContent=[langName(current.language),current.country,unitName(current.units),displayName(current.display)].filter(Boolean).join('   ·   ');
        const sync=()=>{const n=Object.keys(changes).length;section.dataset.pending=n;const b=d.querySelector('.vmTabs button:nth-child(2) span');if(b)b.textContent=(bmText('车机')+' CAFD')+(n?' · '+n:'');count.textContent=(bmText('车机')+' CAFD · ')+(n?bmText('自定义 ')+n+bmText(' 项'):bmText('默认'))};
        sync();details.append(count,body);section.append(div153('bmwFileActions',desc,filesButton(e.id)),details);
        let pending=false;
        details.ontoggle=async()=>{
          if(!details.open||pending)return;
          pending=true;body.textContent=bmText('读取当前编码…');
          try{
            if(['ccc','cic','idx'].includes(e.kind)||e.id===carIDs.id4)throw Error(bmText('无可用参数表'));
            const data=await api('/api/env/'+encodeURIComponent(e.id)+'/coding');
            if(!data.params?.length)throw Error(bmText('空参数表'));
            const search=el153('input');search.type='search';search.placeholder=bmText('搜索 CAFD 参数');
            const rows=div153('vmParamList'),filter=el153('select','bmwFilter'),total=el153('small','bmwTotal');
            filter.setAttribute('aria-label',bmText('编码分组'));
            const byName=new Map(data.params.map(p=>[p.name,p]));
            const popular=data.popular_order.map(n=>byName.get(n)).filter(Boolean);
            filter.add(new Option((bmText('常用')+' · ')+popular.length,'popular'));
            filter.add(new Option((bmText('全部')+' · ')+data.params.length,'all'));
            filter.add(new Option(bmText('本组自定义'),'changes'));
            for(const group of data.popular_groups)filter.add(new Option(IDE.t(group),'p:'+group));
            for(const group of data.groups)filter.add(new Option('CAFD · '+((IDE.lang()==='zh'&&group.cn)||IDE.t(group.label)),'g:'+group.id));
            search.placeholder=bmText('按中文、原名、参数位置搜索');
            function entry(p,target,title){
              const selected=Object.hasOwn(changes,p.name)?changes[p.name]:null;
              const set=v=>{if(v===''||v===null)delete changes[p.name];else changes[p.name]=v;sync()};
              if(p.options?.length){
                const opts=p.options.map(o=>[o.value,p.name==='language'&&/^[a-z]{2}_[A-Z]{2}$/.test(o.value)?bmLanguage(o.value):IDE.t(o.label||o.raw||String(o.value))]);
                const label=opts.find(o=>o[0]===p.value)?.[1]??p.value??'—';
                opts.unshift(['',(bmText('默认')+' · ')+label]);
                if(p.name==='language')opts.splice(1,0,['auto',bmText('跟随界面')]);
                field(target,title,opts,selected??'',v=>set(!v?'':p.virtual||p.name==='language'?v:Number(v)))
              }else{
                const n=el153('input');n.type='number';n.min='0';n.max=String(p.max);n.placeholder=(bmText('默认')+' · ')+(p.value??'—');n.value=selected??'';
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
              total.textContent=items.length+bmText(' 项');
              rows.replaceChildren();rows.scrollTop=0;
              if(!items.length)rows.append(el153('p','vmHint',bmText('没有匹配的参数')));
              let cursor=0;
              function batch(){
                rows.querySelector('.bmwMore')?.remove();
                const stop=Math.min(items.length,cursor+160);
                for(;cursor<stop;cursor++){
                  const p=items[cursor];entry(p,rows,(IDE.lang()==='zh'&&(p.cn||p.gloss113?.cn))||IDE.t(p.originalLabel||p.label)||p.name)
                }
                if(cursor<items.length)rows.append(button153(bmText('继续加载（余 ')+(items.length-cursor)+bmText(' 项）'),null,batch,'btn bmwMore'))
              }
              batch()
            }
            let timer;search.oninput=()=>{clearTimeout(timer);timer=setTimeout(renderParams,120)};
            filter.onchange=()=>{search.value='';renderParams()};
            body.replaceChildren(div153('vmParamSearch',filter,search,total,button153(bmText('恢复默认'),null,()=>{for(const k of Object.keys(changes))delete changes[k];sync();renderParams()},'btn')),
              rows,el153('p','vmHint',bmText('默认沿用当前环境值。自定义编码在启动时确认写入，使用此车机的其他组也会受影响。')));
            sync();renderParams()
          }catch(err){body.textContent=bmText('当前车机未提供可编辑的 CAFD 参数表，沿用原配置。');pending=false}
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
        if(!p||value==null||(p.options?.length?!p.options.some(o=>o.value===value):!Number.isInteger(value)||value<0||value>p.max))throw Error(bmText('编码不适用：')+name);
        if(p.value!==value)changes[name]=value
      }
      const fields=Object.keys(changes);
      if(!fields.length)return true;
      if(IDE.state.running||IDE.state.pair?.mode==='cluster')throw Error(bmText('应用组编码前请先停止当前虚拟机。'));
      if(!confirm(bmText('将写入 ')+g.name+bmText(' 使用的车机环境，共用该环境的组也会受到影响。继续吗？\n')+fields.map(k=>k+' → '+changes[k]).join('\n')))return false;
      await post(url+'/flash',{changes});
      for(let i=0;i<180;i++){
        await new Promise(r=>setTimeout(r,750));
        const result=await api(url+'/flash');
        if(result.state==='done')return true;
        if(result.state==='error')throw Error(result.error||bmText('编码失败'))
      }
      throw Error(bmText('编码尚未完成，请查看编码页。'))
    }
    async function enterGroup(g,s){
      rememberActive(g,s);
      showPair(s);
      if(g.mode==='host'||!Object.keys(g.values||{}).length)return;
      for(let i=0;i<150;i++){
        const now=await api('/api/candidate/status');
        if(now.instance!==s.instance||now.mode!==g.mode||now.kind!==g.kind)return;
        if(now.meter==='error')throw Error(now.reason||bmText('仪表启动失败'));
        if(now.revision&&now.meter!=='boot'){
          const params=new URLSearchParams({env:now.env});
          if(now.mode==='cluster')params.set('solo',now.instance);
          await post('/api/input/f-meter?'+params,{revision:now.revision,values:g.values});return
        }
        await new Promise(r=>setTimeout(r,800))
      }
      throw Error(bmText('仪表未就绪，配置未应用。'))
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
        if(live.env!==g.env||!equalPair(seen,live)||activeRow(groupRows(),live)?.id!==g.id)throw Error(bmText('当前虚拟机已变化，列表已更新。'));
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
        if(JSON.stringify(old)!==JSON.stringify(groups))throw Error(bmText('其他页面已更改虚拟机组，请刷新。'));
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
          if(!r.ok)throw Error(bmText('无法读取虚拟机组'));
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
      for(const text of [bmText('名称'),bmText('车机系统'),bmText('显示规格'),bmText('语言'),bmText('仪表盘'),bmText('操作')])labels.append(el153('span','',text));
      list.append(labels);
      const rows=groupRows(),live=IDE.state.pair,running=activeRow(rows,live);
      for(const group of rows){
        const active=group===running;
        const e=IDE.envById(group.env),soloMode=group.mode==='cluster';
        const desc=e?describe(e):null;
        const hu=soloMode?'—':desc?desc.version.startsWith(desc.type)?desc.version:desc.type+' · '+desc.version:bmText('环境缺失');
        const boardKey=active?live.kind:group.mode==='host'?'':group.kind;
        const meter=boardNames[boardKey]||'—';
        if(!tokens.every(t=>[group.name,group.original?bmEnvName(group.name):'',e?.name,e?.chassis,hu,meter].join(' ').toLowerCase().includes(t)))continue;
        const row=div153('vmLine');row.dataset.group=group.id;
        const edit=button153(bmText('配置'),null,()=>configure(soloMode?null:e,group),'btn');
        const launch=active?button153(bmText('停止'),null,()=>stopGroup(group,live),'btn vmStop'):button153(bmText('启动'),'go',()=>launchGroup(group),'btn primary');
        launch.disabled=(!active&&!soloMode&&e?.build?.state!=='ready'&&!IDE.isRunning(group.env))||waiting;
        edit.disabled=!e&&!soloMode;
        const actions=div153('vmActions',edit,launch);
        if(active){
          row.classList.add('vmCurrent');
          const enter=button153(bmText('驾驶舱'),null,()=>IDE.go(soloMode?'instrument':'execucao/'+encodeURIComponent(group.env)),'btn vmEnter');
          actions.prepend(enter)
        }
        const title=el153('strong','',group.original?bmEnvName(group.name):group.name);title.title=title.textContent;
        const thumb=picture(soloMode?group.kind:e?shot(e):'',group.name);
        const info=e?.coding||{};
        const lang=soloMode?'':langName(group.coding?.language||info.language);
        const screen=soloMode?'':displayName(info.display);
        const board=div153('vmBoard',el153('span','',meter));
        if(boardKey&&!soloMode)board.prepend(picture(boardKey,meter));
        row.append(div153('vmIdentity',thumb,title),el153('span','vmHU',hu),el153('span','vmSize',screen||'—'),el153('span','vmLocale',lang||'—'),board,actions);
        if(!boardKey&&group.mode==='host'&&generation(group.env)){
          const plus=button153(bmText('添加仪表'),null,()=>{edit.click();dialog?.querySelector('[data-choice=both]')?.click()},'vmAddBoard');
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
      if(list.childElementCount===1)list.append(el153('p','bmEmpty',bmText('没有匹配的虚拟机组')))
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
          if(IDE.state.running||IDE.state.running_envs?.length||now?.mode==='cluster')throw Error(bmText('请先停止当前虚拟机。'));
          await post('/api/env/'+encodeURIComponent(id)+'/start',{});
          await IDE.refreshState();rememberActive(g,IDE.state.pair);IDE.go('execucao/'+encodeURIComponent(id));return
        }
        if(!now||now.mode==='external')throw Error(bmText('请先停止当前车机。'));
        const same=now.env===id&&((now.mode==='cluster')===(mode==='cluster'));
        if(same&&mode===now.mode&&(mode==='host'||kind===now.kind&&now.meter!=='error')){await enterGroup(g,now);return}
        if(now.mode!=='off'&&!same&&!window.confirm(bmText('切换组将关闭当前虚拟机，继续吗？')))return;
        if(same&&now.mode==='both'&&mode==='host'&&!window.confirm(bmText('关闭当前仪表盘，保留车机运行？')))return;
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
      heading.textContent=family?family+(' · '+bmText('选择版本')):bmText('选择车机');
      back.hidden=!creating;solo.hidden=original.hidden=!creating||!!family;create.hidden=creating;
      input.placeholder=creating?bmText('搜索车机或版本'):bmText('搜索虚拟机组');
      input.setAttribute('aria-label',input.placeholder);
      document.querySelector('.vmNavNew')?.classList.toggle('selected',creating);
      if(!creating){heading.textContent=bmText('虚拟机组');list.replaceChildren();renderGroups(tokens);return}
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
      if(!list.children.length)list.append(div153('bmEmpty',el153('span','',bmText('没有匹配的车机')),button153(bmText('清除搜索'),null,()=>{input.value='';render();input.focus()},'btn')))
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
      const labels={os:bmText('系统'),hmi:bmText('界面'),brand:bmText('品牌资源'),app:bmText('应用'),data:bmText('数据'),kernel:bmText('内核'),boot:bmText('引导')};
      const select=(label,fn,cls='')=>button153(label,null,fn,'btn '+cls);
      const local=IDE.state.settings?.psdz_path||'';
      db.value=local;db.placeholder=bmText('选择包含 mainseries 和 swe 的 psdzdata 目录');db.setAttribute('aria-label',bmText('PSdZData 目录'));
      let loaded=local,request=0,changes={},record=null;
      const msg=(node,s,err=false)=>{node.textContent=s;node.classList.toggle('fwError',err)};
      const refreshDb=()=>summary.textContent=loaded?(IDE.state.settings?.psdz_ok?bmText('已连接'):bmText('目录不可用')):bmText('未指定');
      refreshDb();
      let cancelBrowse,folderCache;
      function browse(mode,start,title,after,item=null){
        cancelBrowse?.();
        return new Promise(resolve=>{
          const panel=div153('fwBrowser'),where=el153('input','fwLocation'),entries=div153('fwEntries');
          const done=value=>{panel.remove();cancelBrowse=null;resolve(value)};
          cancelBrowse=()=>done();
          const up=select(bmText('上一级'),()=>open(parent)),go=select(bmText('转到'),()=>open(where.value));
          const use=select(bmText('选择此目录'),()=>done(current),'primary fwUseDir');
          const close=select(bmText('取消'),()=>done());
          const label=el153('strong','',title);
          where.setAttribute('aria-label',bmText('本机文件夹路径'));where.spellcheck=false;where.oninput=()=>{use.disabled=where.value!==current};
          let parent='',current='',epoch=0;
          use.hidden=mode!=='dir';use.disabled=true;
          panel.append(label,div153('fwLine',where,go,up,use,close),entries);
          after.after(panel);
          where.onkeydown=ev=>{if(ev.key==='Enter'){ev.preventDefault();ev.stopPropagation();open(where.value)}};
          panel.onkeydown=ev=>{if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();done()}};
          async function open(path){
            const check=++epoch;
            use.disabled=up.disabled=true;
            where.value=path||'~';entries.textContent=bmText('正在读取目录…');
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
              if(!files.length)entries.textContent=item?bmText('此目录没有匹配的软件包。'):bmText('没有下级目录。');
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
                if(at<files.length){const more=select(bmText('继续显示'),()=>{more.remove();batch()});entries.append(more)}
              }
              batch();entries.scrollTop=0
            }catch(e){if(check===epoch)entries.textContent=bmText('目录无法打开，请检查路径。')}
          }
          open(start);where.focus({preventScroll:true});panel.scrollIntoView({block:'nearest'})
        })
      }
      const browseDb=select(bmText('选择目录'),async()=>{
        try{const path=await browse('dir',db.value,bmText('选择本机 PSdZData'),dbRow);if(path){db.value=path;msg(dbMsg,bmText('点击保存目录后使用此数据库。'))}}catch(e){msg(dbMsg,e.message,true)}
      });
      async function setDb(path){
        if(Object.keys(changes).length){msg(dbMsg,bmText('请先保存或重置下方的文件选择。'),true);return}
        if(!path&&!loaded){msg(dbMsg,bmText('请先选择目录。'),true);return}
        box.inert=true;
        try{
          const r=await post('/api/settings',{psdz_path:path});
          if(!r.ok)throw Error(bmText('目录无效，请选择同时包含 mainseries 和 swe/swfl 的 psdzdata 目录。'));
          IDE.catalog=null;loaded=db.value=path;await IDE.refreshState();refreshDb();
          msg(dbMsg,path?bmText('已保存本机目录。'):bmText('已解除关联，文件保留在原处。'));
          clear.hidden=!path;await load()
        }catch(e){msg(dbMsg,e.message,true)}finally{box.inert=false}
      }
      const clear=select(bmText('解除关联'),()=>setDb(''));clear.hidden=!local;
      const saveDb=select(bmText('保存目录'),()=>db.value.trim()?setDb(db.value.trim()):msg(dbMsg,bmText('请先选择目录。'),true),'primary');
      const dbHead=div153('fwHead',el153('h2','','PSdZData'),summary);
      const dbRow=div153('fwLine',db,browseDb,saveDb,clear);
      box.append(dbHead,dbRow,dbMsg);
      const choices=(env?[env]:IDE.state.envs).filter(e=>!['ccc','idx'].includes(e.kind));
      if(!choices.length){box.append(el153('p','fwInfo',bmText('此环境使用独立镜像，没有可替换的 SWFL 项。')));return box}
      for(const e of choices){
        const v=describe(e).version;
        target.add(new Option(env?v:([v,e.name].join('   ·   ')),e.id))
      }
      const current=IDE.state.pair?.env;
      if(!env&&choices.some(e=>e.id===current))target.value=current;
      target.setAttribute('aria-label',bmText('选择固件对应的本机环境'));target.hidden=!!env;
      let selected=target.value;
      target.onchange=()=>{
        if(Object.keys(changes).length&&!confirm(bmText('切换车机会放弃未保存的文件选择，继续切换？'))){target.value=selected;return}
        selected=target.value;load()
      };
      const note=el153('p','fwInfo');
      const save=select(bmText('保存文件选择'),async()=>{
        const id=selected;
        box.inert=true;
        try{
          const data=await post(url(id),{revision:record.revision,paths:changes});
          if(id===selected){paint(data);msg(result,bmText('选择已保存，重新构建时使用。现有镜像保持不变。'))}
          await IDE.refreshState()
        }catch(e){msg(result,e.message,true)}finally{box.inert=false}
      },'primary fwSave');
      const reset=select(bmText('重置选择'),()=>load());
      const bar=div153('fwFoot',result,reset,save);
      const url=id=>'/api/env/'+encodeURIComponent(id)+'/firmware';
      box.append(div153('fwHead',el153('h2','',bmText('单独选择 SWFL')),target,count),note,rows,bar);
      function paint(data){
        cancelBrowse?.();record=data;changes={};rows.replaceChildren();msg(result,'');save.disabled=true;
        count.textContent=data.items.filter(it=>it.found).length+' / '+data.items.length+bmText(' 已定位');
        note.textContent=(data.shared?bmText('本代车机共用软件包。'):bmText('同一车机的虚拟机组共用来源。'))+bmText(' 仅保存本机引用，手选优先，重新构建时生效。');
        for(const it of data.items){
          const label=div153('fwName',el153('strong','',labels[it.role]||it.prefix.toUpperCase()),el153('code','',it.id));
          const path=el153('input','fwPath');path.value=it.path||'';path.title=path.value;
          const name=it.prefix+'_'+it.id+'.bin.'+(it.version||'xxx_xxx_xxx');
          path.placeholder=name;path.setAttribute('aria-label',name);path.spellcheck=false;
          const opt=el153('select','fwVersion');opt.setAttribute('aria-label',it.id+bmText(' 数据库版本'));
          opt.add(new Option(bmText('数据库版本'),''));
          for(const f of it.options||[])opt.add(new Option(f.version,f.path));
          opt.hidden=opt.length===1;
          const status=el153('span','fwInfo',it.found?(it.source==='manual'?bmText('手选'):(it.path?.split('.').pop()||bmText('就绪'))):bmText('待选择'));
          function choose(v){
            if(path.value!==(v||''))path.value=v||'';path.title=path.value;
            if(v===(it.path||''))delete changes[it.key];else changes[it.key]=v;
            status.textContent=Object.hasOwn(changes,it.key)?(v===null?bmText('自动'):bmText('待保存')):(it.found?bmText('就绪'):bmText('待选择'));
            save.disabled=!Object.keys(changes).length;
            const changedVersion=!data.shared&&data.items.some(i=>changes[i.key]&&i.path&&changes[i.key].split('.').pop()!==i.path.split('.').pop());
            msg(result,changedVersion?bmText('选择了不同版本，实际兼容性由构建器检查。'):'')
          }
          path.oninput=()=>choose(path.value);path.onchange=()=>choose(path.value.trim());
          opt.onchange=()=>{if(opt.value)choose(opt.value);opt.selectedIndex=0};
          const pick=select(bmText('选文件'),async()=>{
            try{
              const start=path.value?path.value.replace(/[\\/][^\\/]+$/,''):loaded?loaded+'/swe/'+it.prefix:'';
              const file=await browse('file',start,bmText('选择 ')+name,row,it);
              if(file)choose(file)
            }catch(e){msg(result,e.message,true)}
          },'fwPick');
          const row=div153('fwLine fwFile',label,path,opt,status,pick);row.dataset.role=it.key;
          if(it.source==='manual')row.append(select(bmText('自动'),()=>choose(null)));
          rows.append(row)
        }
      }
      async function load(){
        cancelBrowse?.();const version=++request;
        rows.replaceChildren();record=null;changes={};save.disabled=true;count.textContent=bmText('读取中…');msg(result,'');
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
      heading.textContent=bmText('固件来源');list.replaceChildren(sourceForm(null));list.scrollTop=0
    }
    function inlineSources(e){
      const details=el153('details','fwDetail');details.append(el153('summary','',(bmText('固件来源')+' · PSdZData / SWFL')));
      details.ontoggle=()=>{if(details.open&&details.childElementCount===1)details.append(sourceForm(e))};
      return details
    }
    function configure(e,editing=null){
      chosen=e?.id||'';
      const meterOnly=!e,capable=meterOnly||!!generation(e.id);
      const d=editing?showDialog(bmText('编辑虚拟机组'),'bmAsk'):el153('section','bmAsk vmWizard');
      const version=e?describe(e).version:'';
      const unit=e?(version.startsWith(family)?version:family+' · '+version):bmText('仅仪表');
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
      if(incompatible&&editing?.mode==='both')note.textContent=bmText('此车机仅支持 F 系 6WB 或 i8 I12。请重新选择仪表盘并保存。');
      const submit=button153(bmText('启动'),null,start,'btn primary');
      const cancel=button153(bmText('取消'),null,()=>d.close(),'btn');
      if(e)d.append(summary);
      if(e&&capable){
        form.append(el153('span','vmPrompt',bmText('仪表盘')));
        for(const [key,label] of [['host',bmText('不添加')],['both',bmText('添加仪表盘')]]){
          const option=el153('label'),radio=el153('input');
          radio.type='radio';radio.name='vmBoardChoice';radio.dataset.choice=key;radio.value=key;
          radio.onchange=()=>{mode=key;paint()};option.append(radio,el153('span','',label));form.append(option)
        }
        d.append(form)
      }
      if(!capable)d.append(el153('p','bmHint',bmText('此版本暂不支持联动仪表盘。')));
      const meterSelect=el153('select','vmMeterSelect');
      if(capable){
        for(const [key,label] of boards)meterSelect.append(new Option(label,key));
        meterSelect.value=kind;meterSelect.setAttribute('aria-label',bmText('仪表型号'));
        meterSelect.onchange=()=>{kind=meterSelect.value;paint()};
        models.append(el153('span','',bmText('仪表型号')),meterSelect);d.append(models)
      }
      const editor=optionsEditor(d,e,editing);
      const images=div153('vmImages');
      if(e)images.append(picture(shot(e),editing?e.name:unit));
      images.append(editor.boardPreview);
      d.querySelector('.dialogHeading').after(images);
      d.append(note,div153('bmActions',cancel,submit));
      const name=el153('input','vmName');
      name.maxLength=80;name.placeholder=bmText('虚拟机组名称');name.setAttribute('aria-label',name.placeholder);
      let typed=!!editing;
      name.oninput=()=>{typed=true};
      const defaultName=()=>[editing?e?.name:e?unit:'',mode==='host'?'':boardNames[kind]].filter(Boolean).join(' + ');
      name.value=editing?.name||'';
      d.append(name);
      const footer=d.querySelector('.bmActions');d.append(footer);
      if(editing){
        if(e)footer.prepend(button153(bmText('管理车机'),null,()=>{d.close();manage()},'btn'));
        if(!editing.original){
          footer.prepend(button153(editing.id.startsWith('env:')?bmText('恢复默认'):bmText('移除组'),null,async()=>{
            if(waiting||!confirm(bmText('移除此组的配置？原车机环境、镜像和存档均保留。')))return;
            waiting=true;d.inert=true;
            try{await writeGroups(groups.filter(g=>g.id!==editing.id));d.close();returnHome()}
            catch(err){note.textContent=err.message}finally{waiting=false;d.inert=false}
          },'btn'))
        }
      }
      const tabs=div153('vmTabs'),general=div153('vmPage'),coding=d.querySelector('div.vmOptions'),instrument=d.querySelector(':scope > details.vmOptions');
      const caption=div153('vmNameRow',el153('span','',bmText('组名称')),name);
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
        const prev=button153(bmText('返回'),null,()=>wizard.back(),'btn');
        const advance=button153(bmText('继续'),null,()=>go(stage+1),'btn primary vmContinue');
        const panels=[instrumentPage,settings,review];
        content.append(title,...panels,note,footer);
        footer.replaceChildren(button153(bmText('取消'),null,returnHome,'btn'),prev,advance,submit);
        d.replaceChildren(body);list.replaceChildren(d);page.classList.add('configuring');
        input.closest('.findCar').hidden=original.hidden=solo.hidden=sourceBtn.hidden=true;
        let stage=2;
        function go(n){
          if(n>2&&!mode)return;
          stage=n;steps(n,meterOnly);list.scrollTop=0;
          heading.textContent=bmText('新建虚拟机组');
          title.textContent=[meterOnly?bmText('选择仪表盘'):capable?bmText('是否添加仪表盘？'):bmText('车机模式'),bmText('编码与显示'),bmText('确认虚拟机组')][n-2];
          panels.forEach((panel,i)=>panel.hidden=i!==n-2);
          note.textContent='';advance.hidden=n===4;submit.hidden=n!==4;
          advance.querySelector('span').textContent=n===2?bmText('继续配置'):bmText('核对配置');
          if(n===3){
            if(options)options.open=true;
            instrument.open=true
          }
          if(n===4){
            const count=o=>Object.keys(o).length?bmText('自定义 ')+Object.keys(o).length+bmText(' 项'):bmText('默认');
            report.replaceChildren();
            for(const [key,val] of [[bmText('车机系统'),unit],[bmText('仪表盘'),mode==='host'?bmText('不添加'):boardNames[kind]],[(bmText('车机')+' CAFD'),e&&count(editor.changes)],[bmText('仪表配置'),mode!=='host'&&count(editor.values)]]){
              if(val)report.append(div153('vmFact',el153('span','',key),el153('strong','',val)))
            }
          }
          title.tabIndex=-1;title.focus({preventScroll:true})
        }
        wizard={go,advance,boardList,choiceLabel,back:()=>stage===2?d.close():go(stage-1)};
        paint();go(2);return
      }
      if(e)coding.prepend(inlineSources(e));
      const panes=[[bmText('常规'),general],[(bmText('车机')+' CAFD')+(Object.keys(editor.changes).length?' · '+Object.keys(editor.changes).length:''),coding],[bmText('仪表配置'),instrument]];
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
        submit.querySelector('span').textContent=editing?bmText('保存'):bmText('创建虚拟机组')
      }
      async function start(){
        if(waiting||submit.disabled)return;
        const value=name.value.trim();
        if(!value){note.textContent=bmText('请输入虚拟机组名称');if(editing)activate(0);name.focus();return}
        if(groupRows().some(g=>g.id!==editing?.id&&g.name===value)){
          note.textContent=bmText('该名称已使用，请给新组换个名称。');if(editing)activate(0);name.focus();name.select();return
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
      const close=button153(IDE.t('Close'),'close',()=>d.close(),'btn');close.setAttribute('aria-label',IDE.t('Close'));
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
  // The saved UI language arrives asynchronously with the first state response.
  // Build the sidebar after setLang and before the runtime scans data-i18n.
  const selectInitialLanguage=IDE.setLang;
  IDE.setLang=function(code){
    IDE.setLang=selectInitialLanguage;
    selectInitialLanguage(code);
    if(!document.querySelector('.singleShell'))installShell(document.getElementById('view'));
  };
  wrap153('catalog',libraryView);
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
        const more=button153(bmText('高级'),null,()=>{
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
          cic.querySelector('.quick').setAttribute('aria-label',bmText('车内功能'));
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
    const config=button153(bmText('底盘与仪表'),'tools',()=>unfold(settings.hidden),'config153');
    const configHead=div153('section153',el153('b','',bmText('当前配置')),topLinks,button153(bmText('收起'),'close',()=>unfold(false)));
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
      const desc=bmText(barEnv.querySelector('.muted')?.textContent||'');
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
      const key=el153('select');key.setAttribute('aria-label',bmText('启动时搭配的仪表'));
      for(const [k,v]of compatibleBoards(known)){const opt=el153('option','',v);opt.value=k;key.append(opt)}
      const pick=choiceFor(IDE.state.pair);
      key.value=eid===carIDs.g5?'g30-high':pick.kind||'6wb';
      let pending=false;
      async function start182(mode){
        if(pending||!stop.hidden)return;
        const prior=IDE.state.pair;
        if(!prior||prior.mode!=='off'){IDE.go('ambientes');return}
        pending=true;msg.textContent=bmText('正在启动…');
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
        }catch(e){msg.textContent=e.message||bmText('车机启动失败')}
        finally{pending=false;for(const n of buttons(banner,'button,select'))n.disabled=false}
      }
      banner.append(msg);
      if(gen)banner.append(key,ctl(bmText('启动双屏'),()=>start182('both')));
      banner.append(ctl(bmText('仅启动中控'),()=>start182('host')));
      const change=el153('a','',bmText('其它配置'));change.href='#/ambientes';banner.append(change);
      screens.before(banner);banner.hidden=true;
      const sync=()=>{
        banner.hidden=!(stop?.hidden&&known);page.classList.toggle('off182',!banner.hidden);
        if(!banner.hidden&&!pending&&IDE.state.pair?.mode&&IDE.state.pair.mode!=='off')msg.textContent=bmText('已有实例在运行，选择配置后切换')
      };
      const watch=new MutationObserver(sync);if(stop)watch.observe(stop,{attributes:true,attributeFilter:['hidden']});
      signal.addEventListener('abort',()=>watch.disconnect(),{once:true});sync();
    }


    const mid=div153('center179 run-left'),rightBox=div153('ops178'),rightTop=div153('toolbox178');
    const paneR=div153('live178'),contentR=div153('natural178');
    if(meterNav){meterNav.classList.add('direct178');meterNav.setAttribute('aria-label',bmText('仪表与车辆'));lines.append(meterNav)}
    if(tabNav){tabNav.classList.add('direct178');tabNav.setAttribute('aria-label',bmText('中控工具'));tbar.append(tabNav)}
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
    const navTitles={drive:bmText('行驶'),display:bmText('仪表设置'),wheel:bmText('方向盘'),power:bmText('动力电量'),body:bmText('车身灯光'),seats:bmText('安全带·温度'),assist:bmText('巡航辅助'),eco:bmText('里程油耗'),sound:bmText('音频 FM'),pdc:bmText('倒车雷达'),bus:bmText('CAN 诊断')};
    const toolTitles={cicVehicle145:eid==='bmw-cic-high'?bmText('车辆'):bmText('泊车设置'),carplayVM:'CarPlay',logs:bmText('日志'),hud113:bmText('抬头显示'),gps:'GPS',v850:'V850',can:'CAN'};
    const label=(b,x)=>{if(!x)return;const title=b.textContent.trim();b.title=title;b.setAttribute('aria-label',title);b.textContent=x};
    for(const b of panels){
      label(b,navTitles[b.dataset.panel]);
      if(b.dataset.panel==='seats'){
        b.title=bmText('座椅与安全带、左右温度');
        b.setAttribute('aria-description',bmText('可调节主驾和副驾温度'))
      }
    }
    for(const b of tools)label(b,toolTitles[b.dataset.tab]);
    for(const b of buttons(bar,'a.btn')){
      if(b.getAttribute('href')?.startsWith('#/estatisticas'))label(b,bmText('性能'));
      if(b.getAttribute('href')?.startsWith('#/coding'))label(b,bmText('编码'))
    }
    const drive=inside.querySelector('.k6-sheet[data-sheet=drive]'),extra=drive?.querySelector('.dl-extra');
    const extraRows=buttons(extra,'.dl-subgrid > .k6-row');
    if(extra&&drive){
      extra.open=true;
      for(const row of extraRows)row.classList.add('assistRow178');
      for(const n of buttons(drive,'.k6-key')){
        const name=bmText(n.textContent),el=n.parentElement;el.dataset.item178=name;
        if([bmText('双屏电源'),bmText('仪表电源'),bmText('启动与复位')].includes(name))el.classList.add('powerRow178');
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
      const fixed=[bmText('点火开关'),bmText('挡位'),bmText('车速'),bmText('转速'),bmText('驾驶模式'),bmText('顺序换挡')];
      for(const name of fixed){
        const r=buttons(drive,'.k6-row').find(x=>x.dataset.item178===name);
        if(r)pinned.append(r)
      }
      for(const n of buttons(drive,'.dl-feedback,.k6-hint'))meterStats.append(n);
      const onAll=buttons(drive,'.k6-row').find(x=>x.dataset.item178===bmText('快捷操作'));
      if(onAll)drive.prepend(onAll);
    }
    for(const row of buttons(inside,'.k6-sheet:not([data-sheet=drive])>.k6-row')){
      const label=row.querySelector(':scope>.k6-key')?.textContent;
      if(label)row.dataset.item236=label;
    }
    const avSlots=new Map();
    if(pinned.firstChild){
      const acc=buttons(pinned.firstChild,'button').find(b=>bmText(b.textContent)===bmText('附件'));
      if(acc){acc.title=bmText('ACC · 附件档，收音机待机');acc.textContent='ACC'}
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
    const stats=info?ctl(bmText('回读'),()=>{leftId='telemetry';page.dataset.left179='stats';body.scrollTop=0;meterNav.classList.add('quiet178');stats.setAttribute('aria-pressed','true');resizeLater()}):null;
    if(stats){stats.title=bmText('联动数据和仪表信号回读');meterNav.append(stats)}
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
      btn.setAttribute('aria-label',bmText('快捷 · ')+label);btn.dataset.shortcut=String(code);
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
      for(const [c,name]of [[1,bmText('主菜单')],[2,bmText('返回')],[3,bmText('选项')],[4,bmText('媒体')],[6,bmText('电话')],[17,bmText('地图')],[5,eid==='x5-f15-id5'||eid==='bmw-cic-high'?bmText('收音机'):bmText('地图')],[7,bmText('导航')]])driveKey181(c,name);
      for(const [k,text]of [['left',bmText('← 左')],['up',bmText('↑ 上')],['down',bmText('↓ 下')],['right',bmText('右 →')]]){
        const key=ctl(text,()=>ctrl.tilt181?.(k));key.setAttribute('aria-label',bmText('拨动 · ')+text);dirs181.append(key)
      }
      fast181.append(hot181,dirs181,car181);contentR.insertBefore(fast181,tabs);
      for(const [k,title]of [['pdc','PDC'],['reverse',bmText('挂入 R 挡')],['brake',bmText('驻车制动')],['bc',bmText('BC 键')],
         ['leftTurn',bmText('左转灯')],['rightTurn',bmText('右转灯')],['hazard',bmText('双闪')],['flash',bmText('闪灯')],
         ['beam',bmText('近光灯')],['highBeam',bmText('远光灯')],['welcome',bmText('迎宾')],['lamp',bmText('灯光自检')],
         ['door',bmText('主驾门')],['trunk',bmText('后备厢')],['close',bmText('关全车门')],['belt',bmText('主驾安全带')],
         ['rearLeft',bmText('左后门')],['rearRight',bmText('右后门')],['hood',bmText('引擎盖')]]){
        if(!meter&&!['pdc','reverse'].includes(k))continue;
        const b=ctl(title,()=>{
          if(k==='pdc'||k==='reverse'){
            const n=parkSource181?.[k==='pdc'?'power':'reverse'];
            if(n&&!n.disabled)n.click()
          }else if(paired&&meter?.controls181?.[k])meter.controls181[k]()
        });
        b.setAttribute('aria-label',(bmText('常用')+' · ')+title);b.hidden=true;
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
          b.disabled=n.disabled;b.setAttribute('aria-label',(bmText('常用')+' · ')+label);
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
        avNav.replaceChildren();avSlots.clear();addAV('quick',bmText('常用'),bmText('常用操作'));
        const labels={music:bmText('媒体库'),keys:bmText('电源'),air:bmText('空调'),phone:bmText('手机'),drivers:bmText('驾驶员'),manual:bmText('手册'),park:bmText('泊车'),maps:bmText('地图'),rear:bmText('后排'),eco4:bmText('节能'),aux:bmText('主机')};
        for(const [k,title]of api.choices)addAV(k,labels[k]||title,title);
        avNav.dataset.bound='1';
        if(['quick','av'].includes(page.dataset.area))useAV(wanted);else if(page.dataset.area==='tools')api.show('compact')
      }else if(!api&&!avSlots.size){
        addAV('quick',bmText('常用'),bmText('常用操作'));
        if(panel)addAV('music',bmText('媒体库'),bmText('媒体与音量'));
        else if(media.querySelector(':scope > details')&&['x5-f15-id5','better-nbt-g30'].includes(eid))addAV('park5',bmText('泊车场景'));
        else if(Array.from(media.children).some(x=>!x.matches('.card-title,.bmw-bezel,style,script')))addAV('console',bmText('车机控制'))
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
      config.title=problem||(unsaved?bmText('底盘与仪表有未应用的设置'):bmText('选择底盘、主题和联动仪表'));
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
        for(const [k,label,ok] of [['rotor',bmText('旋钮'),true],['pad',bmText('触控板'),pad],['help',bmText('键盘'),tip]]){
          if(!ok)continue;
          const b=ctl(label,()=>player(k));ctlHead.append(b);rightTabs.set(k,b)
        }
        player('rotor');
        if(pad){
          const note=div153('touchOff178',el153('span','',bmText('手写板将在车机启用触控时显示')));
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
        const enter=ctl(bmText('确认'),e=>{if(e.detail===0){ctrl.enter178?.(true);ctrl.enter178?.(false)}});
        const release=()=>{if(held)ctrl.enter178?.(false);held=false;enter.classList.remove('held178')};
        enter.addEventListener('pointerdown',e=>{
          if(e.button!==0||!e.isPrimary)return;
          e.preventDefault();enter.setPointerCapture(e.pointerId);held=true;enter.classList.add('held178');ctrl.enter178?.(true)
        });
        for(const type of ['pointercancel','lostpointercapture','pointerup'])enter.addEventListener(type,release);
        window.addEventListener('blur',release,{signal});signal.addEventListener('abort',release,{once:true});
        move.append(turnKey(-1,bmText('↶ 左转')),enter,turnKey(1,bmText('右转 ↷')));ctrl.append(move);
      }
    }
    const widg=[];
    function pager(parent,surface,content,name){
      const pages=div153('pageBtns178'),index=el153('span','','1/1');
      const back=ctl(bmText('上页'),()=>turn(-1)),next=ctl(bmText('下页'),()=>turn(1));
      back.setAttribute('aria-label',name+bmText('上页'));next.setAttribute('aria-label',name+bmText('下页'));
      const scope=parent===mid?'host':'meter';
      const widen=ctl(bmText('加宽'),()=>{
        autoRear188=false;
        const large=outer.dataset.wide179===scope;
        if(large)delete outer.dataset.wide179;else outer.dataset.wide179=scope;
        widen.querySelector('span').textContent=large?bmText('加宽'):bmText('恢复并排');
        surface.scrollTop=0;resizeLater()
      });
      widen.setAttribute('aria-label',name+bmText('操作区切换宽度'));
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
    if(meter)pager(rootCtl,body,inside,bmText('仪表'));
    if(!solo)pager(mid,paneR,contentR,bmText('车机'));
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
        out.push([title,bmText('仪表与车辆'),()=>useMeter(b)]);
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
      for(const b of tools)out.push([b.title||b.textContent,bmText('中控工具'),()=>useTool(b)]);
      for(const [k,b] of avSlots)out.push([b.title||b.textContent,bmText('车机与媒体'),()=>useAV(k)]);
      for(const [k,b] of rightTabs)out.push([b.textContent,'iDrive',()=>b.click()]);
      if(config.isConnected)out.push([bmText('底盘与仪表配置'),bmText('当前主机'),()=>unfold(true)]);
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
    const done=button153(IDE.t('Close'),'close',()=>d.close(),'btn');done.setAttribute('aria-label',IDE.t('Close'));
    d.append(div153('dialogHeading',el153('h2','',title),done));
    d.addEventListener('close',()=>d.remove(),{once:true});
    d.addEventListener('keydown',ev=>ev.stopPropagation());
    document.body.append(d);d.showModal();return d
  }
  function filesButton(eid){
    return button153(bmText('文件位置'),null,async()=>{
      const d=toolWindow(bmText('编码文件与 E-Sys'),'bmwFiles');
      const url='/api/env/'+encodeURIComponent(eid)+'/coding-files';
      const note=el153('p','bmwMsg',bmText('正在读取文件位置…'));d.append(note);
      try{
        const data=await api(url);
        note.textContent=IDE.envById(eid)?.name||eid;
        for(const f of data.files){
          const caption=el153('small','',f.path);caption.title=f.path;
          const show=button153(f.key==='caf'?bmText('打开目录'):bmText('打开位置'),null,async()=>{
            try{await post(url,{key:f.key});note.textContent=bmText('已在资源管理器中定位 ')+f.name}
            catch(e){note.textContent=e.message}
          },'btn');
          show.dataset.file=f.key;
          const copy=button153(bmText('复制路径'),null,async()=>{
            try{await navigator.clipboard.writeText(f.path);copy.lastChild.textContent=bmText('已复制')}catch{note.textContent=f.path}
          },'btn');
          d.append(div153('bmwFile',div153('bmwPath',el153('strong','',f.label),caption),copy,show))
        }
        d.append(el153('p','bmwMsg',bmText('当前配置保存在 env.json。E-Sys 读取 NCD，CAFD 提供参数定义。独立 NCD 与虚拟机不自动同步。')))
      }catch(e){note.textContent=e.message}
    },'btn bmwLocate')
  }
  function displayPanel(eid,which){
    const names={host:bmText('车机'),cluster:bmText('仪表'),hud:'HUD'};
    const dlg=toolWindow(names[which]+bmText('显示输出'),'bmwPorts');
    dlg.dataset.display=which;
    const hint=el153('p','bmwMsg',IDE.envById(eid)?.name||eid);
    const list=div153('bmwChannelList'),err=el153('p','bmwError');
    dlg.append(hint);
    let direct,info;
    function updateWindow(s){
      info=s;
      direct.disabled=!s.meter||s.env!==eid;
      direct.lastChild.textContent=s.window?bmText('关闭窗口'):bmText('打开低延迟窗口');
      direct.classList.toggle('primary',!s.window)
    }
    if(which==='cluster'){
      direct=button153(bmText('打开低延迟窗口'),null,async()=>{
        if(!info||busy)return;
        busy=true;direct.disabled=true;err.textContent='';
        try{updateWindow(await post('/api/game-link',{action:'window',enable:!info.window,env:eid,revision:info.revision}))}
        catch(e){err.textContent=e.message}finally{busy=false}
      },'btn bmwDirect');
      direct.disabled=true;
      dlg.append(div153('bmwChannel bmwShared',div153('bmwPath',el153('strong','',bmText('本机直显 · 共享内存')),
        el153('small','',bmText('仅显示原厂仪表画面。双击或 F11 全屏，T 置顶，Esc 退出。'))),direct))
    }
    dlg.append(list,err,el153('p','bmwMsg',bmText('VNC 仅本机只读 · RFB / Raw。游戏端使用上方地址和端口。停止虚拟机时自动关闭。')));
    const labels={host:bmText('车机 VNC'),cluster:bmText('仪表 VNC'),hud:'HUD VNC'};
    const controls={};let busy=false;
    function draw(data){
      for(const item of data.channels){
        if(item.display!==which)continue;
        const key=item.display,ready=item.available&&item.env===eid;
        if(!controls[key]){
          const port=el153('input');port.type='number';port.min='1024';port.max='65535';port.value=item.port;port.setAttribute('aria-label',labels[key]+bmText('端口'));
          const note=el153('small');
          const copy=button153(bmText('复制地址'),null,async()=>{
            try{await navigator.clipboard.writeText('127.0.0.1:'+port.value);copy.lastChild.textContent=bmText('已复制');setTimeout(()=>copy.lastChild.textContent=bmText('复制地址'),1400)}
            catch{err.textContent='127.0.0.1:'+port.value}
          },'btn');
          const toggle=button153(bmText('开启'),null,async()=>{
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
        c.toggle.lastChild.textContent=item.enabled?bmText('关闭'):bmText('开启');
        c.toggle.classList.toggle('primary',!item.enabled&&ready);
        c.note.textContent=!ready?bmText('当前无信号源'):item.enabled?item.size.join(' × ')+' · '+item.clients+bmText(' 个连接 · ')+item.frames+bmText(' 帧'):bmText('未开启')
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
    const hu=stream('host',bmText('车机 VNC'),'host'),dash=stream('cluster',bmText('仪表 VNC'),'wheel'),hud=stream('hud','HUD VNC',null);
    dash.title=bmText('独立仪表窗口 · 本机低延迟直显 / VNC');
    let gameState,stopped=false,pending=false,timer;
    const beam=button153('BeamNG','vehicle',async()=>{
      if(pending||!gameState)return;
      pending=true;beam.disabled=true;
      try{
        const s=await post('/api/game-link',{action:'beamng',enable:!gameState.enabled,env:eid,revision:gameState.revision});
        showSource(s);
        IDE.toast(s.enabled?'BetterCAN · '+s.label+' · '+s.transport:bmText('BetterCAN 已断开，已返回手动输入'))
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
      beam.lastChild.textContent=s.sample?'BeamNG · '+(s.rate?s.rate+' Hz':bmText('已连接')):s.enabled?bmText('BeamNG · 待信号'):s.route==='signals'?bmText('BeamNG · 信号'):'BeamNG';
      beam.title=s.error||([s.label,s.transport].filter(Boolean).join(' · ')+' · '+(!s.available?bmText('需要支持虚拟驾驶输入的车机或仪表'):
         s.sample?'Better CAN · UDP '+s.port+' · '+s.size+' B · '+s.sample.speed+' km/h · '+s.sample.rpm+' rpm · '+s.sample.gear+bmText(' 挡 · 点击断开'):
         s.enabled?bmText('Better CAN · 等待 4444 / 4446 有效信号，当前为手动输入。点击断开'):bmText('连接 BetterCAN · BeamNG 车辆信号')));
      dash.hidden=hud.hidden=!s.meter;
      dash.classList.toggle('bmwWindowOn',s.window)
    };
    async function refreshSource(){
      if(stopped)return;
      try{if(!pending){const s=await api('/api/game-link');if(!pending)showSource(s)}}
      catch{beam.disabled=true;beam.lastChild.textContent='BeamNG';beam.dataset.feed='off';beam.title=bmText('无法获取 Better CAN 连接状态')}
      if(!stopped)timer=setTimeout(refreshSource,gameState?.enabled?450:1100)
    }
    const coding=button153(bmText('车机编码'),'tools',()=>IDE.go('coding/'+encodeURIComponent(eid)),'btn bmwCoding');
    const actions=div153('bmwActions');
    if(profile&&!page.classList.contains('pair-single')){
      const fold=button153(bmText('底盘与仪表'),'cogs',()=>{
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
      ['.k6-chassis',bmText('驾驶输入'),'wheel'],
      ['.driveTools>.ctrl-card',bmText('iDrive 控制器'),'cogs'],
      ['.driveTools .pdc157',bmText('倒车雷达'),'vehicle'],
      ['.tabs-card',bmText('诊断与外设'),'pulse']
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
    const home=button153(bmText('虚拟机组'),null,()=>IDE.go('catalog'),'bmwReturn');
    if(idx)bar.querySelector('.idx-link')?.remove();
    bar.prepend(home);
    const stopLocale=bmCockpitLocale(page);
    const off=()=>{stopLocale();stopped=true;clearTimeout(timer);for(const d of document.querySelectorAll('.bmwPorts'))d.close()};
    return off
  }
  function codingDesktop(host,requested){
    const page=host.querySelector('.coding-page');
    if(!page)return;
    const id=requested||IDE.state.running||IDE.state.envs[0]?.id;if(!id)return;
    const actions=page.querySelector('.page-head .row');
    const picker=el153('select','bmwEnvPicker');picker.setAttribute('aria-label',bmText('编码环境'));
    for(const e of IDE.state.envs)picker.add(new Option(bmEnvName(e.name),e.id,false,id===e.id));
    picker.onchange=()=>{
      if(page.querySelector('.cod-bar .btn.primary:enabled')&&!confirm(bmText('放弃本页待处理的编码更改，切换到其他环境？'))){
        picker.value=id;return
      }
      IDE.go('coding/'+encodeURIComponent(picker.value))
    };
    actions?.prepend(picker,filesButton(id));
    const back=button153(bmText('返回驾驶舱'),'wheel',()=>IDE.go('execucao/'+encodeURIComponent(id)),'btn');
    if(IDE.state.running===id)actions?.prepend(back);
    if(IDE.state.envs.some(e=>e.id===id&&e.kind==='mgu7')){
      const file=el153('input');file.type='file';file.hidden=true;
      file.onchange=async()=>{
        const f=file.files[0];file.value='';if(!f)return;
        try{
          if(f.size!==4144)throw Error(bmText('请选择 4144 字节的 ID7 中控 rawcodingdata'));
          const hex=Array.from(new Uint8Array(await f.arrayBuffer()),v=>v.toString(16).padStart(2,'0')).join('');
          const result=await post('/api/env/'+encodeURIComponent(id)+'/capture-preview',{hex});
          const n=Object.keys(result.changes).length;
          if(!n){IDE.toast(bmText('当前值与采集文件一致'));return}
          if(confirm(bmText('将 ')+n+bmText(' 项差异加入待处理更改？同名项采用采集值，确认刷写前不会修改环境。'))){
            page.dispatchEvent(new CustomEvent('bmw-capture',{detail:result.changes}))
          }
        }catch(e){toastErr(e)}
      };
      actions?.append(file,button153(bmText('导入 ID7 采集'),null,()=>file.click(),'btn'))
    }
  }
  wrap153('coding',codingDesktop);
  wrap153('run',cockpitDesktop);wrap153('instrument',cockpitDesktop);
