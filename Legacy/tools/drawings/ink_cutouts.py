"""Fabio's cut-out drawings, made like Palm01: pen printed solid negro, the paper inside the drawing kept as opaque papel, open gaps clear.

The pen setup he approved on 2026-10-24: darkness from red and green over white, paper below 0.08, solid from 0.45,
and at game size pushed once more (/0.7) so strokes thinned by the reduction still print black.
Writes cutouts/filled/<name>.png at his size and the game textures at the level's size.
Run: py tools/drawings/ink_cutouts.py [Texture ...]
     py tools/drawings/ink_cutouts.py --backdrop   writes the small palms the backdrop tiles lay over their dunes
"""
import os
import sys
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

SRC = 'C:/Users/Fabio/OneDrive/SHARED LOOT/My Drawings Vol.2/cutouts/'
FILLED = SRC + 'filled/'
GAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../PMGuanabo2x4/Content/Images/')
NEGRO = np.array([20, 17, 14], np.float32)
PAPEL = np.array([239, 231, 214], np.float32)
FLOOR, FULL = 0.08, 0.45   # pen darkness that is paper / that prints solid

# Texture, cut-out, game height, closing radius (game pixels), and what is solid:
# a box (x0, y0, x1, y1 as fractions) inside which everything the outline encloses is papel, as Palm01's trunk;
# or, for a trunk no outline closes, the rows (top, bottom as fractions) filled between its outermost strokes.
# Outside the box the drawing stays open, so fronds and loose debris keep their gaps.
SHEET = [
    ('Palm02', 'palm_tall', 780, 2, (0.22, 0.40, 0.45, 1.00), None),
    ('Palm03', 'palm_bent', 430, 2, (0.25, 0.50, 0.75, 1.00), None),
    ('Palm04', 'palm_windswept', 560, 2, (0.00, 0.45, 0.45, 1.00), None),
    ('Palm05', 'palm_leaning', 700, 2, (0.35, 0.42, 0.65, 1.00), None),
    ('Palm06', 'double_palm', 820, 2, None, None),
    ('Tree01', 'tree', 560, 2, None, (0.66, 0.985)),
    ('Stump01', 'stump', 190, 3, (0, 0, 1, 1), None),
    ('Chip01', 'chip', 300, 3, (0.12, 0, 0.88, 0.56), None),
    ('Dorado01', 'dorado', 400, 8, (0, 0, 1, 1), None),
]


def darkness(im):
    """The drawing as it was on white paper, as darkness 0..1."""
    a = np.asarray(im, np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3:4]
    over = rgb * al + (1 - al)
    return 1.0 - (over[..., 0] + over[..., 1]) * 0.5


def ink(dark):
    return np.clip((dark - FLOOR) / (FULL - FLOOR), 0, 1)


def grow(mask, r, shrink=False):
    im = Image.fromarray((mask * 255).astype(np.uint8))
    for _ in range(r):
        im = im.filter(ImageFilter.MinFilter(3) if shrink else ImageFilter.MaxFilter(3))
    return np.asarray(im) > 127


def labels(free):
    h, w = free.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    for sy, sx in zip(*np.nonzero(free)):
        if lab[sy, sx]:
            continue
        n += 1
        lab[sy, sx] = n
        q = deque([(sy, sx)])
        while q:
            y, x = q.popleft()
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < h and 0 <= nx < w and free[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n
                    q.append((ny, nx))
    return lab, n


def body(pen, r, box, band):
    """The papel inside the drawing: within the box, all its closed outline encloses; and the trunk band, if any."""
    h, w = pen.shape
    solid = np.zeros_like(pen)
    if box:
        closed = grow(grow(pen, r), r, shrink=True)
        #--- Padded with a clear frame, so everything outside the drawing is the one region touching the corner.
        lab, _ = labels(np.pad(~closed, 1, constant_values=True))
        inside = (lab != lab[0, 0])[1:-1, 1:-1]
        x0, y0, x1, y1 = box
        solid[int(h * y0):int(h * y1), int(w * x0):int(w * x1)] = True
        solid &= inside
    if band:
        solid |= trunk(pen, *band)
    #--- Under the strokes too, so a pale edge between pen and paper cannot show through.
    return solid | (grow(solid, 1) & pen)


def trunk(pen, top, bottom):
    """Each row between the outermost strokes near the trunk's centre, steadied over nine rows, as PMNGInk's Band does."""
    h, w = pen.shape
    y0, y1 = int(h * top), int(h * bottom)
    cols = np.nonzero(pen[int(h * 0.9):y1].any(axis=0))[0]
    centre, half = (cols.min() + cols.max()) // 2, (cols.max() - cols.min()) // 2 + 6
    spans = []
    for y in range(y0, y1):
        xs = np.nonzero(pen[y, max(0, centre - half):centre + half])[0]
        spans.append((xs.min() + centre - half, xs.max() + centre - half) if len(xs) else None)
    out = np.zeros_like(pen)
    for k, y in enumerate(range(y0, y1)):
        near = [sp for sp in spans[max(0, k - 4):k + 5] if sp]
        if near:
            l, r = sorted(a for a, _ in near)[len(near) // 2], sorted(b for _, b in near)[len(near) // 2]
            out[y, l:r + 1] = True
    return out


def compose(pen, fill):
    a = np.maximum(pen, fill)
    rgb = np.where(fill[..., None] > 0, NEGRO * pen[..., None] + PAPEL * (1 - pen[..., None]), NEGRO)
    return Image.fromarray(np.dstack([np.round(rgb), np.round(a * 255)]).astype(np.uint8), 'RGBA')


# Palms printed into the backdrop tiles (art/backdrops.json Drawings), at the heights the tiles use.
BACKDROP = {'Palm02': (230, 150), 'Palm03': (150, 110), 'Palm04': (200, 140), 'Palm05': (240, 160), 'Palm06': (260, 180)}
# Game textures natural_cutouts.py writes instead (his pen's colour, no papel): Fabio's pick on 2026-10-30, the double palm first.
NATURAL = {'Palm02', 'Palm03', 'Palm04', 'Palm05', 'Palm06', 'Stump01', 'Chip01', 'Dorado01'}
# Game textures round6.py writes since 2026-11-19 (solid trunk, see-through leaves): neither this tool nor natural_cutouts.py touches them.
ROUND6 = {'Palm02', 'Palm03', 'Palm04', 'Palm05', 'Palm06', 'Stump01', 'Tree01'}
BACKDROP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/backdrops/drawn/')


def main():
    os.makedirs(FILLED, exist_ok=True)
    backdrop = '--backdrop' in sys.argv
    only = set(a for a in sys.argv[1:] if not a.startswith('--'))
    if backdrop:
        os.makedirs(BACKDROP_DIR, exist_ok=True)
    for name, src, height, r, box, band in SHEET:
        if only and name not in only:
            continue
        im = Image.open(SRC + src + '.png').convert('RGBA')
        dark_full = darkness(im)
        w = round(im.width * height / im.height)

        #--- The body is found at game size, where a closing radius means the same thing for every picture.
        dark_game = np.asarray(Image.fromarray((dark_full * 255).astype(np.uint8)).resize((w, height), Image.LANCZOS), np.float32) / 255
        pen_game = np.clip(ink(dark_game) / 0.7, 0, 1)
        fill_game = body(pen_game > 0.35, r, box, band)

        #--- His size: pen from the full drawing, body brought up from game size.
        fill_full = np.asarray(Image.fromarray((fill_game * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR)) > 127
        if backdrop:
            #--- Smaller than any texture: the pen pushed again at that size, the body brought down from game size.
            for small in () if name in NATURAL else BACKDROP.get(name, ()):
                sw = round(im.width * small / im.height)
                dark_small = np.asarray(Image.fromarray((dark_full * 255).astype(np.uint8)).resize((sw, small), Image.LANCZOS), np.float32) / 255
                fill_small = np.asarray(Image.fromarray((fill_game * 255).astype(np.uint8)).resize((sw, small), Image.BILINEAR)) > 127
                compose(np.clip(ink(dark_small) / 0.6, 0, 1), fill_small.astype(np.float32)).save(BACKDROP_DIR + f'{name}_{small}.png')
                print(f'{name}_{small:<4d} {sw}x{small}')
            continue
        compose(ink(dark_full), fill_full.astype(np.float32)).save(FILLED + src + '.png')
        if name not in NATURAL | ROUND6:
            compose(pen_game, fill_game.astype(np.float32)).save(pictures.path(name))
        print(f'{name:9s} {w}x{height}  filled {fill_game.mean():.0%} of the box  ({src} {im.width}x{im.height})')


if __name__ == '__main__':
    main()
