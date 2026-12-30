echo N1OS USB
setenv bootargs root=UUID=@ROOT@ rootfstype=ext4 rootwait rw console=ttyAML0,115200n8 console=tty0 net.ifnames=0 noresume systemd.gpt_auto=no fsck.repair=no panic=0 n1os.source=usb modprobe.blacklist=meson_gx_mmc
if fatload usb 0:1 ${kernel_addr_r} Image; then
  if fatload usb 0:1 ${ramdisk_addr_r} uInitrd; then
    if fatload usb 0:1 ${fdt_addr_r} n1.dtb; then
      if fdt addr ${fdt_addr_r}; then
        booti ${kernel_addr_r} ${ramdisk_addr_r} ${fdt_addr_r}
      fi
    fi
  fi
fi
echo N1OS USB handoff failed
