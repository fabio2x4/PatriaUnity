"""La cañada alta of L3 (PATRIA 3.4d, milestone 5): the stream followed up its gorge. A ceiba, yagrumas, caña brava, white
mariposas by the water, a second far wall; the raft of cañas, the batea and its basket of stones, the wheel on its branch, the
dead trunk caught in the lianas, the stake it is tied off to, the roots he climbs; a garza standing, a cartacuba, butterflies,
a guincho far off.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/canada2.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
A creature's frames are drawn side by side on one sheet, facing right.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
import canada

#--- Where the wheel hangs in BP098WHEELBRANCH, and where each liana's fork is in BP104BRANCHB: the level places by these.
WHEEL_AT = (84, 250)


def ceiba(seed):
    """A ceiba behind his line (0.8): a great grey trunk out of the top of the view on plank buttresses, worked close since 2026-12-23
    (Fabio: "more ballpen details"): shaded round in long strokes, fluted and fissured down its length, thorns and lenticels on the
    young bark, a rotted knot, lichen in blots and moss on the buttresses' backs, curujeyes seated on it, a liana down it. The trunk's
    line, the buttresses' reach and the card's size are the old drawing's, so every placement stands. Whole since 2026-12-24: over the card's
    old top (y 0) the trunk and its limbs go on into a wide flat crown, for the views that climb or draw back past it."""
    from hills import crown
    rnd = np.random.default_rng(seed)
    W, H = 760, 980
    cx = W / 2
    spine = np.array([[cx, H + 10], [cx - 12, 600], [cx + 8, 300], [cx - 4, -20]])
    line = np.polyfit(spine[:, 1], spine[:, 0], 3)
    mid = lambda y: float(np.polyval(line, max(y, -20.0)))
    half = lambda y: 59 + 16 * (y / H) + 26 * max(0.0, (y - 700) / 280) ** 2 - 22 * max(0.0, -y / 400)
    on = lambda u, y: np.array([mid(y) + u * half(y), y])
    f = lambda pts, **k: dict({'Op': 'form', 'Points': [r1(p) for p in pts]}, **k)
    o = lambda pts, w, g=0.7, **k: dict({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': round(float(w), 2), 'Weight': round(float(g), 2)}, **k)
    wood, moss, leaves, dead = [], [], [], []

    #--- Two limbs out of the top, their bark ringed and split, casting onto the trunk.
    for side in (-1, 1):
        q = [[cx + side * 30, 168], [cx + side * 160, 74], [cx + side * 300, 12], [cx + side * 380, -30]]
        up = [[cx + side * 470, -110], [cx + side * 535, -240], [cx + side * 545, -330]]
        wood.append({'Op': 'tube', 'Spine': q + up, 'Width': [52, 15], 'Style': 'groove', 'Ribs': 0.16, 'Hi': 0.8})
        for k in range(16):
            t = rnd.uniform(0.12, 0.8)
            x, y = np.interp(t, [0, 0.36, 0.76, 1], [p[0] for p in q]), np.interp(t, [0, 0.36, 0.76, 1], [p[1] for p in q])
            y += rnd.uniform(-14, 14)
            wood.append(o([[x, y], [x + side * rnd.uniform(14, 34), y - rnd.uniform(8, 18)]], 0.8, 0.6))

    #--- The buttresses, the back ones first and darker: thin walls whose crest sweeps out and down, grain fanning from the trunk to the ground.
    def wall(side, reach, top, lo, hi, x0):
        foot = cx + side * reach
        crest = []
        for t in np.linspace(0, 1, 13):
            x = x0 + (foot - x0) * t ** 1.9
            crest.append([x + rnd.normal(0, 1.6), top + (H - 14 - top) * t ** 0.78 + rnd.normal(0, 2)])
        toe = [[foot + side * 6, H - 8], [foot - side * 4, H - 2]]
        wood.append(f(crest + toe + [[x0 - side * 30, H - 2], [x0 - side * 24, top + 70]], Along=[r1(crest[0]), r1(crest[7]), r1(crest[-1])], Lo=lo, Hi=hi, Passes=3, Fine=True, Width=1.9))
        #--- Grain, each line starting on the trunk and running down inside the crest, some breaking off.
        for v in np.linspace(0.12, 0.9, 9):
            pts = [[x0 - side * 14 + (p[0] - x0 + side * 14) * v + rnd.normal(0, 1.5), p[1] + (H - p[1]) * (1 - v) * 0.55 + rnd.normal(0, 2)] for p in crest]
            a, b = sorted(rnd.choice(len(pts), 2, replace=False))
            if b - a >= 4:
                wood.append(o(pts[a:b + 1], rnd.uniform(0.7, 1.4), rnd.uniform(0.5, 0.9)))
        #--- The crest's own lit lip, and rings of growth crossing the wall.
        wood.append(o([[p[0] - side * 7, p[1] + 9] for p in crest[1:]], 1.0, 0.8))
        for k in range(6):
            p = np.array(crest[int(rnd.integers(3, 11))])
            wood.append(o([p + [-side * 6, 10], p + [-side * 16, 22 + rnd.uniform(0, 14)], p + [-side * 20, 40 + rnd.uniform(0, 14)]], 0.9, 0.6))
        #--- Moss along its back, thick near the trunk.
        for p in crest[2:9]:
            if rnd.random() < 0.7:
                moss.append({'Op': 'grass', 'Line': [r1([p[0] - 9, p[1] + 5]), r1([p[0] + 9, p[1] + 5])], 'Spacing': [2, 4], 'Clump': [2, 4], 'Height': [4, 11]})

    wall(-1, 330, 560, 0.25, 0.9, cx - 40)
    wall(1, 360, 640, 0.3, 0.95, cx + 40)

    #--- The trunk over their tops, shaded round by long strokes down it.
    ys = np.linspace(-400, H - 3, 26)
    left = [on(-1, y) + [rnd.normal(0, 1.6), 0] for y in ys]
    right = [on(1, y) + [rnd.normal(0, 1.6), 0] for y in ys]
    wood.append(f(left + right[::-1], Along=[r1(on(0, y)) for y in ys[::3]], Lo=0.05, Hi=0.62, Passes=3, Fine=True, Width=2.2))
    #--- Its flutes: hollows running up out of the gaps between buttresses, dark in their beds, dying out up the trunk.
    for u, y1, w in ((-0.62, 420, 13), (-0.2, 520, 12), (0.3, 380, 15), (0.68, 300, 14)):
        yy = np.linspace(H - 6, y1, 12)
        a = [on(u, y) + [-w * (y - y1) / (H - y1), 0] for y in yy]
        b = [on(u, y) + [w * (y - y1) / (H - y1), 0] for y in yy]
        wood.append({'Op': 'shadow', 'Points': [r1(p) for p in a + b[::-1]], 'Edge': [r1(p) for p in a], 'Reach': round(w * 1.5, 1), 'Hi': 0.9})
        wood.append(o(a, 1.3, 0.9))
    #--- Fissures: long broken lines following it, closer and heavier round its shadow side.
    for k in range(80):
        u = rnd.uniform(-0.93, 0.9)
        y0 = rnd.uniform(-10, H - 160)
        n = int(rnd.integers(4, 9))
        wander = np.cumsum(rnd.normal(0, 0.012, n))
        pts = [on(np.clip(u + wander[j], -0.95, 0.95), y0 + j * rnd.uniform(15, 24)) for j in range(n)]
        wood.append(o(pts, 0.7 + 0.8 * (u + 1) / 2, 0.45 + 0.4 * (u + 1) / 2))
    #--- Lenticels and healed rings: short arcs round the bark, in loose bands, never all the way across.
    for y in np.cumsum(rnd.uniform(16, 40, 34)):
        if y > H - 120:
            break
        for _ in range(int(rnd.integers(1, 4))):
            u = rnd.uniform(-0.85, 0.6)
            v = u + rnd.uniform(0.08, 0.32)
            wood.append(o([on(u, y), on((u + v) / 2, y + 2.5), on(v, y + rnd.uniform(-1, 1))], 0.9, 0.7))
    #--- Thorns, stout cones set thick on the upper bark, each lit on the left with its shadow under it.
    for k in range(46):
        u, y = rnd.uniform(-0.86, 0.86), rnd.uniform(20, 700) ** 1.0
        p, s = on(u, y), rnd.uniform(6, 11)
        tip = p + [u * 7, -s * 0.9]
        wood.append({'Op': 'shadow', 'Points': [r1(p + [-s, 1]), r1(p + [s, 1]), r1(p + [s + 3, s + 5]), r1(p + [-s + 3, s + 5])], 'Edge': [r1(p + [-s, 1]), r1(p + [s, 1])], 'Reach': 7, 'Hi': 0.8})
        wood.append(f([p + [-s, 2], tip, p + [s, 2], p + [0, 4]], Sharp=True, Lo=0.0, Hi=0.8, Passes=2, Width=1.1))
    #--- A limb lost long ago: the bark rolled round a rotted eye; and the socket grown in above it.
    k0 = on(0.12, 470)
    for r, w in ((34, 1.0), (27, 1.4), (20, 1.7)):
        ring = [k0 + [r * np.cos(a) * rnd.uniform(0.94, 1.05), r * 1.3 * np.sin(a) * rnd.uniform(0.94, 1.05)] for a in np.linspace(0, 2 * np.pi, 15)[:-1]]
        wood.append(f(ring, Lo=0.05, Hi=0.7, Passes=2, Width=w) if r > 20 else f(ring, Lo=0.85, Hi=1.0, Width=w))
    wood.append({'Op': 'port', 'At': r1(k0 + [0, 3]), 'R': 12, 'Ribbed': True})
    #--- The near walls, over the trunk's own foot, so it stands on them and not in a collar of them.
    wall(1, 250, 610, 0.05, 0.72, cx + 34)
    wall(-1, 215, 650, 0.04, 0.68, cx - 34)
    wall(1, 70, 740, 0.05, 0.7, cx - 6)
    #--- The dark at its foot, between the walls.
    wood.append({'Op': 'scribble', 'Region': [[cx - 200, H - 16], [cx + 220, H - 16], [cx + 240, H], [cx - 220, H]], 'Density': 0.9})
    for u in (-0.35, 0.75):
        p = on(u, H - 60)
        wood.append({'Op': 'scribble', 'Region': [r1(p + [-7, 0]), r1(p + [6, 4]), r1(p + [12, 56]), r1(p + [-12, 56])], 'Density': 0.9})

    #--- Moss down its damp side in patches, and a liana winding down the front of it.
    #--- In three colonies, small flat scabs of every size, never a row of like ones down the trunk.
    for k in range(26):
        u0, y0 = ((-0.55, 330), (-0.2, 610), (0.35, 210))[k % 3]
        p, s = on(u0 + rnd.normal(0, 0.16), y0 + rnd.normal(0, 42)), 2.5 + rnd.gamma(1.6, 2.6)
        blot = [p + [s * np.cos(a) * rnd.uniform(0.55, 1.3), s * rnd.uniform(0.8, 1.2) * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 11)[:-1]]
        moss.append(f(blot, Lo=0.05, Hi=0.5, Passes=2, Width=0.7))
    vine = [on(0.1, -330), on(-0.4, -180)] + [on(0.55 * np.sin(y / 150 + 0.6) + 0.15, y) for y in np.linspace(-20, 830, 24)]
    dead.append({'Op': 'tube', 'Spine': [r1(p) for p in vine], 'Width': [11, 6], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.9, 'Cap2': 'fray'})
    for k in range(3, 22, 2):
        p = np.array(vine[k + 2])
        s = 1 if k % 4 == 1 else -1
        d = np.array([s * 0.9, rnd.uniform(0.1, 0.6)])
        d /= np.hypot(*d)
        n, L = np.array([-d[1], d[0]]), rnd.uniform(22, 32)
        leaves.append(f([p, p + d * L * 0.3 + n * L * 0.32, p + d * L, p + d * L * 0.3 - n * L * 0.32], Along=[r1(p), r1(p + d * L)], Lo=0.05, Hi=0.7, Passes=2, Width=1.0))
        leaves.append(o([p, p + d * L * 0.9], 0.6, 0.6))
    #--- Curujeyes seated on the bark and in the limbs' forks: rosettes of strap leaves, the dead ones hanging under.
    for x, y, L in ((cx - 66, 236, 58), (cx + 62, 372, 50), (cx - 60, 610, 44), (cx + 150, 72, 54), (cx - 170, 62, 50)):
        c = np.array([x, y], float)
        for a in np.radians(rnd.permutation(np.linspace(-165, -15, 11))):
            d = np.array([np.cos(a), np.sin(a)])
            l = L * rnd.uniform(0.75, 1.1)
            tip = c + d * l + [d[0] * l * 0.35, l * 0.24]
            m, n = c + d * l * 0.6, np.array([-d[1], d[0]])
            leaves.append(f([c + n * 3, m + n * 4.5, tip, m - n * 4.5, c - n * 3], Along=[r1(c), r1(m), r1(tip)], Lo=0.03, Hi=0.7, Passes=2, Width=1.0))
        for k in range(4):
            q = c + [rnd.uniform(-9, 9), rnd.uniform(22, 40)]
            dead.append(f([c + [-3, 0], (c + q) / 2 + [4, 0], q, (c + q) / 2 + [-2, 2]], Along=[r1(c), r1(q)], Lo=0.2, Hi=0.85, Width=0.8))
    #--- Over the old card: its fissures going on up, two more limbs, and the crown that closes over them all.
    more = np.random.default_rng(seed + 9)
    for k in range(26):
        u, y0 = more.uniform(-0.88, 0.88), more.uniform(-390, -20)
        wood.append(o([on(u + more.normal(0, 0.03), y0 + j * more.uniform(12, 20)) for j in range(5)], 0.7 + 0.8 * (u + 1) / 2, 0.45 + 0.4 * (u + 1) / 2))
    limbs = [{'Op': 'tube', 'Spine': [[cx + s * 26, -120], [cx + s * 120, -230], [cx + s * 260, -330]], 'Width': [40, 16], 'Style': 'groove', 'Ribs': 0.16, 'Hi': 0.8} for s in (-1, 1)]
    lumps = [(cx - 400, -420, 210, 100), (cx + 390, -430, 215, 105), (cx - 170, -510, 220, 110), (cx + 150, -520, 230, 112), (cx - 560, -310, 120, 66), (cx + 565, -320, 120, 68),
             (cx - 330, -320, 170, 74), (cx + 330, -325, 175, 74), (cx - 90, -400, 190, 84), (cx + 120, -390, 180, 80)]
    size = {'Size': [W, H]}
    return [dict(size, Seed=seed, Paper='gris', Ops=limbs + wood), dict(size, Seed=seed + 1, Paper='lichen', Ops=moss),
            dict(size, Seed=seed + 2, Paper='brown', Ops=dead), dict(size, Seed=seed + 3, Paper='leafdark', Ops=leaves),
            dict(size, Seed=seed + 4, Paper='turquesa', Ops=crown(more, lumps, 12, 0.1, 0.75))]


def yagruma(seed, paper):
    """A yagruma: a slim ringed trunk branching like a candelabra, each branch ending in an umbrella of hand-shaped leaves, some turned to show their pale undersides."""
    rnd = np.random.default_rng(seed)
    W, H = 520, 800
    cx = W / 2
    ops = [{'Op': 'tube', 'Spine': [[cx, H + 6], [cx + 6, 500], [cx - 4, 300]], 'Width': [26, 20], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6, 'Bands': [0.15, 0.3, 0.45, 0.6, 0.75, 0.9]}]
    crowns = []
    for ex, ey in ((-130, 170), (10, 100), (140, 190)):
        end = np.array([cx + ex, ey])
        ops.append({'Op': 'tube', 'Spine': [[cx - 4, 300], r1([cx + ex * 0.4, 230]), r1(end)], 'Width': [14, 9], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6, 'Bands': [0.5]})
        crowns.append(end)
    for c in crowns:
        for k in range(9):
            a = np.radians(-190 + k * 25 + rnd.uniform(-8, 8))
            d = np.array([np.cos(a), np.sin(a) * 0.55 + 0.35])
            d = d / np.hypot(*d)
            n = np.array([-d[1], d[0]])
            L = rnd.uniform(84, 112)
            tip = c + d * L
            pale = k % 3 == 1
            ops.append({'Op': 'form', 'Points': [r1(c + n * 4), r1(c + d * L * 0.5 + n * 17), r1(tip), r1(c + d * L * 0.5 - n * 17), r1(c - n * 4)], 'Along': [r1(c), r1(tip)],
                        'Lo': 0.0 if pale else 0.08, 'Hi': 0.25 if pale else 0.75, 'Passes': 2})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def canas(seed, W, H, n, paper):
    """A clump of caña brava: culms ringed at their nodes arching out of one foot, sprays of narrow leaves at the nodes."""
    rnd = np.random.default_rng(seed)
    cx = W / 2
    ops = []
    for k in range(n):
        lean = (k - (n - 1) / 2) / max(1, n - 1) * 2
        top = np.array([cx + lean * W * 0.42 + rnd.uniform(-10, 10), rnd.uniform(0, 30)])
        base = np.array([cx + lean * 18, H + 4])
        mid = base + (top - base) * 0.5 + np.array([lean * 30, 0])
        w = rnd.uniform(9, 13)
        ops.append({'Op': 'tube', 'Spine': [r1(base), r1(mid), r1(top)], 'Width': [w, w * 0.6], 'Style': 'groove', 'Ribs': 0.2, 'Hi': 0.7,
                    'Bands': [round(t, 2) for t in np.arange(0.12, 0.95, rnd.uniform(0.11, 0.15))]})
        for t in (0.45, 0.6, 0.75, 0.9):
            p = base + (top - base) * t + np.array([lean * 30 * 4 * t * (1 - t), 0])
            for j in range(3):
                a = np.radians(rnd.uniform(-170, -10) if j else (180 if lean < 0 else 0) + rnd.uniform(-30, 30))
                d = np.array([np.cos(a), np.sin(a) * 0.4 + 0.6])
                d = d / np.hypot(*d)
                nn = np.array([-d[1], d[0]])
                L = rnd.uniform(26, 40)
                ops.append({'Op': 'form', 'Points': [r1(p), r1(p + d * L * 0.5 + nn * 3.5), r1(p + d * L), r1(p + d * L * 0.5 - nn * 3.5)], 'Lo': 0.05, 'Hi': 0.6, 'Passes': 1, 'Width': 0.9})
    ops.append({'Op': 'scribble', 'Region': [[cx - 40, H - 10], [cx + 40, H - 10], [cx + 46, H], [cx - 46, H]], 'Density': 0.9})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def mariposas(seed):
    """White mariposas by the water: stalks clasped by long leaves, each crowned with white flowers, open and in bud."""
    rnd = np.random.default_rng(seed)
    W, H = 150, 190
    ops = []
    for k in range(4):
        x = 24 + k * 34 + rnd.uniform(-6, 6)
        top = np.array([x + rnd.uniform(-10, 10), rnd.uniform(30, 70)])
        ops.append({'Op': 'tube', 'Spine': [[round(x, 1), H - 2], r1([(x + top[0]) / 2, (H + top[1]) / 2]), r1(top)], 'Width': [4, 2.5], 'Ribs': 0})
        for j, y in enumerate(np.linspace(H - 30, top[1] + 40, 3)):
            side = 1 if (j + k) % 2 else -1
            p = np.array([x + (top[0] - x) * (H - y) / (H - top[1]), y])
            tip = p + np.array([side * 38, -26])
            ops.append({'Op': 'form', 'Points': [r1(p), r1(p + [side * 18, -18]), r1(tip), r1(p + [side * 22, -6])], 'Along': [r1(p), r1(tip)], 'Lo': 0.06, 'Hi': 0.7, 'Passes': 2})
        for j in range(3):
            c = top + np.array([rnd.uniform(-12, 12), rnd.uniform(-14, 4)])
            petals = [c + 9 * np.array([np.cos(a), np.sin(a)]) for a in np.radians([-90, -18, 54, 126, 198])]
            ops.append({'Op': 'form', 'Points': [r1(p) for p in petals], 'Lo': 0.0, 'Hi': 0.12, 'Passes': 1, 'Width': 0.9})
            ops.append({'Op': 'dot', 'At': r1(c), 'R': 1.6})
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [14, 26], 'Height': [8, 18]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def raft(seed):
    """The raft of cañas: three poles lashed side by side, seen from the side as two rows, their cut ends round, lashings in three places."""
    W, H = 300, 44
    ops = []
    for y, w in ((14, 18), (30, 20)):
        ops.append({'Op': 'tube', 'Spine': [[4, y], [W - 4, y]], 'Width': w, 'Style': 'groove', 'Ribs': 0.25, 'Hi': 0.8, 'Bands': [0.2, 0.5, 0.8], 'Cap': 'socket', 'Cap2': 'socket'})
    for x in (34, 150, 266):
        ops.append({'Op': 'tube', 'Spine': [[x - 3, 2], [x + 2, 22], [x - 2, 42]], 'Width': 5, 'Ribs': 0.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def basket(W, H, seed, stones):
    """A woven basket: a rim, the weave crossing; full of stones, or a flat-bottomed batea a man stands in."""
    rnd = np.random.default_rng(seed)
    top = 12 if stones else 6
    body = [[2, top], [W - 2, top], [W - 8, H - 2], [8, H - 2]]
    ops = []
    if stones:
        for k in range(7):
            ops.append({'Op': 'pebble', 'At': [round(14 + k * (W - 28) / 6 + rnd.uniform(-4, 4), 1), round(top + rnd.uniform(-6, 2), 1)], 'R': round(rnd.uniform(7, 11), 1)})
    ops.append({'Op': 'form', 'Points': body, 'Sharp': True, 'Lo': 0.08, 'Hi': 0.6})
    for k in range(int(W / 12)):
        x = 6 + k * 12
        ops.append({'Op': 'outline', 'Points': [[x, top + 2], [x + 8, H - 4]], 'Width': 0.8})
        ops.append({'Op': 'outline', 'Points': [[x + 8, top + 2], [x, H - 4]], 'Width': 0.8})
    ops.append({'Op': 'tube', 'Spine': [[0, top], [W, top]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.85})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def wheel_branch(seed):
    """A limb out of the top of the view with a wooden wheel hung off it on an iron hook: the pulley's rope runs over it at WHEEL_AT."""
    rnd = np.random.default_rng(seed)
    W, H = 520, 300
    wx, wy = WHEEL_AT
    spine = [[530, -20], [380, 80], [220, 150], [90, 190], [20, 200]]
    ops = [canada.from_above({'Op': 'tube', 'Spine': spine, 'Width': [46, 18], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.85, 'Cap2': 'fray'})]
    ops.append({'Op': 'tube', 'Spine': [[wx + 2, 186], [wx, 210], [wx, wy - 22]], 'Width': 4, 'Ribs': 0, 'Cap': 'ball'})
    ops.append({'Op': 'port', 'At': [wx, wy], 'R': 22, 'Ribbed': True})
    for k in range(10):
        c = np.array(spine[1 + k % 3]) + np.array([rnd.uniform(-30, 30), rnd.uniform(-26, -8)])
        a = rnd.uniform(0, np.pi)
        d = np.array([np.cos(a), np.sin(a)]) * rnd.uniform(14, 20)
        n = np.array([-d[1], d[0]]) * 0.35
        ops.append({'Op': 'form', 'Points': [r1(c - d), r1(c + n), r1(c + d), r1(c - n)], 'Lo': 0.05, 'Hi': 0.6, 'Passes': 1, 'Width': 1.0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def dead_trunk(seed):
    """The dead trunk the last flood left in the lianas, on the felled trunk's recipe (Fabio, 2026-12-12: "log looks terrible"): bark over its
    round in long fissures, checked across, lit from the upper left with the core shadow under it; torn patches where the bark is off and
    the wood shows silver, the bark's edge throwing a shadow on it; the west end sawn by the flood's rocks to a round face with its rings,
    the east end snapped in splinters; a limb stub, knots, a bejuco wound round it, moss in the fissures. Card and box are the old 460x58:
    the box is what sits in the ravine's notches."""
    rnd = np.random.default_rng(seed)
    W, H = 460, 58
    x0, x1 = 14, 436
    rad = lambda x: 23.0 - 4.0 * (x - x0) / (x1 - x0)
    cyx = lambda x: 30.0 + 1.2 * np.sin(x / 70.0)
    at = lambda x, v: r1([x, cyx(x) + v * rad(x)])
    xs = np.linspace(x0, x1, 26)
    spine = [[x0, cyx(x0)], [(x0 + x1) / 2, cyx((x0 + x1) / 2)], [x1, cyx(x1)]]
    #--- The silhouette: the top, the snapped east end ragged, the underside back, round the west end face's far half.
    top = [r1([x + rnd.normal(0, 0.5), cyx(x) - rad(x) + rnd.normal(0, 0.5)]) for x in xs]
    snap = [r1([x1 + d, cyx(x1) + v * rad(x1)]) for v, d in zip(np.linspace(-1, 1, 9), (2, 9, 4, 14, 6, 12, 3, 8, 1))]
    bot = [r1([x + rnd.normal(0, 0.5), cyx(x) + rad(x) + rnd.normal(0, 0.4)]) for x in xs[::-1]]
    face_rx = 7.0
    west = [r1([x0 - face_rx * np.sin(a), cyx(x0) + rad(x0) * np.cos(a)]) for a in np.linspace(0.15, np.pi - 0.15, 9)]
    body = top + snap + bot + west
    bark = [{'Op': 'form', 'Points': body, 'Along': spine, 'Lo': 0.06, 'Hi': 0.6, 'Rim': 0.4, 'Passes': 3, 'Width': 2.0}]
    #--- Fissures along the bark, closer toward its top and foot where the round turns away, heavier in the shade.
    for v in (-0.88, -0.72, -0.52, -0.3, -0.06, 0.18, 0.4, 0.6, 0.78, 0.92):
        k0, k1 = int(rnd.integers(0, 3)), int(rnd.integers(22, 26))
        pts = [r1([x + rnd.normal(0, 1.2), cyx(x) + v * rad(x) + rnd.normal(0, 0.7)]) for x in xs[k0:k1]]
        bark.append({'Op': 'outline', 'Points': pts, 'Closed': False, 'Width': round(0.8 + 0.6 * (v + 1) / 2, 2), 'Weight': round(0.45 + 0.45 * (v + 1) / 2, 2)})
    for _ in range(44):
        x, v = rnd.uniform(x0 + 10, x1 - 8), rnd.uniform(-0.8, 0.85)
        y = cyx(x) + v * rad(x)
        bark.append({'Op': 'outline', 'Points': [r1([x, y]), r1([x + rnd.uniform(-2, 2), y + rnd.uniform(3, 7) * (1 - abs(v))])], 'Closed': False, 'Width': 0.8, 'Weight': 0.55})
    #--- The core shadow along its underside, the light bounced back at its foot; the lit top.
    bark.append({'Op': 'hatch', 'Region': [at(x, 0.25) for x in xs] + [at(x, 0.86) for x in xs[::-1]], 'Along': spine, 'Lo': 0.2, 'Hi': 0.45, 'Passes': 1})
    bark.append({'Op': 'shadow', 'Points': [at(x, -1) for x in xs] + [r1([x, cyx(x) - rad(x) + 12]) for x in xs[::-1]], 'Edge': [r1([x, cyx(x) - rad(x) - 2]) for x in xs], 'Reach': 4, 'Hi': 0.25})
    #--- A limb stub snapped short, kept on the card; two knots, one ribbed.
    bark.append({'Op': 'tube', 'Spine': [at(150, -0.8), r1([142, 3])], 'Width': [10, 8], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.8, 'Cap2': 'fray'})
    bark.append({'Op': 'port', 'At': at(232, 0.3), 'R': 6, 'Ribbed': True})

    #--- The wood: torn patches where the bark is off, grain along them, the bark's edge shading them; the west end's face and its rings;
    #--- the splinters of the east break.
    wood = []
    for a, b, v0, v1 in ((52, 128, -0.95, -0.15), (196, 262, -0.6, 0.35), (300, 352, -0.98, -0.4), (384, 432, -0.3, 0.55)):
        #--- Torn, not cut: each edge ragged in small teeth, one end running out in a long tongue of bark pulled away.
        n = 15
        ax = np.linspace(a, b, n)
        lean = rnd.uniform(0.25, 0.45)
        tear = lambda t: (max(0.0, np.sin(np.pi / 2 * t / (1 - lean))) if t < 1 - lean else max(0.0, np.cos(np.pi / 2 * min(1.0, (t - 1 + lean) / lean)))) ** 0.5
        mid = (v0 + v1) / 2
        up = [r1([x + rnd.normal(0, 1.5), cyx(x) + (mid + (v0 - mid) * tear(k / (n - 1)) * rnd.uniform(0.7, 1.0) + (0.07 if k % 2 else -0.04)) * rad(x)]) for k, x in enumerate(ax)]
        dn = [r1([x + rnd.normal(0, 1.5), cyx(x) + (mid + (v1 - mid) * tear(k / (n - 1)) * rnd.uniform(0.7, 1.0) + (-0.07 if k % 2 else 0.04)) * rad(x)]) for k, x in list(enumerate(ax))[::-1]]
        patch = up + dn
        wood.append({'Op': 'form', 'Points': patch, 'Along': [[a, cyx(a)], [b, cyx(b)]], 'Lo': 0.12, 'Hi': 0.42, 'Passes': 2, 'Width': 1.3, 'Fine': True})
        wood.append({'Op': 'shadow', 'Points': patch, 'Edge': up, 'Reach': 4, 'Hi': 0.7})
        for v in np.linspace(v0 + 0.15, v1 - 0.15, 3):
            pts = [r1([x + rnd.normal(0, 0.6), cyx(x) + v * rad(x) + rnd.normal(0, 0.4)]) for x in np.linspace(a + 10, b - 10, 5)]
            wood.append({'Op': 'outline', 'Points': pts, 'Closed': False, 'Width': 0.6, 'Weight': 0.45})
    c = np.array([x0, cyx(x0)])
    face = [r1(c + [face_rx * np.cos(a), rad(x0) * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 22, endpoint=False)]
    wood.append({'Op': 'form', 'Points': face, 'Lo': 0.1, 'Hi': 0.55, 'Passes': 2, 'Width': 1.4, 'Angle': 10})
    for r in (0.3, 0.55, 0.8):
        wood.append({'Op': 'outline', 'Points': [r1(c + [face_rx * r * np.cos(a), rad(x0) * r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], 'Closed': True, 'Width': 0.6, 'Weight': 0.55})
    wood.append({'Op': 'outline', 'Points': [r1(c), r1(c + [face_rx * 0.9, -rad(x0) * 0.5])], 'Closed': False, 'Width': 1.0, 'Weight': 0.9})
    for t in np.sort(rnd.uniform(0.08, 0.92, 7)):
        y = cyx(x1) - rad(x1) + 2 * rad(x1) * t
        w = rnd.uniform(2.6, 4.4)
        tip = [min(W - 3, x1 + rnd.uniform(8, 17)), y + rnd.uniform(-2.0, 2.0)]
        wood.append({'Op': 'form', 'Points': [r1([x1 - 6, y - w]), r1([x1 + 3, y - w * 0.5]), r1(tip), r1([x1 + 3, y + w * 0.5]), r1([x1 - 6, y + w])], 'Lo': 0.3, 'Hi': 0.7,
                     'Passes': 2, 'Width': 0.8, 'Sharp': True})

    #--- The bejuco, wound twice round it: under at the foot and over the top; its leaves, moss in the fissures.
    leaves = []
    for a in (168, 318):
        v = [at(a - 14, 1.02), at(a - 5, 0.25), at(a + 5, -0.65), at(a + 13, -1.02)]
        bark.append({'Op': 'outline', 'Points': v, 'Closed': False, 'Width': 2.2, 'Weight': 1.0, 'Shade': 0.7})
        for (px, py), (qx, qy) in zip(v[:-1], v[1:]):
            mx, my, d = (px + qx) / 2, (py + qy) / 2, rnd.choice([-1, 1])
            leaf = [r1([mx, my]), r1([mx + d * 5, my - 4]), r1([mx + d * 10, my - 3]), r1([mx + d * 6, my + 1])]
            leaves.append({'Op': 'form', 'Points': leaf, 'Along': [leaf[0], leaf[2]], 'Lo': 0.2, 'Hi': 0.8, 'Passes': 2, 'Width': 0.9})
    for _ in range(8):
        x = rnd.uniform(x0 + 30, x1 - 30)
        y = cyx(x) - rad(x) + rnd.uniform(2, 6)
        leaves.append({'Op': 'scribble', 'Region': [r1([x - 7, y + 2]), r1([x, y - 1]), r1([x + 8, y + 2]), r1([x + 2, y + 4])], 'Density': 0.8})

    write('BP099DEADTRUNKWOOD', {'Note': 'The bare wood of BP099DEADTRUNK: torn patches, the end face, the splinters; stacked over it.', 'Size': [W, H], 'Seed': seed + 1, 'Paper': 'beige', 'Ops': wood})
    write('BP099DEADTRUNKLEAVES', {'Note': 'The bejuco leaves and moss on BP099DEADTRUNK, stacked over it.', 'Size': [W, H], 'Seed': seed + 2, 'Paper': 'leafdark', 'Ops': leaves})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'snag', 'Weight': 'heavy', 'Ops': bark}


def snare(seed):
    """The lianas the trunk hung in: two out of the top of the view, each with a loop at its foot where the trunk lay, frayed where it tore."""
    rnd = np.random.default_rng(seed)
    W, H = 460, 360
    ops = []
    for x in (90, 370):
        pts = [[x + 10 * np.sin(t * 4 + x), t * (H - 40)] for t in np.linspace(0, 1, 8)]
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': [6, 4], 'Style': 'groove', 'Ribs': 0.8, 'Hi': 0.8})
        end = pts[-1]
        ops.append({'Op': 'tube', 'Spine': [r1(end), r1([end[0] - 14, end[1] + 22]), r1([end[0] + 6, end[1] + 36]), r1([end[0] + 16, end[1] + 16])], 'Width': 3.5, 'Ribs': 0.8, 'Cap2': 'fray'})
    for k in range(5):
        x = rnd.uniform(60, 400)
        ops.append({'Op': 'tube', 'Spine': [r1([x, 0]), r1([x + rnd.uniform(-8, 8), rnd.uniform(60, 160)])], 'Width': [2.6, 1.4], 'Ribs': 0, 'Cap2': 'fray'})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def roots(seed):
    """Aerial roots hanging down a rock face, to be climbed: a curtain of grooved cords crossing, drawn to repeat up and down."""
    rnd = np.random.default_rng(seed)
    W, H = 90, 240
    ops = []
    for k in range(6):
        x = 8 + k * 15 + rnd.uniform(-3, 3)
        pts = [[x + 6 * np.sin(t * 6 + k), t * (H + 20) - 10] for t in np.linspace(0, 1, 7)]
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': rnd.uniform(4, 6.5), 'Style': 'groove', 'Ribs': 0.7, 'Hi': 0.8})
    for k in range(5):
        y = rnd.uniform(20, H - 20)
        ops.append({'Op': 'tube', 'Spine': [r1([4, y]), r1([W / 2, y + rnd.uniform(-10, 10)]), r1([W - 4, y + rnd.uniform(-14, 14)])], 'Width': 3, 'Ribs': 0.6})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def stake(seed):
    """The stake on the west rim the trunk's liana is tied off to: a post with the liana wound round it and running away up."""
    W, H = 60, 120
    ops = [{'Op': 'tube', 'Spine': [[30, H + 4], [31, 40], [30, 14]], 'Width': [16, 12], 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.85, 'Cap2': 'fray'}]
    for y in (44, 54, 64):
        ops.append({'Op': 'tube', 'Spine': [[18, y + 4], [30, y - 2], [42, y + 3]], 'Width': 4, 'Ribs': 0.8})
    ops.append({'Op': 'tube', 'Spine': [[42, 46], [50, 20], [56, -6]], 'Width': 4, 'Ribs': 0.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def garza_standing(o, k):
    """A garza standing in the shallows facing right: upright (0), neck down to the water (1), flying off (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        legs = [{'Op': 'tube', 'Spine': P([[40, 70], [41, 108]]), 'Width': 2, 'Ribs': 0}, {'Op': 'tube', 'Spine': P([[48, 70], [46, 108]]), 'Width': 2, 'Ribs': 0}]
        body = {'Op': 'form', 'Points': P([[22, 58], [36, 46], [56, 46], [64, 54], [58, 66], [40, 72], [26, 68]]), 'Lo': 0.04, 'Hi': 0.35}
        if k == 0:
            neck = [[58, 50], [66, 34], [62, 20], [66, 10], [74, 8]]
            bill = [[74, 8], [90, 12]]
        else:
            neck = [[58, 50], [72, 52], [82, 66], [86, 82]]
            bill = [[86, 82], [92, 98]]
        return legs + [body, {'Op': 'tube', 'Spine': P(neck), 'Width': [6, 4], 'Ribs': 0}, {'Op': 'tube', 'Spine': P(bill), 'Width': [3, 1], 'Ribs': 0},
                       {'Op': 'dot', 'At': P([bill[0]])[0], 'R': 1.6}]
    wing = [[34, 44], [44, 10], [58, 8], [54, 44]] if k == 2 else [[34, 52], [42, 86], [56, 88], [54, 52]]
    return [{'Op': 'form', 'Points': P([[16, 50], [40, 44], [62, 46], [70, 50], [60, 56], [38, 56]]), 'Lo': 0.04, 'Hi': 0.35},
            {'Op': 'tube', 'Spine': P([[66, 48], [76, 44], [84, 46]]), 'Width': [5, 3], 'Ribs': 0},
            {'Op': 'tube', 'Spine': P([[84, 46], [96, 48]]), 'Width': [3, 1], 'Ribs': 0},
            {'Op': 'tube', 'Spine': P([[18, 52], [4, 56]]), 'Width': 2, 'Ribs': 0},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.04, 'Hi': 0.35}]


def cartacuba(o, k):
    """A cartacuba facing right: round green body, long flat bill, sitting (0, 1, bill raised on 1) and darting (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        bill = [[24, 10], [34, 9]] if k == 0 else [[24, 10], [32, 4]]
        return [{'Op': 'form', 'Points': P([[8, 22], [8, 12], [14, 6], [22, 6], [26, 12], [24, 22], [16, 26]]), 'Lo': 0.05, 'Hi': 0.6},
                {'Op': 'tube', 'Spine': P([[8, 20], [3, 26]]), 'Width': 3, 'Ribs': 0},
                {'Op': 'tube', 'Spine': P(bill), 'Width': [2.4, 1], 'Ribs': 0},
                {'Op': 'dot', 'At': P([[20, 10]])[0], 'R': 1.4},
                {'Op': 'tube', 'Spine': P([[15, 26], [15, 30]]), 'Width': 1.4, 'Ribs': 0}]
    wing = [[12, 14], [16, 2], [22, 4], [20, 14]] if k == 2 else [[12, 16], [14, 28], [20, 28], [20, 16]]
    return [{'Op': 'form', 'Points': P([[4, 16], [12, 12], [24, 12], [28, 16], [22, 20], [10, 20]]), 'Lo': 0.05, 'Hi': 0.6},
            {'Op': 'tube', 'Spine': P([[27, 15], [35, 15]]), 'Width': [2.2, 1], 'Ribs': 0},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.05, 'Hi': 0.6}]


def cartacuba_throat(o, k):
    """The cartacuba's red throat, on its own card, laid over its body (Stack)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        return [{'Op': 'form', 'Points': P([[20, 13], [25, 13], [23, 18], [19, 17]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1}]
    return [{'Op': 'form', 'Points': P([[22, 16], [27, 16], [24, 19]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1}]


def butterfly(o, k):
    """A butterfly side on, wings open (0) and closed up (1), their edges dark."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k == 0:
        wings = [[[12, 12], [2, 2], [4, 14], [12, 16]], [[14, 12], [26, 2], [24, 14], [14, 16]], [[12, 16], [6, 24], [12, 22]], [[14, 16], [20, 24], [14, 22]]]
    else:
        wings = [[[12, 12], [8, 0], [18, 0], [14, 12]], [[12, 14], [10, 20], [16, 20], [14, 14]]]
    ops = [{'Op': 'form', 'Points': P(w), 'Lo': 0.05, 'Hi': 0.45, 'Passes': 1, 'Width': 0.9} for w in wings]
    return ops + [{'Op': 'tube', 'Spine': P([[13, 10], [13, 20]]), 'Width': 2, 'Ribs': 0}]


def guincho(o, k):
    """A guincho soaring far off: broad wings level (0) or lifted at the tips (1), a fanned tail."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    tips = 18 if k == 0 else 6
    return [{'Op': 'form', 'Points': P([[4, tips], [40, 16], [50, 14], [60, 16], [96, tips], [60, 22], [52, 26], [40, 22]]), 'Lo': 0.05, 'Hi': 0.5},
            {'Op': 'form', 'Points': P([[46, 22], [42, 34], [58, 34], [54, 22]]), 'Lo': 0.05, 'Hi': 0.5},
            {'Op': 'form', 'Points': P([[50, 10], [54, 8], [56, 14]]), 'Lo': 0.05, 'Hi': 0.5}]


def cord(seed):
    """A liana as a rope draws it, one section of the strand: a thin woody cord with a slight wave, its ends on the middle so the sections meet."""
    W, H = 12, 32
    pts = [[W / 2 + 1.2 * np.sin(np.pi * t), t * H] for t in np.linspace(0, 1, 5)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': [{'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': 3.4, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.6}]}


def limb_high(seed):
    """A ceiba's high limb from the east, long and nearly level, moss along its top and a bromelia sitting on it; a liana hangs from the knot at (40, 260)."""
    rnd = np.random.default_rng(seed)
    W, H = 820, 300
    spine = [[840, 30], [640, 140], [420, 210], [220, 245], [40, 262]]
    ops = [canada.from_above({'Op': 'tube', 'Spine': spine, 'Width': [64, 24], 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.8, 'Bands': [0.3, 0.62]})]
    for k in range(18):
        t = rnd.uniform(0.1, 0.95) * (len(spine) - 1)
        i = int(t)
        p = np.array(spine[i]) + (np.array(spine[min(i + 1, len(spine) - 1)]) - np.array(spine[i])) * (t - i)
        w = 30 - 16 * t / (len(spine) - 1)
        ops.append({'Op': 'grass', 'Line': [r1(p + [-14, -w / 2]), r1(p + [14, -w / 2])], 'Spacing': [5, 9], 'Height': [4, 9], 'Clump': [2, 4]})
    ops.append({'Op': 'port', 'At': [40, 262], 'R': 9, 'Ribbed': True})
    #--- The bromelia on its back, strap leaves fanning up from the bark.
    c = np.array([380.0, 196.0])
    for ang in (-160, -135, -112, -90, -68, -45, -20):
        a = np.radians(ang + rnd.uniform(-5, 5))
        d = np.array([np.cos(a), np.sin(a)])
        n = np.array([-d[1], d[0]])
        L = rnd.uniform(26, 40)
        ops.append({'Op': 'form', 'Points': [r1(c - n * 3), r1(c + d * L * 0.5 - n * 4), r1(c + d * L), r1(c + d * L * 0.5 + n * 4), r1(c + n * 3)], 'Along': [r1(c), r1(c + d * L)], 'Lo': 0.06, 'Hi': 0.7})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def shelf(seed):
    """A rock shelf jutting from the cascade's step, flat on top to be landed on, its underside running back into the face; ferns on its lip."""
    W, H = 120, 80
    ops = [{'Op': 'scribble', 'Region': [[10, 50], [120, 40], [120, 80], [70, 80]], 'Density': 0.8},
           {'Op': 'form', 'Points': [[0, 4], [120, 2], [120, 78], [80, 66], [30, 40], [4, 22]], 'Sharp': True, 'Lo': 0.08, 'Hi': 0.75},
           {'Op': 'shadow', 'Points': [[0, 4], [120, 2], [120, 22], [0, 20]], 'Edge': [[0, 4], [120, 2]], 'Reach': 14},
           {'Op': 'grass', 'Line': [[2, 4], [118, 2]], 'Spacing': [14, 30], 'Height': [6, 14]}]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def recard(doc, paper):
    doc['Paper'] = paper
    return doc


def mirror(doc):
    """The drawing turned left for right in its own ops, for a still on his line, which draws as it is drawn (FlipX is a depth prop's)."""
    w = doc['Size'][0]
    flip = lambda p: [round(w - p[0], 1), p[1]]
    for op in doc['Ops']:
        for key in ('Spine', 'Points', 'Line', 'Region', 'Path', 'Along', 'Edge'):
            if key in op:
                op[key] = [flip(p) for p in op[key]]
        for key in ('At', 'Start'):
            if key in op:
                op[key] = flip(op[key])
        if op['Op'] == 'root' and 'Angle' in op:
            op['Angle'] = round(180 - op['Angle'], 1)
    return doc


DRAWINGS = [
    ('BP090CEIBA', 'A ceiba behind his line (0.8): fluted, fissured and thorned on plank buttresses, moss, curujeyes and a liana on it.', lambda: ceiba(901), {}),
    ('BP091YAGRUMA', 'A yagruma (0.7-0.9): a ringed candelabra, umbrellas of leaves, some pale side up. On turquesa.', lambda: yagruma(911, 'turquesa'), {}),
    ('BP091YAGRUMAGRIS', 'The yagruma on gris, for the far band.', lambda: yagruma(912, 'gris'), {}),
    ('BP092CANAS', 'A clump of caña brava in front (1.3), swaying about its foot.', lambda: canas(921, 320, 720, 7, 'ocre'), {}),
    ('BP093CANASBACK', 'A smaller clump of caña brava behind (0.8-0.9), on turquesa.', lambda: canas(931, 260, 520, 5, 'turquesa'), {}),
    ('BP094MARIPOSAS', 'White mariposas on his line by the water.', lambda: mariposas(941), {}),
    ('BP095RAFT', 'The raft of cañas on the long pool\'s rim: a floating pushable.', lambda: raft(951), {}),
    ('BP096BATEA', 'La batea: the pulley car he rides up the cascade\'s step.', lambda: basket(130, 34, 961, False), {}),
    ('BP097STONES', 'The basket of stones, the batea\'s counterweight (Ballast).', lambda: basket(100, 78, 971, True), {}),
    ('BP098WHEELBRANCH', 'A limb with the pulley\'s wooden wheel hung off it; the rope runs over WHEEL_AT.', lambda: wheel_branch(981), {}),
    ('BP099DEADTRUNK', 'The dead trunk caught in the lianas over the ravine; cut loose, a bridge across it.', lambda: dead_trunk(991),
     {'Bleed': 'LTR', 'Stack': ['BP099DEADTRUNKWOOD', 'BP099DEADTRUNKLEAVES']}),
    ('BP100SNARE', 'The lianas the dead trunk hangs in, out of the top of the view.', lambda: snare(1001), {}),
    ('BP101ROOTS', 'Aerial roots down a rock face, the climbable\'s picture, repeating down.', lambda: roots(1011), {}),
    ('BP102STAKE', 'The stake the trunk\'s liana is tied off to; E there cuts it loose.', lambda: stake(1021), {}),
    ('BP103CLIFFB', "La cañada alta's far wall (0.5), on brown.", lambda: recard(canada.cliff(1031), 'brown'), {}),
    ('BP104BRANCHB', 'A ceiba\'s limb on his line from the west, drawn mirrored, a liana hanging from its fork at (720, 400); on gris.', lambda: mirror(recard(canada.branch(1041), 'gris')), {}),
    ('BP105GARZASTAND', 'A garza standing in the shallows: upright, fishing, flying off (two); a Perch.', lambda: canada.frames(100, 112, 4, garza_standing, 'papel', 1051), {}),
    ('BP106CARTACUBA', 'A cartacuba: sitting, bill raised, darting (two); a Perch.', lambda: canada.frames(38, 32, 4, cartacuba, 'turquesa', 1061), {'Stack': ['BP107CARTATHROAT']}),
    ('BP107CARTATHROAT', "The cartacuba's red throat, stacked over BP106CARTACUBA.", lambda: canada.frames(38, 32, 4, cartacuba_throat, 'rojo', 1071), {}),
    ('BP108BUTTERFLY', 'A butterfly, wings open and closed; a Perch that Hovers at the mariposas.', lambda: canada.frames(28, 26, 2, butterfly, 'ocre', 1081), {}),
    ('BP109GUINCHO', 'A guincho soaring far off, two frames; a Flock of one.', lambda: canada.frames(100, 38, 2, guincho, 'gris', 1091), {}),
    ('BP128LIANACORD', "A liana's strand as a rope draws it: a thin woody cord, a slight wave to a section.", lambda: cord(1281), {}),
    ('BP129LIMBHIGH', "A ceiba's high limb from the east, moss and a bromelia on it; a liana hangs from its knot at (40, 260).", lambda: limb_high(1291), {}),
    ('BP130SHELF', "A rock shelf jutting from the cascade's step, landed on off the long liana.", lambda: shelf(1301), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        docs = make()
        #--- A drawing of more than one card is a list: the rest stacked over the first.
        docs = docs if isinstance(docs, list) else [docs]
        write(name, dict({'Note': note}, **docs[0]))
        stack = [f'{name}_{k}' for k in range(1, len(docs))]
        for part, doc in zip(stack, docs[1:]):
            write(part, dict({'Note': f'A card of {name}, stacked over it.'}, **doc))
        entries.append(dict({'Name': name, 'Note': note}, **extra, **({'Stack': stack} if stack else {})))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
