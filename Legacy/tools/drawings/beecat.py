"""BeeCat (Fabio, 2026-11-22): his half-bee half-cat ("Bee (4).jpg", the cake left out) as a flying creature's sprite sheets.

Nothing is drawn: every frame is his pen and paper, moved, cut as round 6 cuts (pen negro, paper papel inside, only the outside clear).
Two layers, each its own sheet, laid over each other at the same cell so the game runs them on their own clocks (his ask: the wings
faster, the legs a bit slower; the wings quicken with its speed):
- Body: the creature with its wings lifted off; each leg (the front pair, the middle pair, the two hind legs) and the hairs under the
  thorax dangle on one slow cycle, each a little behind the one in front, the tips trailing their hips.
- Wings: both wings as one (a bee's are hooked together), beating down from his pose and back, each frame smeared over its slice of the
  stroke so a fast beat reads as a blur. They only beat down over the body, so they never uncover what they hid.
A lifted piece's soft edge stays in the layer under it too, so no seam opens when it moves.
Writes BeeCatBody.png, BeeCatWings.png and BeeCat.sheet.json to Content/Images; bee_cat_cut.png, beecat.gif and beecat_frames.png to
cutouts/animated. Run: py tools/drawings/beecat.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import animate
import round5 as r5
from ink_cutouts import NEGRO, PAPEL
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

SCAN = 'previous imports/Bee (4).jpg'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'BeeCat'
#--- The crop of the page (fractions) and the cake cleared from it.
CROP = (0.118, 0.113, 0.875, 0.776)
CAKE = (0.5385, 0.6123, 0.7567, 0.7844)
#--- The cut's height at game size, which round 5 finds the inside at; the sheet prints at the same size (his ask: frames 500-1000).
HEIGHT = 880
ROW = ('BeeCat', 'bee_cat', SCAN, CROP, 1, HEIGHT, [], [CAKE], None)
#--- Room round the cut (left, top, right, bottom) so the wing tips never leave the cell.
PAD = (70, 20, 20, 20)

#--- All below in his cut's pixels (half the scan). Both wings as one: up from the outside along their lower edge over the abdomen,
#--- round their roots in the thorax and up the tall wing's back edge, short of the hairs.
WINGS = [(0, 0), (1140, 0), (1128, 905), (1095, 965), (1040, 985), (995, 1010), (975, 1080), (930, 1150), (870, 1190), (800, 1180),
         (700, 1160), (600, 1140), (520, 1135), (420, 1090), (300, 1000), (0, 820)]
#--- Where the wings are hinged, and the radius inside which their roots stay put, bending to the full stroke by ROOT_OUT.
HINGE = (975, 1045)
ROOT_IN, ROOT_OUT = 120, 420
#--- The beat: from his pose (the top of the stroke) down by STROKE degrees and back, the span foreshortened by SPAN at the bottom;
#--- WING_FRAMES frames, each the average of BLUR moments across its slice of the stroke.
STROKE, SPAN = 34.0, 0.10
WING_FRAMES, BLUR = 8, 6

#--- The legs: each piece's outline, hip, the radius it bends from (still inside `still`, whole by `free`), its swing either way in
#--- degrees, its place in the cycle (the front leads, the hind follow) and how far its tip trails its hip, both in cycles.
LEGS = [
    dict(name='front pair', hip=(1320, 1405), still=60, free=260, swing=6.0, phase=0.0, trail=0.12,
         poly=[(1275, 1420), (1390, 1398), (1480, 1430), (1600, 1520), (1690, 1640), (1600, 1730), (1420, 1730), (1300, 1560)]),
    dict(name='hairs', hip=(1185, 1435), still=25, free=200, swing=9.0, phase=0.08, trail=0.2,
         poly=[(1095, 1432), (1272, 1432), (1272, 1700), (1095, 1700)]),
    dict(name='middle pair', hip=(960, 1485), still=50, free=330, swing=6.5, phase=0.22, trail=0.12,
         poly=[(860, 1470), (1080, 1470), (1090, 1940), (850, 1940)]),
    dict(name='hind long', hip=(690, 1795), still=60, free=420, swing=4.5, phase=0.42, trail=0.1,
         poly=[(608, 1780), (775, 1780), (775, 2000), (740, 2200), (730, 2313), (560, 2313), (598, 2100), (604, 1900)]),
    dict(name='hind bent', hip=(545, 1775), still=55, free=330, swing=5.5, phase=0.55, trail=0.14,
         poly=[(470, 1758), (600, 1790), (600, 1900), (560, 2000), (500, 2120), (420, 2240), (250, 2240), (250, 2080), (330, 1990),
               (360, 1930), (420, 1850)]),
]
LEG_FRAMES = 12

#--- Points the game uses, his pixels: the middle it flies by (the thorax), the cat's mouth, the sting, the box a blow lands in.
CENTRE = (1200, 1230)
MOUTH = (1800, 1250)
STING = (310, 1950)
BODY = (250, 800, 1830, 1950)


def cut():
    """His drawing cut from the scan, printed papel at his size (half the 600dpi scan)."""
    d = r5.cut(ROW)
    fill = r5.up(d['fill_game'], d['lift'].shape, HEIGHT)
    return r5.printed(d['lift'], fill, NEGRO, PAPEL), d['lift'].shape[0]


def padded(im):
    """The cut on a canvas with room round it, premultiplied float."""
    l, t, r, b = PAD
    canvas = Image.new('RGBA', (im.width + l + r, im.height + t + b), (0, 0, 0, 0))
    canvas.paste(im, (l, t))
    a = np.asarray(canvas, np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return a


def at(p):
    return (p[0] + PAD[0], p[1] + PAD[1])


def lift(a, poly, feather):
    """A piece lifted out of `a`: the piece (the polygon's soft mask), and `a` with only the piece's inner half taken, so the two overlap
    over the soft edge and nothing shows through it when the piece moves."""
    m = animate.soft((a.shape[1], a.shape[0]), [[at(v) for v in poly]], feather)
    inner = np.clip((m - 0.5) * 2, 0, 1)
    return a * m[..., None], a * (1 - inner)[..., None]


def smooth(k):
    return k * k * (3 - 2 * k)


def turned(img, centre, angle_of, scale_of=None):
    """`img` turned about `centre`; angle_of(r) gives the turn in radians (against the clock as seen) at each radius, scale_of(r) the
    stretch along it, so a root stays and the tips go."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = at(centre)
    dx, dy = xx - cx, yy - cy
    r = np.hypot(dx, dy)
    a = angle_of(r)
    s = 1.0 if scale_of is None else scale_of(r)
    c, sn = np.cos(a), np.sin(a)
    return animate.sample(img, cx + (dx * c - dy * sn) / s, cy + (dx * sn + dy * c) / s)


def bend(u):
    """How far down the stroke at phase u (0 his pose, 1 the bottom)."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * u)


def wing_at(wings, u):
    """The wings at phase u: turned down about the hinge, more toward the tips, and shortened along the span."""
    b = bend(u)
    k = lambda r: smooth(np.clip((r - ROOT_IN) / (ROOT_OUT - ROOT_IN), 0, 1))
    return turned(wings, HINGE, lambda r: math.radians(STROKE) * b * k(r), lambda r: 1 - SPAN * b * k(r))


def wing_frames(wings):
    out = []
    for f in range(WING_FRAMES):
        acc = np.zeros_like(wings)
        for j in range(BLUR):
            acc += wing_at(wings, (f + (j + 0.5) / BLUR) / WING_FRAMES)
        out.append(acc / BLUR)
    return out


def leg_at(piece, leg, u):
    """One leg at phase u of the slow cycle: a swing about its hip, the tip a little behind it in time."""
    def angle(r):
        k = smooth(np.clip((r - leg['still']) / (leg['free'] - leg['still']), 0, 1))
        return math.radians(leg['swing']) * k * np.sin(2 * math.pi * (u - leg['phase'] - leg['trail'] * k))
    return turned(piece, leg['hip'], angle)


def body_frames(body):
    """The body without its wings, the legs lifted off it and laid back on, swung, in each frame."""
    pieces = []
    rest = body
    for leg in LEGS:
        piece, rest = lift(rest, leg['poly'], 2)
        pieces.append(piece)
    out = []
    for f in range(LEG_FRAMES):
        u = f / LEG_FRAMES
        frame = rest.copy()
        for leg, piece in zip(LEGS, pieces):
            p = leg_at(piece, leg, u)
            frame = p + frame * (1 - p[..., 3:4])
        out.append(frame)
    return out


def picture(premul, scale=1.0):
    im = Image.fromarray(np.clip(premul * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBa')
    if scale != 1.0:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    return im.convert('RGBA')


def sheet(frames, columns):
    w, h = frames[0].size
    rows = -(-len(frames) // columns)
    out = Image.new('RGBA', (columns * w, rows * h), (0, 0, 0, 0))
    for k, f in enumerate(frames):
        out.paste(f, ((k % columns) * w, (k // columns) * h))
    return out


def preview(body, wings, path, seconds=4.0, fps=30, wing_hz=6.0, leg_hz=0.55):
    """A GIF of the two clocks over a green ground, at the game's hover rates; the frames shown at half size."""
    w, h = body[0].size
    out = []
    for i in range(int(seconds * fps)):
        t = i / fps
        f = Image.new('RGBA', (w, h), (120, 160, 110, 255))
        f.alpha_composite(body[int(t * leg_hz * len(body)) % len(body)])
        f.alpha_composite(wings[int(t * wing_hz * len(wings)) % len(wings)])
        out.append(f.convert('RGB').resize((w // 2, h // 2), Image.LANCZOS))
    out[0].save(path, save_all=True, append_images=out[1:], duration=round(1000 / fps), loop=0)


def main():
    os.makedirs(OUT, exist_ok=True)
    im, height = cut()
    im.save(os.path.join(OUT, 'bee_cat_cut.png'))
    a = padded(im)
    wings, body = lift(a, WINGS, 3)
    #--- The sheet at the cut's game height, so frames come out 500-1000 px.
    s = HEIGHT / height
    bodies = [picture(f, s) for f in body_frames(body)]
    beats = [picture(f, s) for f in wing_frames(wings)]
    cell = bodies[0].size
    assert 500 <= min(cell) and max(cell) < 1000, cell
    sheet(bodies, 4).save(pictures.place(PREFIX + 'Body.png'))
    sheet(beats, 4).save(pictures.place(PREFIX + 'Wings.png'))
    g = lambda p: [round(at(p)[0] * s, 1), round(at(p)[1] * s, 1)]
    x0, y0 = g(BODY[:2])
    x1, y1 = g(BODY[2:])
    doc = {
        'Note': 'Written by tools/drawings/beecat.py; cell pixels from a cell\'s top left. Layers draw in order over one another.',
        'Cell': list(cell),
        'Layers': [{'Name': 'Body', 'Texture': PREFIX + 'Body', 'Columns': 4, 'Frames': LEG_FRAMES, 'Clock': 'Legs'},
                   {'Name': 'Wings', 'Texture': PREFIX + 'Wings', 'Columns': 4, 'Frames': WING_FRAMES, 'Clock': 'Wings'}],
        'Centre': g(CENTRE), 'Mouth': g(MOUTH), 'Sting': g(STING), 'Body': [x0, y0, round(x1 - x0, 1), round(y1 - y0, 1)],
        #--- Cycles a second: the wings at hover and flat out, the legs' slow dangle.
        'Wings': {'Hover': 9.0, 'Dash': 16.0}, 'Legs': {'Hover': 0.55, 'Dash': 0.8},
    }
    with open(pictures.rig(PREFIX + '.sheet.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    animate.register([PREFIX + 'Body', PREFIX + 'Wings'])
    print('cell', cell, 'body sheet', len(bodies), 'wing sheet', len(beats))
    #--- For him to look at: every leg frame with the wings at each beat across, and the two clocks running.
    preview(bodies, beats, os.path.join(OUT, 'beecat.gif'))
    combo = [Image.alpha_composite(bodies[k], beats[k % WING_FRAMES]) for k in range(LEG_FRAMES)]
    sheet(combo, 6).save(os.path.join(OUT, 'beecat_frames.png'))


if __name__ == '__main__':
    main()
