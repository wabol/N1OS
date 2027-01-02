# 更新 N1 的 n1 管理工具

[English](README.md) · 简体中文 · [返回安装指南](../README.zh-CN.md)

**N1OS v0.1.8 已内置更新器。** 通过 SSH 登录 N1 后，直接运行以下命令，无需下载镜像或重启盒子。

```sh
n1 update
```

按提示输入当前用户的 sudo 密码。更新器会从 [GitHub 工具通道](https://github.com/wabol/N1OS/releases/tag/n1-tools-stable) 下载工具包并自动验签。

- 看到 `已是最新版本` 就完成了。
- 看到版本变化时，输入大写 `UPDATE` 并回车确认。直接回车可取消。
- 如果提示未知命令，先看[原版 v0.1.7 的接入步骤](#原版-v017)。

## 怎么看更新了什么？

运行 `n1 version`。以 v0.1.8 镜像为例，刚安装时会看到两行版本号。

```text
N1OS v0.1.8
n1 tools 1.0.1
```

第一行是系统镜像版本，第二行是工具版本。`n1 update` 只更新第二行对应的菜单、状态、时区和 Wi-Fi 工具。Debian 安全更新仍通过 APT 安装。

更新仅作用于当前启动的系统。从 U 盘启动时，更新不会改动 eMMC 上的系统，也不会改动 U 盘里的 eMMC 安装包。

## 检查与回退

| 想做什么 | 在 N1 上运行 |
| --- | --- |
| 只检查更新，不安装 | `n1 update --check` |
| 查看有没有可回退的版本 | `n1 status` |
| 离线恢复上一版 | `n1 rollback`，按提示输入 `ROLLBACK` |

成功升级后才有上一版可用，只保留一版。回退后可以再次运行 `n1 update`。如果菜单无法启动，可直接运行 `sudo /usr/local/lib/n1-update rollback`。

若提示签名无效，停止安装，稍后重新检查。若提示本地工具已修改，先备份并核对差异。

## 原版 v0.1.7

**仅当 `cat /etc/n1os-release` 显示 `v0.1.7` 且 `n1 version` 不可用时，才需要做一次接入。** 已能查看工具版本的设备请直接运行 `n1 update`。

在 N1 上用以下命令获取 v0.1.8 源码。已有可信的 v0.1.8 Git 工作副本和 curl 时，直接进入仓库根目录，从核对步骤开始。

```sh
sudo apt update
sudo apt install --no-install-recommends curl git
git clone --depth 1 --branch v0.1.8 https://github.com/wabol/N1OS.git N1OS-v0.1.8
cd N1OS-v0.1.8
```

第一条命令应当没有输出，表示工作区没有待提交的改动。再通过独立可信渠道核对提交和工具发布公钥指纹。若命令失败、结果不符或来源不确定，请停止。

```sh
git status --porcelain
git rev-parse HEAD
awk '/^n1os-tools / {print $2, $3}' image/n1-tools.signers | ssh-keygen -lf -
```

| 核对项 | v0.1.8 参考值 |
| --- | --- |
| 源码提交 | `8815a3494aa981218a13e25a6b9efaed451b06ff` |
| Ed25519 发布公钥指纹 | `SHA256:Tjz0VV6fGGFqsH/v9DTl+WcidDdL2YsHU+gxe+V7jtQ` |

确认后在同一目录运行以下命令。

```sh
sudo bash image/install-tools --migrate
n1 version
n1 update --check
```

接入成功后，第一行仍显示 `N1OS v0.1.7`，第二行会显示 `n1 tools 1.0.1`。安装器会检查四个原始脚本，遇到修改或路径冲突会停止。原文件保存在 `/usr/local/lib/n1-tools/legacy`。`n1 rollback` 只能回退接入后的工具升级，不能撤销这次接入。

---

维护者请看[工具包测试、签名和发布流程](RELEASING.md)。
