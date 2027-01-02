<h1 align="center"><a name="bmwemu"></a><img src="docs/images/wordmark.png" alt="BMWEmu"></h1>

<p align="center"><a href="https://jackiez123430.github.io/BMWEmu-Community/">Website &amp; demos</a> &nbsp;·&nbsp; <strong>English</strong> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a></p>

<p align="center"><strong>Head unit &nbsp;·&nbsp; Instrument cluster &nbsp;·&nbsp; RAM audio</strong><br>Explore BMW iDrive on your desktop with manual controls or live BeamNG telemetry.</p>

<p align="center"><a href="https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/id5-g30-high.mp4"><img src="docs/motion/cockpit.gif" width="100%" alt="NBT Evo ID5 responds to the controller as the G30 High cluster changes from Comfort to Sport"></a><br>
<sub>BMW X5 F15 &nbsp; · &nbsp; NBT Evo ID5 &nbsp; + &nbsp; G30 High &nbsp; · &nbsp; COMFORT → SPORT</sub></p>

**Watch at original speed**　[ID5 + G30 High](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/id5-g30-high.mp4)　·　[CIC High + 6WB](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/cic-6wb.mp4)　·　[Full cockpit](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/full.mp4)　**MP4**

<p align="center"><a href="https://github.com/JackieZ123430/BMWEmu-Community/releases/latest">Download</a> &nbsp;·&nbsp; <a href="docs/GALLERY.md">Gallery</a> &nbsp;·&nbsp; <a href="#quick-start">Quick start</a> &nbsp;·&nbsp; <a href="#emulated-hardware">Hardware</a> &nbsp;·&nbsp; <a href="#connect-beamng">BeamNG</a> &nbsp;·&nbsp; <a href="#references-and-acknowledgements">Credits</a><br>
<a href="https://github.com/JackieZ123430/BMWEmu-Community/wiki">Technical Wiki</a> &nbsp;·&nbsp; <a href="https://github.com/JackieZ123430/BMWEmu-Community/discussions">Discussions</a> &nbsp;·&nbsp; <a href="CITATION.cff">Cite BMWEmu</a></p>

### Three parts of the cockpit

| Head unit · HU | Instrument cluster · KOMBI | Receiver Audio Module · RAM |
| --- | --- | --- |
| Turn the iDrive controller to scroll through the menus on the center display. | Change speed, gear or drive mode and watch the factory gauges respond. | On compatible ID8 setups, mix touch feedback, indicator clicks and parking sounds from a local sound bank. |

### Community edition

This edition keeps the BMWEmu web cockpit, virtual machine groups, manual driving controls and BeamNG input. It excludes manual warning injection and front passenger door, occupancy and belt input. Other seat positions keep their original indices. The G-series instrument client retains text guidance, media and trip data. The auxiliary picture-in-picture video stream is omitted. Firmware may still generate its own warnings.

The clips show local Windows installations. The two dual-display recordings use scripted speed, RPM and iDrive inputs. Compare their timing in the silent MP4s. GIFs use fewer frames to keep this page light. The three modules vary by platform. The ID5 clip shows the head unit and cluster. The RAM example uses ID8.

Downloads include desktop tools and integration code. Supply the engine, compatible runtime, firmware, databases and audio assets separately.

## Head units in action

Compare the classic CCC menu, CIC list and iDrive tiles. CIC, ID5 and ID6 show recorded transitions. Select a preview to open its full-resolution still.

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-ccc.png"><img src="docs/images/screen-ccc.png" width="100%" alt="CCC in the emulator · classic four-way menu"></a><br><strong>CCC</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-cic.png"><img src="docs/motion/cic-high.gif" width="100%" alt="CIC High in the emulator · vertical main menu"></a><br><strong>CIC High</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-id4.png"><img src="docs/images/screen-id4.png" width="100%" alt="NBT Evo ID4 in the emulator · media and navigation"></a><br><strong>NBT Evo · ID4</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-id5-f15.png"><img src="docs/motion/id5.gif" width="100%" alt="NBT Evo ID5 in the emulator · horizontal icon menu"></a><br><strong>NBT Evo · ID5</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-id6.png"><img src="docs/motion/id6.gif" width="100%" alt="NBT Evo ID6 in the emulator · media, map and vehicle tiles"></a><br><strong>NBT Evo · ID6</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-id7.png"><img src="docs/images/screen-id7.png" width="100%" alt="MGU ID7 in the emulator · navigation and communication tiles"></a><br><strong>MGU · ID7</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-id8-xm.png"><img src="docs/images/screen-id8-xm.png" width="100%" alt="MGU22 ID8 in the emulator · XM driving settings"></a><br><strong>MGU22 · ID8</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-idx-g70.png"><img src="docs/images/screen-idx-g70.png" width="100%" alt="iDrive X in the emulator · G70 home screen"></a><br><strong>iDrive X</strong></td>
  </tr>
</table>

[CIC with 6WB](docs/GALLERY.md#cic-high--6wb) · [CIC with the i8 cluster](docs/GALLERY.md#cic-high--i8) · [XM with BetterCAN replay](#replay-results)

## Emulated hardware

With a complete runtime, the head unit handles menus, the cluster renders vehicle data, and compatible ID8 environments route sound events to a virtual RAM. Some modules run original software. Others reproduce the interfaces needed by the guest.

| Module | Hardware or platform | What runs in the emulator |
| --- | --- | --- |
| CCC | E60 head unit | The factory Java HMI runs on the desktop with display and button input bridges. Five modules have configuration panels. |
| CIC High | Renesas SH7785 · SH-4A | A QEMU board runs QNX and connects the center display, rotary controller and MOST vehicle inputs. |
| NBT Evo · ID4 / ID5 / ID6 | TI OMAP5 · ARM | The QNX head unit uses an emulated V850 interface, virtual CAN, rotary controls and touch input. |
| MGU · ID7 | x86-64 | A virtual machine runs the Linux head unit software and exposes the center display and vehicle services. |
| MGU22 · ID8 | ARM64 | A virtual platform runs the Linux head unit software. The G60 and XM environments accept driving inputs for both displays. |
| iDrive X | G70, NA5 | An x86-64 environment runs the Android head unit interface and model-specific control services. |
| F-series and i8 clusters | 6WB, i8 I12 | Cluster firmware runs with the functional and graphics processors connected to each other and to vehicle inputs. |
| G-series clusters | G30 Mid, G30 High, M5 F90 | The functional and graphics subsystems exchange gear, speed and body signals to produce the factory display. |
| RAM · Receiver Audio Module | ID8 · G60 / XM | The virtual audio mixer responds to head unit and cluster events. It supports volume, mute and stereo playback using local 24 kHz PCM assets. |
| Displays and controls | CID center display, KOMBI cluster, HUD, iDrive controller | Depending on the environment, separate display feeds and inputs for rotation, presses, directional keys, touchpad and steering wheel buttons. |
| Vehicle and peripherals | CAN, MOST, automotive Ethernet, GPS, PDC | Local virtual signals for ignition, lights, doors and lids, tire pressure and parking distances. |

Shift into reverse and the virtual vehicle updates its gear state. The paired cluster shows R, and compatible head units can open Park Distance Control (PDC). Set sensor distances in the control panel. BMWEmu supplies signals for the engine, transmission and body controllers without running the factory firmware of each ECU.

[Hardware and signals](docs/HARDWARE.md) · [All five clusters at full resolution](docs/GALLERY.md#原厂仪表) · [BetterCAN inputs by platform](#input-support)

## Desktop downloads

Extract the entire [v0.1.1 archive](https://github.com/JackieZ123430/BMWEmu-Community/releases/tag/v0.1.1) for your CPU. The desktop packages include Python. The GitHub source archives require a separate Python 3.11+ installation.

| Operating system | CPU | Launch | Runtime support |
| --- | --- | --- | --- |
| Windows | x64 | `BMWEmu.exe` | Native head unit or existing full Windows cockpit, including the compiled shared-memory cluster viewer |
| macOS | Apple Silicon (arm64), Intel (x64) | `BMWEmu.app` or `BMWEmu.command` | Native head unit with a matching engine and renderer. Guest support varies by CPU. |
| Linux | x64, arm64 | `./BMWEmu` | Native NBT Evo with a matching QEMU and GL host build. A graphical desktop is required for the launcher. |

**Without firmware**　Open the launcher for the self-test or the standalone BetterCAN monitor. The monitor reads local traffic. Stop it before connecting the cockpit to the sender.

**With a head unit**　Select a trusted, separately installed [native engine](https://github.com/herrbimmer/IDEmu) directory containing `idemu/server.py`. Choose **Check**, then **Start**. In this mode BMWEmu runs the engine’s web interface with a BeamNG control for compatible virtual CAN head units. The engine files stay unchanged. The native path uses the engine’s own environment manager. The VM groups, add-on clusters and K6 window shown below require the full Windows runtime.

The packages exclude VM engines, firmware, databases, disk images and game mods. Keep the whole extracted directory together. These builds have no publisher signature or Apple notarization. See [runtime setup](docs/RUNTIME.md) and verify each archive against `SHA256SUMS.txt` on the release page.

## Quick start

<p align="center"><a href="CHANGELOG.md">v0.1.1</a>&nbsp; <a href="docs/RUNTIME.md"><img src="docs/images/python.png" alt="Python 3.11 or later" width="131"></a>&nbsp; <a href="LICENSE"><img src="docs/images/license.png" alt="PolyForm Noncommercial 1.0.0" width="173"></a></p>

> **This repository contains the integration source code.** The BetterCAN tool needs only Python 3.11+. The full cockpit requires Windows and a working BMWEmu runtime. Supply your own VM engines, firmware, databases, disk images and game mods.

### Run BetterCAN on its own

Run the self-test from the repository root to check both packet layouts. It uses synthetic data, so the game can stay closed.

```powershell
python -X utf8 BMWEmu.py --self-test
```

With a game sender available, run `python -X utf8 BMWEmu.py --listen`. The terminal shows the port, packet size, speed, engine RPM and gear. Press `Ctrl+C` to exit and release the exclusive UDP port.

### Start the full cockpit

Make a copy of a BMWEmu runtime that already starts on its own. This example uses a sibling directory named `BMWEmu-Runtime`. See [runtime requirements, backup and recovery](docs/RUNTIME.md) for paths and components. From the repository root, select the target directory and check which files the installer would replace.

```powershell
$env:BMWEMU_RUNTIME = (Resolve-Path ..\BMWEmu-Runtime).Path
python -X utf8 BMWEmu.py --check
```

The first check returns exit code 1 if it finds differences. Review the list, **stop the service and virtual machines in the target copy**, then run the installer. It backs up files that differ before replacing them.

```powershell
python -X utf8 BMWEmu.py --install
python -X utf8 BMWEmu.py --check
python -X utf8 BMWEmu.py --start
```

Open [VM groups on this PC](http://127.0.0.1:8765/one-ui/index.html#/catalog) and select **New VM** in the sidebar. For your first setup, go to [Choose a head unit and version](#choose-a-head-unit-and-version).

## VM groups

Each row stores a configuration. Create “ID5 · Default” and “ID5 · Touchpad enabled” to compare coding changes on the same version. The list shows head unit and cluster thumbnails, resolution and language. Starting a group opens its cockpit.

<p align="center"><img src="docs/motion/library.gif" width="758" alt="VM groups with desktop navigation on the left and settings and launch controls on the right"></p>

When you return to the list, the active group shows **Stop**. End that session before starting another group.

The selector at the bottom of the sidebar changes the web interface. The Language column shows the head unit setting for each group. Changing the web language leaves existing coding and custom group names intact.

## Choose a head unit and version

**Head unit → System version → Instrument cluster → Settings → Confirm**

Select **New VM** in the sidebar and choose a head unit generation. Select **Cluster only** to test an instrument cluster on its own.

<p align="center"><img src="docs/motion/families.gif" width="758" alt="Head unit generations with previews of their respective interfaces"></p>

For example, NBT Evo ID4 has a vertical menu, ID5 has a row of icons and ID6 uses information tiles. Each version appears once. Even if your existing environments use different chassis settings, you will see one ID5 option here.

<p align="center"><img src="docs/motion/versions.gif" width="758" alt="NBT Evo version selector with ID4, ID5 and ID6 side by side"></p>

The previews show screen size and pixel dimensions. Resolution belongs to the virtual device. Browser zoom changes only the display scale. When comparing interfaces, keep resolution and language fixed and change one coding parameter at a time.

## Cluster compatibility

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-6wb.png"><img src="docs/motion/6wb.gif" width="100%" alt="F-series 6WB in the emulator · twin round dials"></a><br><strong>F-series 6WB</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-i8.png"><img src="docs/motion/i8.gif" width="100%" alt="i8 I12 in the emulator · hybrid instrument cluster"></a><br><strong>i8 I12</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/images/screen-g30-mid.png"><img src="docs/motion/g30-mid.gif" width="100%" alt="G30 Mid in the emulator · mid-spec cluster"></a><br><strong>G30 Mid</strong></td>
    <td width="50%" align="center"><a href="docs/images/screen-g30-high.png"><img src="docs/motion/g30-high.gif" width="100%" alt="G30 High in the emulator · high-spec cluster"></a><br><strong>G30 High</strong></td>
  </tr>
</table>

<p align="center"><a href="docs/images/screen-m5.png"><img src="docs/motion/m5.gif" width="50%" alt="M5 F90 cluster accelerating during a recorded bench run"></a><br><strong>M5 F90</strong></p>

**Cluster recordings · MP4**　[6WB](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/6wb.mp4) · [G30 Mid](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/g30-mid.mp4) · [G30 High](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/g30-high.mp4)

[View all five factory clusters, including the M5 F90](docs/GALLERY.md#原厂仪表)

After choosing a head unit, decide whether to pair a cluster. Choose **None** to explore menus alone, or **Add cluster** to compare RPM, gear and warning displays. The page lists compatible combinations.

<p align="center"><img src="docs/motion/cluster.gif" width="758" alt="ID5 cluster options including 6WB, G30 Mid, G30 High, M5 and i8"></p>

| Head unit or mode | Available clusters | Use case |
| --- | --- | --- |
| CIC High, NBT, NBT Evo ID4 | F-series 6WB, i8 I12 | F-series menus and earlier cluster pairings |
| NBT Evo ID5 / ID6 | F-series 6WB, G30 Mid, G30 High, M5 F90, i8 I12 | Compare cluster layouts |
| Cluster only | The same five clusters | View a cluster on its own or test game input |
| MGU22, iDrive X | Displays built into the environment | Use the existing head unit and display path |
| CCC, current ID7 head unit | No add-on cluster options | Test the head unit on its own |

Availability also depends on your installed environments. CIC High, for example, lists only F-series 6WB and i8 I12. Changing the head unit refreshes the options.

<p align="center"><img src="docs/motion/cic.gif" width="758" alt="CIC High pairing screen with only F-series 6WB and i8"></p>

## Configure and save

Review the head unit CAFD and cluster settings together. Start with the defaults for your first group, then adjust language, units or features covered by a coding dictionary. Select an earlier step to review your choices. The current environment supplies the fields, so the number of parameters and their values vary by generation.

<p align="center"><img src="docs/motion/settings.gif" width="758" alt="Setup wizard filtering head unit coding by touchpad while keeping the cluster preview visible"></p>

The confirmation page lists the head unit version, cluster type, coding source and number of changes. The example below keeps the head unit defaults and changes one cluster parameter. Name the combination and create it. It will appear in VM groups.

<p align="center"><img src="docs/motion/review.gif" width="758" alt="Confirmation page with the group name, selected hardware and configuration changes"></p>

## Firmware sources

Open **Firmware sources** at the top right of the creation page. Choose a local PSdZData installation or select an individual SWFL for each role in the current environment. For a database, locate the directory containing `swe`, then select a matching version for each role. Individual files are useful when you keep only a few packages.

<p align="center"><img src="docs/motion/firmware.gif" width="758" alt="CIC database selector and two SWFL file slots"></p>

| Platform | File slots observed | What to check |
| --- | ---: | --- |
| CIC | 2 | The identifier for each role |
| NBT Evo | 3 | OS, HMI, brand resources and versions |
| MGU / ID7 | 19 | The full package set required by the environment |
| MGU22 / ID8 | 6 | The SWFL or SWFK for each row |

<p align="center"><img src="docs/motion/mgupack.gif" width="758" alt="Six MGU22 file roles with independently selectable sources"></p>

The selector checks that files exist and contain data, then verifies prefixes, identifiers and specified versions. Some environments share their sources. Changing a version affects future builds that use it. The selector saves local references and the builder may create file links. Keep the originals and exclude linked directories from public repositories. See [file and version requirements](docs/RUNTIME.md#固件与数据库).

## CAFD coding

Open **Coding** in the sidebar and select an environment, or choose **Head unit coding** in the cockpit. Start with a common category to find the feature, then switch to the full parameter list. The panel uses the current dictionary to show available choices, original values and editable ranges.

<p align="center"><img src="docs/motion/coding.gif" width="758" alt="NBT Evo ID5 coding categories and individual parameters"></p>

**Try a small change with the touchpad.** Search for `ZBE_TOUCH`, confirm that the result belongs to your head unit and record the original value. Change one option, save, restart as required by the environment and compare the menus. Discarding changes before leaving undoes unsaved edits.

<p align="center"><img src="docs/motion/search.gif" width="758" alt="Search for touchpad coding by the original ZBE_TOUCH field name"></p>

ID7 and ID8 use separate dictionaries. Our local setup loaded 1,334 definitions for ID5 / ID6, 1,288 for ID7 and 1,258 for ID8. These counts describe the definitions loaded in this test. Writable parameters vary by firmware.

<p align="center"><img src="docs/motion/id7.gif" width="758" alt="ID7 with its own dictionary and coding controls"></p>

### Locate files for E-Sys

Open the file location menu on the coding page. Choose the current VM configuration, firmware dictionary, matching CAFD definition or E-Sys working directory. Only existing items appear. Locate the file here and open it locally in E-Sys. `env.json` stores the VM configuration and cannot serve as a CAFD definition.

For a missing definition, check the database root, the `CAF` working directory and the reference version for this environment. CCC offers per-module settings. Environments without a coding dictionary still let you locate existing files and keep other generations’ parameters separate.

## Cockpit

The ID5 cockpit keeps the cluster and head unit together above the driving controls, rotary controller and parking panel. Compare the drive mode and RPM on the left with the menu response on the right.

<p align="center"><a href="https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/full.mp4"><img src="docs/motion/workbench.gif" width="100%" alt="ID5 with driving controls, iDrive and the G30 High cluster"></a></p>

[Watch the full ID5 cockpit · MP4](https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/full.mp4) · [XM dual-screen cockpit](docs/images/cockpit-xm.png)

**Start with manual input.** Disconnect BetterCAN, set speed to 0 and note the gear and RPM. Drag the speed slider and watch the cluster value change. Use your starting values to check that the controls return to their previous state after disconnecting the game.

<p align="center"><img src="docs/motion/controls.gif" width="410" alt="Speed and RPM inputs during the ID5 recording"></p>

## Connect BeamNG

1. Enable your BetterCAN sender in the game and direct telemetry to `127.0.0.1` on UDP port `4446` or `4444`. This release accepts 665-byte and 680-byte BMW extended packets.
2. Start a VM group and select **BeamNG** on the cockpit toolbar. Manual controls remain active while the button shows “Waiting for signal”. Hover over the button for channel details.
3. Once valid packets arrive, check speed, RPM and gear. The Hz value on the button measures the incoming packet rate. The VM and display path also affect the actual cluster frame rate.
4. About 0.8 seconds after packets stop arriving, the adapter restores the inputs it saved before taking control. Select the button again to disconnect and return to manual control.

![Connection test with the packet rate on the BeamNG button at the top right and 72 km/h on the cluster](docs/images/bettercan.png)

On Windows, the receiver prefers Npcap loopback capture when available. Otherwise, it tries to bind exclusively to a free local UDP port. If another application uses 4444, check whether 4446 is free and point your sender at that port.

**Packet requirements**　The receiver requires BMW revision 1, PDC28 revision 1 and the expected markers. It ignores generic OutGauge packets, unrelated data of the same length and unsupported revisions. See the [BetterCAN interface](docs/BETTERCAN.md) for offsets, limits and packet loss detection.

## Input support

Each group uses one driving input route at a time. A paired cluster takes priority when available. The table also shows how each head unit handles input without an add-on cluster. The local status API reports this choice in `route`.

| Environment | route | Inputs in this release |
| --- | --- | --- |
| CIC High | `cic` | Ignition, gear, RPM and driving mode through MOST and parking controls |
| NBT Evo ID4, ID5, ID6 | `can` | Speed, RPM, lights and body signals supported by the current virtual CAN bus |
| XM and G60 with ID8 | `id8` | Factory dual displays with speed, RPM, gear, oil and coolant temperature, doors, turn signals and cruise control |
| iDrive X · G70 | `idx` | Speed, power state, gear, RPM, fuel level and temperature |
| iDrive X · NA5 | `idx` | Speed and power state. The battery-electric environment receives no engine RPM. |
| CCC, current ID7 head unit alone | `signals` | Local virtual signals available through the API. Factory speed input is still unavailable. |
| Cluster only or head unit with paired cluster | `meter` | The cluster’s vehicle control interface handles input according to its configuration |

“BeamNG · Signals” means you can inspect the telemetry and its converted values. CCC and this standalone ID7 environment have no factory cluster speed readback. To see a cluster respond, use a paired cluster or an environment with native dual-display input.

## Replay results

With the XM VM running, we sent three sets of **synthetic test packets** over local UDP port 4446. For each set we compared the received sample, the head unit target and the cluster readback. The factory dual displays below show the second set.

<p align="center"><img src="docs/images/drive.png" width="100%" alt="XM with both ID8 displays running. The cluster reads 72 km/h in D4 and the center display shows the parking view."><br>
<sub>BMW XM &nbsp; · &nbsp; iDrive 8 &nbsp; · &nbsp; Factory dual displays &nbsp; / &nbsp; BetterCAN test replay &nbsp; · &nbsp; 72 km/h · D4</sub></p>

| Packet | Target speed | Cluster speed | Cluster RPM | Gear |
| --- | ---: | ---: | ---: | --- |
| 665 B | 38 km/h | 38 km/h | 1,810 rpm | D4 |
| 680 B | 72 km/h | 72 km/h | 2,420 rpm | D4 |
| 680 B | 0 km/h | 0 km/h | 800 rpm | P |
| Sender stopped | None | 0 km/h | 800 rpm | Restored the previous R |

The replay verified both packet layouts, a return to zero speed at a stop and recovery after signal loss. Other environments used adapter tests with a simulated sender. We have yet to measure end-to-end latency from the game’s physics engine to a visible cluster update during live driving. See [how to reproduce the tests](docs/TESTING.md).

## Separate head unit and cluster displays

Open the output panel for each display source in the cockpit. Enable only **Head unit VNC** for an external center screen. To put the cluster on another monitor, open **Cluster VNC** and choose the native window or VNC. Options appear only when the group provides the corresponding source.

<p align="center"><img src="docs/images/vnc.png" width="620" alt="Independent head unit VNC output on local port 5901 by default"></p>

| Source | Default address | Connection |
| --- | --- | --- |
| Head unit | `127.0.0.1:5901` | Local read-only VNC |
| Paired cluster | `127.0.0.1:5902` | Local read-only VNC or a native shared-memory window |
| HUD | `127.0.0.1:5903` | Available when the group supplies a HUD feed |

VNC supports Raw encoding over RFB 3.3, 3.7 and 3.8. Connect to the port shown in the panel. The output carries video only. Use the cockpit for controls. Stopping the VM closes its display outputs.

### Native cluster window

On Windows, a paired cluster can read complete frames directly from the existing K6 shared memory. The native window shows the factory cluster output and bypasses browser and VNC conversion. Press `F11` to toggle full screen. This reduces display processing while the firmware keeps its own rendering rate. See [native window build instructions](docs/RUNTIME.md#直显窗口).

## Parking and lights

**Parking scenarios**　Check ignition and gear, then turn on PDC or select R. Change the obstacle distance on one side and watch the corresponding indicator on the center screen. Clear obstacles and restore the previous gear when done. The current receiver checks the PDC28 marker only. It does not import the game’s 28 sensor distances into this panel.

<p align="center"><img src="docs/images/parking.png" width="758" alt="XM parking distances and obstacle presets"></p>

**Lights and body controls**　In manual mode, test turn signals, low and high beams, and door inputs separately. Start with one indicator, switch on the hazards, then turn them off to compare the two states. Disconnect BeamNG first if the game is continuously updating these fields.

<p align="center"><img src="docs/images/lighting.png" width="600" alt="Lighting and body controls"></p>



## Signal and audio diagnostics

The XM diagnostics panel can pause one virtual input at a time. If speed is stuck, check whether speed signal `1A1` is paused and whether its receive counter increases. Restore all signals after testing so an earlier injected fault cannot be mistaken for lost game telemetry.

<p align="center"><img src="docs/images/signals.png" width="758" alt="Signal diagnostics for speed, RPM, lights and receive counters"></p>

### RAM audio on ID8

On G60 and XM setups, the Receiver Audio Module (RAM) is the audio component. The compatible runtime mixes feedback events from the head unit and instrument cluster. The [XM audio adapter](src/idrive_link/xm_console.py) reads local stereo samples for indicator ticks and front and rear parking tones. This is a functional audio simulation. The electrical amplifier output stage is outside its scope.

**Local mixer check.** With the same touch and indicator inputs, changing volume from 60% to 30% cut the PCM signal level roughly in half. Mute produced zero samples at the output. This test measured the digital mix only. The sound bank is separate and the recordings are silent.

Radio and media support depend on the environment. When testing audio, record the source selected on the center display, the VM output and what you hear on the host separately. A station change confirms the UI reacted. Verify sound on the current playback device as well.

<p align="center"><img src="docs/images/radio.png" width="758" alt="XM radio and media controls"></p>

## Local API

Use PowerShell to query the running service. These read-only requests leave the head unit, output channels and configuration unchanged.

```powershell
$base = 'http://127.0.0.1:8765'
Invoke-RestMethod "$base/api/game-link" |
  Select-Object route, enabled, transport, port, size, rate, dropped, sample
(Invoke-RestMethod "$base/api/display-channels").channels
```

### Troubleshooting

| Symptom | What to check first |
| --- | --- |
| `available` is false | Check for a driving input in the active group and see whether the cluster is still switching. |
| `enabled` is true but `sample` is empty | Check port, packet length, protocol revision and whether the game is paused. |
| `sample.speed` is zero but the display still shows the previous speed | Check `route`, the factory input readback and any paused signals, then the display window. |
| Speed works but RPM is zero | Check ignition, the engine-running flag and fields for electric vehicles. |
| Gear returns to R after signal loss | The adapter restores the previous gear. Select P manually before a controlled test if the previous gear was R. |
| Only head unit VNC appears | Look for an independent paired cluster feed. Integrated dual displays and add-on clusters use different channels. |
| The list still says “Start” after launch | Check the group name, cluster pairing and the local service you are connected to. |
| No CAFD after choosing a database | Check the `psdzdata` directory structure, definition ID and version, and the local `CAF` directory. |

## Source guide

[Runtime and recovery](docs/RUNTIME.md) · [BetterCAN fields](docs/BETTERCAN.md) · [Reproduce the tests](docs/TESTING.md) · [Changelog](CHANGELOG.md) · [简体中文](README.zh-CN.md)

| Path | Purpose |
| --- | --- |
| [BMWEmu.py](BMWEmu.py) | Standalone listener, self-tests, installation checks and startup |
| [idrive_link](src/idrive_link) | Web UI, groups, coding, firmware references, telemetry adapters and display channels |
| [cockpit6](src/cockpit6) | Cluster processes, virtual vehicle, clocks and data synchronization |
| [fseries_cc](src/fseries_cc) | F-series parking, reversing camera and audio components |
| [coding.js](src/ui/coding.js) | Head unit coding editor |
| [tests](tests) | Synthetic frames, malformed input, signal loss recovery and runtime integration tests |

When reporting an issue, include the head unit version, cluster pairing, display channel and shortest steps to reproduce it. Mask VINs, personal paths, license plates and accounts in screenshots. See [contributing](CONTRIBUTING.md) and [security](SECURITY.md).

## License

**Original BMWEmu contributions © 2027 [JackieZ123430](https://github.com/JackieZ123430).** When sharing the integration software, include the [license terms](LICENSE) or their [URL](https://polyformproject.org/licenses/noncommercial/1.0.0) and the applicable `Required Notice:` lines from [NOTICE](NOTICE).

BMWEmu is an independent, noncommercial research project. The integration layer uses [PolyForm Noncommercial 1.0.0](LICENSE). See [NOTICE](NOTICE) and [distribution scope](docs/RIGHTS.md) for component terms and exceptions. Firmware, databases, maps, games and third-party interfaces remain subject to their respective owners’ licenses. BMWEmu has no official affiliation with BMW AG, BeamNG or the projects below.

## References and acknowledgements

Thank you to the maintainers and contributors whose work made the head unit, instrument cluster and coding tools in BMWEmu possible.

| Project | Contribution to BMWEmu |
| --- | --- |
| [herrbimmer/IDEmu](https://github.com/herrbimmer/IDEmu) | Foundation for head unit emulation, environment management, the web console, vehicle signals and coding |
| [st1ng/HMIEmu](https://github.com/st1ng/HMIEmu) | Cluster firmware execution, interprocessor communication, graphics output and HUD research. [Revision used for local integration](https://github.com/st1ng/HMIEmu/commit/472d9913c35c520468493c8d4ee6c3b80bff7817) |
| [Better branch](https://github.com/JackieZ123430/IDEmu/tree/idemu-better) | Early integration work including the [NBT Evo texture format fix](https://github.com/herrbimmer/IDEmu/pull/25), [MGU22 startup on Windows](https://github.com/herrbimmer/IDEmu/pull/28) and [ID7 coding import](https://github.com/herrbimmer/IDEmu/pull/29) |
| [NBT EVO Toolkit](https://github.com/vandelayautollc/nbt-evo-toolkit) · [ryzenpay’s coding dictionary integration](https://github.com/ryzenpay/IDEmu/commit/3333933dd18bffcc9318fcb32bd5502e682bb2de) | Field descriptions, option names and parameter matching for NBT Evo CAFD 00001EF6 |

**Emulation and display**　[QEMU](https://www.qemu.org/) provides virtual boards and system execution. [Unicorn](https://www.unicorn-engine.org/) executes instructions for selected processors. [LZ4](https://github.com/lz4/lz4) decodes iDrive X display data. Windows can use [Npcap](https://npcap.com/) to capture local loopback telemetry.

**Game input**　The BetterCAN adapter follows the packet layouts in `BMW_CAN.lua` from the local BMW_CAN_PROTO mod for BeamNG.drive and the existing BetterCAN receiver. It supports 665-byte and 680-byte packets. [Protocol and fields](docs/BETTERCAN.md) documents the fields currently in use.

**README design**　[scrcpy](https://github.com/Genymobile/scrcpy), [LocalSend](https://github.com/localsend/localsend) and [PCSX2](https://github.com/PCSX2/pcsx2) inspired the screenshots, navigation and compatibility notes. All simulator screenshots here come from a local BMWEmu runtime.

[Head unit upstream notice](licenses/IDEmu-NOTICE) · [Cluster upstream notice](licenses/HMIEmu-NOTICE)

- Required Notice: Copyright 2027 JackieZ123430
- Required Notice: Copyright 2026 IDEmu contributors
- Required Notice: Copyright HMIEmu contributors

<p align="right"><a href="#bmwemu">Back to top ↑</a></p>
