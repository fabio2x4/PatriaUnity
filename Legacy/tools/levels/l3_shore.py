"""L3's shore, Fabio's asks of 2026-12-11: the live wire out, grass that parts as he walks (Rustle.cs) on the sand, the giant crab back at its burrow.

The live wire and its rig are gone from the run-up to terrain four's second pit. The grass lies on the beach's dunes and on the sand of
terrains four and five, and (same day) mimosa, creeper and grass through the falls, each patch following his walk line and parted at
every pit, steep rise and pool. The crab was missed by the beach's
+5000 of 2026-12-06 (playita.EAST) and woke at 21000 on the dunes; it stands over its burrow (burrow sand, 26561) again.
Rerunning replaces what it laid: every Id it writes starts "sand grass".
    py tools/levels/l3_shore.py
"""
import io
import json
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
from shift import fmt

LEVEL = os.path.join(HERE, '..', '..', 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')

GONE = {'wire rig', 'live wire'}

#--- (x0, x1, texture): grass on the dunes behind the wet sand and on the rocks' sand, the creeper (boniato de playa) here and there among it.
PATCHES = [(1660, 2240, 'BP1680GRASSBLADES'), (2400, 2980, 'BP1840CREEPER'),
           (17150, 18250, 'BP1680GRASSBLADES'), (18560, 19350, 'BP1680GRASSBLADES')]
#--- The dunes from dip c to the cove (Fabio, 2026-12-14, tools/ballpen/dunes.py): the grass and the creeper in turn over the whole of them.
PATCHES += [(19660, 20300, 'BP1680GRASSBLADES'), (20300, 20900, 'BP1840CREEPER'), (20900, 21660, 'BP1680GRASSBLADES'),
            (21890, 22500, 'BP1840CREEPER'), (22500, 23200, 'BP1680GRASSBLADES'), (23200, 23950, 'BP1840CREEPER')]
#--- The falls (Fabio, 2026-12-11: "add mimosa and the other grass in all this area"): the dormidera, the creeper and the grass in turn
#--- along the gorge, the long pool and the climb past them, never in the water.
PATCHES += [(x, x + 520, ('BP1841MIMOSA', 'BP1680GRASSBLADES', 'BP1840CREEPER', 'BP1680GRASSBLADES')[k % 4]) for k, x in enumerate(range(43600, 53600, 720))]
KINDS = {'BP1680GRASSBLADES': {'Far': 44, 'Near': 34, 'Density': 13, 'Height': [22, 40]},
         'BP1840CREEPER': {'Far': 40, 'Near': 34, 'Density': 6, 'Height': [30, 50], 'Blades': [2, 4]},
         'BP1841MIMOSA': {'Far': 40, 'Near': 34, 'Density': 7, 'Height': [26, 42], 'Blades': [3, 5], 'Seeds': 0.12}}
STEP = 40
#--- A patch is parted where the ground falls away or rises more than a stride's worth between two samples.
BREAK = 26
SHORTEST = 160

#--- The crab, as it stood before the beach moved everything east of 1580 by 5000.
CRAB_DX = 5000
CRAB = {'Position': [21440, 640], 'WakesAtX': 21000, 'MinX': 21150, 'MaxX': 21470, 'BurrowX': 21621}


def segments(level):
    """Every walkable stretch of every sloped piece, west to east, in world pixels."""
    segs = []
    for o in level['WorldObjects']:
        if o['kind'] != 'sloped':
            continue
        s = o.get('Scale', 1) or 1
        px, py = o['Position']
        for surf in o['Surfaces']:
            v = [(px + x * s, py + y * s) for x, y in surf['Vertices']]
            for (ax, ay), (bx, by) in zip(v, v[1:]):
                if abs(bx - ax) < 1 or abs(by - ay) / abs(bx - ax) > 1.2:
                    continue
                if ax > bx:
                    ax, ay, bx, by = bx, by, ax, ay
                segs.append((ax, ay, bx, by))
    return segs


def ground(segs, x):
    best = None
    for ax, ay, bx, by in segs:
        if ax <= x <= bx:
            y = ay + (by - ay) * (x - ax) / (bx - ax)
            best = y if best is None else min(best, y)
    return best


def runs(segs, x0, x1, wet=()):
    """The stretch's walk line, parted wherever it breaks or goes under water."""
    out, cur, last = [], [], None
    for x in list(range(x0, x1, STEP)) + [x1]:
        y = ground(segs, x)
        if y is not None and any(a - 20 <= x <= b + 20 and y > top - 6 for a, b, top in wet):
            y = None
        if y is None or (last is not None and abs(y - last) > BREAK):
            if len(cur) > 1 and cur[-1][0] - cur[0][0] >= SHORTEST:
                out.append(cur)
            cur = []
        if y is not None:
            cur.append([x, round(y)])
        last = y
    if len(cur) > 1 and cur[-1][0] - cur[0][0] >= SHORTEST:
        out.append(cur)
    return out


def grass(level):
    segs = segments(level)
    wet = [(o['Position'][0], o['Position'][0] + o['Size'][0], o['Position'][1]) for o in level['WorldObjects'] if o['kind'] == 'water' and 'Size' in o]
    out, k = [], 0
    for x0, x1, tex in PATCHES:
        for line in runs(segs, x0, x1, wet):
            k += 1
            out.append({'kind': 'grass', 'Id': f'sand grass {k}', 'TextureName': tex, 'Scale': 1, 'Intent': 'Grass', 'Line': line, **KINDS[tex], 'Seed': 30 + k})
    return out


def main(path=LEVEL):
    text = io.open(path, encoding='utf-8', newline='').read()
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

    rows = [r for r in rows if (obj(r) or {}).get('Id') not in GONE and not str((obj(r) or {}).get('Id', '')).startswith('sand grass ')]
    #--- The row now last in its list keeps no comma.
    rows = [r.rstrip(',') if obj(r) and i + 1 < len(rows) and rows[i + 1].strip().startswith(']') else r for i, r in enumerate(rows)]
    #--- The crab's entry runs over several rows: its numbers are set where they stand.
    i = next(k for k, r in enumerate(rows) if '"Id": "the crab"' in r)
    j = next(k for k in range(i, len(rows)) if obj(' '.join(rows[i:k + 1])))
    block = '\n'.join(rows[i:j + 1])
    block = re.sub(r'"Position": \[ *-?\d+, *(-?\d+) *\]', lambda m: '"Position": [ %d, %s ]' % (CRAB['Position'][0] + CRAB_DX, m.group(1)), block, count=1)
    for key in ('WakesAtX', 'MinX', 'MaxX', 'BurrowX'):
        block = re.sub(r'"%s": -?\d+' % key, '"%s": %d' % (key, CRAB[key] + CRAB_DX), block, count=1)
    rows[i:j + 1] = block.split('\n')

    level = json.loads('\n'.join(rows))
    patches = grass(level)
    #--- Last of the world objects, so the near blades draw over everything at his line.
    at = max(i for i, r in enumerate(rows) if obj(r) and obj(r).get('kind'))
    if not rows[at].rstrip().endswith(','):
        rows[at] = rows[at].rstrip() + ','
    rows[at + 1:at + 1] = ['    ' + fmt(o) + ',' for o in patches]
    rows[at + len(patches)] = rows[at + len(patches)].rstrip(',')
    text = '\n'.join(rows)
    level = json.loads(text)
    assert not any(o.get('Id') in GONE for o in level['WorldObjects'])
    io.open(path, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n') if crlf else text)
    for o in patches:
        print(' ', o['Id'], o['TextureName'], o['Line'][0][0], '-', o['Line'][-1][0])
    print('laid', len(patches), 'patches; wire gone; crab at', CRAB['Position'][0] + CRAB_DX)


if __name__ == '__main__':
    main(*sys.argv[1:2])
