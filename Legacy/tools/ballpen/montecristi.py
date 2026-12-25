"""Montecristi in the recipe (PATRIA 3.4d, milestone 8): the dry forest of the Línea Noroeste round Gómez's house and the bohíos
past it. Almácigos (gumbo limbo, its copper bark peeling) in front, behind and on his line, the one in the corral with a high limb its
liana hangs from and a low limb he walks; guayacán in blue flower, cardón and tuna, the cactus hedge round the corral, cana palms,
bayahonda, uva de playa at the shore, maguey in front, El Morro far off; the bohíos, the cocina, the aljibe, the ox cart; goats, a
man leading his donkey, frigatebirds.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/montecristi.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
A creature's frames are drawn side by side on one sheet, facing right. A Tall trunk repeats up and down (TileY).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1, TILE, OVERLAP, CARDS
#--- The almácigos' red cards toned down (Fabio, 2026-11-20: "too red"); the names keep their card's suffix.
MUTED = {'rojo': 'copper', 'crimson': 'copperdark'}
import canada
from hills import leaf_cluster, crown
from buildings import op, box, under
from countryside import cumbrera, doorway, post
import landscape as L

#--- The almácigo in the corral: its drawing's size, the trunk's middle at its foot, the knot its liana hangs from.
CORRAL_TREE = (1040, 700)
CORRAL_TRUNK = 770
CORRAL_KNOT = (60, 222)
#--- The low limb he walks: the drawing's size; its top is its first row, the trunk at its east end.
LOW_LIMB = (660, 70)
#--- The aljibe: its size, the flat top a one-way ledge of its own.
ALJIBE = (150, 156)
#--- The carreta's wheel: its hub in the cart's picture and its radius.
CART_WHEEL = (186, 82, 48)
#--- The cocina's chimney gap, where its smoke leaves, in picture pixels.
COCINA_SMOKE = (150, 22)


def peel(rnd, spine, w, n, y0, y1, light=0.12):
    """Almácigo bark peeling: papery strips lifted off the copper trunk, each a lit patch with its curled edge dark and a shadow under."""
    ops = []
    for k in range(n):
        y = rnd.uniform(y0, y1)
        cx = float(np.interp(y, [p[1] for p in spine], [p[0] for p in spine]))
        x = cx + rnd.uniform(-0.32, 0.28) * w
        a, b = rnd.uniform(6, 14), rnd.uniform(3, 6)
        pts = [[x - a, y], [x - a * 0.3, y - b], [x + a, y - b * 0.6], [x + a * 0.6, y + b * 0.4]]
        ops.append({'Op': 'form', 'Points': [r1(p) for p in pts], 'Lo': 0.0, 'Hi': light, 'Passes': 1, 'Rim': 0.0, 'Width': 0.8})
        ops.append({'Op': 'outline', 'Points': [r1([x - a * 0.3, y - b]), r1([x + a, y - b * 0.6]), r1([x + a + 2, y - b * 0.2])], 'Width': 1.1})
        ops.append({'Op': 'shadow', 'Points': [r1([x - a, y]), r1([x + a * 0.6, y + b * 0.4]), r1([x + a * 0.6, y + b * 0.4 + 5]), r1([x - a, y + 5])],
                    'Edge': [r1([x - a, y]), r1([x + a * 0.6, y + b * 0.4])], 'Reach': 5})
    return ops


def lenticels(rnd, spine, w, n, y0, y1):
    """The short dark dashes across a smooth bark."""
    ops = []
    for k in range(n):
        y = rnd.uniform(y0, y1)
        cx = float(np.interp(y, [p[1] for p in spine], [p[0] for p in spine]))
        x = cx + rnd.uniform(-0.4, 0.4) * w
        ops.append({'Op': 'outline', 'Points': [r1([x - 3, y]), r1([x + 3, y + rnd.uniform(-0.6, 0.6)])], 'Width': 0.9})
    return ops


def almacigo_trunk(style, w, seed, paper):
    """An almácigo crossing the whole view, TILE + OVERLAP tall: it leans one way and back within the repeat so the edges meet,
    copper bark in heavy pen with strips peeling to paper."""
    rnd = np.random.default_rng(seed)
    A = w * 0.35
    W, H = int(w + 2 * A + 8), TILE + OVERLAP
    ys = np.linspace(-4, H + 4, 24)
    xs = W / 2 + A * np.sin(2 * np.pi * ys / TILE + 0.4)
    spine = [[float(x), float(y)] for x, y in zip(xs, ys)]
    body = [r1([x - w / 2, y]) for x, y in spine] + [r1([x + w / 2, y]) for x, y in spine[::-1]]
    doc = {'Size': [W, H], 'Seed': seed, 'Paper': paper}
    if style == 'heavy':
        doc['Weight'] = 'heavy'
        ops = [{'Op': 'form', 'Points': body, 'Along': [r1(p) for p in spine]}]
        ops += peel(rnd, spine, w, 9, 30, TILE - 30, 0.1)
    else:
        ops = [{'Op': 'form', 'Points': body, 'Along': [r1(p) for p in spine], 'Lo': 0.04, 'Hi': 0.5}]
        ops += peel(rnd, spine, w, 6, 30, TILE - 30, 0.06)
    ops += lenticels(rnd, spine, w, 14, 20, TILE - 20)
    doc['Ops'] = ops
    return doc


#--- Name, note, style, width, seed: in front (1.25, 1.5) and behind (0.7-0.85), each on the palmar's three cards.
TRUNKS = [
    ('BP232ALMACIGOFRONTA', 'An almácigo in front (1.25) crossing the whole view: copper bark in heavy pen, strips peeling to paper.', 'heavy', 66, 2321),
    ('BP233ALMACIGOFRONTB', 'Another in front (1.5), wider: 88.', 'heavy', 88, 2331),
    ('BP234ALMACIGOBACK', 'An almácigo trunk behind (0.7-0.85), its crown above the view: a shaded side, a few peeling strips.', 'back', 40, 2341),
]


def almacigo(seed):
    """An almácigo behind (0.8-0.9): a short trunk that splits low into sinuous limbs spreading wide, the crown thin; the leaves are
    BP236's, on their own card."""
    rnd = np.random.default_rng(seed)
    W, H = 620, 600
    cx = W / 2
    trunk = [[cx, H + 6], [cx - 14, 480], [cx + 10, 380], [cx - 4, 330]]
    ops = [{'Op': 'scribble', 'Region': [[cx - 60, H - 10], [cx + 60, H - 10], [cx + 70, H], [cx - 70, H]], 'Density': 0.8},
           {'Op': 'tube', 'Spine': trunk, 'Width': [58, 44], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6}]
    ops += peel(rnd, trunk, 50, 7, 360, H - 20, 0.08)
    for ex, ey in ((-250, 170), (-120, 90), (60, 70), (230, 140), (-40, 200)):
        mid = [cx + ex * 0.45 + rnd.uniform(-20, 20), 300 - abs(ex) * 0.2]
        limb = [[cx - 4, 334], r1(mid), r1([cx + ex, ey])]
        ops.append({'Op': 'tube', 'Spine': limb, 'Width': [26, 9], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6, 'Cap2': 'fray'})
    ops.append({'Op': 'port', 'At': [cx - 6, 420], 'R': 9, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': MUTED['rojo'], 'Ops': ops}


def almacigo_leaves(seed, W, H, tips, n=10):
    """An almácigo's leaves alone, on turquesa, stacked over the tree: loose sprays of leaflets at the ends of its limbs."""
    rnd = np.random.default_rng(seed)
    ops = []
    for c in tips:
        for k in range(n):
            p = np.array(c, float) + rnd.uniform(-46, 46, 2) * [1, 0.6]
            ops += leaf_cluster(rnd, p, 3, 20, lo=0.06, hi=0.7)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


ALMACIGO_TIPS = [(60, 170), (190, 90), (370, 70), (540, 140), (270, 200), (130, 150), (460, 100)]


def corral_tree(seed):
    """The almácigo in the corral, on his line: a trunk leaning west, a high limb sweeping up west over the hedge to the knot its liana
    hangs from, a short crown east; the low limb he walks is BP238, laid over it."""
    rnd = np.random.default_rng(seed)
    W, H = CORRAL_TREE
    t = CORRAL_TRUNK
    kx, ky = CORRAL_KNOT
    trunk = [[t, H + 6], [t + 12, 560], [t - 16, 440], [t, 330]]
    ops = [{'Op': 'scribble', 'Region': [[t - 80, H - 12], [t + 80, H - 12], [t + 90, H], [t - 90, H]], 'Density': 0.9}]
    #--- The high limb, long, from the fork up west to the knot and a little past it.
    high = [[t - 4, 330], [t - 160, 250], [t - 380, 238], [t - 560, 214], [kx + 10, ky - 4], [kx - 40, ky - 26]]
    ops.append({'Op': 'tube', 'Spine': high, 'Width': [40, 12], 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.6, 'Bands': [0.4], 'Cap2': 'fray'})
    ops += peel(rnd, [[p[0], p[1]] for p in sorted(high, key=lambda p: p[1])], 18, 3, ky, 330, 0.08)
    #--- Twigs rising off the high limb, and the crown east and up.
    for a, b in (((610, 250), (580, 150)), ((390, 238), (400, 140)), ((210, 214), (180, 120))):
        ops.append({'Op': 'tube', 'Spine': [list(a), r1([(a[0] + b[0]) / 2 + 10, (a[1] + b[1]) / 2]), list(b)], 'Width': [12, 5], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6, 'Cap2': 'fray'})
    for ex, ey in ((60, 120), (160, 160), (-60, 80), (-190, 150), (110, 60), (190, 230)):
        ops.append({'Op': 'tube', 'Spine': [[t, 336], r1([t + ex * 0.5, 230]), r1([t + ex, ey])], 'Width': [24, 8], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6, 'Cap2': 'fray'})
    ops.append({'Op': 'tube', 'Spine': trunk, 'Width': [86, 60], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.62})
    ops += peel(rnd, trunk, 74, 10, 340, H - 30, 0.08)
    ops += lenticels(rnd, trunk, 74, 16, 340, H - 30)
    #--- The machine: a ribbed eye where the high limb leaves, the knot a socket the liana comes out of.
    ops.append({'Op': 'port', 'At': [t - 30, 338], 'R': 12, 'Ribbed': True})
    ops.append({'Op': 'port', 'At': [kx, ky], 'R': 8, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': MUTED['crimson'], 'Ops': ops}


CORRAL_TIPS = [(CORRAL_TRUNK + 60, 120), (CORRAL_TRUNK + 160, 160), (CORRAL_TRUNK - 60, 80), (CORRAL_TRUNK - 190, 150), (CORRAL_TRUNK + 110, 60),
               (CORRAL_TRUNK + 190, 230), (580, 150), (400, 140), (180, 120), (CORRAL_KNOT[0] + 30, 190)]


def low_limb(seed):
    """The corral almácigo's low limb, the one-way ledge he walks west to east over the hedge: its top along the drawing's first rows,
    thick and lumpy at the trunk (east), thinning west to a frayed tip that turns up, bark peeling, leaves under it."""
    rnd = np.random.default_rng(seed)
    W, H = LOW_LIMB
    spine = [[0, 8], [120, 11], [260, 15], [400, 15], [540, 19], [W + 6, 25]]
    ops = [{'Op': 'tube', 'Spine': [[40, 10], [20, 6], [8, -4]], 'Width': [8, 4], 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.62, 'Cap2': 'fray'}]
    ops.append({'Op': 'tube', 'Spine': spine, 'Width': [9, 46], 'Cap': 'fray', 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.62, 'Bands': [0.45, 0.8]})
    #--- Lumps under it where twigs were lost.
    for x, r in ((210, 7), (390, 9), (560, 11)):
        y = 15 + (x / W) * 22
        ops.append({'Op': 'form', 'Points': [r1([x - r * 1.6, y]), r1([x, y + r * 1.4]), r1([x + r * 1.6, y])], 'Lo': 0.1, 'Hi': 0.7, 'Passes': 1})
    for x in (90, 250, 420, 560):
        ops += leaf_cluster(rnd, np.array([x, 36.0]), 4, 16)
    for x in (180, 380):
        ops.append({'Op': 'tube', 'Spine': [[x, 24], [x - 10, 46], [x - 24, 62]], 'Width': [6, 2], 'Ribs': 0, 'Cap2': 'fray'})
    ops.append({'Op': 'port', 'At': [330, 18], 'R': 5, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': MUTED['crimson'], 'Ops': ops}


def guayacan(seed):
    """A guayacán behind (0.85): a short gnarled dark trunk, twisting limbs, a dense rounded crown; its blue flowers are on turquesa,
    and so is the whole drawing."""
    rnd = np.random.default_rng(seed)
    W, H = 560, 520
    cx = W / 2
    ops = [{'Op': 'scribble', 'Region': [[cx - 50, H - 10], [cx + 50, H - 10], [cx + 60, H], [cx - 60, H]], 'Density': 0.9},
           {'Op': 'tube', 'Spine': [[cx, H + 6], [cx + 18, 430], [cx - 16, 360], [cx + 6, 300]], 'Width': [52, 38], 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.8}]
    for ex, ey in ((-170, 210), (-60, 170), (90, 160), (190, 220)):
        ops.append({'Op': 'tube', 'Spine': [[cx + 6, 304], r1([cx + ex * 0.4 + rnd.uniform(-20, 20), 270]), r1([cx + ex, ey])], 'Width': [22, 10], 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.8})
    lumps = [(150, 200, 110, 70), (280, 140, 130, 80), (420, 200, 110, 70), (280, 230, 150, 60), (200, 120, 80, 50), (370, 120, 80, 50)]
    ops += crown(rnd, lumps, 9, 0.12, 0.85)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def guayacan_flowers(seed):
    """The guayacán's flowers alone, stacked over it on papel: little five-petalled stars in clusters over the crown."""
    rnd = np.random.default_rng(seed)
    W, H = 560, 520
    ops = []
    for k in range(16):
        c0 = np.array([rnd.uniform(90, W - 90), rnd.uniform(90, 260)])
        for j in range(5):
            c = c0 + rnd.uniform(-18, 18, 2)
            pts = [r1(c + 6 * np.array([np.cos(a), np.sin(a)]) * (1.0 if i % 2 == 0 else 0.45)) for i, a in enumerate(np.linspace(0, 2 * np.pi, 11)[:-1])]
            ops.append({'Op': 'form', 'Points': pts, 'Lo': 0.0, 'Hi': 0.15, 'Passes': 1, 'Width': 0.7})
            ops.append({'Op': 'dot', 'At': r1(c), 'R': 1.1})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def cardon(seed, H, stems):
    """A cardón (cayuco) as it grows on the Línea: landscape.cayuco at full size, a clump of slim ribbed columns from a short trunk."""
    rnd = np.random.default_rng(seed)
    w = 18
    W = int(w * (stems * 1.25 + 3))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': L.cayuco(rnd, W / 2, H - 4, H - 12, stems, w, contour=1.3, hi=0.55)}


def tuna_pads(rnd, ops, x0, x1, H, top, count):
    """Tuna pads, the flat joints of the prickly pear, piled on each other, each a shaded oval with its areoles and a few spines."""
    for k in range(count):
        c = np.array([rnd.uniform(x0, x1), rnd.uniform(top, H - 16)])
        a, b = rnd.uniform(14, 22), rnd.uniform(9, 13)
        tilt = rnd.uniform(-0.9, 0.9)
        rot = np.array([[np.cos(tilt), -np.sin(tilt)], [np.sin(tilt), np.cos(tilt)]])
        pts = [r1(c + rot @ np.array([a * np.cos(t), b * np.sin(t)])) for t in np.linspace(0, 2 * np.pi, 11)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': 0.06, 'Hi': 0.65, 'Passes': 2})
        for j in range(4):
            p = c + rot @ np.array([rnd.uniform(-a, a) * 0.6, rnd.uniform(-b, b) * 0.6])
            ops.append({'Op': 'dot', 'At': r1(p), 'R': 0.9})
            q = p + np.array([rnd.uniform(-6, 6), rnd.uniform(-7, -3)])
            ops.append({'Op': 'tube', 'Spine': [r1(p), r1(q)], 'Width': [0.9, 0.3], 'Ribs': 0})
        if rnd.uniform() < 0.25:
            f = c + rot @ np.array([0, -b])
            ops.append({'Op': 'form', 'Points': [r1(f + [-4, 0]), r1(f + [0, -6]), r1(f + [4, 0]), r1(f + [0, 3])], 'Lo': 0.0, 'Hi': 0.15, 'Passes': 1, 'Width': 0.8})


def hedge(seed, W=340, H=76):
    """The corral's living fence (Hurts): tuna piled thick between stakes of almácigo that have taken root and sprouted, a cardón
    stub here and there. Too wide to jump; it hurts to go through."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'scribble', 'Region': [[6, H - 16], [W - 6, H - 16], [W, H], [0, H]], 'Density': 1.0}]
    tuna_pads(rnd, ops, 10, W - 10, H, 8, 46)
    for x in np.linspace(24, W - 24, 5) + rnd.uniform(-10, 10, 5):
        ops.append({'Op': 'tube', 'Spine': [r1([x, H + 2]), r1([x + rnd.uniform(-3, 3), 6])], 'Width': [11, 9], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.6, 'Cap2': 'fray'})
        ops += leaf_cluster(rnd, np.array([x, 8.0]), 4, 12, lo=0.06, hi=0.7)
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [10, 22], 'Height': [6, 14]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def thorn_hedge(seed, W=340, H=76):
    """The corral's living fence as a thing that hurts (Fabio, 2026-12-15: the tuna behind is perfect, this one must be plain to the player
    as the one that damages). The background clump's tuna, but darker and armed: long pale thorns stand out from every pad and crown the
    outline, the sprouted stakes are barbed with hooked thorns, a barbed strand sags between them, and red tunas sit on the pad tops
    (card 1, on rojo). Same size as BP243HEDGE, so its place and its Hurts box stay."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'scribble', 'Region': [[6, H - 16], [W - 6, H - 16], [W, H], [0, H]], 'Density': 1.3}]
    pads = []
    for k in range(44):
        c = np.array([rnd.uniform(14, W - 14), rnd.uniform(16, H - 16)])
        a, b = rnd.uniform(13, 20), rnd.uniform(8, 12)
        tilt = rnd.uniform(-0.9, 0.9)
        rot = np.array([[np.cos(tilt), -np.sin(tilt)], [np.sin(tilt), np.cos(tilt)]])
        ops.append({'Op': 'form', 'Points': [r1(c + rot @ np.array([a * np.cos(t), b * np.sin(t)])) for t in np.linspace(0, 2 * np.pi, 11)[:-1]],
                    'Lo': 0.22, 'Hi': 0.9, 'Passes': 3, 'Rim': 0.5})
        pads.append((c, a, b, rot))
    #--- Each pad's areoles, and from each a thorn twice the background's, standing out from the pad's middle.
    for c, a, b, rot in pads:
        for j in range(6):
            t = rnd.uniform(0, 2 * np.pi)
            p = c + rot @ np.array([a * 0.75 * np.cos(t), b * 0.75 * np.sin(t)])
            out = p - c + np.array([0, -4.0])
            out /= max(1e-6, np.hypot(*out))
            ln = rnd.uniform(7, 12)
            ops.append({'Op': 'dot', 'At': r1(p), 'R': 1.1})
            ops.append({'Op': 'tube', 'Spine': [r1(p), r1(p + out * ln)], 'Width': [1.5, 0.2], 'Ribs': 0, 'Contour': 0.9})
    #--- Stakes of almácigo, sprouted, with hooked thorns down them; one grown into a ribbed socket at its head.
    xs = np.linspace(26, W - 26, 5) + rnd.uniform(-8, 8, 5)
    heads = []
    for i, x in enumerate(xs):
        top = np.array([x + rnd.uniform(-3, 3), 7.0])
        ops.append({'Op': 'tube', 'Spine': [r1([x, H + 2]), r1(top)], 'Width': [11, 8], 'Style': 'groove', 'Ribs': 0.45, 'Hi': 0.8,
                    'Cap2': 'socket' if i == 2 else 'fray'})
        for y in np.arange(H - 10, 14, -9.0):
            side = 1 if int(y) % 2 else -1
            base = np.array([x + side * 4.5, y])
            ops.append({'Op': 'tube', 'Spine': [r1(base), r1(base + [side * 5, -3]), r1(base + [side * 6.5, -6])], 'Width': [1.6, 0.2], 'Ribs': 0, 'Contour': 0.9})
        if i != 2:
            ops += leaf_cluster(rnd, top, 4, 11, lo=0.08, hi=0.75)
        heads.append(top + [0, 12.0])
    #--- A barbed strand sagging stake to stake, a twist of thorns at every hand's width.
    for p, q in zip(heads[:-1], heads[1:]):
        mid = (p + q) / 2 + [0, 10.0]
        strand = [r1(p), r1((p + mid) / 2 + [0, 2.5]), r1(mid), r1((mid + q) / 2 + [0, 2.5]), r1(q)]
        ops.append({'Op': 'outline', 'Points': strand, 'Width': 1.2})
        for f in np.linspace(0.12, 0.88, 5):
            k = (1 - f) ** 2 * p + 2 * (1 - f) * f * (mid + [0, 10.0]) + f * f * q
            for ang in (0.8, 2.3, 3.9, 5.4):
                v = np.array([np.cos(ang), np.sin(ang)]) * 4.5
                ops.append({'Op': 'tube', 'Spine': [r1(k), r1(k + v)], 'Width': [1.3, 0.2], 'Ribs': 0, 'Contour': 0.8})
    #--- Long thorns crowning the outline from the top pads' edges, so its edge reads armed even in the dark.
    for c, a, b, rot in pads:
        if c[1] - b > 26:
            continue
        for t in np.linspace(-2.6, -0.5, 4) + rnd.uniform(-0.15, 0.15):
            p = c + rot @ np.array([a * np.cos(t), b * np.sin(t)])
            out = p - c
            out /= max(1e-6, np.hypot(*out))
            tip = p + out * rnd.uniform(7, 11)
            tip[1] = max(1.5, tip[1])
            ops.append({'Op': 'tube', 'Spine': [r1(p), r1(tip)], 'Width': [1.6, 0.2], 'Ribs': 0, 'Contour': 0.9})
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [10, 22], 'Height': [6, 14]})
    #--- Red tunas on the pads' tops, on their own card.
    fruit = []
    for c, a, b, rot in pads[::3]:
        f = c + rot @ np.array([rnd.uniform(-a, a) * 0.4, -b * 0.95])
        fruit.append({'Op': 'form', 'Points': [r1(f + [-3.5, 1]), r1(f + [-3, -5]), r1(f + [0, -7.5]), r1(f + [3, -5]), r1(f + [3.5, 1]), r1(f + [0, 2.5])],
                      'Lo': 0.05, 'Hi': 0.75, 'Passes': 2, 'Width': 1.0})
        fruit.append({'Op': 'dot', 'At': r1(f + [-1, -3.5]), 'R': 0.6})
        fruit.append({'Op': 'dot', 'At': r1(f + [1.5, -1.5]), 'R': 0.6})
    #--- Drawn twice its size and printed down (redraw.enlarged), so the thorns come out fine rather than clotted.
    from redraw import enlarged
    return [{'Size': [W * 2, H * 2], 'Print': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': [enlarged(o, 2) for o in ops]},
            {'Size': [W * 2, H * 2], 'Print': [W, H], 'Seed': seed + 1, 'Paper': 'rojo', 'Ops': [enlarged(o, 2) for o in fruit]}]


def tuna(seed):
    """A clump of tuna on his line or behind, pads piled two and three high, a yellow flower or two."""
    rnd = np.random.default_rng(seed)
    W, H = 150, 110
    ops = [{'Op': 'scribble', 'Region': [[20, H - 10], [W - 20, H - 10], [W - 10, H], [10, H]], 'Density': 0.9}]
    tuna_pads(rnd, ops, 30, W - 30, H, 14, 12)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def maguey(seed):
    """A maguey in front (1.3): a rosette of stiff toothed leaves out of the bottom of the view, its tall flower pole with branched
    flower heads, swaying."""
    rnd = np.random.default_rng(seed)
    W, H = 420, 820
    cx = W / 2
    pole = [[cx, H - 160], [cx + 8, 420], [cx - 6, 200], [cx + 4, 20]]
    ops = [{'Op': 'tube', 'Spine': pole, 'Width': [14, 6], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.7}]
    for y, side in ((60, 1), (110, -1), (160, 1), (210, -1), (260, 1)):
        x = float(np.interp(y, [p[1] for p in pole[::-1]], [p[0] for p in pole[::-1]]))
        end = [x + side * rnd.uniform(40, 60), y - 18]
        ops.append({'Op': 'tube', 'Spine': [r1([x, y]), r1(end)], 'Width': [4, 2], 'Ribs': 0})
        for j in range(5):
            ops.append({'Op': 'ball', 'At': r1(np.array(end) + rnd.uniform(-9, 9, 2)), 'R': round(rnd.uniform(3, 5), 1)})
    for ang in (-170, -150, -128, -108, -90, -72, -52, -30, -10, -118, -62):
        a = np.radians(ang + rnd.uniform(-5, 5))
        L = rnd.uniform(160, 220) * (1.1 if -120 < ang < -60 else 1.0)
        base = np.array([cx, H - 30])
        d = np.array([np.cos(a), np.sin(a)])
        n = np.array([-d[1], d[0]])
        tip = base + d * L
        ops.append({'Op': 'form', 'Points': [r1(base - n * 16), r1(base + d * L * 0.5 - n * 13), r1(tip), r1(base + d * L * 0.5 + n * 13), r1(base + n * 16)],
                    'Along': [r1(base), r1(tip)], 'Lo': 0.06, 'Hi': 0.75})
        for t in np.linspace(0.2, 0.8, 5):
            p = base + d * L * t + n * 13 * (1 - t * 0.8)
            ops.append({'Op': 'tube', 'Spine': [r1(p), r1(p + n * 4 + d * 3)], 'Width': [1.6, 0.4], 'Ribs': 0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def fan(rnd, c, ang, R, lo=0.05, hi=0.65):
    """A palm's fan: a pleated blade spreading from the petiole's tip, its edge split into ragged points, the pleats dark."""
    ops, edge = [], []
    for t in np.linspace(-1.15, 1.15, 13):
        edge.append(c + np.array([np.cos(ang + t), np.sin(ang + t)]) * R * rnd.uniform(0.9, 1.05))
        edge.append(c + np.array([np.cos(ang + t + 0.09), np.sin(ang + t + 0.09)]) * R * 0.82)
    edge = edge[:-1]
    ops.append({'Op': 'form', 'Points': [r1(c)] + [r1(p) for p in edge], 'Lo': lo, 'Hi': hi, 'Passes': 2})
    for t in np.linspace(-1.0, 1.0, 9):
        d = np.array([np.cos(ang + t), np.sin(ang + t)])
        ops.append({'Op': 'outline', 'Points': [r1(c + d * 6), r1(c + d * R * 0.86)], 'Width': 0.8})
    return ops


def cana(seed):
    """A cana palm behind (0.8-0.9), the palm they thatch with: a slim ringed trunk, a round head of big pleated fans, dead ones hanging."""
    rnd = np.random.default_rng(seed)
    W, H = 360, 560
    cx = W / 2
    top = 200
    ops = [{'Op': 'tube', 'Spine': [[cx, H + 6], [cx + 10, 400], [cx - 4, top]], 'Width': [30, 24], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.7}]
    for k in range(3):
        c = np.array([cx + rnd.uniform(-14, 14), top + 16 + k * 10])
        ops.append({'Op': 'form', 'Points': [r1(c + [-8, 0]), r1(c + [-26, 54]), r1(c + [-4, 74]), r1(c + [8, 4])], 'Lo': 0.3, 'Hi': 0.9, 'Passes': 1})
    #--- Back fans first, the front ones over them.
    for k, ang in enumerate((-150, -30, -115, -65, -170, -10, -90)):
        a = np.radians(ang + rnd.uniform(-6, 6))
        d = np.array([np.cos(a), np.sin(a)])
        L = rnd.uniform(70, 96)
        tip = np.array([cx, top]) + d * L
        ops.append({'Op': 'tube', 'Spine': [[cx, top], r1(np.array([cx, top]) + d * L * 0.5 + [0, -6]), r1(tip)], 'Width': [4, 2.4], 'Ribs': 0})
        ops += fan(rnd, tip, a, rnd.uniform(64, 84))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def bayahonda(seed):
    """A bayahonda behind (0.85-0.95): a crooked thorny trunk forking low, limbs spreading flat, feathery leaves in a thin flat crown."""
    rnd = np.random.default_rng(seed)
    W, H = 520, 400
    cx = W / 2
    ops = [{'Op': 'scribble', 'Region': [[cx - 40, H - 10], [cx + 40, H - 10], [cx + 50, H], [cx - 50, H]], 'Density': 0.8},
           {'Op': 'tube', 'Spine': [[cx, H + 6], [cx - 20, 320], [cx + 10, 260]], 'Width': [30, 22], 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.75}]
    tips = []
    for ex, ey in ((-220, 140), (-110, 100), (40, 90), (190, 120), (240, 170)):
        end = [cx + ex, ey]
        ops.append({'Op': 'tube', 'Spine': [[cx + 10, 262], r1([cx + ex * 0.5, 200 + rnd.uniform(-20, 20)]), r1(end)], 'Width': [14, 5], 'Ribs': 0.5, 'Style': 'groove', 'Hi': 0.75})
        tips.append(end)
    for c in tips:
        for k in range(5):
            a = np.radians(rnd.uniform(-170, -10))
            end = np.array(c, float) + rnd.uniform(40, 70) * np.array([np.cos(a), np.sin(a) * 0.5])
            ops.append({'Op': 'tube', 'Spine': [r1(c), r1(end)], 'Width': [3, 1], 'Ribs': 0})
            d = (end - np.array(c, float)) / max(1e-6, np.hypot(*(end - np.array(c, float))))
            n = np.array([-d[1], d[0]])
            for t in np.linspace(0.25, 1.0, 6):
                p = np.array(c, float) + (end - np.array(c, float)) * t
                for side in (-1, 1):
                    q = p + n * side * 9 + d * 3
                    ops.append({'Op': 'form', 'Points': [r1(p), r1((p + q) / 2 + d * 2), r1(q), r1((p + q) / 2 - d * 2)], 'Lo': 0.04, 'Hi': 0.5, 'Passes': 1, 'Width': 0.7})
    for k in range(18):
        p = np.array([cx + rnd.uniform(-60, 60), rnd.uniform(220, H - 30)])
        ops.append({'Op': 'tube', 'Spine': [r1(p), r1(p + [rnd.choice([-7, 7]), -5])], 'Width': [1.6, 0.3], 'Ribs': 0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def uva(seed, W=300, H=200, paper='turquesa'):
    """Uva de playa at the shore: a low spreading bush of round stiff leaves, red-veined, grape bunches hanging."""
    rnd = np.random.default_rng(seed)
    ops = [{'Op': 'scribble', 'Region': [[20, H - 12], [W - 20, H - 12], [W - 10, H], [10, H]], 'Density': 0.9}]
    for k in range(5):
        x = W * (0.2 + 0.15 * k)
        ops.append({'Op': 'tube', 'Spine': [r1([W / 2, H + 4]), r1([(W / 2 + x) / 2, H * 0.7]), r1([x, H * 0.4])], 'Width': [10, 4], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.7})
    for k in range(34):
        c = np.array([rnd.uniform(24, W - 24), rnd.uniform(24, H - 34)])
        r = rnd.uniform(14, 22)
        pts = [r1(c + r * np.array([np.cos(a), np.sin(a) * 0.85])) for a in np.linspace(0, 2 * np.pi, 11)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': 0.06, 'Hi': 0.6, 'Passes': 2})
        ops.append({'Op': 'outline', 'Points': [r1(c + [0, r * 0.8]), r1(c), r1(c + [r * 0.5, -r * 0.5])], 'Width': 0.8})
    for k in range(3):
        c = np.array([rnd.uniform(40, W - 40), H * 0.55])
        for j in range(7):
            ops.append({'Op': 'ball', 'At': r1(c + [rnd.uniform(-6, 6), j * 5]), 'R': 2.6})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def morro(seed):
    """El Morro de Montecristi far off (0.42): a great flat-topped mesa standing up out of the coastal plain at the sea, its sides
    fluted, a cay out in the bay beside it."""
    rnd = np.random.default_rng(seed)
    W, H = 900, 300
    top = [[-10, H], [60, 250], [120, 190], [170, 110], [200, 60], [240, 46], [520, 40], [600, 48], [640, 80], [690, 150], [740, 220], [800, 262], [910, H]]
    ops = [{'Op': 'form', 'Points': top, 'Lo': 0.04, 'Hi': 0.34, 'Passes': 2, 'Fine': True}]
    for x in np.linspace(190, 650, 14):
        y0 = float(np.interp(x, [p[0] for p in top], [p[1] for p in top]))
        ops.append({'Op': 'outline', 'Points': [r1([x, y0 + 6]), r1([x + rnd.uniform(-6, 6), (y0 + H) / 2]), r1([x + rnd.uniform(-10, 10), H - 20])], 'Width': 0.8, 'Weight': 0.6})
    ops.append({'Op': 'shadow', 'Points': [[240, 46], [520, 40], [520, 64], [240, 70]], 'Edge': [[240, 46], [520, 40]], 'Reach': 16, 'Hi': 0.5})
    ops.append({'Op': 'form', 'Points': [[820, H], [840, 270], [870, 262], [900, 272], [912, H]], 'Lo': 0.04, 'Hi': 0.3, 'Passes': 1, 'Fine': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def chivo(o, k):
    """A goat facing right: grazing, head down (0), head up chewing (1), running off (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    ops = []
    if k < 2:
        body = [[10, 22], [16, 14], [40, 13], [48, 18], [46, 30], [14, 30]]
        legs = ([[16, 29], [15, 46]], [[22, 29], [23, 46]], [[40, 29], [39, 46]], [[45, 28], [47, 46]])
        neck = [[44, 18], [54, 30], [58, 36]] if k == 0 else [[44, 18], [52, 8], [54, 2]]
        head = [[54, 32], [60, 30], [66, 40], [60, 44]] if k == 0 else [[50, 0], [58, -2], [64, 8], [56, 10]]
        horn = [[56, 32], [52, 24], [46, 22]] if k == 0 else [[54, 0], [50, -6], [44, -8]]
        beard = [[63, 42], [62, 48]] if k == 0 else [[60, 10], [60, 16]]
    else:
        body = [[8, 20], [16, 12], [42, 11], [52, 16], [48, 26], [14, 26]]
        legs = (([[14, 24], [4, 38]], [[20, 25], [10, 40]], [[42, 24], [54, 36]], [[46, 22], [60, 32]]) if k == 2 else
                ([[14, 24], [18, 42]], [[20, 25], [26, 42]], [[42, 24], [36, 42]], [[46, 22], [42, 40]]))
        neck = [[46, 15], [54, 8], [58, 4]]
        head = [[54, 2], [62, 0], [68, 8], [60, 10]]
        horn = [[56, 2], [52, -4], [46, -6]]
        beard = [[64, 10], [63, 15]]
    shift = lambda pts: [[x, y + 10] for x, y in pts]
    for leg in legs:
        ops.append({'Op': 'tube', 'Spine': P(shift(leg)), 'Width': [3.6, 2.4], 'Ribs': 0})
    ops.append({'Op': 'tube', 'Spine': P(shift([[12, 18], [6, 12], [4, 8]])), 'Width': [3, 1.6], 'Ribs': 0})
    ops.append({'Op': 'form', 'Points': P(shift(body)), 'Along': P(shift([[10, 22], [48, 22]])), 'Lo': 0.06, 'Hi': 0.6})
    ops.append({'Op': 'tube', 'Spine': P(shift(neck)), 'Width': [9, 6], 'Ribs': 0})
    ops.append({'Op': 'form', 'Points': P(shift(head)), 'Lo': 0.06, 'Hi': 0.6})
    ops.append({'Op': 'tube', 'Spine': P(shift(horn)), 'Width': [3, 1.2], 'Style': 'groove', 'Ribs': 0.8})
    ops.append({'Op': 'tube', 'Spine': P(shift(beard)), 'Width': [1.6, 0.6], 'Ribs': 0})
    ops.append({'Op': 'dot', 'At': P(shift([head[1]]))[0], 'R': 1.0})
    return ops


def arriero(o, k):
    """A man leading his donkey, walking right: sombrero, the rope, the donkey with árganas on its back; two steps."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    s = 1 if k == 0 else -1
    ops = []
    #--- The donkey behind him, panniers over its back.
    for leg in ([[14, 70], [10 + s * 4, 92]], [[22, 70], [24 - s * 4, 92]], [[50, 70], [46 - s * 4, 92]], [[58, 68], [62 + s * 4, 92]]):
        ops.append({'Op': 'tube', 'Spine': P(leg), 'Width': [4, 3], 'Ribs': 0})
    ops.append({'Op': 'form', 'Points': P([[8, 58], [16, 50], [56, 50], [66, 56], [62, 72], [14, 72]]), 'Lo': 0.05, 'Hi': 0.5})
    ops.append({'Op': 'form', 'Points': P([[62, 54], [72, 40], [80, 38], [86, 50], [80, 54], [72, 58]]), 'Lo': 0.05, 'Hi': 0.5})
    ops.append({'Op': 'form', 'Points': P([[72, 40], [70, 26], [74, 26], [76, 38]]), 'Lo': 0.05, 'Hi': 0.5})
    ops.append({'Op': 'form', 'Points': P([[18, 40], [44, 38], [46, 62], [20, 64]]), 'Lo': 0.05, 'Hi': 0.5})
    #--- The rope from its head to his hand, and him.
    ops.append({'Op': 'outline', 'Points': P([[84, 50], [94, 56], [104, 52]]), 'Width': 1.0})
    for leg in ([[112, 64], [108 + s * 6, 92]], [[118, 64], [120 - s * 6, 92]]):
        ops.append({'Op': 'tube', 'Spine': P(leg), 'Width': [6, 4], 'Ribs': 0})
    ops.append({'Op': 'form', 'Points': P([[106, 66], [108, 36], [114, 30], [124, 32], [126, 66]]), 'Lo': 0.05, 'Hi': 0.5})
    ops.append({'Op': 'tube', 'Spine': P([[110, 40], [104, 50], [104, 52]]), 'Width': 4, 'Ribs': 0})
    ops.append({'Op': 'form', 'Points': P([[112, 30], [112, 20], [124, 20], [124, 30]]), 'Lo': 0.05, 'Hi': 0.5})
    ops.append({'Op': 'form', 'Points': P([[100, 22], [112, 16], [118, 8], [124, 16], [136, 22]]), 'Lo': 0.05, 'Hi': 0.5})
    return ops


def tijereta(o, k):
    """A frigatebird soaring far off, a long forked tail, bent wings up (0) and level (1)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    wing = [[40, 20], [24, 6], [2, 2], [22, 14], [36, 24]] if k == 0 else [[40, 22], [22, 18], [0, 22], [22, 24], [36, 26]]
    wing2 = [[52, 20], [70, 6], [94, 2], [72, 14], [58, 24]] if k == 0 else [[52, 22], [72, 18], [96, 22], [72, 24], [58, 26]]
    return [{'Op': 'form', 'Points': P(wing), 'Lo': 0.05, 'Hi': 0.5}, {'Op': 'form', 'Points': P(wing2), 'Lo': 0.05, 'Hi': 0.5},
            {'Op': 'form', 'Points': P([[36, 24], [46, 18], [58, 22], [50, 28]]), 'Lo': 0.05, 'Hi': 0.5},
            {'Op': 'tube', 'Spine': P([[40, 26], [34, 34], [30, 40]]), 'Width': [2, 1], 'Ribs': 0},
            {'Op': 'tube', 'Spine': P([[42, 26], [42, 36], [40, 42]]), 'Width': [2, 1], 'Ribs': 0}]


def carreta(seed):
    """The ox cart, a carreta, unyoked: a plank bed over its axle, its tongue resting on a forked stick; its bed is flat, so its top is
    where he stands. Pushable. The wheel is its own drawing (carreta_wheel), turned by the game as the cart goes (Wheel, WheelAt)."""
    W, H = 300, 132
    #--- The tongue and the stick it rests on, west.
    ops = [{'Op': 'tube', 'Spine': [[2, 24], [60, 18], [80, 16]], 'Width': [8, 10], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Cap': 'fray'}]
    ops.append({'Op': 'tube', 'Spine': [[20, H - 1], [18, 40], [12, 26]], 'Width': [6, 5], 'Ribs': 0, 'Cap2': 'fray'})
    ops.append({'Op': 'tube', 'Spine': [[20, 40], [26, 26]], 'Width': [5, 4], 'Ribs': 0, 'Cap2': 'fray'})
    #--- The axle block under the bed, where the wheel turns.
    ops.append({'Op': 'form', 'Points': box(CART_WHEEL[0] - 16, 30, CART_WHEEL[0] + 16, CART_WHEEL[1] + 4), 'Sharp': True, 'Lo': 0.3, 'Hi': 0.9})
    #--- The bed: planks, a low side rail, iron straps riveted.
    ops.append({'Op': 'wall', 'Points': box(70, 4, 296, 34), 'Grain': 0})
    ops.append({'Op': 'courses', 'Points': box(70, 4, 296, 34), 'Course': 10, 'Block': 70, 'Weight': 0.6})
    ops.append(under(70, 296, 34, 14))
    for x in (110, 180, 250):
        ops.append({'Op': 'rivets', 'Path': [[x, 6], [x, 32]], 'Spacing': 8, 'R': 1.4})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def carreta_wheel(seed):
    """The carreta's wheel alone, about its hub: rim, spokes as pipes, a hub that is a ribbed eye; the sky shows between the spokes."""
    R = CART_WHEEL[2]
    S = 2 * R + 8
    c = np.array([S / 2, S / 2])
    ops = []
    for a in np.linspace(0, np.pi, 7)[:-1]:
        d = np.array([np.cos(a), np.sin(a)]) * (R - 4)
        ops.append({'Op': 'tube', 'Spine': [r1(c - d), r1(c + d)], 'Width': 4, 'Ribs': 0})
    ops.append({'Op': 'outline', 'Points': [r1(c + R * np.array([np.cos(a), np.sin(a)])) for a in np.linspace(0, 2 * np.pi, 25)], 'Closed': True, 'Width': 4.2})
    ops.append({'Op': 'port', 'At': r1(c), 'R': 9, 'Ribbed': True})
    return {'Size': [S, S], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def aljibe(seed):
    """The aljibe, the rainwater cistern every house there had: a block of whitewashed masonry with a flat top, a gutter pipe coming
    down from out of view into it, the tap at its foot, a ribbed eye in its face."""
    W, H = ALJIBE
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': [
        {'Op': 'scribble', 'Region': [[2, H - 8], [W - 2, H - 8], [W, H], [0, H]], 'Density': 0.8},
        {'Op': 'wall', 'Points': box(4, 10, W - 4, H)},
        {'Op': 'courses', 'Points': box(4, 10, W - 4, H), 'Course': 16, 'Block': 40, 'Weight': 0.35},
        {'Op': 'form', 'Points': [[0, 2], [W, 2], [W - 2, 14], [2, 14]], 'Sharp': True, 'Lo': 0.06, 'Hi': 0.5},
        under(4, W - 4, 14, 14),
        {'Op': 'tube', 'Spine': [[W - 22, 112], [W + 4, 112]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.6, 'Cap': 'socket'},
        {'Op': 'port', 'At': [W * 0.42, 70], 'R': 13, 'Ribbed': True},
        {'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [12, 24], 'Height': [6, 14]}]}


def aljibe_top(seed):
    """The aljibe's coping alone, the one-way ledge on its flat top."""
    W = ALJIBE[0]
    return {'Size': [W, 16], 'Seed': seed, 'Paper': 'papel', 'Ops': [
        {'Op': 'form', 'Points': [[0, 2], [W, 2], [W - 2, 14], [2, 14]], 'Sharp': True, 'Lo': 0.06, 'Hi': 0.5}]}


def bohio_portal(seed, door_x, window_x, louvers=True):
    """A bohío of the Línea, two cards stacked: walls of weathered palm boards on gris, the cana thatch on brown (Fabio, 2026-11-20: the
    ocre houses read as the hills behind them). A long two-water roof run out over horcones as its portal, straight at the eave, unlike
    Cuba's shaggy hips (countryside.py); a door, a shutter, the ridge frayed like a cut hose, a ribbed eye in the gable board."""
    rnd = np.random.default_rng(seed)
    W, H = 460, 300
    walls = [op('wall', points=box(40, 120, 420, 298), grain=90, lo=0.06, hi=0.42),
             op('courses', points=box(40, 120, 420, 298), course=12, angle=90, joints=False, weight=0.7),
             op('hatch', region=box(40, 274, 420, 298), lo=0.2, hi=0.5, angle=20, spacing=2.6),
             under(40, 420, 122, 40, hi=0.95),
             *doorway(door_x, 168, 58, 130),
             op('opening', at=[window_x, 168], size=[64, 56], depth=8, **({'louvers': 6} if louvers else {'bars': 5})),
             post(14, 132, 298, 11), post(446, 132, 298, 11), post(230, 136, 168, 7),
             op('form', points=[[10, 294], [450, 294], [456, 300], [4, 300]], sharp=True, fine=True, lo=0.05, hi=0.45)]
    roof = [op('thatch', points=[[80, 18], [380, 18], [458, 134], [2, 134]], course=15, fringe=10, strand=1.2),
            op('shadow', points=[[2, 120], [458, 120], [458, 136], [2, 136]], edge=[[2, 122], [458, 122]], reach=10, hi=0.5),
            op('port', at=[230, 76], r=9, ribbed=True)] + cumbrera(rnd, 74, 386, 14)
    return [card(W, H, seed, 'gris', walls), card(W, H, seed + 1, 'brown', roof)]


def hut(seed):
    """The fisherman's hut on the coast road, a small bohío: boards on gris, guano on brown; the oar leans on its west post (x 26)."""
    rnd = np.random.default_rng(seed)
    W, H = 260, 200
    walls = [op('wall', points=box(22, 92, 238, 198), grain=90, lo=0.08, hi=0.45),
             op('courses', points=box(22, 92, 238, 198), course=9, angle=90, joints=False, weight=0.7),
             under(22, 238, 94, 28, hi=0.95),
             *doorway(100, 120, 46, 78),
             post(26, 92, 198, 9), post(234, 92, 198, 9)]
    roof = [op('thatch', points=[[36, 18], [224, 18], [256, 98], [4, 98]], course=13, fringe=8, strand=1.2)] + cumbrera(rnd, 34, 222, 14, curl=10)
    return [card(W, H, seed, 'gris', walls), card(W, H, seed + 1, 'brown', roof)]


#--- Gómez's house: the drawing's size; its foot is its last row.
GOMEZ_HOUSE = (480, 320)


def gomez_house(seed):
    """Gómez's house (Fabio, 2026-11-20: "draw Gomez house differently"), three cards stacked: a masonry plinth with its steps on gris,
    walls of lime-washed boards on papel behind a gallery of posts and a balustrade, the hipped roof of clay tiles on copperdark."""
    W, H = GOMEZ_HOUSE
    plinth = [op('wall', points=box(16, 284, 464, 312), lo=0.06, hi=0.4),
              op('courses', points=box(16, 284, 464, 312), course=14, block=46, weight=0.5),
              op('form', points=box(10, 280, 470, 288), sharp=True, fine=True, lo=0.1, hi=0.5)]
    for k in range(3):
        plinth.append(op('form', points=box(196 - 10 * k, 290 + 10 * k, 284 + 10 * k, 300 + 10 * k), sharp=True, fine=True, lo=0.08 + 0.05 * k, hi=0.5))
    walls = [op('wall', points=box(40, 126, 440, 282), grain=90, lo=0.04, hi=0.3),
             op('courses', points=box(40, 126, 440, 282), course=14, angle=90, joints=False, weight=0.5),
             #--- The gallery's deep shade under the roof's run, darkest where the eave meets the wall.
             under(40, 440, 126, 70, hi=0.85),
             op('opening', at=[66, 150], size=[34, 126], depth=8, louvers=8), op('opening', at=[102, 150], size=[34, 126], depth=8, louvers=8),
             op('opening', at=[344, 150], size=[34, 126], depth=8, louvers=8), op('opening', at=[380, 150], size=[34, 126], depth=8, louvers=8),
             *doorway(206, 144, 68, 138)]
    #--- The gallery: square posts, a rail with turned balusters, open at the steps.
    for x in (24, 130, 196, 284, 350, 456):
        walls.append(op('tube', spine=[[x, 282], [x, 124]], width=10, style='groove', ribs=0.4, hi=0.6))
    for x0, x1 in ((28, 192), (288, 452)):
        walls.append(op('tube', spine=[[x0, 236], [x1, 236]], width=6, style='groove', ribs=0.5, hi=0.55))
        for x in range(x0 + 8, x1 - 4, 12):
            walls.append(op('tube', spine=[[x, 240], [x, 280]], width=4, style='groove', ribs=0.7, hi=0.5, contour=0.9))
    roof = [op('tiles', points=[[86, 22], [394, 22], [478, 124], [2, 124]], width=12),
            op('tube', spine=[[82, 22], [398, 22]], width=10, style='groove', ribs=0.5),
            op('form', points=box(0, 120, 480, 132), sharp=True, fine=True, lo=0.12, hi=0.55),
            op('rivets', path=[[6, 126], [474, 126]], spacing=18, r=1.3)]
    return [card(W, H, seed, 'gris', plinth), card(W, H, seed + 1, 'papel', walls), card(W, H, seed + 2, 'copperdark', roof)]


def card(W, H, seed, paper, ops):
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def cocina(seed):
    """The cocina, the kitchen apart from the house: a small shed of boards and yaguas, one side open on the fogón, smoke-dark
    under its eave, the gap under the ridge the smoke leaves by (COCINA_SMOKE)."""
    W, H = 280, 220
    sx, sy = COCINA_SMOKE
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': [
        op('wall', points=box(24, 100, 256, 218), grain=90),
        op('courses', points=box(24, 100, 256, 218), course=12, angle=90, joints=False, weight=0.7),
        under(24, 256, 102, 40),
        op('opening', at=[120, 132], size=[110, 86], depth=18),
        op('form', points=[[140, 196], [210, 196], [214, 218], [136, 218]], sharp=True, lo=0.1, hi=0.7),
        op('form', points=[[160, 186], [170, 172], [180, 184], [192, 170], [198, 192]], lo=0.0, hi=0.1, passes=1),
        op('thatch', points=[[40, 30], [240, 30], [278, 108], [2, 108]], course=13, fringe=8),
        op('form', points=[[sx - 16, sy + 8], [sx + 16, sy + 8], [sx + 12, sy + 22], [sx - 12, sy + 22]], sharp=True, lo=0.5, hi=0.95),
        op('tube', spine=[[34, 29], [246, 29]], width=9, style='groove', cap='fray', cap2='fray', hi=0.85),
        op('tube', spine=[[28, 100], [28, 218]], width=9, style='groove', ribs=0.6, hi=0.8),
        op('tube', spine=[[252, 100], [252, 218]], width=9, style='groove', ribs=0.6, hi=0.8)]}


def stakes(seed):
    """A living fence behind (0.95): stakes of almácigo set in a row, sprouted at their tops, a strand of liana tying them."""
    rnd = np.random.default_rng(seed)
    W, H = 600, 170
    ops, sprouts = [], []
    xs = np.linspace(20, W - 20, 8) + rnd.uniform(-10, 10, 8)
    for x in xs:
        top = rnd.uniform(14, 40)
        ops.append({'Op': 'tube', 'Spine': [r1([x, H + 2]), r1([x + rnd.uniform(-4, 4), top])], 'Width': [12, 9], 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.6, 'Cap2': 'fray'})
        sprouts.append((x, top))
    ops.append({'Op': 'outline', 'Points': [r1([x, 80 + rnd.uniform(-4, 4)]) for x in xs], 'Width': 1.4})
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [12, 26], 'Height': [6, 16]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': MUTED['rojo'], 'Ops': ops}, sprouts


def stake_sprouts(seed):
    """The stakes' sprouts alone, on turquesa, stacked over BP259STAKES: leaves bursting from each stake's top."""
    rnd = np.random.default_rng(seed + 1)
    ops = []
    for x, top in stakes(seed)[1]:
        for j in range(3):
            ops += leaf_cluster(rnd, np.array([x + rnd.uniform(-8, 8), top + 4 + j * 6]), 5, 20, lo=0.06, hi=0.7)
    return {'Size': [600, 170], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def liana(seed):
    """One section of a liana as a rope draws it, his ribbed conduit: C-shaped ribs across it, firm on the shadow side. Straight and
    run past both ends with six ribs a section, so the sections join; the rope bows it."""
    W, H = 36, 40
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': [{'Op': 'tube', 'Spine': [[W / 2, -H / 2], [W / 2, H * 1.5]], 'Width': 16, 'Ribs': H / 6 / 16, 'Bow': 0.5, 'Weight': 1.3, 'Even': True}]}


def penca(seed):
    """A cana palm's fans hanging into the top of the view in front (1.35), swaying about the top: stiff pleated fans on long stalks."""
    rnd = np.random.default_rng(seed)
    W, H = 420, 420
    ops = []
    for k, (x, y, ang) in enumerate(((120, 240, 100), (260, 300, 80), (200, 180, 95), (330, 200, 70))):
        a = np.radians(ang)
        stalk = [[W / 2 + (k - 1.5) * 20, -10], r1([(W / 2 + x) / 2, y * 0.4]), [x, y - 60]]
        ops.append({'Op': 'tube', 'Spine': stalk, 'Width': [5, 3], 'Ribs': 0})
        c = np.array([x, y - 60.0])
        for s in np.linspace(-1.0, 1.0, 9):
            d = np.array([np.cos(a + s), np.sin(a + s)])
            tip = c + d * rnd.uniform(90, 120)
            n = np.array([-d[1], d[0]])
            ops.append({'Op': 'form', 'Points': [r1(c), r1(c + d * 50 + n * 7), r1(tip), r1(c + d * 50 - n * 7)], 'Along': [r1(c), r1(tip)], 'Lo': 0.05, 'Hi': 0.65, 'Passes': 1})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


DRAWINGS = [
    ('BP235ALMACIGO', 'An almácigo behind (0.8-0.9): a short trunk splitting low into sinuous limbs, copper bark peeling; leaves are BP236.',
     lambda: almacigo(2351), {'Stack': ['BP236ALMACIGOLEAVES']}),
    ('BP236ALMACIGOLEAVES', "The almácigo's leaves on turquesa, stacked over BP235ALMACIGO.", lambda: almacigo_leaves(2361, 620, 600, ALMACIGO_TIPS), {}),
    ('BP237ALMACIGOCORRAL', "The almácigo in the corral on his line: a high limb west over the hedge, its liana from CORRAL_KNOT; the low limb is BP238.",
     lambda: corral_tree(2371), {'Stack': ['BP239CORRALLEAVES']}),
    ('BP238LOWLIMB', "The corral almácigo's low limb, the one-way ledge he walks over the hedge.", lambda: low_limb(2381), {}),
    ('BP239CORRALLEAVES', "The corral almácigo's leaves on turquesa, stacked over BP237.", lambda: almacigo_leaves(2391, *CORRAL_TREE, CORRAL_TIPS, 12), {}),
    ('BP240GUAYACAN', 'A guayacán in flower behind (0.85): a gnarled dark trunk, a dense round crown; its flowers are BP261.', lambda: guayacan(2401), {'Stack': ['BP261GUAYACANFLOR']}),
    ('BP261GUAYACANFLOR', "The guayacán's flowers on papel, stacked over BP240GUAYACAN.", lambda: guayacan_flowers(2611), {}),
    ('BP241CARDON', 'A cardón (cayuco), a clump of slim ribbed columns from a short trunk, behind (0.85-0.97) and on his line.',
     lambda: cardon(2411, 420, 6), {}),
    ('BP242CARDONB', 'A smaller cardón, four columns.', lambda: cardon(2421, 300, 4), {}),
    ('BP243HEDGE', "The corral's living fence of tuna and sprouted almácigo stakes (Hurts): too wide to jump.", lambda: hedge(2431), {}),
    ('BP244TUNA', 'A clump of tuna on his line or behind.', lambda: tuna(2441), {}),
    ('BP1886THORNHEDGE', "The corral's living fence that hurts, armed so it reads apart from the tuna behind: long thorns, barbed stakes and strand, red tunas.",
     lambda: thorn_hedge(2431), {'Inset': [36, 24, 62, 0]}),
    ('BP245MAGUEY', 'A maguey in front (1.3): a rosette of toothed leaves, its flower pole swaying.', lambda: maguey(2451), {}),
    ('BP246CANA', 'A cana palm behind (0.8-0.9), fans in a round head, dead ones hanging.', lambda: cana(2461), {}),
    ('BP247BAYAHONDA', 'A bayahonda behind (0.85-0.95): a crooked thorny trunk, a thin flat crown of feathery leaves.', lambda: bayahonda(2471), {}),
    ('BP248UVA', 'Uva de playa at the shore, on his line and behind: round stiff leaves, grape bunches.', lambda: uva(2481), {}),
    ('BP249MORRO', 'El Morro de Montecristi far off (0.42): the flat-topped mesa at the sea, its sides fluted, a cay beside it.', lambda: morro(2491), {'Mipmaps': True}),
    ('BP250CHIVO', 'A white goat: grazing, head up, running off (two); a Perch that Runs.', lambda: canada.frames(72, 58, 4, chivo, 'papel', 2501), {}),
    ('BP251CHIVOB', 'A brown goat, the same frames.', lambda: canada.frames(72, 58, 4, chivo, 'brown', 2511), {}),
    ('BP252ARRIERO', 'A man leading his donkey with its árganas, two steps; a Flock that Walks, behind.', lambda: canada.frames(140, 96, 2, arriero, 'papel', 2521), {}),
    ('BP253TIJERETA', 'A frigatebird soaring far off, two frames; a Flock.', lambda: canada.frames(98, 44, 2, tijereta, 'gris', 2531), {}),
    ('BP254CARRETA', 'The ox cart unyoked by the cocina: a flat plank bed over its axle; pushable, its bed the step to the low limb. Its wheel is BP254CARRETAWHEEL.', lambda: carreta(2541), {}),
    ('BP254CARRETAWHEEL', "The carreta's spoked wheel about its hub, turned by the game as the cart goes.", lambda: carreta_wheel(2542), {}),
    ('BP255ALJIBE', 'The aljibe, the rainwater cistern: whitewashed masonry, flat-topped, a gutter pipe and a tap.', lambda: aljibe(2551), {}),
    ('BP256ALJIBETOP', "The aljibe's coping, the one-way ledge on its top: where the liana lands him.", lambda: aljibe_top(2561), {}),
    ('BP257BOHIO', 'A bohío of the Línea with a portal on horcones: grey palm boards, brown cana thatch stacked over them (BP257BOHIO_1).',
     lambda: bohio_portal(2573, 120, 270), {}),
    ('BP257BOHIOB', 'Another, its door east and a barred window west.', lambda: bohio_portal(2575, 290, 110, louvers=False), {}),
    ('BP874GOMEZHOUSE', "Gómez's house in L1: a masonry plinth and steps (gris), lime-washed boards behind a gallery of posts and balusters (papel, "
     "BP874GOMEZHOUSE_1), a hipped roof of clay tiles (copperdark, BP874GOMEZHOUSE_2).", lambda: gomez_house(8741), {}),
    ('BP020HUT', "The fisherman's hut on the coast road, a small bohío: grey boards, brown guano (BP020HUT_1); the oar leans on its west post.",
     lambda: hut(2011), {}),
    ('BP258COCINA', 'The cocina apart from the house, open on its fogón; smoke leaves by the gap at COCINA_SMOKE.', lambda: cocina(2581), {}),
    ('BP259STAKES', 'A living fence of almácigo stakes behind (0.95), tied with a liana. On rojo; the sprouts are BP262.', lambda: stakes(2591)[0], {'Stack': ['BP262SPROUTS']}),
    ('BP262SPROUTS', "The stakes' sprouts on turquesa, stacked over BP259STAKES.", lambda: stake_sprouts(2591), {}),
    ('BP260PENCA', "A cana palm's fans hanging into the top of the view in front (1.35), swaying.", lambda: penca(2601), {}),
    ('BP310CEIBALIANA', "The liana off the ceiba's limb over the arroyo, as a rope draws it: a woody strand on ocre, the ceiba's card; drawn at 2 for Scale 0.5.", lambda: liana(3101), {'Mipmaps': True}),
]


def build(only=()):
    entries = []
    for base, note, style, w, seed in TRUNKS:
        for paper, suffix in CARDS:
            name = base + suffix
            if only and name not in only and base not in only:
                continue
            write(name, dict({'Note': note + (f' On {MUTED.get(paper, paper)}.' if suffix else '')}, **almacigo_trunk(style, w, seed, MUTED.get(paper, paper))))
            entries.append({'Name': name, 'Note': note, 'TileY': OVERLAP, **({'Mipmaps': True} if style == 'back' else {})})
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        #--- A list is cards stacked: the first under the name, the rest as name_1... over it.
        cards = make()
        cards = cards if isinstance(cards, list) else [cards]
        for i, doc in enumerate(cards):
            write(name if i == 0 else f'{name}_{i}', dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **doc))
        stack = [f'{name}_{i}' for i in range(1, len(cards))]
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
