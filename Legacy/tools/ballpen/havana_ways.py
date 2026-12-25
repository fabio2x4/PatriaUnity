"""L15's second pass (Fabio, 2026-12-02), from BP1186: the ways through the crowd, the palace from inside, Martí on the walls.

- Martí everywhere, his own drawing (round 5's Martí) in more ways than one: an oval frame with laurel and a printed broadside carried on
  poles over the heads, a cloth hung from a balcony, a medallion in a wreath, a print pasted on a wall.
- The palace of the Captains General from inside, through its door under the balcony as the church is gone into: the zaguán, the patio's
  far side in two storeys of arches, Columbus in marble on his pedestal among palms, the arcade under the upper gallery, the grand stair,
  the upper gallery's slab and rail, the east wall.
- Past the palace the bay: the Castillo de la Real Fuerza, and in the harbour the wreck of the Maine, its mast and twisted iron over the water,
  a flag on it (the photographs of 1899).
- The horse tram on the Prado (a team pulled Havana's cars in 1898-99), its rear platform, the switch's lever set and thrown.
- The banner the workers hoist across a street: its frame, the counterweight basket, the gallows and its sheave, a market crate.
- The volanta down a drain: a plank to lever it out, the stone it pivots on.
- The solar, a tenement off O'Reilly street: its front, its courtyard with the rooms round it, the wooden stair and gallery, the ladder to the
  roof, washing on the lines.
- The bookshop under the portales, its tall case and ladder.
- Petals thrown from the balconies.
Change this and rerun it, never the JSON or the PNGs:
    py tools/ballpen/havana_ways.py [Name ...]
    py tools/ballpen/build.py <the names it prints> --register
    py tools/ballpen/havana_ways.py --compose
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buildings import op, box, under, frame
from palmar import write, upsert, r1
from square import plain, ellipse, line
import havana
import havana_end
import build

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
MARTI = havana_end.MARTI

#--- The portraits carried: printed half again (K) for the Street rig, gripped at the pole's foot; High holds them up over the heads.
K = 1.5
OVAL, PRINT = 'BP1186PORTRAITOVAL', 'BP1187PORTRAITPRINT'
OVAL_SIZE, OVAL_GRIP, OVAL_PIC = (130, 330), (65, 300), (22, 12, 108, 124)
PRINT_SIZE, PRINT_GRIP, PRINT_PIC = (120, 320), (60, 292), (14, 10, 106, 128)
#--- On the houses: a cloth hung from a balcony, a medallion in its wreath, a print pasted to a wall.
BANNER, MEDALLION, POSTER = 'BP1188MARTIBANNER', 'BP1189MARTIMEDALLION', 'BP1190MARTIPOSTER'
BANNER_SIZE, BANNER_PIC = (120, 300), (16, 70, 104, 186)
MEDALLION_SIZE, MEDALLION_PIC = (180, 210), (40, 34, 140, 134)
POSTER_SIZE, POSTER_PIC = (120, 160), (12, 12, 108, 120)

#--- The palace inside. The patio's far side stands on the plane's far edge; its ground storey is as tall as the balcony is high over the
#--- street (FLOOR_UP), so the upper gallery he walks back along is level with the balcony he comes out on.
FLOOR_UP = 466
PATIO_W, PATIO_H = 1500, 930
ZAGUAN_W = 300
ARCADE_W = 484
STAIR_RUN = 700
GALLERY_W = 600
RAIL_H, SLAB_H = 84, 18
WALL_W, WALL_H = 300, 1500
COLUMBUS_SIZE = (150, 560)
#--- The bay past the palace, far, and the Fuerza between.
BAY_SIZE, FUERZA_SIZE = (1700, 430), (980, 400)
#--- The tram: its body (the rig's), the rear platform he stands on, the switch's lever.
TRAM = 'BP1200TRAMCAR'
TRAM_SIZE = (700, 360)
#--- Drawn at its size seen over Density 0.8: the car about as tall as two of them.
TRAM_DENSITY = 0.8
TRAM_AXLE = (150, 318)
TRAM_R = 44
STEP_SIZE = (96, 16)
#--- The rear platform in the body's own pixels (x from, x to, its deck's top): the clear solid he rides is laid over it (Fabio, 2026-12-02:
#--- "a part of the entire carriage").
TRAM_STEP = (6, 150, 244)
#--- Its roof's span and top, in the same pixels: a one-way moving ledge over the car (he may climb up on it); and the car's end wall at the
#--- deck's front, its grab post, so he does not walk off the deck into the car.
TRAM_ROOF = (10, 670, 20)
#--- Where people stand on the car when it is packed (24 February 1899): the front platform, the roof's front half (its rear half is his), between the benches.
TRAM_STANDING = [[628, 250], [330, 20], [430, 20], [530, 20], [285, 258], [485, 258]]
TRAM_BULKHEAD = 146
SWITCH_SIZE = (70, 150)
#--- The banner hoist and its crate; the volanta's plank, lying and wedged; the stone it turns on.
BANNER_FRAME = (300, 540)
BANNER_CLOTH = 300
BASKET_SIZE = (110, 90)
GALLOWS_SIZE = (160, 560)
CRATE_SIZE = (110, 150)
PLANK_SIZE = (280, 44)
#--- The arch over the street the volanta is stuck under, as the Arco de Belén spans Acosta street: its opening's place and height.
ARCH_SIZE, ARCH_OPEN, ARCH_OPEN_H = (640, 920), (130, 510), 340
STONE_SIZE = (60, 40)
#--- The solar: its front on the street, the courtyard behind it, its stair and gallery, the ladder to the roof.
SOLAR_W = 520
#--- Its roof level with the neighbours' (their parapets 34 under a 544 picture's top), its ground storey tall.
SOLAR_UP = 290
SOLAR_ROOF = 504
COURT_H = SOLAR_ROOF + 66
LADDER_H = 250
#--- The bookshop under the portales.
SHOP_SIZE = (420, 520)
CASE_TOP = 330


def stone_marks(rnd, x0, y0, x1, y1, n, lo=0.06, hi=0.35):
    """Old coral stone: pits of the coral, stains running down."""
    ops = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        ops.append(op('dot', at=[round(x, 1), round(y, 1)], r=round(rnd.uniform(0.8, 2.2), 1)))
    for _ in range(max(1, n // 6)):
        sx = rnd.uniform(x0, x1 - 10)
        sy = rnd.uniform(y0, y1 - 40)
        ops.append(op('hatch', region=box(sx, sy, sx + rnd.uniform(5, 14), sy + rnd.uniform(30, 120)), angle=90, lo=lo, hi=hi))
    return ops


#--- Martí ---------------------------------------------------------------------------------------------------------------------------

def oval_frame():
    """An oval frame of gilt wood with sprigs of laurel at its foot and a crape bow at its head, on a long pole."""
    W, H = OVAL_SIZE
    x0, y0, x1, y1 = OVAL_PIC
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 6, (y1 - y0) / 2 + 6
    wood = [op('tube', spine=[[cx, H - 4], [cx, y1 + 4]], width=6, ribs=0, hi=0.9),
            op('tube', spine=ellipse(cx, cy, rx, ry, 40) + [ellipse(cx, cy, rx, ry, 40)[0]], width=9, style='groove', ribs=0.5, hi=0.8)]
    leaf = []
    for side in (-1, 1):
        for k in range(6):
            t = k / 6
            px, py = cx + side * (rx - 6) * math.sin(0.4 + t * 1.2), cy + ry * math.cos(0.4 + t * 1.2) - 4
            leaf.append(op('form', points=[[px, py], [px + side * 9, py - 6], [px + side * 14, py + 1], [px + side * 6, py + 5]], lo=0.1, hi=0.6, width=0.9))
    crape = [op('form', points=[[cx - 18, y0 - 8], [cx, y0 + 4], [cx + 18, y0 - 8], [cx + 12, y0 + 6], [cx, y0 + 10], [cx - 12, y0 + 6]], lo=0.55, hi=0.95, sharp=True),
             op('tube', spine=[[cx - 4, y0 + 8], [cx - 14, y0 + 30], [cx - 18, y0 + 52]], width=[6, 3], ribs=0, hi=0.95),
             op('tube', spine=[[cx + 4, y0 + 8], [cx + 12, y0 + 32], [cx + 20, y0 + 50]], width=[6, 3], ribs=0, hi=0.95)]
    s = lambda ops: [havana_end.scale_op(o, K) for o in ops]
    return round(W * K), round(H * K), [('snag', s(wood)), ('leaf', s(leaf)), ('chitin', s(crape))]


def print_frame():
    """A broadside printed in the night for the day: the sheet tacked to a lath, a black border, the pole to the hand."""
    W, H = PRINT_SIZE
    x0, y0, x1, y1 = PRINT_PIC
    wood = [op('tube', spine=[[W / 2, H - 4], [W / 2, y1 + 10]], width=5, ribs=0, hi=0.9),
            op('tube', spine=[[x0 - 4, y1 + 12], [x1 + 4, y1 + 12]], width=5, ribs=0, hi=0.9)]
    sheet = [op('form', points=[[x0 - 6, y0 - 6], [x1 + 6, y0 - 4], [x1 + 5, y1 + 14], [x0 - 5, y1 + 13]], lo=0.0, hi=0.15, width=1.0, sharp=True)]
    ink = [op('outline', points=box(x0 - 2, y0 - 2, x1 + 2, y1 + 2), closed=True, width=2.6, weight=1.0, curve=False)]
    for k in range(5):
        ink.append(line([x0 + 8 + k * 16, y1 + 5], [x0 + 18 + k * 16, y1 + 5], w=1.2, weight=0.8))
    s = lambda ops: [havana_end.scale_op(o, K) for o in ops]
    return round(W * K), round(H * K), [('bark', s(wood)), ('papel', s(sheet)), ('chitin', s(ink))]


def banner_cloth():
    """White cloth hung from a balcony's rail, a black border of mourning, his portrait sewn on, the cloth's foot cut in points."""
    W, H = BANNER_SIZE
    x0, y0, x1, y1 = BANNER_PIC
    edge = [[6, 8]] + [[6 + k * 18, 8 + (2 if k % 2 else 0)] for k in range(1, 7)] + [[W - 6, 8], [W - 8, H - 30], [W - 30, H - 6], [W / 2, H - 28], [30, H - 6], [8, H - 30]]
    cloth = [op('form', points=edge, lo=0.0, hi=0.2, width=1.4, angle=88)]
    for k in range(1, 4):
        fx = W * k / 4
        cloth.append(op('outline', points=[[fx, 14], [fx + 3, H * 0.5], [fx - 2, H - 40]], width=0.8, weight=0.45))
    border = [op('outline', points=[[14, 18], [W - 14, 18], [W - 16, H - 38], [W - 32, H - 18], [W / 2, H - 38], [32, H - 18], [16, H - 38]], closed=True, width=5, weight=1.0, curve=False)]
    cord = [op('tube', spine=[[2, 6], [W - 2, 6]], width=4, ribs=0.5, style='groove', hi=0.8)]
    return W, H, [('papel', cloth), ('chitin', border), ('bark', cord)]


def medallion():
    """His portrait in a round frame inside a wreath of laurel, a ribbon in the flag's colours tied under it."""
    W, H = MEDALLION_SIZE
    cx, cy, r = W / 2, (MEDALLION_PIC[1] + MEDALLION_PIC[3]) / 2, (MEDALLION_PIC[2] - MEDALLION_PIC[0]) / 2
    ring = ellipse(cx, cy, r + 6, r + 6, 40)
    wood = [op('tube', spine=ring + [ring[0]], width=10, style='groove', ribs=0.6, hi=0.85)]
    leaf = []
    rnd = random.Random(11891)
    for side in (-1, 1):
        for k in range(10):
            a = math.pi * (0.55 + 0.9 * k / 10)
            px, py = cx + side * (r + 20) * math.sin(a), cy - (r + 20) * math.cos(a)
            dx, dy = side * 12 * math.cos(a), 12 * math.sin(a)
            leaf.append(op('form', points=[[px - dx * 0.2, py - dy * 0.2], [px + dx * 0.6 - dy * 0.4, py + dy * 0.6 + dx * 0.4 * side], [px + dx, py + dy],
                                           [px + dx * 0.4 + dy * 0.3, py + dy * 0.4 - dx * 0.3 * side]], lo=0.1, hi=0.65, width=0.9))
    ribbon_y = cy + r + 24
    red = [op('form', points=[[cx - 34, ribbon_y - 6], [cx, ribbon_y + 2], [cx + 34, ribbon_y - 6], [cx + 46, ribbon_y + 30], [cx + 30, ribbon_y + 24], [cx + 20, ribbon_y + 38],
                              [cx + 6, ribbon_y + 10], [cx - 6, ribbon_y + 10], [cx - 20, ribbon_y + 38], [cx - 30, ribbon_y + 24], [cx - 46, ribbon_y + 30]], lo=0.1, hi=0.55, sharp=True)]
    blue = [op('form', points=[[cx - 30, ribbon_y - 2], [cx + 30, ribbon_y - 2], [cx + 28, ribbon_y + 4], [cx - 28, ribbon_y + 4]], lo=0.1, hi=0.5, sharp=True)]
    return W, H, [('snag', wood), ('leaf', leaf), ('rojo', red), ('flagblue', blue)]


def poster():
    """A print pasted to a wall, its corner peeled, paste stains at its edge."""
    W, H = POSTER_SIZE
    sheet = [op('form', points=[[4, 4], [W - 4, 6], [W - 4, H - 22], [W - 26, H - 4], [4, H - 4]], lo=0.0, hi=0.18, width=1.0, sharp=True)]
    curl = [op('form', points=[[W - 4, H - 22], [W - 26, H - 4], [W - 18, H - 22]], lo=0.2, hi=0.6, width=0.9, sharp=True)]
    ink = [op('outline', points=box(10, 10, W - 10, POSTER_PIC[3] + 4), closed=True, width=1.6, weight=0.9, curve=False)]
    for k in range(4):
        ink.append(line([16 + k * 22, H - 26], [30 + k * 22, H - 26], w=1.4, weight=0.9))
    return W, H, [('beige', sheet), ('beige', curl), ('rojo', ink)]


def marti_head(w, h, mirror=False, tone=None, crop=(60, 0, 400, 400)):
    """His Martí cut to a window w by h: head and shoulders, on his own papel, mirrored or printed in another ink if asked."""
    m = Image.open(MARTI).convert('RGBA').crop(crop)
    m = m.resize((w, round(m.height * w / m.width)), Image.LANCZOS)
    if m.height < h:
        m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    m = m.crop(((m.width - w) // 2, 0, (m.width - w) // 2 + w, h))
    if mirror:
        m = ImageOps.mirror(m)
    base = Image.new('RGBA', (w, h), (239, 231, 214, 255))
    base.alpha_composite(m)
    if tone:
        a = np.asarray(base).astype(np.float32)
        dark = 1.0 - a[..., :3].mean(axis=2, keepdims=True) / 255.0
        paper = np.array([239, 231, 214], np.float32)
        a[..., :3] = paper * (1 - dark) + np.array(tone, np.float32) * dark
        base = Image.fromarray(a.astype(np.uint8))
    return base


def set_in(frame_png, out_name, window, scale=1.0, oval=False, **kw):
    """His Martí laid into a frame's window, the frame's ink laid back over him where it is darker than its paper."""
    fr = Image.open(pictures.place(frame_png + '.png')).convert('RGBA')
    x0, y0, x1, y1 = [round(v * scale) for v in window]
    head = marti_head(x1 - x0, y1 - y0, **kw)
    if oval:
        mask = Image.new('L', head.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(mask).ellipse((0, 0, head.width - 1, head.height - 1), fill=255)
        head.putalpha(mask)
    out = fr.copy()
    out.alpha_composite(head, (x0, y0))
    a = np.asarray(fr).astype(np.float32)
    dark = (a[..., 3] > 0) & (a[..., :3].mean(axis=2) < 90)
    o = np.asarray(out).copy()
    zone = np.ones_like(dark)
    zone[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = False
    o[dark & zone] = a[dark & zone].astype(np.uint8)
    Image.fromarray(o).save(pictures.place(out_name + '.png'))


#--- The palace inside ------------------------------------------------------------------------------------------------------------------

def patio():
    """The patio's far side: the ground storey's arcade, tall as the balcony is high, the upper storey's arcade over it with its balustrade,
    the cornice and the sky over; coral stone gone grey, the galleries dark behind the arches."""
    W, H = PATIO_W, PATIO_H
    rnd = random.Random(11911)
    top = 60
    upper = H - FLOOR_UP - 380
    wall = [op('wall', points=box(0, top, W, H), lo=0.05, hi=0.4), op('courses', points=box(0, top, W, H), course=26, block=72, weight=0.4)]
    trim = [op('form', points=box(-4, top - 20, W + 4, top + 6), sharp=True, fine=True, lo=0.12, hi=0.55), under(0, W, top + 6, 26)]
    n = 6
    bay = W / n
    for k in range(n):
        x = k * bay
        wall.append(op('opening', at=[x + 22, H - FLOOR_UP + 40], size=[bay - 44, FLOOR_UP - 40], arch='round', depth=40))
        wall.append(op('opening', at=[x + 34, upper + 30], size=[bay - 68, 330], arch='round', depth=30))
        trim += havana.balustrade(x + 34, x + bay - 34, upper + 300, 56, step=12, rosettes=False)
    for k in range(n + 1):
        trim += havana.column(k * bay, H - FLOOR_UP + 30, H, 32)
        trim += havana.column(k * bay, upper + 26, H - FLOOR_UP - 10, 26)
    trim += [op('form', points=box(-4, H - FLOOR_UP - 12, W + 4, H - FLOOR_UP + 10), sharp=True, fine=True, lo=0.12, hi=0.55),
             under(0, W, H - FLOOR_UP + 10, 22)]
    #--- Its lamps hung in the arches, a socket in each bracket.
    for k in (1, 3, 5):
        x = k * bay - bay / 2
        trim += [op('tube', spine=[[x, H - FLOOR_UP + 60], [x, H - FLOOR_UP + 120]], width=3, ribs=0, hi=0.8),
                 op('form', points=[[x - 12, H - FLOOR_UP + 120], [x + 12, H - FLOOR_UP + 120], [x + 9, H - FLOOR_UP + 150], [x - 9, H - FLOOR_UP + 150]], lo=0.05, hi=0.4, sharp=True),
                 op('port', at=[x, H - FLOOR_UP + 62], r=5, ribbed=True)]
    wall += stone_marks(rnd, 0, top, W, H, 140)
    return W, H, [('coral', wall), ('coralpale', trim)]


def patio_end():
    """The patio's east wing behind the grand stair: its wall in the afternoon's shade, a tall door on the ground, the upper windows."""
    W, H = 1150, PATIO_H
    rnd = random.Random(11931)
    shade = [op('wall', points=box(0, 60, W, H), lo=0.14, hi=0.5), op('courses', points=box(0, 60, W, H), course=26, block=72, weight=0.42),
             op('opening', at=[W / 2 + 120, H - 300], size=[150, 300], arch='round', depth=30, door=True, plank=10)]
    for k in range(4):
        shade.append(op('opening', at=[120 + k * 250, H - FLOOR_UP - 300], size=[90, 210], arch='round', depth=16, louvers=6))
    trim = [op('form', points=box(-4, 40, W + 4, 66), sharp=True, fine=True, lo=0.12, hi=0.55), under(0, W, 66, 26),
            op('form', points=box(-4, H - FLOOR_UP - 12, W + 4, H - FLOOR_UP + 8), sharp=True, fine=True, lo=0.12, hi=0.55)]
    shade += stone_marks(rnd, 0, 60, W, H, 90)
    return W, H, [('coral', shade), ('coralpale', trim)]


def zaguan():
    """The zaguán: the passage from the portales into the patio under a barrel vault, its walls in shade, a lantern on its chain."""
    W, H = ZAGUAN_W, PATIO_H
    rnd = random.Random(11921)
    spring = H - FLOOR_UP + 60
    shade = [op('wall', points=box(0, 60, W, H), lo=0.25, hi=0.7), op('courses', points=box(0, 60, W, H), course=26, block=72, weight=0.5)]
    shade.append(op('shadow', points=box(0, spring - 40, W, H), edge=[[0, spring - 40], [W, spring - 40]], reach=200, hi=0.8))
    for k in range(5):
        x = 20 + k * 60
        shade.append(op('outline', points=[[x, spring], [x + 10, spring - 70], [x + 30, spring - 110]], width=1.2, weight=0.6))
    lamp = [op('tube', spine=[[W / 2, spring - 120], [W / 2, spring + 20]], width=3, ribs=0.6, style='groove', hi=0.8),
            op('form', points=[[W / 2 - 16, spring + 20], [W / 2 + 16, spring + 20], [W / 2 + 12, spring + 60], [W / 2 - 12, spring + 60]], lo=0.0, hi=0.2, sharp=True)]
    shade += stone_marks(rnd, 0, 60, W, H, 30, lo=0.2, hi=0.6)
    return W, H, [('coralshade', shade), ('papel', lamp)]


def columbus():
    """Columbus in white marble on his pedestal in the middle of the patio: the cloak in long folds, a hand on the globe at his side."""
    W, H = COLUMBUS_SIZE
    cx = W / 2
    ped = [op('form', points=box(10, H - 40, W - 10, H), sharp=True, fine=True, lo=0.06, hi=0.45),
           op('form', points=box(24, H - 200, W - 24, H - 40), sharp=True, fine=True, lo=0.06, hi=0.4),
           op('form', points=box(16, H - 214, W - 16, H - 200), sharp=True, fine=True, lo=0.08, hi=0.5),
           op('form', points=box(42, H - 160, W - 42, H - 90), sharp=True, lo=0.1, hi=0.45), under(24, W - 24, H - 200, 18)]
    body = [op('form', points=[[cx - 30, H - 214], [cx - 34, H - 300], [cx - 30, H - 380], [cx - 20, H - 420], [cx + 20, H - 422], [cx + 32, H - 380], [cx + 40, H - 300], [cx + 36, H - 214]],
               along=[[cx, H - 420], [cx, H - 214]], lo=0.04, hi=0.42, width=1.3)]
    for dx in (-18, -6, 8, 20):
        body.append(op('outline', points=[[cx + dx, H - 400], [cx + dx * 1.2, H - 320], [cx + dx * 1.1, H - 220]], width=0.9, weight=0.5))
    body += [op('form', points=ellipse(cx + 2, H - 438, 14, 17, 18), lo=0.04, hi=0.4, width=1.2),
             op('form', points=[[cx - 10, H - 452], [cx + 14, H - 456], [cx + 18, H - 444], [cx - 12, H - 442]], lo=0.1, hi=0.5),
             op('form', points=[[cx + 32, H - 380], [cx + 52, H - 340], [cx + 48, H - 300], [cx + 38, H - 310]], lo=0.05, hi=0.45, width=1.0),
             op('form', points=ellipse(cx + 52, H - 268, 22, 22, 20), along=[[cx + 30, H - 268], [cx + 74, H - 268]], lo=0.05, hi=0.5, width=1.1),
             op('outline', points=[[cx + 30, H - 268], [cx + 52, H - 262], [cx + 74, H - 268]], width=0.8, weight=0.5)]
    return W, H, [('stonelight', ped), ('papel', body)]


def arcade():
    """Two arches of the patio's near side under the upper gallery: columns from his floor to the slab, the spandrels between."""
    W, H = ARCADE_W, FLOOR_UP
    rnd = random.Random(11961)
    half = W / 2
    stone = []
    for k in range(2):
        x0 = k * half
        span = [[x0 + 20 + (half - 40) * (1 - math.cos(a)) / 2, 150 - 110 * math.sin(a)] for a in [math.pi * j / 16 for j in range(17)]]
        spandrel = [[x0, 0], [x0 + half, 0], [x0 + half, 150]] + span[::-1] + [[x0, 150]]
        stone += [op('wall', points=spandrel, lo=0.04, hi=0.32), op('courses', points=spandrel, course=24, block=66, weight=0.35),
                  op('outline', points=span, width=1.8, weight=0.9), op('shadow', points=[[x0 + 20, 150]] + span + [[x0 + half - 20, 220], [x0 + 20, 220]], edge=span, reach=22, hi=0.5)]
    for x in (0, half, W):
        stone += havana.column(min(max(x, 18), W - 18), 140, H, 30)
    stone += stone_marks(rnd, 0, 0, W, 140, 18)
    return W, H, [('coralpale', stone)]


def stair():
    """The grand stair from the patio's east end up to the upper gallery, seen side on and rising west: its steps on a stone stringer, open
    under the flight, the iron rail along it, the newel and its ball at its foot."""
    W, H = STAIR_RUN, FLOOR_UP + 20
    n = 22
    rise, run = FLOOR_UP / n, STAIR_RUN / n
    top = H - FLOOR_UP
    stringer = [[W, H], [0, top], [0, top + 74], [W - 110, H]]
    stone = [op('wall', points=stringer, lo=0.06, hi=0.42), op('courses', points=stringer, course=22, block=64, weight=0.38),
             op('shadow', points=[[W - 110, H], [0, top + 74], [0, top + 140], [W - 200, H]], edge=[[W - 110, H], [0, top + 74]], reach=40, hi=0.55)]
    for k in range(n):
        x1, y = W - k * run, H - (k + 1) * rise
        stone.append(op('form', points=box(x1 - run - 2, y, x1 + 2, y + rise + 2), sharp=True, fine=True, lo=0.1, hi=0.5))
    iron = []
    for k in range(0, n, 2):
        x, y = W - k * run - run / 2, H - (k + 1) * rise
        iron.append(op('tube', spine=[[x, y], [x, y - 70]], width=3, ribs=0, hi=0.8))
    iron += [op('tube', spine=[[W, H - 76], [0, top - 72]], width=6, style='groove', ribs=0.5, hi=0.8),
             op('tube', spine=[[W - 6, H - 6], [W - 6, H - 110]], width=10, style='groove', ribs=0.5, hi=0.85), op('ball', at=[W - 6, H - 118], r=8)]
    return W, H, [('coralpale', stone), ('chitin', iron)]


def gallery():
    """A length of the upper gallery's floor seen cut: the stone slab, its moulding, the iron rail on it."""
    W, H = GALLERY_W, RAIL_H + SLAB_H + 22
    stone = [op('form', points=box(0, RAIL_H, W, RAIL_H + SLAB_H), sharp=True, fine=True, lo=0.1, hi=0.5),
             op('tube', spine=[[0, RAIL_H + SLAB_H + 6], [W, RAIL_H + SLAB_H + 6]], width=10, style='groove', ribs=0.5, hi=0.8), under(0, W, RAIL_H + SLAB_H + 10, 10)]
    return W, H, [('coralpale', stone)]


def gallery_rail():
    W, H = GALLERY_W, RAIL_H + SLAB_H + 22
    return W, H, [('chitin', havana.balustrade(0, W, 6, RAIL_H - 8, step=11))]


def east_wall():
    """The palace's east wall where the stair comes up: coral stone, a shut door on the landing, a window high over it."""
    W, H = WALL_W, WALL_H
    rnd = random.Random(11971)
    land = H - 190 - FLOOR_UP
    stone = [op('wall', points=box(0, 0, W, H), lo=0.1, hi=0.45), op('courses', points=box(0, 0, W, H), course=26, block=72, weight=0.42),
             op('opening', at=[90, land - 240], size=[120, 240], arch='round', depth=20, door=True, plank=9),
             op('opening', at=[110, land - 560], size=[80, 160], arch='round', depth=14, louvers=5),
             op('form', points=box(70, land - 4, 230, land + 10), sharp=True, fine=True, lo=0.1, hi=0.5)]
    stone += stone_marks(rnd, 0, 0, W, H, 70)
    return W, H, [('coral', stone)]


#--- The Maine's wreck -----------------------------------------------------------------------------------------------------------

def spar(a, b, wa, wb, lo=0.45, hi=0.95):
    """A spar or girder from a to b, wa wide at a and wb at b, as a form."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / n, dx / n
    pts = [[a[0] + nx * wa / 2, a[1] + ny * wa / 2], [b[0] + nx * wb / 2, b[1] + ny * wb / 2], [b[0] - nx * wb / 2, b[1] - ny * wb / 2],
           [a[0] - nx * wa / 2, a[1] - ny * wa / 2]]
    return op('form', points=[r1(q) for q in pts], lo=lo, hi=hi, sharp=True, angle=math.degrees(math.atan2(dy, dx)))


def bent(points, w0, w1, lo=0.45, hi=0.95):
    """A bent girder or a twisted rib along points, tapering from w0 to w1, as one form."""
    left, right = [], []
    for k, (x, y) in enumerate(points):
        a = points[max(0, k - 1)]
        b = points[min(len(points) - 1, k + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1.0
        w = (w0 + (w1 - w0) * k / max(1, len(points) - 1)) / 2
        left.append(r1([x - dy / n * w, y + dx / n * w]))
        right.append(r1([x + dy / n * w, y - dx / n * w]))
    return op('form', points=left + right[::-1], lo=lo, hi=hi)


def maine(mx, base, s):
    """The wreck of the Maine as the postcards of 1899-1905 show her in the harbour (Fabio, 2026-12-03, his refs Fig1ByNJunckerJune2015 and
    Fig3SunsetJunckerJune2015 in game refs/Cuba refs/havana): the mainmast standing alone out of the water, leaning a little, its round
    fighting top a pale drum high on it and the topmast's stump over it, stays slack from the masthead to the water, a derrick's boom
    slanting down from it, a fallen spar and stumps of piles at its foot; west of it the heap, a length of deck tipped up out of the water,
    its high end torn into horns, a great arched girder rising from the water at its end, a turret's drum at its low end. No yard across
    the mast. mx is the mast's foot, base the water's line, s the scale (1 is the harbour picture's). Forms and outlines only, so the
    backdrop draws it too. Returns the iron, dark, and what catches the light: the drum, the plates' edges on the heap."""
    P = lambda x, y: r1([mx + x * s, base + y * s])
    ops, light = [], []
    #--- The heap: the deck tipped up, high and torn at its west end, down to the water at its east end.
    hx = -150
    deck = [P(hx - 120, 4), P(hx - 112, -40), P(hx - 96, -70), P(hx - 80, -86), P(hx - 66, -80), P(hx - 50, -88), P(hx - 30, -76), P(hx - 6, -68),
            P(hx + 20, -58), P(hx + 44, -46), P(hx + 62, -40), P(hx + 76, -26), P(hx + 82, 4)]
    ops.append(op('form', points=deck, lo=0.5, hi=0.95, width=1.4, angle=-28))
    #--- Its planks and plates across the slope, the torn edges' lines.
    for k in range(6):
        y0 = -76 + k * 12
        light.append(op('outline', points=[P(hx - 100 + k * 6, y0 + 6), P(hx - 20 + k * 3, y0 + 22), P(hx + 60 - k * 4, y0 + 40)], closed=False,
                        width=2.2 * max(s, 0.5), weight=0.9))
    #--- Torn plates catching the light along the high edge, the turret's top.
    light += [op('form', points=[P(hx - 92, -68), P(hx - 78, -80), P(hx - 60, -74), P(hx - 70, -62)], lo=0.1, hi=0.5, sharp=True),
              op('form', points=[P(hx - 40, -70), P(hx - 20, -66), P(hx - 26, -56), P(hx - 44, -60)], lo=0.1, hi=0.5, sharp=True),
              op('form', points=[P(hx + 44, -30), P(hx + 58, -36), P(hx + 74, -30), P(hx + 60, -26)], lo=0.1, hi=0.5)]
    #--- The horns: ribs torn up at the high end, twisted back.
    ops += [bent([P(hx - 84, -84), P(hx - 86, -104), P(hx - 78, -120), P(hx - 66, -126)], 5 * s, 2 * s),
            bent([P(hx - 70, -84), P(hx - 66, -102), P(hx - 54, -112)], 4 * s, 1.6 * s),
            bent([P(hx - 98, -66), P(hx - 112, -80)], 3 * s, 1.4 * s)]
    #--- The great arched girder from the water up over the heap's west end, down onto it.
    ops.append(bent([P(hx - 170, 4)] + [P(hx - 170 + 70 * (1 - math.cos(t)), -92 * math.sin(t) - 4) for t in [k * math.pi / 2 / 8 for k in range(1, 9)]]
                    + [P(hx - 100 + 30 * math.sin(t), -96 + 40 * (1 - math.cos(t))) for t in [k * math.pi / 2 / 4 for k in range(1, 5)]], 7 * s, 5 * s))
    #--- A turret's drum at the low end, half sunk; plates and stumps along the waterline.
    ops.append(op('form', points=[P(hx + 40, 2), P(hx + 42, -30), P(hx + 58, -38), P(hx + 76, -32), P(hx + 78, 2)], lo=0.4, hi=0.9))
    for x0, h in ((hx - 140, 12), (hx - 126, 18), (hx + 88, 10), (hx + 98, 6)):
        ops.append(spar(P(x0, 4), P(x0 + 2, -h), 4 * s, 3 * s))
    #--- The mast, tapering, leaning a little east.
    lean = 0.05
    def M(t):
        return P(lean * t, -t)
    ops.append(spar(M(-4), M(250), 13 * s, 7 * s, lo=0.5, hi=0.95))
    #--- The fighting top: a pale drum round the mast high up, its floor's rim, the brackets under it.
    t0 = 196
    c = M(t0)
    light += [op('form', points=[[c[0] - 34 * s, c[1]], [c[0] - 32 * s, c[1] + 22 * s], [c[0] + 32 * s, c[1] + 22 * s], [c[0] + 34 * s, c[1]]],
                 lo=0.05, hi=0.45, sharp=True, angle=0),
              op('form', points=[r1([c[0] + 34 * s * math.cos(a), c[1] + 6 * s * math.sin(a)]) for a in [k * math.pi / 8 for k in range(16)]], lo=0.2, hi=0.6)]
    ops += [spar([c[0] - 30 * s, c[1] + 22 * s], M(t0 - 34), 3 * s, 3 * s), spar([c[0] + 30 * s, c[1] + 22 * s], M(t0 - 34), 3 * s, 3 * s)]
    #--- The topmast's stump over it.
    ops.append(spar(M(250), M(280), 6 * s, 4 * s))
    #--- The stays, slack: from the masthead to the water east and west, and a shroud down to the heap.
    top = M(246)
    for end, sag in ((P(210, 2), 16), (P(-60, 2), 10), (P(30, 2), 6), (P(hx + 60, -38), 12)):
        mid = [(top[0] + end[0]) / 2, (top[1] + end[1]) / 2 + sag * s]
        ops.append(op('outline', points=[top, r1(mid), end], closed=False, width=0.9 * max(s, 0.5), weight=0.7))
    #--- The derrick's boom slanting down west from the mast; a fallen spar along the water at its foot; piles' stumps.
    ops += [spar(M(110), P(-120, -24), 6 * s, 5 * s), spar(P(-6, -4), P(-110, 6), 6 * s, 5 * s)]
    ops.append(op('outline', points=[M(150), P(-120, -24)], closed=False, width=0.8 * max(s, 0.5), weight=0.6))
    for x0, h in ((-24, 22), (14, 26), (26, 14), (54, 10)):
        ops.append(spar(P(x0, 4), P(x0 + 1, -h), 4 * s, 3 * s))
    #--- A lone post leaning out of the water further east.
    ops.append(spar(P(250, 4), P(232, -70), 5 * s, 3 * s))
    #--- Its broken reflection on the water.
    for k in range(5):
        y = 10 + k * 6
        ops.append(op('outline', points=[P(-300 + k * 14, y), P(-60 - k * 10, y)], closed=False, width=1.0 * max(s, 0.5), weight=0.5))
        ops.append(op('outline', points=[P(-10 + k * 4, y), P(8 - k * 2, y)], closed=False, width=1.0 * max(s, 0.5), weight=0.5))
    return ops, light


#--- The bay --------------------------------------------------------------------------------------------------------------------------

def bay():
    """The harbour past the Plaza de Armas: the water, the Cabaña's long wall on its hill across, ships at anchor, and the Maine: what the
    photographs of 1899 show over the water, the mast with its fighting top, a tangle of twisted iron, a flag."""
    W, H = BAY_SIZE
    rnd = random.Random(11981)
    water_y = H - 120
    hill = [[0, water_y], [0, 210], [180, 190], [420, 170], [700, 176], [960, 160], [1240, 180], [1500, 200], [W, 196], [W, water_y]]
    land = [op('form', points=hill, lo=0.1, hi=0.45, width=1.2, angle=20)]
    fort = [op('form', points=[[240, 192], [240, 150], [1180, 140], [1180, 186]], lo=0.05, hi=0.35, sharp=True, width=1.2)]
    for x in range(260, 1180, 46):
        fort.append(op('form', points=box(x, 136, x + 22, 146), sharp=True, lo=0.1, hi=0.4))
    water = [op('form', points=[[0, water_y], [W, water_y], [W, H], [0, H]], lo=0.05, hi=0.3, angle=4, sharp=True)]
    for k in range(40):
        y = water_y + 8 + k * 3
        x = rnd.uniform(0, W - 80)
        water.append(line([x, y], [x + rnd.uniform(30, 120), y], w=0.7, weight=0.4))
    wreck, lit = maine(980, water_y + 6, 1.0)
    ships = []
    for sx in (300, 520, 1400):
        ships += [op('form', points=[[sx - 70, water_y + 2], [sx + 80, water_y + 2], [sx + 60, water_y + 16], [sx - 56, water_y + 16]], lo=0.3, hi=0.7, sharp=True),
                  op('tube', spine=[[sx - 20, water_y], [sx - 20, water_y - 120]], width=3, ribs=0, hi=0.7),
                  op('tube', spine=[[sx + 30, water_y], [sx + 30, water_y - 100]], width=3, ribs=0, hi=0.7)]
    return W, H, [('leafgrey', land), ('stonelight', fort), ('havbay', water), ('chitin', wreck + ships), ('stonelight', lit)]


def fuerza():
    """The Castillo de la Real Fuerza on the bay's edge: its low sloped walls over the moat, the bastion's point, the tower and the
    Giraldilla turning on it."""
    W, H = FUERZA_SIZE
    rnd = random.Random(11991)
    base = H - 30
    wall = [[0, base], [60, 200], [W - 260, 200], [W - 160, 150], [W - 40, 200], [W, base]]
    stone = [op('wall', points=wall, lo=0.06, hi=0.4), op('courses', points=wall, course=24, block=70, weight=0.4),
             op('wall', points=box(240, 80, 340, 210), lo=0.06, hi=0.4), op('courses', points=box(240, 80, 340, 210), course=22, block=50, weight=0.4),
             op('opening', at=[272, 110], size=[36, 60], arch='round', depth=8)]
    stone += stone_marks(rnd, 60, 200, W - 60, base, 40)
    iron = [op('tube', spine=[[290, 80], [290, 20]], width=4, ribs=0, hi=0.8), op('form', points=[[282, 22], [298, 22], [296, 8], [304, 0], [290, 4], [284, 10]], lo=0.2, hi=0.7),
            op('form', points=[[0, base], [W, base], [W, H], [0, H]], lo=0.2, hi=0.55, sharp=True, angle=6)]
    return W, H, [('stonelight', stone), ('bark', iron)]


#--- The tram ---------------------------------------------------------------------------------------------------------------------

def tramcar():
    """A horse car of the Ferrocarril Urbano: a long body of planks under a roof on posts, open sides and benches, its little platforms at
    both ends, the wheels small (the game turns and sizes them), drawn twice the size seen."""
    W, H = TRAM_SIZE
    rnd = random.Random(12001)
    s0, s1, deck = TRAM_STEP
    roof = [op('form', points=[[s0 + 20, 20], [W - 60, 20], [W - 30, 44], [s0 + 4, 44]], lo=0.1, hi=0.55, sharp=True), under(s0 + 10, W - 40, 44, 16)]
    body = [op('form', points=box(s1, 196, W - 84, 260), sharp=True, lo=0.1, hi=0.6)]
    for x in range(s1 + 12, W - 84, 26):
        body.append(line([x, 198], [x, 258], w=0.8, weight=0.45))
    posts = []
    for x in range(s1 + 6, W - 70, 74):
        posts.append(op('tube', spine=[[x, 46], [x, 198]], width=6, style='groove', ribs=0.5, hi=0.8))
    for x in range(s1 + 36, W - 100, 74):
        posts += [op('form', points=box(x, 150, x + 42, 160), sharp=True, lo=0.3, hi=0.7)]
    #--- The rear platform: its deck of planks on the body's sills, the dash rail round its end and the grab post up to the roof, the iron step under.
    rear = [op('form', points=box(s0, deck, s1 + 4, deck + 18), sharp=True, lo=0.2, hi=0.7),
            op('form', points=box(s0 + 30, deck + 18, s0 + 70, deck + 30), sharp=True, lo=0.3, hi=0.8)]
    for x in range(s0 + 18, s1, 22):
        rear.append(line([x, deck + 2], [x, deck + 16], w=0.7, weight=0.4))
    rear += [op('tube', spine=[[s0 + 6, deck], [s0 + 6, 150], [s0 + 50, 150], [s0 + 50, deck]], width=4, ribs=0, hi=0.8),
             op('tube', spine=[[s0 + 6, 150], [s0 + 6, 120], [s0 + 40, 46]], width=4, ribs=0, hi=0.8),
             op('tube', spine=[[s1 - 4, deck], [s1 - 4, 46]], width=6, style='groove', ribs=0.5, hi=0.8)]
    ends = rear + [op('form', points=box(W - 84, 250, W - 10, 262), sharp=True, lo=0.2, hi=0.7),
                   op('tube', spine=[[W - 16, 250], [W - 16, 120], [W - 60, 46]], width=4, ribs=0, hi=0.8), op('port', at=[W / 2, 228], r=12, ribbed=True)]
    board = havana.lettering(150, 54, W - 300, 26, rnd)
    return W, H, [('havgreen', body + roof), ('beige', posts), ('bark', ends), ('papel', board)]


def tram_step():
    W, H = STEP_SIZE
    return W, H, [('bark', [op('form', points=box(0, 0, W, H), sharp=True, lo=0.25, hi=0.7)])]


def switch(thrown):
    """The points' lever by the rails: an iron stand, the long lever with its ball weight, set for the depot or thrown for the main line."""
    W, H = SWITCH_SIZE
    a = -0.5 if thrown else 0.5
    hub = [W / 2, H - 40]
    tip = [hub[0] + 60 * math.sin(a), hub[1] - 100 * math.cos(a)]
    iron = [op('form', points=box(W / 2 - 18, H - 40, W / 2 + 18, H), sharp=True, lo=0.3, hi=0.8), op('port', at=hub, r=8, ribbed=True),
            op('tube', spine=[hub, r1(tip)], width=6, ribs=0, hi=0.9), op('ball', at=r1([hub[0] - 26 * math.sin(a), hub[1] + 20 * math.cos(a) - 6]), r=9)]
    paint = [op('form', points=ellipse(tip[0], tip[1], 7, 7, 10), lo=0.1, hi=0.5)]
    return W, H, [('chitin', iron), ('rojo', paint)]


#--- The banner hoist -------------------------------------------------------------------------------------------------------------

def banner_frame():
    """The workers' banner on its frame, lying to be hoisted: two poles, the cloth in the flag's colours, its star, tassels."""
    W, H = BANNER_FRAME
    top = H - BANNER_CLOTH - 20
    def P(u, v):
        return [round(14 + (W - 28) * u, 1), round(top + 20 + (BANNER_CLOTH - 30) * v + 4 * math.sin(u * 7), 1)]
    f = havana.cuban_flag(P, 16)
    wood = [op('tube', spine=[[10, 0], [10, H]], width=10, ribs=0, hi=0.9), op('tube', spine=[[W - 10, 0], [W - 10, H]], width=10, ribs=0, hi=0.9),
            op('tube', spine=[[4, top + 10], [W - 4, top + 10]], width=8, ribs=0.4, style='groove', hi=0.85), op('tube', spine=[[4, 24], [W - 4, 24]], width=8, ribs=0.4, style='groove', hi=0.85),
            op('tube', spine=[[14, 30], [W - 14, top]], width=4, ribs=0, hi=0.85), op('tube', spine=[[W - 14, 30], [14, top]], width=4, ribs=0, hi=0.85),
            op('port', at=[W / 2, 12], r=8, ribbed=True)]
    return W, H, [('bark', wood), ('papel', f['white']), ('flagblue', f['blue']), ('rojo', f['red']), ('papel', f['star'])]


def basket():
    """The counterweight: a basket of stones on a rope, woven, its handles iron."""
    W, H = BASKET_SIZE
    shape = [[6, 20], [W - 6, 20], [W - 16, H - 4], [16, H - 4]]
    wick = [op('form', points=shape, along=[[W / 2, 20], [W / 2, H - 4]], lo=0.15, hi=0.7)]
    for y in range(28, H - 6, 9):
        wick.append(line([8 + (y - 20) * 0.12, y], [W - 8 - (y - 20) * 0.12, y], w=0.9, weight=0.55))
    stones = [op('form', points=ellipse(26 + k * 20, 18 - (k % 2) * 4, 12, 9, 10), lo=0.15, hi=0.6) for k in range(4)]
    iron = [op('tube', spine=[[10, 22], [W / 2, 0], [W - 10, 22]], width=4, ribs=0, hi=0.9)]
    return W, H, [('beige', wick), ('gris', stones), ('chitin', iron)]


def gallows():
    """A timber gallows planted at the kerb, the sheave at its arm's end, the rope's coil on its cleat."""
    W, H = GALLOWS_SIZE
    wood = [op('tube', spine=[[30, H], [30, 20]], width=18, ribs=0.3, style='rib', hi=0.85), op('tube', spine=[[20, 30], [W - 10, 30]], width=14, ribs=0.3, style='rib', hi=0.85),
            op('tube', spine=[[30, 150], [110, 32]], width=9, ribs=0, hi=0.85), op('port', at=[W - 20, 46], r=16, ribbed=True),
            op('form', points=ellipse(42, H - 160, 12, 18, 12), lo=0.3, hi=0.8)]
    return W, H, [('bark', wood)]


def crate():
    """A market crate of planks, iron-strapped, stencil marks on its side."""
    W, H = CRATE_SIZE
    rnd = random.Random(12071)
    ops = [op('form', points=box(2, 2, W - 2, H - 2), sharp=True, lo=0.12, hi=0.6)]
    for y in range(26, H - 10, 26):
        ops.append(line([4, y], [W - 4, y], w=1.0, weight=0.6))
    ops += [op('rivets', path=[[10, 8], [W - 10, 8]], spacing=14, r=1.3), op('rivets', path=[[10, H - 8], [W - 10, H - 8]], spacing=14, r=1.3)]
    ops += havana.lettering(18, H / 2 - 7, W - 36, 14, rnd)
    return W, H, [('snag', ops)]


#--- The volanta down the drain ---------------------------------------------------------------------------------------------------

def plank():
    """A squared beam, old timber split along its grain, an iron strap at each end."""
    W, H = PLANK_SIZE
    ops = [op('form', points=box(1, 2, W - 1, H - 2), along=[[0, H / 2], [W, H / 2]], sharp=True, lo=0.15, hi=0.6),
           line([6, H * 0.4], [W - 8, H * 0.45], w=0.8, weight=0.5), line([20, H * 0.7], [W - 30, H * 0.68], w=0.8, weight=0.45)]
    for x in (60, 170):
        ops.append(op('outline', points=ellipse(x, H / 2, 8, 5, 10), closed=True, width=0.8, weight=0.6))
    for x in (14, W - 14):
        ops += [op('form', points=box(x - 6, 0, x + 6, H), sharp=True, lo=0.4, hi=0.85), op('rivets', path=[[x, 8], [x, H - 8]], spacing=12, r=1.3)]
    return W, H, [('snag', ops)]


def arch():
    """A house built over the street on an arch, as the Arco de Belén spans Acosta street: its two piers, the round arch, two storeys
    over it with their windows and a balcony, old stone stained down from its cornice."""
    W, H = ARCH_SIZE
    x0, x1 = ARCH_OPEN
    rnd = random.Random(12261)
    wall = [op('wall', points=box(0, 40, W, H), lo=0.08, hi=0.42), op('courses', points=box(0, 40, W, H), course=24, block=66, weight=0.42),
            op('opening', at=[x0, H - ARCH_OPEN_H], size=[x1 - x0, ARCH_OPEN_H], arch='round', depth=50)]
    for k in range(3):
        cx = 120 + k * 200
        wall.append(op('opening', at=[cx - 30, 80], size=[60, 150], depth=10, louvers=5))
        wall.append(op('opening', at=[cx - 30, 300], size=[60, 150], arch='segment', depth=10, louvers=5))
    trim = [op('form', points=box(-6, 30, W + 6, 46), sharp=True, fine=True, lo=0.12, hi=0.55), under(0, W, 46, 22),
            op('form', points=box(-4, H - ARCH_OPEN_H - 30, W + 4, H - ARCH_OPEN_H - 16), sharp=True, fine=True, lo=0.12, hi=0.55)]
    trim += havana.slab(250, 390, 470, 9) + havana.balustrade(254, 386, 436, 34)
    wall += stone_marks(rnd, 0, 46, W, H, 60)
    return W, H, [('stonedark', wall), ('stonelight', trim)]


def lever_stone():
    W, H = STONE_SIZE
    return W, H, [('gris', [op('form', points=[[4, H], [8, 14], [30, 2], [52, 12], [56, H]], lo=0.15, hi=0.65)])]


#--- The solar --------------------------------------------------------------------------------------------------------------------

def solar_front():
    """The solar's front on O'Reilly street: two storeys gone shabby, the great zaguán's gate open on the courtyard, balconies with
    washing on them, a broken parapet."""
    W = SOLAR_W
    H = SOLAR_ROOF + 40
    rnd = random.Random(12111)
    wall = [op('wall', points=box(0, 40, W, H), lo=0.06, hi=0.42), op('courses', points=box(0, 40, W, H), course=24, block=60, weight=0.35)]
    wall += [op('opening', at=[W / 2 - 80, H - 250], size=[160, 250], arch='round', depth=40),
             op('opening', at=[30, H - 200], size=[70, 170], arch='segment', depth=12, door=True, plank=8),
             op('opening', at=[W - 100, H - 200], size=[70, 170], arch='segment', depth=12, door=True, plank=8)]
    for k in range(3):
        cx = 90 + k * 170
        wall.append(op('opening', at=[cx - 30, 70], size=[60, 150], depth=10, louvers=4))
    trim = [op('form', points=box(-6, 40, W + 6, 54), sharp=True, fine=True, lo=0.12, hi=0.55), under(0, W, 54, 18)]
    for k in range(3):
        cx = 90 + k * 170
        trim += havana.slab(cx - 46, cx + 46, 220, 9) + havana.balustrade(cx - 42, cx + 42, 186, 34)
    for _ in range(14):
        sx = rnd.uniform(10, W - 20)
        wall.append(op('hatch', region=box(sx, 56, sx + rnd.uniform(6, 16), 56 + rnd.uniform(40, 200)), angle=90, lo=0.1, hi=0.45))
    cloth = []
    for k in range(4):
        x = 60 + k * 120
        cloth.append(op('form', points=[[x, 190], [x + 40, 190], [x + 38, 236], [x + 2, 232]], lo=0.0, hi=0.25, sharp=True))
    return W, H, [('stonedark', wall), ('papel', trim), ('papel', cloth)]


def solar_court():
    """The courtyard of the solar, its back: two storeys of rooms opening on it, doors and curtains, the upper gallery's posts and the
    wooden rail, buckets, a laundry tub, the roof's edge and the sky."""
    W, H = SOLAR_W + 140, COURT_H
    rnd = random.Random(12121)
    up = H - SOLAR_UP
    wall = [op('wall', points=box(0, 60, W, H), lo=0.1, hi=0.45), op('courses', points=box(0, 60, W, H), course=24, block=56, weight=0.3)]
    for k in range(5):
        x = 30 + k * 128
        wall.append(op('opening', at=[x, H - 190], size=[70, 190], depth=10, door=k % 2 == 0, plank=7))
        wall.append(op('opening', at=[x, up - 170], size=[70, 160], depth=10, door=k % 2 == 1, plank=7))
    for _ in range(18):
        sx = rnd.uniform(10, W - 20)
        wall.append(op('hatch', region=box(sx, 70, sx + rnd.uniform(6, 16), 70 + rnd.uniform(40, 260)), angle=90, lo=0.12, hi=0.5))
    wood = [op('form', points=box(0, up, W, up + 14), sharp=True, lo=0.2, hi=0.7)]
    for x in range(10, W, 92):
        wood.append(op('tube', spine=[[x, H], [x, up + 14]], width=8, ribs=0, hi=0.85))
        wood.append(op('tube', spine=[[x, up], [x, up - 180]], width=6, ribs=0, hi=0.85))
    wood.append(op('tube', spine=[[0, up - 60], [W, up - 60]], width=5, ribs=0, hi=0.85))
    for x in range(14, W, 14):
        wood.append(line([x, up - 58], [x, up - 2], w=1.0, weight=0.6))
    things = [op('form', points=[[90, H - 40], [170, H - 40], [160, H - 4], [100, H - 4]], lo=0.15, hi=0.6, sharp=True),
              op('form', points=[[400, H - 36], [440, H - 36], [436, H - 2], [404, H - 2]], lo=0.15, hi=0.6, sharp=True)]
    curtains = [op('form', points=[[30 + k * 128, H - 186], [100 + k * 128, H - 186], [96 + k * 128, H - 100], [34 + k * 128, H - 120]], lo=0.05, hi=0.4)
                for k in (1, 3)]
    return W, H, [('stonelight', wall), ('snag', wood), ('gris', things), ('firebrick', curtains)]


def solar_gallery():
    """A length of the solar's wooden gallery seen cut: its boards and the rail on them."""
    W, H = 300, 70
    ops = [op('form', points=box(0, 54, W, 66), sharp=True, lo=0.2, hi=0.7), op('tube', spine=[[0, 8], [W, 8]], width=5, ribs=0, hi=0.85)]
    for x in range(8, W, 14):
        ops.append(line([x, 10], [x, 54], w=1.0, weight=0.6))
    return W, H, [('snag', ops)]


def ladder():
    """A ladder of poles and rungs up to the roof's hatch."""
    W, H = 60, LADDER_H
    ops = [op('tube', spine=[[10, H], [12, 0]], width=7, ribs=0, hi=0.85), op('tube', spine=[[50, H], [48, 0]], width=7, ribs=0, hi=0.85)]
    for y in range(14, H, 28):
        ops.append(op('tube', spine=[[10, y], [50, y]], width=4, ribs=0, hi=0.85))
    return W, H, [('snag', ops)]


def roof():
    """The solar's flat roof seen cut, the azotea's tiles and its broken parapet, a water tank."""
    W, H = SOLAR_W, 60
    ops = [op('form', points=box(0, 30, W, 52), sharp=True, fine=True, lo=0.12, hi=0.55), op('form', points=box(0, 10, 20, 30), sharp=True, lo=0.1, hi=0.5),
           op('form', points=box(W - 60, 0, W - 10, 30), sharp=True, lo=0.1, hi=0.5)]
    return W, H, [('stonelight', ops)]


def washing(kind):
    """Washing on a line across the courtyard: sheets, or shirts and a skirt, pegged, sagging, the line's ends knotted."""
    W, H = 300, 120
    ops = [op('outline', points=[[0, 8], [W / 2, 18], [W, 8]], width=1.0, weight=0.7)]
    cloth = []
    if kind == 'sheets':
        for x0 in (20, 150):
            cloth.append(op('form', points=[[x0, 10 + x0 * 0.04], [x0 + 110, 14 + x0 * 0.02], [x0 + 104, 100], [x0 + 6, 106]], lo=0.0, hi=0.22, angle=88))
    else:
        for x0 in (20, 90, 170, 230):
            cloth.append(op('form', points=[[x0, 12], [x0 + 50, 14], [x0 + 46, 64], [x0 + 30, 58], [x0 + 20, 70], [x0 + 4, 62]], lo=0.0, hi=0.3))
    return W, H, [('bark', ops), ('papel' if kind == 'sheets' else 'beige', cloth)]


#--- The bookshop -----------------------------------------------------------------------------------------------------------------

def bookshop():
    """A bookshop under the portales: its tall case of books to the ceiling, the counter, piles of papers; its board."""
    W, H = SHOP_SIZE
    rnd = random.Random(12191)
    case = [op('form', points=box(20, H - CASE_TOP - 10, 240, H), sharp=True, lo=0.25, hi=0.7)]
    books = []
    for y in range(H - CASE_TOP, H - 20, 54):
        case.append(op('form', points=box(22, y + 44, 238, y + 50), sharp=True, lo=0.3, hi=0.8))
        x = 26
        while x < 232:
            w = rnd.uniform(6, 13)
            hh = rnd.uniform(30, 42)
            books.append(op('form', points=box(x, y + 44 - hh, x + w, y + 44), sharp=True, lo=rnd.uniform(0.1, 0.5), hi=rnd.uniform(0.5, 0.95), width=0.8))
            x += w + rnd.uniform(0.5, 2)
    counter = [op('form', points=box(270, H - 110, W - 10, H), sharp=True, lo=0.2, hi=0.6), op('form', points=box(262, H - 118, W - 4, H - 108), sharp=True, lo=0.2, hi=0.7)]
    papers = []
    for k in range(5):
        y = H - 118 - k * 8
        papers.append(op('form', points=box(290 + k * 2, y - 8, 360 + k * 3, y), sharp=True, lo=0.0, hi=0.25))
    board = havana.lettering(40, 20, W - 80, 36, rnd)
    return W, H, [('bark', case + counter), ('beige', books), ('papel', papers + board)]


def petal(paper, seed):
    rnd = random.Random(seed)
    W, H = 16, 12
    pts = [[1, 6], [5, 1 + rnd.uniform(0, 1)], [11, 1], [15, 5], [12, 10], [5, 11]]
    return W, H, [(paper, [op('form', points=pts, lo=0.05, hi=0.4, width=0.7)])]


#--- What has no picture: solids nobody sees, a clear card of the size each needs.
#--- A crowd's wall reaches higher than any jump and pull-up, so it is a wall and never a ledge.
TRAM_SEEN = 0.5 / TRAM_DENSITY
CLEAR = {'BP1240JAMCLEAR': (60, 720), 'BP1241TRAMSTEPCLEAR': (round((TRAM_STEP[1] - TRAM_STEP[0]) * TRAM_SEEN), 16),
         'BP1242TRAMROOFCLEAR': (round((TRAM_ROOF[1] - TRAM_ROOF[0]) * TRAM_SEEN), 12),
         'BP1243TRAMWALLCLEAR': (10, round((TRAM_STEP[2] - TRAM_ROOF[2]) * TRAM_SEEN))}


DRAWINGS = [
    (OVAL, "Martí's portrait in an oval frame with laurel and a crape bow, carried on a pole over the heads (havana_ways.py composes his drawing in).", oval_frame, 11861),
    (PRINT, "Martí's portrait printed on a broadside tacked to a lath, carried on a pole.", print_frame, 11871),
    (BANNER, 'A white cloth with a mourning border hung from a balcony; his portrait is sewn on by havana_ways.py.', banner_cloth, 11881),
    (MEDALLION, 'A round frame in a laurel wreath with a ribbon in the flag\'s colours, his portrait in it, on a house front.', medallion, 11891),
    (POSTER, 'A print of Martí pasted to a wall, its corner peeled.', poster, 11901),
    ('BP1191PALACEPATIO', "The palace patio's far side: two storeys of arches, coral stone, its lamps; L15 inside the palace.", patio, 11911),
    ('BP1224PALACEEAST', "The palace patio's east wing behind the grand stair, in shade.", patio_end, 12241),
    ('BP1192PALACEZAGUAN', 'The zaguán from the portales to the patio, its walls in shade under the vault, a lantern.', zaguan, 11921),
    ('BP1193COLUMBUS', "Columbus in white marble on his pedestal, in the palace patio.", columbus, 11931),
    ('BP1194PALACEARCADE', "Two arches of the patio's near side under the upper gallery.", arcade, 11941),
    ('BP1195PALACESTAIR', 'The grand stair from the patio to the upper gallery, side on, its rail.', stair, 11951),
    ('BP1196PALACEGALLERY', "A length of the upper gallery's slab, seen cut.", gallery, 11961),
    ('BP1197PALACEGALLERYRAIL', "The upper gallery's iron rail, drawn over him (FrontTexture).", gallery_rail, 11971),
    ('BP1198PALACEWALL', "The palace's east wall at the stair's head, a shut door on the landing: the chapter's east end.", east_wall, 11981),
    ('BP1199BAY', 'The harbour past the Plaza de Armas: the Cabaña across, ships at anchor, the wreck of the Maine with its mast and a flag (1899).', bay, 11991),
    ('BP1201FUERZA', 'The Castillo de la Real Fuerza on the bay, its tower and the Giraldilla.', fuerza, 12011),
    (TRAM, "A horse car of Havana's tramway, its platforms at both ends (the Street's tram).", tramcar, 12001),
    ('BP1202TRAMSTEP', "The tram's rear platform he rides on: the moving solid.", tram_step, 12021),
    ('BP1203SWITCHSET', "The points' lever by the rails, set for the depot.", lambda: switch(False), 12031),
    ('BP1204SWITCHTHROWN', "The points' lever thrown for the main line.", lambda: switch(True), 12041),
    ('BP1205BANNERFRAME', "The workers' banner on its frame, the flag's colours: hoisted by the counterweight.", banner_frame, 12051),
    ('BP1206BASKET', 'The counterweight, a basket of stones on the rope.', basket, 12061),
    ('BP1207GALLOWS', 'A timber gallows at the kerb with the sheave at its arm.', gallows, 12071),
    ('BP1208CRATE', 'A market crate, iron-strapped: pushed.', crate, 12081),
    ('BP1209PLANK', 'A plank on its stone under the wheel of the volanta stuck in the drain; his weight on its raised end levers it out.', plank, 12091),
    ('BP1225ARCH', 'A house built over the street on an arch, as the Arco de Belén: the volanta is stuck in its opening.', arch, 12251),
    ('BP1210LEVERSTONE', 'The stone the plank turns on.', lever_stone, 12101),
    ('BP1211SOLARFRONT', "A solar's front on O'Reilly street, its gate open on the courtyard.", solar_front, 12111),
    ('BP1212SOLARCOURT', "The solar's courtyard: rooms round it in two storeys, the wooden gallery.", solar_court, 12121),
    ('BP1214SOLARGALLERY', "A length of the solar's wooden gallery, seen cut.", solar_gallery, 12141),
    ('BP1215SOLARLADDER', "The ladder from the solar's gallery to the roof's hatch.", ladder, 12151),
    ('BP1216SOLARROOF', "The solar's flat roof seen cut, its broken parapet.", roof, 12161),
    ('BP1217WASHING', 'Sheets on a line across the solar.', lambda: washing('sheets'), 12171),
    ('BP1218WASHINGB', 'Shirts and a skirt on a line across the solar.', lambda: washing('shirts'), 12181),
    ('BP1219BOOKSHOP', 'A bookshop under the portales: its tall case of books, the counter, papers.', bookshop, 12191),
    ('BP1220PETALRED', 'A petal thrown from a balcony.', lambda: petal('rojo', 1), 12201),
    ('BP1221PETALWHITE', 'A petal thrown from a balcony.', lambda: petal('papel', 2), 12211),
    ('BP1222PETALPINK', 'A petal thrown from a balcony.', lambda: petal('rust', 3), 12221),
]


def main(only=()):
    entries = []
    for name, note, maker, seed in DRAWINGS:
        if only and name not in only:
            continue
        W, H, cards = maker()
        stack = []
        for i, (paper, ops) in enumerate(c for c in cards if c[1]):
            part = name if i == 0 else f'{name}_{i}'
            write(part, plain(dict(Note=note if i == 0 else f'Card {i} of {name}, stacked over it.', Size=[W, H], Seed=seed + i, Paper=paper, Ops=ops)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), Mipmaps=True))
    upsert(entries)
    print(' '.join(e['Name'] for e in entries))


def rig(name, grip, top, high=True):
    with open(pictures.rig(name + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(Note='A portrait carried as a flag is: its grip at the pivot, held up over the heads (High). Written by tools/ballpen/havana_ways.py.',
                       Parts={'Flag': {'Origin': [v * K for v in grip], 'TopAt': [v * K for v in top]}}, Density=K, **({'High': 1} if high else {})), f, indent=1)
        f.write('\n')


def compose():
    """After build.py: his Martí into each frame, the carried ones' rigs, the clear cards."""
    set_in(OVAL, OVAL, OVAL_PIC, K, oval=True, tone=(70, 52, 38))
    set_in(PRINT, PRINT, PRINT_PIC, K, mirror=True, tone=(46, 40, 52))
    set_in(BANNER, BANNER, BANNER_PIC)
    set_in(MEDALLION, MEDALLION, MEDALLION_PIC, oval=True, mirror=True)
    set_in(POSTER, POSTER, POSTER_PIC, tone=(150, 44, 34), crop=(40, 0, 440, 520))
    rig(OVAL, OVAL_GRIP, (65, 6))
    rig(PRINT, PRINT_GRIP, (60, 6))
    #--- The first portrait (havana_end.py) held up the same way.
    rig(havana_end.PORTRAIT, havana_end.PORTRAIT_GRIP, (65, 8))
    with open(pictures.rig(TRAM + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        W, H = TRAM_SIZE
        json.dump(dict(Note="The tram's places in its body's own pixels: its axles, the platform, the driver's stool, the fares' hips. Written by tools/ballpen/havana_ways.py.",
                       Kind='tram', Density=TRAM_DENSITY, Body=TRAM, Origin=list(TRAM_AXLE), Wheels=[dict(At=list(TRAM_AXLE), R=TRAM_R), dict(At=[W - 150, TRAM_AXLE[1]], R=TRAM_R)],
                       ShaftAt=[W - 12, 250], Passenger=[[230, 240], [330, 240], [430, 240], [530, 240]], Seat=[W - 46, 262], HorseAt=[W + 190, 120], Rider=False,
                       Standing=TRAM_STANDING,
                       Pace=[90, 110]), f, indent=1)
        f.write('\n')
    #--- The arch's opening cut clear: the street, the crowd and the carriage stuck in it seen through it.
    im = Image.open(pictures.place('BP1225ARCH.png')).convert('RGBA')
    a = np.asarray(im).copy()
    x0, x1 = ARCH_OPEN
    W, H = ARCH_SIZE
    r = (x1 - x0) / 2
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    spring = H - ARCH_OPEN_H + r
    inside = (xx > x0 + 4) & (xx < x1 - 4) & ((yy > spring) | ((xx - (x0 + x1) / 2) ** 2 + (yy - spring) ** 2 < (r - 4) ** 2))
    a[inside] = 0
    Image.fromarray(a).save(pictures.place('BP1225ARCH.png'))
    for name, (w, h) in CLEAR.items():
        Image.new('RGBA', (w, h), (0, 0, 0, 0)).save(pictures.place(name + '.png'))
    build.register(list(CLEAR), {n: False for n in CLEAR})


if __name__ == '__main__':
    if '--compose' in sys.argv:
        compose()
    else:
        main(set(sys.argv[1:]))
