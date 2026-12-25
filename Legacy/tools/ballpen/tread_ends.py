"""L3's old treads worn round where they end at a dip or a crack (Fabio, 2026-12-14: "redraw the square tread ends at the dips' edges").

The PR049 treads beside L3's dips (dips.py) and the crack at 17020 stopped in a straight cut; sunk into a dip, the view showed both halves
ending square at each lip. Each end here thins to his line over its last TAPER pixels, rounded as a top face going over an edge, a pen
contour along the new edge: the far half from above, the near half from below, so the two still meet on his line.

Reads the PR049 pictures (never its own), writes BP1878-BP1881 into Content/Images and points the level's treads at them:
    py tools/ballpen/tread_ends.py
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')

#--- (tread number, new number, which ends): W the west end, E the east end.
TREADS = [(14, 1878, 'E'), (16, 1879, 'WE'), (17, 1880, 'WE'), (18, 1881, 'WE')]
TAPER = 56
INK = np.array([20, 17, 14], float)


def worn(path, half, ends):
    """The half's picture with each named end thinned to his line: far keeps what is within reach above it, near below it."""
    im = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    a = im[..., 3] > 40
    cols = np.nonzero(a.any(0))[0]
    c0, c1 = cols[0], cols[-1]
    h = im.shape[0]
    rows = np.arange(h)[:, None]
    out = im.copy()
    for end in ends:
        for k in range(TAPER):
            c = c0 + k if end == 'W' else c1 - k
            col = a[:, c]
            if not col.any():
                continue
            #--- His line in this column: the far half's lowest ink, the near half's highest.
            line = np.nonzero(col)[0][-1] if half == 'FAR' else np.nonzero(col)[0][0]
            full = col.sum()
            u = (k + 0.5) / TAPER
            allow = max(1.5, full * np.sqrt(1.0 - (1.0 - u) ** 2))
            dist = (line - rows[:, 0]) if half == 'FAR' else (rows[:, 0] - line)
            keep = np.clip(allow - dist + 0.5, 0.0, 1.0)
            keep[dist < 0] = 1.0
            out[:, c, 3] = im[:, c, 3] * keep
            #--- The new edge drawn in pen, where the face was cut back.
            if allow < full - 0.5:
                edge = np.clip(1.0 - np.abs(dist - (allow - 1.0)) / 1.3, 0.0, 1.0) * (keep > 0)
                out[:, c, :3] = out[:, c, :3] * (1 - 0.85 * edge[:, None]) + INK * 0.85 * edge[:, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def lay(names):
    text = io.open(LEVEL, encoding='utf-8', newline='').read()
    for n, new, _ in TREADS:
        for half in ('FAR', 'NEAR'):
            text = text.replace(f'"TextureName": "PR049TREAD{n}{half}"', f'"TextureName": "BP{new}TREAD{n}{half}"')
    json.loads(text)
    io.open(LEVEL, 'w', encoding='utf-8', newline='').write(text)


def main():
    names = []
    for n, new, ends in TREADS:
        for half in ('FAR', 'NEAR'):
            name = f'BP{new}TREAD{n}{half}'
            worn(pictures.place(f'PR049TREAD{n}{half}.png'), half, ends).save(pictures.place(name + '.png'))
            names.append(name)
    build.register(names, {})
    lay(names)
    print('wrote', ' '.join(names))


if __name__ == '__main__':
    main()
