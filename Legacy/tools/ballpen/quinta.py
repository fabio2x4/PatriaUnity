"""L16, the Quinta de los Molinos in March 1899 (Fabio, 2026-12-04; CHAPTERS_PLAN.md), from BP1300: Gómez's headquarters in the old
summer house of the captains general, its garden on the Zanja Real where the tobacco mills once turned. Greens first, as the end asks.

- The gate on the calzada, its stone piers and the iron leaves open.
- The veterans' camp under the trees: stacked rifles, a fogón with its pot, a cajón to sit on, a shelter of guano on its poles.
- Bamboo: the clumps arching over the walks, and the thicket grown across one that the machete opens.
- The Zanja gone dry: its stone sides; the sluice at its head, a board in a timber frame with a sheave, the counterweight bucket on the
  rope, an old millstone lying by it.
- The mill: its stone house half roofless, the great wheel at its side, the sack hoist on its timber tower, the aqueduct on its arches.
- The grotto: coral rock in great masses, an arch over its pool.
- The house's portico, the flower beds dry and in flower, the ramo, the pond's rim.
Change this and rerun it, never the JSON or the PNGs:
    py tools/ballpen/quinta.py [Name ...]
    py tools/ballpen/build.py <the names it prints> --register
    py tools/ballpen/quinta.py --compose
"""
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buildings import op, box, under
from palmar import write, upsert, r1
from square import plain, ellipse, line
import havana
import build

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

SIZES = dict(GATE=(760, 540), RIFLES=(96, 150), FOGON=(120, 110), CAJON=(56, 42), SHELTER=(440, 270), BAMBOO=(380, 760), THICKET=(200, 330),
             SLUICE=(300, 600), BOARD=(72, 180), BUCKET=(112, 84), MILLSTONE=(104, 104), ZANJA=(60, 140), MILL=(760, 560), WHEEL=(420, 420),
             HOIST=(150, 26), TOWER=(220, 700), AQUEDUCT=(400, 470), ROCKWEST=(340, 600), ROCKSTEP=(280, 170), ROCKARCH=(1000, 640), ROCKEAST=(300, 320),
             HOUSE=(1240, 600), BEDDRY=(380, 96), BEDBLOOM=(380, 120), RAMO=(84, 46), POND=(640, 70))
#--- Where the sheave and the board's and the bucket's rope meet, in the sluice frame's pixels; the hoist's sheave in its tower's.
SLUICE_SHEAVE = (40, 64)
TOWER_SHEAVE = (110, 40)
#--- The aqueduct's channel top in its own pixels, the floor he walks on it.
AQUEDUCT_TOP = 30
#--- The flame on the fogón, in its pixels.
FOGON_FIRE = (60, 74)


def stones(rnd, x0, y0, x1, y1, n, r=(5, 12)):
    out = []
    for _ in range(n):
        x, y, rr = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*r)
        out.append(op('pebble', at=[round(x, 1), round(y, 1)], r=round(rr, 1)))
    return out


def gate():
    """The gate on the calzada: two stone piers with their urns, the iron leaves standing open, a lamp on each pier."""
    W, H = SIZES['GATE']
    stone, iron = [], []
    for x in (40, W - 140):
        stone += [op('wall', points=box(x, 140, x + 100, H)), op('courses', points=box(x, 140, x + 100, H), course=22, block=50, weight=0.4),
                  op('form', points=box(x - 10, 120, x + 110, 144), sharp=True, fine=True, lo=0.08, hi=0.5), under(x, x + 100, 144, 16),
                  op('form', points=box(x - 8, H - 30, x + 108, H), sharp=True, fine=True, lo=0.1, hi=0.5),
                  op('form', points=[[x + 30, 120], [x + 24, 100], [x + 34, 74], [x + 50, 64], [x + 66, 74], [x + 76, 100], [x + 70, 120]], lo=0.05, hi=0.45),
                  op('ball', at=[x + 50, 58], r=8)]
    for x0, x1 in ((140, 250), (W - 250, W - 140)):
        iron += havana.balustrade(x0, x1, 230, H - 250, step=12, rosettes=False)
        iron += [op('tube', spine=[[x0, 230], [(x0 + x1) / 2, 200], [x1, 230]], width=4, ribs=0, hi=0.8)]
        for x in range(int(x0) + 10, int(x1), 24):
            iron.append(op('form', points=[[x - 3, 222], [x, 206], [x + 3, 222]], lo=0.5, hi=0.9, width=0.8))
    return W, H, [('stonelight', stone), ('chitin', iron)]


def rifles():
    """Rifles stacked in a pyramid, their muzzles crossed at the top, a cartridge belt hung on them."""
    W, H = SIZES['RIFLES']
    wood, iron = [], []
    for foot, lean in ((14, 1), (W - 14, -1), (W / 2, 0)):
        top = [W / 2 + lean * 4, 8]
        stock = [foot, H - 4]
        mid = [foot + (top[0] - foot) * 0.4, H - 4 - (H - 12) * 0.4]
        wood.append(op('tube', spine=[stock, mid], width=[10, 6], ribs=0, hi=0.85))
        iron.append(op('tube', spine=[mid, top], width=3.2, ribs=0, hi=0.9))
    belt = [op('tube', spine=[[22, 70], [48, 86], [74, 70]], width=7, style='groove', ribs=0.6, hi=0.8)]
    return W, H, [('bark', wood), ('chitin', iron), ('brown', belt)]


def fogon():
    """The fogón: three stones, the embers between them, an iron pot on them, its handle."""
    W, H = SIZES['FOGON']
    rnd = random.Random(13021)
    stone = [op('form', points=ellipse(x, H - 14, 18, 12, 12), lo=0.15, hi=0.65) for x in (22, 60, 98)]
    pot = [op('form', points=[[30, 40], [90, 40], [94, 70], [84, 86], [36, 86], [26, 70]], along=[[30, 60], [90, 60]], lo=0.4, hi=0.95),
           op('form', points=box(26, 34, 94, 42), sharp=True, lo=0.5, hi=0.95), op('tube', spine=[[30, 38], [60, 8], [90, 38]], width=2.5, ribs=0, hi=0.9)]
    ash = stones(rnd, 30, H - 22, 90, H - 6, 10, (2, 4))
    return W, H, [('gris', stone + ash), ('chitin', pot)]


def cajon():
    W, H = SIZES['CAJON']
    ops = [op('form', points=box(2, 4, W - 2, H), sharp=True, lo=0.1, hi=0.6), line([4, 16], [W - 4, 16], w=0.8, weight=0.5), line([4, 28], [W - 4, 28], w=0.8, weight=0.5)]
    return W, H, [('snag', ops)]


def shelter():
    """A shelter of guano on its forked poles, open at the front, as the army's camps had them."""
    W, H = SIZES['SHELTER']
    poles = [op('tube', spine=[[30, H], [34, 80]], width=9, ribs=0.4, hi=0.85), op('tube', spine=[[W - 40, H], [W - 36, 60]], width=9, ribs=0.4, hi=0.85),
             op('tube', spine=[[W / 2, H], [W / 2 + 4, 40]], width=8, ribs=0.4, hi=0.85)]
    roof = [op('thatch', points=[[0, 96], [W / 2, 30], [W, 70], [W - 10, 118], [10, 140]], course=16, angle=80, fringe=10, strand=1.4, shag=4, hang=0.4)]
    shade = [op('shadow', points=[[20, 136], [W - 20, 118], [W - 20, 220], [20, 220]], edge=[[20, 137], [W - 20, 119]], reach=70, hi=0.55)]
    return W, H, [('bark', poles + shade), ('olive', roof)]


def bamboo(seed=13051, culms=11):
    """A clump of bamboo: culms out of one foot arching up and over, each a grooved pipe banded at its nodes, leaves in sprays."""
    W, H = SIZES['BAMBOO']
    rnd = random.Random(seed)
    cane, leaves = [], []
    for k in range(culms):
        x = W / 2 + rnd.uniform(-40, 40)
        lean = rnd.uniform(-1, 1)
        top = [x + lean * rnd.uniform(80, 160), rnd.uniform(20, 140)]
        mid = [x + lean * rnd.uniform(20, 60), H * 0.45]
        w = rnd.uniform(8, 13)
        cane.append(op('tube', spine=[r1([x, H]), r1(mid), r1(top)], width=[w, w * 0.55], style='groove', ribs=0.0, hi=0.75,
                       bands=[round(t, 2) for t in (0.12, 0.25, 0.38, 0.5, 0.62, 0.74, 0.86)]))
        for t in (0.55, 0.7, 0.85, 1.0):
            px = mid[0] + (top[0] - mid[0]) * (t - 0.4) / 0.6
            py = mid[1] + (top[1] - mid[1]) * (t - 0.4) / 0.6
            for j in range(4):
                a = rnd.uniform(-2.4, -0.7) if lean < 0 else rnd.uniform(-2.4, -0.7) + math.pi * 0.2
                L = rnd.uniform(26, 44)
                ex, ey = px + math.cos(a) * L * (1 if j % 2 else -1), py + math.sin(a) * L * 0.4 + L * 0.5
                leaves.append(op('form', points=[r1([px, py]), r1([(px + ex) / 2 + 3, (py + ey) / 2 - 4]), r1([ex, ey]), r1([(px + ex) / 2 - 3, (py + ey) / 2 + 4])],
                                 along=[r1([px, py]), r1([ex, ey])], lo=0.1, hi=0.6, width=0.7))
    foot = [op('form', points=[[W / 2 - 60, H], [W / 2 - 40, H - 30], [W / 2 + 40, H - 30], [W / 2 + 60, H]], lo=0.3, hi=0.8)]
    return W, H, [('lime', cane + foot), ('verde', leaves)]


def thicket():
    """Bamboo grown across the walk, culms down and crossed, too thick to push through: the machete opens it."""
    W, H = SIZES['THICKET']
    rnd = random.Random(13061)
    cane, leaves = [], []
    for k in range(9):
        x0 = rnd.uniform(10, W - 10)
        x1 = x0 + rnd.uniform(-90, 90)
        cane.append(op('tube', spine=[r1([x0, H]), r1([(x0 + x1) / 2, H * 0.5]), r1([x1, rnd.uniform(10, 60)])], width=[11, 7], style='groove', ribs=0.0, hi=0.75,
                       bands=[0.2, 0.4, 0.6, 0.8]))
    for k in range(40):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, H - 40)
        a = rnd.uniform(0, math.pi * 2)
        ex, ey = x + math.cos(a) * 30, y + math.sin(a) * 14 + 14
        leaves.append(op('form', points=[r1([x, y]), r1([(x + ex) / 2 + 3, (y + ey) / 2 - 4]), r1([ex, ey]), r1([(x + ex) / 2 - 3, (y + ey) / 2 + 4])], lo=0.15, hi=0.7, width=0.7))
    return W, H, [('lime', cane), ('verde', leaves)]


def sluice():
    """The sluice's frame at the Zanja's head: two timber posts on stone, the cross beam, the sheave over the board, the rope's arm out over
    the walk where the bucket hangs."""
    W, H = SIZES['SLUICE']
    stone = [op('wall', points=box(0, H - 120, 90, H)), op('courses', points=box(0, H - 120, 90, H), course=20, block=44, weight=0.4)]
    wood = [op('tube', spine=[[20, H - 120], [20, 40]], width=16, ribs=0.3, style='rib', hi=0.85), op('tube', spine=[[70, H - 120], [70, 40]], width=16, ribs=0.3, style='rib', hi=0.85),
            op('tube', spine=[[6, 48], [W - 10, 48]], width=14, ribs=0.3, style='rib', hi=0.85), op('tube', spine=[[70, 140], [W - 60, 50]], width=9, ribs=0, hi=0.85),
            op('port', at=list(SLUICE_SHEAVE), r=16, ribbed=True), op('port', at=[W - 22, 64], r=14, ribbed=True)]
    return W, H, [('stonelight', stone), ('bark', wood)]


def board():
    """The sluice's board, planks on iron straps, its ring at the top: the gate that holds the water back."""
    W, H = SIZES['BOARD']
    ops = [op('form', points=box(4, 10, W - 4, H), sharp=True, lo=0.2, hi=0.7, along=[[W / 2, 10], [W / 2, H]])]
    for x in (24, 48):
        ops.append(line([x, 12], [x, H - 2], w=0.9, weight=0.6))
    ops += [op('form', points=box(2, 30, W - 2, 40), sharp=True, lo=0.5, hi=0.9), op('form', points=box(2, H - 40, W - 2, H - 30), sharp=True, lo=0.5, hi=0.9),
            op('outline', points=ellipse(W / 2, 8, 7, 6, 10), closed=True, width=1.6)]
    return W, H, [('snag', ops)]


def bucket():
    """The counterweight: an iron-banded wooden bucket on the rope, big enough to stand in."""
    W, H = SIZES['BUCKET']
    ops = [op('form', points=[[4, 14], [W - 4, 14], [W - 14, H - 2], [14, H - 2]], along=[[W / 2, 14], [W / 2, H]], lo=0.15, hi=0.7)]
    for x in range(18, W - 10, 14):
        ops.append(line([x, 16], [x + (W / 2 - x) * 0.1, H - 4], w=0.8, weight=0.5))
    iron = [op('tube', spine=[[6, 22], [W - 6, 22]], width=5, ribs=0, hi=0.8), op('tube', spine=[[12, H - 12], [W - 12, H - 12]], width=5, ribs=0, hi=0.8),
            op('tube', spine=[[8, 16], [W / 2, -4], [W - 8, 16]], width=3, ribs=0, hi=0.9)]
    return W, H, [('snag', ops), ('chitin', iron)]


def millstone():
    """An old millstone from the tobacco mills, lying on its edge: a disc of grit stone with its eye and its dressed furrows."""
    W, H = SIZES['MILLSTONE']
    cx, cy, r = W / 2, H / 2, W / 2 - 2
    ops = [op('form', points=ellipse(cx, cy, r, r, 28), lo=0.1, hi=0.65), op('port', at=[cx, cy], r=12, ribbed=True)]
    for k in range(8):
        a = k * math.pi / 4
        ops.append(line([cx + 16 * math.cos(a), cy + 16 * math.sin(a)], [cx + (r - 6) * math.cos(a + 0.3), cy + (r - 6) * math.sin(a + 0.3)], w=0.9, weight=0.5))
    return W, H, [('gris', ops)]


def zanja():
    """A length of the Zanja's stone side, dressed blocks, moss in the joints."""
    W, H = SIZES['ZANJA']
    return W, H, [('stonelight', [op('wall', points=box(0, 0, W, H)), op('courses', points=box(0, 0, W, H), course=18, block=40, weight=0.45),
                                  op('form', points=box(-2, 0, W + 2, 10), sharp=True, fine=True, lo=0.1, hi=0.5)]),
                  ('verde', [op('hatch', region=box(0, 60 + k * 18, W, 64 + k * 18), angle=10, lo=0.3, hi=0.7) for k in range(3)])]


def mill():
    """The old tobacco mill: a stone house, its tiled roof fallen in at one end, an arch where the shaft came through, ferns in the walls."""
    W, H = SIZES['MILL']
    rnd = random.Random(13121)
    walls = [op('wall', points=[[30, 200], [W - 30, 200], [W - 30, H], [30, H]]), op('courses', points=box(30, 200, W - 30, H), course=24, block=60, weight=0.4),
             op('opening', at=[120, 300], size=[90, 140], arch='round', depth=20), op('opening', at=[W - 240, 330], size=[70, 90], depth=14, bars=3),
             op('opening', at=[W / 2 - 60, H - 190], size=[120, 190], arch='round', depth=40),
             op('form', points=[[W - 30, 200], [W - 80, 170], [W - 120, 200]], sharp=True, lo=0.1, hi=0.5)]
    for _ in range(int(W / 70)):
        sx = rnd.uniform(40, W - 50)
        walls.append(op('hatch', region=box(sx, 206, sx + rnd.uniform(6, 14), 206 + rnd.uniform(30, 110)), angle=90, lo=0.05, hi=0.3))
    roof = [op('tiles', points=[[10, 210], [W * 0.55, 60], [W * 0.62, 90], [W * 0.5, 120], [W * 0.42, 210]], width=12, angle=60)]
    beams = [op('tube', spine=[[W * 0.5, 120], [W * 0.75, 200]], width=10, ribs=0.3, style='rib', hi=0.85), op('tube', spine=[[W * 0.62, 90], [W * 0.9, 210]], width=8, ribs=0.3, style='rib', hi=0.85)]
    ferns = [op('form', points=[[x, 210], [x - 20, 180], [x - 6, 196], [x, 170], [x + 6, 196], [x + 20, 180]], lo=0.2, hi=0.7) for x in (80, W - 60, W * 0.7)]
    return W, H, [('coral', walls), ('copper', roof), ('bark', beams), ('verde', ferns)]


def wheel():
    """The mill's great wheel: an iron rim and its spokes, the paddles round it, the hub a ribbed socket (a Spin prop, turning on its middle)."""
    W, H = SIZES['WHEEL']
    cx, cy, R = W / 2, H / 2, W / 2 - 18
    iron = [op('port', at=[cx, cy], r=30, ribbed=True)]
    for k in range(12):
        a = k * math.pi / 6
        iron.append(op('tube', spine=[r1([cx + 30 * math.cos(a), cy + 30 * math.sin(a)]), r1([cx + (R - 6) * math.cos(a), cy + (R - 6) * math.sin(a)])], width=7, ribs=0.5, style='groove', hi=0.75))
    for k in range(36):
        a0, a1 = k * math.pi / 18, (k + 1) * math.pi / 18
        iron.append(op('tube', spine=[r1([cx + R * math.cos(a0), cy + R * math.sin(a0)]), r1([cx + R * math.cos(a1), cy + R * math.sin(a1)])], width=10, ribs=0.0, style='groove', hi=0.75))
    paddles = []
    for k in range(24):
        a = k * math.pi / 12
        c, s = math.cos(a), math.sin(a)
        p = lambda u, v: r1([cx + (R + u) * c - v * s, cy + (R + u) * s + v * c])
        paddles.append(op('form', points=[p(-14, -5), p(16, -5), p(16, 5), p(-14, 5)], sharp=True, lo=0.2, hi=0.7, width=0.9))
    return W, H, [('snag', paddles), ('chitin', iron)]


def hoist():
    W, H = SIZES['HOIST']
    return W, H, [('snag', [op('form', points=box(2, 4, W - 2, H - 2), sharp=True, lo=0.15, hi=0.65), line([6, 12], [W - 6, 12], w=0.8, weight=0.5)]),
                  ('chitin', [op('tube', spine=[[8, 4], [8, -2]], width=4, ribs=0), op('tube', spine=[[W - 8, 4], [W - 8, -2]], width=4, ribs=0)])]


def tower():
    """The sack hoist's timber tower beside the mill, braced, the sheave at its head, the chain hanging."""
    W, H = SIZES['TOWER']
    wood = [op('tube', spine=[[30, H], [40, 30]], width=16, ribs=0.3, style='rib', hi=0.85), op('tube', spine=[[W - 30, H], [W - 40, 30]], width=16, ribs=0.3, style='rib', hi=0.85),
            op('tube', spine=[[20, 34], [W - 20, 34]], width=14, ribs=0.3, style='rib', hi=0.85)]
    for y in range(140, H, 160):
        wood += [op('tube', spine=[[34, y], [W - 34, y + 120]], width=7, ribs=0, hi=0.85), op('tube', spine=[[W - 34, y], [34, y + 120]], width=7, ribs=0, hi=0.85)]
    iron = [op('port', at=list(TOWER_SHEAVE), r=20, ribbed=True)]
    return W, H, [('bark', wood), ('chitin', iron)]


def aqueduct():
    """A span of the aqueduct that carried the Zanja's water from the mill: its channel on two arches, a lip of stone along the top."""
    W, H = SIZES['AQUEDUCT']
    rnd = random.Random(13161)
    ops = [op('wall', points=box(0, AQUEDUCT_TOP, W, H)), op('courses', points=box(0, AQUEDUCT_TOP, W, H), course=20, block=50, weight=0.4)]
    for x in (40, 220):
        ops.append(op('opening', at=[x, 160], size=[140, H - 160], arch='round', depth=40))
    ops += [op('form', points=box(-4, AQUEDUCT_TOP - 4, W + 4, AQUEDUCT_TOP + 14), sharp=True, fine=True, lo=0.1, hi=0.5), under(0, W, AQUEDUCT_TOP + 14, 18)]
    moss = [op('hatch', region=box(rnd.uniform(0, W - 60), AQUEDUCT_TOP + 14, rnd.uniform(60, W), AQUEDUCT_TOP + 30 + rnd.uniform(0, 40)), angle=90, lo=0.2, hi=0.6) for _ in range(5)]
    return W, H, [('coralpale', ops), ('verde', moss)]


def rock(W, H, seed, outline, holes=()):
    """Coral rock in a mass: its face worked in hatching along the bed, pits and cups in it, a little green in the hollows."""
    rnd = random.Random(seed)
    ops = [op('form', points=outline, lo=0.12, hi=0.75)]
    for _ in range(int(W * H / 2600)):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, H - 10)
        ops.append(op('outline', points=ellipse(x, y, rnd.uniform(2, 6), rnd.uniform(2, 5), 8), closed=True, width=0.8, weight=0.6))
    for _ in range(int(W / 60)):
        x = rnd.uniform(20, W - 40)
        y = rnd.uniform(20, H - 30)
        ops.append(op('hatch', region=box(x, y, x + rnd.uniform(20, 60), y + rnd.uniform(6, 16)), angle=8, lo=0.4, hi=0.85))
    moss = []
    for _ in range(int(W / 90)):
        x, y = rnd.uniform(10, W - 40), rnd.uniform(10, H * 0.6)
        moss.append(op('form', points=[[x, y], [x + 20, y - 6], [x + 36, y], [x + 18, y + 6]], lo=0.2, hi=0.6, width=0.7))
    return W, H, [('coral', ops), ('verde', moss)]


def rock_west():
    W, H = SIZES['ROCKWEST']
    return rock(W, H, 13171, [[0, H], [10, 300], [40, 120], [110, 30], [200, 10], [280, 40], [330, 140], [W, 260], [W, H]])


def rock_step():
    W, H = SIZES['ROCKSTEP']
    return rock(W, H, 13181, [[0, H], [6, 40], [40, 8], [140, 0], [240, 10], [W, 50], [W - 6, H]])


def rock_arch():
    """The grotto's arch of coral rock over its pool, behind him: a great vault, its inside in deep shade."""
    W, H = SIZES['ROCKARCH']
    out = [[0, H], [20, 300], [80, 140], [220, 40], [500, 0], [780, 40], [920, 150], [980, 320], [W, H]]
    w, h, cards = rock(W, H, 13191, out)
    hole = [[220, H], [230, 380], [300, 260], [500, 210], [700, 260], [770, 380], [780, H]]
    cards[0][1].append(op('scribble', region=hole, density=1.2))
    return W, H, cards


def rock_east():
    W, H = SIZES['ROCKEAST']
    return rock(W, H, 13201, [[0, H], [10, 120], [60, 30], [160, 0], [250, 40], [W, 160], [W, H]])


def house():
    """The Quinta's house: a low summer house behind its portico, six columns under a pediment, tall doors with persianas, the terrace."""
    W, H = SIZES['HOUSE']
    walls = [op('wall', points=box(60, 180, W - 60, H)), op('form', points=box(40, 160, W - 40, 186), sharp=True, fine=True, lo=0.08, hi=0.5), under(60, W - 60, 186, 20)]
    for k in range(8):
        x = 110 + k * 135
        walls.append(op('opening', at=[x, 240], size=[70, 200], depth=12, louvers=5))
    trim = [op('form', points=[[W / 2 - 360, 160], [W / 2, 40], [W / 2 + 360, 160]], sharp=True, fine=True, lo=0.05, hi=0.45),
            op('form', points=box(W / 2 - 380, 150, W / 2 + 380, 170), sharp=True, fine=True, lo=0.08, hi=0.5),
            op('port', at=[W / 2, 112], r=18, ribbed=True)]
    for k in range(6):
        x = W / 2 - 320 + k * 128
        trim += havana.column(x, 170, H - 30, 22) if hasattr(havana, 'column') else [op('tube', spine=[[x, H - 30], [x, 172]], width=30, style='groove', ribs=0.4, hi=0.6)]
    trim += [op('form', points=box(20, H - 32, W - 20, H), sharp=True, fine=True, lo=0.08, hi=0.45), under(20, W - 20, H - 32, 10)]
    roof = [op('tiles', points=[[40, 162], [120, 110], [W - 120, 110], [W - 40, 162]], width=12, angle=80)]
    return W, H, [('colonial', walls), ('copper', roof), ('papel', trim)]


def bed(bloom):
    """A flower bed edged in stone: dry stalks and cracked earth, or in flower, mariposas white, crotons, red and yellow blooms."""
    W, H = SIZES['BEDBLOOM' if bloom else 'BEDDRY']
    rnd = random.Random(13221 + bloom)
    edge = [op('form', points=box(0, H - 20, W, H), sharp=True, fine=True, lo=0.08, hi=0.45)]
    earth = [op('form', points=[[6, H - 20], [10, H - 34], [W - 10, H - 36], [W - 6, H - 20]], lo=0.3, hi=0.7)]
    stems, leaves, red, white, yellow = [], [], [], [], []
    for k in range(int(W / 14)):
        x = 10 + k * 14 + rnd.uniform(-4, 4)
        top = H - rnd.uniform(60, 104) if bloom else H - rnd.uniform(36, 64)
        stems.append(op('tube', spine=[r1([x, H - 30]), r1([x + rnd.uniform(-8, 8), top])], width=2.2, ribs=0, hi=0.8))
        if bloom:
            for j in range(2):
                yy = top + 12 + j * 16
                leaves.append(op('form', points=[r1([x, yy]), r1([x + 14, yy - 8]), r1([x + 20, yy - 2]), r1([x + 8, yy + 4])], lo=0.15, hi=0.6, width=0.7))
            [red, white, yellow][k % 3].append(op('form', points=ellipse(x, top, 7, 6, 10), lo=0.05, hi=0.45, width=0.8))
        else:
            leaves.append(line([x, top + 8], [x + 9, top + 18], w=0.8, weight=0.6))
    if bloom:
        return W, H, [('gris', edge), ('brown', earth), ('verde', stems + leaves), ('rojo', red), ('papel', white), ('ocre', yellow)]
    return W, H, [('gris', edge), ('umber', earth), ('olive', stems + leaves)]


def ramo():
    """The ramo he gathers: mariposas, roses and crotons tied with a stalk, laid down."""
    W, H = SIZES['RAMO']
    stems = [op('tube', spine=[[4, 30 + k], [44, 26 + k * 0.5]], width=2.4, ribs=0, hi=0.8) for k in (-4, 0, 4)]
    leaves = [op('form', points=[[34, 22], [50, 10], [58, 16], [42, 26]], lo=0.15, hi=0.6, width=0.7), op('form', points=[[36, 32], [52, 40], [44, 42], [34, 36]], lo=0.15, hi=0.6, width=0.7)]
    red = [op('form', points=ellipse(x, y, 8, 7, 10), lo=0.15, hi=0.6, width=0.8) for x, y in ((60, 20), (72, 30))]
    white = [op('form', points=ellipse(x, y, 7, 6, 10), lo=0.0, hi=0.3, width=0.8) for x, y in ((56, 34), (70, 14), (78, 22))]
    tie = [op('tube', spine=[[26, 24], [26, 34]], width=3, ribs=0, hi=0.8)]
    return W, H, [('verde', stems + leaves + tie), ('rojo', red), ('papel', white)]


def pond():
    """The pond's rim of stone, low, a water lily's leaves at one end."""
    W, H = SIZES['POND']
    rnd = random.Random(13251)
    rim = []
    x = 0
    while x < W:
        w = rnd.uniform(36, 60)
        rim.append(op('form', points=[[x, H], [x + 2, 30], [x + w * 0.5, 22 + rnd.uniform(-4, 4)], [x + w - 2, 30], [x + w, H]], lo=0.1, hi=0.6))
        x += w - 2
    return W, H, [('gris', rim)]


DRAWINGS = [
    ('BP1300GATE', "The Quinta's gate on the calzada: stone piers with urns, the iron leaves open; L16.", gate, 13001),
    ('BP1301RIFLES', 'Rifles stacked in a pyramid in the veterans\' camp, a cartridge belt on them.', rifles, 13011),
    ('BP1302FOGON', 'A fogón: three stones, embers, an iron pot (its flame is the level\'s).', fogon, 13021),
    ('BP1303CAJON', 'A wooden cajón a veteran sits on.', cajon, 13031),
    ('BP1304SHELTER', 'A camp shelter of guano on forked poles.', shelter, 13041),
    ('BP1305BAMBOO', 'A clump of bamboo arching over the walk, its culms banded pipes.', bamboo, 13051),
    ('BP1306THICKET', 'Bamboo grown across the walk; the machete cuts it.', thicket, 13061),
    ('BP1307SLUICE', "The sluice's timber frame on stone at the Zanja's head, the sheave and the arm the bucket hangs from.", sluice, 13071),
    ('BP1308BOARD', "The sluice's board: it rises as the bucket goes down.", board, 13081),
    ('BP1309BUCKET', 'The counterweight bucket on the sluice rope, big enough to stand in.', bucket, 13091),
    ('BP1310MILLSTONE', 'An old millstone of the tobacco mills, rolled to stand on.', millstone, 13101),
    ('BP1311ZANJA', "A length of the Zanja Real's stone side.", zanja, 13111),
    ('BP1312MILL', 'The old tobacco mill on the Zanja, half roofless.', mill, 13121),
    ('BP1313WHEEL', "The mill's great water wheel (turns once the water runs).", wheel, 13131),
    ('BP1314HOIST', "The sack hoist's board on its chains (a moving platform).", hoist, 13141),
    ('BP1315TOWER', "The sack hoist's timber tower, its sheave.", tower, 13151),
    ('BP1316AQUEDUCT', 'A span of the aqueduct from the mill to the grotto, its channel on two arches.', aqueduct, 13161),
    ('BP1317ROCKWEST', "The grotto's west mass of coral rock, too high to climb from the walk.", rock_west, 13171),
    ('BP1318ROCKSTEP', 'A ledge of coral rock in the grotto.', rock_step, 13181),
    ('BP1319ROCKARCH', "The grotto's arch over its pool, behind him.", rock_arch, 13191),
    ('BP1320ROCKEAST', "The grotto's east rock.", rock_east, 13201),
    ('BP1321HOUSE', "The Quinta's house behind its portico, where Gómez lived in 1899.", house, 13211),
    ('BP1322BEDDRY', 'A flower bed gone dry while the Zanja was shut.', lambda: bed(False), 13221),
    ('BP1323BEDBLOOM', 'The same bed in flower once the water runs.', lambda: bed(True), 13231),
    ('BP1324RAMO', 'The ramo de flores he gathers and lays at the ceiba.', ramo, 13241),
    ('BP1325POND', "The pond's rim of stones.", pond, 13251),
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


CLEAR = {'BP1326CLEARWALL': (40, 700), 'BP1327CLEARLEDGE': (400, 16)}


def compose():
    """After build.py: the clear solids nobody sees."""
    for name, (w, h) in CLEAR.items():
        Image.new('RGBA', (w, h), (0, 0, 0, 0)).save(pictures.place(name + '.png'))
    build.register(list(CLEAR), {n: False for n in CLEAR})


if __name__ == '__main__':
    if '--compose' in sys.argv:
        compose()
    else:
        main(set(sys.argv[1:]))
