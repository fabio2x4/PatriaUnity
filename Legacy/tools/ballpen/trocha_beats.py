"""L12, La Trocha: the two beats added on 2026-12-10 (CHAPTERS_PLAN.md "2026-12-10, the telegraph and the abatis"), in the manner of
trocha.py's felled() and stump(): every picture shaded round, its shadow, its material's marks, what happened to it.
- The telegraph: the military line from the blockhouse to the Fuerte Central on poles standing on his plane (crossarm going into the
  depth, two glass insulators, an iron brace, the sentry's tin plate); its span of wire, and the wire fallen once cut on either side; the
  felled trunk lying across a chest-high stump in a notch, the seesaw he tips up against a pole's crossarm, and that stump.
- The abatis: felled trees heaped across the far strip, crowns outward to the west and their limbs sharpened; the branch tips on the
  near half; the biggest trunk lying into the depth across his line (contour, sawn end, bark unwrapped as a Skin, as trocha.py's log);
  the limbs crossed over it that pin it; the two crowns the zapadores drag aside.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/trocha_beats.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op, box
from countryside import card, plain
import trocha

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

#--- The telegraph pole: its picture; its foot (stood back POLE_BACK behind his line); the crossarm going into the depth at the plane's
#--- slant, its near end on his line where a trunk can rest on it (CROSSARM_REST, the top of that end) and the insulators' tops at
#--- both ends, where the wire is tied (INS_NEAR, INS_FAR).
POLE = (140, 380)
POLE_FOOT = (72, 368)
POLE_BACK = 22
CROSSARM_REST = (30, 90)
INS_NEAR, INS_FAR = (24, 66), (118, 22)
#--- One span of wire between two poles SPAN apart, the near wire tied at WIRE_NEAR and the far one at WIRE_NEAR + (INS_FAR - INS_NEAR).
SPAN = 600
SAG = 16
WIRE = (SPAN + (INS_FAR[0] - INS_NEAR[0]) + 12, (INS_NEAR[1] - INS_FAR[1]) + SAG + 14)
WIRE_NEAR = (6, WIRE[1] - SAG - 8)
#--- Where on an insulator the wire is tied (its groove), below the glass's top.
TIE_DY = 6
#--- A span fallen once cut: hanging from the pole it is still tied to, lying along the ground toward the cut. Its near wire tied at
#--- FALLEN_TIE[1] in the west picture (it runs east from the west pole) or FALLEN_TIE[-1] in the east one; the ground under the near
#--- wire is FALL below where it is tied.
FALL = 302
FALLEN = (SPAN + (INS_FAR[0] - INS_NEAR[0]) + 16, FALL + (INS_NEAR[1] - INS_FAR[1]) + 26)
FALLEN_TIE = {1: (8, INS_NEAR[1] - INS_FAR[1] + 8), -1: (FALLEN[0] - 8 - (INS_FAR[0] - INS_NEAR[0]), INS_NEAR[1] - INS_FAR[1] + 8)}
#--- The seesaw: the trunk's picture lying level, its ends, its top row (where he stands) and the pin under its middle where it rests in
#--- the stump's notch; the stump's picture and the notch's bottom in it.
SEESAW = (640, 72)
SEESAW_ENDS = (14, 626)
SEESAW_CY, SEESAW_R0, SEESAW_R1 = 34, 24, 19
SEESAW_PIN = (320, 56)
SEESAW_RIM = 13
STUMP = (140, 184)
STUMP_PIN = (70, 18)
STUMP_SINK = 12
#--- The abatis: the heap behind his line (its picture; where in it the big trunk's far end goes in), the branch tips on the near half
#--- either side of the trunk, the pinning limbs (their picture and the trunk's middle in it).
HEAP = (1100, 390)
HEAP_TRUNK_X = 600
NEAR_TIPS = (500, 110)
PIN_LIMBS = (360, 400)
PIN_TRUNK_X = 180
DRAG = (300, 170)
#--- The hollow at the foot of the slope the big trunk rolls into (l12.py PIT, its lips' x): going away into the depth beyond the plane,
#--- drawn in the notch its dip makes in the plane's far edge (swale_far); where that picture stands, and the ground piece it is in.
PIT_LIPS = (18290, 18830)
PIT_FAR_AT, PIT_PIECE = (PIT_LIPS[0] - 40, 400), 11
#--- How far east the hollow's far end has gone, following the plane's slant into the depth as the trunk lying in it does.
PIT_SLANT = 150
#--- The biggest trunk, lying obliquely across the plane at its own slant (230 across for 110 up), its middle on his line, its near end
#--- in front of it and its far end behind: picture, chopped near end's middle and radius, far end's middle and radius; the box he and
#--- the ground meet (under its middle: lying in the hollow it spans the plane from near edge to far, sunk to its banks); the end disc;
#--- the skin and the two directions it wraps round in.
BIG = (410, 270)
BIG_SLANT = (230 / np.hypot(230, 110), -110 / np.hypot(230, 110))
BIG_LONG = 300
BIG_END, BIG_R, BIG_RF = (72, 198), 60, 52
BIG_FAR = (round(BIG_END[0] + BIG_LONG * BIG_SLANT[0], 1), round(BIG_END[1] + BIG_LONG * BIG_SLANT[1], 1))
BIG_MID = ((BIG_END[0] + BIG_FAR[0]) / 2, (BIG_END[1] + BIG_FAR[1]) / 2)
BIG_BOX = [round(BIG_MID[0]) - 58, round(BIG_MID[1]) + BIG_R - 116, 116, 116]
BIG_DISC = 2 * BIG_R + 4
BIG_SKIN = (512, 256)


def rolled_round(slant):
    """A body lying obliquely along slant, as the game's RolledSkin lays it: across it, then along it to its far end, as a body lying
    straight into the depth rounds (across x, then up its length). Straight up for the second made each round a skewed ellipse bulging
    over the near end, a hollow trough (L3's barrel 2026-12-11, the tala 2026-12-14: "wrong concavity")."""
    return [round(-slant[1], 3), round(slant[0], 3), round(slant[0], 3), round(slant[1], 3)]


def rolled_contour(near, far, r, rf, slant, belly=0.0):
    """Its contour, what stays still as it rolls: down both sides (bellied for a barrel) and round the far end as the skin's last ring lies."""
    n = np.array([-slant[1], slant[0]])
    near, far = np.array(near, float), np.array(far, float)
    arc = [r1(far + rf * (n * np.sin(a) + np.array(slant, float) * np.cos(a))) for a in np.linspace(-np.pi / 2, np.pi / 2, 17)]
    if not belly:
        return [r1(near - r * n)] + arc + [r1(near + r * n)]
    rad = lambda t: r + (rf - r) * t + belly * np.sin(np.pi * t)
    side = lambda s: [r1(near + (far - near) * t + s * rad(t) * n) for t in np.linspace(0, 1, 9)]
    return side(-1)[:-1] + arc + side(1)[::-1][1:]


BIG_ROUND = rolled_round(BIG_SLANT)


def r1s(points):
    return [r1(p) for p in points]


def _wob(rnd, pts, s=0.8):
    return [r1([x + rnd.normal(0, s), y + rnd.normal(0, s)]) for x, y in pts]


def _side(a, b, d):
    """A unit normal to a-b, scaled by d."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    n = np.array([-t[1], t[0]]) / max(1e-6, np.hypot(*t))
    return n * d


def sharpened(rnd, a, b, w, ops, wood):
    """A limb cut to a point with the machete: its bark grooved round, the point's two facets of pale wood, the tip dark where it split."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = (b - a) / max(1e-6, np.hypot(*(b - a)))
    cut = b - t * w * 2.2
    ops.append(op('tube', spine=r1s([a, (a + cut) / 2 + _side(a, cut, rnd.normal(0, 1.5)), cut]), width=[w, w * 0.9], style='groove', ribs=0.35, hi=0.8))
    n = _side(a, b, w * 0.5)
    wood.append(op('form', points=r1s([cut + n, b, cut - n * 0.2]), sharp=True, lo=0.05, hi=0.3, passes=2, width=1.0, angle=20))
    wood.append(op('form', points=r1s([cut - n * 0.2, b, cut - n]), sharp=True, lo=0.45, hi=0.8, passes=2, width=1.1, angle=150))


def branch(rnd, a, angle, length, w, depth, ops, wood, leaves, sharp=True):
    """A crown's limb going out from a and forking, its twigs; the ends cut to points (sharp) or broken, dead leaves left on the fine ones."""
    b = np.asarray(a, float) + length * np.array([np.cos(angle), np.sin(angle)])
    if depth == 0 or w < 2.2:
        if sharp and w >= 2.0:
            sharpened(rnd, a, b, max(2.4, w), ops, wood)
        else:
            ops.append(op('tube', spine=r1s([a, b]), width=[max(1.2, w), 0.9], ribs=0, hi=0.7))
            for _ in range(int(rnd.integers(1, 3))):
                p = np.asarray(a, float) + (b - np.asarray(a, float)) * rnd.uniform(0.4, 1.0)
                d = rnd.choice([-1, 1])
                leaf = r1s([p, p + [d * 5, -4], p + [d * 10, -2], p + [d * 6, 2]])
                leaves.append(op('form', points=leaf, along=[leaf[0], leaf[2]], lo=0.25, hi=0.85, passes=2, width=0.9))
        return
    mid = (np.asarray(a, float) + b) / 2 + _side(a, b, rnd.normal(0, length * 0.05))
    ops.append(op('tube', spine=r1s([a, mid, b]), width=[w, w * 0.72], style='groove', ribs=0.35, hi=0.8))
    for k in range(int(rnd.integers(2, 4))):
        branch(rnd, b, angle + rnd.uniform(-0.75, 0.75), length * rnd.uniform(0.5, 0.75), w * 0.65, depth - 1, ops, wood, leaves, sharp)


def trunk_side(rnd, x0, x1, cy, r0, r1_, butt='chop', crown='broken', stubs=2, vine=True, grass=False):
    """A felled trunk seen from the side, as trocha.py's felled(): its bark in fissures and checks shaded round, the core shadow along its
    underside; the butt chopped to a wedge or the crown end broken in splinters; stubs of limbs; a bejuco wound round it. Returns its
    bark, wood and leaf ops."""
    def rad(x):
        return r0 + (r1_ - r0) * (x - x0) / (x1 - x0)
    xs = np.linspace(x0, x1, 24)
    top = [[x, cy - rad(x)] for x in xs]
    bot = [[x, cy + rad(x)] for x in xs]
    bark, wood, leaves = [], [], []
    east = [[x1, cy - rad(x1)], [x1, cy + rad(x1)]]
    if butt == 'chop':
        ridge = [x0 - 20, cy - 2]
        west = r1s([[x0 - 4, cy + rad(x0) - 2], [x0 - 15, cy + 10], ridge, [x0 - 16, cy - 10], [x0 - 5, cy - rad(x0) + 3]])
    else:
        west = r1s([[x0 + rnd.uniform(-5, 5), cy + v * rad(x0)] for v in np.linspace(1, -1, 7)])
    if crown == 'broken':
        east = r1s([[x1 + rnd.uniform(-6, 6), cy + v * rad(x1)] for v in np.linspace(-1, 1, 7)])
    elif crown == 'face':
        #--- Chopped square across: the end seen a little from the side, an ellipse of end grain standing proud of the bark.
        east = r1s([[x1 + 0.42 * rad(x1) * np.sin(a), cy - rad(x1) * np.cos(a)] for a in np.linspace(0, np.pi, 9)])
    body = _wob(rnd, top) + east + _wob(rnd, bot[::-1]) + west
    spine = [[x0, cy], [(x0 + x1) / 2, cy + 1], [x1, cy]]
    bark.append(op('form', points=body, along=spine, lo=0.06, hi=0.6, rim=0.4, passes=3, width=2.0))
    for v in (-0.86, -0.68, -0.48, -0.26, -0.03, 0.2, 0.42, 0.62, 0.8, 0.92):
        y = [cy + v * rad(x) for x in xs]
        k0, k1 = int(rnd.integers(0, 3)), int(rnd.integers(21, 24))
        pts = [r1([x + rnd.normal(0, 1.2), yy + rnd.normal(0, 0.9)]) for x, yy in zip(xs[k0:k1], y[k0:k1])]
        bark.append(op('outline', points=pts, closed=False, width=round(0.8 + 0.6 * (v + 1) / 2, 2), weight=round(0.45 + 0.45 * (v + 1) / 2, 2)))
    for _ in range(int((x1 - x0) / 6)):
        x = rnd.uniform(x0 + 10, x1 - 8)
        v = rnd.uniform(-0.8, 0.85)
        y = cy + v * rad(x)
        bark.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(-2, 2), y + rnd.uniform(3, 8) * (1 - abs(v))]]), closed=False, width=0.8, weight=0.55))
    bark.append(op('hatch', region=r1s([[x, cy + 0.25 * rad(x)] for x in xs] + [[x, cy + 0.88 * rad(x)] for x in xs[::-1]]), along=spine, lo=0.25, hi=0.5, passes=1))
    bark.append(op('shadow', points=r1s([[x, cy - rad(x)] for x in xs] + [[x, cy - rad(x) + 12] for x in xs[::-1]]),
                   edge=r1s([[x, cy - rad(x) - 2] for x in xs]), reach=4, hi=0.25))
    for k in range(stubs):
        x = x0 + (x1 - x0) * (0.3 + 0.45 * k / max(1, stubs - 1)) + rnd.uniform(-20, 20)
        up = rnd.choice([-1, 1]) if k else -1
        a = [x, cy + up * rad(x) * 0.7]
        b = [x + rnd.uniform(-14, 14), cy + up * (rad(x) + rnd.uniform(12, 20))]
        bark.append(op('tube', spine=r1s([a, b]), width=[rad(x) * 0.45, rad(x) * 0.38], style='groove', ribs=0.3, hi=0.8, **({'cap2': 'fray'} if k % 2 else {})))
        wood.append(op('form', points=r1s(trocha._ring(b, rad(x) * 0.2, rnd, n=10)), lo=0.05, hi=0.3, passes=2, width=0.9))
    bark.append(op('port', at=r1([x0 + (x1 - x0) * 0.62, cy + rad(x0) * 0.35]), r=round(rad(x0) * 0.28, 1), ribbed=True))
    #--- Bark torn off along the top, the wood showing pale and grained.
    s0 = x0 + (x1 - x0) * rnd.uniform(0.35, 0.5)
    strip = r1s([[s0 + d, cy - rad(s0 + d) + e] for d, e in ((0, 3), (14, 1), (40, 2), (62, 1), (78, 4), (64, 8), (38, 10), (12, 7))])
    wood.append(op('form', points=strip, along=[strip[0], strip[4]], lo=0.15, hi=0.45, passes=2, width=1.3, fine=True))
    wood.append(op('shadow', points=strip, edge=strip[-4:], reach=4, hi=0.7))
    if butt == 'chop':
        wood.append(op('form', points=r1s([west[4], west[3], ridge, [x0 - 2, cy - 2]]), lo=0.05, hi=0.35, passes=2, width=1.2, angle=20, sharp=True))
        wood.append(op('form', points=r1s([ridge, west[1], west[0], [x0 - 2, cy - 2]]), lo=0.45, hi=0.8, passes=2, width=1.4, angle=150, sharp=True))
        for t in (0.3, 0.6):
            p = np.array(west[4]) + (np.array(ridge) - np.array(west[4])) * t
            wood.append(op('outline', points=r1s([p + [-3, -4], p + [2, 5]]), closed=False, width=1.0, weight=0.8))
    if crown == 'face':
        wood += end_face(rnd, (x1, cy), rad(x1))
    if crown == 'broken':
        for s in trocha._splinters(rnd, [[x1 + 2, cy - rad(x1) + 3], [x1 + 2, cy + rad(x1) - 3]], [1, 0.1], 6, (8, 18), 4):
            wood.append(op('form', points=s, lo=0.08, hi=0.55, passes=2, width=1.0, angle=0, sharp=True))
    if vine:
        a = x0 + (x1 - x0) * rnd.uniform(0.15, 0.3)
        v = r1s([[a - 16, cy + rad(a) + 3], [a - 5, cy + 0.2 * rad(a)], [a + 6, cy - 0.7 * rad(a)], [a + 15, cy - rad(a) - 1]])
        bark.append(op('outline', points=v, closed=False, width=2.0, weight=1.0, shade=0.7))
        for (ax, ay), (bx, by) in zip(v[:-1], v[1:]):
            mx, my = (ax + bx) / 2, (ay + by) / 2
            d = rnd.choice([-1, 1])
            leaf = r1s([[mx, my], [mx + d * 5, my - 5], [mx + d * 11, my - 4], [mx + d * 7, my + 1]])
            leaves.append(op('form', points=leaf, along=[leaf[0], leaf[2]], lo=0.2, hi=0.8, passes=2, width=1.0))
    if grass:
        bark.append(op('grass', line=r1s([[x0 - 10, cy + rad(x0) + 6], [x1 + 10, cy + rad(x1) + 6]]), spacing=[12, 30], clump=[2, 5], height=[7, 16], lean=0.35))
    return bark, wood, leaves


def end_face(rnd, c, r):
    """A trunk's chopped end seen a little from the side: an ellipse of pale end grain, its rings round a pith off the middle, the axe's
    last bite across it in shade, checks run out from the pith."""
    cx, cy = c
    k = 0.42
    ring = lambda q, rr: [[q[0] + k * rr * np.cos(a), q[1] + rr * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 21)[:-1]]
    ops = [op('form', points=r1s(ring(c, r - 1)), lo=0.04, hi=0.3, passes=2, width=1.3, angle=12, fine=True)]
    pith = (cx + k * r * 0.15, cy - r * 0.12)
    for j, f in enumerate((0.25, 0.45, 0.65, 0.85)):
        ops.append(op('outline', points=r1s(ring((pith[0] + (cx - pith[0]) * f, pith[1] + (cy - pith[1]) * f), r * f)), closed=True, width=0.6,
                      weight=0.4 + 0.05 * j))
    ops.append(op('hatch', region=r1s([[cx - k * r, cy + r * 0.1], [cx + k * r, cy + r * 0.35], [cx + k * r * 0.6, cy + r * 0.8], [cx - k * r * 0.5, cy + r * 0.9]]),
                  angle=150, lo=0.3, hi=0.55, passes=2, spacing=2.2))
    for a in (0.5, 2.6, 4.4):
        a += rnd.uniform(-0.3, 0.3)
        ops.append(op('outline', points=r1s([[pith[0] + k * r * t * np.cos(a), pith[1] + r * t * np.sin(a)] for t in (0.1, 0.5, 0.9)]), closed=False, width=1.0,
                      weight=0.9))
    return ops


def moved(ops, about, turn, shift=(0.0, 0.0)):
    """Ops turned by `turn` radians about a point and shifted: a trunk laid at a slant in a heap."""
    c, s = np.cos(turn), np.sin(turn)
    ax, ay = about

    def f(p):
        x, y = p[0] - ax, p[1] - ay
        return [round(ax + x * c - y * s + shift[0], 1), round(ay + x * s + y * c + shift[1], 1)]
    out = []
    for o in ops:
        o = dict(o)
        for key in ('Spine', 'Points', 'Line', 'Region', 'Path', 'Along', 'Edge'):
            if key in o:
                o[key] = [f(p) for p in o[key]]
        for key in ('At', 'Start'):
            if key in o:
                o[key] = f(o[key])
        if 'Angle' in o and o['Op'] in ('form', 'hatch'):
            o['Angle'] = round(o['Angle'] + np.degrees(turn), 1)
        out.append(o)
    return out


#--- The telegraph ---------------------------------------------------------------------------------------------------------------------

def telepole(seed):
    """A pole of the military telegraph standing on the plane: a weathered round trunk, checked and knotted, tarred dark at its foot; a
    squared crossarm going into the depth at the plane's slant, an iron brace under it bolted to a ribbed socket; two glass insulators on
    wooden pins; the sentry's tin plate with its number punched; its foot in a mound of earth with grass and stones, its shadow east."""
    rnd = np.random.default_rng(seed)
    W, H = POLE
    fx, fy = POLE_FOOT
    top = 12
    #--- The crossarm's middle on the pole; its near end down to the west, its far end up to the east: the plane's slant.
    cy = 46
    near, far = np.array([fx - 46, cy + 22], float), np.array([fx + 46, cy - 22], float)

    def px(y):
        return fx - 1.5 * (fy - y) / (fy - top)

    def pw(y):
        return 8.5 - 2.5 * (fy - y) / (fy - top)

    ys = np.linspace(top, fy, 16)
    wood, iron, glass = [], [], []
    #--- Its shadow and the mound first, then the pole over them.
    wood.append(op('scribble', region=r1s([[fx - 6, fy - 4], [fx + 46, fy - 2], [W - 4, fy + 6], [fx + 20, fy + 10], [fx - 10, fy + 6]]), density=0.7))
    wood.append(op('form', points=r1s([[fx - 34, fy + 6], [fx - 20, fy - 6], [fx, fy - 10], [fx + 22, fy - 6], [fx + 38, fy + 6], [fx, fy + 10]]),
                   lo=0.15, hi=0.6, passes=2, width=1.0, angle=10))
    for _ in range(5):
        wood.append(op('pebble', at=r1([fx + rnd.uniform(-30, 32), fy + rnd.uniform(-2, 6)]), r=round(rnd.uniform(1.6, 3.2), 1)))
    #--- The far half of the crossarm behind the pole.
    arm = lambda a, b, h: r1s([a, b, b + [0, h], a + [0, h]])
    wood.append(op('form', points=arm(np.array([fx + 2, cy - 1]), far, 7), sharp=True, lo=0.25, hi=0.7, passes=2, width=1.2, angle=26))
    wood.append(op('form', points=r1s([far, far + [4, -2], far + [4, 5], far + [0, 7]]), sharp=True, lo=0.5, hi=0.85, passes=2, width=1.0))
    body = r1s([[px(y) - pw(y), y] for y in ys] + [[px(y) + pw(y), y] for y in ys[::-1]])
    wood.append(op('form', points=body, along=r1s([[px(y), y] for y in ys]), lo=0.08, hi=0.65, rim=0.4, passes=3, width=1.8))
    #--- Checks down the grain, closer at the sides; knots.
    for u in (-0.75, -0.45, -0.15, 0.2, 0.5, 0.8):
        y0, y1 = rnd.uniform(top + 10, fy - 140), rnd.uniform(fy - 120, fy - 30)
        pts = [r1([px(y) + u * pw(y) + rnd.normal(0, 0.5), y]) for y in np.linspace(y0, y1, 8)]
        wood.append(op('outline', points=pts, closed=False, width=round(0.7 + 0.5 * (u + 1) / 2, 2), weight=round(0.4 + 0.4 * (u + 1) / 2, 2)))
    for y in (rnd.uniform(110, 160), rnd.uniform(250, 300)):
        x = px(y) + rnd.uniform(-3, 2)
        wood.append(op('form', points=r1s(trocha._ring((x, y), 3.2, rnd, n=10)), lo=0.55, hi=0.95, width=0.9))
        wood.append(op('outline', points=r1s([[x + 5 * np.cos(a), y + 7 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 13)[:-1]]), closed=True, width=0.7,
                       weight=0.5))
    #--- Tar up from the foot, dark, running off in drips.
    tar = r1s([[px(y) - pw(y) - 0.5, y] for y in np.linspace(fy - 46, fy, 5)] + [[px(y) + pw(y) + 0.5, y] for y in np.linspace(fy, fy - 46, 5)])
    wood.append(op('hatch', region=tar, angle=8, lo=0.6, hi=0.9, passes=3, spacing=1.8))
    for _ in range(4):
        x = fx + rnd.uniform(-6, 6)
        wood.append(op('outline', points=r1s([[x, fy - 46], [x + rnd.normal(0, 0.5), fy - 46 - rnd.uniform(6, 16)]]), closed=False, width=1.4, weight=0.9))
    #--- The top cut on a slant, its end grain.
    wood.append(op('form', points=r1s([[px(top) - pw(top), top + 3], [px(top) + pw(top), top - 2], [px(top) + pw(top), top + 3], [px(top) - pw(top), top + 7]]),
                   sharp=True, lo=0.05, hi=0.3, passes=2, width=1.2))
    #--- The near half of the crossarm in front of the pole: its top face lit, its side in shade; the bolt through the pole.
    wood.append(op('form', points=arm(near, np.array([fx - 2, cy + 1]), 8), sharp=True, lo=0.15, hi=0.55, passes=2, width=1.4, angle=26))
    wood.append(op('form', points=r1s([near + [0, 0], near + [-5, 3], near + [-5, 11], near + [0, 8]]), sharp=True, lo=0.45, hi=0.85, passes=2, width=1.2))
    wood.append(op('shadow', points=r1s([near + [0, 8], [fx, cy + 9], [fx + 8, cy + 30], near + [8, 28]]), edge=r1s([near + [0, 9], [fx, cy + 9]]), reach=10, hi=0.7))
    for t in (0.25, 0.75):
        p = near + (np.array([fx, cy]) - near) * t
        wood.append(op('outline', points=r1s([p + [0, 1], p + [-2, 7]]), closed=False, width=0.7, weight=0.5))
    #--- The iron: a flat brace from the pole to the crossarm's near half, bolted at a ribbed socket; the tin plate; the pins' collars.
    iron.append(op('tube', spine=r1s([[px(cy + 56), cy + 56], near + [16, 10]]), width=3.2, ribs=0, hi=0.6))
    iron.append(op('port', at=r1([px(cy + 58), cy + 58]), r=4.5, ribbed=True))
    iron.append(op('ball', at=r1([px(cy) - 1, cy + 3]), r=2.4))
    py = 214
    plate = r1s([[px(py) - 6, py], [px(py) + 6, py - 1], [px(py) + 6, py + 15], [px(py) - 6, py + 16]])
    iron.append(op('form', points=plate, sharp=True, lo=0.1, hi=0.5, passes=2, width=1.2, angle=80))
    iron.append(op('shadow', points=r1s([[px(py) - 6, py + 16], [px(py) + 6, py + 15], [px(py) + 8, py + 21], [px(py) - 4, py + 22]]),
                   edge=r1s([[px(py) - 6, py + 17], [px(py) + 6, py + 16]]), reach=5, hi=0.6))
    for k, (dx, dy) in enumerate(((-3, 4), (0, 4), (3, 4), (-2, 9), (2, 9))):
        iron.append(op('dot', at=r1([px(py) + dx, py + dy]), r=0.8))
    for (ix, iy) in (INS_NEAR, INS_FAR):
        iron.append(op('tube', spine=[[ix, iy + 22], [ix, iy + 9]], width=3.0, ribs=0, hi=0.8))
    #--- The glass insulators: bells of green glass, the light caught on their shoulder, the tie groove round them, dark inside the skirt.
    for (ix, iy) in (INS_FAR, INS_NEAR):
        bell = r1s([[ix - 6, iy + 13], [ix - 6, iy + 6], [ix - 4, iy + 1], [ix, iy - 1], [ix + 4, iy + 1], [ix + 6, iy + 6], [ix + 6, iy + 13]])
        glass.append(op('form', points=bell, lo=0.2, hi=0.75, passes=2, width=1.2, angle=95))
        glass.append(op('outline', points=r1s([[ix - 6, iy + 6], [ix, iy + 7], [ix + 6, iy + 6]]), closed=False, width=1.0, weight=0.9))
        glass.append(op('form', points=r1s([[ix - 6, iy + 13], [ix + 6, iy + 13], [ix + 4, iy + 15], [ix - 4, iy + 15]]), sharp=True, lo=0.8, hi=1.0, passes=3,
                        width=0.8))
        glass.append(op('outline', points=r1s([[ix - 3, iy + 2], [ix - 4, iy + 6]]), closed=False, width=0.6, weight=0.25))
    grass = [op('grass', line=r1s([[fx - 36, fy + 6], [fx, fy + 9], [fx + 40, fy + 6]]), spacing=[6, 14], clump=[3, 7], height=[8, 20], lean=0.3)]
    return [card(W, H, seed, 'snag', wood), card(W, H, seed + 1, 'gris', iron), card(W, H, seed + 2, 'turquesa', glass),
            card(W, H, seed + 3, 'moss', grass)]


def _catenary(a, b, sag, n=24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return [r1(a + (b - a) * t + [0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n)]


def telewire(seed):
    """One span of the line: two iron wires sagging from the near insulators to the next pole's, the far one up the slant behind it; each
    tied round its glass with a twist at both ends."""
    W, H = WIRE
    off = np.array(INS_FAR, float) - np.array(INS_NEAR, float)
    a = np.array(WIRE_NEAR, float)
    ops = []
    for d, w in ((off, 1.0), (np.zeros(2), 1.3)):
        p, q = a + d, a + d + [SPAN, 0]
        ops.append(op('outline', points=_catenary(p, q, SAG), closed=False, width=w, weight=0.95, shade=0.3))
        for e in (p, q):
            ops.append(op('outline', points=r1s([e + [-3, 1], e + [0, -1], e + [3, 1]]), closed=False, width=0.8, weight=0.9))
    return [dict(card(W, H, seed, 'gris', ops), Joins='x')]


def _fallen_ops(rnd, s):
    """The two wires of a span cut at one end (s = 1: tied at the west, cut at the east; -1 the other way): each drops from its insulator
    in a long curve to the ground and lies along it toward the cut, wandering a little into the depth, the slack in flat coils, the cut
    end curled; the stub left on the cut pole's glass bent down; their shadows on the earth."""
    off = np.array(INS_FAR, float) - np.array(INS_NEAR, float)
    a = np.array(FALLEN_TIE[s], float)
    ops = []
    for d, w in ((off, 1.0), (np.zeros(2), 1.3)):
        p = a + d
        g = p[1] + FALL
        drop = r1s([p + [s * u, v] for u, v in ((0, 0), (5, 50), (16, 150), (36, 240), (62, FALL - 14), (96, FALL - 1))])
        run = []
        u, dy = 96.0, 0.0
        while u < SPAN - 50:
            dy = float(np.clip(dy + rnd.normal(0, 2.2), -7, 3))
            if rnd.random() < 0.22:
                r = rnd.uniform(9, 16)
                c = u + r
                run += [r1([p[0] + s * (c - r * np.cos(t)), g + dy - 0.32 * r * np.sin(t) - 0.32 * r]) for t in np.linspace(0.3, 2 * np.pi + 0.2, 11)]
                u = c + r * 0.8
            else:
                u += rnd.uniform(26, 48)
                run.append(r1([p[0] + s * u, g + dy]))
        run += r1s([[p[0] + s * u, g + v] for u, v in ((SPAN - 30, -1), (SPAN - 18, -5), (SPAN - 14, -10), (SPAN - 20, -12), (SPAN - 24, -8))])
        ops.append(op('outline', points=drop + run, closed=False, width=w, weight=0.95, shade=0.3))
        ops.append(op('outline', points=r1s([p + [-3, 1], p + [0, -1], p + [3, 1]]), closed=False, width=0.8, weight=0.9))
        lo, hi = sorted((p[0] + s * 90, p[0] + s * (SPAN - 10)))
        ops.append(op('shadow', points=r1s([[lo, g], [hi, g], [hi, g + 6], [lo, g + 6]]), edge=r1s([[lo, g + 1], [hi, g + 1]]), reach=4, hi=0.35))
        e = p + [s * SPAN, 0]
        ops.append(op('outline', points=r1s([e + [s * 3, 1], e, e + [-s * 4, 8], e + [-s * 2, 20], e + [s * 3, 26]]), closed=False, width=w, weight=0.9))
    return ops


def fallen(seed, s=1):
    W, H = FALLEN
    return [card(W, H, seed, 'gris', _fallen_ops(np.random.default_rng(seed), s))]


def seesaw_log(seed):
    """The felled trunk lying across the stump's notch, the seesaw: chopped butt west, crown end broken east, stubs of limbs, torn bark,
    a bejuco. No cast shadow: the game turns it."""
    rnd = np.random.default_rng(seed)
    W, H = SEESAW
    bark, wood, leaves = trunk_side(rnd, SEESAW_ENDS[0] + 18, SEESAW_ENDS[1], SEESAW_CY, SEESAW_R0, SEESAW_R1, stubs=3)
    #--- The stubs only on its top and its far side: anything down its foot would stand in the stump's notch.
    return [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood), card(W, H, seed + 2, 'leafdark', leaves)]


def seesaw_stump(seed):
    """The chest-high stump the trunk rests on: chopped high and notched on top in a V by the axe (two faces, bites across them, rings on
    the faces), bark fissured down it shaded round, roots flaring into the earth (one a ribbed conduit), its shadow east, grass."""
    rnd = np.random.default_rng(seed)
    W, H = STUMP
    nx, ny = STUMP_PIN
    foot = H - STUMP_SINK
    r_top, r_foot = 27, 34
    ys = np.linspace(ny - 4, foot - 14, 10)
    rx = lambda y: r_top + (r_foot - r_top) * ((y - ys[0]) / (ys[-1] - ys[0])) ** 2
    west = [[nx - rx(y) + rnd.normal(0, 0.7), y] for y in ys]
    east = [[nx + rx(y) + rnd.normal(0, 0.7), y] for y in ys[::-1]]
    flare = r1s([[nx - r_foot - 8, foot - 6], [nx - r_foot - 26, foot + 3], [nx - r_foot - 4, foot + 4], [nx, foot + 6], [nx + r_foot + 8, foot + 4],
                 [nx + r_foot + 30, foot + 3], [nx + r_foot + 10, foot - 6]])
    notch = r1s([[nx + r_top - 1, ny - 13], [nx + 10, ny - 9], [nx, ny + 1], [nx - 11, ny - 8], [nx - r_top + 1, ny - 12]])
    body = r1s(west) + flare + r1s(east) + notch
    bark = [op('scribble', region=r1s([[nx, foot - 4], [nx + r_foot + 44, foot - 6], [W - 2, foot + 4], [W - 6, H - 1], [nx - r_foot, H - 1],
                                       [nx - r_foot - 20, foot + 2]]), density=0.7),
            op('shadow', points=r1s([[nx - r_foot - 22, foot - 2], [W - 4, foot - 2], [W - 4, H - 1], [nx - r_foot - 22, H - 1]]),
               edge=r1s([[nx - r_foot - 22, foot + 1], [W - 4, foot + 1]]), reach=10, hi=0.85)]
    for sx, ex, ey, w in ((-0.9, -1.7, 2, 10), (0.95, 1.9, 3, 11), (0.35, 1.1, 8, 8)):
        bark.append(op('tube', spine=r1s([[nx + sx * r_foot, foot - 8], [nx + (sx + ex) / 2 * r_foot, foot - 1], [nx + ex * r_foot, foot + ey]]), width=[w, 3],
                       style='groove', ribs=0.4, hi=0.85))
    bark.append(op('tube', spine=r1s([[nx - 0.4 * r_foot, foot - 4], [nx - 1.1 * r_foot, foot + 6], [nx - 1.4 * r_foot, foot + 10]]), width=[8, 5], ribs=0.3,
                   style='rib', cap2='socket'))
    bark.append(op('form', points=body, angle=95, lo=0.06, hi=0.75, rim=0.4, passes=3, width=2.0))
    for u in (-0.9, -0.7, -0.45, -0.2, 0.05, 0.3, 0.55, 0.75, 0.9):
        pts = [r1([nx + u * rx(y) + rnd.normal(0, 0.9), y]) for y in np.linspace(ny + 2 + abs(u) * 4, foot - 10, 9)]
        bark.append(op('outline', points=pts, closed=False, width=round(0.9 + 0.7 * (u + 1) / 2, 2), weight=round(0.45 + 0.5 * (u + 1) / 2, 2)))
    for _ in range(40):
        u = rnd.uniform(-0.85, 0.85)
        y = rnd.uniform(ny + 8, foot - 14)
        x = nx + u * rx(y)
        bark.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(3, 7) * (1 - abs(u)), y + rnd.uniform(-1, 1)]]), closed=False, width=0.8, weight=0.55))
    bark.append(op('hatch', region=r1s([[nx + 0.3 * rx(ys[0]), ny - 2], [nx + rx(ys[0]), ny - 10], [nx + r_foot + 2, foot - 16], [nx + 0.35 * r_foot, foot - 14]]),
                   angle=95, lo=0.35, hi=0.7, passes=2))
    bark.append(op('grass', line=r1s([[nx - r_foot - 30, foot + 2], [nx, foot + 6], [nx + r_foot + 36, foot + 2]]), spacing=[8, 20], clump=[3, 7], height=[8, 18],
                   lean=0.3))
    #--- The notch's two faces of pale wood, the west one lit, the east one in shade, the axe's bites across them, the rings.
    wood = [op('form', points=r1s([notch[3], notch[4], [nx - r_top + 4, ny - 4], [nx - 2, ny + 4], notch[2]]), lo=0.05, hi=0.3, passes=2, width=1.2, angle=30,
               sharp=True),
            op('form', points=r1s([notch[0], notch[1], notch[2], [nx + 2, ny + 4], [nx + r_top - 4, ny - 5]]), lo=0.45, hi=0.8, passes=2, width=1.3, angle=150,
               sharp=True)]
    for side in (-1, 1):
        for t in (0.3, 0.55, 0.8):
            p = np.array([nx + side * r_top * t, ny - 1 - 11 * t])
            wood.append(op('outline', points=r1s([p + [-2 * side, -3], p + [2 * side, 3]]), closed=False, width=0.9, weight=0.8))
        for s in (7, 13, 19):
            wood.append(op('outline', points=r1s([[nx + side * s, ny - 0.45 * s - 2], [nx + side * (s + 3), ny - 0.45 * s + 1]]), closed=False, width=0.6, weight=0.45))
    for s in trocha._splinters(rnd, [[nx + 8, ny - 9], [nx + r_top - 2, ny - 13]], [0.2, -1], 3, (6, 12), 3):
        wood.append(op('form', points=s, lo=0.1, hi=0.6, passes=2, width=1.0, angle=80, sharp=True))
    return [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood)]


#--- The abatis -----------------------------------------------------------------------------------------------------------------------

def heap(seed):
    """The tala: felled trees heaped across the far strip behind his line, crowns out to the west with every limb cut to a point, butts
    chopped to the east; dark inside where they cross, dead leaves still on the fine twigs, bejucos through it, its shadow on the earth,
    grass at its foot. Highest at HEAP_TRUNK_X, where the biggest trunk goes in."""
    rnd = np.random.default_rng(seed)
    W, H = HEAP
    base = H - 14
    bark, wood, leaves, dark = [], [], [], []
    dark.append(op('scribble', region=r1s([[40, base - 20], [260, base - 150], [HEAP_TRUNK_X, base - 250], [900, base - 120], [W - 40, base - 10], [W - 10, base + 8],
                                           [20, base + 8]]), density=0.9))
    dark.append(op('shadow', points=r1s([[0, base - 4], [W, base - 4], [W, H], [0, H]]), edge=r1s([[0, base - 2], [W, base - 2]]), reach=12, hi=0.8))
    #--- The trees, back to front and bottom to top: each a trunk lying along, its crown going out west in sharpened limbs.
    trees = [(base - 22, 300, 930, 22, 16), (base - 84, 380, 1000, 20, 15), (base - 30, 540, 1070, 27, 19), (base - 140, 420, 860, 17, 13),
             (base - 120, 640, 980, 15, 12), (base - 200, 520, 760, 13, 10)]
    for k, (cy, x0, x1, r0, r1_) in enumerate(trees):
        cy += rnd.uniform(-6, 6)
        for _ in range(int(rnd.integers(5, 8))):
            a = [x0 + rnd.uniform(0, 30), cy + rnd.uniform(-r1_, r1_) * 0.6]
            ang = np.pi + rnd.uniform(-0.75, 0.75)
            branch(rnd, a, ang, rnd.uniform(70, 140), r1_ * 0.6, 2, bark, wood, leaves)
        b, w, l = trunk_side(rnd, x0, x1, cy, r1_, r0, butt='broken', crown='face', stubs=2, vine=(k % 2 == 0))
        #--- Laid butt east, each at its own slant, so they cross rather than stack.
        turn = np.radians(rnd.uniform(-7, 7)) if k else np.radians(rnd.uniform(-2, 2))
        bark += moved(b, (x0, cy), turn)
        wood += moved(w, (x0, cy), turn)
        leaves += moved(l, (x0, cy), turn)
    #--- Bejucos thrown over it.
    for _ in range(4):
        y = rnd.uniform(base - 230, base - 60)
        x0 = rnd.uniform(60, 400)
        bark.append(op('outline', points=r1s([[x0, y], [x0 + 150, y - rnd.uniform(-30, 30)], [x0 + 320, y + rnd.uniform(-20, 40)], [x0 + 470, y + rnd.uniform(-10, 30)]]),
                       closed=False, width=1.6, weight=0.9))
    bark.append(op('grass', line=r1s([[0, base + 6], [W, base + 6]]), spacing=[10, 26], clump=[3, 7], height=[8, 22], lean=0.3))
    return [card(W, H, seed, 'leafdark', dark), card(W, H, seed + 1, 'snag', bark), card(W, H, seed + 2, 'beige', wood),
            card(W, H, seed + 3, 'olive', leaves)]


def near_tips(seed, flip=False):
    """Limbs of the heap reaching out over the near half low along the ground, cut to points toward the west; their shadows."""
    rnd = np.random.default_rng(seed)
    W, H = NEAR_TIPS
    base = H - 8
    bark, wood, leaves = [], [], []
    bark.append(op('scribble', region=r1s([[0, base - 6], [W, base - 10], [W, base + 4], [0, base + 4]]), density=0.6))
    for k in range(7):
        a = [W - rnd.uniform(0, 40) - k * 20, base - rnd.uniform(14, 46)]
        branch(rnd, a, np.pi + rnd.uniform(-0.25, 0.2), rnd.uniform(140, 260), rnd.uniform(6, 10), 2, bark, wood, leaves)
    bark.append(op('grass', line=r1s([[0, base + 2], [W, base + 2]]), spacing=[10, 24], clump=[3, 7], height=[6, 16], lean=0.3))
    cards = [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood), card(W, H, seed + 2, 'olive', leaves)]
    if flip:
        import canada2
        cards = [canada2.mirror(c) for c in cards]
    return cards


def pin_limbs(seed):
    """What pins the biggest trunk: two crooked limbs crossed over it in an X, staked into the earth on its west side, lashed where they
    cross with bejuco (the lashing at the west limb's foot is what the machete cuts); marabú thrown over them, its thorns; the stakes'
    points; their shadows."""
    rnd = np.random.default_rng(seed)
    W, H = PIN_LIMBS
    base = H - 8
    tx = PIN_TRUNK_X
    bark, wood, leaves, thorn = [], [], [], []
    thorn.append(op('scribble', region=r1s([[tx - 140, base - 160], [tx - 40, base - 330], [tx + 120, base - 300], [tx + 160, base - 140], [tx + 40, base - 120]]),
                     density=0.8))
    for _ in range(26):
        a = np.array([tx + rnd.uniform(-150, 150), base - rnd.uniform(130, 360)])
        b = a + [rnd.uniform(-90, 90), rnd.uniform(-60, 60)]
        thorn.append(op('tube', spine=r1s([a, (a + b) / 2 + [rnd.uniform(-12, 12), 0], b]), width=[4, 1.6], ribs=0, hi=0.7))
        for t in np.linspace(0.2, 0.9, 4):
            p = a * (1 - t) + b * t
            s = rnd.choice([-1, 1])
            thorn.append(op('outline', points=r1s([p, p + [s * 6, -4]]), closed=False, width=0.9))
    #--- The two limbs: from stakes in the earth west of the trunk up across it into the heap.
    limbs = [([tx - 120, base + 2], [tx - 20, base - 160], [tx + 140, base - 330]), ([tx + 70, base + 2], [tx + 10, base - 170], [tx - 130, base - 320])]
    for (a, m, b) in limbs:
        bark.append(op('tube', spine=r1s([a, m, b]), width=[22, 13], style='groove', ribs=0.35, hi=0.8))
        for _ in range(3):
            t = rnd.uniform(0.3, 0.9)
            p = np.array(m) * (1 - abs(t - 0.5)) + np.array(b if t > 0.5 else a) * abs(t - 0.5)
            sharpened(rnd, p, p + [rnd.uniform(-70, -30), rnd.uniform(-40, 20)], 5, bark, wood)
    #--- The lashing where they cross, and the cut point: bejuco wound at the west limb's foot to a stake driven beside it.
    cross = np.array([tx - 6, base - 166])
    for k in range(6):
        y = k * 3
        bark.append(op('outline', points=r1s([cross + [-14, -6 + y], cross + [0, -10 + y], cross + [14, -4 + y]]), closed=False, width=1.6, weight=1.0))
    stake = np.array([tx - 140, base + 2])
    sharpened(rnd, stake, stake + [-6, -110], 7, bark, wood)
    knot = np.array([tx - 128, base - 70])
    for k in range(7):
        y = k * 3.4
        bark.append(op('outline', points=r1s([knot + [-16, -10 + y], knot + [0, -14 + y], knot + [18, -8 + y]]), closed=False, width=1.8, weight=1.0))
    bark.append(op('outline', points=r1s([knot + [18, 0], knot + [40, 30], knot + [30, 64]]), closed=False, width=1.4, weight=0.9))
    for k in range(10):
        p = knot + [rnd.uniform(-14, 18), rnd.uniform(-12, 14)]
        d = rnd.choice([-1, 1])
        leaf = r1s([p, p + [d * 5, -4], p + [d * 10, -2], p + [d * 6, 2]])
        leaves.append(op('form', points=leaf, along=[leaf[0], leaf[2]], lo=0.2, hi=0.8, passes=2, width=1.0))
    bark.append(op('shadow', points=r1s([[tx - 150, base - 4], [tx + 120, base - 4], [tx + 120, base + 6], [tx - 150, base + 6]]),
                   edge=r1s([[tx - 150, base - 2], [tx + 120, base - 2]]), reach=6, hi=0.6))
    bark.append(op('grass', line=r1s([[tx - 170, base + 3], [tx - 60, base + 4]]), spacing=[8, 20], clump=[3, 6], height=[8, 18], lean=0.3))
    return [card(W, H, seed, 'leafdark', thorn), card(W, H, seed + 1, 'snag', bark), card(W, H, seed + 2, 'beige', wood), card(W, H, seed + 3, 'leaf', leaves)]


def drag_crown(seed):
    """A felled tree's crown lying on the far half across the column's way, its limbs cut to points west, a rope round its butt for the
    zapadores to haul it by; its shadow."""
    rnd = np.random.default_rng(seed)
    W, H = DRAG
    base = H - 10
    bark, wood, leaves = [], [], []
    bark.append(op('scribble', region=r1s([[20, base - 10], [W - 30, base - 30], [W - 10, base + 6], [10, base + 6]]), density=0.6))
    cy = base - 26
    b, w, l = trunk_side(rnd, 150, W - 30, cy, 15, 18, butt='broken', crown='face', stubs=1, vine=False)
    for _ in range(6):
        a = [150 + rnd.uniform(0, 20), cy + rnd.uniform(-10, 10)]
        branch(rnd, a, np.pi + rnd.uniform(-0.9, 0.6), rnd.uniform(60, 120), 8, 2, bark, wood, leaves)
    bark += b
    wood += w
    leaves += l
    for k in range(4):
        bark.append(op('outline', points=r1s([[W - 70 + k * 3, cy - 19], [W - 64 + k * 3, cy], [W - 70 + k * 3, cy + 19]]), closed=False, width=1.5, weight=1.0))
    bark.append(op('outline', points=r1s([[W - 62, cy + 18], [W - 40, cy + 30], [W - 8, cy + 26]]), closed=False, width=1.6, weight=1.0))
    bark.append(op('grass', line=r1s([[0, base + 3], [W, base + 3]]), spacing=[10, 24], clump=[3, 6], height=[6, 14], lean=0.3))
    return [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood), card(W, H, seed + 2, 'olive', leaves)]


def swale_far(seed):
    """The hollow the big trunk rests in going away beyond the plane, in the notch its dip makes in the plane's far edge: its round worn
    banks shallowing into the ground beyond as an arroyo's do, drawn in strokes that follow its sections across it, heavier on the west
    bank in shade; gullies and stones down it, tufts along its lips and crowding the ground's edge over it, so no straight line closes
    it. On the tread's own papers, so it goes on from the face in front with no line between them."""
    rnd = np.random.default_rng(seed)
    wl, el = PIT_LIPS
    whole = trocha.notch(PIT_PIECE)
    edge = [(x, y) for x, y in whole if wl - 2 <= x <= el + 2]
    ex, ey = np.array([q[0] for q in edge]), np.array([q[1] for q in edge])
    wx, wy = np.array([q[0] for q in whole]), np.array([q[1] for q in whole])
    ya, yb = float(np.interp(wl, ex, ey)), float(np.interp(el, ex, ey))

    def chord(x):
        return ya + (yb - ya) * (x - wl) / (el - wl)
    floor = float(ey.max())
    bed = ex[ey > floor - 6]
    bw, be = float(bed.min()), float(bed.max())
    cx = (bw + be) / 2
    ox, oy = PIT_FAR_AT
    W, H = round(el - wl) + 80 + PIT_SLANT, round(floor) + 8 - oy

    def at(x, y):
        return r1([x - ox, y - oy])

    #--- The ground's edge a section stands under: across the hollow, the line between its lips; past the east lip, the plane's far edge,
    #--- which hides what goes on behind it.
    def rim(x):
        return chord(x) if x <= el else float(np.interp(x, wx, wy))

    #--- A section further off at depth s (1 at the plane's far edge, 0 where the hollow has gone into the ground): a little narrower
    #--- about the bed's middle, much shallower, and further east along the plane's slant, the way the trunk lying in it goes.
    def section(s, xs):
        out = []
        for x in xs:
            xx = cx + (x - cx) * (0.78 + 0.22 * s) + PIT_SLANT * (1 - s)
            out.append((xx, rim(xx) + (float(np.interp(x, ex, ey)) - chord(x)) * s))
        return out
    below = [(x, y + 5) for x, y in reversed(edge)]
    top = [(x, chord(x) + rnd.uniform(-1.5, 1.5)) for x in np.linspace(wl, el, 24)]
    region = [at(*q) for q in top + below]
    ops = [op('fill', points=region), op('hatch', region=region, angle=4, spacing=3.2, lo=0.1, hi=0.5, passes=2, length=[10, 30])]
    #--- The sections, closer together going away as the ground's own receding is: each a run of broken strokes, the west bank's
    #--- the heaviest and most, the bed's few and short, the lit east bank's light and gapped.
    xs = np.linspace(wl, el, 90)
    for i in range(1, 34):
        s = (1 - i / 34) ** 1.7
        sec = section(s, xs)
        for a, b, keep, w, wt in ((wl, bw, 0.95, 1.0, 0.95), (bw, be, 0.3, 0.7, 0.7), (be, el, 0.45, 0.7, 0.6)):
            part = [q for x, q in zip(xs, sec) if a - 1 <= x <= b + 1]
            j = 0
            while j < len(part) - 2:
                n = int(rnd.integers(3, 9))
                if rnd.random() < keep and len(part[j:j + n]) > 1:
                    ops.append(op('outline', points=[at(q[0], q[1] + rnd.normal(0, 0.4)) for q in part[j:j + n]], width=round(w * (0.6 + 0.4 * s), 2),
                                  weight=wt, pieces=[200, 300], retrace=0.0))
                j += n + int(rnd.integers(1, 4))
    #--- Gullies the rain cut down the banks, the near ones longer: from the lip down toward the bed, across the sections.
    for side, (a, b) in (('w', (wl, bw)), ('e', (be, el))):
        for _ in range(7):
            s = rnd.uniform(0.25, 1.0) ** 0.7
            x = rnd.uniform(a + 20, b - 20)
            y0 = section(s, [x])[0]
            y1 = section(s * 0.85, [x])[0]
            down = (bw + 10) if side == 'w' else (be - 10)
            pts = [section(s - 0.12 * t * s, [x + (down - x) * t * 0.7])[0] for t in np.linspace(0, 1, 5)]
            ops.append(op('outline', points=[at(q[0] + rnd.normal(0, 0.6), q[1]) for q in pts], width=0.8, weight=0.9, pieces=[12, 40], retrace=0.0))
    #--- Stones and clods lying in it, smaller going away.
    stones = []
    for _ in range(14):
        s = rnd.uniform(0.15, 1.0) ** 0.8
        q = section(s, [rnd.uniform(wl + 30, el - 30)])[0]
        stones.append(op('pebble', at=at(*q), r=round(1.2 + 4.0 * s * rnd.uniform(0.7, 1.2), 1), flat=round(0.3 + 0.3 * s, 2)))
    #--- Tufts crowding the ground's edge over the hollow and along its lips going away.
    tufts = [op('grasses', far=[at(*q) for q in top], near=[at(q[0], q[1] + 20) for q in top], line=[at(*q) for q in below[::-1]],
                count=40, height=34, edge=1.6)]
    for x in (wl + 30, el - 30):
        run = [q for q in (section(s, [x])[0] for s in np.linspace(1.0, 0.1, 6)) if q[0] < el - 10]
        if len(run) < 2:
            continue
        tufts.append(op('grass', line=[at(*q) for q in run], spacing=[6, 14], clump=[3, 6], height=[6, 16], lean=0.1))
    plan = json.load(open(os.path.join(ROOT, 'art', 'ballpen', 'plans', 'L12_trocha.json'), encoding='utf-8'))
    x0 = plan['X'] + PIT_PIECE * plan['Width']
    stops = [[x0 + s - ox, mix] for s, mix in plan['Pieces'][PIT_PIECE]['Tread']['PaperStops']]
    return [dict(card(W, H, seed, 'moss', ops), PaperStops=stops), card(W, H, seed + 2, 'coral', stones), card(W, H, seed + 3, 'leaf', tufts)]


def big_log(seed):
    """The biggest trunk lying obliquely, only what stays still as it rolls: its contour down both sides and round the far end."""
    W, H = BIG
    pts = rolled_contour(BIG_END, BIG_FAR, BIG_R, BIG_RF, BIG_SLANT)
    return [card(W, H, seed, 'bark', [op('outline', points=pts, closed=False, width=2.0, weight=1.0, shade=0.8)])]


def big_end(seed):
    """Its chopped near end, turned by the game as it rolls: the axe's two faces meeting in a ridge across the rings, the bark's rim, the pith
    off the middle, checks run out from it; so its turning shows."""
    rnd = np.random.default_rng(seed)
    S = BIG_DISC
    c = (S / 2, S / 2)
    R = BIG_R
    pith = (c[0] + 5, c[1] - 4)
    bark = [op('form', points=trocha._ring(c, R, rnd, rough=0.03), lo=0.45, hi=0.95, width=2.0)]
    wood = [op('form', points=trocha._ring(c, R - 8, rnd, rough=0.035), lo=0.02, hi=0.22, width=1.0, fine=True)]
    for k, r in enumerate(range(6, R - 8, 6)):
        cc = (pith[0] + (c[0] - pith[0]) * r / (R - 8), pith[1] + (c[1] - pith[1]) * r / (R - 8))
        wood.append(op('outline', points=trocha._ring(cc, r, rnd, rough=0.05), closed=True, width=0.7, weight=0.4 + 0.04 * k))
    #--- The axe: one face in shade across the lower half, its bites.
    face = [[c[0] + (R - 9) * np.cos(a), c[1] + (R - 9) * np.sin(a)] for a in np.linspace(-0.25, np.pi + 0.25, 16)]
    wood.append(op('hatch', region=r1s(face), angle=160, lo=0.25, hi=0.5, passes=2, spacing=2.6))
    wood.append(op('outline', points=r1s([face[0], face[-1]]), closed=False, width=1.4, weight=0.9))
    for t in np.linspace(0.15, 0.85, 6):
        x = c[0] - (R - 12) + 2 * (R - 12) * t
        wood.append(op('outline', points=r1s([[x - 3, c[1] + 8], [x + 2, c[1] + 18]]), closed=False, width=0.9, weight=0.7))
    for a in (0.6, 2.4, 4.0, 5.3):
        a += rnd.uniform(-0.3, 0.3)
        pts = [r1([pith[0] + (R - 8) * t * np.cos(a) + rnd.normal(0, 0.8), pith[1] + (R - 8) * t * np.sin(a) + rnd.normal(0, 0.8)]) for t in np.linspace(0.1, 0.92, 7)]
        wood.append(op('outline', points=pts, closed=False, width=1.4, weight=1.0))
    wood.append(op('form', points=trocha._ring(pith, 3.5, rnd, n=10), lo=0.7, hi=1.0, width=0.8))
    return [card(S, S, seed, 'bark', bark), card(S, S, seed + 1, 'snag', wood)]


def big_skin(seed):
    """Its bark unwrapped, as trocha.py's log_skin(): deep fissures parting and joining, plates, a strip torn off showing wood, two knots;
    worked flat, since the game lights it."""
    rnd = np.random.default_rng(seed)
    W, H = BIG_SKIN
    ops = [op('fill', points=[[-4, -4], [W + 4, -4], [W + 4, H + 4], [-4, H + 4]]),
           op('hatch', region=[[-6, -6], [W + 6, -6], [W + 6, H + 6], [-6, H + 6]], lo=0.16, hi=0.16, rim=0, angle=90, spacing=2.8, passes=1)]
    for x0 in np.sort(rnd.uniform(14, W - 14, 30)):
        y = np.linspace(-4, H + 4, 12)
        x = np.clip(x0 + np.cumsum(rnd.normal(0, 1.8, len(y))), 10, W - 10)
        heavy = rnd.uniform(0.6, 1.3)
        ops.append(op('outline', points=[r1([a, b]) for a, b in zip(x, y)], closed=False, width=round(1.0 + 1.0 * heavy, 2), weight=round(0.55 + 0.4 * heavy, 2)))
    for _ in range(50):
        x, y = rnd.uniform(16, W - 30), rnd.uniform(6, H - 6)
        ops.append(op('outline', points=[r1([x, y]), r1([x + rnd.uniform(6, 14), y + rnd.normal(0, 1.5)])], closed=False, width=0.7, weight=0.5))
    for x, y, r in ((rnd.uniform(60, W / 2 - 40), rnd.uniform(60, 110), 10), (rnd.uniform(W / 2 + 40, W - 60), rnd.uniform(150, 200), 8)):
        ring = [r1([x + r * 0.7 * np.cos(a), y + r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]
        ops.append(op('form', points=ring, lo=0.55, hi=0.95, passes=3, width=1.0))
    return [card(W, H, seed, 'snag', ops)]


DRAWINGS = [
    ('BP1625TELEPOLE', 'L12 La Trocha: a pole of the military telegraph on the plane, crossarm into the depth, glass insulators, brace, tin plate.',
     lambda: telepole(16251), {}),
    ('BP1626TELEWIRE', 'L12 La Trocha: one span of the telegraph, two wires sagging from pole to pole.', lambda: telewire(16261), {'Plain': 'wire only'}),
    ('BP1627WIREFALLENW', 'L12 La Trocha: a span of the telegraph cut at its east end, hanging from the west pole and lying along the ground.',
     lambda: fallen(16271), {'Plain': 'wire only'}),
    ('BP1628WIREFALLENE', 'L12 La Trocha: a span of the telegraph cut at its west end, hanging from the east pole and lying along the ground.',
     lambda: fallen(16281, -1), {'Plain': 'wire only'}),
    ('BP1629SEESAWLOG', 'L12 La Trocha: the felled trunk lying across the high stump, the seesaw tipped up onto the crossarm (kind trough).',
     lambda: seesaw_log(16291), {}),
    ('BP1684SEESAWSTUMP', "L12 La Trocha: the chest-high stump notched by the axe that the seesaw trunk rests in (the trough's stand).",
     lambda: seesaw_stump(16841), {}),
    ('BP1685ABATIS', 'L12 La Trocha: the tala, felled trees heaped across the far strip, crowns west, limbs sharpened; behind his line.',
     lambda: heap(16851), {'Mipmaps': True}),
    ('BP1686ABATISNEAR', "L12 La Trocha: the tala's limbs reaching over the near half, west of the big trunk.", lambda: near_tips(16861), {}),
    ('BP1687ABATISNEARB', "L12 La Trocha: the tala's limbs over the near half, east of the big trunk.", lambda: near_tips(16871, flip=True), {}),
    ('BP1688BIGLOG', "L12 La Trocha: the tala's biggest trunk lying obliquely across his line; pinned, then rolling away down the slope.",
     lambda: big_log(16881), {'Plain': 'a contour over its Skin'}),
    ('BP1689BIGLOGEND', "L12 La Trocha: the big trunk's chopped near end, its Wheel, turned by the game as it rolls.", lambda: big_end(16891), {}),
    ('BP1690BIGLOGBARK', "L12 La Trocha: the big trunk's bark unwrapped, its Skin.", lambda: big_skin(16901),
     {'Mipmaps': True, 'Bleed': 'LTR', 'Plain': 'a Skin, worked flat: the game lights it'}),
    ('BP1691PINLIMBS', 'L12 La Trocha: the limbs crossed over the big trunk that pin it, lashed with bejuco, marabú over them; cut with the machete.',
     lambda: pin_limbs(16911), {}),
    ('BP1692DRAGCROWN', "L12 La Trocha: a felled crown lying across the column's way, a rope round its butt; dragged aside by the zapadores.",
     lambda: drag_crown(16921), {}),
    ('BP1694PITFAR', "L12 La Trocha: the hollow the tala's trunk rolls into, going away beyond the plane in the notch of its far edge.",
     lambda: swale_far(16941), {}),
    ('BP1693DRAGCROWNB', 'L12 La Trocha: a second felled crown dragged aside by the zapadores.', lambda: drag_crown(16931), {}),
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
