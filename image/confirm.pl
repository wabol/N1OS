# USB installer only. This prompt never opens the device.
use strict;
use warnings;
use POSIX qw(:termios_h);

my ($phrase, $seconds) = @ARGV;
die "Invalid confirmation request\n" unless -t STDIN && -t STDOUT
    && $seconds =~ /\A[1-9][0-9]*\z/
    && $phrase =~ /\A(?:INSTALL|REPARTITION) (mmcblk[0-9])\z/;
my $disk = $1;
my $ansi = ($ENV{TERM} || 'dumb') ne 'dumb';
my ($bold, $reset) = $ansi ? ("\e[1;33m", "\e[0m") : ('', '');
$| = 1;

# Discard type-ahead from preflight. Restore the terminal even on interruption.
my $saved = POSIX::Termios->new;
my $edit = POSIX::Termios->new;
$saved->getattr(0) or die "Cannot read terminal settings\n";
$edit->getattr(0) or die "Cannot read terminal settings\n";
$edit->setlflag($edit->getlflag & ~(ICANON | ECHO | ECHONL | ISIG));
$edit->setcc(VMIN, 1);
$edit->setcc(VTIME, 0);
my $active;
END {
    if ($active) {
        $saved->setattr(0, TCSAFLUSH) or $? = 1;
        print "\e[?2004l" if $ansi;
        print "\n";
    }
}
$SIG{$_} = sub { exit 1 } for qw(INT HUP TERM QUIT);
$active = 1;
$edit->setattr(0, TCSAFLUSH) or die "Cannot enter confirmation mode\n";

print "\e[?2004h" if $ansi;  # Bracketed paste: pasted newlines cannot submit.
print "\nPreflight passed / 预检通过，尚未写入 eMMC\n";
print "Erase all data on /dev/$disk / 将清空 /dev/$disk 上的所有数据\n";
print "Type the line below / 请完整输入下方确认语句\n\n";
print "$bold$phrase$reset\n\n";
print "Enter  Confirm / 确认安装    Esc  Cancel / 取消    Ctrl+U  Clear / 清空\n";
my $clear = $ansi ? "\r\e[2K" : "\r" . (' ' x 78) . "\r";
my $deadline = time + $seconds;
my $input = '';
my $stdin = '';
vec($stdin, 0, 1) = 1;
my $pasting = 0;

sub read_key {
    my ($wait) = @_;
    my $readable = $stdin;
    my $ready = select($readable, undef, undef, $wait);
    die "Terminal error\n" if $ready < 0;
    return '' unless $ready;
    sysread(STDIN, my $key, 1) or exit 1;
    return $key;
}

while (1) {
    my $left = $deadline - time;
    if ($left <= 0) {
        print "\nTimed out / 确认超时，请重新运行 sudo n1-install-emmc";
        exit 1;
    }
    my $status = $input eq $phrase ? 'OK - Enter 确认  '
               : index($phrase, $input) == 0 ? 'Type / 输入      ' : 'Mismatch / 不匹配';
    printf "%s[剩余 / Left %02d:%02d] %s > %s", $clear, int($left / 60), $left % 60, $status, $input;
    my $key = read_key(1);
    next if $key eq '' || time >= $deadline;
    # Arrow and function keys begin with Esc too. Consume their CSI/SS3 codes.
    if ($key eq "\e") {
        my $seq = read_key(0.1);
        if ($seq eq '[' || $seq eq 'O') {
            while (length($seq) < 16) {
                my $byte = read_key(0.1);
                last if $byte eq '';
                $seq .= $byte;
                last if $byte =~ /[\x40-\x7e]/;
            }
            $pasting = 1 if $seq eq '[200~';
            $pasting = 0 if $seq eq '[201~';
            next;
        }
    }
    if ($key eq "\e" || $key eq "\x03" || $key eq "\x04") {
        print "\nCancelled / 已取消安装";
        exit 1;
    } elsif ($key eq "\n" || $key eq "\r") {
        next if $pasting;
        if ($input eq $phrase) {
            print "\nConfirmed / 已确认安装，请勿断电或拔盘";
            exit 0;
        }
        print "\nNo match. Try again / 输入不匹配，请重新输入\n$bold$phrase$reset\n";
        $input = '';
    } elsif ($key eq "\x7f" || $key eq "\b") {
        chop $input;
    } elsif ($key eq "\x15") {
        $input = '';
    } elsif ($key =~ /[ -~]/ && length($input) < 32) {
        $input .= $key;
    } else {
        # Never silently discard a bad byte and accept the remaining phrase.
        $input = '?';
    }
}
