"""The verge: the land just behind the tread's far edge, so the plane he walks runs on into the backdrop's country.

Fabio, 2026-12-23: once the belts were gone (terrain.py's ragged edges) the far edge read as an abyss, "a hard change of color, look and
context, that makes it believe like the player's plane is one thing and the backgrounds other". The verge is a second, shallower plane
standing at DEPTH behind his line (it slides a little against the tread), its paper turning from the tread's colour at the bottom to the
colour of the backdrop's land at its top, its face hatched lighter, tussocks crowding its ragged crest. Its base always stays behind the
tread. Things the level stands behind his line keep their feet in it; extras and animals at DEPTH stand on it (stand()).

Laid once a level, after every ground is in (any plan, any tread drawing, ballpen or not), from the level dict:
    names = verge.lay(level, 'L7', spans=[[0, 25600]], low=[[7700, 8260]])
then `py tools/ballpen/build.py <names> --register`. The land's colour is read from the level's own backdrop layers (land()).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relief
import terrain
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

ROOT = terrain.ROOT
BACKDROPS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images', 'Backdrops')
#--- Behind his line, in front of the palms (0.93) that stand on it, behind a bush at 0.95.
DEPTH = 0.94
W = 1600
#--- How far its crest stands over the tread's far edge, wandering between, and how far under it its base stays hidden behind the tread
#--- (the view climbing 300 lifts it 18 against the world).
RISE = (26, 72)
SINK = 40
#--- Where the tread's far edge is read on either side when the base is found: the verge slides up to ~60 px against the world at the
#--- view's sides.
REACH = 110
#--- Over how far it sinks back into the tread at a run's ends and where it is kept low (a machine's foot behind it).
TAPER, LOW_EASE, LOW_RISE = 320, 160, 10
#--- Room over the crest for the tussocks on it.
TOP_ROOM = 46
STEP = 4
MARGIN = 160
#--- The share of the land's colour the paper still has right over the tread's far edge, where the tread's own edge has its share too.
BOTTOM_LAND = 0.3
#--- The share of the tread's colour kept at the crest: the backdrop's own colour, laid flat and hatched level, reads as water (L7's teal
#--- fields did), so the crest is that land gone a little toward the earth, and its tussocks and scrub carry the rest.
CREST_EARTH = 0.3


def far_edges(level):
    """The tread's far edge across the level: world x every STEP, the highest far edge of any tread there, NaN where none."""
    pieces = []
    for o in level['WorldObjects']:
        if o.get('kind') != 'still' or not o.get('Tread'):
            continue
        tex, (px, py), s = o['TextureName'], o['Position'], o.get('Scale', 1) or 1
        src = os.path.join(terrain.ART, 'ballpen', tex[:-3] + '.json') if tex.endswith('FAR') else ''
        doc = json.load(open(src, encoding='utf-8')) if src and os.path.exists(src) else None
        op = next((op for op in doc['Ops'] if op['Op'] == 'tread'), None) if doc else None
        if op:
            paper = doc.get('Paper', 'papel')
            pieces.append(([px + x * s for x, _ in op['Far']], [py + y * s for _, y in op['Far']], paper))
            continue
        #--- A tread not drawn by a tread op (silkscreen, a hand-drawn one): its first inked row in each column.
        path = pictures.path(tex)
        if not path or not os.path.exists(path):
            continue
        a = np.array(Image.open(path).convert('RGBA'))[:, :, 3] > 128
        cols = np.arange(0, a.shape[1], STEP)
        top = [np.argmax(a[:, c]) if a[:, c].any() else np.nan for c in cols]
        pieces.append(([px + c * s for c in cols], [py + t * s for t in top], 'ocre'))
    if not pieces:
        return None
    x0 = min(min(p[0]) for p in pieces)
    x1 = max(max(p[0]) for p in pieces)
    xs = np.arange(math.floor(x0 / STEP) * STEP, x1 + STEP, STEP, dtype=float)
    far = np.full(len(xs), np.nan)
    paper = np.empty(len(xs), dtype=object)
    for fx, fy, pap in pieces:
        fx, fy = np.array(fx, float), np.array(fy, float)
        inside = (xs >= fx.min()) & (xs <= fx.max())
        y = np.interp(xs[inside], fx, fy)
        cur = far[inside]
        better = np.isnan(cur) | (y < cur)
        cur[better] = y[better]
        far[inside] = cur
        p = paper[inside]
        p[better] = pap
        paper[inside] = p
    return xs, far, paper


def _layer_images(level, layer):
    loc = level.get('LevelContentLocation', '')
    out = []
    for name in layer['TexturesNames']:
        rel = name.replace('\\', os.sep)
        for path in (os.path.join(BACKDROPS, loc, rel + '.png'), os.path.join(BACKDROPS, rel + '.png')):
            if os.path.exists(path):
                out.append(np.array(Image.open(path).convert('RGBA')).astype(np.float32))
                break
    return out


def _covers(cut, x):
    if not cut:
        return True
    return cut[0] <= x < cut[1]


def land(level, x, y0, y1, cache=None):
    """The colour of the backdrop's land seen between screen rows y0 and y1 (the view resting on the ground, camera top 0) at world x: the
    land layers in front first, each as much as it covers that band, washed by its Fade toward the haze; the paper, not the ink."""
    cache = {} if cache is None else cache
    haze = np.array([int(level.get('Haze', '#EFE7D6')[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    left, total = 1.0, np.zeros(3, np.float32)
    for i in reversed(range(len(level.get('BackGroundList', [])))):
        layer = level['BackGroundList'][i]
        if layer.get('Type') != 'Top' or layer.get('ScrollRate', 0) < 0.3 or 'Inside' in layer or not _covers(layer.get('Cut'), x):
            continue
        key = (i, int(y0), int(y1))
        if key not in cache:
            scale = layer.get('Scale') or 1.0
            lift = layer.get('Lift', 0) * scale
            band = []
            for im in _layer_images(level, layer):
                r0, r1 = int((y0 + lift) / scale), int(math.ceil((y1 + lift) / scale))
                r0, r1 = max(0, r0), min(im.shape[0], r1)
                if r1 > r0:
                    band.append(im[r0:r1].reshape(-1, 4))
            if not band:
                cache[key] = (0.0, None)
            else:
                px = np.concatenate(band)
                seen = px[:, 3] > 128
                cover = float(seen.mean())
                paper = px[seen & (px[:, :3].sum(1) > 200)][:, :3]
                c = np.median(paper, 0) if len(paper) else None
                if c is not None:
                    fade = layer.get('Fade', 0.0)
                    c = c * (1 - fade) + haze * fade
                cache[key] = (cover, c)
        cover, c = cache[key]
        if c is None or cover <= 0:
            continue
        total += left * cover * c
        left *= 1 - cover
        if left < 0.02:
            break
    total += left * haze
    return [int(round(v)) for v in total]


def runs(xs, far, spans):
    """The stretches [x0, x1] where a tread is laid without a break, inside the spans asked for."""
    out = []
    for a, b in spans:
        inside = (xs >= a) & (xs <= b) & ~np.isnan(far)
        start = None
        for i, ok in enumerate(inside):
            if ok and start is None:
                start = xs[i]
            if (not ok or i == len(inside) - 1) and start is not None:
                end = xs[i] if ok else xs[i - 1]
                if end - start > 2 * TAPER:
                    out.append((float(start), float(end)))
                start = None
    return out


def _eased(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def lay(level, name, spans, low=(), depth=DEPTH, seed=1895, rise=RISE):
    """Draws the verge's cards for the level's runs of tread inside spans (world x), adds them to the level as stills at depth, writes their
    drawings and sheet entries; low: [x0, x1] where it keeps down to its tussocks. Returns the drawings' names."""
    found = far_edges(level)
    if found is None:
        return []
    xs, far, paper = found
    smooth = np.convolve(np.nan_to_num(far, nan=np.nanmax(far)), np.ones(75) / 75, 'same')
    k_reach = int(REACH / STEP)
    cache, names, entries, objects = {}, [], [], []
    for r, (a, b) in enumerate(runs(xs, far, spans)):
        #--- Its own x (v) maps to the world x it stands over at the view's middle: x = p0 + W/2 + (v - W/2) / depth; cards W wide stand W / depth
        #--- apart in the world, so on screen they meet.
        lo, hi = a - MARGIN, b + MARGIN
        p0 = lo - W / 2 + W / (2 * depth)
        world = lambda v: p0 + W / 2 + (v - W / 2) / depth
        count = int(math.ceil(((hi - p0 - W / 2) * depth + W / 2) / W))
        #--- The land's colour along the run, read every 400 px over the band its crest stands in.
        lx = np.arange(a, b + 400, 400.0)
        lcol = [land(level, x, float(np.interp(x, xs, smooth)) - 100, float(np.interp(x, xs, smooth)) - 20, cache) for x in lx]
        for k in range(count):
            u = np.arange(-12, W + 10 + 12 + 0.1, STEP)
            v = k * W + u
            x = world(v)
            i = np.clip(((x - xs[0]) / STEP).astype(int), 0, len(xs) - 1)
            f = np.array([np.nanmax(far[max(0, j - k_reach):j + k_reach + 1]) if not np.all(np.isnan(far[max(0, j - k_reach):j + k_reach + 1])) else smooth[j] for j in i])
            edge = np.where(np.isnan(far[i]), f, far[i])
            base = f + SINK
            n1, n2 = relief.noise(v, 700, seed + 11 + r), relief.noise(v, 170, seed + 12 + r)
            up = rise[0] + (rise[1] - rise[0]) * (0.5 + 0.5 * n1) + 9 * n2
            taper = _eased(np.minimum(x - a - 120, b - 120 - x) / TAPER)
            keep = np.ones_like(x)
            for c0, c1 in low:
                keep = np.minimum(keep, _eased(np.maximum(c0 - x, x - c1) / LOW_EASE))
            up = up * taper * keep + LOW_RISE * taper * (1 - keep)
            crest = smooth[i] - up
            #--- A short crumble on the crest, as the tread's own edge has, so it never runs even.
            crest = crest - 7 * relief.noise(v, 95, seed + 15 + r) - 2.5 * relief.noise(v, 29, seed + 13 + r) - 1.5 * relief.noise(v, 11, seed + 14 + r)
            if np.all(crest > edge - 2):
                continue
            top = int(math.floor(crest.min())) - TOP_ROOM
            h = int(math.ceil(base.max())) - top + 6
            pts = lambda ys: [[round(float(q), 1), round(float(y - top), 1)] for q, y in zip(u, ys)]
            #--- The land's colour along the card, by its own x, and over the tread's edge the card's paper with a share of it.
            near = [j for j, xx in enumerate(lx) if x[0] - 400 <= xx <= x[-1] + 400] or [int(np.argmin(abs(lx - x.mean())))]
            near = near if len(near) > 1 else [max(0, near[0] - 1), min(len(lx) - 1, near[0] + 1)]
            to_u = lambda xx: round(float(u[0] + (xx - x[0]) / (x[-1] - x[0]) * (u[-1] - u[0])), 1)
            land_along = [[to_u(lx[j]), lcol[j]] for j in near]
            over_edge = [[q, {'Mix': ['paper', c], 'By': BOTTOM_LAND}] for q, c in land_along]
            crest_col = [[q, {'Mix': ['paper', c], 'By': 1 - CREST_EARTH}] for q, c in land_along]
            pap = paper[i[len(i) // 2]] or 'ocre'
            card = f'{name}VERGE{r}{k:02d}'
            doc = {'Note': f'The verge of {name}: land behind the tread, seen further back, turning into the backdrop\'s colour.',
                   'Size': [W + 10, h], 'Seed': seed + 100 * r + k, 'Paper': pap, 'Joins': 'x',
                   'PaperRise': {'Top': pts(crest), 'Bottom': pts(edge), 'Stops': [[0, crest_col], [0.3, crest_col], [1, over_edge]]},
                   'Ops': [{'Op': 'tread', 'Far': pts(crest), 'Near': pts(base), 'FarLine': 0.3, 'NearLine': 0.0, 'Lo': 0.02, 'Hi': 0.2, 'Patch': 0.14, 'Clods': 3},
                           {'Op': 'shrubs', 'Far': pts(crest), 'Near': pts(base), 'Count': 6, 'Height': [16, 38], 'Width': [36, 120]},
                           {'Op': 'grasses', 'Far': pts(crest), 'Near': pts(base), 'Line': pts(base + 60), 'Count': 60, 'Height': 32, 'Edge': 2.0}]}
            terrain.write(card, doc)
            names.append(card)
            entries.append({'Name': card, 'Note': doc['Note']})
            objects.append({'kind': 'still', 'Id': f'verge {r} {k}', 'Position': [round(p0 + k * W / depth), top], 'TextureName': card,
                            'Scale': 1, 'Intent': 'Still', 'Depth': depth})
        print(f'  verge {name} run {r}: {a:.0f}-{b:.0f}, land', ', '.join(str(c) for c in lcol[:: max(1, len(lcol) // 6)]))
    terrain.upsert(entries)
    level['WorldObjects'] = objects + level['WorldObjects']
    return names


def stand(level, x, depth=DEPTH):
    """Where something standing on the verge at world x has its feet: a little over the tread's far edge there, at the verge's depth."""
    found = far_edges(level)
    xs, far, _ = found
    return float(np.interp(x, xs, np.nan_to_num(far, nan=np.nanmax(far)))) - RISE[0] * 0.5
