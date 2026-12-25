"""The far sky's clouds (Fabio, 2026-11-03: the pressed ones "look like blue sweet potatoes"): cumulus in pen, papel lobes heaped on a
flat base, lit from the upper left, the underside shaded. They replace the turquesa polygons of art/backdrops/Layer0_0 and Layer0_1,
which lay them in by Drawings, so the sky tiles of L1, L2, L3 and L25 carry them.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it:
    py tools/ballpen/sky.py [Name ...]
    py tools/ballpen/build.py <Name ...>
    py tools/ballpen/build.py --props Layer0_0 Layer0_1
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1


def lobe(cx, cy, rx, ry, base, n=20):
    """One round of the heap, cut flat where it would hang below the base."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [r1([cx + rx * np.cos(a), min(base, cy + ry * np.sin(a))]) for a in t]


def arc(cx, cy, rx, ry, rnd):
    """The part of a lobe's edge a pen shows inside the heap: its upper curve, broken off before it turns down."""
    t = np.linspace(np.pi + rnd.uniform(0.15, 0.6), 2 * np.pi - rnd.uniform(0.15, 0.6), 10)
    return [r1([cx + rx * np.cos(a), cy + ry * np.sin(a)]) for a in t]


def top_of(lobes, xs):
    """The heap's top edge over each x."""
    top = np.full(len(xs), np.inf)
    for cx, cy, rx, ry in lobes:
        inside = np.abs(xs - cx) < rx
        top[inside] = np.minimum(top[inside], cy - ry * np.sqrt(1 - ((xs[inside] - cx) / rx) ** 2))
    return top


def cumulus(seed, w, h, peak=0.45, crown=1.0, puff=(0.28, 0.55)):
    """A heap of lobes on a flat base, as a cumulus stands: a dome highest at peak, small puffs of every size crowning its edge, a
    few broad ones low in the body. Higher lobes lie behind, so they are drawn first and the lower ones overlap them; inside the
    heap only each lobe's upper curve is drawn, and the lit sides stay paper."""
    rnd = np.random.default_rng(seed)
    pad, base = 5, h - 5
    px = pad + (w - 2 * pad) * peak
    tall = (base - pad) * crown

    def dome(x):
        t = (x - px) / ((px - pad) if x < px else (w - pad - px))
        return base - tall * (0.22 + 0.78 * max(0.0, 1 - abs(t) ** 1.7) ** 0.85)

    lobes = []
    #--- The crown: puffs along the dome, each touching it from inside, sized by how tall the heap is there.
    x, end = pad + w * 0.08, w - pad - w * 0.08
    while x < end:
        local = base - dome(x)
        r = local * rnd.uniform(*puff)
        rx = min(r * rnd.uniform(1.0, 1.35), (x - pad) * 0.7, (w - pad - x) * 0.7)
        if rx > 3:
            lobes.append((x, dome(x) + r * 0.95, rx, r))
        x += max(w * 0.05, rx * rnd.uniform(1.0, 1.5))
    #--- The body: broad, low, overlapping, reaching the base all the way along.
    x = pad
    while x < w - pad:
        local = base - dome(x)
        r = local * rnd.uniform(0.6, 0.75)
        rx = min(r * rnd.uniform(1.2, 1.6), x - pad + r * 0.3, w - pad - x + r * 0.3)
        if rx > 3:
            lobes.append((np.clip(x, pad + rx, w - pad - rx), base + r * 0.12, rx, r))
        x += max(6.0, rx * rnd.uniform(1.1, 1.4))
    lobes = [(cx, max(cy, pad + ry), rx, ry) for cx, cy, rx, ry in lobes]
    lobes.sort(key=lambda l: l[1])

    xs = np.arange(min(c - rx for c, _, rx, _ in lobes) + 1, max(c + rx for c, _, rx, _ in lobes) - 1, 4.0)
    top = np.minimum(top_of(lobes, xs), base)
    xs, top = xs[top < base - 1], top[top < base - 1]
    #--- Points all along the base too, or the curve through them sags off the sheet between its two corners.
    sky = [r1([x, y]) for x, y in zip(xs, top)] + [r1([x, base]) for x in np.linspace(xs[-1], xs[0], max(3, int(len(xs) / 2)))]
    ops = [{'Op': 'fill', 'Points': sky}]
    for cx, cy, rx, ry in lobes:
        shape = lobe(cx, cy, rx, ry, base)
        ops.append({'Op': 'fill', 'Points': shape})
        #--- Lo under zero leaves the lit half bare: tone only past the middle, toward the lower right.
        ops.append({'Op': 'hatch', 'Region': shape, 'Angle': 14, 'Lo': -0.22, 'Hi': 0.34, 'Rim': 0.12, 'Passes': 2, 'Spacing': 2.6, 'Width': 0.6})
        ops.append({'Op': 'outline', 'Points': arc(cx, cy, rx, ry, rnd), 'Width': 0.9, 'Weight': 0.8, 'Retrace': 0.1})
    #--- The underside: shade cast up from the flat base, kept inside the heap.
    edge = [r1([x, base - 1]) for x in xs[::3]]
    band = np.maximum(top[::3] + 4, base - h * 0.22)
    region = edge + [r1([x, y]) for x, y in zip(xs[::3][::-1], band[::-1])]
    ops.append({'Op': 'shadow', 'Points': region, 'Edge': edge, 'Reach': round(h * 0.22, 1), 'Hi': 0.42, 'Sharp': False})
    ops.append({'Op': 'outline', 'Points': sky, 'Closed': True, 'Width': 1.4, 'Retrace': 0.2})
    return {'Size': [w, h], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


DRAWINGS = [
    ('BP369CLOUDA', 'A big cumulus, crown west of middle: Layer0_0.', lambda: cumulus(3691, 480, 160, 0.38)),
    ('BP370CLOUDB', 'A cumulus as wide but lower, crown east: Layer0_0.', lambda: cumulus(3701, 440, 125, 0.64)),
    ('BP371CLOUDC', 'A small cumulus: Layer0_0.', lambda: cumulus(3711, 180, 70, 0.45)),
    ('BP372CLOUDD', 'A long low bank over the sierra, flattened: Layer0_0.', lambda: cumulus(3721, 760, 60, 0.55, 0.8, (0.5, 0.85))),
    ('BP373CLOUDE', 'A tall cumulus, crown east: Layer0_1.', lambda: cumulus(3731, 470, 170, 0.58)),
    ('BP374CLOUDF', 'A short low bank: Layer0_1.', lambda: cumulus(3741, 560, 56, 0.4, 0.8, (0.5, 0.85))),
    ('BP375CLOUDG', 'A middling cumulus, crown in the middle: Layer0_1.', lambda: cumulus(3751, 420, 130, 0.5)),
]


def build(only=()):
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append({'Name': name, 'Note': note})
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
