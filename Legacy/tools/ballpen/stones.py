"""L3's stony shore ("arriba por piedras", 24771-25971) and the hollow's mud, in pen at the stand-ins' sizes (PR052STONES, PR097MUD), so
the walk line, the tread over it and every placement stand. The stand-in shore was one flat turquesa slab with ruled ends and empty
hexagons for stones (2026-11-11 sweep).

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/stones.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1

#--- The shore's walk line in the piece's own pixels, as L3.json has it, without the two corners that close the block.
SHORE = (1200, 368)
LINE = [[2, 108], [70, 106], [120, 96], [199, 92], [201, 62], [280, 58], [330, 66], [380, 70], [420, 60], [460, 50], [539, 46], [541, 16], [640, 12], [700, 20],
        [760, 34], [820, 38], [860, 28], [940, 24], [1020, 34], [1100, 52], [1198, 72]]
#--- The same line with its two steps eased, for the earth's beds to follow: under a step they would break in a ruled line.
SOFT = [[2, 108], [120, 98], [280, 60], [460, 52], [640, 14], [760, 34], [940, 24], [1100, 52], [1198, 72]]
MUD = (200, 34)


def top(x):
    return float(np.interp(x, [p[0] for p in LINE], [p[1] for p in LINE]))


def stone(rnd, cx, cy, rx, ry):
    """A water-worn stone: a lump flat underneath, its lit top left as paper, creased once."""
    pts = []
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):
        k = rnd.uniform(0.84, 1.12)
        flat = 0.7 if np.sin(a) > 0 else 1.0
        pts.append(r1([cx + rx * k * np.cos(a), cy + ry * k * flat * np.sin(a)]))
    ops = [{'Op': 'form', 'Points': pts, 'Lo': 0.04, 'Hi': 0.8, 'Fine': True}]
    if rx > 30:
        a, b = rnd.uniform(-0.5, -0.1), rnd.uniform(0.1, 0.5)
        ops.append({'Op': 'outline', 'Points': [r1([cx + rx * a, cy - ry * 0.5]), r1([cx + rx * (a + b) / 2, cy + ry * 0.1]), r1([cx + rx * b, cy + ry * 0.55])], 'Closed': False, 'Width': 1.0})
    return ops


def stones(seed):
    """The stones themselves on gris, stacked over the earth: big ones shouldering up to his line, cobbles under them thinning with depth."""
    rnd = np.random.default_rng(seed)
    W, H = SHORE
    ops = []
    #--- Deep first, so the big stones under the line lie over the cobbles.
    for row, (gap, size, sink) in enumerate(((70, (10, 22), (150, 300)), (60, (16, 34), (80, 170)))):
        x = rnd.uniform(10, gap)
        while x < W - 10:
            rx = rnd.uniform(*size)
            #--- Clear of the sides, so the picture's edge cuts no stone where it meets the sand either side (2026-12-12).
            if x - rx * 1.12 > 4 and x + rx * 1.12 < W - 4:
                ops += stone(rnd, x, min(H - 14, top(x) + rnd.uniform(*sink)), rx, rx * rnd.uniform(0.55, 0.8))
            x += rx + rnd.uniform(gap * 0.6, gap * 1.6)
    x = 30
    while x < W - 30:
        rx = rnd.uniform(34, 74)
        ry = rx * rnd.uniform(0.5, 0.7)
        if x - rx * 1.12 < 4 or x + rx * 1.12 > W - 4:
            x += rx + rnd.uniform(40, 110)
            continue
        #--- Its top a little under the lower of the line's heights across it, so nothing stands above where he walks.
        high = max(top(x - rx), top(x), top(x + rx))
        ops += stone(rnd, x, high + 8 + ry, rx, ry)
        x += rx + rnd.uniform(40, 110)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def shore(seed):
    """The earth the stones lie in: ocre as the sand either side, so its ends are no edge. Since 2026-12-12 BP603's earth is drawn by cove.py,
    on the beach's tone line; this is kept for what it was."""
    return {'Size': list(SHORE), 'Seed': seed, 'Paper': 'ocre', 'Ops': [{'Op': 'ground', 'Line': LINE, 'ToneLine': SOFT, 'Depth': 300, 'Pebbles': 0.5, 'Hints': []}]}


def mud(seed):
    """A patch of mud in the hollow: a wet dark lens lying in the path, its edge uneven, one ridge of paper where it shines."""
    rnd = np.random.default_rng(seed)
    W, H = MUD
    rim = [r1([W / 2 + (W / 2 - 4) * np.cos(a) * rnd.uniform(0.9, 1.0), H / 2 + (H / 2 - 3) * np.sin(a) * rnd.uniform(0.8, 1.0)]) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    ops = [{'Op': 'form', 'Points': rim, 'Angle': 4, 'Lo': 0.45, 'Hi': 0.95, 'Fine': True},
           {'Op': 'scribble', 'Region': [[30, H * 0.55], [W - 30, H * 0.55], [W - 44, H - 6], [44, H - 6]], 'Density': 0.7},
           {'Op': 'fill', 'Points': [[60, 11], [96, 9], [128, 11], [96, 13]]}]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


DRAWINGS = [
    ('BP604SHOREROCKS', 'The shore\'s stones on gris, stacked over BP603.', lambda: stones(6041), {}),
    ('BP605MUD', "A patch of mud in L3's hollow, at PR097MUD's size.", lambda: mud(6051), {'Mipmaps': True}),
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
