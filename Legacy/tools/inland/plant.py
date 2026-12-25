"""Scatters Fabio's drawings through L3 in three layers: behind in the dunes, on the line like Palm01, and in front.

Seeded, so a rerun gives the same chapter. Writes L3.json in place; run it once on a file without them.
"""
import json, os, random, sys
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floats

LEVEL = 'C:/Users/Fabio/source/repos/pmguanabo2x4/PMGuanabo2x4/Content/Levels/L3.json'
IMAGES = 'C:/Users/Fabio/source/repos/pmguanabo2x4/PMGuanabo2x4/Content/Images/'
END = 34300

KIND = {'Palm02': 'palm', 'Palm03': 'palm', 'Palm04': 'palm', 'Palm05': 'palm', 'Palm06': 'palm',
        'Tree01': 'tree', 'Stump01': 'stump', 'Chip01': 'chip', 'Dorado01': 'dorado'}

# Gameplay and set pieces the middle layer keeps clear of, as world x spans.
BUSY = [(-300, 300), (650, 1350), (2900, 3150), (3500, 3750), (3980, 4200), (4900, 5450), (7050, 7800), (9150, 9550),
        (9500, 10200), (10780, 11050), (12050, 12700), (14050, 14400), (17600, 18250), (18850, 20480),
        (20400, 21050), (21200, 22450), (23100, 24000), (24000, 24800), (25900, 26450), (33900, 34500)]
# The front layer stays off the puzzles and the fight.
FRONT_BUSY = [(2900, 5500), (7000, 7800), (9100, 9600), (20300, 22500)]


def load_sizes():
    sizes = {}
    for name in KIND:
        im = Image.open(pictures.path(name))
        a = im.getchannel('A')
        w, h = im.size
        #--- Where it meets the ground: the middle of the inked columns in its lowest rows.
        band = a.crop((0, int(h * 0.94), w, h)).point(lambda v: 255 if v > 100 else 0)
        cols = [x for x in range(w) if band.crop((x, 0, x + 1, band.height)).getbbox()]
        sizes[name] = (w, h, (min(cols) + max(cols)) / 2 if cols and KIND[name] in ('palm', 'tree') else w / 2)
    return sizes


def segments(level):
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
                segs.append((ax, ay, bx, by, o['Id']))
    return segs


def ground(segs, x):
    best = None
    for ax, ay, bx, by, owner in segs:
        if ax <= x <= bx:
            y = ay + (by - ay) * (x - ax) / (bx - ax)
            if best is None or y < best[0]:
                best = (y, owner)
    return best


def near_ground(segs, x):
    for step in range(0, 800, 40):
        for at in (x - step, x + step):
            g = ground(segs, at)
            if g:
                return g[0]
    return 640.0


def busy(x, spans, pad=0):
    return any(a - pad <= x <= b + pad for a, b in spans)


class Picker:
    """No picture twice running, and never the same picture the same way round within the last few."""
    def __init__(self, rnd, weights):
        self.rnd, self.weights, self.recent = rnd, weights, []

    def pick(self, allowed):
        while True:
            names = [n for n in self.weights if n in allowed]
            name = self.rnd.choices(names, [self.weights[n] for n in names])[0]
            flip = self.rnd.random() < 0.5
            if self.recent and self.recent[-1][0] == name:
                continue
            if (name, flip) in self.recent[-4:]:
                flip = not flip
            self.recent.append((name, flip))
            return name, flip


def entry(kind, layer, n, x, y, name, scale, extra):
    return (f'    {{ "kind": "still", "Id": "{kind} {layer} {n:02d}", "Position": [ {round(x)}, {round(y)} ], "TextureName": "{name}", '
            f'"Scale": {scale:g}, "Intent": "Still"{extra} }},')


def main():
    rnd = random.Random(411)
    sizes = load_sizes()
    src = open(LEVEL, encoding='utf-8').read()
    assert 'Palm02' not in src, 'already planted'
    level = json.loads(src)
    segs = segments(level)
    #--- The same check floats.py reports with: no foot may show above the ground in any view it is seen in.
    seen_ground, seen_sizes = floats.Ground(level), floats.sizes()
    weights = {'Palm02': 13, 'Palm03': 11, 'Palm04': 13, 'Palm05': 13, 'Palm06': 12, 'Tree01': 12, 'Stump01': 10, 'Chip01': 6, 'Dorado01': 7}
    counts = {}

    def number(kind, layer):
        counts[(kind, layer)] = counts.get((kind, layer), 0) + 1
        return counts[(kind, layer)]

    #--- Behind: in the dunes, never above their skyline (y 560 at the dune layer's rate).
    behind, picker = [], Picker(rnd, weights)
    x = -150
    while x < END:
        allowed = set(weights) - ({'Dorado01'} if x < 20400 else set())
        name, flip = picker.pick(allowed)
        w, h, _ = sizes[name]
        d = round(rnd.uniform(0.6, 0.92), 2)
        s = round(rnd.uniform(0.55, 0.85) * d, 2)
        #--- Just under his line where it is, at the height the view will have there (it keeps the ground mid-screen above y 384).
        g = near_ground(segs, x)
        view = min(0.0, g - 384)
        base = g - (1 - d) * view + rnd.uniform(8, 40)
        rise, _ = floats.worst_rise(seen_ground, seen_sizes[name], round(x - w * s / 2), round(base - h * s), s, d, flip)
        if rise > 0.3 * h * s:
            #--- It would have to sink too far to hide its foot over the dips it slides past: somewhere else.
            picker.recent.pop()
            x += 200
            continue
        base += max(0.0, rise + 6)
        fade = round((1 - d) * 0.3, 3)
        extra = f', "Depth": {d:g}, "Fade": {fade:g}' + (', "FlipX": true' if flip else '')
        behind.append(entry(KIND[name], 'behind', number(KIND[name], 'behind'), x - w * s / 2, base - h * s, name, s, extra))
        x += rnd.uniform(600, 1100) if 26400 < x < 29700 else rnd.uniform(900, 1800)

    #--- Middle: planted on the line he walks, like Palm01, just behind the ground that covers its foot.
    middle, picker = {}, Picker(rnd, {k: v for k, v in weights.items()})
    x = 300
    while x < END:
        gap = rnd.uniform(900, 1600) if 26400 < x < 29700 else rnd.uniform(1800, 3200)
        g = ground(segs, x)
        if g is None or busy(x, BUSY, 150):
            x += 120
            continue
        y, owner = g
        left, right = ground(segs, x - 60), ground(segs, x + 60)
        if left is None or right is None or abs(left[0] - y) > 18 or abs(right[0] - y) > 18:
            x += 90
            continue
        allowed = set(weights) - ({'Dorado01'} if x < 20400 else set())
        name, flip = picker.pick(allowed)
        w, h, foot = sizes[name]
        kind = KIND[name]
        s = round(rnd.uniform(0.8, 1.0) if kind in ('palm', 'tree') else rnd.uniform(0.75, 1.0), 2)
        foot = (w - foot) if flip else foot
        sink = 14 if kind in ('palm', 'tree') else 8
        rise, _ = floats.worst_rise(seen_ground, seen_sizes[name], round(x - foot * s), round(y + sink - h * s), s, 1.0, flip)
        if rise > 2:
            #--- Its foot would hang over a step or an edge.
            picker.recent.pop()
            x += 90
            continue
        line = entry(kind, 'middle', number(kind, 'middle'), x - foot * s, y + sink - h * s, name, s,
                     ', "Passable": true' + (', "FlipX": true' if flip else ''))
        middle.setdefault(owner, []).append(line)
        x += gap

    #--- Front: the single tall palms only (the double palm's second crown lands on his line), sparse, off the puzzles and the fight, rooted well below the view so the crown rides over his head.
    front, picker = [], Picker(rnd, {'Palm02': 3, 'Palm05': 3})
    x = 1500
    while x < END:
        if busy(x, FRONT_BUSY, 300):
            x += 400
            continue
        name, flip = picker.pick(set(picker.weights))
        w, h, _ = sizes[name]
        d = round(rnd.uniform(1.15, 1.3), 2)
        #--- Crown top a head or more above his line on screen, foot below the bottom of the view, wherever the ground is.
        g = near_ground(segs, x)
        view = min(0.0, g - 384)
        s = round(rnd.uniform(1.05, 1.3), 2)
        #--- Both tall palms carry their crown in the top 45% of the picture; its lower edge goes 160+ above his line.
        top = g + (d - 1) * view - 0.45 * h * s - rnd.uniform(160, 220)
        s = round(max(s, (800 + d * view - top) / h), 2)
        base = top + h * s
        rise, _ = floats.worst_rise(seen_ground, seen_sizes[name], round(x - w * s / 2), round(base - h * s), s, d, flip)
        if rise > 0:
            picker.recent.pop()
            x += 400
            continue
        extra = f', "Depth": {d:g}' + (', "FlipX": true' if flip else '')
        front.append(entry(KIND[name], 'front', number(KIND[name], 'front'), x - w * s / 2, base - h * s, name, s, extra))
        x += rnd.uniform(4000, 6500)

    for owner, lines in middle.items():
        anchor = f'"Id": "{owner}"'
        i = src.index(anchor)
        i = src.rindex('\n', 0, i) + 1
        src = src[:i] + '\n'.join(lines) + '\n' + src[i:]
    anchor = '"Id": "palm coconut"'
    i = src.rindex('\n', 0, src.index(anchor)) + 1
    src = src[:i] + '\n'.join(behind + front) + '\n' + src[i:]
    open(LEVEL, 'w', encoding='utf-8', newline='\n').write(src)
    json.loads(src)
    print('behind', len(behind), 'middle', sum(len(v) for v in middle.values()), 'front', len(front))
    print({k: v for k, v in sorted(counts.items())})


main()
