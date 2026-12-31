# 安卓 17 最终交付包固化脚本与开机资源归档（`2026-12-31`）

本目录归档的是当前**线上交付并实机验证通过**的安卓 17 线刷包
`B863AV3.1-M2_安卓17_Aerial_线刷包_20261231.img`（super 动态分区布局）内固化的关键文件，与早期物理分区探索方案（`firmware/a17_los24_port/`）区分开，**不要混用两者的镜像布局**。

## 1. 包内对应位置与校验值

| 本目录文件 | 包内路径 / 分区位置 | 说明 | SHA-256 |
|---|---|---|---|
| `payload/system/bin/b863_keep_adb.sh` | `/system/bin/b863_keep_adb.sh` | 循环保活 ADB root/5555、绿灯、Wi-Fi 防休眠与固定 MAC、eth0 MAC、中文与型号、桌面锁定等 | 以镜像内 dump 为准 |
| `payload/system/bin/b863_adb_keys.sh` | `/system/bin/b863_adb_keys.sh` | ADB 公钥写入兜底 | 同上 |
| `payload/system/bin/b863_early_fix.sh` | `/system/bin/b863_early_fix.sh` | `post-fs-data` 早期禁用 SetupWizard（消除 Aerial 首帧“房子图标”）并写入 `low_power_standby_enabled=0` | 同上 |
| `payload/system/etc/init/zz_b863_keep_adb.rc` | `/system/etc/init/zz_b863_keep_adb.rc` | init 服务声明（`post-fs-data` 启早期修复、绿灯；`boot_completed` 启保活） | 同上 |
| `boot_assets/logo.PARTITION` | 线刷包 `logo.PARTITION` → eMMC `logo` 分区 | 只把 `bootup` 换为猫吼金圈徽章（360×360 16bpp BMP，gzip 入 `AML_RES!`），其余 8 项保留 | `2ea450a2c7522cdab38dcf3911910f2ce1f83ad3d4cfeebb237643c082d395d7` |
| `boot_assets/bootup_360x360_16bpp.bmp` | `bootup` 解压后的原始位图 | 16-bit RGB565 BMP（数据偏移 70） | `6e4daae0f131b991c1abbd19d23a21d74953376d4a078ba41337422a14f295f3` |
| `boot_assets/bootanimation.zip` | `/product/media/bootanimation.zip` | 1920×1080 @ 20fps，LF `desc.txt`，全 `STORED` 且本地数据偏移 4 字节对齐 | `6cd0fa06aba2e6a0cb06956e22fdc063f4b472143acb78465c9b833127d74c26` |

## 2. 本次开机视觉替换的边界（保持现有开机行为不变）
- **改动范围仅 2 处**：`logo.PARTITION` 的 `bootup` 项、`/product/media/bootanimation.zip` 同名文件内容。
- **完全未改**：`boot.PARTITION`（SHA-256 `eb92462a45aa99c5acd7c57de3cd4f30ab0124f9f80f866a97e1259d1f8fc59d`）、`system` 切片（`039a5fcf...`）、`system_ext` 切片（`ecf5b395...`）、`bootloader`/`dtbo`/`vbmeta`/`recovery`/DTB、U-Boot 环境变量、`bootanim.rc`、`init.rc`、SELinux 策略、`build.prop` 属性、`bootanimation-dark.zip` 软链接（仍指向 `bootanimation.zip`）。
- 离线重封后经 `ampack verify`、解包逐文件 SHA-256 回读比对、super 稀疏流式解码切片哈希比对、`e2fsck -fn`、SELinux 标签（`u:object_r:system_file:s0`）与 `0644 root:root` 检查全部通过。

## 3. 回滚
- 新包整包 SHA-256：`fe2c56c845f02597dd3e4a68fc3353f1d924443bfdda8713b6ca4a026b3f0717`（大小 `1,211,964,420` 字节）。
- 替换前稳定基线整包 SHA-256：`f5b027fa4f2d43b51c4343ee829854e9c3ef31491534be1ea134e435aa6fdb34`（本机另存有备份镜像）。
- 原始旧资源指纹（回滚对照用）：
  - 原 `logo.PARTITION`：916,320 B，SHA-256 `e3a09b8c85fdce792300545d6167e436520df4301a7530fa0fbbd43500f6b11c`（`bootup` 为 512×416 白字 `androidtv`）。
  - 原 `/product/media/bootanimation.zip`：1,979,204 B，SHA-256 `0960a52187d62979d1f7b8e486c00a3f9d0fe4afb184976fb641d8868128ae0b`（Android TV 转圈）。
- 回滚方式：优先整包 USB Burning Tool 回刷基线包；或仅在线恢复单个资源（`logo` 分区需写整 8 MiB 含零填充并回读校验 sha256，`bootanimation.zip` 恢复后须保持 `0644 root:root` 与 `system_file` 标签再重启）。
