"""L4's way in (PUZZLES_PLAN.md, L4-1 and L4-2): the traps of old Mesón on the repechos, the hollow jagüey under the knoll in the
monte claro, the dead cactus on the slope and the dry arm it gives for a torch; from BP473.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/traps.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from hills import leaf_cluster
from countryside import card, pole, plain, boxd
from cave import dense

#--- The hollow jagüey in its own pixels: the knot he walks along the top, the duff over the hole in it, the curtain of roots east.
JAGUEY_W, JAGUEY_H = 270, 270
KNOT = 40
DUFF = (56, 160)
CURTAIN = 44
#--- The tumba's trunk, which lies as a bridge once down: as thick as a step he takes in a jump.
TRUNK_W, TRUNK_H = 40, 300
#--- The trunk the flood jammed in the inner galleries, which lies across its sima once cut loose; how far down it the vine's turns
#--- are; the vine that stays it, and how far that drawing laps onto the trunk.
JAM_W, JAM_H, JAM_TIE = 44, 392, 46
STAY_W, STAY_H, STAY_LAP = 240, 400, 6
#--- The grieta's back wall: the notch's width and depth, and a margin either side under the ground.
CRACK = (220, 214)


def litter(rnd, W, G, n, lo=0.05, hi=0.6):
    """Dead leaves lying flat along the foot, over each other."""
    ops = []
    for _ in range(n):
        x, y = rnd.uniform(4, W - 4), rnd.uniform(G - 9, G - 1)
        a = rnd.uniform(-0.5, 0.5)
        L = rnd.uniform(5, 10)
        d = np.array([np.cos(a), np.sin(a) * 0.4]) * L
        nn = np.array([-d[1], d[0]]) * 0.4
        c = np.array([x, y])
        ops.append(op('form', points=[r1(c - d), r1(c + nn), r1(c + d), r1(c - nn)], lo=lo, hi=hi, passes=1, width=0.8))
    return ops


def fine_leaves(rnd, c, n, length):
    """The yaya's fine leaves ("yaya de hoja fina"): narrow, in sprays."""
    return leaf_cluster(rnd, np.array(c, float), n, length, spread=1.0, lo=0.1, hi=0.7)


def snare_bent(seed):
    """El lazo set: a yaya sapling rooted east, bent over in a bow, its tip held down by a peg in the litter west, the majagua cord
    from the tip to the noose hidden under the leaves. The bow is the only sign of it."""
    rnd = np.random.default_rng(seed)
    W, H = 160, 120
    G = H - 4
    ops = [op('scribble', region=dense([[118, G - 4], [146, G - 4], [150, G], [114, G]]), density=0.6)]
    bow = [[132, G], [134, G - 50], [118, 22], [80, 10], [44, 30], [24, G - 30], [20, G - 10]]
    ops.append(op('tube', spine=bow, width=[9, 4], style='groove', ribs=0.5, hi=0.75))
    for k in (2, 3, 4):
        ops += fine_leaves(rnd, bow[k], 4, 13)
    #--- The peg holding the tip: a forked stick driven in, the tip hooked under its fork.
    ops.append(pole(rnd, [14, G + 2], [22, G - 22], 4, hi=0.8))
    ops.append(op('outline', points=[[18, G - 18], [26, G - 26]], width=1.6))
    #--- The cord down from the tip to the leaves.
    ops.append(op('outline', points=[[21, G - 12], [30, G - 6], [44, G - 2]], width=1.0, weight=0.8))
    ops += litter(rnd, W, G + 2, 26)
    return [card(W, H, seed, 'brown', ops)]


def snare_up(seed):
    """El lazo sprung: the sapling whipped upright and trembling, the cord hanging from its tip with the noose drawn tight at its foot."""
    rnd = np.random.default_rng(seed)
    W, H = 110, 240
    G = H - 4
    ops = [op('scribble', region=dense([[60, G - 4], [92, G - 4], [96, G], [56, G]]), density=0.6)]
    stem = [[76, G], [78, 150], [72, 70], [62, 18]]
    ops.append(op('tube', spine=stem, width=[9, 4], style='groove', ribs=0.5, hi=0.75))
    for k in (1, 2, 3):
        ops += fine_leaves(rnd, stem[k], 4, 13)
    #--- The cord off the tip, the noose a small loop at its end on the ground, the peg pulled and lying.
    ops.append(op('outline', points=[[62, 22], [52, 80], [44, 150], [38, 200], [34, G - 14]], width=1.0, weight=0.8))
    ops.append(op('outline', points=[[28, G - 14], [34, G - 20], [40, G - 14], [34, G - 8]], closed=True, width=1.2))
    ops.append(pole(rnd, [6, G - 2], [28, G - 6], 4, hi=0.8))
    ops += litter(rnd, W, G + 2, 18)
    return [card(W, H, seed, 'brown', ops)]


def snare(seed):
    """The noose of el lazo under the litter, as the trap's own picture: a patch of dead leaves a little heaped, a loop of cord showing."""
    rnd = np.random.default_rng(seed)
    W, H = 84, 22
    G = H - 2
    ops = litter(rnd, W, G, 34, lo=0.05, hi=0.55)
    ops.append(op('outline', points=[[20, G - 3], [40, G - 7], [62, G - 4]], width=1.0, weight=0.7))
    return [card(W, H, seed, 'ocre', ops)]


def snare_shut(seed):
    """Where the noose lay once it has gone off: the leaves thrown aside, a scuffed bare patch."""
    rnd = np.random.default_rng(seed)
    W, H = 84, 22
    G = H - 2
    ops = [op('hatch', region=dense([[26, G - 3], [58, G - 4], [62, G], [22, G]]), lo=0.1, hi=0.4, spacing=3.2, angle=10)]
    ops += [o for o in litter(rnd, W, G, 30) if not 24 < o['Points'][0][0] < 60]
    return [card(W, H, seed, 'ocre', ops)]


def deadfall(seed):
    """La tumba: a dead guásima trunk stood at a grieta's lip, its roots long rotted, its top broken off; the bark in deep grooves, a
    ring of old wire grown into it. Drawn upright; it falls one way or the other about its foot."""
    rnd = np.random.default_rng(seed)
    W, H = TRUNK_W, TRUNK_H
    ops = [op('tube', spine=[[W / 2, H + 2], [W / 2 + 1, H * 0.55], [W / 2 - 1, 24]], width=[W - 2, W - 8], style='groove', ribs=0.3, hi=0.7,
              bands=[0.72])]
    #--- The broken top: splintered, a split down it.
    ops.append(op('form', points=[[6, 30], [10, 6], [16, 16], [22, 0], [27, 14], [34, 4], [35, 30]], sharp=True, lo=0.2, hi=0.8))
    ops.append(op('outline', points=[[20, 14], [21, 60], [19, 96]], width=1.2))
    #--- Its foot cut square where the rot took the roots, and a stub of one.
    ops.append(op('scribble', region=dense([[2, H - 10], [W - 2, H - 10], [W - 2, H - 1], [2, H - 1]]), density=0.7))
    for y in rnd.uniform(60, H - 40, 5):
        ops.append(op('outline', points=[r1([6, y]), r1([20, y + 3]), r1([34, y])], width=0.9, weight=0.7))
    return [card(W, H, seed, 'brown', ops)]


def jam_trunk(seed):
    """A trunk the flood drove into the inner galleries and left standing, jammed under the vault at a sima's lip: bark stripped
    in places by the stones, its head splintered, a green vine's turns round it near the top, drift caught on it. Drawn upright;
    cut loose, it falls east across the sima."""
    rnd = np.random.default_rng(seed)
    W, H = JAM_W, JAM_H
    ops = [op('tube', spine=[[W / 2, H + 2], [W / 2 - 2, H * 0.6], [W / 2 + 1, H * 0.3], [W / 2, 20]], width=[W - 2, W - 6, W - 12], style='groove', ribs=0.3, hi=0.7,
              bands=[0.3, 0.86])]
    ops.append(op('form', points=[[8, 28], [11, 8], [17, 18], [22, 2], [28, 16], [35, 6], [37, 28]], sharp=True, lo=0.2, hi=0.8))
    #--- Where the bark is gone, the pale wood.
    for y in rnd.uniform(70, H - 60, 4):
        hgt = rnd.uniform(26, 60)
        ops.append(op('form', points=[r1([12, y]), r1([24, y - 6]), r1([30, y + hgt * 0.5]), r1([22, y + hgt]), r1([13, y + hgt * 0.7])], lo=0.02, hi=0.25, passes=1, width=0.9))
    #--- The vine's turns round it, where the stay is made fast.
    for y in (JAM_TIE - 6, JAM_TIE, JAM_TIE + 7):
        ops.append(op('tube', spine=[[2, y + 3], [W / 2, y - 2], [W - 2, y + 3]], width=5, style='groove', ribs=0.5, hi=0.6))
    ops.append(op('scribble', region=dense([[2, H - 10], [W - 2, H - 10], [W - 2, H - 1], [2, H - 1]]), density=0.7))
    return [card(W, H, seed, 'brown', ops)]


def stay_vine(seed):
    """The green vine that stays the jammed trunk: taut from its turns near the trunk's head down west to a knob of the floor it
    grew round, leaves along it. A machete cuts it. The stem on brown, the leaves on moss."""
    rnd = np.random.default_rng(seed)
    W, H = STAY_W, STAY_H
    G = H - 4
    a, b = np.array([W - 4.0, H - 4 - JAM_H + JAM_TIE + 2]), np.array([34.0, G - 16])
    pts = [r1(a + (b - a) * t + [0, 10 * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 9)]
    stems = [op('tube', spine=pts, width=[7, 6, 8], style='groove', ribs=0.5, hi=0.6, contour=1.2)]
    #--- A second strand twisted round the first, leaving it and coming back.
    stems.append(op('tube', spine=[r1(np.array(p) + [5 * np.sin(k * 1.7), 5 * np.cos(k * 1.7)]) for k, p in enumerate(pts)], width=[3.5, 3], style='groove', ribs=0.5, hi=0.6))
    #--- The knob it holds to: a stub of stalagmite, the vine twice round it.
    stems.append(op('form', points=[[10, G], [14, G - 26], [26, G - 40], [42, G - 36], [54, G - 20], [58, G]], lo=0.1, hi=0.7))
    for y in (G - 22, G - 14):
        stems.append(op('tube', spine=[[12, y + 2], [34, y - 3], [56, y + 3]], width=5, style='groove', ribs=0.5, hi=0.6))
    leaves = []
    for p in pts[1:-1]:
        leaves += leaf_cluster(rnd, np.array(p, float) + rnd.normal(0, 4, 2), 3, 14, lo=0.02, hi=0.3)
    return [card(W, H, seed, 'brown', stems), card(W, H, seed + 1, 'moss', leaves)]


def deadfall_prop(seed):
    """The tumba's prop: a forked stick from the path to the trunk's side, tied with a turn of majagua; the bait under it."""
    rnd = np.random.default_rng(seed)
    W, H = 96, 140
    G = H - 4
    ops = [pole(rnd, [10, G + 2], [88, 18], 6, hi=0.75, style='groove', ribs=0.4)]
    ops.append(pole(rnd, [76, 32], [92, 8], 4, hi=0.8))
    ops.append(op('outline', points=[[82, 22], [92, 26], [84, 30], [94, 34]], closed=False, width=1.4))
    #--- The bait: a few palmiche seeds heaped at its foot.
    for x, y in ((20, G - 3), (26, G - 4), (32, G - 2), (24, G - 8)):
        ops.append(op('ball', at=[x, y], r=3))
    return [card(W, H, seed, 'brown', ops)]


#--- The jagüey's pictures reach past what holds him: roots over the knoll's top west, the crown over the knot, buttress feet east and
#--- the roots' feet into the ground; the footprint starts at (JX, JY) in them.
JX, JY, JE, JB = 44, 30, 60, 12
JW, JH = JX + JAGUEY_W + JE, JY + JAGUEY_H + JB


def at(x, y):
    return r1([x + JX, y + JY])


def knot_top(x):
    """The knot's top in the footprint: level where he walks, rounding down over the east shoulder."""
    sh = JAGUEY_W - CURTAIN + 8
    return 0.0 if x <= sh else (x - sh) ** 2 / 34.0


def jaguey_back(seed):
    """The hollow jagüey from behind: the dark inside against the knoll's cut bank, the host's rotted stump on the floor, roots up
    under the hole to climb, the curtain east rounding over its shoulder and flaring into buttresses at its foot, the knot along the
    top with roots crawling west over the knoll. The duff over the hole is its own picture (BP483), the front BP480."""
    rnd = np.random.default_rng(seed)
    W, H = JAGUEY_W, JAGUEY_H
    inner = W - CURTAIN
    ops = []
    #--- The dark inside, the bank's earth at its back, its east side the curtain's inner face.
    east = [at(inner + 4 + 6 * np.sin(t * 9.0), KNOT - 4 + (H - KNOT + 4) * t) for t in np.linspace(0, 1, 9)]
    west = [at(2 + 4 * np.sin(t * 11.0 + 1), H - (H - KNOT + 4) * t) for t in np.linspace(0, 1, 9)]
    ops.append(op('form', points=east + west, sharp=True, lo=0.5, hi=0.95, passes=4, spacing=2.4))
    ops.append(op('scribble', region=[at(16, KNOT + 8), at(inner - 8, KNOT + 8), at(inner - 8, H - 8), at(16, H - 8)], density=0.8))
    #--- The hole in the knot, dark down to the inside, under the duff.
    ops.append(op('form', points=[at(DUFF[0] - 2, 8), at(DUFF[1] + 2, 8), at(DUFF[1] + 2, KNOT + 2), at(DUFF[0] - 2, KNOT + 2)], sharp=True, lo=0.6, hi=0.95, passes=4, spacing=2.4))
    #--- The host's stump: rotted to a ragged hollow ring, a little lit from the hole above.
    ops.append(op('form', points=[at(52, H), at(56, H - 50), at(66, H - 62), at(78, H - 50), at(92, H - 66), at(106, H - 52), at(112, H)], lo=0.1, hi=0.6))
    ops.append(op('scribble', region=[at(66, H - 52), at(100, H - 54), at(96, H - 44), at(70, H - 44)], density=0.9))
    #--- The inner roots he climbs, up under the hole.
    for k, x in enumerate(np.linspace(DUFF[0] + 22, DUFF[0] + 74, 3) + rnd.uniform(-4, 4, 3)):
        pts = [at(x + 4 * np.sin(t * rnd.uniform(3, 6) + k), KNOT - 6 + (H - KNOT + 8) * t) for t in np.linspace(0, 1, 7)]
        ops.append(op('tube', spine=pts, width=[float(rnd.uniform(6, 9)), float(rnd.uniform(8, 11)), float(rnd.uniform(10, 13))], style='groove', ribs=0.45, hi=0.7))
    #--- The curtain east: roots fused into one wall, over the shoulder, splaying wider and wider into buttresses at the foot.
    for k, x in enumerate(np.linspace(inner - 6, W - 6, 6)):
        out = (x - inner) * 0.9 + rnd.uniform(4, 22)
        top = knot_top(x) + 6
        pts = [at(x - 10, top - 4), at(x, top + 16)] + [at(x + out * t ** 2.2 + 3 * np.sin(t * 6 + k), top + 16 + (H - top - 16) * t) for t in np.linspace(0.15, 1, 6)]
        pts[-1] = at(x + out + rnd.uniform(6, 16), H + 8)
        w0 = float(rnd.uniform(11, 16))
        ops.append(op('tube', spine=pts, width=[w0 * 0.8, w0, w0 * 1.1, w0 * 1.5], style='groove', ribs=0.45, hi=0.75))
    for _ in range(4):
        x = rnd.uniform(W - 10, W + JE - 14)
        ops.append(op('root', start=at(x, H + 2), angle=float(rnd.uniform(10, 50)), length=float(rnd.uniform(14, 34)), width=1.2, depth=1))
    #--- The knot along the top: fused roots lying every way, either side of the hole, its east end over the shoulder.
    for a, b in ((-6, DUFF[0] + 4), (DUFF[1] - 4, W + 8)):
        xs = np.linspace(a, b, 9)
        top = [at(x, knot_top(x) - rnd.uniform(0, 4)) for x in xs]
        under = [at(x, knot_top(x) + KNOT + rnd.uniform(-2, 10)) for x in xs[::-1]]
        ops.append(op('form', points=top + under, lo=0.15, hi=0.8))
        for x in np.arange(a + 6, b - 6, rnd.uniform(14, 22)):
            y = knot_top(x)
            ops.append(op('tube', spine=[at(x - rnd.uniform(6, 16), y + rnd.uniform(2, 10)), at(x + 2, y + rnd.uniform(14, 22)), at(x + rnd.uniform(8, 18), y + KNOT + rnd.uniform(-4, 6))],
                          width=[float(rnd.uniform(6, 10)), float(rnd.uniform(6, 9))], style='groove', ribs=0.5, hi=0.7))
    #--- Roots crawling west over the knoll's top from the knot, gripping the bank, thinning into the earth.
    for k in range(4):
        y0 = rnd.uniform(2, 10)
        ops.append(op('tube', spine=[at(rnd.uniform(8, 30), y0), at(-JX * 0.4, y0 - rnd.uniform(1, 4)), at(-JX + rnd.uniform(2, 14), y0 + rnd.uniform(0, 5))],
                      width=[float(rnd.uniform(8, 12)), 3], style='groove', ribs=0.5, hi=0.7, cap2='fray'))
    #--- The hole's rim either side of the duff, dark under its lip.
    for x in (DUFF[0], DUFF[1]):
        ops.append(op('scribble', region=[at(x - 6, 8), at(x + 6, 8), at(x + 6, KNOT), at(x - 6, KNOT)], density=0.8))
    ops += fine_leaves(rnd, at(30, -2), 5, 16) + fine_leaves(rnd, at(210, -4), 6, 16)
    return [card(JW, JH, seed, 'brown', ops)]


def jaguey_front(seed):
    """The hollow jagüey's front, drawn over him: aerial roots let down across the open side from the knot's underside, close but
    uneven, crossing and growing into each other, some ending short in frayed tips, the rest splaying out into the earth; never a
    rung across them. From outside only a glint of the page shows through a gap."""
    rnd = np.random.default_rng(seed)
    W, H = JAGUEY_W, JAGUEY_H
    ops, spines = [], []
    xs = np.linspace(6, W - CURTAIN - 4, 14) + rnd.uniform(-5, 5, 14)
    for k, x in enumerate(xs):
        y0 = KNOT - rnd.uniform(6, 14)
        reach = rnd.random() < 0.75
        y1 = H + 6 if reach else rnd.uniform(H * 0.55, H * 0.85)
        drift, amp, fr, ph = rnd.uniform(-14, 14), rnd.uniform(3, 8), rnd.uniform(3, 7), rnd.uniform(0, 6.3)
        pts = [at(x + drift * t + amp * np.sin(t * fr + ph), y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 8)]
        w0 = float(rnd.uniform(8, 15))
        if reach:
            out = rnd.choice([-1, 1]) * rnd.uniform(6, 20)
            pts[-1] = r1([pts[-1][0] + out, pts[-1][1]])
            ops.append(op('tube', spine=pts, width=[w0 * 0.8, w0, w0 * 0.9, w0 * 1.3], style='groove', ribs=0.45, hi=0.7))
        else:
            ops.append(op('tube', spine=pts, width=[w0, w0 * 0.7, 2.6], style='groove', ribs=0.45, hi=0.7, cap2='fray'))
            ops.append(op('root', start=r1([pts[-1][0], pts[-1][1] - 2]), angle=float(rnd.uniform(75, 105)), length=float(rnd.uniform(16, 36)), width=1.1, depth=1))
        spines.append(pts)
    #--- Where two met they grew into one: a fork off one root down across to its neighbour, a Y, never a rung.
    for _ in range(9):
        k = int(rnd.integers(0, len(spines) - 1))
        a, b = spines[k], spines[k + 1]
        i = int(rnd.integers(1, 5))
        p, q = np.array(a[i], float), np.array(b[min(i + 2, len(b) - 1)], float)
        ops.append(op('tube', spine=[r1(p), r1(p + (q - p) * 0.5 + [0, 10]), r1(q)], width=[6, 5, 7], style='groove', ribs=0.5, hi=0.7))
    #--- The knot's near edge: roots lying along it, wandering and overlapping, never one straight bar.
    for a, b in ((-8, 110), (70, 190), (150, W - CURTAIN + 30)):
        xs2 = np.linspace(a, b, 6)
        ops.append(op('tube', spine=[at(x, knot_top(x) + KNOT - 6 + 4 * np.sin(x / 17.0 + a)) for x in xs2], width=[8, 12, 10, 7], style='groove', ribs=0.4, hi=0.7))
    return [card(JW, JH, seed, 'brown', ops)]


def duff(seed):
    """The mat of dead leaves over the hole in the jagüey's knot, sagging a little, the dark under it between the leaves: it holds
    one who walks over it and gives under one who comes down on it (BreaksUnder)."""
    rnd = np.random.default_rng(seed)
    W, H = DUFF[1] - DUFF[0], 14
    ops = [op('form', points=[[0, 3], [W * 0.3, 6], [W * 0.7, 6], [W, 3], [W, 10], [W * 0.5, 13], [0, 10]], lo=0.5, hi=0.95, passes=4, spacing=2.4)]
    ops += litter(rnd, W, 9, 40, lo=0.05, hi=0.5)
    for x in rnd.uniform(6, W - 6, 4):
        ops.append(op('outline', points=[[x - 6, 4], [x, 7], [x + 7, 5]], width=1.0, weight=0.7))
    return [card(W, H, seed, 'ocre', ops)]


def flared(rnd, x0, x1, y0, y1, n, w=(10, 15)):
    """Roots coming down and splaying out at their feet, east and west, into the earth."""
    ops = []
    for k, x in enumerate(np.linspace(x0, x1, n)):
        out = (1 if k % 2 else -1) * rnd.uniform(6, 22)
        pts = [r1([x + 3 * np.sin(t * 5 + k), y0 + (y1 - y0) * t]) for t in (0.0, 0.3, 0.6)] + [r1([x + out * 0.6, y0 + (y1 - y0) * 0.85]), r1([x + out, y1 + 2])]
        ops.append(op('tube', spine=pts, width=[float(rnd.uniform(*w)) * 0.8, float(rnd.uniform(*w))], style='groove', ribs=0.45, hi=0.7))
    return ops


def crack(seed, W, H):
    """The tumba's grieta's back wall, seen past its open side and drawn behind the ground: earth in shadow, darkest under the lip,
    stones and roots in it, the floor lit from above so the thorns on it show."""
    rnd = np.random.default_rng(seed)
    ops = [op('form', points=[[0, 0], [W, 0], [W, H], [0, H]], sharp=True, lo=0.06, hi=0.35, passes=2, spacing=3.2, width=0.6)]
    #--- The deep shade is under the lip; the floor takes the light from above, so the black thorns on it read against it.
    edge = [r1([x, H * (0.42 + 0.1 * np.sin(x / 23.0) + 0.05 * np.sin(x / 7.0))]) for x in np.linspace(W - 2, 2, 12)]
    ops.append(op('hatch', region=[[2, 2], [W - 2, 2]] + edge, lo=0.35, hi=0.85, passes=3, spacing=2.6, angle=70))
    ops.append(op('scribble', region=boxd(4, 2, W - 4, H * 0.2), density=0.7))
    for _ in range(int(W * H / 900)):
        x, y = rnd.uniform(8, W - 8), rnd.uniform(10, H * 0.6)
        ops.append(op('pebble', at=r1([x, y]), r=round(float(rnd.uniform(3, 8)), 1), flat=round(float(rnd.uniform(0.55, 0.85)), 2)))
    for x in rnd.uniform(14, W - 14, 4):
        ops.append(op('root', start=r1([x, 2]), angle=float(rnd.uniform(80, 100)), length=float(rnd.uniform(40, 110)), width=1.3, depth=2))
    return [card(W, H, seed, 'umber', ops)]


def clear(W, H, seed):
    """Nothing drawn: what holds him where the hollow jagüey's roots are drawn, in the pictures over it."""
    return [card(W, H, seed, 'papel', [])]


def dead_cardon(seed):
    """A dead cardón on la cuesta: the ribbed column gone grey and split, its skin peeled off the wooden ribs inside, the arms broken
    off or hanging; one dry arm low on its east side breaks off for a torch (BP486TORCH, laid over it)."""
    rnd = np.random.default_rng(seed)
    W, H = 170, 380
    cx = 70
    ops = [op('scribble', region=dense([[cx - 30, H - 8], [cx + 34, H - 8], [cx + 40, H], [cx - 36, H]]), density=0.7)]
    ops.append(op('tube', spine=[[cx, H + 2], [cx + 3, 220], [cx - 2, 60], [cx + 2, 20]], width=[38, 30], style='groove', ribs=0.16, hi=0.85, cap2='fray'))
    #--- The wooden ribs showing where the skin has gone.
    for y0, y1 in ((120, 210), (260, 330)):
        for dx in (-9, 0, 9):
            ops.append(op('outline', points=[[cx + dx, y0], [cx + dx + 1, (y0 + y1) / 2], [cx + dx, y1]], width=1.6))
        ops.append(op('shadow', points=[[cx - 14, y0], [cx + 14, y0], [cx + 14, y1], [cx - 14, y1]], edge=[[cx - 14, y0], [cx + 14, y0]], reach=20, hi=0.6))
    #--- The arms: one west, broken short; one high east, hanging down dead; the low one east is the torch's.
    ops.append(op('tube', spine=[[cx - 14, 150], [cx - 46, 140], [cx - 54, 100], [cx - 52, 80]], width=[20, 16], style='groove', ribs=0.2, hi=0.85, cap2='fray'))
    ops.append(op('tube', spine=[[cx + 14, 110], [cx + 52, 104], [cx + 70, 130], [cx + 74, 170]], width=[18, 14], style='groove', ribs=0.2, hi=0.85, cap2='fray'))
    ops.append(op('form', points=[[cx + 16, 238], [cx + 30, 232], [cx + 30, 252], [cx + 16, 256]], lo=0.3, hi=0.9))
    #--- The machine in it: a socket where an arm came off.
    ops.append(op('port', at=[cx - 4, 300], r=8, ribbed=True))
    return [card(W, H, seed, 'gris', ops)]


def torch(seed):
    """A cardona torch, an arm of dry cardón broken off: the hollow ribbed wood the diary's torches were, frayed at the break, its
    head bound with cord and blackened, so it reads as a torch lying there."""
    W, H = 80, 30
    ops = [op('tube', spine=[[4, 20], [40, 15], [62, 12]], width=[12, 11], style='groove', ribs=0.18, hi=0.85, cap='fray')]
    ops.append(op('tube', spine=[[58, 13], [68, 11], [77, 10]], width=[16, 14], style='groove', ribs=0.3, hi=0.3, bands=[0.15], cap2='fray'))
    ops.append(op('form', points=[[66, 4], [77, 2], [79, 17], [66, 19]], lo=0.75, hi=1.0, passes=4, spacing=2.2))
    ops.append(op('outline', points=[[14, 18], [36, 15], [54, 13]], width=1.0, weight=0.6))
    return [card(W, H, seed, 'gris', ops)]


def thorned(rnd, a, b, w, spines=4):
    """A crooked thorny stem from a to b, in brown, with spines in pairs along it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    n = np.array([-t[1], t[0]]) / max(1e-6, np.hypot(*t))
    mid = (a + b) / 2 + n * rnd.normal(0, 4)
    ops = [op('tube', spine=[r1(a), r1(mid), r1(b)], width=[w, w * 0.45], style='groove', ribs=0.5, hi=0.6, contour=1.1)]
    for u in np.linspace(0.25, 0.9, spines):
        p = a + t * u
        for sg in (-1, 1):
            q = p + n * sg * rnd.uniform(4, 7) - t / max(1e-6, np.hypot(*t)) * 2
            ops.append(op('outline', points=[r1(p), r1(q)], width=1.0, weight=0.9))
    return ops


def shrub(seed, W, H, trunks, reach, leaf_n, flowers, fan=(16, 26), lean=0.0, bloom=1.0):
    """Thorn scrub of the dry hillsides: stems from one foot, branching crooked, sprays of fine leaves on green, the flowers on top.
    Three cards: the stems in brown, the leaves on moss, the flowers each kind on its own paper. `fan` spreads the stems apart (degrees
    between two), `lean` tips the whole bush, `bloom` is the share of tips in flower."""
    rnd = np.random.default_rng(seed)
    G = H - 3
    stems, tips = [], []
    for k in range(trunks):
        a = np.array([W / 2 + rnd.uniform(-10, 10), G + 2])
        ang = np.radians(-90 + lean + (k - (trunks - 1) / 2) * rnd.uniform(*fan))
        b = a + reach * rnd.uniform(0.55, 0.75) * np.array([np.cos(ang), np.sin(ang)])
        stems += thorned(rnd, a, b, rnd.uniform(5, 7))
        for _ in range(int(rnd.integers(2, 4))):
            ang2 = ang + rnd.uniform(-0.8, 0.8)
            c = b + reach * rnd.uniform(0.25, 0.45) * np.array([np.cos(ang2), np.sin(ang2)])
            c = np.clip(c, [24, 26], [W - 24, G - 10])
            stems += thorned(rnd, b, c, rnd.uniform(2.6, 3.6), spines=3)
            tips.append(c)
        tips.append(b)
    leaves = []
    for c in tips:
        for _ in range(leaf_n):
            p = np.clip(c + rnd.normal(0, 9, 2), [16, 18], [W - 16, G - 6])
            leaves += leaf_cluster(rnd, p, 4, 12, spread=1.0, lo=0.02, hi=0.3)
    cards = [card(W, H, seed, 'brown', [op('scribble', region=dense([[W / 2 - 14, G - 4], [W / 2 + 14, G - 4], [W / 2 + 18, H], [W / 2 - 18, H]]), density=0.7)] + stems),
             card(W, H, seed + 1, 'moss', leaves)]
    flowering = [c for c in tips if rnd.random() < bloom]
    for paper, make in flowers:
        if flowering:
            cards.append(card(W, H, seed + len(cards), paper, [o for c in flowering for o in make(rnd, c)]))
    return cards


def catkin(rnd, c, upper):
    """Marabú's flower: a hanging catkin, lilac-pink at the top, yellow below; drawn as its two halves on two cards."""
    c = np.asarray(c, float) + [rnd.uniform(-6, 6), 4]
    y0, y1 = (c[1], c[1] + 7) if upper else (c[1] + 7, c[1] + 15)
    w = 3.2 if upper else 2.6
    return [op('form', points=[r1([c[0] - w, y0]), r1([c[0] + w, y0]), r1([c[0] + w * 0.8, y1]), r1([c[0] - w * 0.8, y1])], lo=0.05, hi=0.4, passes=1, width=0.9)]


def pompom(rnd, c):
    """Aroma's flower: a small round yellow head, scented."""
    p = np.asarray(c, float) + rnd.normal(0, 6, 2)
    t = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    return [op('form', points=[r1(p + 4.2 * np.array([np.cos(a), np.sin(a)])) for a in t], lo=0.02, hi=0.3, passes=1, width=0.9)]


def marabu(seed, W=170, H=150, trunks=4, reach=120, leaf_n=3, **kw):
    """Marabú: a thicket of crooked thorny stems, feathery leaves, hanging catkins pink above and yellow below."""
    return shrub(seed, W, H, trunks, reach, leaf_n, [('crimson', lambda rnd, c: catkin(rnd, c, True)), ('ocre', lambda rnd, c: catkin(rnd, c, False))], **kw)


def aroma(seed, W=130, H=110, trunks=3, reach=80, leaf_n=2, **kw):
    """Aroma: a low thorny bush of fine leaves and round yellow flower heads."""
    return shrub(seed, W, H, trunks, reach, leaf_n, [('ocre', lambda rnd, c: pompom(rnd, c) + pompom(rnd, c))], **kw)


#--- The monte claro's back bank, where the five sit out the wait behind his line: its size, and its top along x for setting them on.
BANK = (1000, 240)


def bank_line(seed):
    """The bank's top: up from its west foot, a long uneven crown with a dip or two, down to its east foot."""
    rnd = np.random.default_rng(seed)
    W, H = BANK
    xs = np.linspace(0, W, 41)
    crown = 165 + 8 * np.sin(xs / 140 + rnd.uniform(0, 6)) + 5 * np.sin(xs / 53 + rnd.uniform(0, 6)) + rnd.normal(0, 2.0, len(xs))
    t = np.clip(np.minimum(xs / 190, (W - xs) / 150), 0, 1)
    ease = t * t * (3 - 2 * t)
    ys = (H - 4) + (crown - (H - 4)) * ease
    return [[round(float(x), 1), round(float(y), 1)] for x, y in zip(xs, ys)]


def bank(seed):
    """El monte claro's back bank: a long low rise of earth behind his line, grass along its crown, stones and roots showing in its
    face; the five sit on it through the wait (PUZZLES_PLAN.md L4-2)."""
    rnd = np.random.default_rng(seed)
    W, H = BANK
    line = bank_line(seed)
    ops = [op('ground', line=line, depth=200, lo=0.04, hi=0.5, pebbles=1.2, roots=2, hints=[])]
    ops.append(op('grass', line=line[3:-3], spacing=[12, 34], clump=[4, 9], height=[8, 22]))
    for _ in range(9):
        i = int(rnd.integers(6, len(line) - 6))
        x, y = line[i]
        ops.append(op('pebble', at=[round(x + rnd.uniform(-8, 8), 1), round(y + rnd.uniform(16, 70), 1)], r=round(float(rnd.uniform(4, 10)), 1)))
    return [card(W, H, seed, 'ocre', ops)]


DRAWINGS = [
    ('BP473SNAREBENT', 'L4: el lazo set, a yaya sapling bent over in a bow and pegged down, the cord to the noose under the leaves. Vanishes as it springs.',
     lambda: snare_bent(4731), {}),
    ('BP474SNAREUP', 'L4: el lazo sprung, the yaya whipped upright, the cord hanging from its tip, the peg pulled. Shown as it springs.', lambda: snare_up(4741), {}),
    ('BP475SNARE', 'L4: the noose of el lazo under the litter: the trap itself (HoldsFor), its ShutTexture BP476SNARESHUT.', lambda: snare(4751), {}),
    ('BP476SNARESHUT', 'L4: where the noose lay once it has gone off: leaves thrown aside, a scuffed patch.', lambda: snare_shut(4761), {}),
    ('BP477DEADFALL', 'L4: la tumba, a dead guásima trunk stood at the grieta\'s lip; it Topples west on him or east across the grieta as a bridge.',
     lambda: deadfall(4771), {}),
    ('BP478DEADFALLPROP', 'L4: the tumba\'s forked prop from the path to the trunk, the bait at its foot; breaks as the trunk goes.', lambda: deadfall_prop(4781), {}),
    ('BP479JAGUEYHOLLOW', 'L4: the hollow jagüey under the knoll from behind: the knot along the top, the duff over the hole, the stump, roots to climb.',
     lambda: jaguey_back(4791), {}),
    ('BP480JAGUEYFRONT', 'L4: the hollow jagüey\'s front, its FrontTexture: the aerial roots close across the open side, so nothing shows from outside.',
     lambda: jaguey_front(4801), {}),
    ('BP481JAGUEYKNOT', 'L4: nothing drawn; holds him on the west of the jagüey\'s knot, drawn in BP479.', lambda: clear(DUFF[0], KNOT, 4811), {}),
    ('BP482JAGUEYKNOTB', 'L4: nothing drawn; holds him on the east of the jagüey\'s knot, drawn in BP479.', lambda: clear(JAGUEY_W - DUFF[1], KNOT, 4821), {}),
    ('BP483JAGUEYDUFF', 'L4: the duff over the jagüey\'s hole: one way, and it gives under a jump (BreaksUnder).', lambda: duff(4831), {}),
    ('BP484JAGUEYCURTAIN', 'L4: nothing drawn; the jagüey\'s curtain of roots, drawn in BP479.', lambda: clear(CURTAIN, JAGUEY_H - KNOT, 4841), {}),
    ('BP487CRACK', "L4: the tumba's grieta's back wall, earth in shadow with stones and roots, behind the ground in the narrow notch.",
     lambda: crack(4871, *CRACK), {}),
    ('BP485DEADCARDON', 'L4: a dead cardón on la cuesta, grey and split, the wooden ribs showing; the low east arm is the torch\'s place.', lambda: dead_cardon(4851), {}),
    ('BP495MARABU', 'L4: marabú on the dry hillsides, thorny stems, feathery leaves, a few pink and yellow catkins; scenery.',
     lambda: marabu(4951, bloom=0.45), {}),
    ('BP496MARABUB', 'L4: marabú, a wide low thicket, its stems splayed, out of flower but for one or two; scenery.',
     lambda: marabu(4962, W=230, H=120, trunks=5, reach=110, leaf_n=4, fan=(24, 34), bloom=0.15), {}),
    ('BP587MARABUC', 'L4: marabú, tall and leaning off the slope, thorns and leaves only; scenery.',
     lambda: marabu(5871, W=150, H=200, trunks=3, reach=170, leaf_n=4, fan=(10, 16), lean=14, bloom=0.0), {}),
    ('BP588MARABUD', 'L4: marabú, a young one, two stems and full of catkins; scenery.',
     lambda: marabu(5881, W=110, H=105, trunks=2, reach=85, leaf_n=4, fan=(22, 30), lean=-8, bloom=0.8), {}),
    ('BP497AROMA', 'L4: aroma, a low thorny bush with round yellow flowers; scenery.', lambda: aroma(4971), {}),
    ('BP589AROMAB', 'L4: aroma, a broad one, sparse leaves, a few yellow heads; scenery.',
     lambda: aroma(5891, W=190, H=130, trunks=4, reach=100, leaf_n=1, fan=(26, 36), bloom=0.35), {}),
    ('BP590AROMAC', 'L4: aroma, a low dense tuft leaning downhill, out of flower; scenery.',
     lambda: aroma(5901, W=110, H=85, trunks=3, reach=62, leaf_n=4, fan=(30, 40), lean=10, bloom=0.0), {}),
    ('BP591WOODSBANK', "L4: the monte claro's back bank behind his line, grass on its crown; the five sit on it through the wait.", lambda: bank(5911), {}),
    ('BP641JAMTRUNK', 'L4: a trunk the flood jammed upright under the vault at the lip of a sima in the inner galleries; cut loose (trunk.cut) it Topples east as a bridge.',
     lambda: jam_trunk(6411), {}),
    ('BP642STAYVINE', 'L4: the green vine that stays the jammed trunk, taut down to a knob of the floor; a machete cuts it (trunk.cut).', lambda: stay_vine(6421), {}),
    ('BP486TORCH', 'L4: a cardona torch, a dry arm of the dead cardón with its head bound and blackened; the pickup on it.', lambda: torch(4861),
     {'Pad': [0, 0, 4, 0]}),  # its bound head ran off the card's right edge
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        cards = make()
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
