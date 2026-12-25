"""The carriages of Havana in 1899 (Fabio, 2026-12-01; his photographs of the cathedral square, O'Reilly street and the plantain carts), from BP1094.

Drawn at twice the size seen, facing east, each a body the game hangs on its wheels; the wheels are one spoked wheel drawing the game turns
and sizes, the shafts one pole it stretches from the body to the horse's side. The horse is the Animal rig's (animals.py), the driver
and the passengers the Street's people seated. The pivots and the places of all of it go to Content/Images/<prefix>.rig.json:
- the volanta: the Cuban one, a light body slung low before two great wheels, its long shafts, the calesero riding the horse;
- the coche: a hired calash on four wheels, its hood folded back, the coachman up on the box;
- the carreta: a two-wheeled cart heaped with plantains, the carter walking at the mule's head.
The machine in each, small: the hub a ribbed eye, the hood's bows grooved pipes, a riveted plate on the shaft.

    py tools/ballpen/havana_vehicles.py
    py tools/ballpen/build.py <the names it prints> --register
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from square import card, ellipse, line, plain, IMAGES
from palmar import write, upsert
from buildings import op
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

WHEEL = 'BP1094WHEEL'
WHEEL_R = 100
WHEEL_SIZE = 216
SHAFT = 'BP1095SHAFT'
SHAFT_SIZE = (300, 16)
VOLANTA = 'BP1096VOLANTA'
COCHE = 'BP1097COCHE'
CARRETA = 'BP1098CARRETA'


def wheel(seed):
    """A carriage wheel: the iron tyre, the felloe, fourteen spokes, the hub a ribbed eye."""
    c = WHEEL_SIZE / 2
    ring = [[round(c + WHEEL_R * math.cos(a), 1), round(c + WHEEL_R * math.sin(a), 1)] for a in [2 * math.pi * k / 48 for k in range(49)]]
    inner = [[round(c + (WHEEL_R - 12) * math.cos(a), 1), round(c + (WHEEL_R - 12) * math.sin(a), 1)] for a in [2 * math.pi * k / 48 for k in range(49)]]
    ops = []
    for k in range(14):
        a = 2 * math.pi * k / 14
        ops.append(op('tube', spine=[[round(c + 16 * math.cos(a), 1), round(c + 16 * math.sin(a), 1)], [round(c + (WHEEL_R - 10) * math.cos(a), 1), round(c + (WHEEL_R - 10) * math.sin(a), 1)]],
                      width=[7, 5], ribs=0, hi=0.85))
    ops += [op('tube', spine=inner, width=12, ribs=0.5, style='groove', hi=0.8),
            op('tube', spine=ring, width=7, ribs=0, hi=0.95),
            op('port', at=[c, c], r=20, ribbed=True)]
    return [card(WHEEL_SIZE, WHEEL_SIZE, seed, 'bark', ops)]


def shaft(seed):
    W, H = SHAFT_SIZE
    return [card(W, H, seed, 'bark', [op('tube', spine=[[4, H / 2], [W - 4, H / 2]], width=[9, 7], ribs=0, hi=0.9),
                                      op('tube', spine=[[W * 0.3, H / 2], [W * 0.38, H / 2]], width=12, ribs=0.3, style='groove', hi=0.8),
                                      op('rivets', path=[[W * 0.31, H / 2], [W * 0.37, H / 2]], spacing=6, r=1.3)])]


#--- The volanta, 2x pixels: the axle, the body slung before it, where the passenger sits and the shafts leave; the horse's middle.
V_SIZE = (330, 330)
V_AXLE = (40, 230)


def volanta(seed):
    """The body: a low seat with a folding hood of black leather over it, its bows grooved; the boot and the step; straps up to the shafts."""
    W, H = V_SIZE
    body = [[70, 210], [80, 150], [96, 138], [236, 140], [262, 150], [266, 214], [244, 252], [100, 254]]
    panel = [op('form', points=body, lo=0.1, hi=0.7, width=1.8, sharp=True),
             line([86, 176], [252, 178], w=1.2, weight=0.7), line([104, 250], [104, 158], w=1.0, weight=0.6), line([232, 250], [236, 158], w=1.0, weight=0.6),
             op('shadow', points=[[80, 150], [262, 150], [262, 176], [80, 176]], edge=[[80, 151], [262, 151]], reach=14, hi=0.7)]
    hood = [[70, 150], [58, 100], [62, 56], [86, 26], [130, 14], [176, 22], [200, 44], [186, 54], [150, 40], [116, 46], [100, 72], [104, 140]]
    hood_ops = [op('form', points=hood, along=[[70, 140], [190, 40]], lo=0.4, hi=0.98, width=1.8)]
    for a, b in (((70, 140), (176, 26)), ((82, 140), (150, 38)), ((92, 140), (122, 46))):
        hood_ops.append(op('tube', spine=[[a[0], a[1]], [round((a[0] + b[0]) / 2 - 20, 1), round((a[1] + b[1]) / 2 - 18, 1)], [b[0], b[1]]], width=6, ribs=0.3, style='groove', hi=0.75))
    seat = [op('form', points=[[110, 140], [228, 140], [226, 120], [210, 112], [124, 112], [112, 120]], lo=0.05, hi=0.6, width=1.4)]
    straps = [line([V_AXLE[0] + 6, V_AXLE[1] - 4], [76, 210], w=2.2, weight=0.9), line([262, 200], [300, 196], [326, 196], w=2.2, weight=0.9),
              op('form', points=[[250, 254], [282, 254], [282, 262], [250, 262]], lo=0.3, hi=0.9, width=1.2, sharp=True)]
    return [card(W, H, seed, 'chitin', straps), card(W, H, seed + 1, 'firebrick', panel), card(W, H, seed + 2, 'rojo', seat), card(W, H, seed + 3, 'chitin', hood_ops)]


#--- The coche, 2x pixels: the rear axle, the front one lower for its smaller wheel, the box, the seat.
C_SIZE = (440, 340)
C_AXLE = (70, 250)


def coche(seed):
    """The body on its perch: the rear seat under the hood folded back, the boot, the coachman's box high at the front, the dashboard."""
    W, H = C_SIZE
    body = [[40, 230], [44, 168], [70, 156], [220, 160], [250, 186], [300, 190], [310, 230], [270, 250], [80, 252]]
    perch = [op('tube', spine=[[70, 250], [200, 262], [350, 268]], width=10, ribs=0, hi=0.9), op('rivets', path=[[120, 257], [300, 266]], spacing=18, r=1.6)]
    panel = [op('form', points=body, lo=0.1, hi=0.7, width=1.8, sharp=True), line([52, 196], [300, 204], w=1.1, weight=0.6),
             op('shadow', points=[[44, 168], [250, 168], [250, 190], [44, 190]], edge=[[44, 169], [250, 169]], reach=12, hi=0.6)]
    box = [op('form', points=[[300, 190], [306, 118], [372, 116], [378, 136], [340, 140], [336, 196]], lo=0.15, hi=0.8, width=1.6, sharp=True),
           op('form', points=[[370, 120], [400, 76], [410, 82], [384, 128]], lo=0.3, hi=0.9, width=1.4, sharp=True)]
    hood = [[40, 168], [28, 120], [44, 78], [80, 58], [116, 62], [128, 80], [110, 90], [84, 86], [70, 110], [74, 160]]
    hood_ops = [op('form', points=hood, along=[[40, 160], [120, 70]], lo=0.4, hi=0.98, width=1.8)]
    for a, b in (((44, 160), (112, 64)), ((58, 160), (96, 84))):
        hood_ops.append(op('tube', spine=[[a[0], a[1]], [round((a[0] + b[0]) / 2 - 18, 1), round((a[1] + b[1]) / 2 - 10, 1)], [b[0], b[1]]], width=6, ribs=0.3, style='groove', hi=0.75))
    seat = [op('form', points=[[80, 160], [214, 162], [210, 138], [92, 136]], lo=0.05, hi=0.6, width=1.4)]
    lamp = [op('form', points=[[290, 150], [302, 146], [306, 172], [292, 174]], lo=0.05, hi=0.4, width=1.2, sharp=True), op('ball', at=[298, 142], r=4)]
    return [card(W, H, seed, 'bark', perch), card(W, H, seed + 1, 'havgreen', panel), card(W, H, seed + 2, 'chitin', box), card(W, H, seed + 3, 'rojo', seat),
            card(W, H, seed + 4, 'chitin', hood_ops), card(W, H, seed + 5, 'beige', lamp)]


#--- The carreta, 2x pixels: the axle under the bed, the shafts from its front.
K_SIZE = (440, 300)
K_AXLE = (190, 236)


def carreta(seed):
    """A long bed on its axle with rails at the sides, heaped with plantains in their bunches."""
    W, H = K_SIZE
    bed = [op('form', points=[[14, 186], [420, 190], [420, 214], [14, 210]], lo=0.15, hi=0.7, width=1.8, sharp=True),
           op('form', points=[[20, 150], [410, 154], [410, 166], [20, 162]], lo=0.15, hi=0.7, width=1.4, sharp=True)]
    for x in range(30, 420, 40):
        bed.append(op('tube', spine=[[x, 152], [x, 210]], width=6, ribs=0, hi=0.8))
    bed += [op('tube', spine=[[190, 214], [190, 236]], width=14, ribs=0.3, style='groove', hi=0.8), op('shadow', points=[[14, 210], [420, 214], [420, 230], [14, 226]],
                                                                                                       edge=[[14, 211], [420, 215]], reach=12, hi=0.7)]
    load = []
    rnd = __import__('random').Random(seed)
    for row, (y0, x0, x1) in enumerate(((150, 30, 400), (124, 50, 380), (98, 80, 350), (74, 120, 310), (54, 170, 260))):
        x = x0
        while x < x1:
            n = rnd.randint(4, 6)
            for k in range(n):
                a = -1.2 + 2.4 * k / (n - 1)
                bx, by = x + 18, y0 - 8
                load.append(op('tube', spine=[[round(bx + 6 * math.sin(a), 1), by], [round(bx + 26 * math.sin(a), 1), round(by - 26 * math.cos(a) * 0.7, 1)],
                                              [round(bx + 34 * math.sin(a) + 4, 1), round(by - 30 * math.cos(a) * 0.7 - 4, 1)]], width=[8, 5], ribs=0, hi=0.85))
            x += rnd.randint(30, 44)
    return [card(W, H, seed, 'brown', bed), card(W, H, seed + 1, 'havgreen', load)]


def rigs():
    return {
        VOLANTA: dict(Kind='volanta', Density=2, Body=VOLANTA, Origin=list(V_AXLE), Wheels=[dict(At=list(V_AXLE), R=148)], ShaftAt=[300, 196],
                      Passenger=[[170, 132]], Seat=None, HorseAt=[700, 152], Rider=True, Pace=[150, 220]),
        COCHE: dict(Kind='coche', Density=2, Body=COCHE, Origin=list(C_AXLE), Wheels=[dict(At=list(C_AXLE), R=104), dict(At=[330, 276], R=78)], ShaftAt=[372, 236],
                    Passenger=[[150, 150], [110, 150]], Seat=[352, 112], HorseAt=[640, 120], Rider=False, Pace=[110, 170]),
        CARRETA: dict(Kind='carreta', Density=2, Body=CARRETA, Origin=list(K_AXLE), Wheels=[dict(At=list(K_AXLE), R=118)], ShaftAt=[420, 196],
                      Passenger=[], Seat=None, HorseAt=[640, 118], Rider=False, Walker=[560, 0], Pace=[60, 80]),
    }


def build():
    out = [(WHEEL, "A carriage wheel: iron tyre, fourteen spokes, the hub a ribbed eye; turned and sized by the Street (havana_vehicles.py).", wheel(10941)),
           (SHAFT, "A carriage's shaft, a riveted plate on it; stretched by the Street from the body to the horse.", shaft(10951)),
           (VOLANTA, "The volanta's body: its low seat in firebrick and the black hood folded over it, its bows grooved; hung before the great wheels.", volanta(10961)),
           (COCHE, "A hired coche: the green body on its perch, the hood folded back over the seat, the coachman's box and its lamp.", coche(10971)),
           (CARRETA, "A carreta heaped with plantains, its rails and its axle.", carreta(10981))]
    entries = []
    for name, note, cards in out:
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), Mipmaps=True, Bleed='LTR'))
    upsert(entries)
    for prefix, r in rigs().items():
        with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(Note="A carriage's places in its body's own pixels (twice the size seen): its axles, wheels' radii, where the shafts leave and the "
                                "horse's middle stands, the passengers' and the coachman's hips. Written by tools/ballpen/havana_vehicles.py.", **r), f, indent=1)
            f.write('\n')
    print(' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build()
