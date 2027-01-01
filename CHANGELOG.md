# 版本记录

## v0.1.1 · Community cockpit

- Restore the BMWEmu cockpit, VM groups, coding, parking, separate display outputs and BetterCAN telemetry.
- Limit the G-series client to navigation text, trip and media services.
- Omit the manual warning interface and front passenger controls.
- Keep engine-specific data outside the distribution.

## v0.1.0 · Desktop

- Windows x64, Apple Silicon and Intel macOS, Linux x64 and arm64 packages with CPython 3.12.16.
- Standalone BetterCAN monitoring and self-tests. Native head unit integration starts a separately supplied engine and adds a virtual CAN control to its web interface.
- Windows retains the full cockpit integration and includes the compiled K6 cluster window.
- The build extracts each archive for local tests and exercises the HTTP adapter against the reference engine’s in-memory CAN bus.

本版新增三端启动器和独立 BetterCAN 监听，原生模式接入本机引擎。Windows 继续支持完整驾驶舱并随包提供仪表直显程序。固件、模拟器引擎、地图和游戏模组另备。

## v0.1.0-rc.1 · 发布候选

- 虚拟机组用车机、系统版本、仪表、配置及确认五个步骤创建。合并重复的 ID5 入口，按兼容性过滤仪表。
- 驾驶舱使用左侧导航和紧凑桌面布局。车机、联动仪表和 HUD 可分别输出。提供 Windows 共享内存窗口源码。
- 支持本机数据库和逐项软件包引用。编码页按实际定义加载搜索项，并能定位相关文件。
- 接收两种 BetterCAN 布局，按当前环境选择输入通道，处理新旧报文及断流恢复。
- 提供独立自检、命令行监听、安装备份和测试矩阵。

本版为整合层源码候选。运行组件与数据另备。CCC 和 ID7 单主机只提供信号表。完整的游戏实跑延迟、全环境原厂画面及游戏泊车探头输入不在本次验收结果中。
