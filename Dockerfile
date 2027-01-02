FROM debian:trixie-slim AS root
ARG REFRESH
ENV DEBIAN_FRONTEND=noninteractive
# Debian slim filters out message catalogs. Keep Simplified Chinese when available.
RUN echo 'path-include /usr/share/locale/zh_CN/*' > /etc/dpkg/dpkg.cfg.d/zz-n1os-locales
RUN test "$(dpkg --print-architecture)" = arm64 && echo "$REFRESH" && \
    mkdir -p /etc/initramfs-tools/conf.d && echo 'FSTYPE=ext4' > /etc/initramfs-tools/conf.d/rootfs && \
    sed -i 's/^Components: main$/Components: main non-free-firmware/' /etc/apt/sources.list.d/debian.sources && \
    apt-get -o Acquire::Retries=4 update && apt-get -y full-upgrade && \
    apt-get -o Acquire::Retries=4 install -y --no-install-recommends \
      linux-image-arm64 systemd-sysv systemd-resolved systemd-timesyncd dbus libpam-systemd \
      initramfs-tools busybox kmod udev iproute2 iputils-ping ethtool procps usbutils \
      openssh-server sudo ca-certificates curl pv dosfstools e2fsprogs less nano wireless-regdb \
      locales whiptail htop firmware-brcm80211 iw wpasupplicant && \
    printf '%s\n' 'en_US.UTF-8 UTF-8' 'zh_CN.UTF-8 UTF-8' > /etc/locale.gen && \
    locale-gen && update-locale LANG=en_US.UTF-8 && \
    rm -f /etc/ssh/ssh_host_* /usr/sbin/policy-rc.d /etc/apt/apt.conf.d/docker-* && \
    rm -rf /var/lib/apt/lists/* /var/log/* /var/cache/apt/archives/*.deb && \
    useradd -m -G sudo -s /bin/bash n1os && echo 'n1os:n1os' | chpasswd && \
    chage -d 0 n1os && passwd -l root && truncate -s 0 /etc/machine-id

# Keep the USB initrd separate. Only the internal installation needs MMC at boot.
RUN cp /boot/initrd.img-* /usb.initrd && \
    printf '%s\n' fixed gpio-regulator pwm-meson pwm-regulator meson-gx-mmc ext4 meson-drm meson-dw-hdmi leds-gpio >> /etc/initramfs-tools/modules && \
    update-initramfs -u -k all

FROM debian:trixie-slim
RUN apt-get -o Acquire::Retries=4 update && apt-get install -y --no-install-recommends \
    ca-certificates curl pv dosfstools fdisk mtools e2fsprogs u-boot-tools python3 python3-pexpect openssh-client xz-utils qemu-system-arm \
    device-tree-compiler initramfs-tools-core systemd && \
    rm -rf /var/lib/apt/lists/*
RUN curl -fLsS --retry 3 --max-time 90 -o /u-boot.ext \
    https://raw.githubusercontent.com/ophub/u-boot/2b5c9f1307ba0dc281edcfbaeff89327e952d0eb/u-boot/amlogic/overload/u-boot-n1.bin && \
    echo '5094d8144688c5fc20424497afb11b04187c9efdf8adf95cd2a9fbbd951b8cfc  /u-boot.ext' | sha256sum -c -
COPY --from=root / /rootfs/
COPY image/ /image/
ENTRYPOINT ["/bin/bash", "/image/build"]
