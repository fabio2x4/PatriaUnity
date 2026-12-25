#!/usr/bin/perl
# Lays a tread (top face, split along the walk line) and a grass lip along every walkable top of the landing's traced ground (L3).
# Usage: perl tools/treads/treads.pl PMGuanabo2x4/Content/Levels/L3.json art/props <dir for the sheet, level and mgcb snippets>
# Writes PR049TREADnn.svg and PR049LIPnn.svg; paste the snippets into art/props.json, the level and Content.mgcb, then press.
use strict; use warnings; use JSON::PP;
my ($level, $dir, $out) = @ARGV;
open my $in, '<', $level or die $!; local $/; my $json = <$in>; close $in;
my $data = JSON::PP->new->relaxed->decode($json);

my $seed = 3;
sub rnd { $seed = ($seed * 1103515245 + 12345) % 2147483648; return $seed / 2147483648; }
sub r { my ($a, $b) = @_; return $a + rnd() * ($b - $a); }

my @objs;
for my $k (keys %$data) { next unless ref $data->{$k} eq 'ARRAY'; for my $o (@{$data->{$k}}) { push @objs, $o if ref $o eq 'HASH' && ($o->{kind} // '') eq 'sloped'; } }

my $MaxSlope = 1.0;     # rise over run; steeper is a face, not a path
my $MaxChunk = 2048;
my @runs;
for my $o (@objs) {
  next if $o->{Id} eq 'the beach';
  my ($px, $py) = @{$o->{Position}}; my $s = $o->{Scale} || 1;
  for my $surf (@{$o->{Surfaces}}) {
    my @v = map { [$px + $_->[0] * $s, $py + $_->[1] * $s] } @{$surf->{Vertices}};
    my @seg = map { [$v[$_], $v[$_ + 1]] } 0 .. $#v - 1;
    # A top: walkable, and an even count of this surface's own lines above its middle.
    my @ok = map {
      my ($a, $b) = @{$seg[$_]}; my $dx = $b->[0] - $a->[0]; my $dy = $b->[1] - $a->[1];
      my $good = $dx != 0 && abs($dy) <= abs($dx) * $MaxSlope;
      if ($good) {
        my $mx = ($a->[0] + $b->[0]) / 2; my $my = ($a->[1] + $b->[1]) / 2; my $above = 0;
        for my $j (0 .. $#seg) { next if $j == $_; my ($c, $d) = @{$seg[$j]};
          my ($l, $rr) = $c->[0] < $d->[0] ? ($c, $d) : ($d, $c); next unless $mx >= $l->[0] && $mx < $rr->[0];
          my $y = $l->[1] + ($mx - $l->[0]) / ($rr->[0] - $l->[0]) * ($rr->[1] - $l->[1]); $above++ if $y < $my - 1; }
        $good = $above % 2 == 0;
      }
      $good } 0 .. $#seg;
    my @cur;
    for my $i (0 .. $#seg) {
      if ($ok[$i]) { @cur = ($seg[$i][0]) unless @cur; push @cur, $seg[$i][1]; }
      if ((!$ok[$i] || $i == $#seg) && @cur) { push @runs, { id => $o->{Id}, pts => [@cur] } if abs($cur[-1][0] - $cur[0][0]) >= 60; @cur = (); }
    }
  }
}

# Left to right, then cut long runs at a vertex near every 2048px.
my @chunks;
for my $run (@runs) {
  my @p = @{$run->{pts}}; @p = reverse @p if $p[-1][0] < $p[0][0];
  my @c = ($p[0]);
  for my $i (1 .. $#p) {
    push @c, $p[$i];
    if ($p[$i][0] - $c[0][0] >= $MaxChunk - 300 && $i < $#p) { push @chunks, { id => $run->{id}, pts => [@c] }; @c = ($p[$i]); }
  }
  push @chunks, { id => $run->{id}, pts => [@c] } if @c > 1;
}
@chunks = sort { $a->{pts}[0][0] <=> $b->{pts}[0][0] } @chunks;

sub at { my ($p, $x) = @_; return $p->[0][1] if $x <= $p->[0][0];
  for my $i (1 .. $#$p) { if ($x <= $p->[$i][0]) { my $t = ($x - $p->[$i-1][0]) / (($p->[$i][0] - $p->[$i-1][0]) || 1); return $p->[$i-1][1] + $t * ($p->[$i][1] - $p->[$i-1][1]); } }
  return $p->[-1][1]; }

my (@sheet, @level, @mgcb);
my $n = 0;
for my $c (@chunks) {
  $n++; my $tag = sprintf('%02d', $n);
  my @p = @{$c->{pts}};
  my ($x0, $x1) = ($p[0][0], $p[-1][0]);
  my ($lo, $hi) = (1e9, -1e9); for (@p) { $lo = $_->[1] if $_->[1] < $lo; $hi = $_->[1] if $_->[1] > $hi; }
  my $ox = int($x0) - 2; my $oy = int($lo) - 30; my $w = int($x1 - $x0) + 4; my $h = int($hi - $lo) + 30 + 34;
  my $L = sub { at(\@p, $_[0] + $ox) - $oy };    # walk line in canvas pixels at canvas x
  $seed = 17 + $n * 101;

  my @far; for (my $x = 2; $x < $w - 2; $x += int(r(26, 54))) { push @far, sprintf('%d,%d', $x, $L->($x) - 22 - r(0, 4)); }
  push @far, sprintf('%d,%d', $w - 2, $L->($w - 2) - 22);
  my @kx = grep { $_ > 2 && $_ < $w - 2 } map { $_->[0] - $ox } @p;
  my @near = map { sprintf('%d,%d', $_, $L->($_) + 20) } ($w - 2, reverse(@kx), 2);
  my @rip;
  for my $row ([0.18, 8, 18, 22], [0.33, 12, 26, 34], [0.5, 18, 38, 48], [0.7, 26, 54, 64], [0.86, 34, 70, 84]) {
    my ($t, $min, $max, $gap) = @$row;
    for (my $x = r(4, $gap); $x < $w - 10; $x += r($gap, $gap * 2.2)) {
      my $x2 = $x + r($min, $max); last if $x2 > $w - 8; my $j = int(r(-1, 2));
      my @q = map { [$_, $L->($_) - 18 + $t * 38 + $j] } ($x, ($x + $x2) / 2, $x2);
      push @rip, '    <polyline points="' . join(' ', map { sprintf('%d,%d', @$_) } @q) . '"/>';
    }
  }
  open my $f, '>', "$dir/PR049TREAD$tag.svg" or die $!;
  print $f qq{<svg xmlns="http://www.w3.org/2000/svg" width="$w" height="$h" viewBox="0 0 $w $h">\n};
  my $what = $c->{id};
  print $f "  <!-- The top face of $what from x $ox, world y $oy: far edge 22 over the traced line he walks, near edge 20 under it. Split along the line by the sheet. -->\n";
  print $f qq{  <polygon points="}, join(' ', @far, @near), qq{" fill="none" stroke="#14110E" stroke-width="4"/>\n};
  print $f qq{  <g fill="none" stroke="#14110E" stroke-width="2">\n}, join("\n", @rip), "\n  </g>\n</svg>\n";
  close $f;

  my @blades;
  for (my $x = r(20, 60); $x < $w - 20; $x += r(80, 170)) {
    my $k = int(r(3, 6)); my $root = $L->($x) + 26;
    for my $b (0 .. $k - 1) {
      my $bx = $x + ($b - $k / 2) * r(4, 7); my $lean = r(-9, 9) + ($b - $k / 2) * 3; my $tip = $L->($x) - r(-6, 8);
      push @blades, sprintf('    <polygon points="%d,%d %d,%d %d,%d"/>', $bx - 2, $root, $bx + 3, $root, $bx + $lean, $tip);
    }
  }
  open $f, '>', "$dir/PR049LIP$tag.svg" or die $!;
  print $f qq{<svg xmlns="http://www.w3.org/2000/svg" width="$w" height="$h" viewBox="0 0 $w $h">\n};
  print $f qq{  <!-- The near lip of PR049TREAD$tag, on its canvas: beach grass rooted at the near edge, drawn over his feet. -->\n};
  print $f qq{  <g fill="none" stroke="#14110E" stroke-width="2">\n}, join("\n", @blades), "\n  </g>\n</svg>\n";
  close $f;

  my $line = join(', ', map { sprintf('[ %d, %d ]', $_->[0] - $ox, $_->[1] - $oy) } @p);
  push @sheet, qq(    {\n      "Name": "PR049TREAD${tag}FAR",\n      "Note": "Far half of the top face along $c->{id}, x $ox: a Tread over the placeholder ground.",\n      "From": "PR049TREAD$tag",\n      "Line": [ $line ],\n      "Keep": "above",\n      "Ink": "papel"\n    },);
  push @sheet, qq(    {\n      "Name": "PR049TREAD${tag}NEAR",\n      "Note": "Near half of the same face.",\n      "From": "PR049TREAD$tag",\n      "Line": [ $line ],\n      "Keep": "below",\n      "Ink": "papel"\n    },);
  push @sheet, qq(    {\n      "Name": "PR049LIP$tag",\n      "Note": "Beach grass along PR049TREAD${tag}'s near edge, on its canvas.",\n      "Ink": "turquesa"\n    },);
  push @level, qq(    { "kind": "still", "Id": "tread $tag", "Position": [ $ox, $oy ], "TextureName": "PR049TREAD${tag}FAR", "FrontTexture": "PR049LIP$tag", "Scale": 1, "Intent": "Still", "Tread": true, "Over": "$c->{id}" },);
  push @level, qq(    { "kind": "still", "Id": "tread $tag near", "Position": [ $ox, $oy ], "TextureName": "PR049TREAD${tag}NEAR", "Scale": 1, "Intent": "Still", "Passable": true },);
  push @mgcb, "PR049TREAD${tag}FAR", "PR049TREAD${tag}NEAR", "PR049LIP$tag";
  printf "%s %-14s x %6d..%6d  y %4d..%4d  canvas %dx%d  %d ripples %d blades\n", $tag, $c->{id}, $x0, $x1, $lo, $hi, $w, $h, scalar(@rip), scalar(@blades);
}
open my $f, '>', "$out/sheet.txt"; print $f join("\n", @sheet), "\n"; close $f;
open $f, '>', "$out/level.txt"; print $f join("\n", @level), "\n"; close $f;
open $f, '>', "$out/mgcb.txt"; print $f join("\n", @mgcb), "\n"; close $f;
