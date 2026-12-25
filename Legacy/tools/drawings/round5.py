"""Round 5 (2026-11-18, his ask): only the outside of a drawing is clear; everything inside its silhouette keeps its paper.

Round 4 filled a body inside a box and left the rest see-through, so a palm's hatched trunk and the paper between leaves showed the scene.
Here the outside is the paper reachable from the frame once the pen is closed by a round pen of radius R (game px); all else is
opaque. Writes cutouts/round5/<name>.png (round 4's print, pen negro on papel), round5/natural/<name>.png (the scan's own pen
and paper), <name>_<height>.png at game size beside each, and round5/preview_<name>.png. It writes no game texture.
Run: py tools/drawings/round5.py [name ...]
"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
import natural_cutouts as nc
from ink_cutouts import NEGRO, PAPEL, labels, grow

Image.MAX_IMAGE_PIXELS = None
OUT = nc.SRC + 'round5/'
LANDSCAPE = 'Landscape with Vase (2).png'
FISH = 'Fish Unfinished (1).jpg'
WOOD = 'Photo_2024-11-02_221728 MOD2.jpg'

# Texture, cut-out, scan, crop (fractions), scale from the decoded scan to his size, game height, ruled lines (y), clears (boxes),
# fade row: as natural_cutouts.SHEET, whose rows come first. The new scans are 600dpi; JPEGs decode at half.
NEW = [
    ('Tree01', 'tree', '2026-10-24_124409.jpg', (0.0, 0.0, 0.87, 0.962), 2 / 2.5, 560, [], [], None),
    ('Fish02', 'fish', FISH, (0.39, 0.12, 0.93, 0.985), 1, 520, [], [], None),
    ('Tree02', 'landscape_tree', LANDSCAPE, (0.075, 0.185, 0.322, 0.905), 1, 560, [], [], None),
    ('Grass01', 'landscape_grass', LANDSCAPE, (0.322, 0.74, 0.48, 0.875), 1, 90, [], [(0.40, 0.70, 0.475, 0.778)], None),
    ('Bike01', 'landscape_bike', LANDSCAPE, (0.40, 0.70, 0.472, 0.78), 1, 80, [], [], None),
    ('Hare01', 'landscape_hare', LANDSCAPE, (0.472, 0.655, 0.555, 0.785), 1, 120, [0.698], [], None),
    ('Vase01', 'landscape_vase', LANDSCAPE, (0.64, 0.62, 0.735, 0.88), 1, 240, [0.698], [], None),
    ('Bench01', 'landscape_bench', LANDSCAPE, (0.855, 0.70, 0.945, 0.83), 1, 90, [], [], None),
    ('Head01', 'wood_head', WOOD, (0.04, 0.025, 0.975, 1.0), 1, 620, [],
     [(0.69, 0.58, 0.76, 0.64), (0.80, 0.575, 0.84, 0.61), (0.775, 0.695, 0.81, 0.725), (0.71, 0.68, 0.76, 0.735), (0.165, 0.50, 0.195, 0.53)], None),   # a stain, nail holes
]
# How each drawing's inside is found, all lengths in game px: the closing pen's radius (r), how far the outside creeps back
# between strokes (reach), the narrowest paper kept (thin), the pen that counts as outline, the page edges (l, r, b) that close
# a drawing running off them, points (fractions of the cut-out) of enclosed sky that stay clear, and the area from which a
# pocket of bare paper is sky, not body (under a drooping frond, between two trunks), with the box its centre must be in (a list of them for several);
# 0 keeps every pocket (a fish, a stump).
DEFAULT = dict(r=3, reach=8, thin=4, outline=0.35, edges='', holes=[], sky=0)
FILL = {
    'Palm06': dict(sky=1000),
    'Palm02': dict(sky=300),
    'Tree01': dict(sky=(250, (0, 0, 1, 0.72)), edges='b', outline=0.15, r=4),
    'Tree02': dict(sky=200),
    'Chip01': dict(holes=[(0.286, 0.430), (0.675, 0.477)], sky=(10, (0, 0.56, 1, 1))),
    'Marti01': dict(outline=0.3, edges='lrb'),
    'Succulent01': dict(holes=[(0.64, 0.10), (0.72, 0.10)]),
    'Dorado01': dict(r=8, outline=0.6),
    'Head01': dict(r=4, edges='b'),
    'Grass01': dict(sky=10),
    'Bike01': dict(sky=10),
    'Bench01': dict(sky=(40, (0, 0.5, 1, 1))),
}
# Pen coverage taken as bare page outside the drawing, where the page has its own marks (the board's grain).
FLOOR = {'Head01': 0.3}
FAINT = {'Tree01': 3}


def paper_of(c):
    """The page's colour, from a frame around the crop, where there is nothing but paper."""
    h, w, _ = c.shape
    t = max(4, min(h, w) // 40)
    frame = np.concatenate([c[:t].reshape(-1, 3), c[-t:].reshape(-1, 3), c[:, :t].reshape(-1, 3), c[:, -t:].reshape(-1, 3)])
    return np.median(frame, axis=0)


def coverage(c, paper):
    """The pen's coverage over his paper along its one colour, and that colour (natural_cutouts' fit, from paper not white)."""
    d = paper - c
    s = d.sum(2)
    pen = d[s >= np.percentile(s, 99.5)].mean(0)
    return np.clip((d @ pen) / (pen @ pen), 0, 1), np.round((paper - pen) * 255)


def inside(pen, r, reach, thin, outline, edges, holes, sky):
    """All but the paper the frame reaches once the pen is closed by a round pen of radius r."""
    pen = pen > outline
    h, w = pen.shape
    if 'l' in edges:
        pen[np.nonzero(pen[:, :6].any(1))[0].min():, :2] = True
    if 'r' in edges:
        pen[np.nonzero(pen[:, -6:].any(1))[0].min():, -2:] = True
    if 'b' in edges:
        cols = np.nonzero(pen[-6:].any(0))[0]
        pen[-2:, cols.min():cols.max() + 1] = True
    m = 2 * r + 2
    closed = nc.disk(nc.disk(np.pad(pen, m), r), r, shrink=True)
    lab, _ = labels(np.pad(~closed, 1, constant_values=True))
    fill = (lab != lab[0, 0])[1 + m:-1 - m, 1 + m:-1 - m]
    #--- The outside creeps back between strokes, never across one, so the paper the closing bridged at leaf tips opens again.
    out = ~fill
    for _ in range(reach):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = g & ~pen | out
    fill = ~out
    if holes or sky:
        lab, n = labels(fill & ~pen)
        clear = np.zeros(n + 1, bool)
        if sky:
            ys, xs = np.mgrid[0:h, 0:w]
            count = np.bincount(lab.ravel(), minlength=n + 1)
            cy = np.bincount(lab.ravel(), ys.ravel(), n + 1) / np.maximum(count, 1) / h
            cx = np.bincount(lab.ravel(), xs.ravel(), n + 1) / np.maximum(count, 1) / w
            for area, (x0, y0, x1, y1) in sky if isinstance(sky, list) else [sky if isinstance(sky, tuple) else (sky, (0, 0, 1, 1))]:
                clear |= (count >= area) & (cx >= x0) & (cx <= x1) & (cy >= y0) & (cy <= y1)
        for fx, fy in holes:
            clear[lab[int(h * fy), int(w * fx)]] = True
        clear[0] = False
        fill &= ~clear[lab]
    #--- Paper too thin to be a body (pockets along a ground scribble, between two leaflets) opens too, and loose specks.
    fill = nc.disk(nc.disk(fill, thin, shrink=True), thin)
    lab, n = labels(fill)
    return fill & (np.bincount(lab.ravel(), minlength=n + 1) >= nc.SMALLEST * h * w)[lab] & (lab > 0)


def printed(a, fill, colour, paper, scan=None):
    """Pen over paper, opaque inside; outside the pen alone with its coverage as alpha. scan gives the paper pixel by pixel."""
    under = paper if scan is None else scan * 255
    rgb = np.where(fill[..., None], colour * a[..., None] + under * (1 - a[..., None]) if scan is None else under, colour)
    return Image.fromarray(np.dstack([np.round(rgb), np.round(np.where(fill, 1, a) * 255)]).astype(np.uint8), 'RGBA')


ROWS = [(t, n, s, c, 2 / red, h, ru, cl, f) for t, n, s, c, red, h, ru, cl, f in nc.SHEET] + NEW


def cut(row):
    """A drawing cut from its scan: coverage and scan at his size, the game copy, and its inside found at game size."""
    texture, name, scan, crop, k, height, rules, clears, fade = row
    im = Image.open(nc.SCANS + scan)
    im.draft('RGB', (im.width // 2, im.height // 2))
    W, H = im.size
    im = im.convert('RGB').crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    c = np.asarray(im, np.float32) / 255
    paper = paper_of(c)
    a, colour = coverage(c, paper)
    h, w = a.shape
    cx = lambda f: min(w, max(0, int(f * W) - int(crop[0] * W)))
    cy = lambda f: min(h, max(0, int(f * H) - int(crop[1] * H)))
    for y in rules:
        nc.unrule(a, cy(y))
    for x0, y0, x1, y1 in clears:
        a[cy(y0):cy(y1), cx(x0):cx(x1)] = 0
    if fade:
        f = cy(fade)
        a[f:] *= np.linspace(1, 0, h - f)[:, None]
    #--- Dirt is judged on the pen lifted where his line runs faint (the tree's branch tips), or islands() takes it for haze.
    b = np.clip(a * FAINT.get(texture, 1), 0, 1)
    dropped = nc.islands(b, keep=min(20000, int((b > 0.15).sum() * 0.02)))
    a[b == 0] = 0
    ys, xs = np.nonzero(a > 0.15)
    t, b, l, rr = max(0, ys.min() - 16), ys.max() + 17, max(0, xs.min() - 16), xs.max() + 17
    a, c = a[t:b, l:rr], c[t:b, l:rr]
    a = nc.scaled(a, round(a.shape[0] * k))
    c = np.asarray(Image.fromarray(np.round(c * 255).astype(np.uint8)).resize((a.shape[1], a.shape[0]), Image.LANCZOS), np.float32) / 255
    floor = FLOOR.get(texture, 0)
    game = pen_at(a, height, floor)
    fill_game = inside(game, **{**DEFAULT, **FILL.get(texture, {})})
    if texture in nc.BODIES:
        #--- Never less than round 4's body (Martí's coat runs off the page by rows).
        fill_game |= nc.body_fill(game, texture)
    lift = np.clip((np.clip((a - nc.LO) / (nc.HI - nc.LO), 0, 1) ** nc.GAMMA - floor) / (1 - floor), 0, 1)
    return dict(texture=texture, name=name, height=height, a=a, c=c, lift=lift, game=game, fill_game=fill_game,
                colour=colour, paper=paper, floor=floor, dropped=dropped, origin=(int(crop[0] * W) + l, int(crop[1] * H) + t))


def pen_at(a, height, floor=0):
    """The pen at a smaller size, pushed once more, as the reduction thins the strokes."""
    g = np.clip(np.clip((nc.scaled(a, height) - nc.LO) / (nc.HI - nc.LO), 0, 1) ** nc.GAMMA / nc.GAME_BOOST, 0, 1)
    return np.clip((g - floor) / (1 - floor), 0, 1)


def resized(c, shape):
    return np.asarray(Image.fromarray(np.round(c * 255).astype(np.uint8)).resize(shape[::-1], Image.LANCZOS), np.float32) / 255


def up(fill_game, shape, height):
    """The inside brought up to a larger size smooth, kept a stroke inside his outermost line so that line keeps its own edge."""
    s = shape[0] / height
    big = Image.fromarray((fill_game * 255).astype(np.uint8)).resize(shape[::-1], Image.BICUBIC).filter(ImageFilter.GaussianBlur(s / 2))
    return grow(np.asarray(big) > 127, round(s / 2) + 1, shrink=True)


def main():
    os.makedirs(OUT + 'natural/', exist_ok=True)
    only = set(sys.argv[1:])
    for row in ROWS:
        if only and not {row[0], row[1]} & only:
            continue
        d = cut(row)
        texture, name, height, lift, game, fill_game, c = d['texture'], d['name'], d['height'], d['lift'], d['game'], d['fill_game'], d['c']
        colour, paper = d['colour'], d['paper']
        fill = up(fill_game, lift.shape, height)
        fill_small = grow(fill_game, 1, shrink=True)
        cg = resized(c, game.shape)
        mine = printed(lift, fill, NEGRO, PAPEL)
        mine.save(OUT + name + '.png')
        printed(game, fill_small, NEGRO, PAPEL).save(OUT + f'{name}_{height}.png')
        nat = printed(lift, fill, colour, paper * 255, c)
        nat.save(OUT + 'natural/' + name + '.png')
        printed(game, fill_small, colour, paper * 255, cg).save(OUT + f'natural/{name}_{height}.png')
        rounds = [(label, Image.open(path).convert('RGBA')) for label, path in
                  (('round 3  round3/', nc.OUT + name + '.png'), ('round 4  round4/', nc.PAPEL_OUT + name + '.png')) if os.path.exists(path)]
        nc.preview(name, rounds + [('round 5  round5/', mine), ('round 5  round5/natural/', nat)], max(height, 240), OUT)
        print(f'{texture:11s} {name:16s} {mine.width}x{mine.height}, pen {colour.astype(int).tolist()}, paper {np.round(paper * 255).astype(int).tolist()}, '
              f'{d["dropped"]} islands dropped, game {game.shape[1]}x{height}, inside {fill_game.mean():.0%}')


if __name__ == '__main__':
    main()
