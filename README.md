# B863AV3.1-M2 固件仓库（安卓 14 / 安卓 17 两套独立线刷包，免费分享）

> **重要：本仓库同时维护【安卓 14】和【安卓 17】两个独立固件包，系统版本、内核与分区布局完全不同。**
> 请按需求在下方分别选择下载和阅读说明，**切勿混刷**。

## 0. 两个版本快速对比与选择

| 对比项 | **安卓 14 固件（v1）** | **安卓 17 固件（2026-12-31）** |
|---|---|---|
| 发布页（分别下载） | **[Release v1（安卓 14）](https://github.com/kittyzero520/B863AV3.1-M2-firmware/releases/tag/v1)** | **[Release v2-android17（安卓 17）](https://github.com/kittyzero520/B863AV3.1-M2-firmware/releases/tag/v2-android17)** |
| 解压后 `.img` 文件名 | `S905L3A_安卓14_ATV_Mod_线刷包.img` | `B863AV3.1-M2_安卓17_Aerial_线刷包_20261231.img` |
| 系统与内核 | Android 14（SDK 34）phh Treble GSI + 原厂 vendor，Linux 4.9.113，物理分区布局 | Android 17 / LineageOS 24（API 37，`24-20261218-NIGHTLY`），Linux 5.15.226，super 动态分区布局 |
| 包内 `logo` 分区开机图 | 蓝紫圆角白弧标（360×360 16bpp BMP，`bootup`/`bootup_X3`） | **猫吼金圈徽章**（360×360 16bpp BMP gzip 入 `AML_RES!`，`bootup`） |
| 开机动画 | 底包 Mod 自带 `415×311@22` 动画（`/system/media/bootanimation.zip`） | **配套猫吼动画 1920×1080@20fps**（`part0` 入场 + `part1` 循环，`/product/media/bootanimation.zip`） |
| 桌面与预装 | Aerial 桌面 | Aerial 桌面，去沙发管家/小推/当贝推广与 OTA，首刷无“房子图标” |
| 电源键行为 | **红键一键真断电关机、不进待机** | 保留原生待机，但**默认关闭“待机模式下限制网络连接”**与 Wi-Fi 省电 |
| 指示灯 | 运行绿灯，真断电灯灭 | **开机纯绿灯**（消除黄灯残留） |
| 红外与配件弹窗 | 原厂按键布局未改 | 扩展红外码表，关闭开机“正在搜索配件”误弹窗，保留按键 |
| ADB / 中文 / 型号 | ADB root 可用 | 默认 `adb root`、USB/网络 ADB `5555` 开、`ro.adb.secure=0` 免授权；默认简体中文；型号与设备名 `B863AV3.1-M2`；版本号去 `nicepool_rtk` |
| MAC 固定 | 未做本方案固定 | Wi-Fi 固定 `e0:75:26:57:4e:fb`（持续检查防随机），有线固定 `02:00:00:10:22:01` |
| `.img` SHA-256 | `8cdaa6309ca48f83620023eee60db32e949dda22bf65a7e664b887e75e268ebd` | `fe2c56c845f02597dd3e4a68fc3353f1d924443bfdda8713b6ca4a026b3f0717` |
| 适用硬件红线 | S905L3A / S905L3AB（G12A），Wi-Fi **仅紫光展锐 UWE5621/UWE5621DS**（详见附录 §1/§8） | S905L3A / S905L3AB（G12A），**B863AV3.1-M2** 实测主板（本机 UWE5621 无线方案实测通过）；其它 Wi-Fi 模组未实测勿盲刷 |

---

## 一、安卓 14 固件说明（Release `v1`）

- **下载入口**：<https://github.com/kittyzero520/B863AV3.1-M2-firmware/releases/tag/v1>
- **内容**：`B863AV3.1-M2_v1_final.7z.001` ~ `.005` 共 5 个 7z 分卷（160MB 一卷）与 `SHA256SUMS.txt`。
  - 全部分卷下载到同一目录后，右键 `.001` 解压，还原出 `S905L3A_安卓14_ATV_Mod_线刷包.img`（大小 `2,035,175,308` 字节，MD5 `481456a7e83e8ed2cf12958a3f0478da`）。
- **核心特点**：遥控器红色电源键一键真关机（实测 2.1 秒断电、持续 198 秒以上不自启），彻底禁休眠/待机/屏保，运行亮绿灯，按红键正常唤醒，Aerial 桌面。
- **刷机方式**：Windows USB Burning Tool 加载该 `.img` 线刷（普通擦除即可，注意包含 `bootloader.PARTITION` 刷写）。
- **详细硬件支持、原理、复现脚本与验收命令**：见文末 **《附录：安卓 14（v1）固件完整详细说明（原 v1 说明原文保留）》**。对应可复现构建脚本在 `firmware/v1/`。

---

## 二、安卓 17 固件说明（Release `v2-android17`）

- **下载入口**：<https://github.com/kittyzero520/B863AV3.1-M2-firmware/releases/tag/v2-android17>
- **适用机型**：B863AV3.1-M2（晶晨 S905L3A / S905L3AB，G12A 平台）实测主板，super 动态分区布局。
- **Amlogic 刷机工具**：Windows **USB Burning Tool** 直接加载解压出的 `.img` 线刷。

### 2.1 核心改动（均已全新线刷首刷实测）
1. **定制开机图与开机动画（已替换底包旧资源）**
   - 原包开机静态图是黑底白字 `androidtv`（`bootup` 512×416），原包开机动画是底包 Android TV 转圈；现已替换为配套的**猫吼金圈静态徽章 + 猫吼入场/循环动画**。
   - `bootup` 使用 360×360 16-bit RGB565 BMP 并以 gzip 形式封装进 `AML_RES!`（仅替换 `bootup` 一项，其余 8 张 `upgrade_*` 与 `fastboot` 图原字节保留）；U-Boot 原生 `imgread pic logo bootup` + `bmp scale` 自动缩放到电视分辨率。
   - `/product/media/bootanimation.zip` 为 `1920 1080 20`：首段 `part0` 16 帧入场（播 1 次）+ 第二段 `part1` 48 帧无限循环（`c 0 0`）直至 `sys.boot_completed=1`；`desc.txt` 纯 LF 换行，所有条目 `ZIP_STORED` 不压缩并做 4 字节数据对齐。原 `bootanimation-dark.zip` 软链接继续指向它，深色模式同样生效。
   - **只改视觉素材，不改启动行为**：`boot.PARTITION`（SHA `eb92462a...`）、`system`、`system_ext`、bootloader、DTB、cmdline、`init.rc`/`bootanim.rc` 全部未动。
2. **Aerial 桌面与干净首刷**
   - 预置 Aerial（`app.orchard.tv`）并锁定为默认桌面；移除/禁用沙发管家、小推桌面、当贝桌面、Lineage 官方 OTA 升级器与原生 TV 桌面。
   - 新增 `b863_early_fix` 在 `post-fs-data` 阶段（早于 zygote/Aerial 首帧）禁用 `org.lineageos.setupwizard`，根除 Aerial 底栏左侧“原桌面（房子图标）”及其点击后误跳“正在搜索配件”的问题。
3. **红外与配件弹窗**：boot 内扩展红外码表；禁用 `org.lineageos.remotebuttons/.PairingPromptReceiver` 配件配对弹窗源，保留遥控器按键与电源键功能。
4. **纯绿灯**：`post-fs-data` 起即写灯节点并循环兜底，消除黄灯。
5. **待机不断网与 Wi-Fi 稳定**：默认写 `low_power_standby_enabled=0`（设置里「在待机模式下限制网络连接」为关闭，其它电源参数不改）；`wifi_sleep_policy=2` 且 `iw dev wlan0 set power_save off`。
6. **固定 MAC（持续生效）**：关闭系统 Wi-Fi 随机 MAC 开关并每轮检查 `WifiConfigStore.xml`，即使首刷后隔很久才手动连新 Wi-Fi，也会自动转为不随机（`MacRandomizationSetting=0`）；若转换时正处于连接态则自动重连一次 Wi-Fi 让接口立即换用固定 MAC `e0:75:26:57:4e:fb`。有线 `eth0` 固定 `02:00:00:10:22:01`。
7. **ADB / Root / 中文 / 型号**：`adb root` 默认开启（循环检测 adbd uid 非 0 自动重启 adbd）、USB 调试与网络 ADB `5555` 默认开启、`ro.adb.secure=0` 免授权；默认 `zh-Hans-CN`；型号与设备名 `B863AV3.1-M2`；版本标识为 `24-20261218-NIGHTLY`（去 `nicepool_rtk`）。
8. **多媒体能力边界**：支持杜比数字 AC-3 / 杜比数字+ E-AC-3 硬解与 IEC61937 透传（全景声片源可透传给外部音响解码）；**不支持杜比视界（Dolby Vision）视频**（DV 属性为 false 且无 DV 解码组件）。

### 2.2 下载、分卷与校验
- 为避免单个大文件跨网上传/下载超时中断，采用 **40MB 小分卷**压缩（共 14 卷，合计约 558 MiB）：
  `B863AV3.1-M2_android17_Aerial_20261231.7z.001` ~ `.014`，以及可选校验文件 `SHA256SUMS.android17.txt`。
- 请将 **14 个分卷全部下载到同一文件夹**：
  - **Windows**：右键 `B863AV3.1-M2_android17_Aerial_20261231.7z.001` →「解压到当前文件夹」，自动合并还原为 `B863AV3.1-M2_安卓17_Aerial_线刷包_20261231.img`。
  - **macOS / Linux**：`7zz x B863AV3.1-M2_android17_Aerial_20261231.7z.001`（或 `7z x ...`），再执行 `shasum -a 256 B863AV3.1-M2_安卓17_Aerial_线刷包_20261231.img` 核对。
- 校验值：
  - 解压后大小：**`1,211,964,420` 字节**
  - 解压后 SHA-256：**`fe2c56c845f02597dd3e4a68fc3353f1d924443bfdda8713b6ca4a026b3f0717`**
  - 发布前已做过分卷完整解压回读比对，解压结果与该哈希一致；仓库根目录也附了 `SHA256SUMS.android17.txt`。

### 2.3 刷机流程与正常现象
1. 将解压出的 `B863AV3.1-M2_安卓17_Aerial_线刷包_20261231.img` 用 USB Burning Tool 加载并线刷。首次从安卓 14 跨版本刷入建议格式化 `data`（会清空应用与设置；`/data` FBE 加密格式不同不能混用）。
2. 刷机与首次开机正常现象（**不要误判为卡死**）：
   - 上电初期黄灯属 U-Boot 默认状态，`post-fs-data` 后切为纯绿灯。
   - 屏幕依次出现：猫吼金圈静态 Logo → 猫吼动态开机动画（循环播放直到开机完成）→ Aerial 桌面。交接瞬间可能有短暂黑屏/帧切换，属正常显示交接。
   - 首次开机 ART 会重编译 `services.jar` 等，可能耗时数分钟，请耐心等待进入桌面，不要中途断电。

### 2.4 刷后验收清单（ADB）
```bash
# 连接后应直接是 root（id 显示 uid=0），无授权弹窗
adb connect <盒子IP>:5555
adb shell id
adb shell getprop ro.lineage.display.version        # 期望 24-20261218-NIGHTLY（无 nicepool_rtk）
adb shell getprop ro.product.model                  # 期望 B863AV3.1-M2
adb shell settings get global low_power_standby_enabled  # 期望 0
adb shell pm list packages -d                       # 期望含 org.lineageos.setupwizard、org.lineageos.tv.launcher
adb shell "cat /sys/class/net/wlan0/address"        # 期望 e0:75:26:57:4e:fb（连上 Wi-Fi 后）
adb shell "iw dev wlan0 link"                       # 确认 Connected 后，另查 power save off
```
人工确认：Aerial 底部栏只有「设置」和「控制中心」（无房子图标），设置 > 系统 > 电源和能耗 >「在待机模式下限制网络连接」为关闭，待机唤醒后 Wi-Fi/ADB 仍在线。

### 2.5 回滚要求与路径
- 本包已通过 `ampack verify`、全量解包逐文件比对、`e2fsck -fn`、切片哈希比对，但刷机本身仍有风险，刷前建议备份个人数据。
- 若需回滚到替换开机画面之前的版本（基线包 SHA-256 `f5b027fa4f2d43b51c4343ee829854e9c3ef31491534be1ea134e435aa6fdb34`）：
  - 整包回滚：用之前下载/留存的原包重新 USB Burning Tool 线刷（最彻底）。
  - 单独恢复旧开机画面（需 root ADB，且理解分区写入风险）：
    - 原 `logo.PARTITION` 有效数据 916,320 字节，SHA-256 `e3a09b8c85fdce792300545d6167e436520df4301a7530fa0fbbd43500f6b11c`（回写 eMMC `logo` 分区时须补足 8 MiB 零填充并回读校验）。
    - 原 `/product/media/bootanimation.zip` 大小 1,979,204 字节，SHA-256 `0960a52187d62979d1f7b8e486c00a3f9d0fe4afb184976fb641d8868128ae0b`（恢复后须为 `0644 root:root`、标签 `u:object_r:system_file:s0`）。

### 2.6 固化脚本与开机资源归档
- `firmware/a17_20261231/`：当前线上实机运行的 `b863_keep_adb.sh`、`b863_adb_keys.sh`、`b863_early_fix.sh` 与 `zz_b863_keep_adb.rc`（直接提取自实机），以及 `boot_assets/` 内的新 `logo.PARTITION`、源 BMP 和新 `bootanimation.zip` 及各自哈希。
- 说明：`firmware/a17_los24_port/` 为早期物理分区探索方案（脚本与 README 保留其当时记录），**当前 Release 的安卓 17 包采用的是恩山 super 动态分区布局**，请以本节与 `firmware/a17_20261231/` 为准。

---

## 附录：安卓 14（v1）固件完整详细说明（原 v1 说明原文保留）

### 1. 适用机型与硬件规格

#### 1.1 适用硬件基准

| 项目 | 参数（包内/实测确认） |
|---|---|
| 目标机型 | B863AV3.1-M2（板型平台属性 `S905X2_S905L3A`） |
| SoC（目标实测板） | **Amlogic S905L3AB（即 S905L3A-B）**，属 **G12A 平台**（`amlogic, g12a`，DT 板型 `g12a_u212_2g`） |
| 芯片实测特征 | 4×Cortex-A53（CPU part `0xd03` r0p4）@ 最高 1.8GHz；GPU **Mali-G31 单核**（`1 cores`，`core_mask=0x1`）；内置百兆以太网 PHY（`internal_phy`） |
| 内存/DT | 多 DTB 包 `meson1.dtb` 共 4 份 FDT，根 compatible 均为 `amlogic, g12a` |
| 用户态架构 | 32 位 `armeabi-v7a`（内核 ARM32，Linux 4.9.113） |
| 系统 | phh Treble GSI Android 14（SDK 34，build `tdgsi_a64_ab:14/UQ1A.240205.004.B1`）+ vendor（底包 vendor 为 Sicha `S905X2_S905L3A` 平台属性） |
| 支持的 CPU/SoC | **Amlogic G12A 平台的 L3A 系列**：**S905L3AB（S905L3A-B，本固件实测目标板）与 S905L3A**（共用 `g12a_u212_2g` 设备树）。包内属性里的平台字符串是 `S905X2_S905L3A`，并非说芯片是 S905X2 |
| 支持的 Wi-Fi | **仅紫光展锐 UWE5621 / UWE5621DS（1 款）**，SDIO 接口（`sprdwl_ng.ko` + `uwe5621_bsp_sdio.ko`），配套蓝牙 `sprdbt_tty.ko` |
| 不支持/未确认的 Wi-Fi | 博通 BCM4358 仅有残留脚本引用、固件与下载工具缺失（未明确/不可用）；Realtek RTL88xx、MT76xx、AIC8800 等其它 Wi-Fi 芯片**未打包驱动，不支持** |
| 板载有线网卡 | **1 个有线口**：Amlogic G12A 内置 DWMAC MAC + 内置 PHY（`internal_phy` 已启用） |
| 外接 USB/PCI 有线网卡 | 内核带部分型号驱动（见 §8 完整型号表）；**常见 USB 千兆 RTL8152/RTL8153 未打包驱动，不支持** |
| 指示灯 | `sys_led`（`GPIOAO_11`）：运行绿灯亮，真断电灯灭 |

#### 1.2 哪些盒子不要直接刷

- **CPU/SoC 非 G12A 平台**的盒子不要刷（如 S905 早期型号、S912、S905X3、S905X4 等）——设备树根 `compatible` 只绑定 `amlogic, g12a`，且包内只有 G12A 的 4 份 DTB。
- **Wi-Fi 非紫光展锐 UWE5621 / UWE5621DS 方案**的板子不要刷（或刷后需自行换用无 Wi-Fi 使用）——包内 Wi-Fi 驱动模块只有 `sprdwl_ng.ko` 和 `uwe5621_bsp_sdio.ko`，其它 Wi-Fi 芯片无驱动支持。
- 刷机有风险，刷机前请自行备份。本包未包含 `skmac`/`skparam` 三码分区项。

### 2. 本固件解决什么问题（核心改动）

底包为 `S905L3A_安卓14_ATV_Mod_Aerial桌面_ADB_线刷包.img`（SHA-256 `b3a127bce4883c1d7c38259f260d276a93a4bf2c6dae425521e6ce7ec5304965`），只改了 **system 分区内 5 个新增/替换文件 + 删除 3 个旧 oat 缓存文件**，其余 16 个打包项全部保持原字节不变（回包逐项 SHA-256 比对 `match=True`）。

1. **红色电源键一键真开关机，不进待机**
   - 原位字节码补丁 `/system/framework/services.jar`（大小不变 20,975,879 B）：将 `PhoneWindowManager.sleepDefaultDisplayFromPowerButton` 方法体替换为 `mWindowManagerFuncs.shutdown(false)`。
   - `powerPress` 所有短按分支（clickCount=1/2/3/6 及兜底分支）都汇入该方法，一次补丁全部覆盖；长按原本就是无确认直接关机；多击原本配置为不动作。
   - 同时删除旧的 `oat/arm/services.odex/.vdex/.art`，避免 ART 继续执行旧的预编译代码。
2. **彻底禁用自动休眠/待机/屏保**
   - `stay_on_while_plugged_in=7`、`screen_off_timeout=2147483647`、`sleep_timeout=2147483647`、屏保三项关闭。
   - 新增开机 init 服务 `power_no_standby`（`boot_completed` 后重写上述 settings 兜底）。
3. **开机运行亮绿灯**
   - 新增 init 服务 `power_led`（`post-fs` 与 `boot_completed` 触发）将 `/sys/class/leds/sys_led/brightness` 置为 `255`（`GPIOAO_11` 拉低 = 绿灯亮）。
4. **其他按键与功能保持不变**
   - 遥控器 `.kl` 按键布局文件未改动；关机后遥控红键（红外码 `0xdc` → Linux `KEY_POWER` 116）经 BL30 正常唤醒开机。

#### 实机验收结果

- 按红键后 **2.1 秒内**网络/ADB 断开（确认真断电，非待机），持续关机 **198 秒以上不自启**（原故障约 36 秒自动重启已消除）。
- 下次开机 `ro.boot.bootreason=shutdown,userrequested`（干净用户关机）。
- 遥控红键从关机态正常开机；`mStayOn=true`、`mDreamsEnabledSetting=false`。
- **注意**：拔掉电源再插上会自动开机，这是 BL30 引导层的“交流上电自启”硬件默认行为，与系统电源键逻辑无关。

### 3. 固件下载与完整性校验

Release 页面：**https://github.com/kittyzero520/B863AV3.1-M2-firmware/releases/tag/v1**

#### 3.1 为什么是 5 个 7z 分卷

为避免本机/跨网上传下载单个大文件超时中断（此前实测单个 ~1GB 级文件直传容易在百 MB 处 TCP 卡死），完整 `.img` 已用 `7z -mx=5 -v160m` 压成分卷，总计约 **715 MiB（749,210,827 字节）**。

请将以下 **5 个分卷全部下载到同一个文件夹**：

| 文件名 | 字节大小 |
|---|---|
| `B863AV3.1-M2_v1_final.7z.001` | 167,772,160 |
| `B863AV3.1-M2_v1_final.7z.002` | 167,772,160 |
| `B863AV3.1-M2_v1_final.7z.003` | 167,772,160 |
| `B863AV3.1-M2_v1_final.7z.004` | 167,772,160 |
| `B863AV3.1-M2_v1_final.7z.005` | 78,122,187 |
| `SHA256SUMS.txt` | 校验文件（可选下载） |

#### 3.2 解压与校验

- **Windows**：用 7-Zip / Bandizip / WinRAR，右键 `B863AV3.1-M2_v1_final.7z.001` →「解压到当前文件夹」，自动合并还原出 `S905L3A_安卓14_ATV_Mod_线刷包.img`。
- **macOS / Linux**：`brew install sevenzip`（或 p7zip），然后：
  ```bash
  7zz x B863AV3.1-M2_v1_final.7z.001
  # 或 p7zip: 7z x B863AV3.1-M2_v1_final.7z.001
  shasum -a 256 S905L3A_安卓14_ATV_Mod_线刷包.img
  ```
- 分卷哈希可下载 `SHA256SUMS.txt` 后用 `sha256sum -c SHA256SUMS.txt`（或 `shasum -a 256 -c SHA256SUMS.txt`，忽略提示 img 未下载的行）核对。

#### 3.3 哈希对照表

| 文件 | 大小（字节） | SHA-256 |
|---|---|---|
| `S905L3A_安卓14_ATV_Mod_线刷包.img` | 2,035,175,308 | `8cdaa6309ca48f83620023eee60db32e949dda22bf65a7e664b887e75e268ebd` |
| `...7z.001` | 167,772,160 | `02debfe6002c0837548f60e1252896cc19a8b1eeed4496e74a69a6de96f67e09` |
| `...7z.002` | 167,772,160 | `9229ea90300a8558167795dad7c0b0dd608c8f68c4052eae402401a172d6944a` |
| `...7z.003` | 167,772,160 | `08326973a843ed463e26bd68c38385408834f0f774cd1bdffe24d7f609dcfd19` |
| `...7z.004` | 167,772,160 | `785f040a5f53cd8173119f433c8c443e216dfe8d6d52f0221df53782229fad87` |
| `...7z.005` | 78,122,187 | `26da4b091dba499e34487f94335bc4894e38bece145b263d31810885fdff233f` |

解压后 `.img` 的 MD5：`481456a7e83e8ed2cf12958a3f0478da`。

### 4. 仓库目录结构说明

```text
B863AV3.1-M2/
├── README.md                    # 本文件（下载、刷机、验证、复现说明）
├── SHA256SUMS.txt               # 固件与分卷 SHA-256
├── docs/                        # 正式技术文档（4 份）
│   ├── B863AV3.1-M2_硬件信息.md
│   ├── B863AV3.1-M2_红键直开关机与禁待机优化实录.md
│   ├── B863AV3.1-M2_电源指示灯LED说明.md
│   └── B863AV3.1-M2_硬件支持清单.md
└── firmware/
    └── v1/
        ├── patch_services.py    # DEX 原位字节码补丁脚本（已实测字节级复现）
        ├── build_flash.py       # 从原 Mod 底包重打包完整 .img 的脚本（macOS 免挂载）
        └── payload/             # 写入镜像的精确文件（SHA-256 已核对与线刷包内一致）
            └── system/
                ├── framework/services.jar   # 补丁后 services.jar（~20MB，含字节码补丁）
                ├── bin/power_no_standby.sh  # 开机强制禁待机设置脚本
                ├── bin/power_led.sh         # 开机绿灯脚本
                └── etc/init/
                    ├── zz_power_no_standby.rc
                    └── zz_power_led.rc
```

`*.img`、`.workbuddy/`、`work/`、根目录开机动画/Logo 预览图（`.png`/`.gif`/`.miora`）均已加入 `.gitignore`，只保留在本地。完整固件通过 GitHub Release 发布。

### 5. 刷机方法与注意事项

1. 本固件为 Amlogic USB 线刷整包（`ampack` v2 格式，`out-align 4`，共 17 个打包项，`ampack verify` 通过、解包回读校验一致）。
2. 使用 **Amlogic USB Burning Tool（晶晨烧录工具）** 加载解压出的 `S905L3A_安卓14_ATV_Mod_线刷包.img`，选择普通擦除后按正常线刷流程刷入。
3. **诚实说明**：本固件的电源开关机、禁待机与指示灯效果已在目标盒子上通过在线部署同一套文件**实测验收**；整包 `.img` 通过了打包与解包一致性校验，但本次未再用 USB Burning Tool 整包重刷一遍做断电复测。首次整包刷入建议先普通擦除（避免不必要的低级格式化风险），刷后按 §6 验证。
4. 若只想在已能正常 ADB root 的原底包上免刷机体验，可参考 `docs/B863AV3.1-M2_红键直开关机与禁待机优化实录.md` §4 的手动部署命令。

### 6. 刷机后验证清单

```bash
# 1. 确认补丁 services.jar 哈希正确（应为 b93f0137...）
adb shell su 0 sha256sum /system/framework/services.jar

# 2. 确认禁待机服务已执行且设置生效（init.svc.power_no_standby=stopped 为 oneshot 正常退出）
adb shell getprop init.svc.power_no_standby
adb shell getprop init.svc.power_led
adb shell settings get global stay_on_while_plugged_in    # 期望 7
adb shell settings get secure screensaver_enabled         # 期望 0

# 3. 确认 sys_led 为绿灯（brightness=255）
adb shell cat /sys/class/leds/sys_led/brightness          # 期望 255
```

人工验收（最关键）：
1. 盒子正常运行时灯应为**绿色**。
2. 按遥控器红色电源键一次：盒子应在数秒内断网并**完全关机**（灯灭），且不会在大约 36 秒后又自己开机。
3. 等待 1 分钟，再按一次遥控器红色电源键：盒子正常开机，并回到 Aerial 桌面。

### 7. 在 Mac 上离线复现固件（无需 root 挂载 ext4）

依赖：Homebrew `e2fsprogs`（`debugfs`/`e2fsck`）、`p7zip`/`sevenzip`、`ampack`（Rust 开源工具，仓库 https://github.com/Alex-Krasko/ampack ，用 `cargo build --release` 编译）。

将未修改的原 Mod 底包 `S905L3A_安卓14_ATV_Mod_Aerial桌面_ADB_线刷包.img`（SHA-256 须为 `b3a127bce4883c1d7c38259f260d276a93a4bf2c6dae425521e6ce7ec5304965`）放在项目根目录，然后：

```bash
# 1. 若需从原 services.jar 重新生成补丁 jar（可选；payload 里已带好补丁 jar）
python3 firmware/v1/patch_services.py /path/to/orig_services.jar /tmp/services.patched.jar

# 2. 重打包整包（可用环境变量覆盖 DEBUGFS / E2FSCK / AMPACK 路径）
export AMPACK=/path/to/ampack/target/release/ampack
python3 firmware/v1/build_flash.py \
    "S905L3A_安卓14_ATV_Mod_Aerial桌面_ADB_线刷包.img" \
    /tmp/B863AV3.1-M2_v1_rebuilt.img
```

脚本结尾会输出 `ALL_DONE_OK`（内含 `ampack verify`、回包逐分区比对、payload dump 哈希比对、`e2fsck -fn` 与底包哈希不变断言）。
> 为什么复现出的整包 SHA-256 可能与 Release 略有差异：`debugfs write` 新建脚本文件时会写入当前时间戳，ext4 分配/元数据时间戳不同会导致 `system.PARTITION` 字节不同；补丁 `services.jar`、各 payload 脚本内容与所有非 system 分区字节完全一致，不影响刷机功能。

### 8. 支持的 CPU、Wi-Fi、有线网卡（明确型号清单）

以下统计均来自固件包内可直接查证的文件（DTB、`build.prop`、vendor 模块/脚本、内核驱动字符串）。请区分 **“整机直接可用”**（本机主板驱动+固件齐全）和 **“内核编译了驱动”**（内核认识这个芯片，但不代表主板能直接接上使用）。更详细出处见 `docs/B863AV3.1-M2_硬件支持清单.md`。

#### 8.1 CPU / SoC

| 结论 | 具体内容 | 依据 |
|---|---|---|
| **整机支持的平台** | **1 个平台：Amlogic G12A**（`amlogic, g12a`） | `meson1.dtb` 全部 4 份 DTB 根节点只绑定 `amlogic, g12a`，板型 `g12a_u212_2g` |
| **目标实测芯片型号** | **S905L3AB（S905L3A-B）**；同平台同 DT 兼容 **S905L3A**（即 L3A / L3AB 系列共用固件） | 实测 4×A53 @1.8GHz + 单核 Mali-G31 + 内置百兆 PHY；原厂同机型参考包 `S905L3AB通刷包.img` 内属性 `ro.build.id=B863AV3.1-M2`（移动 CMNET 定制） |
| **为什么属性显示 S905X2_S905L3A** | `vendor/build.prop` 写的是平台代号 `S905X2_S905L3A`（Mod 底包 vendor 来自 Sicha），不是具体芯片丝印 | `ro.board.platform=S905X2_S905L3A`、`ro.product.board=S905X2_S905L3A` |
| **不支持** | 其它平台 SoC（如 S905X3、S905X4、S912 及非 Amlogic 芯片） | 无对应 DTB，内核中的其它平台时钟/pinctrl 兼容串只是通用代码，不代表支持 |

#### 8.2 Wi-Fi 网卡

| 类别 | 型号 / 数量 | 说明与依据 |
|---|---|---|
| **直接可用（确定支持）** | **1 款：紫光展锐 UWE5621（含属性名 UWE5621DS）** | 模块 `sprdwl_ng.ko`、`uwe5621_bsp_sdio.ko` 齐全，`init.amlogic.wifi.rc` 开机 `insmod` 自动加载，`/vendor/etc/wifi/uwe5621/` 有 10 个配置 ini（2 天线/3 天线版本，不算不同芯片） |
| **未明确（不按支持计）** | 博通 **BCM4358**（及 NVRAM 名暗示的 AP62x8 模组） | 内核内置 `bcmdhd` 驱动、脚本残留 `bcmdl` 服务引用 `fw_bcm4358u_ag.bin`，但包内**缺 `43569` 固件目录和 `bcmdl` 程序**，服务为 `disabled`。驱动本身支持的其它博通型号列表也未给出 → 未明确 |
| **不支持（无驱动）** | Realtek RTL88xx（如 8188/8723/8822 系列）、MediaTek MT76xx、Atheros、Intel、AIC8800 等 | 内核与 vendor 分区均未检出对应驱动或固件 |

#### 8.3 有线网卡

#### A. 本机主板当前直接可用：1 套板载方案
- **Amlogic G12A 内置以太网**：DWMAC MAC（`amlogic, g12a-eth-dwmac`）+ Amlogic 内置 PHY（`internal_phy` 已启用，内核驱动串 `amlogic internal phy`）。内置 PHY 无独立外部芯片型号名。

#### B. 内核驱动明确列出的型号（驱动层支持，非本机 DT 当前启用，外接需硬件与 DT 配合）

| 接入方式 | 厂商 | 明确列出的型号（去重后） | 数量 |
|---|---|---|---|
| 外部以太网 PHY（MDIO） | Realtek | `RTL8201CP`、`RTL8211B`、`RTL8211DN`、`RTL8211E`、`RTL8211F` | 5 |
| 外部以太网 PHY（MDIO） | ICPlus | `IP1001`、`IP101A/G`（该字符串对应 IP101A、IP101G 两颗芯片；按型号字符串计 2 项） | 2（字符串项）/ 3（芯片颗数） |
| **USB 有线网卡** | ASIX（亚信） | `AX88172A`、`AX88772`、`AX88772B`、`AX88178`、`AX88178A`、`AX88179`（内核原字符串标注：前 4 款为 USB 2.0 Ethernet；AX88178A 为 USB 2.0 Gigabit Ethernet；AX88179 为 USB 3.0 Gigabit Ethernet） | **6 款** |
| PCI 网卡 | Realtek | `RTL8129`、`RTL8139`（驱动 `8139too`/`8139cp`） | 2 款 |

- 合计驱动明确列出的外部芯片型号字符串 **7（PHY 项）+ 6（USB 芯片）+ 2（PCI 芯片）= 15 项**；若把 `IP101A/G` 拆成 IP101A、IP101G 两颗独立芯片则是 **16 颗芯片**。
- 去重说明：`ASIX AX8817x` 只是系列总称不另计一款；`D-Link DUB-1312`、`HG20F9` 为驱动设备表里的成品名，不另算芯片；`ICPlus IP175C` 是交换机芯片已排除；`cdc_ether`/`cdc_ncm` 是通用 USB 网络协议驱动，不对应具体芯片型号。
- **明确不支持的外接 USB 网卡（内核未打包驱动）**：**Realtek RTL8152 / RTL8153**（市面最常见 USB 千兆网卡，请勿买这类指望本固件直接识别）、SMSC95xx、DM9601、AQC 系列。

### 9. 安全警告

- **不要**对盒子 GPIOAO_4（pin 4）、GPIOAO_9（pin 9）、GPIO_TEST_N（pin 15 / gpio-511）做拉高/拉低测试——实测会直接导致整机断电/死机。
- 安卓 14 相关脚本不含私钥或个人账号凭据；`.workbuddy/` 工作记忆目录不入库。

### 10. 详细技术文档索引

- `docs/B863AV3.1-M2_硬件信息.md`：硬件规格、GSI/vendor 结构、红外按键链路、风险 GPIO。
- `docs/B863AV3.1-M2_红键直开关机与禁待机优化实录.md`：根因、DEX 指令偏移与补丁细节、dex2oat 本机参数坑、部署与回滚、init `seclabel` 坑、验收数据。
- `docs/B863AV3.1-M2_电源指示灯LED说明.md`：`sys_led` / `GPIOAO_11` 电平与颜色关系、`remote_led` 无效原因、禁测脚位。
- `docs/B863AV3.1-M2_硬件支持清单.md`：CPU / Wi-Fi / 有线网卡去重统计与证据出处。

### 免责声明

固件按现状免费分享，仅供学习交流与个人设备使用。刷机存在变砖风险，刷入前请确认机型与硬件一致并做好备份，作者不对因误刷、断电或超范围使用造成的损失负责。
