"""The water troughs (Trine 2's tipping logs, 2026-11-26): a royal palm trunk hollowed into a canoa, on a pin through its middle, and the horcones it turns on.

The trunk is seen a little from above, so the open channel shows between the far rim and the near one; the game draws the water in it there,
then the near wall (`...NEAR`, the same drawing cut along the near rim) over the water and over the stream falling in.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/troughs.py
    py tools/ballpen/build.py BP1014TROUGH BP1015TROUGHKNOT BP1016HORCONTALL BP1017HORCONLOW --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op

#--- The picture's lines; TroughObjectModel reads the same numbers from the level (Pin, Rim, FarRim, Bed, Belly, Ends).
W, H = 540, 72
END0, END1 = 10, 530
FAR, RIM, BED, BELLY = 14, 26, 48, 64
PIN = (270, 44)


def trunk(rnd, knot):
    """The canoa: the far rim's lit lip, the dark inside of the far wall, the round near wall in strokes along it, leaf scars across, the pin's strap."""
    ops = []
    #--- The near wall, shaded round along its length: swollen toward the root end (west), its belly wavering as a trunk's does.
    belly = []
    for x in np.linspace(END1 - 10, END0 + 10, 12):
        swell = 3.0 * (1.0 - (x - END0) / (END1 - END0))
        belly.append(r1([x, BELLY + swell + rnd.uniform(-1.2, 1.2)]))
    body = [[END0, RIM], [140, RIM - 1], [400, RIM - 1], [END1, RIM], [END1 + 5, 38], [END1 + 3, 54]] + belly + [[END0 - 3, 57], [END0 - 6, 40]]
    ops.append(op('form', points=body, along=[[END0 - 4, 45], [END1 + 4, 45]], lo=0.2, hi=0.9))
    #--- Lichen and weather: darker patches along the wall.
    for _ in range(7):
        cx, cy = rnd.uniform(END0 + 30, END1 - 30), rnd.uniform(RIM + 12, BELLY - 6)
        if abs(cx - PIN[0]) < 40:
            continue
        w, h = rnd.uniform(20, 46), rnd.uniform(5, 10)
        ops.append(op('hatch', region=[r1([cx - w / 2, cy]), r1([cx - w / 4, cy - h / 2]), r1([cx + w / 3, cy - h / 2 + 1]), r1([cx + w / 2, cy]),
                                       r1([cx + w / 4, cy + h / 2]), r1([cx - w / 3, cy + h / 2 - 1])], lo=0.3, hi=0.7, angle=rnd.uniform(-20, 20), spacing=2.4))
    #--- The far wall's inside, dark under its rim and darkest where it goes down into the channel.
    inside = [[END0 + 2, FAR + 2], [END1 - 2, FAR + 2], [END1, RIM], [END0, RIM]]
    ops.append(op('hatch', region=inside, along=[[END0, 20], [END1, 20]], lo=0.55, hi=1.0))
    ops.append(op('scribble', region=[[END0 + 2, 21], [END1 - 2, 21], [END1, RIM + 1], [END0, RIM + 1]], density=1.2))
    #--- The far rim: bare wood on top, lit.
    lip = [[END0 + 2, FAR + 1], [END0 + 8, FAR - 3], [END1 - 8, FAR - 3], [END1 - 2, FAR + 1], [END1 - 8, FAR + 4], [END0 + 8, FAR + 4]]
    ops.append(op('form', points=lip, lo=0.02, hi=0.3, along=[[END0, FAR], [END1, FAR]]))
    ops.append(op('shadow', points=[[END0 + 4, FAR + 4], [END1 - 4, FAR + 4], [END1 - 4, RIM], [END0 + 4, RIM]], edge=[[END0 + 4, FAR + 4], [END1 - 4, FAR + 4]], reach=8))
    #--- The near rim: a firm contour he stands on.
    ops.append(op('outline', points=[[END0, RIM], [140, RIM - 1], [400, RIM - 1], [END1, RIM]], width=2.2))
    #--- Leaf scars round the trunk, broken arcs across it.
    x = END0 + rnd.uniform(8, 20)
    while x < END1 - 12:
        if abs(x - PIN[0]) > 28:
            bow = rnd.uniform(1.5, 3.5)
            top = RIM + rnd.uniform(2, 10)
            bottom = BELLY - rnd.uniform(1, 14)
            ops.append(op('outline', points=[r1([x, top]), r1([x + bow, (top + bottom) / 2]), r1([x + rnd.uniform(-1, 1), bottom])], width=rnd.uniform(0.6, 0.95)))
        x += rnd.uniform(9, 24)
    #--- The ends: the cut grain, pale, ring in ring.
    for e, s in ((END0, -1), (END1, 1)):
        if knot and s < 0:
            continue
        ops.append(op('form', points=[[e - s * 2, RIM - 2], [e + s * 3, RIM + 2], [e + s * 6, 40], [e + s * 3, 58], [e - s * 3, BELLY]], lo=0.0, hi=0.25, angle=90))
        ops.append(op('outline', points=[[e + s * 1, RIM + 4], [e + s * 3, 40], [e + s * 1, 56]], width=1.0))
    if knot:
        #--- The west end stopped with an iron plate, riveted round, its face showing inside the channel.
        ops.append(op('form', points=[[END0 - 6, FAR - 2], [END0 + 8, FAR - 2], [END0 + 10, BELLY + 2], [END0 - 6, BELLY + 2]], lo=0.45, hi=0.95, sharp=True, angle=0))
        ops.append(op('form', points=[[END0 + 8, FAR + 1], [END0 + 18, FAR + 3], [END0 + 18, RIM + 1], [END0 + 8, RIM]], lo=0.05, hi=0.45, sharp=True, angle=90))
        ops.append(op('rivets', path=[[END0 + 1, FAR + 4], [END0 + 1, BELLY - 2]], spacing=9, r=1.7))
    #--- The pin's strap: a riveted iron band round the trunk, and the socket the pin turns in.
    for bx in (PIN[0] - 20, PIN[0] + 20):
        ops.append(op('outline', points=[[bx, RIM - 1], [bx + 2, (RIM + BELLY) / 2], [bx, BELLY + 2]], width=2.0))
    ops.append(op('hatch', region=[[PIN[0] - 20, RIM], [PIN[0] + 20, RIM], [PIN[0] + 20, BELLY + 2], [PIN[0] - 20, BELLY + 2]], lo=0.3, hi=0.75, angle=90))
    ops.append(op('rivets', path=[[PIN[0] - 14, RIM + 4], [PIN[0] + 14, RIM + 4]], spacing=7, r=1.5))
    ops.append(op('port', at=list(PIN), r=9, ribbed=True))
    return ops


def horcon(height, seed):
    """A forked post driven into the ground, the pin in its crotch, a riveted collar under the fork."""
    rnd = np.random.default_rng(seed)
    w, crotch = 80, 30
    ops = [
        op('tube', spine=[[40, height + 4], [39 + rnd.uniform(-2, 2), (height + crotch) / 2], [40, crotch + 6]], width=22, style='groove', ribs=0.5, hi=0.75, bands=[0.8]),
        op('tube', spine=[[40, crotch + 10], [24, 16], [14, 0]], width=12, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
        op('tube', spine=[[40, crotch + 10], [56, 16], [66, 0]], width=12, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
        op('rivets', path=[[33, crotch + 24], [47, crotch + 24]], spacing=6, r=1.4),
        op('scribble', region=[[22, height - 8], [58, height - 8], [64, height], [16, height]], density=0.7),
    ]
    return {'Note': '', 'Size': [w, height], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


#--- The spout's mouth in the rock's picture: the spring in the level leaves from here.
SPOUT = (238, 64)


def spout_rock(seed):
    """A limestone column standing on the far half of the plane, a mogote's small cousin: blocks piled up, an iron spout out of a cleft near its top."""
    rnd = np.random.default_rng(seed)
    w, h = 246, 680
    cuts = [8, 128, 250, 372, 500, h]
    ops = []
    edges = []
    for k in range(len(cuts) - 1):
        y0, y1 = cuts[k], cuts[k + 1]
        lx = [rnd.uniform(4, 30) for _ in range(3)]
        rx = [rnd.uniform(196, 236) for _ in range(3)]
        if k == 0:
            top = [[34, 44], [52, 18], [96, 6], [132, 14], [170, 10], [204, 38]]
        else:
            top = [r1([x, y0 + rnd.uniform(-6, 6)]) for x in np.linspace(lx[0] + 6, rx[0] - 6, 4)]
        bottom = [r1([x, y1 + rnd.uniform(-4, 6) if k < len(cuts) - 2 else h]) for x in np.linspace(rx[2] - 4, lx[2] + 4, 4)]
        right = [r1([rx[0] + 4, y0 + (y1 - y0) * 0.2]), r1([rx[1], (y0 + y1) / 2]), r1([rx[2] + 3, y1 - 6])]
        left = [r1([lx[2], y1 - 8]), r1([lx[1], (y0 + y1) / 2]), r1([lx[0] + 4, y0 + (y1 - y0) * 0.2])]
        poly = top + right + bottom + left
        edges.append((poly, top, right))
    #--- Lowest first, so each block sits over the top of the one under it.
    for k in range(len(edges) - 1, -1, -1):
        poly, top, right = edges[k]
        ops.append(op('form', points=poly, lo=0.1, hi=0.7, angle=float(rnd.uniform(40, 80)), sharp=True))
        ops.append(op('hatch', region=[r1([right[0][0] - 46, right[0][1]])] + right + [r1([right[2][0] - 40, right[2][1]])], lo=0.35, hi=0.9, angle=float(rnd.uniform(70, 85))))
        if k + 1 < len(edges):
            below = edges[k + 1][1]
            ops.append(op('shadow', points=[below[0], below[-1], [below[-1][0], below[-1][1] + 22], [below[0][0], below[0][1] + 22]],
                          edge=[below[0], below[-1]], reach=14))
        for _ in range(3):
            cx, cy = rnd.uniform(40, 180), rnd.uniform(top[0][1] + 20, right[2][1] - 14)
            r = rnd.uniform(2.5, 6)
            ops.append(op('scribble', region=[r1([cx - r, cy]), r1([cx, cy - r * 0.7]), r1([cx + r, cy]), r1([cx, cy + r * 0.8])], density=1.2))
        crack = [r1([rnd.uniform(50, 160), top[1][1] + 6])]
        for _ in range(3):
            crack.append(r1([crack[-1][0] + rnd.uniform(-18, 18), crack[-1][1] + rnd.uniform(14, 30)]))
        ops.append(op('outline', points=crack, width=1.1))
    #--- The cleft the spout comes out of, and the wet run down the face under it.
    ops.append(op('scribble', region=[[150, 56], [180, 52], [186, 86], [152, 90]], density=1.4))
    ops.append(op('hatch', region=[[192, 80], [206, 80], [214, 200], [208, 330], [196, 322], [192, 200]], lo=0.6, hi=1.0, angle=90, spacing=2.0))
    ops.append(op('tube', spine=[[156, 72], [200, 68], [SPOUT[0] - 2, SPOUT[1]]], width=16, style='groove', ribs=0.3, hi=0.8, bands=[0.25], cap2='socket'))
    ops.append(op('rivets', path=[[170, 62], [170, 82]], spacing=6, r=1.4))
    #--- Grass on the crown, roots hanging off it.
    ops.append(op('grass', line=[[34, 44], [52, 18], [96, 6], [132, 14], [170, 10], [204, 38]], spacing=[12, 26], clump=[4, 8], height=[8, 22]))
    for x in (40, 96, 150):
        ops.append(op('root', start=[x, 24], angle=float(rnd.uniform(85, 100)), length=float(rnd.uniform(40, 90)), width=1.3))
    return {'Note': 'L21: the rock the troughs spring comes out of, limestone blocks piled up, an iron spout in a cleft near its top; passable, he walks in front of it.',
            'Size': [w, h], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def main():
    names = []
    doc = spout_rock(1018)
    write('BP1018SPOUTROCK', doc)
    names.append({'Name': 'BP1018SPOUTROCK', 'Note': doc['Note']})
    for name, knot, seed, note in (
            ('BP1014TROUGH', False, 1014, 'A royal palm trunk hollowed into a canoa, open at both ends, on a pin through its middle: the water troughs (L21 test, Trine 2\'s logs).'),
            ('BP1015TROUGHKNOT', True, 1015, 'The canoa with its west end stopped by a riveted iron plate, so it holds the water poured into it.')):
        rnd = np.random.default_rng(seed)
        write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': trunk(rnd, knot)})
        names.append({'Name': name, 'Note': note})
        names.append({'Name': name + 'NEAR', 'Note': 'The near wall of ' + name + ', below its near rim: drawn over the water in it.', 'From': name,
                      'Line': [[0, RIM - 1], [W, RIM - 1]], 'Keep': 'below'})
    for name, height, seed, note in (('BP1016HORCONTALL', 250, 1016, 'The horcón the high canoa turns on: the pin in its crotch, 220 over the ground.'),
                                     ('BP1017HORCONLOW', 170, 1017, 'The low horcón the near canoa turns on, 124 over the ground.')):
        doc = horcon(height, seed)
        doc['Note'] = note
        write(name, doc)
        names.append({'Name': name, 'Note': note})
    upsert(names)


if __name__ == '__main__':
    main()
