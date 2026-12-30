echo N1OS USB secondary loader
if fatload usb 0 0x1000000 u-boot.ext; then if test "${filesize}" = "ab933" || test "${filesize}" = "AB933"; then go 0x1000000; fi; fi
echo N1OS secondary loader failed
