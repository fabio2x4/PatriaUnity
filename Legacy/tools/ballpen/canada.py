"""La cañada of L3 (PATRIA 3.4c, milestone 4): the gorge's cliff and its cascade, a jagüey and the branch the liana hangs from, tree
ferns, malanga and lianas in front, and its small life: cotorras, a tocororo, a zunzún at its flowers, a jutía, biajacas, leaves.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/canada.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
A creature's frames are drawn side by side on one sheet, facing right.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))


def cliff(seed):
    """The gorge's far wall, at 0.55: a rock face cut by ledges, the main fall's notch in its top, a socket and a riveted seam in the stone."""
    rnd = np.random.default_rng(seed)
    W, H = 1100, 760
    #--- Each end falls away as a shoulder, never a ruled side: the wall is seen whole where the cañada opens and closes (2026-11-11 sweep).
    west, east = [[0, H], [18, 610], [44, 420], [66, 270], [80, 170]], [[1056, 140], [1070, 260], [1084, 420], [1094, 610], [1100, H]]
    top = west + [[90, 120], [180, 132], [260, 92], [360, 104], [440, 70], [470, 112], [630, 112], [660, 64], [760, 86], [860, 60], [960, 98], [1040, 84]] + east
    ops = [{'Op': 'form', 'Points': top, 'Lo': 0.06, 'Hi': 0.62, 'Sharp': True}]
    #--- Ledges across the face, each with the shadow it casts and grass on it.
    for k, y in enumerate((240, 380, 520)):
        x0, x1 = rnd.uniform(0, 200), rnd.uniform(900, 1100)
        #--- Inside the shoulders at this height.
        x0 = max(x0, float(np.interp(-y, [-p[1] for p in west], [p[0] for p in west])) + 14)
        x1 = min(x1, float(np.interp(y, [p[1] for p in east], [p[0] for p in east])) - 14)
        line = [[x0, y], [(x0 + x1) / 2, y + rnd.uniform(-14, 14)], [x1, y + rnd.uniform(-10, 10)]]
        ops.append({'Op': 'shadow', 'Points': [r1(p) for p in line] + [[x1, y + 26], [x0, y + 26]], 'Edge': [r1(p) for p in line], 'Reach': 24})
        ops.append({'Op': 'outline', 'Points': [r1(p) for p in line], 'Width': 1.6})
        ops.append({'Op': 'grass', 'Line': [r1(p) for p in line], 'Spacing': [30, 80], 'Height': [6, 16]})
    for k in range(7):
        x, y = rnd.uniform(60, 1040), rnd.uniform(160, 700)
        ops.append({'Op': 'root', 'Start': r1([x, y]), 'Angle': round(rnd.uniform(60, 120), 1), 'Length': round(rnd.uniform(40, 90), 1), 'Width': 1.2, 'Depth': 2})
    ops.append({'Op': 'scribble', 'Region': [[470, 112], [630, 112], [610, 200], [490, 200]], 'Density': 0.8})
    ops.append({'Op': 'port', 'At': [240, 440], 'R': 16, 'Ribbed': True})
    ops.append({'Op': 'rivets', 'Path': [[760, 300], [800, 360], [820, 450]], 'Spacing': 14, 'R': 1.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def cascade(seed):
    """Rock steps a smaller stream comes down, at 0.8: three blocks stepping down to the right."""
    W, H = 460, 360
    blocks = [[[0, 40], [160, 30], [170, 120], [0, 130]], [[150, 120], [300, 110], [310, 210], [140, 220]], [[290, 210], [460, 200], [460, 360], [280, 360]]]
    ops = []
    for b in blocks:
        ops.append({'Op': 'form', 'Points': b + [[b[-1][0], H], [b[0][0], H]] if b[0][1] < 200 else b, 'Sharp': True, 'Lo': 0.08, 'Hi': 0.7})
    for b in blocks:
        ops.append({'Op': 'shadow', 'Points': [b[0], b[1], [b[1][0], b[1][1] + 30], [b[0][0], b[0][1] + 30]], 'Edge': [b[0], b[1]], 'Reach': 20})
        ops.append({'Op': 'grass', 'Line': [b[0], b[1]], 'Spacing': [25, 60], 'Height': [6, 14]})
    ops.append({'Op': 'pebble', 'At': [420, 190], 'R': 8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def jaguey(seed):
    """A jagüey, the strangler fig: a trunk braided of grooved roots, branching, aerial roots hanging. Over the card's old top (y 0) the
    braid and its branches go on into a crown, for the views that climb or draw back past it."""
    from hills import crown
    rnd = np.random.default_rng(seed)
    W, H = 560, 860
    ops = []
    #--- The braid: several roots climbing and crossing, the widest behind.
    for k, (x0, x1, w) in enumerate([(200, 300, 46), (330, 250, 40), (250, 340, 34), (300, 220, 30), (180, 360, 26)]):
        mid = [(x0 + x1) / 2 + rnd.uniform(-40, 40), H * 0.5]
        ops.append({'Op': 'tube', 'Spine': [[x0, H + 10], r1(mid), [x1, 160], [x1 + rnd.uniform(-30, 30), -20], [280 + (x1 - 280) * 1.6, -240]], 'Width': [w, w * 0.5], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.85})
    #--- Branches out of the top, and roots hanging from them.
    for x, side in ((260, -1), (310, 1)):
        ops.append({'Op': 'tube', 'Spine': [[x, 200], [x + side * 120, 120], [x + side * 260, 60], [x + side * 300, -20], [x + side * 330, -170]], 'Width': [24, 10], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.85})
    for k in range(9):
        x = rnd.uniform(20, 540)
        top = 80 + abs(x - 280) * 0.25
        #--- From the branch itself, not from the air under it.
        limb = np.interp(abs(x - 285), [25, 145, 285], [200, 122, 62])
        ops.append({'Op': 'tube', 'Spine': [r1([x, limb]), r1([x, max(top, limb + 20)]), r1([x + rnd.uniform(-8, 8), top + 200]), r1([x + rnd.uniform(-14, 14), top + rnd.uniform(320, 520)])],
                    'Width': [3.2, 1.6], 'Ribs': 0, 'Cap2': 'fray'})
    #--- Buttress roots at the foot, into the ground.
    for k in range(4):
        side = -1 if k % 2 else 1
        ops.append({'Op': 'root', 'Start': [280 + side * rnd.uniform(20, 60), H - 30], 'Angle': round(90 + side * rnd.uniform(30, 60), 1), 'Length': 60, 'Width': 2.2, 'Depth': 2})
    ops.append({'Op': 'port', 'At': [282, 420], 'R': 12, 'Ribbed': True})
    lumps = [(40, -270, 170, 84), (520, -280, 175, 86), (190, -350, 180, 92), (390, -355, 185, 92), (-60, -190, 100, 56), (625, -195, 100, 56), (130, -200, 150, 62), (430, -205, 155, 62), (285, -250, 150, 66)]
    return [{'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}, {'Size': [W, H], 'Seed': seed + 1, 'Paper': 'turquesa', 'Ops': crown(np.random.default_rng(seed + 9), lumps, 10, 0.1, 0.75)}]


def from_above(tube, up=520):
    """A limb that comes in from over the view, carried on up past its card, steepening, so its cut end is out of every view (2026-12-24).
    What was drawn keeps its width and its bands."""
    p = np.array(tube['Spine'], float)
    way = np.sign(p[0][0] - p[1][0])
    ext = [p[0] + [way * 190, -up], p[0] + [way * 100, -up * 0.42]]
    old = np.hypot(*np.diff(p, axis=0).T).sum()
    more = np.hypot(*np.diff(np.array(ext + [p[0]]), axis=0).T).sum()
    w0, w1 = tube['Width']
    out = dict(tube, Spine=[r1(q) for q in ext] + tube['Spine'], Width=[round(w0 + (w0 - w1) * more / old, 1), w1])
    if 'Bands' in tube:
        out['Bands'] = [round((b * old + more) / (old + more), 3) for b in tube['Bands']]
    return out


def branch(seed):
    """The jagüey's branch over the pool on his line, from out of the top of the view down to a fork the liana hangs from (at 40, 400)."""
    rnd = np.random.default_rng(seed)
    W, H = 760, 440
    ops = [from_above({'Op': 'tube', 'Spine': [[770, -30], [600, 120], [360, 300], [160, 380], [40, 400]], 'Width': [44, 14], 'Style': 'groove', 'Ribs': 0.55, 'Hi': 0.9, 'Bands': [0.55]})]
    for x, y, a in ((480, 220, -60), (300, 320, -110), (200, 360, -70)):
        ops.append({'Op': 'tube', 'Spine': [[x, y], r1([x + 60 * np.cos(np.radians(a)), y + 60 * np.sin(np.radians(a))]), r1([x + 100 * np.cos(np.radians(a + 20)), y + 100 * np.sin(np.radians(a + 20))])],
                    'Width': [8, 3], 'Ribs': 0, 'Cap2': 'fray'})
    spine = np.array([[770, -30], [600, 120], [360, 300], [160, 380], [40, 400]], float)
    for k in range(14):
        t = rnd.uniform(0.15, 0.95) * (len(spine) - 1)
        i = int(t)
        c = spine[i] + (spine[min(i + 1, len(spine) - 1)] - spine[i]) * (t - i) + np.array([rnd.uniform(-10, 10), rnd.uniform(-34, -10)])
        a = rnd.uniform(0, np.pi)
        d = np.array([np.cos(a), np.sin(a)]) * rnd.uniform(14, 22)
        n = np.array([-d[1], d[0]]) * 0.35
        ops.append({'Op': 'form', 'Points': [r1(c - d), r1(c + n), r1(c + d), r1(c - n)], 'Lo': 0.05, 'Hi': 0.6, 'Passes': 1, 'Width': 1.0})
    ops.append({'Op': 'port', 'At': [44, 400], 'R': 7})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def tree_fern(seed):
    """A helecho arborescente in front: a scaly trunk, a crown of fronds arching out and down."""
    rnd = np.random.default_rng(seed)
    W, H = 400, 660
    cx = W / 2
    ops = [{'Op': 'tube', 'Spine': [[cx, H + 10], [cx + 10, 400], [cx - 6, 200], [cx, 130]], 'Width': [30, 22], 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.9}]
    for ang in (-170, -150, -128, -108, -90, -72, -52, -30, -10):
        a = np.radians(ang + rnd.uniform(-6, 6))
        L = rnd.uniform(150, 200)
        base = np.array([cx, 132])
        pts = [base + L * t * np.array([np.cos(a), np.sin(a)]) + np.array([0, 0.9 * L * t * t]) for t in np.linspace(0, 1, 8)]
        n = [np.array([-(q - p)[1], (q - p)[0]]) / max(1e-6, np.hypot(*(q - p))) for p, q in zip(pts, pts[1:])] + [None]
        n[-1] = n[-2]
        side_a = [pts[i] + n[i] * 14 * np.sin(np.pi * i / 7 + 0.3) for i in range(8)]
        side_b = [pts[i] - n[i] * 14 * np.sin(np.pi * i / 7 + 0.3) for i in range(8)]
        ops.append({'Op': 'form', 'Points': [r1(p) for p in side_a + side_b[::-1]], 'Along': [r1(p) for p in pts], 'Lo': 0.05, 'Hi': 0.7})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def malanga(seed):
    """Malanga in front: three great heart-shaped leaves on stalks, veined."""
    rnd = np.random.default_rng(seed)
    W, H = 340, 320
    ops = []
    for k, (x, y, s, tilt) in enumerate(((90, 120, 1.0, -0.4), (230, 80, 1.15, 0.3), (170, 170, 0.85, 0.05))):
        ops.append({'Op': 'tube', 'Spine': [[W / 2 + (k - 1) * 10, H + 6], [x + 10, y + 120 * s], [x, y + 50 * s]], 'Width': [8, 5], 'Ribs': 0})
        c, rot = np.array([x, y]), np.array([[np.cos(tilt), -np.sin(tilt)], [np.sin(tilt), np.cos(tilt)]])
        heart = [(0, 60), (-50, 30), (-70, -20), (-46, -60), (-12, -56), (0, -36), (12, -56), (46, -60), (70, -20), (50, 30)]
        pts = [r1(c + rot @ (np.array(p) * s)) for p in heart]
        ops.append({'Op': 'form', 'Points': pts, 'Along': [r1(c + rot @ (np.array((0, -40)) * s)), r1(c + rot @ (np.array((0, 58)) * s))], 'Lo': 0.06, 'Hi': 0.7})
        for vx in (-1, 1):
            ops.append({'Op': 'outline', 'Points': [r1(c + rot @ (np.array((0, 30)) * s)), r1(c + rot @ (np.array((vx * 30, -10)) * s)), r1(c + rot @ (np.array((vx * 44, -36)) * s))], 'Width': 0.9})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def liana_front(seed):
    """A liana hanging in front from out of the top of the view, a few leaves on it, swaying about its top."""
    rnd = np.random.default_rng(seed)
    W, H = 80, 560
    pts = [[W / 2 + 14 * np.sin(t * 5 + 1), t * H] for t in np.linspace(0, 1, 10)]
    ops = [{'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': [7, 4], 'Style': 'groove', 'Ribs': 0.8, 'Hi': 0.8, 'Cap2': 'fray'}]
    for k in range(6):
        p = np.array(pts[2 + k])
        side = 1 if k % 2 else -1
        tip = p + np.array([side * 26, 10])
        ops.append({'Op': 'form', 'Points': [r1(p), r1(p + np.array([side * 12, -6])), r1(tip), r1(p + np.array([side * 10, 8]))], 'Lo': 0.05, 'Hi': 0.6, 'Passes': 1, 'Width': 1.0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def frames(fw, h, n, make, paper, seed):
    """n frames side by side, each drawn by make(offset, k)."""
    ops = []
    for k in range(n):
        ops += make(k * fw, k)
    return {'Size': [fw * n, h], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def cotorra(o, k):
    """A cotorra in flight facing right: short tail, wings up (0) or down (1)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    wing = [[24, 18], [36, 0], [46, 2], [42, 20]] if k == 0 else [[24, 24], [34, 42], [44, 42], [42, 24]]
    return [{'Op': 'form', 'Points': P([[4, 24], [18, 18], [44, 17], [58, 20], [64, 24], [56, 28], [40, 30], [18, 29]]), 'Lo': 0.05, 'Hi': 0.5},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.05, 'Hi': 0.5}]


def tocororo(o, k):
    """The tocororo facing right: sitting (0), tail flicked (1), flying (2, 3). Long tail, crested head."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        tail = [[22, 34], [14, 60], [20, 62], [28, 38]] if k == 0 else [[22, 34], [6, 52], [12, 56], [28, 38]]
        return [{'Op': 'form', 'Points': P(tail), 'Lo': 0.1, 'Hi': 0.7},
                {'Op': 'form', 'Points': P([[20, 36], [16, 22], [22, 12], [32, 8], [40, 12], [42, 22], [36, 34], [28, 40]]), 'Lo': 0.05, 'Hi': 0.6},
                {'Op': 'form', 'Points': P([[36, 10], [46, 12], [40, 16]]), 'Lo': 0.3, 'Hi': 0.9},
                {'Op': 'port', 'At': P([[34, 14]])[0], 'R': 2.2},
                {'Op': 'tube', 'Spine': P([[26, 40], [26, 46]]), 'Width': 2, 'Ribs': 0}]
    wing = [[24, 26], [30, 4], [40, 6], [36, 26]] if k == 2 else [[24, 30], [28, 54], [38, 54], [36, 30]]
    return [{'Op': 'form', 'Points': P([[2, 30], [20, 26], [44, 24], [52, 28], [44, 34], [20, 34]]), 'Lo': 0.05, 'Hi': 0.6},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.05, 'Hi': 0.6}]


def tocororo_belly(o, k):
    """The tocororo's red belly, on its own card, laid over its body (Stack)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        return [{'Op': 'form', 'Points': P([[26, 30], [34, 26], [36, 32], [30, 38]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1}]
    return [{'Op': 'form', 'Points': P([[22, 32], [36, 31], [34, 34], [22, 34]]), 'Lo': 0.05, 'Hi': 0.4, 'Passes': 1}]


def zunzun(o, k):
    """The zunzún hovering, facing right: a long bill, wings a blur up (0) or down (1)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    wing = [[12, 12], [16, 0], [22, 2], [18, 12]] if k == 0 else [[12, 14], [14, 24], [20, 24], [18, 14]]
    return [{'Op': 'form', 'Points': P([[4, 18], [8, 12], [18, 10], [24, 13], [20, 18], [10, 20]]), 'Lo': 0.05, 'Hi': 0.6},
            {'Op': 'tube', 'Spine': P([[23, 12], [33, 13]]), 'Width': [1.6, 0.8], 'Ribs': 0},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.02, 'Hi': 0.3, 'Passes': 1, 'Width': 0.8}]


def jutia(o, k):
    """A jutía clinging head up to a trunk: sitting (0, 1, the head turned on 1), climbing (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    reach = 0 if k % 2 == 0 else 6
    body = [[12, 86], [8, 60], [10, 34], [16, 18], [22, 10], [28, 18], [34, 34], [36, 60], [32, 86]]
    ops = [{'Op': 'tube', 'Spine': P([[22, 84], [24, 90 - reach], [20, 96]]), 'Width': [6, 3], 'Ribs': 0.5}]
    ops.append({'Op': 'form', 'Points': P(body), 'Along': P([[22, 86], [22, 10]]), 'Lo': 0.1, 'Hi': 0.8})
    for x, y, d in ((8, 40 - reach, -1), (36, 40 + reach, 1), (10, 74 + reach, -1), (34, 74 - reach, 1)):
        ops.append({'Op': 'tube', 'Spine': P([[x, y], [x + d * 6, y - 6]]), 'Width': 3, 'Ribs': 0})
    ops.append({'Op': 'port', 'At': P([[19 if k != 1 else 25, 18]])[0], 'R': 2.2})
    return ops


def biajaca(seed):
    """A biajaca leaping, facing right: a deep cichlid body, a dark bar or two, a socket for an eye."""
    W, H = 56, 30
    ops = [{'Op': 'form', 'Points': [[6, 15], [10, 8], [24, 4], [38, 6], [48, 12], [52, 15], [48, 19], [38, 24], [24, 26], [10, 22]], 'Along': [[6, 15], [52, 15]], 'Lo': 0.06, 'Hi': 0.6},
           {'Op': 'form', 'Points': [[8, 15], [0, 6], [2, 15], [0, 24]], 'Lo': 0.1, 'Hi': 0.7},
           {'Op': 'outline', 'Points': [[22, 6], [24, 25]], 'Width': 1.4},
           {'Op': 'outline', 'Points': [[32, 6], [33, 24]], 'Width': 1.4},
           {'Op': 'port', 'At': [44, 12], 'R': 2.4}]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def flower_bush(seed):
    """A shrub of red flowers on his line, where the zunzún feeds."""
    rnd = np.random.default_rng(seed)
    W, H = 130, 150
    ops = []
    for k in range(7):
        x = 20 + k * 15 + rnd.uniform(-5, 5)
        top = np.array([x + rnd.uniform(-20, 20), rnd.uniform(14, 60)])
        ops.append({'Op': 'tube', 'Spine': [[round(x, 1), H - 2], r1([(x + top[0]) / 2, (H + top[1]) / 2]), r1(top)], 'Width': [3, 1.4], 'Ribs': 0})
        for j in range(3):
            c = top + np.array([rnd.uniform(-10, 10), rnd.uniform(-6, 14)])
            ops.append({'Op': 'form', 'Points': [r1(c + [0, -7]), r1(c + [6, 0]), r1(c + [0, 9]), r1(c + [-6, 0])], 'Lo': 0.05, 'Hi': 0.6, 'Passes': 1, 'Width': 1.0})
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [16, 30], 'Height': [8, 16]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'rojo', 'Ops': ops}


def leaf(w, h, paper, seed):
    """A fallen leaf, flat, its midrib drawn."""
    return {'Size': [w, h], 'Seed': seed, 'Paper': paper,
            'Ops': [{'Op': 'form', 'Points': [[1, h / 2], [w * 0.3, 1], [w * 0.75, 1.5], [w - 1, h / 2], [w * 0.75, h - 1.5], [w * 0.3, h - 1]], 'Lo': 0.05, 'Hi': 0.5, 'Passes': 1, 'Width': 0.9},
                    {'Op': 'outline', 'Points': [[2, h / 2], [w - 2, h / 2]], 'Width': 0.7}]}


DRAWINGS = [
    ('BP064CLIFF', "La cañada's far wall (0.55), the main fall in its notch.", lambda: cliff(641), {}),
    ('BP065CASCADE', 'Rock steps a smaller stream comes down (0.8).', lambda: cascade(651), {}),
    ('BP066JAGUEY', 'A jagüey behind the cut bank (0.85): a braided trunk, aerial roots; the jutía lives on it.', lambda: jaguey(661), {}),
    ('BP067BRANCH', 'The jagüey\'s branch over the pool on his line; the liana hangs from its fork at (40, 400).', lambda: branch(671), {}),
    ('BP068TREEFERN', 'A helecho arborescente in front (1.3), swaying about its foot.', lambda: tree_fern(681), {}),
    ('BP069MALANGA', 'Malanga leaves in front (1.25).', lambda: malanga(691), {}),
    ('BP070LIANAFRONT', 'A liana hanging in front (1.4), swaying about its top.', lambda: liana_front(701), {}),
    ('BP071COTORRA', 'A cotorra in flight, two frames, for the Flock crossing the far band.', lambda: frames(70, 44, 2, cotorra, 'turquesa', 711), {}),
    ('BP072TOCORORO', 'The tocororo: sitting, tail flicked, flying (two); a Perch on the branch over the pool.', lambda: frames(56, 64, 4, tocororo, 'turquesa', 721), {'Stack': ['BP073TOCOBELLY']}),
    ('BP073TOCOBELLY', "The tocororo's red belly, stacked over BP072TOCORORO.", lambda: frames(56, 64, 4, tocororo_belly, 'rojo', 731), {}),
    ('BP074ZUNZUN', 'The zunzún hovering, two frames; a Perch that Hovers at the flower bush.', lambda: frames(36, 28, 2, zunzun, 'turquesa', 741), {}),
    ('BP075FLOWERBUSH', 'A shrub of red flowers on his line, where the zunzún feeds.', lambda: flower_bush(751), {}),
    ('BP076JUTIA', 'A jutía on the jagüey: sitting, head turned, climbing (two); a Perch that FleesUp.', lambda: frames(44, 100, 4, jutia, 'brown', 761), {}),
    ('BP077BIAJACA', 'A biajaca leaping out of the pool (Leap).', lambda: biajaca(771),
     {'Pad': [4, 0, 0, 0]}),  # its tail ran off the card's left edge
    ('BP078LEAFA', 'A green leaf coming down.', lambda: leaf(18, 10, 'turquesa', 781), {}),
    ('BP079LEAFB', 'A brown leaf coming down.', lambda: leaf(16, 9, 'brown', 782), {}),
    ('BP080LEAFC', 'A red almendro leaf coming down.', lambda: leaf(15, 9, 'rojo', 783), {}),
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
