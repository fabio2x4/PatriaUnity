"""Lays la cañada into L3 (PATRIA 3.4c, milestone 4): a gorge between the dry ground and the hillside. A rock rim with a log on it, a
near fall pouring over its lip into a pool (wading at the cliff's foot, deep beyond, a cut bank across), a liana from a jagüey's branch,
the far wall with the main fall, a cascade, ferns, malanga and lianas in front, and its life: cotorras, a tocororo, a zunzún, a jutía,
biajacas, leaves coming down.

Ways across the deep: push the log off the rim (the current lays it against the cut bank as a bridge), or catch the liana off the rim
and swing. Fallen in, the deep carries him back to the shallows, and the rim is a ledge catch up from there.

Run once after tools/inland/shift.py L3.json 39229 4800 opened the room; rerunning replaces what it laid (every Id it writes starts
"gorge", the ground keeps its own). The art is tools/ballpen/canada.py's; the ground is art/ballpen/plans/L3_canada.json.
    py tools/inland/canada.py [level.json]
"""
import io
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import floats
import terrain
from shift import fmt
from palmar import still, size, sunk, card

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')
PLAN = os.path.join(ROOT, 'art', 'ballpen', 'plans', 'L3_canada.json')

C0, W = 39229, 4800
X1 = C0 + W
ROSE = '#EEC6BD'
GROUND_IDS = tuple(g + t for g in ('the gorge rim', 'the gorge cut bank', 'the gorge east') for t in ('', ' tread', ' tread near'))

#--- The rim's lip, the pool and the cut bank, in world x; the water's surface.
LIP, DEEP, BANK, SURFACE = C0 + 1352, C0 + 1452, C0 + 1902, 620

#--- [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: after the palmar, the rain still lifted, a soft light high on the left.
MOOD = [C0 - 300, X1 + 200, 900, 1.0, 0.35, 0.15, 0.25, 0.0, 0.35]
HAZE = {'From': C0 - 800, 'To': X1 + 600, 'Fall': 1000, 'Color': ROSE}

#--- The liana: its pivot at the branch's fork, and its length.
PIVOT, LIANA = (C0 + 1660, 250), 220


def aligned(x_prop, offset):
    """The x that puts something at a depth offset pixels into a prop at the same depth, as both slide: the same in every view."""
    return x_prop + offset


def lay(level):
    rnd = np.random.default_rng(1896)
    ground = floats.Ground(level)
    out = []

    #--- The pool: shallows at the cliff's foot, then the deep, its current running east to the cut bank, him drifted back west.
    out.append({'kind': 'water', 'Id': 'gorge shallows', 'Position': [LIP, SURFACE], 'Size': [DEEP - LIP, 42], 'Look': 'Clear', 'Hue': 'Blue', 'Shore': True, 'Wade': True,
                'Face': 18, 'Foam': 0.7, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'})
    out.append({'kind': 'water', 'Id': 'gorge pool', 'Position': [DEEP, SURFACE], 'Size': [BANK - DEEP, 220], 'Bed': True, 'Look': 'Clear', 'Hue': 'Blue', 'Shore': True,
                'Current': 22, 'DriftTo': LIP + 48, 'Buoyancy': 4700, 'Face': 30,
                'Reflect': 0.75, 'Foam': 0.55, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'})

    #--- The log across the rim, and the near fall pouring over the lip in front of him.
    out.append({'kind': 'pushable', 'Id': 'gorge log', 'Position': [C0 + 900, 308], 'TextureName': 'BP023LOG', 'Scale': 1, 'Intent': 'Pushable',
                'Floats': True, 'Weight': 1.5, 'Steers': False, 'Grip': 0.4})
    out.append({'kind': 'falls', 'Id': 'gorge near fall', 'Position': [LIP - 52, -220], 'Size': [100, 850], 'Front': True, 'Flow': 620, 'Intent': 'Falls'})

    #--- The liana from the jagüey's branch, which comes down out of the top of the view to its fork.
    out.append({'kind': 'rope', 'Id': 'gorge liana', 'Pivot': [PIVOT[0], PIVOT[1]], 'Length': LIANA, 'Angle': 0, 'Sway': 5, 'TextureName': 'BP128LIANACORD', 'Scale': 1, 'Intent': 'Rope'})
    out.append(still('gorge branch', PIVOT[0] - 40, PIVOT[1] - 400, 'BP067BRANCH', Passable=True))

    #--- The far wall at 0.55 with the main fall in its notch, the wall's foot below the pool in every view.
    cliff_x = C0 + 950
    cliff_y = sunk(ground, 'BP064CLIFF', cliff_x, 100, 0.55)
    out.append(still('gorge far wall', cliff_x, cliff_y, 'BP064CLIFF', Depth=0.55))
    out.append({'kind': 'falls', 'Id': 'gorge main fall', 'Position': [aligned(cliff_x, 495), int(cliff_y) + 108], 'Size': [110, 520], 'Depth': 0.55, 'Flow': 700, 'Intent': 'Falls'})

    #--- The cascade at 0.8, its stream down two of its steps.
    cas_x = C0 + 260
    cas_y = sunk(ground, 'BP065CASCADE', cas_x, 200, 0.8)
    out.append(still('gorge cascade', cas_x, cas_y, 'BP065CASCADE', Depth=0.8))
    out.append({'kind': 'falls', 'Id': 'gorge cascade fall upper', 'Position': [aligned(cas_x, 128), int(cas_y) + 30], 'Size': [70, 110], 'Depth': 0.8, 'Flow': 420, 'Intent': 'Falls'})
    out.append({'kind': 'falls', 'Id': 'gorge cascade fall lower', 'Position': [aligned(cas_x, 268), int(cas_y) + 112], 'Size': [66, 260], 'Depth': 0.8, 'Flow': 480, 'Intent': 'Falls'})

    #--- The jagüey behind the cut bank, the jutía on its trunk.
    jx = C0 + 1960
    jy = sunk(ground, 'BP066JAGUEY', jx, 0, 0.85)
    out.append(still('gorge jaguey', jx, jy, 'BP066JAGUEY', Depth=0.85))
    out.append({'kind': 'creature', 'Id': 'gorge jutia', 'Species': 'Perch', 'Position': [aligned(jx, 280), int(jy) + 420], 'TextureName': 'BP076JUTIA', 'Scale': 0.8,
                'Depth': 0.85, 'Frames': 4, 'Startle': 300, 'FleesUp': True, 'Pace': 170, 'Intent': 'Creature'})

    #--- Royal palms from the palmar still standing back here, sparse, and boulders.
    for k, x in enumerate((C0 - 200, C0 + 700, C0 + 2600, C0 + 3300, C0 + 4300)):
        depth = (0.6, 0.75)[k % 2]
        out.append(still(f'gorge trunk {k}', x, 0, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB')[k % 2] + card(rnd), Depth=depth, Tall=True))
    for k, x in enumerate((C0 + 2900, C0 + 3900)):
        tex = ('BP050BOULDERPA', 'BP051BOULDERPB')[k % 2]
        out.append(still(f'gorge boulder {k}', x, sunk(ground, tex, x, 400, 0.75), tex, Depth=0.75))

    #--- His line: the zunzún's flowers on the approach, ferns, a bromelia, flowers past the pool.
    bush = C0 + 590
    bw, bh = size('BP075FLOWERBUSH')
    out.append(still('gorge flower bush', bush, ground(bush + bw / 2) + 8 - bh, 'BP075FLOWERBUSH', Passable=True))
    out.append({'kind': 'creature', 'Id': 'gorge zunzun', 'Species': 'Perch', 'Position': [bush + 70, int(ground(bush + bw / 2) - 120)], 'TextureName': 'BP074ZUNZUN',
                'Scale': 0.9, 'Frames': 2, 'Hovers': True, 'Startle': 140, 'Pace': 380, 'Intent': 'Creature'})
    for k, (x, tex) in enumerate(((C0 + 200, 'BP052FERN'), (C0 + 2450, 'BP052FERN'), (C0 + 3000, 'BP053BROMELIA'), (C0 + 3600, 'BP052FERN'), (C0 + 4250, 'BP054FLOWERS'))):
        tw, th = size(tex)
        out.append(still(f'gorge plant {k}', x, ground(x + tw / 2) + 8 - th, tex, Passable=True, FlipX=bool(k % 2)))

    #--- In front, swaying; none of them over the pool while the view is on it.
    for k, (x, tex, depth, sway, y) in enumerate(((C0 + 120, 'BP068TREEFERN', 1.3, 1.2, 150), (C0 + 820, 'BP069MALANGA', 1.25, 2.5, 490), (C0 + 900, 'BP070LIANAFRONT', 1.4, 3.5, -170),
                                                   (C0 + 2300, 'BP069MALANGA', 1.25, 2.5, 490), (C0 + 2420, 'BP070LIANAFRONT', 1.4, 3.5, -170), (C0 + 3250, 'BP068TREEFERN', 1.3, 1.2, 150),
                                                   (C0 + 3800, 'BP070LIANAFRONT', 1.4, 3.5, -170), (C0 + 4150, 'BP069MALANGA', 1.25, 2.5, 490))):
        tw, th = size(tex)
        pivot = {'SwayPivot': [tw // 2, 0]} if 'LIANA' in tex else {}
        out.append(still(f'gorge front {k}', x, y, tex, Depth=depth, Sway=sway, FlipX=bool(k % 2), **pivot))

    #--- Mist off the falls, between the depths.
    for k, (depth, y, h, drift, op) in enumerate(((0.6, 470, 170, 7, 0.5), (0.7, 500, 140, -6, 0.4), (0.9, 540, 110, 9, 0.3))):
        out.append({'kind': 'mist', 'Id': f'gorge mist {k}', 'Position': [C0 + 300, y], 'Size': [2600, h], 'Depth': depth, 'Drift': drift, 'Opacity': op, 'Intent': 'Mist'})

    #--- Leaves coming down: on the approach, over the pool (they ride it), and past it.
    for k, (x0, x1, floor, rate) in enumerate(((C0 + 100, C0 + 1300, 430, 0.5), (LIP, BANK, 700, 0.7), (BANK + 100, C0 + 3800, 520, 0.4))):
        out.append({'kind': 'leaves', 'Id': f'gorge leaves {k}', 'Position': [x0, -40], 'Size': [x1 - x0, floor + 40], 'Rate': rate,
                    'Textures': ['BP078LEAFA', 'BP079LEAFB', 'BP080LEAFC'], 'Intent': 'Leaves'})

    #--- Its life: cotorras across the far band, the tocororo on the branch, biajacas in the deep.
    out.append({'kind': 'creature', 'Id': 'gorge cotorras', 'Species': 'Flock', 'Position': [C0, 170], 'TextureName': 'BP071COTORRA', 'Scale': 0.55,
                'Depth': 0.45, 'Count': 6, 'Frames': 2, 'Beats': 6, 'Pace': 320, 'WakesAtX': C0 + 400, 'MinX': C0 - 500, 'MaxX': X1 + 800, 'Intent': 'Creature'})
    out.append({'kind': 'creature', 'Id': 'gorge tocororo', 'Species': 'Perch', 'Position': [C0 + 1880, PIVOT[1] - 72], 'TextureName': 'BP072TOCORORO', 'Scale': 0.8,
                'Frames': 4, 'Startle': 280, 'Pace': 300, 'Intent': 'Creature'})
    out.append({'kind': 'creature', 'Id': 'gorge biajacas', 'Species': 'Leap', 'Position': [DEEP, SURFACE + 30], 'TextureName': 'BP077BIAJACA', 'Scale': 1,
                'Count': 2, 'MinX': DEEP + 30, 'MaxX': BANK - 30, 'Intent': 'Creature'})
    return out


def main(path=LEVEL):
    text = io.open(path, encoding='utf-8').read()
    level = json.loads(text)
    lines = text.split('\n')

    def mine(o):
        return str(o.get('Id', '')).startswith('gorge') or o.get('Id') in GROUND_IDS

    #--- What a previous run laid comes out first.
    def ours(line):
        s = line.strip().rstrip(',')
        if not s.startswith('{ "kind"'):
            return False
        try:
            return mine(json.loads(s))
        except ValueError:
            return False
    lines = [l for l in lines if not ours(l)]

    summary = terrain.build(json.load(open(PLAN, encoding='utf-8')), bottom=1000)
    ground_objs = [o for s in summary for o in s['level']]
    level['WorldObjects'] = [o for o in level['WorldObjects'] if not mine(o)] + ground_objs
    objs = ground_objs + lay(level)

    #--- After the dry ground, in the file's one-object-a-line style.
    at = next(i for i, l in enumerate(lines) if '"Id": "the dry ground tread near"' in l) + 1
    lines[at:at] = ['    ' + fmt(o) + ',' for o in objs]
    text = '\n'.join(lines)

    #--- Its spans join the palmar's: the mood, the haze, and the view sinking over the pool.
    doc = json.loads(text)
    spans = {'Moods': [m for m in doc.get('Moods', []) if not C0 - 1000 < m[0] < X1] + [MOOD],
             'Hazes': [h for h in doc.get('Hazes', []) if not C0 - 1000 < h['From'] < X1] + [HAZE],
             'Deeps': [d for d in doc.get('Deeps', []) if not C0 < d[0] < X1] + [[LIP - 60, BANK + 60]]}
    for key, value in spans.items():
        block = '  "%s": [ %s ],' % (key, ', '.join(fmt(v) for v in sorted(value, key=lambda v: v[0] if isinstance(v, list) else v['From'])))
        lines = text.split('\n')
        old = next((i for i, l in enumerate(lines) if l.startswith('  "%s":' % key)), None)
        lines = [l for l in lines if not l.startswith('  "%s":' % key)]
        anchor = old if old is not None else next(i for i, l in enumerate(lines) if l.startswith('  "BottomY":')) + 1
        lines.insert(anchor, block)
        text = '\n'.join(lines)

    #--- Two checkpoints, on its ground: before the rim, and on the cut bank.
    ground = floats.Ground(level)
    points = [p for p in json.loads(text)['Checkpoints'] if not C0 < p[0] < X1]
    points = sorted(points + [[x, int(ground(x) - 175)] for x in (C0 + 300, BANK + 400)])
    block = re.search(r'"Checkpoints": \[(.*?)\n  \]', text, re.S)
    text = text[:block.start()] + '"Checkpoints": [\n' + ',\n'.join('    [ %d, %d ]' % (x, y) for x, y in points) + '\n  ]' + text[block.end():]

    json.loads(text)
    #--- Written as shift.py writes it, in the platform's line endings.
    io.open(path, 'w', encoding='utf-8').write(text)
    print(len(objs), 'objects laid')


if __name__ == '__main__':
    main(*sys.argv[1:2])
