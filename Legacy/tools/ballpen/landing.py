"""L3's first half in pen, over the photographs it was built on: the fallen log and its boulder (GRS23), the mossy rise and its block
(GRS05), the flat stones and the toadstool (GRS06), the red stone with its two mushrooms and the granite after it (GRS07).

Each keeps its photograph's silhouette, traced from the alpha, so the walk lines laid over the photographs stand as they are and the
level only changes TextureName. Every part is drawn where the photograph has it, on a card of its own colour; the cards are stacked.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/landing.py [Name ...] [--parts DIR]
    py tools/ballpen/build.py <Name ...> --register
--parts writes each photograph with its parts coloured over it, for checking a Region against the picture.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1

sys.setrecursionlimit(20000)
IMAGES = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../PMGuanabo2x4/Content/Images'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures


#--- The photograph's silhouette, and its outline traced as polygons.
def alpha(name):
    return np.asarray(Image.open(pictures.place(name + '.png')).convert('RGBA'))[..., 3] > 127


def loops(m):
    """Every boundary of a mask as a closed loop through the middles of its pixel edges; outer ones run with positive area."""
    h, w = m.shape
    P = np.pad(m, 1)
    inside = P[1:-1, 1:-1]
    starts, ends = [], []
    ys, xs = np.nonzero(inside & ~P[:-2, 1:-1])
    starts.append(np.column_stack([xs, ys])); ends.append(np.column_stack([xs + 1, ys]))
    ys, xs = np.nonzero(inside & ~P[1:-1, 2:])
    starts.append(np.column_stack([xs + 1, ys])); ends.append(np.column_stack([xs + 1, ys + 1]))
    ys, xs = np.nonzero(inside & ~P[2:, 1:-1])
    starts.append(np.column_stack([xs + 1, ys + 1])); ends.append(np.column_stack([xs, ys + 1]))
    ys, xs = np.nonzero(inside & ~P[1:-1, :-2])
    starts.append(np.column_stack([xs, ys + 1])); ends.append(np.column_stack([xs, ys]))
    S, E = np.vstack(starts), np.vstack(ends)
    key = lambda p: p[:, 1] * (w + 2) + p[:, 0]
    ks, ke = key(S), key(E)
    nxt = {}
    for i, k in enumerate(ks):
        nxt.setdefault(int(k), []).append(i)
    used = np.zeros(len(S), bool)
    out = []
    for i0 in range(len(S)):
        if used[i0]:
            continue
        loop, i = [], i0
        while not used[i]:
            used[i] = True
            loop.append((S[i] + E[i]) / 2)
            cands = [j for j in nxt.get(int(ke[i]), []) if not used[j]]
            if not cands:
                break
            i = cands[0]
        if len(loop) > 8:
            out.append(np.array(loop, float))
    return out


def simplify(p, eps):
    """Douglas-Peucker on a closed loop."""
    def dp(a):
        if len(a) < 3:
            return a
        d = a[-1] - a[0]
        L = np.hypot(*d)
        dist = np.abs(d[0] * (a[:, 1] - a[0, 1]) - d[1] * (a[:, 0] - a[0, 0])) / L if L > 1e-9 else np.hypot(*(a - a[0]).T)
        k = int(np.argmax(dist))
        if dist[k] <= eps:
            return np.vstack([a[0], a[-1]])
        return np.vstack([dp(a[:k + 1])[:-1], dp(a[k:])])
    k = int(np.argmax(np.hypot(*(p - p[0]).T)))
    return np.vstack([dp(p[:k + 1])[:-1], dp(np.vstack([p[k:], p[:1]]))[:-1]])


def area(p):
    return 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])


def dense(p, step=6.0, closed=True):
    """Points no further apart than step, so a curve laid through them keeps to a long straight edge instead of overshooting it."""
    q = np.vstack([p, p[:1]]) if closed else p
    out = []
    for a, b in zip(q[:-1], q[1:]):
        n = max(1, int(np.ceil(np.hypot(*(b - a)) / step)))
        out.append(a + (b - a) * (np.arange(n) / n)[:, None])
    out.append(q[-1:] if not closed else np.empty((0, 2)))
    return np.vstack(out)


def outer(m, eps=0.8, least=80):
    """The outer outlines of a mask's pieces, largest first."""
    ls = [l for l in loops(m) if area(l) > least]
    return [dense(simplify(l, eps)) for l in sorted(ls, key=lambda l: -area(l))]


def grow(m, px):
    if px < 1:
        return m
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * px + 1))
    return np.asarray(im) > 127


def shrink(m, px):
    return ~grow(~m, px)


def polymask(shape, poly):
    im = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(im) > 127


def claim(sil, parts):
    """Each pixel of the silhouette goes to the front-most part whose Region holds it; a part with no Region takes what is left."""
    owner = np.full(sil.shape, -1, int)
    for i, p in enumerate(parts):
        if 'Region' not in p:
            owner[sil] = i
    for i, p in enumerate(parts):
        if 'Region' in p:
            owner[polymask(sil.shape, p['Region']) & sil] = i
    return owner


def show(name, parts, owner, path):
    """The photograph with its parts tinted, each named at its middle."""
    im = Image.open(pictures.place(name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (120, 170, 220, 255))
    bg.alpha_composite(im)
    a = np.asarray(bg).astype(np.float32)
    rnd = np.random.default_rng(3)
    tints = rnd.uniform(40, 255, (len(parts), 3))
    for i in range(len(parts)):
        a[owner == i, :3] = a[owner == i, :3] * 0.45 + tints[i] * 0.55
    bg = Image.fromarray(a.astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(bg)
    for i, p in enumerate(parts):
        ys, xs = np.nonzero(owner == i)
        if len(xs):
            d.text((xs.mean(), ys.mean()), p['Name'], fill=(0, 0, 0, 255))
    bg.convert('RGB').save(path)


#--- What a part is drawn with, by its kind. Each returns ops in sheet pixels, for a mask and the polygon traced round it.
def runs_inside(m, pts, least=18):
    """The stretches of a path that lie inside a mask, as separate pieces."""
    h, w = m.shape
    xi, yi = np.clip(pts[:, 0].astype(int), 0, w - 1), np.clip(pts[:, 1].astype(int), 0, h - 1)
    on = m[yi, xi] & (pts[:, 0] >= 0) & (pts[:, 0] < w) & (pts[:, 1] >= 0) & (pts[:, 1] < h)
    e = np.diff(np.concatenate([[0], on.astype(np.int8), [0]]))
    out = []
    for a, b in zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]):
        if b - a >= least:
            out.append(pts[a:b])
    return out


def along_path(spine, step=1.0):
    p = np.asarray(spine, float)
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step)
    q = np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])
    d = np.gradient(q, axis=0)
    d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    return q, np.column_stack([-d[:, 1], d[:, 0]]), d


def thin(p, every=6):
    return [r1(q) for q in p[::every]] + [r1(p[-1])]


def wood(rnd, m, spine, width, lines=8, knots=2, hi=0.8, lo=0.1, splits=0):
    """Weathered wood: shaded round along its spine, grain running down it in broken lines, a knot or two, a split."""
    ops = [{'Op': 'hatch', 'Region': None, 'Along': spine, 'Lo': lo, 'Hi': hi}]
    q, n, d = along_path(spine)
    inner = shrink(m, 3)
    for k in range(lines):
        off = rnd.uniform(-0.42, 0.42) * width
        wav = off + np.cumsum(rnd.normal(0, 0.25, len(q)))
        wav = np.clip(wav, -0.48 * width, 0.48 * width)
        pts = q + n * wav[:, None]
        for piece in runs_inside(inner, pts, 30):
            a = int(rnd.uniform(0, len(piece) * 0.3))
            b = len(piece) - int(rnd.uniform(0, len(piece) * 0.3))
            if b - a > 24:
                ops.append({'Op': 'outline', 'Points': thin(piece[a:b]), 'Width': round(rnd.uniform(0.8, 1.2), 1), 'Weight': round(rnd.uniform(0.5, 0.9), 2)})
    for k in range(splits):
        off = rnd.uniform(-0.3, 0.3) * width
        pts = q + n * (off + np.cumsum(rnd.normal(0, 0.15, len(q))))[:, None]
        for piece in runs_inside(inner, pts, 40):
            a = int(rnd.uniform(0, len(piece) * 0.5))
            b = min(len(piece), a + int(rnd.uniform(60, 220)))
            if b - a > 30:
                ops.append({'Op': 'outline', 'Points': thin(piece[a:b]), 'Width': 1.7, 'Weight': 1.2})
                ops.append({'Op': 'outline', 'Points': thin(piece[a:b] + n[0] * 1.6), 'Width': 0.9, 'Weight': 0.8})
    for k in range(knots):
        i = int(rnd.uniform(0.15, 0.85) * len(q))
        c = q[i] + n[i] * rnd.uniform(-0.25, 0.25) * width
        if not inner[int(c[1]) % m.shape[0], int(c[0]) % m.shape[1]]:
            continue
        r = max(3.0, width * rnd.uniform(0.07, 0.13))
        t = np.linspace(0, 2 * np.pi, 9, endpoint=False)
        ring = c + d[i] * (np.cos(t) * r * 1.8)[:, None] + n[i] * (np.sin(t) * r)[:, None]
        ops.append({'Op': 'outline', 'Points': [r1(p) for p in ring], 'Closed': True, 'Width': 1.2})
        ops.append({'Op': 'scribble', 'Region': [r1(c + d[i] * r * 0.9 + n[i] * r * 0.5 * s) for s in (-1, 1)] + [r1(c - d[i] * r * 0.9 + n[i] * r * 0.5 * s) for s in (1, -1)], 'Density': 2.0})
    return ops


def stone(rnd, m, cracks=4, pits=10, hi=0.72, lo=0.06, angle=62, along=None):
    """A stone: tone from the light (round, down a spine, for a smooth one), cracks wandering across it, pits."""
    ops = [dict({'Op': 'hatch', 'Region': None, 'Lo': lo, 'Hi': hi, 'Angle': angle}, **({'Along': along} if along else {}))]
    inner = shrink(m, 4)
    ys, xs = np.nonzero(inner)
    if not len(xs):
        return ops
    for k in range(cracks):
        j = rnd.integers(len(xs))
        p, hd = [np.array([xs[j], ys[j]], float)], rnd.uniform(0, 2 * np.pi)
        for _ in range(int(rnd.uniform(12, 40))):
            hd += rnd.normal(0, 0.35)
            p.append(p[-1] + rnd.uniform(3, 6) * np.array([np.cos(hd), np.sin(hd) * 0.6]))
        for piece in runs_inside(inner, resample_path(np.array(p)), 10):
            ops.append({'Op': 'outline', 'Points': thin(piece, 4), 'Width': round(rnd.uniform(0.9, 1.4), 1)})
    for k in range(pits):
        j = rnd.integers(len(xs))
        ops.append({'Op': 'dot', 'At': [int(xs[j]), int(ys[j])], 'R': round(rnd.uniform(0.9, 2.2), 1)})
    return ops


def resample_path(p, step=1.0):
    q, _, _ = along_path(p, step)
    return q


def moss(rnd, m, top, hi=0.8, lo=0.18, crest=0):
    """A mossy rise: tone in short strokes, a dark band of earth under its crest, darker clumps worked in scribble, grass along it."""
    ops = [{'Op': 'hatch', 'Region': None, 'Lo': lo, 'Hi': hi, 'Spacing': 2.6, 'Length': [6, 16]}]
    if crest:
        band = m & ~np.vstack([np.zeros((crest, m.shape[1]), bool), m[:-crest]])
        for poly in outer(band, least=40):
            ops.append({'Op': 'hatch', 'Region': [r1(q) for q in poly], 'Lo': 0.55, 'Hi': 1.0, 'Angle': 20, 'Length': [8, 20]})
    inner = shrink(m, 6)
    ys, xs = np.nonzero(inner)
    for k in range(int(len(xs) / 9000) + 2 if len(xs) else 0):
        j = rnd.integers(len(xs))
        c = np.array([xs[j], ys[j]], float)
        t = np.sort(rnd.uniform(0, 2 * np.pi, 7))
        rr = rnd.uniform(8, 22)
        ops.append({'Op': 'scribble', 'Region': [r1(c + [np.cos(a) * rr * rnd.uniform(0.6, 1.2) * 1.8, np.sin(a) * rr * rnd.uniform(0.6, 1.2)]) for a in t], 'Density': 0.9})
    ops.append({'Op': 'grass', 'Line': top, 'Spacing': [14, 40], 'Height': [6, 18], 'Clump': [3, 7]})
    return ops


def mushroom_cap(rnd, m, p):
    """A cap: shaded round across its breadth, strokes curving over it, a few specks."""
    ops = [{'Op': 'hatch', 'Region': None, 'Along': p['Along'], 'Lo': p.get('Lo', 0.08), 'Hi': p.get('Hi', 0.8)}]
    ys, xs = np.nonzero(shrink(m, 5))
    for k in range(int(len(xs) / 1500) + 3 if len(xs) else 0):
        j = rnd.integers(len(xs))
        ops.append({'Op': 'dot', 'At': [int(xs[j]), int(ys[j])], 'R': round(rnd.uniform(0.8, 1.8), 1)})
    return ops


def spine_of(m):
    """A straight spine down the long axis of a piece, for a limb drawn with none."""
    ys, xs = np.nonzero(m)
    P = np.column_stack([xs, ys]).astype(float)
    c = P.mean(0)
    u = np.linalg.svd(P - c, full_matrices=False)[2][0]
    t = (P - c) @ u
    a, b = c + u * t.min(), c + u * t.max()
    return [r1(a), r1(b)] if a[0] <= b[0] else [r1(b), r1(a)]


def details(rnd, m, p, owner):
    kind = p['Kind']
    if kind == 'wood':
        spine = p.get('Along') or spine_of(m)
        L = np.sum(np.hypot(*np.diff(np.asarray(spine, float), axis=0).T))
        width = m.sum() / max(L, 1)
        return wood(rnd, m, spine, width, lines=p.get('Lines', max(2, int(width / 4.5))), knots=p.get('Knots', 1 if L > 120 else 0), hi=p.get('Hi', 0.95),
                    lo=p.get('Lo', 0.25), splits=p.get('Splits', int(L / 300)))
    if kind == 'stone':
        return stone(rnd, m, cracks=p.get('Cracks', max(2, int(m.sum() / 9000))), pits=p.get('Pits', int(m.sum() / 2500)), hi=p.get('Hi', 0.72), lo=p.get('Lo', 0.06),
                     along=p.get('Along'))
    if kind == 'moss':
        ys, xs = np.nonzero(m)
        top = []
        for x in range(xs.min(), xs.max() + 1, 16):
            col = np.nonzero(m[:, x])[0]
            if len(col) and (col[0] == 0 or owner[col[0] - 1, x] == -1):
                top.append([int(x), int(col[0]) + 1])
        ops = moss(rnd, m, top, hi=p.get('Hi', 0.8), lo=p.get('Lo', 0.18), crest=p.get('Crest', 0))
        return ops if len(top) > 1 else ops[:-1]
    if kind == 'cap':
        return mushroom_cap(rnd, m, p)
    if kind == 'plain':
        return [dict({'Op': 'hatch', 'Region': None, 'Lo': p.get('Lo', 0.06), 'Hi': p.get('Hi', 0.7)}, **({'Along': p['Along']} if 'Along' in p else {}))]
    raise SystemExit(f'no kind {kind}')


def simplify_open(a, eps):
    if len(a) < 3:
        return a
    d = a[-1] - a[0]
    L = np.hypot(*d)
    dist = np.abs(d[0] * (a[:, 1] - a[0, 1]) - d[1] * (a[:, 0] - a[0, 0])) / L if L > 1e-9 else np.hypot(*(a - a[0]).T)
    k = int(np.argmax(dist))
    if dist[k] <= eps:
        return np.vstack([a[0], a[-1]])
    return np.vstack([simplify_open(a[:k + 1], eps)[:-1], simplify_open(a[k:], eps)])


def edges(m, owner, i, parts):
    """The stretches of a part's outline that are drawn: against the sky, and against a part behind it on another card or when it
    is a Front part. Where a part in front of it meets it, that one draws the edge; the photograph's own border is not drawn."""
    H, W = m.shape
    out = []
    for l in loops(m):
        if abs(area(l)) < 30:
            continue
        #--- Each point is the middle of a pixel edge: the pixel on its far side is what the part meets there.
        horiz = (l[:, 0] % 1) != 0
        cx = np.where(horiz, np.floor(l[:, 0]), l[:, 0]).astype(int)
        cy = np.where(horiz, l[:, 1], np.floor(l[:, 1])).astype(int)
        ax, ay = np.where(horiz, cx, cx - 1), np.where(horiz, cy - 1, cy)
        a_in = (ax >= 0) & (ax < W) & (ay >= 0) & (ay < H) & m[np.clip(ay, 0, H - 1), np.clip(ax, 0, W - 1)]
        ox, oy = np.where(a_in, cx, ax), np.where(a_in, cy, ay)
        onimage = (ox >= 0) & (ox < W) & (oy >= 0) & (oy < H)
        o = np.where(onimage, owner[np.clip(oy, 0, H - 1), np.clip(ox, 0, W - 1)], -2)
        apart = np.array([j >= 0 and (parts[j]['Card'] != parts[i]['Card'] or parts[i].get('Front', False)) for j in o])
        cls = np.where(o == -1, 2, np.where((o >= 0) & (o < i) & apart, 1, 0))
        if (cls > 0).all():
            out.append((np.vstack([l, l[:1]]), 2))
            continue
        s = int(np.argmin(cls > 0))
        l, cls = np.roll(l, -s, axis=0), np.roll(cls, -s)
        cuts = np.nonzero(np.diff(np.concatenate([[-1], cls, [-1]])) != 0)[0]
        for a, b in zip(cuts[:-1], cuts[1:]):
            if cls[a] > 0 and b - a >= 6:
                out.append((l[a:b], int(cls[a])))
    return out


def clipped(op, m):
    """An extra op kept inside its part: a shadow or tone laid by a rough box stops at the part's own edge."""
    key = 'Points' if op['Op'] == 'shadow' else 'Region' if op['Op'] in ('hatch', 'scribble') else None
    if op['Op'] in ('outline', 'rivets'):
        key = 'Points' if op['Op'] == 'outline' else 'Path'
        return [dict(op, **{key: thin(run, 3)}) for run in runs_inside(shrink(m, 3), resample_path(op[key]), 10)]
    if key is None:
        return [op]
    return [dict(op, **{key: [r1(q) for q in poly]}) for poly in outer(polymask(m.shape, op[key]) & m, least=20)]


def scale_op(op, k):
    """An extra op given in photograph pixels, brought to the sheet."""
    if k == 1:
        return op
    out = dict(op)
    for key in ('At', 'Points', 'Region', 'Spine', 'Path', 'Line', 'Edge', 'Along', 'R', 'Reach') + (('Width',) if op['Op'] == 'tube' else ()):
        if key in out:
            out[key] = np.round(np.asarray(out[key], float) * k, 1).tolist()
    return out


def compose(piece):
    """Every card of a piece as a drawing: its paper under its parts, each part's tone and marks back to front, and the edges that show."""
    k = piece.get('Scale', 1.0)
    full = alpha(piece['Source'])
    H0, W0 = full.shape
    W, H = int(round(W0 * k)), int(round(H0 * k))
    sil = full if k == 1 else np.asarray(Image.fromarray(full.astype(np.uint8) * 255).resize((W, H), Image.BOX)) > 127
    parts = []
    for p in piece['Parts']:
        q = dict(p)
        for key in ('Region', 'Along'):
            if key in q:
                q[key] = np.round(np.asarray(q[key], float) * k, 1).tolist()
        if 'Facets' in q:
            q['Facets'] = [dict(f, Region=np.round(np.asarray(f['Region'], float) * k, 1).tolist()) for f in q['Facets']]
        if 'Creases' in q:
            q['Creases'] = [np.asarray(c, float) * k for c in q['Creases']]
        q['Extra'] = [scale_op(op, k) for op in p.get('Extra', [])]
        parts.append(q)
    owner = claim(sil, parts)
    if (sil & (owner < 0)).sum() > 50:
        print(f"  {piece['Name']}: {(sil & (owner < 0)).sum()} pixels in no part")
    rnd = np.random.default_rng(piece['Seed'])
    holes = [dense(simplify(l, 0.8)) for l in loops(sil) if area(l) < -40]
    cards = []
    for i, p in enumerate(parts):
        if not cards or cards[-1][0] != p['Card']:
            cards.append((p['Card'], []))
        cards[-1][1].append(i)
    docs = []
    for card, idx in cards:
        mine = np.isin(owner, idx)
        #--- The card reaches a little under the parts in front of it, so no hairline of sky opens between two cards.
        base = grow(mine, 3) & sil & (mine | (owner > max(idx)))
        ops = [{'Op': 'fill', 'Points': [r1(q) for q in poly]} for poly in outer(base, least=30)]
        for i in idx:
            p, m = parts[i], owner == i
            for poly in outer(m, least=60):
                cm = polymask(m.shape, poly) & m
                if cm.sum() < 60:
                    continue
                pts = [r1(q) for q in poly]
                ops.append({'Op': 'fill', 'Points': pts})
                marks = details(rnd, cm, p, owner)
                if 'Facets' in p:
                    marks = marks[1:]
                    for f in p['Facets']:
                        for fp in outer(polymask(m.shape, f['Region']) & cm, least=40):
                            ops.append({'Op': 'hatch', 'Region': [r1(q) for q in fp], **{key: v for key, v in f.items() if key != 'Region'}})
                for op in marks:
                    ops.append(dict(op, Region=pts) if 'Region' in op and op['Region'] is None else op)
                for c in p.get('Creases', []):
                    for run in runs_inside(shrink(cm, 2), resample_path(c), 8):
                        ops.append({'Op': 'outline', 'Points': thin(run, 4), 'Width': 1.5})
            for op in p['Extra']:
                ops += clipped(op, m)
            for run, cls in edges(m, owner, i, parts):
                ops.append({'Op': 'outline', 'Points': [r1(q) for q in dense(simplify_open(run, 0.7), closed=False)], 'Width': p.get('Edge', 1.9) if cls == 2 else 1.4})
        ops += [{'Op': 'fill', 'Points': [r1(q) for q in h], 'Cut': True} for h in holes]
        doc = {'Size': [W, H], 'Seed': piece['Seed'], 'Paper': card, 'Ops': ops}
        if k != 1:
            doc['Print'] = [W0, H0]
        docs.append(doc)
    return docs, owner, parts


#--- Marks laid by hand on the photographs' features, in photograph pixels.
def gills(x0, x1, step, top, length, slant=0.0):
    """Fine lines down from a cap's rim, one every step, as the gills seen under it."""
    p = np.asarray(top, float)
    return [[[x, float(np.interp(x, p[:, 0], p[:, 1]))], [x + slant * length, float(np.interp(x, p[:, 0], p[:, 1])) + length]] for x in np.arange(x0, x1, step)]


def strata(x0, x1, ys, seed, amp=4.0):
    """Beds across a flat stone, gently waved."""
    rnd = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, max(3, int((x1 - x0) / 60)))
    return [[[float(x), float(y + rnd.uniform(-amp, amp))] for x in xs] for y in ys]


def collar(x0, x1, y, bow=10, depth=12):
    """A dark band round a stem, as the collars on his conduits: two arcs and the tone between."""
    top = [[x0, y], [(x0 + x1) / 2, y + bow], [x1, y]]
    bot = [[x1, y + depth], [(x0 + x1) / 2, y + depth + bow], [x0, y + depth]]
    return [{'Op': 'outline', 'Points': top, 'Width': 1.6}, {'Op': 'outline', 'Points': bot[::-1], 'Width': 1.6},
            {'Op': 'hatch', 'Region': top + bot, 'Lo': 0.6, 'Hi': 1.0, 'Angle': 80, 'Length': [6, 14]}]


#--- The pieces, in photograph pixels. Parts run back to front: each claims the silhouette inside its Region from those before it,
#--- and one without a Region takes what no Region holds. Cards are stacked in the order they first appear.
PIECES = [
    {'Name': 'BP264FALLENLOG', 'Source': 'GRS23', 'Scale': 0.7, 'Seed': 264,
     'Note': 'L3: the fallen log across the landing, with its bleached limb, its twigs and the boulder on it, after GRS23.',
     'Cards': ['BP264FALLENLOG', 'BP265FALLENLOGBARK', 'BP266FALLENLOGROCK'],
     'Parts': [
         {'Name': 'bleached limb', 'Card': 'papel', 'Kind': 'wood', 'Lo': 0.04, 'Hi': 0.62, 'Lines': 22, 'Knots': 2,
          'Extra': [{'Op': 'shadow', 'Points': [[2986, 0], [3040, 0], [3040, 70], [2986, 70]], 'Edge': [[2990, 0], [2994, 64]], 'Reach': 26}],
          'Region': [[2600, 0], [3125, 0], [3100, 18], [3050, 36], [2960, 62], [2860, 98], [2790, 150], [2768, 200], [2772, 300], [2786, 384], [2700, 420], [2600, 468]],
          'Along': [[2700, 440], [2690, 300], [2700, 160], [2760, 70], [2880, 30], [3100, 8]]},
         {'Name': 'log', 'Card': 'brown', 'Kind': 'wood', 'Lines': 40, 'Knots': 6, 'Splits': 7,
          'Extra': [{'Op': 'port', 'At': [1330, 690], 'R': 15},
                    {'Op': 'outline', 'Points': [[1500, 694], [1620, 698], [1750, 706]], 'Width': 1.6},
                    {'Op': 'rivets', 'Path': [[1508, 704], [1620, 708], [1745, 716]], 'Spacing': 18, 'R': 2.0},
                    {'Op': 'outline', 'Points': [[1500, 714], [1620, 718], [1750, 726]], 'Width': 1.6}],
          'Along': [[0, 220], [200, 240], [420, 330], [640, 420], [800, 560], [900, 650], [1150, 640], [1500, 680], [1900, 700], [2300, 640], [2700, 470], [3000, 420]]},
         {'Name': 'top twig', 'Card': 'brown', 'Kind': 'wood', 'Region': [[20, 0], [125, 0], [125, 182], [92, 190], [20, 120]], 'Along': [[78, 0], [64, 70], [80, 140], [105, 180]]},
         {'Name': 'hanging limb', 'Card': 'brown', 'Kind': 'wood', 'Region': [[100, 720], [120, 400], [215, 320], [268, 298], [300, 335], [332, 392], [290, 420], [250, 720]],
          'Along': [[310, 360], [240, 360], [200, 420], [190, 520], [165, 640]],
          'Extra': [{'Op': 'shadow', 'Points': [[200, 290], [345, 290], [345, 450], [200, 450]], 'Edge': [[262, 300], [300, 335], [332, 392]], 'Reach': 44}]},
         {'Name': 'fork twig', 'Card': 'brown', 'Kind': 'wood', 'Region': [[610, 330], [700, 330], [770, 250], [800, 250], [800, 330], [790, 400], [760, 412], [700, 384], [610, 362]]},
         {'Name': 'spur', 'Card': 'brown', 'Kind': 'wood', 'Region': [[895, 520], [950, 520], [945, 585], [905, 590]]},
         {'Name': 'under branch', 'Card': 'brown', 'Kind': 'wood', 'Region': [[820, 800], [930, 690], [970, 700], [890, 800]]},
         {'Name': 'arm', 'Card': 'brown', 'Kind': 'wood', 'Region': [[1830, 330], [1885, 330], [2140, 560], [2140, 615], [2100, 632], [2040, 615], [1820, 365]],
          'Along': [[1865, 345], [1960, 450], [2040, 540], [2110, 610]]},
         {'Name': 'twig', 'Card': 'brown', 'Kind': 'wood', 'Front': True,
          'Region': [[2786, 378], [2786, 472], [2808, 492], [2850, 452], [2905, 412], [2960, 370], [3000, 328], [3260, 328], [3260, 0], [3125, 0], [3100, 18], [3050, 36],
                     [2995, 58], [2990, 0], [2956, 0], [2956, 62], [2860, 98], [2790, 150], [2768, 200], [2772, 300]],
          'Along': [[2810, 460], [2880, 330], [2960, 210], [2990, 100], [2975, 0]]},
         {'Name': 'boulder', 'Card': 'gris', 'Kind': 'stone', 'Front': True, 'Cracks': 9, 'Pits': 40,
          'Region': [[2950, 330], [3500, 280], [3500, 800], [2770, 800], [2732, 700], [2735, 600], [2760, 540], [2800, 496], [2850, 452], [2905, 410]],
          'Facets': [{'Region': [[2700, 800], [2700, 560], [2800, 470], [2900, 410], [2990, 330], [3000, 480], [2960, 560], [2900, 650], [2860, 760], [2850, 800]], 'Lo': 0.3, 'Hi': 0.9},
                     {'Region': [[3000, 480], [2990, 330], [3200, 380], [3300, 540], [3280, 650], [3200, 700], [3000, 710], [2900, 650], [2960, 560]], 'Lo': 0.04, 'Hi': 0.5, 'Angle': 70},
                     {'Region': [[3200, 380], [3450, 480], [3460, 760], [3300, 780], [3280, 650], [3300, 540]], 'Lo': 0.25, 'Hi': 0.8, 'Angle': 50},
                     {'Region': [[2850, 800], [2860, 760], [2900, 650], [3000, 710], [3200, 700], [3280, 650], [3300, 780], [3460, 760], [3460, 800]], 'Lo': 0.5, 'Hi': 1.0, 'Angle': 20}],
          'Creases': [[[2990, 340], [3000, 480], [2960, 560], [2900, 650], [2860, 760]], [[3200, 395], [3300, 540], [3280, 650], [3300, 780]],
                      [[2900, 650], [3000, 710], [3200, 700], [3280, 650]], [[3050, 420], [3120, 470], [3150, 560]]],
          'Extra': [{'Op': 'port', 'At': [3140, 600], 'R': 16, 'Ribbed': True}]},
     ]},
    {'Name': 'BP267MOSSRISE', 'Source': 'GRS05', 'Seed': 267,
     'Note': 'L3: the mossy rise with the granite block on it, and the next hump, after GRS05.',
     'Cards': ['BP267MOSSRISE', 'BP268MOSSBLOCK'],
     'Parts': [
         {'Name': 'rise', 'Card': 'turquesa', 'Kind': 'moss', 'Crest': 22, 'Lo': 0.12, 'Hi': 0.75,
          'Extra': [{'Op': 'shadow', 'Points': [[2335, 140], [2480, 140], [2480, 309], [2335, 309]], 'Edge': [[2348, 165], [2346, 248]], 'Reach': 70},
                    {'Op': 'scribble', 'Region': [[1990, 226], [2350, 232], [2350, 262], [1990, 254]], 'Density': 1.4},
                    {'Op': 'tube', 'Spine': [[2470, 312], [2420, 276], [2352, 242]], 'Width': [24, 17], 'Style': 'groove', 'Bands': [0.35]}]},
         {'Name': 'hump', 'Card': 'turquesa', 'Kind': 'moss', 'Crest': 18, 'Lo': 0.12, 'Hi': 0.75, 'Region': [[2850, 0], [3564, 0], [3564, 309], [2850, 309]]},
         {'Name': 'block', 'Card': 'gris', 'Kind': 'stone', 'Front': True, 'Cracks': 3, 'Pits': 60,
          'Region': [[1985, 0], [2351, 0], [2351, 246], [2200, 251], [1995, 240], [1986, 140]],
          'Facets': [{'Region': [[1980, 0], [2370, 0], [2370, 50], [2300, 58], [2100, 62], [1980, 52]], 'Lo': 0.02, 'Hi': 0.3, 'Angle': 10},
                     {'Region': [[1980, 52], [2100, 62], [2160, 150], [2100, 175], [1980, 192]], 'Lo': 0.04, 'Hi': 0.42},
                     {'Region': [[2100, 62], [2300, 58], [2302, 182], [2160, 150]], 'Lo': 0.12, 'Hi': 0.6, 'Angle': 70},
                     {'Region': [[2300, 58], [2370, 48], [2370, 260], [2306, 250], [2302, 182]], 'Lo': 0.35, 'Hi': 0.88, 'Angle': 50},
                     {'Region': [[1980, 192], [2100, 175], [2160, 150], [2302, 182], [2306, 260], [1980, 260]], 'Lo': 0.3, 'Hi': 0.82, 'Angle': 20}],
          'Creases': [[[2010, 50], [2100, 62], [2300, 58], [2335, 48]], [[2300, 58], [2302, 182], [2310, 245]], [[1998, 192], [2100, 176], [2160, 150], [2302, 182]],
                      [[2100, 64], [2112, 112]], [[2160, 150], [2210, 120], [2262, 96]]],
          'Extra': [{'Op': 'port', 'At': [2205, 112], 'R': 15, 'Ribbed': True}]},
     ]},
    {'Name': 'BP269FLATSTONES', 'Source': 'GRS06', 'Seed': 269,
     'Note': 'L3: the bedded flat stones and the toadstool past them, after GRS06.',
     'Cards': ['BP269FLATSTONES', 'BP270TOADSTOOLSTEM', 'BP271TOADSTOOLCAP'],
     'Parts': [
         {'Name': 'flat stones', 'Card': 'gris', 'Kind': 'stone', 'Cracks': 3, 'Lo': 0.08, 'Hi': 0.7, 'Angle': 70,
          'Creases': strata(0, 950, [228, 252, 280], 1) + strata(1380, 2360, [240, 262, 286], 2) + strata(2500, 3000, [230, 262, 290], 3, amp=6),
          'Extra': [{'Op': 'outline', 'Points': [[1760, 278], [1960, 274], [2160, 280]], 'Width': 1.6},
                    {'Op': 'rivets', 'Path': [[1766, 286], [1960, 282], [2156, 288]], 'Spacing': 16, 'R': 2.0},
                    {'Op': 'outline', 'Points': [[1760, 294], [1960, 290], [2160, 296]], 'Width': 1.6}]},
         {'Name': 'dome stone', 'Card': 'gris', 'Kind': 'stone', 'Front': True, 'Cracks': 3, 'Lo': 0.1, 'Hi': 0.75, 'Region': [[930, 120], [1310, 120], [1310, 309], [990, 309], [975, 280], [958, 240], [945, 200], [930, 180]],
          'Creases': strata(960, 1300, [210, 240, 272], 4, amp=8)},
         {'Name': 'stem', 'Card': 'papel', 'Kind': 'plain', 'Lo': 0.05, 'Hi': 0.8, 'Region': [[3160, 190], [3350, 190], [3350, 309], [3160, 309]],
          'Along': [[3255, 200], [3262, 309]], 'Extra': collar(3185, 3332, 226, bow=8, depth=14)},
         {'Name': 'gills', 'Card': 'papel', 'Kind': 'plain', 'Lo': 0.3, 'Hi': 0.9, 'Front': True,
          'Region': [[2950, 140], [3000, 165], [3100, 185], [3200, 185], [3300, 165], [3400, 150], [3500, 135], [3564, 118], [3564, 232], [3340, 200], [3175, 207], [2950, 262]],
          'Creases': gills(2968, 3556, 9, [[2950, 140], [3000, 165], [3100, 185], [3200, 185], [3300, 165], [3400, 150], [3500, 135], [3564, 118]], 60, 0.15)},
         {'Name': 'cap', 'Card': 'crimson', 'Kind': 'cap', 'Front': True, 'Lo': 0.06, 'Hi': 0.7,
          'Region': [[2940, 0], [3564, 0], [3564, 118], [3500, 135], [3400, 150], [3300, 165], [3200, 185], [3100, 185], [3000, 165], [2940, 140]],
          'Along': [[2960, 100], [3260, 80], [3560, 60]],
          'Extra': [{'Op': 'tube', 'Spine': [[3022, 52], [3060, 64], [3100, 92]], 'Width': 6, 'Ribs': 0},
                    {'Op': 'tube', 'Spine': [[3110, 34], [3150, 40]], 'Width': 5, 'Ribs': 0},
                    {'Op': 'tube', 'Spine': [[3350, 96], [3390, 70], [3420, 56]], 'Width': 6, 'Ribs': 0},
                    {'Op': 'port', 'At': [3250, 92], 'R': 20, 'Ribbed': True}]},
     ]},
    {'Name': 'BP272REDSTONE', 'Source': 'GRS07', 'Seed': 272,
     'Note': 'L3: the red stone, its two mushrooms on the white slab, the granite and the pink boulders, after GRS07.',
     'Cards': ['BP272REDSTONE', 'BP273REDSTONESLAB', 'BP274REDSTONECAPS', 'BP275REDSTONEGRANITE', 'BP276REDSTONEPINK'],
     'Parts': [
         {'Name': 'red stone', 'Card': 'ocre', 'Kind': 'stone', 'Cracks': 2, 'Pits': 18, 'Lo': 0.05, 'Hi': 0.8, 'Region': [[0, 0], [366, 0], [366, 309], [0, 309]],
          'Along': [[150, 309], [250, 120], [330, 8]], 'Creases': [[[240, 60], [262, 150], [250, 240], [262, 309]]],
          'Extra': [{'Op': 'port', 'At': [214, 196], 'R': 18, 'Ribbed': True}]},
         {'Name': 'slab', 'Card': 'papel', 'Kind': 'stone', 'Cracks': 6, 'Pits': 70, 'Lo': 0.05, 'Hi': 0.6, 'Region': [[366, 175], [1270, 175], [1270, 309], [366, 309]],
          'Creases': strata(380, 1200, [262, 284], 5, amp=5)},
         {'Name': 'stem one', 'Card': 'papel', 'Kind': 'plain', 'Lo': 0.0, 'Hi': 0.25, 'Front': True, 'Region': [[392, 170], [446, 170], [446, 273], [392, 273]],
          'Extra': [{'Op': 'tube', 'Spine': [[419, 172], [420, 272]], 'Width': 38, 'Style': 'groove', 'Hi': 0.7, 'Bands': [0.2]}]},
         {'Name': 'stem two', 'Card': 'papel', 'Kind': 'plain', 'Lo': 0.05, 'Hi': 0.6, 'Front': True, 'Region': [[466, 250], [512, 250], [512, 277], [466, 277]],
          'Along': [[488, 252], [488, 276]]},
         {'Name': 'cap one', 'Card': 'brown', 'Kind': 'cap', 'Front': True, 'Lo': 0.04, 'Hi': 0.75, 'Region': [[366, 0], [480, 0], [480, 178], [366, 178]],
          'Along': [[420, 30], [420, 176]], 'Creases': gills(376, 468, 4, [[370, 146], [420, 150], [470, 146]], 26)},
         {'Name': 'cap two', 'Card': 'brown', 'Kind': 'cap', 'Front': True, 'Lo': 0.06, 'Hi': 0.8, 'Region': [[472, 128], [548, 128], [548, 262], [436, 262], [436, 180], [472, 177]],
          'Along': [[486, 138], [486, 258]], 'Creases': gills(450, 526, 4, [[446, 232], [486, 236], [528, 232]], 22)},
         {'Name': 'granite', 'Card': 'gris', 'Kind': 'stone', 'Cracks': 4, 'Pits': 160, 'Region': [[1280, 0], [1840, 0], [1840, 309], [1280, 309]],
          'Facets': [{'Region': [[1280, 0], [1600, 0], [1600, 309], [1280, 309]], 'Lo': 0.1, 'Hi': 0.62},
                     {'Region': [[1600, 0], [1742, 0], [1742, 309], [1600, 309]], 'Lo': 0.25, 'Hi': 0.8, 'Angle': 70},
                     {'Region': [[1742, 0], [1840, 0], [1840, 309], [1742, 309]], 'Lo': 0.45, 'Hi': 1.0, 'Angle': 40}],
          'Creases': [[[1745, 130], [1740, 220], [1760, 309]], [[1600, 75], [1620, 180], [1590, 309]]]},
         {'Name': 'low rock', 'Card': 'gris', 'Kind': 'stone', 'Front': True, 'Cracks': 1, 'Pits': 20, 'Lo': 0.2, 'Hi': 0.85, 'Region': [[1840, 200], [2015, 200], [2015, 309], [1840, 309]]},
         {'Name': 'pink boulder', 'Card': 'rojo', 'Kind': 'stone', 'Cracks': 6, 'Pits': 220, 'Region': [[2015, 0], [3095, 0], [3095, 309], [2015, 309]],
          'Facets': [{'Region': [[2015, 0], [2340, 0], [2340, 309], [2015, 309]], 'Lo': 0.1, 'Hi': 0.55},
                     {'Region': [[2340, 0], [2960, 0], [3000, 120], [2800, 150], [2500, 140], [2340, 120]], 'Lo': 0.35, 'Hi': 0.9, 'Angle': 50},
                     {'Region': [[2340, 120], [2500, 140], [2800, 150], [3000, 120], [3000, 309], [2340, 309]], 'Lo': 0.08, 'Hi': 0.6},
                     {'Region': [[2960, 0], [3095, 0], [3095, 309], [3000, 309], [3000, 120]], 'Lo': 0.3, 'Hi': 0.85, 'Angle': 40}],
          'Creases': [[[2340, 30], [2350, 130], [2330, 230], [2340, 309]], [[2340, 120], [2500, 140], [2800, 150], [3000, 120]], [[3000, 120], [3010, 200], [3000, 309]],
                      [[2100, 90], [2150, 180], [2130, 309]]]},
         {'Name': 'last block', 'Card': 'rojo', 'Kind': 'stone', 'Front': True, 'Cracks': 4, 'Pits': 120, 'Region': [[3095, 0], [3564, 0], [3564, 309], [3095, 309]],
          'Facets': [{'Region': [[3095, 0], [3564, 0], [3564, 150], [3095, 130]], 'Lo': 0.02, 'Hi': 0.32, 'Angle': 10},
                     {'Region': [[3095, 130], [3564, 150], [3564, 309], [3095, 309]], 'Lo': 0.15, 'Hi': 0.65},
                     {'Region': [[3480, 100], [3564, 100], [3564, 309], [3480, 309]], 'Lo': 0.4, 'Hi': 0.9, 'Angle': 45}],
          'Creases': [[[3100, 130], [3300, 138], [3500, 145], [3540, 150]], [[3480, 110], [3490, 309]]]},
     ]},
]


def main():
    args = sys.argv[1:]
    look = args[args.index('--parts') + 1] if '--parts' in args else None
    only = set(a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--parts'))
    entries = []
    for piece in PIECES:
        if only and piece['Name'] not in only:
            continue
        docs, owner, parts = compose(piece)
        if look:
            k = piece.get('Scale', 1.0)
            if k != 1:
                owner = np.asarray(Image.fromarray(owner.astype(np.int16) + 1).resize(alpha(piece['Source']).shape[::-1], Image.NEAREST)).astype(int) - 1
            show(piece['Source'], piece['Parts'], owner, os.path.join(look, piece['Name'] + '.png'))
        for name, doc in zip(piece['Cards'], docs):
            write(name, dict({'Note': piece['Note']}, **doc))
        entries.append({'Name': piece['Name'], 'Note': piece['Note'], 'Stack': piece['Cards'][1:]})
        print(piece['Name'], len(docs), 'cards', sum(len(d['Ops']) for d in docs), 'ops')
    upsert(entries)


if __name__ == '__main__':
    main()
