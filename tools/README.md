# Update the n1 maintenance tools

English · [简体中文](README.zh-CN.md) · [Installation guide](../README.md)

**N1OS v0.1.8 includes the updater.** Sign in to the N1 over SSH and run the following command. No new image or reboot is required.

```sh
n1 update
```

Enter your account password if sudo asks for it. The updater downloads the package from the [GitHub tools channel](https://github.com/wabol/N1OS/releases/tag/n1-tools-stable) and verifies its signature automatically.

- If you see `Already current`, you're done.
- If you see a version change, type `UPDATE` and press Enter to install. Press Enter alone to cancel.
- If the command is unknown, see [one-time setup for stock v0.1.7](#stock-v017).

## What changes?

Run `n1 version`. A fresh v0.1.8 installation shows two versions.

```text
N1OS v0.1.8
n1 tools 1.0.1
```

The first line identifies the system image. The second identifies the menu, status, time zone and Wi-Fi tools updated by `n1 update`. Continue using APT for Debian security updates.

Only the running system changes. Updating a USB session leaves both the installed eMMC system and the eMMC installer payload on the USB drive untouched.

## Check or roll back

| Goal | Run on the N1 |
| --- | --- |
| Check for updates without installing | `n1 update --check` |
| See whether a previous version is available | `n1 status` |
| Restore the previous tools offline | `n1 rollback`, then type `ROLLBACK` when prompted |

A successful upgrade saves one previous version. After rolling back, you can run `n1 update` again. If the menu fails to start, run `sudo /usr/local/lib/n1-update rollback` directly.

If signature verification fails, stop and check again later. If the updater detects local changes, back up and review them first.

## Stock v0.1.7

**Only follow these steps if `cat /etc/n1os-release` prints `v0.1.7` and `n1 version` is unavailable.** If you can already see the tools version, use `n1 update`.

Run these commands on the N1 to get the v0.1.8 source. If you already have curl and a trusted, clean Git checkout of v0.1.8, start with the verification step from the repository root.

```sh
sudo apt update
sudo apt install --no-install-recommends curl git
git clone --depth 1 --branch v0.1.8 https://github.com/wabol/N1OS.git N1OS-v0.1.8
cd N1OS-v0.1.8
```

The first command should print nothing for a clean checkout. Check the commit and release key fingerprint against an independent trusted source. Stop if the checkout has changes, a command fails, either value differs or you cannot verify the source.

```sh
git status --porcelain
git rev-parse HEAD
awk '/^n1os-tools / {print $2, $3}' image/n1-tools.signers | ssh-keygen -lf -
```

| Check | v0.1.8 reference value |
| --- | --- |
| Source commit | `8815a3494aa981218a13e25a6b9efaed451b06ff` |
| Ed25519 release key fingerprint | `SHA256:Tjz0VV6fGGFqsH/v9DTl+WcidDdL2YsHU+gxe+V7jtQ` |

Once verified, run these commands in the same directory.

```sh
sudo bash image/install-tools --migrate
n1 version
n1 update --check
```

After setup, the first line still reads `N1OS v0.1.7` and the second reads `n1 tools 1.0.1`. The installer checks the four original scripts and stops on local edits or path conflicts. It saves the originals under `/usr/local/lib/n1-tools/legacy`. Rollback only covers subsequent tool upgrades and cannot undo this setup.

---

Maintainers can find the test, signing and release procedure in [RELEASING.md](RELEASING.md).
