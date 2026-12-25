"""Where L3's two waterfalls come from, and the jam at the long pool's outlet (Fabio, 2026-12-11).

His asks: "one of them or a couple, but coming from mountains in the back, not simply coming from the air", and the raft beside the
gorge's log replaced (his pick: "Break the jam"). Each kept fall drops from its cliff's notch; behind the cliff, at the cliff's own depth so
the two never slide apart, a mountain with a ravine whose stream runs down into the notch. COURSES are the ravines' beds in picture pixels:
tools/levels/l3_gorge.py lays them as the falls' Course, so the game's water runs in the drawn bed.

The jam: driftwood the rain brought down, piled in the shallows against the rim's face, holding the pool up; a branch sticks out of it,
which he pulls; the heap then goes over into the pool and the water runs off (l3_gorge.py).
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/sources.py
    py tools/ballpen/build.py BP1849SOURCEGORGE BP1850SOURCEPOOL BP1851JAMHEAP BP1852JAMKEY --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from hills import leaf_cluster

#--- A mountain sheet: the ravine's mouth at MOUTH is the cliff's notch, where the fall leaves the lip.
#--- No wider than the cliff, its ends and foot sunk behind the cliff's top, so no edge of it shows.
W, H = 1100, 520
MOUTH = (550, 400)

#--- Each mountain: its peaks (x, y) west to east, the ravine's head and its bed down to the mouth, and the side it bends to.
MOUNTAINS = {
    'BP1849SOURCEGORGE': dict(seed=18491, peaks=[(0, 480), (70, 280), (190, 30), (360, 70), (440, 58)], east=[(620, 40), (810, 6), (960, 130), (1040, 280), (1100, 480)],
                              bed=[(440, 58), (468, 118), (512, 170), (500, 228), (526, 286), (544, 344), MOUTH]),
    'BP1850SOURCEPOOL': dict(seed=18501, peaks=[(0, 470), (90, 250), (240, 12), (400, 74), (500, 66)], east=[(660, 34), (860, 20), (1000, 160), (1100, 470)],
                             bed=[(500, 66), (490, 126), (534, 182), (572, 236), (552, 300), (546, 352), MOUTH]),
}


def bed_line(bed, n=60):
    """The ravine's bed as an even line of points, the curve through its marks."""
    p = np.array(bed, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]


def course(name):
    """The bed in picture pixels, head to mouth, for the fall's Course."""
    return [[int(round(x)), int(round(y))] for x, y in bed_line(MOUNTAINS[name]['bed'], 14)]


#--- The cliff's top runs 90 to 1040 and its ends fall away as shoulders (canada.cliff): the mountain's feet stay inside them (2026-12-12).
FEET = (105, 1030)


def inside(x):
    """A flank's x drawn in from the sheet's ends onto the cliff's top, the ravine's middle left where it is."""
    if x < 250:
        return FEET[0] + x * (250 - FEET[0]) / 250
    if x > 850:
        return 850 + (x - 850) * (FEET[1] - 850) / (W - 850)
    return x


def mountain(name):
    m = dict(MOUNTAINS[name])
    m['peaks'] = [(inside(x), y) for x, y in m['peaks']]
    m['east'] = [(inside(x), y) for x, y in m['east']]
    rnd = np.random.default_rng(m['seed'])
    bed = bed_line(m['bed'])
    #--- The bed widens as it comes down: a cut at the head, a channel at the mouth; its banks ragged, never ruled.
    half = np.linspace(4, 26, len(bed)) * (1.0 + 0.22 * np.sin(np.arange(len(bed)) * 1.7 + rnd.uniform(0, 6)))
    west = [r1(p) for p in bed]
    ops = []

    #--- A far ridge behind both flanks, lower and lighter, so the mountain stands in front of something.
    xs = np.linspace(-20, W + 20, 30)
    ys = 120 + 40 * np.sin(xs / W * 2 * np.pi * 1.3 + rnd.uniform(0, 6)) + 20 * np.sin(xs / W * 2 * np.pi * 3.1 + rnd.uniform(0, 6))
    ys = ys + 420 * np.clip(np.abs(xs - W / 2) / (W / 2), 0, 1) ** 6
    xs = np.array([inside(max(0.0, min(W, x))) for x in xs])
    ops.append({'Op': 'form', 'Points': [[xs[0], H]] + [r1([x, y]) for x, y in zip(xs, ys)] + [[xs[-1], H]], 'Lo': 0.01, 'Hi': 0.16, 'Passes': 1, 'Fine': True})

    #--- The west flank: its slope into the ravine faces away from the light, so it is the darker; strokes run down the fall line.
    west_flank = [[FEET[0], H]] + [r1(p) for p in m['peaks']] + west[1:] + [[MOUTH[0], H]]
    ops.append({'Op': 'form', 'Points': west_flank, 'Lo': 0.12, 'Hi': 0.62, 'Passes': 3, 'Angle': 70, 'Fine': True})
    #--- The east flank's face looks west, into the light: paper and a light pass, darkening only toward its far shoulder.
    east_flank = [r1(m['bed'][0])] + [r1(p) for p in m['east']] + [[FEET[1], H], [MOUTH[0], H]] + west[::-1][:-1]
    ops.append({'Op': 'form', 'Points': east_flank, 'Lo': 0.03, 'Hi': 0.4, 'Passes': 2, 'Angle': 112, 'Fine': True})

    #--- The cleft the stream has cut: its west wall in shade, worked dark down the fall line, widening as the ravine deepens.
    wall = np.linspace(14, 58, len(bed))
    outer = [r1(p - [h + w, 0]) for p, h, w in zip(bed, half, wall)]
    left = [r1(p - [h + rnd.uniform(-2, 2), 0]) for p, h in zip(bed, half)]
    right = [r1(p + [h + rnd.uniform(-2, 2), 0]) for p, h in zip(bed, half)]
    ops.append({'Op': 'hatch', 'Region': outer + left[::-1], 'Lo': 0.35, 'Hi': 0.85, 'Passes': 3, 'Along': west})
    ops.append({'Op': 'outline', 'Points': outer, 'Width': 1.0, 'Weight': 0.7})
    #--- The bed: wet rock either side of the channel, the channel itself left as paper for the water the game runs down it.
    ops.append({'Op': 'fill', 'Points': left + right[::-1]})
    ops.append({'Op': 'shadow', 'Points': right + [r1(bed[-1] + [half[-1] + 60, 0]), r1(bed[0] + [half[0] + 30, 0])], 'Edge': right, 'Reach': 30, 'Hi': 0.8})
    ops.append({'Op': 'outline', 'Points': left, 'Width': 1.4, 'Weight': 1.2})
    ops.append({'Op': 'outline', 'Points': right, 'Width': 1.6, 'Weight': 1.4})
    #--- Stones in the bed and on its lips.
    for i in range(4, len(bed), 5):
        side = rnd.choice([-1, 1])
        p = bed[i] + [side * (half[i] + rnd.uniform(2, 10)), rnd.uniform(-4, 4)]
        ops.append({'Op': 'pebble', 'At': r1(p), 'R': float(round(rnd.uniform(4, 9), 1)), 'Flat': 0.6})

    #--- The rock's beds across each flank, broken; gullies down them; scrub along the ravine's lips and on the shoulders.
    for flank, (x0, x1) in ((m['peaks'], (FEET[0] + 40, MOUTH[0] - 60)), (m['east'], (MOUTH[0] + 60, FEET[1] - 40))):
        fx = np.array([p[0] for p in flank], float)
        fy = np.array([p[1] for p in flank], float)
        for k in range(9):
            x = rnd.uniform(x0, x1)
            y = float(np.interp(x, fx, fy)) + rnd.uniform(40, 220)
            if y > H - 40:
                continue
            L = rnd.uniform(40, 110)
            ops.append({'Op': 'outline', 'Points': [r1([x, y]), r1([x + L * 0.5, y + rnd.uniform(-6, 6)]), r1([x + L, y + rnd.uniform(-4, 10)])], 'Width': 1.0})
        for k in range(3):
            x = rnd.uniform(x0 + 40, x1 - 40)
            y = float(np.interp(x, fx, fy)) + 14
            L = rnd.uniform(90, 170)
            spine = [r1([x, y]), r1([x + rnd.uniform(-10, 10), y + L * 0.5]), r1([x + rnd.uniform(-20, 20), y + L])]
            ops.append({'Op': 'hatch', 'Region': [r1([x - 7, y]), r1([x + 7, y]), r1([spine[2][0] + 16, spine[2][1]]), r1([spine[2][0] - 14, spine[2][1]])],
                        'Lo': 0.2, 'Hi': 0.6, 'Passes': 2, 'Along': spine})
    for i in range(3, len(bed) - 3, 6):
        for side in (-1, 1):
            c = bed[i] + [side * (half[i] + rnd.uniform(10, 26)), rnd.uniform(-8, 4)]
            ops += leaf_cluster(rnd, c, int(rnd.integers(5, 9)), rnd.uniform(9, 15), lo=0.1, hi=0.75)

    #--- Woods over both flanks, as the sierra is (Fabio, 2026-12-11: "make the mountains ... green, it's cuba"): rows of far crowns under
    #--- the skyline, each the upper arc of a crown with its shade low on its right, none in the ravine.
    sky_pts = list(m['peaks']) + list(m['east'])
    kx = np.array([q[0] for q in sky_pts], float)
    ky = np.array([q[1] for q in sky_pts], float)
    by, bx = bed[:, 1], bed[:, 0]
    d = 6.0
    while d < H:
        x = kx[0] + rnd.uniform(0, 20)
        while x < kx[-1]:
            sz = rnd.uniform(9, 14) * (1 + 0.3 * d / H)
            cx = x + rnd.normal(0, 2)
            cy = float(np.interp(cx, kx, ky)) + d + rnd.normal(0, 3)
            gap = float(np.interp(cy, by, bx))
            clear = cy > by[0] and -(float(np.interp(cy, by, wall)) + float(np.interp(cy, by, half)) + 8) < cx - gap < float(np.interp(cy, by, half)) + 14
            if cy < H - 12 and not clear and rnd.random() < 0.85:
                a = np.linspace(np.pi + rnd.uniform(0.1, 0.5), 2 * np.pi - rnd.uniform(0.0, 0.4), 9)
                ops.append({'Op': 'outline', 'Points': [r1([cx + sz * np.cos(t), cy + sz * 0.75 * np.sin(t)]) for t in a], 'Width': 0.8, 'Weight': 0.75})
                for _ in range(int(rnd.integers(2, 4))):
                    q = np.array([cx + sz * rnd.uniform(-0.1, 0.8), cy + sz * rnd.uniform(0.0, 0.5)])
                    ops.append({'Op': 'outline', 'Points': [r1(q), r1(q + [sz * 0.5, sz * 0.25])], 'Width': 0.7, 'Weight': 0.6})
            x += sz * rnd.uniform(1.4, 1.9)
        d += rnd.uniform(9, 13) * (1 + d / H)

    #--- Royal palms on the skyline, small with the distance, as the sierra has them.
    sky = list(m['peaks']) + list(m['east'])
    sx = np.array([p[0] for p in sky], float)
    sy = np.array([p[1] for p in sky], float)
    for x in rnd.uniform(140, W - 140, 6):
        if abs(x - MOUTH[0]) < 120:
            continue
        y = float(np.interp(x, sx, sy))
        top = np.array([x + 2, y - 46])
        ops.append({'Op': 'tube', 'Spine': [r1([x, y + 6]), r1([x + 1, y - 20]), r1(top)], 'Width': [3.4, 2.2], 'Ribs': 0})
        for a in (-165, -130, -95, -60, -25, 5):
            d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)) + 0.55])
            ops.append({'Op': 'tube', 'Spine': [r1(top), r1(top + d * 11 + [0, -2]), r1(top + d * 20)], 'Width': [1.8, 0.6], 'Ribs': 0})
    #--- Green, not grey stone: wooded sierra (2026-12-11).
    return {'Size': [W, H], 'Seed': m['seed'], 'Paper': 'sierra', 'Ops': ops}


#--- The jam: its sheet, and where the key branch comes out of it, in the heap's pixels.
HEAP = (200, 176)
KEY = (150, 64)
KEY_AT = (112, 66)


def heap():
    """Driftwood the flood packed into the outlet: trunks crossing, branches, cane, leaf litter, a stone; the water seeping out under it."""
    rnd = np.random.default_rng(18511)
    w, h = HEAP
    ops = [{'Op': 'shadow', 'Points': [[0, h], [0, 120], [w, 140], [w, h]], 'Edge': [[0, h - 4], [w, h - 4]], 'Reach': 40, 'Hi': 0.6}]
    #--- Back to front: the long trunks wedged against the rim first, then the branches and the cane over them.
    for spine, width in (([[8, 30], [90, 80], [196, 150]], [26, 20]), ([[4, 150], [100, 118], [190, 60]], [30, 22]), ([[20, 168], [120, 150], [198, 158]], [22, 18])):
        ops.append({'Op': 'tube', 'Spine': spine, 'Width': width, 'Style': 'groove', 'Ribs': 0.45, 'Hi': 0.9, 'Cap': 'fray', 'Cap2': 'socket'})
    for k in range(7):
        x, y = rnd.uniform(20, 180), rnd.uniform(40, 150)
        a = rnd.uniform(-2.6, -0.4)
        L = rnd.uniform(30, 70)
        ops.append({'Op': 'tube', 'Spine': [r1([x, y]), r1([x + L * np.cos(a) * 0.5, y + L * np.sin(a) * 0.5 + 4]), r1([x + L * np.cos(a), y + L * np.sin(a)])],
                    'Width': [rnd.uniform(5, 9), 2.5], 'Ribs': 0, 'Cap2': 'fray'})
    for x in (40, 70, 150):
        ops.append({'Op': 'tube', 'Spine': [[x, 170], [x + 30, 40]], 'Width': [7, 5], 'Style': 'groove', 'Ribs': 1.2, 'Hi': 0.55})
    ops.append({'Op': 'scribble', 'Region': [[10, 120], [80, 104], [150, 128], [190, 150], [170, 172], [30, 172]], 'Density': 0.8})
    ops.append({'Op': 'pebble', 'At': [160, 160], 'R': 12, 'Flat': 0.6})
    for c in ([60, 60], [130, 100], [30, 110]):
        ops += leaf_cluster(rnd, np.array(c, float), 6, 13, lo=0.1, hi=0.7)
    #--- Water forcing its way out under the heap: pale runs at its foot.
    for x in (50, 96, 140):
        ops.append({'Op': 'outline', 'Points': [[x - 14, h - 10], [x, h - 6], [x + 16, h - 9]], 'Width': 0.9, 'Weight': 0.6})
    return {'Size': [w, h], 'Seed': 18511, 'Paper': 'snag', 'Ops': ops}


def key():
    """The branch sticking out of the jam, its butt buried in it: he pulls this. Barkless in patches, a stub, leaves still on its tip."""
    rnd = np.random.default_rng(18521)
    w, h = KEY
    ops = [{'Op': 'tube', 'Spine': [[4, 40], [60, 34], [118, 22], [146, 12]], 'Width': [16, 7], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.9, 'Cap': 'socket', 'Cap2': 'fray'},
           {'Op': 'tube', 'Spine': [[70, 32], [84, 50], [92, 60]], 'Width': [7, 3], 'Ribs': 0, 'Cap2': 'fray'},
           {'Op': 'outline', 'Points': [[20, 38], [50, 34], [80, 30]], 'Width': 0.9}]
    ops += leaf_cluster(rnd, np.array([140.0, 14.0]), 7, 11, lo=0.1, hi=0.7)
    return {'Size': [w, h], 'Seed': 18521, 'Paper': 'snag', 'Weight': 'heavy', 'Ops': ops}


DRAWINGS = [
    ('BP1849SOURCEGORGE', "The mountain behind the gorge's far wall (0.55), its ravine's stream coming down into the wall's notch: the main fall's source.",
     lambda: mountain('BP1849SOURCEGORGE'), {'Mipmaps': True}),
    ('BP1850SOURCEPOOL', "The mountain behind the long pool's far wall (0.5), its ravine down into that wall's notch: the upper main fall's source.",
     lambda: mountain('BP1850SOURCEPOOL'), {'Mipmaps': True}),
    ('BP1851JAMHEAP', "The jam in the long pool's outlet, packed against the rim's face; goes over into the pool on jam.gives.", heap, {}),
    ('BP1852JAMKEY', 'The branch sticking out of the jam that he pulls (jam.breaks).', key, {}),
]


def main():
    entries = []
    for name, note, make, extra in DRAWINGS:
        write(name, make())
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(n for n, *_ in DRAWINGS))


if __name__ == '__main__':
    main()
