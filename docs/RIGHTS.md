# 版权与分发范围 · Copyright and distribution

**BMWEmu 原创部分 © 2027 [JackieZ123430](https://github.com/JackieZ123430)**

此署名适用于 JackieZ123430 在 BMWEmu 中的原创贡献，包括虚拟机组、驾驶舱、显示通道和 BetterCAN 适配中的原创实现。上游代码、第三方素材和各厂商原有软件的权利仍归各自权利人所有。

Original BMWEmu contributions © 2027 JackieZ123430. The integration layer uses [PolyForm Noncommercial 1.0.0](../LICENSE). Include the terms or [their URL](https://polyformproject.org/licenses/noncommercial/1.0.0) and the applicable required notices when redistributing it. Upstream code and separately licensed components retain their respective terms. This license does not grant rights to third-party firmware, databases, branding or interfaces.

BMWEmu 是基于 IDEmu 和 HMIEmu 形成的独立研究项目。仓库包含整合层源码、桌面启动器和配套文档。保留 [主许可](../LICENSE)、[声明](../NOTICE)、[IDEmu 原文](../licenses/IDEmu-LICENSE) 和 [HMIEmu 原文](../licenses/HMIEmu-LICENSE)。

## 许可范围

整合层沿用 [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)。该许可限定非商业目的，不能把本仓库整体改标为 AGPL 或据此授权商业使用。判断具体用途以完整许可文本和各权利人的授权为准。

分发整合层时，请附许可全文或原文网址，并逐行保留 [NOTICE](../NOTICE) 中适用的声明。

- Required Notice: Copyright 2027 JackieZ123430
- Required Notice: Copyright 2026 IDEmu contributors
- Required Notice: Copyright HMIEmu contributors

分别保留 [IDEmu 的组件例外](../licenses/IDEmu-NOTICE) 和 [HMIEmu 的组件例外](../licenses/HMIEmu-NOTICE)。这些原始公告涉及上游目录，在本仓库中不一定存在相同的文件。本版不附 QEMU 二进制、补丁或第三方运行库。单独分发相应组件时需按各自条款处理。

## 运行数据与图片

固件、CAFD、NCD、数据库、镜像、地图和游戏模组由使用者另行准备。选择本地文件只处理路径和兼容性，不会改变原文件的许可。维护者应在每次导出前检查提交清单，特别留意链接目录、运行日志和临时文件。

文档使用本地浏览器和虚拟机的功能演示截图。截图中的第三方界面、标识和商标不在本项目的源码授权之内。公开使用仍须考虑使用场景与相应权利。项目没有获得 BMW AG 或其他厂商的官方背书。

## 桌面压缩包

发布附件另含 [Python Build Standalone](https://github.com/astral-sh/python-build-standalone) 提供的 CPython。原始分发包的许可文件位于 python 目录，下载地址与校验值见各附件内的 PYTHON-SOURCE.txt。发布包保留这些组件原有的许可条款。Windows 附件包含由本仓库 C++ 源码编译的启动程序和仪表窗口。
