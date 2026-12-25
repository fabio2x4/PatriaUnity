"""His dorado (round5 dorado_400, 2026-11-30) as a swimming creature's sprite sheets, made as the bee-cat's are (beecat.py): layers laid
over one another at the same cell, each on its own clock, which the game's Swimmer runs faster the harder it swims.

Nothing is drawn: every frame is his pen and paper, moved. The cut is already at game size (400 tall), so it is baked 1:1, never shrunk.
- Body: one beat of the tail. A wave runs from behind the head to the tail, growing as it goes; each cross-section turns with the
  spine so the body bends rather than shears; the tail fin is foreshortened at either end of its sweep (seen turning away from us);
  the pectoral fin fans on its root in the same beat.
- Fins: the pelvic fin hanging under the belly, lifted off the body and swung on its root, the tip trailing, on a slower clock.
A lifted piece's soft edge stays in the layer under it too, so no seam opens when it moves.
Writes DoradoBody.png, DoradoFins.png and Dorado.sheet.json to Content/Images; dorado.gif and dorado_frames.png to cutouts/animated.
Run: py tools/drawings/dorado.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import animate
import beecat
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

SRC = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\dorado_400.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'Dorado'
#--- Room round the cut (left, top, right, bottom) so the tail and the fins never leave the cell.
PAD = (12, 30, 30, 36)
#--- All below in his pixels (the cut is 861 x 400, head to the west). The wave: where it starts behind the head, the tail's tip, the
#--- spine's height, its height at the tip (pixels either way), how much of a wavelength the body holds.
WAVE_FROM, WAVE_TO, SPINE_Y = 250, 861, 192
AMP, WAVES, GROW = 15.0, 0.7, 1.7
#--- The tail fin: from the peduncle east, foreshortened by this share at either end of the sweep.
PEDUNCLE, TAIL_SHORT = 712, 0.30
#--- The pectoral fin on the flank: its outline, root, fan either way (degrees) and fold toward the root, behind the tail's beat.
PECTORAL = [(165, 215), (195, 200), (260, 200), (330, 208), (340, 222), (305, 240), (260, 256), (205, 266), (172, 250)]
PECTORAL_ROOT, PECTORAL_FAN, PECTORAL_FOLD, PECTORAL_LAG = (180, 224), 6.0, 0.07, 0.2
BODY_FRAMES = 16
#--- The pelvic fin under the belly, lifted as a leg is in beecat.py.
PELVIC = dict(hip=(200, 297), still=14, free=100, swing=8.0, phase=0.0, trail=0.15,
              poly=[(178, 297), (224, 293), (234, 302), (260, 318), (270, 334), (282, 366), (294, 396), (274, 399), (238, 372), (198, 336), (184, 316)])
FIN_FRAMES = 12
#--- Points the game uses, his pixels: the middle it swims by, the mouth, the box a blow lands in.
CENTRE = (420, 195)
MOUTH = (8, 255)
BODY = (0, 40, 861, 300)


def at(p):
    return (p[0] + PAD[0], p[1] + PAD[1])


def smooth(k):
    k = np.clip(k, 0, 1)
    return k * k * (3 - 2 * k)


def padded():
    im = Image.open(SRC).convert('RGBA')
    l, t, r, b = PAD
    canvas = Image.new('RGBA', (im.width + l + r, im.height + t + b), (0, 0, 0, 0))
    canvas.paste(im, (l, t))
    a = np.asarray(canvas, np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return a


def wave(x, u):
    """The spine's offset at canvas column x and phase u, and its slope."""
    x0, x1 = at((WAVE_FROM, 0))[0], at((WAVE_TO, 0))[0]
    s = np.clip((x - x0) / (x1 - x0), 0, 1)
    k = smooth(s) ** GROW
    th = 2 * np.pi * (u - WAVES * s)
    d = AMP * k * np.sin(th)
    #--- The slope by a small step, enough for the turn of each cross-section.
    s2 = np.clip((x + 1 - x0) / (x1 - x0), 0, 1)
    d2 = AMP * smooth(s2) ** GROW * np.sin(2 * np.pi * (u - WAVES * s2))
    return d, d2 - d


def body_at(img, u, pectoral):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yc = at((0, SPINE_Y))[1]
    #--- A point on the bent spine at s, n from it along its normal, is seen at (s - n sin, yc + d + n cos): walked back twice.
    s = xx
    for _ in range(2):
        d, slope = wave(s, u)
        phi = np.arctan(slope)
        n = (yy - yc - d) / np.cos(phi)
        s = xx + n * np.sin(phi)
    sx, sy = s, yc + n
    #--- The tail fin seen turning away at either end of its sweep: shortened toward the peduncle.
    px = at((PEDUNCLE, 0))[0]
    tail_u = u - WAVES
    short = 1 - TAIL_SHORT * np.sin(2 * np.pi * tail_u) ** 2
    k = smooth((sx - px) / 40.0)
    sx = np.where(sx > px, px + (sx - px) / (1 - (1 - short) * k), sx)
    #--- The pectoral fin fans on its root, behind the beat.
    weight, rx, ry = pectoral
    v = math.sin(2 * math.pi * (u - PECTORAL_LAG))
    a = -math.radians(PECTORAL_FAN) * v * animate.here(weight, sx, sy)
    c, sn = np.cos(a), np.sin(a)
    dx, dy = sx - rx, sy - ry
    fold = 1 + PECTORAL_FOLD * abs(v) * animate.here(weight, sx, sy)
    sx, sy = rx + (dx * c - dy * sn) * fold, ry + dx * sn + dy * c
    return animate.sample(img, sx, sy)


def main():
    os.makedirs(OUT, exist_ok=True)
    a = padded()
    h, w = a.shape[:2]
    #--- The pelvic fin lifted off, its soft edge left in the body as well.
    beecat.PAD = PAD
    fin, body = beecat.lift(a, PELVIC['poly'], 2)
    pm = animate.soft((w, h), [[at(p) for p in PECTORAL]], 16)
    rx, ry = at(PECTORAL_ROOT)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pm = pm * np.clip((np.hypot(xx - rx, yy - ry) - 12) / 110, 0, 1)
    bodies = [beecat.picture(body_at(body, k / BODY_FRAMES, (pm, rx, ry))) for k in range(BODY_FRAMES)]
    fins = [beecat.picture(beecat.leg_at(fin, PELVIC, k / FIN_FRAMES)) for k in range(FIN_FRAMES)]
    cell = bodies[0].size
    beecat.sheet(bodies, 4).save(pictures.place(PREFIX + 'Body.png'))
    beecat.sheet(fins, 4).save(pictures.place(PREFIX + 'Fins.png'))
    g = lambda p: [float(at(p)[0]), float(at(p)[1])]
    x0, y0 = g(BODY[:2])
    x1, y1 = g(BODY[2:])
    doc = {
        'Note': 'Written by tools/drawings/dorado.py; cell pixels from a cell\'s top left. Layers draw in order over one another.',
        'Cell': list(cell),
        #--- His drawing faces west; the game flips it to swim east.
        'Faces': -1,
        'Layers': [{'Name': 'Fins', 'Texture': PREFIX + 'Fins', 'Columns': 4, 'Frames': FIN_FRAMES, 'Clock': 'Fins'},
                   {'Name': 'Body', 'Texture': PREFIX + 'Body', 'Columns': 4, 'Frames': BODY_FRAMES, 'Clock': 'Tail'}],
        'Centre': g(CENTRE), 'Mouth': g(MOUTH), 'Body': [x0, y0, x1 - x0, y1 - y0],
        #--- Beats a second, gliding and flat out; cruising is a third of the way.
        'Tail': {'Glide': 0.3, 'Dash': 3.4}, 'Fins': {'Glide': 0.45, 'Dash': 1.6},
    }
    with open(pictures.rig(PREFIX + '.sheet.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    animate.register([PREFIX + 'Body', PREFIX + 'Fins'])
    print('cell', cell, 'body', len(bodies), 'fins', len(fins))
    combo = [Image.alpha_composite(fins[k % FIN_FRAMES], bodies[k]) for k in range(BODY_FRAMES)]
    beecat.sheet(combo, 4).save(os.path.join(OUT, 'dorado_frames.png'))
    beecat.preview(fins, bodies, os.path.join(OUT, 'dorado.gif'), wing_hz=1.4, leg_hz=0.7)


if __name__ == '__main__':
    main()
