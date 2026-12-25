"""A passage between two grounds: one soil giving way to another over a long stretch, by what lies in it, never by a line or a plain gradient.

Fabio, 2026-12-24, on L1's forest floor (ocre, combed) meeting the carboneros' camp (papel) at 20400: "too abrupt and unreal, there should be
intermediary rocks ... the blending should be more intelligently done". So the ground tells why it changes: the coast's limestone climbs under
the forest's earth, shows as chips, then slabs, then outcrops, and the earth is left in its hollows until the pale ground is all there is.
- PaperField (pen.py) prints a tread's paper by the world's x and y: soil and rock in ragged patches, the rock's share growing east.
- Ops: 'combing' runs the first ground's lines on over the join, broken where rock comes up; 'karst' draws the patches' edges, pits and cracks.
- Cards stacked over the tread and the earth: loose stones and tufts, and the bed of rock rising to the rim.
Everything is chosen by world x, so the pieces either side of a join agree. lay() dresses drawings terrain.py wrote, so a level's builder calls
it after its ground; the standing rocks are ROCKS, placed by the level (l1_loma.py).

    py tools/ballpen/passage.py L1     # dress L1's passage and draw its rocks, then build.py the names it prints with --register
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relief

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art'))

#--- L1's: where the rock starts and where it is all there is; Field is the patches' own seed, picked of 900 for a share of rock that grows
#--- evenly and patches in every stretch of it.
L1 = {'Across': [19850, 21350], 'Seed': 2412, 'Field': 15}
L1_PIECES = ('the forest east', "the carboneros' camp")


def _hash2(i, j, seed):
    v = np.sin(i * 12.9898 + j * 78.233 + seed * 3.7719) * 43758.5453
    return (v - np.floor(v)) * 2 - 1


def noise2(x, y, px, py, seed):
    """Smooth value noise in [-1, 1] over the world, px by py to a cell."""
    u, v = x / px, y / py
    i, j = np.floor(u), np.floor(v)
    s, t = u - i, v - j
    s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
    a = _hash2(i, j, seed) * (1 - s) + _hash2(i + 1, j, seed) * s
    b = _hash2(i, j + 1, seed) * (1 - s) + _hash2(i + 1, j + 1, seed) * s
    return a * (1 - t) + b * t


def grown(wx, across):
    """How far the passage has gone at a world x, 0 to 1, eased at both ends."""
    t = np.clip((np.asarray(wx, float) - across[0]) / (across[1] - across[0]), 0, 1)
    return t * t * (3 - 2 * t)


def share(X, Y, field):
    """The rock's share at each world point: none where the passage starts, all where it ends, ragged patches between."""
    b, s = grown(X, field['Across']), field.get('Seed', 1895)
    t = np.clip((X - field['Across'][0]) / (field['Across'][1] - field['Across'][0]), 0, 1)
    #--- Long slabs, flat as the face is seen, their edges broken small.
    n = 0.62 * noise2(X + 0.8 * Y, Y, 170, 19, s) + 0.26 * noise2(X, Y, 52, 9, s + 1) + 0.12 * noise2(X, Y, 13, 4, s + 2)
    #--- The noise wide enough that patches run most of the passage, quiet at its ends, where one ground is all there is.
    p = np.clip((2 * t - 1 + 1.9 * n * np.clip(5 * t * (1 - t), 0, 1)) / 0.1, 0, 1)
    return p * p * (3 - 2 * p), b


def grid(w, h, field):
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    return X + field['X'], Y + field['Y']


def paper(w, h, field, rgb):
    """The card's colour at each pixel: soil going pale as rock dust gets into it, rock going from earth-stained to the far ground's own."""
    p, b = share(*grid(w, h, field), field)
    soil0, soil1, rock0, rock1 = (rgb(field[k]) for k in ('Soil', 'SoilTo', 'Rock', 'RockTo'))
    p, b = p[..., None], b[..., None]
    return ((soil0 * (1 - b) + soil1 * b) * (1 - p) + (rock0 * (1 - b) + rock1 * b) * p).astype(np.float32)


def combing(sheet, line, x, seed, offsets, fade, field=None):
    """Long wavy lines under (or about) his line, laid by world x so they run on into the next picture; field: they stop where rock is up.
    fade: [[world x, strength], ...]."""
    w = sheet.w
    xs = np.arange(-20, w + 20, 1.0)
    base = np.interp(xs, [p[0] for p in line], [p[1] for p in line])
    tone = np.ones((sheet.h, w), np.float32)
    if field:
        tone = 1 - share(*grid(w, sheet.h, field), field)[0]
    for k, off in enumerate(offsets):
        rnd = np.random.default_rng(seed * 100 + k)
        amp, per, ph = rnd.uniform(1, 1.5 + min(4.0, abs(off) / 20)), rnd.uniform(140, 300), rnd.uniform(0, 6.28)
        ys = base + off + amp * np.sin((xs + x) / per * 6.28 + ph)
        #--- Each line starts and gives out on its own, never all at one x.
        slip = rnd.uniform(-130, 130)
        on = np.interp(xs + x + slip, [f[0] for f in fade], [f[1] for f in fade])
        gaps = relief.noise(xs + x, 90, seed + k) * 0.5 + 0.5
        press = np.clip((on - gaps) * 6 + 0.5, 0, 1) * (on > 0.01)
        sheet.pen(np.column_stack([xs, ys]), width=0.95, weight=1.0, taper=(0, 0), wobble=0.2,
                  tone=lambda px, py, press=press: np.interp(px, xs, press) * tone[np.clip(py.astype(int), 0, sheet.h - 1), np.clip(px.astype(int), 0, w - 1)])


def karst(sheet, far, near, field):
    """The rock patches worked in pen: a dark lip on their near side where they stand over the soil, a thin edge behind, pits and cracks."""
    import motifs as M
    w, h, r = sheet.w, sheet.h, sheet.rnd
    X, Y = grid(w, h, field)
    p, b = share(X, Y, field)
    xs = np.arange(w)
    fy = np.interp(xs, [q[0] for q in far], [q[1] for q in far])
    ny = np.interp(xs, [q[0] for q in near], [q[1] for q in near])
    yy = Y - field['Y']
    on = (yy > fy + 1) & (yy < ny - 1)
    up = lambda a, n: np.vstack([np.repeat(a[:1], n, 0), a[:-n]])
    down = lambda a, n: np.vstack([a[n:], np.repeat(a[-1:], n, 0)])
    ease = np.clip((1 - b) * 5, 0, 1)
    lip = np.clip(up(p, 2) - p, 0, 1) * on * ease
    back = np.clip(down(p, 1) - p, 0, 1) * on * ease
    M.parallel(sheet, np.clip(lip * 1.6, 0, 1), 1, 1.3, (8, 26), 0.8, 1.0, bow=0.3, jitter=1)
    M.parallel(sheet, np.clip(back, 0, 1) * 0.7, 1, 1.6, (6, 18), 0.6, 0.8, bow=0.3, jitter=1)
    #--- The soil under each lip lies in its shadow, hatched aslant.
    cast = np.clip(up(p, 6) - p, 0, 1) * on * ease
    M.parallel(sheet, cast * 0.6, 62, 3.0, (4, 9), 0.6, 0.8, bow=0.2, jitter=2)
    for _ in range(int(w * 0.5)):
        x, k = r.uniform(4, w - 4), r.uniform(0.08, 0.95)
        y = fy[int(x)] + (ny[int(x)] - fy[int(x)]) * k
        if p[int(y), int(x)] > 0.95 and r.random() < ease[int(y), int(x)]:
            if r.random() < 0.72:
                sheet.dot(x, y, r.uniform(0.5, 1.1))
            else:
                L = r.uniform(6, 22)
                pts = [[x, y], [x + L * 0.5, y + r.uniform(-1.5, 1.5)], [x + L, y + r.uniform(1, 4)]]
                sheet.pen(np.array(pts), width=0.7, weight=0.9, tone=p)


def tufts(sheet, at):
    """Tussocks one by one: at is [[x, y, height, width], ...]."""
    for x, y, h, w in at:
        relief.tussock(sheet, x, y, h, w, lean=sheet.rnd.normal(0.15, 0.15))


OPS = {'combing': combing, 'karst': karst, 'tufts': tufts}


def r1(p):
    return [round(float(v), 1) for v in p]


def at(line, x):
    return float(np.interp(x, [p[0] for p in line], [p[1] for p in line]))


def block(rnd, cx, cy, rx, ry, square=0.5):
    """A broken piece of limestone: angular, flat underneath."""
    pts = []
    for a in np.sort(np.linspace(0, 2 * np.pi, 9, endpoint=False) + rnd.uniform(-0.22, 0.22, 9)):
        c, s = np.cos(a), np.sin(a)
        k = rnd.uniform(0.82, 1.1) * (1 + square * 0.35 * abs(np.sin(2 * a)))
        pts.append(r1([cx + rx * k * c, cy + ry * k * s * (0.7 if s > 0 else 1.0)]))
    return pts


def played(edge, x0, W, across, seed, up, down):
    """A border made ragged through the passage: out by up to `up` or in by `down`, by world x, still at both ends."""
    xs = sorted(set([round(p[0], 1) for p in edge]) | set(x for x in np.arange(0, W + 11, 10.0) if across[0] < x0 + x < across[1]))
    out = []
    for x in xs:
        y, wx = at(edge, x), x0 + x
        if across[0] < wx < across[1]:
            k = min(1.0, (wx - across[0]) / 150, (across[1] - wx) / 150)
            n = 0.6 * float(relief.noise(wx, 118, seed)) + 0.25 * float(relief.noise(wx, 43, seed + 1)) + 0.25 * float(relief.noise(wx, 13, seed + 2))
            y += k * (down * max(0, n + 0.35) - up * max(0, -n))
        out.append([x, round(y, 1)])
    return out


def load(name):
    return json.load(open(os.path.join(ART, 'ballpen', name + '.json'), encoding='utf-8'))


def book(stack=None, entries=()):
    """Sheet entries put in, and the Stack given to drawings already there (by Name or From)."""
    path = os.path.join(ART, 'ballpen.json')
    b = json.load(open(path, encoding='utf-8'))
    for e in b['Drawings']:
        over = (stack or {}).get(e.get('From', e['Name']))
        if over:
            e['Stack'] = over
    new = {e['Name']: e for e in entries}
    kept = {e['Name']: {k: e[k] for k in ('Bleed', 'Pad', 'Inset') if k in e} for e in b['Drawings'] if e['Name'] in new}
    b['Drawings'] = [dict(kept[e['Name']], **new.pop(e['Name'])) if e['Name'] in new else e for e in b['Drawings']] + [new[e['Name']] for e in entries if e['Name'] in new]
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(b, f, indent=2)
        f.write('\n')


def loose(across, seed, walk, step=15):
    """The stones lying on the face, by world x: chips where the rock starts, thickest in the middle, gone at the end. (x, y, r)"""
    rnd, out, x = np.random.default_rng(seed), [], across[0] + 60.0
    while x < across[1] - 40:
        b = float(grown(x, across))
        k, size, roll = rnd.uniform(0.1, 0.95), rnd.uniform(0.6, 1.3), rnd.random()
        if roll < 0.25 + 2.6 * b * (1 - b):
            out.append((x, walk(x) - 18 + 36 * k, (2.5 + 5.0 * k + 5.0 * b * (1 - b) * 4 * (rnd.random() < 0.3)) * size))
        x += rnd.uniform(0.4, 1.7) * step
    return out


def bed(across, seed, rim):
    """The bed of rock in the earth: deep where the passage starts, climbing to the rim by its middle, then breaking up. (x, y, rx, ry)"""
    rnd, out, x = np.random.default_rng(seed), [], across[0] + 40.0
    a, w = across[0], across[1] - across[0]
    while x < across[1] - 60:
        t = (x - a) / w
        rx, ry = rnd.uniform(26, 62) * (0.55 + 0.6 * np.sin(np.pi * t)), rnd.uniform(9, 19)
        depth = float(np.interp(t, [0, 0.4, 0.7, 1], [125, 24, 26, 70])) + rnd.uniform(-5, 14)
        if rnd.random() < np.interp(t, [0, 0.25, 0.65, 1], [0.4, 0.95, 0.9, 0.25]):
            out.append((x, rim(x) + depth, rx, ry))
            if rnd.random() < 0.55:
                out.append((x + rnd.uniform(-25, 25), rim(x) + depth + ry * 1.9 + rnd.uniform(2, 12), rx * rnd.uniform(0.4, 0.75), ry * 0.75))
        x += rx * rnd.uniform(1.5, 2.2) + rnd.uniform(0, 26)
    return out


COMB_FACE = [round(v, 1) for v in np.linspace(-17, 17, 9)]
COMB_EARTH = [round(6 + 4 * k + 0.225 * k * (k - 1), 1) for k in range(24)]


def cropped(op, x0, across, rnd):
    """One of the first ground's own combed lines (they run east; the arcs round the feet run west), ended where this one takes over."""
    pts = op.get('Points', [])
    if op['Op'] != 'outline' or len(pts) < 4 or any(b[0] <= a[0] for a, b in zip(pts, pts[1:])):
        return op
    end = across[0] - x0 + rnd.uniform(100, 380)
    #--- One already ended here (its drawing dressed before) stays as it is.
    if pts[-1][0] <= across[0] - x0 + 380:
        return op
    kept = [p for p in pts if p[0] < end]
    return dict(op, Points=kept + [r1([end, at(pts, end)])]) if len(kept) > 1 else None


def lay(pieces, spec, colours=('ocre', 'papel')):
    """Dresses the ground pieces a passage runs through: each {'x': world x, 'ground', 'tread', 'lip', 'gy', 'ty', 'line': [[world x, y], ...]},
    as terrain.build returns them. Returns the names to build."""
    across, seed = spec['Across'], spec['Seed']
    whole = sorted({tuple(p) for q in pieces for p in q['line']})
    walk = lambda x: at(whole, x)
    stones, rocks = loose(across, seed + 5, walk), bed(across, seed + 9, lambda x: walk(x) + 20)
    names, stack, entries = [], {}, []
    soft = [['beige', 0.6], [colours[0], 0.4]]
    for q in pieces:
        x0, gy, ty = q['x'], q['gy'], q['ty']
        rnd = np.random.default_rng(seed + x0)
        local = lambda top: [r1([x - x0, y - top]) for x, y in q['line']]
        tread, ground, lip = (load(q[k]) for k in ('tread', 'ground', 'lip'))
        W, th = tread['Size']
        gh = ground['Size'][1]
        field = {'X': x0, 'Y': ty, 'Across': across, 'Seed': spec.get('Field', seed), 'Soil': colours[0], 'SoilTo': soft, 'Rock': [['beige', 0.65], [colours[0], 0.35]], 'RockTo': colours[1]}
        #--- The face: both borders ragged, the paper by the field, the first ground's lines run on, the rock drawn.
        tread['Ops'] = [c for c in (cropped(o, x0, across, rnd) for o in tread['Ops'] if o['Op'] not in OPS) if c]
        face = tread['Ops'][0]
        face.setdefault('_Far', face['Far'])
        face.setdefault('_Near', face['Near'])
        face['Far'] = played(face['_Far'], x0, W, across, seed + 20, 5, 3)
        face['Near'] = played(face['_Near'], x0, W, across, seed + 30, 5, 15)
        face.update(FarLine=0.6, NearLine=0.7)
        for k in ('Paper', 'PaperTo', 'PaperAcross', 'PaperStops'):
            tread.pop(k, None)
        tread['PaperField'] = field
        a = across[0]
        tread['Ops'] += [{'Op': 'combing', 'Line': local(ty), 'X': x0, 'Seed': seed, 'Offsets': COMB_FACE, 'Field': field,
                          'Fade': [[a + 100, 0], [a + 400, 0.95], [a + 800, 0.8], [across[1] - 100, 0]]},
                         {'Op': 'karst', 'Far': face['Far'], 'Near': face['Near'], 'Field': field}]
        #--- The earth: the same lines on under the rim, thinning into the far ground's own hatching.
        ground['Ops'] = [c for c in (cropped(o, x0, across, rnd) for o in ground['Ops'] if o['Op'] not in OPS) if c]
        under = [r1([x - x0, y - gy + 20]) for x, y in q['line'] if not (x > across[1] + 60)]
        ground['Ops'] += [{'Op': 'combing', 'Line': under, 'X': x0, 'Seed': seed + 1, 'Offsets': COMB_EARTH,
                           'Fade': [[a + 100, 0], [a + 400, 0.95], [a + 750, 0.7], [across[1] - 50, 0]]}]
        #--- Cards: the bed in the earth; the loose stones; the tufts, which grow where soil is caught against rock.
        near = lambda x, m: -m < x - x0 < W + m
        t, g = q['tread'], q['ground']
        ops = []
        for k, (x, y, rx, ry) in enumerate(rocks):
            r = np.random.default_rng(seed * 10 + k)
            pts = block(r, x - x0, y - gy, rx, ry)
            crack = [r1([x - x0 + rx * r.uniform(-0.5, 0.1), y - gy - ry * 0.7]), r1([x - x0 + rx * r.uniform(-0.2, 0.2), y - gy]), r1([x - x0 + rx * r.uniform(0, 0.5), y - gy + ry * 0.5])]
            if near(x, 80) and y - gy + ry < gh:
                ops += [{'Op': 'form', 'Points': pts, 'Lo': 0.08, 'Hi': 0.9, 'Rim': 0.4, 'Fine': True}, {'Op': 'outline', 'Points': crack, 'Width': 0.9}]
                ops += [{'Op': 'dot', 'At': r1([x - x0 + rx * r.uniform(-0.6, 0.6), y - gy + ry * r.uniform(-0.5, 0.4)]), 'R': 1.0} for _ in range(int(rx / 9))]
        warm = lambda top: [[across[0] - x0, [['beige', 0.6], [colours[0], 0.4]]], [(across[0] + across[1]) / 2 - x0, [['beige', 0.7], ['stonelight', 0.3]]], [across[1] - x0, top]]
        write(g + 'BED', {'Note': f'The limestone under {g}, climbing to the rim (passage.py).', 'Size': ground['Size'], 'Seed': seed + 2, 'PaperStops': warm([['stonelight', 1]]), 'Ops': ops})
        ops = []
        for k, (x, y, r) in enumerate(sorted(stones, key=lambda s: s[1])):
            if near(x, 30):
                ops += [{'Op': 'form', 'Points': block(np.random.default_rng(seed * 20 + k), x - x0, y - ty, r * 1.5, r * 0.75), 'Lo': 0.05, 'Hi': 0.9, 'Rim': 0.4, 'Fine': True,
                         'Width': 1.2, 'Passes': 2}]
        write(t + 'STONES', {'Note': f'Loose limestone on {t} (passage.py).', 'Size': tread['Size'], 'Seed': seed + 3, 'PaperStops': warm([['papel', 1]]), 'Ops': ops})
        r, spots, x = np.random.default_rng(seed + 77), [], across[0] + 250.0
        while x < across[1]:
            k, tall, wide = r.uniform(0.0, 0.42), r.uniform(8, 17), r.uniform(9, 20)
            #--- On the far half only, so none reaches up over his feet; short enough for the card's top.
            y = walk(x) - 17 + 34 * k
            if near(x, 30):
                spots.append(r1([x - x0, y - ty, min(tall, y - ty - 3), wide]))
            x += r.uniform(18, 130)
        write(t + 'TUFTS', {'Note': f'Dry tufts between the stones of {t} (passage.py).', 'Size': tread['Size'], 'Seed': seed + 4, 'PaperStops': [[0, [['olive', 1], ['ocre', 1]]], [W, [['olive', 1], ['ocre', 1]]]],
                            'Ops': [{'Op': 'tufts', 'At': sorted(spots, key=lambda s: s[1])}]})
        if not any(o['Op'] == 'grass' for o in lip['Ops']):
            #--- The first blades over the rim, sparse, before the far ground's own lip.
            lip['Ops'] = [{'Op': 'grass', 'Line': [r1([x, y + 5]) for x, y in face['Near']], 'Spacing': [50, 170], 'Clump': [3, 6], 'Height': [7, 16], 'X0': max(0, across[0] + 220 - x0), 'X1': W - 10}]
            write(q['lip'], lip)
        else:
            lip['Ops'][0]['Line'] = [r1([x, y + 6]) for x, y in face['Near']]
            write(q['lip'], lip)
        write(t, tread)
        write(g, ground)
        stack[t], stack[g] = [t + 'STONES', t + 'TUFTS'], [g + 'BED']
        names += [t, g, q['lip']]
    book(stack)
    return names


def write(name, doc):
    from palmar import write as put
    put(name, doc)


#--- The standing rocks: L6's loma rock (pavano.py) in the coast's limestone, its foot stained by the earth it stands in.
#--- (name, width, height, top's y, lean, beds, paper on top, colour at the foot, seed)
WARM, GREY, PALE = [['beige', 0.75], ['ocre', 0.25]], [['beige', 0.6], ['stonelight', 0.4]], [['papel', 0.6], ['stonelight', 0.4]]
ROCKS = [('BP1923KARSTA', 236, 124, 12, 0.4, 3, GREY, 'ocre', 1923),
         ('BP1924KARSTB', 132, 74, 12, 0.35, 2, WARM, 'ocre', 1941),
         ('BP1925KARSTC', 226, 78, 16, 0.6, 2, GREY, WARM, 1925),
         ('BP1926KARSTD', 118, 84, 12, 0.5, 2, PALE, WARM, 1926)]


def draw_rocks():
    from pavano import _rock
    entries = []
    for name, w, h, top, lean, beds, paper_top, foot, seed in ROCKS:
        stone, grass = _rock(seed, w, h, top, lean, beds, socket=[w * 0.52, h * 0.55] if h > 100 else None)
        stone['PaperRise'] = {'Top': [[0, top], [w, top]], 'Bottom': [[0, h - 8], [w, h - 8]], 'Stops': [[0, paper_top], [0.5, paper_top], [1, foot]]}
        #--- Dry grass at the foot, short, on the tufts' own card; no moss on this coast.
        grass['Ops'] = [dict(o, Height=[7, 18]) for o in grass['Ops'] if o['Op'] == 'grass']
        write(name, dict(Note='Limestone standing out of the earth (passage.py).', **stone))
        write(name + 'GRASS', dict(Note=f'The grass at the foot of {name}.', **dict(grass, Paper='olive')))
        entries.append({'Name': name, 'Note': 'Limestone standing in a passage between two grounds (passage.py).', 'Mipmaps': True, 'Stack': [name + 'GRASS']})
    book(entries=entries)
    return [e['Name'] for e in entries]


def pieces_of(doc, ids):
    """The pieces already in a level (its dict), by their grounds' Ids, as terrain.build would return them."""
    by = {o.get('Id'): o for o in doc['WorldObjects']}
    out = []
    for i in ids:
        g, t = by[i], by[i + ' tread']
        x0, gy = g['Position']
        verts = g['Surfaces'][0]['Vertices'][1:-1]
        W = load(g['TextureName'])['Size'][0]
        line = [[x0 + (0 if x == 2 else W if x == W - 2 else x), gy + y] for x, y in verts]
        out.append({'x': x0, 'gy': gy, 'ty': t['Position'][1], 'ground': g['TextureName'], 'tread': t['TextureName'][:-3], 'lip': t['FrontTexture'], 'line': line})
    return out


if __name__ == '__main__':
    level = json.load(open(os.path.join(ART, '..', 'PMGuanabo2x4', 'Content', 'Levels', 'L1.json'), encoding='utf-8-sig'))
    print(' '.join(lay(pieces_of(level, L1_PIECES), L1) + draw_rocks()))
