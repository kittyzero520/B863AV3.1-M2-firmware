# B863AV3.1-M2（S905L3A）Android 14 ATV Mod 电源键直开关机固件（免费分享）

> **免费分享，谢绝倒卖。** 本仓库提供适用于 **B863AV3.1-M2** 机顶盒（晶晨 Amlogic S905L3A / G12A 平台，phh Treble Android 14 GSI + 原厂 vendor）的电源逻辑优化线刷整包：红色电源键一键真开关机、彻底禁待机/休眠、运行亮绿灯。

## 1. 适用机型与硬件规格

### 1.1 适用硬件基准

| 项目 | 参数（包内/实测确认） |
|---|---|
| 目标机型 | B863AV3.1-M2（板型平台属性 `S905X2_S905L3A`） |
| SoC | Amlogic S905L3A（G12A 平台，`amlogic, g12a`，DT 板型 `g12a_u212_2g`） |
| 内存/DT | 多 DTB 包 `meson1.dtb` 共 4 份 FDT，根 compatible 均为 `amlogic, g12a` |
| 用户态架构 | 32 位 `armeabi-v7a`（内核 ARM32，Linux 4.9.113） |
| 系统 | phh Treble GSI Android 14（SDK 34，build `tdgsi_a64_ab:14/UQ1A.240205.004.B1`）+ 原厂 vendor（Amlogic Android 9 vendor 层） |
| Wi-Fi / BT | 紫光展锐 UWE5621 / UWE5621DS（SDIO，`sprdwl_ng.ko` + `uwe5621_bsp_sdio.ko`） |
| 有线 | G12A DWMAC + 内置 PHY（`internal_phy`） |
| 指示灯 | `sys_led`（`GPIOAO_11`）：运行绿灯亮，真断电灯灭 |

### 1.2 哪些盒子不要直接刷

- 非 G12A 平台（如 S905X/S905L、G12B/S905X3、SM1/S905L3-B 等）不要刷本包——设备树根 `compatible` 绑定 `amlogic, g12a`。
- Wi-Fi 非展锐 UWE5621 方案的板子刷入后 Wi-Fi 大概率不可用（包内 Wi-Fi 驱动模块只完整打包了 `sprdwl_ng.ko` / `uwe5621_bsp_sdio.ko`；详见《硬件支持清单》）。
- 刷机有风险，刷机前请自行备份。本包未包含 `skmac`/`skparam` 三码分区项。

## 2. 本固件解决什么问题（核心改动）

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

### 实机验收结果

- 按红键后 **2.1 秒内**网络/ADB 断开（确认真断电，非待机），持续关机 **198 秒以上不自启**（原故障约 36 秒自动重启已消除）。
- 下次开机 `ro.boot.bootreason=shutdown,userrequested`（干净用户关机）。
- 遥控红键从关机态正常开机；`mStayOn=true`、`mDreamsEnabledSetting=false`。
- **注意**：拔掉电源再插上会自动开机，这是 BL30 引导层的“交流上电自启”硬件默认行为，与系统电源键逻辑无关。

## 3. 固件下载与完整性校验

Release 页面：**https://github.com/kittyzero520/B863AV3.1-M2-firmware/releases/tag/v1**

### 3.1 为什么是 5 个 7z 分卷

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

### 3.2 解压与校验

- **Windows**：用 7-Zip / Bandizip / WinRAR，右键 `B863AV3.1-M2_v1_final.7z.001` →「解压到当前文件夹」，自动合并还原出 `S905L3A_安卓14_ATV_Mod_线刷包.img`。
- **macOS / Linux**：`brew install sevenzip`（或 p7zip），然后：
  ```bash
  7zz x B863AV3.1-M2_v1_final.7z.001
  # 或 p7zip: 7z x B863AV3.1-M2_v1_final.7z.001
  shasum -a 256 S905L3A_安卓14_ATV_Mod_线刷包.img
  ```
- 分卷哈希可下载 `SHA256SUMS.txt` 后用 `sha256sum -c SHA256SUMS.txt`（或 `shasum -a 256 -c SHA256SUMS.txt`，忽略提示 img 未下载的行）核对。

### 3.3 哈希对照表

| 文件 | 大小（字节） | SHA-256 |
|---|---|---|
| `S905L3A_安卓14_ATV_Mod_线刷包.img` | 2,035,175,308 | `8cdaa6309ca48f83620023eee60db32e949dda22bf65a7e664b887e75e268ebd` |
| `...7z.001` | 167,772,160 | `02debfe6002c0837548f60e1252896cc19a8b1eeed4496e74a69a6de96f67e09` |
| `...7z.002` | 167,772,160 | `9229ea90300a8558167795dad7c0b0dd608c8f68c4052eae402401a172d6944a` |
| `...7z.003` | 167,772,160 | `08326973a843ed463e26bd68c38385408834f0f774cd1bdffe24d7f609dcfd19` |
| `...7z.004` | 167,772,160 | `785f040a5f53cd8173119f433c8c443e216dfe8d6d52f0221df53782229fad87` |
| `...7z.005` | 78,122,187 | `26da4b091dba499e34487f94335bc4894e38bece145b263d31810885fdff233f` |

解压后 `.img` 的 MD5：`481456a7e83e8ed2cf12958a3f0478da`。

## 4. 仓库目录结构说明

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

## 5. 刷机方法与注意事项

1. 本固件为 Amlogic USB 线刷整包（`ampack` v2 格式，`out-align 4`，共 17 个打包项，`ampack verify` 通过、解包回读校验一致）。
2. 使用 **Amlogic USB Burning Tool（晶晨烧录工具）** 加载解压出的 `S905L3A_安卓14_ATV_Mod_线刷包.img`，选择普通擦除后按正常线刷流程刷入。
3. **诚实说明**：本固件的电源开关机、禁待机与指示灯效果已在目标盒子上通过在线部署同一套文件**实测验收**；整包 `.img` 通过了打包与解包一致性校验，但本次未再用 USB Burning Tool 整包重刷一遍做断电复测。首次整包刷入建议先普通擦除（避免不必要的低级格式化风险），刷后按 §6 验证。
4. 若只想在已能正常 ADB root 的原底包上免刷机体验，可参考 `docs/B863AV3.1-M2_红键直开关机与禁待机优化实录.md` §4 的手动部署命令。

## 6. 刷机后验证清单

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

## 7. 在 Mac 上离线复现固件（无需 root 挂载 ext4）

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

## 8. 硬件支持范围摘要

- **CPU**：仅整机适配 G12A 平台（属性列出 `S905X2`、`S905L3A`）。内核中的其它 Amlogic 平台兼容字符串不代表本包支持对应 SoC。
- **Wi-Fi**：完整可直接用的是展锐 **UWE5621（UWE5621DS）1 款**；脚本中残留博通 BCM4358 的 `bcmdl` 引用但缺固件目录和 `bcmdl` 二进制 → 有效性未明确。
- **有线**：板载 G12A DWMAC + 内置 PHY（当前启用）；内核驱动还编译了 7 项外部 PHY 型号（RTL8201CP/8211B/DN/E/F、IP1001、IP101A/G）、6 款 ASIX USB 网卡芯片（AX88172A/88772/88772B/88178/88178A/88179）和 2 款 Realtek PCI 网卡（RTL8129/8139），这些属于驱动层能力而非本机 DT 已启用配置。完整清单见 `docs/B863AV3.1-M2_硬件支持清单.md`。

## 9. 安全警告

- **不要**对盒子 GPIOAO_4（pin 4）、GPIOAO_9（pin 9）、GPIO_TEST_N（pin 15 / gpio-511）做拉高/拉低测试——实测会直接导致整机断电/死机。
- 本项目文档不含任何局域网设备 MAC 地址、私钥或个人账号凭据；`.workbuddy/` 工作记忆目录不入库。

## 10. 详细技术文档索引

- `docs/B863AV3.1-M2_硬件信息.md`：硬件规格、GSI/vendor 结构、红外按键链路、风险 GPIO。
- `docs/B863AV3.1-M2_红键直开关机与禁待机优化实录.md`：根因、DEX 指令偏移与补丁细节、dex2oat 本机参数坑、部署与回滚、init `seclabel` 坑、验收数据。
- `docs/B863AV3.1-M2_电源指示灯LED说明.md`：`sys_led` / `GPIOAO_11` 电平与颜色关系、`remote_led` 无效原因、禁测脚位。
- `docs/B863AV3.1-M2_硬件支持清单.md`：CPU / Wi-Fi / 有线网卡去重统计与证据出处。

## 免责声明

固件按现状免费分享，仅供学习交流与个人设备使用。刷机存在变砖风险，刷入前请确认机型与硬件一致并做好备份，作者不对因误刷、断电或超范围使用造成的损失负责。
