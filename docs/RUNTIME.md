# 运行依赖、安装和恢复

[返回项目首页](../README.zh-CN.md) · [验证方法](TESTING.md)

## v0.1.0 桌面版

从 [Releases](https://github.com/JackieZ123430/BMWEmu-Community/releases/latest) 下载对应 CPU 的包。Windows 打开 `BMWEmu.exe`，macOS 保留整个文件夹并打开 `BMWEmu.app`，Linux 使用 `tar -xzf` 解压后运行 `./BMWEmu`。macOS 命令行入口为 `./BMWEmu.command`。在 Linux 无桌面环境下，使用 `./BMWEmu --self-test` 或 `./BMWEmu --listen`。

- 独立工具使用随包的 Python。监听和自检无需车机镜像。
- 原生车机模式选择已有的引擎根目录，包含 `idemu/server.py` 与 `idemu/web/index.html`。使用可信且与 CPU 匹配的[原生引擎](https://github.com/herrbimmer/IDEmu)，自行准备所需固件和宿主依赖。[Linux 构建说明](https://github.com/herrbimmer/IDEmu/blob/main/docs/LINUX.md)列出了 NBT Evo 的 QEMU、OpenGL 和显示要求。Intel Mac 的可用引擎与 Apple Silicon 有差异。启动器支持的架构不代表所有车机都可启动。
- 点击「检查」查看引擎结构及 NBT Evo 两项二进制文件的存在情况。检查结果不表示固件已启动。点击「启动」在本机 8765 端口打开引擎网页。支持虚拟 CAN 的车机启动后，点击侧栏 BeamNG 开关。关闭服务前先在网页里停止车机。
- Windows 完整驾驶舱选择包含 `one.py` 与 `start.py` 的运行环境副本。若使用独立的 Python 环境，在启动 BMWEmu 前把 `BMWEMU_PYTHON` 设为该环境的 Python 可执行文件绝对路径。引擎自身的 Python 依赖仍由该环境提供。检查差异后关闭目标服务并点击「安装」，随后点击「启动」。桌面包会一同安装 `BMWEmu-Cluster.exe`。

## 源码运行方式

| 用途 | 本仓库包含 | 另行准备 |
| --- | --- | --- |
| 独立协议检查 | 解码、转换、命令行、自检及合成样本 | Python 3.11+。监听真实游戏时另备兼容发送端 |
| 完整驾驶舱 | BMWEmu 整合层、仪表适配、网页资源、直显 C++ 源文件 | 已能工作的 Windows 版 BMWEmu 运行环境、对应引擎与本地配置、合法数据、所需 Python 依赖 |

完整运行环境包括自己的 `one.py`、`start.py`、`profiles.json`、`cockpit6/sources.json`、`idrive_link/sources.json`、`g60_api.py`、`ui/` 和 `environments/`。`profiles.json` 指向独立引擎。已有运行环境还应提供相应模拟器、渲染器、仪表数据和 `ui/cockpit139/vm-*.png` 预览图。缺少本机预览图时，安装检查会发出提示。

本仓库发布整合层和独立协议工具，完整运行环境仍需外部引擎及对应数据。已有兼容的整合环境可直接沿用原目录名。运行环境的 Python 应能读取自身的依赖，画面输出会用到 Pillow，部分像素格式会用到 NumPy。F 系仪表使用运行目录下的 Unicorn 和本地 `fseries_cc/pdc-levels.json`。准备环境时保留它们的原有目录层级。

## 核对差异

在项目根目录执行以下命令。路径指向已经能独立启动的运行环境副本。`BMWEmu-Runtime` 是示例文件夹名，使用时换成现有目录。仅创建空目录无法启动。

```powershell
$env:BMWEMU_RUNTIME = (Resolve-Path ..\BMWEmu-Runtime).Path
python -X utf8 BMWEmu.py --check
```

检查器核对入口文件及页面模板，然后按归一化换行后的 SHA-256 对比整合层的源码。差异清单只覆盖发布目录中的文件。检查通过描述的是版本一致性，不涵盖外部镜像能否引导。

## 安装与恢复

退出目标运行环境和它的所有子进程。默认 8765 端口仍有服务时安装器会退出。自定义端口的环境也要先停止。

```powershell
python -X utf8 BMWEmu.py --install
python -X utf8 BMWEmu.py --check
python -X utf8 BMWEmu.py --start
```

- 安装器只写入运行目录内对应的 Python、JavaScript、CSS 和 C++ 文件。已有差异文件复制到运行目录内独立的 `.bmwemu-backup-*`，新增文件相对路径记在 `created.json`。
- 写入使用临时文件替换。遇到常规写入异常，安装器按相反顺序恢复已写入的文件。突然断电或存储故障后，可根据备份清单人工恢复。
- 手动恢复时关闭服务，用本次安装打印的备份目录逐文件覆盖回相对位置。检查 `created.json` 中的新增文件，如已产生后续改动先另存，再移走本次新增项。不要把备份目录中的清单覆盖到项目根目录。
- 若没有差异，安装器不生成新备份。通过 `--runtime PATH` 可临时覆盖环境变量。

## 固件与数据库

在网页选择已有 PSdZData 目录。编码文件定位优先使用网页保存的位置。未配置时读取 `BMWEMU_DATA_HOME` 指向的 Data 目录，缺省为用户目录下的 `BMWEmu/Data`。目录下的 `psdzdata` 与 `CAF` 对应数据库和工作文件。可选 `BMWEMU_EVO_VOLUME` 指定本机 EVO 仪表卷，默认从运行环境的 `cockpit6/EVO-F90.img` 读取。

对于 NBT Evo，OS、HMI 和品牌资源分别对应 `0000271a`、`00002720` 和品牌编号。ID4 的 OS 和 HMI 限定为 `001_060_001`，品牌包限定为 `001_056_001`。环境中的品牌编号可能不同，按页面提示选择。包名示意为 `swfl_0000271a.bin.001_060_001`。

CIC、MGU7 和 MGU22 使用本机引用和构建器的角色表。必要时在固件所在卷创建本机链接。硬链接和原文件共享底层数据，勿对链接内容进行编辑。构建或刷写期间会拒绝修改来源。页面打开之后若其他窗口已修改来源，重新加载再保存。

本地数据库、CAFD、NCD、配置、固件链接、日志以及预览素材均不应提交。仓库中的说明截图仅用于展示界面，不能作为运行环境数据。

## 直显窗口

在 Windows x64 的 Visual Studio 开发者 PowerShell 中，从仓库根目录执行。先关掉已打开的仪表窗口。下方构建使用 C++17、Win32 和 GDI，目标处理器应支持 SSSE3。

```powershell
cl.exe /nologo /O2 /EHsc /std:c++17 /utf-8 src\idrive_link\cluster_window.cpp /Fe:BMWEmu-Cluster.exe /link /SUBSYSTEM:WINDOWS user32.lib gdi32.lib shell32.lib
Copy-Item -LiteralPath .\BMWEmu-Cluster.exe -Destination "$env:BMWEMU_RUNTIME\idrive_link\BMWEmu-Cluster.exe"
```

仅在启用此功能时构建。驾驶舱通过当前仪表共享内存标识和进程号启动窗口。使用「仪表 VNC」面板里的「本机直显 · 共享内存」，`F11` 切换全屏，`Esc` 退出全屏或关闭窗口。窗口只读取已有仪表帧，不生成替代仪表。关闭窗口不会改变车机编码。
