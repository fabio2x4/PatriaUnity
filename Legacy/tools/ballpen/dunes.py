"""L3's dunes from dip c to the cove (19608-23990), Fabio's ask of 2026-12-14: a hole at 19984 still dropped him between the flat stones'
last stretch and the toadstool; the toadstool, the red stone with its mushrooms, the granite and the pink boulders (the photographs
landing.py drew over) go, and sand dunes with the moving grass and creeper take their place.

- **One picture for terrain five**, from 19590 to the cove: rolling dunes, the east faces in shade, wind-laid beds under them, two hints of
  the machine in the sand. Its surfaces end where the dips' lips are (19608, 21676, 21877), so dips.py finds dip c's east lip and dip d as
  before; across dip d the sand slumps in and the picture is open.
- **Terrain four** keeps its flat stones and is cut at 19608 (`Cut`), its last two stretches gone with the toadstool.
- **Deep treads** on the plane over each stretch, thinning to nothing at every lip so no tread ends square at a dip; shells, wrack and
  ripples on them. No drawn grass at their edge: the live grass (l3_shore.py) is the grass here.
- **What stood on the old ground** (two palms, a coconut) and the checkpoint over the toadstool are set on the dunes.

Rerunning redraws the pictures and relays what it laid (terrain five, Ids starting "sand dune "):
    py tools/ballpen/dunes.py
    py tools/ballpen/build.py BP1875DUNES BP1876TREADDUNESWFAR BP1876TREADDUNESWNEAR BP1877TREADDUNESEFAR BP1877TREADDUNESENEAR --register
    py tools/ballpen/dips.py, then tools/levels/l3_shore.py
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'levels'))
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
import plane as P
import relief
from palmar import write, upsert, r1
from playita import shells_and_wrack, at
from shift import fmt
import l3_shore

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')

#--- His line over the dunes, world x and y: from dip c's east lip over two dunes to dip d's west lip, then from its east lip over the big
#--- dune and a lower one to the cove's top (23962, 652), a little past it onto the cove's own line.
WEST = [(19608, 772), (19650, 763), (19720, 744), (19800, 722), (19900, 700), (20000, 684), (20100, 672), (20200, 664), (20300, 654),
        (20400, 646), (20470, 644), (20540, 650), (20620, 668), (20700, 690), (20780, 706), (20860, 712), (20940, 706), (21020, 690),
        (21100, 672), (21180, 656), (21260, 646), (21330, 644), (21400, 652), (21480, 672), (21560, 702), (21630, 730), (21676, 750)]
EAST = [(21877, 712), (21920, 700), (22000, 684), (22100, 664), (22200, 642), (22300, 620), (22400, 602), (22500, 590), (22580, 584),
        (22650, 586), (22730, 600), (22820, 622), (22900, 640), (22980, 652), (23060, 656), (23140, 652), (23220, 640), (23300, 626),
        (23380, 614), (23460, 608), (23530, 610), (23600, 620), (23700, 634), (23800, 644), (23880, 650), (23962, 652), (23990, 652)]
#--- The picture: from just west of dip c's lip to past the cove's edge, its foot as the old pictures' (the dips' strips run on under it).
X0, X1, BOTTOM = 19590, 24080, 790
#--- Past his line's end the sand runs on under the cove's near tread to the top of the cove's drift, so nothing shows between them.
TUCK = [(24020, 677), (24060, 681), (24080, 690)]
#--- Into dip d the sand slumps from each lip to under the picture's foot; at dip c's lip it does the same on the picture's west edge.
SLUMP_W = [(19590, 800), (19600, 786)]
SLUMP_D = [(21688, 766), (21698, 796), (21856, 796), (21866, 744)]
#--- The plane: deep over the dunes, thinning to nothing at each lip; at the cove to the old strip its tread is.
DEEP = (P.FAR, P.NEAR)
PLANE_W = P.Plane([(19608, 3, 3), (19700, *DEEP), (21560, *DEEP), (21676, 3, 3)])
PLANE_E = P.Plane([(21877, 3, 3), (21980, *DEEP), (23800, *DEEP), (23962, *P.STRIP), (23990, *P.STRIP)])
#--- The edges' play over the plane: crests rising behind, slumps coming forward; still at the dips' lips and where the cove's strip takes over.
RELIEF = relief.Relief({'Seed': 1876, 'Far': 34, 'Near': 30, 'Lobe': 44, 'Earthworks': False,
                        'Calm': [{'From': 19560, 'To': 19640, 'Edges': 0.0}, {'From': 21650, 'To': 21900, 'Edges': 0.0},
                                 {'From': 23960, 'To': 24100, 'Edges': 0.0}]})
#--- What goes from the level: the old treads over these stretches; the drawings that stood on the old ground, set on the dunes.
OLD_TREADS = {f'tread {n}' for n in range(19, 26)} | {f'tread {n} near' for n in range(19, 26)}
STANDING = ('palm middle 01', 'palm 4', 'palm coconut')
CHECKPOINT = (20100, 380)
#--- A checkpoint stands this far over the ground under it, as the old one over the toadstool did.
SPAWN = 180
NOTE = ("L3's dunes from dip c to the cove (19590-24080), where the flat stones' last stretch, the toadstool and the red stone with its "
        "mushrooms were (2026-12-14): sand in pen, east faces in shade, wind-laid beds, dip d open in it.")


def ground_line():
    return WEST + EAST


def smooth(line, window=400):
    xs = np.arange(X0 - 40, X1 + 41, 8.0)
    ys = np.interp(xs, [p[0] for p in line], [p[1] for p in line])
    k = max(3, int(window / 8)) | 1
    return xs, np.convolve(np.pad(ys, k // 2, mode='edge'), np.ones(k) / k, mode='valid')


def dunes_doc(rims=()):
    """The sand under the treads: its top on his line (the near half hides it), shade down each east face, beds, two hints; under each
    tread's near edge (rims, world x and y) the brow's soft shade, never a ruled line."""
    rnd = np.random.default_rng(1875)
    line = ground_line()
    gy = int(min(y for _, y in line)) - 12
    W, H = X1 - X0, BOTTOM - gy
    L = lambda pts: [r1([x - X0, y - gy]) for x, y in pts]
    top = SLUMP_W + WEST + SLUMP_D + EAST + TUCK
    xs, ys = smooth(line)
    tone = [r1([x - X0, y - gy]) for x, y in zip(xs[::3], ys[::3])]
    ops = [{'Op': 'ground', 'Line': L(top), 'ToneLine': tone, 'Depth': 300, 'Lo': 0.05, 'Hi': 0.55, 'Pebbles': 0, 'Hints': ['track', 'port']}]
    #--- The east faces turned from the light: a band of shade under the line wherever it falls away eastward.
    for part in (WEST, EAST):
        for (ax, ay), (bx, by) in zip(part, part[1:]):
            if (by - ay) / (bx - ax) > 0.08:
                band = [(ax, ay + 2), (bx, by + 2), (bx, by + rnd.uniform(70, 110)), (ax, ay + rnd.uniform(60, 100))]
                ops.append({'Op': 'hatch', 'Region': L(band), 'Angle': 58, 'Lo': 0.12, 'Hi': 0.42, 'Spacing': 3.2, 'Passes': 2})
    #--- Beds laid by the wind: broken lines under the slopes, following them, a few crossing at a slant.
    for part in (WEST, EAST):
        px = np.array([p[0] for p in part], float)
        py = np.array([p[1] for p in part], float)
        for _ in range(9):
            a = rnd.uniform(px[0] + 30, px[-1] - 220)
            b = a + rnd.uniform(120, 360)
            depth = rnd.uniform(36, 150)
            tilt = rnd.uniform(-0.06, 0.06)
            q = np.arange(a, min(b, px[-1] - 20), 12.0)
            if len(q) < 3:
                continue
            bed = [(x, np.interp(x, px, py) + depth + tilt * (x - a) + 1.2 * np.sin(x / 23)) for x in q]
            bed = [(x, min(y, BOTTOM - 6)) for x, y in bed]
            ops.append({'Op': 'outline', 'Points': L(bed), 'Width': 1.0, 'Weight': 0.55, 'Shade': 0.3})
    #--- The brow of the sand coming forward: a soft shade under the treads' near edge, deeper where it slumps, fading down the face.
    for rim in rims:
        rx = np.array([p[0] for p in rim], float)
        ry = np.array([p[1] for p in rim], float)
        keep = (rx > X0 + 4) & (rx < X1 - 4)
        rx, ry = rx[keep][::4], ry[keep][::4]
        deep = 34 + 26 * relief.noise(rx, 210, 18) + 12 * relief.noise(rx, 60, 19)
        band = list(zip(rx, ry + 1)) + list(zip(rx[::-1], np.minimum(ry + deep, BOTTOM - 2)[::-1]))
        ops.append({'Op': 'hatch', 'Region': L(band), 'Angle': 64, 'Lo': 0.06, 'Hi': 0.3, 'Spacing': 3.4, 'Passes': 2})
    #--- A few stones the sand has not covered, low on the faces.
    for _ in range(12):
        x = rnd.uniform(X0 + 40, X1 - 40)
        if 21650 < x < 21900:
            continue
        y = np.interp(x, [p[0] for p in line], [p[1] for p in line]) + rnd.uniform(70, 160)
        if y < BOTTOM - 8:
            ops.append({'Op': 'pebble', 'At': L([(x, y)])[0], 'R': round(rnd.uniform(1.8, 3.4), 1), 'Flat': 0.7})
    return {'Note': NOTE, 'Size': [W, H], 'Seed': 1875, 'Paper': 'ocre', 'Joins': 'x', 'Ops': ops}, gy


def ripples(rnd, far, near, x0, x1):
    """Wind ripples on the sand's top face: short wavy strokes along it, at every depth between its edges."""
    ops = []
    fx, fy, ny = far[:, 0], far[:, 1], near[:, 1]
    n = int((x1 - x0) / 26)
    for _ in range(n):
        x = rnd.uniform(fx[0] + 30, fx[-1] - 90)
        t = rnd.uniform(0.12, 0.88)
        span = float(np.interp(x, fx, ny) - np.interp(x, fx, fy))
        if span < 18:
            continue
        q = np.arange(x, x + rnd.uniform(30, 90), 6.0)
        pts = [[v, float(np.interp(v, fx, fy) + t * (np.interp(v, fx, ny) - np.interp(v, fx, fy)) + 1.4 * np.sin(v / 5.5))] for v in q]
        ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': 0.8, 'Weight': 0.45, 'Shade': 0.2})
    return ops


def tread_docs(n, stem, line, plane, seed, note, paper_to=None):
    """The top face over a stretch, deep on the plane, cut along his line into FAR (a Tread, behind him) and NEAR (passable, in front)."""
    line = [list(map(float, p)) for p in line]
    xs = sorted(set([p[0] for p in line] + [x for x in plane.xs if line[0][0] < x < line[-1][0]]))
    line = [[x, at(line, x)] for x in xs]
    fd = [plane.far(x) for x, _ in line]
    nd = [plane.near(x) for x, _ in line]
    x0 = int(np.floor(line[0][0])) - 6
    wid = int(np.ceil(line[-1][0])) + 6 - x0
    #--- Never a belt (his word, 2026-12-14): the far edge rises to crests behind and the near one slumps forward in lobes, both by
    #--- world x (relief.py), calm only at the dips' lips where the plane thins to nothing.
    e = relief.edges(RELIEF, x0, wid, [(x - x0, y) for x, y in line], fd, nd)
    ty = int(np.floor(min(y for _, y in e['far']))) - 8
    th = int(np.ceil(max(y for _, y in e['near']))) - ty + 26
    far_edge, near_edge = relief.shifted(e['far'], -ty), relief.shifted(e['near'], -ty)
    t = f'BP{n:04d}TREAD{stem}'
    rnd = np.random.default_rng(seed)
    far_a, near_a = np.asarray(far_edge), np.asarray(near_edge)
    ops = [{'Op': 'tread', 'Far': far_edge, 'Near': near_edge, 'Patch': 0.14, 'Clods': 6, 'FarLine': 0.55, 'NearLine': 0.4}]
    ops += shells_and_wrack(rnd, far_a, near_a, 0, wid, wrack=0.0, shells=3, coconuts=0.5)
    ops += ripples(rnd, far_a, near_a, 0, wid)
    doc = {'Note': f'The top face over {note}, seen a little from above.', 'Size': [wid, th], 'Seed': seed, 'Paper': 'ocre', 'Joins': 'x', 'Ops': ops}
    if paper_to:
        #--- Into the old pale strip the cove's tread is: its card turns over the last stretch, so they meet in one colour.
        doc.update({'PaperTo': paper_to, 'PaperAcross': [wid - 330, wid - 24]})
    write(t, doc)
    cut = [[-10, round(line[0][1] - ty)]] + [[round(x - x0, 1), round(y - ty)] for x, y in line] + [[wid + 10, round(line[-1][1] - ty)]]
    entries = [{'Name': t + 'FAR', 'Note': f'Far half of {t}, above the line he walks: a Tread.', 'From': t, 'Line': cut, 'Keep': 'above'},
               {'Name': t + 'NEAR', 'Note': 'Near half of the same face, below his line: passable, in front of what sinks.', 'From': t, 'Line': cut, 'Keep': 'below'}]
    objs = [{'kind': 'still', 'Id': f'sand dune {stem[-1].lower()} tread', 'Position': [x0, ty], 'TextureName': t + 'FAR', 'Scale': 1, 'Intent': 'Still', 'Tread': True},
            {'kind': 'still', 'Id': f'sand dune {stem[-1].lower()} tread near', 'Position': [x0, ty], 'TextureName': t + 'NEAR', 'Scale': 1, 'Intent': 'Still', 'Passable': True}]
    return entries, objs, [[x + x0, y] for x, y in e['near']]


def size(tex):
    return Image.open(pictures.place(tex + '.png')).size


def lay(gy, treads):
    text = io.open(LEVEL, encoding='utf-8', newline='').read()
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

    old = json.loads('\n'.join(rows))
    old_segs = l3_shore.segments(old)
    new_ground = lambda x: float(np.interp(x, [p[0] for p in ground_line()], [p[1] for p in ground_line()]))
    put = lambda o: '    ' + fmt(o) + ','
    out, placed = [], False
    for r in rows:
        o = obj(r)
        oid = (o or {}).get('Id')
        if oid in OLD_TREADS or str(oid).startswith('sand dune '):
            if not placed:
                out += [put(t) for t in treads]
                placed = True
            continue
        if oid == 'terrain four':
            #--- The flat stones keep their first two stretches; the last two and the toadstool's picture are cut away at dip c's lip.
            o['Surfaces'] = o['Surfaces'][:2]
            o['Cut'] = [o['Position'][0] - 100, WEST[0][0]]
            r = put(o)
        elif oid == 'terrain five':
            surfaces = [{'Vertices': [[int(round(x - X0)), int(round(y - gy))] for x, y in part]} for part in (WEST, EAST)]
            r = put({'kind': 'sloped', 'Id': 'terrain five', 'Position': [X0, gy], 'Surfaces': surfaces, 'TextureName': 'BP1875DUNES', 'Scale': 1,
                     'Intent': 'Sloped'})
        elif oid in STANDING:
            w, h = size(o['TextureName'])
            fx = o['Position'][0] + w * o.get('Scale', 1) / 2
            was = l3_shore.ground(old_segs, fx)
            if was is not None:
                o['Position'][1] = int(round(o['Position'][1] + new_ground(fx) - was))
                r = put(o)
        out.append(r)
    #--- The last row of a list keeps no comma.
    out = [r.rstrip(',') if obj(r) and i + 1 < len(out) and out[i + 1].strip().startswith(']') else r for i, r in enumerate(out)]
    #--- The checkpoint that stood over the toadstool stands over the dunes.
    cp = [CHECKPOINT[0], int(new_ground(CHECKPOINT[0])) - SPAWN]
    out = [r.replace(f'[ {CHECKPOINT[0]}, {CHECKPOINT[1]} ]', f'[ {cp[0]}, {cp[1]} ]') if r.strip().startswith(f'[ {CHECKPOINT[0]},') else r for r in out]
    text = '\n'.join(out)
    json.loads(text)
    io.open(LEVEL, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n') if crlf else text)


def main():
    entries, treads, rims = [], [], []
    for n, stem, line, plane, seed, note, to in ((1876, 'DUNESW', WEST, PLANE_W, 18761, 'the dunes from dip c to dip d', None),
                                                 (1877, 'DUNESE', EAST, PLANE_E, 18771, 'the dunes from dip d to the cove', 'papel')):
        e, o, rim = tread_docs(n, stem, line, plane, seed, note, to)
        entries += e
        treads += o
        rims.append(rim)
    doc, gy = dunes_doc(rims)
    write('BP1875DUNES', doc)
    entries = [{'Name': 'BP1875DUNES', 'Note': NOTE}] + entries
    upsert(entries)
    if '--no-level' not in sys.argv:
        lay(gy, treads)
    print('wrote', ' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    main()
