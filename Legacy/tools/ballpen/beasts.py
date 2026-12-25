"""The dogs and the wild boar (Fabio, 2026-12-23: "should look better and do more"), drawn three times the size seen and jointed: every part a card
of its own, the near thigh and shoulder laid over the body so the muscle moves with the leg, teeth and tusks on papel over the head.
FarmDog.cs plays BP1772DOG (the chained and watchman's dogs, and the jíbaros), Pig.cs plays BP1916JABALI; both read <prefix>.rig.json, written here.
    py tools/ballpen/beasts.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
Points are in the size seen; card() lays them out DENSITY times as large with M clear round them, and the rig is written the same way.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
from palmar import upsert, write, r1
from buildings import op
from countryside import scaled
from countryside import card as flat
from terrain import shifted
import pictures

DENSITY, M = 3, 18
PAPEL = 'papel'


def card(W, H, seed, paper, ops):
    return flat(W * DENSITY + 2 * M, H * DENSITY + 2 * M, seed, paper, [shifted(o, M, M) for o in scaled(ops, DENSITY)])


def inside(poly, x, y):
    hit, j = False, len(poly) - 1
    for i, (xi, yi) in enumerate(poly):
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def fur(rnd, poly, n, length, lie, width=0.8, weight=0.7, keep=None):
    """Coat strokes over a shape, each lying the way lie(x, y) says (degrees), curved a little, thinning out where keep(x, y) is low."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    ops, tries = [], 0
    while len(ops) < n and tries < n * 30:
        tries += 1
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if not inside(poly, x, y) or (keep and rnd.random() > keep(x, y)):
            continue
        a = np.radians(lie(x, y) + rnd.uniform(-14, 14))
        L = length * rnd.uniform(0.6, 1.25)
        d, nrm = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        p = np.array([x, y])
        ops.append(op('outline', points=[r1(p), r1(p + d * L * 0.5 + nrm * L * 0.08), r1(p + d * L)], width=width * rnd.uniform(0.7, 1.2), weight=weight, retrace=0))
    return ops


def fringe(rnd, line, n, length, lean, width=0.8, spread=0.35):
    """Hair standing off a contour, line its points in order; length(t) and lean (degrees off straight out, positive toward the line's end)."""
    p = np.asarray(line, float)
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    ops = []
    for k in range(n):
        t = (k + rnd.uniform(0, 1)) / n
        at = np.array([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])
        ahead = np.array([np.interp(min(1, t + 0.04), s, p[:, 0]), np.interp(min(1, t + 0.04), s, p[:, 1])]) - np.array(
            [np.interp(max(0, t - 0.04), s, p[:, 0]), np.interp(max(0, t - 0.04), s, p[:, 1])])
        ahead /= max(1e-6, np.hypot(*ahead))
        out = np.array([ahead[1], -ahead[0]])
        a = np.radians(lean) + rnd.normal(0, spread * 0.5)
        d = out * np.cos(a) + ahead * np.sin(a)
        L = length(t) * rnd.uniform(0.65, 1.2)
        ops.append(op('outline', points=[r1(at - d * 0.8), r1(at + d * L * 0.55 + ahead * L * 0.06), r1(at + d * L)], width=width, weight=1.0, retrace=0))
    return ops


def limb(back, front, coat, dark, along, seed_ops=(), width=1.5):
    """A leg's upper part: filled and shaded round, its sides inked and its top left open, where it goes into the body."""
    pts = back + front[::-1]
    mid = [r1([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) for a, b in zip(back, front)]
    shade = [r1([a[0], a[1]]) for a in back] + [r1([m[0] - 0.4, m[1]]) for m in mid[::-1]]
    return [op('fill', points=pts), op('hatch', region=pts, along=along, **coat), op('hatch', region=shade, along=along, **dark), *seed_ops,
            op('outline', points=back[1:], width=width), op('outline', points=front[1:], width=width)]


#--- The dog: a lean Cuban sato gone wild or half wild, 67 at the withers beside a man 160 tall. The joints' lengths are the old rig's.
DOG = 'BP1772DOG'
DOG_RIG = {
    'Body': {'Origin': [48, 69], 'NeckAt': [84, 13], 'TailAt': [7, 13], 'HindAt': [16, 28], 'ForeAt': [76, 31], 'FarHindAt': [22, 28],
             'FarForeAt': [70, 30], 'CollarAt': [92, 9]},
    'Neck': {'Origin': [10, 28], 'HeadAt': [26, 7], 'CollarAt': [18, 17]},
    'Head': {'Origin': [8, 13], 'EarAt': [9, 6], 'FarEarAt': [13, 5], 'MouthAt': [40, 20]},
    'Ear': {'Origin': [6, 16]},
    'Tail': {'Origin': [27, 4]},
    'Collar': {'Origin': [13, 5]},
    'Foreleg': {'Origin': [9, 9], 'KneeAt': [8, 32]},
    'ForeLow': {'Origin': [5, 2], 'FootAt': [7, 15]},
    'Hindleg': {'Origin': [13, 9], 'KneeAt': [8, 32]},
    'HindLow': {'Origin': [5, 2], 'FootAt': [8, 19]},
}
DOG_GAIT = {'Walk': 60, 'Run': 400, 'Flee': 400, 'ForeFold': 1.2, 'HindFold': 0.9, 'Scale': 1.0, 'Density': DENSITY}
DOG_PAPER = 'dogtan'
DOG_COAT, DOG_DARK = dict(lo=0.04, hi=0.5), dict(lo=0.35, hi=0.95)


def dog_body(seed):
    """Withers over the shoulder, the back dipping a little and rising over the loin, a hard tuck behind a deep ribbed chest; the saddle dark,
    the ribs standing out of the flank, the hackles up along the spine."""
    rnd = np.random.default_rng(seed)
    spine = [[4, 17], [9, 11], [18, 7.5], [30, 8.5], [44, 11], [58, 10.5], [68, 7], [77, 4.5], [86, 6]]
    body = spine + [[93, 13], [95, 22], [91, 30], [84, 36.5], [74, 39.5], [64, 38], [54, 33.5], [45, 28.5], [37, 26], [28, 27.5], [18, 30], [9, 28], [4, 23]]
    saddle = spine + [[80, 13], [68, 17], [56, 19], [42, 18], [28, 15.5], [14, 17]]
    ops = [op('form', points=body, along=[[4, 20], [46, 21], [94, 20]], width=0.0, **DOG_COAT), op('outline', points=body[10:] + body[:8], width=1.9),
           op('hatch', region=saddle, along=[[6, 14], [44, 14], [86, 9]], **DOG_DARK),
           op('shadow', points=[[26, 25], [46, 27], [64, 35], [88, 32], [88, 41], [26, 33]], edge=[[26, 26], [46, 27], [66, 35], [90, 30]], reach=8, hi=0.85)]
    #--- Ribs: each a lit bar with its dark behind it, bowed back; the shoulder blade over the front ones; the hollow of the flank.
    for k, x in enumerate((50, 54.5, 59, 63.5, 68)):
        rib = [r1([x + 3.5, 14 + k * 0.2]), r1([x + 0.8, 21]), r1([x - 0.4, 28 + k * 0.8]), r1([x + 1.6, 32.5 + k * 1.1])]
        ops += [op('outline', points=rib, width=1.5, weight=0.75, retrace=0), op('outline', points=[r1([p[0] + 1.1, p[1] + 0.3]) for p in rib[1:]], width=0.7, weight=0.5, retrace=0)]
    ops += [op('outline', points=[[75, 7], [80, 15], [86, 23], [90, 27]], width=1.4, weight=0.8), op('outline', points=[[70, 9], [69, 19], [73, 29]], width=1.0, weight=0.6),
            op('outline', points=[[27, 11], [33, 16], [36, 24]], width=1.2, weight=0.7), op('hatch', region=[[31, 15], [39, 17], [43, 26], [34, 25]], angle=70, lo=0.3, hi=0.75)]
    ops += fur(rnd, body, 150, 4.2, lambda x, y: 176 - (y - 10) * 1.6, 0.7, 0.6)
    ops += fringe(rnd, spine[1:], 70, lambda t: 2.0 + 4.2 * max(0.0, (t - 0.45) / 0.55), -58, 0.9)
    ops += fringe(rnd, [[84, 36], [74, 39], [64, 37.5], [54, 33]], 22, lambda t: 2.4, 50, 0.7)
    return [card(100, 46, seed, DOG_PAPER, ops)]


def dog_neck(seed):
    """Thick where it leaves the shoulders, the nape arched under a ruff of hackles, the throat's cords drawn."""
    rnd = np.random.default_rng(seed)
    nape = [[0, 33], [1, 24], [6, 15], [14, 7], [22, 2]]
    neck = nape + [[30, 3], [33, 10], [31, 18], [27, 26], [22, 33], [12, 37], [4, 37]]
    ops = [op('fill', points=neck), op('hatch', region=neck, along=[[10, 36], [18, 18], [28, 4]], **DOG_COAT),
           op('hatch', region=nape + [[25, 5], [16, 13], [9, 22], [8, 34]], along=[[4, 34], [22, 3]], **DOG_DARK),
           op('outline', points=nape, width=1.7), op('outline', points=[[33, 10], [31, 18], [27, 26], [22, 32]], width=1.6),
           op('outline', points=[[27, 11], [23, 20], [19, 28]], width=1.0, weight=0.65), op('outline', points=[[21, 12], [15, 22], [14, 32]], width=0.8, weight=0.5)]
    ops += fur(rnd, neck, 70, 4.6, lambda x, y: 128, 0.7, 0.65)
    ops += fringe(rnd, nape, 44, lambda t: 3.0 + 3.2 * np.sin(np.pi * t), -62, 0.9)
    return [card(35, 42, seed, DOG_PAPER, ops)]


def fang(x, y, h, w=1.7, lean=0.0):
    """One tooth, its root at (x, y), h long (negative: up)."""
    return op('form', points=[r1([x - w / 2, y]), r1([x + w / 2, y]), r1([x + lean, y + h])], sharp=True, lo=0.0, hi=0.06, width=0.7, passes=1)


def dog_head(seed, mouth):
    """The long head: a flat skull, a shallow stop, a dark muzzle to a black wet nose, the eye pale under a hard brow. mouth: 'shut', 'snarl' (the lip
    drawn up off the teeth, the muzzle wrinkled over it) or 'open' (the jaw dropped at a bark or a bite, the tongue in it)."""
    rnd = np.random.default_rng(seed)
    top = [[1, 14], [3, 8], [8, 4.5], [15, 3.5], [20, 5], [24, 8.6], [31, 10], [38, 10.2], [43, 11.4], [45, 14], [44.6, 17]]
    lip = [[42, 19.4], [35, 19.6], [28, 20.6], [21, 22.5]] if mouth == 'shut' else [[42.4, 18.6], [37, 17], [31, 17.4], [26, 19], [21, 22]]
    skull = top + lip + [[14, 25.5], [6, 23.5], [1.5, 19]]
    ops, white = [], []
    if mouth == 'open':
        jaw = [[12, 22], [20, 23.5], [28, 28], [35, 32.4], [38, 34.6], [37, 37], [31, 36.6], [23, 32.4], [14, 27.6]]
        ops += [op('form', points=[[17, 20], [40, 18.4], [38.6, 24], [36, 34], [26, 28], [18, 24]], lo=0.92, hi=1.0, width=0.8),
                op('form', points=jaw, along=[[13, 24], [36, 35]], width=1.6, **DOG_COAT), op('hatch', region=[[22, 29], [37, 35], [36, 37], [28, 35.6]], along=[[22, 30], [37, 36]], **DOG_DARK)]
        white += [fang(39.6, 18.6, 5.4, 2.0, -0.5), fang(35.4, 32.6, -5.2, 1.9, 0.4)]
        white += [fang(x, 18.2 + (39 - x) * 0.06, 2.2, 1.9) for x in (35.6, 33.2, 30.8, 28.4, 26)] + [fang(x, 29.8 - (31 - x) * 0.55, -2.1, 1.8) for x in (32, 29.6, 27, 24.6)]
    elif mouth == 'snarl':
        ops += [op('form', points=[[21, 22], [26, 19], [31, 17.4], [37, 17], [42.4, 18.6], [41, 22.4], [32, 23], [24, 24.4]], lo=0.92, hi=1.0, width=0.8),
                op('form', points=[[10, 23], [20, 24], [30, 22.8], [39, 21.8], [41.4, 23], [39, 25.4], [30, 26.4], [19, 28], [11, 27]], along=[[12, 25], [40, 23.6]], width=1.5, **DOG_COAT)]
        white += [fang(39.2, 18, 4.4, 1.9, -0.4), fang(36.6, 22.4, -3.6, 1.7, 0.3)] + [fang(x, 17.6 + (37 - x) * 0.08, 2.3, 1.9) for x in (34, 31.6, 29.2, 26.8)]
        white += [fang(x, 23 + (33 - x) * 0.05, -1.9, 1.7) for x in (33.4, 31, 28.6, 26.2)]
    ops += [op('form', points=skull, along=[[2, 14], [22, 14], [44, 15]], width=0.0, **DOG_COAT), op('outline', points=skull[2:-1], width=1.8),
            op('hatch', region=[[25, 9.4], [31, 10], [38, 10.2], [43, 11.4], [45, 14], [44, 17.6], [36, 17.4], [28, 19]], along=[[25, 14], [45, 15]], **DOG_DARK),
            op('hatch', region=[[1, 14], [3, 8], [8, 4.5], [15, 3.5], [20, 5], [16, 8], [8, 10], [3, 17]], along=[[2, 14], [18, 5]], **DOG_DARK),
            op('form', points=[[40.4, 10.8], [43.4, 11.4], [45.4, 14], [44.4, 16.4], [41.4, 15.6]], lo=0.93, hi=1.0, width=1.0),
            #--- The eye's socket dark, the brow over it, the cheek's muscle.
            op('form', points=[[15.6, 9.6], [18.6, 7.6], [22.6, 9.2], [22, 11.8], [18, 12]], lo=0.85, hi=1.0, width=1.0),
            op('outline', points=[[13.6, 8.4], [18, 5.8], [24, 9]], width=1.9, weight=1.0), op('outline', points=[[8, 14], [12, 20], [19, 22.4]], width=1.1, weight=0.65)]
    if mouth == 'shut':
        ops.append(op('outline', points=[[19, 22], [28, 20.4], [36, 19.4], [42, 19]], width=1.5, weight=0.95))
    else:
        #--- The muzzle wrinkled over the drawn lip.
        ops += [op('outline', points=[r1([x, 10.6]), r1([x - 1.6, 13]), r1([x - 0.8, 15.6])], width=1.0, weight=0.8, retrace=0) for x in (29, 32, 35)]
    ops += fur(rnd, skull, 46, 2.8, lambda x, y: 182 + (14 - y), 0.6, 0.55, lambda x, y: 0.15 if x > 34 else 1.0)
    ops += [op('dot', at=r1([32 + k * 2.4, 14.6 + (k % 2) * 1.4]), r=0.45) for k in range(4)]
    white.append(op('form', points=[[17.8, 10], [19.6, 8.9], [21.6, 9.9], [19.6, 11]], lo=0.0, hi=0.05, width=0.6, passes=1))
    white.append(op('dot', at=[20, 9.9], r=0.65))
    white.append(op('outline', points=[[41.6, 12], [43, 12.4]], width=0.5, weight=0.2, retrace=0))
    cards = [card(47, 39, seed, DOG_PAPER, ops), card(47, 39, seed + 40, PAPEL, white)]
    if mouth == 'open':
        tongue = [[21, 23.4], [28, 24.4], [34, 28.4], [36.6, 32], [33.6, 32.6], [28, 29.6], [22, 26.4]]
        cards.insert(1, card(47, 39, seed + 80, 'tongue', [op('form', points=tongue, along=[[22, 25], [35, 31]], lo=0.05, hi=0.6, width=0.9),
                                                          op('outline', points=[[24, 25], [30, 27.8], [34.4, 31]], width=0.7, weight=0.7)]))
    return cards


def dog_small(seed, part):
    """The ear, torn at its edge; the sickle tail with its brush; the shoulder, forearm and paw; the thigh, gaskin, hock and paw; the collar."""
    rnd = np.random.default_rng(seed)
    if part == 'Ear':
        ear = [[2, 17], [1.4, 11.6], [2.4, 6.6], [5, 4], [9.4, 5.4], [12.6, 9.4], [13, 12.4], [10.4, 11], [10, 17]]
        return [card(14, 19, seed, DOG_PAPER, [op('form', points=ear, along=[[6, 17], [6, 2]], width=1.5, **DOG_DARK),
                                             op('outline', points=[[4.4, 6.6], [8.4, 8.6], [10.6, 11]], width=1.2)]
                     + fringe(rnd, [[2, 16], [1.4, 11.6], [2.4, 6.6]], 12, lambda t: 1.6, -40, 0.7))]
    if part == 'Tail':
        up, down = [[28, 2], [20, 7], [12, 15], [6, 25], [3, 35]], [[29, 7], [22, 13], [15, 21], [10, 29], [6, 36]]
        tail = up + down[::-1]
        ops = [op('form', points=tail, along=[[28, 4], [13, 18], [4, 36]], width=1.4, **DOG_COAT), op('hatch', region=up + [[8, 27], [16, 14], [27, 4]], along=[[28, 3], [4, 34]], **DOG_DARK)]
        ops += fringe(rnd, down, 34, lambda t: 3 + 3.4 * np.sin(np.pi * min(1, t + 0.1)), 52, 0.9) + fringe(rnd, up[::-1], 22, lambda t: 2.0, -50, 0.8)
        ops += fur(rnd, tail, 24, 4.5, lambda x, y: 125, 0.7, 0.6)
        return [card(32, 44, seed, DOG_PAPER, ops)]
    if part == 'Collar':
        return [card(27, 14, seed, 'strap', [op('tube', spine=[[2, 3], [12, 8], [25, 10]], width=5.4, style='groove', ribs=0.4, hi=0.8),
                                                                    op('rivets', path=[[5, 4.6], [12, 8], [22, 9.6]], spacing=4, r=1.0)])]
    if part == 'Foreleg':
        back = [[1, 2], [1.4, 10], [3, 15.6], [5.4, 21], [6, 27], [5.6, 33]]
        front = [[17, 2], [16.4, 10], [13.4, 17], [11.6, 23], [10.8, 28], [10.6, 33]]
        extra = [op('outline', points=[[4, 6], [8, 12], [9, 17]], width=1.0, weight=0.65), op('outline', points=[[12, 5], [12.4, 12], [10, 17.6]], width=0.8, weight=0.55),
                 op('outline', points=[[9.4, 20], [9, 26], [9.2, 31]], width=0.8, weight=0.5)]
        extra += fur(rnd, back + front[::-1], 30, 3.6, lambda x, y: 98, 0.65, 0.55)
        return [card(19, 35, seed, DOG_PAPER, limb(back, front, DOG_COAT, DOG_DARK, [[9, 1], [9, 17], [8, 33]], extra))]
    if part == 'Hindleg':
        back = [[2, 1], [0.8, 9], [2, 16], [4.4, 22], [4.4, 27.6], [5, 33.4]]
        front = [[25, 2], [26.6, 11], [24, 18.6], [16.4, 24.4], [12.4, 28.6], [10.6, 33]]
        extra = [op('outline', points=[[8, 5], [13, 12], [13.4, 20], [9.4, 27]], width=1.2, weight=0.75), op('outline', points=[[19, 6], [22.4, 13], [19.4, 19.4]], width=1.0, weight=0.6),
                 op('outline', points=[[6.6, 23], [6.8, 28], [7.4, 32]], width=0.8, weight=0.7)]
        extra += fur(rnd, back + front[::-1], 46, 4.0, lambda x, y: 112, 0.65, 0.55)
        extra += fringe(rnd, [[0.8, 9], [2, 16], [4.4, 22]][::-1], 12, lambda t: 2.2, -40, 0.7)
        return [card(28, 35, seed, DOG_PAPER, limb(back, front, DOG_COAT, DOG_DARK, [[13, 1], [12, 16], [7, 33]], extra))]
    h = 16 if part == 'ForeLow' else 20
    hind = part == 'HindLow'
    #--- The hind one starts at the hock's point, which stands out behind the joint.
    back = ([[1.6, -0.4], [2.6, 5], [3.4, h - 7]] if hind else [[2.6, 0], [3.2, 4], [3.4, h - 6.4]]) + [[2.4, h - 2.6], [3.6, h]]
    front = [[8.2, 0], [7.6, 5], [7.6, h - 6.4], [11, h - 5], [15, h - 2.6], [15.8, h]]
    paw = back + front[::-1]
    ops = [op('fill', points=paw), op('hatch', region=paw, along=[[5, 0], [5.6, h - 5], [13, h - 1]], **DOG_COAT), op('hatch', region=back + [[6, h], [5, h - 5], [5, 0]], along=[[4, 0], [4, h]], **DOG_DARK),
           op('outline', points=back, width=1.5), op('outline', points=front, width=1.5), op('outline', points=[[3.6, h], [15.8, h]], width=1.9)]
    ops += [op('outline', points=[r1([x, h - 3.8]), r1([x + 1, h - 1.6]), r1([x + 0.8, h])], width=1.1, weight=0.9, retrace=0) for x in (8.6, 11.4)]
    ops += [op('outline', points=[r1([x, h - 1]), r1([x + 1.6, h + 0.4])], width=1.3, weight=1.0, retrace=0) for x in (10.6, 13.4, 15.4)]
    return [card(18, h + 2, seed, DOG_PAPER, ops)]


#--- The jabalí: a wild boar of the monte, a wedge carried on its shoulders, 78 at the crest. Its card is no longer the farm boar's (BP1523PIG).
BOAR = 'BP1916JABALI'
BOAR_RIG = {
    'Body': {'Origin': [60, 82], 'HeadAt': [100, 27], 'TailAt': [5, 28], 'HindAt': [22, 40], 'ForeAt': [90, 46], 'FarHindAt': [30, 40], 'FarForeAt': [82, 46]},
    'Head': {'Origin': [16, 20], 'SnoutAt': [72, 35], 'EarAt': [24, 7], 'FarEarAt': [19, 6]},
    'Ear': {'Origin': [7, 19]},
    'Tail': {'Origin': [8, 3]},
    'Foreleg': {'Origin': [11, 9], 'KneeAt': [11, 29]},
    'ForeLow': {'Origin': [5, 2], 'FootAt': [6, 18]},
    'Hindleg': {'Origin': [15, 10], 'KneeAt': [9, 34]},
    'HindLow': {'Origin': [5, 2], 'FootAt': [8, 20]},
}
#--- Seen a little smaller than drawn (Density). Long and Tall: its body for his contact and the jump over it, whatever its card's size.
BOAR_GAIT = {'Walk': 34, 'Trot': 130, 'Charge': 300, 'Knockback': 460, 'KnockUp': 230, 'Density': 3.25, 'Long': 118, 'Tall': 59}
HIDE = 'boarhide'
HIDE_COAT, HIDE_DARK = dict(lo=0.12, hi=0.72), dict(lo=0.5, hi=1.0)


def boar_body(seed):
    """High and heavy over the shoulder under a crest of bristles, falling to a narrow rump; the shield of the shoulder scarred, the flank lit,
    the belly shaggy. Its bristles lie back in rows."""
    rnd = np.random.default_rng(seed)
    crest = [[4, 30], [8, 22], [18, 17], [32, 15], [46, 11.5], [60, 7], [74, 3.6], [87, 4], [98, 8], [107, 15]]
    body = crest + [[113, 25], [112, 36], [106, 44], [95, 50.4], [82, 52.6], [68, 51.6], [54, 48.6], [42, 45], [33, 45.6], [22, 49], [12, 46], [5, 39]]
    ops = [op('form', points=body, along=[[5, 32], [56, 28], [112, 27]], width=0.0, **HIDE_COAT), op('outline', points=body[12:] + body[:9], width=2.0),
           op('hatch', region=crest + [[98, 18], [82, 16], [64, 18], [46, 21], [30, 24], [14, 28]], along=[[6, 24], [48, 15], [106, 12]], **HIDE_DARK),
           op('shadow', points=[[8, 40], [40, 38], [70, 43], [108, 38], [108, 55], [8, 52]], edge=[[8, 40], [42, 39], [70, 44], [108, 38]], reach=12, hi=0.95)]
    #--- The shoulder's shield and the ham, each drawn round; folds of hide behind the elbow and before the thigh; old scars.
    ops += [op('outline', points=[[78, 7], [71, 20], [71, 34], [78, 46]], width=1.6, weight=0.85), op('outline', points=[[98, 12], [101, 24], [98, 38]], width=1.2, weight=0.65),
            op('outline', points=[[66, 24], [64, 36], [68, 46]], width=1.0, weight=0.6), op('outline', points=[[30, 18], [39, 26], [41, 36], [36, 44]], width=1.4, weight=0.8),
            op('outline', points=[[45, 30], [47, 38], [45, 44]], width=0.9, weight=0.55)]
    ops += [op('outline', points=[[x, y], [x + 7, y + 3.4], [x + 11, y + 8]], width=1.5, weight=0.25, retrace=0) for x, y in ((80, 22), (84, 20))]
    lie = lambda x, y: 168 - (y - 12) * 1.5 - (18 if x > 70 else 0)
    ops += fur(rnd, body, 330, 6.0, lie, 0.85, 0.85) + fur(rnd, body, 120, 7.5, lie, 1.1, 1.0, lambda x, y: 0.15 + 0.85 * (y > 36 or y < 17))
    ops += fringe(rnd, crest[2:], 150, lambda t: 2.5 + 11 * np.sin(np.pi * min(1.0, 0.08 + t * 0.86)) ** 1.6, -52, 1.0)
    ops += fringe(rnd, body[len(crest) + 2:-2], 64, lambda t: 3.4 + 1.6 * np.sin(np.pi * t), 46, 0.9)
    return [card(116, 60, seed, HIDE, ops)]


def boar_head(seed, open_):
    """A long wedge, deep in the jowl, down to the flat disc of the snout; the mane over its poll; a small eye lit red-brown under a ridge; the tusks white,
    curling up out of the lip, longer below. Open, the jaw drops and it squeals."""
    rnd = np.random.default_rng(seed)
    top = [[0, 12], [6, 5], [16, 4], [27, 7], [38, 14], [50, 21.6], [60, 25.6], [65, 26.6]]
    low = [[61, 40], [50, 40.6], [38, 42], [27, 45.6], [15, 47], [5, 41]] if not open_ else [[61, 38], [52, 36.6], [42, 36.4], [32, 39], [24, 44], [14, 46], [5, 41]]
    head = top + [[69, 30], [68.6, 37], [66, 41]] + low + [[0, 28]]
    ops, white = [], []
    if open_:
        jaw = [[20, 40], [30, 41.6], [40, 45.4], [50, 50.6], [57, 53], [58, 56], [52, 57.4], [40, 54.6], [28, 51], [18, 46.6]]
        ops += [op('form', points=[[26, 40], [40, 36], [60, 37.6], [57, 53], [42, 47], [30, 43]], lo=0.93, hi=1.0, width=0.9),
                op('form', points=jaw, along=[[20, 43], [57, 55]], width=1.8, **HIDE_COAT)]
        ops += fringe(rnd, [[52, 57.4], [40, 54.6], [28, 51], [18, 46.6]], 20, lambda t: 3.0, 40, 0.8)
        white += [fang(x, 46.8 + (x - 40) * 0.42, -2.2, 2.0) for x in (38, 41, 44, 47)] + [fang(x, 36.8, 2.0, 2.0) for x in (42, 45, 48)]
    ops += [op('form', points=head, along=[[1, 20], [30, 25], [68, 33]], width=0.0, **HIDE_COAT), op('outline', points=head[1:-2], width=2.0),
            op('hatch', region=top + [[56, 28], [44, 23], [30, 15], [14, 12], [3, 20]], along=[[2, 12], [28, 10], [64, 27]], **HIDE_DARK),
            op('shadow', points=[[5, 34], [30, 38], [60, 36], [60, 43], [26, 48], [6, 44]], edge=[[5, 34], [30, 38], [60, 36]], reach=8, hi=0.95),
            #--- The snout's disc edge on, its nostrils; the wrinkles behind it.
            op('form', points=[[64, 25.8], [68.4, 27], [70.8, 32], [70, 38.4], [66.6, 41.6], [63.6, 40]], lo=0.25, hi=0.85, width=1.7),
            op('dot', at=[68.2, 31], r=1.15), op('dot', at=[67.8, 36.4], r=1.15)]
    ops += [op('outline', points=[r1([x, 25 - (60 - x) * 0.42]), r1([x - 1.6, 30 - (60 - x) * 0.3]), r1([x + 0.4, 34 - (60 - x) * 0.1])], width=1.0, weight=0.75, retrace=0) for x in (60, 56.4, 52.4)]
    ops += [op('form', points=[[27, 15.4], [31, 13.2], [36, 16.4], [34.4, 19.4], [29, 19]], lo=0.88, hi=1.0, width=1.0), op('outline', points=[[23, 12.6], [30, 10.8], [38.6, 17]], width=2.2, weight=1.0),
            op('outline', points=[[12, 26], [20, 35], [31, 38]], width=1.3, weight=0.75), op('outline', points=[[38, 26], [46, 30], [54, 31]], width=0.9, weight=0.5)]
    if not open_:
        ops.append(op('outline', points=[[32, 41], [44, 37.4], [54, 37.6], [63, 38.6]], width=1.7, weight=1.0))
    ops += fur(rnd, head, 120, 4.4, lambda x, y: 198, 0.8, 0.8, lambda x, y: 0.1 if x > 56 else 1.0)
    ops += fringe(rnd, top[:5], 46, lambda t: 8.5 * (1 - t) + 1.5, -58, 1.0) + fringe(rnd, [[38, 42], [27, 45.6], [15, 47], [5, 41]] if not open_ else [[24, 44], [14, 46], [5, 41]], 26, lambda t: 4.4, 40, 0.9)
    #--- The tusks: the lower long, curling up and back in front of the lip, the upper short; the eye.
    tip = ([50.6, 26] if not open_ else [53.6, 38])
    root = ([53, 39.6] if not open_ else [50.4, 51.6])
    mid = [(tip[0] + root[0]) / 2 + 3.6, (tip[1] + root[1]) / 2 + 1]
    white += [op('form', points=[r1([root[0] - 2, root[1]]), r1([mid[0] - 1.9, mid[1] + 0.8]), r1(tip), r1([mid[0] + 1.3, mid[1] + 0.4]), r1([root[0] + 2, root[1] + 0.4])], lo=0.0, hi=0.3, along=[r1(root), r1(mid), r1(tip)], width=1.2, passes=1),
              op('form', points=[[45, 37.6], [48, 37.4], [48.4, 33.4], [46.6, 30.6], [45.6, 34]], lo=0.0, hi=0.25, width=1.0, passes=1)]
    glint = [op('form', points=[[29.4, 16.6], [31.8, 15], [34.4, 16.8], [31.8, 18.2]], lo=0.0, hi=0.1, width=0.8, passes=1), op('dot', at=[32.2, 16.6], r=0.9)]
    #--- Moved in 6 for the mane's hair, which lies back off the card (BOAR_RIG's Head has it).
    return [card(80, 60, s, paper, [shifted(o, 6, 0) for o in part]) for s, paper, part in ((seed, HIDE, ops), (seed + 40, PAPEL, white), (seed + 80, 'ember', glint))]


def boar_small(seed, part):
    """A pricked shaggy ear; the straight tail and its tassel; the shoulder and forearm, the ham and gaskin; the shanks on their cloven trotters."""
    rnd = np.random.default_rng(seed)
    if part == 'Ear':
        ear = [[2, 20], [1, 11], [5, 2], [11, 7], [13.4, 14], [13, 20]]
        return [card(16, 22, seed, HIDE, [op('form', points=ear, along=[[7, 20], [6, 3]], width=1.7, **HIDE_DARK), op('hatch', region=[[5, 19], [5, 10], [6.4, 6], [10, 11], [10.4, 19]], along=[[7, 19], [6.4, 6]], lo=0.8, hi=1.0)]
                     + fringe(rnd, [[2, 19], [1, 11], [5, 2]], 20, lambda t: 3.0, -35, 0.9) + fringe(rnd, [[5, 2], [11, 7], [13.4, 14]], 14, lambda t: 2.2, 30, 0.8))]
    if part == 'Tail':
        ops = [op('tube', spine=[[8, 2], [5, 10], [4, 19]], width=[3.6, 2.2], ribs=0, hi=0.95)]
        ops += [op('outline', points=[[4, 17], r1([4 + rnd.uniform(-2, 2), 24]), r1([4 + rnd.uniform(-4, 4.4), 30 + rnd.uniform(-2, 3)])], width=1.0, weight=1.0, retrace=0) for _ in range(16)]
        return [card(13, 35, seed, HIDE, ops)]
    if part == 'Foreleg':
        back = [[1, 1], [1, 9], [3.6, 16], [6.6, 22], [7.4, 27], [7.2, 31]]
        front = [[22, 1], [21.6, 10], [18.6, 17], [16, 23], [14.8, 28], [14.8, 31]]
        extra = [op('outline', points=[[5, 5], [9.4, 12], [10.4, 19]], width=1.3, weight=0.8), op('outline', points=[[16, 4], [15.6, 13], [13, 20]], width=1.0, weight=0.6)]
        extra += fur(rnd, back + front[::-1], 60, 4.8, lambda x, y: 104, 0.85, 0.85) + fringe(rnd, [[1, 9], [3.6, 16], [6.6, 22]][::-1], 18, lambda t: 3.0, -40, 0.9)
        return [card(24, 33, seed, HIDE, limb(back, front, HIDE_COAT, HIDE_DARK, [[11, 0], [11, 16], [11, 31]], extra, 1.8))]
    if part == 'Hindleg':
        back = [[2, 1], [0.8, 10], [2.4, 18], [5.6, 24], [5.4, 30], [5.8, 36]]
        front = [[29, 2], [30.4, 12], [26.6, 20.6], [18.6, 26.4], [14, 31], [12.8, 35.6]]
        extra = [op('outline', points=[[9, 5], [15, 13], [15, 22], [10.6, 30]], width=1.5, weight=0.85), op('outline', points=[[22, 6], [25, 14], [21, 21]], width=1.1, weight=0.65)]
        extra += fur(rnd, back + front[::-1], 90, 5.2, lambda x, y: 114, 0.85, 0.85) + fringe(rnd, [[0.8, 10], [2.4, 18], [5.6, 24]][::-1], 22, lambda t: 3.2, -40, 0.9)
        return [card(32, 38, seed, HIDE, limb(back, front, HIDE_COAT, HIDE_DARK, [[15, 1], [13, 18], [9, 36]], extra, 1.8))]
    h = 18 if part == 'ForeLow' else 20
    back = [[1.4, 0], [2.4, 5], [2.8, h - 7], [1, h - 5.4], [2.6, h - 4]]
    front = [[8.8, 0], [8, 5], [8, h - 6.6], [9.4, h - 4.4]]
    shank = back + front[::-1]
    hoof = [[2.6, h - 4.4], [9.6, h - 4.8], [12.6, h], [3.4, h]]
    ops = [op('fill', points=shank), op('hatch', region=shank, along=[[5, 0], [5.6, h - 4]], **HIDE_DARK), op('outline', points=back, width=1.6), op('outline', points=front, width=1.6),
           op('form', points=hoof, sharp=True, lo=0.6, hi=1.0, width=1.5), op('outline', points=[[8, h - 4], [8.8, h]], width=1.4, weight=0.2)]
    ops += fur(rnd, shank, 20, 3.4, lambda x, y: 92, 0.8, 0.9)
    return [card(15, h + 2, seed, HIDE, ops)]


def drawings():
    out = [(DOG + 'BODY', "The dogs: the body; a part of FarmDog's rig.", lambda: dog_body(17720)), (DOG + 'NECK', "The dogs: the neck; a part of FarmDog's rig.", lambda: dog_neck(17721)),
           (DOG + 'HEAD', "The dogs: the head, mouth shut; a part of FarmDog's rig.", lambda: dog_head(17722, 'shut')),
           (DOG + 'HEADSNARL', "The dogs: the head snarling, the lip off the teeth; a part of FarmDog's rig.", lambda: dog_head(17722, 'snarl')),
           (DOG + 'HEADOPEN', "The dogs: the head barking or biting, the jaw dropped; a part of FarmDog's rig.", lambda: dog_head(17722, 'open'))]
    out += [(DOG + p.upper(), f"The dogs: the {p.lower()}; a part of FarmDog's rig.", lambda p=p, k=k: dog_small(17723 + k, p))
            for k, p in enumerate(('Ear', 'Tail', 'Foreleg', 'ForeLow', 'Hindleg', 'HindLow', 'Collar'))]
    out += [(BOAR + 'BODY', "The jabalí: the body and its crest; a part of Pig's rig.", lambda: boar_body(19160)), (BOAR + 'HEAD', "The jabalí: the head and tusks; a part of Pig's rig.", lambda: boar_head(19161, False)),
            (BOAR + 'HEADOPEN', "The jabalí: the head squealing, the jaw dropped; a part of Pig's rig.", lambda: boar_head(19161, True))]
    out += [(BOAR + p.upper(), f"The jabalí: the {p.lower()}; a part of Pig's rig.", lambda p=p, k=k: boar_small(19162 + k, p)) for k, p in enumerate(('Ear', 'Tail', 'Foreleg', 'ForeLow', 'Hindleg', 'HindLow'))]
    return out


def write_rig(prefix, rig, gait, reader):
    parts = {part: {k: [round(x * DENSITY + M, 1), round(y * DENSITY + M, 1)] for k, (x, y) in points.items()} for part, points in rig.items()}
    with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(Note=f"{reader}'s rig: each part's pivot (Origin) and where the next one hangs, in that part's own pixels (Density times the size seen); the legs jointed at KneeAt; "
                            'its paces in px a second. Written by tools/ballpen/beasts.py.', Parts=parts, **gait), f, indent=1)
        f.write('\n')


def build(only=()):
    write_rig(DOG, DOG_RIG, DOG_GAIT, 'FarmDog.cs')
    write_rig(BOAR, BOAR_RIG, BOAR_GAIT, 'Pig.cs')
    entries = []
    for name, note, make in drawings():
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **doc))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {})))
    upsert(entries)
    print('wrote', ' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
