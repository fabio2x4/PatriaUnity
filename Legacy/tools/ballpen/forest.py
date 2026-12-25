"""The coast road's last stretch in L1 (PATRIA 3.4e, milestone 9): the woods road with the carboneros' deadfall over the pit, then the
tall forest at dusk, after the dark forest of The Nightmare Before Christmas (Fabio, 2026-11-01: "following exactly this dark forest").

The forest is the area's trees bare in April's dry season, ceibas, caobas and almácigos, drawn as that film's wood is built: straight trunks
standing close at every depth, the near ones dark and wide, the far ones thin with forked bare crowns against a glowing sky, and the floor
combed into swirls round their feet with their long shadows laid across it. The glow is the level's (a haze span and the mood's mist);
the far trees are washed toward a dark brown there, so they stand as silhouettes.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/forest.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
The forest floor's swirls are added by floor() to the ground terrain.py writes, from tools/levels/l1_forest.py, after each terrain build.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1, TILE, OVERLAP
from montecristi import peel, lenticels

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/ballpen'))

#--- The forest's trunks on three cards: gris for the ceibas, brown for the caobas, ocre for the trunks the glow catches.
CARDS = (('gris', ''), ('brown', 'BROWN'), ('ocre', 'OCRE'))

#--- The deadfall, in world pixels: the ground under the ceiba, the ceiba's drawing, its trunk's middle at the foot, the limb's middle row.
GROUND_Y = 640
DEADFALL_TREE = (960, 820)
DEADFALL_TRUNK = 170
LIMB_Y = 282
#--- The log: its size, the lianas' x on it, and its bottom while it hangs, out of reach of a jump's catch from the lip. Narrower than the
#--- pit, so it falls into it and is the step up its east wall; one across the lips sealed in anyone below (Fabio, 2026-11-01).
LOG = (300, 72)
LASHINGS = (50, 258)
LOG_BOTTOM = 320
#--- The lianas from under the limb to the log's top, and the frayed ends left when they part.
LIANAS = (LOG[0], LOG_BOTTOM - LOG[1] - (GROUND_Y + 8 - DEADFALL_TREE[1] + LIMB_Y + 14) + 6)
ENDS = (LOG[0], 70)
BOARD = (180, 22)
#--- Each side of a trunk that stands on a foot, for its buttresses' flare.
FPAD = 54


def straight(w, pad, H):
    x0, x1 = pad, pad + w
    return x0, x1, pad + w / 2, [[x0, -4], [x1, -4], [x1, H + 4], [x0, H + 4]]


def fissures(rnd, x0, x1, H, n, width=0.9, top=-4):
    """The bark's long fissures down a straight trunk, wandering a little, the way that film's trunks are combed; from top down."""
    ops = []
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n + rnd.uniform(-3, 3)
        pts = [[x + 2.5 * np.sin(y / rnd.uniform(40, 90) + k), y] for y in np.linspace(top, H + 4, 9)]
        ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': width, 'Shade': 0.7})
    return ops


def trunk(style, w, seed, pad, paper):
    """One forest trunk, TILE + OVERLAP tall and straight, so it repeats up past the top of the view."""
    rnd = np.random.default_rng(seed)
    W, H = w + 2 * pad, TILE + OVERLAP
    x0, x1, cx, body = straight(w, pad, H)
    doc = {'Size': [W, H], 'Seed': seed, 'Paper': paper}
    if style == 'far':
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Lo': 0.0, 'Hi': 0.2, 'Rim': 0.0, 'Passes': 1, 'Width': 0.9}]
    elif style == 'back':
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Along': [[cx, -4], [cx, H + 4]], 'Lo': 0.02, 'Hi': 0.45}]
        ops += fissures(rnd, x0 + 4, x1 - 4, H, max(2, w // 14), 0.8)
    elif style == 'line':
        #--- On his line, in the flower sheet's manner: a grooved pipe, lit down the middle by the glow behind, fissured, a strip peeling.
        ops = [{'Op': 'tube', 'Spine': [[cx, -20], [cx, H + 20]], 'Width': w, 'Style': 'groove', 'Ribs': 0.9, 'Hi': 0.7}]
        ops += fissures(rnd, x0 + 5, x1 - 5, H, max(3, w // 12), 1.0)
        ops += peel(rnd, [[cx, 0], [cx, H]], w, 3, 40, TILE - 40, 0.08)
        ops += lenticels(rnd, [[cx, 0], [cx, H]], w, 8, 20, TILE - 20)
    else:
        doc['Weight'] = 'heavy'
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Along': [[cx, -4], [cx, H + 4]]}]
        ops += fissures(rnd, x0 + 6, x1 - 6, H, max(4, w // 16), 1.6)
    doc['Ops'] = ops
    return doc


#--- Name, note, style, width, seed, pad.
TRUNKS = [
    ('BP280FTRUNKFAR', 'A far forest trunk (0.5-0.65): flat tone only; the level washes it dark, a silhouette on the glow.', 'far', 26, 2801, 0),
    ('BP281FTRUNKBACK', 'A forest trunk at 0.7-0.8: a shaded side, its fissures.', 'back', 44, 2811, 0),
    ('BP282FTRUNKMID', 'A forest trunk just behind his line (0.9), standing on BP283FTFOOTMID.', 'line', 48, 2821, FPAD),
    ('BP284FTRUNKLINE', 'A great forest trunk on his line, a ceiba: a grooved pipe, fissured, on BP285FTFOOTLINE.', 'line', 70, 2841, FPAD),
    ('BP286FTRUNKFRONTA', 'A forest trunk in front (1.25) in heavy pen, crossing the whole view.', 'heavy', 96, 2861, 0),
    ('BP287FTRUNKFRONTB', 'Another in front (1.5), wider: 128.', 'heavy', 128, 2871, 0),
]


def foot(w, seed, paper, H=150):
    """The foot a forest trunk stands on: the trunk's own pipe carried down, so the join does not show, and plank buttresses flaring off it
    into the floor, as a ceiba's do, one with a socket in it."""
    rnd = np.random.default_rng(seed)
    W = w + 2 * FPAD
    x0, x1, cx = FPAD, FPAD + w, W / 2
    ops = [{'Op': 'scribble', 'Region': [[2, H - 14], [W - 2, H - 14], [W - 2, H], [2, H]], 'Density': 0.9},
           {'Op': 'tube', 'Spine': [[cx, -20], [cx, H + 20]], 'Width': w, 'Style': 'groove', 'Ribs': 0.9, 'Hi': 0.7}]
    ops += fissures(rnd, x0 + 5, x1 - 5, H, max(3, w // 12), 1.0)
    #--- The flare: the pipe swelling as it meets the floor, in two lengths so it bends out like the film's trunks rather than a cone.
    ops.append({'Op': 'tube', 'Spine': [[cx, 64], [cx, 112]], 'Width': [w, w + 22], 'Style': 'groove', 'Ribs': 0.9, 'Hi': 0.7})
    ops.append({'Op': 'tube', 'Spine': [[cx, 108], [cx, H + 12]], 'Width': [w + 22, W - 6], 'Style': 'groove', 'Ribs': 0.9, 'Hi': 0.7})
    for k in range(6):
        side = -1 if k % 2 else 1
        ops.append({'Op': 'root', 'Start': r1([cx + side * rnd.uniform(w / 2, W / 2 - 6), H - 6]), 'Angle': round(90 + side * rnd.uniform(50, 75), 1),
                    'Length': round(rnd.uniform(14, 26), 1), 'Width': 1.3, 'Depth': 2})
    #--- The machine: a riveted seam across the swell, where the bark has grown over a plate.
    ops.append({'Op': 'rivets', 'Path': [r1([x0 + 6, H - 34]), r1([cx, H - 40]), r1([x1 - 6, H - 34])], 'Spacing': 10, 'R': 1.4})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


FEET = [
    ('BP283FTFOOTMID', 'The foot BP282FTRUNKMID stands on: its pipe carried down, buttresses, roots.', 48, 2831),
    ('BP285FTFOOTLINE', 'The foot BP284FTRUNKLINE stands on.', 70, 2851),
]


def branch(rnd, ops, p, angle, length, width, depth, ribs):
    """A bare limb splitting upward into thinner forks, as the film's far trees do: no leaves in April, only the V of the twigs."""
    a = np.radians(angle)
    q = p + length * np.array([np.cos(a), -np.sin(a)])
    mid = (p + q) / 2 + rnd.uniform(-0.08, 0.08, 2) * length
    ops.append({'Op': 'tube', 'Spine': [r1(p), r1(mid), r1(q)], 'Width': [round(width, 1), round(max(1.4, width * 0.7), 1)], 'Ribs': ribs, **({'Cap2': 'fray'} if depth == 0 else {})})
    if depth == 0:
        return
    spread = rnd.uniform(14, 30)
    for side in (-1, 1):
        branch(rnd, ops, q, angle + side * spread + rnd.uniform(-6, 6), length * rnd.uniform(0.62, 0.8), width * 0.66, depth - 1, ribs)


def bare_band(seed, W, H, n, ribs=0.0):
    """A row of far bare trees standing close, each a straight trunk up to a fork and a crown of V-shaped twigs; the band's foot is its
    bottom row, under the tread wherever it is seen."""
    rnd = np.random.default_rng(seed)
    ops = []
    xs = np.sort(rnd.uniform(30, W - 30, n))
    for x in xs:
        w = rnd.uniform(12, 24)
        fork = H * rnd.uniform(0.38, 0.6)
        lean = rnd.uniform(-6, 6)
        top = np.array([x + lean, fork])
        ops.append({'Op': 'tube', 'Spine': [r1([x, H + 6]), r1([x + lean / 2, (H + fork) / 2]), r1(top)], 'Width': [round(w, 1), round(w * 0.8, 1)], 'Ribs': ribs})
        k = rnd.integers(2, 4)
        for j in range(k):
            ang = 90 + (j - (k - 1) / 2) * rnd.uniform(16, 26) + rnd.uniform(-5, 5)
            branch(rnd, ops, top, ang, fork * rnd.uniform(0.32, 0.42), w * 0.62, 3, ribs)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def deadfall_ceiba(seed):
    """The ceiba on the pit's west lip, on his line: a grey trunk out of the top of the view on its buttresses, and one great limb east over
    the pit, bare, the two knots the carboneros' lianas hang from sockets in it."""
    rnd = np.random.default_rng(seed)
    W, H = DEADFALL_TREE
    t = DEADFALL_TRUNK
    ops = []
    for side, reach, top in ((-1, 150, 600), (1, 140, 640), (-1, 90, 700), (1, 170, 690)):
        foot = t + side * reach
        ops.append({'Op': 'form', 'Points': [r1([t + side * 34, top]), r1([t + side * (34 + reach * 0.35), top + (H - top) * 0.55]), r1([foot, H - 4]),
                                             r1([t + side * 16, H - 4])], 'Sharp': True, 'Lo': 0.05, 'Hi': 0.7})
    #--- The limb, from high on the trunk out east, sagging a little, past the far lip.
    limb = [[t + 20, LIMB_Y - 30], [t + 200, LIMB_Y - 4], [t + 460, LIMB_Y + 4], [t + 700, LIMB_Y], [W - 6, LIMB_Y - 12]]
    ops.append({'Op': 'tube', 'Spine': limb, 'Width': [56, 22], 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.72, 'Bands': [0.5], 'Cap2': 'fray'})
    for x, a, l in ((t + 260, 70, 120), (t + 470, 100, 150), (t + 640, 60, 110), (t + 760, 115, 90)):
        y = float(np.interp(x, [p[0] for p in limb], [p[1] for p in limb])) - 12
        branch(rnd, ops, np.array([x, y]), a, l, 10, 2, 0.0)
    ops.append({'Op': 'tube', 'Spine': [[t, H + 10], [t - 10, 560], [t + 6, 300], [t - 2, -20]], 'Width': [118, 96], 'Style': 'groove', 'Ribs': 0.45, 'Hi': 0.72})
    ops += fissures(rnd, t - 40, t + 40, H - 100, 6, 1.0)
    for k in range(8):
        p = np.array([t + rnd.uniform(-36, 36), rnd.uniform(200, 700)])
        ops.append({'Op': 'form', 'Points': [r1(p + [-4, 4]), r1(p + [0, -7]), r1(p + [4, 4])], 'Lo': 0.3, 'Hi': 0.9, 'Passes': 1, 'Width': 0.9})
    ops.append({'Op': 'scribble', 'Region': [[t - 170, H - 14], [t + 190, H - 14], [t + 200, H], [t - 180, H]], 'Density': 0.9})
    #--- The machine: a ribbed eye where the limb leaves the trunk, and the two knots sockets.
    ops.append({'Op': 'port', 'At': [t + 34, LIMB_Y - 20], 'R': 13, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The log's sawn west end, an ellipse seen nearly edge on, and its pith, a little off centre.
FACE = (19.5, 37.5, 12.5, 31.5)
PITH = (21.5, 40.5)
#--- The peeled patches, where the bark has come away from the sapwood.
PEELS = ([[74, 9], [96, 6.5], [124, 7.5], [150, 10], [144, 13], [131, 13.5], [122, 18], [104, 17], [92, 21], [80, 16]],
         [[200, 51], [218, 48.5], [236, 50], [244, 54], [238, 59], [224, 57.5], [210, 61], [203, 56]])
KNOT = (118, 46)
#--- The fresh wood in the break at the east end, between its splinters.
BREAK = [[279, 12], [286, 11], [289, 15], [285, 22], [292, 27], [286, 34], [293, 40], [284, 47], [289, 54], [280, 58], [276, 40]]


def ellipse(cx, cy, rx, ry, n=28, wobble=0.0, rnd=None):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 + (rnd.uniform(-wobble, wobble, n) if rnd is not None else np.zeros(n))
    return [r1([cx + rx * k[i] * np.cos(a[i]), cy + ry * k[i] * np.sin(a[i])]) for i in range(n)]


def log_outline():
    """The log's silhouette: sawn round at the west end, bark tapering a little east to a break that splinters."""
    W, H = LOG
    cx, cy, rx, ry = FACE
    west = [r1([cx - (rx + 2.5) * np.sin(a), cy - (ry + 2.5) * np.cos(a)]) for a in np.linspace(0, np.pi, 9)]
    bottom = [[40, 70], [80, 70], [120, 71], [160, 70.5], [200, 67.5], [250, 65.5], [278, 63]]
    east = [[284, 60], [293, 54], [287, 47], [298, 40], [290, 34], [296, 26], [288, 21], [292, 13], [284, 9]]
    top = [[268, 6.5], [235, 6.5], [200, 5.5], [165, 4], [130, 2], [90, 2.5], [50, 2.5]]
    return west + bottom + east + top


def log(seed):
    """The log the carboneros hung over the pit's deep end: a caoba trunk gone grey, its bark in long plates, sawn at one end and broken
    at the other. The sapwood, the heart and the lashings are BP307-BP309, stacked over it."""
    rnd = np.random.default_rng(seed)
    W, H = LOG
    cx, cy, rx, ry = FACE
    body = log_outline()
    ops = [{'Op': 'form', 'Points': body, 'Along': [[cx, cy], [150, 36.5], [292, 36]], 'Lo': 0.12, 'Hi': 0.92, 'Width': 2.0}]
    #--- The furrows: long cracks along the bark, closer together toward the top and bottom as the round turns away.
    for th in np.linspace(-1.3, 1.3, 15):
        x0 = cx + rx + rnd.uniform(2, 30)
        while x0 < 282:
            x1 = min(284, x0 + rnd.uniform(60, 150))
            xs = np.linspace(x0, x1, 9)
            r = 33 - 0.022 * xs
            ph, per = rnd.uniform(0, 6.3), rnd.uniform(18, 40)
            pts = [[x, 37 + r[i] * np.sin(th) + 1.3 * np.sin(x / per + ph)] for i, x in enumerate(xs)]
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': round(rnd.uniform(0.6, 1.0) * (1.3 if th > 0 else 1.0), 2), 'Shade': 0.6})
            #--- A plate's end: a short crack across between two furrows.
            if rnd.random() < 0.6:
                y = pts[-1][1]
                ops.append({'Op': 'outline', 'Points': [r1([x1, y]), r1([x1 + rnd.uniform(-3, 3), y + rnd.uniform(4, 7) * np.cos(th)])], 'Width': 1.0})
            x0 = x1 + rnd.uniform(6, 26)
    #--- The bark's lip casts a shadow on the sapwood where it peeled, and the lashings on the bark beside them.
    for p in PEELS:
        ops.append({'Op': 'shadow', 'Points': p, 'Edge': p[:4], 'Reach': 7, 'Hi': 0.9})
    for x in LASHINGS:
        ops.append({'Op': 'shadow', 'Points': [[x + 9, 3], [x + 16, 3], [x + 16, 69], [x + 9, 69]], 'Edge': [[x + 10, 3], [x + 10, 69]], 'Reach': 7, 'Hi': 0.85})
    ops.append({'Op': 'scribble', 'Region': [[150, 64], [200, 63], [250, 61], [252, 65], [200, 67.5], [150, 68.5]], 'Density': 0.8})
    #--- The machine, grown in: one knot that is a ribbed socket.
    ops.append({'Op': 'port', 'At': [204, 31], 'R': 8, 'Ribbed': True})
    ops.append({'Op': 'outline', 'Points': body, 'Closed': True, 'Width': 2.2, 'Shade': 0.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def log_wood(seed):
    """The log's sapwood on ocre, stacked over BP291: the sawn face with its rings and checks, the patches where the bark peeled, a knot."""
    rnd = np.random.default_rng(seed)
    W, H = LOG
    cx, cy, rx, ry = FACE
    px, py = PITH
    ops = [{'Op': 'form', 'Points': ellipse(cx, cy, rx, ry), 'Lo': 0.0, 'Hi': 0.35, 'Rim': 0.2, 'Angle': 100, 'Fine': True, 'Width': 1.4}]
    for k in range(1, 6):
        t = k / 6
        ops.append({'Op': 'outline', 'Points': ellipse(px + (cx - px) * t, py + (cy - py) * t, rx * t, ry * t, 18, 0.06, rnd), 'Closed': True, 'Width': 0.9, 'Shade': 0.4})
    #--- The checks: cracks out from the pith, one opened wide.
    for a in (0.5, 2.2, 3.6, 5.1):
        ops.append({'Op': 'outline', 'Points': [r1([px + 3 * np.cos(a), py + 7 * np.sin(a)]), r1([px + 10 * np.cos(a + 0.1), py + 26 * np.sin(a + 0.1)])], 'Width': 1.1})
    ops.append({'Op': 'scribble', 'Region': [[px + 1, py - 2], [px + 5, py - 27], [px + 8, py - 26], [px + 2, py - 2]], 'Density': 1.2})
    for p in PEELS:
        ops.append({'Op': 'form', 'Points': p, 'Along': [p[0], p[3]], 'Lo': 0.0, 'Hi': 0.4, 'Width': 1.3})
        ys = [q[1] for q in p]
        for y in np.linspace(min(ys) + 2.5, max(ys) - 2.5, 3):
            x0, x1 = min(q[0] for q in p) + 8, max(q[0] for q in p) - 8
            ops.append({'Op': 'outline', 'Points': [r1([x, y + 1.2 * np.sin(x / 9)]) for x in np.linspace(x0, x1, 6)], 'Width': 0.7, 'Shade': 0.3})
        ops.append({'Op': 'shadow', 'Points': p, 'Edge': p[:4], 'Reach': 5, 'Hi': 0.85})
    ops.append({'Op': 'form', 'Points': BREAK, 'Along': [[278, 12], [280, 58]], 'Lo': 0.05, 'Hi': 0.55, 'Width': 1.2})
    for y in (18, 28, 38, 48):
        ops.append({'Op': 'outline', 'Points': [[279, y], [286 + rnd.uniform(-2, 3), y + rnd.uniform(-2, 2)]], 'Width': 0.8})
    kx, ky = KNOT
    ops.append({'Op': 'form', 'Points': ellipse(kx, ky, 7, 9, 16, 0.08, rnd), 'Lo': 0.1, 'Hi': 0.6, 'Width': 1.6})
    for k in (0.35, 0.7):
        ops.append({'Op': 'outline', 'Points': ellipse(kx + 1, ky + 1, 7 * k, 9 * k, 12, 0.08, rnd), 'Closed': True, 'Width': 0.9})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def log_heart(seed):
    """The caoba's heart on brown, stacked over BP291 and BP307: the inner rings of the sawn face round the pith."""
    rnd = np.random.default_rng(seed)
    W, H = LOG
    px, py = PITH
    ops = [{'Op': 'form', 'Points': ellipse(px, py, 7, 16.5, 18, 0.07, rnd), 'Lo': 0.05, 'Hi': 0.45, 'Angle': 100, 'Fine': True, 'Width': 1.0}]
    for k in (0.3, 0.6):
        ops.append({'Op': 'outline', 'Points': ellipse(px, py, 7 * k, 16.5 * k, 12, 0.08, rnd), 'Closed': True, 'Width': 0.8})
    ops.append({'Op': 'dot', 'At': [px, py], 'R': 1.6})
    ops.append({'Op': 'scribble', 'Region': [[px + 1, py - 2], [px + 4, py - 15], [px + 6, py - 14], [px + 2, py - 2]], 'Density': 1.2})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def log_lashings(seed):
    """The lashings on brown, as the lianas are, stacked last over BP291: turns of liana round the log where they hold it, crossed once."""
    W, H = LOG
    ops = []
    for x in LASHINGS:
        for k in range(3):
            ops.append({'Op': 'tube', 'Spine': [[x - 8 + k * 7, 1], [x - 4.5 + k * 7, H / 2], [x - 8 + k * 7, H - 4]], 'Width': 5.5, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.55})
        ops.append({'Op': 'tube', 'Spine': [[x - 10, 10], [x - 1, 36], [x + 8, 60]], 'Width': 4.5, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.55})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def lianas(seed):
    """The two lianas the log hangs by, from under the ceiba's limb to the lashings: taut, so drawn nearly straight."""
    rnd = np.random.default_rng(seed)
    W, H = LIANAS
    ops = []
    for x in LASHINGS:
        pts = [[x + 2.0 * np.sin(t * 5 + x), t * (H + 4) - 2] for t in np.linspace(0, 1, 6)]
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': [7, 6], 'Style': 'groove', 'Ribs': 0.8, 'Hi': 0.8})
        ops.append({'Op': 'tube', 'Spine': [r1([x + 3, 0]), r1([x + 6, H * 0.5]), r1([x + 2, H + 2])], 'Width': 3, 'Ribs': 0, 'Hi': 0.8})
    for k in range(3):
        x = rnd.uniform(70, 230)
        ops.append({'Op': 'tube', 'Spine': [r1([x, 0]), r1([x + rnd.uniform(-6, 6), rnd.uniform(30, H * 0.7)])], 'Width': [2.6, 1.4], 'Ribs': 0, 'Cap2': 'fray'})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def ends(seed):
    """What is left of the lianas once they part: short cords hanging from the limb, frayed where they tore."""
    W, H = ENDS
    ops = []
    for x, l in zip(LASHINGS, (52, 40)):
        ops.append({'Op': 'tube', 'Spine': [[x, -2], [x + 3, l * 0.5], [x - 4, l]], 'Width': [7, 5], 'Style': 'groove', 'Ribs': 0.8, 'Hi': 0.8, 'Cap2': 'fray'})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def board(seed):
    """The trip board across the path: three planks lashed on a riveted plate, a cord from it up to the trap. Stretched to the plate's volume."""
    W, H = BOARD
    ops = [{'Op': 'form', 'Points': [[2, 6], [W - 2, 4], [W - 2, H - 2], [2, H - 2]], 'Sharp': True, 'Lo': 0.1, 'Hi': 0.7}]
    for x in (46, 92, 136):
        ops.append({'Op': 'outline', 'Points': [[x, 5], [x + 1, H - 3]], 'Width': 1.2})
    ops.append({'Op': 'rivets', 'Path': [[8, H - 6], [W - 8, H - 6]], 'Spacing': 12, 'R': 1.4})
    ops.append({'Op': 'tube', 'Spine': [[W - 10, 6], [W - 4, 1]], 'Width': 3, 'Ribs': 0, 'Cap2': 'fray'})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


DRAWINGS = [
    ('BP288FARWOOD', "The forest's far row (0.4-0.5): bare trees close together, forked crowns; washed dark on the glow.", lambda: bare_band(2881, 1400, 640, 16), {'Mipmaps': True}),
    ('BP289FARWOODB', 'A nearer far row (0.55-0.65), fewer and taller trees.', lambda: bare_band(2891, 1200, 720, 9, 0.3), {'Mipmaps': True}),
    ('BP290DEADFALLCEIBA', "The ceiba on the pit's west lip, on his line: its limb east over the pit, the deadfall's lianas from its knots.", lambda: deadfall_ceiba(2901), {}),
    ('BP291DEADFALLLOG', 'The log hung over the pit: falls when the trip board is trodden, and lies across the pit as the bridge. Grey bark; BP307-BP309 stacked.',
     lambda: log(2911), {'Stack': ['BP307DEADFALLWOOD', 'BP308DEADFALLHEART', 'BP309DEADFALLLASHINGS']}),
    ('BP307DEADFALLWOOD', "The log's sapwood on ocre, stacked over BP291: the sawn face, the peeled patches, a knot.", lambda: log_wood(3071), {}),
    ('BP308DEADFALLHEART', "The log's caoba heart on brown, stacked over BP291.", lambda: log_heart(3081), {}),
    ('BP309DEADFALLLASHINGS', "The log's lashings on brown, as the lianas, stacked over BP291.", lambda: log_lashings(3091), {}),
    ('BP292DEADFALLLIANAS', 'The two lianas the log hangs by, from the limb to its lashings: gone when they part.', lambda: lianas(2921), {}),
    ('BP293DEADFALLENDS', 'The lianas torn, left hanging from the limb once the log has fallen.', lambda: ends(2931), {}),
    ('BP294TRIPBOARD', "The deadfall's trip board on the path: the plate's art, stretched to its volume.", lambda: board(2941), {}),
]


def floor(name, line, trunks, seed, shadow_len=300):
    """Lays the forest floor's look into a ground drawing terrain.py wrote: the earth combed in long wavy lines, swirls round the trunks'
    feet, and each trunk's shadow laid long across it toward the near side, as the glow behind the wood casts them. line is the piece's top
    in its own pixels; trunks are (x, width) in its own pixels."""
    path = os.path.join(ART, name + '.json')
    doc = json.load(open(path, encoding='utf-8'))
    doc['Ops'] = doc['Ops'][:1]
    W, Hd = doc['Size']
    rnd = np.random.default_rng(seed)
    xs = np.array([p[0] for p in line], float)
    ys = np.array([p[1] for p in line], float)
    top = lambda x: float(np.interp(x, xs, ys))
    ops = []
    #--- The combing: long lines a little under the top, waving, closer together near the top as a floor seen low.
    d = 6.0
    for k in range(26):
        amp, per, ph = rnd.uniform(2, 6), rnd.uniform(140, 320), rnd.uniform(0, 6.28)
        x0 = rnd.uniform(-40, 200)
        while x0 < W:
            x1 = min(W + 10, x0 + rnd.uniform(260, 700))
            pts = [[x, top(x) + d + amp * np.sin(x / per * 6.28 + ph)] for x in np.linspace(x0, x1, max(4, int((x1 - x0) / 40)))]
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': round(rnd.uniform(0.7, 1.1), 2), 'Shade': 0.3})
            x0 = x1 + rnd.uniform(10, 60)
        d += 4.0 + k * 0.45
    #--- Swirls round the feet: arcs flattened as the floor is seen, opening away from the trunk.
    for x, w in trunks:
        for r in np.arange(w * 0.7, w * 0.7 + 70, 7):
            a0, a1 = rnd.uniform(0.05, 0.6), rnd.uniform(2.5, 3.1)
            pts = [[x + r * np.cos(a), top(x) + 10 + r * 0.28 * np.sin(a)] for a in np.linspace(a0, a1, 14)]
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': 0.9, 'Shade': 0.3})
    #--- The shadows: from each foot, long toward the near side and west, darkest at the foot.
    for x, w in trunks:
        y0 = top(x) + 2
        y1 = min(Hd - 4, y0 + shadow_len * 0.45)
        dx = -(y1 - y0) * 1.6
        pts = [[x - w / 2, y0], [x + w / 2, y0], [x + w / 2 + dx, y1], [x - w * 0.9 + dx, y1]]
        ops.append({'Op': 'shadow', 'Points': [r1(p) for p in pts], 'Edge': [r1([x - w / 2, y0]), r1([x + w / 2, y0])], 'Reach': round(shadow_len * 0.9),
                    'Hi': 0.92, 'Lo': 0.25})
    doc['Ops'] += ops
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')


def tread_floor(name, line, trunks, seed):
    """Lays the forest floor's look into the top face terrain.py wrote: combed lines along it from its far edge to its near one, arcs round
    each foot opening toward the near edge, and each trunk's shadow across it. line is his line in the face's own pixels."""
    path = os.path.join(ART, name + '.json')
    doc = json.load(open(path, encoding='utf-8'))
    doc['Ops'] = doc['Ops'][:1]
    W = doc['Size'][0]
    rnd = np.random.default_rng(seed)
    xs = np.array([p[0] for p in line], float)
    ys = np.array([p[1] for p in line], float)
    top = lambda x: float(np.interp(x, xs, ys))
    ops = []
    for off in np.linspace(-17, 17, 9):
        amp, per, ph = rnd.uniform(1, 3), rnd.uniform(120, 300), rnd.uniform(0, 6.28)
        x0 = rnd.uniform(-30, 120)
        while x0 < W:
            x1 = min(W + 10, x0 + rnd.uniform(200, 600))
            pts = [[x, top(x) + off + amp * np.sin(x / per * 6.28 + ph)] for x in np.linspace(x0, x1, max(4, int((x1 - x0) / 30)))]
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': 0.8, 'Shade': 0.3})
            x0 = x1 + rnd.uniform(20, 90)
    for x, w in trunks:
        for r in np.arange(w * 0.6, w * 0.6 + 110, 8):
            pts = [[x + r * np.cos(a), top(x) - 6 + r * 0.2 * np.sin(a)] for a in np.linspace(0.15, 3.0, 16)]
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': 0.8, 'Shade': 0.3})
    for x, w in trunks:
        y0, y1 = top(x) - 6, top(x) + 24
        pts = [[x - w / 2, y0], [x + w / 2, y0], [x + w / 2 - 70, y1], [x - w * 0.8 - 80, y1]]
        ops.append({'Op': 'shadow', 'Points': [r1(p) for p in pts], 'Edge': [r1([x - w / 2, y0]), r1([x + w / 2, y0])], 'Reach': 60, 'Hi': 0.92, 'Lo': 0.3})
    doc['Ops'] += ops
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')


#--- The forest made uneven (Fabio, 2026-11-03: "most of the trees look very similar. Let's use my ribbed (ballpen) style a bit more"):
#--- one drawing per trunk, each its species' bark, and his ribbed conduit grown into most of them. Feet take their top from the trunk.
FOOT_H, FOOT_JOIN = 150, 64


def spine_of(W, H, lean, ph):
    """The trunk's middle down the sheet: straight, or leaning one way and back within one repeat so the edges meet."""
    ys = np.linspace(-6, H + 6, 26)
    xs = W / 2 + lean * np.sin(2 * np.pi * ys / TILE + ph)
    return [[round(float(x), 1), round(float(y), 1)] for x, y in zip(xs, ys)]


def at_y(spine, y):
    return float(np.interp(y, [p[1] for p in spine], [p[0] for p in spine]))


def prickles(rnd, spine, w, n, y0, y1):
    """A young ceiba's thorns: short cones off its bark, shaded, a little shadow under each."""
    ops = []
    for k in range(n):
        y = rnd.uniform(y0, y1)
        x = at_y(spine, y) + rnd.uniform(-0.38, 0.38) * w
        s = rnd.uniform(2.6, 4.2)
        pts = [[x - s, y + s * 0.6], [x + rnd.uniform(-1.5, 1.5), y - s * 1.8], [x + s, y + s * 0.6]]
        ops.append({'Op': 'form', 'Points': [r1(p) for p in pts], 'Sharp': True, 'Lo': 0.6, 'Hi': 1.0, 'Passes': 2, 'Width': 1.2})
        ops.append({'Op': 'shadow', 'Points': [r1([x - s, y + s * 0.5]), r1([x + s, y + s * 0.5]), r1([x + s, y + s * 0.5 + 6]), r1([x - s, y + s * 0.5 + 6])],
                    'Edge': [r1([x - s, y + s * 0.5]), r1([x + s, y + s * 0.5])], 'Reach': 5})
    return ops


def plates(rnd, spine, w, y0, y1):
    """A caoba's bark: scaly plates in rows, each a short furrow down its sides and a crack across its foot."""
    ops = []
    y = y0
    while y < y1:
        h = rnd.uniform(26, 48)
        cols = max(3, int(w // 13))
        off = rnd.uniform(0, 1)
        for c in range(cols):
            x = at_y(spine, y) + ((c + off) / cols - 0.5) * w * 0.92
            ops.append({'Op': 'outline', 'Points': [r1([x, y]), r1([x + rnd.uniform(-2, 2), y + h * 0.5]), r1([x + rnd.uniform(-1.5, 1.5), y + h])],
                        'Width': round(rnd.uniform(0.8, 1.3), 2), 'Shade': 0.6})
            if rnd.random() < 0.7:
                ops.append({'Op': 'outline', 'Points': [r1([x, y + h]), r1([x + w / cols * rnd.uniform(0.6, 1.0), y + h + rnd.uniform(-2, 2)])], 'Width': 0.9})
        y += h
    return ops


def roots_down(rnd, spine, w, n, H, freq=(1, 2)):
    """A jagüey's roots netted down its host: his ribbed conduits wandering across the trunk, each whole waves of the repeat, so they meet."""
    ops = []
    for k in range(n):
        f = int(rnd.choice(freq))
        ph, amp = rnd.uniform(0, 6.28), rnd.uniform(0.22, 0.48) * w
        pts = [[at_y(spine, y) + amp * np.sin(2 * np.pi * f * y / TILE + ph), y] for y in np.linspace(-14, H + 14, 30)]
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': round(rnd.uniform(7, 13), 1), 'Ribs': 0.42, 'Bow': 0.45})
    return ops


def spiral(rnd, spine, w, H, width=11):
    """A liana wound up the trunk, his ribbed conduit: only the turns in front are drawn, each going round out of sight at the edges."""
    ops, run = [], []
    ph = rnd.uniform(0, 6.28)
    for y in np.linspace(-20, H + 20, 400):
        a = 2 * np.pi * 2 * y / TILE + ph
        if np.cos(a) > -0.05:
            run.append([at_y(spine, y) + (w / 2) * np.sin(a), y + 6 * np.cos(a)])
            continue
        if len(run) > 3:
            ops.append({'Op': 'tube', 'Spine': [r1(p) for p in run[::3]], 'Width': width, 'Ribs': 0.4, 'Bow': 0.5})
        run = []
    if len(run) > 3:
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in run[::3]], 'Width': width, 'Ribs': 0.4, 'Bow': 0.5})
    return ops


def stub(rnd, spine, w, y, side, length):
    """A limb broken off short: his ribbed conduit out of the bark, frayed where it tore, a socket where it leaves."""
    x = at_y(spine, y) + side * w * 0.42
    q = [x + side * length, y - length * rnd.uniform(0.3, 0.6)]
    return [{'Op': 'tube', 'Spine': [r1([x - side * 6, y + 4]), r1([(x + q[0]) / 2, (y + q[1]) / 2 + 2]), r1(q)], 'Width': [16, 10], 'Ribs': 0.3, 'Cap2': 'fray'},
            {'Op': 'port', 'At': r1([x - side * 4, y + 2]), 'R': 6, 'Ribbed': True}]


def species(kind, w, seed, paper, pad, detail=1.0):
    """One trunk, TILE + OVERLAP tall, of its kind: 'ceiba' grey and thorned, 'caoba' in plates, 'almacigo' leaning and peeling, 'jaguey'
    netted with roots, 'liana' wound with one, 'ribbed' grown as his conduit. detail under 1 is a trunk further back, fewer marks."""
    rnd = np.random.default_rng(seed)
    W, H = int(w + 2 * pad), TILE + OVERLAP
    lean = min(pad - 6, w * 0.3) if kind == 'almacigo' else 0
    spine = spine_of(W, H, lean, rnd.uniform(0, 6.28))
    doc = {'Size': [W, H], 'Seed': seed, 'Paper': paper}
    if kind == 'ribbed':
        ops = [{'Op': 'tube', 'Spine': spine, 'Width': w, 'Ribs': 0.17, 'Bow': 0.4, 'Bands': [0.22, 0.66], 'Plate': [0.36, 0.5]}]
    else:
        ribs = {'ceiba': 0.42, 'caoba': 0.0, 'almacigo': 0.32, 'jaguey': 0.3, 'liana': 0.5}[kind]
        ops = [{'Op': 'tube', 'Spine': spine, 'Width': w, 'Style': 'groove', 'Ribs': ribs, 'Hi': round(0.72 * detail + 0.1, 2)}]
    if kind == 'ceiba':
        ops += fissures(rnd, W / 2 - w * 0.4, W / 2 + w * 0.4, H, max(2, int(w // 22)), 0.9)
        ops += prickles(rnd, spine, w, int(14 * detail), 30, TILE - 30)
        if detail >= 1:
            ops.append({'Op': 'tube', 'Spine': [r1([W / 2, 300]), r1([W / 2, 318])], 'Width': w + 4, 'Ribs': 0, 'Bands': [0.5]})
    elif kind == 'caoba':
        ops += plates(rnd, spine, w, -6, H + 6) if detail >= 0.8 else fissures(rnd, W / 2 - w * 0.4, W / 2 + w * 0.4, H, max(2, int(w // 12)), 0.9)
    elif kind == 'almacigo':
        ops += peel(rnd, spine, w, int(8 * detail) + 1, 30, TILE - 30, 0.08)
        ops += lenticels(rnd, spine, w, int(16 * detail), 20, TILE - 20)
    elif kind == 'jaguey':
        ops += roots_down(rnd, spine, w, max(3, int(7 * detail)), H)
    elif kind == 'liana':
        ops += fissures(rnd, W / 2 - w * 0.4, W / 2 + w * 0.4, H, max(3, int(w // 16)), 1.0)
        ops += spiral(rnd, spine, w, H, max(9, round(w * 0.15)))
    if detail >= 1 and pad >= 30 and kind in ('ceiba', 'caoba'):
        ops += stub(rnd, spine, w, rnd.uniform(140, 380), (-1, 1)[seed % 2], rnd.uniform(26, min(44, pad - 4)))
    doc['Ops'] = ops
    return doc, spine


def species_foot(kind, w, seed, paper, spine):
    """The foot a trunk of its kind stands on: its pipe carried down from where the repeat leaves it, then flaring into the floor; a ceiba
    on plank buttresses, a jagüey's roots running out into the earth as conduits; a riveted seam where the bark has grown over a plate."""
    rnd = np.random.default_rng(seed)
    W, H = int(w + 2 * FPAD), FOOT_H
    cx = W / 2
    #--- Down the trunk's own line through the join, then easing to the middle of the flare.
    pipe = [[at_y(spine, TILE + y), y] for y in (-20, 0, 24, FOOT_JOIN)] + [[cx, 112], [cx, H + 20]]
    ops = [{'Op': 'scribble', 'Region': [[2, H - 14], [W - 2, H - 14], [W - 2, H], [2, H]], 'Density': 0.9}]
    if kind in ('ceiba', 'liana'):
        for side, reach, top in ((-1, W / 2 - 4, 40), (1, W / 2 - 6, 56), (-1, W / 2 - 30, 70), (1, W / 2 - 22, 84)):
            ops.append({'Op': 'form', 'Points': [r1([cx + side * w * 0.3, top]), r1([cx + side * (w * 0.3 + reach * 0.4), top + (H - top) * 0.55]),
                                                 r1([cx + side * reach, H - 4]), r1([cx + side * w * 0.1, H - 4])], 'Sharp': True, 'Lo': 0.05, 'Hi': 0.7})
    style = {'Ribs': 0.17, 'Bow': 0.4} if kind == 'ribbed' else {'Style': 'groove', 'Ribs': 0.42, 'Hi': 0.72}
    ops.append(dict({'Op': 'tube', 'Spine': [r1(p) for p in pipe], 'Width': w}, **style))
    px = lambda y: round(float(np.interp(y, [p[1] for p in pipe], [p[0] for p in pipe])), 1)
    ops.append(dict({'Op': 'tube', 'Spine': [[px(76), 76], [px(94), 94], [cx, 112]], 'Width': [w, w + 22]}, **style))
    ops.append(dict({'Op': 'tube', 'Spine': [[cx, 108], [cx, H + 12]], 'Width': [w + 22, W - 6]}, **style))
    if kind == 'jaguey':
        for k in range(5):
            side = (-1, 1)[k % 2]
            x = cx + side * rnd.uniform(0.1, 0.45) * w
            ops.append({'Op': 'tube', 'Spine': [r1([x, 60]), r1([x + side * rnd.uniform(10, 30), H - 40]), r1([x + side * rnd.uniform(30, FPAD + w * 0.2), H - 6])],
                        'Width': [round(rnd.uniform(8, 12), 1), 6], 'Ribs': 0.42, 'Bow': 0.45})
    for k in range(6):
        side = -1 if k % 2 else 1
        ops.append({'Op': 'root', 'Start': r1([cx + side * rnd.uniform(w / 2, W / 2 - 6), H - 6]), 'Angle': round(90 + side * rnd.uniform(50, 75), 1),
                    'Length': round(rnd.uniform(14, 26), 1), 'Width': 1.3, 'Depth': 2})
    if kind in ('ceiba', 'caoba', 'ribbed'):
        ops.append({'Op': 'rivets', 'Path': [r1([cx - w / 2 + 6, H - 34]), r1([cx, H - 40]), r1([cx + w / 2 - 6, H - 34])], 'Spacing': 10, 'R': 1.4})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


#--- Name, note, kind, width, seed, card, pad, detail; each gets a foot, its name with FOOT after it: on his line, and just behind it (0.9).
SPECIES = [
    ('BP311FTCEIBA', 'A ceiba on his line: grey, thorned, a collar and a broken ribbed limb.', 'ceiba', 86, 3111, 'gris', FPAD, 1.0),
    ('BP313FTCAOBA', 'A caoba on his line: brown bark in scaly plates.', 'caoba', 60, 3131, 'brown', FPAD, 1.0),
    ('BP315FTALMACIGO', 'An almácigo on his line: copper, peeling, leaning one way and back.', 'almacigo', 54, 3151, 'copperdark', FPAD, 1.0),
    ('BP317FTJAGUEY', 'A jagüey on his line: its ribbed roots netted down the host it strangles.', 'jaguey', 74, 3171, 'brown', FPAD, 1.0),
    ('BP319FTLIANA', 'A great ceiba on his line, a ribbed liana wound up it.', 'liana', 100, 3191, 'gris', FPAD, 1.0),
    ('BP321FTRIBBED', 'A young trunk on his line grown as his ribbed conduit: collars and a riveted plate.', 'ribbed', 46, 3211, 'ocre', FPAD, 1.0),
    ('BP323FTCAOBAMID', 'A caoba just behind his line (0.9).', 'caoba', 40, 3231, 'brown', FPAD, 0.8),
    ('BP325FTCEIBAMID', 'A ceiba just behind his line (0.9).', 'ceiba', 54, 3251, 'gris', FPAD, 0.8),
    ('BP327FTJAGUEYMID', 'A jagüey just behind his line (0.9).', 'jaguey', 44, 3271, 'copperdark', FPAD, 0.8),
]
#--- With no foot: the back rows (0.7-0.8), and in front (1.25, 1.5), where the ribbing must read through the dark.
COLUMNS = [
    ('BP329FTBACKRIB', 'A back trunk (0.7-0.8) grown ribbed.', 'ribbed', 32, 3291, 'brown', 2, 0.5),
    ('BP330FTBACKLEAN', 'A back trunk (0.7-0.8), an almácigo leaning.', 'almacigo', 30, 3301, 'gris', 12, 0.5),
    ('BP331FTBACKJAGUEY', 'A back trunk (0.7-0.8), netted with roots.', 'jaguey', 52, 3311, 'gris', 4, 0.5),
    ('BP332FTFRONTJAGUEY', 'A jagüey in front (1.25), its roots netted down it.', 'jaguey', 110, 3321, 'brown', 4, 1.0),
    ('BP333FTFRONTRIB', 'A ceiba in front (1.5), wide, a ribbed liana wound up it.', 'liana', 140, 3331, 'gris', 4, 1.0),
]


def snag(seed):
    """A ceiba dead on its feet, on his line: the trunk broken off at a jagged top, splinters, a ribbed limb stub, a socket in the break."""
    rnd = np.random.default_rng(seed)
    W, H = 190, 470
    cx, w = 95, 78
    top = [[cx - w / 2, 126], [cx - 30, 104], [cx - 22, 118], [cx - 12, 64], [cx - 6, 100], [cx + 2, 88], [cx + 10, 112], [cx + 18, 40], [cx + 24, 96],
           [cx + 32, 80], [cx + w / 2, 104]]
    body = top + [[cx + w / 2 + 4, 300], [cx + w / 2 + 40, H - 4], [cx - w / 2 - 44, H - 4], [cx - w / 2 - 4, 300]]
    ops = [{'Op': 'scribble', 'Region': [[4, H - 14], [W - 4, H - 14], [W - 4, H], [4, H]], 'Density': 0.9},
           {'Op': 'form', 'Points': body, 'Sharp': True, 'Along': [[cx, 60], [cx, H]], 'Lo': 0.06, 'Hi': 0.75, 'Width': 2.0}]
    ops += fissures(rnd, cx - 30, cx + 30, H - 40, 5, 1.0, 130)
    #--- The splinters: long strokes down from each tooth of the break, and the dark heart where it is rotting.
    for x, y in ((cx - 12, 64), (cx + 18, 40), (cx + 32, 80), (cx - 30, 104)):
        ops.append({'Op': 'outline', 'Points': [[x, y], r1([x + rnd.uniform(-2, 2), y + rnd.uniform(30, 50)])], 'Width': 1.1})
    ops.append({'Op': 'scribble', 'Region': [[cx - 10, 104], [cx + 8, 100], [cx + 12, 118], [cx - 8, 122]], 'Density': 1.1})
    ops += stub(rnd, [[cx, 0], [cx, H]], w, 230, 1, 50)
    ops.append({'Op': 'tube', 'Spine': [[cx - 40, 200], [cx - 10, 260], [cx + 36, 300], [cx + 20, 380], [cx - 30, 420]], 'Width': 9, 'Ribs': 0.42})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def stump(seed, W=130, H=96, paper='brown'):
    """A carbonero's stump: felled by axe, the cut a slanting face of fresh wood with its rings, the bark round it."""
    rnd = np.random.default_rng(seed)
    cx, w = W / 2, W - 30
    body = [[cx - w / 2, 22], [cx - w / 2 - 4, H - 20], [cx - w / 2 - 14, H - 3], [cx + w / 2 + 14, H - 3], [cx + w / 2 + 4, H - 20], [cx + w / 2, 18]]
    ops = [{'Op': 'scribble', 'Region': [[2, H - 10], [W - 2, H - 10], [W - 2, H], [2, H]], 'Density': 0.9},
           {'Op': 'form', 'Points': body, 'Along': [[cx, 18], [cx, H]], 'Lo': 0.08, 'Hi': 0.8, 'Width': 1.8}]
    ops += fissures(rnd, cx - w * 0.4, cx + w * 0.4, H - 10, 4, 0.9, 30)
    ops.append({'Op': 'form', 'Points': ellipse(cx, 22, w / 2, 12, 22, 0.04, rnd), 'Lo': 0.0, 'Hi': 0.25, 'Width': 1.4})
    for k in (0.3, 0.55, 0.8):
        ops.append({'Op': 'outline', 'Points': ellipse(cx + 3, 23, w / 2 * k, 12 * k, 16, 0.06, rnd), 'Closed': True, 'Width': 0.8})
    ops.append({'Op': 'outline', 'Points': [r1([cx - w / 2 + 8, 18]), r1([cx - 6, 30]), r1([cx + w / 2 - 10, 14])], 'Width': 1.2})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def woodpile(seed, W=300, H=120):
    """The carboneros' cut wood, stacked for the kiln: billets end on, each a round of rings, between two stakes."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'scribble', 'Region': [[4, H - 10], [W - 4, H - 10], [W - 4, H], [4, H]], 'Density': 0.9}]
    for x in (14, W - 14):
        ops.append({'Op': 'tube', 'Spine': [[x, H + 4], r1([x + rnd.uniform(-3, 3), 4])], 'Width': 9, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Cap2': 'fray'})
    r = 15
    for row in range(3):
        y = H - 14 - r - row * (2 * r - 3)
        x = 34 + (row % 2) * r
        while x < W - 32:
            rr = r * rnd.uniform(0.82, 1.08)
            ops.append({'Op': 'form', 'Points': ellipse(x, y, rr, rr * 0.94, 16, 0.05, rnd), 'Lo': 0.0, 'Hi': 0.35, 'Width': 1.5})
            ops.append({'Op': 'outline', 'Points': ellipse(x + 1, y + 1, rr * 0.5, rr * 0.47, 10, 0.08, rnd), 'Closed': True, 'Width': 0.8})
            ops.append({'Op': 'dot', 'At': r1([x + 1, y + 1]), 'R': 1.4})
            x += 2 * r + rnd.uniform(-1, 2)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


VARIETY = [
    ('BP334FTSNAG', 'A ceiba dead on its feet on his line, broken off at a jagged top: a still.', lambda: snag(3341), {}),
    ('BP335STUMP', "A carbonero's stump, the axe cut's face and its rings.", lambda: stump(3351), {}),
    ('BP336STUMPB', 'Another stump, lower and wider, on gris.', lambda: stump(3361, 160, 78, 'gris'), {}),
    ('BP337LENA', "The carboneros' cut wood stacked for the kiln, billets end on.", lambda: woodpile(3371), {}),
]


def build_variety(only, entries):
    for name, note, kind, w, seed, paper, pad, detail in SPECIES:
        doc, spine = species(kind, w, seed, paper, pad, detail)
        if not only or name in only:
            write(name, dict({'Note': note}, **doc))
            entries.append({'Name': name, 'Note': note, 'TileY': OVERLAP, 'Mipmaps': True})
        if not only or name in only or name + 'FOOT' in only:
            write(name + 'FOOT', dict({'Note': f'The foot {name} stands on; its top is the trunk\'s first rows.'}, **species_foot(kind, w, seed + 1, paper, spine)))
            entries.append({'Name': name + 'FOOT', 'Note': f'The foot {name} stands on.', 'TopFrom': [name, FOOT_JOIN], 'Mipmaps': True})
    for name, note, kind, w, seed, paper, pad, detail in COLUMNS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **species(kind, w, seed, paper, pad, detail)[0]))
        entries.append({'Name': name, 'Note': note, 'TileY': OVERLAP, 'Mipmaps': True})
    for name, note, make, extra in VARIETY:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append(dict({'Name': name, 'Note': note}, **extra))


def build(only=()):
    entries = []
    for base, note, style, w, seed, pad in TRUNKS:
        for paper, suffix in CARDS:
            name = base + suffix
            if only and name not in only and base not in only:
                continue
            write(name, dict({'Note': note + (f' On {paper}.' if suffix else '')}, **trunk(style, w, seed, pad, paper)))
            entries.append({'Name': name, 'Note': note, 'TileY': OVERLAP, **({'Mipmaps': True} if style in ('far', 'back') else {})})
    for base, note, w, seed in FEET:
        for paper, suffix in CARDS:
            name = base + suffix
            if only and name not in only and base not in only:
                continue
            write(name, dict({'Note': note}, **foot(w, seed, paper)))
            entries.append({'Name': name, 'Note': note})
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    build_variety(only, entries)
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
