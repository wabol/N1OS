# N1OS · 斐讯 N1 的 Debian 13 镜像

[English](README.md) · 简体中文

N1OS 是为 **斐讯 N1（晶晨 S905D）** 制作的 Debian 13 ARM64 社区命令行系统。系统从 U 盘启动，通过有线网络自动获取 IP。同一只 U 盘可用于试用、救援和安装到内置 eMMC。仅从 U 盘启动不会自动安装。

## 下载与启动

准备一台已启用 USB 启动的 N1、一个可清空的 4 GB 或更大 U 盘、网线、HDMI 显示器和 USB 键盘。镜像不提供原厂系统解锁功能。

1. 打开本仓库的 [Releases](https://github.com/wabol/N1OS/releases)，将最新版的 `.img.xz`、`SHA256SUMS` 和 `packages.tsv` 下载到同一个文件夹。无需下载源码压缩包。首个版本发布前，可登录 GitHub，打开[主分支构建记录](https://github.com/wabol/N1OS/actions/workflows/image.yml?query=branch%3Amain)，从成功运行的 Artifacts 区域下载 **n1os-usb** 并解压，也可自行构建。
2. 在该文件夹打开终端。macOS 运行 `shasum -a 256 -c SHA256SUMS`，Linux 运行 `sha256sum -c SHA256SUMS`。两项均显示 OK 再继续。
3. 用 [balenaEtcher](https://etcher.balena.io/) 打开 `.img.xz`，核对 U 盘型号和容量后写入。**写入会清空所选磁盘，切勿选择电脑内置盘或 eMMC。** 等待校验完成后弹出。
4. N1 断电后接入 U 盘、键盘、HDMI 和网线，再通电。若进入原系统，请正常关机、断电，换另一个 USB 口重试。

## 首次登录

在本机屏幕输入**用户名 `n1os`，初始密码 `n1os`**。提示输入当前密码时再输入一次 `n1os`，然后设置并确认新密码。以后使用 `sudo` 时输入新密码。root 账号已锁定。

运行 `n1-status`，确认显示 `N1OS USB root verified`，并查看网口 IP。SSH 默认关闭。需要远程登录时，改密后执行 `sudo systemctl enable --now ssh`，再运行 `n1-status` 查看主机指纹。从电脑执行 `ssh n1os@<实际IP>`，核对指纹后再连接。

## 安装到 eMMC

> **安装将清空 eMMC 两个分区上的原系统和全部用户数据。请先把重要数据备份到其他设备。** 切勿把 U 盘镜像直接写进 eMMC。如果只想试用，请跳过安装，正常关机、断电后拔出 U 盘即可。

当前支持容量为 7456 MiB、已有 MBR 双分区的 N1。第一个 FAT 分区从 68 MiB 开始，大小为 511 MiB。第二个 ext4 分区从 800 MiB 开始，大小为 6656 MiB。安装保留分区表、预留区和原厂引导。暂不支持原厂安卓及其他分区布局。建议保留这只 U 盘用于救援。

1. 从 U 盘进入 N1OS，运行 `sudo n1-install-emmc --check`，检查目标设备和安装文件。此步骤不会写入 eMMC。检查失败请停止安装。
2. 运行 `sudo n1-install-emmc`，核对屏幕显示的设备，按提示完整输入包含设备名的 `INSTALL mmcblk…` 确认语句。直接回车可取消。等待两个分区写入并回读校验，期间请勿断电或拔盘。
3. 看到 `PASS eMMC installation verified` 后执行 `sudo poweroff`。关机完成后断电，拔掉 U 盘，再通电。
4. 在本机用 `n1os` / `n1os` 登录并重新设置密码。内置系统全新安装，不继承 U 盘上的密码、SSH 密钥和配置，SSH 默认关闭。运行 `n1-status`，确认显示 `N1OS eMMC root verified`。

目前通过 Debian 更新内核包后，新的内核不会自动同步到 FAT 启动分区。

## 构建

在装有 Docker 的 ARM64 电脑上，从干净的仓库目录执行 `bash build.sh`。产物位于 `dist/dev/`，镜像解压后为 3 GiB。构建使用 Debian 软件包和[固定版本的 N1 二级引导](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload)，无需个人 SSH 密钥。

向 `main` 或 `master` 推送、提交拉取请求或手动运行 GitHub Actions 都会构建并测试镜像。成功后可下载 **n1os-usb** 构建产物。推送形如 `v0.1.6` 的版本标签时，校验通过的文件会自动发布到 Releases。构建流程在临时文件上演练安装，再用 QEMU 分别验证 USB 和 MMC 启动、首次改密、sudo 和 SSH。真机能否引导仍取决于设备的启动环境和 USB 接口。
