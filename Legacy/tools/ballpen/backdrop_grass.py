"""The near grass every chapter shares (Layer4 and Layer5 in images/0001BG itself, in place of the photographed strips): drawn in pen,
Layer4 on the moss card and Layer5 on the verde, three tiles each that repeat, the blades run on under the frame so the strips can rise
as the view sinks. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py Grass            # both
    py tools/ballpen/backdrop.py Grass Layer4     # one
"""
import numpy as np

from backdrop import Layer, W
import landscape as L

#--- The shared folder itself, so every chapter without a Layer5 of its own takes this one.
FOLDER = ''
FADES = {}


def thin(ops):
    """A far blade's ops in a lighter hand: a fine contour and one pass of tone, so a blade a few pixels wide keeps its card."""
    return [dict(o, Width=0.55, Lo=0.04, Hi=0.42, Rim=0.12, Passes=2, Spacing=2.2) if o['Op'] == 'form' else o for o in ops]


def far_grass():
    """The grass a step behind (Layer4, rate 0.96): thin blades fanning out of their clumps, the tallest arching over, close-set with
    short gaps; one thin cut hose among them. Runs on under the frame as Layer5 does."""
    H, tiles = 128, 3
    below = round(H * 0.4)
    layer = Layer('Layer4', H + below, 'The far grass in pen, on a grey green card the colour of the photographed grass it replaces.', tiles, below)
    foot = H + below + 6
    card = layer.card('moss', 40161)
    rnd = np.random.default_rng(40162)
    span = W * tiles
    xs = np.sort(rnd.uniform(0, span, 46))
    for k, cx in enumerate(xs):
        n = int(rnd.integers(5, 13))
        blades = []
        for b in range(n):
            tall = b < (3 if n > 8 else 2)
            h = rnd.uniform(96, 134) if tall else rnd.uniform(34, 92)
            lean = rnd.normal(0, 0.3) + (b % 2 * 2 - 1) * rnd.uniform(0, 0.2)
            blades.append((h, cx + rnd.normal(0, 10 + n * 2), rnd.uniform(7, 10) if h > 90 else rnd.uniform(5, 7.5), lean, rnd.random() < 0.05 and h > 100))
        ops = []
        for h, x, w, lean, fold in sorted(blades, key=lambda q: -q[0]):
            ops += thin(L.blade(rnd, x, foot, h + below, w, lean, fold))
        if k == 29:
            x = cx + rnd.uniform(14, 30)
            ops += [{'Op': 'tube', 'Spine': [L.r1([x, foot]), L.r1([x + 2, H - 20]), L.r1([x + 9, H - 58])], 'Width': [5, 3], 'Style': 'groove', 'Cap2': 'fray', 'Hi': 0.8}]
        card.feature(cx, 110, ops)
    #--- Short blades all along between the clumps, so the strip is never bare to the bottom edge.
    x = 0.0
    while x < span:
        ops = [thin(L.blade(rnd, x + rnd.normal(0, 5), foot, below + rnd.uniform(10, 34), rnd.uniform(4, 6), rnd.normal(0, 0.2))) for _ in range(int(rnd.integers(1, 5)))]
        card.feature(x, 40, sum(ops, []))
        x += rnd.uniform(14, 70)
    return layer


def grass():
    """The grass at the foot of the frame (Layer5, rate 0.99), every chapter's: clumps of broad blades, a tall one or two in each, some broken over,
    open ground between; one cut hose among them, frayed like a blade. The blades run on under the frame by two fifths of the strip
    seen, the room the strip has to rise as the view sinks."""
    H, tiles = 330, 3
    below = round(H * 0.4)
    layer = Layer('Layer5', H + below, 'The near grass in pen, on a green card the colour of the photographed grass it replaces.', tiles, below)
    foot = H + below + 12
    card = layer.card('verde', 50161)
    rnd = np.random.default_rng(50162)
    span = W * tiles
    xs = np.sort(rnd.uniform(0, span, 15))
    for k, cx in enumerate(xs):
        n = int(rnd.integers(4, 12))
        blades = []
        for b in range(n):
            tall = b < (2 if n > 7 else 1)
            h = rnd.uniform(220, 320) if tall else rnd.uniform(70, 200)
            blades.append((h, cx + rnd.normal(0, 26 + n * 4), rnd.uniform(16, 30) if h > 150 else rnd.uniform(9, 18), rnd.normal(0, 0.16), rnd.random() < 0.16 and h > 120))
        ops = []
        for h, x, w, lean, fold in sorted(blades, key=lambda q: -q[0]):
            ops += L.blade(rnd, x, foot, h + below, w, lean, fold)
        if k in (4, 11):
            x = cx + rnd.uniform(30, 60)
            ops += [{'Op': 'tube', 'Spine': [L.r1([x, foot]), L.r1([x + 4, H - 70]), L.r1([x + 18, H - 140])], 'Width': [9, 5], 'Style': 'groove', 'Cap2': 'fray', 'Hi': 0.8}]
        card.feature(cx, 220, ops)
    #--- Tufts of short blades all along at uneven gaps, so the strip is never bare to the bottom edge.
    x = 0.0
    while x < span:
        ops = [L.blade(rnd, x + rnd.normal(0, 8), foot, below + rnd.uniform(24, 80), rnd.uniform(9, 15), rnd.normal(0, 0.12)) for _ in range(int(rnd.integers(1, 5)))]
        card.feature(x, 70, sum(ops, []))
        x += rnd.uniform(25, 150)
    return layer


def layers():
    return [far_grass(), grass()]
