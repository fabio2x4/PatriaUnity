"""Montecristi's wharf at L1's end and the schooner Brothers moored at it (2026-11-11): the six left Montecristi on her on 1 April 1895,
so the chapter ends at her side and the film into L2 is her under sail (SailingPicture.cs draws this same picture).

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/harbor.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1

#--- The wharf: its picture, and the row its deck's top is on (the bollards and the coil stand above it).
WHARF = (820, 300)
WHARF_DECK = 44
#--- The deck's top alone, the ledge he walks: the sea lies under it, which solid ground there would shut out.
WHARF_TOP = (820, 16)
#--- The bay seen across from the wharf (0.6): its picture, and the row the horizon is on.
BAY = (2400, 300)
BAY_HORIZON = 70
#--- The schooner, bow east: her picture, her waterline's row, and the lantern on her main boom.
SCHOONER = (660, 580)
WATERLINE = 506
SCHOONER_LIGHT = (128, 398)


def wharf(seed):
    """A timber wharf out over the water: planks on a heavy beam, piles down into the sea braced crosswise, two bollards, a coil of rope."""
    rnd = np.random.default_rng(seed)
    W, H = WHARF
    d = WHARF_DECK
    ops = []
    #--- The braces and the piles first, so the beam and the deck lie over their heads.
    piles = list(range(40, W - 60, 130)) + [W - 34]
    for a, b in zip(piles, piles[1:]):
        ops.append({'Op': 'tube', 'Spine': [[a, d + 40], [b, H - 30]], 'Width': 7, 'Ribs': 0})
    for x in piles:
        lean = rnd.uniform(-5, 5)
        ops.append({'Op': 'tube', 'Spine': [r1([x, d + 14]), r1([x + lean / 2, (d + H) / 2]), r1([x + lean, H + 8])], 'Width': [20, 17], 'Style': 'groove', 'Ribs': 0.5,
                    'Hi': 0.85, 'Bands': [0.12]})
    ops.append({'Op': 'tube', 'Spine': [[-6, d + 26], [W / 2, d + 27], [W + 6, d + 26]], 'Width': 18, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.85})
    #--- The deck: plank ends seen from the side, a seam between each.
    ops.append({'Op': 'form', 'Points': [[2, d], [W - 2, d], [W - 2, d + 16], [2, d + 16]], 'Sharp': True, 'Angle': 0, 'Lo': 0.1, 'Hi': 0.6})
    x = rnd.uniform(14, 30)
    while x < W - 6:
        ops.append({'Op': 'outline', 'Points': [r1([x, d + 1]), r1([x + rnd.uniform(-1, 1), d + 15])], 'Width': 1.0})
        x += rnd.uniform(20, 34)
    ops.append({'Op': 'shadow', 'Points': [[2, d + 16], [W - 2, d + 16], [W - 2, d + 40], [2, d + 40]], 'Edge': [[2, d + 16], [W - 2, d + 16]], 'Reach': 22})
    #--- Two bollards and a coil on the deck, toward the end she is moored at.
    for x in (W - 300, W - 60):
        ops.append({'Op': 'form', 'Points': [[x - 9, d], [x - 7, d - 26], [x - 12, d - 30], [x - 10, d - 38], [x + 10, d - 38], [x + 12, d - 30], [x + 7, d - 26], [x + 9, d]],
                    'Lo': 0.2, 'Hi': 0.9, 'Fine': True})
    for k in range(4):
        ops.append({'Op': 'tube', 'Spine': [[W - 220 - 26 + k * 2, d - 4 - k * 6], [W - 220, d - 2 - k * 6], [W - 220 + 26 - k * 2, d - 4 - k * 6]], 'Width': 6, 'Ribs': 0.5})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Weight': 'heavy', 'Ops': ops}


def wharf_top(seed):
    """The deck's plank ends alone, as the wharf has them: the one-way ledge laid over the wharf's picture."""
    rnd = np.random.default_rng(seed)
    W, H = WHARF_TOP
    ops = [{'Op': 'form', 'Points': [[2, 0], [W - 2, 0], [W - 2, H], [2, H]], 'Sharp': True, 'Angle': 0, 'Lo': 0.1, 'Hi': 0.6}]
    x = rnd.uniform(14, 30)
    while x < W - 6:
        ops.append({'Op': 'outline', 'Points': [r1([x, 1]), r1([x + rnd.uniform(-1, 1), H - 1])], 'Width': 1.0})
        x += rnd.uniform(20, 34)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Weight': 'heavy', 'Ops': ops}


def bay(seed):
    """The bay at night seen across from the wharf: the water out to a level horizon, its near edge coming round to the shore at the
    west end so the band has no ruled side, two schooners at anchor far out."""
    rnd = np.random.default_rng(seed)
    W, H = BAY
    h = BAY_HORIZON
    water = [[0, H], [50, h + 150], [150, h + 78], [300, h + 34], [480, h + 12], [700, h + 2], [W + 10, h], [W + 10, H]]
    ops = [{'Op': 'form', 'Points': water, 'Sharp': True, 'Angle': 0, 'Lo': 0.04, 'Hi': 0.3, 'Passes': 2, 'Fine': True}]
    for y in range(h + 12, H, 14):
        for x in rnd.uniform(0, W, 9):
            #--- Only where the water is at this row.
            edge = float(np.interp(-y, [-p[1] for p in water[:6]], [p[0] for p in water[:6]]))
            if x > edge + 20:
                ops.append({'Op': 'outline', 'Points': [r1([x, y]), r1([x + rnd.uniform(40, 120), y + rnd.uniform(-1, 1)])], 'Width': 0.7, 'Weight': 0.5})
    for x in (1180, 1820):
        ops.append({'Op': 'form', 'Points': [[x, h - 4], [x + 80, h - 5], [x + 70, h + 8], [x + 8, h + 8]], 'Sharp': True, 'Lo': 0.1, 'Hi': 0.7})
        for m in (26, 54):
            ops.append({'Op': 'tube', 'Spine': [[x + m, h - 3], [x + m + 1, h - 62]], 'Width': [3, 2], 'Ribs': 0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def schooner(seed):
    """The Brothers: a white two-masted schooner, gaff sails set and her jib, the bowsprit east, a lantern on the main boom."""
    W, H = SCHOONER
    wl = WATERLINE
    lx, ly = SCHOONER_LIGHT
    main, fore = 226, 408
    hull = [[26, wl - 62], [150, wl - 52], [330, wl - 50], [500, wl - 58], [590, wl - 74], [566, wl - 30], [520, wl + 34], [110, wl + 36], [48, wl + 4]]
    ops = [
        #--- The standing rigging behind everything: stays to the bowsprit, the topping lift.
        {'Op': 'outline', 'Points': [[fore, 44], [650, wl - 96]], 'Width': 0.8},
        {'Op': 'outline', 'Points': [[main, 20], [fore, 44]], 'Width': 0.8},
        {'Op': 'outline', 'Points': [[main, 20], [30, wl - 96]], 'Width': 0.8},
        #--- The sails: main and fore on their gaffs, the jib out to the bowsprit.
        {'Op': 'form', 'Points': [[main - 8, 96], [84, 66], [34, wl - 100], [main - 8, wl - 112]], 'Sharp': True, 'Angle': 80, 'Lo': 0.02, 'Hi': 0.3, 'Fine': True},
        {'Op': 'form', 'Points': [[fore - 8, 116], [286, 92], [248, wl - 108], [fore - 8, wl - 116]], 'Sharp': True, 'Angle': 80, 'Lo': 0.02, 'Hi': 0.3, 'Fine': True},
        {'Op': 'form', 'Points': [[fore + 8, 70], [640, wl - 100], [fore + 26, wl - 104]], 'Sharp': True, 'Angle': 60, 'Lo': 0.02, 'Hi': 0.26, 'Fine': True},
        #--- Reef points across the main and the fore.
        {'Op': 'rivets', 'Path': [[60, wl - 170], [main - 12, wl - 176]], 'Spacing': 22, 'R': 1.2},
        {'Op': 'rivets', 'Path': [[262, wl - 176], [fore - 12, wl - 180]], 'Spacing': 22, 'R': 1.2},
        #--- Gaffs, booms, bowsprit, then the masts over them.
        {'Op': 'tube', 'Spine': [[main, 98], [80, 64]], 'Width': [6, 4], 'Ribs': 0},
        {'Op': 'tube', 'Spine': [[fore, 118], [282, 90]], 'Width': [6, 4], 'Ribs': 0},
        {'Op': 'tube', 'Spine': [[main, wl - 110], [26, wl - 98]], 'Width': [8, 5], 'Style': 'groove', 'Ribs': 0.5},
        {'Op': 'tube', 'Spine': [[fore, wl - 114], [244, wl - 106]], 'Width': [7, 5], 'Style': 'groove', 'Ribs': 0.5},
        {'Op': 'tube', 'Spine': [[560, wl - 70], [652, wl - 98]], 'Width': [9, 4], 'Style': 'groove', 'Ribs': 0.5},
        {'Op': 'tube', 'Spine': [[main, wl - 50], [main + 1, 14]], 'Width': [13, 6], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Bands': [0.42]},
        {'Op': 'tube', 'Spine': [[fore, wl - 54], [fore + 1, 38]], 'Width': [12, 6], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Bands': [0.42]},
        #--- The lantern hung under the main boom.
        {'Op': 'outline', 'Points': [[lx, wl - 104], [lx, ly - 8]], 'Width': 0.8},
        {'Op': 'form', 'Points': [[lx - 7, ly - 8], [lx + 7, ly - 8], [lx + 5, ly + 10], [lx - 5, ly + 10]], 'Sharp': True, 'Lo': 0.0, 'Hi': 0.1, 'Passes': 1},
        #--- The hull: white topsides worked along her length, the wale, the cabin trunk, a hawse eye at the bow.
        {'Op': 'form', 'Points': [[250, wl - 52], [254, wl - 74], [352, wl - 74], [356, wl - 52]], 'Sharp': True, 'Lo': 0.06, 'Hi': 0.5},
        {'Op': 'form', 'Points': hull, 'Along': [[26, wl - 20], [590, wl - 30]], 'Lo': 0.04, 'Hi': 0.7},
        {'Op': 'tube', 'Spine': [[28, wl - 60], [150, wl - 50], [330, wl - 48], [500, wl - 56], [588, wl - 72]], 'Width': 7, 'Style': 'groove', 'Ribs': 0.5},
        {'Op': 'outline', 'Points': [[40, wl - 26], [330, wl - 14], [560, wl - 30]], 'Width': 1.4},
        {'Op': 'rivets', 'Path': [[70, wl - 36], [330, wl - 28], [540, wl - 40]], 'Spacing': 26, 'R': 1.4},
        {'Op': 'port', 'At': [540, wl - 46], 'R': 8, 'Ribbed': True},
        #--- The rudder under her counter.
        {'Op': 'form', 'Points': [[44, wl - 6], [58, wl - 2], [62, wl + 34], [40, wl + 34]], 'Sharp': True, 'Lo': 0.2, 'Hi': 0.8},
    ]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


DRAWINGS = [
    ('BP606WHARF', "Montecristi's wharf at L1's end: its deck's top on row WHARF_DECK, piles into the sea.", lambda: wharf(6061), {}),
    ('BP617WHARFTOP', "The wharf's deck top alone: the one-way ledge over BP606WHARF.", lambda: wharf_top(6171), {}),
    ('BP618BAY', "Montecristi's bay at night across from the wharf (0.6), its horizon on row BAY_HORIZON.", lambda: bay(6181), {'Mipmaps': True}),
    ('BP607BROTHERS', 'The schooner Brothers moored at the wharf, sails set, a lantern on her main boom (Glow at SCHOONER_LIGHT); the sailing film draws her too.',
     lambda: schooner(6071), {}),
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
