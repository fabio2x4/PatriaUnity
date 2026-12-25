"""Lays el palmar into L3 (PATRIA 3.4c, milestone 3): its ground, royal palms at seven depths, boulders, lianas, mist bands, the small
life on his line, a chipojo, a garza crossing far off, and the spans that turn the stretch rose and still.

Run once after tools/inland/shift.py L3.json 29629 6400 opened the room; rerunning replaces what it laid (every Id it writes starts
"palmar", and the ground keeps its own Ids). The art is tools/ballpen/palmar.py's; the ground is art/ballpen/plans/L3_palmar*.json.
    py tools/inland/palmar.py [level.json]
"""
import io
import json
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import floats
import terrain
from shift import fmt

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
PLANS = [os.path.join(ROOT, 'art', 'ballpen', 'plans', n) for n in ('L3_palmar.json', 'L3_palmar2.json')]

#--- Four ground pieces long: Fabio found 3200 too short for it (2026-10-29).
X0, X1 = 29629, 36029
ROSE = '#EEC6BD'
GROUND_IDS = tuple(g + t for g in ('the palmar', 'the palmar middle', 'the palmar deep', 'the palmar east') for t in ('', ' tread', ' tread near'))

#--- [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: the rain lifts, the motes hang, the edges close a little.
MOOD = [X0 - 300, X1 + 250, 900, 1.0, 0.5, 0.18, 0.0, 0.0, 0.55]
#--- Wider than the mood, so the trunks seen from the grove and the hollow are already washed.
HAZE = {'From': X0 - 1000, 'To': X1 + 1000, 'Fall': 1000, 'Color': ROSE}


def size(name):
    return Image.open(pictures.place(name + '.png')).size


def still(id_, x, y, tex, **kw):
    return dict({'kind': 'still', 'Id': id_, 'Position': [int(round(x)), int(round(y))], 'TextureName': tex, 'Scale': kw.pop('Scale', 1)}, Intent='Still', **kw)


def card(rnd):
    """The suffix of a trunk's card: rojo, brown or crimson, so the palmar is not all one red."""
    return ('', 'BROWN', 'CRIMSON')[int(rnd.choice(3, p=(0.4, 0.3, 0.3)))]


def sunk(ground, tex, x, y, depth, scale=1.0, flip=False, sink=4):
    """The y that keeps a behind drawing's foot under the tread in every view it is seen in."""
    w, h = size(tex)
    rise, _ = floats.worst_rise(ground, (w, h, w / 2, w * 0.3), x, y, scale, depth, flip)
    return y + rise + sink


def lay(level):
    rnd = np.random.default_rng(1895)
    ground = floats.Ground(level)
    out = []

    #--- Far and back: tall trunks only, their feet always under the ground.
    bands = [(0.35, ('BP038TRUNKFARA', 'BP039TRUNKFARB'), 240, 500), (0.45, ('BP038TRUNKFARA', 'BP039TRUNKFARB'), 260, 450),
             (0.6, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB'), 290, 350), (0.75, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB'), 330, 250)]
    far45 = []
    for depth, texs, step, margin in bands:
        x, k = X0 - margin + rnd.uniform(0, step), 0
        while x < X1 + margin:
            tex = texs[int(rnd.integers(0, 2))] + card(rnd)
            out.append(still(f'palmar trunk {depth:g} {k}', x, 0, tex, Depth=depth, Tall=True, FlipX=bool(rnd.integers(0, 2))))
            if depth == 0.45:
                far45.append((x, tex))
            #--- Thinning out toward both ends, so the palmar opens rather than stopping like a wall.
            edge = min(1.0, min(x - (X0 - margin), (X1 + margin) - x) / 900.0)
            x += step * rnd.uniform(0.7, 1.3) / (0.3 + 0.7 * max(0.0, edge))
            k += 1

    #--- Lianas between neighbouring trunks at 0.45, from the middle of one to the middle of the next.
    for k, ((xa, ta), (xb, tb)) in enumerate(zip(far45, far45[1:])):
        if k % 3 != 1:
            continue
        d, wa = 0.45, size(ta)[0]
        span = d * ((xb + size(tb)[0] / 2) - (xa + wa / 2))
        scale = round(span / size('BP057LIANA')[0], 3)
        xl = xa + wa / 2 + (1 - d) * span / (2 * d)
        out.append(still(f'palmar liana {k}', xl, rnd.uniform(110, 230), 'BP057LIANA', Depth=d, Scale=scale))

    #--- Boulders behind, standing on the ground in every view.
    for k, x in enumerate(np.arange(X0 + 180, X1, 620) + rnd.uniform(-120, 120, len(np.arange(X0 + 180, X1, 620)))):
        depth, tex = (0.6, 0.75)[k % 2], ('BP050BOULDERPA', 'BP051BOULDERPB')[int(rnd.integers(0, 2))]
        flip = bool(k % 2)
        out.append(still(f'palmar boulder {k}', x, sunk(ground, tex, x, 400, depth, flip=flip), tex, Depth=depth, FlipX=flip))

    #--- Just behind (0.9) and on his line: trunks on their feet.
    w, fh = size('BP047FOOTMIDA')
    mids = [x for x in np.arange(X0 + 120, X1, 380) + rnd.uniform(-60, 60, len(np.arange(X0 + 120, X1, 380))) if X0 + 400 < x < X1 - 400 or rnd.uniform() < 0.5]
    for k, x in enumerate(mids):
        c = card(rnd)
        out.append(still(f'palmar trunk 0.9 {k}', x, sunk(ground, 'BP047FOOTMIDA', x, 400, 0.9, sink=8), 'BP042TRUNKMIDA' + c, Depth=0.9, Tall=True, Foot='BP047FOOTMIDA' + c))
    line = [(x + rnd.uniform(-70, 70), 'AB'[k % 2]) for k, x in enumerate(np.arange(X0 + 330, X1 - 200, 440))]
    for k, (x, v) in enumerate(line):
        c = card(rnd)
        tex, foot = ('BP043TRUNKLINEA' if v == 'A' else 'BP044TRUNKLINEB') + c, ('BP048FOOTLINEA' if v == 'A' else 'BP049FOOTLINEB') + c
        fw, fh = size(foot)
        g = max(ground(x + fw / 2 - 20), ground(x + fw / 2), ground(x + fw / 2 + 20))
        out.append(still(f'palmar trunk 1 {k}', x, g + 14 - fh, tex, Tall=True, Foot=foot))
        if k == 4:
            out.append(still('palmar chipojo', x + fw / 2 - 17, g - 300, 'BP055CHIPOJO', Passable=True))

    #--- Boulders just behind his line, and the small life on it.
    for k, x in enumerate(np.arange(X0 + 1010, X1 - 300, 1320)):
        tex = ('BP051BOULDERPB', 'BP050BOULDERPA')[k % 2]
        out.append(still(f'palmar boulder line {k}', x, sunk(ground, tex, x, 400, 0.97), tex, Depth=0.97))
    for k, x in enumerate(np.arange(X0 + 520, X1 - 150, 400) + rnd.uniform(-60, 60, len(np.arange(X0 + 520, X1 - 150, 400)))):
        tex = ('BP054FLOWERS', 'BP052FERN', 'BP053BROMELIA')[k % 3]
        tw, th = size(tex)
        out.append(still(f'palmar plant {k}', x, ground(x + tw / 2) + 8 - th, tex, Passable=True, FlipX=bool(k % 2)))

    #--- In front: near-black trunks crossing the whole view, 90 wide at the most.
    fronts = [(1.25, 'BP045TRUNKFRONTA', np.arange(X0 + 420, X1 - 300, 960)), (1.5, 'BP046TRUNKFRONTB', np.arange(X0 + 980, X1 - 300, 980))]
    for depth, tex, xs in fronts:
        xs = xs + rnd.uniform(-120, 120, len(xs))
        for k, x in enumerate(xs):
            out.append(still(f'palmar trunk {depth:g} {k}', x, 0, tex + card(rnd), Depth=depth, Tall=True, FlipX=bool(k % 2)))

    #--- Mist between the depths, low over the ground, each drifting at its own pace.
    for k, (depth, y, h, drift, op) in enumerate([(0.4, 400, 150, 6, 0.55), (0.52, 420, 140, -5, 0.5), (0.68, 440, 130, 9, 0.45), (0.82, 470, 110, -7, 0.35)]):
        out.append({'kind': 'mist', 'Id': f'palmar mist {k}', 'Position': [X0 - 200, y], 'Size': [X1 - X0 + 400, h], 'Depth': depth, 'Drift': drift, 'Opacity': op, 'Intent': 'Mist'})

    #--- One garza crossing far off once he is in.
    out.append({'kind': 'creature', 'Id': 'palmar garza', 'Species': 'Flock', 'Position': [X0, 230], 'TextureName': 'BP056GARZA', 'Scale': 0.5,
                'Depth': 0.4, 'Count': 1, 'Frames': 2, 'Beats': 1.6, 'Pace': 260, 'WakesAtX': X0 + 500, 'MinX': X0 - 600, 'MaxX': X1 + 1800, 'Intent': 'Creature'})
    return out


def main(path=LEVEL):
    text = io.open(path, encoding='utf-8').read()
    level = json.loads(text)
    lines = text.split('\n')

    #--- What a previous run laid comes out first.
    def ours(line):
        s = line.strip().rstrip(',')
        if not s.startswith('{ "kind"'):
            return False
        try:
            o = json.loads(s)
        except ValueError:
            return False
        return str(o.get('Id', '')).startswith('palmar') or o.get('Id') in GROUND_IDS
    lines = [l for l in lines if not ours(l)]

    summary = [s for plan in PLANS for s in terrain.build(json.load(open(plan, encoding='utf-8')))]
    ground_objs = [o for s in summary for o in s['level']]
    level['WorldObjects'] = [o for o in level['WorldObjects'] if not (str(o.get('Id', '')).startswith('palmar') or o.get('Id') in GROUND_IDS)] + ground_objs
    objs = ground_objs + lay(level)

    #--- After the grove's end, in the file's one-object-a-line style.
    at = next(i for i, l in enumerate(lines) if '"Id": "the grove end tread near"' in l) + 1
    lines[at:at] = ['    ' + fmt(o) + ',' for o in objs]
    text = '\n'.join(lines)

    #--- Its own spans replaced, any other stretch's (the cañada's) kept.
    doc = json.loads(text)
    spans = (('Moods', [m for m in doc.get('Moods', []) if not X0 - 1000 < m[0] < X1] + [MOOD]),
             ('Hazes', [h for h in doc.get('Hazes', []) if not X0 - 1100 < h['From'] < X1] + [HAZE]))
    for key, value in spans:
        block = '  "%s": [ %s ],' % (key, ', '.join(fmt(v) for v in sorted(value, key=lambda v: v[0] if isinstance(v, list) else v['From'])))
        lines = text.split('\n')
        lines = [l for l in lines if not l.startswith('  "%s":' % key)]
        at = next(i for i, l in enumerate(lines) if l.startswith('  "Deeps":')) + 1
        lines.insert(at, block)
        text = '\n'.join(lines)

    #--- Two checkpoints in it, standing on its ground as the others do, so a fall in the hollow does not send him back to the grove.
    ground = floats.Ground(level)
    points = [p for p in json.loads(text)['Checkpoints'] if not X0 < p[0] < X1]
    points = sorted(points + [[x, int(ground(x) - 175)] for x in (X0 + 2400, X0 + 4800)])
    block = re.search(r'"Checkpoints": \[(.*?)\n  \]', text, re.S)
    text = text[:block.start()] + '"Checkpoints": [\n' + ',\n'.join('    [ %d, %d ]' % (x, y) for x, y in points) + '\n  ]' + text[block.end():]

    json.loads(text)
    #--- Written as shift.py writes it, in the platform's line endings.
    io.open(path, 'w', encoding='utf-8').write(text)
    print(len(objs), 'objects laid')


if __name__ == '__main__':
    main(*sys.argv[1:2])
