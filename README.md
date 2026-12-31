# N1OS · Debian 13 for Phicomm N1

English · [简体中文](README.zh-CN.md)

N1OS is a community Debian 13 ARM64 command-line system for the **Phicomm N1 (Amlogic S905D)**. It boots from a USB drive and uses wired Ethernet with DHCP. Use the USB drive for a trial, recovery or installation to internal eMMC. Booting the drive alone never starts installation.

> **Both USB and fresh eMMC installations start SSH with username and password `n1os`.** USB keeps the default password until you run `passwd`. eMMC requires a password change at first login. Use an isolated network while the default password works. Anyone who can reach the box could use it to obtain administrator privileges. Avoid shared networks and never expose port 22 to the internet.

Both USB and eMMC include `locales`, `whiptail` and `htop`. English (`en_US.UTF-8`) is the default. Simplified Chinese (`zh_CN.UTF-8`) is also generated. Run `htop` to monitor the system or `locale -a` to list available locales.

## Download and boot

You need an N1 with USB boot already enabled, a spare USB drive of at least 4 GB, Ethernet and a computer with an SSH client. A display and keyboard are optional. This image does not unlock a stock box.

1. Open [Releases](https://github.com/wabol/N1OS/releases) in this repository. Under the latest version, download the `.img.xz` file, `SHA256SUMS` and `packages.tsv` into one folder. Skip the source archives. Before the first release, sign in to GitHub, open a successful [main build](https://github.com/wabol/N1OS/actions/workflows/image.yml?query=branch%3Amain), download **n1os-usb** under Artifacts and unzip it. You can also build locally.
2. In that folder run `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Both files must pass.
3. Open the `.img.xz` in [balenaEtcher](https://etcher.balena.io/). Check the USB drive's model and capacity before flashing. **Flashing erases the selected drive. Never select an internal disk or eMMC.** Wait for verification and eject the drive.
4. With power disconnected, plug the USB drive and Ethernet into the N1. Power on. If the old system starts, shut down, disconnect power and try the other USB port.

## First login without a display

1. Find the N1 in your router's DHCP client list (hostname `n1os`). Connect your computer to the same isolated network and replace `<IP>` with the address assigned to your box.

   ```sh
   ssh -t -o PubkeyAuthentication=no n1os@<IP>
   ```

2. Confirm the device and check the host fingerprint. If a display is available, compare with `n1-status` on the console. Investigate any unexpected host key change before continuing.
3. Enter `n1os` to log in from USB. Choose a time zone or press Enter for UTC. You can change the USB password with `passwd`.
4. Run `n1-status` and look for `N1OS USB root verified`. Use your current password for `sudo`. You can also log in locally with HDMI and a keyboard. Direct root login is disabled.

## Maintenance

Run `n1` as your regular user to open the bilingual menu. Enter a number or press `q` to quit. Run `n1 help` for the commands available on this boot medium.

| Command | Purpose |
| --- | --- |
| `n1 status` | Show version, boot device, time zone, network and SSH fingerprint |
| `n1 network` | Show addresses, routes and DNS |
| `n1 storage` | List disks and partitions and show free space on the root filesystem |
| `n1 services` | List failed services |
| `n1 logs` | Use sudo to show the last 40 warnings or more severe messages from this boot |
| `n1 top` | Monitor resources in htop, press q to quit |
| `n1 timezone` | Choose a time zone |
| `n1 passwd` | Change your password |

USB also provides `n1 emmc check` and `n1 emmc install`. Menu item 9 runs preflight only. **Installation erases the internal drive** and requires the explicit install command and the installer's confirmation phrase. The original `n1-status`, `n1-timezone` and `sudo n1-install-emmc` commands remain available.

### Add the menu to an existing N1OS system

From an N1OS checkout on your computer, replace `<IP>` with your box's address and copy the three scripts.

```sh
scp image/n1 image/n1-status image/n1-timezone n1os@<IP>:
```

Log in to the N1 as `n1os` and run the following commands. This updates the maintenance scripts on the running system only. It preserves your password, time zone and existing installer.

```sh
sudo install -m 755 ~/n1 ~/n1-status ~/n1-timezone /usr/local/bin/
n1 help
```

The menu runs on demand and adds no background service.

## Time zone

The first interactive login on each system offers the following choices. Press Enter after your selection.

| Key | Time zone |
| --- | --- |
| Enter or 1 | UTC (default) |
| 2 | Beijing (`Asia/Shanghai`) |
| 3 | US Pacific (`America/Los_Angeles`, automatic daylight saving) |
| 4 | Search by city or time zone, e.g. `Tokyo` or `Europe/Paris` |
| q | Skip and ask again at the next login |

If the zone changes, enter your current password when prompted by `sudo`. After saving, use `n1-timezone` to reopen the menu and `n1-status` to check the result. Remote commands and file transfers skip the menu.

## Install to eMMC

> **Back up your data to another device first. Treat all existing eMMC partitions and data as lost after installation.** Never flash the USB image directly to eMMC. To keep the existing system, shut down and remove the USB drive without running the installer.

You do not need to partition the eMMC yourself. This installer supports 7456 MiB N1 eMMC with a recognized USB-first U-Boot environment and one to four primary MBR partitions (FAT, Linux or swap). It stops on stock Android, GPT, extended partitions, unknown boot configurations or a busy disk. Keep the USB drive for recovery.

1. Boot N1OS from USB and run `sudo n1-install-emmc --check`. This reads the current layout and checks the installation files without writing to eMMC. Stop if it fails.
   - After checking the compressed files, the installer verifies the unpacked size and SHA-256 of each partition image. This can take several minutes. Interactive terminals show progress, elapsed time and speed for each step. A bar reaching 100% means only that the current transfer has finished.
2. Run `sudo n1-install-emmc` and check the device name and proposed changes. Type the exact phrase displayed on its own line. When **OK** appears, press **Enter** to install. Press **Esc** to cancel before confirming. Keep power and USB connected until verification finishes.
   - You have 5 minutes to confirm. Use Backspace to edit or **Ctrl+U** to clear the line. Empty or incorrect entries let you retry without repeating preflight. Retries do not reset the timer. If it expires, run the installation command again.
   - **INSTALL** keeps the existing partition table and replaces both filesystems.
   - **REPARTITION** removes all old partition entries and creates a 511 MiB FAT32 partition starting at 68 MiB and a 6656 MiB ext4 partition starting at 800 MiB. The installer preserves the boot code, reserved areas and U-Boot environment, then verifies the new layout before writing the filesystems. A power failure during repartitioning may leave the device unbootable.
3. After `PASS eMMC installation verified`, run `sudo poweroff`. Wait for shutdown, disconnect power, remove the USB drive and reconnect power.
4. Keep the network isolated and check DHCP again. The eMMC installation generates a different host key even if the IP is reused. After confirming the device, use a separate host alias such as `ssh -t -o HostKeyAlias=n1-box1-emmc -o PubkeyAuthentication=no n1os@<IP>`. Use a unique alias per box.
5. The eMMC system starts in UTC with its own password and host keys. Log in with `n1os` / `n1os`, enter `n1os` again at `Current password:`, then set and confirm a new password. Reconnect with the new password if SSH closes. Choose a time zone and run `n1-status`. Look for `N1OS eMMC root verified`.

Debian kernel package upgrades do not yet refresh the FAT boot files automatically.

## Build

On an ARM64 machine with Docker, run `bash build.sh` from a fresh checkout. Find the compressed 3 GiB disk image and checksums in `dist/dev/`. The build uses Debian packages and a [pinned N1 U-Boot binary](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload). It requires no personal SSH key.

GitHub Actions builds and tests pull requests, pushes to `main` or `master`, and manual runs. Download the **n1os-usb** artifact from a successful run. Pushing a version tag such as `v0.1.6` publishes the verified files to Releases. The build rehearses installation on disposable files. QEMU tests direct USB login, mandatory eMMC password change, rejection of the old eMMC password, time zone selection, reconnection and sudo. Physical N1 boot still depends on the bootloader and USB port.
