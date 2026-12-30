# N1OS · Debian 13 for Phicomm N1

English · [简体中文](README.zh-CN.md)

N1OS is a community Debian 13 ARM64 command-line system for the **Phicomm N1 (Amlogic S905D)**. It boots from a USB drive and uses wired Ethernet with DHCP. The public image disables the internal MMC driver and does not install to eMMC.

## Download and boot

You need an N1 with USB boot already enabled, a spare USB drive of at least 4 GB, Ethernet, an HDMI display and a USB keyboard. This image does not unlock a stock box.

1. Open **Releases** in this repository. Under the latest version, download the `.img.xz` file, `SHA256SUMS` and `packages.tsv` into one folder. Skip the source archives. If there is no release yet, use the build instructions below.
2. In that folder run `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Both files must pass.
3. Open the `.img.xz` in [balenaEtcher](https://etcher.balena.io/). Check the USB drive's model and capacity before flashing. **Flashing erases the selected drive. Never select an internal disk or eMMC.** Wait for verification and eject the drive.
4. With the N1 unplugged, connect the drive, keyboard, HDMI and Ethernet. Power on. If the old system starts, shut down, disconnect power and try the other USB port.

## First login

At the local console, use **username `n1os` and password `n1os`**. Enter the current password again when prompted, then choose and confirm a new password. Use the new password for `sudo`. The root account is locked.

Run `n1-status`. Check for `N1OS USB root verified` and the Ethernet IP. SSH is off by default. To enable it after changing your password, run `sudo systemctl enable --now ssh`, then `n1-status` to see the host fingerprint. Connect with `ssh n1os@<IP>` and compare the fingerprint before accepting.

To return to the internal system, run `sudo poweroff`, wait for shutdown, unplug power and remove the USB drive. The public image does not automatically copy kernel upgrades to the FAT boot partition.

## Build

On an ARM64 machine with Docker, run `bash build.sh` from a fresh checkout. Find the compressed 3 GiB disk image and checksums in `dist/dev/`. The build uses Debian packages and a [pinned N1 U-Boot binary](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload). It requires no personal SSH key.

GitHub Actions builds and tests pull requests, pushes to `main` or `master`, and manual runs. Download the **n1os-usb** artifact from a successful run. Pushing a version tag such as `v0.1.6` publishes the verified files to Releases. QEMU checks the USB root and login flow. Physical N1 boot still depends on the bootloader and USB port.
