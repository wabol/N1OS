# N1OS · 斐讯 N1 的 Debian 13 镜像

[English](README.md) · 简体中文

N1OS 是为 **斐讯 N1（晶晨 S905D）** 制作的 Debian 13 ARM64 社区命令行系统。系统从 U 盘启动，通过有线网络自动获取 IP。同一只 U 盘可用于试用、救援和安装到内置 eMMC。仅从 U 盘启动不会自动安装。

> **USB 和新装的 eMMC 都默认开启 SSH，初始用户名和密码均为 `n1os`。** U 盘不会强制改密，默认密码会一直有效，直到你运行 `n1 passwd` 修改它。eMMC 首次登录必须改密。使用默认密码时，请将设备接入只有你能访问的隔离网络，否则其他人也能登录并取得管理员权限。请勿直接接入公网、共享网络或将 22 端口映射到公网。

U 盘和 eMMC 系统都内置了 `n1` 维护工具。登录后输入 `n1` 即可打开中英文菜单。系统预装 `locales`、`whiptail` 和 `htop`，默认使用英文（`en_US.UTF-8`），也提供简体中文（`zh_CN.UTF-8`）。

## 下载与启动

准备一台已启用 USB 启动的 N1、一个可清空的 4 GB 或更大 U 盘、网线和一台带 SSH 客户端的电脑。显示器和 USB 键盘可选。镜像不提供原厂系统解锁功能。

1. 打开 [N1OS 最新正式版](https://github.com/wabol/N1OS/releases/latest)，在 **Assets** 下将以 `.img.xz` 结尾的镜像、`SHA256SUMS` 和 `packages.tsv` 下载到同一文件夹。跳过 **Source code** 压缩包。
2. 在该文件夹打开终端。macOS 运行 `shasum -a 256 -c SHA256SUMS`，Linux 运行 `sha256sum -c SHA256SUMS`。确认镜像和软件包清单均显示 `OK`。
3. 用 [balenaEtcher](https://etcher.balena.io/) 直接打开 `.img.xz`，核对 U 盘型号和容量后写入。**写入会清空所选磁盘，切勿选择电脑内置盘或 eMMC。** 等待校验完成后弹出。
4. N1 断电后插入 U 盘，接好网线再通电。若进入原系统，请正常关机、断电，换另一个 USB 口重试。

## 首次登录（无需显示器）

1. 在路由器的 DHCP 客户端列表中找到本机的 `n1os`，确认分配给 N1 的 IP。电脑接入同一隔离网络，打开终端，将下面的 `<IP>` 换成实际地址。

   ```sh
   ssh -t -o PubkeyAuthentication=no n1os@<IP>
   ```

2. 确认连接的是自己的 N1。首次连接时检查主机指纹，有显示器时可在本机运行 `n1 status` 核对。遇到已有主机密钥冲突，请先确认设备身份。
3. 从 U 盘启动后，输入密码 `n1os` 即可登录。选择时区或直接回车保留 UTC。建议登录后立即运行 `n1 passwd` 修改 U 盘密码。
4. 运行 `n1 status`，确认显示 `N1OS USB root verified`。使用 `sudo` 时输入当前密码。也可以用 HDMI 和键盘在本机登录。禁止 root 直接登录。

## 安装到 eMMC（可选）

> **安装会清空 eMMC 上的原系统和所有用户分区。请先把重要数据备份到其他设备。** 切勿把 U 盘镜像直接写进 eMMC。如果只想试用，请跳过安装，正常关机、断电后拔出 U 盘即可。

无需提前手动分区。当前支持 7456 MiB eMMC、已启用 USB 优先启动且能识别 U-Boot 环境的 N1。原 MBR 分区表可含 1 至 4 个主分区（FAT、Linux 或交换分区）。原厂安卓、GPT、扩展分区、引导配置无法识别或磁盘正在使用时，安装器会停止。请保留 U 盘用于救援。

1. 从 U 盘启动后，在终端运行 `n1 emmc check`。按 `sudo` 提示输入当前密码。预检只读取分区布局并校验安装文件，不写入 eMMC。看到 `PASS preflight` 后再继续。
   - 压缩包校验通过后，安装器还会核对两个分区镜像解压后的大小和 SHA-256，可能需要几分钟。交互终端会显示当前步骤的进度、耗时和速度。每条进度到 100% 只表示当前数据流处理完毕。
2. 在终端运行 `n1 emmc install`。安装器会再次预检。核对目标设备和安装方案，完整输入屏幕上高亮的确认语句，包含操作名、空格和设备名。看到 **OK** 后按 **Enter** 开始安装，确认前可按 **Esc** 取消。安装期间请勿断电或拔盘。
   - 确认倒计时为 5 分钟。按退格键可修改，按 **Ctrl+U** 可清空。输错或空按回车可直接重输，无需重复预检。倒计时不会重置，超时后需重新运行安装命令。
   - **INSTALL** 表示布局已匹配，保留分区表，覆盖两个分区的文件系统。
   - **REPARTITION** 表示布局不匹配，将删除全部旧分区条目，重建从 68 MiB 开始的 511 MiB FAT32 分区和从 800 MiB 开始的 6656 MiB ext4 分区。安装器保留引导代码、预留区和 U-Boot 环境，回读确认新布局后再写入系统。重分区时断电可能导致设备无法启动。
3. 看到 `PASS eMMC installation verified` 后执行 `sudo poweroff`。关机完成后断电，拔掉 U 盘，再通电。
4. 保持网络隔离，重新查看 DHCP 地址。eMMC 会生成独立主机密钥，即使 IP 相同，指纹也会变化。确认设备后可给内置系统使用单独的主机别名，例如 `ssh -t -o HostKeyAlias=n1-box1-emmc -o PubkeyAuthentication=no n1os@<IP>`。多台设备请使用不同别名。
5. eMMC 不继承 U 盘的密码、密钥或时区。用 `n1os` / `n1os` 登录，看到 `Current password:` 再输入一次 `n1os`，然后设置并确认新密码。若 SSH 断开，用新密码重新连接。选择时区后运行 `n1 status`，确认显示 `N1OS eMMC root verified`。

目前通过 Debian 更新内核包后，新的内核不会自动同步到 FAT 启动分区。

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

从 U 盘启动时，菜单第 9 项（`n1 emmc check`）只做预检。要写入 eMMC，请退出菜单，按上方安装步骤操作。

### 单独更新 n1 工具（v0.1.8 起）

N1OS v0.1.8 内置更新器和 n1 工具 1.0.1。原版 v0.1.7 需要[一次性接入](tools/README.zh-CN.md#原版-v017)。更新器从 [GitHub 工具通道](https://github.com/wabol/N1OS/releases/tag/n1-tools-stable) 下载并使用系统内置的发布公钥验签。输入 `n1` 选择第 10 至 12 项，或直接使用以下命令。

| 命令 | 用途 |
| --- | --- |
| `n1 version` | 分别查看镜像和工具版本 |
| `n1 update --check` | 下载并验签，只检查，不安装 |
| `n1 update` | 验签后显示版本变化，输入 `UPDATE` 确认 |
| `n1 rollback` | 输入 `ROLLBACK` 离线恢复上一个工具版本，可回退一次 |

只更新当前启动介质上的菜单、状态、时区和 Wi-Fi 工具。不会重启网络或改写安装镜像。Debian 安全更新仍需通过 APT 维护。

### 板载 Wi-Fi（eMMC，v0.1.7 起）

从 eMMC 启动后，保留网线，运行 `n1 wifi` 或在 `n1` 菜单选择第 9 项。U 盘模式仍保留原有的存储保护，无线和内置盘共用控制器驱动。

1. 运行 `n1 wifi scan` 查看频率、信号和无线网络名称。
2. 默认运行 `n1 wifi connect`，按提示输入网络名称和密码（8–63 个可打印 ASCII 字符）。密码输入时不回显。设备只保存一个网络，连接成功后替换旧配置，本机连接密钥仅 root 可读写。
3. 运行 `n1 wifi status` 查看信号、链路速率、IPv4 地址和默认路由。通过路由器核对无线地址，再测试从另一台电脑访问。更换网络或断开 Wi-Fi 可能中断无线 SSH 会话。

支持 WPA2 个人版及提供 WPA2 接入的 WPA2/WPA3 混合网络。混合网络上使用 WPA2，可协商 PSK-SHA256 和管理帧保护。暂不支持仅 WPA3 的网络。

| 频段模式 | 新连接 | 切换已保存的网络 |
|---|---|---|
| 自动（默认） | `n1 wifi connect` | `n1 wifi mode auto` |
| 仅 2.4 GHz | `n1 wifi connect24` | `n1 wifi mode 24` |
| 仅 5 GHz | `n1 wifi connect5` | `n1 wifi mode 5` |

双频使用相同网络名称和密码时，自动模式在选网时优先使用 5 GHz，找不到可用的 5 GHz 热点时会尝试 2.4 GHz。已连接 2.4 GHz 时，5 GHz 恢复后可能要等到下一次选网才会切回。固定频段模式不会跨频段回退。无线菜单第 9 项可切换已保存网络的频段，无需重新输入无线密码。切换时会短暂断开无线连接。

连接成功后开机自动重连，有线 IPv4 路由优先。运行 `n1 wifi disconnect` 断开并停用自连，`n1 wifi reconnect` 恢复自连，`n1 wifi forget` 断开并删除连接配置。

## 时区选择

U 盘和 eMMC 各自在首次交互式登录时显示菜单。输入选项后按回车。

| 按键 | 时区 |
| --- | --- |
| 直接回车或 1 | UTC（默认） |
| 2 | 北京时间（`Asia/Shanghai`） |
| 3 | 美国太平洋时间（`America/Los_Angeles`，自动切换夏令时） |
| 4 | 按城市或时区名搜索，例如 `Tokyo` 或 `Europe/Paris` |
| q | 暂时跳过，下次登录再询问 |

更改时区时，按 `sudo` 提示输入当前登录密码。保存后不再自动弹出菜单。运行 `n1 timezone` 可重新选择，运行 `n1 status` 可查看时区和当前时间。远程命令和文件传输会跳过菜单。

## 构建

在装有 Docker 的 ARM64 电脑上，从干净的仓库目录执行 `bash build.sh`。产物位于 `dist/dev/`，镜像解压后为 3 GiB。构建使用 Debian 软件包和[固定版本的 N1 二级引导](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload)，无需个人 SSH 密钥。

GitHub Actions 会构建镜像，在临时文件上演练安装，并用 QEMU 验证 USB 和 eMMC 启动、SSH 登录、密码策略、时区选择及维护菜单。推送版本标签（如 `v0.1.8`）后，流水线会将通过校验的镜像、校验文件和软件包清单发布到 Releases。

分支推送或拉取请求只涉及 `.md` 文件、`docs/` 目录或 `.gitignore` 时，GitHub Actions 会跳过镜像构建。推送版本标签或[手动触发构建](https://github.com/wabol/N1OS/actions/workflows/image.yml)仍会执行完整流程。
