"""Old Havana on 24 February 1899 for L15 (Fabio, 2026-12-01, his photographs in game refs/Cuba refs/havana), from BP1100.

The street's houses stand flat to his way, as a front along it does through church.py's lens: two and three storeys of lime-washed
stone, tall doors behind iron rejas, iron balconies on the upper floors, a cornice and a parapet over a flat roof (O'Reilly street);
the portales, arcades over the pavement with canvas hung in the arches against the sun (the plantain carts' street); shops with their
boards; the Cerro's quintas behind their columns (El Prado's residences); and the cathedral's front over its square. The market's
stalls with plantains and calabazas stand on the pavement (the Tacón market).
Each house is `casa()` from a spec, so no two are alike; the machine in each, small: rosettes on the ironwork as ribbed sockets, a
downpipe that ends in one, the columns' shafts grooved pipes.

    py tools/ballpen/havana.py [Name ...]
    py tools/ballpen/build.py <the names it prints> --register
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buildings import op, box, under, frame, bell
from palmar import write, upsert
from square import plain

#--- The storeys' heights, ground up, and a bay's width: doors 200 tall for people 165.
FLOORS = (236, 206, 176)
BAY = 124
SIDE = 26
CORNICE = 22
PARAPET = 46


def balustrade(x0, x1, top, h, step=10, rosettes=True):
    """An iron railing: its rail, thin balusters, small ribbed rosettes along it."""
    ops = [op('tube', spine=[[x0, top], [x1, top]], width=5, style='groove', ribs=0.5, hi=0.7)]
    for x in range(int(x0) + 4, int(x1) - 2, step):
        ops.append(op('tube', spine=[[x, top + 3], [x, top + h]], width=2.4, ribs=0))
    ops.append(op('tube', spine=[[x0, top + h], [x1, top + h]], width=3.2, ribs=0, hi=0.8))
    if rosettes:
        for x in range(int(x0) + 26, int(x1) - 10, 48):
            ops.append(op('port', at=[x, top + h * 0.5], r=5, ribbed=True))
    return ops


def slab(x0, x1, y, h=10):
    """A balcony's stone slab, its shadow on the wall under it."""
    return [op('form', points=box(x0, y, x1, y + h), sharp=True, fine=True, lo=0.15, hi=0.6), under(x0 + 4, x1 - 4, y + h, 20)]


def awning(x, y, w, h, rnd):
    """Canvas hung across an arch against the sun, its foot gathered, a fold or two, the shade inside it."""
    pts = [[x + 4, y], [x + w - 4, y], [x + w - 2 + rnd.uniform(-3, 3), y + h], [x + 2 + rnd.uniform(-3, 3), y + h + rnd.uniform(-4, 4)]]
    ops = [op('form', points=pts, lo=0.02, hi=0.28, width=1.4, angle=88, sharp=True)]
    for k in range(1, 4):
        fx = x + w * k / 4 + rnd.uniform(-4, 4)
        ops.append(op('outline', points=[[fx, y + 4], [fx + rnd.uniform(-3, 3), y + h * 0.6], [fx + rnd.uniform(-4, 4), y + h - 4]], width=0.9, weight=0.5))
    ops.append(op('outline', points=[[x + 2, y + h], [x + w * 0.5, y + h + 3], [x + w - 2, y + h]], width=1.3, weight=0.8))
    return ops


def column(cx, top, bottom, w):
    """A column: base, shaft as a grooved pipe, capital."""
    return [op('form', points=box(cx - w * 0.75, bottom - 12, cx + w * 0.75, bottom), sharp=True, fine=True, lo=0.08, hi=0.5),
            op('tube', spine=[[cx, bottom - 12], [cx, top + 12]], width=w, style='groove', ribs=0.6, hi=0.9),
            op('form', points=box(cx - w * 0.8, top, cx + w * 0.8, top + 12), sharp=True, fine=True, lo=0.08, hi=0.5)]


def lettering(x, y, w, h, rnd):
    """A shop's board, its name in letters too small to read: strokes in a row."""
    ops = [op('form', points=box(x, y, x + w, y + h), sharp=True, fine=True, lo=0.05, hi=0.35)]
    cx = x + 10
    while cx < x + w - 14:
        lw = rnd.uniform(6, 11)
        ops.append(op('outline', points=[[cx, y + h * 0.72], [cx + lw * 0.4, y + h * 0.28], [cx + lw, y + h * 0.7]], width=1.3, weight=0.9, curve=False))
        cx += lw + rnd.uniform(3, 7)
    return ops


def cuban_flag(P, star_r):
    """The flag of Cuba drawn through P(u, v), u along the fly from the hoist (0..1) and v down the hoist (0..1), as cards by paper: the
    white field and the star, the three blue stripes, the red triangle."""
    def band(v0, v1, u0=0.0, u1=1.0, n=10):
        return [P(u0 + (u1 - u0) * k / n, v0) for k in range(n + 1)] + [P(u0 + (u1 - u0) * k / n, v1) for k in range(n, -1, -1)]
    white = [op('form', points=band(0.0, 1.0), lo=0.0, hi=0.22, width=1.3, sharp=True)]
    blue = [op('form', points=band(v0, v1), lo=0.1, hi=0.5, width=0.9, sharp=True) for v0, v1 in ((0.0, 0.2), (0.4, 0.6), (0.8, 1.0))]
    red = [op('form', points=[P(0, 0), P(0.43, 0.5), P(0, 1)], lo=0.1, hi=0.55, width=1.1, sharp=True)]
    c = P(0.15, 0.5)
    star = [op('form', points=[[round(c[0] + (star_r if k % 2 == 0 else star_r * 0.4) * math.sin(k * math.pi / 5), 1),
                                round(c[1] - (star_r if k % 2 == 0 else star_r * 0.4) * math.cos(k * math.pi / 5), 1)] for k in range(10)],
                lo=0.0, hi=0.15, width=0.8, sharp=True)]
    return dict(white=white, blue=blue, red=red, star=star)


def merge(into, flag):
    for k, v in flag.items():
        into.setdefault(k, []).extend(v)


def on_pole(x, y, rnd, side=1):
    """A flag out on a pole from the wall between two windows, the pole raked up and out, the cloth hanging in a soft wave."""
    tip = [x + side * 70, y - 64]
    fly, hoist = 92 * side, 52
    def P(u, v):
        sag = 10 * u * u
        return [round(tip[0] + fly * u, 1), round(tip[1] + hoist * v + sag + 4 * math.sin(u * 5.5 + v), 1)]
    f = cuban_flag(P, 8)
    f['pole'] = [op('tube', spine=[[x, y], tip], width=5, ribs=0, hi=0.9), op('ball', at=tip, r=4), op('port', at=[x, y], r=5, ribbed=True)]
    return f


def draped(x, y, w, h, rnd):
    """A flag hung down over a balcony's rail from its top edge: the stripes running down, the triangle's point at the foot."""
    def P(u, v):
        return [round(x + w * v + 3 * math.sin(u * 6 + v * 2), 1), round(y + h * u, 1)]
    return cuban_flag(P, 7)


def flags_for(spec, W, H, heights, rnd):
    """Where the house flies the flag today, if it does (Fabio, 2026-12-01: too many): hung over a balcony or out on a pole, kept inside the front."""
    n = spec.get('flags', rnd.choice((0, 0, 0, 1, 1, 2)))
    out = {}
    if n == 0:
        return out
    bays, floors = spec['bays'], len(heights)
    picks = rnd.sample(range(bays), min(n, bays))
    for i, k in enumerate(picks):
        cx = SIDE + k * BAY + BAY / 2
        x = SIDE + k * BAY + (4 if floors > 1 else 8)
        #--- A pole's flag reaches about 170 out from the wall: it flies whichever way the front has room for, else it is hung.
        side = 1 if x + 172 <= W else -1 if x - 172 >= 0 else 0
        if floors > 1 and (i % 2 == 0 or side == 0):
            f = rnd.randint(1, floors - 1)
            y0 = H - sum(heights[:f + 1])
            dh = min(heights[f] - 46, 160)
            merge(out, draped(cx - 30, y0 + dh - 16, 60, 112, rnd))
        elif side and floors > 1:
            merge(out, on_pole(x, H - sum(heights[:2]) + 70, rnd, side))
        elif side:
            merge(out, on_pole(x, H - heights[0] + 40, rnd, side))
    return out


def casa(spec):
    """A house front from its spec: bays, storeys, the ground floor's kind (doors, portal, shop), balconies, parapet."""
    rnd = random.Random(spec['seed'])
    bays, floors = spec['bays'], spec['floors']
    W = SIDE * 2 + bays * BAY
    heights = FLOORS[:floors]
    #--- Room over the parapet for its corner posts and urns, or they are cut by the picture's top.
    top = CORNICE + (PARAPET if spec.get('parapet', True) else 0) + 34
    H = top + sum(heights)
    ground = spec['ground']
    ops = []
    trim = []
    canvas = []
    #--- The parapet over the flat roof: solid with urns, or balustered; the cornice under it.
    y_cornice = top - CORNICE
    if spec.get('parapet', True):
        y_par = y_cornice - PARAPET
        ops += [op('wall', points=box(SIDE - 6, y_par, W - SIDE + 6, y_cornice))]
        if spec.get('balusters'):
            for k in range(bays):
                x0 = SIDE + k * BAY + 14
                ops += balustrade(x0, x0 + BAY - 28, y_par + 8, PARAPET - 14, step=12, rosettes=False)
        for k in range(bays + 1):
            x = SIDE + k * BAY
            trim.append(op('form', points=box(x - 9, y_par - 4, x + 9, y_cornice), sharp=True, fine=True, lo=0.1, hi=0.5))
            if spec.get('urns') and k in (0, bays):
                trim += [op('ball', at=[x, y_par - 16], r=11), op('form', points=box(x - 6, y_par - 8, x + 6, y_par - 2), sharp=True, lo=0.2, hi=0.6)]
    #--- The walls, storey by storey from the cornice down.
    ops += [op('wall', points=box(SIDE, y_cornice + 8, W - SIDE, H))]
    if spec.get('courses'):
        ops.append(op('courses', points=box(SIDE, y_cornice + 8, W - SIDE, H), course=22, block=64, weight=0.4))
    trim += [op('form', points=box(SIDE - 12, y_cornice, W - SIDE + 12, y_cornice + 12), sharp=True, fine=True, lo=0.12, hi=0.55),
             op('tube', spine=[[SIDE - 10, y_cornice + 14], [W - SIDE + 10, y_cornice + 14]], width=8, style='groove', ribs=0.5, hi=0.8),
             under(SIDE, W - SIDE, y_cornice + 18, 24)]
    y = y_cornice + 18
    for f in range(floors - 1, -1, -1):
        h = heights[f]
        y0, y1 = H - sum(heights[:f + 1]), H - sum(heights[:f])
        if f > 0:
            #--- An upper storey: tall doors with persianas onto balconies, one long one or one a door.
            long_ = (spec.get('long', False) or (f == 1 and rnd.random() < 0.4)) and not spec.get('open')
            dw, dh = 62, min(h - 46, 160)
            for k in range(bays):
                cx = SIDE + k * BAY + BAY / 2
                ops.append(op('opening', at=[cx - dw / 2, y0 + 22], size=[dw, dh], arch=spec.get('arch_up'), depth=10, louvers=5))
                if not long_ and k not in spec.get('open', ()):
                    ops += slab(cx - dw / 2 - 14, cx + dw / 2 + 14, y0 + 22 + dh, 9)
                    ops += balustrade(cx - dw / 2 - 10, cx + dw / 2 + 10, y0 + dh - 14, 34)
            if long_:
                ops += slab(SIDE - 4, W - SIDE + 4, y0 + 22 + dh, 10)
                ops += balustrade(SIDE, W - SIDE, y0 + dh - 16, 36, rosettes=True)
            trim += [op('form', points=box(SIDE - 6, y1 - 10, W - SIDE + 6, y1), sharp=True, fine=True, lo=0.1, hi=0.5), under(SIDE, W - SIDE, y1, 14)]
        else:
            if ground == 'portal':
                #--- The arcade: columns, round arches dark under the gallery, canvas hung in some.
                for k in range(bays):
                    x = SIDE + k * BAY
                    ops.append(op('opening', at=[x + 14, y0 + 24], size=[BAY - 28, h - 24], arch='round', depth=34))
                    if rnd.random() < 0.7:
                        canvas += awning(x + 14, y0 + 24 + (BAY - 28) * 0.42, BAY - 28, (h - 24) * rnd.uniform(0.42, 0.62), rnd)
                for k in range(bays + 1):
                    ops += column(SIDE + k * BAY, y0 + 20, H, 24)
            elif ground == 'shop':
                for k in range(bays):
                    cx = SIDE + k * BAY + BAY / 2
                    ops.append(op('opening', at=[cx - 46, y0 + 64], size=[92, h - 64], depth=16, door=k % 2 == 1))
                    if rnd.random() < 0.6:
                        canvas += awning(cx - 52, y0 + 56, 104, rnd.uniform(48, 70), rnd)
                ops += lettering(SIDE + 20, y0 + 14, W - 2 * SIDE - 40, 34, rnd)
            elif ground == 'quinta':
                #--- The Cerro's portico: tall columns before a shaded gallery, grilled windows and a door behind.
                ops.append(op('shadow', points=box(SIDE, y0 + 18, W - SIDE, H), edge=[[SIDE, y0 + 18], [W - SIDE, y0 + 18]], reach=h * 0.9, hi=0.55))
                for k in range(bays):
                    cx = SIDE + k * BAY + BAY / 2
                    ops.append(op('opening', at=[cx - 30, y0 + 50], size=[60, h - 70], arch='segment', depth=10, bars=4 if k % 2 == 0 else 0, door=k % 2 == 1))
                trim += [op('form', points=box(SIDE - 14, y0 + 4, W - SIDE + 14, y0 + 20), sharp=True, fine=True, lo=0.1, hi=0.5)]
                for k in range(bays + 1):
                    trim += column(SIDE + k * BAY, y0 + 20, H, 26)
            else:
                #--- Doors under segmental arches, between them windows behind iron rejas.
                for k in range(bays):
                    cx = SIDE + k * BAY + BAY / 2
                    if k % 2 == spec.get('door_on', 0):
                        ops.append(frame(cx - 42, y0 + 30, 84, h - 30, 'segment'))
                        ops.append(op('opening', at=[cx - 36, y0 + 38], size=[72, h - 38], arch='segment', depth=14, door=True, plank=8))
                    else:
                        ops.append(op('opening', at=[cx - 32, y0 + 56], size=[64, 120], depth=10, bars=5))
                        ops.append(op('form', points=box(cx - 38, y0 + 176, cx + 38, y0 + 186), sharp=True, fine=True, lo=0.1, hi=0.5))
            trim.append(op('form', points=box(SIDE - 4, H - 16, W - SIDE + 4, H), sharp=True, fine=True, lo=0.12, hi=0.55))
    #--- A downpipe down one end that ends in a socket: the machine in it.
    ex = W - SIDE - 6 if rnd.random() < 0.5 else SIDE + 6
    trim.append(op('tube', spine=[[ex, y_cornice + 20], [ex, H - 20]], width=8, style='groove', bands=[0.35, 0.7], cap2='socket'))
    #--- Stains run down from the cornice and the slabs: old lime.
    for _ in range(int(W / 90)):
        sx = rnd.uniform(SIDE + 10, W - SIDE - 10)
        sy = y_cornice + 18
        ops.append(op('hatch', region=box(sx, sy, sx + rnd.uniform(6, 16), sy + rnd.uniform(30, 120)), angle=90, lo=0.05, hi=0.3))
    cards = [(spec['paper'], ops), (spec.get('trim', 'papel'), trim)] + ([('papel', canvas)] if canvas else [])
    fl = flags_for(spec, W, H, heights, rnd)
    cards += [('brown', fl.get('pole', [])), ('papel', fl.get('white', [])), ('flagblue', fl.get('blue', [])), ('rojo', fl.get('red', [])), ('papel', fl.get('star', []))]
    return W, H, cards


#--- The street's houses, west to east in the order the level lays them; ground floors as his photographs show them.
HOUSES = [
    ('BP1100QUINTA', dict(seed=11001, bays=5, floors=1, ground='quinta', paper='beige', trim='papel', urns=True, balusters=True,
                          note="A quinta of the Cerro behind its tall columns, a balustered parapet and urns (El Prado's residences).")),
    ('BP1101QUINTAB', dict(seed=11011, bays=4, floors=1, ground='quinta', paper='stonelight', trim='papel', urns=True,
                           note="A second quinta of the Cerro, pale grey, its columns white.")),
    ('BP1102CASA', dict(seed=11021, bays=3, floors=2, ground='doors', paper='beige', trim='papel', urns=True,
                        note="A house of two storeys on O'Reilly street: doors under segmental arches and rejas below, iron balconies above.")),
    ('BP1103CASAB', dict(seed=11031, bays=4, floors=2, ground='doors', paper='havgreen', trim='papel', long=True, door_on=1,
                         note="A green house with one long iron balcony across its upper storey.")),
    ('BP1104CASAC', dict(seed=11041, bays=3, floors=3, ground='shop', paper='stonelight', trim='stonedark', courses=True,
                         note="A tall house of three storeys over a shop with its board and awnings, stone in courses.")),
    ('BP1105CASAD', dict(seed=11051, bays=2, floors=2, ground='doors', paper='firebrick', trim='papel', arch_up='segment',
                         note="A narrow red house, two bays, its upper doors arched.")),
    ('BP1106CASAE', dict(seed=11061, bays=5, floors=2, ground='shop', paper='stonedark', trim='stonelight', balusters=True,
                         note="A long grey house over shops, a balustered parapet.")),
    ('BP1107PORTAL', dict(seed=11071, bays=5, floors=2, ground='portal', paper='beige', trim='brown', long=True,
                          note="Portales: an arcade over the pavement, canvas hung in its arches against the sun, a long balcony over it.")),
    ('BP1108PORTALB', dict(seed=11081, bays=4, floors=3, ground='portal', paper='stonelight', trim='papel', courses=True,
                           note="Portales under three storeys of stone, canvas in the arches.")),
    ('BP1109PORTALC', dict(seed=11091, bays=6, floors=2, ground='portal', paper='firebrick', trim='papel',
                           note="A firebrick arcade, six arches long, balconies over each.")),
    ('BP1110CASAF', dict(seed=11101, bays=3, floors=2, ground='shop', paper='brown', trim='beige', urns=True,
                         note="A brown house over a bodega and its awnings.")),
    ('BP1111CASAG', dict(seed=11111, bays=4, floors=2, ground='doors', paper='papel', trim='stonedark', courses=True, door_on=1,
                         note="A white house of dressed stone, its doors iron-strapped.")),
    ('BP1112PALACIO', dict(seed=11121, bays=8, floors=2, ground='portal', paper='stonedark', trim='stonelight', courses=True, long=True, balusters=True, flags=1,
                           note="A palace of coral stone on the Prado, its portales eight arches long under a balustered parapet (the crowd's photograph).")),
]


#--- The first palette (2026-12-01, before his ask for grey, beige, firebrick, brown, black and green): kept for the portales and the market,
#--- so he can see both. The same fronts on the old cards, with no flags on them.
FIRST = [('BP1150PORTALFIRST', 'BP1107PORTAL', dict(paper='colonial', trim='papel')), ('BP1151PORTALCFIRST', 'BP1109PORTALC', dict(paper='turquesa', trim='papel')),
         ('BP1152PORTALBFIRST', 'BP1108PORTALB', dict(paper='papel', trim='colonial')), ('BP1153CASAFFIRST', 'BP1110CASAF', dict(paper='ocre', trim='papel'))]
HOUSES += [(name, dict(dict(HOUSES[[n for n, _ in HOUSES].index(base)][1], **cards), flags=0, note=dict(HOUSES)[base]['note'] + ' First palette, no flags.'))
           for name, base, cards in FIRST]


def inside(poly, x, y):
    """True for a point inside a closed polygon (even-odd)."""
    n, hit = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[i - 1]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


#--- The cathedral seen from the square in one-point perspective (Fabio, 2026-12-02: "yes go"): the camera stands before its middle at a
#--- walker's eye, looking square at it, no tilt; a point (x, y) of the front drawn flat, set z px nearer (negative) or further, is drawn
#--- scaled about the vanishing point by CAT_F / (CAT_F + z). The towers stand in the back plane, the baroque body before them, its
#--- columns and cornices before it: their sides show, and the cornices' undersides, as looked up at.
#--- Stronger since the first look (Fabio, 2026-12-02: "a bit stronger"); the picture CAT_PAD taller on top for the gable's cross.
CAT_F, CAT_VP, CAT_PAD = 1100.0, (520.0, 890.0), 40
CAT_BODY, CAT_COLUMNS, CAT_CORNICE, CAT_TOWER_LEDGE, CAT_STEPS = -130, -156, -166, -28, -180


def cat_k(z):
    return CAT_F / (CAT_F + z)


def cat_pt(x, y, z):
    k = cat_k(z)
    return [round(CAT_VP[0] + (x - CAT_VP[0]) * k, 1), round(CAT_VP[1] + (y - CAT_VP[1]) * k + CAT_PAD, 1)]


def cat_zoom(ops, z):
    """Ops drawn flat on the front, set z into the depth: points moved toward or away from the vanishing point, sizes scaled."""
    k = cat_k(z)
    out = []
    for o in ops:
        o = dict(o)
        for key in ('Points', 'Spine', 'Region', 'Edge', 'Along'):
            if key in o:
                o[key] = [cat_pt(x, y, z) for x, y in o[key]]
        if 'At' in o:
            o['At'] = cat_pt(o['At'][0], o['At'][1], z)
        if 'Size' in o:
            o['Size'] = [round(v * k, 1) for v in o['Size']]
        for key in ('R', 'Reach', 'Depth', 'Course', 'Block'):
            if key in o:
                o[key] = round(o[key] * k, 1)
        if 'Width' in o:
            o['Width'] = [round(v * k, 2) for v in o['Width']] if isinstance(o['Width'], list) else round(o['Width'] * k, 2)
        out.append(o)
    return out


def cat_band(xs, ys, z0, z1):
    """The face running into the depth between z0 and z1 along a line of the front (an underside or a side)."""
    line = list(zip(xs, ys))
    return [cat_pt(x, y, z0) for x, y in line] + [cat_pt(x, y, z1) for x, y in reversed(line)]


def cathedral():
    """The cathedral's front over its square (his photograph): coral stone, the baroque body rising in two tiers between its towers,
    columns grooved, a curved gable with its volutes, three doors, niches with their shells; the east tower taller, the bells in their arches.
    Old and darker (Fabio, 2026-12-02): grey coral pitted and stained black down from every ledge, lichen and weeds on them, corners chipped.
    In depth since 2026-12-02 (CAT_F): the towers behind, the body before them, its columns and cornices before that."""
    W, H = 1040, 900
    stone = 'concrete'
    rnd = random.Random(1151)
    #--- Each part's ops by how far it stands out of the towers' plane; drawn back to front, a card each so the nearer covers the further.
    tower, tower_trim, tower_ledges, tower_moss, tower_under = [], [], [], [], []
    body, body_trim, columns, cornices, body_moss = [], [], [], [], []
    #--- The towers.
    for x0, x1, top in ((40, 230, 170), (810, 1010, 120)):
        tower += [op('wall', points=box(x0, top, x1, H), lo=0.12, hi=0.5), op('courses', points=box(x0, top, x1, H), course=18, block=40, weight=0.5)]
        tower_ledges += [op('form', points=box(x0 - 10, top + 220, x1 + 10, top + 236), sharp=True, fine=True, lo=0.16, hi=0.6), under(x0, x1, top + 236, 18),
                         op('form', points=box(x0 - 8, top - 8, x1 + 8, top + 8), sharp=True, fine=True, lo=0.16, hi=0.6)]
        #--- The ledges' undersides, looked up at.
        for y, a, b in ((top + 236, x0 - 10, x1 + 10), (top + 8, x0 - 8, x1 + 8)):
            tower_under.append(op('form', points=cat_band([a, b], [y, y], CAT_TOWER_LEDGE, 0), sharp=True, lo=0.5, hi=0.95, angle=90))
        cx = (x0 + x1) / 2
        tower += [op('opening', at=[cx - 34, top + 50], size=[68, 140], arch='round', depth=24)] + bell(cx, top + 100, 46)
        tower += [op('opening', at=[cx - 18, top + 300], size=[36, 70], arch='round', depth=12, bars=2), op('opening', at=[cx - 12, top + 470], size=[24, 40], depth=9)]
        #--- Pilasters at the tower's corners, the stone worn off their edges.
        for px in (x0 + 10, x1 - 10):
            tower_trim.append(op('tube', spine=[[px, H - 10], [px, top + 240]], width=16, style='groove', ribs=0.4, hi=0.75))
        #--- The lantern on top: an octagon's stage, a little dome, the cross.
        tower += [op('wall', points=box(cx - 44, top - 70, cx + 44, top - 8), lo=0.12, hi=0.5), op('opening', at=[cx - 14, top - 62], size=[28, 46], arch='round', depth=6),
                  op('form', points=[[cx - 52, top - 70], [cx - 30, top - 100], [cx, top - 112], [cx + 30, top - 100], [cx + 52, top - 70]], lo=0.2, hi=0.8, width=1.5),
                  op('tube', spine=[[cx, top - 112], [cx, top - 150]], width=5, style='groove', ribs=0.6), op('tube', spine=[[cx - 12, top - 138], [cx + 12, top - 138]], width=5, style='groove', ribs=0.6)]
        for y in (top + 8, top + 236):
            tower_moss += weeds(rnd, x0 - 6, x1 + 6, y, 5)
    #--- The body's sides, running back from its front to the towers, in shade.
    sides = [op('form', points=cat_band([x, x], [300, H], CAT_BODY, 0), sharp=True, lo=0.42, hi=0.9, angle=90) for x in (230, 810)]
    #--- The body: two tiers, each bowed by its columns, the gable curling over in volutes.
    body += [op('wall', points=box(230, 300, 810, H), lo=0.1, hi=0.46), op('courses', points=box(230, 300, 810, H), course=20, block=48, weight=0.45)]
    gable = [[300, 300], [330, 250], [380, 230], [430, 190], [470, 150], [520, 136], [570, 150], [610, 190], [660, 230], [710, 250], [740, 300]]
    body += [op('wall', points=gable + [[740, 310], [300, 310]], lo=0.1, hi=0.46), op('outline', points=gable, width=2.4),
             op('port', at=[520, 230], r=34, ribbed=True),
             op('tube', spine=[[520, 136], [520, 96]], width=6, style='groove', ribs=0.6), op('tube', spine=[[504, 112], [536, 112]], width=6, style='groove', ribs=0.6)]
    for side in (-1, 1):
        cx, cy = 520 + side * 200, 268
        spiral = [[round(cx + side * r * math.cos(a), 1), round(cy - r * math.sin(a), 1)] for r, a in [(30 - k * 1.6, k * 0.5) for k in range(16)]]
        cornices.append(op('tube', spine=spiral, width=[9, 4], style='groove', ribs=0.5, hi=0.8))
    soffits = []
    for y, reach in ((300, 22), (560, 24)):
        cornices.append(op('form', points=[[220, y], [400, y - 6], [520, y - 14], [640, y - 6], [820, y], [820, y + 16], [640, y + 10], [520, y + 2], [400, y + 10], [220, y + 16]],
                           sharp=True, fine=True, lo=0.16, hi=0.65))
        #--- Under each cornice, its underside from its edge back to the wall, and its shadow on the wall.
        xs, ys = [220, 400, 520, 640, 820], [y + 16, y + 10, y + 2, y + 10, y + 16]
        soffits.append(op('form', points=cat_band(xs, ys, CAT_CORNICE, CAT_BODY), sharp=True, lo=0.55, hi=0.95, angle=90))
        body_trim.append(under(230, 810, y + 16, reach + 8))
        body_moss += weeds(rnd, 226, 814, y - 4, 9)
    for y0, y1 in ((316, 556), (576, H - 20)):
        for x in (262, 352, 432, 608, 688, 778):
            columns += column(x, y0, y1, 26)
    #--- Niches between the outer columns, each with its shell, empty.
    for x in (307, 733):
        for y in (360, 620):
            body.append(op('opening', at=[x - 20, y], size=[40, 110], arch='round', depth=22))
            body_trim.append(op('port', at=[x, y + 12], r=11, ribbed=True))
            body_trim.append(op('form', points=box(x - 26, y + 110, x + 26, y + 120), sharp=True, fine=True, lo=0.16, hi=0.6))
    #--- The doors deep in the wall, their reveals showing.
    body += [frame(450, 610, 140, 270, 'round'), op('opening', at=[462, 624], size=[116, 256], arch='round', depth=40, door=True, plank=9),
             op('opening', at=[288, 680], size=[40, 200], arch='round', depth=24, door=True, plank=8), op('opening', at=[712, 680], size=[40, 200], arch='round', depth=24, door=True, plank=8),
             op('opening', at=[488, 380], size=[64, 120], arch='round', depth=20), op('opening', at=[384, 400], size=[30, 64], arch='round', depth=12),
             op('opening', at=[626, 400], size=[30, 64], arch='round', depth=12)]
    #--- Steps up to the doors, worn hollow.
    steps = [op('form', points=box(200, H - 22, 840, H - 10), sharp=True, fine=True, lo=0.12, hi=0.55), op('form', points=box(180, H - 10, 860, H), sharp=True, fine=True, lo=0.12, hi=0.55)]

    #--- The old stone: black stains down from every ledge and sill, the coral's pits, chipped corners; all on the stone, never in the sky.
    def on_tower(x, y):
        return (46 <= x <= 224 and y >= 178) or (816 <= x <= 1004 and y >= 128)

    def on_body(x, y):
        return (236 <= x <= 804 and y >= 306) or inside(gable, x, y)
    stains = 0
    while stains < 70:
        sx, sy = rnd.choice((rnd.uniform(46, 224), rnd.uniform(240, 800), rnd.uniform(816, 1004))), rnd.choice((178, 128, 316, 576, 410, 600, 406, 356))
        sw, sh = rnd.uniform(5, 16), rnd.uniform(40, 220)
        for test, into in ((on_tower, tower), (on_body, body)):
            if test(sx, sy) and test(sx + sw, sy):
                into.append(op('hatch', region=box(sx, sy, sx + sw, min(sy + sh, H - 4)), angle=90, lo=0.2, hi=0.62))
                stains += 1
    pits = 0
    while pits < 420:
        x, y, r = rnd.uniform(44, 1006), rnd.uniform(130, H - 30), rnd.uniform(0.7, 2.0)
        for test, into in ((on_tower, tower), (on_body, body)):
            if all(test(x + dx, y + dy) for dx, dy in ((-r, -r), (r, -r), (-r, r), (r, r))):
                into.append(op('dot', at=[round(x, 1), round(y, 1)], r=round(r, 1)))
                pits += 1
    for x, y in ((40, 400), (1010, 700)):
        tower.append(op('form', points=[[x - 8, y], [x + 4, y - 10], [x + 10, y + 6], [x - 2, y + 22]], lo=0.5, hi=0.95, sharp=True))
    for x, y in ((230, 620), (810, 520), (230, 316), (810, 316)):
        body.append(op('form', points=[[x - 8, y], [x + 4, y - 10], [x + 10, y + 6], [x - 2, y + 22]], lo=0.5, hi=0.95, sharp=True))
    return W, H + CAT_PAD, [(stone, cat_zoom(tower, 0) + tower_under), ('gris', cat_zoom(tower_trim, -10) + cat_zoom(tower_ledges, CAT_TOWER_LEDGE)), ('lichen', cat_zoom(tower_moss, CAT_TOWER_LEDGE)),
                  (stone, sides + cat_zoom(body, CAT_BODY) + soffits),
                  ('gris', cat_zoom(body_trim, CAT_BODY) + cat_zoom(columns, CAT_COLUMNS) + cat_zoom(cornices, CAT_CORNICE) + cat_zoom(steps, CAT_STEPS)),
                  ('lichen', cat_zoom(body_moss, CAT_CORNICE))]


def weeds(rnd, x0, x1, y, n):
    """Weeds and lichen grown on a ledge: tufts of short blades, a crust of dots."""
    out = []
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        for k in range(rnd.randint(3, 6)):
            a = rnd.uniform(-0.7, 0.7)
            h = rnd.uniform(6, 18)
            out.append(op('tube', spine=[[round(x + k * 2, 1), y], [round(x + k * 2 + h * math.sin(a), 1), round(y - h * math.cos(a), 1)]], width=[2.2, 0.8], ribs=0, hi=0.8))
        for _ in range(4):
            out.append(op('dot', at=[round(x + rnd.uniform(-12, 12), 1), round(y + rnd.uniform(0, 6), 1)], r=1.4))
    return out


def stall(seed, goods, first=False):
    """A market stall: trestle and boards under a canvas on poles, its goods heaped (the Tacón market's plantains and calabazas)."""
    rnd = random.Random(seed)
    W, H = 300, 230
    wood = [op('tube', spine=[[24, 40], [24, 226]], width=7, ribs=0, hi=0.9), op('tube', spine=[[276, 40], [276, 226]], width=7, ribs=0, hi=0.9),
            op('form', points=box(10, 150, 290, 166), sharp=True, lo=0.2, hi=0.75), op('form', points=box(20, 166, 280, 226), sharp=True, lo=0.4, hi=0.95),
            op('rivets', path=[[16, 158], [284, 158]], spacing=22, r=1.4)]
    cloth = [op('form', points=[[6, 30], [150, 18], [294, 30], [290, 54], [10, 54]], lo=0.03, hi=0.3, width=1.4, angle=80)]
    for k in range(1, 8):
        x = 6 + k * 36
        cloth.append(op('outline', points=[[x, 26], [x - 4, 54]], width=0.9, weight=0.6))
    cloth.append(op('outline', points=[[10, 54]] + [[10 + k * 20, 54 + (4 if k % 2 else 0)] for k in range(1, 14)] + [[290, 54]], width=1.0, weight=0.8, curve=False))
    load = []
    if goods == 'calabazas':
        for k in range(9):
            cx, cy, r = 40 + k * 28 + rnd.uniform(-4, 4), 132 - (10 if k % 2 else 0), rnd.uniform(15, 20)
            pts = [[round(cx + r * 1.15 * math.cos(a), 1), round(cy + r * 0.85 * math.sin(a), 1)] for a in [2 * math.pi * j / 14 for j in range(14)]]
            load += [op('form', points=pts, along=[[cx - r, cy], [cx + r, cy]], lo=0.1, hi=0.8, width=1.3)]
            for j in (-0.5, 0, 0.5):
                load.append(op('outline', points=[[cx + j * r, cy - r * 0.8], [cx + j * r * 1.1, cy], [cx + j * r, cy + r * 0.8]], width=0.8, weight=0.5))
        paper = 'orange'
    else:
        for k in range(7):
            bx = 40 + k * 36
            for j in range(5):
                a = -0.9 + j * 0.45
                load.append(op('tube', spine=[[bx, 148], [round(bx + 16 * math.sin(a), 1), round(148 - 34 * math.cos(a), 1)], [round(bx + 26 * math.sin(a) + 3, 1), round(148 - 44 * math.cos(a), 1)]],
                                width=[9, 6], ribs=0, hi=0.85))
        paper = 'lime' if first else 'havgreen'
    return W, H, [('bark' if first else 'brown', wood), ('papel' if first else 'beige', cloth), (paper, load)]


def bench(seed):
    """An iron bench of the Prado, its back in scrolls, the scrolls' eyes ribbed."""
    W, H = 200, 110
    ops = [op('tube', spine=[[14, 100], [20, 60], [184, 60], [190, 100]], width=5, ribs=0, hi=0.8),
           op('form', points=box(16, 56, 186, 66), sharp=True, lo=0.3, hi=0.8), op('tube', spine=[[24, 56], [26, 14], [178, 14], [180, 56]], width=5, ribs=0, hi=0.8)]
    for x in range(40, 170, 26):
        ops += [op('tube', spine=[[x, 18], [x, 54]], width=3, ribs=0), op('port', at=[x + 13, 34], r=6, ribbed=True)]
    return W, H, [('chitin', ops)]


def build(only=()):
    entries = []
    docs = [(name, spec['note'], casa(spec), spec['seed']) for name, spec in HOUSES]
    docs += [('BP1113CATHEDRAL', "The cathedral of Havana over its square (his photograph): coral stone, the baroque front between its two towers, the east one taller.", cathedral(), 11131),
             ('BP1114STALL', "A stall of the Tacón market heaped with plantains under its canvas.", stall(11141, 'platanos'), 11141),
             ('BP1115STALLB', "A stall of the Tacón market heaped with calabazas under its canvas.", stall(11151, 'calabazas'), 11151),
             ('BP1116BENCH', "An iron bench of the Prado, its scrolls' eyes ribbed sockets.", bench(11161), 11161),
             ('BP1154STALLFIRST', "A stall of the Tacón market heaped with plantains, in the first palette.", stall(11141, 'platanos', first=True), 11141),
             ('BP1155STALLBFIRST', "A stall of the Tacón market heaped with calabazas, in the first palette.", stall(11151, 'calabazas', first=True), 11151)]
    for name, note, (W, H, cards), seed in docs:
        if only and name not in only:
            continue
        stack = []
        for i, (paper, ops) in enumerate(c for c in cards if c[1]):
            part = name if i == 0 else f'{name}_{i}'
            write(part, plain(dict(Note=note if i == 0 else f'Card {i} of {name}, stacked over it.', Size=[W, H], Seed=seed + i, Paper=paper, Ops=ops)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), Mipmaps=True))
    upsert(entries)
    print(' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
