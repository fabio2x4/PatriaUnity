"""The people of Havana seen from the front and from the back (Fabio, 2026-12-02: "we should be able to draw intermediary images of the
front or back of the body/shape, and make this transition more realistic and more 3D"): for every figure of havana_people.py a head and a
torso facing the view and facing away, drawn to the same pivots as its profile parts (the torso's hip, the head's neck), so the Street
creature turns a passer-by round through them and the wardrobe still mixes one figure's head with another's coat.

Coordinates are square.py's figure pixels, as havana_people.py's profile parts: the torso centred on the hip (x 60), the head on the
neck (x 64). havana_people.py adds these parts to each figure; run it, not this.
"""
import math

from square import ellipse, line
import square as sq
from buildings import op

#--- The torso's middle is the hip's x, the head's the neck's; how far the shoulders and hips stand either side of it.
CX, HX = 60, 64
SHOULDER_W, HIP_W = 20, 9


def mirror(points, about):
    return [[round(2 * about - x, 1), y] for x, y in points]


def both(points, about, make):
    return [make(points), make(mirror(points, about))]


#--- Torsos --------------------------------------------------------------------------------------------------------------------------

def coat_body(hem):
    c = CX
    return [[c - 22, 76], [c - 14, 67], [c - 6, 63], [c + 6, 63], [c + 14, 67], [c + 22, 76], [c + 25, 100], [c + 23, 130], [c + 21, 160],
            [c + 23, hem - 4], [c + 12, hem], [c, hem + 2], [c - 12, hem], [c - 23, hem - 4], [c - 21, 160], [c - 23, 130], [c - 25, 100]]


def rounded(lo, hem):
    """The cloth turning away at either side: crossed shade at the left edge, lighter at the right, so the body reads round."""
    c = CX
    left = [[c - 25, 100], [c - 22, 76], [c - 16, 79], [c - 18, 130], [c - 17, hem - 6], [c - 23, hem - 4], [c - 21, 160], [c - 23, 130]]
    right = [[c + 25, 100], [c + 22, 76], [c + 19, 80], [c + 20, 130], [c + 19, hem - 6], [c + 23, hem - 4], [c + 21, 160], [c + 23, 130]]
    return [op('hatch', region=left, angle=100, lo=lo + 0.3, hi=1.0), op('hatch', region=right, angle=80, lo=lo + 0.12, hi=0.7)]


def coat_hem(spec):
    return 238 if spec.get('frock') else 196 if not spec.get('shirt') else 190


def coat_front(spec):
    c, hem = CX, coat_hem(spec)
    lo, hi = (0.05, 0.5) if spec['coat'] == 'papel' else (0.25, 0.92)
    ops = [op('form', points=coat_body(hem), along=[[c, 64], [c, hem]], lo=lo, hi=hi, width=1.7)] + rounded(lo, hem)
    if spec.get('shirt'):
        ops += [line([c, 66], [c, hem - 6], w=1.0, weight=0.6), line([c - 23, hem - 4], [c, hem + 2], [c + 23, hem - 4], w=1.3, weight=0.8)]
        for y in (84, 104, 124, 144):
            ops.append(op('dot', at=[c + 1.5, y], r=1.4))
        for y in (94, 160):
            ops += [line([c - 18, y], [c - 6, y + 1], w=1.0, weight=0.6), line([c + 6, y + 1], [c + 18, y], w=1.0, weight=0.6)]
    else:
        ops += [line([c - 8, 63], [c - 10, 84], [c - 1, 104], w=1.4, weight=0.9), line([c + 8, 63], [c + 10, 84], [c + 1, 104], w=1.4, weight=0.9),
                line([c - 20, 168], [c - 8, 169], w=1.0, weight=0.6), line([c + 8, 169], [c + 20, 168], w=1.0, weight=0.6),
                line([c - 18, 142], [c - 8, 146], w=0.9, weight=0.5), line([c + 8, 146], [c + 18, 142], w=0.9, weight=0.5)]
        if spec.get('frock'):
            ops += [line([c, 104], [c - 3, 150], [c - 8, hem], w=1.2, weight=0.8), line([c, 104], [c + 3, 150], [c + 8, hem], w=1.2, weight=0.8)]
        else:
            ops.append(line([c, 104], [c + 0.5, 150], [c, hem], w=1.2, weight=0.8))
        for y in (118, 134, 150):
            ops.append(op('dot', at=[c + 3, y], r=1.8))
    #--- The cloth pulling from the shoulders to the waist.
    ops += [line([c - 16, 80], [c - 14, 110], w=0.8, weight=0.4), line([c + 16, 80], [c + 14, 110], w=0.8, weight=0.4)]
    ops.append(op('shadow', points=[[c - 22, 76], [c - 6, 63], [c + 6, 63], [c + 22, 76], [c + 22, 92], [c - 22, 92]],
                  edge=[[c - 22, 76], [c, 64], [c + 22, 76]], reach=8, hi=0.35))
    return ops


def shirt_front_front(spec):
    """The shirt in the coat's V, the dark tie at the collar; or the loose shirt's collar."""
    c = CX
    if spec.get('shirt'):
        return [op('form', points=[[c - 7, 60], [c + 7, 60], [c + 3, 70], [c - 3, 70]], lo=0.02, hi=0.3, width=1.2), line([c - 7, 60], [c, 66], [c + 7, 60], w=0.9, weight=0.6)]
    return [op('form', points=[[c - 7, 62], [c + 7, 62], [c, 98]], lo=0.02, hi=0.3, width=1.2, sharp=True),
            op('scribble', region=[[c - 3, 64], [c + 3, 64], [c + 2, 76], [c - 2, 76]], density=0.9),
            line([c - 9, 58], [c, 64], [c + 9, 58], w=1.2, weight=0.8)]


def coat_back(spec):
    c, hem = CX, coat_hem(spec)
    lo, hi = (0.05, 0.5) if spec['coat'] == 'papel' else (0.25, 0.92)
    ops = [op('form', points=coat_body(hem), along=[[c, 64], [c, hem]], lo=lo, hi=hi, width=1.7)] + rounded(lo, hem)
    ops += [line([c - 9, 64], [c, 61], [c + 9, 64], w=1.2, weight=0.8),
            line([c - 15, 82], [c - 10, 110], [c - 13, 136], w=0.8, weight=0.45), line([c + 15, 82], [c + 10, 110], [c + 13, 136], w=0.8, weight=0.45)]
    if spec.get('shirt'):
        ops += [line([c - 22, 82], [c, 84], [c + 22, 82], w=1.0, weight=0.6), line([c - 23, hem - 4], [c, hem + 2], [c + 23, hem - 4], w=1.3, weight=0.8)]
    else:
        ops += [line([c, 66], [c, hem - 34], w=1.0, weight=0.6), line([c, hem - 34], [c, hem + 2], w=1.2, weight=0.8),
                line([c - 20, 146], [c, 149], [c + 20, 146], w=0.9, weight=0.5)]
    return ops


def stripes():
    ops = []
    for y in range(80, 186, 12):
        ops.append(op('hatch', region=[[CX - 22, y], [CX + 22, y - 1], [CX + 22, y + 5], [CX - 22, y + 6]], angle=8, lo=0.55, hi=0.95))
    return ops


def bandolier(back=False):
    """The cartridge belt from one shoulder across to the other hip: from the back it runs the other way."""
    s = -1 if back else 1
    a, b = [CX - s * 15, 68], [CX + s * 20, 152]
    ops = [op('form', points=[[a[0] - 4, a[1] - 2], [a[0] + 4, a[1] + 2], [b[0] + 4, b[1] + 2], [b[0] - 4, b[1] - 2]], lo=0.3, hi=0.85, width=1.3, sharp=True)]
    for k in range(7):
        t = (k + 0.5) / 7
        ops.append(op('dot', at=[round(a[0] + (b[0] - a[0]) * t, 1), round(a[1] + (b[1] - a[1]) * t, 1)], r=1.6))
    return ops


def buttons():
    ops = [op('dot', at=[CX + 1, y], r=2.0) for y in (100, 124, 148, 172)]
    for y in (92, 158):
        ops += [line([CX - 18, y], [CX - 6, y + 1], w=1.0, weight=0.6), line([CX + 6, y + 1], [CX + 18, y], w=1.0, weight=0.6)]
    return ops


def machete(back=False):
    """The machete at the hip: the hilt up by the belt, the sheath down the thigh's side."""
    x = CX - 24 if back else CX + 24
    return [op('form', points=[[x - 3, 150], [x + 3, 150], [x + 5, 202], [x - 1, 204]], along=[[x, 150], [x + 2, 202]], lo=0.3, hi=0.95, width=1.3),
            op('tube', spine=[[x, 150], [x - 1, 136], [x - 3, 126]], width=6, ribs=0.6, style='rib', hi=0.9), op('ball', at=[x - 3, 125], r=3.4)]


def blouse_body():
    c = CX
    return [[c - 18, 78], [c - 10, 68], [c - 4, 63], [c + 4, 63], [c + 10, 68], [c + 18, 78], [c + 22, 96], [c + 20, 120], [c + 18, 150],
            [c - 18, 150], [c - 20, 120], [c - 22, 96]]


def blouse_front(spec):
    c = CX
    ops = [op('form', points=blouse_body(), along=[[c, 64], [c, 150]], lo=0.03, hi=0.5, width=1.6),
           op('form', points=[[c - 6, 56], [c + 6, 56], [c + 6, 66], [c - 6, 66]], lo=0.02, hi=0.3, width=1.1, sharp=True),
           op('hatch', region=[[c - 22, 96], [c - 18, 78], [c - 13, 82], [c - 15, 140], [c - 18, 150], [c - 20, 120]], angle=100, lo=0.3, hi=0.8),
           op('hatch', region=[[c + 22, 96], [c + 18, 78], [c + 15, 82], [c + 16, 140], [c + 18, 150], [c + 20, 120]], angle=80, lo=0.15, hi=0.55),
           line([c - 8, 84], [c - 6, 110], [c - 8, 136], w=0.9, weight=0.4), line([c + 8, 84], [c + 6, 110], [c + 8, 136], w=0.9, weight=0.4),
           op('form', points=[[c - 19, 138], [c + 19, 138], [c + 18, 152], [c - 18, 152]], lo=0.6, hi=1.0, width=1.4, sharp=True)]
    for y in (74, 90, 106, 122):
        ops.append(op('dot', at=[c, y], r=1.3))
    return ops


def blouse_back(spec):
    c = CX
    return [op('form', points=blouse_body(), along=[[c, 64], [c, 150]], lo=0.03, hi=0.5, width=1.6),
            op('hatch', region=[[c - 22, 96], [c - 18, 78], [c - 13, 82], [c - 15, 140], [c - 18, 150], [c - 20, 120]], angle=100, lo=0.3, hi=0.8),
            op('hatch', region=[[c + 22, 96], [c + 18, 78], [c + 15, 82], [c + 16, 140], [c + 18, 150], [c + 20, 120]], angle=80, lo=0.15, hi=0.55),
            line([c - 6, 64], [c, 66], [c + 6, 64], w=1.0, weight=0.6), line([c, 70], [c, 136], w=0.9, weight=0.5),
            op('form', points=[[c - 19, 138], [c + 19, 138], [c + 18, 152], [c - 18, 152]], lo=0.6, hi=1.0, width=1.4, sharp=True)]


def shawl_front():
    """The shawl over both shoulders, its ends crossed and knotted at the breast, the fringe."""
    c = CX
    s = [[c - 22, 76], [c - 12, 64], [c, 62], [c + 12, 64], [c + 22, 76], [c + 21, 92], [c + 8, 104], [c, 110], [c - 8, 104], [c - 21, 92]]
    ops = [op('form', points=s, along=[[c - 20, 80], [c + 20, 80]], lo=0.12, hi=0.85, width=1.6), op('ball', at=[c, 104], r=4.5),
           line([c - 12, 70], [c - 6, 98], w=1.0, weight=0.6), line([c + 12, 70], [c + 6, 98], w=1.0, weight=0.6)]
    for k in range(5):
        for side in (-1, 1):
            x = c + side * (6 + k * 3.4)
            y = 106 - k * 3
            ops.append(line([x, y], [x + side * 0.6, y + 9], w=0.8, weight=0.7))
    return ops


def shawl_back():
    """The shawl seen from behind: its point down the back, the fringe on it."""
    c = CX
    s = [[c - 22, 76], [c - 12, 64], [c, 62], [c + 12, 64], [c + 22, 76], [c + 16, 108], [c, 136], [c - 16, 108]]
    ops = [op('form', points=s, along=[[c, 64], [c, 134]], lo=0.12, hi=0.85, width=1.6), line([c - 12, 72], [c, 128], w=0.9, weight=0.5)]
    for k in range(9):
        t = k / 8
        x = c - 16 + 32 * t
        y = 108 + 28 * (1 - abs(2 * t - 1))
        ops.append(line([x, y], [x, y + 9], w=0.8, weight=0.7))
    return ops


def pectoral():
    c = CX
    return [line([c - 7, 66], [c, 96], [c + 7, 66], w=0.8, weight=0.7), op('tube', spine=[[c, 96], [c, 116]], width=4, ribs=0.5, hi=0.9),
            op('tube', spine=[[c - 7, 103], [c + 7, 103]], width=4, ribs=0.5, hi=0.9)]


def man_torsos(spec):
    """(front, back) cards of a man's torso."""
    front = [(spec['coat'], coat_front(spec)), ('papel', shirt_front_front(spec))]
    back = [(spec['coat'], coat_back(spec))]
    if spec.get('stripes'):
        front.append(('flagblue', stripes()))
        back.append(('flagblue', stripes()))
    if spec.get('belt'):
        front.append(('bark', bandolier()))
        back.append(('bark', bandolier(True)))
    if spec.get('uniform'):
        front.append(('bark', buttons()))
    if spec.get('machete'):
        front.append(('bark', machete()))
        back.append(('bark', machete(True)))
    return front, back


def woman_torsos(spec):
    paper = 'papel' if spec['blouse'] == 'papel' else spec['blouse']
    front, back = [(paper, blouse_front(spec))], [(paper, blouse_back(spec))]
    if spec.get('shawl'):
        front.append((spec['shawl'], shawl_front()))
        back.append((spec['shawl'], shawl_back()))
    if spec.get('cross'):
        front.append(('chitin', pectoral()))
    return front, back


#--- Heads ----------------------------------------------------------------------------------------------------------------------------

HEAD = [[64, 9], [73, 11], [78, 18], [79.5, 28], [78.5, 38], [76, 46], [71, 53], [64, 56], [57, 53], [52, 46], [49.5, 38], [48.5, 28], [50, 18], [55, 11]]
NECK = op('tube', spine=[[64, 46], [64, 58], [64, 70]], width=[18, 19, 21], ribs=0.24, style='rib', hi=0.85)


def ears():
    return [op('form', points=ellipse(48.6, 35, 2.6, 5.2, 10), lo=0.0, hi=0.35, width=1.0), op('form', points=ellipse(79.4, 35, 2.6, 5.2, 10), lo=0.0, hi=0.35, width=1.0)]


def face_front(spec):
    """The face looking out of the picture: both eyes deep under the brows, ringed sockets staring, the nose's ridge, the cheeks hollowed in
    crossed hatching, the mouth; a moustache, a beard."""
    woman = spec['sex'] == 'woman'
    ops = [NECK, op('form', points=HEAD, along=[[50, 30], [78, 30]], lo=0.0, hi=0.4, width=1.6, fine=True)] + ears()
    ops += [op('hatch', region=[[51, 36], [55, 38], [56, 46], [53, 47]], angle=60, lo=0.2, hi=0.55, plain=True),
            op('hatch', region=[[77, 36], [73, 38], [72, 46], [75, 47]], angle=120, lo=0.1, hi=0.4, plain=True),
            op('shadow', points=[[54, 52], [74, 52], [74, 62], [54, 62]], edge=[[56, 54], [72, 54]], reach=8, hi=0.6),
            line([54, 26], [58, 24.5], [62, 26], w=1.8 if not woman else 1.2, weight=1.0), line([66, 26], [70, 24.5], [74, 26], w=1.8 if not woman else 1.2, weight=1.0),
            line([64, 30], [63, 38.5], [61.5, 41], w=0.9, weight=0.6), line([61, 41.6], [64, 42.6], [67, 41.6], w=0.8, weight=0.6),
            line([59, 42], [58, 47], w=0.7, weight=0.4), line([69, 42], [70, 47], w=0.7, weight=0.4),
            line([60, 53], [64, 54.5], [68, 53], w=0.6, weight=0.35)]
    if spec.get('moustache'):
        ops.append(op('scribble', region=[[57, 43.5], [64, 43], [71, 43.5], [70, 46], [64, 45.2], [58, 46]], density=1.0))
    if spec.get('beard'):
        ops.append(op('form', points=[[52, 44], [58, 48], [64, 49], [70, 48], [76, 44], [74, 54], [68, 61], [64, 63], [60, 61], [54, 54]], along=[[64, 48], [64, 62]],
                      lo=0.0, hi=0.35, width=1.1))
        for k in range(6):
            ops.append(line([56 + k * 3.2, 50], [57 + k * 3.0, 60 - abs(k - 2.5)], w=0.8, weight=0.45))
    if not woman:
        ops.append(op('scribble', region=[[50, 16], [56, 11], [64, 9], [72, 11], [78, 16], [78, 22], [72, 18], [64, 17], [56, 18], [50, 22]],
                      density=0.9 if not spec.get('beard') else 0.5))
    return ops


def eyes_front():
    ops = []
    for x in (58, 70):
        ops += [op('form', points=[[x - 4, 30], [x, 28.6], [x + 4, 30], [x + 3.4, 32.6], [x, 33.4], [x - 3.4, 32.6]], lo=0.0, hi=0.12, width=0.8),
                op('port', at=[x, 31.0], r=2.0, ribbed=True), line([x - 4.4, 29.6], [x, 28], [x + 4.4, 29.6], w=1.1, weight=0.9)]
    return ops


def mouth_front(spec):
    """The mouth at rest; and open in a shout, the teeth showing."""
    rest = [line([59.5, 47], [64, 47.6], [68.5, 47], w=1.3, weight=0.9), op('form', points=[[61, 48], [67, 48], [66, 50], [62, 50]], lo=0.2, hi=0.6, width=0.8)]
    dark = [op('form', points=ellipse(64, 48.6, 5.2, 4.2, 14), lo=0.75, hi=1.0, width=1.0)]
    teeth = [op('form', points=[[60, 45.4], [68, 45.4], [67.4, 47], [60.6, 47]], lo=0.0, hi=0.2, width=0.6, sharp=True)]
    for x in (62, 64, 66):
        teeth.append(line([x, 45.4], [x, 46.9], w=0.5, weight=0.5))
    return rest, dark, teeth


def head_back(spec):
    """The back of the head: the hair over it to the nape, the ears either side, the neck."""
    ops = [NECK, op('form', points=HEAD, along=[[50, 30], [78, 30]], lo=0.0, hi=0.4, width=1.6, fine=True)] + ears()
    return ops


def hair_back(spec):
    """The hair over the back of the head to the nape, cropped short on a man, white on an old one."""
    hair = [[49, 30], [50, 16], [56, 10], [64, 8.5], [72, 10], [78, 16], [79, 30], [77, 44], [71, 50], [64, 52], [57, 50], [51, 44]]
    ops = [op('form', points=hair, along=[[64, 10], [64, 50]], lo=0.5, hi=0.95, width=1.3)]
    for k in range(7):
        x = 52 + k * 4
        ops.append(line([x, 14 + abs(k - 3)], [x + 1, 48 - abs(k - 3) * 1.5], w=0.7, weight=0.4))
    return ('gris' if spec.get('beard') else 'chitin'), ops


#--- Hats and headdresses seen square: the crown over the brow, the brim a lens either side; from behind the same, without its front's things.

def hat_front(spec, back=False):
    kind = spec['hat']
    if kind == 'panama':
        ops = [op('form', points=[[52, 17], [51, 4], [56, -2], [64, -3], [72, -2], [77, 4], [76, 17]], along=[[52, 8], [76, 8]], lo=0.05, hi=0.55, width=1.4),
               line([58, -1], [64, 3], [70, -1], w=1.0, weight=0.6),
               op('form', points=[[28, 18], [46, 15], [82, 15], [100, 18], [98, 22], [64, 24], [30, 22]], lo=0.08, hi=0.6, width=1.5)]
    elif kind == 'bowler':
        ops = [op('form', points=[[52, 17], [52, 6], [57, -1], [64, -3], [71, -1], [76, 6], [76, 17]], along=[[52, 8], [76, 8]], lo=0.35, hi=0.98, width=1.6),
               op('form', points=[[44, 19], [52, 15.5], [76, 15.5], [84, 19], [78, 21.5], [64, 22.5], [50, 21.5]], lo=0.4, hi=1.0, width=1.5)]
    elif kind == 'boater':
        ops = [op('form', points=[[51, 3], [77, 3], [77, 16], [51, 16]], lo=0.05, hi=0.5, width=1.4, sharp=True),
               op('form', points=[[36, 16], [92, 16], [92, 21], [36, 21]], lo=0.08, hi=0.55, width=1.5, sharp=True)]
        for k in range(6):
            ops.append(line([53 + k * 4.4, 4], [53 + k * 4.4, 15], w=0.7, weight=0.35))
    elif kind == 'top':
        ops = [op('form', points=[[52, 17], [51, -26], [77, -26], [76, 17]], along=[[51, -6], [77, -6]], lo=0.45, hi=1.0, width=1.5, sharp=True),
               op('form', points=[[40, 19], [52, 15.5], [76, 15.5], [88, 19], [78, 21.5], [64, 22.5], [50, 21.5]], lo=0.45, hi=1.0, width=1.5)]
    elif kind == 'kepi':
        ops = [op('form', points=[[52, 17], [52, -3], [76, -3], [76, 17]], along=[[52, 6], [76, 6]], lo=0.25, hi=0.8, width=1.5, sharp=True)]
        if not back:
            ops.append(op('form', points=[[50, 16], [78, 16], [75, 22], [53, 22]], lo=0.6, hi=1.0, width=1.3))
    elif kind == 'hair':
        return hair_cap(back)
    elif kind == 'campaign':
        ops = [op('form', points=[[52, 17], [53, 4], [58, -5], [64, -1], [70, -5], [75, 4], [76, 17]], along=[[52, 8], [76, 8]], lo=0.25, hi=0.85, width=1.5),
               line([64, -1], [64, 14], w=1.0, weight=0.6),
               op('form', points=[[26, 19], [50, 14], [78, 14], [102, 19], [98, 23], [64, 25], [30, 23]], lo=0.25, hi=0.85, width=1.6)]
    elif kind == 'mambi':
        ops = [op('form', points=[[52, 17], [52, 6], [57, -1], [71, -1], [76, 6], [76, 17]], along=[[52, 8], [76, 8]], lo=0.05, hi=0.55, width=1.4),
               op('form', points=[[24, 20], [40, 16], [88, 16], [104, 20], [100, 24], [64, 26], [28, 24]], lo=0.05, hi=0.6, width=1.5)]
        if not back:
            #--- The brim turned up in front, a wall of straw over the brow.
            ops.append(op('form', points=[[42, 18], [50, 8], [58, 3], [70, 3], [78, 8], [86, 18], [76, 16], [64, 15], [52, 16]], lo=0.05, hi=0.6, width=1.4))
        for k in range(7):
            ops.append(line([30 + k * 11, 22], [33 + k * 11, 18], w=0.8, weight=0.45))
    else:
        ops = [op('form', points=[[52, 17], [52, 5], [58, 0], [70, 0], [76, 5], [76, 17]], along=[[52, 8], [76, 8]], lo=0.05, hi=0.55, width=1.4),
               op('form', points=[[18, 19], [40, 14], [88, 14], [110, 19], [106, 24], [64, 27], [22, 24]], lo=0.05, hi=0.6, width=1.5)]
        for k in range(9):
            x = 24 + k * 10
            ops.append(line([x, 21], [64 + (x - 64) * 0.55, 16], w=0.8, weight=0.45))
    if not back:
        ops.append(op('shadow', points=[[52, 20], [76, 20], [76, 30], [52, 30]], edge=[[52, 21], [76, 21]], reach=9, hi=0.7))
    return ops


def band_front(spec, back=False):
    kind = spec['hat']
    if kind == 'panama':
        return [op('form', points=[[51, 10], [77, 10], [77, 17], [51, 17]], lo=0.4, hi=0.9, width=1.1, sharp=True)]
    if kind == 'boater':
        return [op('form', points=[[51, 9], [77, 9], [77, 15], [51, 15]], lo=0.4, hi=0.9, width=1.1, sharp=True)]
    if kind == 'mambi' and not back:
        return [op('form', points=ellipse(64, 8, 5, 5, 10), lo=0.2, hi=0.7, width=1.1), op('dot', at=[64, 8], r=1.8)]
    if kind == 'kepi':
        return [op('form', points=[[52, 10], [76, 10], [76, 15], [52, 15]], lo=0.2, hi=0.6, width=1.0, sharp=True)] + ([] if back else [op('port', at=[64, 3], r=3.4)])
    return []


def mantilla(back=False):
    """The black lace over the comb, falling either side of the face to the shoulders; from behind, over the whole head."""
    if back:
        m = [[44, 26], [46, 12], [54, 3], [64, 0], [74, 3], [82, 12], [84, 26], [88, 60], [84, 72], [44, 72], [40, 60]]
    else:
        m = [[44, 26], [46, 12], [54, 3], [64, 0], [74, 3], [82, 12], [84, 26], [86, 46], [90, 68], [80, 72], [78, 48], [77, 30], [72, 18], [64, 16],
             [56, 18], [51, 30], [50, 48], [48, 72], [38, 68], [42, 46]]
    ops = [op('form', points=m, along=[[64, 2], [64, 70]], lo=0.4, hi=0.95, width=1.3),
           op('form', points=[[56, 0], [60, -8], [68, -8], [72, 0]], lo=0.3, hi=0.8, width=1.1)]
    for k in range(5):
        for x in ((45, 83) if not back else (52, 76)):
            ops.append(op('outline', points=ellipse(x + (k * 0.6 if x < 64 else -k * 0.6), 32 + k * 7, 2.6, 2.2, 8), closed=True, width=0.8, weight=0.6))
    ops.append(line([38, 68], [42, 73], [46, 68], [50, 73], w=1.0, weight=0.8))
    ops.append(line([78, 73], [82, 68], [86, 73], [90, 68], w=1.0, weight=0.8))
    return ops


def hair_cap(back=False):
    """Dark hair drawn back, parted in the middle; from behind the bun at the nape."""
    ops = [op('form', points=[[48, 30], [49, 16], [56, 9], [64, 7.5], [72, 9], [79, 16], [80, 30], [76, 22], [68, 17], [64, 18], [60, 17], [52, 22]],
              along=[[64, 8], [64, 26]], lo=0.55, hi=1.0, width=1.4)]
    if back:
        ops = [op('form', points=[[48, 30], [49, 16], [56, 9], [64, 7.5], [72, 9], [79, 16], [80, 30], [77, 42], [64, 46], [51, 42]], along=[[64, 8], [64, 44]],
                  lo=0.55, hi=1.0, width=1.4), op('form', points=ellipse(64, 38, 9, 8, 12), lo=0.6, hi=1.0, width=1.3)]
    else:
        ops.append(line([64, 8], [64, 17], w=0.9, weight=0.6))
    return ops


def flower_front():
    return [op('form', points=ellipse(78, 16, 5.5, 4.6, 10), lo=0.1, hi=0.6, width=1.0), op('dot', at=[78, 16], r=1.4)]


def cornette(back=False):
    """The Sister's white cornette square on: its band over the brow and the starched wings standing out either side."""
    band = [[50, 14], [56, 6], [64, 4], [72, 6], [78, 14], [79, 28], [74, 22], [64, 20], [54, 22], [49, 28]]
    wing = [[52, 8], [40, -6], [28, -10], [24, -2], [28, 12], [38, 22], [50, 22]]
    ops = [op('form', points=band, along=[[64, 4], [64, 24]], lo=0.02, hi=0.4, width=1.4)]
    ops += both(wing, 64, lambda pts: op('form', points=pts, along=[[pts[0][0], 8], [pts[3][0], 0]], lo=0.0, hi=0.3, width=1.2))
    ops += both([[49, 26], [46, 44], [50, 52], [52, 36]], 64, lambda pts: op('form', points=pts, lo=0.0, hi=0.3, width=1.0))
    ops += [line([46, 10], [34, 0], w=0.6, weight=0.35), line([82, 10], [94, 0], w=0.6, weight=0.35)]
    if back:
        ops.append(op('form', points=[[50, 14], [64, 6], [78, 14], [78, 40], [64, 44], [50, 40]], lo=0.02, hi=0.35, width=1.2))
    return ops


def wrap(back=False):
    """The madras wrap square on: its folds over the brow, the plaid, the knot's ends standing up at the top."""
    w = [[47, 26], [47, 10], [55, 2], [64, 0], [73, 2], [81, 10], [81, 26], [74, 20], [64, 18], [54, 20]]
    if back:
        w = [[47, 26], [47, 10], [55, 2], [64, 0], [73, 2], [81, 10], [81, 26], [78, 40], [64, 44], [50, 40]]
    ops = [op('form', points=w, along=[[48, 14], [80, 14]], lo=0.1, hi=0.7, width=1.6),
           op('form', points=[[58, 4], [54, -10], [60, -14], [64, -6], [68, -14], [74, -10], [70, 4]], lo=0.15, hi=0.8, width=1.3)]
    for k in range(4):
        x = 52 + k * 8
        ops.append(op('hatch', region=[[x, 2], [x + 3, 2], [x + 3, 24], [x, 24]], angle=88, lo=0.6, hi=0.95))
    for y in (8, 16):
        ops.append(op('hatch', region=[[47, y], [81, y], [81, y + 3], [47, y + 3]], angle=4, lo=0.5, hi=0.9))
    return ops


def earrings():
    return [op('outline', points=ellipse(49.5, 45, 2.0, 3.0, 10), closed=True, width=1.1, weight=0.8),
            op('outline', points=ellipse(78.5, 45, 2.0, 3.0, 10), closed=True, width=1.1, weight=0.8)]


def head_extras(spec, back=False):
    """What sits on the head, square on: the hat and its band, or a woman's hair, wrap, mantilla or cornette, the basket, the bread."""
    if spec['sex'] == 'woman':
        hair = spec.get('hair')
        if hair == 'mantilla':
            return [('chitin', mantilla(back))]
        if hair == 'bun':
            return [('chitin', hair_cap(back)), ('rojo', flower_front())] + ([] if back else [('stonelight', earrings())])
        if hair == 'cornette':
            return [('papel', cornette(back))]
        extra = [(spec['wrap'], wrap(back))] + ([] if back else [('stonelight', earrings())])
        if spec.get('basket'):
            extra += [('beige', sq.basket()), ('havgreen', sq.plantains()), ('orange', sq.fruit())]
        return extra
    if spec.get('bread'):
        from havana_people import bread, loaves
        return [('beige', bread()), ('snag', loaves())]
    if spec['hat'] == 'none':
        return []
    return [(spec['hat_paper'], hat_front(spec, back)), (spec.get('band', 'chitin'), band_front(spec, back))]


def heads(spec):
    """(front, front shouting, back) cards of a head."""
    rest, dark, teeth = mouth_front(spec)
    face = face_front(spec)
    front = [(spec['skin'], face + rest), ('papel', eyes_front())] + head_extras(spec)
    shout = [(spec['skin'], face), ('chitin', dark), ('papel', teeth), ('papel', eyes_front())] + head_extras(spec)
    back = [(spec['skin'], head_back(spec)), hair_back(spec)] + head_extras(spec, back=True)
    return front, shout, back
