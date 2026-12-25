"""Cabo Haitiano in the cañada's recipe (PATRIA 3.4d, milestone 7): the morne far off with the Citadelle on its peak, the cathedral
over the plaza, its laurel with the limb he walks and the aerial root he swings on, a house with a flat roof, street lamps, the fountain,
bougainvillea and washing hung in front, cats, bats, pelicans, the Holy Week procession, the cayuco at the slip, the harbour and a sloop.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/town.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
A creature's frames are drawn side by side on one sheet, facing right.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
import canada
from hills import leaf_cluster, crown
from buildings import op, box, under, frame, curve, bell

#--- Where the aerial root hangs in BP171LAUREL, and the trunk's middle at its foot: the level places by them.
LAUREL_KNOT = (1115, 185)
LAUREL_TRUNK = 200
#--- Where the light is in the lamp, the sloop's lantern and a walker's candle.
LAMP_LIGHT = (35, 34)
SLOOP_LIGHT = (232, 236)
CANDLE = (40, 40)


def morne(seed, end=False):
    """The mornes behind the town far off (0.4): rounded hills one behind the other, trees in lumps on the skyline. Whole waves across the
    sheet, so it repeats without a seam; the end sheet sinks every ridge into the ground on its left."""
    rnd = np.random.default_rng(seed)
    W, H = 1600, 540
    ops = []
    for r, (base, amp, cycles, lo, hi) in enumerate(((70, 34, (1, 2), 0.02, 0.2), (140, 28, (2, 3), 0.04, 0.3), (215, 18, (3, 5), 0.06, 0.4))):
        xs = np.linspace(-20, W + 20, 44)
        phase = rnd.uniform(0, 2 * np.pi, 2)
        ys = base + amp * (np.sin(2 * np.pi * cycles[0] * xs / W + phase[0]) + 0.5 * np.sin(2 * np.pi * cycles[1] * xs / W + phase[1]))
        if end:
            ys = ys + (H + 10 - ys) * np.clip(1 - xs / 700, 0, 1) ** 1.6
        ops.append({'Op': 'form', 'Points': [[-20, H]] + [r1([x, y]) for x, y in zip(xs, ys)] + [[W + 20, H]], 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Fine': True})
        #--- Trees on the nearer two skylines, small lumps.
        if r > 0:
            for x in rnd.uniform(60, W - 60, 9):
                y = float(np.interp(x, xs, ys))
                if y > H - 30:
                    continue
                w = rnd.uniform(10, 18)
                ops.append({'Op': 'form', 'Points': [r1([x - w, y + 4]), r1([x - w * 0.8, y - w * 0.7]), r1([x, y - w * 1.1]), r1([x + w * 0.8, y - w * 0.7]), r1([x + w, y + 4])],
                            'Lo': lo + 0.06, 'Hi': hi + 0.2, 'Passes': 1, 'Fine': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def citadelle(seed):
    """The Citadelle on its peak far off, the fortress like a ship's prow over the forest; a socket in its wall, the machine."""
    rnd = np.random.default_rng(seed)
    W, H = 440, 300
    slope = [[-10, H], [50, 236], [100, 178], [140, 128], [160, 106], [320, 104], [340, 128], [390, 196], [450, H]]
    ops = [{'Op': 'form', 'Points': slope, 'Lo': 0.03, 'Hi': 0.32, 'Passes': 2, 'Fine': True}]
    #--- The forest up its flanks, in small lumps.
    for x in rnd.uniform(30, 420, 14):
        y = float(np.interp(x, [p[0] for p in slope], [p[1] for p in slope])) + rnd.uniform(8, 40)
        w = rnd.uniform(8, 13)
        ops.append({'Op': 'form', 'Points': [r1([x - w, y + 4]), r1([x - w * 0.8, y - w * 0.6]), r1([x, y - w]), r1([x + w * 0.8, y - w * 0.6]), r1([x + w, y + 4])],
                    'Lo': 0.1, 'Hi': 0.5, 'Passes': 1, 'Fine': True})
    #--- The walls, the prow pointing west, the battery's long flank.
    walls = [[150, 108], [168, 70], [190, 50], [300, 46], [318, 60], [318, 108]]
    ops.append({'Op': 'form', 'Points': walls, 'Sharp': True, 'Fine': True, 'Lo': 0.08, 'Hi': 0.6})
    ops.append({'Op': 'shadow', 'Points': [[190, 50], [300, 46], [300, 62], [190, 66]], 'Edge': [[190, 50], [300, 46]], 'Reach': 10})
    for y in (66, 84, 100):
        ops.append({'Op': 'outline', 'Points': [[176, y], [310, y - 2]], 'Width': 0.8, 'Weight': 0.6})
    ops.append({'Op': 'rivets', 'Path': [[200, 76], [300, 74]], 'Spacing': 12, 'R': 1.8})
    ops.append({'Op': 'port', 'At': [282, 90], 'R': 6, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def tower(x0, w):
    """One of the cathedral's towers, from its foot at 720 to the cross."""
    cx = x0 + w / 2
    return [
        op('wall', points=box(x0, 270, x0 + w, 720)),
        op('courses', points=box(x0, 270, x0 + w, 720), course=18, block=44, weight=0.45),
        op('opening', at=[cx - 18, 420], size=[36, 70], arch='round', depth=8, bars=2),
        op('wall', points=box(x0 + 10, 140, x0 + w - 10, 262)),
        op('opening', at=[cx - 34, 158], size=[68, 104], arch='round', depth=14),
        op('tube', spine=[[cx - 28, 178], [cx + 28, 178]], width=8, style='groove', hi=0.8),
    ] + bell(cx, 182, 42) + [
        op('form', points=box(x0 - 6, 258, x0 + w + 6, 274), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(x0, x0 + w, 274, 24),
        op('form', points=box(x0, 126, x0 + w, 142), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(x0 + 10, x0 + w - 10, 142, 18),
        op('form', points=[[x0 + 12, 126], [x0 + 18, 100], [x0 + 36, 78], [cx, 64], [x0 + w - 36, 78], [x0 + w - 18, 100], [x0 + w - 12, 126]],
           along=[[cx, 60], [cx, 128]], lo=0.05, hi=0.85, width=1.6),
        op('tube', spine=[[cx, 66], [cx, 22]], width=5, style='groove', ribs=0.6),
        op('tube', spine=[[cx - 10, 34], [cx + 10, 34]], width=5, style='groove', ribs=0.6),
        op('ball', at=[cx, 64], r=7),
    ]


def cathedral():
    """The cathedral over the plaza: two towers, the gable between them with a ribbed eye, its great door open and lit for Holy Week."""
    ops = tower(20, 180) + tower(560, 180) + [
        op('wall', points=box(200, 300, 560, 720)),
        op('courses', points=box(200, 300, 560, 720), course=18, block=56, weight=0.45),
        op('wall', points=curve([[190, 300], [250, 268], [320, 236], [380, 200], [440, 236], [510, 268], [570, 300]])),
        op('form', points=box(190, 292, 570, 308), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(200, 560, 308, 26),
        op('port', at=[380, 380], r=34, ribbed=True),
        frame(310, 500, 140, 220, 'round'),
        op('opening', at=[324, 516], size=[112, 204], arch='round', depth=20),
        op('opening', at=[236, 450], size=[36, 84], arch='round', depth=8, bars=2),
        op('opening', at=[488, 450], size=[36, 84], arch='round', depth=8, bars=2),
        op('form', points=[[290, 706], [470, 706], [482, 720], [278, 720]], sharp=True, fine=True, lo=0.05, hi=0.45),
    ]
    for x in (214, 546):
        ops += [op('shadow', points=box(x + 8, 316, x + 22, 700), edge=[[x + 8, 316], [x + 8, 700]], reach=12, hi=0.7),
                op('tube', spine=[[x, 316], [x, 700]], width=22, style='groove', ribs=0.5, hi=0.85)]
    #--- The machine in it: a conduit down the joint of the gable and the west tower, frayed where it leaves the belfry.
    ops.append(op('tube', spine=[[203, 150], [201, 420], [204, 712]], width=10, style='groove', bands=[0.3, 0.7], cap='fray', cap2='socket'))
    return dict(Size=[760, 720], Seed=1702, Paper='papel', Ops=ops)


def house(paper, seed):
    """A house on the plaza, one tall storey with a flat roof behind a parapet: two doors, a barred window, pilasters, a downpipe."""
    ops = [
        op('wall', points=box(8, 30, 512, 310)),
        op('courses', points=box(8, 70, 512, 310), course=20, block=60, weight=0.45),
        op('form', points=box(0, 2, 520, 18), sharp=True, fine=True, lo=0.1, hi=0.5),
        op('tube', spine=[[2, 10], [518, 10]], width=10, style='groove', ribs=0.5, hi=0.8),
        op('form', points=box(4, 18, 516, 32), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(8, 512, 32, 26),
        op('opening', at=[70, 112], size=[84, 198], arch='segment', depth=12, door=True, plank=8),
        op('opening', at=[366, 112], size=[84, 198], arch='segment', depth=12, louvers=6),
        op('opening', at=[222, 128], size=[76, 112], depth=10, bars=4),
        op('form', points=box(214, 240, 306, 252), sharp=True, fine=True, lo=0.1, hi=0.5),
    ]
    for x in (14, 506):
        ops.append(op('tube', spine=[[x, 32], [x, 310]], width=14, style='groove', ribs=0.5, hi=0.8))
    ops.append(op('tube', spine=[[490, 20], [490, 306]], width=9, style='groove', bands=[0.5], cap2='socket'))
    return dict(Size=[520, 310], Seed=seed, Paper=paper, Ops=ops)


def azotea():
    """The parapet's coping alone, the one-way ledge on the house's flat roof."""
    return dict(Size=[520, 20], Seed=1701, Paper='ocre', Ops=[
        op('form', points=box(0, 2, 520, 18), sharp=True, fine=True, lo=0.1, hi=0.5),
        op('tube', spine=[[2, 9], [518, 9]], width=10, style='groove', ribs=0.5, hi=0.8)])


def laurel(seed):
    """The plaza's laurel, a fig: a trunk of fused aerial roots, its great limb east (BP172 is the limb he walks), a crown in lumps rising
    east to the branch the hanging root swings from at LAUREL_KNOT, more roots hanging out of it."""
    rnd = np.random.default_rng(seed)
    W, H = 1200, 820
    t = LAUREL_TRUNK
    kx, ky = LAUREL_KNOT
    ops = []
    #--- Roots hanging from the crown, drawn first so the crown covers where they leave it.
    for x, y1 in ((330, 420), (420, 520), (480, 380), (560, 470), (620, 610), (690, 560), (760, 420), (830, 500), (900, 640), (960, 430), (1010, 520), (1060, 360)):
        ops.append({'Op': 'tube', 'Spine': [[x, 300], [x + rnd.uniform(-6, 6), (300 + y1) / 2], [x + rnd.uniform(-10, 10), y1]], 'Width': [4, 1.6], 'Ribs': 0, 'Cap2': 'fray'})
    ops.append({'Op': 'tube', 'Spine': [[t, H + 6], [t + 6, 600], [t - 4, 470], [t + 10, 380]], 'Width': [92, 66], 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.7})
    #--- Roots fused down the trunk and splaying at its foot.
    for dx in (-52, -30, 26, 48):
        ops.append({'Op': 'tube', 'Spine': [[t + dx * 0.5, 420], [t + dx * 0.8, 640], [t + dx * 1.6, H + 4]], 'Width': [10, 16], 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.8})
    for a, b, c in (((t + 10, 400), (420, 300), (720, 230)), ((t, 420), (90, 300), (40, 220)), ((t + 20, 390), (700, 220), (kx - 10, ky - 6))):
        ops.append({'Op': 'tube', 'Spine': [list(a), list(b), list(c)], 'Width': [34, 12], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8})
    lumps = [(110, 230, 120, 70), (300, 190, 150, 80), (520, 160, 160, 80), (740, 140, 150, 76), (930, 120, 140, 66), (1090, 110, 100, 58),
             (420, 260, 140, 50), (800, 220, 130, 46)]
    ops += crown(rnd, lumps, 9, 0.12, 0.85)
    ops.append({'Op': 'port', 'At': [kx, ky], 'R': 8, 'Ribbed': True})
    #--- The scribble at its foot, under the splayed roots.
    ops.append({'Op': 'scribble', 'Region': [[t - 100, H - 14], [t + 100, H - 14], [t + 110, H], [t - 110, H]], 'Density': 0.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def laurel_limb(seed):
    """The laurel's great limb, the one-way ledge he walks east over the plaza: bark grooved along it, a few leaves under it."""
    rnd = np.random.default_rng(seed)
    W, H = 820, 90
    #--- Its top along the drawing's top, where he walks; below it, knots, roots dropping from it, moss and a bromelia.
    spine = [[-10, 22], [160, 20], [330, 24], [480, 19], [650, 23], [812, 21]]
    ops = []
    for x, y1 in ((120, 88), (260, 70), (410, 86), (590, 64), (720, 80)):
        ops.append({'Op': 'tube', 'Spine': [[x, 30], [x + rnd.uniform(-4, 4), (30 + y1) / 2], [x + rnd.uniform(-6, 6), y1]], 'Width': [3, 1.2], 'Ribs': 0, 'Cap2': 'fray'})
    ops.append({'Op': 'tube', 'Spine': spine, 'Width': [40, 18], 'Style': 'groove', 'Ribs': 0.45, 'Hi': 0.8, 'Bands': [0.3, 0.62], 'Cap2': 'fray'})
    for x in (90, 300, 540, 700):
        ops.append({'Op': 'form', 'Points': [[x - 18, 30], [x - 8, 40], [x + 10, 42], [x + 20, 32]], 'Lo': 0.1, 'Hi': 0.8, 'Passes': 2})
    for x in (180, 420, 640):
        ops += leaf_cluster(rnd, np.array([x, 38.0]), 4, 14)
    ops += leaf_cluster(rnd, np.array([520.0, 34.0]), 6, 20, lo=0.08, hi=0.75)
    ops.append({'Op': 'port', 'At': [380, 22], 'R': 6, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def root_curtain(seed):
    """The laurel's roots hanging round its trunk to the ground: cover from a lantern."""
    rnd = np.random.default_rng(seed)
    W, H = 200, 300
    ops = []
    for k in range(16):
        x = 8 + k * 12 + rnd.uniform(-4, 4)
        y1 = H - 2 if k % 3 else rnd.uniform(170, 260)
        ops.append({'Op': 'tube', 'Spine': [[x, 0], [x + rnd.uniform(-6, 6), y1 / 2], [x + rnd.uniform(-8, 8), y1]], 'Width': [5, 3] if k % 3 else [3, 1.4], 'Ribs': 0,
                    'Cap2': 'fray' if y1 < H - 2 else None})
    for op_ in ops:
        if op_.get('Cap2') is None:
            op_.pop('Cap2', None)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def lamp():
    """A street lamp: an iron post, its lantern of glass at the top, lit."""
    lx, ly = LAMP_LIGHT
    return {'Size': [70, 300], 'Seed': 1731, 'Paper': 'gris', 'Ops': [
        {'Op': 'tube', 'Spine': [[35, 304], [35, 70]], 'Width': [12, 8], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Bands': [0.1, 0.85]},
        {'Op': 'form', 'Points': [[22, 292], [48, 292], [52, 300], [18, 300]], 'Sharp': True, 'Lo': 0.1, 'Hi': 0.6},
        {'Op': 'form', 'Points': [[18, 18], [52, 18], [46, 62], [24, 62]], 'Sharp': True, 'Lo': 0.0, 'Hi': 0.08, 'Passes': 1},
        {'Op': 'outline', 'Points': [[lx, 20], [lx, 60]], 'Width': 0.8},
        {'Op': 'form', 'Points': [[lx - 4, ly + 6], [lx, ly - 8], [lx + 4, ly + 6]], 'Lo': 0.0, 'Hi': 0.05, 'Passes': 1},
        {'Op': 'form', 'Points': [[12, 18], [35, 2], [58, 18]], 'Sharp': True, 'Lo': 0.2, 'Hi': 0.8},
        {'Op': 'ball', 'At': [35, 2], 'R': 4},
        {'Op': 'form', 'Points': [[22, 62], [48, 62], [40, 72], [30, 72]], 'Sharp': True, 'Lo': 0.2, 'Hi': 0.8}]}


def buganvilla(seed):
    """Bougainvillea hanging in front (1.3) off a wall out of the top of the view: woody stems, sprays of bracts, swaying."""
    rnd = np.random.default_rng(seed)
    W, H = 460, 560
    ops = []
    for k in range(6):
        x0 = rnd.uniform(140, 320)
        y1 = rnd.uniform(260, H - 20)
        pts = [[x0, -10], [x0 + rnd.uniform(-60, 60), y1 * 0.4], [x0 + rnd.uniform(-120, 120), y1 * 0.75], [x0 + rnd.uniform(-160, 160), y1]]
        pts = [[min(max(p[0], 20), W - 20), p[1]] for p in pts]
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': [7, 2.4], 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.8, 'Cap2': 'fray'})
        for t in np.linspace(0.2, 1.0, 7):
            i = min(int(t * 3), 2)
            f = t * 3 - i
            c = np.array(pts[i]) + (np.array(pts[i + 1]) - np.array(pts[i])) * f
            for b in range(3):
                a = rnd.uniform(0, 2 * np.pi)
                p = c + rnd.uniform(6, 22) * np.array([np.cos(a), np.sin(a)])
                s = rnd.uniform(6, 10)
                ops.append({'Op': 'form', 'Points': [r1(p + [0, -s]), r1(p + [s * 0.9, s * 0.3]), r1(p + [-s * 0.9, s * 0.3])], 'Lo': 0.04, 'Hi': 0.5, 'Passes': 1})
            ops += leaf_cluster(rnd, c, 2, 12, lo=0.1, hi=0.8)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'rojo', 'Ops': ops}


def laundry(seed):
    """Washing on a line across the street in front (1.3): shirts, a sheet, a skirt, pegged to a line that sags between walls out of view."""
    rnd = np.random.default_rng(seed)
    W, H = 720, 280
    line = lambda x: 20 + 50 * (1 - ((x - W / 2) / (W / 2)) ** 2)
    ops = [{'Op': 'outline', 'Points': [r1([x, line(x)]) for x in np.linspace(0, W, 13)], 'Width': 1.6}]
    x = 40
    while x < W - 120:
        kind = int(rnd.integers(0, 3))
        y = line(x)
        if kind == 0:
            w = rnd.uniform(70, 90)
            pts = [[x, y], [x + w, line(x + w)], [x + w + 10, y + 40], [x + w - 6, y + 46], [x + w - 4, y + 120], [x + 4, y + 122], [x + 6, y + 46], [x - 10, y + 40]]
        elif kind == 1:
            w = rnd.uniform(120, 160)
            pts = [[x, y], [x + w, line(x + w)], [x + w + 4, y + 190], [x + w * 0.5, y + 176], [x - 4, y + 196]]
        else:
            w = rnd.uniform(60, 80)
            pts = [[x, y], [x + w, line(x + w)], [x + w + 22, y + 150], [x - 22, y + 150]]
        ops.append({'Op': 'form', 'Points': [r1(p) for p in pts], 'Along': [r1([x + w / 2, y]), r1([x + w / 2, y + 150])], 'Lo': 0.04, 'Hi': 0.45, 'Passes': 2})
        for px in (x + 4, x + w - 4):
            ops.append({'Op': 'tube', 'Spine': [r1([px, line(px) - 6]), r1([px, line(px) + 8])], 'Width': 3, 'Ribs': 0})
        x += w + rnd.uniform(20, 50)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def gato(o, k):
    """A cat facing right: sitting (0), its tail flicked (1), running off (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        tail = [[14, 40], [4, 36], [2, 22]] if k == 0 else [[14, 40], [2, 34], [8, 16]]
        return [{'Op': 'tube', 'Spine': P(tail), 'Width': [4, 2.6], 'Ribs': 0},
                {'Op': 'form', 'Points': P([[12, 42], [10, 28], [18, 16], [30, 14], [36, 24], [36, 42]]), 'Lo': 0.06, 'Hi': 0.6},
                {'Op': 'form', 'Points': P([[28, 16], [28, 6], [32, 0], [34, 6], [38, 2], [42, 8], [42, 18], [34, 22]]), 'Lo': 0.06, 'Hi': 0.6},
                {'Op': 'dot', 'At': P([[38, 10]])[0], 'R': 1.4}]
    legs = ([[16, 30], [8, 40]], [[44, 30], [54, 40]]) if k == 2 else ([[18, 30], [24, 42]], [[42, 30], [36, 42]])
    ops = [{'Op': 'tube', 'Spine': P(leg), 'Width': 3.4, 'Ribs': 0} for leg in legs]
    return ops + [{'Op': 'tube', 'Spine': P([[12, 22], [4, 18], [0, 10]]), 'Width': [4, 2.6], 'Ribs': 0},
                  {'Op': 'form', 'Points': P([[10, 26], [20, 18], [42, 18], [48, 26], [40, 32], [16, 32]]), 'Lo': 0.06, 'Hi': 0.6},
                  {'Op': 'form', 'Points': P([[44, 22], [46, 12], [50, 8], [52, 12], [56, 10], [58, 18], [52, 26]]), 'Lo': 0.06, 'Hi': 0.6}]


def paloma(o, k):
    """A pigeon facing right: sitting (0), its head bobbed down (1), flying off, wings up (2) and down (3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        head = [[30, 16], [32, 8], [38, 6], [42, 10], [40, 18]] if k == 0 else [[30, 18], [36, 16], [42, 20], [42, 26], [34, 26]]
        bill = [[41, 9], [46, 11], [41, 12]] if k == 0 else [[41, 23], [45, 27], [40, 26]]
        eye = [37, 10] if k == 0 else [38, 21]
        return [{'Op': 'form', 'Points': P([[2, 22], [10, 18], [14, 24], [6, 26]]), 'Lo': 0.1, 'Hi': 0.7},
                {'Op': 'form', 'Points': P([[10, 22], [16, 14], [28, 12], [36, 18], [36, 28], [26, 32], [14, 30]]), 'Along': P([[10, 22], [36, 22]]), 'Lo': 0.06, 'Hi': 0.6},
                {'Op': 'outline', 'Points': P([[14, 20], [22, 18], [30, 22]]), 'Width': 0.8},
                {'Op': 'form', 'Points': P(head), 'Lo': 0.04, 'Hi': 0.5},
                {'Op': 'form', 'Points': P(bill), 'Lo': 0.2, 'Hi': 0.8, 'Passes': 1},
                {'Op': 'dot', 'At': P([eye])[0], 'R': 1.2},
                {'Op': 'tube', 'Spine': P([[22, 31], [22, 35]]), 'Width': 1.6, 'Ribs': 0},
                {'Op': 'tube', 'Spine': P([[28, 31], [28, 35]]), 'Width': 1.6, 'Ribs': 0}]
    wing = [[16, 18], [12, 6], [20, 0], [30, 17]] if k == 2 else [[16, 22], [12, 34], [20, 37], [30, 23]]
    return [{'Op': 'form', 'Points': P([[1, 16], [12, 19], [12, 24], [1, 26]]), 'Lo': 0.1, 'Hi': 0.7},
            {'Op': 'form', 'Points': P([[10, 20], [18, 17], [32, 17], [38, 14], [44, 15], [47, 19], [42, 22], [34, 25], [18, 25]]), 'Lo': 0.06, 'Hi': 0.6},
            {'Op': 'dot', 'At': P([[42, 17]])[0], 'R': 1.0},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.06, 'Hi': 0.6}]


def murcielago(o, k):
    """A bat facing right, wings up (0) or down (1)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    wing = [[4, 2], [12, 10], [18, 6], [22, 14], [30, 14], [34, 6], [40, 10], [48, 2], [40, 16], [8, 16]] if k == 0 else \
        [[4, 24], [12, 16], [20, 22], [22, 14], [30, 14], [32, 22], [40, 16], [48, 24], [38, 18], [10, 18]]
    return [{'Op': 'form', 'Points': P(wing), 'Lo': 0.2, 'Hi': 0.9, 'Passes': 1},
            {'Op': 'form', 'Points': P([[22, 12], [26, 8], [30, 12], [28, 20], [24, 20]]), 'Lo': 0.3, 'Hi': 0.95, 'Passes': 1}]


def alcatraz(o, k):
    """A pelican facing right: sitting hunched on a post (0), the bill turned (1), flying off (2, 3)."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    if k < 2:
        bill = [[44, 20], [74, 30], [72, 36], [44, 30]] if k == 0 else [[44, 18], [70, 12], [72, 18], [44, 26]]
        return [{'Op': 'form', 'Points': P([[14, 62], [8, 44], [14, 30], [30, 24], [44, 30], [46, 48], [36, 62]]), 'Lo': 0.06, 'Hi': 0.65},
                {'Op': 'form', 'Points': P([[34, 30], [36, 14], [44, 10], [50, 16], [48, 28]]), 'Lo': 0.04, 'Hi': 0.5},
                {'Op': 'form', 'Points': P(bill), 'Lo': 0.1, 'Hi': 0.7},
                {'Op': 'dot', 'At': P([[45, 16]])[0], 'R': 1.6},
                {'Op': 'outline', 'Points': P([[16, 40], [30, 46], [40, 44]]), 'Width': 0.8}]
    wing = [[24, 34], [34, 4], [52, 6], [46, 34]] if k == 2 else [[24, 38], [30, 62], [48, 62], [46, 38]]
    return [{'Op': 'form', 'Points': P([[4, 38], [24, 32], [52, 32], [60, 36], [52, 42], [24, 42]]), 'Lo': 0.06, 'Hi': 0.65},
            {'Op': 'form', 'Points': P([[58, 34], [82, 40], [80, 44], [58, 40]]), 'Lo': 0.1, 'Hi': 0.7},
            {'Op': 'form', 'Points': P(wing), 'Lo': 0.06, 'Hi': 0.65}]


def penitent(o, k):
    """A woman of the procession facing right, a mantilla over her head, a long skirt, the candle held before her at CANDLE; two steps."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    cx, cy = CANDLE
    hem = [[4, 110], [36, 110]] if k == 0 else [[1, 110], [40, 110]]
    #--- The mantilla falls from her head down her back; the skirt widens to the ground.
    body = [hem[0], [8, 84], [12, 62], [10, 46], [8, 30], [12, 16], [18, 8], [26, 7], [31, 13], [31, 22], [28, 28], [30, 34], [30, 62], [33, 84], hem[1]]
    return [{'Op': 'form', 'Points': P(body), 'Lo': 0.1, 'Hi': 0.8},
            {'Op': 'outline', 'Points': P([[29, 22], [24, 20], [20, 26], [16, 40]]), 'Width': 0.8},
            {'Op': 'tube', 'Spine': P([[28, 36], [34, 46], [cx - 1, cy + 10]]), 'Width': 4, 'Ribs': 0},
            {'Op': 'tube', 'Spine': P([[cx, cy + 14], [cx, cy]]), 'Width': 3, 'Ribs': 0},
            {'Op': 'form', 'Points': P([[cx - 2, cy], [cx, cy - 8], [cx + 2, cy]]), 'Lo': 0.0, 'Hi': 0.1, 'Passes': 1}]


def cayuco(seed):
    """The cayuco on the west quay at the slip: a dugout, its gunwale flat to stand on, a paddle lying in it; a floating pushable."""
    W, H = 260, 60
    hull = [[2, 6], [30, 8], [W - 30, 8], [W - 2, 6], [W - 16, 30], [W - 50, 52], [50, 52], [16, 30]]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': [
        {'Op': 'form', 'Points': hull, 'Along': [[2, 30], [W - 2, 30]], 'Lo': 0.08, 'Hi': 0.8},
        {'Op': 'tube', 'Spine': [[6, 8], [W / 2, 10], [W - 6, 8]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8},
        {'Op': 'tube', 'Spine': [[70, 20], [200, 14]], 'Width': [5, 4], 'Ribs': 0},
        {'Op': 'form', 'Points': [[196, 10], [226, 8], [228, 18], [198, 20]], 'Lo': 0.06, 'Hi': 0.6},
        {'Op': 'rivets', 'Path': [[40, 24], [W - 40, 24]], 'Spacing': 18, 'R': 1.6}]}


def harbour(seed):
    """The harbour far off (0.6): the water's lines, Picolet's point with its little fort, sloops at anchor. Whole across, so it repeats."""
    rnd = np.random.default_rng(seed)
    #--- Its water runs on down past the quay (Fabio, 2026-12-11: its bottom edge showed across the harbour).
    W, H = 1600, 520
    ops = [{'Op': 'form', 'Points': [[-10, 120], [W + 10, 120], [W + 10, H], [-10, H]], 'Lo': 0.04, 'Hi': 0.3, 'Passes': 2, 'Fine': True}]
    for y in range(130, H, 14):
        for x in rnd.uniform(0, W, 6):
            ops.append({'Op': 'outline', 'Points': [r1([x, y]), r1([x + rnd.uniform(40, 120), y + rnd.uniform(-1, 1)])], 'Width': 0.7, 'Weight': 0.5})
    #--- The water darkens as it comes nearer, so the harbour has tone and is never flat paper.
    ops.append({'Op': 'hatch', 'Region': [[-10, 170], [W + 10, 170], [W + 10, H], [-10, H]], 'Lo': 0.1, 'Hi': 0.45, 'Spacing': 2.6, 'Angle': 2})
    ops.append({'Op': 'form', 'Points': [[1040, 121], [1100, 92], [1180, 80], [1300, 84], [1400, 104], [1460, 121]], 'Lo': 0.04, 'Hi': 0.35, 'Fine': True})
    ops.append({'Op': 'form', 'Points': [[1160, 82], [1164, 66], [1210, 64], [1214, 82]], 'Sharp': True, 'Lo': 0.08, 'Hi': 0.5, 'Fine': True})
    for x in (180, 420, 760, 1500 - 40):
        ops.append({'Op': 'form', 'Points': [[x, 116], [x + 70, 116], [x + 60, 128], [x + 8, 128]], 'Sharp': True, 'Lo': 0.1, 'Hi': 0.7})
        ops.append({'Op': 'tube', 'Spine': [[x + 34, 118], [x + 35, 30]], 'Width': [3, 2], 'Ribs': 0})
        ops.append({'Op': 'tube', 'Spine': [[x + 35, 104], [x + 66, 110]], 'Width': 2, 'Ribs': 0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def sloop(seed):
    """A sloop moored off the waterfront (0.85): the hull low, a mast, the boom with its sail furled, a lantern hung from it, lit."""
    lx, ly = SLOOP_LIGHT
    return {'Size': [320, 440], 'Seed': seed, 'Paper': 'brown', 'Ops': [
        #--- A whole hull inside its card (Fabio, 2026-12-11, its ends had been cut): the stern's transom on the left, the bow rising right.
        {'Op': 'form', 'Points': [[14, 348], [90, 354], [160, 356], [240, 350], [296, 338], [306, 344], [298, 366], [276, 390], [210, 404],
                                  [110, 407], [52, 402], [26, 388], [16, 368]], 'Along': [[14, 380], [306, 380]], 'Lo': 0.08, 'Hi': 0.8},
        {'Op': 'tube', 'Spine': [[16, 350], [90, 356], [160, 358], [240, 352], [300, 340]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.5},
        #--- Her planking, the shadow under the rail and the dark of the bilge toward the keel.
        {'Op': 'hatch', 'Region': [[30, 358], [160, 363], [284, 350], [282, 360], [160, 370], [32, 368]], 'Lo': 0.3, 'Hi': 0.7, 'Spacing': 2.2, 'Angle': 4},
        {'Op': 'hatch', 'Region': [[24, 384], [110, 392], [210, 390], [280, 380], [270, 392], [210, 403], [110, 406], [52, 401], [30, 390]],
         'Lo': 0.35, 'Hi': 0.85, 'Spacing': 2.0, 'Angle': 172},
        {'Op': 'outline', 'Points': [[20, 372], [90, 377], [160, 378], [240, 372], [294, 360]], 'Width': 0.7, 'Weight': 0.6},
        {'Op': 'outline', 'Points': [[28, 386], [100, 391], [170, 391], [240, 385], [282, 376]], 'Width': 0.7, 'Weight': 0.6},
        {'Op': 'outline', 'Points': [[56, 398], [120, 401], [190, 400], [250, 393]], 'Width': 0.7, 'Weight': 0.6},
        {'Op': 'rivets', 'Path': [[30, 366], [290, 354]], 'Spacing': 22, 'R': 1.4},
        {'Op': 'tube', 'Spine': [[150, 358], [152, 10]], 'Width': [10, 5], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Bands': [0.5]},
        {'Op': 'tube', 'Spine': [[150, 300], [300, 222]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.5},
        {'Op': 'form', 'Points': [[154, 294], [292, 222], [296, 232], [158, 306]], 'Lo': 0.04, 'Hi': 0.5},
        {'Op': 'outline', 'Points': [[152, 12], [300, 222]], 'Width': 0.8},
        {'Op': 'outline', 'Points': [[152, 12], [18, 350]], 'Width': 0.8},
        {'Op': 'outline', 'Points': [[lx, 224], [lx, ly - 8]], 'Width': 0.8},
        {'Op': 'form', 'Points': [[lx - 7, ly - 8], [lx + 7, ly - 8], [lx + 5, ly + 10], [lx - 5, ly + 10]], 'Sharp': True, 'Lo': 0.0, 'Hi': 0.1, 'Passes': 1},
        {'Op': 'port', 'At': [100, 384], 'R': 7, 'Ribbed': True}]}


def fountain(seed):
    """The plaza's fountain: a wide basin on a step, a column with a small bowl spilling into it; cover from a lantern."""
    rnd = np.random.default_rng(seed)
    W, H = 300, 200
    ops = [{'Op': 'form', 'Points': [[0, 186], [W, 186], [W, H], [0, H]], 'Sharp': True, 'Fine': True, 'Lo': 0.1, 'Hi': 0.6},
           {'Op': 'form', 'Points': [[14, 110], [W - 14, 110], [W - 24, 186], [24, 186]], 'Sharp': True, 'Fine': True, 'Lo': 0.04, 'Hi': 0.4},
           {'Op': 'courses', 'Points': [[14, 116], [W - 14, 116], [W - 24, 186], [24, 186]], 'Course': 14, 'Block': 40, 'Weight': 0.45},
           {'Op': 'tube', 'Spine': [[8, 110], [W - 8, 110]], 'Width': 12, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8},
           {'Op': 'tube', 'Spine': [[150, 108], [150, 46]], 'Width': [22, 16], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8},
           {'Op': 'form', 'Points': [[104, 40], [196, 40], [180, 56], [120, 56]], 'Sharp': True, 'Lo': 0.06, 'Hi': 0.5},
           {'Op': 'ball', 'At': [150, 26], 'R': 9},
           {'Op': 'port', 'At': [150, 80], 'R': 7, 'Ribbed': True}]
    for x in (108, 192):
        for k in range(3):
            ops.append({'Op': 'outline', 'Points': [r1([x + k * 4 * (1 if x > 150 else -1), 52]), r1([x + (8 + k * 6) * (1 if x > 150 else -1), 80]), r1([x + (10 + k * 7) * (1 if x > 150 else -1), 106])],
                        'Width': 0.7, 'Weight': 0.5})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


DRAWINGS = [
    ('BP165MORNE', "The mornes behind Cabo Haitiano far off (0.4): rounded hills, trees on the skyline; repeats without a seam.", lambda: morne(1651), {'Mipmaps': True}),
    ('BP166MORNEEND', "The mornes' west end, sinking into the ground; turned with FlipX for the east end.", lambda: morne(1651, True), {'Mipmaps': True}),
    ('BP167CITADELLE', 'The Citadelle on its peak far off (0.42), over the mornes: the fortress like a prow. Verify it is seen from the Cap.', lambda: citadelle(1671), {'Mipmaps': True}),
    ('BP168CATHEDRAL', 'The cathedral over the plaza (0.9): two towers, a ribbed eye in the gable, the door open and lit for Holy Week.', lambda: cathedral(), {'Mipmaps': True}),
    ('BP169HOUSEPLAZA', 'A house on the plaza, one tall storey under a flat roof: he drops from the laurel\'s root onto its roof (BP170).', lambda: house('ocre', 1691), {}),
    ('BP169HOUSEPLAZAB', 'The same house on turquesa, behind (0.75-0.9) along the streets.', lambda: house('turquesa', 1692), {'Mipmaps': True}),
    ('BP170AZOTEA', "The house's parapet alone, the one-way ledge on its flat roof.", lambda: azotea(), {}),
    ('BP171LAUREL', "The plaza's laurel: a fig with its roots fused down its trunk, a crown rising east; its aerial root hangs from LAUREL_KNOT.", lambda: laurel(1711), {}),
    ('BP172LAURELLIMB', "The laurel's great limb east over the plaza, the one-way ledge he walks.", lambda: laurel_limb(1721), {}),
    ('BP173ROOTCURTAIN', "The laurel's roots hanging round its trunk to the ground: cover (Hides).", lambda: root_curtain(1731), {}),
    ('BP174LAMP', 'A street lamp, its lantern lit (Glow at LAMP_LIGHT).', lambda: lamp(), {}),
    ('BP175BUGANVILLA', 'Bougainvillea hanging in front (1.3) off a wall above the view, swaying about its top.', lambda: buganvilla(1751), {}),
    ('BP176LAUNDRY', 'Washing on a line across the street in front (1.3), swaying about the line\'s middle.', lambda: laundry(1761), {}),
    ('BP177GATO', 'A cat on a wall or a roof: sitting, its tail flicked, running off (two); a Perch.', lambda: canada.frames(60, 44, 4, gato, 'gris', 1771), {}),
    ('BP178MURCIELAGO', 'A bat, wings up and down; a Flock out of the cathedral\'s belfries.', lambda: canada.frames(52, 26, 2, murcielago, 'gris', 1781), {}),
    ('BP179ALCATRAZ', 'A pelican on a post at the waterfront: sitting, its bill turned, flying off (two); a Perch.', lambda: canada.frames(86, 66, 4, alcatraz, 'gris', 1791), {}),
    ('BP180PENITENT', 'A woman of the Holy Week procession, mantilla and candle (CANDLE), two steps; a Flock that Walks.', lambda: canada.frames(46, 112, 2, penitent, 'papel', 1801), {}),
    ('BP181CAYUCO', 'The cayuco on the west quay of the slip: a floating pushable, its gunwale flat to stand on.', lambda: cayuco(1811), {}),
    ('BP182HARBOUR', 'The harbour far off (0.6): its water, Picolet\'s point and fort, sloops at anchor; repeats without a seam.', lambda: harbour(1821), {'Mipmaps': True, 'Bleed': 'LR'}),
    ('BP183SLOOP', 'A sloop moored off the waterfront (0.85), a lantern lit on its boom (Glow at SLOOP_LIGHT).', lambda: sloop(1831), {}),
    ('BP184FOUNTAIN', "The plaza's fountain: basin and column; cover (Hides).", lambda: fountain(1841), {}),
    ('BP197PALOMA', 'A pigeon on a roof or a cornice: sitting, its head bobbed, flying off (two); a Perch, two together.', lambda: canada.frames(48, 38, 4, paloma, 'gris', 1971), {}),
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
