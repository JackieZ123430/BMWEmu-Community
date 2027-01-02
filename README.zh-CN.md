<h1 align="center"><a name="bmwemu"></a><img src="docs/images/wordmark.png" alt="BMWEmu"></h1>

<p align="center"><a href="https://jackiez123430.github.io/BMWEmu-Community/?lang=zh">官网与实录</a> &nbsp;·&nbsp; <a href="README.md">English</a> &nbsp;·&nbsp; <strong>简体中文</strong></p>

<p align="center"><strong>车机主机 &nbsp;·&nbsp; 原厂仪表 &nbsp;·&nbsp; RAM 功放</strong><br>在电脑上体验 BMW iDrive，用手动控制或 BeamNG 实时遥测驱动车辆信号。</p>

<p align="center"><a href="https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/id5-g30-high.mp4"><img src="docs/motion/cockpit.gif" width="100%" alt="ID5 菜单响应旋钮操作，G30 High 仪表从舒适切换到运动模式"></a><br>
<sub>BMW X5 F15 &nbsp; · &nbsp; NBT Evo ID5 &nbsp; + &nbsp; G30 High &nbsp; · &nbsp; COMFORT → SPORT</sub></p>

**原速实录**　[ID5 + G30 High](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/id5-g30-high.mp4)　·　[CIC High + 6WB](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/cic-6wb.mp4)　·　[完整驾驶舱](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/full.mp4)　**MP4**

<p align="center"><a href="https://github.com/JackieZ123430/BMWEmu-Community/releases/latest">下载</a> &nbsp;·&nbsp; <a href="docs/GALLERY.md">模拟器图集</a> &nbsp;·&nbsp; <a href="#快速开始">快速开始</a> &nbsp;·&nbsp; <a href="#模拟了哪些硬件">模拟硬件</a> &nbsp;·&nbsp; <a href="#连接-beamng">BeamNG</a> &nbsp;·&nbsp; <a href="#参考项目与致谢">致谢</a><br>
<a href="https://github.com/JackieZ123430/BMWEmu-Community/wiki">技术文档</a> &nbsp;·&nbsp; <a href="https://github.com/JackieZ123430/BMWEmu-Community/discussions">讨论区</a> &nbsp;·&nbsp; <a href="CITATION.cff">引用 BMWEmu</a></p>

### 驾驶舱三大件

| 车机主机 · HU | 原厂仪表 · KOMBI | 接收音频模块 · RAM 功放 |
| --- | --- | --- |
| 转动 iDrive 旋钮，在中控屏切换菜单。 | 改变车速、挡位和驾驶模式，观察指针、数字车速和仪表布局的变化。 | 在支持的 ID8 环境里，使用本地音源混合触控反馈、转向灯声和泊车提示音。 |

### 社区版范围

保留 BMWEmu Web 驾驶舱、虚拟机组、手动驾驶控制和 BeamNG 输入。移除手动故障注入、前排副驾车门、占座和安全带输入，其余座位沿用原来的位置。G 系仪表客户端保留导航文字、媒体和行车数据，去掉额外的画中画视频流。固件自身仍可能产生原厂警告。

实录来自本机 Windows 环境。两段双屏演示由脚本输入车速、转速和旋钮信号。GIF 为减小体积做了抽帧，静音 MP4 保留操作的实际时长。三大件的支持情况随平台变化，首屏 ID5 展示主机和仪表联动，RAM 示例对应 ID8。

下载包包含桌面工具和集成代码。引擎、兼容运行环境、固件、数据库和音源均需另行准备。

## 车机实测画面

从 CCC 十字菜单、CIC 列表到 iDrive 卡片，CIC、ID5 和 ID6 展示实际切换过程。点击各预览可查看原始分辨率的静态截图。

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-ccc.png"><img src="docs/images/screen-ccc.png" width="100%" alt="CCC 模拟器实测 · 经典十字菜单"></a><br><strong>CCC</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-cic.png"><img src="docs/motion/cic-high.gif" width="100%" alt="CIC High 模拟器实测 · 纵向主菜单"></a><br><strong>CIC High</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-id4.png"><img src="docs/images/screen-id4.png" width="100%" alt="NBT Evo · ID4 模拟器实测 · 多媒体与导航"></a><br><strong>NBT Evo · ID4</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-id5-f15.png"><img src="docs/motion/id5.gif" width="100%" alt="NBT Evo · ID5 模拟器实测 · 横向图标菜单"></a><br><strong>NBT Evo · ID5</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-id6.png"><img src="docs/motion/id6.gif" width="100%" alt="NBT Evo · ID6 模拟器实测 · 媒体、地图与车辆卡片"></a><br><strong>NBT Evo · ID6</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-id7.png"><img src="docs/images/screen-id7.png" width="100%" alt="MGU · ID7 模拟器实测 · 导航与通信卡片"></a><br><strong>MGU · ID7</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-id8-xm.png"><img src="docs/images/screen-id8-xm.png" width="100%" alt="MGU22 · ID8 模拟器实测 · XM 驾驶设置"></a><br><strong>MGU22 · ID8</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-idx-g70.png"><img src="docs/images/screen-idx-g70.png" width="100%" alt="iDrive X 模拟器实测 · G70 主屏"></a><br><strong>iDrive X</strong></td>
  </tr>
</table>

[查看 CIC 与 6WB 双屏](docs/GALLERY.md#cic-high--6wb) · [查看 i8 仪表联动](docs/GALLERY.md#cic-high--i8) · [查看 XM 与 BetterCAN 回放](#实测记录)

## 模拟了哪些硬件

在完整运行环境里，主机处理菜单，仪表显示车辆数据，支持的 ID8 平台把声音事件交给虚拟 RAM。部分模块直接运行原厂软件，其他模块模拟客体系统需要的接口。

| 模块 | 覆盖的硬件或平台 | 实际模拟范围 |
| --- | --- | --- |
| CCC | E60 主机 | 在桌面运行原厂 Java HMI，桥接显示和按键，提供五个模块的配置入口 |
| CIC High | Renesas SH7785 · SH-4A | QEMU 主板与 QNX 系统，连接中控、旋钮和 MOST 车辆输入 |
| NBT Evo · ID4 / ID5 / ID6 | TI OMAP5 · ARM | 运行 QNX 车机系统，模拟 V850 通信接口、虚拟 CAN、旋钮和触控输入 |
| MGU · ID7 | x86-64 | 在虚拟机中运行 Linux 车机软件，提供中控和车辆服务接口 |
| MGU22 · ID8 | ARM64 | 在虚拟平台上运行 Linux 车机软件，G60 和 XM 可接入双屏驾驶输入 |
| iDrive X | G70、NA5 | 使用 x86-64 虚拟环境运行 Android 车机界面和车型控制服务 |
| F 系与 i8 仪表 | 6WB、i8 I12 | 运行仪表固件，连接功能处理器、图形处理器和车辆输入 |
| G 系仪表 | G30 Mid、G30 High、M5 F90 | 联动仪表功能端和图形端，传入挡位、速度与车身状态，读取原厂画面 |
| RAM 功放 · 接收音频模块 | ID8 · G60 / XM | 虚拟混音器响应主机和仪表事件，支持音量、静音和双声道播放，读取本地 24 kHz PCM 音源。 |
| 显示与操控 | CID 中控、KOMBI 仪表、HUD、iDrive 控制器 | 按环境提供独立画面源，接收旋转、按压、方向键、触控板和方向盘按键 |
| 车辆与外设 | CAN、MOST、车载以太网、GPS、PDC | 在本机交换虚拟信号，模拟点火、灯光、开闭件、胎压和泊车距离 |

以挂入 R 挡为例，虚拟车辆更新挡位，联动仪表显示倒挡，支持泊车的车机可调出 PDC 画面。探头距离由面板设定。发动机、变速箱和车身控制器在这里提供车辆信号，没有逐台运行对应 ECU 的原厂固件。

[硬件与信号详解](docs/HARDWARE.md) · [五款仪表原图](docs/GALLERY.md#原厂仪表) · [各代 BetterCAN 输入能力](#支持范围)

## 桌面版下载

在 [v0.1.1 发布页](https://github.com/JackieZ123430/BMWEmu-Community/releases/tag/v0.1.1) 选择对应处理器的压缩包并完整解压。桌面版自带 Python。GitHub 自动生成的源码包需要另装 Python 3.11+。

| 操作系统 | 处理器 | 启动入口 | 运行范围 |
| --- | --- | --- | --- |
| Windows | x64 | `BMWEmu.exe` | 原生车机或已有的 Windows 完整驾驶舱，含编译好的共享内存仪表窗口 |
| macOS | Apple Silicon（arm64）、Intel（x64） | `BMWEmu.app` 或 `BMWEmu.command` | 需要匹配的原生车机引擎与渲染器，具体车机支持取决于处理器 |
| Linux | x64、arm64 | `./BMWEmu` | 原生 NBT Evo 需要匹配的 QEMU 和 GL 渲染器，图形启动器需要桌面环境 |

**没有固件时**　启动器可直接自检或独立监听本机 BetterCAN 数据。驾驶舱连接游戏发送端前，先停止独立监听。

**启动车机时**　选择本机另行安装、来源可信且含 `idemu/server.py` 的[原生引擎目录](https://github.com/herrbimmer/IDEmu)，点击「检查」，再点击「启动」。此模式使用引擎自带的环境管理和网页，BMWEmu 为支持虚拟 CAN 的车机增加 BeamNG 控制。引擎源文件保持不变。下文的虚拟机组、外接仪表与 K6 直显窗口需要 Windows 完整运行环境。

包内不含虚拟机引擎、固件、数据库、镜像或游戏模组。请保留完整解压目录。本版未经发布者签名或 Apple 公证。详见[运行环境](docs/RUNTIME.md)，各压缩包可与发布页的 `SHA256SUMS.txt` 核对。

## 快速开始

<p align="center"><a href="CHANGELOG.md">v0.1.1</a>&nbsp; <a href="docs/RUNTIME.md"><img src="docs/images/python.png" alt="Python 3.11 或更新版本" width="131"></a>&nbsp; <a href="LICENSE"><img src="docs/images/license.png" alt="PolyForm Noncommercial 1.0.0" width="173"></a></p>

> **本仓库提供整合层源码。** BetterCAN 工具只需 Python 3.11+。完整驾驶舱依赖 Windows 和完整的 BMWEmu 运行环境。虚拟机引擎、固件、数据库、镜像及游戏模组需自行准备。

### 独立运行 BetterCAN

在仓库根目录运行自检，确认两种报文都能解析。自检使用合成数据，无需启动游戏。

```powershell
python -X utf8 BMWEmu.py --self-test
```

已有游戏发送端时，运行 `python -X utf8 BMWEmu.py --listen`。终端会显示端口、报文长度、车速、转速和挡位。按 `Ctrl+C` 退出，释放监听器独占的 UDP 端口。

### 启动完整驾驶舱

准备一份能独立启动的 BMWEmu 运行环境副本。下文以相邻目录 `BMWEmu-Runtime` 为例，实际路径和必需组件见[运行依赖与备份恢复](docs/RUNTIME.md)。在仓库根目录指定目标路径，查看将被替换的文件。

```powershell
$env:BMWEMU_RUNTIME = (Resolve-Path ..\BMWEmu-Runtime).Path
python -X utf8 BMWEmu.py --check
```

首次检查列出差异时，退出码为 1。核对清单后，**关闭目标副本的服务和虚拟机**，再执行安装。安装器会先备份有差异的文件。

```powershell
python -X utf8 BMWEmu.py --install
python -X utf8 BMWEmu.py --check
python -X utf8 BMWEmu.py --start
```

打开 [本机虚拟机组](http://127.0.0.1:8765/one-ui/index.html#/catalog)，点击左侧的「新建虚拟机」。首次配置可直接从[选择车机](#选择车机与版本)开始。

## 虚拟机组

每一行保存一套配置。比如，分别创建「ID5 · 默认」和「ID5 · 触控板开启」，就能反复对比同一版本下的编码差异。列表显示车机和仪表缩略图、分辨率与语言，启动后进入驾驶舱。

<p align="center"><img src="docs/motion/library.gif" width="758" alt="虚拟机组列表，左侧为桌面导航，右侧为配置及启动操作"></p>

返回列表时，当前组显示「停止」。切换另一组前先结束当前会话。

左下角的语言选择器控制网页界面，列表里的「语言」一栏显示各组的车机语言。切换网页语言会保留已有编码和自定义组名。

## 选择车机与版本

**车机 → 系统版本 → 仪表盘 → 配置 → 确认创建**

从左侧「新建虚拟机」选择车机世代。只测试仪表时，直接选择「仅仪表」。

<p align="center"><img src="docs/motion/families.gif" width="758" alt="车机世代卡片，使用各自系统的界面预览辨认版本"></p>

以 NBT Evo 为例，ID4 保留纵向菜单，ID5 用整排图标，ID6 的主屏由信息卡片组成。三个版本各占一个入口。已有环境即便使用不同底盘配置，创建页也只显示一个 ID5。

<p align="center"><img src="docs/motion/versions.gif" width="758" alt="NBT Evo 系统版本选择，同屏展示 ID4、ID5、ID6"></p>

预览下方标出屏幕尺寸及像素。分辨率属于虚拟设备，浏览器缩放只影响显示比例。做 UI 对照时尽量固定同一组分辨率与语言，再改变单个编码项。

## 仪表搭配

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-6wb.png"><img src="docs/motion/6wb.gif" width="100%" alt="F 系 6WB 模拟器实测 · 双圆表盘"></a><br><strong>F 系 6WB</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-i8.png"><img src="docs/motion/i8.gif" width="100%" alt="i8 I12 模拟器实测 · 混动仪表"></a><br><strong>i8 I12</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-g30-mid.png"><img src="docs/motion/g30-mid.gif" width="100%" alt="G30 Mid 模拟器实测 · 中配仪表"></a><br><strong>G30 Mid</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-g30-high.png"><img src="docs/motion/g30-high.gif" width="100%" alt="G30 High 模拟器实测 · 高配仪表"></a><br><strong>G30 High</strong></td>
  </tr>
</table>

<p align="center"><a href="docs/images/screen-m5.png"><img src="docs/motion/m5.gif" width="50%" alt="M5 F90 仪表台架加速实录"></a><br><strong>M5 F90</strong></p>

**原厂仪表实录 · MP4**　[6WB](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/6wb.mp4) · [G30 Mid](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/g30-mid.mp4) · [G30 High](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/g30-high.mp4)

[查看 M5 F90 及全部五款原厂仪表大图](docs/GALLERY.md#原厂仪表)

选好车机后再决定是否加入仪表。只想看菜单就选「不添加」，需要对照转速、挡位或告警就选「添加仪表盘」。支持的组合直接显示在当前页。

<p align="center"><img src="docs/motion/cluster.gif" width="758" alt="ID5 的联动仪表选择，包含 6WB、G30 Mid、G30 High、M5 和 i8"></p>

| 车机或模式 | 可选仪表 | 使用场景 |
| --- | --- | --- |
| CIC High、NBT、NBT Evo ID4 | F 系 6WB、i8 I12 | F 系菜单及早期仪表联动 |
| NBT Evo ID5 / ID6 | F 系 6WB、G30 Mid、G30 High、M5 F90、i8 I12 | 对照不同仪表布局 |
| 仅仪表 | 同上五种 | 独立查看仪表或测试游戏输入 |
| MGU22、iDrive X | 环境自带的显示组合 | 使用原有车机和显示链路 |
| CCC、当前 ID7 车机环境 | 不提供上述联动选择 | 单独调试车机 |

可用入口取决于本机已有的环境。以 CIC High 为例，选择页只保留 F 系 6WB 和 i8 I12，切换主机后会重新筛选。

<p align="center"><img src="docs/motion/cic.gif" width="758" alt="CIC High 搭配选择，只显示 F 系 6WB 和 i8"></p>

## 配置与保存

在同一页核对车机 CAFD 和仪表设置。初次建组可保留默认值，再逐项调整语言、单位或有对应字典的功能。切换上方步骤可以回看之前的选择。配置项来自当前环境，换代后字段数量和可选值会变化。

<p align="center"><img src="docs/motion/settings.gif" width="758" alt="导览内按触控板筛选车机编码，同时保留仪表预览"></p>

确认页将车机版本、仪表类型、编码来源和修改数量集中列出。下图的例子保留车机默认配置，只自定义一项仪表参数。给组合命名后再创建，返回虚拟机组即可找到它。

<p align="center"><img src="docs/motion/review.gif" width="758" alt="确认创建页显示虚拟机组名、所选硬件和配置差异"></p>

## 固件来源

通过新建页右上角的「固件来源」选择本机 PSdZData，或者为当前环境的每个角色单独选 SWFL。使用数据库时先定位含 `swe` 的数据目录，再在各角色下选择匹配版本。单文件方式适合仅保留手上已有的少数包。

<p align="center"><img src="docs/motion/firmware.gif" width="758" alt="CIC 固件来源，数据库选择器和两个单文件槽位"></p>

| 类型 | 本次检查到的文件槽位 | 选择时核对 |
| --- | ---: | --- |
| CIC | 2 | 两个角色各自的编号 |
| NBT Evo | 3 | OS、HMI、品牌资源及版本 |
| MGU / ID7 | 19 | 当前环境要求的整组软件包 |
| MGU22 / ID8 | 6 | 每一行对应的 SWFL 或 SWFK |

<p align="center"><img src="docs/motion/mgupack.gif" width="758" alt="MGU22 的六个文件角色，每行独立指定来源"></p>

选择器检查文件是否存在、是否为空、前缀、编号和指定的版本。部分环境共用同一组来源，切换版本会影响同类环境的后续构建。保存的是本机引用，构建器可能创建文件链接。请保留原始文件，勿将链接目录同步到公开仓库。详见[文件与版本约束](docs/RUNTIME.md#固件与数据库)。

## CAFD 编码

从侧栏「编码」进入目标环境，或者从驾驶舱打开「车机编码」。先用常用分组找到对应功能，再切换到完整参数。面板会根据当前字典提供枚举、原值及可编辑范围。

<p align="center"><img src="docs/motion/coding.gif" width="758" alt="NBT Evo ID5 编码，常用类别与具体参数"></p>

**用触控板做一次最小对照。** 在搜索框键入 `ZBE_TOUCH`，确认结果属于当前车机，记录原选项。一次只改一项，保存后按该环境要求重新启动，比较菜单变化。离开前选择放弃可以撤销尚未保存的编辑。

<p align="center"><img src="docs/motion/search.gif" width="758" alt="按原始字段名 ZBE_TOUCH 查找触控板相关编码"></p>

ID7 和 ID8 使用各自的字典。此次本地环境的 ID5 / ID6 读到 1,334 项、ID7 读到 1,288 项、ID8 读到 1,258 项。这些数字表示本次加载的定义数量，不能据此推断每个固件都能写入相同参数。

<p align="center"><img src="docs/motion/id7.gif" width="758" alt="ID7 的独立字典与编码控件"></p>

### 在 E-Sys 定位文件

在编码页打开文件位置，按用途选当前虚拟机配置、固件字典、匹配的 CAFD 定义或 E-Sys 工作目录。只有实际存在的项目才会出现。先定位文件，再由 E-Sys 从本机打开。`env.json` 记录虚拟机配置，不能用作 CAFD 定义。

缺少定义时核对数据库根目录、`CAF` 工作目录和当前环境的参考版本。CCC 按模块提供配置入口。没有编码字典的环境依然可以定位现有文件，不会套用其他世代的参数。

## 驾驶舱

ID5 驾驶舱上方并排显示仪表和主机，下方放置驾驶输入、旋钮和泊车面板。观察左侧驾驶模式和转速变化，同时查看右侧菜单的响应。

<p align="center"><a href="https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/full.mp4"><img src="docs/motion/workbench.gif" width="100%" alt="ID5 驾驶输入、iDrive 控制器与 G30 High 仪表联动"></a></p>

[观看 ID5 完整驾驶舱实录 · MP4](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/full.mp4) · [XM 双屏驾驶舱](docs/images/cockpit-xm.png)

**先试一次手动输入。** 断开 BetterCAN，将速度设为 0，记下挡位和转速。拖动速度滑杆，观察仪表数字是否同步变化。稍后断开游戏时，用这组初始值检查恢复结果。

<p align="center"><img src="docs/motion/controls.gif" width="410" alt="ID5 演示时的车速和转速输入"></p>

## 连接 BeamNG

1. 在游戏中启用已有的 BetterCAN 发送端，把遥测发往 `127.0.0.1` 的 UDP `4446` 或 `4444`。本版识别 665 字节和 680 字节的 BMW 扩展帧。
2. 启动一个虚拟机组，点击驾驶舱工具栏的 **BeamNG**。显示「待信号」时仍由手动输入控制。鼠标停在按钮上可查看通道信息。
3. 收到有效报文后检查速度、转速和挡位。按钮上的 Hz 表示输入频率。原厂仪表的实际帧率还受虚拟机和显示方式影响。
4. 停止发包约 0.8 秒后，适配器恢复接管前保存的输入。再次点击按钮可关闭连接并回到手动控制。

![实测连接画面，右上角 BeamNG 按钮显示报文频率，仪表显示 72 km/h](docs/images/bettercan.png)

Windows 有可用的 Npcap 回环组件时优先读取本机回环流量。其他情况下，接收器尝试独占绑定空闲的本机 UDP 端口。另一个程序已占用 4444 时，先看 4446 是否可用，再将发送端对准对应端口。

**协议边界**　要求 BMW revision 1、PDC28 revision 1 和指定标记。通用 OutGauge 报文、仅长度相同的其他数据及未经支持的修订会被忽略。详细偏移、范围限制和丢包判断见 [BetterCAN 接口](docs/BETTERCAN.md)。

## 支持范围

一个组只有一条当前驾驶输入线路。联动仪表可用时，优先把输入交给该仪表。下表说明没有另挂仪表时各车机的处理方式。`route` 对应本机状态接口返回的字段。

| 环境 | route | 本版本传入的主要数据 |
| --- | --- | --- |
| CIC High | `cic` | 通过 MOST 与泊车控制传递点火、挡位、转速和驾驶模式 |
| NBT Evo ID4、ID5、ID6 | `can` | 虚拟 CAN 车速、转速、灯光和车身信号，按当前总线支持项生效 |
| XM、G60 的 ID8 环境 | `id8` | 原厂双屏输入，车速、转速、挡位、油水温、车门、转向与巡航 |
| iDrive X · G70 | `idx` | 车速、电源、挡位、转速、油量和温度 |
| iDrive X · NA5 | `idx` | 车速与电源，纯电环境不注入发动机转速 |
| CCC、当前 ID7 单车机 | `signals` | 本地虚拟信号表，可由接口读取，尚无原厂速度写入 |
| 仅仪表、车机配联动仪表 | `meter` | 调用该仪表的车辆控制接口，具体表现取决于仪表配置 |

「BeamNG · 信号」表示可以读到遥测并检查转换结果。CCC 和此版 ID7 单车机没有原厂仪表速度回读。要查看实际仪表响应，可使用已配对的仪表，或选择带原厂双屏输入的环境。

## 实测记录

在启动的 XM 虚拟机中，通过本机 UDP 4446 依次送入三组**合成测试报文**，每次对照接收样本、车机目标和仪表侧回读。下图是第二组报文输入时的原厂双屏画面。

<p align="center"><img src="docs/images/drive.png" width="100%" alt="XM 的 ID8 原厂仪表与中控同时运行。仪表显示 72 km/h 和 D4，中控显示泊车视图。"><br>
<sub>BMW XM &nbsp; · &nbsp; iDrive 8 &nbsp; · &nbsp; 原厂双屏 &nbsp; / &nbsp; BetterCAN 测试回放 &nbsp; · &nbsp; 72 km/h · D4</sub></p>

| 报文 | 给定车速 | 仪表侧车速 | 仪表侧转速 | 挡位 |
| --- | ---: | ---: | ---: | --- |
| 665 B | 38 km/h | 38 km/h | 1,810 rpm | D4 |
| 680 B | 72 km/h | 72 km/h | 2,420 rpm | D4 |
| 680 B | 0 km/h | 0 km/h | 800 rpm | P |
| 停止发包 | 无 | 0 km/h | 800 rpm | 恢复原先的 R |

这次回放验证了两种数据布局、停车归零和断流恢复。其余环境运行了适配器测试，发送端用测试对象代替。尚未测量真实游戏驾驶时从物理引擎到仪表像素更新的端到端延迟。复现方法见[验证说明](docs/TESTING.md)。

## 车机和仪表分屏

驾驶舱内按显示源分别打开输出面板。需要外部显示车机时，只开启「车机 VNC」。需要把仪表放在另一块屏上，找到「仪表 VNC」后选择本机直显或 VNC。仅在当前组提供对应画面源时才显示相关选项。

<p align="center"><img src="docs/images/vnc.png" width="620" alt="独立车机 VNC 输出，默认本机端口 5901"></p>

| 画面源 | 默认地址 | 接入方式 |
| --- | --- | --- |
| 车机 | `127.0.0.1:5901` | 本机只读 VNC |
| 联动仪表 | `127.0.0.1:5902` | 本机只读 VNC 或原生共享内存窗口 |
| HUD | `127.0.0.1:5903` | 有对应源时可用 |

VNC 支持 RFB 3.3、3.7 和 3.8 的 Raw 编码。按面板中的实际端口连接。画面输出不负责回传按键，交互保留在驾驶舱内。停止虚拟机会关闭对应输出。

### 本机原厂仪表窗口

Windows 上的联动仪表可以从已有 K6 共享内存直接读取完整帧。原生窗口保留原厂仪表画面，跳过浏览器和 VNC 转码。`F11` 切换全屏。窗口能减少显示路径上的处理，但不会提高固件自身的绘制频率。编译命令见[直显窗口](docs/RUNTIME.md#直显窗口)。

## 泊车与灯光

**泊车场景**　先核对点火状态与挡位，再打开 PDC 或切入 R 挡。选择一个方向改变障碍距离，观察中控对应侧的提示。退出时把障碍清空并恢复挡位。当前接收器只校验 PDC28 标记，尚未将游戏中的 28 路探头距离导入此面板。

<p align="center"><img src="docs/images/parking.png" width="758" alt="XM 泊车距离和障碍场景控制"></p>

**灯光与车身**　用手动模式分别触发转向、近远光和车门输入。测试一侧转向后切换双闪，再恢复关闭，便于分辨单侧状态和全局告警。游戏正在持续更新这些字段时，先断开 BeamNG 再做手动对照。

<p align="center"><img src="docs/images/lighting.png" width="600" alt="灯光与车身输入控制"></p>



## 信号与音频诊断

XM 的信号诊断可以临时暂停一路虚拟输入。比如车速不动时，检查车速 `1A1` 是否被暂停，再观察接收计数是否增加。检查结束后恢复全部信号，避免把上一次故障注入误认为游戏断流。

<p align="center"><img src="docs/images/signals.png" width="758" alt="信号诊断页，车速、转速、灯光与各路接收计数"></p>

### ID8 的 RAM 功放

在 G60 和 XM 环境里，RAM（Receiver Audio Module）负责音频。兼容运行环境会混合来自车机和仪表的反馈事件。[XM 音频适配器](src/idrive_link/xm_console.py) 从本地双声道音源读取转向灯声和前后泊车提示音。这里模拟音频处理功能，范围不含功放的电气输出级。

**本地混音测试。** 使用相同的触控和转向灯输入，把音量从 60% 调至 30%，PCM 信号电平约减半。静音后所有输出采样值归零。测试测量数字混音结果，未验证扬声器实听。原厂音源单独准备，演示视频保持静音。

收音机和媒体由各自环境提供。测试音频时分别记录中控选中的音源、虚拟机输出和本机播放结果。切台成功只能证明界面响应，是否出声仍需检查当前设备。

<p align="center"><img src="docs/images/radio.png" width="758" alt="XM 收音机和媒体相关控制"></p>

## 本机接口

调试时从 PowerShell 查询当前服务即可。下面的请求只读，不会启动车机、打开通道或覆盖配置。

```powershell
$base = 'http://127.0.0.1:8765'
Invoke-RestMethod "$base/api/game-link" |
  Select-Object route, enabled, transport, port, size, rate, dropped, sample
(Invoke-RestMethod "$base/api/display-channels").channels
```

### 常见问题

| 观察到的状态 | 先检查什么 |
| --- | --- |
| `available` 为假 | 已启动的组是否有可用驾驶输入，仪表是否仍在切换 |
| `enabled` 为真，`sample` 为空 | 端口、包长、协议修订，或游戏是否已暂停 |
| `sample.speed` 已归零，画面还在显示旧速度 | 先看 `route`、原厂输入回读和暂停的信号，再检查显示窗口 |
| 速度正常，转速为零 | 点火状态、发动机运行位及纯电车型字段 |
| 断流后回到 R 挡 | 接管前为 R 挡时会恢复原值，受控实验前先手动放在 P 挡 |
| 只有车机 VNC | 当前组是否有独立联动仪表源，原厂一体式双屏与外接仪表的通道不同 |
| 启动后列表仍显示「启动」 | 核对组名、仪表组合和当前连接的本机服务 |
| 选了数据库却找不到 CAFD | 核对 `psdzdata` 层级、定义编号和版本，检查本机 `CAF` 目录 |

## 源码导航

[运行与恢复](docs/RUNTIME.md) · [BetterCAN 字段表](docs/BETTERCAN.md) · [测试复现](docs/TESTING.md) · [版本记录](CHANGELOG.md) · [English](README.md)

| 目录 | 负责内容 |
| --- | --- |
| [BMWEmu.py](BMWEmu.py) | 独立监听、自检、安装校验和启动 |
| [idrive_link](src/idrive_link) | 网页、分组、编码、固件引用、遥测适配与显示通道 |
| [cockpit6](src/cockpit6) | 仪表进程、虚拟车辆、时钟和数据同步 |
| [fseries_cc](src/fseries_cc) | F 系泊车、倒车影像和雷达音频组件 |
| [coding.js](src/ui/coding.js) | 车机编码编辑界面 |
| [tests](tests) | 合成帧、异常输入、断流恢复及集成环境测试 |

提交问题时写明车机版本、仪表组合、显示通道和最短复现步骤。截图中遮盖 VIN、个人路径、车牌和账号。详见[贡献流程](CONTRIBUTING.md)及[安全说明](SECURITY.md)。

## 许可证

**BMWEmu 原创部分 © 2027 [JackieZ123430](https://github.com/JackieZ123430)。** 分发整合软件时，请附上[许可全文](LICENSE)或[许可原文网址](https://polyformproject.org/licenses/noncommercial/1.0.0)，并保留 [NOTICE](NOTICE) 中适用的 `Required Notice:` 声明行。

BMWEmu 是独立的非商业研究项目，整合层采用 [PolyForm Noncommercial 1.0.0](LICENSE)。各组件的授权范围和例外见 [NOTICE](NOTICE) 与 [分发范围](docs/RIGHTS.md)。固件、数据库、地图、游戏和第三方界面等仍由各自权利人授权。项目与 BMW AG、BeamNG 及以下项目均无官方隶属关系。

## 参考项目与致谢

感谢以下项目的维护者和贡献者。BMWEmu 的车机、仪表和编码工具分别建立在这些工作之上。

| 项目 | 在 BMWEmu 中的作用 |
| --- | --- |
| [herrbimmer/IDEmu](https://github.com/herrbimmer/IDEmu) | 车机模拟、环境管理、Web 控制台、车辆信号和编码功能的上游基础 |
| [st1ng/HMIEmu](https://github.com/st1ng/HMIEmu) | 仪表固件运行、处理器间通信、图形输出及 HUD 研究。[本地集成所用版本](https://github.com/st1ng/HMIEmu/commit/472d9913c35c520468493c8d4ee6c3b80bff7817) |
| [Better 分支](https://github.com/JackieZ123430/IDEmu/tree/idemu-better) | BMWEmu 早期车机整合工作，包含 [NBT Evo 纹理格式修正](https://github.com/herrbimmer/IDEmu/pull/25)、[MGU22 Windows 启动](https://github.com/herrbimmer/IDEmu/pull/28) 和 [ID7 编码导入](https://github.com/herrbimmer/IDEmu/pull/29) |
| [NBT EVO Toolkit](https://github.com/vandelayautollc/nbt-evo-toolkit) · [ryzenpay 的编码词典适配](https://github.com/ryzenpay/IDEmu/commit/3333933dd18bffcc9318fcb32bd5502e682bb2de) | NBT Evo 的 CAFD 00001EF6 字段释义、选项名称和参数匹配方法 |

**模拟与显示依赖**　[QEMU](https://www.qemu.org/) 提供虚拟主板和系统执行环境，[Unicorn](https://www.unicorn-engine.org/) 用于部分处理器指令执行，[LZ4](https://github.com/lz4/lz4) 用于 iDrive X 画面解码。Windows 版可用 [Npcap](https://npcap.com/) 读取本机回环遥测。

**游戏输入**　BetterCAN 适配对照了 BeamNG.drive 的本地 BMW_CAN_PROTO 模组 `BMW_CAN.lua` 和既有 BetterCAN 接收器的布局定义，兼容 665 与 680 字节两种报文。[协议与字段](docs/BETTERCAN.md) 记录了当前使用的部分。

**文档设计参考**　[scrcpy](https://github.com/Genymobile/scrcpy)、[LocalSend](https://github.com/localsend/localsend) 和 [PCSX2](https://github.com/PCSX2/pcsx2) 的截图展示、导航及兼容说明。本文中的模拟器截图来自 BMWEmu 本机运行环境。

[车机上游声明](licenses/IDEmu-NOTICE) · [仪表上游声明](licenses/HMIEmu-NOTICE)

- Required Notice: Copyright 2027 JackieZ123430
- Required Notice: Copyright 2026 IDEmu contributors
- Required Notice: Copyright HMIEmu contributors

<p align="right"><a href="#bmwemu">返回顶部 ↑</a></p>
