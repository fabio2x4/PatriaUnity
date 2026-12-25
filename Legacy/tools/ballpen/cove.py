"""L3's beach from the cove to the grove (23960-33029) in pen on one tone line (Fabio, 2026-12-12: fix the joins seams.py flagged there and
the crab tunnel's bottom). These were the silkscreen stand-ins drawn over by svgpen: straight sides with a contour down each, the tunnel's
walls ruled, every piece ending at y 1100 or 900, so the backdrop showed under them in the tunnel.

- **Each piece keeps its top**, read from the picture it replaces, and its collision: only TextureName changes (and the cove's Position,
  below). The earth is the `ground` op on that top, its tone measured from one smoothed line across the whole stretch (TONE), and every
  piece Joins x, so neighbours meet in one tone.
- **The tunnel** (26561-27101): its two walls are ragged sand faces in shadow, inside the collision line; its roof's underside is ragged with
  roots hanging; its floor slumps up against both walls. The pieces round it reach BOTTOM, under the deepest view.
- **The red stone's foot** (23960): the cove is drawn 120 further west and a drift cut from it (BP1857COVEDRIFT) is laid over the red rock,
  so the rock goes down under the sand on a slant instead of standing straight beside it.
- **The grove's east end** eases its tone line into its own top, as the grove end beyond it (still svgpen's) is toned.

Writes each art/ballpen/<Name>.json and its sheet entry, and lays the pictures into L3.json:
    py tools/ballpen/cove.py
    py tools/ballpen/build.py <Name ...> --register
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from palmar import write, upsert, r1
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
from shift import fmt

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')
#--- Under the deepest view: in the tunnel his feet are at 1030 and the view's foot at 1181.
BOTTOM = 1240
#--- How far west the cove now starts, under the red stone, for the drift; the drift's top in world pixels, from the bottom up the rock's
#--- face to the cove's own top; how wide a cut of the cove it is.
WEST = 120
DRIFT = [(23850, 792), (23900, 764), (23945, 733), (23985, 708), (24015, 690), (24040, 677)]
DRIFT_W = 240
#--- Id, the picture it replaces, its new name, seed, and how it is shaped: a tall piece reaches BOTTOM (the cove its own, under the drift's
#--- foot); a wall is ragged on that side.
PIECES = [
    ('the cove', 'PR073SANDM', 'BP1856COVE', 18561, {'Bottom': 820}),
    ('the beach', 'PR034SANDA', 'BP1858BEACH', 18581, {'Tall': True, 'Wall': 'E', 'Floor': 1030}),
    ('ashore', 'PR036SANDC', 'BP1859ASHORE', 18591, {'Tall': True, 'Wall': 'W', 'Floor': 1030}),
    ('the dunes', 'PR050SANDE', 'BP1860DUNES', 18601, {'Tall': True}),
    ('the creek bed', 'PR051SANDF', 'BP1861CREEKBED', 18611, {}),
    ('the stones', 'BP603SHORESTONES', 'BP603SHORESTONES', 6031, {'Pebbles': 0.5}),
    ('the rise', 'PR053SANDG', 'BP1862RISE', 18621, {}),
    ('the grove', 'PR058SANDH', 'BP1863GROVE', 18631, {'East': 300}),
]
NOTES = {
    'BP1856COVE': "L3's cove below the red stone, in pen on the beach's tone line (2026-12-12); 120 further west than PR073SANDM, under the rock.",
    'BP1857COVEDRIFT': "The cove's sand drifted over the red stone's foot, cut from BP1856COVE and laid over the rock.",
    'BP1858BEACH': "L3's beach west of the crab's burrow (PR034SANDA's top), down to under the tunnel's view; its east side the tunnel's ragged wall.",
    'BP1859ASHORE': "L3's beach east of the root shaft (PR036SANDC's top), down to under the tunnel's view; its west side the tunnel's ragged wall.",
    'BP1860DUNES': "L3's dunes (PR050SANDE's top), down to under the tunnel's view.",
    'BP1861CREEKBED': "L3's creek bed (PR051SANDF's top), on the beach's tone line.",
    'BP603SHORESTONES': "L3's stony shore climbing off the beach, at PR052STONES's size and line: the earth, ocre, on the beach's tone line; BP604 stacked.",
    'BP1862RISE': "L3's rise (PR053SANDG's top), on the beach's tone line.",
    'BP1863GROVE': "L3's grove (PR058SANDH's top), on the beach's tone line, its east end toned as the grove end's.",
    'BP1864TUNNELFLOOR': "The crab tunnel's floor (PR037SANDD's top at 1030), sand slumped against both walls, down to under the view.",
    'BP1865TUNNELROOF': "The slab of beach over the crab tunnel (PR035SANDB's size), its underside and ends ragged, roots hanging.",
    'BP1866TUNNELBACK': "The crab tunnel's back wall behind him (PR038CAVE), 30 wider each side so it runs behind the walls' ragged faces.",
}
#--- The tunnel's back: where PR038CAVE stood, BACK_OUT wider each side, down under the floor's top.
BACK_AT, BACK_OUT, BACK_SIZE = (26561, 640), 30, (600, 400)
FLOOR_AT, FLOOR_RISE = (26561, 1030), 40
ROOF = 'PR035SANDB'


def level():
    return json.load(open(LEVEL, encoding='utf-8-sig'))


def tops(tex):
    """The picture's top row per column (NaN where the column is empty) and its size."""
    a = np.asarray(Image.open(pictures.place(tex + '.png')).convert('RGBA'))[..., 3] > 128
    h, w = a.shape
    first = np.where(a.any(0), a.argmax(0), -1).astype(float)
    first[first < 0] = np.nan
    return first, (w, h)


def placed(doc):
    byid = {o.get('Id'): o for o in doc['WorldObjects']}
    out = []
    for oid, old, new, seed, how in PIECES:
        o = byid[oid]
        x, y = o['Position']
        if oid == 'the cove' and o['TextureName'] == new:
            x += WEST
        top, size = tops(old if os.path.exists(pictures.place(old + '.png')) else new)
        out.append((oid, old, new, seed, how, x, y, top, size))
    return out


def tone_line(pieces):
    """One smoothed line over the stretch's tops in world pixels, the depth every piece's earth darkens from."""
    xs, ys = [], []
    for _, _, _, _, _, x, y, top, (w, h) in pieces:
        for c in range(0, w, 8):
            if not np.isnan(top[c]):
                xs.append(x + c)
                ys.append(y + top[c])
    order = np.argsort(xs)
    xs, ys = np.asarray(xs, float)[order], np.asarray(ys, float)[order]
    grid = np.arange(xs[0] - 400, xs[-1] + 400, 8.0)
    raw = np.interp(grid, xs, ys)
    k = np.ones(63) / 63
    smooth = np.convolve(np.pad(raw, 31, mode='edge'), k, mode='valid')
    return lambda x: np.interp(x, grid, smooth)


def ragged(rnd, y0, y1, edge, inward, most=16, flush=None):
    """A sand face down from y0 to y1 at picture x edge, eaten back toward inward (+1 east, -1 west) by up to most pixels; its lip nearly flush,
    and flush again from flush down (the floor's top: under it wall and floor are one buried earth)."""
    ys = np.arange(y0, y1 + 1, 6.0)
    p = rnd.uniform(0, 6.3, 3)
    d = most * (0.45 + 0.3 * np.sin(ys / 53 + p[0]) + 0.18 * np.sin(ys / 19 + p[1]) + 0.08 * np.sin(ys / 7 + p[2])) + rnd.normal(0, 0.8, len(ys))
    d = np.clip(d, 2, most)
    d[:3] = np.minimum(d[:3], [1.5, 2.5, 4])
    if flush is not None:
        d *= np.clip((flush - ys) / 36, 0, 1)
    return [r1([edge + inward * v, y]) for v, y in zip(d, ys)]


def wall_ops(rnd, face, w, h, inward, floor):
    """Cut the picture back to the face and work it as sand in shadow down to the floor: a dark band along it, a few pebbles."""
    out = -12 if inward > 0 else w + 12
    cut = face + [[out, face[-1][1] + 20], [out, face[0][1] - 20]]
    ops = [{'Op': 'fill', 'Points': cut, 'Clear': True, 'Cut': True}]
    face = [p for p in face if p[1] <= floor + 4]
    band = face + [r1([x + inward * rnd.uniform(14, 24), y]) for x, y in face[::-1]]
    ops.append({'Op': 'hatch', 'Region': band, 'Angle': 82, 'Lo': 0.35, 'Hi': 0.85, 'Spacing': 2.6, 'Passes': 2})
    ops.append({'Op': 'outline', 'Points': face, 'Width': 2.0, 'Weight': 1.0, 'Shade': 0.6})
    for _ in range(7):
        i = rnd.integers(3, len(face) - 2)
        x, y = face[i]
        ops.append({'Op': 'pebble', 'At': r1([x + inward * rnd.uniform(6, 12), y]), 'R': round(rnd.uniform(1.6, 3.2), 1), 'Flat': 0.7})
    return ops


def piece_doc(pieces, tone, oid):
    oid, old, new, seed, how, x, y, top, (w, h) = next(p for p in pieces if p[0] == oid)
    rnd = np.random.default_rng(seed)
    x0 = x - WEST if oid == 'the cove' else x
    W = w + (WEST if oid == 'the cove' else 0)
    H = BOTTOM - y if how.get('Tall') else how.get('Bottom', y + h) - y
    cols = np.arange(0, w)
    good = ~np.isnan(top)
    surf = np.interp(cols, cols[good], top[good])
    line = [[float(c), float(surf[c])] for c in range(0, w, 10)] + [[float(w - 1), float(surf[w - 1])]]
    if oid == 'the cove':
        drift = [[wx - x0, wy - y] for wx, wy in DRIFT]
        line = drift + [[c + WEST, v] for c, v in line if c + WEST > drift[-1][0] + 6]
    deep = [[float(c), float(tone(x0 + c) - y)] for c in range(-20, W + 21, 20)]
    if how.get('East'):
        #--- Its east end eased into its own top, as the svgpen piece beyond it is toned.
        span = how['East']
        for p in deep:
            t = np.clip((p[0] - (W - span)) / span, 0, 1)
            own = float(np.interp(min(max(p[0], 0), w - 1), cols, surf))
            p[1] = (1 - t) * p[1] + t * own
    deep = [r1(p) for p in deep]
    line = [r1(p) for p in line]
    ops = [{'Op': 'ground', 'Line': line, 'ToneLine': deep, 'Depth': 340, 'Lo': 0.05, 'Hi': 0.6, 'Pebbles': how.get('Pebbles', 1.0)}]
    wall = how.get('Wall')
    if wall == 'E':
        ops += wall_ops(rnd, ragged(rnd, surf[w - 3] - 2, H + 10, w, -1, most=28, flush=how['Floor'] - y), W, H, -1, how['Floor'] - y)
    elif wall == 'W':
        ops += wall_ops(rnd, ragged(rnd, surf[2] - 2, H + 10, 0, 1, most=28, flush=how['Floor'] - y), W, H, 1, how['Floor'] - y)
    return new, {'Note': NOTES[new], 'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Joins': 'x', 'Ops': ops}


def floor_doc():
    """The tunnel's floor, its top at FLOOR_RISE in the picture where his feet are, sand slumped up both walls at its ends."""
    rnd = np.random.default_rng(18641)
    W, H = 540, BOTTOM - (FLOOR_AT[1] - FLOOR_RISE)
    r = FLOOR_RISE
    line = [[0, 12], [16, 18], [34, 28], [56, r - 1], [90, r]]
    line += [[float(x), round(r + rnd.uniform(-1.2, 1.2), 1)] for x in range(130, 440, 40)]
    line += [[452, r], [486, r - 2], [506, 30], [524, 20], [539, 14]]
    #--- Toned from the beach's top above, as the walls are: under its top it is the same buried earth as theirs.
    deep = [[-20, BACK_AT[1] - (FLOOR_AT[1] - FLOOR_RISE)], [W + 20, BACK_AT[1] - (FLOOR_AT[1] - FLOOR_RISE)]]
    ops = [{'Op': 'ground', 'Line': line, 'ToneLine': deep, 'Depth': 340, 'Lo': 0.05, 'Hi': 0.6, 'Pebbles': 1.4, 'Hints': []}]
    for x0, x1 in ((0, 70), (470, 540)):
        for _ in range(6):
            ops.append({'Op': 'pebble', 'At': r1([rnd.uniform(x0 + 6, x1 - 6), rnd.uniform(r - 6, r + 10)]), 'R': round(rnd.uniform(1.6, 3.4), 1), 'Flat': 0.75})
    return 'BP1864TUNNELFLOOR', {'Note': NOTES['BP1864TUNNELFLOOR'], 'Size': [W, H], 'Seed': 18641, 'Paper': 'ocre', 'Joins': 'x', 'Ops': ops}


def roof_doc():
    """The slab over the tunnel at its old size, so its box is unchanged: its top as it was, its underside and ends eaten back, roots hanging."""
    rnd = np.random.default_rng(18651)
    top, (W, H) = tops(ROOF)
    cols = np.arange(W)
    good = ~np.isnan(top)
    surf = np.interp(cols, cols[good], top[good])
    line = [r1([c, surf[c]]) for c in range(0, W, 10)] + [r1([W - 1, surf[W - 1]])]
    ops = [{'Op': 'ground', 'Line': line, 'Depth': 120, 'Lo': 0.1, 'Hi': 0.65, 'Pebbles': 0.8, 'Hints': []}]
    #--- The underside: a line eaten up from the box's foot, the ends ragged faces like the walls.
    xs = np.arange(0, W + 1, 8.0)
    p = rnd.uniform(0, 6.3, 2)
    under = H - 2 - np.clip(6 + 4 * np.sin(xs / 29 + p[0]) + 2.5 * np.sin(xs / 11 + p[1]) + rnd.normal(0, 0.8, len(xs)), 1, 14)
    west = ragged(rnd, surf[2] - 2, H - 4, 2, 1, most=12)
    east = ragged(rnd, surf[W - 3] - 2, H - 4, W - 2, -1, most=12)
    body = west + [r1([x, y]) for x, y in zip(xs, under)][1:-1] + east[::-1]
    ops.append({'Op': 'fill', 'Points': [[-12, -12], [W + 12, -12], [W + 12, H + 12], [-12, H + 12], [-12, -12]] + body[::-1], 'Clear': True, 'Cut': True})
    shade = [r1([x, y]) for x, y in zip(xs, under)] + [r1([x, y - rnd.uniform(14, 22)]) for x, y in zip(xs[::-1], under[::-1])]
    ops.append({'Op': 'hatch', 'Region': shade, 'Angle': 8, 'Lo': 0.4, 'Hi': 0.9, 'Spacing': 2.6, 'Passes': 2})
    ops.append({'Op': 'outline', 'Points': body, 'Width': 2.0, 'Weight': 1.0, 'Shade': 0.6})
    for _ in range(9):
        x = rnd.uniform(20, W - 20)
        y = float(np.interp(x, xs, under)) - 1
        n = int(rnd.integers(3, 6))
        pts = [[x, y]]
        for _ in range(n):
            pts.append([pts[-1][0] + rnd.normal(0, 2.5), pts[-1][1] + rnd.uniform(4, 7)])
        ops.append({'Op': 'outline', 'Points': [r1(q) for q in pts], 'Width': round(rnd.uniform(1.0, 1.8), 1), 'Weight': 1.0})
    return 'BP1865TUNNELROOF', {'Note': NOTES['BP1865TUNNELROOF'], 'Size': [W, H], 'Seed': 18651, 'Paper': 'ocre', 'Ops': ops}


def back_doc():
    """The tunnel's back wall, dark sand on turquesa as PR038CAVE was: worked dark, darker toward the floor, roots hanging from the beach above."""
    rnd = np.random.default_rng(18661)
    W, H = BACK_SIZE
    whole = [[-8, -8], [W + 8, -8], [W + 8, H + 8], [-8, H + 8]]
    ops = [{'Op': 'fill', 'Points': whole},
           {'Op': 'hatch', 'Region': whole, 'Angle': 62, 'Lo': 0.4, 'Hi': 0.75, 'Spacing': 3.0, 'Passes': 2},
           {'Op': 'hatch', 'Region': [[-8, H * 0.55], [W + 8, H * 0.55], [W + 8, H + 8], [-8, H + 8]], 'Angle': 150, 'Lo': 0.2, 'Hi': 0.6, 'Spacing': 3.2}]
    for _ in range(14):
        x = rnd.uniform(40, W - 40)
        pts = [[x, -4]]
        for _ in range(int(rnd.integers(5, 12))):
            pts.append([pts[-1][0] + rnd.normal(0, 3), pts[-1][1] + rnd.uniform(10, 22)])
        ops.append({'Op': 'outline', 'Points': [r1(q) for q in pts], 'Width': round(rnd.uniform(1.2, 2.2), 1), 'Weight': 1.0})
    for _ in range(18):
        ops.append({'Op': 'pebble', 'At': r1([rnd.uniform(20, W - 20), rnd.uniform(60, H - 20)]), 'R': round(rnd.uniform(1.6, 3.6), 1), 'Flat': 0.7})
    #--- The rim where the shafts open to the beach above.
    ops.append({'Op': 'outline', 'Points': [[0, 2], [W / 2, 2.5], [W, 2]], 'Width': 2.2, 'Weight': 1.1})
    return 'BP1866TUNNELBACK', {'Note': NOTES['BP1866TUNNELBACK'], 'Size': [W, H], 'Seed': 18661, 'Paper': 'turquesa', 'Ops': ops}


def lay(pieces):
    """Point the level's pieces at the new pictures; the cove moves WEST so its walk line stands; the drift goes after the red stone."""
    text = io.open(LEVEL, encoding='utf-8').read()
    crlf = '\r\n' in text
    rows = text.replace('\r\n', '\n').split('\n')

    def obj(row):
        s = row.strip().rstrip(',')
        if not s.startswith('{ "kind"'):
            return None
        try:
            return json.loads(s)
        except ValueError:
            return None

    new = {p[0]: p[2] for p in pieces}
    new.update({'tunnel floor': 'BP1864TUNNELFLOOR', 'over the tunnel': 'BP1865TUNNELROOF', 'tunnel back': 'BP1866TUNNELBACK'})
    rows = [r for r in rows if (obj(r) or {}).get('Id') != 'cove drift']
    for i, row in enumerate(rows):
        o = obj(row)
        if o is None or o.get('Id') not in new or o.get('TextureName') == new[o['Id']]:
            continue
        if o['Id'] == 'the cove':
            o['Position'][0] -= WEST
            for s in o['Surfaces']:
                s['Vertices'] = [[vx + WEST, vy] for vx, vy in s['Vertices']]
        if o['Id'] == 'tunnel back':
            o['Position'] = [BACK_AT[0] - BACK_OUT, BACK_AT[1]]
        if o['Id'] == 'tunnel floor':
            o['Position'][1] -= FLOOR_RISE
            o['Box'] = [0, FLOOR_RISE, 540, BOTTOM - FLOOR_AT[1]]
        o['TextureName'] = new[o['Id']]
        rows[i] = '    ' + fmt(o) + (',' if row.rstrip().endswith(',') else '')
    cove = next(obj(r) for r in rows if (obj(r) or {}).get('Id') == 'the cove')
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'terrain five')
    drift = {'kind': 'still', 'Id': 'cove drift', 'Position': list(cove['Position']), 'TextureName': 'BP1857COVEDRIFT', 'Scale': 1, 'Intent': 'Still', 'Passable': True}
    rows[at + 1:at + 1] = ['    ' + fmt(drift) + ',']
    out = '\n'.join(rows)
    io.open(LEVEL, 'w', encoding='utf-8', newline='').write(out.replace('\n', '\r\n') if crlf else out)


def main():
    doc = level()
    pieces = placed(doc)
    tone = tone_line(pieces)
    entries = []
    for oid, *_ in pieces:
        name, d = piece_doc(pieces, tone, oid)
        write(name, d)
        entries.append({'Name': name, 'Note': d['Note'], **({'Stack': ['BP604SHOREROCKS']} if name == 'BP603SHORESTONES' else {})})
    cove_h = 820 - next(p for p in pieces if p[0] == 'the cove')[6]
    entries.append({'Name': 'BP1857COVEDRIFT', 'Note': NOTES['BP1857COVEDRIFT'], 'From': 'BP1856COVE', 'Crop': [0, 0, DRIFT_W, cove_h]})
    for make in (floor_doc, roof_doc, back_doc):
        name, d = make()
        write(name, d)
        entries.append({'Name': name, 'Note': d['Note']})
    upsert(entries)
    if '--no-level' not in sys.argv:
        lay(pieces)
    print('wrote', ' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    main()
