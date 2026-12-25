"""The mambí machete and its vaina (Fabio, 2026-12-10: Maceo and Gómez always carry the machete, "their historic weapon"), drawn
as parts of the player rig (tools/sprites/marti.py) at four times the sheet's size, all on one frame so they swap in place:
- the machete de cinta: a long straight blade widening to a rounded point, its back dark, the edge's bevel a lit stripe, rust spots;
  the wooden cachas riveted in brass, a cord loop at the pommel;
- the vaina: leather, stitched along its edge, a frog loop at its mouth, a brass chape at its tip; full (the hilt out of its mouth)
  and empty (the machete in his hand).
The grip, the mouth and the tip are MACHETE_GRIP, VAINA_MOUTH and TIP in the pictures' pixels; marti.py reads them from here.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/machete.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op
from countryside import card, plain

SIZE = (240, 44)
#--- Where the hand closes on the hilt, the mouth of the vaina (where hilt meets blade), the blade's point; y is the blade's middle.
MACHETE_GRIP = (32, 22)
VAINA_MOUTH = (60, 22)
TIP = (236, 20)
#--- The machete's length in the sheet's pixels, grip to point, for a man 160 tall (a 65 cm machete).
GRIP_TO_TIP = 51.0


def r1s(pts):
    return [r1(p) for p in pts]


def hilt_ops(rnd):
    """The cachas: two slabs of guayacán riveted through the tang, worn pale where the hand goes, a cord loop at the pommel."""
    grip = [[4, 15], [20, 13.5], [44, 13], [61, 13.5], [62, 31], [44, 31.5], [20, 31], [4, 30], [0, 23]]
    ops = [op('form', points=grip, along=[[2, 23], [32, 22], [61, 22]], lo=0.25, hi=0.95, width=1.6),
           op('outline', points=[[6, 27], [30, 28], [58, 27.5]], closed=False, width=0.8, weight=0.6),
           op('shadow', points=[[52, 13], [62, 13], [62, 31], [52, 31]], edge=[[62, 13], [62, 31]], reach=8, hi=0.7)]
    for x in (14, 31, 49):
        ops.append(op('dot', at=[x, 21.5 + rnd.uniform(-0.6, 0.6)], r=2.6))
    ops.append(op('tube', spine=[[2, 19], [-1, 24], [3, 29]], width=2.2, ribs=0, hi=0.6))
    return ops


def blade_ops(rnd):
    """The blade: straight, widening to a rounded point; its back a dark line, the bevel a stripe of paper along the edge."""
    blade = [[58, 12], [120, 10.5], [180, 9], [214, 8.5], [230, 10.5], [238, 15], [237, 24], [226, 36], [196, 40.5], [150, 38.5], [100, 35], [58, 32.5]]
    ops = [op('form', points=blade, along=[[58, 22], [150, 22], [237, 21]], lo=0.02, hi=0.45, width=1.6, fine=True),
           op('hatch', region=[[60, 12.5], [180, 9.6], [222, 10.5], [214, 17], [60, 18]], angle=0, lo=0.5, hi=0.95, spacing=1.8),
           op('outline', points=[[60, 28], [150, 33], [200, 35.5], [228, 31]], closed=False, width=0.9, weight=0.6),
           op('outline', points=[[58, 11.8], [150, 9.8], [214, 8.4]], closed=False, width=2.2, weight=1.0)]
    for _ in range(6):
        ops.append(op('dot', at=r1([rnd.uniform(80, 215), rnd.uniform(16, 27)]), r=round(float(rnd.uniform(0.5, 0.9)), 2)))
    ops.append(op('shadow', points=[[58, 11], [74, 11], [74, 33], [58, 33]], edge=[[58, 11], [58, 33]], reach=12, hi=0.6))
    return ops


def vaina_ops(rnd):
    """The vaina: a leather sheath a little longer and wider than the blade, its seam stitched down the edge, worn dark at the
    mouth, the frog's loop round it there and a brass chape at the point."""
    body = [[57, 10], [120, 9.5], [190, 9.2], [222, 10.5], [236, 16], [238, 22], [234, 28.5], [220, 33.5], [150, 34.6], [90, 34.4], [57, 34]]
    ops = [op('form', points=body, along=[[57, 22], [150, 22], [238, 22]], lo=0.2, hi=0.9, width=1.7),
           op('rivets', path=[[64, 30.5], [140, 31.2], [210, 30.4], [228, 26.5]], spacing=6, r=0.8),
           op('outline', points=[[62, 13], [140, 12.6], [214, 13.4]], closed=False, width=0.7, weight=0.5)]
    for _ in range(6):
        x = rnd.uniform(80, 210)
        ops.append(op('outline', points=r1s([[x, 12 + rnd.uniform(0, 4)], [x + rnd.uniform(6, 16), 14 + rnd.uniform(0, 8)]]), closed=False, width=0.6, weight=0.4))
    ops += [op('form', points=[[78, 7], [90, 7], [91, 37], [77, 37]], lo=0.35, hi=0.95, width=1.4, sharp=True),
            op('dot', at=[84, 12], r=1.6), op('dot', at=[84, 32], r=1.6),
            op('shadow', points=[[56, 10], [66, 10], [66, 34], [56, 34]], edge=[[56, 10], [56, 34]], reach=9, hi=0.85)]
    return ops


def chape_ops():
    """The brass chape over the vaina's point."""
    return [op('form', points=[[214, 11.5], [224, 12], [236, 16], [238.5, 22], [234.5, 28.5], [224, 32.5], [214, 33.5]],
               along=[[214, 22], [238, 22]], lo=0.1, hi=0.7, width=1.4),
            op('outline', points=[[218, 12], [218, 33]], closed=False, width=0.9, weight=0.7)]


def stick_ops(rnd):
    """Martí's stick (Fabio, 2026-12-15: a stick on the melee action until the machete in la cueva; "bigger and thicker, looks like a
    magic wand"): a stout guásima cudgel cut in the monte, a little crooked, thick at the hand and tapering, its bark ribbed and
    knotted, a twig's stub cut off, both ends cut clean to the pale wood. Drawn on the machete's frame, so the grip and the point are
    the same; the game holds it longer than the machete (StickReach)."""
    spine = [[10, 22], [40, 21.5], [90, 23], [140, 21.5], [190, 20.5], [227, 20]]
    ops = [op('tube', spine=spine, width=[17, 17.5, 16.5, 15, 13.5, 12], style='groove', ribs=0.45, hi=0.92),
           #--- The pale cut ends, each with its rings.
           op('form', points=[[6, 13.5], [12, 13], [14, 22], [12, 30.5], [6, 30]], lo=0.0, hi=0.2, width=1.2, sharp=True),
           op('outline', points=[[9, 18], [11, 22], [9, 26]], closed=False, width=0.6, weight=0.5),
           op('form', points=[[223, 14], [229, 14], [231, 20], [229, 26], [223, 26]], lo=0.0, hi=0.2, width=1.1, sharp=True),
           #--- A twig's stub, cut off.
           op('tube', spine=[[116, 16], [123, 8], [127, 4]], width=[8, 6], ribs=0, hi=0.85),
           op('form', points=[[123, 2], [130, 3], [129.5, 6.5], [123, 5.5]], lo=0.0, hi=0.15, width=0.8, sharp=True)]
    for x in rnd.uniform(60, 215, 5):
        y = 22 - (x - 60) * 0.012
        ops.append(op('form', points=r1s([[x - 5, y - 4], [x, y - 6], [x + 5, y - 4], [x + 4, y + 3], [x - 4, y + 3]]), lo=0.5, hi=0.95, width=0.9))
    ops.append(op('shadow', points=[[10, 14], [227, 15], [227, 25], [10, 30]], edge=[[10, 30], [227, 25]], reach=5, hi=0.55))
    return ops


def stick(seed):
    rnd = np.random.default_rng(seed)
    W, H = SIZE
    return [card(W, H, seed, 'umber', stick_ops(rnd))]


def machete(seed):
    rnd = np.random.default_rng(seed)
    W, H = SIZE
    return [card(W, H, seed, 'gris', blade_ops(rnd)), card(W, H, seed + 1, 'umber', hilt_ops(rnd))]


def vaina(seed, full):
    rnd = np.random.default_rng(seed)
    W, H = SIZE
    cards = [card(W, H, seed, 'brown', vaina_ops(rnd)), card(W, H, seed + 1, 'ocre', chape_ops())]
    if full:
        cards.append(card(W, H, seed + 2, 'umber', hilt_ops(np.random.default_rng(17601))))
    return cards


DRAWINGS = [
    ('BP1760MACHETE', 'The mambí machete de cinta, blade and riveted hilt: a part of the player rig (marti.py), in his hand.', lambda: machete(17601), {}),
    ('BP1761VAINA', 'The machete in its leather vaina, the hilt out of its mouth: a part of the player rig, on Maceo and Gómez at the hip.',
     lambda: vaina(17611, True), {}),
    ('BP1762VAINAEMPTY', 'The leather vaina with the machete drawn: a part of the player rig.', lambda: vaina(17611, False), {}),
    ('BP1888STICK', "Martí's guásima stick, his weapon until the machete in la cueva: drawn live in his hand on the machete's grip and point.",
     lambda: stick(18881), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note},
                            **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
