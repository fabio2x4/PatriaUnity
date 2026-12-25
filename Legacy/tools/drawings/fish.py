"""His fish trunk (2026-11-30): the fish held by its head, out of sight below, struggling to get free. Tail up, head down and missing,
exactly as he drew it. The game's `Hooked` creature bends it live, row by row along its spine; this script only prepares his pen.

From his drawing, all of it his pen and paper:
- FishTrunk: the whole fish at DENSITY x its game size. The loose faint sketch strokes beside the body are left out (KEEP_SKETCH
  brings them back): bent with the body, they read as ghosts.
- FishTrunkFin: the band of rows holding the side fin, baked as FRAMES frames of the fin fanning on its root (animate.py's
  turn and squeeze, the body under it still); the game swaps these rows in for the trunk's own as it draws.
- FishTrunk.hooked.json: sizes, the spine (its x for every strip of rows), the grip, the fin band, the struggle's tuning.
Run: py tools/drawings/fish.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import animate
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

SRC = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\fish trunk.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'FishTrunk'
#--- His full size to the game's: about 330 tall, twice Marti's height, on a 100 grid whose game size (15) is whole.
SCALE = 0.15
SNAP = 100
DENSITY = 3
#--- Game rows per strip the game bends as one.
STRIP = 2
KEEP_SKETCH = False
#--- The side fin: its outline (his pixels), its root to fan about, the rows of the band that carries it (on the grid, whole strips).
FIN = [(862, 655), (900, 612), (960, 597), (1040, 605), (1100, 640), (1140, 700), (1145, 760), (1120, 815), (1070, 860), (1010, 890),
       (950, 885), (905, 845), (880, 790)]
FIN_ROOT = (880, 760)
FIN_ROWS = (400, 1000)
FIN_FRAMES = 14
#--- Degrees it fans either way, and how much it folds toward its root at the far end of a beat.
FIN_TURN = 11.0
FIN_FOLD = 0.10


def body_mask(img):
    """The fish itself: the opaque body and fins in one piece, with a few pixels of their soft rim; the faint sketch strokes are not in it."""
    a = img[..., 3]
    solid = Image.fromarray(((a >= 0.98) * 255).astype(np.uint8))
    solid = solid.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    h, w = a.shape
    ImageDraw.floodfill(solid, (w // 2, h // 2), 128)
    main = (np.asarray(solid) == 128)
    rim = Image.fromarray((main * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(rim, np.float32) / 255.0


def spine(d, keep):
    """The middle of the body for every strip, in game pixels from the left: the body's own extent row by row, fin left out,
    smoothed over a long reach so the spine bends as the fish does and not with every scale."""
    fin = d.mask([FIN], 0) > 0.5
    body = (keep > 0.5) & ~fin
    h = body.shape[0]
    mid = np.full(h, np.nan)
    for y in range(h):
        xs = np.where(body[y])[0]
        if len(xs) > 10:
            mid[y] = (xs.min() + xs.max()) / 2.0
    ok = ~np.isnan(mid)
    mid = np.interp(np.arange(h), np.where(ok)[0], mid[ok])
    k = np.exp(-0.5 * (np.arange(-240, 241) / 80.0) ** 2)
    pad = np.concatenate([np.full(240, mid[0]), mid, np.full(240, mid[-1])])
    mid = np.convolve(pad, k / k.sum(), 'valid')
    rows = round(h * SCALE)
    return [round(float(mid[min(h - 1, int((i * STRIP + STRIP / 2) / SCALE))]) * SCALE, 2) for i in range(rows // STRIP)]


def fin_frames(d):
    """The fin fanning on its root over a loop: a turn, and a fold toward the root at either end of the beat."""
    weight = d.mask([FIN], 30)
    rx, ry = FIN_ROOT

    def warp(u):
        s = np.sin(2 * np.pi * u)
        return [d.turn(FIN_ROOT, np.radians(FIN_TURN) * s, weight),
                d.squeeze(FIN_ROOT, (1, 0), 260, 260 * FIN_FOLD * abs(s), weight)]

    y0, y1 = (v + d.offset[1] for v in FIN_ROWS)
    W = d.size[0]
    D = DENSITY
    cw, ch = round(W * SCALE) * D, round((y1 - y0) * SCALE) * D
    cols = max(1, min(FIN_FRAMES, 4096 // cw))
    rows = -(-FIN_FRAMES // cols)
    sheet = Image.new('RGBA', (cols * cw, rows * ch), (0, 0, 0, 0))
    for k in range(FIN_FRAMES):
        full = np.zeros_like(d.img)
        g0, g1 = max(0, y0 - SNAP), min(d.size[1], y1 + SNAP)
        full[g0:g1] = d.warped(warp(k / FIN_FRAMES), (0, g0, W, g1))
        small = d.shrink(full, SCALE * D)
        cy = round(y0 * SCALE) * D
        sheet.paste(small.crop((0, cy, cw, cy + ch)), ((k % cols) * cw, (k // cols) * ch))
    sheet.save(pictures.place(PREFIX + 'Fin.png'))
    print(PREFIX + 'Fin', FIN_FRAMES, 'frames', cw, 'x', ch)
    return {'Texture': PREFIX + 'Fin', 'Rows': [round(y0 * SCALE), round(y1 * SCALE)], 'Frames': FIN_FRAMES, 'Columns': cols,
            'Period': 1.7, 'Busy': 0.32}


def main():
    os.makedirs(OUT, exist_ok=True)
    d = animate.Drawing(SRC, SCALE, snap=SNAP)
    keep = body_mask(d.img)
    if not KEEP_SKETCH:
        d.img *= keep[..., None]
    base = d.shrink(d.img, SCALE * DENSITY)
    base.save(pictures.place(PREFIX + '.png'))
    print(PREFIX, base.size)
    a = d.img[..., 3]
    bottom = int(np.where(a.max(1) > 0.5)[0].max())
    doc = {
        'Note': 'Written by tools/drawings/fish.py; game pixels from the picture\'s top left.',
        'Texture': PREFIX,
        'Density': DENSITY,
        'Size': [round(d.size[0] * SCALE), round(d.size[1] * SCALE)],
        'Strip': STRIP,
        'Spine': spine(d, keep),
        #--- Where his hand holds it: the cut at the head, on the spine.
        'Grip': round(bottom * SCALE),
        'Bands': [fin_frames(d)],
        #--- The struggle: degrees at the tail for the arch in the picture's plane, the flex toward and away from us, the roll about its
        #--- length; beats a second while it fights; seconds it fights and rests; how quick its flesh is (Hz at the grip, at the tail).
        'Struggle': {'Arch': 16, 'Flex': 52, 'Roll': 38, 'Beat': [2.6, 4.2], 'Fight': [0.9, 2.4], 'Rest': [1.4, 3.6], 'Near': 360,
                     'Quick': [7.0, 4.2], 'Damping': 0.32},
    }
    with open(pictures.rig(PREFIX + '.hooked.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    animate.register([PREFIX, PREFIX + 'Fin'])
    print('grip', doc['Grip'], 'size', doc['Size'], 'strips', len(doc['Spine']))


if __name__ == '__main__':
    main()
