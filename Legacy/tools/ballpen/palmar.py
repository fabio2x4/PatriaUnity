"""The palmar of L3 (PATRIA 3.4c, milestone 3): royal palm trunks at seven depths, their feet, boulders, the small life on his line,
a chipojo, a garza crossing far off, and lianas between the far trunks. Gris's red, under the red moon.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/palmar.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
A trunk repeats up and down (TileY), so a Tall prop in the level draws it past both edges of the view at any height.
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
ART = os.path.join(ROOT, 'art')

#--- Each trunk and foot on three cards, so the palmar is not all one red: rojo keeps the plain name, the others take a suffix.
CARDS = (('rojo', ''), ('brown', 'BROWN'), ('crimson', 'CRIMSON'))

TILE = 512      # the repeat of a trunk
OVERLAP = 96    # drawn past the repeat and faded into its top
PAD = 30        # each side of a trunk that stands on a foot, for the foot's flare


def write(name, doc):
    with open(os.path.join(ART, 'ballpen', name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n')
        keys = [k for k in doc if k != 'Ops']
        for k in keys:
            f.write(f' {json.dumps(k)}: {json.dumps(doc[k], ensure_ascii=False)},\n')
        f.write(' "Ops": [\n')
        f.write(',\n'.join('  ' + json.dumps(op, ensure_ascii=False) for op in doc['Ops']))
        f.write('\n ]\n}\n')


#--- What build.py and the sweep decide about a drawing, kept in its sheet entry when the drawing's module writes it again.
KEEP = ('Bleed', 'Pad', 'Inset')


def upsert(entries):
    path = os.path.join(ART, 'ballpen.json')
    book = json.load(open(path, encoding='utf-8'))
    names = {e['Name'] for e in entries}
    #--- Kept from the book when a rebuilt entry does not name its own: Bleed (sides run off on purpose) and the Pad or Inset build.py
    #--- grew; a dropped Pad would be grown again and its placements moved twice.
    kept = {e['Name']: {k: e[k] for k in KEEP if k in e} for e in book['Drawings'] if e['Name'] in names}
    entries = [dict(kept.get(e['Name'], {}), **e) for e in entries]
    book['Drawings'] = [e for e in book['Drawings'] if e['Name'] not in names] + entries
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(book, f, indent=2)
        f.write('\n')


def r1(v):
    return [round(float(a), 1) for a in v]


def scars(rnd, x0, x1, y0, y1, gap, width=1.0):
    """Leaf scars round a royal palm: short arcs across the trunk, broken, a little lower in the middle."""
    ops, y = [], y0 + rnd.uniform(4, gap)
    while y < y1:
        sag = rnd.uniform(1.5, 4.0)
        a, b = x0 + rnd.uniform(0, 4), x1 - rnd.uniform(0, 4)
        ops.append({'Op': 'outline', 'Points': [r1([a, y]), r1([(a + b) / 2, y + sag]), r1([b, y + rnd.uniform(-1, 1)])], 'Width': width})
        y += gap * rnd.uniform(0.7, 1.3)
    return ops


def trunk(style, w, seed, pad=0, paper='rojo'):
    """One trunk, TILE + OVERLAP tall: straight sides, as a royal palm's are, so the repeat's edges meet."""
    rnd = np.random.default_rng(seed)
    W, H = w + 2 * pad, TILE + OVERLAP
    x0, x1, cx = pad, pad + w, pad + w / 2
    body = [[x0, -4], [x1, -4], [x1, H + 4], [x0, H + 4]]
    doc = {'Size': [W, H], 'Seed': seed, 'Paper': paper}
    if style == 'flat':
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Lo': 0.0, 'Hi': 0.16, 'Rim': 0.0, 'Passes': 1, 'Width': 0.9}]
    elif style == 'back':
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Along': [[cx, -4], [cx, H + 4]], 'Lo': 0.02, 'Hi': 0.45}]
        ops += scars(rnd, x0, x1, 0, H, 90, 0.9)
    elif style == 'mid':
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Along': [[cx, -4], [cx, H + 4]], 'Lo': 0.04, 'Hi': 0.62}]
        ops += scars(rnd, x0, x1, 0, H, 56, 1.1)
    elif style == 'line':
        #--- His line, in the flower sheet's manner: the trunk a grooved pipe, its rings the leaf scars, one collar.
        ops = [{'Op': 'tube', 'Spine': [[cx, -20], [cx, H + 20]], 'Width': w, 'Style': 'groove', 'Ribs': 0.62, 'Hi': 0.8}]
        ops += scars(rnd, x0 + 2, x1 - 2, 0, H, 70, 1.2)
    else:
        doc['Weight'] = 'heavy'
        ops = [{'Op': 'form', 'Points': body, 'Sharp': True, 'Along': [[cx, -4], [cx, H + 4]]}]
        ops += scars(rnd, x0, x1, 0, H, 48, 1.6)
    doc['Ops'] = ops
    return doc


#--- Name, note, style, width, seed, pad. Widths grow with depth, about as the plan's table: 90 at most at 1.5.
TRUNKS = [
    ('BP038TRUNKFARA', 'A far royal palm (0.35-0.45): flat tone only, the haze does the rest.', 'flat', 24, 381, 0),
    ('BP039TRUNKFARB', 'A far royal palm, a little wider.', 'flat', 30, 382, 0),
    ('BP040TRUNKBACKA', 'A royal palm at 0.6-0.75: a shaded side and a few rings.', 'back', 34, 383, 0),
    ('BP041TRUNKBACKB', 'Another, wider.', 'back', 42, 384, 0),
    ('BP042TRUNKMIDA', 'A royal palm just behind his line (0.9), standing on BP047FOOTMIDA.', 'mid', 44, 385, PAD),
    ('BP043TRUNKLINEA', 'A royal palm on his line: a grooved pipe ringed with leaf scars, on BP048FOOTLINEA.', 'line', 50, 386, PAD),
    ('BP044TRUNKLINEB', 'Another on his line, slimmer, on BP049FOOTLINEB.', 'line', 44, 387, PAD),
    ('BP045TRUNKFRONTA', 'A royal palm in front (1.25-1.5) in heavy pen, crossing the whole view.', 'heavy', 66, 388, 0),
    ('BP046TRUNKFRONTB', 'Another in front, wider: 88, the most at 1.5.', 'heavy', 88, 389, 0),
]


def foot(style, w, seed, paper='rojo'):
    """The swollen foot a royal palm stands on, as wide as its trunk at the top under a collar that hides the join, and roots into the ground."""
    rnd = np.random.default_rng(seed)
    W, H = w + 2 * PAD, 128
    x0, x1, cx = PAD, PAD + w, PAD + w / 2
    flare = [[x0, -2], [x1, -2], [x1 + 1, 40], [x1 + 6, 78], [x1 + 16, 104], [W - 4, 118], [W - 2, H - 2], [2, H - 2], [4, 118], [x0 - 16, 104], [x0 - 6, 78], [x0 - 1, 40]]
    ops = [{'Op': 'scribble', 'Region': [[2, H - 12], [W - 2, H - 12], [W - 2, H], [2, H]], 'Density': 0.8}]
    if style == 'line':
        ops.append({'Op': 'form', 'Points': flare, 'Along': [[cx, -2], [cx, H]], 'Lo': 0.08, 'Hi': 0.8, 'Fine': True})
    else:
        ops.append({'Op': 'form', 'Points': flare, 'Along': [[cx, -2], [cx, H]], 'Lo': 0.04, 'Hi': 0.62})
    ops += scars(rnd, x0 + 2, x1 - 2, 18, 70, 22, 1.1)
    for k in range(5):
        side = -1 if k % 2 else 1
        ops.append({'Op': 'root', 'Start': r1([cx + side * rnd.uniform(4, w / 2 + 10), H - 14]), 'Angle': round(90 + side * rnd.uniform(25, 60), 1),
                    'Length': round(rnd.uniform(14, 26), 1), 'Width': 1.4, 'Depth': 2})
    #--- The collar: a dark band round the top, the join to the repeat hidden under it, and the machine in it.
    ops.append({'Op': 'tube', 'Spine': [[x0 - 3, 7], [x1 + 3, 7]], 'Width': 13, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.95})
    ops.append({'Op': 'rivets', 'Path': [[x0 + 4, 7], [x1 - 4, 7]], 'Spacing': 9, 'R': 1.4})
    return {'Size': [W, H], 'Seed': seed, 'Paper': paper, 'Ops': ops}


FEET = [
    ('BP047FOOTMIDA', 'The foot BP042TRUNKMIDA stands on: a swollen base, roots, a riveted collar.', 'mid', 44, 391),
    ('BP048FOOTLINEA', 'The foot BP043TRUNKLINEA stands on.', 'line', 50, 392),
    ('BP049FOOTLINEB', 'The foot BP044TRUNKLINEB stands on.', 'line', 44, 393),
]


def boulder(w, h, seed, paper='gris'):
    """A rounded boulder, Gris's silhouette with the pen in it: BP007BOULDER's op list at another size and seed, its socket left out."""
    sx, sy = w / 240.0, h / 180.0
    S = lambda pts: [r1([x * sx, y * sy]) for x, y in pts]
    ops = [
        {'Op': 'scribble', 'Region': S([[10, 178], [30, 166], [210, 166], [236, 178]]), 'Density': 0.9},
        {'Op': 'form', 'Points': S([[14, 176], [20, 120], [48, 70], [96, 36], [150, 32], [196, 60], [222, 112], [228, 176]]), 'Hi': 0.8},
        {'Op': 'rivets', 'Path': S([[44, 160], [56, 112], [86, 74]]), 'Spacing': 13, 'R': 1.7},
    ]
    return {'Size': [w, h], 'Seed': seed, 'Paper': paper, 'Ops': ops}


def fern(seed):
    """A helecho: fronds arching out of one crown, each a stalk with its leaflets."""
    rnd = np.random.default_rng(seed)
    W, H = 160, 100
    ops = []
    for ang in [-150, -128, -106, -84, -62, -38]:
        a = np.radians(ang + rnd.uniform(-6, 6))
        L = rnd.uniform(54, 70)
        base = np.array([W / 2 + rnd.uniform(-6, 6), H - 6])
        pts = [base + L * t * np.array([np.cos(a), np.sin(a)]) + np.array([0, 0.3 * L * t * t]) for t in np.linspace(0, 1, 9)]
        ops.append({'Op': 'tube', 'Spine': [r1(q) for q in pts], 'Width': [2.4, 1.0], 'Ribs': 0})
        for i in range(2, 9):
            c, d = pts[i], pts[i] - pts[i - 1]
            d = d / max(1e-6, np.hypot(*d))
            n = np.array([-d[1], d[0]])
            size = 8.5 * (1 - i / 11.0)
            for side in (1, -1):
                tip = c + side * n * size + d * size * 0.5
                ops.append({'Op': 'form', 'Points': [r1(c - d * 1.5), r1(c + side * n * size * 0.5 + d * 2.5), r1(tip), r1(c + d * 2.0)], 'Lo': 0.05, 'Hi': 0.5, 'Passes': 1, 'Width': 0.8})
    ops.append({'Op': 'scribble', 'Region': [[W / 2 - 20, H - 6], [W / 2 + 20, H - 6], [W / 2 + 24, H], [W / 2 - 24, H]], 'Density': 0.8})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def bromelia(seed):
    """A bromelia: strap leaves fanning from the ground, a red spike in the middle ending in a socket."""
    rnd = np.random.default_rng(seed)
    W, H = 110, 96
    cx = W / 2
    ops = [{'Op': 'form', 'Points': [[cx - 5, H - 8], [cx - 6, 40], [cx - 2, 18], [cx + 3, 16], [cx + 6, 40], [cx + 5, H - 8]], 'Along': [[cx, H - 8], [cx, 16]], 'Lo': 0.05, 'Hi': 0.6},
           {'Op': 'port', 'At': [cx, 18], 'R': 5.5}]
    for ang in [-168, -148, -128, -112, -96, -80, -64, -48, -30, -12]:
        a = np.radians(ang + rnd.uniform(-6, 6))
        L = rnd.uniform(36, 52) * (1.0 - 0.3 * abs(np.cos(a)))
        base = np.array([cx + np.cos(a) * 4, H - 6])
        d = np.array([np.cos(a), np.sin(a)])
        n = np.array([-d[1], d[0]])
        tip = base + d * L + np.array([0, 0.25 * L * abs(np.cos(a))])
        mid = base + d * L * 0.55
        ops.append({'Op': 'form', 'Points': [r1(base - n * 4), r1(mid - n * 4.5), r1(tip), r1(mid + n * 4.5), r1(base + n * 4)], 'Along': [r1(base), r1(tip)], 'Lo': 0.06, 'Hi': 0.7})
    ops.append({'Op': 'scribble', 'Region': [[cx - 26, H - 8], [cx + 26, H - 8], [cx + 30, H], [cx - 30, H]], 'Density': 0.9})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'rojo', 'Ops': ops}


def flowers(seed):
    """Small flowers along the line, as Gris's: thin stalks with round heads."""
    rnd = np.random.default_rng(seed)
    W, H = 90, 64
    ops = []
    for k in range(6):
        x = 8 + k * 14 + rnd.uniform(-4, 4)
        top = np.array([x + rnd.uniform(-8, 8), rnd.uniform(10, 34)])
        ops.append({'Op': 'tube', 'Spine': [[round(x, 1), H - 2], r1([(x + top[0]) / 2 + rnd.uniform(-3, 3), (H + top[1]) / 2]), r1(top)], 'Width': [2.0, 1.2], 'Ribs': 0})
        ops.append({'Op': 'ball', 'At': r1(top), 'R': round(rnd.uniform(3.5, 6.0), 1)})
    ops.append({'Op': 'grass', 'Line': [[0, H - 1], [W, H - 1]], 'Spacing': [20, 40], 'Height': [6, 12]})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'rojo', 'Ops': ops}


def chipojo(seed):
    """A chipojo clinging head up to a trunk: a green lizard, its eye a socket, its tail running down the bark."""
    W, H = 34, 112
    cx = W / 2
    legs = [[[cx - 3, 34], [cx - 13, 30], [cx - 15, 22]], [[cx + 3, 34], [cx + 13, 30], [cx + 15, 22]],
            [[cx - 3, 54], [cx - 13, 58], [cx - 15, 66]], [[cx + 3, 54], [cx + 13, 58], [cx + 15, 66]]]
    ops = [{'Op': 'tube', 'Spine': [[cx, 58], [cx + 2, 76], [cx - 1, 94], [cx + 1, 110]], 'Width': [7, 1.5], 'Ribs': 0.5}]
    ops += [{'Op': 'tube', 'Spine': leg, 'Width': [3, 2], 'Ribs': 0} for leg in legs]
    ops += [
        {'Op': 'form', 'Points': [[cx - 6, 60], [cx - 7, 40], [cx - 6, 24], [cx - 4, 10], [cx, 2], [cx + 4, 10], [cx + 6, 24], [cx + 7, 40], [cx + 6, 60]], 'Along': [[cx, 60], [cx, 2]], 'Lo': 0.05, 'Hi': 0.65},
        {'Op': 'port', 'At': [cx - 2, 12], 'R': 2.6},
    ]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def garza(seed):
    """A garza in flight, two frames side by side (wings up, wings down), for a Flock: only its outline is seen, far off."""
    FW, H = 110, 70
    ops = []
    for f, up in enumerate((True, False)):
        P = lambda pts, o=f * FW: [[x + o, y] for x, y in pts]
        ops.append({'Op': 'tube', 'Spine': P([[30, 38], [12, 41], [2, 43]]), 'Width': [2.2, 1.4], 'Ribs': 0})
        ops.append({'Op': 'form', 'Points': P([[28, 34], [50, 29], [72, 31], [82, 37], [70, 43], [48, 44], [30, 41]]), 'Lo': 0.05, 'Hi': 0.4})
        ops.append({'Op': 'form', 'Points': P([[78, 34], [86, 28], [92, 31], [90, 37], [82, 38]]), 'Lo': 0.05, 'Hi': 0.4})
        ops.append({'Op': 'tube', 'Spine': P([[92, 32], [100, 33], [108, 34]]), 'Width': [2.4, 0.8], 'Ribs': 0})
        wing = [[44, 33], [56, 4], [70, 2], [64, 32]] if up else [[44, 40], [54, 66], [68, 68], [64, 40]]
        ops.append({'Op': 'form', 'Points': P(wing), 'Lo': 0.05, 'Hi': 0.4})
    return {'Size': [FW * 2, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def liana(w, h, seed):
    """A liana hung between two far trunks, Gris's pipe: a grooved line sagging across, and a short end hanging with a ball."""
    rnd = np.random.default_rng(seed)
    sag = h * 0.45
    pts = [[2 + (w - 4) * t, 4 + sag * 4 * t * (1 - t) + rnd.uniform(-2, 2)] for t in np.linspace(0, 1, 9)]
    ops = [{'Op': 'tube', 'Spine': [r1(q) for q in pts], 'Width': 3.2, 'Style': 'groove', 'Ribs': 0.9, 'Hi': 0.7}]
    mid = pts[len(pts) // 3]
    ops.append({'Op': 'tube', 'Spine': [r1(mid), r1([mid[0] + 2, mid[1] + 22]), r1([mid[0] - 1, mid[1] + 40])], 'Width': [2.4, 1.6], 'Ribs': 0, 'Cap2': 'ball'})
    return {'Size': [w, int(sag) + 60], 'Seed': seed, 'Paper': 'rojo', 'Ops': ops}


OTHERS = [
    ('BP050BOULDERPA', "A rounded boulder in the palmar, Gris's silhouette (behind, 0.6-0.75, and on his line).", lambda: boulder(220, 150, 501)),
    ('BP051BOULDERPB', 'A smaller boulder in the palmar.', lambda: boulder(150, 104, 502)),
    ('BP052FERN', 'A helecho on his line in the palmar.', lambda: fern(503)),
    ('BP053BROMELIA', 'A bromelia on his line in the palmar.', lambda: bromelia(504)),
    ('BP054FLOWERS', 'Small red flowers along his line in the palmar.', lambda: flowers(505)),
    ('BP055CHIPOJO', 'A chipojo clinging head up to a trunk on his line.', lambda: chipojo(506)),
    ('BP056GARZA', 'A garza in flight, two frames (wings up, down), crossing far off as a Flock.', lambda: garza(507)),
    ('BP057LIANA', "A liana hung between two far trunks (0.45), as Gris's pipes.", lambda: liana(170, 90, 508)),
]


def build(only=()):
    entries = []
    for base, note, style, w, seed, pad in TRUNKS:
        for paper, suffix in CARDS:
            name = base + suffix
            if only and name not in only and base not in only:
                continue
            write(name, dict({'Note': note + (f' On {paper}.' if suffix else '')}, **trunk(style, w, seed, pad, paper)))
            entries.append({'Name': name, 'Note': note, 'TileY': OVERLAP})
    for base, note, style, w, seed in FEET:
        for paper, suffix in CARDS:
            name = base + suffix
            if only and name not in only and base not in only:
                continue
            write(name, dict({'Note': note + (f' On {paper}.' if suffix else '')}, **foot(style, w, seed, paper)))
            entries.append({'Name': name, 'Note': note})
    for name, note, make in OTHERS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append({'Name': name, 'Note': note})
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
