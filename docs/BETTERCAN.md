# BetterCAN 输入协议

[返回项目首页](../README.zh-CN.md) · [解码器](../src/idrive_link/beam_input.py) · [输入循环](../src/idrive_link/game_link.py) · [车辆适配](../src/idrive_link/game_targets.py)

BMWEmu 接收由本机游戏发送的 BMW 扩展遥测。协议使用小端序，所有偏移从 UDP 载荷的字节 0 开始。识别长度时不包含 UDP 和 IP 报头。英文名称与解码器的 `FMT` 一致。

## 字段表

| 字段 | 类型 | 665 B 偏移 | 680 B 偏移 | 说明 |
| --- | --- | ---: | ---: | --- |
| time | uint32 | 0 | 0 | 去重与时间顺序 |
| speedKmh / rpm | float32 × 2 | 4 / 8 | 4 / 8 | km/h、rpm |
| gearLetter / gearIndex | char / uint8 | 12 / 13 | 12 / 13 | P R N D S M E，倒挡允许索引 255 |
| ignition / engineRunning | uint8 × 2 | 14 / 15 | 14 / 15 | 点火 0–3，发动机 0 或 1 |
| doorFL | uint8 | 16 | 16 | 主驾车门 |
| doorRL / doorRR | uint8 × 2 | 18–19 | 18–19 | 左后、右后车门，沿用原始位置 |
| trunkOpen / hoodOpen / parkingBrake | uint8 × 3 | 20–22 | 20–22 | 行李厢、机盖、驻车制动 |
| highBeam / lowBeam / fog | uint8 × 3 | 38–40 | 38–40 | 远近光和雾灯 |
| signalL / signalR / hazard | uint8 × 3 | 41–43 | 41–43 | 转向与双闪 |
| cruiseControlActive | uint8 | 49 | 49 | 巡航开关 |
| cruiseControlTarget | float32 | 50 | 52 | 目标速度 |
| fuel / waterTemp / oilTemp | float32 × 3 | 54 / 58 / 62 | 56 / 60 / 64 | 油量、水温、油温 |
| throttleInput / driveMode | uint8 | 70 / 73 | 72 / 75 | 油门百分比和驾驶模式 |
| bmwProtocolRevision | uint8 | 197 | 204 | 必须为 1 |
| steeringDeg | float32 | 无 | 260 | 方向盘角度 |
| pdc28Magic | uint32 | 473 | 488 | 0x38324450 |
| pdc28Revision | uint32 | 477 | 492 | 必须为 1 |

未列出的载荷区段不会参与当前车辆控制。两个 PDC28 字段用于识别兼容帧，当前版本未解码各传感器的距离。测试样本由 [fixture.py](../tests/fixture.py) 按独立偏移构造，不依赖外部抓包。

## 从原始输入到显示

1. `GameInput` 在 Windows 优先使用 Npcap 回环设备，过滤本机发往本机的指定端口和长度。没有可用组件时独占绑定 127.0.0.1 上空闲的 UDP 4446、4444。不会争抢其他进程已绑定的端口。
2. `decode` 检查长度、修订、标记、有限数值、挡位与基本范围。无效帧不产生任何驾驶输入。只有到达解码器且被拒绝的帧才计入 `dropped`。
3. `Receiver.listen` 对同一活跃端口连续处理最多 48 个报文，只应用最后一个有效样本。相同时间戳和小幅倒序会被跳过，支持 32 位时间戳回绕。持续输入期间不会把第二个端口的报文交叉写入当前虚拟车。
4. `translate` 将发动机运行时的转速限制为 0–8000，车速取绝对值并限制为 0–330。倒车方向由挡位表达。熄火时显示值按电源状态调整。双闪优先于单侧转向。
5. 目标适配器继续按自身接口限制范围。例如 ID8 转速按十位取整、最高 7500 rpm，iDrive X 速度最高 220 km/h。车型不支持的项目不下发。
6. 约 0.8 秒没有新的有效输入时，接收器恢复已保存的原值并清空样本，保持监听。手动断开则释放接收器。虚拟机切换时旧会话失效。

## 读取状态

```powershell
$s = Invoke-RestMethod 'http://127.0.0.1:8765/api/game-link'
$s | Select-Object env, route, available, enabled, transport, port, frames, rate, dropped, error
$s.sample
$s.signals
```

`frames` 为接收器接受的帧计数，`rate` 为最近统计周期的输入频率。`sample` 给出最近一次转换的速度、转速、挡位和转向。`signals` 属于适配器输入视图，不能证明虚拟仪表已经绘制新一帧。CCC、ID7 的 `signals` 路径只更新内存表。要验证显示，用同一时段的原厂回读和画面做对照。

## 常见问题

- **游戏里有车速，监听器始终无输出。** 核实模组发送地址是 IPv4 127.0.0.1，确认修订与上表相同。普通 OutGauge 无法通过 BMW 扩展头检查。
- **两个程序各自正常，一起运行时收不到。** 检查终端显示的是 Npcap 还是独占 UDP。独占 UDP 下退出命令行监听器，把游戏接收端留给驾驶舱。
- **停车时仍显示旧值。** 先对照 `sample.speed` 和原厂回读。样本没有归零时检查游戏是否在停车前就停止发包。已归零时再检查信号暂停、仪表进程和实际显示源。
- **切换到另一组后断开。** 连接绑定当前虚拟机和仪表版本，进入新组后重新连接。
