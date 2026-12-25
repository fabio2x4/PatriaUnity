#!/usr/bin/perl
# L3's shore past the crab, from one walk line: dunes, the creek mouth, the stones and the rise, with their treads and lips.
# Usage: perl tools/shore/shore.pl art/props <dir for the sheet, level and mgcb snippets>
# Writes PR050-PR057 SVGs; paste the snippets into art/props.json, L3.json and Content.mgcb, then press.
use strict; use warnings; use sort "stable";
my ($dir, $out) = @ARGV;
die "usage: shore.pl <art/props> <out dir>\n" unless $out;

my $X0 = 22631;     # world x of the walk line's 0: where the ashore sand ends
my $Bottom = 900;   # world y every block reaches, past the kill-free bottom of the view
my $Surface = 660;  # the creek's still-water line

# The line he walks, world y against x from X0. A repeated x is a wall. Past the creek it was lowered 2026-10-26
# (Fabio: the stones were "high terrain that blind the depth"): two low steps, and the grove after it 128 lower to match.
my @P = (
  [0,640],[80,640],[200,620],[320,598],[410,592],[500,602],[620,632],[740,650],[840,648],[960,632],[1080,624],[1200,632],[1320,640],[1400,640],
  [1470,680],[1540,730],[1580,770],[1600,790],[1900,790],[1920,770],[1960,730],[2030,680],[2100,640],[2140,640],
  [2210,638],[2260,628],[2340,624],[2340,594],[2420,590],[2470,598],[2520,602],[2560,592],[2600,582],[2680,578],[2680,548],[2780,544],
  [2840,552],[2900,566],[2960,570],[3000,560],[3080,556],[3160,566],[3240,584],[3340,604],
  [3420,622],[3520,632],[3640,638],[3800,640]);

sub walk { my $x = shift; return $P[0][1] if $x <= $P[0][0];
  for my $i (1 .. $#P) { if ($x <= $P[$i][0]) { my $d = $P[$i][0] - $P[$i-1][0]; return $P[$i][1] if $d == 0;
    return $P[$i-1][1] + ($x - $P[$i-1][0]) / $d * ($P[$i][1] - $P[$i-1][1]); } }
  return $P[-1][1]; }
# How far under his line a block's drawn top sits: the tread's 20, eased to none under the creek where no tread is.
sub sunk { my $x = shift; return 20 if $x <= 1410 || $x >= 2090; return 20 - ($x - 1410) / 3 if $x < 1470; return ($x - 2030) / 3 if $x > 2030; return 0; }
# The profile's own points between two x, with the ends interpolated.
sub span { my ($l, $r) = @_; my @s = ([$l, walk($l)]);
  for my $p (@P) { push @s, [@$p] if $p->[0] > $l && $p->[0] < $r; }
  push @s, [$r, walk($r)]; return @s; }

my $seed = 41;
sub rnd { $seed = ($seed * 1103515245 + 12345) % 2147483648; return $seed / 2147483648; }
sub r { my ($lo, $hi) = @_; return $lo + rnd() * ($hi - $lo); }
sub pts { return join(' ', map { sprintf('%d,%d', $_->[0], $_->[1]) } @_); }
sub svg { my ($name, $w, $h, $body) = @_; open my $f, '>', "$dir/$name.svg" or die $!;
  print $f qq{<svg xmlns="http://www.w3.org/2000/svg" width="$w" height="$h" viewBox="0 0 $w $h">\n$body</svg>\n}; close $f; }

my (@sheet, @level, @treadLevel, @mgcb);
sub sheet { my ($name, $note, $ink, $extra) = @_;
  push @sheet, "    {\n      \"Name\": \"$name\",\n      \"Note\": \"$note\",\n" . ($extra // '') . "      \"Ink\": \"$ink\"\n    }"; push @mgcb, $name; }

# --- A block: its top is the tread's near edge, 20 under the line he walks; its collision is the line itself.
my @blocks = (
  ['PR050SANDE', 'the dunes', 0, 1400, 'sand', 'The beach past the crab: low dunes, a second crab colony.'],
  ['PR051SANDF', 'the creek bed', 1400, 2140, 'sand', 'The creek mouth: banks down into the water and its sandy bed.'],
  ['PR052STONES', 'the stones', 2140, 3340, 'rock', 'Arriba por piedras: the stony shore climbing off the beach, two steps to jump.'],
  ['PR053SANDG', 'the rise', 3340, 3800, 'sand', 'The sand above the stones, where the chapter ends.'],
);
for my $block (@blocks) {
  my ($name, $id, $from, $to, $kind, $note) = @$block;
  my @s = span($from, $to); my $w = $to - $from;
  my $min = 1e9; $min = $_->[1] < $min ? $_->[1] : $min for @s;
  my $top = int($min) - 12; my $h = $Bottom - $top;
  my @edge = map { [$_->[0] - $from, $_->[1] + sunk($_->[0]) - $top] } sort { $a->[0] <=> $b->[0] } @s, map { [$_, walk($_)] } grep { $_ > $from && $_ < $to } 1410, 1470, 2030, 2090;
  $edge[0][0] = 2; $edge[-1][0] = $w - 2;
  my $body = "  <!-- $note From world y $top: the drawn top is 20 under the line he walks; the tread covers the band between. -->\n";
  $body .= '  <polygon points="' . pts(@edge, [$w - 2, $h - 2], [2, $h - 2]) . '" fill="none" stroke="#14110E" stroke-width="' . ($kind eq 'rock' ? 5 : 4) . "\"/>\n";
  my $below = sub { my ($x, $y) = @_; return $y > walk($x + $from) + sunk($x + $from) - $top + 10 && $y < $h - 8 && $x > 8 && $x < $w - 8; };
  my @marks;
  if ($kind eq 'sand') {
    # Strata: wavy lines following the top, a band each.
    for (my $d = 40; $d < $h - 20; $d += r(50, 72)) {
      my @l; for (my $x = 8; $x < $w - 8; $x += r(40, 80)) { my $y = walk($x + $from) + sunk($x + $from) - $top + $d + r(-4, 4); push @l, [$x, $y] if $y < $h - 10; }
      push @l, [$w - 8, walk($to) + sunk($to) - $top + $d] if walk($to) + sunk($to) - $top + $d < $h - 10;
      push @marks, '    <polyline points="' . pts(@l) . '"/>' if @l > 1;
    }
    for (1 .. int($w / 26)) { my ($x, $y) = (r(10, $w - 20), r(30, $h - 20)); next unless $below->($x, $y) && $below->($x + 16, $y);
      my $s = r(0.5, 1.2); push @marks, sprintf('    <polygon points="%d,%d %d,%d %d,%d %d,%d %d,%d"/>', $x, $y, $x + 4 * $s, $y - 7 * $s, $x + 15 * $s, $y - 5 * $s, $x + 14 * $s, $y + 4 * $s, $x + 5 * $s, $y + 6 * $s); }
    $body .= qq{  <g fill="none" stroke="#14110E" stroke-width="2">\n} . join("\n", @marks) . "\n  </g>\n";
    my @ticks; for (1 .. int($w / 20)) { my ($x, $y) = (r(10, $w - 20), r(30, $h - 14)); next unless $below->($x, $y) && $below->($x + 10, $y + 10);
      push @ticks, sprintf('    <line x1="%d" y1="%d" x2="%d" y2="%d"/>', $x, $y, $x + 10, $y + 10); }
    $body .= qq{  <g stroke="#14110E" stroke-width="2">\n} . join("\n", @ticks) . "\n  </g>\n";
  } else {
    # Boulders packed down from the top, row on row, each settling on the ones under its span; hatching heavier low down.
    my @floor = map { walk($_ * 4 + $from) + sunk($_ * 4 + $from) - $top + 3 } 0 .. int($w / 4) + 1;
    for my $row (0 .. 12) {
      my @base = @floor;
      for (my $x = $row % 2 ? r(-40, 0) : 4; $x < $w - 4; ) {
        my $bw = r(64, 150); my $x2 = $x + $bw > $w - 4 ? $w - 4 : $x + $bw;
        my ($c0, $c1) = (int(($x < 4 ? 4 : $x) / 4), int($x2 / 4));
        my $y = 0; for ($c0 .. $c1) { $y = $base[$_] if $base[$_] > $y; }
        my $bh = r(40, 76); if ($y > $h - 24) { $x = $x2; next; }
        my ($cx, $cy, $rx, $ry) = (($x + $x2) / 2, $y + 2 + $bh / 2, ($x2 - $x) / 2 - 3, $bh / 2 - 2);
        my @b = map { my $t = ($_ + r(-0.25, 0.25)) * 3.14159265 / 4; my $k = r(0.86, 1.0);
          my $px = $cx + cos($t) * $rx * $k; my $py = $cy + sin($t) * $ry * $k;
          [$px < 2 ? 2 : $px > $w - 2 ? $w - 2 : $px, $py > $h - 4 ? $h - 4 : $py] } 0 .. 7;
        push @marks, '    <polygon points="' . pts(@b) . '"/>';
        $floor[$_] = $y + $bh - r(4, 10) for $c0 .. $c1;
        $x = $x2 + r(-6, 2);
      }
    }
    $body .= qq{  <g fill="none" stroke="#14110E" stroke-width="3">\n} . join("\n", @marks) . "\n  </g>\n";
    my @ticks; for (1 .. int($w / 9)) { my ($x, $y) = (r(10, $w - 20), r(30, $h - 14)); next unless $below->($x, $y) && $below->($x + 8, $y + 12);
      next if rnd() > ($y / $h) * 1.4; push @ticks, sprintf('    <line x1="%d" y1="%d" x2="%d" y2="%d"/>', $x, $y, $x + 8, $y + 12); }
    $body .= qq{  <g stroke="#14110E" stroke-width="2">\n} . join("\n", @ticks) . "\n  </g>\n";
  }
  svg($name, $w, $h, $body);
  sheet($name, $note, $kind eq 'rock' ? 'turquesa' : 'ocre');
  my @surf = ([2, $h - 2], (map { [$_->[0] - $from, int($_->[1] - $top + 0.5)] } @s), [$w - 2, $h - 2]);
  $surf[1][0] = 2; $surf[-2][0] = $w - 2;
  push @level, sprintf('    { "kind": "sloped", "Id": "%s", "Position": [ %d, %d ], "Surfaces": [ { "Vertices": [ %s ] } ], "TextureName": "%s", "Scale": 1, "Intent": "Sloped" },',
    $id, $X0 + $from, $top, join(', ', map { "[ $_->[0], $_->[1] ]" } @surf), $name);
}

# --- The creek: water over the bed between the banks, open underneath, so the bed is what he stands on.
{
  my ($l, $rr) = (1400, 2140);
  $l++ while walk($l) < $Surface; $rr-- while walk($rr) < $Surface;
  push @level, sprintf('    { "kind": "water", "Id": "the creek", "Position": [ %d, %d ], "Size": [ %d, %d ], "Swell": 5, "TextureName": "GR019", "Scale": 1, "Intent": "Water" },',
    $X0 + $l, $Surface, $rr - $l, 790 - $Surface + 10);
}

# --- Treads: the top face, 22 above his line to 20 below, split along it by the sheet; a lip of grass over the sand.
my @treads = (
  ['PR054TREADD', 'PR055LIPD', 'dunes tread', 0, 1410, [[0, 1410]]],
  ['PR056TREADE', 'PR057LIPE', 'stones tread', 2090, 3800, [[2090, 2160], [3340, 3800]]],
);
$seed = 77;
for my $t (@treads) {
  my ($name, $lip, $id, $from, $to, $grass) = @$t;
  my @s = span($from, $to); my $w = $to - $from;
  my ($min, $max) = (1e9, 0); for (@s) { $min = $_->[1] if $_->[1] < $min; $max = $_->[1] if $_->[1] > $max; }
  my $top = int($min) - 28; my $h = int($max) + 32 - $top;
  my @far = map { [$_->[0] - $from, $_->[1] - 22 - $top] } @s;
  my @near = reverse map { [$_->[0] - $from, $_->[1] + 20 - $top] } @s;
  $_->[0] = 2 for $far[0], $near[-1]; $_->[0] = $w - 2 for $far[-1], $near[0];
  # A ragged far edge, as the beach's: the profile's own points, and one every 26-54px between nudged back up to 4. Walls stay square.
  my %wall; for my $i (1 .. $#s) { $wall{$s[$i][0]} = 1 if $s[$i][0] == $s[$i - 1][0]; }
  my @rag;
  for (my $x = 8; $x < $w - 8; $x += int(r(26, 54))) {
    next if grep { abs($_ - $from - $x) < 6 } keys %wall;
    push @rag, [$x, walk($x + $from) - 22 - $top - r(0, 4)];
  }
  my @faredge = sort { $a->[0] <=> $b->[0] } @far, @rag;
  my @rip;
  for my $row ([0.18, 8, 18, 22], [0.33, 12, 26, 34], [0.5, 18, 38, 48], [0.7, 26, 54, 64], [0.86, 34, 70, 84]) {
    my ($f, $lo, $hi, $gap) = @$row;
    for (my $x = r(4, $gap); $x < $w - 10; $x += r($gap, $gap * 2.2)) {
      my $x2 = $x + r($lo, $hi); last if $x2 > $w - 8;
      next if grep { $_ - $from > $x - 6 && $_ - $from < $x2 + 6 } keys %wall;
      my @p = map { [$_, walk($_ + $from) - 22 - $top + 4 + $f * 38] } ($x, ($x + $x2) / 2, $x2); $p[1][1] -= 1;
      push @rip, '    <polyline points="' . pts(@p) . '"/>';
    }
  }
  my $body = "  <!-- The top face from world y $top, seen a little from above: far edge 22 above the line he walks, near edge 20 below. -->\n";
  $body .= "  <!-- Pressed twice by the sheet, split along his line: above it behind everything on it, below it in front of what sinks. -->\n";
  $body .= '  <polygon points="' . pts(@faredge, @near) . "\" fill=\"none\" stroke=\"#14110E\" stroke-width=\"4\"/>\n";
  $body .= qq{  <!-- Wind ripples, tighter as they run back. -->\n  <g fill="none" stroke="#14110E" stroke-width="2">\n} . join("\n", @rip) . "\n  </g>\n";
  svg($name, $w, $h, $body);
  my $line = join(', ', map { sprintf('[ %d, %d ]', $_->[0] - $from, $_->[1] - $top) } @s);
  sheet("${name}FAR", "Far half of the $id\'s top face, above the line he walks: a Tread.", 'papel',
    "      \"From\": \"$name\",\n      \"Line\": [ $line ],\n      \"Keep\": \"above\",\n");
  sheet("${name}NEAR", "Near half of the same face, below his line: a passable still in front of what sinks.", 'papel',
    "      \"From\": \"$name\",\n      \"Line\": [ $line ],\n      \"Keep\": \"below\",\n");
  my @blades;
  for my $g (@$grass) {
    for (my $x = $g->[0] + r(20, 50); $x < $g->[1] - 20; $x += r(80, 170)) {
      my $n = int(r(3, 6)); my $root = walk($x) + 20 - $top + 6;
      for my $j (0 .. $n - 1) { my $bx = $x - $from + ($j - $n / 2) * r(4, 7); my $lean = r(-9, 9) + ($j - $n / 2) * 3;
        push @blades, sprintf('    <polygon points="%d,%d %d,%d %d,%d"/>', $bx - 2, $root, $bx + 3, $root, $bx + $lean, walk($x) - $top - r(-6, 8)); }
    }
  }
  svg($lip, $w, $h, "  <!-- The near lip of $name, on its canvas: beach grass rooted at the near edge over the sand, drawn over his feet. -->\n"
    . qq{  <g fill="none" stroke="#14110E" stroke-width="2">\n} . join("\n", @blades) . "\n  </g>\n");
  sheet($lip, "Beach grass along ${name}'s near edge, on its canvas.", 'turquesa');
  push @treadLevel, sprintf('    { "kind": "still", "Id": "%s", "Position": [ %d, %d ], "TextureName": "%sFAR", "FrontTexture": "%s", "Scale": 1, "Intent": "Still", "Tread": true },', $id, $X0 + $from, $top, $name, $lip);
  push @treadLevel, sprintf('    { "kind": "still", "Id": "%s near", "Position": [ %d, %d ], "TextureName": "%sNEAR", "Scale": 1, "Intent": "Still", "Passable": true },', $id, $X0 + $from, $top, $name);
}

# --- Where things stand on the line: dressing sunk 3px, crabs, checkpoints. Printed for the level.
my @dress = (['PR015CONCH', 300, 28, 1], ['PR014SHELL', 470, 22, 0.8], ['PR012COCONUT', 1150, 30, 0.9], ['PR013CRAB', 1260, 26, 1.0],
  ['PR014SHELL', 2200, 22, 0.7], ['PR012COCONUT', 3560, 30, 1.0], ['PR014SHELL', 3610, 22, 0.8]);
my $n = 0; my %name = (PR015CONCH => 'conch', PR014SHELL => 'shell', PR012COCONUT => 'coconut', PR013CRAB => 'crab');
my @dressLevel = map { $n++; sprintf('    { "kind": "still", "Id": "shore %s %d", "Position": [ %d, %d ], "TextureName": "%s", "Scale": %s, "Intent": "Still", "Passable": true },',
  $name{$_->[0]}, $n, $X0 + $_->[1], int(walk($_->[1] + 10) - $_->[2] * $_->[3] + 3), $_->[0], $_->[3]) } @dress;
my @crabs = ([600, 645], [760, 805], [900, 0], [1080, 1125]); $n = 5;
my @crabLevel = map { $n++; sprintf('    { "kind": "creature", "Id": "land crab %d", "Species": "LandCrab", "Position": [ %d, 640 ], %s"MinX": %d, "MaxX": %d, "Damage": 0, "TextureName": "PR041LANDSHELL", "Scale": 1, "Intent": "Creature" },',
  $n, $X0 + $_->[0], $_->[1] ? sprintf('"BurrowX": %d, ', $X0 + $_->[1]) : '', $X0 + 500, $X0 + 1360) } @crabs;

mkdir $out unless -d $out;
open my $f, '>', "$out/sheet.txt" or die $!; print $f join(",\n", @sheet), "\n"; close $f;
open $f, '>', "$out/level.txt" or die $!; print $f join("\n", @level), "\n"; close $f;
open $f, '>', "$out/treads.txt" or die $!; print $f join("\n", @treadLevel), "\n"; close $f;
open $f, '>', "$out/things.txt" or die $!; print $f join("\n", @crabLevel, @dressLevel), "\n"; close $f;
open $f, '>', "$out/mgcb.txt" or die $!;
for my $m (@mgcb) { print $f "#begin Images/$m.png\r\n/importer:TextureImporter\r\n/processor:TextureProcessor\r\n/processorParam:ColorKeyColor=255,0,255,255\r\n/processorParam:ColorKeyEnabled=True\r\n/processorParam:GenerateMipmaps=False\r\n/processorParam:PremultiplyAlpha=True\r\n/processorParam:ResizeToPowerOfTwo=False\r\n/processorParam:MakeSquare=False\r\n/processorParam:TextureFormat=Color\r\n/processorParam:Version=3.8.5.1\r\n/build:Images/$m.png\r\n\r\n"; }
close $f;
printf "checkpoints: [ %d, %d ] [ %d, %d ]\nlandfall at %d, ground %d\n", 22300, 640 - 176, $X0 + 2160, int(walk(2160)) - 176, $X0 + 3560, int(walk(3560));
