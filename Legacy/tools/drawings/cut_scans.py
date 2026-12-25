"""Fabio's new scans cut out of their paper, and printed filled with ink_cutouts.py's setup.

Cut: the 1200dpi scan cropped and reduced, white keyed to alpha with the pen's colour kept, islands of dirt dropped,
written to cutouts/<name>.png - the input ink_cutouts.py reads.
Filled: pen solid negro, papel inside the drawing, gaps clear, written to cutouts/filled/<name>.png.
Run: py tools/drawings/cut_scans.py [name ...] [--preview DIR]   (--preview also writes each filled print over teal)
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from ink_cutouts import SRC, FILLED, darkness, ink, grow, labels, body, compose

Image.MAX_IMAGE_PIXELS = None
SCANS = 'C:/Users/Fabio/OneDrive/SHARED LOOT/My Drawings Vol.2/'
REDUCE = 4      # 1200dpi scans to the size of the other cut-outs
FLOOR = 0.05    # paper coverage keyed to clear
SMALLEST = 3000 # half-size px of papel a filled region needs, or it is a loose mark's own closing

# Cut-out, scan, crop (x0, y0, x1, y1 as fractions), link radius and smallest island kept (reduced px),
# outline threshold, closing radius (half-size px), points of enclosed sky kept clear (fractions of the cut-out),
# and whether a body runs off the page's left and bottom, filled by rows (Martí's coat).
SHEET = [
    ('marti', '2026-10-24_201316S.jpg', (0.0, 0.10, 0.92, 0.985), 18, 4000, 0.25, 6, [], True),
    ('flower_machine', 'Document_2026-10-24_232928.jpg', (0.26, 0.10, 0.71, 0.975), 18, 4000, 0.25, 6, [(0.64, 0.10), (0.72, 0.10)], False),
]


def cut(name, scan, crop, link, keep):
    im = Image.open(SCANS + scan).convert('RGB')
    W, H = im.size
    im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H))).reduce(REDUCE)
    c = np.asarray(im, np.float32) / 255
    #--- Colour to alpha from white: the channel furthest from paper sets coverage.
    a = np.clip(((1 - c).max(axis=2) - FLOOR) / (1 - FLOOR), 0, 1)
    rgb = np.clip(1 - (1 - c) / np.maximum(a[..., None], 1e-3), 0, 1)
    #--- Strokes linked within the radius are one drawing; small islands are dirt. Labelled on a coarse grid, so it stays quick.
    pen = a > 0.12
    g = 6
    h, w = pen.shape
    cells = np.pad(pen, ((0, -h % g), (0, -w % g))).reshape(-(-h // g), g, -(-w // g), g).sum(axis=(1, 3))
    near = Image.fromarray(((cells > 0) * 255).astype(np.uint8))
    for _ in range(link // g):
        near = near.filter(ImageFilter.MaxFilter(3))
    lab, n = labels(np.asarray(near) > 127)
    sizes = np.bincount(lab.ravel(), weights=cells.ravel(), minlength=n + 1)[1:]
    good = np.zeros(n + 1, bool)
    good[1:] = sizes >= keep
    #--- Only the dropped islands are cleared, so the drawing's own edge is never cut into cells.
    kept = ~np.repeat(np.repeat((lab > 0) & ~good[lab], g, 0), g, 1)[:h, :w]
    a = a * kept
    ys, xs = np.nonzero(pen & kept)
    t, b, l, r = max(0, ys.min() - 12), min(h, ys.max() + 13), max(0, xs.min() - 12), min(w, xs.max() + 13)
    out = Image.fromarray(np.round(np.dstack([rgb * 255, a * 255])[t:b, l:r]).astype(np.uint8), 'RGBA')
    out.save(SRC + name + '.png')
    print(f'{name:15s} cut {out.width}x{out.height}, dropped {n - int(good.sum())} islands')


def coat(pen, h, w):
    """A body running off the page whose outline is too faint to close: each row from the left stroke to the right, steadied over nine rows."""
    p = pen.copy()
    p[:, :3] = False
    p[int(h * 0.43):int(h * 0.47), int(w * 0.44):int(w * 0.52)] = False   # the dash by his throat is not his outline
    y0 = int(h * 0.38)
    spans = []
    for y in range(y0, h):
        xs = np.nonzero(p[y])[0]
        spans.append((0 if y > h * 0.66 else xs.min(), xs.max()) if len(xs) else None)
    out = np.zeros_like(pen)
    for k, y in enumerate(range(y0, h)):
        near = [sp for sp in spans[max(0, k - 4):k + 5] if sp]
        if near:
            l, r = sorted(a for a, _ in near)[len(near) // 2], sorted(b for _, b in near)[len(near) // 2]
            out[y, l:r + 1] = True
        elif y > y0:
            out[y] = out[y - 1]   # a gap in the faint coast: carry the row above
    return out


def filled(name, thr, r, holes, edges, preview):
    im = Image.open(SRC + name + '.png').convert('RGBA')
    pen_full = ink(darkness(im))
    #--- Outline at half size by max, so faint thin lines stay unbroken.
    H, W = pen_full.shape
    h, w = H // 2, W // 2
    pen = (pen_full[:h * 2, :w * 2] > thr).reshape(h, 2, w, 2).any(axis=(1, 3))
    if edges:
        #--- The page's left edge below the shoulder, its bottom, and its right edge below the coast close the bust.
        left = np.nonzero(pen[:, :6].any(1))[0]
        pen[left.min():, :3] = True
        pen[-3:, :] = True
        right = np.nonzero(pen[:-3, -8:].any(1))[0]
        pen[right.min():, -3:] = True
    fill = body(pen, r, (0, 0, 1, 1), None)
    if edges:
        fill |= coat(pen, h, w)
    if holes:
        lab, _ = labels(fill & ~pen)
        for fx, fy in holes:
            k = lab[int(h * fy), int(w * fx)]
            if k and k != lab[0, 0]:
                fill &= lab != k
    #--- A loose mark closes on itself too (the dash by Martí's throat); only a figure's size of papel stays.
    lab, n = labels(fill)
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    small = sorted(sizes[1:][sizes[1:] < SMALLEST])
    fill &= (sizes >= SMALLEST)[lab] & (lab > 0)
    #--- Up to his size smoothly; papel reaches past the solid middle only under real ink, so loose strokes at an edge keep their gaps.
    inner = np.asarray(Image.fromarray((fill * 255).astype(np.uint8)).resize((w * 2, h * 2), Image.BILINEAR)) > 127
    fill_full = np.zeros((H, W), bool)
    fill_full[:h * 2, :w * 2] = grow(inner, 8, shrink=True) | (grow(inner, 2, shrink=True) & grow(pen_full[:h * 2, :w * 2] > 0.4, 3))
    out = compose(pen_full, fill_full.astype(np.float32))
    out.save(FILLED + name + '.png')
    if preview:
        bg = Image.new('RGBA', out.size, (70, 140, 150, 255))
        bg.alpha_composite(out)
        bg.convert('RGB').save(f'{preview}/{name}.png')
    print(f'{name:15s} filled {fill_full.mean():.0%}, {len(small)} loose bits of papel dropped (largest {small[-1] if small else 0} px), smallest kept {sizes[1:][sizes[1:] >= SMALLEST].min()} px')


def main():
    args = sys.argv[1:]
    preview = args[args.index('--preview') + 1] if '--preview' in args else None
    only = set(a for a in args if not a.startswith('--') and a != preview)
    for name, scan, crop, link, keep, thr, r, holes, edges in SHEET:
        if only and name not in only:
            continue
        cut(name, scan, crop, link, keep)
        filled(name, thr, r, holes, edges, preview)


if __name__ == '__main__':
    main()
