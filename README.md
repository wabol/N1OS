# N1OS · Debian 13 for Phicomm N1

English · [简体中文](README.zh-CN.md)

N1OS is a community Debian 13 ARM64 command-line system for the **Phicomm N1 (Amlogic S905D)**. It boots from a USB drive and uses wired Ethernet with DHCP. Use the USB drive for a trial, recovery or installation to internal eMMC. Booting the drive alone never starts installation.

> **Both USB and fresh eMMC installations start SSH with username and password `n1os`.** USB keeps the default password until you run `n1 passwd`. eMMC requires a password change at first login. Use an isolated network while the default password works. Anyone who can reach the box could use it to obtain administrator privileges. Avoid shared networks and never expose port 22 to the internet.

Both USB and eMMC include the `n1` maintenance tool. Run `n1` after login to open the bilingual menu. The image also includes `locales`, `whiptail` and `htop`. English (`en_US.UTF-8`) is the default, with Simplified Chinese (`zh_CN.UTF-8`) available.

## Download and boot

You need an N1 with USB boot already enabled, a spare USB drive of at least 4 GB, Ethernet and a computer with an SSH client. A display and keyboard are optional. This image does not unlock a stock box.

1. Open the [latest N1OS release](https://github.com/wabol/N1OS/releases/latest). Under **Assets**, download the image ending in `.img.xz`, `SHA256SUMS` and `packages.tsv` into the same folder. Skip the **Source code** archives.
2. In that folder run `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Both files must pass.
3. Open the `.img.xz` in [balenaEtcher](https://etcher.balena.io/). Check the USB drive's model and capacity before flashing. **Flashing erases the selected drive. Never select an internal disk or eMMC.** Wait for verification and eject the drive.
4. With power disconnected, plug the USB drive and Ethernet into the N1. Power on. If the old system starts, shut down, disconnect power and try the other USB port.

## First login without a display

1. Find the N1 in your router's DHCP client list (hostname `n1os`). Connect your computer to the same isolated network and replace `<IP>` with the address assigned to your box.

   ```sh
   ssh -t -o PubkeyAuthentication=no n1os@<IP>
   ```

2. Confirm the device and check the host fingerprint. If a display is available, compare with `n1 status` on the console. Investigate any unexpected host key change before continuing.
3. Enter `n1os` to log in from USB. Choose a time zone or press Enter for UTC. Run `n1 passwd` to change the USB password as soon as you log in.
4. Run `n1 status` and look for `N1OS USB root verified`. Use your current password for `sudo`. You can also log in locally with HDMI and a keyboard. Direct root login is disabled.

## Install to eMMC (optional)

> **Back up your data to another device first. Treat all existing eMMC partitions and data as lost after installation.** Never flash the USB image directly to eMMC. To keep the existing system, shut down and remove the USB drive without running the installer.

You do not need to partition the eMMC yourself. This installer supports 7456 MiB N1 eMMC with a recognized USB-first U-Boot environment and one to four primary MBR partitions (FAT, Linux or swap). It stops on stock Android, GPT, extended partitions, unknown boot configurations or a busy disk. Keep the USB drive for recovery.

1. Boot N1OS from USB and run `n1 emmc check` in the terminal. Enter your current password when prompted by `sudo`. This reads the partition layout and checks the installation files without writing to eMMC. Continue only after you see `PASS preflight`.
   - After checking the compressed files, the installer verifies the unpacked size and SHA-256 of each partition image. This can take several minutes. Interactive terminals show progress, elapsed time and speed for each step. A bar reaching 100% means only that the current transfer has finished.
2. Run `n1 emmc install` in the terminal. The installer repeats the checks. Review the target device and proposed changes. Type the highlighted phrase exactly, including the action, space and device name. When **OK** appears, press **Enter** to install. Press **Esc** to cancel before confirming. Keep power and USB connected until verification finishes.
   - You have 5 minutes to confirm. Use Backspace to edit or **Ctrl+U** to clear the line. Empty or incorrect entries let you retry without repeating preflight. Retries do not reset the timer. If it expires, run the installation command again.
   - **INSTALL** keeps the existing partition table and replaces both filesystems.
   - **REPARTITION** removes all old partition entries and creates a 511 MiB FAT32 partition starting at 68 MiB and a 6656 MiB ext4 partition starting at 800 MiB. The installer preserves the boot code, reserved areas and U-Boot environment, then verifies the new layout before writing the filesystems. A power failure during repartitioning may leave the device unbootable.
3. After `PASS eMMC installation verified`, run `sudo poweroff`. Wait for shutdown, disconnect power, remove the USB drive and reconnect power.
4. Keep the network isolated and check DHCP again. The eMMC installation generates a different host key even if the IP is reused. After confirming the device, use a separate host alias such as `ssh -t -o HostKeyAlias=n1-box1-emmc -o PubkeyAuthentication=no n1os@<IP>`. Use a unique alias per box.
5. The eMMC system starts in UTC with its own password and host keys. Log in with `n1os` / `n1os`, enter `n1os` again at `Current password:`, then set and confirm a new password. Reconnect with the new password if SSH closes. Choose a time zone and run `n1 status`. Look for `N1OS eMMC root verified`.

Debian kernel package upgrades do not yet refresh the FAT boot files automatically.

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

When booting from USB, menu item 9 (`n1 emmc check`) runs preflight checks only. To write to eMMC, exit the menu and follow the installation steps above.

### Updating n1 separately (v0.1.8 onwards)

N1OS v0.1.8 includes the updater and n1 tools 1.0.1. Stock v0.1.7 installations need [one-time setup](tools/README.md#stock-v017). The updater verifies downloads from the [GitHub tools channel](https://github.com/wabol/N1OS/releases/tag/n1-tools-stable) with the bundled release public key. Use menu items 10–12 or the following commands.

| Command | Purpose |
| --- | --- |
| `n1 version` | Show image and tool versions separately |
| `n1 update --check` | Download and verify the package without installing it |
| `n1 update` | Review the verified version change and type `UPDATE` to install |
| `n1 rollback` | Type `ROLLBACK` to restore the previous tools offline, one step only |

Only the menu, status, time zone and Wi-Fi tools on the running system change. Updates leave networking running and do not modify the installer image. Keep applying Debian security updates via APT.

### Onboard Wi-Fi (eMMC, v0.1.7 and later)

Boot from eMMC, keep Ethernet connected and run `n1 wifi` or select item 9 in `n1`. USB boot keeps the existing storage protection because the radio and eMMC share a controller driver.

1. Run `n1 wifi scan` to see frequencies, signal levels and network names.
2. Run `n1 wifi connect` for the default automatic mode. Enter the network name and passphrase (8–63 printable ASCII characters). Password input is hidden. A successful connection replaces the single saved profile. The device stores the network key locally in a file readable and writable only by root.
3. Run `n1 wifi status` to check signal, link rate, IPv4 address and default routes. Confirm the wireless address on your router and test access from another computer. Changing networks or disconnecting Wi-Fi can interrupt wireless SSH sessions.

N1OS supports WPA2 Personal and WPA2/WPA3 transition networks that offer WPA2 access. It connects using WPA2 and can negotiate PSK-SHA256 and protected management frames. WPA3-only networks are currently unsupported.

| Band mode | New connection | Change saved network |
|---|---|---|
| Automatic (default) | `n1 wifi connect` | `n1 wifi mode auto` |
| 2.4 GHz only | `n1 wifi connect24` | `n1 wifi mode 24` |
| 5 GHz only | `n1 wifi connect5` | `n1 wifi mode 5` |

When both bands share the same network name and passphrase, automatic mode prefers 5 GHz during network selection and tries 2.4 GHz if no suitable 5 GHz access point is available. A working 2.4 GHz connection may stay on that band until the next network selection. Fixed modes do not switch bands. Wi-Fi menu item 9 changes the saved mode without asking for the wireless password again. Changing modes briefly disconnects Wi-Fi.

After a successful connection, Wi-Fi reconnects automatically on boot. The default IPv4 route prefers Ethernet. Use `n1 wifi disconnect` to disconnect and disable automatic connection, `n1 wifi reconnect` to resume, or `n1 wifi forget` to disconnect and delete the profile.

## Time zone

The first interactive login on each system offers the following choices. Press Enter after your selection.

| Key | Time zone |
| --- | --- |
| Enter or 1 | UTC (default) |
| 2 | Beijing (`Asia/Shanghai`) |
| 3 | US Pacific (`America/Los_Angeles`, automatic daylight saving) |
| 4 | Search by city or time zone, e.g. `Tokyo` or `Europe/Paris` |
| q | Skip and ask again at the next login |

If the zone changes, enter your current password when prompted by `sudo`. After saving, use `n1 timezone` to reopen the menu and `n1 status` to check the result. Remote commands and file transfers skip the menu.

## Build

On an ARM64 machine with Docker, run `bash build.sh` from a fresh checkout. Find the compressed 3 GiB disk image and checksums in `dist/dev/`. The build uses Debian packages and a [pinned N1 U-Boot binary](https://github.com/ophub/u-boot/tree/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload). It requires no personal SSH key.

GitHub Actions builds the image, rehearses installation on temporary files and uses QEMU to test USB and eMMC boot, SSH login, password policies, time zone selection and the maintenance menu. Pushing a version tag such as `v0.1.8` publishes the verified image, checksums and package list to Releases.

Branch pushes and pull requests skip the image build when all changes are limited to `.md` files, `docs/` or `.gitignore`. Version tags and [manual builds](https://github.com/wabol/N1OS/actions/workflows/image.yml) still run the full workflow.
