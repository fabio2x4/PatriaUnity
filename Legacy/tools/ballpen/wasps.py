"""The avispero and its wasps (2026-12-15, BEATS_PLAN.md): a paper-wasp comb hanging by its stalk under a limb, the same comb fallen
and broken on the ground, and the wasps as a sheet of three wingbeats for the swarm let out of it. Drawn twice the size and printed
down, in ballpen 2's manner; one socket grown into the comb's flank and a banded collar on the stalk are the machine in it.
The game's Nest creature hangs the nest by NEST_HANG and lays the fallen one by its foot (bottom middle).
    py tools/ballpen/wasps.py [Name ...]
    py tools/ballpen/build.py BP1896NEST BP1897NESTDOWN BP1898WASPS --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op
from countryside import plain
from redraw import enlarged

D = 2
NEST = (72, 86)
#--- Where the stalk meets the limb, in the printed nest's pixels: the game hangs it there.
NEST_HANG = (36, 6)
DOWN = (90, 36)
#--- The wasp sheet: three cells of 50, as Swarm reads a sheet.
CELL = 50
WASP = (CELL * 3, CELL)


def doc(size, seed, paper, ops, manner=True):
    W, H = size
    d = {'Size': [W * D, H * D], 'Print': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': [enlarged(o, D) for o in ops]}
    if manner:
        d['Manner'] = 'biomech'
    return d


def ellipse(cx, cy, rx, ry, n=18, a0=0.0, a1=2 * math.pi):
    return [r1([cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)]) for i in range(n + 1)]


def limb_ops(rnd):
    """The limb it hangs from: a short length of crooked branch, bark ribbed, a cut stub."""
    return [op('tube', spine=[[-2, 8], [24, 6.5], [50, 7.5], [74, 5.5]], width=[9, 8, 7.5, 6.5], style='groove', ribs=0.5, hi=0.9),
            op('tube', spine=[[55, 6], [61, 1], [64, -1]], width=[4, 3], ribs=0, hi=0.85),
            op('shadow', points=[[0, 10], [72, 9], [72, 14], [0, 15]], edge=[[0, 11], [72, 10]], reach=5, hi=0.6)]


def comb_ops(rnd):
    """The comb: grey chewed paper, a bell from the stalk widening to the cells' mouths below, the cell walls running down its side,
    the mouths seen a little from under as rows of sockets, some capped pale; the stalk ribbed with a collar."""
    ops = [op('form', points=[[33.5, 7], [38.5, 7], [38, 19], [34, 19]], lo=0.3, hi=0.95, width=1.0, sharp=True),
           op('tube', spine=[[36, 11], [36, 14]], width=7, style='groove', ribs=0.3, hi=0.95)]
    bell = [[29, 18], [43, 18], [53, 30], [61, 48], [65, 64], [64, 70], [36, 74], [8, 70], [7, 64], [11, 48], [19, 30]]
    ops.append(op('form', points=bell, along=[[36, 18], [36, 46], [36, 72]], lo=0.12, hi=0.9, width=1.5))
    #--- The cell walls down the side, bowed with the bell.
    for i in range(9):
        t = (i + 0.5) / 9.0
        top = 29 + 14 * t
        foot = 9 + 55 * t
        ops.append(op('outline', points=r1s([[top, 19], [(top + foot) / 2 + (t - 0.5) * 6, 46], [foot, 68 + 3 * math.sin(math.pi * t)]]),
                      closed=False, width=0.6, weight=0.45))
    #--- Ragged paper layers across the bell, the way the wasps lay it on.
    for y in (30, 41, 53):
        ops.append(op('outline', points=r1s([[18 + (y - 30) * -0.3, y], [36, y + 2.5], [54 - (y - 30) * -0.3, y]]), closed=False, width=0.7, weight=0.5))
    #--- The mouths: the underside's ellipse, dark inside, rows of sockets.
    ops.append(op('form', points=ellipse(36, 70, 29, 7.5, 22), lo=0.35, hi=0.95, width=1.3))
    for row, (y, rx) in enumerate(((66.5, 22), (70, 26), (73.5, 20))):
        n = 6 if row != 1 else 7
        for k in range(n):
            x = 36 - rx + (2 * rx) * (k + 0.5) / n + rnd.uniform(-0.6, 0.6)
            if rnd.uniform() < 0.25:
                ops.append(op('form', points=ellipse(x, y, 2.6, 1.6, 8), lo=0.0, hi=0.15, width=0.7))
            else:
                ops.append(op('port', at=r1([x, y]), r=2.4))
    #--- The socket grown into the flank, and the cast shadow of the limb and of the bell's shoulder.
    ops += [op('port', at=[52, 50], r=4.2, ribbed=True),
            op('shadow', points=[[29, 18], [43, 18], [52, 30], [20, 30]], edge=[[29, 18], [43, 18]], reach=10, hi=0.8),
            op('shadow', points=[[46, 30], [61, 48], [65, 66], [52, 66]], edge=[[61, 48], [65, 66]], reach=12, hi=0.7)]
    return ops


def down_ops(rnd):
    """The comb fallen: the bell lying on its side, stalk to the west, its mouth of cells toward the east and the view, cracked across
    with a piece broken off, paper crumbs on the ground and a low shadow under it."""
    ops = [op('scribble', region=[[8, 31], [86, 31], [84, 35], [10, 35]], density=0.7)]
    bell = [[8, 22], [9, 17], [16, 12], [32, 7.5], [50, 5.5], [60, 6.5], [62, 19], [60, 31], [50, 32.5], [32, 31], [16, 28], [9, 26]]
    ops.append(op('form', points=bell, along=[[8, 20], [36, 19], [62, 19]], lo=0.12, hi=0.9, width=1.4))
    for i in range(6):
        t = (i + 0.5) / 6.0
        ops.append(op('outline', points=r1s([[10, 15 + 9 * t], [34, 8 + 22 * t], [58, 7 + 24 * t]]), closed=False, width=0.55, weight=0.45))
    #--- The mouth: an ellipse seen nearly face on, dark, its cells as sockets.
    ops.append(op('form', points=ellipse(60, 19, 6.5, 13, 18), lo=0.4, hi=0.95, width=1.2))
    for y in (10, 15, 20, 25, 29):
        ops.append(op('port', at=r1([60 + rnd.uniform(-1, 1), y]), r=2.0))
    #--- The crack, and the piece broken off it lying east.
    ops.append(op('outline', points=[[38, 6.5], [36, 12], [40, 17], [35, 23], [38, 31]], closed=False, width=1.2, weight=0.9))
    piece = [[68, 32], [69, 25], [74, 21], [81, 22], [85, 27], [84, 32]]
    ops.append(op('form', points=piece, along=[[69, 29], [76, 23], [84, 29]], lo=0.15, hi=0.9, width=1.2))
    for x in (73, 78):
        ops.append(op('port', at=[x, 27], r=1.9))
    for _ in range(6):
        x, y = rnd.uniform(14, 86), rnd.uniform(32.5, 34)
        ops.append(op('form', points=r1s([[x - 1.6, y], [x, y - 1.1], [x + 1.6, y], [x, y + 0.6]]), lo=0.1, hi=0.5, width=0.5))
    ops += [op('port', at=[24, 15], r=3.0, ribbed=True),
            op('shadow', points=[[9, 24], [60, 24], [60, 32], [9, 28]], edge=[[9, 28], [60, 32]], reach=6, hi=0.6)]
    return ops


def r1s(pts):
    return [r1(p) for p in pts]


def wasp_body(cx, rnd):
    """One wasp facing east in a cell: head, thorax, the thin waist, the long abdomen banded, legs hanging as they fly."""
    y = 25
    ops = []
    for k, (dx, dy) in enumerate(((-2, 6), (2, 7), (5, 6))):
        ops.append(op('outline', points=r1s([[cx + dx, y + 2], [cx + dx - 1.5, y + dy], [cx + dx - 3, y + dy + 4]]), closed=False, width=0.7, weight=0.7))
    ops += [op('form', points=ellipse(cx - 12, y + 1.5, 9, 4.2, 14), along=[[cx - 21, y + 2], [cx - 3, y + 1]], lo=0.45, hi=0.95, width=1.1),
            op('form', points=ellipse(cx + 1, y, 4.6, 3.6, 12), lo=0.5, hi=0.95, width=1.0),
            op('form', points=ellipse(cx + 8, y - 0.5, 3.3, 3.0, 10), lo=0.55, hi=0.95, width=1.0),
            op('outline', points=r1s([[cx + 10, y - 2.5], [cx + 13, y - 7], [cx + 16, y - 8]]), closed=False, width=0.6, weight=0.7)]
    #--- The abdomen's pale bands.
    for bx in (cx - 16, cx - 11.5, cx - 7):
        ops.append(op('form', points=[[bx, y - 2.6], [bx + 1.6, y - 2.8], [bx + 1.6, y + 5.6], [bx, y + 5.4]], lo=0.0, hi=0.12, width=0.5, sharp=True))
    ops.append(op('port', at=[cx + 9, y - 1], r=1.0))
    return ops


def wing_ops(cx, frame):
    """A wing pair at one point of the beat: up, level, down; pale, veined, a dark edge."""
    y = 24
    angle = (-62, -15, 28)[frame]
    ops = []
    for lean, length in ((angle, 15), (angle + 12, 12)):
        a = math.radians(lean)
        tip = [cx - 3 + length * math.cos(math.pi + a) * 0.7, y + length * math.sin(math.pi + a)]
        base = [cx + 1, y - 2]
        n = [-(tip[1] - base[1]), tip[0] - base[0]]
        m = math.hypot(*n) or 1
        n = [n[0] / m * 3.2, n[1] / m * 3.2]
        pts = r1s([base, [base[0] * 0.5 + tip[0] * 0.5 + n[0], base[1] * 0.5 + tip[1] * 0.5 + n[1]], tip,
                   [base[0] * 0.45 + tip[0] * 0.55 - n[0] * 0.6, base[1] * 0.45 + tip[1] * 0.55 - n[1] * 0.6]])
        ops.append(op('form', points=pts, lo=0.0, hi=0.22, width=0.7))
        ops.append(op('outline', points=r1s([base, [base[0] * 0.4 + tip[0] * 0.6, base[1] * 0.4 + tip[1] * 0.6]]), closed=False, width=0.4, weight=0.4))
    return ops


def wasps(seed):
    rnd = np.random.default_rng(seed)
    body, wings = [], []
    for f in range(3):
        cx = CELL * f + 27
        body += wasp_body(cx, rnd)
        wings += wing_ops(cx, f)
    return [doc(WASP, seed, 'ocre', body, manner=False), doc(WASP, seed + 1, 'beige', wings, manner=False)]


DRAWINGS = [
    ('BP1896NEST', 'The avispero: a paper-wasp comb hanging by its stalk under a short limb; the Nest creature hangs it by NEST_HANG (wasps.py).',
     lambda: [doc(NEST, 18961, 'snag', limb_ops(np.random.default_rng(18961))), doc(NEST, 18962, 'gris', comb_ops(np.random.default_rng(18962)))]),
    ('BP1897NESTDOWN', 'The avispero fallen and broken in two on the ground, cells spilled; laid by its foot where the nest lands.',
     lambda: [doc(DOWN, 18971, 'gris', down_ops(np.random.default_rng(18971)))]),
    ('BP1898WASPS', 'Three wingbeats of a wasp, 50 a cell facing east, for the swarm out of a fallen nest (Nest creature).',
     lambda: wasps(18981)),
]


def build(only=()):
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, d in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(d)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {})))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
