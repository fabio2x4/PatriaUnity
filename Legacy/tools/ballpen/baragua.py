"""L10, Baraguá y el Cauto (7 to 9 May 1895; DIARIO.md): Baraguá's two mangoes with one crown, mango trees in fruit, the fallen fruit he
picks up and throws, the furious boar tied to its stake in the sitio by the mangoes (Fabio, 2026-12-08: "pick up some mangoes at some point
to make a furious pig distracted"), Guillermo Moncada's hidden grave and a hide on its frame for Quintín Bandera's camp.
The boar is a cut-out rig for WorldObjects/Creatures/Pig.cs: BP1523PIG + BODY, HEAD, EAR, TAIL, FORELEG, HINDLEG, and BP1523PIG.rig.json.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/baragua.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op
from countryside import card, plain, foot, scaled
import woods
from terrain import shifted

#--- Room round a rig's part, so no ink touches its card's edge and build.py never pads it out from under the rig's pivots.
M = 12


def margin(doc, m=M):
    """A card grown by m on every side, its ops moved in by m."""
    W, H = doc['Size']
    return dict(doc, Size=[W + 2 * m, H + 2 * m], Ops=[shifted(o, m, m) for o in doc['Ops']])

IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

#--- The pictures' sizes and their trunks' feet, for the level script (tools/levels/l10.py).
BARAGUA = (1240, 900)
BARAGUA_FEET = (560, 700)
MANGO = (640, 600)
MANGO_B = (560, 540)
FRUIT = (26, 20)
STAKE = (18, 86)


#--- A hanging mango's long axis, in degrees counter-clockwise from straight down: the tip swings out a little to the lower right (Fabio,
#--- 2026-12-08: at 45 they read as petals or dry leaves, so nearer vertical). TUCK of them hang inside the crown, all over it,
#--- leaves over their tops (his second ask: more of them, longer leaves, not only along the bottom).
HANG = 15.0
SWAY = 6.0
TUCK = 0.65


def mango_frame(x, y, s, angle, anchor):
    """A mango's own axes: d from the stalk end to the tip, n across it to its fuller back; its length and width; the stalk end's point.
    anchor 'top' puts the stalk end at (x, y), 'middle' the fruit's middle. A negative angle is the mirror, its back still up."""
    a = np.radians(angle)
    d, n = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
    if angle < 0:
        n = -n
    L, B = 22 * s, 7.6 * s
    top = np.array([x, y], float) - (d * L / 2 if anchor == 'middle' else 0)
    return d, n, L, B, top


def mango_outline(d, n, L, B, top, upto=1.0):
    """Broad and round at the shoulder, the back fuller than the belly, narrowing to a small beak turned toward the belly; upto cuts it
    short of the tip, k from 0 at the shoulder to 1 at the tip."""
    pts = []
    for t in np.linspace(0, 2 * np.pi, 21)[:-1]:
        k = min(upto, (1 - np.cos(t)) / 2)
        v = B * np.sin(t) * (1.1 if np.sin(t) > 0 else 0.86) * (1 - 0.3 * k ** 1.5)
        v -= 0.22 * B * k ** 3
        pts.append(r1(top + d * (L * k) + n * v))
    return pts


def fruit_ops(rnd, x, y, s=1.0, stalk=0.0, angle=None, anchor='top'):
    """One mango: hanging from its stalk at the shoulder, its long axis tilted HANG from the vertical; or lying (anchor 'middle', angle
    near 90). Shaded round along its spine, the stalk a fine line up into the leaves."""
    angle = HANG + rnd.uniform(-SWAY, SWAY) if angle is None else angle
    d, n, L, B, top = mango_frame(x, y, s, angle, anchor)
    ops = [op('form', points=mango_outline(d, n, L, B, top), along=[r1(top + d * 2), r1(top + d * (L - 2) - n * B * 0.2)], lo=0.04, hi=0.55,
              width=0.9, passes=2)]
    if stalk:
        ops.append(op('outline', points=[r1(top), r1(top + [rnd.uniform(-3, 2), -stalk * 0.5]), r1(top + [rnd.uniform(-4, 1), -stalk])], width=0.7, weight=0.8))
    else:
        ops.append(op('outline', points=[r1(top + d * 1.5), r1(top - d * 3 * s + n * 1.2 * s)], width=0.8))
    return ops


def blush_ops(rnd, x, y, s=1.0, angle=None, anchor='top', flank=False):
    """A ripe one reddening on its back near the shoulder, on its own card: a cheek of no set shape with no contour, kept inside the
    fruit's edge, so the red sits in the skin and never reads as a spot or a cap. flank keeps it to the back's side, for a fruit hanging
    near upright, whose shoulder is its top."""
    angle = HANG if angle is None else angle
    d, n, L, B, top = mango_frame(x, y, s, angle, anchor)
    kc, vc, ak, bv = rnd.uniform(0.2, 0.32), B * rnd.uniform(0.25, 0.45), rnd.uniform(0.18, 0.26), B * rnd.uniform(0.6, 0.8)
    if flank:
        kc, vc, ak, bv = rnd.uniform(0.3, 0.42), B * rnd.uniform(0.5, 0.7), rnd.uniform(0.15, 0.22), B * rnd.uniform(0.45, 0.6)
    pts = []
    for t in np.linspace(0, 2 * np.pi, 15)[:-1]:
        k = float(np.clip(kc + ak * np.cos(t) * rnd.uniform(0.75, 1.15), 0.05, 0.9))
        v = vc + bv * np.sin(t) * rnd.uniform(0.75, 1.15)
        #--- Inside the fruit: its half widths at k, as mango_outline draws them, less a pixel and a half.
        r = 2 * np.sqrt(k * (1 - k)) * (1 - 0.3 * k ** 1.5)
        shift = -0.22 * B * k ** 3
        v = float(np.clip(v, shift - B * 0.86 * r + 1.5, shift + B * 1.1 * r - 1.5))
        pts.append(r1(top + d * L * k + n * v))
    return [op('fill', points=pts), op('scribble', region=pts, density=0.3)]


def tuck_leaves(rnd, x, y, s):
    """Long mango leaves hanging from the crown over a tucked fruit's shoulder, fanned across it, so only its lower part shows."""
    ops = []
    for u in np.linspace(-1, 1, int(rnd.integers(4, 6))):
        a = np.radians(90 - u * 30 + rnd.uniform(-12, 12))
        d = np.array([np.cos(a), np.sin(a)])
        nn = np.array([-d[1], d[0]])
        root = np.array([x + u * 7 * s + rnd.uniform(-2, 2), y - rnd.uniform(6, 11) * s])
        Lf = 27 * s * rnd.uniform(0.85, 1.2)
        tip = root + d * Lf
        ops.append(op('form', points=[r1(root), r1(root + d * Lf * 0.4 + nn * Lf * 0.15), r1(tip), r1(root + d * Lf * 0.4 - nn * Lf * 0.15)],
                      along=[r1(root), r1(tip)], lo=0.08, hi=0.75, width=0.9, passes=1))
    return ops


def dealt(rnd, pool):
    """Picks from pool each in turn in a shuffled order, reshuffled when spent, so the fruit spreads over the crown and never bunches."""
    while True:
        for i in rnd.permutation(len(pool)):
            yield pool[i]


def hanging(rnd, lumps, cb, n, size=1.0):
    """Fruit on long stalks from under the crown's lowest lumps, never out in the air beside it; more hang inside the crown anywhere below
    its top fifth, their tops under its leaves. Returns the fruit, the ripe cheeks and the leaves over the tucked ones."""
    low = dealt(rnd, sorted(lumps, key=lambda l: -(l[1] + l[3]))[:max(6, len(lumps) // 3)])
    y0, y1 = min(l[1] for l in lumps), max(l[1] for l in lumps)
    inner = dealt(rnd, [l for l in lumps if l[1] > y0 + (y1 - y0) * 0.2])
    fr, red, over = [], [], []
    for _ in range(n):
        tuck = rnd.random() < TUCK
        cx, cy, rx, ry, _ = next(inner if tuck else low)
        x = cx + rx * rnd.uniform(-0.6, 0.6)
        s = size * rnd.uniform(0.9, 1.2)
        angle = HANG + rnd.uniform(-SWAY, SWAY)
        if tuck:
            y = cy + ry * rnd.uniform(0.2, 0.75)
            fr += fruit_ops(rnd, x, y, s, 0.0, angle)
            over += tuck_leaves(rnd, x, y, s)
        else:
            stalk = rnd.uniform(10, 30)
            y = cy + ry * 0.75 + stalk
            fr += fruit_ops(rnd, x, y, s, stalk, angle)
        if rnd.random() < 0.6:
            red += blush_ops(rnd, x, y, s, angle, flank=True)
    return fr, red, over


def inner(seed, lumps, n, size=1.0):
    """Fruit through the crown's middle, not only under its edge (Fabio, 2026-12-08): in twos and threes from under the inner lumps, most
    with leaves over their shoulders. Its own random stream, so the fruit under the edge stays where it hung."""
    rnd = np.random.default_rng(seed)
    ys = [l[1] for l in lumps]
    top, low = min(ys), max(ys)
    mid = [l for l in lumps if not l[4] and top + (low - top) * 0.25 < l[1] < low - (low - top) * 0.08] or lumps
    fr, red, over = [], [], []
    k = 0
    while k < n:
        cx, cy, rx, ry, _ = mid[int(rnd.integers(len(mid)))]
        x0, y0 = cx + rx * rnd.uniform(-0.5, 0.5), cy + ry * rnd.uniform(0.45, 0.8)
        for j in range(min(n - k, int(rnd.choice([1, 2, 2, 3])))):
            x, y = x0 + j * rnd.uniform(7, 12) * rnd.choice([-1, 1]), y0 + rnd.uniform(-3, 6)
            s = size * rnd.uniform(0.85, 1.1)
            angle = HANG + rnd.uniform(-SWAY, SWAY)
            if rnd.random() < 0.65:
                fr += fruit_ops(rnd, x, y, s, 0.0, angle)
                over += tuck_leaves(rnd, x, y, s)
            else:
                stalk = rnd.uniform(4, 12)
                fr += fruit_ops(rnd, x, y + stalk, s, stalk, angle)
                y += stalk
            if rnd.random() < 0.5:
                red += blush_ops(rnd, x, y, s, angle, flank=True)
            k += 1
    return fr, red, over


def mango_tree(seed, W, H, fx, limbs, crown, fruits, lean=0.0):
    """A mango in fruit: a short thick trunk splitting low into heavy limbs, the dense dark dome of long leaves over them, the fruit hanging
    on long stalks under the crown's edge and some lying at the foot. Cards: the wood on bark, the leaves on leaf, the fruit on ocre, the
    ripe cheeks on rojo."""
    rnd = np.random.default_rng(seed)
    top, cb, cw = crown
    fy = cb + 40
    wood = woods.trunk(rnd, fx, H - 6, fy, 58, 40, lean, ribs=0.55)
    for ex, ey, w in limbs:
        mid = [fx + lean + ex * 0.45 + rnd.uniform(-14, 14), (fy + ey) / 2 - rnd.uniform(0, 20)]
        wood.append(op('tube', spine=[r1([fx + lean, fy + 10]), r1(mid), r1([fx + lean + ex, ey])], width=[w, 8], style='groove', ribs=0.5, hi=0.8, cap2='fray'))
    wood += foot(W, H)
    lumps = woods.lumps_in(rnd, fx + lean, top, cb, cw, woods.PROFILES['round'], 64, 0.0, 0.5)
    leaves = woods.crown(rnd, lumps, 0.25, 0.95, 4, 16, 2)
    fr, red, over = hanging(rnd, lumps, cb, fruits)
    for a, b in zip((fr, red, over), inner(seed + 50, lumps, int(fruits * 0.7))):
        a += b
    for _ in range(max(3, fruits // 4)):
        #--- Fallen, lying on its side either way round.
        x, y, s = fx + rnd.uniform(-cw * 0.4, cw * 0.4), H - rnd.uniform(6, 12), rnd.uniform(0.9, 1.1)
        angle = rnd.choice([1.0, -1.0]) * rnd.uniform(78, 102)
        fr += fruit_ops(rnd, x, y, s, angle=angle, anchor='middle')
        if rnd.random() < 0.5:
            red += blush_ops(rnd, x, y, s, angle, 'middle')
    return [card(W, H, seed, 'bark', wood), card(W, H, seed + 1, 'leafdark', leaves), card(W, H, seed + 2, 'ocre', fr), card(W, H, seed + 3, 'rojo', red),
            card(W, H, seed + 4, 'leafdark', over)]


def baragua(seed):
    """Los mangos de Baraguá: "aquellos dos troncos con una sola copa". Two old trunks a little apart, leaning away from each other and
    their limbs meeting again overhead, under one vast dark crown; fruit under its edge; the ground beaten bare between them."""
    rnd = np.random.default_rng(seed)
    W, H = BARAGUA
    top, cb = 20, 520
    wood = []
    for fx, lean, w0 in ((BARAGUA_FEET[0], -70, 72), (BARAGUA_FEET[1], 80, 66)):
        up = cb + 30
        wood += woods.trunk(rnd, fx, H - 6, up, w0, 44, lean, ribs=0.6)
        #--- Each trunk's limbs reach out and in, so the two crowns are one.
        for ex, ey, w in ((-260, cb - 120, 30), (-120, cb - 200, 26), (60, cb - 230, 24), (220, cb - 150, 28), (40 * np.sign(lean) * -1, cb - 300, 20)):
            ex = ex + lean * 1.4
            mid = [fx + lean + ex * 0.5 + rnd.uniform(-20, 20), (up + ey) / 2 - rnd.uniform(0, 30)]
            wood.append(op('tube', spine=[r1([fx + lean, up + 10]), r1(mid), r1([fx + lean + ex, ey])], width=[w, 8], style='groove', ribs=0.5, hi=0.8, cap2='fray'))
    wood.append(op('port', at=r1([BARAGUA_FEET[0] - 40, cb + 140]), r=12, ribbed=True))
    wood += foot(W, H)
    lumps = woods.lumps_in(rnd, W / 2, top + 10, cb, W - 180, woods.PROFILES['wide'], 80, 0.0, 0.5)
    leaves = woods.crown(rnd, lumps, 0.3, 0.97, 5, 18, 3)
    fr, red, over = hanging(rnd, lumps, cb, 46, 1.15)
    for a, b in zip((fr, red, over), inner(seed + 50, lumps, 26, 1.15)):
        a += b
    return [card(W, H, seed, 'bark', wood), card(W, H, seed + 1, 'leafdark', leaves), card(W, H, seed + 2, 'ocre', fr), card(W, H, seed + 3, 'rojo', red),
            card(W, H, seed + 4, 'leafdark', over)]


def mango_a(seed):
    W, H = MANGO
    return mango_tree(seed, W, H, 320, ((-200, 330, 30), (-90, 250, 26), (70, 240, 26), (210, 320, 30)), (30, 400, 600), 30)


def mango_b(seed):
    W, H = MANGO_B
    return mango_tree(seed, W, H, 300, ((-180, 300, 26), (-40, 220, 22), (160, 280, 26)), (26, 360, 520), 22, lean=-18)


def mango_fruit(seed):
    """One mango lying on the ground, to take up: the thing he throws to the boar."""
    rnd = np.random.default_rng(seed)
    W, H = FRUIT
    return [card(W, H, seed, 'ocre', fruit_ops(rnd, 13, 11, 1.0, angle=96, anchor='middle')),
            card(W, H, seed + 1, 'rojo', blush_ops(rnd, 13, 11, 1.0, 96, 'middle'))]


def stake(seed):
    """The stake the boar is tied to: a rough pole of guayabo driven into the mud, the rope's knot round it under a split top."""
    W, H = STAKE
    ops = [op('tube', spine=[[9, H - 2], [10, H * 0.5], [9, 6]], width=[11, 9], style='groove', ribs=0.6, hi=0.8, cap2='fray'),
           op('tube', spine=[[2, 22], [16, 24]], width=5, style='groove', ribs=0.0, hi=0.6),
           op('scribble', region=[[0, H - 8], [W, H - 8], [W, H], [0, H]], density=0.9)]
    return [margin(card(W, H, seed, 'bark', ops))]


def grave(seed):
    """Guillermo Moncada's hidden grave: a flat stone half sunk in the grass under the tree, nothing written on it, a few wild flowers."""
    rnd = np.random.default_rng(seed)
    W, H = 150, 56
    ops = [op('form', points=[[14, 44], [26, 24], [60, 16], [104, 18], [134, 30], [140, 46], [118, 52], [40, 52]], along=[[20, 40], [136, 36]], lo=0.15, hi=0.8),
           op('outline', points=[[56, 26], [70, 34], [96, 30]], width=0.8, weight=0.5),
           op('shadow', points=[[16, 46], [140, 46], [140, 56], [16, 56]], edge=[[16, 46], [140, 46]], reach=8, hi=0.8),
           op('grass', line=[[0, H - 2], [W, H - 2]], spacing=[8, 18], clump=[3, 7], height=[8, 18], lean=0.2)]
    flowers = []
    for x in (22, 30, 128, 136):
        flowers += woods.spray(rnd, np.array([x, H - 16 - rnd.uniform(0, 6)]), 4, 4, 0.02, 0.4)
    return [card(W, H, seed, 'gris', ops), card(W, H, seed + 1, 'papel', flowers)]


def hide_frame(seed):
    """A cowhide stretched to dry on a frame of poles tied with bejuco, as the camps dried them: the hair side out, no blood."""
    rnd = np.random.default_rng(seed)
    W, H = 220, 200
    wood = [op('tube', spine=[[24, H - 2], [26, 100], [28, 14]], width=9, style='groove', ribs=0.5, hi=0.8, cap2='fray'),
            op('tube', spine=[[196, H - 2], [194, 100], [192, 16]], width=9, style='groove', ribs=0.5, hi=0.8, cap2='fray'),
            op('tube', spine=[[10, 30], [110, 26], [210, 30]], width=8, style='groove', ribs=0.4, hi=0.8),
            op('tube', spine=[[18, 168], [110, 170], [202, 168]], width=7, style='groove', ribs=0.4, hi=0.8)]
    hide = [[46, 46], [80, 38], [110, 44], [142, 36], [176, 46], [172, 90], [180, 126], [168, 158], [130, 152], [96, 160], [52, 154], [42, 120], [50, 88]]
    skin = [op('form', points=hide, along=[[110, 40], [110, 158]], lo=0.15, hi=0.75)]
    for _ in range(5):
        cx, cy = rnd.uniform(70, 150), rnd.uniform(70, 130)
        skin.append(op('form', points=woods.ring(rnd, cx, cy, rnd.uniform(10, 20), rnd.uniform(8, 16), 11, (0.7, 1.3)), lo=0.55, hi=0.95, width=0.7, passes=2))
    for a, b in (((46, 46), (28, 34)), ((176, 46), (192, 34)), ((52, 154), (24, 166)), ((168, 158), (196, 166)), ((110, 44), (110, 28)), ((96, 160), (96, 170))):
        skin.append(op('outline', points=[list(a), list(b)], width=1.0, weight=0.9))
    return [card(W, H, seed, 'bark', wood + foot(W, H)), card(W, H, seed + 1, 'papel', skin)]


#--- The boar: a criollo boar of the montes, at the size seen beside him (his body ~137 tall): about 64 at the shoulder, 112 long without
#--- the head. Redrawn 2026-12-08 (Fabio: "Draw the pig better"): the wild boar's wedge, high bristled shoulders falling to a narrow rump,
#--- the long head carried low, slender legs on dark trotters. Every part is drawn DENSITY times the size seen (crisp at his 4K), in
#--- the game's pixels here and scaled up as it is written. Parts face east; Body's Origin is the ground under its middle, legs straight.
PIG = 'BP1523PIG'
DENSITY = 3
PIG_RIG = {
    'Body': {'Origin': [54, 64], 'HeadAt': [95, 15], 'TailAt': [6, 18], 'HindAt': [22, 33], 'ForeAt': [86, 34], 'FarHindAt': [29, 32], 'FarForeAt': [79, 33]},
    'Head': {'Origin': [7, 14], 'SnoutAt': [57, 30], 'EarAt': [17, 4], 'FarEarAt': [12, 3]},
    'Ear': {'Origin': [7, 18]},
    'Tail': {'Origin': [6, 2]},
    'Foreleg': {'Origin': [7, 4], 'FootAt': [7, 34]},
    'Hindleg': {'Origin': [9, 4], 'FootAt': [8, 35]},
}
#--- Its paces in px a second: rooting about, trotting to food, the charge; how hard its butt throws him.
PIG_GAIT = {'Walk': 34, 'Trot': 130, 'Charge': 300, 'Knockback': 460, 'KnockUp': 230, 'Density': DENSITY}
COAT = dict(lo=0.3, hi=0.95)
#--- Dark brown going black: the criollo boar, on the brickdark card, the paper left on the lit back and the grizzle.
HIDE = 'brickdark'


def bristles(rnd, top, x0, x1, n, length, lean=-0.45, width=0.7):
    """Bristles standing up off a contour (top: [x, y] points along it), longest where length(t) is, leaning back."""
    xs, ys = [q[0] for q in top], [q[1] for q in top]
    ops = []
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rnd.uniform(0.0, 1.0)) / n
        y = float(np.interp(x, xs, ys)) + 0.6
        L = length((x - x0) / (x1 - x0)) * rnd.uniform(0.7, 1.15)
        ops.append(op('outline', points=[r1([x, y]), r1([x + L * lean * 0.5, y - L * 0.55]), r1([x + L * lean, y - L])], width=width, weight=1.0, retrace=0))
    return ops


def hair(rnd, region, n, length, angle, width=0.55, weight=0.8):
    """Short strokes of coat over a region ([x0, y0, x1, y1] and a test of a point), lying at angle (degrees, the way the hair falls)."""
    x0, y0, x1, y1, inside = region
    a = np.radians(angle)
    d = np.array([np.cos(a), np.sin(a)])
    ops, tries = [], 0
    while len(ops) < n and tries < n * 20:
        tries += 1
        c = np.array([rnd.uniform(x0, x1), rnd.uniform(y0, y1)])
        if not inside(c):
            continue
        L = length * rnd.uniform(0.6, 1.2)
        b = d * L / 2 + rnd.normal(0, 0.12, 2) * L
        ops.append(op('outline', points=[r1(c - b), r1(c + b)], width=width, weight=weight, retrace=0))
    return ops


def pig_body(seed):
    """The wedge of a wild boar: the shoulders high and heavy under a crest of bristles, the back falling to a narrow rump and the ham
    round under it, the chest deep, the belly drawn up to the groin; coat strokes lying back and down along it."""
    rnd = np.random.default_rng(seed)
    top = [[6, 20], [12, 14], [24, 12], [40, 10], [56, 5], [70, 1], [84, 0], [96, 5], [104, 14]]
    body = top + [[108, 26], [104, 37], [92, 42], [76, 42], [60, 40], [46, 38], [36, 34], [28, 36], [18, 37], [9, 32], [4, 26]]
    ops = [op('form', points=body, along=[[6, 26], [54, 22], [104, 20]], width=1.5, **COAT)]
    #--- The mass: the shoulder and the ham worked darker on their far sides, a cast under the belly; the shoulder blade's line.
    ops.append(op('outline', points=[[78, 6], [74, 20], [78, 32], [84, 40]], width=0.9, weight=0.6))
    ops.append(op('outline', points=[[14, 16], [22, 22], [24, 32], [20, 37]], width=0.8, weight=0.5))
    ops.append(op('shadow', points=[[22, 32], [100, 32], [100, 42], [22, 42]], edge=[[22, 32], [100, 32]], reach=9, hi=0.85))
    #--- Coat: strokes lying back and down from the crest, closer on the shadowed flank.
    inside = lambda c: (c[1] > float(np.interp(c[0], [q[0] for q in top], [q[1] for q in top])) + 3 and c[1] < 37 and 8 < c[0] < 102)
    ops += hair(rnd, (8, 4, 102, 37, inside), 130, 6.0, 120)
    ops += hair(rnd, (40, 24, 100, 38, inside), 50, 4.0, 100, weight=0.9)
    #--- The crest: bristles up along the spine, tallest over the shoulders.
    ops += bristles(rnd, top, 20, 100, 48, lambda t: 2 + 10 * np.sin(np.pi * min(1.0, t * 1.2)) ** 1.5)
    #--- Belly fringe hanging under.
    bx, by = [36, 46, 60, 76, 92], [34, 38, 40, 42, 42]
    ops += [op('outline', points=[r1([x, float(np.interp(x, bx, by)) - 1]), r1([x - 1.5, float(np.interp(x, bx, by)) + 3])], width=0.6, weight=0.9, retrace=0)
            for x in np.linspace(40, 96, 18)]
    return card(110, 46, seed, HIDE, ops)


def pig_head(seed):
    """The long wedge of the head carried low, as deep as the neck where it meets it: the poll's bristles, a small hard eye under the
    brow, the heavy jowl, the flat disc of the snout with its nostrils, the mouth's line and the tusk curling up out of it."""
    rnd = np.random.default_rng(seed)
    outline = [[0, 6], [10, 1], [22, 3], [34, 10], [44, 17], [52, 21], [57, 23], [59, 30], [57, 35], [48, 37], [38, 38], [26, 38], [14, 37], [4, 32], [0, 20]]
    #--- No contour down its back, where it goes into the neck.
    ops = [op('form', points=outline, along=[[2, 16], [30, 22], [57, 29]], width=0.0, **COAT), op('outline', points=outline[1:14], width=1.4),
           op('form', points=[[53, 22], [57, 23], [59, 30], [57, 35], [53, 35]], lo=0.15, hi=0.7, width=1.1),
           op('dot', at=[56.5, 27], r=1.0), op('dot', at=[56.5, 32], r=1.0),
           op('outline', points=[[14, 31], [24, 25], [34, 27]], width=0.9, weight=0.6),
           op('outline', points=[[38, 16], [44, 22], [48, 23]], width=0.7, weight=0.5),
           op('outline', points=[[20, 9], [25, 8], [30, 11]], width=1.2, weight=1.0),
           op('dot', at=[25, 12], r=1.5),
           op('outline', points=[[32, 35], [42, 35], [52, 36]], width=1.0, weight=0.9),
           op('tube', spine=[[40, 36], [42, 31], [46, 28]], width=[3.4, 1.0], ribs=0, hi=0.1)]
    ops += hair(rnd, (4, 4, 50, 35, lambda c: 5 < c[1] < 35 and c[0] < 52 - (35 - c[1]) * 0.35), 60, 4.5, 160)
    ops += bristles(rnd, outline[:4], 0, 30, 16, lambda t: 7 - 4 * t, lean=-0.7)
    ops += [op('outline', points=[r1([x, 37 - (x - 8) * 0.05]), r1([x - 2, 41 - (x - 8) * 0.05])], width=0.6, weight=0.9, retrace=0) for x in np.linspace(8, 32, 10)]
    return card(62, 44, seed, HIDE, ops)


def pig_small(seed, part):
    """A pricked pointed ear laid back, the straight tufted tail, a foreleg and a hindleg with its hock; small pointed trotters."""
    rnd = np.random.default_rng(seed)
    if part == 'Ear':
        return card(16, 20, seed, HIDE, [op('form', points=[[2, 18], [3, 9], [5, 1], [11, 7], [13, 17]], along=[[7, 18], [6, 2]], width=1.0, **COAT),
                                          op('outline', points=[[6, 16], [6, 8]], width=0.7, weight=0.7)] + bristles(rnd, [[3, 9], [5, 1]], 3, 6, 3, lambda t: 3))
    if part == 'Tail':
        ops = [op('tube', spine=[[6, 2], [3, 10], [2, 17]], width=[2.6, 1.6], ribs=0, hi=0.9)]
        ops += [op('outline', points=[[2, 16], [2 + rnd.uniform(-2.5, 2.5), 23 + rnd.uniform(-1, 2)]], width=0.7, weight=1.0, retrace=0) for _ in range(7)]
        return card(12, 27, seed, HIDE, ops)
    if part == 'Foreleg':
        pts = [[1, 0], [13, 0], [12, 10], [10, 17], [9, 25], [10, 29], [12, 34], [4, 34], [4, 29], [4, 25], [3, 17], [2, 10]]
        #--- No contour across its top, where it goes into the body: the sides only.
        ops = [op('form', points=pts, along=[[7, 0], [7, 34]], width=0.0, **COAT),
               op('outline', points=pts[1:7], width=1.2), op('outline', points=pts[7:] + [[1, 2]], width=1.2),
               op('outline', points=[[4, 17], [7, 18], [10, 17]], width=0.7, weight=0.6),
               op('form', points=[[4, 30], [10, 30], [12, 34], [4, 34]], lo=0.35, hi=0.8, width=1.0, sharp=True),
               op('outline', points=[[8, 31], [8.5, 34]], width=0.7)]
        return card(14, 36, seed, HIDE, ops + hair(rnd, (3, 2, 11, 15, lambda c: True), 10, 3.5, 100))
    pts = [[2, 0], [17, 0], [15, 9], [12, 16], [11, 24], [11, 30], [13, 35], [5, 35], [5, 30], [5, 24], [3, 18], [1, 13], [1, 6]]
    ops = [op('form', points=pts, along=[[9, 0], [6, 15], [8, 35]], width=0.0, **COAT),
           op('outline', points=pts[1:7], width=1.2), op('outline', points=pts[7:] + [[1, 3]], width=1.2),
           op('outline', points=[[3, 15], [6, 13]], width=0.7, weight=0.6),
           op('form', points=[[5, 31], [11, 31], [13, 35], [5, 35]], lo=0.35, hi=0.8, width=1.0, sharp=True),
           op('outline', points=[[9, 32], [9.5, 35]], width=0.7)]
    return card(18, 37, seed, HIDE, ops + hair(rnd, (3, 2, 15, 12, lambda c: True), 12, 3.5, 100))


def dense(doc, k=DENSITY):
    """A part drawn k times the size seen: its card and every point in it."""
    W, H = doc['Size']
    return dict(doc, Size=[W * k, H * k], Ops=scaled(doc['Ops'], k))


def write_pig_rig():
    with open(pictures.rig(PIG + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        parts = {part: {k: [x * DENSITY + M, y * DENSITY + M] for k, (x, y) in points.items()} for part, points in PIG_RIG.items()}
        json.dump(dict(Note="The boar's rig (Pig.cs): each part's pivot (Origin) and where the next one hangs, in that part's own pixels (Density times "
                            'the size seen); its paces in px a second. Written by tools/ballpen/baragua.py.', Parts=parts, **PIG_GAIT), f, indent=1)
        f.write('\n')


#--- The telegraph line across the sabana (the diary, 7 May 1895: "El alambre del telégrafo se revuelca en la tierra"; the Spanish
#--- military line of the old war). Fabio, 2026-12-08: "make the poles a bit different to each other". Each pole: its size, its foot,
#--- and the two pins the line's wires run from, west then east, in its own pixels.
POLES = {
    'BP1575POLEA': dict(size=(200, 480), foot=100, pins=((44, 26), (156, 26))),
    'BP1576POLEB': dict(size=(220, 500), foot=104, pins=((58, 33), (170, 31))),
    'BP1577POLEC': dict(size=(160, 450), foot=78, pins=((40, 42), (126, 66))),
    'BP1578POLED': dict(size=(220, 520), foot=118, pins=((44, 30), (168, 38))),
}


def shaft(rnd, foot, top, w0, w1, splice=None, knots=2):
    """A pole of rough wood, a little out of true: grain down it, a knot or two, the top cut; a riveted band where it was spliced."""
    a, b = np.array(foot, float), np.array(top, float)
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([-d[1], d[0]])
    mid = a + (b - a) * 0.5 + n * rnd.uniform(-2.5, 2.5)
    ops = [op('form', points=[r1(a + n * w0), r1(mid + n * (w0 + w1) / 2), r1(b + n * w1), r1(b - n * w1), r1(mid - n * (w0 + w1) / 2), r1(a - n * w0)],
              along=[r1(a), r1(b)], lo=0.2, hi=0.95)]
    for _ in range(5):
        off = rnd.uniform(-0.6, 0.6)
        s0, s1 = rnd.uniform(0.05, 0.5), rnd.uniform(0.55, 0.97)
        ops.append(op('outline', points=[r1(a + (b - a) * s0 + n * w0 * 0.8 * off), r1(a + (b - a) * s1 + n * w1 * 0.8 * off)], width=0.8, weight=0.7))
    for _ in range(knots):
        k = a + (b - a) * rnd.uniform(0.15, 0.8) + n * rnd.uniform(-2, 2)
        ops.append(op('form', points=woods.ring(rnd, k[0], k[1], 2.6, 3.6, 7), lo=0.5, hi=1.0, width=0.8, passes=2))
    if splice:
        band = a + (b - a) * splice
        ops.append(op('tube', spine=[r1(band - n * (w0 + 2)), r1(band + n * (w0 + 2))], width=9, style='groove', ribs=0.3, hi=0.8))
        ops.append(op('rivets', path=[r1(band - n * (w0 - 1)), r1(band + n * (w0 - 1))], spacing=5, r=1.2))
    return ops


def glass(x, y, bare=False):
    """A pin and its glass insulator on it, or the pin bare where the glass was shot off."""
    ops = [op('tube', spine=[[x, y + 12], [x, y]], width=3, style='groove', ribs=0.0)]
    return ops if bare else ops + [op('port', at=[x, y - 4], r=5.5, ribbed=True)]


def arm(x0, x1, y0, y1):
    return op('form', points=[[x0, y0 - 5], [x1, y1 - 5], [x1, y1 + 5], [x0, y0 + 5]], lo=0.25, hi=0.9, sharp=True, angle=0)


def pole_a(seed):
    """Straight and plain: the crossarm, its two braces, the two wires' glass."""
    rnd = np.random.default_rng(seed)
    W, H = POLES['BP1575POLEA']['size']
    ops = shaft(rnd, (100, H - 6), (99, 24), 8, 6) + [arm(10, 190, 38, 38)]
    ops += [op('tube', spine=[[100, 100], [72, 44]], width=4.5, style='groove', ribs=0.0, hi=0.85), op('tube', spine=[[100, 100], [128, 44]], width=4.5, style='groove', ribs=0.0, hi=0.85)]
    for x, y in POLES['BP1575POLEA']['pins']:
        ops += glass(x, y + 2)
    return card(W, H, seed, 'gris', ops + foot(W, H))


def pole_b(seed):
    """Leaning a little east, spliced low; four glasses on its arm, two of them carrying nothing now."""
    rnd = np.random.default_rng(seed)
    W, H = POLES['BP1576POLEB']['size']
    ops = shaft(rnd, (104, H - 6), (114, 30), 9, 6.5, splice=0.3) + [arm(18, 206, 46, 44)]
    ops.append(op('tube', spine=[[110, 110], [138, 50]], width=4.5, style='groove', ribs=0.0, hi=0.85))
    for x, y in POLES['BP1576POLEB']['pins']:
        ops += glass(x, y + 2)
    ops += glass(30, 36) + glass(196, 34)
    return card(W, H, seed, 'gris', ops + foot(W, H))


def pole_c(seed):
    """An older pole, thinner and with no arm: the glasses on bent iron brackets either side, one higher, its top cut slant."""
    rnd = np.random.default_rng(seed)
    W, H = POLES['BP1577POLEC']['size']
    ops = shaft(rnd, (78, H - 6), (80, 30), 7, 5, knots=3)
    ops.append(op('form', points=[[74, 32], [86, 26], [86, 36], [74, 38]], lo=0.4, hi=0.9, width=0.9, sharp=True))
    (wx, wy), (ex, ey) = POLES['BP1577POLEC']['pins']
    ops += [op('tube', spine=[[78, wy + 22], [56, wy + 20], [wx, wy + 13]], width=3.4, style='groove', ribs=0.0, hi=0.7),
            op('tube', spine=[[80, ey + 22], [104, ey + 20], [ex, ey + 13]], width=3.4, style='groove', ribs=0.0, hi=0.7)]
    ops += glass(wx, wy + 2) + glass(ex, ey + 2)
    return card(W, H, seed, 'gris', ops + foot(W, H))


def pole_d(seed):
    """Tall, its arm sagged west off true and one glass gone, held by a stay wire run down to a stake on its west side."""
    rnd = np.random.default_rng(seed)
    W, H = POLES['BP1578POLED']['size']
    ops = shaft(rnd, (118, H - 6), (116, 24), 9, 6.5, splice=0.45) + [arm(20, 212, 34, 44)]
    ops.append(op('tube', spine=[[117, 104], [150, 46]], width=4.5, style='groove', ribs=0.0, hi=0.85))
    for x, y in POLES['BP1578POLED']['pins']:
        ops += glass(x, y + 2)
    ops += glass(200, 42, bare=True)
    ops += [op('outline', points=[[116, 70], [60, 280], [12, H - 10]], width=1.0, weight=0.9, retrace=0),
            op('tube', spine=[[12, H - 2], [14, H - 22]], width=5, style='groove', ribs=0.0, hi=0.8)]
    return card(W, H, seed, 'gris', ops + foot(W, H))


def wire_span(seed, size, wires, sag):
    """The line between two poles, each wire from its pin to the next pole's (points in this card's pixels), hanging in its curve."""
    rnd = np.random.default_rng(seed)
    ops = []
    for (a, b), s in zip(wires, sag):
        pts = []
        for t in np.linspace(0, 1, 13):
            pts.append(r1([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 4 * s * t * (1 - t)]))
        ops.append(op('outline', points=pts, width=0.9, weight=0.95, retrace=0.1))
    return card(size[0], size[1], seed, 'gris', ops)


def wire_down(seed, size, pins, ground, east):
    """A span cut ("El alambre del telégrafo se revuelca en la tierra"): each wire falls from its pin in a loose curve and lies along
    the grass in loops, toward the cut."""
    rnd = np.random.default_rng(seed)
    W, H = size
    ops = []
    for k, (x, y) in enumerate(pins):
        drop = W * rnd.uniform(0.18, 0.3)
        sx = 1 if east else -1
        land = [x + sx * drop, ground - rnd.uniform(0, 3)]
        pts = [[x, y], [x + sx * drop * 0.15, y + (ground - y) * 0.55], [x + sx * drop * 0.55, ground - 8], land]
        lx = land[0]
        for j in range(int(rnd.integers(3, 5))):
            r = rnd.uniform(5, 11)
            lx += sx * rnd.uniform(18, 40)
            pts += [[lx - sx * r, ground - r * 1.2], [lx, ground - r * 1.8], [lx + sx * r * 0.6, ground - r * 0.6], [lx + sx * r * 1.4, ground - 1]]
        lx += sx * rnd.uniform(20, 50)
        pts.append([lx, ground - 2])
        pts = [r1([min(max(p[0], 2), W - 2), min(p[1], H - 2)]) for p in pts]
        ops.append(op('outline', points=pts, width=0.9, weight=0.95, retrace=0.1))
    return card(W, H, seed, 'gris', ops)


#--- The loma de la Risueña's stones ("de suelo rojo y pedregal"): red ironstone broken out of its mud, each lot its own drawing, so no two
#--- placements are one picture (Fabio, 2026-12-08, after an old landing terrain stood in for them).
STONES = {
    'BP1579REDSTONESA': dict(size=(230, 74), seed=15790, stones=[(40, 52, 30, 20), (88, 48, 22, 16), (130, 56, 40, 24), (182, 58, 18, 12), (206, 60, 12, 9)]),
    'BP1580REDSTONESB': dict(size=(170, 66), seed=15800, stones=[(48, 44, 38, 26), (104, 52, 24, 16), (140, 56, 14, 10)]),
    'BP1581REDSTONESC': dict(size=(280, 104), seed=15810, stones=[(96, 66, 78, 40), (186, 76, 34, 22), (236, 84, 20, 13), (30, 86, 16, 11)]),
    'BP1582REDSTONESD': dict(size=(140, 56), seed=15820, stones=[(46, 40, 30, 18), (96, 44, 22, 14), (124, 48, 9, 7)]),
}


def red_stones(name):
    """Ironstone of the loma: blocky lumps sunk to their shoulders in red mud, pitted and cracked, lit from the upper left, the mud cast
    dark under each and a few pebbles round them."""
    spec = STONES[name]
    W, H = spec['size']
    rnd = np.random.default_rng(spec['seed'])
    stone_ops, mud = [], []
    base = H - 8
    for cx, cy, rx, ry in spec['stones']:
        n = int(rnd.integers(7, 11))
        pts = []
        for a in np.linspace(np.pi, 2 * np.pi, n):
            k = rnd.uniform(0.78, 1.12)
            pts.append(r1([cx + rx * k * np.cos(a), min(base, cy + ry * k * np.sin(a))]))
        pts += [r1([cx + rx * rnd.uniform(0.95, 1.05), base]), r1([cx - rx * rnd.uniform(0.95, 1.05), base])]
        stone_ops.append(op('form', points=pts, along=[r1([cx - rx * 0.7, cy - ry * 0.6]), r1([cx + rx * 0.7, base])], lo=0.08, hi=0.85, width=1.3))
        for _ in range(int(rx / 5)):
            stone_ops.append(op('dot', at=r1([cx + rnd.uniform(-0.7, 0.7) * rx, cy + rnd.uniform(-0.3, 0.6) * ry]), r=float(rnd.uniform(0.6, 1.4))))
        if rx > 20:
            x0 = cx + rnd.uniform(-0.4, 0.1) * rx
            stone_ops.append(op('outline', points=[r1([x0, cy - ry * 0.7]), r1([x0 + rnd.uniform(4, 10), cy]), r1([x0 + rnd.uniform(0, 8), base - 2])], width=0.9, weight=0.8))
        mud.append(op('shadow', points=[[cx - rx - 8, base - 4], [cx + rx + 10, base - 4], [cx + rx + 14, H - 1], [cx - rx - 10, H - 1]],
                      edge=[[cx - rx - 8, base - 3], [cx + rx + 10, base - 3]], reach=7, hi=0.8))
    for _ in range(int(W / 14)):
        x = rnd.uniform(8, W - 8)
        stone_ops.append(op('form', points=woods.ring(rnd, x, base + rnd.uniform(-1, 3), rnd.uniform(2, 4.5), rnd.uniform(1.5, 3), 7), lo=0.1, hi=0.8, width=0.8, passes=2))
    mud.append(op('scribble', region=[[4, base - 2], [W - 4, base - 2], [W, H], [0, H]], density=0.5))
    return [card(W, H, spec['seed'], 'brickcut', mud), card(W, H, spec['seed'] + 1, 'copper', stone_ops)]


DRAWINGS = [
    ('BP1519BARAGUA', 'L10: los mangos de Baraguá, two trunks under one crown, in fruit.', lambda: baragua(15190)),
    ('BP1520MANGO', 'L10: a mango in fruit, a short thick trunk under a dense dome.', lambda: mango_a(15200)),
    ('BP1521MANGOB', 'L10: a smaller mango in fruit, leaning a little.', lambda: mango_b(15210)),
    ('BP1522MANGOFRUIT', 'L10: a mango lying on the ground, to take up and throw; also its picture in his hand.', lambda: mango_fruit(15220)),
    ('BP1524STAKE', "L10: the stake the boar is tied to.", lambda: stake(15240)),
    ('BP1525GRAVE', "L10: Guillermo Moncada's hidden grave, a flat stone in the grass.", lambda: grave(15250)),
    ('BP1526HIDEFRAME', 'L10: a cowhide stretched to dry on a frame of poles, in Quintín Bandera\'s camp.', lambda: hide_frame(15260)),
    ('BP1575POLEA', 'L10: a telegraph pole on the sabana, straight, its arm braced.', lambda: [pole_a(15750)]),
    ('BP1576POLEB', 'L10: a telegraph pole leaning a little, spliced low, four glasses on its arm.', lambda: [pole_b(15760)]),
    ('BP1577POLEC', 'L10: an older telegraph pole with no arm, the glasses on iron brackets.', lambda: [pole_c(15770)]),
    ('BP1578POLED', 'L10: a tall telegraph pole, its arm sagged and one glass gone, held by a stay wire.', lambda: [pole_d(15780)]),
] + [(name, "L10: red ironstone of the loma de la Risueña, sunk in its mud.", lambda name=name: red_stones(name)) for name in STONES]


def pig_entries():
    out = [(PIG + 'BODY', 'The boar: the body and its crest; a part of the Pig rig.', lambda: pig_body(15230)),
           (PIG + 'HEAD', 'The boar: the head, snout and tusk; a part of the Pig rig.', lambda: pig_head(15231))]
    for k, part in enumerate(('Ear', 'Tail', 'Foreleg', 'Hindleg')):
        out.append((PIG + part.upper(), f'The boar: its {part.lower()}; a part of the Pig rig.', lambda p=part, k=k: pig_small(15232 + k, p)))
    return out


def build(only=()):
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
    for name, note, make in pig_entries():
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **plain(margin(dense(make())))))
        entries.append({'Name': name, 'Note': note})
    write_pig_rig()
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
