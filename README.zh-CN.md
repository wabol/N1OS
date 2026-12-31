# N1OS · 斐讯 N1 的 Debian 13 镜像

[English](README.md) · 简体中文

N1OS 是为 **斐讯 N1（晶晨 S905D）** 制作的 Debian 13 ARM64 社区命令行系统。系统从 U 盘启动，通过有线网络自动获取 IP。同一只 U 盘可用于试用、救援和安装到内置 eMMC。仅从 U 盘启动不会自动安装。

> **USB 和新装的 eMMC 都默认开启 SSH，初始用户名和密码均为 `n1os`。** U 盘不会强制改密，默认密码会一直有效，直到你运行 `passwd` 修改它。eMMC 首次登录必须改密。使用默认密码时，请将设备接入只有你能访问的隔离网络，否则其他人也能登录并取得管理员权限。请勿直接接入公网、共享网络或将 22 端口映射到公网。

U 盘和 eMMC 系统均预装 `locales`、`whiptail` 和 `htop`。系统默认使用英文（`en_US.UTF-8`），同时提供简体中文（`zh_CN.UTF-8`）。运行 `htop` 可查看系统资源，运行 `locale -a` 可查看已生成的语言环境。

## 下载与启动

准备一台已启用 USB 启动的 N1、一个可清空的 4 GB 或更大 U 盘、网线和一台带 SSH 客户端的电脑。显示器和 USB 键盘可选。镜像不提供原厂系统解锁功能。

1. 打开本仓库的 [Releases](https://github.com/wabol/N1OS/releases)，将最新版的 `.img.xz`、`SHA256SUMS` 和 `packages.tsv` 下载到同一个文件夹。无需下载源码压缩包。首个版本发布前，可登录 GitHub，打开[主分支构建记录](https://github.com/wabol/N1OS/actions/workflows/image.yml?query=branch%3Amain)，从成功运行的 Artifacts 区域下载 **n1os-usb** 并解压，也可自行构建。
2. 在该文件夹打开终端。macOS 运行 `shasum -a 256 -c SHA256SUMS`，Linux 运行 `sha256sum -c SHA256SUMS`。两项均显示 OK 再继续。
3. 用 [balenaEtcher](https://etcher.balena.io/) 打开 `.img.xz`，核对 U 盘型号和容量后写入。**写入会清空所选磁盘，切勿选择电脑内置盘或 eMMC。** 等待校验完成后弹出。
4. N1 断电后插入 U 盘，接好网线再通电。若进入原系统，请正常关机、断电，换另一个 USB 口重试。

## 首次登录（无需显示器）

1. 在路由器的 DHCP 客户端列表中找到本机的 `n1os`，确认分配给 N1 的 IP。电脑接入同一隔离网络，打开终端，将下面的 `<IP>` 换成实际地址。

   ```sh
   ssh -t -o PubkeyAuthentication=no n1os@<IP>
   ```

2. 确认连接的是自己的 N1。首次连接时检查主机指纹，有显示器时可在本机运行 `n1-status` 核对。遇到已有主机密钥冲突，请先确认设备身份。
3. 从 U 盘启动后，输入密码 `n1os` 即可登录。选择时区或直接回车保留 UTC。需要修改 U 盘密码时运行 `passwd`。
4. 运行 `n1-status`，确认显示 `N1OS USB root verified`。使用 `sudo` 时输入当前密码。也可以用 HDMI 和键盘在本机登录。禁止 root 直接登录。

## 系统维护

登录后输入 `n1` 打开中英文菜单，输入编号后回车，按 `q` 退出。运行 `n1 help` 查看当前系统可用的命令。无需给菜单加 `sudo`。

| 命令 | 用途 |
| --- | --- |
| `n1 status` | 查看系统版本、启动介质、时区、网络和 SSH 指纹 |
| `n1 network` | 查看 IP 地址、路由和 DNS |
| `n1 storage` | 查看磁盘、分区和根文件系统剩余空间 |
| `n1 services` | 查看运行失败的服务 |
| `n1 logs` | 通过 sudo 查看本次启动最近 40 条警告及更严重的日志 |
| `n1 top` | 打开 htop 监控资源，按 q 退出 |
| `n1 timezone` | 重新选择时区 |
| `n1 passwd` | 修改当前用户密码 |

仅 U 盘系统提供 `n1 emmc check` 和 `n1 emmc install`。菜单的第 9 项仅预检。**安装会清空内置盘**，需在命令行单独输入安装命令，并按安装器提示确认。原来的 `n1-status`、`n1-timezone` 和 `sudo n1-install-emmc` 仍可用。

### 给已有的 N1OS 添加菜单

不需要重刷。先在电脑上的 N1OS 源码目录运行以下命令，把 `<IP>` 换成盒子的地址。

```sh
scp image/n1 image/n1-status image/n1-timezone n1os@<IP>:
```

然后在 N1 上以 `n1os` 登录，运行以下命令。它只更新当前启动系统的维护脚本，保留密码、时区及原有安装器。

```sh
sudo install -m 755 ~/n1 ~/n1-status ~/n1-timezone /usr/local/bin/
n1 help
```

菜单按需运行，不会注册后台服务。

## 时区选择

U 盘和 eMMC 各自在首次交互式登录时显示菜单。输入选项后按回车。

| 按键 | 时区 |
| --- | --- |
| 直接回车或 1 | UTC（默认） |
| 2 | 北京时间（`Asia/Shanghai`） |
| 3 | 美国太平洋时间（`America/Los_Angeles`，自动切换夏令时） |
| 4 | 按城市或时区名搜索，例如 `Tokyo` 或 `Europe/Paris` |
| q | 暂时跳过，下次登录再询问 |

更改时区时，按 `sudo` 提示输入当前登录密码。保存后不再自动弹出菜单。运行 `n1-timezone` 可重新选择，运行 `n1-status` 可查看时区和当前时间。远程命令和文件传输会跳过菜单。

## 安装到 eMMC

> **安装会清空 eMMC 上的原系统和所有用户分区。请先把重要数据备份到其他设备。** 切勿把 U 盘镜像直接写进 eMMC。如果只想试用，请跳过安装，正常关机、断电后拔出 U 盘即可。

无需提前手动分区。当前支持 7456 MiB eMMC、已启用 USB 优先启动且能识别 U-Boot 环境的 N1。原 MBR 分区表可含 1 至 4 个主分区（FAT、Linux 或交换分区）。原厂安卓、GPT、扩展分区、引导配置无法识别或磁盘正在使用时，安装器会停止。请保留 U 盘用于救援。

1. 从 U 盘进入 N1OS，运行 `sudo n1-install-emmc --check`，查看当前布局、安装方案和安装文件校验结果。此步骤不会写入 eMMC。检查失败请停止安装。
   - 压缩包校验通过后，安装器还会核对两个分区镜像解压后的大小和 SHA-256，可能需要几分钟。交互终端会显示当前步骤的进度、耗时和速度。每条进度到 100% 只表示当前数据流处理完毕。
2. 运行 `sudo n1-install-emmc`。核对设备名和安装方案，完整输入单独一行显示的确认语句。看到 **OK** 后按 **Enter** 开始安装，确认前可按 **Esc** 取消。安装期间请勿断电或拔盘。
   - 确认倒计时为 5 分钟。按退格键可修改，按 **Ctrl+U** 可清空。输错或空按回车可直接重输，无需重复预检。倒计时不会重置，超时后需重新运行安装命令。
   - **INSTALL** 表示布局已匹配，保留分区表，覆盖两个分区的文件系统。
   - **REPARTITION** 表示布局不匹配，将删除全部旧分区条目，重建从 68 MiB 开始的 511 MiB FAT32 分区和从 800 MiB 开始的 6656 MiB ext4 分区。安装器保留引导代码、预留区和 U-Boot 环境，回读确认新布局后再写入系统。重分区时断电可能导致设备无法启动。
3. 看到 `PASS eMMC installation verified` 后执行 `sudo poweroff`。关机完成后断电，拔掉 U 盘，再通电。
4. 保持网络隔离，重新查看 DHCP 地址。eMMC 会生成独立主机密钥，即使 IP 相同，指纹也会变化。确认设备后可给内置系统使用单独的主机别名，例如 `ssh -t -o HostKeyAlias=n1-box1-emmc -o PubkeyAuthentication=no n1os@<IP>`。多台设备请使用不同别名。
5. eMMC 不继承 U 盘的密码、密钥或时区。用 `n1os` / `n1os` 登录，看到 `Current password:` 再输入一次 `n1os`，然后设置并确认新密码。若 SSH 断开，用新密码重新连接。选择时区后运行 `n1-status`，确认显示 `N1OS eMMC root verified`。

目前通过 Debian 更新内核包后，新的内核不会自动同步到 FAT 启动分区。

## 构建

在装有 Docker 的 ARM64 电脑上，从干净的仓库目录执行 `bash build.sh`。产物位于 `dist/dev/`，镜像解压后为 3 GiB。构建使用 Debian 软件包和[固定版本的 N1 二级引导](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload)，无需个人 SSH 密钥。

向 `main` 或 `master` 推送、提交拉取请求或手动运行 GitHub Actions 都会构建并测试镜像。成功后可下载 **n1os-usb** 构建产物。推送形如 `v0.1.6` 的版本标签时，校验通过的文件会自动发布到 Releases。构建流程在临时文件上演练安装，再用 QEMU 验证 USB 直接登录、eMMC 首次强制改密和旧密码失效、时区选择、重连及 sudo。真机能否引导仍取决于设备的启动环境和 USB 接口。
