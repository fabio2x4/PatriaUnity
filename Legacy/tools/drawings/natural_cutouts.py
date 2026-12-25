"""Fabio's scans cut out as the drawing is: his pen's own colour, its coverage as alpha, no papel and no negro print.

Alpha is the pen fitted against white along the pen's one colour (sampled from the darkest of the scan), so the colour never
drifts to purple or green in the faint strokes; RGB is that colour everywhere, so reductions and mipmaps have no fringe.
Coverage is lifted a little (paper below LO, full from HI) so a reduced drawing is not a grey ghost, and the game-size
copy once more (/GAME_BOOST), as the reduction thins the strokes.
Writes cutouts/round3/<name>.png at his size, art/backdrops/drawn/<texture>_<height>.png for the backdrop tiles, <name>_<height>.png at game size, and preview_<name>.png beside the older rounds;
the game-size copy is also the game's texture (Palm02-06 since 2026-10-30, which ink_cutouts.py no longer writes).
A drawing with a body (the stump, the fish, the chip's square) keeps the scan's own white paper inside its closed outline, found
as ink_cutouts.py finds it, so the scene does not show through it; the preview adds that drawing see-through, to compare.
--papel (round 4, 2026-11-01): the same cut-out printed as round 2 was, pen negro and papel inside the body, into cutouts/round4/
only; it writes no game texture. With no names it prints every drawing with a body.
Run: py tools/drawings/natural_cutouts.py [--papel] [name ...]
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink_cutouts import SRC, FILLED, GAME, BACKDROP, BACKDROP_DIR, NATURAL, ROUND6, NEGRO, PAPEL, labels, grow
from cut_scans import coat
import pictures

Image.MAX_IMAGE_PIXELS = None
SCANS = 'C:/Users/Fabio/OneDrive/SHARED LOOT/My Drawings Vol.2/'
OUT = SRC + 'round3/'
PAPEL_OUT = SRC + 'round4/'
LO, HI, GAMMA = 0.04, 0.75, 0.85   # pen coverage that is paper / that is solid, and the lift between
GAME_BOOST = 0.85
SMALL_BOOST = 0.75   # the backdrop tiles' palms, 110-260px tall, thinned further
GROUNDS = [(239, 231, 214), (184, 129, 28), (22, 112, 106), (150, 190, 205), (255, 255, 255)]   # papel, ocre, turquesa, sky, white

# Texture, cut-out, scan, crop (x0, y0, x1, y1), reduction from 1200dpi, game height (ink_cutouts.py's),
# ruled lines to take out (y, searched within 0.03 of the crop), regions to clear (a neighbour, a shadow), and the row from
# which the bottom fades out. All as fractions of the scan.
PALMS = '2026-10-24_115327 full.jpg'
HOLES = [(x, 0.015, x + 0.0196, 0.051) for x in (0.0624, 0.0994, 0.1365, 0.1735, 0.2106)]   # the notebook's spiral holes over the tall palm
SHEET = [
    ('Palm06', 'double_palm', '2026-10-24_113857 full.jpg', (0.58, 0.0, 1.0, 0.8085), 2.5, 820, [0.684], [(0.58, 0.787, 0.716, 1)], 0.797),
    ('Palm02', 'palm_tall', PALMS, (0.065, 0.015, 0.25, 0.576), 2.5, 780, [0.092], HOLES, None),
    ('Palm03', 'palm_bent', PALMS, (0.285, 0.262, 0.50, 0.576), 2.5, 430, [], [], None),
    ('Palm04', 'palm_windswept', PALMS, (0.65, 0.199, 0.80, 0.509), 2.5, 560, [], [(0.745, 0, 0.80, 0.232)], None),
    ('Palm05', 'palm_leaning', PALMS, (0.755, 0.064, 0.985, 0.533), 2.5, 700, [0.092], [(0.755, 0.232, 0.80, 1)], None),
    ('Stump01', 'stump', '2026-10-24_113857 full.jpg', (0.445, 0.72, 0.56, 0.97), 2.5, 190, [], [], None),
    ('Chip01', 'chip', '2026-10-24_113857 full.jpg', (0.002, 0.455, 0.31, 0.95), 2.5, 300, [0.688], [], None),
    ('Dorado01', 'dorado', 'Document_2026-10-24_112017.jpg', (0.10, 0.36, 0.90, 0.885), 2.5, 400, [], [], None),
    # Not in the game yet: no texture is written for these, their height is only where the body is found.
    ('Marti01', 'marti', '2026-10-24_201316S.jpg', (0.0, 0.10, 0.92, 0.985), 4, 700, [], [], None),
    ('Succulent01', 'flower_machine', 'Document_2026-10-24_232928.jpg', (0.26, 0.10, 0.71, 0.975), 4, 600, [], [], None),
]
# Bodies kept on their paper: closing radius (game px), the box (fractions of the cut-out) the closed outline is filled within,
# the width (game px) of paper too thin to keep, and the pen that counts as outline: the dorado's faint ghost line beside its fin
# and belly is under 0.6, so the paper between it and the body stays open.
# Last, cut_scans.py's extras: 'coat' closes Martí's bust on the page's edges and fills his coat by rows; a list of points
# (fractions) is sky the outline encloses that stays clear, between the succulent's hook and stem.
BODIES = {'Stump01': (3, (0, 0, 1, 1), 0, 0.35, None), 'Chip01': (3, (0.367, 0.235, 0.676, 0.545), 0, 0.35, None),
          'Dorado01': (8, (0, 0, 1, 1), 5, 0.6, None), 'Marti01': (3, (0, 0, 1, 1), 0, 0.3, 'coat'),
          'Succulent01': (3, (0, 0, 1, 1), 0, 0.35, [(0.64, 0.10), (0.72, 0.10)])}
SMALLEST = 0.0015   # of the drawing's area: papel a loose mark closes on itself (the dash by Martí's throat) is dropped


def coverage(c):
    """The pen's coverage over white along its one colour, and that colour."""
    d = 1 - c
    s = d.sum(2)
    pen = d[s > np.percentile(s, 99.5)].mean(0)
    return np.clip((d @ pen) / (pen @ pen), 0, 1), np.round((1 - pen) * 255)


def unrule(a, y):
    """A ruled line across the drawing (his horizon, the page's perforation): its rows filled from the strokes just above and below."""
    h = a.shape[0]
    ink = a > 0.15
    band = ink[max(0, y - int(h * 0.03)):y + int(h * 0.03)].mean(1)
    y = max(0, y - int(h * 0.03)) + int(band.argmax())
    t = max(6, int(h * 0.003))
    #--- The line's own rows, measured where nothing else is near it.
    clean = ~ink[y - 2 * t - 6:y - t - 1].any(0) & ~ink[y + t + 1:y + 2 * t + 6].any(0)
    prof = a[y - t:y + t + 1, clean].mean(1)
    rows = np.nonzero(prof > prof.max() * 0.2)[0]
    r0, r1 = y - t + rows.min() - 2, y - t + rows.max() + 3
    #--- Mirrored from the rows over and under it, blended across, so the strokes keep their grain rather than streak.
    n = r1 - r0
    f = np.linspace(0, 1, n + 2)[1:-1, None]
    a[r0:r1] = a[r0 - n:r0][::-1] * (1 - f) + a[r1:r1 + n][::-1] * f
    return y


def islands(a, keep=20000, g=8):
    """Strokes not linked to the drawing within a few cells are dirt."""
    h, w = a.shape
    pen = a > 0.15
    cells = np.pad(pen, ((0, -h % g), (0, -w % g))).reshape(-(-h // g), g, -(-w // g), g).sum(axis=(1, 3))
    near = Image.fromarray(((cells > 0) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    lab, n = labels(np.asarray(near) > 127)
    sizes = np.bincount(lab.ravel(), weights=cells.ravel(), minlength=n + 1)
    good = sizes >= keep
    good[0] = False
    #--- A mark the drawing encloses (the dorado's eye in his white face) is part of it, however small.
    outside, _ = labels(np.pad(~good[lab], 1, constant_values=True))
    held = (outside != outside[0, 0])[1:-1, 1:-1]
    good[np.unique(lab[held])] = True
    good[0] = False
    a *= np.repeat(np.repeat(good[lab], g, 0), g, 1)[:h, :w]
    return n - int(good.sum())


def disk(mask, r, shrink=False):
    """Grown (or shrunk) by a round pen of radius r; ink_cutouts' square one squares off every hollow it closes."""
    h, w = mask.shape
    src = np.pad(mask, r, constant_values=shrink)
    out = np.full_like(mask, shrink)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dy * dy + dx * dx <= r * r:
                part = src[r + dy:r + dy + h, r + dx:r + dx + w]
                out = out & part if shrink else out | part
    return out


def enclosed(pen, r, box):
    """As ink_cutouts' body, closed by a round pen and on a clear frame wider than it, so the texture's edge closes nothing."""
    m = 2 * r + 2
    closed = disk(disk(np.pad(pen, m), r), r, shrink=True)
    lab, _ = labels(np.pad(~closed, 1, constant_values=True))
    inside = (lab != lab[0, 0])[1 + m:-1 - m, 1 + m:-1 - m]
    h, w = pen.shape
    x0, y0, x1, y1 = box
    solid = np.zeros_like(pen)
    solid[int(h * y0):int(h * y1), int(w * x0):int(w * x1)] = True
    solid &= inside
    return solid | (grow(solid, 1) & pen)


def scaled(a, h):
    return np.asarray(Image.fromarray(np.round(a * 255).astype(np.uint8)).resize((round(a.shape[1] * h / a.shape[0]), h), Image.LANCZOS), np.float32) / 255


def rgba(a, colour, fill=None, paper=None):
    if fill is None:
        rgb = np.broadcast_to(colour.astype(np.uint8), a.shape + (3,))
        return Image.fromarray(np.dstack([rgb, np.round(a * 255).astype(np.uint8)]), 'RGBA')
    #--- Inside the body the pen lies on his paper, opaque; outside it is the pen alone.
    rgb = np.where(fill[..., None], colour * a[..., None] + paper * (1 - a[..., None]), colour)
    return Image.fromarray(np.dstack([np.round(rgb), np.round(np.where(fill, 1, a) * 255)]).astype(np.uint8), 'RGBA')


def over(im, h, ground):
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    bg = Image.new('RGBA', im.size, ground + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def preview(name, rounds, height, out):
    """Each round over the game's grounds at about the size the level draws it (Scale ~0.5)."""
    h = height // 2
    rows = []
    for label, im in rounds:
        tiles = [over(im, h, g) for g in GROUNDS]
        row = Image.new('RGB', (sum(t.width for t in tiles), h + 24), (40, 40, 40))
        x = 0
        for t in tiles:
            row.paste(t, (x, 24))
            x += t.width
        ImageDraw.Draw(row).text((8, 6), label, fill=(255, 255, 255))
        rows.append(row)
    sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.save(out + f'preview_{name}.png')


def body_fill(game, texture):
    """The body at game size: its closed outline, with cut_scans.py's extras where the row has them."""
    r, box, thin, outline, extra = BODIES[texture]
    pen = game > outline
    h, w = pen.shape
    if extra == 'coat':
        #--- The page's left edge below the shoulder, its bottom, and its right edge below the coast close the bust.
        pen = pen.copy()
        pen[np.nonzero(pen[:, :6].any(1))[0].min():, :3] = True
        pen[-3:, :] = True
        pen[np.nonzero(pen[:-3, -8:].any(1))[0].min():, -3:] = True
    fill = enclosed(pen, r, box)
    if extra == 'coat':
        #--- Its rows rounded off, or where it carries a row over a gap in the coast it steps like stairs.
        band = Image.fromarray((coat(pen, h, w) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
        fill |= np.asarray(band) > 127
    elif extra:
        lab, _ = labels(fill & ~pen)
        for fx, fy in extra:
            k = lab[int(h * fy), int(w * fx)]
            if k:
                fill &= lab != k
    if extra:
        lab, n = labels(fill)
        sizes = np.bincount(lab.ravel(), minlength=n + 1)
        fill &= (sizes >= SMALLEST * h * w)[lab] & (lab > 0)
    if thin:
        fill = disk(disk(fill, thin, shrink=True), thin)
    return fill


def main():
    papel = '--papel' in sys.argv
    out = PAPEL_OUT if papel else OUT
    os.makedirs(out, exist_ok=True)
    only = set(a for a in sys.argv[1:] if not a.startswith('--'))
    for texture, name, scan, crop, reduce, height, rules, clears, fade in SHEET:
        if only and not {texture, name} & only or papel and not only and texture not in BODIES:
            continue
        im = Image.open(SCANS + scan)
        im.draft('RGB', (im.width // 2, im.height // 2))   # JPEG decodes at half size, far quicker
        W, H = im.size
        im = im.convert('RGB').crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
        c = np.asarray(im, np.float32) / 255
        a, colour = coverage(c)
        paper = np.round(np.median(c[a < 0.02], axis=0) * 255)
        h, w = a.shape
        cx = lambda f: min(w, max(0, int(f * W) - int(crop[0] * W)))
        cy = lambda f: min(h, max(0, int(f * H) - int(crop[1] * H)))
        for y in rules:
            unrule(a, cy(y))
        for x0, y0, x1, y1 in clears:
            a[cy(y0):cy(y1), cx(x0):cx(x1)] = 0
        if fade:
            f = cy(fade)
            a[f:] *= np.linspace(1, 0, h - f)[:, None]
        dropped = islands(a)
        ys, xs = np.nonzero(a > 0.15)
        a = a[max(0, ys.min() - 16):ys.max() + 17, max(0, xs.min() - 16):xs.max() + 17]
        #--- To his cut-out size (1200dpi / reduce; the draft already halved it), then the lift.
        a = scaled(a, round(a.shape[0] * 2 / reduce))
        lift = np.clip((a - LO) / (HI - LO), 0, 1) ** GAMMA
        game = np.clip(np.clip((scaled(a, height) - LO) / (HI - LO), 0, 1) ** GAMMA / GAME_BOOST, 0, 1)
        fill_game = fill = bare = None
        if texture in BODIES:
            #--- The body is found at game size, where a closing radius means the same for every drawing, and brought up to his.
            fill_game = body_fill(game, texture)
            #--- Brought up smooth, and kept a stroke inside his outermost line, or paper shows between its hatching as white dashes.
            k = lift.shape[0] / height
            up = Image.fromarray((fill_game * 255).astype(np.uint8)).resize(lift.shape[::-1], Image.BICUBIC).filter(ImageFilter.GaussianBlur(k / 2))
            fill = grow(np.asarray(up) > 127, round(k / 2) + 1, shrink=True)
            bare = rgba(lift, colour)
        if papel:
            #--- Round 2's print: pen negro, his paper papel.
            colour, paper = NEGRO, PAPEL
        mine = rgba(lift, colour, fill, paper)
        mine.save(out + name + '.png')
        game = rgba(game, colour, fill_game, paper)
        game.save(out + f'{name}_{height}.png')
        if papel:
            rounds = [('round 2  filled/', Image.open(FILLED + name + '.png').convert('RGBA'))]
            if os.path.exists(OUT + name + '.png'):
                rounds.append(('round 3  round3/', Image.open(OUT + name + '.png').convert('RGBA')))
            preview(name, rounds + [('round 4  round4/', mine)], height, out)
            print(f'{texture:11s} {name:14s} {mine.width}x{mine.height}, {dropped} islands dropped, game {game.width}x{height}, body {fill_game.mean():.0%}')
            continue
        if texture in NATURAL - ROUND6:
            game.save(pictures.path(texture))
        #--- The small palms the backdrop tiles lay over their dunes (art/backdrops.json Drawings).
        for small in BACKDROP.get(texture, ()):
            s = np.clip((scaled(a, small) - LO) / (HI - LO), 0, 1) ** GAMMA
            rgba(np.clip(s / SMALL_BOOST, 0, 1), colour).save(BACKDROP_DIR + f'{texture}_{small}.png')
        preview(name, [('round 1  cutouts/', Image.open(SRC + name + '.png').convert('RGBA')),
                       ('round 2  filled/', Image.open(FILLED + name + '.png').convert('RGBA')),
                       ('round 3  round3/', mine)] + ([('round 3 see-through', bare)] if bare else []), height, out)
        print(f'{texture:9s} {name:12s} {mine.width}x{mine.height}, pen rgb {colour.astype(int).tolist()}, paper {paper.astype(int).tolist()}, '
              f'{dropped} islands dropped, game {game.width}x{height}' + (f', body {fill_game.mean():.0%}' if fill is not None else ''))


if __name__ == '__main__':
    main()
