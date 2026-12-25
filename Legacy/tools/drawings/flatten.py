"""The albedo of a picture the game lights in relief as it turns (PMGuanabo2x4/WorldObjects/ReliefPicture.cs): its broad drawn light and
shade divided out, gently, so it does not turn round with the picture; every stroke, mark and colour stays, and the alpha is untouched.
Writes Content/Images/<name>Flat.png beside the picture; the game takes it by that name. His own drawings keep their pixels: only their
broad light is evened, never a stroke redrawn.
    py tools/drawings/flatten.py [name ...]
    then add the <name>Flat.png entries to Content.mgcb (this script does it) and build the game.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
from pen import blur as soften

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
MGCB = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Content.mgcb')

#--- name: (blur as a share of the picture's size, strength): how broad a light counts as drawn light, and how much of it is taken out.
PICTURES = {
    'HeadMillBall': (0.1, 1.0),
    'HeadMillBallCracked': (0.1, 1.0),
    'Rock01': (0.1, 1.0),
    #--- L6's tumbling rocks and boulder (Rockfall), our own pen drawings: their light lifted a little less, the hatching is their stone.
    'BP1433ROCKFALLA': (0.12, 0.8),
    'BP1434ROCKFALLB': (0.12, 0.8),
    'BP1435ROCKFALLC': (0.12, 0.8),
    'BP1436BOULDERROLL': (0.12, 0.8),
    #--- L4's toppling trunks (Topples): their shaded east side lifted so the live light can come from above when they lie.
    'BP477DEADFALL': (0.03, 0.9),
    'BP641JAMTRUNK': (0.03, 0.9),
}


def blur(field, weight, sigma):
    """A blur of field over the picture's shape only, so the clear outside never darkens its edge."""
    return soften(field * weight, sigma) / np.maximum(soften(weight, sigma), 1e-3)


def flatten(name, share, strength):
    im = Image.open(pictures.place(name + '.png')).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255.0
    rgb, alpha = a[..., :3], a[..., 3]
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    inside = (alpha > 0.5).astype(np.float32)
    broad = blur(lum, inside, share * max(im.size))
    mean = float((lum * inside).sum() / max(1.0, inside.sum()))
    gain = (mean / np.maximum(broad, 0.04)) ** strength
    out = np.clip(rgb * gain[..., None], 0, 1)
    pixels = np.dstack([out, alpha])
    Image.fromarray((pixels * 255 + 0.5).astype(np.uint8), 'RGBA').save(pictures.place(name + 'Flat.png'))
    return name + 'Flat'


def register(names):
    """Each <name>Flat.png in Content.mgcb with the same settings as the picture it is made from."""
    text = open(MGCB, encoding='utf-8').read()
    added = []
    for n in names:
        key = f'#begin {pictures.rel(n)}'
        if key in text:
            continue
        src = f'#begin {pictures.rel(n[:-4])}\n'
        start = text.index(src)
        block = text[start:text.index('/build:', start)]
        text = text.rstrip('\n') + '\n\n' + block.replace(src, key + '\n') + f'/build:{pictures.rel(n)}\n'
        added.append(n)
    with open(MGCB, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    return added


if __name__ == '__main__':
    names = sys.argv[1:] or list(PICTURES)
    made = [flatten(n, *PICTURES[n]) for n in names]
    print('wrote', ', '.join(made), '; registered', ', '.join(register(made)) or 'none new')
