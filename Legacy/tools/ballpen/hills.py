"""The rest of L3 in the cañada's recipe (PATRIA 3.4d, milestone 6): the hillside, the ridge, the hilltops and the farm. The beats'
props redrawn at their old sizes (the outcrop, the thorn scrub, the dry-stone wall, the limestone stack, the gate of poles, the yard's
fence), a guásima and the limb its liana hangs from over the thorns, plátanos and a mango at the farm, its hens, and a far sierra.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/hills.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
A creature's frames are drawn side by side on one sheet, facing right.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
import canada

#--- Where the liana hangs in BP140LIMBGUASIMA: the level places by it.
GUASIMA_KNOT = (640, 250)


def leaf_cluster(rnd, c, n, length, spread=1.0, lo=0.06, hi=0.7):
    """A spray of small pointed leaves round a point, as his leaves: each a form shaded along its midrib."""
    ops = []
    for k in range(n):
        a = rnd.uniform(-np.pi, 0.2) * spread
        d = np.array([np.cos(a), np.sin(a) * 0.7])
        d = d / np.hypot(*d)
        nn = np.array([-d[1], d[0]])
        L = length * rnd.uniform(0.7, 1.2)
        tip = c + d * L
        ops.append({'Op': 'form', 'Points': [r1(c), r1(c + d * L * 0.5 + nn * L * 0.22), r1(tip), r1(c + d * L * 0.5 - nn * L * 0.22)], 'Along': [r1(c), r1(tip)],
                    'Lo': lo, 'Hi': hi, 'Passes': 1, 'Width': 0.9})
    return ops


def outcrop(seed, W=190, H=124):
    """A limestone outcrop, diente de perro: flat enough on top to stand on, its face pitted and fluted, a bromelia and grass in its cracks."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'scribble', 'Region': [[8, H - 20], [W - 6, H - 26], [W, H], [4, H]], 'Density': 0.8},
           {'Op': 'form', 'Points': [[6, H], [2, 40], [10, 10], [40, 2], [100, 4], [150, 1], [W - 6, 8], [W - 1, 50], [W - 8, H]], 'Sharp': True, 'Lo': 0.06, 'Hi': 0.7}]
    #--- Flutes the rain cut down the face, and the pits.
    for x in np.linspace(24, W - 24, 6):
        x += rnd.uniform(-6, 6)
        ops.append({'Op': 'outline', 'Points': [r1([x, 14]), r1([x + rnd.uniform(-4, 4), H * 0.5]), r1([x + rnd.uniform(-6, 6), H - 6])], 'Width': 1.0})
    for k in range(16):
        ops.append({'Op': 'dot', 'At': r1([rnd.uniform(12, W - 12), rnd.uniform(18, H - 10)]), 'R': round(rnd.uniform(1.2, 2.8), 1)})
    ops.append({'Op': 'shadow', 'Points': [[2, 6], [W - 2, 6], [W - 2, 26], [2, 26]], 'Edge': [[2, 6], [W - 2, 6]], 'Reach': 16})
    ops.append({'Op': 'grass', 'Line': [[4, 4], [W - 4, 5]], 'Spacing': [20, 40], 'Height': [6, 14]})
    ops += leaf_cluster(rnd, np.array([W - 30.0, 6.0]), 6, 22, lo=0.08, hi=0.75)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def thorns(seed, W=224, H=72):
    """Thorn scrub, aroma and zarza: a tangle of green stems in pen contours bristling with spines, tiny leaves, a few round yellow flowers;
    green so it reads against a dark pit (Fabio, 2026-11-10: green, with borders in the ballpen style)."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'form', 'Points': [[6, H - 16], [W * 0.3, H - 22], [W * 0.6, H - 18], [W - 6, H - 20], [W - 2, H], [2, H]], 'Lo': 0.2, 'Hi': 0.6}]
    for k in range(14):
        x0 = rnd.uniform(6, W - 6)
        a = np.radians(rnd.uniform(-160, -20))
        L = rnd.uniform(36, 70)
        p0 = np.array([x0, H - 2.0])
        p1 = p0 + L * 0.5 * np.array([np.cos(a), np.sin(a)]) + rnd.uniform(-8, 8, 2)
        p2 = p0 + L * np.array([np.cos(a + rnd.uniform(-0.5, 0.5)), np.sin(a)])
        p2[1] = max(p2[1], 4)
        ops.append({'Op': 'tube', 'Spine': [r1(p0), r1(p1), r1(p2)], 'Width': [10, 4], 'Ribs': 0.6, 'Style': 'groove', 'Hi': 0.3, 'Contour': 1.0})
        #--- Spines in pairs along it.
        for t in np.linspace(0.2, 0.95, 5):
            p = p0 + (p2 - p0) * t
            for s in (-1, 1):
                q = p + np.array([s * 6, -4 + rnd.uniform(-2, 2)])
                ops.append({'Op': 'tube', 'Spine': [r1(p), r1(q)], 'Width': [1.2, 0.4], 'Ribs': 0})
        if k % 3 == 0:
            ops.append({'Op': 'form', 'Points': [r1(p2 + [-4, 0]), r1(p2 + [0, -4]), r1(p2 + [4, 0]), r1(p2 + [0, 4])], 'Lo': 0.0, 'Hi': 0.2, 'Passes': 1, 'Width': 0.8})
    for k in range(20):
        c = np.array([rnd.uniform(8, W - 8), rnd.uniform(10, H - 14)])
        ops += leaf_cluster(rnd, c, 2, 8, lo=0.05, hi=0.4)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'moss', 'Ops': ops}


def wall(seed, W=360, H=72):
    """A dry-stone wall on the ridge, la cerca: field stones laid without mortar, the big ones at its foot, weeds along its top."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'scribble', 'Region': [[0, H - 8], [W, H - 8], [W, H], [0, H]], 'Density': 0.9}]
    y, rows = H - 2.0, []
    for h in (22, 18, 16, 14):
        rows.append((y - h, y))
        y -= h - 2
    for r, (y0, y1) in enumerate(rows):
        x = rnd.uniform(-16, 0) + (10 if r % 2 else 0)
        inset = r * 6
        while x < W:
            w = rnd.uniform(26, 48) * (1.15 if r == 0 else 1.0)
            a, b = max(x, inset), min(x + w, W - inset)
            if b - a > 10:
                pts = [[a + 2, y1], [a, (y0 + y1) / 2 + rnd.uniform(-3, 3)], [a + 4, y0 + rnd.uniform(0, 3)], [(a + b) / 2, y0 + rnd.uniform(-2, 2)],
                       [b - 3, y0 + rnd.uniform(0, 4)], [b, (y0 + y1) / 2 + rnd.uniform(-3, 3)], [b - 2, y1]]
                ops.append({'Op': 'form', 'Points': [r1(p) for p in pts], 'Lo': 0.06, 'Hi': 0.65})
            x += w + rnd.uniform(1, 3)
    ops.append({'Op': 'grass', 'Line': [[24, y + 2], [W - 24, y + 2]], 'Spacing': [16, 40], 'Height': [6, 16]})
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [12, 30], 'Height': [8, 18]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def stack(seed, W=172, H=536):
    """A stack of dry limestone, a little mogote, taller than the view from the path: bedded in layers, fluted, pitted, ferns in its ledges, flat on top."""
    rnd = np.random.default_rng(seed)
    left = [[10, H], [4, H * 0.75], [12, H * 0.5], [6, H * 0.25], [10, 20], [16, 2]]
    right = [[W - 14, 2], [W - 6, 30], [W - 12, H * 0.3], [W - 4, H * 0.55], [W - 10, H * 0.8], [W - 4, H]]
    ops = [{'Op': 'form', 'Points': [r1(p) for p in left + right], 'Sharp': True, 'Lo': 0.06, 'Hi': 0.7}]
    #--- The beds, each with a dark undercut, and the flutes between.
    for y in np.arange(60, H - 30, 70) + rnd.uniform(-10, 10, len(np.arange(60, H - 30, 70))):
        ops.append({'Op': 'shadow', 'Points': [[8, y], [W - 6, y + rnd.uniform(-4, 4)], [W - 6, y + 14], [8, y + 14]], 'Edge': [[8, y], [W - 6, y]], 'Reach': 12})
        a, b = rnd.uniform(8, 40), rnd.uniform(W - 50, W - 6)
        ops.append({'Op': 'outline', 'Points': [r1([a, y + rnd.uniform(-2, 2)]), r1([(a + b) / 2, y + rnd.uniform(-5, 5)]), r1([b, y])], 'Width': 1.2})
        if rnd.uniform() < 0.6:
            ops += leaf_cluster(rnd, np.array([rnd.uniform(30, W - 30), y]), 4, 16)
    for k in range(30):
        ops.append({'Op': 'dot', 'At': r1([rnd.uniform(16, W - 16), rnd.uniform(24, H - 16)]), 'R': round(rnd.uniform(1.2, 2.6), 1)})
    ops.append({'Op': 'port', 'At': [W * 0.62, H * 0.42], 'R': 11, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def stack_top(seed, W=172, H=18):
    """The stack's flat top alone, the one-way ledge: the rock's last bed, grass along it."""
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris',
            'Ops': [{'Op': 'form', 'Points': [[14, 4], [W - 14, 3], [W - 10, H - 1], [12, H - 1]], 'Sharp': True, 'Lo': 0.05, 'Hi': 0.5},
                    {'Op': 'grass', 'Line': [[18, 5], [W - 18, 4]], 'Spacing': [14, 30], 'Height': [3, 6]}]}


def post(x0, x1, top, bottom, fork=False):
    """A post of rough wood, a horcón with its fork when asked."""
    ops = [{'Op': 'tube', 'Spine': [[(x0 + x1) / 2, bottom + 4], [(x0 + x1) / 2 + 1, top]], 'Width': [x1 - x0, (x1 - x0) * 0.85], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8,
            'Cap2': 'fray'}]
    if fork:
        c = (x0 + x1) / 2
        for s in (-1, 1):
            ops.append({'Op': 'tube', 'Spine': [[c, top + 14], [c + s * 8, top - 2]], 'Width': [(x1 - x0) * 0.5, (x1 - x0) * 0.35], 'Ribs': 0, 'Cap2': 'fray'})
    return ops


def pole(a, b, w):
    return {'Op': 'tube', 'Spine': [r1(a), r1(b)], 'Width': w, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.85, 'Bands': [0.3, 0.7], 'Cap': 'socket', 'Cap2': 'socket'}


def gate(seed, shut, W=150, H=162):
    """The farm gate, a talanquera: two posts and four poles slid through them, shut; open, the poles slid out and lying at the posts' foot."""
    ops = post(0, 22, 4, H) + post(W - 22, W, 4, H)
    if shut:
        for y in (30, 64, 98, 132):
            ops.append(pole([6, y], [W - 6, y + 2], 12))
    else:
        for k in range(4):
            ops.append(pole([40 + k * 14, H - 6], [W - 26, 30 + k * 12], 11))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def fence(seed, W=320, H=210):
    """The yard's fence on its sunk floor: three horcones, the middle rail broken short of each end post so the bays stay open; the top rail is BP139."""
    ops = post(0, 20, 22, H, True) + post(W / 2 - 10, W / 2 + 10, 22, H, True) + post(W - 20, W, 22, H, True)
    ops.append(pole([W / 2 - 92, 110], [W / 2 + 92, 112], 10))
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [12, 26], 'Height': [8, 20]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def rail_top(seed, W=320, H=18):
    """The yard fence's top rail, the one-way ledge: one long pole lashed to the forks."""
    ops = [pole([2, 9], [W - 2, 9], 14)]
    for x in (10, W / 2, W - 10):
        ops.append({'Op': 'tube', 'Spine': [[x - 4, 1], [x + 2, 9], [x - 3, 17]], 'Width': 3, 'Ribs': 0.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def limb_guasima(seed):
    """A guásima's crooked limb from the west over the thorns, low and zigzagging, clusters of small toothed leaves and warty fruit; a liana hangs from its knot."""
    rnd = np.random.default_rng(seed)
    W, H = 720, 300
    kx, ky = GUASIMA_KNOT
    spine = [[-30, 10], [140, 90], [260, 70], [400, 170], [520, 200], [kx, ky], [700, 236]]
    ops = [canada.from_above({'Op': 'tube', 'Spine': spine, 'Width': [58, 16], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.85, 'Bands': [0.35, 0.7], 'Cap2': 'fray'})]
    for x, y, a in ((200, 82, -100), (330, 120, -70), (460, 186, -120), (590, 226, -80)):
        end = [x + 70 * np.cos(np.radians(a)), y + 70 * np.sin(np.radians(a))]
        ops.append({'Op': 'tube', 'Spine': [[x, y], r1([(x + end[0]) / 2 + 8, (y + end[1]) / 2]), r1(end)], 'Width': [9, 3], 'Ribs': 0, 'Cap2': 'fray'})
        ops += leaf_cluster(rnd, np.array(end), 9, 26)
        ops.append({'Op': 'ball', 'At': r1(np.array(end) + [6, 8]), 'R': 5})
    for k in range(16):
        t = rnd.uniform(0.1, 0.9) * (len(spine) - 1)
        i = int(t)
        c = np.array(spine[i], float) + (np.array(spine[i + 1]) - np.array(spine[i])) * (t - i) + [0, -14]
        ops += leaf_cluster(rnd, c, 6, 22)
    ops.append({'Op': 'port', 'At': [kx, ky], 'R': 8, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def crown(rnd, lumps, leaves, paper_lo=0.1, paper_hi=0.8):
    """A broad-leaved crown: overlapping lumps, each shaded on its own and dark at its foot, small leaves breaking every edge."""
    ops = []
    for cx, cy, rx, ry in lumps:
        pts = [r1([cx + rx * np.cos(a) * rnd.uniform(0.9, 1.08), cy + ry * np.sin(a) * rnd.uniform(0.9, 1.08)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': paper_lo, 'Hi': paper_hi, 'Passes': 2})
        ops.append({'Op': 'scribble', 'Region': [[cx - rx * 0.8, cy + ry * 0.55], [cx + rx * 0.8, cy + ry * 0.55], [cx + rx * 0.5, cy + ry * 0.95], [cx - rx * 0.5, cy + ry * 0.95]], 'Density': 0.6})
        for k in range(leaves):
            a = rnd.uniform(-np.pi, np.pi)
            ops += leaf_cluster(rnd, np.array([cx + rx * np.cos(a) * 0.95, cy + ry * np.sin(a) * 0.95]), 2, 18, lo=0.1, hi=0.8)
    return ops


def guasima(seed):
    """A guásima behind (0.85): a short crooked trunk splitting low into spreading limbs, a wide flat crown in lumps."""
    rnd = np.random.default_rng(seed)
    W, H = 640, 640
    cx = W / 2
    ops = [{'Op': 'tube', 'Spine': [[cx, H + 6], [cx - 10, 470], [cx + 14, 360]], 'Width': [50, 40], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.75}]
    for ex, ey in ((-230, 200), (-110, 150), (80, 140), (230, 190)):
        ops.append({'Op': 'tube', 'Spine': [[cx + 14, 360], r1([cx + ex * 0.45, 300]), r1([cx + ex, ey])], 'Width': [24, 12], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.75})
    lumps = [(110, 200, 100, 60), (230, 150, 120, 70), (370, 140, 130, 72), (510, 190, 110, 62), (300, 230, 150, 56), (170, 250, 80, 40), (450, 250, 90, 40)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops + crown(rnd, lumps, 10)}


def platano(seed, W, H, paper, bunch):
    """A plátano: the pseudo-stem in sheaths, long paddle leaves rising and bowing over, torn along their ribs; a bunch and its bell hanging if asked."""
    rnd = np.random.default_rng(seed)
    cx = W / 2
    top = H * 0.6
    ops = [{'Op': 'tube', 'Spine': [[cx, H + 6], [cx + 4, H * 0.75], [cx - 2, top]], 'Width': [W * 0.1, W * 0.07], 'Style': 'groove', 'Ribs': 0.7, 'Hi': 0.7}]
    if bunch:
        stalk = [[cx + 2, top + 6], [cx + 36, top + 30], [cx + 48, top + 110]]
        ops.append({'Op': 'tube', 'Spine': stalk, 'Width': 5, 'Ribs': 0})
        for k in range(5):
            y = top + 34 + k * 15
            ops.append({'Op': 'form', 'Points': [r1([cx + 30, y]), r1([cx + 58, y - 5]), r1([cx + 66, y + 7]), r1([cx + 34, y + 11])], 'Lo': 0.1, 'Hi': 0.7, 'Passes': 2})
        ops.append({'Op': 'form', 'Points': [r1([cx + 42, top + 112]), r1([cx + 56, top + 114]), r1([cx + 52, top + 150]), r1([cx + 46, top + 152])], 'Lo': 0.3, 'Hi': 0.95})
    for ang in (-142, -118, -99, -83, -64, -40):
        a = np.radians(ang + rnd.uniform(-5, 5))
        L = H * rnd.uniform(0.4, 0.48) * (1.15 if -110 < ang < -70 else 1.0)
        base = np.array([cx, top])
        #--- Up and out, then bowing over under its own weight.
        pts = [base + L * t * np.array([np.cos(a), np.sin(a)]) + np.array([0, 0.5 * L * t ** 2.6]) for t in np.linspace(0, 1, 8)]
        n = [np.array([-(q - p)[1], (q - p)[0]]) / max(1e-6, np.hypot(*(q - p))) for p, q in zip(pts, pts[1:])]
        n.append(n[-1])
        wide = [L * 0.085 * min(1.0, 2.2 * np.sin(np.pi * i / 7) + 0.05) for i in range(8)]
        side_a = [pts[i] + n[i] * wide[i] for i in range(8)]
        side_b = [pts[i] - n[i] * wide[i] for i in range(8)]
        ops.append({'Op': 'form', 'Points': [r1(p) for p in side_a + side_b[::-1]], 'Along': [r1(p) for p in pts], 'Lo': 0.05, 'Hi': 0.7})
        #--- The tears: dark cuts from the edge to the rib.
        for i in (2, 3, 4, 5, 6):
            if rnd.uniform() < 0.55:
                ops.append({'Op': 'outline', 'Points': [r1(side_a[i] if rnd.uniform() < 0.5 else side_b[i]), r1(pts[i])], 'Width': 1.0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def mango(seed):
    """A mango behind the bohío (0.8): a short thick trunk, a dense dome of lance leaves in lumps, dark under its eaves."""
    rnd = np.random.default_rng(seed)
    W, H = 600, 560
    cx = W / 2
    ops = [{'Op': 'tube', 'Spine': [[cx, H + 6], [cx + 8, 420], [cx - 6, 300]], 'Width': [62, 48], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.75}]
    for s in (-1, 1):
        ops.append({'Op': 'tube', 'Spine': [[cx, 330], [cx + s * 90, 270], [cx + s * 170, 250]], 'Width': [26, 14], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.75})
    lumps = [(300, 90, 120, 70), (170, 150, 110, 80), (430, 150, 115, 80), (90, 260, 80, 66), (510, 260, 80, 66), (230, 260, 120, 70), (380, 270, 120, 66), (300, 190, 130, 80)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops + crown(rnd, lumps, 12, 0.15, 0.85)}


def gallina(o, k):
    """A hen facing right: standing (0), pecking (1), running off with wings out (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    body = [[6, 18], [14, 12], [26, 12], [32, 8], [38, 10], [36, 20], [28, 28], [14, 28]]
    if k == 1:
        body = [[6, 14], [14, 12], [26, 14], [34, 22], [38, 30], [32, 30], [24, 28], [12, 26]]
    if k >= 2:
        body = [[4, 20], [14, 14], [28, 14], [36, 12], [40, 16], [34, 22], [24, 26], [10, 26]]
    ops = [{'Op': 'form', 'Points': P(body), 'Lo': 0.06, 'Hi': 0.6}]
    #--- The tail up, the eye, the beak.
    ops.append({'Op': 'form', 'Points': P([[8, 18], [2, 6], [6, 4], [12, 14]]), 'Lo': 0.2, 'Hi': 0.8, 'Passes': 1})
    head = [38, 12] if k != 1 else [36, 28]
    ops.append({'Op': 'dot', 'At': P([[head[0] - 3, head[1] - 1]])[0], 'R': 1.0})
    ops.append({'Op': 'tube', 'Spine': P([head, [head[0] + 5, head[1] + 1]]), 'Width': [2, 0.8], 'Ribs': 0})
    if k >= 2:
        wing = [[18, 16], [24, 2], [32, 4], [28, 18]] if k == 2 else [[18, 20], [22, 32], [30, 32], [28, 20]]
        ops.append({'Op': 'form', 'Points': P(wing), 'Lo': 0.06, 'Hi': 0.6})
    legs = ([[16, 28], [14, 35]], [[22, 28], [24, 35]]) if k < 2 else ([[16, 26], [10, 33]], [[22, 26], [28, 33]])
    for leg in legs:
        ops.append({'Op': 'tube', 'Spine': P(leg), 'Width': 1.4, 'Ribs': 0})
    return ops


def gallina_comb(o, k):
    """The hen's red comb and wattle, stacked over its body."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    head = [38, 12] if k != 1 else [36, 28]
    hx, hy = head
    if k == 1:
        return [{'Op': 'form', 'Points': P([[hx - 6, hy - 4], [hx - 2, hy - 8], [hx + 1, hy - 4]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1}]
    return [{'Op': 'form', 'Points': P([[hx - 6, hy - 3], [hx - 4, hy - 7], [hx - 1, hy - 5], [hx + 1, hy - 3]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1},
            {'Op': 'form', 'Points': P([[hx, hy + 2], [hx + 2, hy + 5], [hx - 1, hy + 4]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1}]


def sierra(seed, end=False):
    """The sierra far off (0.4), the hills they are climbing into: rounded ridges one behind the other, palms on the skyline. It repeats
    side by side without a seam: every ridge is whole waves across the sheet. The end sheet sinks every ridge into the ground on its left."""
    rnd = np.random.default_rng(seed)
    W, H = 1600, 240
    ops = []
    for r, (base, amp, cycles, lo, hi) in enumerate(((50, 26, (1, 3), 0.02, 0.22), (110, 22, (2, 5), 0.04, 0.32), (165, 16, (3, 4), 0.06, 0.42))):
        xs = np.linspace(-20, W + 20, 40)
        phase = rnd.uniform(0, 2 * np.pi, 2)
        ys = base + amp * (np.sin(2 * np.pi * cycles[0] * xs / W + phase[0]) + 0.5 * np.sin(2 * np.pi * cycles[1] * xs / W + phase[1]))
        if end:
            ys = ys + (H + 10 - ys) * np.clip(1 - xs / 700, 0, 1) ** 1.6
        pts = [[-20, H]] + [r1([x, y]) for x, y in zip(xs, ys)] + [[W + 20, H]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Fine': True})
        if r == 0:
            for x in rnd.uniform(60, W - 60, 7):
                y = float(np.interp(x, xs, ys))
                if y > H - 30:
                    continue
                ops.append({'Op': 'tube', 'Spine': [r1([x, y + 4]), r1([x + 1, y - 26])], 'Width': [2.2, 1.4], 'Ribs': 0})
                for a in (-150, -110, -70, -30):
                    d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)) + 0.6])
                    ops.append({'Op': 'tube', 'Spine': [r1([x + 1, y - 26]), r1(np.array([x + 1, y - 26]) + d * 10)], 'Width': [1.2, 0.5], 'Ribs': 0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


DRAWINGS = [
    ('BP131OUTCROP', 'The limestone outcrop on the hillside (las espinas), diente de perro, at PR096OUTCROP\'s size; also the rocks behind the bohío at 1.3.', lambda: outcrop(1311), {}),
    ('BP132THORNS', 'The thorn scrub past the outcrop (Hurts), aroma and zarza, at PR095THORNS\'s size at 0.8.', lambda: thorns(1321), {}),
    ('BP133WALL', 'The dry-stone wall on the ridge the five hide behind at the noise.', lambda: wall(1331), {}),
    ('BP134STACK', 'The limestone stack by the noise, 100 taller than PR120STACK so its top stays out of the view from the lowered path; the passable picture.', lambda: stack(1341), {}),
    ('BP135STACKTOP', "The stack's flat top alone, the one-way ledge over BP134STACK.", lambda: stack_top(1351), {}),
    ('BP136GATE', 'The farm gate shut, a talanquera of four poles through two posts; E opens it.', lambda: gate(1361, True),
     {'Pad': [4, 0, 4, 0]}),  # the posts' outer lines ran off the card; L3 and l4.py set it 4 further left
    ('BP137GATEOPEN', 'The gate open: the poles slid out and lying at the posts\' foot.', lambda: gate(1371, False), {'Pad': [4, 0, 4, 0]}),
    ('BP138FENCE', "The dog's yard fence on its sunk floor: three horcones, the middle rail broken short so the bays are open.", lambda: fence(1381),
     {'Pad': [6, 0, 6, 0]}),  # the end horcones ran off the card; L3 sets it 6 further left
    ('BP139RAILTOP', "The yard fence's top rail, the one-way ledge over BP138FENCE.", lambda: rail_top(1391), {}),
    ('BP140LIMBGUASIMA', "A guásima's crooked limb from the west over the thorns; its liana hangs from the knot at GUASIMA_KNOT.", lambda: limb_guasima(1401), {}),
    ('BP141GUASIMA', 'A guásima behind (0.85): a crooked trunk, a wide flat crown of small leaves. On turquesa.', lambda: guasima(1411), {}),
    ('BP142PLATANO', 'A plátano in front (1.3) at the farm, swaying about its foot, a bunch and its bell hanging.', lambda: platano(1421, 520, 700, 'turquesa', True), {}),
    ('BP143PLATANOBACK', 'A smaller plátano behind (0.8-0.9) and on his line at the farm, on gris.', lambda: platano(1431, 330, 420, 'gris', False), {}),
    ('BP144MANGO', 'A mango behind the bohío (0.8): a dense dome on a short trunk.', lambda: mango(1441), {}),
    ('BP145GALLINA', 'A hen in the farm: standing, pecking, running off (two); a Perch.', lambda: canada.frames(46, 36, 4, gallina, 'ocre', 1451), {'Stack': ['BP147COMB']}),
    ('BP146GALLINAB', 'A white hen, the same frames on papel.', lambda: canada.frames(46, 36, 4, gallina, 'papel', 1461), {'Stack': ['BP147COMB']}),
    ('BP147COMB', "The hens' red comb and wattle, stacked over BP145GALLINA and BP146GALLINAB.", lambda: canada.frames(46, 36, 4, gallina_comb, 'rojo', 1471), {}),
    ('BP148SIERRA', 'The sierra far off (0.4) over the hills: ridges one behind the other, palms on the skyline; repeats without a seam.', lambda: sierra(1481), {'Mipmaps': True}),
    ('BP164SIERRAEND', "The sierra's west end, its ridges sinking into the ground; turned with FlipX for the east end.", lambda: sierra(1481, True), {'Mipmaps': True}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
