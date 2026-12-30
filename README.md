# N1OS · Debian 13 for Phicomm N1

English · [简体中文](README.zh-CN.md)

N1OS is a community Debian 13 ARM64 command-line system for the **Phicomm N1 (Amlogic S905D)**. It boots from a USB drive and uses wired Ethernet with DHCP. Use the USB drive for a trial, recovery or installation to internal eMMC. Booting the drive alone never starts installation.

## Download and boot

You need an N1 with USB boot already enabled, a spare USB drive of at least 4 GB, Ethernet, an HDMI display and a USB keyboard. This image does not unlock a stock box.

1. Open [Releases](https://github.com/wabol/N1OS/releases) in this repository. Under the latest version, download the `.img.xz` file, `SHA256SUMS` and `packages.tsv` into one folder. Skip the source archives. Before the first release, sign in to GitHub, open a successful [main build](https://github.com/wabol/N1OS/actions/workflows/image.yml?query=branch%3Amain), download **n1os-usb** under Artifacts and unzip it. You can also build locally.
2. In that folder run `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Both files must pass.
3. Open the `.img.xz` in [balenaEtcher](https://etcher.balena.io/). Check the USB drive's model and capacity before flashing. **Flashing erases the selected drive. Never select an internal disk or eMMC.** Wait for verification and eject the drive.
4. With the N1 unplugged, connect the drive, keyboard, HDMI and Ethernet. Power on. If the old system starts, shut down, disconnect power and try the other USB port.

## First login

At the local console, use **username `n1os` and password `n1os`**. Enter the current password again when prompted, then choose and confirm a new password. Use the new password for `sudo`. The root account is locked.

Run `n1-status`. Check for `N1OS USB root verified` and the Ethernet IP. SSH is off by default. To enable it after changing your password, run `sudo systemctl enable --now ssh`, then `n1-status` to see the host fingerprint. Connect with `ssh n1os@<IP>` and compare the fingerprint before accepting.

## Install to eMMC

> **Back up your data to another device first. Installation erases the old system and all user data on both eMMC partitions.** Never flash the USB image directly to eMMC. To keep the existing system, shut down and remove the USB drive without running the installer.

This version supports the 7456 MiB N1 with an existing MBR layout of 511 MiB FAT at 68 MiB and 6656 MiB ext4 at 800 MiB. It preserves the partition table, reserved areas and bootloader. Stock Android and other layouts are unsupported. Keep the USB for recovery.

1. From N1OS on USB, run `sudo n1-install-emmc --check`. This checks the device and installation files without writing to eMMC. If the check fails, stop.
2. Run `sudo n1-install-emmc`. Verify the displayed device and type the exact `INSTALL mmcblk…` phrase shown. Press Enter without typing to cancel. Keep power and USB connected until both partitions pass readback verification.
3. After `PASS eMMC installation verified`, run `sudo poweroff`. Wait for shutdown, disconnect power, remove the USB drive and reconnect power.
4. Log in locally again with `n1os` / `n1os` and change the password. This is a clean installation. USB passwords, SSH keys and settings are not copied. SSH starts disabled. Run `n1-status` and look for `N1OS eMMC root verified`.

Debian kernel package upgrades do not yet refresh the FAT boot files automatically.

## Build

On an ARM64 machine with Docker, run `bash build.sh` from a fresh checkout. Find the compressed 3 GiB disk image and checksums in `dist/dev/`. The build uses Debian packages and a [pinned N1 U-Boot binary](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload). It requires no personal SSH key.

GitHub Actions builds and tests pull requests, pushes to `main` or `master`, and manual runs. Download the **n1os-usb** artifact from a successful run. Pushing a version tag such as `v0.1.6` publishes the verified files to Releases. The build rehearses installation on disposable files. QEMU boots both roots and tests first login, sudo and SSH. Physical N1 boot still depends on the bootloader and USB port.
