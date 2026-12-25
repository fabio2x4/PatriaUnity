"""How Havana greeted Gómez on 24 February 1899 (Fabio, 2026-12-04, from the accounts he brought: a newspaper of the journey from
Güines, González Barrios's Máximo Gómez y la Quinta de los Molinos), from BP1255.

- The band: a cornet, a bombardino, a snare drum, a güiro, each held as a Street rig holds a flag (its grip at the pivot, printed half
  again); the bandsmen themselves are havana_people.py's BP1252BAND and BP1253BANDB.
- The chair a young man stands on to recite verses to him.
- The square before the palace after the photograph of his entrance: the white statue among its palms (Fernando VII stood in the Plaza de
  Armas from 1834 to 1955, *Verify*), the garden's iron fence and beds, the clock and bell turret over the palace's middle.
- The flowers thrown from the balconies, one of which he may keep.
- The palace's other balconies' rails cut from its picture, drawn over the people standing on them.
- A rider's rig: a horse and its rider, no carriage (his escort in the Cerro).
Change this and rerun it, never the JSON or the PNGs:
    py tools/ballpen/havana_greet.py [Name ...]
    py tools/ballpen/build.py <the names it prints> --register
    py tools/ballpen/havana_greet.py --compose
"""
import json
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buildings import op, box, under
from palmar import write, upsert
from square import plain, ellipse, line
import havana
import havana_end
import build

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

#--- Instruments drawn at the figures' size (the people's parts are printed at 1/1.5): (picture, size, grip, how it is played, its angle).
K = 1.5
CORNET, BOMBARDINO, DRUM, GUIRO = 'BP1255CORNET', 'BP1256BOMBARDINO', 'BP1257DRUM', 'BP1258GUIRO'
INSTRUMENTS = {CORNET: ((116, 48), (40, 30), 'horn', 0.0), BOMBARDINO: ((130, 200), (52, 120), 'horn', 0.0), DRUM: ((120, 96), (60, 14), 'drum', 0.0),
               GUIRO: ((140, 44), (46, 24), 'guiro', 0.15)}
CHAIR, CHAIR_SIZE, CHAIR_SEAT = 'BP1260CHAIR', (62, 100), 46
STATUE, STATUE_SIZE = 'BP1261STATUE', (180, 620)
TURRET, TURRET_SIZE = 'BP1262TURRET', (240, 400)
GARDEN, GARDEN_SIZE = 'BP1263GARDEN', (900, 150)
BOUQUET, BOUQUET_SIZE = 'BP1264BOUQUET', (66, 48)
RIDER = 'BP1265RIDER'
#--- The palace's balconies with rails, either side of the open middle three: their rails cut from its picture, west and east.
RAILS = {'BP1266PALACERAILSWEST': (0, 3), 'BP1267PALACERAILSEAST': (6, 9)}
#--- The rails' rows in the palace's picture (havana.casa: the balustrade from the upper storey's top + dh - 14, 34 tall, the slab under it).
RAIL_TOP = havana_end.FLOOR - 40
RAIL_BOTTOM = havana_end.FLOOR + 12


def cornet():
    W, H = INSTRUMENTS[CORNET][0]
    brass = [op('tube', spine=[[4, 24], [30, 22], [70, 21]], width=[4, 7], style='groove', ribs=0.4, hi=0.75),
             op('tube', spine=[[40, 26], [46, 38], [64, 40], [74, 30]], width=6, style='groove', ribs=0.4, hi=0.75),
             op('form', points=[[70, 16], [92, 8], [110, 2], [112, 46], [92, 38], [70, 28]], along=[[70, 22], [112, 24]], lo=0.1, hi=0.65, width=1.3)]
    for x in (38, 46, 54):
        brass += [op('tube', spine=[[x, 8], [x, 34]], width=6, style='groove', ribs=0.3, hi=0.75), op('ball', at=[x, 7], r=3.2)]
    brass.append(op('outline', points=ellipse(111, 24, 3, 21, 12), closed=True, width=1.2, weight=0.8))
    return W, H, [('ocre', brass)]


def bombardino():
    W, H = INSTRUMENTS[BOMBARDINO][0]
    brass = [op('tube', spine=[[64, 190], [44, 166], [40, 120], [54, 84], [78, 50], [90, 22]], width=[18, 32], style='groove', ribs=0.3, hi=0.75),
             op('form', points=ellipse(92, 18, 30, 11, 18), lo=0.3, hi=0.85, width=1.3),
             op('tube', spine=[[60, 118], [36, 96], [18, 80], [10, 66]], width=[6, 4], style='groove', ribs=0.4, hi=0.75),
             op('ball', at=[10, 64], r=4)]
    for k, y in enumerate((100, 112, 124)):
        brass += [op('tube', spine=[[64 + k * 10, y - 26], [64 + k * 10, y + 4]], width=7, style='groove', ribs=0.3, hi=0.75), op('ball', at=[64 + k * 10, y - 28], r=3.6)]
    return W, H, [('ocre', brass)]


def drum():
    W, H = INSTRUMENTS[DRUM][0]
    shell = [op('form', points=box(8, 26, W - 8, H - 10), sharp=True, lo=0.15, hi=0.7, along=[[8, H / 2], [W - 8, H / 2]])]
    for k in range(7):
        x = 14 + k * (W - 28) / 6
        shell.append(line([x, 20], [x, H - 6], w=1.1, weight=0.7))
    for k in range(6):
        x = 14 + (k + 0.5) * (W - 28) / 6
        shell.append(line([x, 28], [x + 7, H - 12], [x + 14, 28], w=0.9, weight=0.6))
    hoops = [op('tube', spine=[[4, 24], [W - 4, 24]], width=7, style='groove', ribs=0.3, hi=0.8), op('tube', spine=[[4, H - 8], [W - 4, H - 8]], width=7, style='groove', ribs=0.3, hi=0.8)]
    head = [op('form', points=ellipse(W / 2, 20, W / 2 - 6, 7, 20), lo=0.0, hi=0.25, width=1.1)]
    sling = [op('tube', spine=[[W / 2 - 4, 22], [W / 2 - 2, 8], [W / 2, 2]], width=5, ribs=0, hi=0.9)]
    return W, H, [('bark', sling), ('firebrick', shell), ('ocre', hoops), ('papel', head)]


def guiro():
    W, H = INSTRUMENTS[GUIRO][0]
    gourd = [op('form', points=[[6, 24], [14, 10], [40, 5], [90, 6], [122, 12], [136, 22], [122, 34], [90, 40], [40, 39], [14, 36]], along=[[6, 22], [136, 22]], lo=0.12, hi=0.75,
                width=1.4)]
    for k in range(16):
        x = 34 + k * 5.4
        gourd.append(line([x, 7], [x - 2, 37], w=0.8, weight=0.7))
    gourd.append(op('outline', points=ellipse(26, 30, 5, 3, 10), closed=True, width=1.0, weight=0.8))
    return W, H, [('olive', gourd)]


def chair():
    """A bentwood café chair from the Prado, brought out into the street to stand on."""
    W, H = CHAIR_SIZE
    seat = H - CHAIR_SEAT
    wood = [op('tube', spine=[[12, H], [14, seat]], width=4, ribs=0, hi=0.9), op('tube', spine=[[50, H], [48, seat]], width=4, ribs=0, hi=0.9),
            op('tube', spine=[[16, seat + 22], [46, seat + 22]], width=3, ribs=0, hi=0.9),
            op('tube', spine=[[10, seat - 2], [10, 20], [16, 6], [30, 4]], width=4, ribs=0, hi=0.9),
            op('tube', spine=[[10, 30], [22, 26], [30, 4]], width=3, ribs=0, hi=0.9),
            op('form', points=box(4, seat - 4, W - 4, seat + 4), sharp=True, lo=0.25, hi=0.8)]
    return W, H, [('bark', wood)]


def statue():
    """A king in white marble on a tall pedestal in the middle of the square's garden, his mantle to his feet, a scroll in his hand."""
    W, H = STATUE_SIZE
    cx = W / 2
    ped = [op('form', points=box(6, H - 46, W - 6, H), sharp=True, fine=True, lo=0.06, hi=0.45),
           op('form', points=box(22, H - 260, W - 22, H - 46), sharp=True, fine=True, lo=0.06, hi=0.4),
           op('form', points=box(12, H - 280, W - 12, H - 260), sharp=True, fine=True, lo=0.08, hi=0.5),
           op('form', points=box(40, H - 200, W - 40, H - 110), sharp=True, lo=0.1, hi=0.45), under(22, W - 22, H - 260, 18), under(10, W - 10, H - 46, 10)]
    rnd = random.Random(12611)
    for _ in range(5):
        sx = rnd.uniform(26, W - 40)
        ped.append(op('hatch', region=box(sx, H - 258, sx + rnd.uniform(5, 12), H - 258 + rnd.uniform(30, 90)), angle=90, lo=0.05, hi=0.3))
    top = H - 280
    body = [op('form', points=[[cx - 44, top], [cx - 40, top - 90], [cx - 30, top - 190], [cx - 18, top - 236], [cx + 20, top - 238], [cx + 32, top - 190], [cx + 46, top - 90],
                               [cx + 50, top]], along=[[cx, top - 236], [cx, top]], lo=0.04, hi=0.42, width=1.3)]
    for dx in (-30, -16, -2, 14, 30):
        body.append(op('outline', points=[[cx + dx * 0.5, top - 220], [cx + dx * 0.9, top - 120], [cx + dx * 1.1, top - 6]], width=0.9, weight=0.5))
    body += [op('form', points=ellipse(cx + 2, top - 256, 15, 18, 18), lo=0.04, hi=0.4, width=1.2),
             op('form', points=[[cx + 30, top - 200], [cx + 56, top - 170], [cx + 60, top - 150], [cx + 46, top - 152], [cx + 28, top - 176]], lo=0.05, hi=0.45, width=1.0),
             op('tube', spine=[[cx + 56, top - 170], [cx + 62, top - 140]], width=8, ribs=0.4, hi=0.5),
             op('form', points=[[cx - 22, top - 226], [cx + 24, top - 228], [cx + 34, top - 204], [cx - 32, top - 202]], lo=0.05, hi=0.45, width=1.0)]
    return W, H, [('stonelight', ped), ('papel', body)]


def turret():
    """The clock and bell over the palace's middle in the photograph of his entrance: an attic with the clock's round face, a little
    belfry with its bell over it, a cupola and a finial. Its foot stands behind the parapet."""
    W, H = TURRET_SIZE
    cx = W / 2
    stone = [op('wall', points=box(24, 210, W - 24, H)), op('courses', points=box(24, 210, W - 24, H), course=20, block=56, weight=0.35),
             op('form', points=[[14, 214], [cx, 170], [W - 14, 214]], sharp=True, fine=True, lo=0.08, hi=0.5),
             op('form', points=box(14, 210, W - 14, 222), sharp=True, fine=True, lo=0.1, hi=0.55), under(24, W - 24, 222, 16),
             op('wall', points=box(cx - 46, 70, cx + 46, 178)), op('form', points=box(cx - 54, 64, cx + 54, 76), sharp=True, fine=True, lo=0.1, hi=0.5),
             op('form', points=box(cx - 54, 172, cx + 54, 182), sharp=True, fine=True, lo=0.1, hi=0.5),
             op('opening', at=[cx - 26, 92], size=[52, 80], arch='round', depth=16),
             op('form', points=[[cx - 50, 66], [cx - 40, 40], [cx - 16, 22], [cx + 16, 22], [cx + 40, 40], [cx + 50, 66]], along=[[cx, 22], [cx, 66]], lo=0.1, hi=0.6, width=1.3),
             op('tube', spine=[[cx, 22], [cx, 2]], width=4, ribs=0, hi=0.9), op('ball', at=[cx, 4], r=5)]
    for x in (40, W - 40):
        stone += [op('ball', at=[x, 196], r=9), op('form', points=box(x - 6, 202, x + 6, 212), sharp=True, lo=0.2, hi=0.6)]
    face = [op('form', points=ellipse(cx, 290, 40, 40, 28), lo=0.0, hi=0.2, width=1.6)]
    for k in range(12):
        a = k * math.pi / 6
        face.append(line([cx + 33 * math.sin(a), 290 - 33 * math.cos(a)], [cx + 37 * math.sin(a), 290 - 37 * math.cos(a)], w=1.1, weight=0.8))
    hands = [line([cx, 290], [cx + 4, 264], w=2.0, weight=1.0), line([cx, 290], [cx + 18, 296], w=2.2, weight=1.0), op('dot', at=[cx, 290], r=2.2)]
    bell = [op('form', points=[[cx - 16, 160], [cx - 13, 140], [cx - 6, 128], [cx + 6, 128], [cx + 13, 140], [cx + 16, 160]], lo=0.2, hi=0.75, width=1.2)]
    return W, H, [('stonelight', stone), ('papel', face), ('chitin', hands), ('ocre', bell)]


def garden():
    """The square's garden behind its low iron fence: beds of crotons and roses, a clipped hedge, the gravel walk's gate."""
    W, H = GARDEN_SIZE
    rnd = random.Random(12631)
    hedge, leaves, blooms = [], [], []
    x = 0
    while x < W:
        w = rnd.uniform(60, 120)
        top = rnd.uniform(30, 70)
        pts = [[x, H - 20], [x + 4, top + 12], [x + w * 0.3, top], [x + w * 0.7, top + rnd.uniform(-6, 6)], [x + w - 4, top + 14], [x + w, H - 20]]
        hedge.append(op('form', points=pts, lo=0.15, hi=0.8, width=1.3))
        for _ in range(int(w / 9)):
            px, py = rnd.uniform(x + 6, x + w - 6), rnd.uniform(top + 6, H - 26)
            leaves.append(op('form', points=[[px - 5, py], [px, py - 4], [px + 5, py], [px, py + 4]], lo=0.2, hi=0.7, width=0.8))
        if rnd.random() < 0.6:
            for _ in range(rnd.randint(2, 5)):
                bx, by = rnd.uniform(x + 10, x + w - 10), rnd.uniform(top + 4, top + 30)
                blooms.append(op('form', points=ellipse(bx, by, 4, 3.5, 8), lo=0.05, hi=0.4, width=0.8))
        x += w - 8
    iron = havana.balustrade(2, W - 2, H - 50, 46, step=14, rosettes=False)
    for x in range(40, W, 160):
        iron += [op('tube', spine=[[x, H - 4], [x, H - 62]], width=5, ribs=0, hi=0.8), op('ball', at=[x, H - 64], r=4)]
    curb = [op('form', points=box(0, H - 8, W, H), sharp=True, fine=True, lo=0.08, hi=0.45)]
    return W, H, [('havgreen', hedge), ('leaf', leaves), ('rojo', blooms), ('stonelight', curb), ('chitin', iron)]


def bouquet():
    """A bunch of flowers thrown from a balcony: roses and jasmine in a twist of paper, a ribbon."""
    W, H = BOUQUET_SIZE
    stems = [op('tube', spine=[[34, 46], [30, 26]], width=3, ribs=0, hi=0.8), op('tube', spine=[[36, 46], [42, 24]], width=3, ribs=0, hi=0.8)]
    paper = [op('form', points=[[22, 26], [50, 22], [40, 46], [30, 46]], sharp=True, lo=0.02, hi=0.35, width=1.0)]
    red = [op('form', points=ellipse(x, y, 7, 6, 10), lo=0.15, hi=0.6, width=0.9) for x, y in ((20, 16), (34, 10), (48, 14))]
    white = [op('form', points=ellipse(x, y, 6, 5, 10), lo=0.0, hi=0.3, width=0.8) for x, y in ((27, 22), (42, 20), (12, 22), (56, 22))]
    leaf = [op('form', points=[[8, 28], [16, 22], [22, 28], [14, 32]], lo=0.2, hi=0.6, width=0.8), op('form', points=[[52, 30], [60, 26], [62, 32], [56, 34]], lo=0.2, hi=0.6, width=0.8)]
    ribbon = [op('tube', spine=[[30, 36], [40, 35]], width=4, ribs=0, hi=0.7), op('tube', spine=[[36, 36], [44, 44]], width=2.5, ribs=0, hi=0.7)]
    return W, H, [('verde', stems + leaf), ('papel', paper), ('rojo', red), ('papel', white), ('flagblue', ribbon)]


DRAWINGS = [
    (CORNET, "A bandsman's cornet, held at the lips as a Street rig holds a flag (havana_greet.py).", cornet, 12551),
    (BOMBARDINO, "A bombardino, the band's bass horn, held before the chest.", bombardino, 12561),
    (DRUM, "A snare drum hung at the drummer's hip on its sling.", drum, 12571),
    (GUIRO, 'A güiro scraped with a stick, held across the body.', guiro, 12581),
    (CHAIR, 'A bentwood chair brought out into the street; a young man stands on it to recite verses to Gómez.', chair, 12601),
    (STATUE, "The white marble statue in the middle of the palace square's garden, a king of Spain still standing there in 1899.", statue, 12611),
    (TURRET, "The clock and bell over the middle of the palace's front, after the photograph of Gómez's entrance.", turret, 12621),
    (GARDEN, "The palace square's garden behind its low iron fence, its hedges and roses.", garden, 12631),
    (BOUQUET, 'Flowers thrown from a balcony; the one he catches is kept (the item "flowers").', bouquet, 12641),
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


def rig(name, data):
    with open(pictures.rig(name + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=1)
        f.write('\n')


def compose():
    """After build.py: the instruments' rigs, the rider's, the thrown flowers' and the rails cut from the palace."""
    for name, (size, grip, plays, angle) in INSTRUMENTS.items():
        extra = {'Hang': [8, 6]} if plays == 'drum' else {}
        rig(name, dict(Note='An instrument held as a flag is: its grip at the pivot (Plays: how it is played). Written by tools/ballpen/havana_greet.py.',
                       Parts={'Flag': {'Origin': list(grip)}}, Density=K, Plays=plays, Angle=angle, **extra))
    #--- A rider: a horse and a man on it, nothing else; one wheel the code may ask for, never drawn.
    Image.new('RGBA', (1, 1), (0, 0, 0, 0)).save(pictures.place(RIDER + 'CLEAR.png'))
    rig(RIDER, dict(Note='A horse and its rider and no carriage: the escort in the Cerro (Street vehicle Kind "rider"). Written by tools/ballpen/havana_greet.py.',
                    Kind='rider', Density=1.0, Body=RIDER + 'CLEAR', Origin=[0, 0], Wheels=[dict(At=[0, 0], R=1)], ShaftAt=[0, 0], Passenger=[], Seat=None, HorseAt=[0, 0],
                    Rider=True, Pace=[150, 190], Parts={}))
    #--- The rails over the people on the palace's other balconies: cut from its own picture, so they lie exactly on the drawn ones.
    pal = Image.open(pictures.place(havana_end.PALACE + '.png')).convert('RGBA')
    for name, (b0, b1) in RAILS.items():
        x0, x1 = havana.SIDE + b0 * havana.BAY, havana.SIDE + b1 * havana.BAY
        pal.crop((x0, RAIL_TOP, x1, RAIL_BOTTOM)).save(pictures.place(name + '.png'))
    names = [RIDER + 'CLEAR'] + list(RAILS)
    build.register(names, {n: False for n in names})


if __name__ == '__main__':
    if '--compose' in sys.argv:
        compose()
    else:
        main(set(sys.argv[1:]))
