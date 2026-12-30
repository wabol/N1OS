# Read only. Validate the on-disk MBR against the kernel and emit one proposed sector.
# Only perl-base is required on the USB system. Never print environment contents.
use strict;
use warnings;

my ($device, @kernel) = @ARGV;
open my $in, '<:raw', $device or die "Cannot read eMMC\n";
sub read_at {
    my ($offset, $length) = @_;
    seek($in, $offset, 0) or die "Seek failed\n";
    my $buf;
    read($in, $buf, $length) == $length or die "Short eMMC read\n";
    return $buf;
}
my $sectors = 15269888;
my $mbr = read_at(0, 512);
die "Unsupported MBR or GPT\n" if substr($mbr,510) ne "\x55\xaa"
    || read_at(512,8) eq 'EFI PART' || read_at(($sectors-1)*512,8) eq 'EFI PART';
my (@ranges, @parts);
for my $i (1..4) {
    my $entry = substr($mbr,446+16*($i-1),16);
    next if $entry eq "\0" x 16;
    my ($flag,$type,$start,$count) = unpack('Cx3Cx3VV',$entry);
    die "Unsupported primary partition\n" unless ($flag == 0 || $flag == 128)
        && grep { $_ == $type } (0x01,0x04,0x06,0x0b,0x0c,0x0e,0x82,0x83);
    my $end = $start+$count;
    die "Invalid partition boundaries\n" if $start < 2048 || !$count || $end > $sectors;
    for my $r (@ranges) {
        die "Overlapping partitions\n" if $start < $r->[1] && $end > $r->[0];
    }
    push @ranges, [$start,$end];
    push @parts, "$i:$start:$count";
}
die "Empty table or disagreement with kernel\n" unless @parts && "@parts" eq "@kernel";

# On this N1 boot chain the 64 KiB environment is in the gap at 628 MiB.
my $env = read_at(0x27400000,65536);
my $data = substr($env,4);
my $crc = 0xffffffff;
for my $byte (unpack('C*',$data)) {
    $crc ^= $byte;
    for (1..8) { $crc = ($crc >> 1) ^ (($crc & 1) ? 0xedb88320 : 0); }
}
die "Unrecognized N1 boot environment CRC\n" if ($crc ^ 0xffffffff) != unpack('V',$env);
my %var;
for my $item (split /\0/, $data) {
    last unless length $item;
    my ($key,$value) = split /=/, $item, 2;
    next unless defined $value;
    die "Duplicate boot variable\n" if exists $var{$key};
    $var{$key} = $value;
}
die "USB-first N1 boot chain not recognized\n" unless
    ($var{bootcmd}//'') =~ /^\s*run\s+start_autoscript\b/ &&
    ($var{start_autoscript}//'') =~ /\brun\s+start_usb_autoscript\b.*\brun\s+start_emmc_autoscript\b/ &&
    ($var{start_usb_autoscript}//'') =~ /\bfatload\s+usb\s+0(?::1)?\s+\S+\s+\/?s905_autoscript\b/ &&
    ($var{start_emmc_autoscript}//'') =~ /\bfatload\s+mmc\s+1(?::1)?\s+\S+\s+\/?emmc_autoscript\b/;

# Preserve the entire sector for an existing compatible pair, including CHS and flags.
if ("@parts" ne '1:139264:1046528 2:1638400:13631488'
        || substr($mbr,450,1) !~ /[\x0b\x0c]/ || ord(substr($mbr,466,1)) != 0x83) {
    my $chs = "\xfe\xff\xff";
    substr($mbr,446,64) = pack('Ca3Ca3VV',128,$chs,0x0c,$chs,139264,1046528)
                       . pack('Ca3Ca3VV',0,$chs,0x83,$chs,1638400,13631488)
                       . ("\0" x 32);
}
print $mbr or die "Plan output failed\n";
