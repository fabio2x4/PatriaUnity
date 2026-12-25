"""L6's loma rocks (Fabio, 2026-12-12: L6's strip "too homogeneous"; its rocks were BP131OUTCROP, a shelf block that stood free as a white
box, and the plain BP050/BP051 boulders flipped). Rock of the loma breaking through the grass: faces split at their edges, lit from the
upper left with the side away from it dark, bedded and cracked, pitted, the foot sunk in a scribbled dark with grass in front of it, moss
on the lit tops on a card of its own; in one, a socket grown into a crack. Each is drawn facing as it stands, never FlipX'd (a flipped
hatched prop keeps its light on the wrong side).
    py tools/ballpen/pavano.py [names]
    py tools/ballpen/build.py BP1853LOMAROCKA BP1854LOMAROCKB BP1855LOMAROCKC --register
"""
import sys

import numpy as np

from palmar import write, upsert, r1


def _span(poly, y):
    """The polygon's west and east x at height y."""
    xs = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 - y) * (y1 - y) < 0:
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def _outline(rnd, W, H, top, lean):
    """A weathered rock's outline from its west foot over the top to its east foot: a dome pushed about by noise into broken corners,
    its top at y top, its heaviest shoulder lean (0 west .. 1 east) across."""
    foot = H - 8
    n = 22
    pts = []
    for k in range(n + 1):
        t = k / n
        x = 8 + (W - 16) * t
        hump = np.sin(np.pi * t) ** 0.3 * (1 + 0.2 * np.cos(np.pi * (t - lean) * 2))
        y = foot - (foot - top) * hump / 1.25
        pts.append([x + rnd.normal(0, 2.5), y])
    #--- Broken corners: some points pushed in and up, as rock spalls.
    for k in range(2, n - 1, 3):
        pts[k][1] += rnd.uniform(-7, 7)
        pts[k][0] += rnd.uniform(-5, 5)
    pts[0][1], pts[-1][1] = foot, foot
    return [r1(p) for p in pts]


def _rock(seed, W, H, top, lean, beds, socket=None):
    """A rock W x H, its top at y top, its bulk leaning by lean; lit from the upper left, its east third in shadow."""
    rnd = np.random.default_rng(seed)
    foot = H - 8
    body = _outline(rnd, W, H, top, lean)
    crest = body[1:-1]
    #--- The ridge: where the top turns away down the east side, a little past the highest point.
    hi = int(np.argmin([p[1] for p in crest]))
    ridge = min(len(crest) - 3, hi + 2 + int(rnd.integers(0, 2)))
    rx, ry = crest[ridge]
    base_r = rx + (W - rx) * 0.3
    mid = [r1([(rx + base_r) / 2 + rnd.uniform(-6, 6), (ry + foot) / 2]), r1([base_r + rnd.uniform(-4, 4), foot - 1])]
    dark = crest[ridge:] + [body[-1]] + mid[::-1]
    #--- The top's lit face, a band under the crest west of the ridge.
    under = [r1([x + 2, y + 12 + 6 * np.sin(k * 1.7) + rnd.uniform(0, 4)]) for k, (x, y) in enumerate(crest[1:ridge + 1])]
    lit = crest[1:ridge + 1] + under[::-1]
    ops = [{'Op': 'form', 'Points': body, 'Angle': 58, 'Lo': 0.14, 'Hi': 0.62, 'Rim': 0.4, 'Passes': 3, 'Width': 2.0},
           {'Op': 'form', 'Points': dark, 'Angle': 112, 'Lo': 0.5, 'Hi': 0.92, 'Passes': 3, 'Width': 1.4},
           {'Op': 'form', 'Points': lit, 'Angle': 20, 'Lo': 0.02, 'Hi': 0.2, 'Passes': 1, 'Width': 0.9, 'Fine': True}]
    ops.append({'Op': 'outline', 'Points': [crest[ridge]] + mid, 'Closed': False, 'Width': 1.6, 'Weight': 0.95, 'Shade': 0.8})
    ops.append({'Op': 'shadow', 'Points': lit[:len(lit) // 2] + [[p[0], p[1] + 10] for p in under[::-1]], 'Edge': under, 'Reach': 6, 'Hi': 0.45})
    #--- The beds, dipping east, each inside the stone at its height, broken where they weather out; darker under each.
    for k in range(beds):
        y0 = top + 24 + (foot - top - 34) * (k + 0.5) / beds + rnd.uniform(-4, 4)
        dip = rnd.uniform(6, 14)
        pts = []
        for s in np.linspace(0.04, 0.96, 12):
            sp = _span(body, y0 + dip * s)
            if sp is None:
                continue
            x = sp[0] + 6 + (sp[1] - sp[0] - 12) * s
            pts.append(r1([x + rnd.normal(0, 0.8), y0 + dip * s + 2.2 * np.sin(s * 8 + k) + rnd.normal(0, 0.6)]))
        cut = int(rnd.integers(3, max(4, len(pts) - 3)))
        for run in (pts[:cut], pts[cut + 1:]):
            if len(run) >= 3:
                ops.append({'Op': 'outline', 'Points': run, 'Closed': False, 'Width': 1.1, 'Weight': 0.8})
                ops.append({'Op': 'shadow', 'Points': run + [[p[0], p[1] + 6] for p in run[::-1]], 'Edge': run, 'Reach': 5, 'Hi': 0.55})
    #--- Cracks down from the top, wandering; the pits of the weathered stone.
    for k in range(3):
        c = crest[int(rnd.integers(2, len(crest) - 2))]
        x, y = c[0] + rnd.uniform(-6, 6), c[1] + rnd.uniform(14, 22)
        pts = [[x, y]]
        for _ in range(5):
            x, y = x + rnd.uniform(-6, 6), y + rnd.uniform(7, 14)
            if y > foot - 12:
                break
            sp = _span(body, y)
            if sp is None or not (sp[0] + 8 < x < sp[1] - 8):
                break
            pts.append([x, y])
        if len(pts) >= 3:
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Closed': False, 'Width': 1.3, 'Weight': 1.0, 'Shade': 0.8})
    for _ in range(int(W * H / 800)):
        y = rnd.uniform(top + 20, foot - 12)
        sp = _span(body, y)
        if sp and sp[1] - sp[0] > 24:
            ops.append({'Op': 'dot', 'At': r1([rnd.uniform(sp[0] + 10, sp[1] - 10), y]), 'R': round(rnd.uniform(0.7, 1.7), 1)})
    if socket:
        ops.append({'Op': 'tube', 'Spine': [r1(socket), r1([socket[0] + 16, socket[1] + 9])], 'Width': [8, 5], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.8})
        ops.append({'Op': 'port', 'At': r1(socket), 'R': 5, 'Ribbed': True})
    #--- The foot sunk into the earth: scribbled dark, deepest on the east.
    ops.append({'Op': 'scribble', 'Region': [r1([16, foot - 4]), r1([W * 0.5, foot - 10]), r1([W - 18, foot - 14]), r1([W - 12, foot]), r1([14, foot])], 'Density': 0.8})

    #--- Moss in ragged runs along the lit crest and in a bed or two; grass at the foot; on the moss card.
    moss = []
    k = 1
    while k < ridge:
        run = crest[k:min(ridge, k + 3) + 1]
        if len(run) >= 2:
            up = [r1([x, y - 1.5]) for x, y in run]
            dn = [r1([x + rnd.uniform(-2, 2), y + 4 + 4 * abs(np.sin(i * 2.1 + k))]) for i, (x, y) in enumerate(run)][::-1]
            moss.append({'Op': 'form', 'Points': up + dn, 'Angle': 80, 'Lo': 0.2, 'Hi': 0.65, 'Passes': 2, 'Width': 0.9, 'Fine': True})
        k += int(rnd.integers(3, 5))
    moss.append({'Op': 'grass', 'Line': [[6, H - 2], [W - 6, H - 2]], 'Spacing': [10, 26], 'Clump': [3, 7], 'Height': [10, 26], 'Lean': 0.3})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'stonelight', 'Ops': ops}, {'Size': [W, H], 'Seed': seed + 1, 'Paper': 'moss', 'Ops': moss}


def rock_a(seed):
    """A tall rock, a split crown, its dark face east."""
    return _rock(seed, 280, 170, 14, 0.45, 4, socket=[150, 100])


def rock_b(seed):
    """A small round-shouldered rock."""
    return _rock(seed, 210, 130, 22, 0.35, 3)


def rock_c(seed):
    """A long low ledge of the loma's bed rock, standing out of the slope."""
    return _rock(seed, 340, 150, 30, 0.6, 3)


DRAWINGS = [('BP1853LOMAROCKA', "L6's loma rock, tall, split crown, a socket in its crack.", lambda: rock_a(1853)),
            ('BP1854LOMAROCKB', "L6's loma rock, small, round-shouldered.", lambda: rock_b(1854)),
            ('BP1855LOMAROCKC', "L6's loma rock, a long low ledge of bed rock.", lambda: rock_c(1855))]


def build(only=()):
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        rock, moss = make()
        write(name, dict({'Note': note}, **rock))
        write(name + 'MOSS', dict({'Note': 'The moss and grass on ' + name + ', stacked over it.'}, **moss))
        entries.append({'Name': name, 'Note': note, 'Stack': [name + 'MOSS']})
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
