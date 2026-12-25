"""The farm windmill, a molino de viento as every Cuban potrero has one: a lattice tower drawn in pen, and his dorados (round 4, pen negro
and papel inside) as the wheel's blades and the tail vane.

The tower and the wheel's iron are ballpen drawings (art/ballpen/BP376WINDTOWER.json, BP377WINDIRON.json); his fish are laid on them here,
so the game textures are composites and not in art/ballpen.json:
- BP378WINDMILL: the tower, the vane boom and a dorado riding it as the vane, tail in and head out, as a vane is broadest at its end.
- BP379WINDWHEEL: dorados round a hub, tails in and heads out, the two iron rings over them; a still with Spin turns it about its middle.
- BP380WINDWHEEL8: the same wheel with 8 dorados, for the farm's windmill by the bohío.
Change this and rerun it, never the JSON or the PNGs:
    py tools/ballpen/windmill.py
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, r1
import build

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
ART = os.path.join(ROOT, 'art', 'ballpen')
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
DORADO = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round4\dorado.png'

#--- The tower's sheet, and the hub in it: the level puts the wheel's middle here.
TOWER_W, TOWER_H = 540, 560
HUB = (150, 112)
#--- The wheel's sheet is square, its middle the hub; blades from the hub's rim out to R.
WHEEL = 268
R, HUB_R = 124, 22


def tower(seed):
    """Four legs seen two at a time, tapering to the head; girts and crossed braces between them; a ladder up one leg, the pump rod down
    the middle as a ribbed conduit; footings; the gearbox behind the hub and the vane's boom out to the east."""
    hx, hy = HUB
    top, foot = hy + 18, TOWER_H - 10
    half = lambda y: 12 + (y - top) / (foot - top) * 70

    def legs(y):
        return hx - half(y), hx + half(y)

    ops = []
    #--- The pump rod first, so the braces cross over it.
    ops.append({'Op': 'tube', 'Spine': [[hx, hy + 20], [hx, foot - 6]], 'Width': 5, 'Ribs': 0.6, 'Style': 'rib', 'Bands': [0.55]})
    levels = [top, top + 70, top + 160, top + 270, foot]
    for a, b in zip(levels, levels[1:]):
        (al, ar), (bl, br) = legs(a), legs(b)
        ops.append({'Op': 'tube', 'Spine': [r1([al + 2, a + 3]), r1([br - 2, b - 3])], 'Width': 3, 'Ribs': 0, 'Contour': 1.0})
        ops.append({'Op': 'tube', 'Spine': [r1([ar - 2, a + 3]), r1([bl + 2, b - 3])], 'Width': 3, 'Ribs': 0, 'Contour': 1.0})
    for y in levels[1:-1]:
        l, r = legs(y)
        ops.append({'Op': 'tube', 'Spine': [r1([l, y]), r1([r, y])], 'Width': 4, 'Ribs': 0, 'Contour': 1.1})
    #--- The legs, angle iron, grooved like his pipes; riveted where the girts meet them.
    for s in (-1, 1):
        ops.append({'Op': 'tube', 'Spine': [r1([hx + s * half(top), top]), r1([hx + s * half(foot), foot])], 'Width': [6, 8], 'Style': 'groove', 'Ribs': 0.5,
                    'Hi': 0.9})
        ops.append({'Op': 'rivets', 'Path': [r1([hx + s * half(y), y]) for y in levels[1:-1]], 'Spacing': 200, 'R': 2.0})
    #--- The ladder up the east leg.
    ops.append({'Op': 'track', 'Path': [r1([hx + half(foot) - 14, foot - 4]), r1([hx + half(top + 40) - 2, top + 40])], 'Width': 9, 'Rung': 9})
    #--- Footings, a block of stone under each leg.
    for s in (-1, 1):
        x = hx + s * half(foot)
        ops.append({'Op': 'form', 'Points': [[x - 13, foot - 8], [x + 13, foot - 8], [x + 15, TOWER_H - 1], [x - 15, TOWER_H - 1]], 'Sharp': True, 'Hi': 0.6})
    #--- The platform under the head.
    ops.append({'Op': 'tube', 'Spine': [[hx - 36, top + 2], [hx + 36, top + 2]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.8})
    #--- The vane's boom, east from behind the hub, braced back to the head.
    ops.append({'Op': 'tube', 'Spine': [[hx + 8, hy], [hx + 330, hy - 8]], 'Width': [8, 5], 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.9})
    ops.append({'Op': 'tube', 'Spine': [[hx + 18, hy + 16], [hx + 190, hy - 3]], 'Width': 3, 'Ribs': 0, 'Contour': 1.0})
    #--- The gearbox behind the hub.
    ops.append({'Op': 'form', 'Points': [[hx - 20, hy - 16], [hx + 30, hy - 18], [hx + 32, hy + 18], [hx - 20, hy + 20]], 'Sharp': True, 'Hi': 0.8})
    return {'Size': [TOWER_W, TOWER_H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def circle(c, r, n=72):
    return [r1([c + r * math.cos(t), c + r * math.sin(t)]) for t in np.linspace(0, 2 * math.pi, n + 1)]


def iron(seed):
    """What holds the blades, laid over them: two rings, the arms out to the outer one, and the hub as the flower sheet's eye."""
    c = WHEEL / 2
    ops = []
    for k in range(6):
        t = k * math.pi / 3 + 0.26
        ops.append({'Op': 'tube', 'Spine': [r1([c + 14 * math.cos(t), c + 14 * math.sin(t)]), r1([c + (R - 18) * math.cos(t), c + (R - 18) * math.sin(t)])],
                    'Width': 3, 'Ribs': 0, 'Contour': 1.0})
    ops.append({'Op': 'tube', 'Spine': circle(c, R - 18), 'Width': 4, 'Ribs': 0, 'Contour': 1.1})
    ops.append({'Op': 'tube', 'Spine': circle(c, R * 0.52), 'Width': 4, 'Ribs': 0, 'Contour': 1.1})
    ops.append({'Op': 'port', 'At': [c, c], 'R': HUB_R - 4, 'Ribbed': True})
    return {'Size': [WHEEL, WHEEL], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def fish(length):
    """His dorado, head to the left, reduced smooth to a length in pixels; the pen lifted back a little where reducing greyed it."""
    im = Image.open(DORADO).convert('RGBA')
    h = round(im.height * length / im.width)
    im = im.resize((length, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    a[..., 3] = np.clip(a[..., 3] / 0.85, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def wheel(iron_im, blades):
    """The blades round the hub, each a dorado laid tail in and head out, a little narrowed for the blade's pitch, then the iron over them."""
    out = Image.new('RGBA', (WHEEL, WHEEL), (0, 0, 0, 0))
    c = WHEEL / 2
    blade = fish(R - HUB_R + 6)
    blade = blade.resize((blade.width, round(blade.height * 0.82)), Image.LANCZOS)
    for k in range(blades):
        t = 2 * math.pi * k / blades
        #--- Head outward: the picture's left turned to point along t.
        turned = blade.rotate(math.degrees(t) - 180, resample=Image.BICUBIC, expand=True)
        mid = (HUB_R - 4 + R) / 2
        x, y = c + mid * math.cos(t) - turned.width / 2, c - mid * math.sin(t) - turned.height / 2
        out.alpha_composite(turned, (round(x), round(y)))
    out.alpha_composite(iron_im)
    return out


def windmill(tower_im):
    """The tower with a dorado riding the end of the boom as the vane, turned so its tail is at the wheel and its broad head out at the end."""
    out = tower_im.copy()
    vane = fish(250).transpose(Image.FLIP_LEFT_RIGHT)
    hx, hy = HUB
    out.alpha_composite(vane, (hx + 132, hy - 6 - vane.height // 2))
    return out


def main():
    write('BP376WINDTOWER', dict({'Note': "The windmill's lattice tower, drawn bare; BP378WINDMILL is it with his dorado as the vane (tools/ballpen/windmill.py)."},
                                 **tower(3761)))
    write('BP377WINDIRON', dict({'Note': "The wheel's rings, arms and hub, laid over his dorados in BP379WINDWHEEL (tools/ballpen/windmill.py)."}, **iron(3771)))
    t = build.draw('BP376WINDTOWER', ART)
    i = build.draw('BP377WINDIRON', ART)
    windmill(t).save(pictures.place('BP378WINDMILL.png'))
    wheel(i, 14).save(pictures.place('BP379WINDWHEEL.png'))
    wheel(i, 8).save(pictures.place('BP380WINDWHEEL8.png'))
    build.register(['BP378WINDMILL', 'BP379WINDWHEEL', 'BP380WINDWHEEL8'], {'BP378WINDMILL': True, 'BP379WINDWHEEL': True, 'BP380WINDWHEEL8': True})


if __name__ == '__main__':
    main()
