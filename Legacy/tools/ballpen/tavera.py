"""L5, Rancho de Tavera (CHAPTERS_PLAN.md, DIARIO.md 14 April): the trees the diary names on the climb, "la altísima loma, de yaya de
hoja fina, majagua de Cuba, y cupey", the lechero the first jutía was curled in, and Tavera's rancho of yaguas at the foot of the lomas,
the hammock under its entrance and the wax candles. The cupey, the bagá, the naranja agria and the old camp's yaguas are L4's (cave.py).
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/tavera.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op, box
from hills import crown, leaf_cluster
from countryside import card, plain, walls, hipped, post, foot, boxd

#--- Where the jutía sits in BP889LECHERO's fork, in its pixels: the level puts the Perch there.
LECHERO_FORK = (206, 372)
#--- Tavera's rancho, in BP890RANCHO's pixels: the middle of its entrance (the chapter ends there) and the candles' flame, for the Glow.
RANCHO_DOOR = 130
RANCHO_CANDLE = (150, 268)


def fine_crown(rnd, cx, cy, rx, ry, n, length, lo=0.06, hi=0.7):
    """An open crown of small fine leaves, sky through it: sprays scattered over an oval, thicker toward its foot, no lumps."""
    ops = []
    for k in range(n):
        a, r = rnd.uniform(0, 2 * np.pi), np.sqrt(rnd.uniform(0.05, 1.0))
        c = np.array([cx + rx * r * np.cos(a), cy + ry * r * np.sin(a)])
        ops += leaf_cluster(rnd, c, int(rnd.integers(4, 7)), length * rnd.uniform(0.8, 1.2), lo=lo, hi=hi)
    return ops


def yaya(seed):
    """A yaya de hoja fina on the climb: a slender grey trunk going up crooked, a few thin limbs, an open crown of small fine leaves; a
    collar round the trunk where the machine is grown in."""
    rnd = np.random.default_rng(seed)
    W, H = 380, 640
    cx = W / 2
    ops = [op('tube', spine=[[cx, H + 4], [cx - 10, 470], [cx + 8, 330], [cx - 4, 220]], width=[24, 14], style='groove', ribs=0.55, hi=0.8, bands=[0.42])]
    for ex, ey, w in ((-120, 170, 9), (-50, 110, 8), (50, 120, 8), (120, 190, 7), (-80, 250, 6), (90, 250, 6)):
        ops.append(op('tube', spine=[r1([cx - 2, 250 + ey * 0.2]), r1([cx + ex * 0.5, (250 + ey) / 2]), r1([cx + ex, ey])], width=[w, 2.5], style='groove', ribs=0.5,
                      hi=0.8, cap2='fray'))
        #--- Twigs off each limb's end, so the leaves hang on wood.
        for k in range(3):
            a = np.radians(rnd.uniform(200, 340))
            ops.append(op('outline', points=[r1([cx + ex, ey]), r1([cx + ex + 34 * np.cos(a), ey + 30 * np.sin(a)])], width=0.9))
    ops += fine_crown(rnd, cx, 175, 140, 100, 120, 11)
    ops.append(op('scribble', region=[[cx - 40, H - 8], [cx + 46, H - 8], [cx + 50, H], [cx - 44, H]], density=0.7))
    return [card(W, H, seed, 'turquesa', ops)]


def heart(c, size, tilt):
    """A broad heart-shaped leaf hanging from its stalk at c, its point down and out."""
    a = np.radians(tilt)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    pts = [[0, 0], [-0.55, 0.15], [-0.62, 0.55], [-0.3, 0.95], [0, 1.3], [0.3, 0.95], [0.62, 0.55], [0.55, 0.15]]
    return [r1(c + R @ (np.array(p) * size)) for p in pts]


def majagua(seed):
    """A majagua de Cuba: a straight trunk in long fibres, a riveted plate on it, a domed crown with big heart-shaped leaves at its edge;
    a few of its flowers, yellow going red, on ocre stacked over it."""
    rnd = np.random.default_rng(seed)
    W, H = 500, 660
    cx = W / 2
    ops = [op('tube', spine=[[cx, H + 4], [cx + 6, 470], [cx - 4, 300]], width=[36, 26], style='groove', ribs=0.45, hi=0.78, plate=[0.3, 0.5])]
    for ex, ey in ((-170, 210), (-70, 150), (80, 140), (180, 200)):
        ops.append(op('tube', spine=[[cx - 4, 320], r1([cx + ex * 0.45, 270]), r1([cx + ex, ey])], width=[18, 9], style='groove', ribs=0.5, hi=0.78))
    lumps = [(130, 200, 100, 64), (250, 140, 130, 76), (370, 200, 100, 64), (200, 250, 110, 50), (310, 250, 110, 50)]
    ops += crown(rnd, lumps, 6, 0.1, 0.8)
    flowers = []
    for k in range(16):
        a = rnd.uniform(-np.pi, np.pi)
        cx2, cy2, rx, ry = lumps[int(rnd.integers(0, len(lumps)))]
        c = np.array([cx2 + rx * 0.98 * np.cos(a), cy2 + ry * 0.98 * np.sin(a)])
        ops.append(op('form', points=heart(c, rnd.uniform(22, 30), rnd.uniform(-40, 40)), lo=0.06, hi=0.7, passes=2))
    for k in range(7):
        cx2, cy2, rx, ry = lumps[int(rnd.integers(0, len(lumps)))]
        a = rnd.uniform(-np.pi, 0)
        fx, fy = cx2 + rx * 0.8 * np.cos(a), cy2 + ry * 0.8 * np.sin(a)
        for p in range(5):
            b = p * 2 * np.pi / 5 + rnd.uniform(-0.2, 0.2)
            tip = [fx + 13 * np.cos(b), fy + 13 * np.sin(b)]
            flowers.append(op('form', points=[r1([fx, fy]), r1([fx + 9 * np.cos(b - 0.5), fy + 9 * np.sin(b - 0.5)]), r1(tip), r1([fx + 9 * np.cos(b + 0.5), fy + 9 * np.sin(b + 0.5)])],
                              lo=0.0, hi=0.45, passes=1, width=0.8))
        flowers.append(op('dot', at=r1([fx, fy]), r=2.2))
    return [card(W, H, seed, 'turquesa', ops), card(W, H, seed + 1, 'ocre', flowers)]


def lechero(seed):
    """The lechero the first jutía is curled in ("acurrucada en un lechero"): a smooth pale trunk forking low into two limbs, the fork wide
    enough to hold her, beads of its milk at the cuts, a socket grown in under the fork; a small crown of oval leaves above."""
    rnd = np.random.default_rng(seed)
    W, H = 420, 620
    fx, fy = LECHERO_FORK
    ops = [op('tube', spine=[[fx + 4, H + 4], [fx - 8, 500], [fx, fy + 24]], width=[40, 32], style='groove', ribs=0.4, hi=0.85)]
    #--- Two limbs out of the crotch, leaning apart then turning up, and a third smaller between them.
    for a, b, c, w in (([fx - 4, fy + 22], [fx - 70, fy - 50], [fx - 120, 190], [26, 13]), ([fx + 6, fy + 22], [fx + 80, fy - 40], [fx + 118, 180], [24, 12]),
                       ([fx, fy + 16], [fx + 10, fy - 70], [fx - 6, 170], [14, 8])):
        ops.append(op('tube', spine=[a, b, c], width=w, style='groove', ribs=0.45, hi=0.85, cap2='fray'))
    ops.append(op('port', at=[fx + 2, fy + 70], r=9, ribbed=True))
    #--- The milk at two old cuts on the trunk.
    for x, y in ((fx - 14, 420), (fx + 12, 500)):
        ops.append(op('outline', points=[[x - 6, y], [x + 6, y + 2]], width=1.6))
        ops.append(op('form', points=[[x - 2, y + 3], [x + 2, y + 3], [x + 3, y + 12], [x, y + 16], [x - 3, y + 12]], lo=0.0, hi=0.2, passes=1, width=0.7))
    ops.append(op('scribble', region=[[fx - 60, H - 8], [fx + 66, H - 8], [fx + 70, H], [fx - 64, H]], density=0.7))
    lumps = [(80, 170, 76, 56), (200, 110, 100, 60), (330, 160, 80, 56), (140, 210, 66, 34), (270, 205, 70, 34)]
    return [card(W, H, seed, 'gris', ops), card(W, H, seed + 1, 'turquesa', crown(rnd, lumps, 9, 0.1, 0.78))]


def rancho(seed):
    """Tavera's rancho at night: walls of yaguas stood on end and lashed, a guano roof, the entrance open at its west end with the hammock
    hung across under it, two wax candles lit inside. Four cards: yaguas on ocre, guano on brown, the hammock on gris, the flames on ocre."""
    rnd = np.random.default_rng(seed)
    W, H = 560, 400
    G = H - 4
    x0, x1, top, side = 40, 470, 220, 56
    wall = walls(x0, x1, top, G, side, grain=90, plank=30, plinth=False)
    #--- The yaguas' fibres and their frayed feet, and the bejuco lashings across them.
    for x in range(x0 + 14, x1, 30):
        wall.append(op('outline', points=[[x + 4, top + 30], [x + 6, G - 30]], width=0.8))
        wall.append(op('outline', points=[[x - 4, G - 2], [x, G - 14], [x + 6, G - 3]], width=0.9))
    for y in (top + 40, G - 60):
        wall.append(op('tube', spine=[[x0, y], [x1, y + 2]], width=4, ribs=0.8, hi=0.7))
    #--- The entrance: dark inside, the hammock strung across it from post to post, sagging, its cords at both ends.
    d0, d1 = RANCHO_DOOR - 64, RANCHO_DOOR + 64
    wall += [op('hatch', region=boxd(d0, top + 26, d1, G), lo=0.8, hi=1.0, passes=4, spacing=2.0), op('scribble', region=boxd(d0 + 4, top + 30, d1 - 4, G), density=1.0),
             post(d0 - 4, top, G, 12), post(d1 + 4, top, G, 12), post(x1 - 4, top, G)]
    wall += foot(W, H)
    roof = hipped(rnd, (8, 500), top + 16, (150, 330, 30), side, course=17, fringe=18, hang=1.6)
    hy = top + 96
    sag = [[d0 - 2, hy], [d0 + 20, hy + 36], [RANCHO_DOOR, hy + 52], [d1 - 20, hy + 36], [d1 + 2, hy]]
    lower = [[x, y + 14] for x, y in sag[1:-1]][::-1]
    hammock = [op('form', points=[r1(p) for p in sag[1:-1] + lower], along=[r1(p) for p in sag[1:-1]], lo=0.3, hi=0.9, passes=3)]
    for p, q in ((sag[0], sag[1]), (sag[-1], sag[-2])):
        for k in range(3):
            hammock.append(op('outline', points=[r1(p), r1([q[0], q[1] + k * 6])], width=0.9))
    #--- Its weave, a few strokes across.
    for x in range(d0 + 26, d1 - 20, 12):
        hammock.append(op('outline', points=[[x, hy + 30], [x + 3, hy + 58]], width=0.7))
    cx, cy = RANCHO_CANDLE
    flames = []
    for dx in (0, 34):
        wall.append(op('form', points=box(cx + dx - 3, cy + 6, cx + dx + 3, cy + 30), sharp=True, lo=0.0, hi=0.2, passes=1))
        flames.append(op('form', points=[[cx + dx, cy - 10], [cx + dx + 4, cy - 2], [cx + dx + 2, cy + 5], [cx + dx - 2, cy + 5], [cx + dx - 4, cy - 2]], lo=0.0, hi=0.2,
                         passes=1, width=0.6))
    return [card(W, H, seed, 'ocre', wall), card(W, H, seed + 1, 'brown', roof), card(W, H, seed + 2, 'gris', hammock), card(W, H, seed + 3, 'ocre', flames)]


DRAWINGS = [
    ('BP887YAYA', 'L5: a yaya de hoja fina on the climb, "la altísima loma, de yaya de hoja fina": slender, crooked, an open crown of fine leaves. On turquesa.',
     lambda: yaya(8871), {}),
    ('BP888MAJAGUA', 'L5: a majagua de Cuba on the climb: straight trunk, riveted plate, a dome with big heart-shaped leaves, its flowers on ocre.', lambda: majagua(8881),
     {}),
    ('BP889LECHERO', 'L5: the lechero the first jutía is curled in, forked low (LECHERO_FORK), beads of milk at its cuts. On gris.', lambda: lechero(8891), {}),
    ('BP890RANCHO', "L5: Tavera's rancho of yaguas at night, the hammock across its entrance (RANCHO_DOOR), wax candles lit inside (RANCHO_CANDLE).",
     lambda: rancho(8901), {}),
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
