"""Round 6 (2026-11-19, his ask): round 5's solid trunk under round 4's see-through leaves.

The trunk is round 5's inside followed up from the ground row by row while it stays a band of steady width; where it bursts
into the crown it stops, and from there up only the pen shows, its coverage as alpha, so the thin lines between leaves stay light.
The solid fades out over a few rows under the crown. A drawing without a crown (the stump, the tree) keeps all of round 5's inside.
He approved it on 2026-11-19: the way his scans are cut from now on.
Writes cutouts/round6/<name>.png (pen negro on papel), round6/natural/<name>.png, <name>_<height>.png beside each at 1.5 times
the game's height, and round6/preview_<name>.png; --game also writes the papel print into Content/Images at the size it has now.
Run: py tools/drawings/round6.py [--game] [name ...]
"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
import natural_cutouts as nc
import round5 as r5
from ink_cutouts import NEGRO, PAPEL, GAME
import pictures

OUT = nc.SRC + 'round6/'
SMALL = 1.5   # the smaller copy, against the game's height
CROWNED = {'Palm02', 'Palm03', 'Palm04', 'Palm05', 'Palm06'}
WHOLE = {'Stump01', 'Tree01', 'Head01'}
WIDEN = 1.5, 6   # a row wider than this times (plus this) the trunk below it is the crown
CREEP = 0.5      # how fast the trunk may widen on its own, px a row
FOOT = 0.12     # the share of the drawing's height over the ground where the trunk may start
FADE = 6         # rows over which the solid fades out under the crown (game px)


def runs(row):
    """The spans of a row that are inside."""
    d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def trunk(fill):
    """The part of the inside that rises from the ground as a band of steady width, followed row by row from the bottom."""
    h, w = fill.shape
    out = np.zeros_like(fill)
    rows = np.nonzero(fill.any(1))[0]
    if not len(rows):
        return out
    base = rows.max()
    foot = base - (base - rows.min()) * FOOT
    below, gap = [], 0
    for y in range(base, -1, -1):
        here = []
        for a, b in runs(fill[y]):
            refs = [ref for pa, pb, ref in below if a <= pb + 2 and b >= pa - 2]
            ref = min(refs) if refs else None
            if ref is None or b - a > max(WIDEN[0] * ref, ref + WIDEN[1]):
                #--- Over the ground anything may start the trunk; above it, a span wider than the trunk below is the crown.
                if y >= foot:
                    here.append((a, b, b - a))
                continue
            here.append((a, b, min(b - a, ref + CREEP)))
        for a, b, _ in here:
            out[y, a:b] = True
        if here:
            below, gap = here, 0
        else:
            gap += 1
            if gap > 3:
                break
    return out


def solid(fill_game, texture):
    """How solid the paper is at game size, 0..1: all the inside, or the trunk fading out under the crown."""
    if texture not in CROWNED:
        return fill_game.astype(np.float32)
    t = trunk(fill_game).astype(np.float32)
    #--- Faded down from the crown only: the trunk's sides are inside his outline already, its foot on the ground.
    k = np.concatenate([np.zeros(FADE), np.linspace(1, 0, FADE + 1)[1:]])
    k /= k.sum()
    padded = np.pad(t, ((FADE, FADE), (0, 0)), mode='edge')
    soft = np.apply_along_axis(lambda col: np.convolve(col, k, 'same'), 0, padded)[FADE:-FADE]
    return t * np.clip(soft, 0, 1)


def printed(a, f, colour, inner):
    """Pen alone outside, its coverage as alpha; inside, the inner print opaque; between, the two blended by f."""
    A = a * (1 - f) + f
    rgb = (colour * (a * (1 - f))[..., None] + inner * f[..., None]) / np.maximum(A, 1e-6)[..., None]
    return Image.fromarray(np.dstack([np.round(np.clip(rgb, 0, 255)), np.round(A * 255)]).astype(np.uint8), 'RGBA')


def weight(f_game, shape, height):
    """The solid brought to another size: round 5's inside kept a stroke inside his line, times the fade."""
    hard = r5.up(f_game > 0, shape, height) if shape[0] > f_game.shape[0] else r5.grow(f_game > 0, 1, shrink=True)
    soft = np.asarray(Image.fromarray(np.round(f_game * 255).astype(np.uint8)).resize(shape[::-1], Image.BILINEAR), np.float32) / 255
    return hard * soft


def prints(a, c, f, colour, paper):
    """The papel print and the natural one of the same cut."""
    papel = NEGRO * a[..., None] + PAPEL * (1 - a[..., None])
    return printed(a, f, NEGRO, papel), printed(a, f, colour, c * 255)


def aligned(im, old):
    """Into the canvas of the texture it replaces, its foot where the old one's was, so no placement moves."""
    if im.size == old.size:
        return im
    foot = lambda x: np.nonzero(np.asarray(x)[int(x.height * 0.85):, :, 3].mean(0) > 127)[0].mean()
    dx = round(foot(old) - foot(im))
    canvas = Image.new('RGBA', old.size, (0, 0, 0, 0))
    canvas.paste(im, (dx, old.height - im.height))
    return canvas


def main():
    game_out = '--game' in sys.argv
    only = set(a for a in sys.argv[1:] if not a.startswith('--'))
    os.makedirs(OUT + 'natural/', exist_ok=True)
    for row in r5.ROWS:
        texture, name = row[0], row[1]
        if not (CROWNED | WHOLE) & {texture} or only and not {texture, name} & only:
            continue
        d = r5.cut(row)
        height, a, c, lift, game = d['height'], d['a'], d['c'], d['lift'], d['game']
        f_game = solid(d['fill_game'], texture)
        mine, nat = prints(lift, c, weight(f_game, lift.shape, height), d['colour'], d['paper'])
        mine.save(OUT + name + '.png')
        nat.save(OUT + 'natural/' + name + '.png')
        small = round(height * SMALL)
        s = r5.pen_at(a, small, d['floor'])
        sp, sn = prints(s, r5.resized(c, s.shape), weight(f_game, s.shape, height), d['colour'], d['paper'])
        sp.save(OUT + f'{name}_{small}.png')
        sn.save(OUT + f'natural/{name}_{small}.png')
        rounds = [(label, Image.open(path).convert('RGBA')) for label, path in
                  (('round 3  round3/', nc.OUT + name + '.png'), ('round 5  round5/', r5.OUT + name + '.png')) if os.path.exists(path)]
        nc.preview(name, rounds + [('round 6  round6/', mine), ('round 6  round6/natural/', nat)], max(height, 240), OUT)
        line = f'{texture:9s} {name:15s} {mine.width}x{mine.height}, small {sp.width}x{small}, solid {(f_game > 0.5).mean():.0%}'
        if game_out:
            g, _ = prints(game, r5.resized(c, game.shape), weight(f_game, game.shape, height), d['colour'], d['paper'])
            #--- A new drawing has no texture to keep the size and foot of.
            old = Image.open(pictures.path(texture)).convert('RGBA') if os.path.exists(pictures.path(texture)) else g
            g = aligned(g, old)
            g.save(pictures.path(texture))
            line += f', game {g.width}x{g.height} (was {old.width}x{old.height})'
        print(line)


if __name__ == '__main__':
    main()
