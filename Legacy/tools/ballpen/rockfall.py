"""L6's loose rocks (Fabio, 2026-12-06: "sporadic falling rocks, rolling down rocks, dust, packets of dust and small rocks"): round
stones broken off the loma, drawn whole so they turn as they fall and roll (WorldObjects/Creatures/Rockfall.cs), the boulder that comes
down from a peak, and the grit that trickles after them.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/rockfall.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1


def rock(seed, w, h, creases=2, rivet=False):
    """A broken stone, round enough to roll: a lumpy outline all the way round, its lit cap paper, cracks across it."""
    rnd = np.random.default_rng(seed)
    cx, cy, rx, ry = w / 2, h / 2, w / 2 - 3, h / 2 - 3
    pts = []
    for a in np.linspace(0, 2 * np.pi, 11, endpoint=False):
        k = rnd.uniform(0.86, 1.0)
        pts.append(r1([cx + rx * k * np.cos(a), cy + ry * k * np.sin(a)]))
    ops = [{'Op': 'form', 'Points': pts, 'Lo': 0.1, 'Hi': 0.9, 'Fine': True}]
    #--- Shadow scribbled into the lower right, away from the light.
    ops.append({'Op': 'scribble', 'Region': [r1([cx + rx * 0.1, cy + ry * 0.35]), r1([cx + rx * 0.8, cy + ry * 0.05]), r1([cx + rx * 0.55, cy + ry * 0.8]),
                                             r1([cx - rx * 0.1, cy + ry * 0.85])], 'Density': 0.55})
    for _ in range(creases):
        a = rnd.uniform(0, 2 * np.pi)
        p0 = [cx + rx * 0.8 * np.cos(a), cy + ry * 0.8 * np.sin(a)]
        p1 = [cx + rx * rnd.uniform(-0.2, 0.2), cy + ry * rnd.uniform(-0.2, 0.2)]
        p2 = [cx + rx * 0.5 * np.cos(a + rnd.uniform(2.0, 3.0)), cy + ry * 0.5 * np.sin(a + rnd.uniform(2.0, 3.0))]
        ops.append({'Op': 'outline', 'Points': [r1(p0), r1(p1), r1(p2)], 'Closed': False, 'Width': 1.0})
    if rivet:
        #--- The hint of machine: a rivet's ring set in the stone, as his drawings put one in each organic thing.
        ops.append({'Op': 'outline', 'Points': [r1([cx - rx * 0.35 + 4 * np.cos(a), cy - ry * 0.2 + 4 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 9)],
                    'Closed': True, 'Width': 1.2})
    return {'Size': [w, h], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


DRAWINGS = [
    ('BP1433ROCKFALLA', "L6's falling rock, the big one: a round broken stone off the loma.", lambda: rock(14331, 66, 60, 2, True)),
    ('BP1434ROCKFALLB', "L6's falling rock, middling.", lambda: rock(14341, 50, 46, 2)),
    ('BP1435ROCKFALLC', "L6's falling rock, small.", lambda: rock(14351, 36, 32, 1)),
    ('BP1436BOULDERROLL', "L6's boulder that comes rolling down from a peak, round all over.", lambda: rock(14361, 124, 116, 3, True)),
]


def build(only=()):
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append({'Name': name, 'Note': note, 'Mipmaps': True})
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
