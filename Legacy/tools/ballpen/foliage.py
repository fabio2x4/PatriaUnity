"""Grass blades and vine leaves, one to a cell, for the game to move one by one (Fabio, 2026-12-09: "low grass that moves as the player walks
... a game object that reacts to the player, not a stupid gif-like thing", and climbing vines in many greens). WorldObjects/Rustle.cs puts each
on a spring at its root and bends it by his body and the wind; a drawing here is only the blade or the leaf at rest, upright or hanging.

Each atlas is a row of cells, drawn DENSITY times the game's size so they hold up on his 4K frame, on a card per green (Stack), with
<Name>.rustle.json beside the picture: the cell's size, the density and each cell's root (where it turns) in atlas pixels.
    py tools/ballpen/foliage.py
    py tools/ballpen/build.py BP1680GRASSBLADES BP1681VINELEAVES --register
The creeper and the mimosa (2026-12-11), cells of their own sizes with their leaves' anchors:
    py tools/ballpen/foliage.py --new
    py tools/ballpen/build.py BP1840CREEPER BP1841MIMOSA --register
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
DENSITY = 2
#--- Blades: a cell 12 x 48 in the game; the greens of the near grass and his majagua's lighter ones, and a few seed stalks gone olive.
BLADE_CELL = (24, 96)
BLADE_GREENS = [('leaflight', 10), ('leaf', 9), ('lime', 6), ('verde', 5)]
BLADE_SEEDS = ('olive', 2)
#--- Leaves: a cell 22 x 22 in the game, hanging from its stalk at the cell's top middle.
LEAF_CELL = (44, 44)
LEAF_GREENS = [('leafdark', 5), ('verde', 5), ('leaf', 5), ('havgreen', 4), ('leaflight', 3), ('lime', 2)]


def blade(rnd, x0):
    """A blade flicked up from its root at the cell's foot: tapering to a point, curving one way, some with the tip fallen over."""
    W, H = BLADE_CELL
    cx, base = x0 + W / 2, H - 3
    h = rnd.uniform(0.62, 0.95) * (H - 8)
    lean = rnd.uniform(-0.22, 0.22) * h
    fold = rnd.random() < 0.25
    t = np.linspace(0, 1, 9)
    xs = cx + lean * t ** 2
    ys = base - h * t
    if fold:
        #--- The tip bent over past its last third, hanging a little.
        k = np.clip((t - 0.62) / 0.38, 0, 1)
        side = 1 if lean >= 0 else -1
        xs = xs + side * 0.22 * h * k ** 1.3
        ys = ys + 0.16 * h * k ** 2
    xs = np.clip(xs, x0 + 4, x0 + W - 4)
    spine = np.column_stack([xs, ys])
    w0 = rnd.uniform(3.4, 5.4)
    tang = np.gradient(spine, axis=0)
    tang /= np.hypot(tang[:, 0], tang[:, 1])[:, None]
    nrm = np.column_stack([-tang[:, 1], tang[:, 0]])
    half = w0 * (1 - t) ** 0.85 + 0.3
    left = spine + nrm * half[:, None]
    right = spine - nrm * half[:, None]
    left[:, 0] = np.clip(left[:, 0], x0 + 2, x0 + W - 2)
    right[:, 0] = np.clip(right[:, 0], x0 + 2, x0 + W - 2)
    pts = [r1(q) for q in left] + [r1(q) for q in right[::-1]]
    return [op('form', points=pts, along=[r1(spine[-1]), r1(spine[0])], lo=0.0, hi=0.32, width=1.3, spacing=3.0, passes=1)]


def seed(rnd, x0):
    """A seed stalk: a thin stem, its head a spikelet of grains along the top, nodding a little."""
    W, H = BLADE_CELL
    cx, base = x0 + W / 2, H - 3
    h = rnd.uniform(0.85, 0.97) * (H - 6)
    lean = rnd.uniform(-0.15, 0.15) * h
    t = np.linspace(0, 1, 8)
    stem = [r1([cx + lean * s ** 2, base - h * s]) for s in t]
    ops = [op('outline', points=stem, closed=False, width=1.6, weight=1.0)]
    #--- The head: a loose panicle nodding over, a few fine branches each with a grain at its end.
    top = np.array(stem[-1])
    for j in range(7):
        #--- Up and out from the top for the first few, then nodding down to either side (y runs down).
        ang = -np.pi / 2 + rnd.uniform(-0.7, 0.7) if j < 3 else np.pi / 2 + rnd.choice([-1, 1]) * rnd.uniform(0.6, 1.3)
        ln = rnd.uniform(5, 10)
        tip = top + [ln * np.cos(ang), ln * np.sin(ang)]
        ops.append(op('outline', points=[r1(top), r1((top + tip) / 2 + [0, -1.5]), r1(tip)], closed=False, width=0.8, weight=0.7))
        ops.append(op('dot', at=r1(tip), r=1.3))
    return ops


def leaf(rnd, x0):
    """A leaf hanging from its stalk at the cell's top: heart-shaped as the boniato's and the bejuco's, its midrib and veins, curling at an edge."""
    W, H = LEAF_CELL
    cx = x0 + W / 2
    top = 3.0
    stalk = rnd.uniform(5, 8)
    L = rnd.uniform(22, 29)
    wd = rnd.uniform(0.4, 0.5) * L
    tilt = rnd.uniform(-0.25, 0.25)
    c, s = np.cos(tilt), np.sin(tilt)

    def at(u, v):
        #--- u across the leaf, v down it from where the stalk meets the blade.
        return [cx + (u * c - v * s), top + stalk + (u * s + v * c)]
    #--- Heart: two lobes up past where the stalk meets it, widest a third down, drawn out to a point.
    prof = [(0.0, 0.02), (0.32, -0.11), (0.72, -0.05), (0.98, 0.18), (0.9, 0.42), (0.58, 0.68), (0.22, 0.88), (0.0, 1.0)]
    right = [at(u * wd, v * L) for u, v in prof]
    left = [at(-u * wd, v * L) for u, v in prof[::-1]][1:-1]
    pts = [r1(q) for q in right + left]
    rib = [r1(at(0, 0)), r1(at(rnd.normal(0, 1), L * 0.5)), r1(at(0, L - 2))]
    ops = [op('outline', points=[r1([cx, top]), r1(at(0, 0))], closed=False, width=1.4, weight=1.0)]
    ops.append(op('form', points=pts, along=[rib[-1], rib[0]], lo=0.05, hi=0.6, width=1.5, spacing=2.4, passes=2))
    ops.append(op('outline', points=rib, closed=False, width=1.0, weight=0.8))
    for v in (0.25, 0.45, 0.65):
        for side in (-1, 1):
            ops.append(op('outline', points=[r1(at(0, L * v)), r1(at(side * wd * 0.55, L * (v + 0.12)))], closed=False, width=0.7, weight=0.55))
    return ops


def atlas(name, cell, kinds, seed0, note):
    """Cells side by side, a card per paper; roots beside it in <name>.rustle.json."""
    rnd = np.random.default_rng(seed0)
    W, H = cell
    cells = [(paper, maker) for paper, n, maker in kinds for _ in range(n)]
    order = rnd.permutation(len(cells))
    cards = {}
    roots = []
    for k, i in enumerate(order):
        paper, maker = cells[i]
        cards.setdefault(paper, []).extend(maker(rnd, k * W))
        roots.append([W / 2, H - 3] if maker is not leaf else [W / 2, 3])
    size = [W * len(cells), H]
    papers = list(cards)
    for j, paper in enumerate(papers):
        part = name if j == 0 else f'{name}_{j}'
        write(part, {'Note': note if j == 0 else f'Card {j} of {name}, stacked over it.', 'Size': size, 'Seed': seed0 + j, 'Paper': paper, 'Ops': cards[paper]})
    with open(pictures.rig(name + '.rustle.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'Cell': [W, H], 'Density': DENSITY, 'Roots': roots,
                   'Seeds': [k for k, i in enumerate(order) if cells[i][1] is seed]}, f)
        f.write('\n')
    return {'Name': name, 'Note': note, 'Stack': [f'{name}_{j}' for j in range(1, len(papers))], 'Mipmaps': True}


#--- 2026-12-11, his ask: two more reacting plants. The creeper after his reference (pale twisting stems, heart leaves in lime), the
#--- mimosa (dormidera) as mine: its leaves fold shut when his legs touch them and open again after a while. Stems carry their leaves
#--- as anchors [x, y, degrees] in the cell; the game hangs a leaf at each and turns it with the stem (Rustle.cs).
CREEPER_STEM = (40, 136)
CREEPER_STEMS = 8
CREEPER_LEAVES = [('lime', 4), ('leaflight', 3), ('leaf', 3)]
#--- Drawn at twice the grass's density, so the pen's lines stay fine against its small leaflets.
MS = 2
MIMOSA_STEM = (32 * MS, 112 * MS)
MIMOSA_STEMS = 8
MIMOSA_FLOWERS = 2
MIMOSA_LEAF = (48 * MS, 56 * MS)
MIMOSA_LEAVES = [('leaf', 3), ('leaflight', 2), ('verde', 1)]
#--- How far each stage is folded: open, half, shut.
FOLDS = (0.0, 0.5, 1.0)


def spine_frame(spine):
    tang = np.gradient(spine, axis=0)
    tang /= np.hypot(tang[:, 0], tang[:, 1])[:, None]
    return tang, np.column_stack([-tang[:, 1], tang[:, 0]])


def stalk_form(spine, half, x0, W, lo, hi, passes):
    """A stem as a narrow form shaded along its spine, kept inside its cell."""
    _, nrm = spine_frame(spine)
    left = spine + nrm * half[:, None]
    right = spine - nrm * half[:, None]
    for side in (left, right):
        side[:, 0] = np.clip(side[:, 0], x0 + 1.5, x0 + W - 1.5)
    pts = [r1(q) for q in left] + [r1(q) for q in right[::-1]]
    return op('form', points=pts, along=[r1(spine[-1]), r1(spine[0])], lo=lo, hi=hi, width=1.2, spacing=2.2, passes=passes)


def along(spine, t):
    """The point at t (0..1) along a spine of evenly spaced samples."""
    u = t * (len(spine) - 1)
    i = min(int(u), len(spine) - 2)
    return spine[i] + (spine[i + 1] - spine[i]) * (u - i)


def creeper_stem(rnd, x0):
    """A pale stem rising from its root and nodding over at the tip, a finer runner twisted round it, nodes where the leaves hang."""
    W, H = CREEPER_STEM
    cx, base = x0 + W / 2, H - 3
    h = rnd.uniform(0.72, 0.95) * (H - 10)
    side0 = rnd.choice([-1, 1])
    t = np.linspace(0, 1, 16)
    xs = cx + side0 * rnd.uniform(0.05, 0.22) * W * t ** 1.5 + rnd.uniform(2.5, 4.5) * rnd.choice([-1, 1]) * np.sin(t * np.pi * 1.6)
    ys = base - h * t
    k = np.clip((t - 0.78) / 0.22, 0, 1)
    xs = xs + side0 * 7 * k ** 1.5
    ys = ys + 6 * k ** 2
    xs = np.clip(xs, x0 + 6, x0 + W - 6)
    spine = np.column_stack([xs, ys])
    _, nrm = spine_frame(spine)
    ops = [stalk_form(spine, 2.6 * (1 - t) ** 0.45 + 0.8, x0, W, 0.04, 0.42, 2)]
    #--- The runner: a hair-thin strand winding round the stem over its lower half, under and over.
    ph = rnd.uniform(0, 6.3)
    u = t[t < 0.62]
    wind = spine[:len(u)] + nrm[:len(u)] * (3.4 * np.sin(u * np.pi * 7 + ph))[:, None]
    wind[:, 0] = np.clip(wind[:, 0], x0 + 2, x0 + W - 2)
    ops.append(op('outline', points=[r1(q) for q in wind], closed=False, width=0.8, weight=0.6))
    #--- Ribs at the foot, as a conduit's: the one hint of the machine in it.
    for v in (0.03, 0.07, 0.11):
        p = along(spine, v)
        n = nrm[int(v * (len(spine) - 1))]
        ops.append(op('outline', points=[r1(p + n * 3.2), r1(p + [0, -1.2]), r1(p - n * 3.2)], closed=False, width=0.8, weight=0.8))
    anchors = []
    count = int(rnd.integers(3, 6))
    side = rnd.choice([-1, 1])
    for j, v in enumerate(np.linspace(0.3, 0.86, count) + rnd.uniform(-0.04, 0.04, count)):
        p = along(spine, v)
        n = nrm[int(v * (len(spine) - 1))]
        ops.append(op('outline', points=[r1(p + n * 2.6), r1(p - n * 2.6)], closed=False, width=1.0, weight=0.9))
        #--- A leaf cell hangs from its stalk: 0 degrees points down, -90 east, 180 up.
        anchors.append([round(p[0] - x0, 1), round(p[1], 1), round(-side * rnd.uniform(70, 140), 1)])
        side = -side
    tip = spine[-1]
    anchors.append([round(tip[0] - x0, 1), round(tip[1], 1), round(180 + side0 * rnd.uniform(10, 40), 1)])
    return ops, anchors


def mimosa_stem(rnd, x0):
    """A thin reddish stem, hooked prickles and fine hairs on it, the leaf stalks along it."""
    W, H = MIMOSA_STEM
    cx, base = x0 + W / 2, H - 3
    h = rnd.uniform(0.7, 0.94) * (H - 8 * MS)
    t = np.linspace(0, 1, 14)
    xs = cx + rnd.uniform(-0.22, 0.22) * W * t ** 1.4 + rnd.uniform(1.0, 2.5) * MS * rnd.choice([-1, 1]) * np.sin(t * np.pi)
    xs = np.clip(xs, x0 + 5 * MS, x0 + W - 5 * MS)
    spine = np.column_stack([xs, base - h * t])
    tang, nrm = spine_frame(spine)
    ops = [stalk_form(spine, (1.7 * (1 - t) ** 0.5 + 0.6) * MS, x0, W, 0.12, 0.6, 2)]
    for v in rnd.uniform(0.08, 0.9, int(rnd.integers(5, 9))):
        i = int(v * (len(spine) - 1))
        s = rnd.choice([-1, 1])
        p = along(spine, v) + nrm[i] * s * 1.6 * MS
        #--- A prickle hooks back down the stem.
        ops.append(op('outline', points=[r1(p), r1(p + (nrm[i] * s * 2.6 + tang[i] * 0.6) * MS), r1(p + (nrm[i] * s * 3.4 - tang[i] * 1.4) * MS)], closed=False, width=1.2, weight=0.9))
    for v in rnd.uniform(0.05, 0.95, 12):
        i = int(v * (len(spine) - 1))
        s = rnd.choice([-1, 1])
        p = along(spine, v) + nrm[i] * s * 1.2 * MS
        ops.append(op('outline', points=[r1(p), r1(p + (nrm[i] * s * 2.0 + tang[i] * 1.2) * MS)], closed=False, width=0.6, weight=0.4))
    anchors = []
    count = int(rnd.integers(3, 5))
    side = rnd.choice([-1, 1])
    for v in np.linspace(0.38, 0.86, count) + rnd.uniform(-0.04, 0.04, count):
        p = along(spine, v)
        #--- A mimosa leaf cell stands up from its root: 0 degrees up, 90 east.
        anchors.append([round(p[0] - x0, 1), round(p[1], 1), round(side * rnd.uniform(38, 72), 1)])
        side = -side
    tip = spine[-1]
    anchors.append([round(tip[0] - x0, 1), round(tip[1], 1), round(rnd.uniform(-15, 15), 1)])
    return ops, anchors


def mimosa_flower(rnd, x0):
    """A flower stalk with its pink head: a ball of fine filaments, each tipped; the stalk on the stem card, the head on its own."""
    W, H = MIMOSA_STEM
    cx, base = x0 + W / 2, H - 3
    h = rnd.uniform(0.78, 0.92) * (H - 8 * MS)
    lean = rnd.uniform(-0.15, 0.15) * W
    stalk = [r1([cx + lean * s ** 2, base - h * s]) for s in np.linspace(0, 1, 8)]
    head = np.array(stalk[-1]) + [0, -5 * MS]
    stem_ops = [op('outline', points=stalk, closed=False, width=2.0, weight=1.0)]
    r = rnd.uniform(5.5, 7.0) * MS
    ring = [r1(head + [r * np.cos(a), r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
    head_ops = [op('form', points=ring, lo=0.05, hi=0.5, width=1.0, spacing=2.0, passes=2)]
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False) + rnd.uniform(-0.1, 0.1, 22):
        ln = r + rnd.uniform(2.0, 4.5) * MS
        tip = head + [ln * np.cos(a), ln * np.sin(a)]
        head_ops.append(op('outline', points=[r1(head + [r * 0.6 * np.cos(a), r * 0.6 * np.sin(a)]), r1(tip)], closed=False, width=0.7, weight=0.6))
        head_ops.append(op('dot', at=r1(tip), r=1.4))
    return stem_ops, head_ops


def mimosa_leaf(shape, x0, fold):
    """A mimosa leaf standing up from its stalk: two pairs of pinnae fanned like fingers, each a feather whose teeth are its leaflets.
    Folded, the leaflets close up along the pinna (the feather goes thin) and the pinnae come together; the game droops the stalk."""
    W, H = MIMOSA_LEAF
    cx, base = x0 + W / 2, H - 3
    P = shape['stalk']
    top = np.array([cx, base - P])
    ops = [op('outline', points=[r1([cx, base]), r1([cx + shape['bow'], base - P / 2]), r1(top)], closed=False, width=1.6, weight=0.9)]
    half = shape['leaflet'] * (1 - 0.55 * fold)
    for a0, L in zip(shape['spread'], shape['lengths']):
        a = a0 * (1 - 0.86 * fold)
        d = np.array([np.sin(a), -np.cos(a)])
        n = np.array([-d[1], d[0]])
        teeth = shape['leaflets']
        sides = {}
        for s in (1, -1):
            pts = []
            for i in range(teeth * 2 + 1):
                u = 0.06 + 0.9 * i / (teeth * 2)
                env = np.sin(np.pi * min(1.0, u * 1.15)) ** 0.6
                #--- Out at a leaflet's tip (leaning toward the pinna's tip), in between two leaflets.
                w = half * env * (1.0 if i % 2 else 0.5)
                pts.append(top + d * L * (u + (0.03 if i % 2 else 0.0)) + n * s * max(1.5 * MS, w))
            sides[s] = pts
        tipp = top + d * L * 1.02
        poly = sides[1] + [tipp] + sides[-1][::-1]
        ops.append(op('form', points=[r1(q) for q in poly], sharp=True, along=[r1(tipp), r1(top)], lo=0.02, hi=0.4, width=0.9, spacing=2.4, passes=1))
        ops.append(op('outline', points=[r1(top), r1(top + d * L * 0.95)], closed=False, width=0.7, weight=0.5))
    return ops


def mimosa_shape(rnd):
    inner, outer = rnd.uniform(0.12, 0.22), rnd.uniform(0.42, 0.6)
    return {'stalk': rnd.uniform(9, 13) * MS, 'bow': rnd.uniform(-1.5, 1.5) * MS, 'spread': [-outer, -inner, inner, outer],
            'lengths': [rnd.uniform(22, 27) * MS, rnd.uniform(25, 31) * MS, rnd.uniform(25, 31) * MS, rnd.uniform(22, 27) * MS],
            'leaflets': int(rnd.integers(5, 8)), 'leaflet': rnd.uniform(4.0, 5.2) * MS}


def sheet(name, seed0, note, stems, leaves, fold=False, upright=False, density=DENSITY):
    """Cells of their own sizes in one row, so one texture holds stems and leaves (a single draw call between them):
    stems [(paper, (w, h), maker)] whose maker gives (ops, anchors) or (ops for paper, ops for the second paper, second paper);
    leaves [(paper, (w, h), [ops per stage])], hanging from the cell's top or standing (upright) on its foot. Writes <name>.rustle.json with Rects, Roots, Anchors, Leaves, Seeds and Fold."""
    rnd = np.random.default_rng(seed0)
    cards, rects, roots, anchors, seeds, groups = {}, [], [], {}, [], []
    x = 0
    for paper, (w, h), maker in stems:
        out = maker(rnd, x)
        k = len(rects)
        if len(out) == 3:
            ops, more, paper2 = out
            cards.setdefault(paper, []).extend(ops)
            cards.setdefault(paper2, []).extend(more)
            seeds.append(k)
        else:
            ops, anch = out
            cards.setdefault(paper, []).extend(ops)
            anchors[str(k)] = anch
        rects.append([x, 0, w, h])
        roots.append([w / 2, h - 3])
        x += w
    for paper, (w, h), stages in leaves:
        cells = []
        for stage in stages:
            cards.setdefault(paper, []).extend(stage(x))
            cells.append(len(rects))
            rects.append([x, 0, w, h])
            roots.append([w / 2, h - 3] if upright else [w / 2, 3])
            x += w
        groups.append(cells)
    size = [x, max(r[3] for r in rects)]
    papers = list(cards)
    for j, paper in enumerate(papers):
        part = name if j == 0 else f'{name}_{j}'
        write(part, {'Note': note if j == 0 else f'Card {j} of {name}, stacked over it.', 'Size': size, 'Seed': seed0 + j, 'Paper': paper, 'Ops': cards[paper]})
    with open(pictures.rig(name + '.rustle.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'Cell': size, 'Density': density, 'Rects': rects, 'Roots': roots, 'Seeds': seeds, 'Anchors': anchors, 'Leaves': groups, 'Fold': fold}, f)
        f.write('\n')
    return {'Name': name, 'Note': note, 'Stack': [f'{name}_{j}' for j in range(1, len(papers))], 'Mipmaps': True}


def creeper():
    rnd = np.random.default_rng(1841)
    leaves = []
    for paper, n in CREEPER_LEAVES:
        for _ in range(n):
            seed_ = int(rnd.integers(1 << 30))
            leaves.append((paper, LEAF_CELL, [lambda x, s=seed_: leaf(np.random.default_rng(s), x)]))
    return sheet('BP1840CREEPER', 1840, 'A low creeper that moves, after his reference: pale twisting stems with heart leaves in lime, '
                 'the leaves hung on each stem by the game (Rustle.cs).', [('stempale', CREEPER_STEM, creeper_stem)] * CREEPER_STEMS, leaves)


def mimosa():
    rnd = np.random.default_rng(1842)
    leaves = []
    for paper, n in MIMOSA_LEAVES:
        for _ in range(n):
            shape = mimosa_shape(rnd)
            leaves.append((paper, MIMOSA_LEAF, [lambda x, f=f, s=shape: mimosa_leaf(s, x, f) for f in FOLDS]))

    def flower(r, x):
        stem_ops, head_ops = mimosa_flower(r, x)
        return stem_ops, head_ops, 'pinkpuff'
    stems = [('copperdark', MIMOSA_STEM, mimosa_stem)] * MIMOSA_STEMS + [('copperdark', MIMOSA_STEM, flower)] * MIMOSA_FLOWERS
    return sheet('BP1841MIMOSA', 1841, 'The mimosa (dormidera) that moves: reddish prickly stems, pinnate leaves at three stages of folding '
                 'and pink flower heads; the game folds the leaves shut where his legs touch them (Rustle.cs).', stems, leaves, fold=True, upright=True, density=DENSITY * MS)


def main():
    if '--new' in sys.argv:
        entries = [creeper(), mimosa()]
        upsert(entries)
        print('wrote', ', '.join(e['Name'] for e in entries))
        return
    entries = [atlas('BP1680GRASSBLADES', BLADE_CELL, [(p, n, blade) for p, n in BLADE_GREENS] + [(BLADE_SEEDS[0], BLADE_SEEDS[1], seed)], 1680,
                     'Low grass that moves: single blades and seed stalks in several greens, one to a cell, turned by the game at their roots (Rustle.cs).'),
               atlas('BP1681VINELEAVES', LEAF_CELL, [(p, n, leaf) for p, n in LEAF_GREENS], 1681,
                     'Vine leaves in several greens, one to a cell, hanging from their stalks; the game sways them on the vines (Rustle.cs).')]
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    main()
