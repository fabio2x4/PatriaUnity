"""L4, la Cueva de Juan Ramírez (L4_PLAN.md, DIARIO.md 12 April): the farallón over the Tacre and the cave under it, the old camp
inside, the trees the diary names, and the Tacre's cobbles, from BP460.

The rock is the San Ignacio conglomerate the site stands in: rounded cobbles set in the face in beds, the beds dipping a little.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/cave.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op, box
from hills import crown, leaf_cluster
from countryside import card, pole, plain, boxd

#--- The cave in section, in its own pixels: the floor along the foot, the vault this far over it, the rock above.
CAVE_H = 700
VAULT = 390
#--- The fire pit's ember, in BP464FIREPIT's pixels, for its Glow; drawn as tall as the lit one (BP571), so the swap keeps its stones.
EMBER_GLOW = (74, 92)


def inside(poly, x, y):
    """Whether x, y is inside the polygon, by the crossing count."""
    p = np.asarray(poly, float)
    c = False
    for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, axis=0)):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def dense(poly, n=10):
    """A region as many points along its sides, so the ops that smooth their region (hatch, scribble) keep to its corners."""
    p = np.asarray(poly, float)
    out = []
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        out += [r1(a + (b - a) * t) for t in np.linspace(0, 1, n, endpoint=False)]
    return out


def runs_in(poly, pts, inset=6):
    """The pieces of a polyline that lie inside the polygon, a few pixels clear of its edge."""
    out, cur = [], []
    for x, y in pts:
        ok = all(inside(poly, x + dx, y + dy) for dx, dy in ((0, 0), (inset, 0), (-inset, 0), (0, inset), (0, -inset)))
        if ok:
            cur.append(r1([x, y]))
        elif cur:
            if len(cur) > 2:
                out.append(cur)
            cur = []
    if len(cur) > 2:
        out.append(cur)
    return out


def beds(rnd, poly, x0, x1, y0, y1, gap=(40, 90), dip=0.07, weight=0.8):
    """Bedding lines across a face, dipping a little east, broken where the rock is worn; each with the lip's shadow under it."""
    ops, y = [], y0 + rnd.uniform(*gap) * 0.5
    while y < y1:
        xs = np.arange(x0, x1, 8.0)
        ys = y + dip * (xs - x0) + 3 * np.sin(xs / rnd.uniform(50, 120) + rnd.uniform(0, 6))
        for run in runs_in(poly, zip(xs, ys)):
            k = 0
            while k < len(run) - 3:
                j = min(len(run), k + int(rnd.integers(6, 22)))
                seg = run[k:j]
                if rnd.random() < 0.75 and len(seg) > 2:
                    ops.append(op('outline', points=seg, width=1.3, weight=weight))
                    if rnd.random() < 0.5:
                        a, b = seg[0], seg[-1]
                        ops.append(op('shadow', points=[a, b, [b[0], b[1] + 14], [a[0], a[1] + 14]], edge=[a, b], reach=12, hi=0.55))
                k = j + int(rnd.integers(1, 5))
        y += rnd.uniform(*gap)
    return ops


def cobbles(rnd, poly, x0, x1, y0, y1, n, r=(4, 11)):
    """The conglomerate's cobbles, rounded river stones set in the face, more of them in some beds than others."""
    ops = []
    for _ in range(n * 6):
        if len(ops) >= n:
            break
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        rr = rnd.uniform(*r) * (1.7 if rnd.random() < 0.08 else 1)
        if all(inside(poly, x + dx, y + dy) for dx, dy in ((rr + 4, 0), (-rr - 4, 0), (0, rr + 4), (0, -rr - 4))):
            ops.append(op('pebble', at=r1([x, y]), r=round(rr, 1), flat=round(rnd.uniform(0.55, 0.85), 2)))
    return ops


def joints(rnd, poly, x0, x1, y0, y1, n):
    """Vertical joints down the face, the cracks the rain works, a little crooked."""
    ops = []
    for x in rnd.uniform(x0, x1, n):
        ya = rnd.uniform(y0, y1 - 80)
        yb = min(y1, ya + rnd.uniform(80, 300))
        pts = [[x + rnd.normal(0, 4), y] for y in np.linspace(ya, yb, 9)]
        for run in runs_in(poly, pts):
            ops.append(op('outline', points=run, width=1.1, weight=0.9))
    return ops


def liana(rnd, top, length, sway=0.0):
    """A liana hanging off a ledge: a thin cord with a slight wave, a few leaves along it."""
    x, y = top
    pts = [r1([x + sway * t * length + 4 * np.sin(t * 7 + rnd.uniform(0, 6)), y + t * length]) for t in np.linspace(0, 1, 8)]
    ops = [op('tube', spine=pts, width=[3, 2], ribs=0)]
    for k in (2, 4, 6):
        ops += leaf_cluster(rnd, np.array(pts[k], float), 2, 12, lo=0.1, hi=0.7)
    return ops


def tuft(rnd, x, y, w):
    """Grass and a bromelia in a ledge's crack."""
    return [op('grass', line=[[x - w / 2, y], [x + w / 2, y]], spacing=[8, 16], height=[8, 22], lean=0.3)] + leaf_cluster(rnd, np.array([x, y], float), 5, 16)


def spring(x, y):
    """The machine in the rock: a ribbed pipe out of a crack, its socket weeping a thread of water down the face."""
    return [op('tube', spine=[[x - 40, y - 6], [x - 14, y], [x + 10, y + 8]], width=[14, 11], style='groove', ribs=0.4, hi=0.8, cap2='socket'),
            op('outline', points=[[x + 16, y + 14], [x + 18, y + 60], [x + 15, y + 120], [x + 19, y + 170]], width=0.9, weight=0.6)]


def cliff(seed, W=1500, H=1000):
    """The farallón over the Tacre seen from its bed: a great face of conglomerate, beds of cobbles dipping east, ledges with grass
    and bromelias, lianas off its top, a spring out of a ribbed pipe; its east end turns into shadow where the cave goes under it.
    Wider or taller than 1500x1000, the same face run on along and down."""
    rnd = np.random.default_rng(seed)
    sx = W / 1500
    crest = [[0, H], [6, 640], [30, 420], [80, 300], [150, 210], [260, 150], [420, 120], [600, 90], [800, 70], [1000, 60], [1200, 70], [1380, 50], [W, 40], [W, H]]
    if sx != 1:
        #--- The west rise keeps its size; past it the crest wanders along the whole width.
        crest = crest[:7] + [[x, round(float(60 + 30 * np.sin(x / 310.0) + 14 * np.sin(x / 97.0)), 1)] for x in np.arange(600, W, 200)] + [[W, 40], [W, H]]
    ops = [op('form', points=crest, sharp=True, fine=True, lo=0.06, hi=0.5, width=1.8)]
    ops += beds(rnd, crest, 0, W, 120, H - 20, gap=(44, 96))
    ops += cobbles(rnd, crest, 0, W, 90, H - 10, round(260 * sx * H / 1000))
    ops += joints(rnd, crest, 40, W - 40, 100, H, round(26 * sx))
    #--- The east end goes into the dark under the overhang, where the cave opens past this drawing.
    ops.append(op('hatch', region=dense([[W - 360, 70], [W - 6, 50], [W - 6, H - 4], [W - 300, H - 4]]), lo=0.1, hi=0.85, angle=72, spacing=2.6))
    ops.append(op('scribble', region=dense([[W - 140, 130], [W - 8, 110], [W - 8, H - 6], [W - 110, H - 6]]), density=0.7))
    #--- Ledges: a lit lip, its shadow, grass and a bromelia in the crack.
    ledges = ((260, 330, 160), (640, 250, 220), (1020, 380, 180), (420, 560, 140), (860, 640, 200), (1180, 210, 150))
    if sx != 1:
        ledges = ledges + tuple((x + 1500 * k, y + rnd.uniform(-60, 60), w) for k in range(1, int(sx) + 1) for x, y, w in ledges if x + 1500 * k < W - 380)
    #--- A little of the bee's insides where the face is broken open (his Bee sheet), never the same piece twice: one riveted band
    #--- bands along a bed, and under a ledge here and there a few ribs over a black hollow, each bay and band its own.
    many = 2 if sx == 1 else 4
    for k in range(many):
        for _ in range(12):
            x, y = rnd.uniform(120 + (W - 1100) * k / many, 120 + (W - 1100) * (k + 1) / many), rnd.uniform(430, H - 220)
            L = (480.0, 300.0, 380.0, 240.0)[k]
            spine = [r1([x + t * L, y + 0.07 * t * L + (14, 30, 8, 22)[k] * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 6)]
            if all(inside(crest, px, py - 60) and inside(crest, px, py + 60) for px, py in spine):
                ops.append(op('plates', spine=spine, width=(96.0, 58.0, 76.0, 110.0)[k], bands=(5, 3, 4, 6)[k], shade=0.12))
                break
    for k, i in enumerate((1, 4) if sx == 1 else (1, 4, 8, 11)):
        x, y, w = ledges[min(i, len(ledges) - 1)]
        if x > W - 500 or y + 240 > H:
            continue
        n = (5, 3, 7, 4)[k]
        ops.append(op('ribs', at=r1([x - w / 2 + 30, y + 26]), count=n, gap=round(w * (0.8, 0.5, 0.9, 0.6)[k] / n, 1), drop=(150.0, 96.0, 120.0, 180.0)[k],
                      lean=(0.2, -0.35, 0.1, -0.15)[k], bow=(0.9, 0.5, 1.1, 0.7)[k], eye=bool(k in (0, 3)), strap=bool(k in (1, 2)), band=bool(k in (0, 2))))
    for x, y, w in ledges:
        ops.append(op('shadow', points=[[x - w / 2, y], [x + w / 2, y + 4], [x + w / 2, y + 30], [x - w / 2, y + 26]], edge=[[x - w / 2, y], [x + w / 2, y + 4]], reach=24, hi=0.8))
        ops += tuft(rnd, x, y - 2, w * 0.7)
    lianas = ((170, 214, 260), (520, 112, 380), (760, 82, 300), (930, 66, 460), (1250, 64, 340))
    if sx != 1:
        lianas = lianas + tuple((x + 1500 * k, float(np.interp(x + 1500 * k, [c[0] for c in crest[1:-1]], [c[1] for c in crest[1:-1]])) + 4, L)
                                for k in range(1, int(sx) + 1) for x, _, L in lianas if x + 1500 * k < W - 300)
    for x, y, L in lianas:
        ops += liana(rnd, (x, y), L, rnd.uniform(-0.04, 0.04))
    ops += spring(700, 470)
    #--- The crest: the monte on top, scrub and a cupey's roots over the edge.
    for x in np.linspace(60, W - 40, round(12 * sx)):
        y = float(np.interp(x, [p[0] for p in crest[1:-1]], [p[1] for p in crest[1:-1]]))
        ops += [op('grass', line=[[x - 50, y + 2], [x + 50, y + 2]], spacing=[8, 14], height=[10, 30])] + leaf_cluster(rnd, np.array([x, y], float), 6, 22)
    ops.append(op('scribble', region=dense([[12, H - 40], [W - 8, H - 50], [W - 8, H - 4], [12, H - 4]]), density=0.8))
    return [card(W, H, seed, 'gris', ops)]


def ceiling_line(rnd, W, lip=None):
    """The vault's underside across a section: ragged, knobbed, higher inside than at the lip."""
    xs = np.linspace(0, W, 40)
    y = CAVE_H - VAULT + 18 * np.sin(xs / rnd.uniform(90, 160) + rnd.uniform(0, 6)) + 10 * np.sin(xs / 37 + rnd.uniform(0, 6))
    if lip is not None:
        y = y + 70 * np.clip((lip + 260 - xs) / 260, 0, 1)
    return [r1([x, v]) for x, v in zip(xs, y)]


def section(seed, W, lip=None, end=False, bays=(), plates=(), legs=1):
    """The cave in section: the rock above in heavy pen, its ragged underside with roots hanging through it, the vault's back wall
    dim behind him with the conglomerate's cobbles and beds, dark under the ceiling. lip: where the overhang ends to the west,
    open below it. end: the back of the cave closing the east side.
    bays: bays of the bee's ribs down the back wall, each (x, count, gap, drop as a share of the vault, lean, bow, eye, strap, band);
    plates: riveted bands in the rock over the vault, each (x, length, width, bands); legs: how many segmented legs hang off the
    vault. Each sheet asks for its own two or three, no two alike (Fabio, 2026-11-11: a bay every 400px was "too much and too
    repetitive", one a sheet "removed too much"; his pick, halfway)."""
    rnd = np.random.default_rng(seed)
    H = CAVE_H
    ceil = ceiling_line(rnd, W, lip)
    x0 = lip if lip is not None else 0
    #--- The back wall first, behind everything. At the mouth its west edge is the far jamb, ragged, the day past it; the light
    #--- comes in by the mouth, so the wall is paler there and darkens going in.
    if lip is not None:
        jamb = [r1([x0 + 60 + 40 * t + 14 * np.sin(t * 9 + 1), ceil[0][1] + (H - ceil[0][1]) * t]) for t in np.linspace(0, 1, 9)]
        back = [p for p in ceil if p[0] >= x0 + 60] + [[W, H]] + jamb[::-1]
    else:
        back = [[0, ceil[0][1]]] + ceil[1:] + [[W, H], [0, H]]
    ops = [op('form', points=back, sharp=True, fine=True, lo=0.12, hi=0.55, width=1.2)]
    #--- Going in, the dark builds up in thin passes laid one over the next, each starting further in, so no edge shows.
    for k, (a, lo, hi) in enumerate(((0.12, 0.05, 0.3), (0.24, 0.08, 0.35), (0.36, 0.1, 0.4), (0.48, 0.12, 0.45), (0.6, 0.15, 0.5), (0.72, 0.2, 0.55))):
        #--- At the mouth the dark builds going in; inside, the vault is as dark as the mouth's far end from its first pixel.
        xa = x0 + (W - x0) * a if lip is not None else -40 + 30 * k
        ops.append(op('hatch', region=dense([[xa, CAVE_H - VAULT - 20], [W - 2, CAVE_H - VAULT - 20], [W - 2, H - 2], [xa + 60, H - 2]]), lo=lo, hi=hi, angle=62 + 17 * k, spacing=3.4, passes=1))
    if lip is None:
        #--- The pen lights a form's west side; inside the cave that side is as dark as the rest, the dark laid on in passes that
        #--- reach less far each time, their edges wandering, so no edge of one shows.
        top = CAVE_H - VAULT - 30
        for reach, lo, hi in ((520, 0.2, 0.45), (380, 0.3, 0.6), (240, 0.45, 0.8)):
            edge = [r1([reach + 40 * np.sin(y / 57.0 + reach) + 20 * np.sin(y / 23.0), y]) for y in np.linspace(top, H - 2, 9)]
            ops.append(op('hatch', region=[[0, top]] + edge + [[0, H - 2]], lo=lo, hi=hi, angle=58, spacing=2.8))
    ops += beds(rnd, back, x0, W, CAVE_H - VAULT + 20, H, gap=(36, 70), weight=0.6)
    ops += cobbles(rnd, back, x0, W, CAVE_H - VAULT, H - 6, int((W - x0) / 9), r=(3, 8))
    ops.append(op('shadow', points=[[x0, ceil[0][1]]] + [p for p in ceil if p[0] >= x0] + [[W, ceil[-1][1] + 110], [x0, ceil[0][1] + 110]],
                  edge=[p for p in ceil if p[0] >= x0], reach=100, hi=0.95))
    cy = lambda x: float(np.interp(x, [p[0] for p in ceil], [p[1] for p in ceil]))
    for bx, n, gap, share, lean, bow, eye, strap, band in bays:
        #--- Worked dark, as everything in here: the fire and the torch bring it out. Drawn before the rock above, which covers its head.
        ops.append(op('ribs', at=r1([bx, cy(bx + n * gap / 2) + 30]), count=n, gap=gap, drop=round(min(300.0, VAULT * share), 1), lean=lean, bow=bow, eye=eye,
                      strap=strap, band=band, lo=0.4, hi=1.0))
    #--- Its legs: segmented, close-ribbed, hanging off the vault and fraying at the tip.
    for x in rnd.uniform(x0 + 120, W - 100, legs):
        L = rnd.uniform(110, 240) * VAULT / 390
        y = cy(x) - 6
        ops.append(op('tube', spine=[r1([x, y]), r1([x + rnd.uniform(-10, 10), y + L * 0.5]), r1([x + rnd.uniform(-16, 16), y + L])], width=[17, 7], style='groove',
                      ribs=0.24, hi=0.9, bands=[round(float(rnd.uniform(0.25, 0.4)), 2), round(float(rnd.uniform(0.6, 0.75)), 2)], cap2='fray'))
    #--- The rock above, cut through: solid pen to its ragged underside.
    rock =[[x0 - (40 if lip is not None else 0), 0]] + [[W, 0]] + [p for p in reversed(ceil) if p[0] >= x0] + ([[x0 - 40, ceil[0][1] - 40]] if lip is not None else [])
    ops.append(op('form', points=rock, sharp=True, lo=0.55, hi=1.0, passes=5, spacing=2.2, width=2.4, rim=0.1))
    ops.append(op('scribble', region=dense([[x0 + 40, 4], [W - 4, 4], [W - 4, CAVE_H - VAULT - 90], [x0 + 40, CAVE_H - VAULT - 120]]), density=0.9))
    ops += cobbles(rnd, rock, x0, W, 30, CAVE_H - VAULT - 40, int((W - x0) / 30), r=(4, 10))
    #--- Its abdomen in the rock over the vault: riveted bands following the ceiling, light in the black.
    for px, L, wd, n in plates:
        up = wd / 2 + 60
        ops.append(op('plates', spine=[r1([x, cy(x) - up - 16 * np.sin(np.pi * (x - px) / L)]) for x in np.linspace(px, px + L, 6)], width=wd, bands=n, shade=0.45))
    #--- Knobs and roots hanging through the vault, from the monte over the cliff.
    for p in ceil[2:-2:3]:
        if p[0] < x0 + 20:
            continue
        x, y = p
        ops.append(op('form', points=[r1([x - 9, y - 4]), r1([x + 9, y - 4]), r1([x + 3, y + rnd.uniform(10, 26)])], lo=0.5, hi=1.0))
        if rnd.random() < 0.45:
            ops += [op('root', start=r1([x + 2, y + 4]), angle=float(rnd.uniform(84, 96)), length=float(rnd.uniform(60, 180)), width=1.4, depth=2)]
    if lip is not None:
        #--- The outer face at the lip, lit and ragged, cobbles in it, the overhang's foot breaking off under it.
        face = [r1([x0 - 40 + 22 * np.sin(t * 11) + 30 * t, ceil[0][1] * t]) for t in np.linspace(0, 1, 12)]
        ops.append(op('form', points=[[x0 + 60, 0], [x0 + 60, ceil[0][1] - 20]] + face[::-1], sharp=True, lo=0.05, hi=0.5))
        ops += cobbles(rnd, [[x0 - 40, 0], [x0 + 60, 0], [x0 + 60, ceil[0][1] - 20], [x0 - 30, ceil[0][1]]], x0 - 40, x0 + 60, 10, ceil[0][1] - 20, 14)
        for k in range(5):
            ops += liana(rnd, (x0 - 20 + k * 22, ceil[0][1] - 34), rnd.uniform(60, 200), rnd.uniform(-0.03, 0.03))
    if end:
        ops.append(op('scribble', region=dense([[W - 160, CAVE_H - VAULT - 30], [W - 4, CAVE_H - VAULT - 40], [W - 4, H - 4], [W - 60, H - 4], [W - 80, CAVE_H - VAULT + 80]]), density=1.0))
    return [card(W, H, seed, 'gris', ops)]


def old_shelter(seed):
    """The campamento antiguo: an old lean-to of the Guerra Grande, four horquetas, one fallen, the ridge pole sagging, two rotted yaguas
    still hanging on it, a third on the ground."""
    rnd = np.random.default_rng(seed)
    W, H = 400, 250
    G = H - 6
    ops = [op('scribble', region=[[10, G - 8], [W - 10, G - 8], [W, H], [0, H]], density=0.6)]
    #--- The yagua fallen flat, under the rest.
    ops.append(op('form', points=[[150, G - 2], [168, G - 16], [300, G - 20], [330, G - 8], [312, G]], lo=0.15, hi=0.6, angle=10))
    for x, top, lean in ((60, 70, 0.02), (210, 52, -0.01), (350, 90, 0.04)):
        ops.append(pole(rnd, [x, G], [x + lean * 200, top], 9, ribs=0.5, style='groove', hi=0.7))
        ops.append(op('outline', points=[[x + lean * 200 - 10, top - 14], [x + lean * 200, top], [x + lean * 200 + 10, top - 16]], width=2.2, weight=1.0))
    #--- The fourth, fallen across the floor.
    ops.append(pole(rnd, [240, G - 4], [395, G - 30], 8, ribs=0.5, style='groove', hi=0.7))
    ops.append(pole(rnd, [48, 66], [370, 96], 7, ribs=0.4, style='groove', hi=0.7, cap2='fray'))
    #--- Two yaguas still hanging off the pole: long stiff sheaths, split and frayed at their feet, their fibres running down them.
    for xa, w, yh in ((84, 46, 130), (150, 38, 100), (226, 44, 112)):
        y0 = 66 + (xa - 48) * 0.09
        pts = [r1([xa, y0]), r1([xa + w, y0 + 3]), r1([xa + w + 4, y0 + yh * 0.6]), r1([xa + w - 6, y0 + yh]), r1([xa + w * 0.5, y0 + yh - 12]),
               r1([xa + 8, y0 + yh + 4]), r1([xa - 2, y0 + yh * 0.55])]
        ops.append(op('form', points=pts, sharp=True, along=[r1([xa + w / 2, y0]), r1([xa + w / 2 + 2, y0 + yh])], lo=0.12, hi=0.65))
        for f in (0.3, 0.6):
            ops.append(op('outline', points=[r1([xa + w * f, y0 + yh * 0.4]), r1([xa + w * f + 2, y0 + yh * 0.95])], width=0.9))
    return [card(W, H, seed, 'brown', ops)]


def fire_pit(seed):
    """The fire pit of three stones nearly out: ash between them, charred sticks laid in, red coals still alive under them, a thread of
    smoke going up. Three cards: stones, sticks and smoke on gris, the coals on rojo, their hearts on ocre."""
    rnd = np.random.default_rng(seed)
    W, H = 150, 110
    G = H - 4
    ops = [op('scribble', region=[[30, G - 14], [120, G - 14], [130, G], [20, G]], density=0.5),
           op('hatch', region=[[34, G - 10], [116, G - 12], [122, G], [28, G]], lo=0.2, hi=0.5, spacing=3)]
    #--- The smoke, puffs going up off the coals, smaller and fainter as they rise and drift.
    for k in range(6):
        u = k / 5
        cx, cy, r = 76 + 10 * np.sin(k * 1.3) + u * 14, G - 30 - u * (G - 44), 7 - 4 * u
        ops.append(op('form', points=[r1([cx + r * np.cos(a) * rnd.uniform(0.8, 1.2), cy + r * 0.6 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 8)[:-1]],
                      lo=0.0, hi=0.1, passes=1, width=0.5 + 0.4 * (1 - u)))
    for a, b in (([40, G - 6], [104, G - 26]), ([46, G - 24], [110, G - 8]), ([60, G - 4], [92, G - 30])):
        ops.append(op('tube', spine=[a, b], width=6, ribs=0, hi=1.0, cap2='fray'))
    for x, y, r in ((24, G - 14, 16), (126, G - 16, 17), (76, G - 8, 12)):
        ops.append(op('form', points=[r1([x + r * np.cos(t) * rnd.uniform(0.9, 1.1), y + r * 0.8 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 10)[:-1]], lo=0.08, hi=0.75))
    #--- The coals, among the sticks' ends where they burnt down.
    coals, hearts = [], []
    for x, y, r in ((50, G - 13, 9), (66, G - 18, 10), (86, G - 17, 10), (101, G - 12, 9), (76, G - 25, 7)):
        coals.append(op('form', points=[r1([x + r * np.cos(t) * rnd.uniform(0.85, 1.1), y + r * 0.7 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 8)[:-1]], lo=0.02, hi=0.35, passes=1))
        hearts.append(op('form', points=[r1([x + r * 0.45 * np.cos(t), y - 1 + r * 0.3 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 7)[:-1]], lo=0.0, hi=0.1, passes=1, width=0.6))
    return [card(W, H, seed, 'gris', ops), card(W, H, seed + 1, 'rojo', coals), card(W, H, seed + 2, 'ocre', hearts)]


def yaguas(seed):
    """Yaguas laid flat on the floor, curling at their edges, dry leaves heaped on them: the old camp's bed."""
    rnd = np.random.default_rng(seed)
    W, H = 320, 58
    G = H - 4
    ops = []
    for x in (6, 96, 186):
        ops.append(op('form', points=[[x, G], [x + 6, G - 14], [x + 120, G - 18], [x + 132, G - 4], [x + 118, G]], lo=0.1, hi=0.55, angle=6))
        ops.append(op('outline', points=[[x + 10, G - 12], [x + 60, G - 15], [x + 118, G - 14]], width=0.9))
    for _ in range(60):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(G - 30, G - 10)
        a = rnd.uniform(0, np.pi)
        L = rnd.uniform(8, 16)
        d = np.array([np.cos(a), np.sin(a) * 0.4]) * L
        n = np.array([-d[1], d[0]]) * 0.35
        c = np.array([x, y])
        ops.append(op('form', points=[r1(c - d), r1(c + n), r1(c + d), r1(c - n)], lo=0.1, hi=0.7, passes=1, width=0.8))
    return [card(W, H, seed, 'brown', ops)]


def leaf_bed(seed):
    """A heap of dry leaves gathered for a bed: 'Cojo hojas secas para mi cama'."""
    rnd = np.random.default_rng(seed)
    W, H = 240, 54
    G = H - 4
    ops = [op('scribble', region=[[16, G - 6], [W - 16, G - 6], [W - 6, G], [6, G]], density=0.5)]
    for _ in range(130):
        x = rnd.uniform(14, W - 14)
        top = G - 38 * np.sin(np.pi * (x - 10) / (W - 20)) ** 0.7
        y = rnd.uniform(top, G - 4)
        a = rnd.uniform(0, np.pi)
        L = rnd.uniform(7, 14)
        d = np.array([np.cos(a), np.sin(a) * 0.45]) * L
        n = np.array([-d[1], d[0]]) * 0.4
        c = np.array([x, y])
        ops.append(op('form', points=[r1(c - d), r1(c + n), r1(c + d), r1(c - n)], lo=0.05, hi=0.6, passes=1, width=0.8))
    return [card(W, H, seed, 'ocre', ops)]


def cupey(seed):
    """A cupey behind (0.85-0.95), 'de piña estrellada': a thick trunk let down on its own aerial roots, a dense crown of big round
    leathery leaves, the green fruit split open into stars."""
    rnd = np.random.default_rng(seed)
    W, H = 580, 640
    cx = W / 2
    ops = [op('tube', spine=[[cx, H + 6], [cx - 8, 470], [cx + 10, 330]], width=[58, 44], style='groove', ribs=0.5, hi=0.75)]
    for dx, top in ((-70, 300), (-120, 260), (60, 310), (110, 280), (-30, 340)):
        ops.append(op('tube', spine=[[cx + dx * 0.3, top], [cx + dx * 0.8, (top + H) / 2], [cx + dx, H + 4]], width=[6, 9], ribs=0.35, style='groove', hi=0.7))
    for ex, ey in ((-200, 230), (-80, 170), (90, 160), (210, 220)):
        ops.append(op('tube', spine=[[cx + 10, 340], r1([cx + ex * 0.5, 280]), r1([cx + ex, ey])], width=[24, 12], style='groove', ribs=0.5, hi=0.75))
    lumps = [(150, 210, 110, 70), (280, 150, 130, 80), (420, 200, 120, 72), (220, 270, 120, 56), (370, 280, 110, 52)]
    ops += crown(rnd, lumps, 0, 0.1, 0.8)
    #--- The leaves: big, round, thick, each its own form shaded about its midrib.
    for cx_, cy_, rx, ry in lumps:
        for _ in range(9):
            a = rnd.uniform(0, 2 * np.pi)
            c = np.array([cx_ + rx * 0.9 * np.cos(a), cy_ + ry * 0.9 * np.sin(a)])
            s = rnd.uniform(14, 22)
            ops.append(op('form', points=[r1(c + s * np.array([np.cos(t), 0.8 * np.sin(t)])) for t in np.linspace(0, 2 * np.pi, 9)[:-1]], lo=0.1, hi=0.7, passes=2, width=0.9))
    for x, y in ((190, 300), (330, 320), (450, 260), (250, 230)):
        ops.append(op('port', at=[x, y], r=7, ribbed=True))
        for t in np.linspace(0, 2 * np.pi, 8)[:-1]:
            ops.append(op('outline', points=[r1([x + 7 * np.cos(t), y + 7 * np.sin(t)]), r1([x + 13 * np.cos(t), y + 13 * np.sin(t)])], width=1.0))
    return [card(W, H, seed, 'turquesa', ops)]


def baga(seed):
    """A bagá on the Tacre's bank, 'bagás altos a la orilla': its foot swollen in buttresses, a smooth grey trunk, a crown of oval
    leaves, a few heart-shaped fruit."""
    rnd = np.random.default_rng(seed)
    W, H = 460, 600
    cx = W / 2
    ops = []
    ops.append(op('tube', spine=[[cx, H + 4], [cx + 6, 420], [cx - 4, 300], [cx + 8, 230]], width=[40, 28], style='groove', ribs=0.6, hi=0.8))
    #--- The swollen foot: buttresses flaring out of the trunk into the wet bank, over it.
    for dx in (-1, 1):
        ops.append(op('tube', spine=[[cx + dx * 8, H - 90], [cx + dx * 30, H - 30], [cx + dx * 62, H + 2]], width=[16, 10], style='groove', ribs=0.5, hi=0.75))
    ops.append(op('scribble', region=dense([[cx - 70, H - 10], [cx + 70, H - 10], [cx + 76, H - 1], [cx - 76, H - 1]]), density=0.7))
    for ex, ey in ((-170, 170), (-60, 120), (70, 110), (180, 160)):
        ops.append(op('tube', spine=[[cx + 8, 250], r1([cx + ex * 0.5, 200]), r1([cx + ex, ey])], width=[18, 9], style='groove', ribs=0.5, hi=0.75))
    lumps = [(120, 150, 90, 60), (230, 100, 110, 66), (350, 140, 95, 60), (180, 200, 90, 46), (300, 210, 90, 44)]
    ops += crown(rnd, lumps, 9, 0.08, 0.75)
    for x, y in ((160, 230), (290, 240), (360, 190)):
        ops.append(op('form', points=[[x - 9, y], [x, y - 6], [x + 9, y], [x + 6, y + 12], [x, y + 18], [x - 6, y + 12]], lo=0.1, hi=0.6))
    return [card(W, H, seed, 'turquesa', ops)]


def orange_tree(seed):
    """A naranja agria at the house: a short trunk, a round crown of glossy leaves, the sour oranges hanging; the fruit on ocre, stacked."""
    rnd = np.random.default_rng(seed)
    W, H = 380, 420
    cx = W / 2
    ops = [op('tube', spine=[[cx, H + 4], [cx - 6, 300], [cx + 4, 230]], width=[26, 20], style='groove', ribs=0.5, hi=0.75)]
    for ex, ey in ((-110, 170), (0, 120), (110, 170)):
        ops.append(op('tube', spine=[[cx + 4, 240], r1([cx + ex * 0.5, 200]), r1([cx + ex, ey])], width=[12, 7], style='groove', ribs=0.5, hi=0.75))
    lumps = [(110, 170, 80, 60), (190, 120, 100, 66), (270, 170, 80, 60), (190, 210, 110, 52)]
    ops += crown(rnd, lumps, 8, 0.12, 0.8)
    fruit = []
    for _ in range(14):
        a = rnd.uniform(0, 2 * np.pi)
        cx_, cy_, rx, ry = lumps[int(rnd.integers(0, 4))]
        fruit.append(op('ball', at=r1([cx_ + rx * 0.8 * np.cos(a), cy_ + ry * 0.8 * np.sin(a)]), r=round(rnd.uniform(6, 9), 1)))
    return [card(W, H, seed, 'turquesa', ops), card(W, H, seed + 1, 'ocre', fruit)]


def riverbed_cobbles(seed, W=1600, H=72):
    """The Tacre's dry bed: rounded cobbles, big and small, lying over each other along his line, sand between; repeats."""
    rnd = np.random.default_rng(seed)
    G = H - 4
    ops = [op('hatch', region=[[-20, G - 20], [W + 20, G - 22], [W + 20, H], [-20, H]], lo=0.05, hi=0.3, spacing=3.2, angle=8)]
    for _ in range(int(W / 6)):
        x, y = rnd.uniform(-30, W + 30), rnd.uniform(G - 26, G - 4)
        r = rnd.uniform(3, 10) * (1.8 if rnd.random() < 0.06 else 1)
        for dx in ([0, W] if x < 40 else [0, -W] if x > W - 40 else [0]):
            ops.append(op('pebble', at=r1([x + dx, y]), r=round(r, 1), flat=round(rnd.uniform(0.5, 0.8), 2)))
    return [card(W, H, seed, 'gris', ops)]


def room(H, V, make, *a, **kw):
    """A section drawn with a room V high in a sheet H high: the rock over it is H - V, whatever the floor under it does."""
    global CAVE_H, VAULT
    was = CAVE_H, VAULT
    CAVE_H, VAULT = H, V
    try:
        return make(*a, **kw)
    finally:
        CAVE_H, VAULT = was


def tall(make, *a, **kw):
    """A section drawn with a room 700 high in a sheet 1000 high, for the chamber, whose floor falls and climbs under one vault."""
    return room(1000, 700, make, *a, **kw)


#--- The tall sections' seeds, by drawing, so the level finds the vault's underside under a sheet (vault_at).
TALL = {'BP594CHAMBER': 4941, 'BP596CHAMBERB': 4961, 'BP630INNERA': 6301, 'BP631INNERB': 6311, 'BP632INNERC': 6321, 'BP633INNERD': 6331}

#--- The deeper galleries' sections (Fabio, 2026-11-12): each as high as the floor under it falls, the chute's above all.
#--- Name: (seed, sheet height, room height).
DEEP = {'BP686DEEPA': (6861, 1100, 800), 'BP687DEEPB': (6871, 1400, 1100), 'BP688DEEPC': (6881, 1300, 1000), 'BP689DEEPD': (6891, 1300, 1000),
        'BP690DEEPE': (6901, 1100, 800)}


def sheet_height(name):
    """How high a vault sheet is: a deep one's own, else the tall sections' 1000."""
    return DEEP[name][1] if name in DEEP else 1000


def vault_at(name, u):
    """The vault's underside in a tall or deep section's own pixels, u along it: what hangs from the roof is hung from this."""
    if name in DEEP:
        seed, H, V = DEEP[name]
        line = room(H, V, ceiling_line, np.random.default_rng(seed), 1500)
    else:
        line = tall(ceiling_line, np.random.default_rng(TALL[name]), 1500)
    return float(np.interp(u, [q[0] for q in line], [q[1] for q in line]))


def vault_cap(seed, W=1500, H=700):
    """The rock over a vault sheet, laid above it where the view rises higher than the sheet goes: solid pen with cobbles, its foot
    ragged into the sheet's own rock."""
    rnd = np.random.default_rng(seed)
    foot = [r1([x, H - 4 - rnd.uniform(0, 30)]) for x in np.linspace(W, 0, 16)]
    poly = [[0, 0], [W, 0]] + foot
    ops = [op('form', points=poly, sharp=True, lo=0.55, hi=1.0, passes=5, spacing=2.2, width=0.0, rim=0.1)]
    ops.append(op('scribble', region=dense([[20, 10], [W - 20, 10], [W - 20, H - 60], [20, H - 60]]), density=0.9))
    ops += cobbles(rnd, poly, 0, W, 20, H - 40, int(W / 30), r=(4, 10))
    return [card(W, H, seed, 'gris', ops)]


def stalagmite(seed, W, H, cones):
    """Stalagmites standing on the cave floor, pale calcite: each cone (middle, top, half width at the foot) swollen in rings where
    the drip built it, its tip blunt, wet dark at the foot. Never touching the canvas but at its foot."""
    rnd = np.random.default_rng(seed)
    G = H - 4
    ops = [op('scribble', region=dense([[8, G - 7], [W - 8, G - 7], [W - 4, G], [4, G]]), density=0.6)]
    for cx, top, b in sorted(cones, key=lambda c: c[1]):
        n = max(4, int((G - top) / 26))
        west, east, lean = [], [], rnd.uniform(-0.05, 0.05)
        for k in range(n + 1):
            t = k / n
            y = G - (G - top) * t
            half = b * (1 - t) ** rnd.uniform(0.75, 1.0) + 3 + (2.5 * np.sin(k * 2.1 + cx) if 0 < k < n else 0)
            mid = cx + lean * (G - y)
            west.append(r1([mid - half, y]))
            east.append(r1([mid + half, y]))
        ops.append(op('form', points=west + east[::-1], fine=True, lo=0.06, hi=0.62, width=1.3))
        #--- The rings the drip left, sagging across it.
        for k in range(1, n):
            if rnd.random() < 0.7:
                a, c = west[k], east[k]
                ops.append(op('outline', points=[a, r1([(a[0] + c[0]) / 2, a[1] + 4 + rnd.uniform(0, 3)]), c], width=0.9, weight=0.6))
        ops.append(op('scribble', region=dense([[cx - b, G - 6], [cx + b, G - 6], [cx + b + 4, G], [cx - b - 4, G]]), density=0.5))
    return [card(W, H, seed, 'papel', ops)]


def column(seed, W=150, H=410):
    """A column where a stalactite met its stalagmite, standing behind his line: waisted, fluted, its head and foot spreading; its
    head goes up into the dark, ragged."""
    rnd = np.random.default_rng(seed)
    G = H - 4
    cx = W / 2
    west, east = [], []
    for k, t in enumerate(np.linspace(0, 1, 15)):
        y = G - (G - 8) * t
        half = 20 + 36 * abs(2 * t - 1) ** 2.2 + 4 * np.sin(k * 1.9) + rnd.uniform(-2, 2)
        mid = cx + 6 * np.sin(t * 3.1)
        west.append(r1([mid - half, y + (rnd.uniform(-10, 6) if k == 14 else 0)]))
        east.append(r1([mid + half, y + (rnd.uniform(-6, 10) if k == 14 else 0)]))
    ops = [op('form', points=west + east[::-1], fine=True, lo=0.1, hi=0.7, width=1.4)]
    for dx in (-0.45, -0.1, 0.3):
        ops.append(op('outline', points=[r1([cx + 6 * np.sin(t * 3.1) + dx * (20 + 36 * abs(2 * t - 1) ** 2.2), G - (G - 8) * t]) for t in np.linspace(0.08, 0.92, 9)],
                      width=0.9, weight=0.6))
    ops.append(op('scribble', region=dense([[cx - 60, G - 8], [cx + 60, G - 8], [cx + 64, G], [cx - 64, G]]), density=0.6))
    return [card(W, H, seed, 'gris', ops)]


def stalactites(seed, W, H, n):
    """Stalactites hanging in front of him out of the top of the view, dark against the cave: teeth of every length off a ragged
    root of rock, a drop at the longest tips."""
    rnd = np.random.default_rng(seed)
    xs = np.linspace(44, W - 44, n) + rnd.uniform(-20, 20, n)
    #--- The rock they hang from: its top ragged too, well above anything the view shows.
    top = [r1([x, 10 + rnd.uniform(0, 26)]) for x in np.linspace(6, W - 6, 9)]
    under = [r1([x, 70 + rnd.uniform(-14, 18)]) for x in np.linspace(W - 6, 6, 9)]
    ops = [op('form', points=top + under, lo=0.5, hi=1.0, passes=4, spacing=2.4, width=1.8)]
    for x in xs:
        L = rnd.uniform(0.3, 1.0) * (H - 90)
        b = rnd.uniform(9, 20)
        sway = rnd.uniform(-8, 8)
        west = [r1([x - b * (1 - t) ** 0.8 - 2 + sway * t, 62 + L * t]) for t in np.linspace(0, 1, 6)]
        east = [r1([x + b * (1 - t) ** 0.8 + 2 + sway * t, 62 + L * t]) for t in np.linspace(0, 1, 6)]
        ops.append(op('form', points=west + east[::-1], lo=0.45, hi=1.0, passes=4, spacing=2.4, width=1.5))
        for t in (0.3, 0.55, 0.78):
            if rnd.random() < 0.6:
                ops.append(op('outline', points=[r1([x - b * (1 - t) ** 0.8 + sway * t, 62 + L * t]), r1([x + sway * t, 66 + L * t]), r1([x + b * (1 - t) ** 0.8 + sway * t, 62 + L * t])],
                              width=0.8, weight=0.5))
    return [card(W, H, seed, 'gris', ops)]


#--- Where the liana hangs in each root knot's drawing, and how far its head goes up into the rock over the vault.
KNOT_FORKS = {'BP639ROOTKNOT': (75, 164), 'BP640ROOTKNOTB': (64, 84)}
KNOT_HEAD = 16


def root_knot(seed, W, H, fork, n):
    """Roots of the monte come down through the vault and grown into one knot: thick strands out of the rock, twisting together to
    a fork a liana hangs from, rootlets off them. The cave's limb for a rope."""
    rnd = np.random.default_rng(seed)
    fx, fy = fork
    ops = []
    for k, x in enumerate(np.linspace(18, W - 18, n) + rnd.uniform(-8, 8, n)):
        y0 = rnd.uniform(4, 22)
        w0 = rnd.uniform(9, 17)
        mid = [r1([x + (fx - x) * t + 9 * np.sin(t * 5 + k), y0 + (fy - y0) * t]) for t in (0.3, 0.6, 0.85)]
        ops.append(op('tube', spine=[r1([x, y0])] + mid + [r1([fx + rnd.uniform(-4, 4), fy])], width=[w0, w0 * 0.8, w0 * 0.55], style='groove', ribs=0.45, hi=0.8))
        for p in mid[:2]:
            if rnd.random() < 0.7:
                ops.append(op('root', start=p, angle=float(rnd.uniform(60, 120)), length=float(rnd.uniform(24, 70)), width=1.2, depth=2))
    #--- The knot itself, a burl the strands grew into, and the stub the liana is on.
    ops.append(op('form', points=[r1([fx + 15 * np.cos(a) * rnd.uniform(0.85, 1.15), fy - 4 + 11 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], lo=0.2, hi=0.85))
    ops.append(op('tube', spine=[r1([fx, fy]), r1([fx + 2, fy + 12])], width=[7, 5], style='groove', ribs=0.4, hi=0.8))
    return [card(W, H, seed, 'brown', ops)]


#--- The flowstone down the river's far wall: as wide and tall as what holds him.
FLOW_W, FLOW_H = 74, 340


def flowstone(seed):
    """Flowstone down the river's far wall, calcite run in folds from the rim into the water: it fills its canvas, since the whole
    of it is solid, its west edge in scallops a few pixels deep, its flutes running down."""
    rnd = np.random.default_rng(seed)
    W, H = FLOW_W, FLOW_H
    west = [r1([3 + 4 * abs(np.sin(y / 31.0 + 1)) + rnd.uniform(0, 2), y]) for y in np.linspace(2, H - 2, 15)]
    ops = [op('form', points=[[W - 1, 1]] + west + [[W - 1, H - 1]], fine=True, lo=0.06, hi=0.6, width=1.4)]
    for x in (18, 34, 50, 64):
        y0, y1 = rnd.uniform(6, 60), rnd.uniform(H * 0.6, H - 10)
        ops.append(op('outline', points=[r1([x + 3 * np.sin(y / 40.0 + x), y]) for y in np.linspace(y0, y1, 8)], width=0.9, weight=0.6))
    #--- The folds' hems, sagging across it.
    for y in rnd.uniform(40, H - 40, 5):
        ops.append(op('outline', points=[r1([8, y]), r1([W * 0.5, y + 7]), r1([W - 6, y + 2])], width=0.9, weight=0.5))
    return [card(W, H, seed, 'papel', ops)]


def mirrored(cards):
    """A drawing turned east for west: every point, spine and region flipped across its own width, stroke angles with them; the
    pen still lights it from the upper left, so only the shapes turn."""
    out = []
    for c in cards:
        W = c['Size'][0]
        ops = []
        for o in c['Ops']:
            o = dict(o)
            for k in ('Points', 'Spine', 'Region', 'Edge', 'Path', 'Line', 'Along'):
                if k in o:
                    o[k] = [[round(W - x, 1), y] for x, y in o[k]]
            for k in ('At', 'Start'):
                if k in o:
                    o[k] = [round(W - o[k][0], 1), o[k][1]]
            if 'Angle' in o:
                o['Angle'] = round(180 - o['Angle'], 1)
            if o['Op'] == 'ribs':
                #--- A bay runs east from its first rib: turned, its first rib is the one that was last, and its lean the other way.
                o['At'] = [round(o['At'][0] - o['Count'] * o['Gap'], 1), o['At'][1]]
                o['Lean'] = -o['Lean']
            ops.append(o)
        out.append(dict(c, Ops=ops))
    return out


DRAWINGS = [
    ('BP460CLIFF', 'L4: the farallón over the Tacre from its bed, conglomerate in dipping beds, ledges, lianas, a spring out of a ribbed pipe; its east end into the cave\'s dark.',
     lambda: cliff(4601), {}),
    ('BP579CLIFFLONG', 'L4: the farallón the whole length of the Tacre\'s arm, down to its bed, the same face run on to the cave\'s dark.',
     lambda: cliff(4601, W=3600, H=1320), {}),
    ('BP461CAVEMOUTH', 'L4: the cave in section at its mouth: the overhang\'s lit lip and lianas, the rock above in heavy pen, the vault behind him, roots through it.',
     lambda: section(4611, 1400, lip=120, bays=[(760, 5, 34.0, 0.45, 0.15, 0.9, False, True, True)], plates=[(420, 260, 50.0, 3), (1060, 240, 72.0, 4)], legs=1), {}),
    ('BP462CAVE', 'L4: the cave in section inside, the campamento antiguo\'s vault: rock above, roots hanging, the back wall dim with cobbles; the back gallery (BP576) goes on east.',
     lambda: section(4621, 1500, bays=[(280, 4, 46.0, 0.7, -0.2, 1.0, False, True, False), (980, 6, 38.0, 0.5, 0.25, 0.7, True, False, True)], plates=[(560, 320, 60.0, 3)], legs=2), {}),
    ('BP463OLDSHELTER', 'L4: the campamento antiguo, an old lean-to of the Guerra Grande in the cave: horquetas, one fallen, the pole sagging, rotted yaguas.',
     lambda: old_shelter(4631), {}),
    ('BP594CHAMBER', 'L4: the chamber past the cleft, in section, taller than the cave: rock above, roots through the vault, the far wall dim; he lands in it through the cleft after the night.', lambda: tall(section, 4941, 1500, bays=[(380, 8, 30.0, 0.3, -0.3, 0.5, False, False, True), (1050, 4, 52.0, 0.42, 0.2, 1.0, True, True, False)], plates=[(690, 300, 70.0, 4)], legs=1), {}),
    ('BP596CHAMBERB', 'L4: the chamber past the cleft, its east half over the root climb, as BP594 from another seed.', lambda: tall(section, 4961, 1500, bays=[(300, 5, 40.0, 0.36, 0.3, 0.8, False, True, True)], plates=[(760, 440, 90.0, 5)], legs=2), {}),
    ('BP595CHAMBERMOUTH', 'L4: the mouth of the chamber opening east onto the river bank, the cave mouth drawing turned: the overhang with its lit lip, lianas, the day past it.',
     lambda: mirrored(tall(section, 4951, 900, lip=120, plates=[(450, 260, 56.0, 3)], legs=1)), {}),
    ('BP630INNERA', 'L4: the inner galleries in section, over the way down and the flooded sima; tall, as the chamber.',
     lambda: tall(section, 6301, 1500, bays=[(520, 6, 36.0, 0.34, 0.2, 0.9, True, False, True)], plates=[(980, 280, 64.0, 3)], legs=2), {}),
    ('BP631INNERB', 'L4: the inner galleries in section, over the jammed trunk and its sima.',
     lambda: tall(section, 6311, 1500, bays=[(240, 3, 58.0, 0.4, -0.25, 1.1, False, True, False), (1120, 5, 32.0, 0.3, 0.1, 0.6, False, False, True)], legs=1), {}),
    ('BP632INNERC', 'L4: the inner galleries in section, over the river inside the rock.',
     lambda: tall(section, 6321, 1500, bays=[(700, 7, 28.0, 0.28, -0.1, 0.7, True, True, False)], plates=[(200, 360, 80.0, 5), (1150, 220, 50.0, 3)], legs=1), {}),
    ('BP633INNERD', 'L4: the inner galleries in section, from the river\'s far wall to the tiers down to the mouth.',
     lambda: tall(section, 6331, 1500, bays=[(900, 4, 48.0, 0.38, 0.3, 1.0, False, True, True)], plates=[(380, 300, 66.0, 4)], legs=2), {}),
    ('BP686DEEPA', 'L4: the deeper galleries in section, over the way to the chute\'s lip; the room higher, as the floor starts to go.',
     lambda: room(*DEEP['BP686DEEPA'][1:], section, DEEP['BP686DEEPA'][0], 1500, bays=[(620, 5, 40.0, 0.3, 0.15, 0.8, False, True, True)], plates=[(240, 300, 64.0, 4)], legs=1), {}),
    ('BP687DEEPB', 'L4: the deeper galleries in section over the chute: a hall as high as the slope falls, the back wall going down with it.',
     lambda: room(*DEEP['BP687DEEPB'][1:], section, DEEP['BP687DEEPB'][0], 1500, bays=[(300, 7, 34.0, 0.25, -0.2, 0.7, True, False, True), (1080, 4, 50.0, 0.3, 0.25, 1.0, False, True, False)], plates=[(700, 380, 84.0, 5)], legs=2), {}),
    ('BP688DEEPC', 'L4: the deeper galleries in section over the low gallery at the chute\'s foot and the boarded way.',
     lambda: room(*DEEP['BP688DEEPC'][1:], section, DEEP['BP688DEEPC'][0], 1500, bays=[(840, 6, 36.0, 0.28, 0.1, 0.9, False, True, True)], plates=[(260, 280, 60.0, 3)], legs=1), {}),
    ('BP689DEEPD', 'L4: the deeper galleries in section over the ladder and the high ground it reaches.',
     lambda: room(*DEEP['BP689DEEPD'][1:], section, DEEP['BP689DEEPD'][0], 1500, bays=[(1000, 5, 44.0, 0.3, -0.15, 1.0, True, False, True)], plates=[(380, 320, 70.0, 4)], legs=2), {}),
    ('BP690DEEPE', 'L4: the deeper galleries in section over the high ground and the tiers back up to the galleries\' level.',
     lambda: room(*DEEP['BP690DEEPE'][1:], section, DEEP['BP690DEEPE'][0], 1500, bays=[(420, 4, 52.0, 0.36, 0.2, 1.1, False, False, True)], plates=[(980, 260, 56.0, 3)], legs=1), {}),
    ('BP691VAULTCAP', 'L4: the rock over a vault sheet, laid above each where the view rises past its top (2026-11-12, the view over him).', lambda: vault_cap(6911), {}),
    ('BP634STALAGMITE', 'L4: a stalagmite on the inner galleries\' floor, pale calcite in rings; scenery.', lambda: stalagmite(6341, 90, 170, [(44, 10, 26)]), {}),
    ('BP635STALAGMITEB', 'L4: three stalagmites grown together, the tallest leaning; scenery.',
     lambda: stalagmite(6351, 170, 250, [(60, 12, 30), (112, 96, 24), (30, 150, 18)]), {}),
    ('BP636STALAGMITEC', 'L4: two low stalagmites, stubby; scenery.', lambda: stalagmite(6361, 130, 110, [(40, 22, 24), (92, 48, 22)]), {}),
    ('BP637COLUMN', 'L4: a column behind his line in the inner galleries, where a stalactite met its stalagmite; its head ragged in the dark.', lambda: column(6371), {}),
    ('BP638STALACTITES', 'L4: stalactites hanging in front out of the top of the view, dark teeth of every length.', lambda: stalactites(6381, 460, 420, 7), {}),
    ('BP645STALACTITESB', 'L4: stalactites in front, a shorter cluster of four.', lambda: stalactites(6451, 300, 330, 4), {}),
    ('BP639ROOTKNOT', 'L4: roots through the vault grown into a knot over the flooded sima; a liana hangs from its fork (KNOT_FORKS).',
     lambda: root_knot(6391, 150, 180, KNOT_FORKS['BP639ROOTKNOT'], 5), {}),
    ('BP640ROOTKNOTB', 'L4: a shorter knot of roots through the vault, the second liana\'s.', lambda: root_knot(6401, 130, 100, KNOT_FORKS['BP640ROOTKNOTB'], 4), {}),
    ('BP646FLOWSTONE', 'L4: flowstone down the far wall of the river inside, solid from the rim into the water: what a swimmer meets, and the lip a jump off the trunk catches.',
     lambda: flowstone(6461), {}),
    ('BP464FIREPIT', 'L4: the fire pit of three stones in the cave nearly out: ash, charred sticks, red coals, a thread of smoke; its ember is the Glow at EMBER_GLOW.', lambda: fire_pit(4641), {}),
    ('BP465YAGUAS', 'L4: yaguas laid flat on the cave floor with dry leaves on them, the old camp\'s bed.', lambda: yaguas(4651), {}),
    ('BP466LEAFBED', 'L4: a heap of dry leaves, Martí\'s bed at the cave\'s end: "Cojo hojas secas para mi cama".', lambda: leaf_bed(4661), {}),
    ('BP467CUPEY', 'A cupey behind (0.85-0.95), "de piña estrellada": aerial roots, big round leaves, the fruit split into stars. On turquesa.', lambda: cupey(4671), {}),
    ('BP468BAGA', 'A bagá on the Tacre\'s bank: buttressed foot, smooth trunk, oval leaves, heart-shaped fruit. On turquesa.', lambda: baga(4681), {}),
    ('BP469ORANGETREE', 'A naranja agria by the house: a round crown of glossy leaves, the sour oranges on ocre, stacked.', lambda: orange_tree(4691), {}),
    ('BP470COBBLES', 'The Tacre\'s dry bed along his line: rounded cobbles over each other, sand between; repeats.', lambda: riverbed_cobbles(4701), {}),
    ('BP471COBBLESB', 'The Tacre\'s cobbles, a short strip for the flats between its falls; repeats.', lambda: riverbed_cobbles(4711, W=400), {}),
    ('BP472COBBLESC', 'The Tacre\'s cobbles, the shortest strip, for a shelf between two tiers of a fall; repeats.', lambda: riverbed_cobbles(4721, W=200), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        cards = make()
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
