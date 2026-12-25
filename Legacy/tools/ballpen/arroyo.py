"""L7's first stretch, Arroyo Hondo on 25 April 1895 (CHAPTERS_PLAN.md 2026-12-04, DIARIO.md): "Las espinas nos tajaban. Los bejucos nos
ahorcaban y azotaban", a wood of jigüeras whose gourds the men empty and cut even at the mouth, and "la mancha de sangre que vi en el
camino". The thorns, marabú, aroma, lianas and the river's trees are drawn already (L1, L3, L4, L5); these are what was missing.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/arroyo.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op
from hills import leaf_cluster
from countryside import card, plain


def crooked(rnd, a, b, n, kink, droop=0.0):
    """A limb from a to b that zigzags at n knots, as a güira's does, sagging a little toward its end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    nn = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d))
    pts = [a]
    for k in range(1, n):
        t = k / n
        pts.append(a + d * t + nn * kink * (1 if k % 2 else -1) * rnd.uniform(0.5, 1.0) + np.array([0, droop * t * t]))
    pts.append(b + np.array([0, droop]))
    return pts


def tufts(rnd, pts, every, n, length):
    """Leaves in tufts at a limb's knots and between them, thicker toward its end."""
    ops, knots = [], []
    pts = np.array(pts, float)
    for i in range(1, len(pts)):
        for t in np.linspace(0, 1, every, endpoint=False):
            c = pts[i - 1] * (1 - t) + pts[i] * t
            if i == 1 and t < 0.5:
                continue
            knots.append(c)
            ops += leaf_cluster(rnd, c, int(rnd.integers(n, n + 4)), rnd.uniform(length * 0.8, length * 1.2), spread=1.3, lo=0.08, hi=0.72)
    return ops, knots


def jiguera(seed, limbs):
    """A güira, the jigüera of the diary: a short crooked trunk splitting low into long limbs that run out nearly level, crooked at every
    knot and branching, tufts of narrow leaves along them, and the round gourds growing straight off the wood. A socket grown into the
    fork. Three cards: the wood on gris, the leaves on turquesa, the gourds on leaf."""
    rnd = np.random.default_rng(seed)
    W, H = 700, 480
    fx, fy = W / 2 + rnd.uniform(-20, 20), 330
    wood = [op('tube', spine=[[W / 2, H + 4], [W / 2 - 10, 430], r1([fx + 8, 380]), r1([fx - 4, fy])], width=[48, 34], style='groove', ribs=0.4, hi=0.82,
               bands=[0.3])]
    leaves, gourds, knots = [], [], []
    for ex, ey, w in limbs:
        start = np.array([fx + np.sign(ex) * rnd.uniform(0, 10), fy + rnd.uniform(-4, 40)])
        pts = crooked(rnd, start, [fx + ex, ey], int(rnd.integers(4, 6)), rnd.uniform(14, 24), droop=rnd.uniform(6, 22))
        wood.append(op('tube', spine=[r1(p) for p in pts], width=[w, 4], style='groove', ribs=0.5, hi=0.82, cap2='fray'))
        ops, ks = tufts(rnd, pts, 2, 5, 18)
        leaves += ops
        knots += ks
        #--- A branch or two off the limb, crooked too, out and up.
        for i in rnd.choice(range(1, len(pts) - 1), size=min(2, len(pts) - 2), replace=False):
            p0 = pts[i]
            tip = p0 + np.array([np.sign(ex) * rnd.uniform(40, 110), -rnd.uniform(30, 90)])
            br = crooked(rnd, p0, tip, 3, rnd.uniform(6, 12))
            wood.append(op('tube', spine=[r1(p) for p in br], width=[max(4, w * 0.45), 2.5], style='groove', ribs=0.5, hi=0.82, cap2='fray'))
            ops, ks = tufts(rnd, br, 2, 4, 15)
            leaves += ops
            knots += ks
    #--- The gourds: off the wood itself, a short stalk each, hanging; some on the trunk, as the güira bears them.
    hangs = [knots[i] for i in rnd.choice(len(knots), size=min(11, len(knots)), replace=False)]
    hangs += [np.array([W / 2 - 22, 402.0]), np.array([fx + 22, fy + 50])]
    for c in hangs:
        r = rnd.uniform(9, 15)
        top = c + np.array([rnd.uniform(-4, 4), 6])
        at = top + np.array([0, r + 3])
        wood.append(op('outline', points=[r1(c), r1(top)], width=1.1))
        gourds.append(op('ball', at=r1(at), r=round(r, 1)))
    wood.append(op('port', at=r1([fx - 2, fy + 30]), r=10, ribbed=True))
    wood.append(op('scribble', region=[[W / 2 - 70, H - 10], [W / 2 + 74, H - 10], [W / 2 + 80, H], [W / 2 - 76, H]], density=0.75))
    return [card(W, H, seed, 'gris', wood), card(W, H, seed + 1, 'turquesa', leaves), card(W, H, seed + 2, 'leaf', gourds)]


def gourds(seed):
    """Jigüeras the men have emptied and cut even at the mouth, lying where they sat: one whole, one cut, its hollow dark, one half rolled
    over, a few seeds by them. Drawn on the ground's slant, so they lie on the plane."""
    rnd = np.random.default_rng(seed)
    W, H = 200, 70
    ops = [op('ball', at=[40, 46], r=19)]
    #--- The cut one, its mouth toward the view: the rim, the dark inside, the shell's lit edge.
    rim = [r1([112 + 20 * np.cos(a), 40 + 11 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 15)[:-1]]
    ops += [op('form', points=[[90, 42], [92, 58], [112, 66], [132, 58], [134, 42]], along=[[90, 50], [134, 50]], lo=0.1, hi=0.8, passes=2),
            op('form', points=rim, lo=0.05, hi=0.3, passes=1), op('scribble', region=[r1([112 + 15 * np.cos(a), 41 + 7 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]],
                                                                  density=1.0)]
    #--- The half rolled over, its cut edge up and the hollow showing.
    ops += [op('form', points=[[150, 50], [158, 34], [178, 30], [194, 40], [190, 58], [168, 64]], lo=0.1, hi=0.8, passes=2),
            op('scribble', region=[[160, 40], [176, 36], [186, 42], [174, 50]], density=0.9)]
    for k in range(7):
        ops.append(op('dot', at=r1([rnd.uniform(60, 190), rnd.uniform(58, 68)]), r=1.4))
    ops.append(op('shadow', points=[[18, 62], [196, 62], [196, 70], [18, 70]], edge=[[18, 62], [196, 62]], reach=8))
    return [card(W, H, seed, 'leaf', ops)]


def stain(seed):
    """'¿cómo no me inspira horror, la mancha de sangre que vi en el camino?': a stain on the path and nothing more. Lying flat on the
    plane, so drawn short and wide; soaked dark in its middle, ragged where the earth drank it, a few drops off east. On crimson."""
    rnd = np.random.default_rng(seed)
    W, H = 180, 40
    blob = []
    for a in np.linspace(0, 2 * np.pi, 23)[:-1]:
        r = rnd.uniform(0.65, 1.1) * (1.25 if rnd.uniform() < 0.2 else 1.0)
        blob.append(r1([64 + 46 * r * np.cos(a), 21 + 11 * r * np.sin(a)]))
    ops = [op('form', points=blob, lo=0.5, hi=0.95, passes=3, rim=0.2),
           op('scribble', region=[r1([60 + 24 * np.cos(a) * rnd.uniform(0.8, 1.1), 22 + 6 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]], density=1.0)]
    for x, y, r in ((122, 23, 3.6), (138, 19, 2.6), (151, 24, 2.0), (163, 20, 1.4)):
        ops.append(op('form', points=[r1([x + r * np.cos(a), y + r * 0.6 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], lo=0.6, hi=0.95, passes=2,
                      width=0.6))
    return [card(W, H, seed, 'crimson', ops)]


#--- Each limb: how far out it ends in x from the fork, the y it ends at, its width at the fork.
LIMBS_A = ((-320, 270, 20), (-230, 180, 17), (-80, 120, 13), (110, 140, 14), (250, 200, 17), (310, 290, 18))
LIMBS_B = ((-310, 250, 19), (-160, 150, 15), (40, 110, 13), (200, 170, 16), (310, 260, 19))

DRAWINGS = [
    ('BP1360JIGUERA', 'L7 Arroyo Hondo: a güira (jigüera) behind his line, long level crooked limbs, tufts of narrow leaves, gourds off the wood; '
     'gris wood, turquesa leaves, leaf gourds.', lambda: jiguera(13601, LIMBS_A), {'Mipmaps': True}),
    ('BP1361JIGUERAB', 'L7 Arroyo Hondo: a second güira, fewer limbs, as BP1360JIGUERA.', lambda: jiguera(13611, LIMBS_B), {'Mipmaps': True}),
    ('BP1362GOURDS', "L7 Arroyo Hondo: jigüeras emptied and cut even at the mouth, lying on his line. On leaf.", lambda: gourds(13621), {}),
    ('BP1363STAIN', "L7 Arroyo Hondo: the stain on the path ('la mancha de sangre que vi en el camino'), flat on the plane's near half. On crimson.",
     lambda: stain(13631), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
