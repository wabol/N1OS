"""Exercise only the installed confirmation UI, never a block device."""
import os
import termios

import pexpect

INSTALL = 'INSTALL mmcblk1'
REPARTITION = 'REPARTITION mmcblk0'


def prompt(phrase=INSTALL, seconds=300, term='xterm-256color'):
    child = pexpect.spawn('chroot', ['/rootfs', '/usr/bin/perl',
                          '/usr/local/lib/n1-install/confirm.pl', phrase, str(seconds)],
                          encoding='utf-8', timeout=5, env=dict(os.environ, TERM=term))
    display = phrase if term == 'dumb' else f'\033[1;33m{phrase}\033[0m'
    child.expect_exact(f'\r\n{display}\r\n')
    child.expect_exact('Esc  Cancel')
    child.expect_exact(' > ')
    assert not child.getecho()
    return child


def finish(child, message, code):
    child.expect_exact(message)
    child.expect(pexpect.EOF)
    flags = termios.tcgetattr(child.child_fd)[3]
    assert all(flags & flag for flag in (termios.ECHO, termios.ICANON, termios.ISIG))
    child.close()
    assert child.exitstatus == code


p = prompt()
for bad in ('', 'INSTALL mmcblk0', 'INSTALL mmcblk1 ', REPARTITION):
    p.send(bad + '\r')
    p.expect_exact('Try again')
    p.expect_exact(' > ')
p.send('\x1b[D\x1b[A')
p.send('typo\x15INSTALL mmcblk2\x7f1')
p.expect_exact('OK - Enter')
p.send('\r')
finish(p, 'Confirmed', 0)

p = prompt(REPARTITION, term='dumb')
p.send(INSTALL + '\r')
p.expect_exact('Try again')
p.send(REPARTITION + '\r')
finish(p, 'Confirmed', 0)

p = prompt()
p.send(INSTALL)
p.expect_exact('OK - Enter')
p.send('\x1b')
finish(p, 'Cancelled', 1)

p = prompt()
p.send('\x1b[200~' + INSTALL + '\r\n\x1b[201~')
p.expect_exact('OK - Enter')
p.send('\x1b')
finish(p, 'Cancelled', 1)

p = prompt(seconds=2)
p.send('bad\r')
p.expect_exact('Try again')
p.send(INSTALL)
p.expect_exact('OK - Enter')
finish(p, 'Timed out', 1)
print('PASS confirmation, retries, editing, arrow keys, paste, Esc, timeout and terminal restoration')
