"""L15's end and its near layer (Fabio, 2026-12-02), from BP1160.

The end: the Palace of the Captains General, where Gómez reviewed the procession from a balcony on 24 February 1899 (the US press of the
next day): its portales, the balcony he comes out on (the rail, the slab he stands on and the pilasters either side are pieces of their
own, so the level can stand him there with the rail over his legs), the American flag of 1899 on its roof, and the portrait of Martí the
patriotic clubs carry past under it, his own drawing (round 5's Martí) in a frame with a mourning ribbon.
The near layer, drawn in front of his plane and pale (his ask: "not too dark, but light colored"): a column and the springing of the
portales' arches, an iron farol, a guardacantón (an old cannon planted at a corner), a balcony overhead.
Change this and rerun it, never the JSON or the PNGs:
    py tools/ballpen/havana_end.py
    py tools/ballpen/build.py <the names it prints> --register
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buildings import op, box, under
from palmar import write, upsert, r1
from square import plain
import havana
import build

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
ART = os.path.join(ROOT, 'art', 'ballpen')
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
MARTI = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\marti_700.png'

#--- The palace, and its balcony in the palace's own pixels: the middle three bays, the floor on the upper doors' sills.
PALACE = 'BP1166PALACE'
PALACE_SPEC = dict(seed=11661, bays=9, floors=2, ground='portal', paper='stonelight', trim='papel', courses=True, balusters=True, urns=True,
                   flags=0, open=(3, 4, 5), note='The Palace of the Captains General: its portales nine arches long, the balcony over the middle three.')
BALCONY = (havana.SIDE + 3 * havana.BAY - 14, havana.SIDE + 6 * havana.BAY + 14)
FLOOR = havana.CORNICE + havana.PARAPET + 34 + 22 + 160
#--- The parapet's top, where the flag's pole is stepped.
ROOF = 34
RAIL_H, SLAB_H, PIER = 84, 16, (34, 250)
FLAG_SIZE, FLAG_FOOT = (300, 440), (22, 436)
#--- The portrait carried on its pole: drawn at the size seen, printed half again for the Street rig (Density 1.5), gripped at the pivot.
K = 1.5
PORTRAIT = 'BP1172PORTRAIT'
PORTRAIT_SIZE, PORTRAIT_GRIP = (130, 290), (65, 250)
FRAME = (14, 8, 116, 136)


def pale(ops, hi=0.5):
    """Lighter hatching for the near layer: every op's darkest tone held down."""
    out = []
    for o in ops:
        o = dict(o)
        if o['Op'] in ('form', 'hatch', 'wall', 'tube'):
            o['Hi'] = min(o.get('Hi', 0.85), hi)
        out.append(o)
    return out


def column():
    """A column of the portales close to the view, and the springing of the two arches it carries, cut by the frame."""
    W, H = 320, 1150
    cx = W / 2
    left = [[cx - 96, 250], [cx - 110, 200], [cx - 128, 150], [cx - 145, 112], [0, 92]]
    right = [[W - x, y] for x, y in left]
    wall = [[0, 0], [W, 0], [W, 92]] + right[::-1] + left
    haunch = [op('wall', points=wall, lo=0.02, hi=0.3), op('courses', points=wall, course=24, block=70, weight=0.35)]
    haunch += [op('outline', points=left, closed=False, width=2.0), op('outline', points=right, closed=False, width=2.0)]
    haunch += [op('shadow', points=[[0, 92]] + left[::-1] + [[cx - 96, 300], [0, 300]], edge=left[::-1], reach=30, hi=0.5)]
    rnd = random.Random(11601)
    for _ in range(6):
        sx = rnd.uniform(20, W - 30)
        haunch.append(op('hatch', region=box(sx, 10, sx + rnd.uniform(6, 14), 10 + rnd.uniform(30, 80)), angle=90, lo=0.04, hi=0.25))
    shaft = [op('form', points=box(cx - 100, 236, cx + 100, 262), sharp=True, fine=True, lo=0.04, hi=0.4),
             op('form', points=box(cx - 86, 262, cx + 86, 294), sharp=True, fine=True, lo=0.04, hi=0.4), under(cx - 84, cx + 84, 294, 26, hi=0.5),
             op('tube', spine=[[cx, 1080], [cx, 296]], width=128, style='groove', ribs=0.4, hi=0.5, bands=[0.62]),
             op('form', points=box(cx - 92, 1060, cx + 92, 1090), sharp=True, fine=True, lo=0.04, hi=0.4),
             op('form', points=box(cx - 108, 1090, cx + 108, H), sharp=True, fine=True, lo=0.04, hi=0.42),
             op('port', at=[cx, 680], r=13, ribbed=True)]
    return W, H, [('stonelight', haunch), ('papel', shaft)]


def lamp():
    """A farol of Havana's streets: a fluted iron post on its plinth, a collar, the lantern's glass box under its little roof and finial."""
    W, H = 150, 1000
    cx = W / 2
    iron = [op('form', points=box(cx - 34, 930, cx + 34, H), sharp=True, fine=True, lo=0.05, hi=0.45),
            op('form', points=box(cx - 26, 900, cx + 26, 930), sharp=True, fine=True, lo=0.05, hi=0.45),
            op('tube', spine=[[cx, 902], [cx, 560], [cx, 214]], width=[30, 18], style='groove', ribs=0.5, hi=0.5, bands=[0.18, 0.6]),
            op('port', at=[cx, 640], r=9, ribbed=True),
            op('tube', spine=[[cx, 250], [cx - 30, 236], [cx - 34, 214], [cx - 18, 206]], width=5, ribs=0, hi=0.5),
            op('tube', spine=[[cx, 250], [cx + 30, 236], [cx + 34, 214], [cx + 18, 206]], width=5, ribs=0, hi=0.5),
            op('form', points=box(cx - 22, 196, cx + 22, 214), sharp=True, lo=0.08, hi=0.5),
            op('form', points=[[cx - 50, 92], [cx + 50, 92], [cx, 44]], sharp=True, lo=0.08, hi=0.5),
            op('ball', at=[cx, 36], r=8)]
    glass = [op('form', points=[[cx - 30, 196], [cx + 30, 196], [cx + 42, 92], [cx - 42, 92]], sharp=True, lo=0.0, hi=0.16),
             op('outline', points=[[cx, 96], [cx, 194]], width=1.2, weight=0.6), op('outline', points=[[cx - 36, 144], [cx + 36, 144]], width=1.0, weight=0.5)]
    return W, H, [('leafgrey', iron), ('papel', glass)]


def bollard():
    """A guardacantón: an old cannon set muzzle up into a corner's pavement against the cartwheels, its ring at the mouth."""
    W, H = 120, 270
    cx = W / 2
    ops = [op('tube', spine=[[cx, H], [cx, 150], [cx, 40]], width=[78, 56], style='groove', ribs=0.35, hi=0.5, bands=[0.25, 0.8]),
           op('form', points=box(cx - 38, 22, cx + 38, 42), sharp=True, fine=True, lo=0.06, hi=0.45),
           op('form', points=[[cx - 30, 24], [cx, 16], [cx + 30, 24], [cx, 31]], lo=0.4, hi=0.8),
           op('rivets', path=[[cx - 30, 210], [cx + 30, 210]], spacing=15, r=1.6)]
    return W, H, [('gris', ops)]


def balcony_over():
    """A balcony overhead, its corner come into the top of the frame: the iron rail, the slab and its corbels, a pot of trailing leaves."""
    W, H = 560, 330
    iron = havana.balustrade(10, W - 10, 40, 120, step=14)
    stone = [op('form', points=box(0, 168, W, 196), sharp=True, fine=True, lo=0.04, hi=0.4), under(10, W - 10, 196, 30, hi=0.45)]
    for x in (60, W / 2, W - 60):
        stone.append(op('form', points=[[x - 22, 196], [x + 22, 196], [x + 18, 226], [x + 6, 262], [x - 8, 270], [x - 16, 250], [x - 18, 222]], lo=0.04, hi=0.45))
    pot = [op('form', points=[[400, 120], [446, 120], [440, 160], [406, 160]], sharp=True, lo=0.05, hi=0.45)]
    leaves = []
    rnd = random.Random(11641)
    for k in range(7):
        x0 = 404 + k * 6
        pts = [[x0, 124], [x0 + rnd.uniform(-30, 30), 170 + k * 10], [x0 + rnd.uniform(-40, 40), 220 + k * 12 + rnd.uniform(0, 40)]]
        leaves.append(op('tube', spine=r1v(pts), width=[4, 1.5], ribs=0, hi=0.5))
        for t in (0.4, 0.7, 0.95):
            p = lerp(pts, t)
            leaves.append(op('form', points=[[p[0] - 7, p[1]], [p[0], p[1] - 5], [p[0] + 7, p[1]], [p[0], p[1] + 6]], lo=0.05, hi=0.5))
    return W, H, [('leafgrey', pale(iron, 0.5)), ('papel', stone), ('copper', pot), ('leaf', leaves)]


def r1v(pts):
    return [r1(p) for p in pts]


def lerp(pts, t):
    a = np.array(pts, float)
    i = min(int(t * (len(a) - 1)), len(a) - 2)
    u = t * (len(a) - 1) - i
    return list(a[i] * (1 - u) + a[i + 1] * u)


def rail():
    """The palace balcony's iron rail, drawn over him when he stands on it."""
    W = BALCONY[1] - BALCONY[0]
    return W, RAIL_H, [('chitin', havana.balustrade(4, W - 4, 6, RAIL_H - 10, step=11))]


def slab():
    W = BALCONY[1] - BALCONY[0] + 2 * PIER[0]
    return W, SLAB_H, [('stonelight', [op('form', points=box(0, 0, W, SLAB_H), sharp=True, fine=True, lo=0.1, hi=0.55)])]


def pier():
    W, H = PIER
    return W, H, [('stonelight', [op('form', points=box(0, 0, W, H), sharp=True, fine=True, lo=0.06, hi=0.45),
                                  op('form', points=box(-2, 0, W + 2, 14), sharp=True, fine=True, lo=0.1, hi=0.55)])]


def us_flag():
    """The flag of the United States as it flew over the palace from 1 January 1899: thirteen stripes, the blue canton with its stars as
    dots, on a pole stepped on the roof's parapet."""
    W, H = FLAG_SIZE
    x0, y0, fly, hoist = 26, 18, 230, 124

    def P(u, v):
        return [round(x0 + fly * u, 1), round(y0 + hoist * v + 14 * u * u + 6 * math.sin(u * 6.0 + v), 1)]

    def band(v0, v1, u0=0.0, u1=1.0, n=12):
        return [P(u0 + (u1 - u0) * k / n, v0) for k in range(n + 1)] + [P(u0 + (u1 - u0) * k / n, v1) for k in range(n, -1, -1)]
    white = [op('form', points=band(0, 1), lo=0.0, hi=0.22, width=1.3, sharp=True)]
    red = [op('form', points=band(k / 13, (k + 1) / 13), lo=0.1, hi=0.5, width=0.8, sharp=True) for k in range(0, 13, 2)]
    blue = [op('form', points=band(0, 7 / 13, 0, 0.4, 6), lo=0.1, hi=0.5, width=1.0, sharp=True)]
    stars = []
    for r in range(5):
        for c in range(9):
            u, v = 0.025 + 0.375 * (c + 0.5 * (r % 2)) / 9.3, 0.04 + (7 / 13 - 0.08) * r / 4
            stars.append(op('dot', at=P(u, v), r=1.4))
    pole = [op('tube', spine=[[FLAG_FOOT[0], FLAG_FOOT[1]], [FLAG_FOOT[0], 8]], width=6, ribs=0, hi=0.85), op('ball', at=[FLAG_FOOT[0], 8], r=6)]
    return W, H, [('bark', pole), ('papel', white), ('rojo', red), ('flagblue', blue), ('papel', stars)]


def portrait_frame():
    """The portrait's frame and pole, printed half again: a carved frame, a mourning crape knotted at its corner, the pole to the hand."""
    W, H = PORTRAIT_SIZE
    x0, y0, x1, y1 = FRAME
    wood = [op('tube', spine=[[65, H - 4], [65, y1 - 6]], width=6, ribs=0, hi=0.9),
            op('form', points=box(x0, y0, x1, y1), sharp=True, lo=0.2, hi=0.7, width=1.6),
            op('rivets', path=[[x0 + 4, y0 + 4], [x1 - 4, y0 + 4]], spacing=10, r=1.2)]
    crape = [op('form', points=[[x1 - 30, y0 - 2], [x1 + 2, y0 - 2], [x1 + 2, y0 + 30]], lo=0.5, hi=0.95, sharp=True),
             op('tube', spine=[[x1 - 2, y0 + 6], [x1 + 6, y0 + 40], [x1 + 2, y0 + 74]], width=[7, 4], ribs=0, hi=0.95),
             op('tube', spine=[[x1 - 6, y0 + 6], [x1 + 14, y0 + 30], [x1 + 18, y0 + 60]], width=[7, 4], ribs=0, hi=0.95)]
    scaled = lambda ops: [scale_op(o, K) for o in ops]
    return round(W * K), round(H * K), [('bark', scaled(wood)), ('chitin', scaled(crape))]


def scale_op(o, k):
    o = dict(o)
    for key in ('Points', 'Spine', 'Path', 'Region'):
        if key in o:
            o[key] = [[round(a * k, 1), round(b * k, 1)] for a, b in o[key]]
    if 'At' in o:
        o['At'] = [round(o['At'][0] * k, 1), round(o['At'][1] * k, 1)]
    for key in ('R', 'Width'):
        if key in o:
            o[key] = [round(w * k, 1) for w in o[key]] if isinstance(o[key], list) else round(o[key] * k, 1)
    return o


def portrait(frame_im):
    """His Martí in the frame: head and shoulders cropped from his drawing, on its own papel, the frame's wood and the crape over it."""
    m = Image.open(MARTI).convert('RGBA')
    head = m.crop((60, 0, 400, 400))
    x0, y0, x1, y1 = [round(v * K) for v in FRAME]
    inner = (x1 - x0 - 16, y1 - y0 - 16)
    head = head.resize((inner[0], round(head.height * inner[0] / head.width)), Image.LANCZOS).crop((0, 0, inner[0], inner[1]))
    out = frame_im.copy()
    out.paste(Image.new('RGBA', inner, (239, 231, 214, 255)), (x0 + 8, y0 + 8))
    out.alpha_composite(head, (x0 + 8, y0 + 8))
    #--- The crape lies over the frame's corner and the picture: laid again from the frame's print where it is darker than the paper.
    a = np.asarray(frame_im).astype(np.float32)
    dark = (a[..., 3] > 0) & (a[..., :3].mean(axis=2) < 90)
    o = np.asarray(out).copy()
    zone = np.ones_like(dark)
    zone[y0 + 8:y0 + 8 + inner[1], x0 + 8:x0 + 8 + inner[0]] = False
    o[dark & zone] = a[dark & zone].astype(np.uint8)
    return Image.fromarray(o)


NEAR = [('BP1160FRONTCOLUMN', 'A column of the portales close to the view and the springing of its arches, pale; L15 near layer.', column, 11601),
        ('BP1161FRONTLAMP', "An iron farol of Havana's streets close to the view, pale; L15 near layer.", lamp, 11611),
        ('BP1162FRONTBOLLARD', 'A guardacantón, an old cannon planted muzzle up at a corner, close to the view; L15 near layer.', bollard, 11621),
        ('BP1164FRONTBALCONY', 'A balcony overhead, its corner come into the top of the frame, pale; L15 near layer.', balcony_over, 11641)]
END = [(PALACE, PALACE_SPEC['note'], lambda: havana.casa(PALACE_SPEC), 11661),
       ('BP1167PALACERAIL', "The palace balcony's iron rail, drawn over him (FrontTexture).", rail, 11671),
       ('BP1168PALACEPIER', 'A stone pilaster at either end of the palace balcony.', pier, 11681),
       ('BP1169PALACESLAB', 'The palace balcony\'s slab, the floor he stands on.', slab, 11691),
       ('BP1170USFLAG', 'The flag of the United States of 1899 on its pole, on the palace roof.', us_flag, 11701),
       ('BP1171PORTRAITFRAME', "The portrait's frame, crape and pole; BP1172PORTRAIT is it with his Martí inside (havana_end.py).", portrait_frame, 11711)]


def main(only=()):
    entries = []
    for name, note, maker, seed in NEAR + END:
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


def compose():
    """After build.py: the portrait with his Martí, and its rig for the Street."""
    frame = Image.open(pictures.place('BP1171PORTRAITFRAME.png')).convert('RGBA')
    portrait(frame).save(pictures.place(PORTRAIT + '.png'))
    with open(pictures.rig(PORTRAIT + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(Note='The portrait carried as a flag is: its grip at the pivot. Written by tools/ballpen/havana_end.py.',
                       Parts={'Flag': {'Origin': [v * K for v in PORTRAIT_GRIP], 'TopAt': [65 * K, 8 * K]}}, Density=K), f, indent=1)
        f.write('\n')
    build.register([PORTRAIT], {PORTRAIT: True})


if __name__ == '__main__':
    if '--compose' in sys.argv:
        compose()
    else:
        main(set(sys.argv[1:]))
