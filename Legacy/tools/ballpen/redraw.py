"""Redraws a picture standing in a chapter, found by where it stands, in the biomech manner (ballpen 2, biomech.py).

    py tools/ballpen/redraw.py L1 12834                      # what stands there: its Id, picture, size, the builder line placing it
    py tools/ballpen/redraw.py L1 12834 --draw               # draw BPnnn<WHAT> at the same size and build it (previews in --preview DIR)
    py tools/ballpen/redraw.py L1 12834 --draw --swap        # and put it in that place: the level's line and the builder's line
    py tools/ballpen/redraw.py L1 12834 --draw --seed 9      # another arrangement; --name BP1885CRATE to redraw one already made

Fabio, 2026-12-15: "It should be simpler for me to request redraws of images or objects, when i want to improve and add more details
to them." The size never changes, so the box the game takes from the picture, and so its collision, stays as it was. The recipe is by
kind: a crate (boards, cleats, a brace, iron corners, nuts, a conduit grown out of a socket), or anything else from the picture's own
silhouette (shaded round along its long axis, a riveted strap, nuts on its rim, a conduit between two points of its shadow side).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
LEVELS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels')
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
ART = os.path.join(ROOT, 'art', 'ballpen')
SHEET = os.path.join(ROOT, 'art', 'ballpen.json')
sys.path.insert(0, HERE)

#--- Kinds placed by their picture, so the picture's size is their box.
PLACED = ('crate', 'pushable', 'still', 'breakable', 'hazard', 'climbable', 'prop')
TERRAIN_WIDE = 600


def find(level, x):
    """What stands at x: the nearest placement within 300 px, a thing standing there before the ground it stands on."""
    doc = json.load(open(os.path.join(LEVELS, level + '.json'), encoding='utf-8'))
    best = None
    for section, items in doc.items():
        if not isinstance(items, list):
            continue
        for o in items:
            if not isinstance(o, dict) or 'TextureName' not in o or 'Position' not in o:
                continue
            path = pictures.place(o['TextureName'] + '.png')
            if not os.path.exists(path):
                continue
            w, h = Image.open(path).size
            s = o.get('Scale', 1) or 1
            x0, x1 = o['Position'][0], o['Position'][0] + w * s
            d = 0 if x0 <= x <= x1 else min(abs(x - x0), abs(x - x1))
            #--- A ground or tread piece under everything, or a picture back in the depth, loses to a thing standing on his line; a body he moves first.
            score = d + (0 if w * s < TERRAIN_WIDE else 400) + (0 if o.get('kind') in PLACED else 50) + (0 if o.get('kind') in ('crate', 'pushable') else 25) \
                + (0 if o.get('Depth', 1) == 1 else 200)
            if d <= 300 and (best is None or score < best[0]):
                best = (score, section, o, (w, h))
    return best


def placing_lines(level, o):
    """The level file's line and any builder line under tools/ that place it, by its Id and picture."""
    out = []
    lf = os.path.join(LEVELS, level + '.json')
    for i, line in enumerate(open(lf, encoding='utf-8'), 1):
        if o['TextureName'] in line and (not o.get('Id') or o['Id'] in line):
            out.append((lf, i, line.strip()))
    for f in glob.glob(os.path.join(ROOT, 'tools', '**', '*.py'), recursive=True):
        for i, line in enumerate(open(f, encoding='utf-8', errors='replace'), 1):
            if o['TextureName'] in line and o.get('Id') and o['Id'] in line:
                out.append((f, i, line.strip()))
    return out


def next_number():
    names = re.findall(r'"Name": "BP(\d+)', open(SHEET, encoding='utf-8').read())
    on_disk = [int(m) for m in re.findall(r'^BP(\d+)', '\n'.join(pictures.index()), re.M)]
    return max([int(n) for n in names] + on_disk) + 1


def what_of(texture):
    """A short name for the new picture from the old one's: PR016CRATE gives CRATE."""
    return re.sub(r'^[A-Z]+\d+', '', texture) or 'PROP'


def drawn_box(texture):
    """The box the game takes from a picture (Services/OpaqueBox.cs): rows and columns with three pixels half opaque, inclusive."""
    a = np.asarray(Image.open(pictures.place(texture + '.png')).convert('RGBA'))[..., 3] >= 128
    cs, rs = np.nonzero(a.sum(0) >= 3)[0], np.nonzero(a.sum(1) >= 3)[0]
    return int(cs[0]), int(rs[0]), int(cs[-1]), int(rs[-1])


#--- How far a contour's ink spreads past the line it is drawn on, in this manner's weight printed down ENLARGE times.
SPREAD = 0.6


def crate(w, h, seed, box):
    """A crate in the biomech manner on two cards: boards, cleats and a brace in wood, and over them its iron (corners, nuts, a socket
    grown out of a board with a conduit running to a flange on the far cleat). Drawn inside the old picture's drawn box, which is the
    box the game pushes, so its collision stays as it was."""
    x0, y0, x1, y1 = box[0] + SPREAD + 1, box[1] + SPREAD, box[2] - SPREAD, box[3] - SPREAD
    cw = max(9, round(w * 0.13))
    rows = 4
    ph = (y1 - y0) / rows
    #--- Points close along each side, so the curve a fill lays through them keeps to its straight edges.
    import landing
    card = landing.dense(np.array([[x0, y0 + 1], [x1 - 12, y0], [x1 - 6, y0 + 6], [x1, y0 + 1], [x1, y1], [x0, y1]], float), step=4.0)
    wood = [{'Op': 'fill', 'Points': [[round(float(x), 1), round(float(y), 1)] for x, y in card]}]
    for k in range(rows):
        a, b = y0 + k * ph + 0.8, y0 + (k + 1) * ph - 0.8
        top = [[x0, a], [x1, a]] if k else [[x0, a + 1], [x1 - 12, a], [x1 - 6, a + 6], [x1, a + 1]]
        wood.append({'Op': 'form', 'Points': top + [[x1, b], [x0, b]], 'Sharp': True, 'Along': [[x0, (a + b) / 2], [x1, (a + b) / 2]], 'Lo': 0.0, 'Hi': 0.5})
        if k:
            wood.append({'Op': 'shadow', 'Points': [[x0, a], [x1, a], [x1, a + 3], [x0, a + 3]], 'Edge': [[x0, a], [x1, a]], 'Reach': 3, 'Hi': 0.8})
    #--- A split down the second board and knots, what happened to it.
    sy = y0 + ph * 1.5
    wood.append({'Op': 'outline', 'Points': [[x0 + cw + 4, sy - 3], [x0 + cw + 12, sy - 1], [x0 + cw + 15, sy + 3], [x0 + cw + 24, sy + 2], [x0 + cw + 30, sy + 5]],
                 'Width': 1.3})
    for kx, ky in ((0.62, 2.5), (0.3, 3.4)):
        wood.append({'Op': 'outline', 'Points': [[x0 + w * kx - 3, y0 + ph * ky], [x0 + w * kx, y0 + ph * ky - 2], [x0 + w * kx + 3, y0 + ph * ky],
                                                 [x0 + w * kx, y0 + ph * ky + 2]], 'Closed': True, 'Width': 1.0})
        wood.append({'Op': 'dot', 'At': [x0 + w * kx, y0 + ph * ky], 'R': 1.2})
    #--- The cleats; the near one casts its shadow on the boards toward the lower right, the far one's falls off the crate.
    for cx in (x0, x1 - cw):
        if cx == x0:
            wood.append({'Op': 'shadow', 'Points': [[cx + cw, y0 + 6], [cx + cw + 4, y0 + 9], [cx + cw + 4, y1], [cx + cw, y1]],
                         'Edge': [[cx + cw, y0 + 6], [cx + cw, y1]], 'Reach': 4, 'Hi': 0.8})
        wood.append({'Op': 'form', 'Points': [[cx, y0 + 1], [cx + cw, y0 + 1], [cx + cw, y1], [cx, y1]],
                     'Sharp': True, 'Along': [[cx + cw / 2, y0], [cx + cw / 2, y1]], 'Lo': 0.05, 'Hi': 0.65})
    #--- The brace, from the foot of one cleat to the head of the other, its shadow under it.
    bw = cw * 0.9
    a, b = np.array([x0 + cw, y1 - 4.0]), np.array([x1 - cw, y0 + 8.0])
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([-d[1], d[0]]) * bw / 2
    brace = [list(a + n), list(b + n), list(b - n), list(a - n)]
    wood.append({'Op': 'shadow', 'Points': [list(a - n), list(b - n), list(b - n * 1.8), list(a - n * 1.8)], 'Edge': [list(a - n), list(b - n)], 'Reach': 4, 'Hi': 0.8})
    wood.append({'Op': 'form', 'Points': [[round(v, 1) for v in p] for p in brace], 'Sharp': True, 'Along': [list(a), list(b)], 'Lo': 0.05, 'Hi': 0.65})
    #--- Iron: corners, a nut at each end of each cleat and of the brace, a ribbed socket grown out of the top board, its conduit to a flange.
    iron = []
    corner = max(10, round(min(w, h) * 0.15))
    for q, at in (('tl', [x0, y0 + 1]), ('tr', [x1, y0 + 1]), ('bl', [x0, y1]), ('br', [x1, y1])):
        iron.append({'Op': 'bracket', 'Corner': at, 'Size': corner, 'Arm': max(4, round(cw * 0.4)), 'Quadrant': q})
    r = max(3.0, cw * 0.3)
    for p in ([x0 + cw / 2, y0 + ph * 2], [x1 - cw / 2, y0 + ph * 1.6]):
        iron.append({'Op': 'nut', 'At': [round(float(p[0]), 1), round(float(p[1]), 1)], 'R': round(r, 1)})
    port = [x0 + cw + w * 0.16, y0 + ph * 0.95]
    iron.append({'Op': 'conduit', 'Start': port, 'End': [x1 - cw - 1, y0 + ph * 2.7], 'Width': max(4, round(cw * 0.55)), 'Sag': 0.22,
                 'Ends': ['socket', 'flange']})
    return ([{'Note': 'Boards, cleats and brace.', 'Paper': 'snag', 'Ops': wood}, {'Note': 'Its iron, over the wood.', 'Paper': 'gris', 'Ops': iron}],
            'A crate in the biomech manner (ballpen 2): boards shaded round with a split and knots, cleats and a brace casting shadows, iron '
            'corners, nuts, and a conduit grown out of a ribbed socket in the top board to a flange on the far cleat.')


def silhouette(texture, w, h, seed):
    """Anything else, from its own picture: its silhouette shaded round along its long axis, a riveted strap across it, nuts on its rim,
    and a conduit hung between two points on its shadow side."""
    import landing
    m = landing.alpha(texture)
    shapes = landing.outer(m)
    if not shapes:
        raise SystemExit(f'{texture} has nothing drawn to trace')
    body = [[round(float(x), 1), round(float(y), 1)] for x, y in shapes[0]]
    spine = landing.spine_of(m)
    ys, xs = np.nonzero(m)
    c = np.array([xs.mean(), ys.mean()])
    ops = [{'Op': 'form', 'Points': body, 'Along': spine}]
    ops.append({'Op': 'scribble', 'Region': [[p[0], p[1]] for p in body if p[1] > ys.max() - (ys.max() - ys.min()) * 0.12] or body[:3], 'Density': 1.2})
    iron = []
    u = np.asarray(spine[1], float) - np.asarray(spine[0], float)
    u /= max(1e-6, np.hypot(*u))
    v = np.array([-u[1], u[0]])
    inside = lambda p: 0 <= int(p[1]) < h and 0 <= int(p[0]) < w and m[int(p[1]), int(p[0])]
    #--- A strap across the middle, from rim to rim.
    a, b = c.copy(), c.copy()
    while inside(a - v):
        a -= v
    while inside(b + v):
        b += v
    if np.hypot(*(b - a)) > 12:
        iron.append({'Op': 'strap', 'Path': [list(np.round(a + v * 3, 1)), list(np.round(b - v * 3, 1))], 'Width': 6})
    #--- Nuts on the rim, and a conduit between two points of the lower right side.
    rim = np.asarray(body, float)
    shade = rim @ np.array([0.6, 0.8])
    order = np.argsort(-shade)
    picks = [rim[order[k]] for k in (0, len(order) // 6)]
    for p in picks:
        iron.append({'Op': 'nut', 'At': list(np.round(c + (p - c) * 0.82, 1)), 'R': 3.2})
    p, q = c + (picks[0] - c) * 0.7, c + (picks[1] - c) * 0.7
    if np.hypot(*(q - p)) > 20:
        iron.append({'Op': 'conduit', 'Start': list(np.round(q, 1)), 'End': list(np.round(p, 1)), 'Width': 5, 'Sag': 0.2, 'Ends': ['socket', 'flange']})
    return ([{'Note': 'Its body, traced from the old picture.', 'Paper': 'ocre', 'Ops': ops}, {'Note': 'Its iron.', 'Paper': 'gris', 'Ops': iron}],
            f'{texture} redrawn in the biomech manner (ballpen 2) from its own silhouette.')


#--- Drawn this many times its size and printed down, so a small prop's strokes come out fine instead of printing solid (the first
#--- crate, at its own 96 px, was all but black).
ENLARGE = 2
#--- Keys that are places or sizes on the card, scaled with it; a pen's Width stays, so it prints thinner. A pipe's Width is its girth.
PLACES = ('Points', 'Spine', 'Region', 'Path', 'Along', 'Edge', 'Line')
PLACE = ('At', 'Start', 'End', 'Corner')
SIZES = ('R', 'Size', 'Arm', 'Reach')
GIRTH = ('conduit', 'strap', 'vertebrae', 'tube', 'flange')
#--- Spacing and Height are a grass op's sizes; a hatch's Spacing is the pen's and stays.
SPACED = ('grass',)


def enlarged(op, k):
    out = {}
    for key, v in op.items():
        if key in PLACES:
            out[key] = [[round(x * k, 1), round(y * k, 1)] for x, y in v]
        elif key in PLACE:
            out[key] = [round(v[0] * k, 1), round(v[1] * k, 1)]
        elif key in SIZES or (key == 'Width' and op['Op'] in GIRTH) or (key in ('Spacing', 'Height') and op['Op'] in SPACED):
            out[key] = [round(x * k, 1) for x in v] if isinstance(v, list) else round(v * k, 1)
        else:
            out[key] = v
    return out


def write(name, cards, note, size, seed):
    """Each card as art/ballpen/<name>[_n].json, drawn ENLARGE times over and printed at size, and the sheet entry stacking them."""
    names = [name] + [f'{name}_{k}' for k in range(1, len(cards))]
    for n, card in zip(names, cards):
        doc = {'Note': card['Note'], 'Size': [size[0] * ENLARGE, size[1] * ENLARGE], 'Print': list(size), 'Seed': seed, 'Paper': card['Paper'],
               'Manner': 'biomech', 'Ops': [enlarged(op, ENLARGE) for op in card['Ops']]}
        with open(os.path.join(ART, n + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(doc, f, indent=1, default=float)
            f.write('\n')
        subprocess.run([sys.executable, os.path.join(HERE, 'compact.py'), os.path.join(ART, n + '.json')], check=True)
    book = json.load(open(SHEET, encoding='utf-8'))
    entries = {e['Name']: e for e in book['Drawings']}
    main = {'Name': name, 'Note': note, 'Stack': names[1:]}
    for n in names:
        e = main if n == name else {'Name': n, 'Note': f'A card of {name}, stacked over it.'}
        if n in entries:
            entries[n].clear()
            entries[n].update(e)
        else:
            book['Drawings'].append(e)
    with open(SHEET, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(book, f, indent=2)
        f.write('\n')
    return names


def swap(lines, old, new):
    for path, i, _ in lines:
        text = open(path, encoding='utf-8', newline='').read().split('\n')
        text[i - 1] = text[i - 1].replace(old, new)
        open(path, 'w', encoding='utf-8', newline='').write('\n'.join(text))
        print(f'  swapped in {os.path.relpath(path, ROOT)}:{i}')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('level')
    ap.add_argument('x', type=float)
    ap.add_argument('--draw', action='store_true')
    ap.add_argument('--swap', action='store_true')
    ap.add_argument('--seed', type=int, default=1895)
    ap.add_argument('--name')
    ap.add_argument('--kind', choices=('crate', 'silhouette'))
    ap.add_argument('--preview')
    a = ap.parse_args()
    found = find(a.level, a.x)
    if not found:
        raise SystemExit(f'nothing with a picture within 300 px of {a.x:.0f} in {a.level}')
    _, section, o, (w, h) = found
    print(f"{a.level} {section}: {o.get('Id', '(no Id)')} {o.get('kind', '')} at {o['Position']}, {o['TextureName']} {w}x{h}")
    lines = placing_lines(a.level, o)
    for path, i, text in lines:
        print(f'  {os.path.relpath(path, ROOT)}:{i}  {text[:140]}')
    if not a.draw:
        return
    old = o['TextureName']
    kind = a.kind or ('crate' if re.search('CRATE|BOX|CAJA', old + (o.get('Id') or '').upper()) else 'silhouette')
    name = a.name or f'BP{next_number()}{what_of(old)}'
    cards, note = crate(w, h, a.seed, drawn_box(old)) if kind == 'crate' else silhouette(old, w, h, a.seed)
    names = write(name, cards, note, (w, h), a.seed)
    args = [sys.executable, os.path.join(HERE, 'build.py'), *names, '--register'] + (['--preview', a.preview] if a.preview else [])
    subprocess.run(args, check=True)
    got = Image.open(pictures.place(name + '.png')).size
    print(f'{name} {got[0]}x{got[1]} (was {w}x{h}), drawn box {drawn_box(name)} (was {drawn_box(old)})')
    if a.swap:
        if got != (w, h) or (kind == 'crate' and drawn_box(name) != drawn_box(old)):
            raise SystemExit('not swapped: the new picture would give the game another box')
        swap(lines, old, name)


if __name__ == '__main__':
    main()
