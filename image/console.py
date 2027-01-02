"""Test a real first SSH login in a disposable, network-isolated VM."""
import pexpect
import secrets
import subprocess
import sys
import time
from pathlib import Path

cmdline=next(s.split(' ',2)[2] for s in Path('boot.cmd').read_text().splitlines() if s.startswith('setenv bootargs '))
cmdline=cmdline.replace('console=ttyAML0,115200n8 console=tty0','console=ttyAMA0,115200')
qemu='qemu-system-aarch64 -machine virt,gic-version=2 -cpu cortex-a53 -smp 2 -m 1536 -accel tcg -display none -serial stdio -monitor none -no-reboot -nodefaults -kernel recovered/Image -initrd recovered/initrd'.split()
qemu+=['-append',cmdline,'-device','qemu-xhci,id=usb','-drive',f'file={sys.argv[1]},format=raw,if=none,id=stick,snapshot=on','-device','usb-storage,bus=usb.0,drive=stick,removable=on','-netdev','user,id=lan,restrict=on,hostfwd=tcp:127.0.0.1:2222-:22','-device','virtio-net-device,netdev=lan','-object','rng-random,id=rng,filename=/dev/urandom','-device','virtio-rng-device,rng=rng','-nic','none']
internal = sys.argv[2:] == ['emmc']
if internal:
    qemu[qemu.index('qemu-xhci,id=usb')] = 'sdhci-pci,id=sdhci'
    qemu[qemu.index('usb-storage,bus=usb.0,drive=stick,removable=on')] = 'sd-card,drive=stick'
medium = 'MMC' if internal else 'USB'
initial = 'n1os'
new = secrets.token_hex(14) + 'Z!2'
# Each VM gets its own host key database inside the disposable build directory.
known = str(Path('vm_known_hosts').resolve())
args = ['-F', '/dev/null', '-tt', '-p', '2222',
        '-o', 'UserKnownHostsFile=' + known, '-o', 'GlobalKnownHostsFile=/dev/null',
        '-o', 'HostKeyAlgorithms=ssh-ed25519', '-o', 'ConnectTimeout=6',
        '-o', 'NumberOfPasswordPrompts=1', '-o', 'PreferredAuthentications=password']

def connect(first=False):
    policy = 'accept-new' if first else 'yes'
    return pexpect.spawn('/usr/bin/ssh', args + ['-o', 'StrictHostKeyChecking=' + policy,
                         'n1os@127.0.0.1'], echo=False, encoding='utf-8', timeout=75)

def wait_for_login():
    deadline = time.monotonic() + 240
    while time.monotonic() < deadline and vm.poll() is None:
        client = connect(first=True)
        if client.expect_exact(["'s password:", pexpect.EOF, pexpect.TIMEOUT], timeout=18) == 0:
            return client
        client.close(force=True)
        time.sleep(2)
    raise RuntimeError('SSH password prompt unavailable on ' + medium)

# Never log authentication exchanges or generated credentials, including on timeout.
def receive(marker):
    result = client.expect_exact([marker, pexpect.EOF, pexpect.TIMEOUT])
    if result:
        raise RuntimeError(f'{medium} SSH failed at {marker!r} (event {result})')
    return client.before

def send(text):
    client.sendline(text)

with open('vm-serial.log', 'wb') as log:
    vm = subprocess.Popen(qemu, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
client = None
try:
    client = wait_for_login()
    print('PASS', medium, 'SSH ready without console login', flush=True)
    send(initial)
    password = initial
    if internal:
        receive('Current password:')
        send(initial)
        receive('New password:')
        send(new)
        receive('Retype new password:')
        send(new)
        if client.expect_exact(['password updated successfully', '$ ', pexpect.EOF, pexpect.TIMEOUT]) == 3:
            raise RuntimeError('password change stalled')
        client.close(force=True)
        client = connect()
        receive("'s password:")
        send(initial)
        receive('Permission denied')
        client.close(force=True)
        client = connect()
        receive("'s password:")
        password = new
        send(password)
        print('PASS MMC forced SSH password change and old password rejection', flush=True)
    else:
        receive('USB: SSH enabled.')
        print('PASS USB direct login without mandatory password change', flush=True)

    menu = 'Time zone [1-4, q] (Enter = UTC): '
    first = receive(menu)
    assert all(z in first for z in ('Etc/UTC', 'Asia/Shanghai', 'America/Los_Angeles', 'Other'))
    send('9')
    receive('Invalid choice')
    receive(menu)
    if internal:
        send('2')
        receive('Time zone - password for n1os: ')
        send(password)
        expected = 'Asia/Shanghai'
    else:
        send('')
        expected = 'Etc/UTC'
    receive('Time zone saved')
    assert expected in receive('$ ')
    client.close(force=True)
    client = connect()
    receive("'s password:")
    send(password)
    assert menu not in receive('$ ')
    send("timedatectl show -p Timezone --value")
    assert expected in receive('$ ')
    print('PASS', medium, 'one-time time zone menu, reconnect and', expected, flush=True)
    # No client locale is forwarded with -F /dev/null. Check the image defaults.
    send('test "$LANG" = en_US.UTF-8 && test -z "$LC_ALL" && '
         'test "$(locale charmap)" = UTF-8 && '
         'test "$(LC_ALL=zh_CN.UTF-8 locale charmap)" = UTF-8 && '
         'perl -e 1 && whiptail --version && htop --version && '
         "printf 'PASS-%s\\n' locale; printf 'DONE-%s\\n' locale")
    output = receive('DONE-locale')
    assert 'PASS-locale' in output and 'perl: warning:' not in output, 'Locale or tool check failed on ' + medium
    receive('$ ')
    print('PASS', medium, 'English login, Chinese UTF-8, Perl, whiptail and htop', flush=True)
    send('n1 help')
    help_text = receive('$ ')
    assert 'n1 status' in help_text and 'n1 timezone' in help_text
    assert 'n1 update --check' in help_text and 'n1 rollback' in help_text
    send('n1 version')
    assert 'n1 tools ' in receive('$ ')
    assert ('n1 wifi scan' in help_text) == internal
    assert ('connect5' in help_text) == internal
    assert ('connect24' in help_text) == internal
    assert ('n1 wifi mode auto|24|5' in help_text) == internal
    send("n1 wifi status || printf 'NO-%s\\n' radio")
    assert 'NO-radio' in receive('$ ')
    assert ('n1 emmc check' in help_text) == (not internal)
    assert ('n1 emmc install' in help_text) == (not internal)
    send('n1')
    receive('Select /')
    send('3')
    assert 'N1ROOT' in receive('Enter = menu')
    send('q')
    receive('$ ')
    send("n1 network && n1 services && printf 'OK-%s\\n' maintenance")
    receive('OK-maintenance')
    receive('$ ')
    print('PASS', medium, 'maintenance menu, USB-only actions and diagnostics', flush=True)
    send("n1 status && systemctl is-active --quiet ssh.service && "
         "test -s /etc/ssh/ssh_host_ed25519_key.pub && printf 'OK-%s\\n' status")
    output = receive('OK-status')
    if internal:
        assert 'N1OS eMMC root verified' in output and '/dev/mmcblk0p2' in output
    else:
        assert 'N1OS USB root verified' in output and '/dev/sda2' in output
    fingerprint = subprocess.check_output(['ssh-keygen', '-lf', known], text=True).split()[1]
    assert fingerprint in output
    receive('$ ')
    send("sudo -k; sudo -p 'sudo-%p> ' /usr/bin/id -u")
    receive('sudo-n1os> ')
    send(password)
    receive('\r\n0\r\n')
    receive('$ ')
    send('n1 timezone')
    receive(menu)
    send('3')
    receive('Time zone saved')
    assert 'America/Los_Angeles' in receive('$ ')
    send('n1-timezone')
    receive(menu)
    send('4')
    receive('Enter = back): ')
    send('NotARealZone')
    receive('No match')
    receive('Enter = back): ')
    send('Tokyo')
    receive('Time zone saved')
    assert 'Asia/Tokyo' in receive('$ ')
    print('PASS', medium, 'Pacific time, invalid zone retry and city search', flush=True)
    send("sudo -n /usr/sbin/sshd -T | grep -E '^(permitrootlogin|usepam|passwordauthentication|allowusers) '; printf 'DONE-%s\\n' policy")
    settings = receive('DONE-policy').splitlines()
    assert all(line in settings for line in ('permitrootlogin no', 'usepam yes', 'passwordauthentication yes', 'allowusers n1os'))
    receive('$ ')
    if not internal:
        send("n1 emmc check || printf 'REJECT-%s\\n' board")
        assert 'Expected a Phicomm N1' in receive('REJECT-board')
        print('PASS foreign board rejected', flush=True)
    print('PASS QEMU', medium, 'boot, SSH host fingerprint, sudo and root login policy', flush=True)
finally:
    if client is not None:
        client.close(force=True)
    vm.terminate()
    vm.wait(timeout=10)
