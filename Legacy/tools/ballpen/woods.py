"""The trees of the old photographed folders (0001BG/0001 and 0002) redrawn in pen (Fabio, 2026-11-10): the same trees where the
photographs had them, at their size, each on cards the colours of the photograph. backdrop_0001.py and backdrop_0002.py compose them.

tree() turns a spec into [(paper, ops)], back to front; firs is an op (rows of small firs under a skyline, for misted ranks of pines),
spires a skyline of pointed tops for a Wave.
"""
import numpy as np

import motifs as M
from landscape import r1


def firs(sheet, line, size=10.0, depth=200.0, lo=0.15, hi=0.8, density=1.0, width=0.7):
    """Rows of small firs under a skyline, each a spike and its tiers of drooping boughs, fainter the deeper under the mist they stand."""
    r = sheet.rnd
    p = np.asarray(line, float)
    W, H = sheet.w, sheet.h
    xs = np.arange(W, dtype=np.float32)
    sky = np.interp(xs, p[:, 0], p[:, 1]).astype(np.float32)
    m = (np.arange(H)[:, None] > sky[None, :] + 1).astype(np.float32)
    d = size * r.uniform(0.3, 0.7)
    while d < depth:
        w = lo + (hi - lo) * np.exp(-d / (depth * 0.5))
        x = r.uniform(-size, size)
        while x < W + size:
            s = size * r.uniform(0.7, 1.4)
            if r.random() < density:
                cx = x + r.normal(0, s * 0.15)
                tip = np.array([cx, float(np.interp(cx, xs, sky)) + d - s * r.uniform(0.6, 1.4)])
                sheet.pen([tip, tip + [r.normal(0, 0.4), s * 1.6]], width=width, weight=w, taper=(1, 3), clip=m, wobble=0.1)
                for k in range(1, 4):
                    y = tip[1] + s * 0.4 * k
                    for side in (-1, 1):
                        sheet.pen([[cx, y - s * 0.12], [cx + side * s * 0.28 * k, y + s * 0.22]], width=width, weight=w * 0.9, taper=(1, 2), clip=m, wobble=0.1)
            x += s * r.uniform(0.9, 1.5)
        d += size * r.uniform(0.6, 0.9) * (1 + d / depth)


def spires(rnd, size, var=0.4, rise=1.6, period=1366 * 4):
    """Pointed tops along a skyline, periodic: firs standing up out of a ridge, each with the notches of its tiers."""
    ws = []
    while sum(ws) < period:
        ws.append(size * rnd.uniform(1 - var, 1 + var))
    ws = np.asarray(ws) * period / sum(ws)
    starts = np.concatenate([[0], np.cumsum(ws)[:-1]])
    hs = ws * rise * rnd.uniform(0.3, 1.2, len(ws)) ** 1.5

    def f(x):
        i = np.clip(np.searchsorted(starts, x, side='right') - 1, 0, len(ws) - 1)
        u = np.clip((x - starts[i]) / ws[i], 0, 1)
        v = 1 - np.abs(2 * u - 1)
        notch = 1 - 0.1 * np.mod(v * 5, 1)
        return -hs[i] * v ** 1.7 * notch
    return f


def ring(rnd, cx, cy, rx, ry, n=13, jag=(0.88, 1.1)):
    return [r1([cx + rx * np.cos(a) * rnd.uniform(*jag), cy + ry * np.sin(a) * rnd.uniform(*jag)]) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]]


def spray(rnd, c, n, length, lo=0.06, hi=0.7, up=False):
    """Small pointed leaves round a point, each shaded along its midrib, as his leaves are."""
    ops = []
    for k in range(n):
        a = rnd.uniform(-np.pi, 0.2) if up else rnd.uniform(-np.pi, np.pi)
        d = np.array([np.cos(a), np.sin(a) * 0.75])
        d = d / np.hypot(*d)
        nn = np.array([-d[1], d[0]])
        L = length * rnd.uniform(0.7, 1.2)
        tip = c + d * L
        ops.append({'Op': 'form', 'Points': [r1(c), r1(c + d * L * 0.5 + nn * L * 0.22), r1(tip), r1(c + d * L * 0.5 - nn * L * 0.22)],
                    'Along': [r1(c), r1(tip)], 'Lo': lo, 'Hi': hi, 'Passes': 1, 'Width': 0.9})
    return ops


def lumps_in(rnd, x, top, bottom, w, profile, size, lean=0.0, sparse=0.5):
    """Lumps filling a crown's outline, row under row: (cx, cy, rx, ry, edge) with edge true on the outline."""
    H = bottom - top
    out = []
    #--- Packed at random, big and small, none closer than most of its size to another, so no rows show.
    for _ in range(int(40 * w * H / size ** 2)):
        t = rnd.uniform(0.02, 0.98)
        hw = w / 2 * profile(t)
        y = top + t * H
        cx0 = x + lean * (bottom - y)
        cx = cx0 + rnd.uniform(-1, 1) * hw
        s = size * rnd.uniform(0.55, 1.25)
        ry = s * rnd.uniform(0.6, 0.8)
        if abs(cx - cx0) + s * 0.55 > hw + s * 0.25 or y - ry * 0.6 < top or y + ry * 0.4 > bottom:
            continue
        if any(np.hypot(cx - a, (y - b) * 1.25) < (s + c) * sparse for a, b, c, _, _ in out):
            continue
        edge = hw - abs(cx - cx0) < s * 0.9 or t < 0.12
        out.append((cx, y, s, ry, edge))
    return out


PROFILES = {
    'round': lambda t: max(0.18, np.sin(np.pi * min(1.0, t * 0.92 + 0.04)) ** 0.7),
    'oval': lambda t: max(0.2, np.sin(np.pi * min(1.0, t * 0.95 + 0.03)) ** 0.85),
    'cone': lambda t: max(0.12, min(1.0, (t + 0.06) ** 0.85) * (1 - max(0.0, t - 0.86) * 3)),
    'column': lambda t: max(0.25, np.sin(np.pi * min(1.0, t * 0.9 + 0.06)) ** 0.4),
    'tiered': lambda t: max(0.15, 0.72 * np.sqrt(max(0.0, 1 - ((t - 0.24) / 0.26) ** 2)), np.sqrt(max(0.0, 1 - ((t - 0.66) / 0.36) ** 2))),
    'wide': lambda t: max(0.2, np.sin(np.pi * min(1.0, t * 0.85 + 0.15)) ** 0.5),
}


def crown(rnd, lumps, lo, hi, leaves, leaf, holes=0):
    """A broad-leaved crown: lumps each shaded on its own, dark at its foot, leaves breaking the outline; holes are sky through it."""
    ops = []
    for cx, cy, rx, ry, edge in sorted(lumps, key=lambda l: l[1]):
        ops.append({'Op': 'form', 'Points': ring(rnd, cx, cy, rx, ry, 16, (0.8, 1.16)), 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Width': 1.1 if edge else 0.6, 'Fine': True})
        ops.append({'Op': 'scribble', 'Region': [r1([cx - rx * 0.7, cy + ry * 0.5]), r1([cx + rx * 0.8, cy + ry * 0.45]), r1([cx + rx * 0.5, cy + ry * 0.92]), r1([cx - rx * 0.4, cy + ry * 0.95])], 'Density': 0.5})
        if edge and leaves:
            for k in range(leaves):
                a = rnd.uniform(-np.pi, np.pi)
                ops += spray(rnd, np.array([cx + rx * np.cos(a) * 0.95, cy + ry * np.sin(a) * 0.95]), 2, leaf, 0.08, 0.75)
    inner = [l for l in lumps if not l[4]]
    for k in range(min(holes, len(inner))):
        cx, cy, rx, ry, _ = inner[int(rnd.integers(len(inner)))]
        hx, hy = cx + rx * rnd.uniform(-0.6, 0.6), cy + ry * rnd.uniform(0.3, 0.8)
        ops.append({'Op': 'fill', 'Points': ring(rnd, hx, hy, rx * rnd.uniform(0.08, 0.16), ry * rnd.uniform(0.1, 0.2), 9, (0.6, 1.3)), 'Cut': True})
    return ops


def limb(rnd, ops, p, angle, length, width, depth, ribs, style='rib', twig=1.3):
    """A bare limb forking up into thinner ones, the ribs of the conduit down the thick ones, the twigs fine lines."""
    a = np.radians(angle)
    q = p + length * np.array([np.cos(a), -np.sin(a)])
    mid = (p + q) / 2 + rnd.uniform(-0.1, 0.1, 2) * length
    if width > 3.5:
        ops.append({'Op': 'tube', 'Spine': [r1(p), r1(mid), r1(q)], 'Width': [round(width, 1), round(width * 0.72, 1)], 'Ribs': ribs, 'Style': style, 'Hi': 0.8})
    else:
        ops.append({'Op': 'outline', 'Points': [r1(p), r1(mid), r1(q)], 'Width': max(0.7, round(width * 0.5, 1)), 'Weight': 1.0, 'Retrace': 0})
    if depth == 0 or width < twig:
        return
    k = 2 if rnd.random() < 0.75 else 3
    for j in range(k):
        spread = (j - (k - 1) / 2) * rnd.uniform(26, 44) + rnd.uniform(-8, 8)
        limb(rnd, ops, q, angle + spread, length * rnd.uniform(0.6, 0.8), width * 0.62, depth - 1, ribs, style, twig)


def trunk(rnd, x, base, up, w0, w1, lean=0.0, bands=(), plate=None, ribs=0.5, hi=0.75):
    """The trunk from its foot up into the crown, a groove-shaded pipe; a collar or a riveted plate on some, the machine grown in."""
    mid = [x + lean * 0.5 + rnd.normal(0, w0 * 0.15), (base + up) / 2]
    op = {'Op': 'tube', 'Spine': [r1([x, base + 6]), r1(mid), r1([x + lean, up])], 'Width': [round(w0, 1), round(w1, 1)], 'Style': 'groove', 'Ribs': ribs, 'Hi': hi}
    if bands:
        op['Bands'] = list(bands)
    if plate:
        op['Plate'] = list(plate)
    return [op, {'Op': 'scribble', 'Region': [r1([x - w0 * 1.3, base - 6]), r1([x + w0 * 1.6, base - 6]), r1([x + w0 * 2.0, base + 3]), r1([x - w0 * 1.6, base + 3])], 'Density': 0.8}]


def tree(rnd, s):
    """One tree from its spec: kind, x (the trunk's foot), base, top, w (crown width), cb (the crown's bottom), paper, bark and the rest."""
    kind = s['kind']
    x, base, top, w = s['x'], s['base'], s['top'], s['w']
    cb = s.get('cb', top + (base - top) * 0.7)
    bark, paper = s.get('bark', 'bark'), s.get('paper', 'leaf')
    lean = s.get('lean', 0.0)
    w0 = s.get('trunk', max(8.0, w * 0.04))
    lo, hi = s.get('lo', 0.1), s.get('hi', 0.8)
    wood, leaves, extra = [], [], []
    if kind in ('broad', 'cone', 'multi', 'flower'):
        profile = PROFILES[s.get('profile', 'cone' if kind == 'cone' else 'round')]
        cx = x + lean * (base - top) * 0.5
        stems = s.get('stems', 4 if kind == 'multi' else 1)
        up = cb - (cb - top) * 0.35
        for i in range(stems):
            dx = (i - (stems - 1) / 2) * w0 * 1.6 if stems > 1 else 0
            spread = (i - (stems - 1) / 2) * w * 0.12 if stems > 1 else 0
            wood += trunk(rnd, x + dx * 0.3, base, up, w0 * (0.7 if stems > 1 else 1), w0 * 0.45, cx - x + spread, s.get('bands', ()) if i == 0 else (), s.get('plate') if i == 0 else None)
        for k in range(s.get('limbs', 4)):
            a = 90 + (k - (s.get('limbs', 4) - 1) / 2) * 16 + rnd.uniform(-6, 6)
            p = np.array([cx, cb - (cb - top) * rnd.uniform(0.05, 0.2)])
            limb(rnd, wood, p, a, (cb - top) * rnd.uniform(0.2, 0.3), w0 * 0.55, 1 if s.get('sparse', 0.5) > 0.6 else 0, 0.3, 'groove')
        lumps = lumps_in(rnd, cx, top, cb, w, profile, s.get('size', w * 0.1), s.get('crown_lean', 0.0), s.get('sparse', 0.5))
        leaves = crown(rnd, lumps, lo, hi, s.get('leaves', 3), s.get('leaf', max(10.0, w * 0.035)), s.get('holes', 3))
        if kind == 'flower':
            #--- Panicles on the outer lumps: a few small heads crowded together and pointing up.
            for cx2, cy2, rx, ry, edge in lumps:
                if rnd.random() < (0.75 if edge else 0.3):
                    fx, fy = cx2 + rx * rnd.uniform(-0.5, 0.4), cy2 - ry * rnd.uniform(0.0, 0.5)
                    for k in range(int(rnd.integers(5, 9))):
                        u = k / 8
                        extra.append(('papel', {'Op': 'form', 'Points': ring(rnd, fx + rnd.normal(0, rx * 0.1), fy - u * ry * 1.4, rx * 0.26 * (1 - u * 0.6), ry * 0.26 * (1 - u * 0.4), 9, (0.7, 1.2)), 'Lo': 0.0, 'Hi': 0.45, 'Passes': 1, 'Width': 0.7}))
        if s.get('glint'):
            #--- A second card over the lit side: the orange of the turning leaves, or a lighter green.
            for cx2, cy2, rx, ry, edge in lumps:
                lit = (cx2 - cx) / w + (cy2 - top) / (cb - top) < 0.55
                if lit and rnd.random() < s.get('glint_share', 0.5):
                    extra.append((s['glint'], {'Op': 'form', 'Points': ring(rnd, cx2 - rx * 0.1, cy2 - ry * 0.2, rx * 0.85, ry * 0.6, 14, (0.6, 1.2)), 'Lo': 0.05, 'Hi': 0.65, 'Passes': 2, 'Width': 0.8, 'Fine': True}))
                    for k in range(2):
                        a = rnd.uniform(-np.pi, 0)
                        extra += [(s['glint'], o) for o in spray(rnd, np.array([cx2 + rx * 0.8 * np.cos(a), cy2 - ry * 0.2 + ry * 0.55 * np.sin(a)]), 2, max(10.0, w * 0.035), 0.05, 0.6)]
    elif kind == 'bare':
        fork = s.get('fork', base - (base - top) * 0.4)
        wood += trunk(rnd, x, base, fork, w0, w0 * 0.75, lean, s.get('bands', ()), s.get('plate'))
        n = s.get('limbs', 4)
        for k in range(n):
            a = 90 + (k - (n - 1) / 2) * s.get('spread', 30) + rnd.uniform(-8, 8)
            limb(rnd, wood, np.array([x + lean, fork]), a, (fork - top) * rnd.uniform(0.38, 0.5), w0 * 0.6, s.get('depth', 4), s.get('ribs', 0.25), 'rib', 1.0)
        paper = None
    elif kind == 'snag':
        fork = s.get('fork', base - (base - top) * 0.45)
        wood += trunk(rnd, x, base, fork, w0, w0 * 0.8, lean, s.get('bands', ()), s.get('plate'), ribs=0.4, hi=0.7)
        for ang, f in s.get('arms', ((130, 0.55), (52, 0.5), (95, 0.35))):
            a = np.radians(ang)
            L = (fork - top) * f * 1.6
            p0 = np.array([x + lean, fork])
            p1 = p0 + L * 0.5 * np.array([np.cos(a), -np.sin(a)]) + [rnd.uniform(-L * 0.12, L * 0.12), 0]
            p2 = p1 + L * 0.5 * np.array([np.cos(np.radians(90 + (ang - 90) * 0.3)), -np.sin(np.radians(90 + (ang - 90) * 0.3))])
            wood.append({'Op': 'tube', 'Spine': [r1(p0), r1(p1), r1(p2)], 'Width': [round(w0 * 0.75, 1), round(w0 * 0.35, 1)], 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.7, 'Cap2': 'fray'})
            for j in range(2):
                limb(rnd, wood, p1 + (p2 - p1) * rnd.uniform(0.3, 0.8), ang + rnd.uniform(-50, 50), L * 0.22, w0 * 0.12, 1, 0, 'rib', 1.0)
        paper = None
    elif kind == 'pine':
        crown_top = top + (base - top) * 0.02
        wood += trunk(rnd, x, base, crown_top + (base - top) * 0.08, w0, w0 * 0.35, lean)
        tufts = []
        spots = [(0.05, 0.0, 0.35)] + [(rnd.uniform(0.1, 0.5), side * rnd.uniform(0.12, 0.42), rnd.uniform(0.35, 0.6)) for side in (-1, 1) for _ in range(5)]
        for (fy, fx, f) in s.get('tufts', spots):
            ty = top + (base - top) * fy
            tx = x + lean * (1 - fy) + w * fx
            p0 = np.array([x + lean * (1 - fy), ty + (base - top) * 0.04])
            wood.append({'Op': 'tube', 'Spine': [r1(p0), r1((p0 + [tx, ty]) / 2 + [0, -4]), r1([tx, ty])], 'Width': [round(w0 * 0.35, 1), round(w0 * 0.15, 1)], 'Ribs': 0})
            for k in range(4):
                tufts.append((tx + w * f * rnd.uniform(-0.3, 0.3), ty - rnd.uniform(0, 14), w * f * rnd.uniform(0.2, 0.32), w * f * rnd.uniform(0.09, 0.15), True))
        leaves = crown(rnd, tufts, lo, hi, 2, s.get('leaf', 12.0), 0)
    cards = [(bark, wood)]
    if paper and leaves:
        cards.append((paper, leaves))
    for p in dict.fromkeys(p for p, _ in extra):
        cards.append((p, [o for q, o in extra if q == p]))
    return cards


def larch(rnd, x, base, h, lean=0.0, lo=0.3, hi=0.95):
    """A larch far up the slope: a tall bare stem, tiers of thin drooping boughs with dark tufts of needles hanging off them."""
    top = base - h
    ops = [{'Op': 'tube', 'Spine': [r1([x, base]), r1([x + lean * 0.4 + rnd.normal(0, 2), base - h * 0.5]), r1([x + lean, top])], 'Width': [max(2.5, h * 0.014), 1.2], 'Ribs': 0, 'Contour': 0.9}]
    y = top + h * rnd.uniform(0.02, 0.06)
    while y < base - h * rnd.uniform(0.35, 0.55):
        t = (y - top) / h
        sx = x + lean * (1 - t)
        for side in (-1, 1):
            if rnd.random() < 0.75:
                L = h * (0.04 + 0.16 * t) * rnd.uniform(0.6, 1.2)
                droop = L * rnd.uniform(0.15, 0.45)
                mid = np.array([sx + side * L * 0.5, y + droop * 0.2])
                end = np.array([sx + side * L, y + droop])
                ops.append({'Op': 'outline', 'Points': [r1([sx, y]), r1(mid), r1(end)], 'Width': 0.8, 'Weight': 1.0, 'Retrace': 0})
                #--- The needles hang off the bough in a scribbled fringe, thicker out along it and ragged at its foot.
                d = max(3.0, L * rnd.uniform(0.12, 0.2))
                ops.append({'Op': 'scribble', 'Region': [r1([sx + side * L * 0.15, y]), r1(mid + [0, -1]), r1(end + [side * 2, -1]), r1(end + [0, d * 1.3]),
                                                         r1(mid + [0, d]), r1([sx + side * L * 0.15, y + d * 0.5])], 'Density': rnd.uniform(1.5, 2.5)})
                for k in range(int(L / 7)):
                    q = np.array([sx, y]) + (end - [sx, y]) * rnd.uniform(0.2, 1.0)
                    ops.append({'Op': 'outline', 'Points': [r1(q), r1(q + [side * rnd.uniform(0, 2), d * rnd.uniform(1.2, 2.2)])], 'Width': 0.6, 'Weight': 0.8, 'Retrace': 0})
        y += h * rnd.uniform(0.03, 0.06)
    return ops


def spire(rnd, x, base, h, w):
    """A fir's outline: the leader, then tier under tier of boughs drooping out to ragged tips, each side its own."""
    top = base - h
    n = max(5, int(h / (w * 0.2)))
    sides = []
    for side in (1, -1):
        pts = []
        lag = rnd.uniform(0, 0.6)
        for k in range(1, n + 1):
            t = float(np.clip((k - lag * (side < 0)) / n + rnd.normal(0, 0.012), 0.02, 1.0))
            y = top + h * 0.94 * t
            hw = w / 2 * t ** 0.8 * rnd.uniform(0.6, 1.2)
            pts += [r1([x + side * hw * rnd.uniform(0.35, 0.6), y - h * 0.5 / n]), r1([x + side * hw, y + h * rnd.uniform(0.0, 0.4) / n])]
        sides.append(pts)
    return [r1([x, top - h * 0.02])] + sides[0] + [r1([x + w * 0.08, base]), r1([x - w * 0.08, base])] + sides[1][::-1]


def spruce(rnd, x, base, h, w, lo=0.3, hi=0.95, contour=True):
    """A fir: its spire filled and hatched; with no contour it is one far off in the fog, tone only."""
    pts = spire(rnd, x, base, h, w)
    if contour:
        return [{'Op': 'form', 'Points': pts, 'Lo': lo, 'Hi': hi, 'Passes': 3, 'Width': 0.9, 'Sharp': True, 'Fine': True}]
    return [{'Op': 'fill', 'Points': pts}, {'Op': 'hatch', 'Region': pts, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Spacing': 2.2, 'Width': 0.6}]


def shrub(rnd, x, y, w, h, lo=0.15, hi=0.8):
    """A leafy bush standing on y: a low wide crown of small lumps, leaves breaking its edge, dark at its foot."""
    lumps = lumps_in(rnd, x, y - h, y + h * 0.1, w, PROFILES['wide'], w * 0.2)
    ops = [{'Op': 'scribble', 'Region': [r1([x - w * 0.45, y - h * 0.2]), r1([x + w * 0.45, y - h * 0.2]), r1([x + w * 0.5, y + 3]), r1([x - w * 0.5, y + 3])], 'Density': 0.7}]
    return ops + crown(rnd, lumps, lo, hi, 2, max(6.0, w * 0.07), 0)
