"""L3's six holes in terrains three to five given bottoms (Fabio, 2026-12-14): "shallow dips he can fall into and climb out of. No penalty
and no put-back, but he should say caramba!". Before, a miss fell out of the world and the game put him back on the last ground, free.

- **Four dips** where the walk line breaks between 16306 and 21877. Each follows the drawn ground down its slopes to the pictures' foot
  (SILL), drops as a near-vertical earth wall with a slumped toe, and has a floor at FLOOR, about 125 under the lips: out by a jump and
  the ledge catch, or a running jump from the toe. Collision is the dip's line in its strip's Surfaces; the neighbours' own stand.
- **Four earth strips** behind terrains three to five, from TOP to BOTTOM (under the deepest view while the camera sinks into a dip),
  Joins x, on the cards the pictures above end on at each x (turquesa, gris, papel, ocre), so their straight foot meets earth of its colour.
  In each dip: the trench's back wall in shade under the far rim, roots and pebbles in it, the floor's top face, the west wall's shadow
  on it, grass on the rim, and one buried hint of machine.
- **A crack** 40 wide (17026) that he walks over and never falls into is closed with a clear box (19984's went with the dunes, 2026-12-14).
- **The camera** sinks over each dip (Deeps); **a trigger** on each floor publishes `dip.fell` by OnFallIn (landed in it from ground above
  its top, so not on a hop inside it), and the `Caramba` cue answers it.

Rerunning replaces what it laid (Ids start "dip ", signals "dip."):
    py tools/ballpen/dips.py
    py tools/ballpen/build.py BP1871DIPEARTHA BP1872DIPEARTHB BP1873DIPEARTHC BP1874DIPEARTHD --register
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
import pen

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')

TERRAINS = ('terrain three', 'terrain four', 'terrain five')
#--- The pictures' foot; the strips' top (over the far rim) and bottom (the view's foot with his feet on a floor is FLOOR + 128).
SILL, TOP, BOTTOM, FLOOR = 781, 736, 1090, 890
#--- The strips' world x, names and seeds; each holds whole dips and reaches past them farther than half a view.
STRIPS = [(15000, 17100, 'BP1871DIPEARTHA', 18711), (17100, 18900, 'BP1872DIPEARTHB', 18721),
          (18900, 20700, 'BP1873DIPEARTHC', 18731), (20700, 23000, 'BP1874DIPEARTHD', 18741)]
#--- Where the walk line breaks (the game's holes), and the hint of machine buried in each back wall.
DIPS = [(16306, 16541, 'port'), (18279, 18504, 'conduit'), (19343, 19608, 'track'), (21676, 21877, 'port')]
CRACKS = [(17020, 17070, 760)]
CARDS = ('turquesa', 'gris', 'papel', 'ocre')
#--- The far rim stands this far over his line, as the neighbours' treads' far edge does; the floor's face runs this far each side of it.
RIM, FAR, NEAR = 22, 16, 13
#--- The earth darkens from this far over the land's smoothed top, so under the pictures' foot it is as dark as their hatching there.
LIFT = 120
WALL = 3
TOE = 28
NOTE = "L3's earth under terrains three to five, from the pictures' foot down under the view sunk into a dip, with {} cut into it (2026-12-14)."


def level():
    return json.load(open(LEVEL, encoding='utf-8-sig'))


def shown(o, im):
    """The picture as the game draws it: clear outside its Cut [from, to] in world x (terrain four past dip c since 2026-12-14)."""
    if not o.get('Cut'):
        return im
    im = im.copy()
    xs = o['Position'][0] + np.arange(im.shape[1])
    im[:, (xs < o['Cut'][0]) | (xs >= o['Cut'][1]), 3] = 0
    return im


def alpha_and_cards(doc):
    """The terrain pictures' opaque pixels in world rows TOP..SILL, and the card each one's foot is printed on, by world x."""
    x0, x1 = STRIPS[0][0], STRIPS[-1][1]
    a = np.zeros((SILL - TOP + 1, x1 - x0), bool)
    rgb = np.zeros((x1 - x0, 3))
    seen = np.zeros(x1 - x0, bool)
    for o in doc['WorldObjects']:
        if o.get('Id') not in TERRAINS:
            continue
        im = np.asarray(Image.open(pictures.place(o['TextureName'] + '.png')).convert('RGBA')).astype(float)
        px, py = o['Position']
        im = shown(o, im)
        for wy in range(TOP, SILL + 1):
            r = wy - py
            if 0 <= r < im.shape[0]:
                c0, c1 = max(0, x0 - px), min(im.shape[1], x1 - px)
                if c1 > c0:
                    a[wy - TOP, px + c0 - x0:px + c1 - x0] |= im[r, c0:c1, 3] > 40
        foot = im[im.shape[0] - 30:im.shape[0] - 2]
        for c in range(0, im.shape[1]):
            wx = px + c
            if x0 <= wx < x1:
                col = foot[:, c]
                lit = col[(col[:, 3] > 200) & (col[:, :3].sum(1) > 300)]
                if len(lit):
                    rgb[wx - x0] = np.median(lit[:, :3], 0)
                    seen[wx - x0] = True
                elif o['Id'] == TERRAINS[0] and (col[:, 3] > 200).any() and not seen[wx - x0]:
                    rgb[wx - x0] = pen.INKS['turquesa']
                    seen[wx - x0] = True
    ink = np.array([pen.INKS[c] for c in CARDS], float)
    near = np.argmin(((rgb[:, None, :] - ink[None]) ** 2).sum(-1), 1)
    near[~seen] = -1
    return a, near


def card_runs(near, x0):
    """The cards as stops by world x: each kept 120 wide at least, turned over 120 at a change."""
    step = 40
    blocks = []
    for s in range(0, len(near), step):
        v = near[s:s + step]
        v = v[v >= 0]
        blocks.append(int(np.bincount(v).argmax()) if len(v) else (blocks[-1] if blocks else 1))
    for i in range(1, len(blocks) - 1):
        if blocks[i - 1] == blocks[i + 1] != blocks[i]:
            blocks[i] = blocks[i - 1]
    stops = [(x0, blocks[0])]
    for i in range(1, len(blocks)):
        if blocks[i] != blocks[i - 1]:
            stops.append((x0 + i * step, blocks[i]))
    return stops


def stops_for(runs, sx0, sx1):
    """PaperStops in a strip's own x: the card at each x by world x, each change eased over 120 px, so neighbours meet on one card."""
    at = lambda wx: next(c for x, c in reversed(runs) if x <= wx) if wx >= runs[0][0] else runs[0][1]
    lo, hi = sx0 - 200, sx1 + 200
    out = [[-200, [[CARDS[at(lo)], 1]]]]
    for i in range(1, len(runs)):
        wx, c = runs[i]
        if lo - 60 < wx < hi + 60:
            out += [[wx - 60 - sx0, [[CARDS[runs[i - 1][1]], 1]]], [wx + 60 - sx0, [[CARDS[c], 1]]]]
    out.append([max(hi - sx0, out[-1][0] + 1), [[CARDS[at(hi + 60)], 1]]])
    out.sort(key=lambda s: s[0])
    return out


def lips(doc):
    """Each surface's ends in world pixels."""
    ends = []
    for o in doc['WorldObjects']:
        if o.get('Id') in TERRAINS:
            px, py = o['Position']
            for s in o['Surfaces']:
                v = s['Vertices']
                ends.append(((v[0][0] + px, v[0][1] + py), (v[-1][0] + px, v[-1][1] + py)))
    return ends


def edges(a, x0, lo, hi, y0, y1, west):
    """The opening's west (or east) edge in the pictures, row by row from y0 down to y1: the first clear column from the dip's side."""
    pts = []
    for y in range(max(int(y0), TOP), y1 + 1):
        row = a[y - TOP, lo - x0:hi - x0]
        clear = np.nonzero(~row)[0]
        if len(clear):
            pts.append((int(lo + (clear[0] if west else clear[-1])), y))
    return pts


class Dip:
    def __init__(self, doc, a, x0, west_x, east_x, hint):
        ends = lips(doc)
        self.a = next(e for s, e in ends if e[0] == west_x)
        self.b = next(s for s, e in ends if s[0] == east_x)
        self.hint = hint
        lo, hi = west_x - 80, east_x + 80
        w = edges(a, x0, lo, hi, self.a[1] + 2, SILL, True)
        e = edges(a, x0, lo, hi, self.b[1] + 2, SILL, False)
        #--- The drawn ground's edge, kept going away from his side: a picture's edge that turns back would make a hook in the line.
        self.west = [self.a]
        for x, y in w:
            if x > self.west[-1][0]:
                self.west.append((x, y))
        self.east = [self.b]
        for x, y in e:
            if x < self.east[-1][0]:
                self.east.append((x, y))
        self.xl, self.xr = self.west[-1][0], self.east[-1][0]

    def line(self):
        """His line through the dip, west lip to east lip, in world pixels: the drawn slopes, the walls, the toes, the floor."""
        xl, xr = self.xl, self.xr
        west = self.west + [(xl + 1, SILL + 2), (xl + WALL, FLOOR - TOE - 2), (xl + WALL + 6, FLOOR - 14), (xl + WALL + TOE, FLOOR)]
        east = self.east + [(xr - 1, SILL + 2), (xr - WALL, FLOOR - TOE - 2), (xr - WALL - 6, FLOOR - 14), (xr - WALL - TOE, FLOOR)]
        floor = [(x, FLOOR) for x in range(xl + WALL + TOE + 30, xr - WALL - TOE - 10, 30)]
        return west + floor + east[::-1]

    def art_line(self, rnd):
        """The same line for the earth's top, drawn 4 inside the pictures above the sill so its contour stays under them; the walls
        battered and worn, the floor a little uneven."""
        pts = [(x - 4, y) for x, y in self.west[1:] if y > self.west[0][1] + 3] or [(self.xl - 4, SILL - 4)]
        xl, xr = self.xl, self.xr
        pts += [(xl + v, y) for v, y in face(rnd)]
        span = xr - xl
        pts += [(x, FLOOR + 3.0 * np.sin(np.pi * (x - xl) / span) + rnd.uniform(-1.2, 1.2)) for x in np.arange(xl + 46, xr - 40, 14.0)]
        pts += [(xr - v, y) for v, y in face(rnd)[::-1]]
        pts += [(x + 4, y) for x, y in self.east[1:][::-1] if y > self.east[0][1] + 3] or [(self.xr + 4, SILL - 4)]
        return pts


def face(rnd):
    """A wall's face from the sill down to the floor, as offsets into the dip: battered back from the foot up, eaten in bites, the toe
    slumped round onto the floor."""
    out = []
    p = rnd.uniform(0, 6.3, 2)
    for y in np.arange(SILL + 3, FLOOR - TOE, 7.0):
        u = (y - SILL) / (FLOOR - TOE - SILL)
        bite = 2.2 * np.sin(y / 9 + p[0]) + 1.4 * np.sin(y / 4.3 + p[1])
        out.append((round(-2 + 7 * u + bite + rnd.uniform(-0.8, 0.8), 1), float(y)))
    for k in np.linspace(0, 1, 7)[1:]:
        a = k * np.pi / 2
        out.append((round(5 + (TOE + 6) * (1 - np.cos(a)) + rnd.uniform(-1, 1), 1), round(FLOOR - TOE + TOE * np.sin(a), 1)))
    return out


def ragged_rim(rnd, x0, x1, y0, y1):
    """The trench's far rim, a crumbled line from x0 to x1."""
    xs = np.arange(x0, x1 + 1, 6.0)
    u = (xs - x0) / max(1.0, x1 - x0)
    k = rnd.uniform(0, 6.3, 3)
    d = 2.5 * np.sin(u * 9 + k[0]) + 1.5 * np.sin(u * 23 + k[1]) + rnd.normal(0, 0.7, len(xs))
    for _ in range(2):
        at, deep = rnd.uniform(0.2, 0.8), rnd.uniform(4, 8)
        d += deep * np.exp(-((u - at) / 0.05) ** 2)
    return [(x, y0 + (y1 - y0) * t + v) for x, t, v in zip(xs, u, d)]


def dip_ops(d, rnd, sx0):
    """The trench in a strip: its back wall in shade under the far rim, what is in it, the floor's face, the shadows."""
    L = lambda pts: [r1([x - sx0, y - TOP]) for x, y in pts]
    xl, xr = d.xl, d.xr
    far_w, far_e = d.a[1] - RIM, (d.b[1] if d.b[1] > d.a[1] - 40 else d.a[1]) - RIM
    rim = ragged_rim(rnd, d.a[0] - 30, d.b[0] + 30, far_w, far_e)
    back = rim + [(d.b[0] + 30, FLOOR + 4), (d.a[0] - 30, FLOOR + 4)]
    ops = [{'Op': 'form', 'Points': L(back), 'Angle': 78, 'Lo': 0.16, 'Hi': 0.5, 'Rim': 0.0, 'Passes': 2, 'Spacing': 3.0},
           {'Op': 'hatch', 'Region': L([(x, y) for x, y in back if y > far_w + 50] + [(d.b[0] + 30, FLOOR + 4), (d.a[0] - 30, FLOOR + 4)]),
            'Angle': 150, 'Lo': 0.05, 'Hi': 0.3, 'Spacing': 3.6},
           {'Op': 'shadow', 'Points': L(rim + [(d.b[0] + 30, far_e + 34), (d.a[0] - 30, far_w + 34)]), 'Edge': L(rim), 'Reach': 22, 'Hi': 0.75}]
    #--- The beds in the wall, a few broken marks, not ruled across it.
    for k in range(int(rnd.integers(4, 7))):
        x, y = rnd.uniform(xl + 10, xr - 50), rnd.uniform(far_w + 30, FLOOR - FAR - 14)
        xs = np.arange(x, x + rnd.uniform(24, 60), 6.0)
        ops.append({'Op': 'outline', 'Points': L([(q, y + 1.5 * np.sin(q / 11 + k)) for q in xs]), 'Width': 1.0, 'Weight': 0.6})
    #--- Roots let down from the rim, and stones bedded in the wall.
    for _ in range(int(rnd.integers(5, 9))):
        x = rnd.uniform(d.a[0], d.b[0])
        y = float(np.interp(x, [p[0] for p in rim], [p[1] for p in rim])) + 1
        pts = [(x, y)]
        for _ in range(int(rnd.integers(3, 8))):
            pts.append((pts[-1][0] + rnd.normal(0, 2.5), pts[-1][1] + rnd.uniform(5, 11)))
        ops.append({'Op': 'outline', 'Points': L(pts), 'Width': round(rnd.uniform(1.0, 1.9), 1), 'Weight': 1.0})
    for _ in range(int(rnd.integers(7, 12))):
        ops.append({'Op': 'pebble', 'At': L([(rnd.uniform(xl + 8, xr - 8), rnd.uniform(far_w + 20, FLOOR - FAR - 8))])[0],
                    'R': round(rnd.uniform(1.8, 4.2), 1), 'Flat': 0.7})
    #--- One piece of the machine in the wall, as everywhere in his earth.
    cx, cy = (xl + xr) / 2 + rnd.uniform(-0.2, 0.2) * (xr - xl), (far_w + FLOOR - FAR) / 2 + rnd.uniform(-6, 6)
    if d.hint == 'port':
        ops += [{'Op': 'pebble', 'At': L([(cx, cy)])[0], 'R': 15, 'Flat': 0.8}, {'Op': 'port', 'At': L([(cx, cy)])[0], 'R': 8, 'Ribbed': True}]
    elif d.hint == 'conduit':
        ops.append({'Op': 'tube', 'Spine': L([(cx - 40, cy + 8), (cx - 6, cy - 2), (cx + 18, cy + 4)]), 'Width': [11, 8], 'Style': 'groove', 'Cap2': 'fray'})
    else:
        ops.append({'Op': 'track', 'Path': L([(cx - 45, cy + 10), (cx, cy), (cx + 40, cy + 6)]), 'Width': 12, 'Rung': 6})
    #--- Grass along the far rim.
    ops.append({'Op': 'grass', 'Line': L(rim), 'Spacing': [14, 40], 'Clump': [3, 6], 'Height': [6, 14], 'Lean': 0.3})
    return ops


def wall_ops(d, rnd, sx0, line):
    """Each wall's face worked dark along its edge on the earth's side, as the crab tunnel's walls are."""
    L = lambda pts: [r1([x - sx0, y - TOP]) for x, y in pts]
    ops = []
    for side, x0 in ((-1, d.xl), (1, d.xr)):
        face = [(x, y) for x, y in line if SILL <= y <= FLOOR - 6 and abs(x - x0) < TOE + 12]
        face.sort(key=lambda p: p[1])
        band = face + [(x + side * rnd.uniform(10, 18), y) for x, y in face[::-1]]
        ops.append({'Op': 'hatch', 'Region': L(band), 'Angle': 84, 'Lo': 0.3, 'Hi': 0.75, 'Spacing': 2.6, 'Passes': 2})
    return ops


def floor_ops(d, rnd, sx0):
    """The floor's top face between the toes, the west wall's shadow over it (the light is from the upper left), loose stones."""
    L = lambda pts: [r1([x - sx0, y - TOP]) for x, y in pts]
    x0, x1 = d.xl + 10, d.xr - 10
    xs = np.arange(x0, x1 + 1, 12.0)
    far = [(x, FLOOR - FAR + rnd.uniform(-1, 1)) for x in xs]
    near = [(x, FLOOR + NEAR + rnd.uniform(-1, 1)) for x in xs]
    #--- Its own face, not the tread op: that one runs its lines on to both ends of the sheet.
    face = far + near[::-1]
    ops = [{'Op': 'fill', 'Points': L(face)},
           {'Op': 'hatch', 'Region': L(face), 'Angle': 4, 'Lo': 0.12, 'Hi': 0.4, 'Spacing': 3.2},
           {'Op': 'outline', 'Points': L(far), 'Width': 1.3, 'Weight': 0.8, 'Shade': 0.4}]
    sh = [(d.xl, SILL), (d.xl + 50, FLOOR - FAR), (d.xl + 64, FLOOR + NEAR), (d.xl, FLOOR + NEAR)]
    ops.append({'Op': 'shadow', 'Points': L(sh), 'Edge': L([(d.xl + 2, SILL), (d.xl + 2, FLOOR + NEAR)]), 'Reach': 46, 'Hi': 0.85})
    for _ in range(int(rnd.integers(6, 10))):
        ops.append({'Op': 'pebble', 'At': L([(rnd.uniform(x0 + 20, x1 - 20), FLOOR + rnd.uniform(-FAR + 3, NEAR - 2))])[0],
                    'R': round(rnd.uniform(1.6, 3.6), 1), 'Flat': 0.7})
    ops.append({'Op': 'grass', 'Line': L([(x0 + 6, FLOOR - FAR + 2), (x1 - 6, FLOOR - FAR + 2)]), 'Spacing': [30, 70], 'Clump': [2, 5],
                'Height': [5, 12], 'Lean': 0.3})
    return ops


def land_tops(doc):
    """The terrain pictures' top by world x, smoothed over 600 px: the line the earth darkens from."""
    x0, x1 = STRIPS[0][0] - 400, STRIPS[-1][1] + 400
    xs, ys = [], []
    for o in doc['WorldObjects']:
        if o.get('Id') not in TERRAINS:
            continue
        a = shown(o, np.asarray(Image.open(pictures.place(o['TextureName'] + '.png')).convert('RGBA')))[..., 3] > 128
        first = np.where(a.any(0), a.argmax(0), -1)
        for c in range(0, a.shape[1], 8):
            if first[c] >= 0:
                xs.append(o['Position'][0] + c)
                ys.append(o['Position'][1] + first[c])
    order = np.argsort(xs)
    xs, ys = np.asarray(xs, float)[order], np.asarray(ys, float)[order]
    grid = np.arange(x0, x1, 8.0)
    raw = np.interp(grid, xs, ys)
    k = np.ones(75) / 75
    smooth = np.convolve(np.pad(raw, 37, mode='edge'), k, mode='valid')
    return lambda x: float(np.interp(x, grid, smooth))


def strip_doc(sx0, sx1, name, seed, dips, runs, tops):
    rnd = np.random.default_rng(seed)
    W, H = sx1 - sx0, BOTTOM - TOP
    hidden = SILL - 6
    line = [(sx0 - 0.0, hidden)]
    arts = []
    for d in dips:
        art = d.art_line(rnd)
        arts.append(art)
        line += [(d.xl - 60, hidden)] + art + [(d.xr + 60, hidden)]
    line.append((sx1, hidden))
    line = [r1([x - sx0, y - TOP]) for x, y in line]
    #--- The earth's beds follow the land over it, smoothed, so they are never ruled across the strip.
    tone = [r1([x - sx0, tops(x) - LIFT - TOP]) for x in range(sx0 - 20, sx1 + 21, 20)]
    ops = []
    for d in dips:
        ops += dip_ops(d, rnd, sx0)
    ops.append({'Op': 'ground', 'Line': line, 'ToneLine': tone, 'Depth': 340, 'Lo': 0.06, 'Hi': 0.6, 'Pebbles': 1.0, 'Hints': []})
    for d, art in zip(dips, arts):
        ops += wall_ops(d, rnd, sx0, art) + floor_ops(d, rnd, sx0)
    what = ' and '.join(f'the dip at {d.a[0]}' for d in dips)
    return {'Note': NOTE.format(what), 'Size': [W, H], 'Seed': seed, 'Paper': CARDS[runs[0][1]], 'PaperStops': stops_for(runs, sx0, sx1),
            'Joins': 'x', 'Ops': ops}


def objects(strips):
    """Each strip as a sloped piece whose Surfaces are its dips' lines; the cracks' clear boxes."""
    out = []
    for sx0, sx1, name, seed, dips in strips:
        surfaces = [{'Vertices': [[int(round(x - sx0)), int(round(y - TOP))] for x, y in d.line()]} for d in dips]
        out.append({'kind': 'sloped', 'Id': f'dip earth {name[-1].lower()}', 'Position': [sx0, TOP], 'Surfaces': surfaces, 'TextureName': name,
                    'Scale': 1, 'Intent': 'Sloped'})
    for x0, x1, y in CRACKS:
        out.append({'kind': 'still', 'Id': f'dip crack {x0}', 'Position': [x0, y], 'TextureName': 'BP1326CLEARWALL', 'Box': [0, 0, x1 - x0, 24],
                    'Scale': 1, 'Intent': 'Still'})
    return out


def lay(strips, dips):
    text = io.open(LEVEL, encoding='utf-8').read()
    crlf = '\r\n' in text
    rows = text.replace('\r\n', '\n').split('\n')

    def obj(row):
        s = row.strip().rstrip(',')
        if not s.startswith('{'):
            return None
        try:
            return json.loads(s)
        except ValueError:
            return None

    keep = []
    for r in rows:
        o = obj(r) or {}
        if str(o.get('Id', '')).startswith('dip ') or str(o.get('OnFallIn', '')).startswith('dip.') or str(o.get('On', '')).startswith('dip.'):
            continue
        keep.append(r)
    rows = keep
    #--- Behind the terrain pictures: before the first of them.
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == TERRAINS[0])
    rows[at:at] = ['    ' + fmt(o) + ',' for o in objects(strips)]
    #--- A trigger over each floor, as high as a hop; landed in from the lips (OnFallIn) it says caramba.
    at = next(i for i, r in enumerate(rows) if r.strip().startswith('"Triggers"'))
    trig = [{'Position': [d.xl, FLOOR - 60], 'Size': [d.xr - d.xl, 60], 'OnFallIn': 'dip.fell'} for d in dips]
    rows[at + 1:at + 1] = ['    ' + fmt(t) + ',' for t in trig]
    at = next(i for i, r in enumerate(rows) if r.strip().startswith('"Reactions"'))
    rows[at + 1:at + 1] = ['    ' + fmt({'On': 'dip.fell', 'Cue': 'Caramba'}) + ',']
    #--- The view sinks over each dip.
    i = next(i for i, r in enumerate(rows) if r.strip().startswith('"Deeps"'))
    deeps = json.loads('{' + rows[i].strip().rstrip(',') + '}')['Deeps']
    spans = [[d.a[0], d.b[0]] for d in dips]
    deeps = sorted([s for s in deeps if s not in spans] + spans)
    rows[i] = '  "Deeps": ' + fmt(deeps) + ','
    out = '\n'.join(rows)
    io.open(LEVEL, 'w', encoding='utf-8', newline='').write(out.replace('\n', '\r\n') if crlf else out)


def main():
    doc = level()
    x0 = STRIPS[0][0]
    a, near = alpha_and_cards(doc)
    runs = card_runs(near, x0)
    tops = land_tops(doc)
    dips = [Dip(doc, a, x0, w, e, hint) for w, e, hint in DIPS]
    strips, entries = [], []
    for sx0, sx1, name, seed in STRIPS:
        mine = [d for d in dips if sx0 < d.a[0] and d.b[0] < sx1]
        d = strip_doc(sx0, sx1, name, seed, mine, runs, tops)
        write(name, d)
        entries.append({'Name': name, 'Note': d['Note']})
        strips.append((sx0, sx1, name, seed, mine))
    upsert(entries)
    for d in dips:
        print(f'dip {d.a[0]}-{d.b[0]}: lips {d.a[1]}/{d.b[1]}, floor {d.xl}-{d.xr} at {FLOOR}')
    print('cards', [(wx, CARDS[c]) for wx, c in runs])
    if '--no-level' not in sys.argv:
        lay(strips, dips)
    print('wrote', ' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    main()
