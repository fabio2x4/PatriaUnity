"""Two plants that guard a path and come up out of the ground at him, for the game's Thicket creature (WorldObjects/Creatures/Thicket.cs):
Fabio, 2026-12-10, at L12's marabú: "a plant that activates and comes out of the ground only when the player is in proximity, it
comes up, and moves a bit when in the outside position too. The player will hit it 2 or 3 times with the machete"; "we should make
both plants", the marabú and the guao.
- the marabú (Dichrostachys cinerea): crooked thorny stems, their twigs ending in spines, the feathery bipinnate leaves, the hanging
  lantern flowers pink over yellow; three limbs drawn about their foot, fanned by the rig from one clump of stem bases;
- the guao (Comocladia dentata), since 2026-12-23 a low shrub about his chest's height, never a little palm (Fabio: "lower, a thinner
  stem, mostly green"): a few thin stems out of one clump, each carrying its pinnate leaves up its length, leaflets toothed with spines.
  Two of it: his dark leaves with the old ones gone crimson low on the stem, and one all green (GUAO, GUAOGREEN). It comes up mildly.
Each part is drawn about its pivot facing up; <prefix>.rig.json beside the images holds the pivots and the layout (written here).
Writes each art/ballpen/<Name>.json, its sheet entry and the rigs, so change this and rerun it, never the JSON:
    py tools/ballpen/plants.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op
from countryside import card, plain

IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

LIMB = (150, 330)
LIMB_FOOT = (75, 326)
ROOT = (230, 86)
ROOT_GROUND = 74
MOUND = (180, 50)
MOUND_GROUND = 42
STEM = (190, 190)
STEM_FOOT = (95, 185)
CLUMP = (190, 80)
CLUMP_GROUND = 72


def r1s(pts):
    return [r1(p) for p in pts]


def unit(v):
    v = np.asarray(v, float)
    return v / max(1e-6, np.linalg.norm(v))


def turned(v, deg):
    a = math.radians(deg)
    return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


def spine_points(rnd, foot, top, n, wander):
    """A crooked stem from its foot to its top through n knees, each set off to one side and the next to the other."""
    pts = [np.asarray(foot, float)]
    for k in range(1, n):
        t = k / n
        p = np.asarray(foot, float) * (1 - t) + np.asarray(top, float) * t
        p[0] += (wander if k % 2 else -wander) * rnd.uniform(0.5, 1.0)
        pts.append(p)
    pts.append(np.asarray(top, float))
    return pts


def spine(at, d, length, base, rnd):
    """A thorn: a stiff spine tapering to its point, dark, out from at along d."""
    d = unit(d)
    n = np.array([-d[1], d[0]])
    tip = np.asarray(at, float) + d * length
    return op('form', points=r1s([at - n * base, at + d * length * 0.5 - n * base * 0.35, tip, at + d * length * 0.5 + n * base * 0.35, at + n * base]),
              lo=0.55, hi=1.0, passes=2, width=0.9, sharp=True)


def spray(rnd, at, d, length, box=None):
    """A bipinnate marabú leaf: its rachis and pairs of feathery pinnae, each a fine leaf worked along its middle; kept inside `box`
    (W, H) when given, so no leaf is cut off at the card's edge."""
    d = unit(d)
    n = np.array([-d[1], d[0]])
    at = np.asarray(at, float)
    if box is not None:
        m = 13
        while length > 8 and not (m <= (at + d * length)[0] <= box[0] - m and m <= (at + d * length)[1] <= box[1] - m):
            length *= 0.85
    ops = [op('outline', points=r1s([at, at + d * length * 0.5 + n * rnd.uniform(-2, 2), at + d * length]), closed=False, width=0.7, weight=0.6)]
    #--- Feathery, not a blot: fewer and smaller pinnae on a short leaf, so their strokes never close up into one dark mass.
    k = 5 if length >= 20 else (4 if length >= 14 else 3)
    small = min(1.0, length / 24)
    for t in np.linspace(0.22, 0.95, k):
        p = at + d * length * t
        for s in (-1, 1):
            q = unit(d * 0.55 + n * s)
            l = rnd.uniform(7, 11) * (1.1 - t * 0.4) * small
            m = np.array([-q[1], q[0]])
            ops.append(op('form', points=r1s([p, p + q * l * 0.5 + m * 1.6, p + q * l, p + q * l * 0.5 - m * 1.6]),
                          along=r1s([p, p + q * l]), lo=0.2, hi=0.8, width=0.7))
    return ops


def lantern(rnd, at, droop):
    """The marabú's flower hanging from its stalk: the sterile flowers pink above (rust), the fertile yellow below (ocre)."""
    at = np.asarray(at, float)
    stalk = at + np.array([droop, 8])
    pink = [stalk + np.array([math.cos(a) * 5.5, 5 + math.sin(a) * 6.5]) for a in np.linspace(0, 2 * math.pi, 10)[:-1]]
    yellow = [stalk + np.array([math.cos(a) * 4.5, 15 + math.sin(a) * 6]) for a in np.linspace(0, 2 * math.pi, 10)[:-1]]
    hairs = []
    for a in np.linspace(-0.9, 0.9, 7):
        b = stalk + np.array([0, 3])
        hairs.append(op('outline', points=r1s([b, b + np.array([math.sin(a) * 7, -math.cos(a) * 2 + 6])]), closed=False, width=0.5, weight=0.5))
    return ([op('outline', points=r1s([at, stalk]), closed=False, width=0.8, weight=0.8),
             op('form', points=r1s(pink), along=r1s([stalk, stalk + [0, 11]]), lo=0.15, hi=0.7, width=0.9)] + hairs,
            [op('form', points=r1s(yellow), along=r1s([stalk + [0, 9], stalk + [0, 21]]), lo=0.1, hi=0.65, width=0.9)])


def marabu_limb(seed, lean):
    """One limb of the marabú about its foot: a crooked stem up from the clump, twigs off its knees ending in spines, spines along it,
    leaves at the twigs and a few lanterns hanging; bark worked in short fissures along it."""
    rnd = np.random.default_rng(seed)
    W, H = LIMB
    fx, fy = LIMB_FOOT
    top = (fx + lean, 14)
    pts = spine_points(rnd, (fx, fy), top, 7, 11)
    stems, leaves, pinks, yellows = [], [], [], []
    stems.append(op('tube', spine=r1s(pts), width=[11, 3], ribs=0, hi=0.75))
    for p, q in zip(pts[:-1], pts[1:]):
        for _ in range(2):
            t = rnd.uniform(0.15, 0.85)
            a = p * (1 - t) + q * t
            stems.append(op('outline', points=r1s([a + [rnd.uniform(-2, 1), 0], a + [rnd.uniform(-1, 2), rnd.uniform(5, 9)]]), closed=False, width=0.6, weight=0.6))
    for k, node in enumerate(pts[1:-1], 1):
        side = 1 if k % 2 else -1
        d = unit([side * rnd.uniform(0.8, 1.3), -rnd.uniform(0.5, 1.0)])
        length = rnd.uniform(34, 58) * (1.15 - k / len(pts) * 0.5)
        tip = node + d * length
        mid = node + d * length * 0.5 + np.array([0, rnd.uniform(-5, 5)])
        stems.append(op('tube', spine=r1s([node, mid, tip]), width=[4.5, 1.6], ribs=0, hi=0.7))
        stems.append(spine(tip, d, rnd.uniform(10, 16), 1.6, rnd))
        for t in (0.35, 0.7):
            a = node + d * length * t
            stems.append(spine(a, turned(d, side * rnd.uniform(40, 70)), rnd.uniform(7, 12), 1.3, rnd))
        #--- Leafy: sprays along the twig and fanned at its tip (Fabio, 2026-12-10: "a bit more of leaves").
        leaves += spray(rnd, mid, turned(d, -side * 35), rnd.uniform(22, 30), LIMB)
        leaves += spray(rnd, node + d * length * 0.25, turned(d, side * 60), rnd.uniform(18, 24), LIMB)
        leaves += spray(rnd, tip, turned(d, side * 25), rnd.uniform(20, 28), LIMB)
        leaves += spray(rnd, tip, turned(d, -side * 70), rnd.uniform(18, 24), LIMB)
        if k in (2, 4, 5) and rnd.uniform() < 0.85:
            pk, yw = lantern(rnd, node + d * length * 0.8, side * rnd.uniform(1, 4))
            pinks += pk
            yellows += yw
    for k in range(1, len(pts) - 1):
        a = pts[k] * 0.5 + pts[k + 1] * 0.5
        stems.append(spine(a, [-1 if k % 2 else 1, -0.4], rnd.uniform(8, 13), 1.4, rnd))
        #--- A spray off the stem between its knees, on the side away from the spine.
        leaves += spray(rnd, a, [1 if k % 2 else -1, -rnd.uniform(0.6, 1.1)], rnd.uniform(18, 26), LIMB)
    stems.append(spine(pts[-1], unit(np.asarray(pts[-1]) - pts[-2]), 14, 1.8, rnd))
    leaves += spray(rnd, pts[-1], [rnd.uniform(-0.6, 0.6), -1], 26, LIMB)
    return [card(W, H, seed, 'bark', stems), card(W, H, seed + 1, 'leafdark', leaves),
            card(W, H, seed + 2, 'rust', pinks), card(W, H, seed + 3, 'ocre', yellows)]


def mound_ops(rnd, W, H, ground, rise):
    """Earth heaved up and broken: a low lump on the ground line, cracked across, clods and stones on it, its shadow at its foot."""
    lump = [[6, ground + 2]]
    for a in np.linspace(math.pi * 0.97, math.pi * 0.03, 15):
        lump.append(r1([W / 2 + (W / 2 - 8) * math.cos(a) * rnd.uniform(0.9, 1.04), ground - rise * math.sin(a) * rnd.uniform(0.75, 1.1)]))
    lump.append([W - 6, ground + 2])
    ops = [op('form', points=lump, lo=0.25, hi=0.85, width=1.5),
           op('scribble', region=[[8, ground - 3], [W - 8, ground - 3], [W - 12, ground + 4], [12, ground + 4]], density=0.8)]
    for _ in range(6):
        x = rnd.uniform(W * 0.2, W * 0.8)
        y = ground - rise * rnd.uniform(0.2, 0.7)
        ops.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(-9, 9), y + rnd.uniform(3, 8)], [x + rnd.uniform(-14, 14), y + rnd.uniform(8, 14)]]),
                      closed=False, width=1.1, weight=0.9))
    for _ in range(7):
        ops.append(op('pebble', at=r1([rnd.uniform(14, W - 14), ground - rnd.uniform(1, rise * 0.8)]), r=round(float(rnd.uniform(2.5, 5.5)), 1)))
    return ops


def marabu_root(seed):
    """The clump the marabú's limbs come out of: stem bases close together out of heaved earth, spines on them, the shadow under."""
    rnd = np.random.default_rng(seed)
    W, H = ROOT
    earth = mound_ops(rnd, W, H, ROOT_GROUND, 26)
    stems = []
    for k, x in enumerate(np.linspace(70, 160, 6)):
        top = [x + (k - 2.5) * 5 + rnd.uniform(-3, 3), ROOT_GROUND - rnd.uniform(30, 42)]
        stems.append(op('tube', spine=r1s([[x + rnd.uniform(-4, 4), ROOT_GROUND - 4], [(x + top[0]) / 2, (ROOT_GROUND + top[1]) / 2], top]), width=[13, 9], ribs=0, hi=0.7, cap2='fray'))
        stems.append(spine(np.array([x, ROOT_GROUND - 20]), [-1 if k % 2 else 1, -0.3], 9, 1.4, rnd))
    stems.append(op('scribble', region=[[60, ROOT_GROUND - 12], [175, ROOT_GROUND - 12], [180, ROOT_GROUND], [56, ROOT_GROUND]], density=1.0))
    #--- Shoots between the stems with their leaves, so the clump is never bare.
    leaves = []
    for x in np.linspace(48, 182, 9):
        at = np.array([x + rnd.uniform(-5, 5), ROOT_GROUND - rnd.uniform(8, 20)])
        leaves += spray(rnd, at, [(x - W / 2) / 90 + rnd.uniform(-0.3, 0.3), -1], rnd.uniform(20, 30), ROOT)
    return [card(W, H, seed, 'ocre', earth), card(W, H, seed + 1, 'bark', stems), card(W, H, seed + 2, 'leafdark', leaves)]


def mound(seed):
    """What shows before either plant comes up: earth heaved up and cracked on the path, a spine or two through it."""
    rnd = np.random.default_rng(seed)
    W, H = MOUND
    earth = mound_ops(rnd, W, H, MOUND_GROUND, 22)
    tips = [spine(np.array([x, MOUND_GROUND - 16]), [rnd.uniform(-0.5, 0.5), -1], rnd.uniform(7, 11), 1.5, rnd) for x in (62, 96, 120)]
    return [card(W, H, seed, 'ocre', earth), card(W, H, seed + 1, 'bark', tips)]


def guao_leaf_on(rnd, at, d, length, bend):
    """A pinnate leaf off a stem: its rachis arching over, four pairs of toothed leaflets and one at the end, smaller toward the tip."""
    pts, p, a = [np.asarray(at, float)], np.asarray(at, float), math.atan2(d[1], d[0])
    for _ in range(9):
        p = p + np.array([math.cos(a), math.sin(a)]) * length / 9
        a += bend / 9
        pts.append(p)
    ops = [op('tube', spine=r1s(pts[::3]), width=[2.4, 1.2], ribs=0, hi=0.6)]
    for j, k in enumerate((2, 4, 6, 8)):
        along = unit(pts[k + 1] - pts[k - 1])
        for s in (-1, 1):
            ops += leaflet(rnd, pts[k], turned(along, s * rnd.uniform(50, 66)), rnd.uniform(19, 23) * (1.0 - 0.09 * j), rnd.uniform(4.2, 5.2))
    return ops + leaflet(rnd, pts[-1], unit(pts[-1] - pts[-2]), 19, 4.6)


def guao_stem(seed, lean, papers, old=0):
    """One thin stem of the guao with its leaves up it, from a third of its height to its tip, turn about; `old` leaves low on it are
    crimson. papers: the stem's card, the leaves'."""
    rnd = np.random.default_rng(seed)
    W, H = STEM
    fx, fy = STEM_FOOT
    top = 58 + rnd.uniform(-6, 6)
    pts = [np.array([fx, fy]), np.array([fx + lean * 0.2 + rnd.uniform(-3, 3), fy - (fy - top) * 0.35]),
           np.array([fx + lean * 0.6 + rnd.uniform(-4, 4), fy - (fy - top) * 0.7]), np.array([fx + lean, top])]
    ys = np.array([p[1] for p in pts])[::-1]
    xs = np.array([p[0] for p in pts])[::-1]
    on = lambda y: np.array([np.interp(y, ys, xs), y])
    stem = [op('tube', spine=r1s(pts), width=[6, 3], style='groove', ribs=0.6, hi=0.5)]
    for y in np.arange(top + 14, fy - 8, 11):
        c = on(y)
        stem.append(op('outline', points=r1s([c + [-2.4, 0], c + [0, 1.2], c + [2.4, 0]]), closed=False, width=0.6, weight=0.7))
    stem.append(op('scribble', region=r1s([[fx - 5, fy - 12], [fx + 5, fy - 12], [fx + 6, fy], [fx - 6, fy]]), density=0.8))
    leaves, red = [], []
    n = 4
    for k in range(n):
        y = fy - (fy - top) * (0.44 + 0.48 * k / (n - 1))
        side = 1 if (k + seed) % 2 else -1
        #--- Low ones hang out nearly level and droop, high ones stand up.
        rise = -0.25 - 0.75 * k / (n - 1) + rnd.uniform(-0.08, 0.08)
        leaf = guao_leaf_on(rnd, on(y), unit([side, rise]), rnd.uniform(48, 58), side * rnd.uniform(0.3, 0.7))
        (red if k < old else leaves).extend(leaf)
    leaves += guao_leaf_on(rnd, on(top + 1), unit([lean / 60 + rnd.uniform(-0.2, 0.2), -1]), 34, rnd.uniform(-0.3, 0.3))
    return [card(W, H, seed, papers[0], stem)] + ([card(W, H, seed + 2, 'redleaf', red)] if red else []) + [card(W, H, seed + 1, papers[1], leaves)]


def guao_root(seed, papers):
    """The guao's clump: the cut-short feet of its stems, young leaves low between them and a few fallen, a little scratched earth."""
    rnd = np.random.default_rng(seed)
    W, H = CLUMP
    earth = [op('scribble', region=[[30, CLUMP_GROUND - 5], [W - 30, CLUMP_GROUND - 5], [W - 18, CLUMP_GROUND + 4], [18, CLUMP_GROUND + 4]], density=0.7)]
    earth += [op('pebble', at=r1([rnd.uniform(24, W - 24), CLUMP_GROUND + rnd.uniform(-2, 3)]), r=round(float(rnd.uniform(1.8, 3.4)), 1)) for _ in range(6)]
    leaves = []
    for x in np.linspace(W * 0.3, W * 0.7, 4):
        t = (x - W / 2) / (W / 2)
        leaves += guao_leaf_on(rnd, [x, CLUMP_GROUND - 3], unit([t * 1.8 + rnd.uniform(-0.2, 0.2), -0.7]), rnd.uniform(24, 30), t * rnd.uniform(0.5, 1.0))
    return [card(W, H, seed, papers[0], earth), card(W, H, seed + 1, papers[1], leaves)]


def leaflet(rnd, base, d, length, width):
    """A guao leaflet: oblong, its margin toothed with spines, worked dark along its midrib; the midrib drawn."""
    d = unit(d)
    n = np.array([-d[1], d[0]])
    base = np.asarray(base, float)
    pts = []
    k = 14
    for i in range(k + 1):
        t = i / k
        w = width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7
        tooth = 1.7 if i % 2 else 0.0
        pts.append(base + d * length * t + n * (w + tooth))
    for i in range(k - 1, 0, -1):
        t = i / k
        w = width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7
        tooth = 1.7 if i % 2 else 0.0
        pts.append(base + d * length * t - n * (w + tooth))
    return [op('form', points=r1s(pts), along=r1s([base, base + d * length]), lo=0.03, hi=0.55, passes=1, rim=0.15, width=0.7, sharp=True),
            op('outline', points=r1s([base, base + d * length * 0.92]), closed=False, width=0.45, weight=0.4)]


#--- The rigs: each part's pivot (Origin) in its own pixels, the stem's Tip the leaves hang from; each limb's part, its x and y off the
#--- root (or off its parent's Tip), its angle out in radians (positive to his right), its scale, its flip and its parent (-1 the root).
def marabu_rig():
    parts = {f'BP176{3 + k}MARABU{"ABC"[k]}': {'Origin': list(LIMB_FOOT)} for k in range(3)}
    parts['BP1766MARABUROOT'] = {'Origin': [ROOT[0] / 2, ROOT_GROUND]}
    parts['BP1767MOUND'] = {'Origin': [MOUND[0] / 2, MOUND_GROUND]}
    #--- (part, x, angle up, scale, flip, angle tucked, scale tucked): tucked, a low bush splayed out of the clump with its leaves showing.
    layout = [(0, -40, -0.46, 0.88, 0, -1.2, 0.48), (1, -22, -0.24, 1.0, 1, -0.82, 0.42), (2, -6, -0.06, 1.05, 0, -0.38, 0.36),
              (0, 8, 0.1, 1.02, 1, 0.42, 0.36), (1, 24, 0.28, 0.96, 0, 0.86, 0.42), (2, 40, 0.48, 0.86, 1, 1.22, 0.48)]
    rig = dict(Note="The marabú's rig for the Thicket creature: pivots in each part's pixels; the limbs fanned from the clump. Written by tools/ballpen/plants.py.",
               Parts=parts, Root='BP1766MARABUROOT', Mound='BP1767MOUND', Limbs=len(layout), Leaf='Sprig', Hits=3, Wall=dict(W=120, H=330))
    for i, (k, x, a, s, f, ta, ts) in enumerate(layout):
        rig[f'Limb{i}'] = f'BP176{3 + k}MARABU{"ABC"[k]}'
        rig[f'At{i}'] = dict(X=x, Y=-34, Angle=a, Scale=s, Flip=f, Parent=-1, TuckAngle=ta, TuckScale=ts)
    return rig


def guao_rig(stems, root):
    parts = {name: {'Origin': list(STEM_FOOT)} for name in stems}
    parts[root] = {'Origin': [CLUMP[0] / 2, CLUMP_GROUND]}
    #--- Up in a second and a half with no spring past it and no puff of earth, from a bush already standing: mild (Fabio, 2026-12-23).
    rig = dict(Note="The guao's rig for the Thicket creature: thin leafy stems fanned from one clump. Written by tools/ballpen/plants.py.",
               Parts=parts, Root=root, Hits=2, Wall=dict(W=96, H=190), RiseSeconds=1.5, GrowHz=0.45, GrowDamping=1.0, Puff=0)
    #--- (stem, x, angle up, scale, flip, angle tucked, scale tucked)
    layout = [(1, -20, -0.56, 0.86, 0, -0.82, 0.64), (2, 21, 0.56, 0.88, 0, 0.84, 0.64), (0, -8, -0.17, 1.02, 1, -0.3, 0.62), (1, 9, 0.2, 0.98, 1, 0.3, 0.6)]
    rig['Limbs'] = len(layout)
    for i, (k, x, a, s, f, ta, ts) in enumerate(layout):
        rig[f'Limb{i}'] = stems[k]
        rig[f'At{i}'] = dict(X=x, Y=-3, Angle=a, Scale=s, Flip=f, Parent=-1, TuckAngle=ta, TuckScale=ts)
    return rig


#--- The two guaos: the stem's card and the leaves', and how many old leaves low on each stem have gone crimson.
DARK, GREEN = ('lichen', 'darkleaf'), ('leaf', 'verde')
GUAO = ('BP1768GUAOSTEM', 'BP1903GUAOSTEMB', 'BP1904GUAOSTEMC')
GUAO_GREEN = ('BP1899GUAOGREEN', 'BP1900GUAOGREENB', 'BP1901GUAOGREENC')


DRAWINGS = [
    ('BP1763MARABUA', 'A limb of the marabú that comes up out of the ground at him (Thicket): thorny stem, spined twigs, leaves, lanterns.',
     lambda: marabu_limb(17631, 6)),
    ('BP1764MARABUB', 'A second limb of the marabú (Thicket).', lambda: marabu_limb(17641, -10)),
    ('BP1765MARABUC', 'A third limb of the marabú (Thicket).', lambda: marabu_limb(17651, 14)),
    ('BP1766MARABUROOT', "The marabú's clump of stem bases out of heaved earth, the limbs' root (Thicket).", lambda: marabu_root(17661)),
    ('BP1767MOUND', 'Earth heaved up and cracked on the path, a spine through it: what shows before the marabú comes up (Thicket).',
     lambda: mound(17671)),
    (GUAO[0], 'A stem of the guao, thin, dark toothed leaves up it, an old one crimson (Thicket).', lambda: guao_stem(17681, 8, DARK, 1)),
    (GUAO[1], 'A second stem of the guao, two old leaves crimson (Thicket).', lambda: guao_stem(17692, -10, DARK, 2)),
    (GUAO[2], 'A third stem of the guao, two old leaves crimson (Thicket).', lambda: guao_stem(17701, 12, DARK, 2)),
    ('BP1905GUAOROOT', "The guao's clump, its stems' feet hidden in low leaves (Thicket).", lambda: guao_root(17711, ('ocre', 'darkleaf'))),
    (GUAO_GREEN[0], 'A stem of the guao all green (Thicket).', lambda: guao_stem(18991, -8, GREEN)),
    (GUAO_GREEN[1], 'A second stem of the guao all green (Thicket).', lambda: guao_stem(19002, 10, GREEN)),
    (GUAO_GREEN[2], 'A third stem of the guao all green (Thicket).', lambda: guao_stem(19011, -12, GREEN)),
    ('BP1902GUAOGREENROOT', "The all green guao's clump (Thicket).", lambda: guao_root(19021, ('ocre', 'verde'))),
]


def write_rig(prefix, rig):
    with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rig, f, indent=1, ensure_ascii=False)
        f.write('\n')


def build(only=()):
    write_rig('BP1763MARABU', marabu_rig())
    write_rig('BP1768GUAO', guao_rig(GUAO, 'BP1905GUAOROOT'))
    write_rig('BP1899GUAOGREEN', guao_rig(GUAO_GREEN, 'BP1902GUAOGREENROOT'))
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {})))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
