"""The Spider Grinding Machine (the head mill): his orange head of 2021 (Document_2021-05-20_001404, his cut-out ...xxx.png) as a machine
at L1's end (Fabio, 2026-11-21): spiders come up out of a hole by it, climb into its neck and come out of its mouth as balls he can push.

From his drawing, all of it his pen on the orange card:
- Face: the mechanism in the cheek. The ribbed coil pumps, carrying the tuft on its stalk; the tuft shivers; the socket's ring swells;
  the long capsule slides in its slot; the knob at the temple turns a little.
- Jaw: the lower lip and the chin turn open about a point behind the mouth, bending into the throat; the machine sets it 0..1.
- Plumes: the hair-hoses sway, a wave running out to their tips. Cut as his palms' leaves are: past the dark mass at their roots only
  the hoses themselves show, the card between them clear (his ask, 2026-11-21).
- Piston: the cylinder in the neck pumps.
- The spider (his creature on the rod, the round one): body, and its three near legs, each swung from its hip by the game.
- The ball: the round stone by the chin, a picture of its own for the pushable, and the same cracked by a first blow (BallCracked).
- The bust sits on the ground on its own cut foot, one picture, with a soft shadow where it meets the ground (Fabio, 2026-11-25: the
  plinth and the pipe dropped). Baked at DENSITY times the game's size, for the native frame.
- The hole: BP886MILLHOLE (tools/ballpen), west of the bust; its back half behind the spiders and its front over them as they climb out.
Writes HeadMill*.png and HeadMill.machine.json in Content/Images, a GIF to the cutouts folder. Run: py tools/drawings/headmill.py
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

import animate
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

SRC = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\existing ones\Document_2021-05-20_001404xxx.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'HeadMill'
#--- His full size to the game's: the head about 500 high, three times his height, its plumes in the view over his feet.
SCALE = 0.30
#--- Texture pixels per game pixel of the base and the patches (the game draws them at half): his pen at full detail on a 4K frame.
DENSITY = 2
#--- The spider smaller than the head it goes into (about 85 long; at the head's size it stood taller than him), its legs printed a
#--- little longer than drawn so their walk reads at that size.
SPIDER_SCALE = 0.22
LEG_SCALE = 0.27
#--- The ball he pushes, larger than the spider's round body so it is a stone to push and not a pebble (about 80 across).
BALL_SCALE = 0.45
#--- The pen's colour on this card, for strokes lifted off it (legs, feelers).
PEN = (44, 25, 21)

#--- The rod the spider stands on, its top at x: falls a little east, into the neck.
ROD_TOP = lambda x: 1197 + 0.055 * x
#--- The neck's open lip, top to bottom, where the rod goes in.
LIP = [(432, 1000), (440, 1060), (445, 1110), (440, 1150), (430, 1190), (415, 1220)]
#--- The spider: its round body, the box of the rest, each near leg's shape and hip; where it stands (between its feet).
ABDOMEN = (104, 1131, 79)
SPIDER_BOX = (20, 1040, 400, 1222)
LEGS = {'Leg1': ((293, 1172), [(284, 1168), (304, 1166), (336, 1212), (326, 1224), (310, 1224), (286, 1186)]),
        'Leg2': ((279, 1174), [(267, 1174), (292, 1174), (296, 1224), (273, 1224), (267, 1196)]),
        'Leg3': ((252, 1178), [(236, 1180), (263, 1176), (262, 1224), (226, 1224)])}
FEET = (200, 1216)
#--- The ball by the chin.
BALL_BOX = (1610, 1400, 1821, 1640)
BALL = (1731, 1520, 89)
#--- The bust's cut foot in the game (its flat bottom), sunk this far into the ground; the shadow there: its middle, half size, darkness.
FOOT = 504
SINK = 3
SHADOW = {'At': [95, FOOT - SINK + 5], 'Size': [190, 12], 'Strength': 1.0}
#--- The spiders' hole: its halves, the middle of its mouth in the game, and its top left so the mouth lands there.
HOLE = ('BP886MILLHOLEBACK', 'BP886MILLHOLEFRONT')
HOLE_MOUTH = (-300, FOOT - SINK)
HOLE_AT = (HOLE_MOUTH[0] - 70, HOLE_MOUTH[1] - 22)
#--- How deep in the hole a spider sets out, and how far along its road it comes out of the dark.
HOLE_DEPTH, EMERGE = 34, 40
#--- How far in along the neck's floor the spider goes into the dark, and is gone (his pixels).
FADE_FROM, GONE_AT = 460, 590
#--- The ball's road out of the mouth (his pixels), from behind the cheek to past the lip, where the pushable takes over.
MOUTH = [(1060, 1080), (1190, 1118), (1300, 1185), (1425, 1262)]


def darkness(d):
    rgb = d.img[..., :3] / np.maximum(d.img[..., 3:4], 1e-4)
    return np.clip((235.0 / 255 - rgb[..., 0]) / (175.0 / 255), 0, 1) * (d.img[..., 3] > 0.5)


def morph(mask, grow):
    """Closes a 0/1 mask by `grow` px (dilate then erode) with PIL's filters; scipy is not installed."""
    from PIL import ImageFilter
    m = Image.fromarray((mask * 255).astype(np.uint8))
    k = grow * 2 + 1
    return np.asarray(m.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)), np.float32) / 255


def filled(mask, box):
    """The mask with every hole not reachable from the box's frame filled."""
    x0, y0, x1, y1 = box
    sub = Image.fromarray(((mask[y0:y1, x0:x1] > 0.5) * 255).astype(np.uint8))
    #--- A copy: PIL draws nothing into a picture that only wraps an array.
    sub = Image.fromarray(np.pad(np.asarray(sub), 1)).copy()
    ImageDraw.floodfill(sub, (0, 0), 128)
    a = np.asarray(sub)[1:-1, 1:-1]
    out = mask.copy()
    out[y0:y1, x0:x1] = (a != 128).astype(np.float32)
    return out


def hair(d):
    """The plumes cut as his palms' leaves are: past the dense mass at their roots only the hoses show, each closed across between its
    ribs so it stays a tube, and the card between them clear. Only the alpha changes; every hose moves as before."""
    from PIL import ImageFilter
    dark = darkness(d)
    pen = np.clip((dark - 0.15) / 0.35, 0, 1)
    k = 11
    seed = Image.fromarray(((pen > 0.42) * 255).astype(np.uint8))
    tubes = np.asarray(seed.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    dense = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    root = np.clip((dense - 0.55) / 0.06, 0, 1)
    zone = d.mask([[(0, 0), (585, 0), (600, 120), (560, 190), (470, 230), (380, 300), (330, 380), (300, 470), (290, 515), (0, 540)]], 20)
    #--- Inside the plumes' patch only, so the base round it is untouched.
    zone *= (d.xx < 600) * (d.yy < 600)
    keep = np.maximum(np.maximum(root, 1 - zone), np.maximum(pen, tubes))
    #--- Premultiplied: colour goes with the alpha.
    d.img *= keep[..., None]


def spider(d):
    """The spider lifted off the rod: its round body whole, the rest solid where the pen closes it, legs and feelers as pen only."""
    dark = darkness(d)
    h, w = dark.shape
    yy, xx = d.yy, d.xx
    above = yy < ROD_TOP(xx) - 1
    x0, y0, x1, y1 = SPIDER_BOX
    inbox = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1) & above
    cx, cy, r = ABDOMEN
    disc = (np.hypot(xx - cx, yy - cy) <= r) * (d.img[..., 3] > 0.5)
    solid = morph((dark > 0.42) * inbox * (yy < 1178) * (xx < 352), 3)
    solid = filled(solid, (x0, y0, x1, 1178)) * inbox
    pen = np.clip((dark - 0.18) / 0.35, 0, 1) * inbox
    alpha = np.maximum(np.maximum(disc.astype(np.float32), solid), pen)
    legs = {}
    for name, (hip, poly) in LEGS.items():
        legs[name] = animate.soft(d.size, [poly], 0) > 0.5
    anyleg = np.any(np.stack(list(legs.values())), axis=0)
    d.part('Spider', alpha * ~anyleg, (x0, y0, x1, y1), FEET,
           points={k: hip for k, (hip, _) in LEGS.items()}, colour=PEN, scale=SPIDER_SCALE)
    for name, (hip, poly) in LEGS.items():
        xs, ys = zip(*poly)
        d.part(name, alpha * legs[name], (min(xs) - 2, min(ys) - 2, max(xs) + 3, max(ys) + 3), hip, colour=PEN, scale=LEG_SCALE)
    return alpha


def ball(d):
    """The round stone by the chin, at the ball's own size, and out of the base."""
    cx, cy, r = BALL
    a = animate.soft(d.size, [], 1.5, [(cx, cy, r)])
    x0, y0, x1, y1 = BALL_BOX
    rgba = d.img[y0:y1, x0:x1].copy() * a[y0:y1, x0:x1, None]
    pic = d.shrink(rgba, BALL_SCALE)
    box = pic.getbbox()
    pic = pic.crop(box)
    pic.save(pictures.place(PREFIX + 'Ball.png'))
    print(PREFIX + 'Ball', pic.size)
    split = d.shrink(cracked(rgba, (cx - x0, cy - y0, r)), BALL_SCALE).crop(box)
    split.save(pictures.place(PREFIX + 'BallCracked.png'))
    print(PREFIX + 'BallCracked', split.size)
    d.clear([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
    return pic.size


def cracked(rgba, ball):
    """The ball after its first blow: pen fissures out from where it was struck, branching and tapering, each with a pale lip."""
    cx, cy, r = ball
    h, w = rgba.shape[:2]
    k = 4
    ink = Image.new('L', (w * k, h * k), 0)
    lip = Image.new('L', (w * k, h * k), 0)
    di, dl = ImageDraw.Draw(ink), ImageDraw.Draw(lip)
    rnd = random.Random(1895)

    def crack(x, y, angle, length, width, depth):
        steps = max(3, int(length / 9))
        for i in range(steps):
            angle += rnd.uniform(-0.45, 0.45)
            n = (x + math.cos(angle) * length / steps, y + math.sin(angle) * length / steps)
            t = width * (1 - 0.75 * i / steps)
            di.line([(x * k, y * k), (n[0] * k, n[1] * k)], fill=255, width=max(1, round(t * k)))
            dl.line([((x + 2.5) * k, (y + 2.5) * k), ((n[0] + 2.5) * k, (n[1] + 2.5) * k)], fill=255, width=max(1, round(t * 0.6 * k)))
            if depth and rnd.random() < 0.22:
                crack(n[0], n[1], angle + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0), length * rnd.uniform(0.3, 0.5), t * 0.7, depth - 1)
            x, y = n

    #--- Struck high on its east side: three runs across it and a short one back.
    hit = (cx + r * 0.35, cy - r * 0.4)
    for angle, reach in ((2.3, 1.5), (1.4, 1.2), (3.6, 0.9), (-0.6, 0.45)):
        crack(hit[0], hit[1], angle + rnd.uniform(-0.15, 0.15), r * reach, 7.0, 2)
    m = np.asarray(ink.resize((w, h), Image.LANCZOS), dtype=np.float64) / 255
    l = np.asarray(lip.resize((w, h), Image.LANCZOS), dtype=np.float64) / 255 * (1 - m) * 0.2
    a = rgba[..., 3:4]
    rgb = rgba[..., :3] * (1 - m[..., None]) + np.array(PEN) / 255 * m[..., None] * a
    rgb = rgb * (1 - l[..., None]) + np.array([239, 231, 214]) / 255 * l[..., None] * a
    return np.dstack([rgb, a])


def shoulder_edge(d):
    """The top of the bust under the rod, west to east, from the alpha: what the spider walks up."""
    a = d.img[..., 3]
    pts = []
    for x in range(2, 386, 8):
        col = np.nonzero(a[1250:, x] > 0.5)[0]
        if len(col):
            pts.append((x, 1250 + int(col[0])))
    return pts


def face(d):
    """The cheek's mechanism over one turn of its clock: two pumps of the coil, three shivers of the tuft, two swells of the ring, one
    slide of the capsule and one turn of the knob."""
    coil = d.mask([[(850, 540), (1012, 540), (1012, 745), (952, 745), (952, 955), (850, 955)]], 10)
    tuft = d.mask([[(870, 530), (1035, 530), (1035, 620), (870, 620)]], 14)
    ring = d.mask([], 10, [(977, 698, 34)])
    capsule = d.mask([[(774, 550), (834, 550), (834, 756), (774, 756)]], 6)
    knob = d.mask([], 12, [(700, 475, 74)])

    def warp(u):
        pump = 0.5 - 0.5 * math.cos(2 * math.pi * 2 * u)
        return [d.squeeze((900, 952), (0, -1), 207, 14 * pump, coil),
                d.slide(3.5 * math.sin(2 * math.pi * 3 * u), 0, tuft * np.clip((640 - d.yy) / 90, 0, 1)),
                d.swell((977, 698), 0.09 * math.sin(2 * math.pi * 2 * u + 1.0), ring),
                d.slide(0, 9 * math.sin(2 * math.pi * u), capsule),
                d.turn((700, 475), 0.10 * math.sin(2 * math.pi * u + 0.6), knob)]
    d.patch('Face', (600, 350, 1100, 1000), 16, warp, period=2.6, busy=2.4)


def jaw(d):
    """The lower lip and the chin turned open about a point behind the mouth; frame 0 shut as drawn, the last open."""
    w = d.mask([[(1120, 1085), (1350, 1150), (1470, 1400), (1420, 1700), (1060, 1700), (990, 1500), (1010, 1250)]], 70)
    d.patch('Jaw', (850, 1000, 1450, 1700), 10, lambda u: [d.turn((1000, 1300), 0.15 * u, w)], drive='Jaw', period=1.0)


def plumes(d):
    """The hair-hoses: a sway that leaves their roots still, a wave running out to the tips."""
    m = d.mask([[(0, 0), (600, 0), (600, 170), (545, 380), (470, 515), (290, 540), (0, 530)]], 30)
    reach = d.radial((640, 300), 120, 640, 1.4) * m
    far = np.hypot(d.xx - 640, d.yy - 300)

    def warp(u):
        return [d.turn((640, 300), 0.035 * np.sin(2 * math.pi * u - far / 260.0), reach)]
    d.patch('Plumes', (0, 0, 600, 600), 12, warp, period=5.5, busy=1.0)


def piston(d):
    """The cylinder in the neck pumps along its length."""
    m = d.mask([[(672, 1092), (738, 1096), (772, 1158), (758, 1198), (698, 1204), (676, 1150)]], 6)
    d.patch('Piston', (600, 1050, 800, 1250), 12, lambda u: [d.slide(3.5 * math.sin(2 * math.pi * u), 11 * math.sin(2 * math.pi * u), m)],
            period=1.5, busy=2.6)


def climb(d):
    """The spider's road in game pixels: up out of its hole, along the ground to the bust, up its cut side and over the bust to the rod,
    and along the neck's floor into the dark."""
    s = SCALE
    foot = FOOT - SINK
    edge = shoulder_edge(d)
    hx, hy = HOLE_MOUTH
    wall = -3
    road = [(hx, hy + HOLE_DEPTH), (hx, hy), (hx + 12, foot), (wall, foot), (wall, edge[0][1] * s)]
    road += [(x * s, y * s) for x, y in edge]
    rx = 395
    road += [(rx * s, ROD_TOP(rx) * s), ((rx + 30) * s, ROD_TOP(rx + 30) * s)]
    for x in range(500, 760, 40):
        road.append((x * s, (1222 - (x - 420) * 0.07) * s))
    return [[round(x, 1), round(y, 1)] for x, y in road]


def main():
    os.makedirs(OUT, exist_ok=True)
    #--- The jaw and the plumes move right up to their edges: the base keeps the drawing only where every frame covers it.
    d = animate.Drawing(SRC, SCALE, gutter=1, density=DENSITY, inset=False, covered=True)
    hair(d)
    alpha = spider(d)
    #--- The spider off the rod, and the card the cut kept round it as far as the neck's lip.
    d.clear([[(0, 1030)] + LIP + [(415, ROD_TOP(415) - 1), (0, ROD_TOP(0) - 1)]])
    ball_size = ball(d)
    face(d)
    jaw(d)
    plumes(d)
    piston(d)
    s = SCALE
    road = climb(d)
    extra = {
        #--- The hole's front lies over a spider coming out.
        'Back': [{'Texture': HOLE[0], 'At': list(HOLE_AT)}],
        'Front': [{'Texture': HOLE[1], 'At': list(HOLE_AT)}],
        'Foot': FOOT - SINK,
        'Shadow': SHADOW,
        'Walker': {'Body': 'Spider', 'Legs': list(LEGS), 'Road': road, 'FadeFrom': round(FADE_FROM * s), 'GoneAt': round(GONE_AT * s), 'Speed': 40,
                   'Every': 3.4, 'Swing': 0.5, 'Stride': 11, 'Emerge': EMERGE},
        'Mouth': {'Texture': PREFIX + 'Ball', 'Road': [d.game(p) for p in MOUTH], 'Size': list(ball_size), 'Seconds': 1.1},
        'Pictures': [PREFIX + 'Ball'],
        'Chew': {'Digest': 2.2, 'Open': 0.45, 'Close': 0.8, 'Idle': 0.12},
    }
    d.write(PREFIX, extra, preview=os.path.join(OUT, 'headmill_patches.gif'))
    full = Image.open(SRC).convert('RGBA')
    sheet = Image.new('RGBA', full.size, (239, 231, 214, 255))
    sheet.alpha_composite(full)
    sheet.convert('RGB').save(os.path.join(OUT, 'headmill_source.jpg'), quality=90)


if __name__ == '__main__':
    main()
