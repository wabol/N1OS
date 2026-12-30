"""Boot a disposable snapshot and exercise the actual serial first-login path."""
import os
import secrets
import select
import subprocess
import sys
import time
from pathlib import Path

cmdline=next(s.split(' ',2)[2] for s in Path('boot.cmd').read_text().splitlines() if s.startswith('setenv bootargs '))
cmdline=cmdline.replace('console=ttyAML0,115200n8 console=tty0','console=ttyAMA0,115200')
qemu='qemu-system-aarch64 -machine virt,gic-version=2 -cpu cortex-a53 -smp 2 -m 1536 -accel tcg -display none -serial stdio -monitor none -no-reboot -nodefaults -kernel recovered/Image -initrd recovered/initrd'.split()
qemu+=['-append',cmdline,'-device','qemu-xhci,id=usb','-drive',f'file={sys.argv[1]},format=raw,if=none,id=stick,snapshot=on','-device','usb-storage,bus=usb.0,drive=stick,removable=on','-netdev','user,id=lan,restrict=on','-device','virtio-net-device,netdev=lan','-object','rng-random,id=rng,filename=/dev/urandom','-device','virtio-rng-device,rng=rng','-nic','none']
internal = sys.argv[2:] == ['emmc']
if internal:
    qemu[qemu.index('qemu-xhci,id=usb')] = 'sdhci-pci,id=sdhci'
    qemu[qemu.index('usb-storage,bus=usb.0,drive=stick,removable=on')] = 'sd-card,drive=stick'
p=subprocess.Popen(qemu,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
buf=b''
new=secrets.token_hex(12)+'Z!2'
def expect(marker,timeout=45):
    global buf
    end=time.monotonic()+timeout
    while marker not in buf:
        if time.monotonic()>=end or not select.select([p.stdout],[],[],max(0,end-time.monotonic()))[0]:
            raise RuntimeError(f'Timeout waiting for {marker!r}, tail {buf[-450:].replace(new.encode(),b"[redacted]")!r}')
        data=os.read(p.stdout.fileno(),8192)
        if not data: raise RuntimeError('QEMU stopped')
        buf+=data
    seen,buf=buf.split(marker,1)
    return seen
def send(s):
    p.stdin.write((s+'\n').encode())
    p.stdin.flush()
try:
    expect(b'n1os login:',240)
    send('n1os')
    expect(b'Password:')
    send('n1os')
    expect(b'Current password:')
    send('n1os')
    expect(b'New password:')
    send(new)
    expect(b'Retype new password:')
    send(new)
    expect(b'$ ')
    send("n1-status && ! systemctl is-active --quiet ssh && ! ss -lntH 'sport = :22' | grep -q . && printf 'OK-%s\\n' local")
    output=expect(b'OK-local')
    if internal:
        assert b'N1OS eMMC root verified' in output and b'/dev/mmcblk0p2' in output
    else:
        assert b'N1OS USB root verified' in output and b'/dev/sda2' in output
    expect(b'$ ')
    send("sudo -p 'Enter code: ' /usr/bin/id -u")
    expect(b'Enter code: ')
    # Wait for the actual prompt after the terminal echoes the command.
    expect(b'Enter code: ')
    send(new)
    expect(b'\r\n0\r\n')
    print('PASS first-login password change, local sudo and SSH off',flush=True)
    expect(b'$ ')
    if not internal:
        send("sudo -n /usr/local/sbin/n1-install-emmc --check || printf 'REJECT-%s\\n' board")
        assert b'Expected a Phicomm N1' in expect(b'REJECT-board')
        expect(b'$ ')
        print('PASS foreign board rejected',flush=True)
    send("sudo -n systemctl enable --now ssh.service && "
         "systemctl is-active --quiet ssh.service && "
         "test -s /etc/ssh/ssh_host_ed25519_key.pub && "
         "ss -lntH 'sport = :22' | grep -q . && printf 'OK-%s\\n' optin "
         "|| { passwd -S n1os; sudo -n systemctl --no-pager status ssh.service; }; "
         "printf 'DONE-%s\\n' optin")
    result=expect(b'DONE-optin',75)
    if b'OK-optin' not in result:
        raise RuntimeError(result[-1800:].replace(new.encode(),b'[redacted]'))
    print('PASS QEMU', 'MMC' if internal else 'USB', 'boot, mandatory password change, sudo, SSH off and explicit opt-in')
finally:
    p.terminate()
    p.wait(timeout=10)
