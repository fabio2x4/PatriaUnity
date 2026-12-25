"""Ink colouring (2026-12-06, his ask): one of his drawings coloured part by part, each part's ink and paper its own colours.

The picture keeps every pixel's alpha byte for byte and its size; only the colour changes, and it changes by how much ink a pixel
holds, so his strokes, their weight and their soft edges stay as they were. A pixel of the papel print is ink k over paper 1-k
(k read along negro..papel); the coloured one is ink(k, tone, part) over paper(part) by the same k, under the same alpha.

Parts come from one of:
- `auto`: the solid body (where round 6 laid paper: a palm's trunk, a stump) against what is pen alone (fronds, hair), its seam soft.
- `mask`: a PNG he paints, any size, one flat colour a part (`keys` names them); unpainted pixels go to `rest`.
- `boxes`: (part, (x0, y0, x1, y1)) as fractions of the picture, later boxes over earlier ones; the rest is `rest`.
A part's `ink` is a ramp from faint strokes (0) to dense ones (1); an `alt` ramp is mixed in where its field says (noise blots, the
lower part of the part, its outer edge), so fronds go green to yellow in patches, not in bands; or (field kind 'lines') on some thin
strokes only, as the palm fronds since 2026-12-06. A part's `keep` leaves his structure in his own black over all of it: the long
heavy strokes (a frond's rib out of the stem), so the foliage is never all colour.
Writes <name>.png into Content/Images with --game, and a preview over the game's grounds into cutouts/color/.
Run: py tools/drawings/inkcolor.py [--game] [name ...]
"""
import os
import sys
import numpy as np
from PIL import Image
import natural_cutouts as nc
import round6
from ink_cutouts import NEGRO, PAPEL, GAME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

OUT = nc.SRC + 'color/'
SEAM = 3      # px over which two parts blend
DENSITY = 3   # px round a pixel read for the stroke density that picks the tone
LOCAL = 0.6   # the share of the tone taken from the density round a pixel, the rest from the pixel's own ink


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


#--- Colours by part: ink ramp (faint to dense), optional alt ramp and its field, paper under the ink (None keeps his papel).
PALETTES = {
    'palm trunk': dict(ink=[(0, '#7A7570'), (0.45, '#45413D'), (1, '#14110E')], paper='#B8B4AC'),
    #--- Fronds in his majagua's green (BP888, Fabio 2026-12-06 "a darker green like this one, and some lines in yellow"): the strokes
    #--- carry its turquesa, darkest where they crowd, and some of the thin ones take the ochre of its flowers.
    'palm fronds': dict(ink=[(0, '#2A8F84'), (0.45, '#167069'), (1, '#0B3B36')], paper='#5E9C92',
                        alt=[(0, '#E8B83C'), (0.5, '#C58F22'), (1, '#8A5E14')],
                        field=dict(kind='lines', seeds=0.006, length=14, at=0.45, gain=6.0, share=0.85, blots=6),
                        keep=dict(length=26, at=0.88, gain=12.0)),
}

#--- What each coloured picture is made from: source texture (or a path), how it is parted, and the palette of each part.
COLORINGS = {
    f'Palm0{n}Color': dict(source=f'Palm0{n}', parts='auto', body='palm trunk', rest='palm fronds', seed=60 + n) for n in range(2, 7)
}


def blur(a, r):
    """A box blur run twice (a soft tent), r px each side; no scipy here."""
    for _ in range(2):
        for axis in (0, 1):
            p = np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in range(2)], mode='edge')
            c = np.cumsum(p, axis=axis, dtype=np.float64)
            a = ((np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis) - np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis)) / (2 * r + 1)).astype(np.float32)
    return a


def ink_of(rgb):
    """How much of a pixel is ink, 0..1, read along the line from papel to negro."""
    d = PAPEL - NEGRO
    return np.clip(((PAPEL - rgb) @ d) / (d @ d), 0, 1)


def ramp(stops, t):
    xs = [s for s, _ in stops]
    cs = np.stack([hexc(c) for _, c in stops])
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)


def rooted(solid):
    """Round 6's trunk, its foot sought above loose ground strokes: the largest trunk found from any of the bottom rows."""
    rows = np.nonzero(solid.any(1))[0]
    best = np.zeros_like(solid)
    for cut in range(rows.max() + 1, rows.max() - (rows.max() - rows.min()) // 6, -1):
        t = round6.trunk(np.where(np.arange(solid.shape[0])[:, None] < cut, solid, False))
        if t.sum() > best.sum():
            best = t
    return best


def auto_parts(a, k, spec):
    """The solid body round 6 laid (a trunk rising from the ground, or all the inside), its outline stroke taken in; the rest is pen alone."""
    solid = a > 0.98
    body = rooted(solid) if spec.get('crowned', True) else solid
    body = blur(body.astype(np.float32), 1) > 0.05
    return {spec['body']: body}


def mask_parts(a, spec):
    m = np.asarray(Image.open(spec['mask']).convert('RGB').resize(a.shape[::-1], Image.NEAREST), np.int32)
    return {part: (np.abs(m - hexc(key)).sum(-1) < 24) for key, part in spec['keys'].items()}


def box_parts(a, spec):
    h, w = a.shape
    out = {}
    for part, (x0, y0, x1, y1) in spec['boxes']:
        m = out.setdefault(part, np.zeros((h, w), bool))
        m[round(y0 * h):round(y1 * h), round(x0 * w):round(x1 * w)] = True
        for other in out:
            if other != part:
                out[other] &= ~m
    return out


def weights(a, k, spec):
    """Each part's soft weight, summing to one everywhere."""
    hard = {'auto': lambda: auto_parts(a, k, spec), 'mask': lambda: mask_parts(a, spec), 'boxes': lambda: box_parts(a, spec)}[
        'mask' if 'mask' in spec else 'boxes' if 'boxes' in spec else 'auto']()
    taken = np.zeros(a.shape, bool)
    for m in hard.values():
        taken |= m
    hard[spec['rest']] = hard.get(spec['rest'], np.zeros(a.shape, bool)) | ~taken
    soft = {p: blur(m.astype(np.float32), SEAM) for p, m in hard.items()}
    total = np.maximum(sum(soft.values()), 1e-6)
    return {p: w / total for p, w in soft.items()}, hard


def streaks(own, f, rng):
    """Lines along his strokes, 0..1: sparse noise smeared along each spot's stroke direction (from the ink's structure tensor), so
    what comes out are single strokes' lengths, not blots."""
    h, w = own.shape
    soft = blur(own, 1)
    gy, gx = np.gradient(soft)
    jxx, jyy, jxy = (blur(v.astype(np.float32), 4) for v in (gx * gx, gy * gy, gx * gy))
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    dx, dy = np.cos(theta), np.sin(theta)
    seeds = (rng.random((h, w)) < f['seeds']).astype(np.float32)
    seeds = blur(seeds, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    acc = np.zeros((h, w), np.float32)
    for sign in (1, -1):
        px, py = xx.copy(), yy.copy()
        for _ in range(f['length']):
            ix, iy = np.clip(px.round().astype(int), 0, w - 1), np.clip(py.round().astype(int), 0, h - 1)
            acc += seeds[iy, ix]
            px += sign * dx[iy, ix]
            py += sign * dy[iy, ix]
    acc /= max(np.percentile(acc[own > 0.3], 99), 1e-6) if (own > 0.3).any() else 1
    return np.clip((acc - f['at']) * f['gain'] + 0.5, 0, 1) * np.clip(own * 2, 0, 1)


def ribs(own, f):
    """His structure, 0..1: the long heavy strokes (a frond's rib out of the stem, the crown they leave from), found as heavy ink that
    runs on along its own direction for `length` px each way; these keep his black (Fabio, 2026-12-06: "leave some structure")."""
    h, w = own.shape
    heavy = blur((own > 0.75).astype(np.float32), 1)
    gy, gx = np.gradient(blur(own, 1))
    jxx, jyy, jxy = (blur(v.astype(np.float32), 4) for v in (gx * gx, gy * gy, gx * gy))
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    dx, dy = np.cos(theta), np.sin(theta)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    acc = np.zeros((h, w), np.float32)
    for sign in (1, -1):
        px, py = xx.copy(), yy.copy()
        for _ in range(f['length']):
            ix, iy = np.clip(px.round().astype(int), 0, w - 1), np.clip(py.round().astype(int), 0, h - 1)
            acc += heavy[iy, ix]
            px += sign * dx[iy, ix]
            py += sign * dy[iy, ix]
    acc /= 2 * f['length']
    return (np.clip((acc - f['at']) * f['gain'] + 0.5, 0, 1) * np.clip((own - 0.3) * 4, 0, 1)).astype(np.float32)


def field(part, f, rng, own=None, dense=None):
    """Where the alt ramp shows, 0..1: soft blots of noise, the lower part of the part, its outer edge; or, kind 'lines', thin strokes
    standing alone (much ink at the pixel, little round it) where the noise blots allow, so some lines turn and the hatching stays."""
    h, w = part.shape
    ys, xs = np.nonzero(part)
    if not len(ys):
        return np.zeros(part.shape, np.float32)
    n = f['blots']
    coarse = (rng.random((n, n)) * 255).astype(np.uint8)
    noise = np.asarray(Image.fromarray(coarse).resize((w, h), Image.BICUBIC), np.float32) / 255
    down = np.clip((np.arange(h)[:, None] - ys.min()) / max(ys.max() - ys.min(), 1), 0, 1) * np.ones((1, w))
    cy, cx = ys.mean(), xs.mean()
    reach = np.sqrt(((ys - cy) ** 2 + (xs - cx) ** 2)).max()
    out = np.sqrt((np.arange(h)[:, None] - cy) ** 2 + (np.arange(w)[None] - cx) ** 2) / max(reach, 1)
    if f.get('kind') == 'lines':
        return (streaks(own, f, rng) * np.clip((noise - (1 - f['share'])) * 4 + 0.5, 0, 1) * part).astype(np.float32)
    mix = f['noise'] * noise + f['down'] * down + f['out'] * out
    return np.clip((mix - f['at']) * f['gain'] + 0.5, 0, 1).astype(np.float32)


def colour(im, spec):
    """The coloured picture: same size, same alpha byte for byte."""
    arr = np.asarray(im.convert('RGBA'))
    rgb, alpha = arr[..., :3].astype(np.float32), arr[..., 3]
    a = alpha / 255.0
    k = ink_of(rgb)
    k[alpha == 0] = 0
    w, hard = weights(a, k, spec)
    own = a * k
    dense = blur(own, DENSITY)
    dense /= max(np.percentile(dense[own > 0.1], 95), 1e-6) if (own > 0.1).any() else 1
    tone = np.clip((1 - LOCAL) * own + LOCAL * dense, 0, 1)
    rng = np.random.default_rng(spec.get('seed', 0))
    out = np.zeros_like(rgb)
    for part, wt in w.items():
        pal = PALETTES[part]
        ink = ramp(pal['ink'], tone)
        if 'alt' in pal:
            t = field(hard[part], pal['field'], rng, own, dense)[..., None]
            ink = ink * (1 - t) + ramp(pal['alt'], tone) * t
        if 'keep' in pal:
            kept = ribs(own, pal['keep'])[..., None]
            ink = ink * (1 - kept) + NEGRO * kept
        paper = hexc(pal['paper']) if pal.get('paper') else PAPEL
        out += wt[..., None] * (ink * k[..., None] + paper * (1 - k[..., None]))
    res = np.dstack([np.round(np.clip(out, 0, 255)).astype(np.uint8), alpha])
    res[alpha == 0, :3] = 0
    done = Image.fromarray(res, 'RGBA')
    assert np.array_equal(np.asarray(done)[..., 3], alpha) and done.size == im.size
    return done


def source(spec):
    s = spec['source']
    return Image.open(s if os.path.exists(s) else pictures.place(s + '.png')).convert('RGBA')


def main():
    game_out = '--game' in sys.argv
    only = set(a for a in sys.argv[1:] if not a.startswith('--'))
    os.makedirs(OUT, exist_ok=True)
    for name, spec in COLORINGS.items():
        if only and not {name, spec['source']} & only:
            continue
        im = source(spec)
        done = colour(im, spec)
        done.save(OUT + name + '.png')
        nc.preview(name, [('his print', im), ('coloured', done)], max(im.height, 240), OUT)
        line = f'{name:12s} from {spec["source"]}, {done.width}x{done.height}, alpha identical'
        if game_out:
            done.save(pictures.place(name + '.png'))
            line += ', in Content/Images'
        print(line)


if __name__ == '__main__':
    main()
