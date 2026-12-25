"""Builds L14, la Quinta de los Molinos (Fabio, 2026-12-04; CHAPTERS_PLAN.md "Planned 2026-12-04"): played as Gómez, March 1899, in the
garden of the old summer house of the captains general where he lived and kept his headquarters after entering Havana (his letter to
McKinley is signed there on 4 March). The game's end: the garden, greens only, and the poster after it (Content/Scenes/Poster.json).
Writes PMGuanabo2x4/Content/Levels/L14.json whole and the ground's plan art/ballpen/plans/L16_quinta.json.

West to east, in the game's x:
- 0-1500 the gate on the calzada, mambí sentries who salute him, the avenue of royal palms.
- 1500-3400 the veterans camped under the trees: shelters, stacked rifles, fogones, men sitting on cajones who lift their hats to him; one
  with the flag falls in behind him and keeps with him to the mill.
- 3400-3800 bamboo grown across the walk: the machete opens it.
- 3800-5100 the Zanja Real gone dry in its stone trench, its sluice shut at its head. The counterweight bucket hangs too high over the walk;
  the old millstone lying there rolled under it is the step up; his weight in the bucket takes it down and the board up, and the water runs.
- 5100-6000 the old tobacco mill: its wheel turns once the water runs, and the sack hoist on its tower with it, up to the aqueduct.
- 6000-7500 along the aqueduct over the grotto's coral rock, down its ledges past the fall to its pool; the page behind the fall.
- 7500-9300 the lawn before the house's portico, the flower beds in flower now the water runs, his animated flower and tree; the ramo.
- 9300-11000 the great ceiba. With the ramo he sits down at its foot, the flowers laid there and the veteran with the flag beside him;
  the view draws back, the fade, and the poster prints.
Run:
    py tools/levels/l14.py
    py tools/ballpen/build.py <the ground pieces it prints> --register
"""
import json
import os
import sys

import numpy as np

import kit
import plane

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import havana_people as folk
import havana_greet as greet
import quinta as Q
import oblique

AT, PIECES, W = 0, 7, 1600
N = 1330
PLAN = kit.plan('L16_quinta')
END = AT + PIECES * W
FOLDER = '0017'
G = 690
GOMEZ = 'SS004GOMEZ'
FAR, NEAR = 120, 64
PLANE = plane.Plane([(0, FAR, NEAR), (END, FAR, NEAR)])
CLEAR = 'BP488CLIMBCLEAR'
MAMBISES = ['BP1078MAMBI', 'BP1079MAMBIB', 'BP1157MAMBIC', 'BP1223VETERAN']
HORSES = ['BP942HORSE', 'BP943HORSEB', 'BP944HORSEW', 'BP945HORSEG']

#--- The ways, west to east.
THICKET_X = 3560
MILLSTONE_X = 3860
SLUICE_X = 4020
BUCKET_X = 4110
BUCKET_DROP = 76
TRENCH = (4300, 5020)
TRENCH_BED = G + 110
WATER_TOP = G + 34
MILL_X = 5150
WHEEL_X = 5120
HOIST_X = 5560
AQUEDUCT = (5720, 6980)
AQUEDUCT_TOP = G - 470
ROCK_WEST = 6000
POOL = (7000, 7460)
POOL_BED = G + 60
BEDS = (7900, 8700)
POND = (8900, 9300)
CEIBA_X = 10050
#--- At the ceiba's foot, under the middle of its trunk.
SIT_X = CEIBA_X + round(kit.size('BP090CEIBA')[0] * 1.3 / 2)
GARDEN_WALL = 10980


def walk(x):
    """His line's y at world x: level but for the Zanja's trench and the grotto's pool."""
    pts = [(0, G), (TRENCH[0] - 30, G), (TRENCH[0] + 20, TRENCH_BED), (TRENCH[1] - 20, TRENCH_BED), (TRENCH[1] + 30, G),
           (POOL[0] - 30, G), (POOL[0] + 30, POOL_BED), (POOL[1] - 30, POOL_BED), (POOL[1] + 30, G), (END, G)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(1, x1 - x0)
    return G


#--- The lawn is never one green (Fabio, 2026-12-04: "the plane he walks on is too homogeneous"): sunlit, shaded, trodden, along x.
LAWN_GREENS = ['leaf', 'lime', 'leaflight', 'verde', 'moss']
#--- The gravel paseos he walks along, (x0, x1): the avenue of palms from the gate, the lawn before the house and on to the ceiba.
PASEOS = [(260, 1400), (7480, 10900)]
#--- Their far and near edges on the plane, about his line.
PASEO_FAR, PASEO_NEAR = 26, 18
#--- Where nothing is laid on the lawn: the Zanja's trench and the grotto's pool, under the bucket and the millstone.
BARE = [(MILLSTONE_X - 120, TRENCH[1] + 80), (ROCK_WEST - 40, POOL[1] + 80)]


def bare(x, pad=0):
    return any(a - pad <= x <= b + pad for a, b in BARE)


def shade():
    """The trees whose shade lies on the lawn: (x of the crown's middle, half its width, how far back on the plane, 0 far edge to 1 near)."""
    out = [(x + kit.size(t)[0] * s / 2, kit.size(t)[0] * s * 0.32, 0.05) for x, t, _, _, s, _ in BEHIND]
    out += [(x + 190, 150, 0.12) for x, _, _ in BAMBOOS] + [(x + kit.size(t)[0] / 2, kit.size(t)[0] * 0.3, 0.8) for x, t, _ in NEARBY]
    return out + [(x + 220, 200, 0.1) for x in (1600, 2700)] + [(CEIBA_X + 494, 380, 0.3)]


def lawn_paper(x0, rnd):
    """The lawn's paper along the piece: greens wandering every 160px, moss under the trees, olive where the camp has trodden it; each
    stop drawn for its place in the world (kit.at), so two pieces agree past their join. The piece's own stream is still stepped as before,
    so the shade, the paseo and the grass runs drawn from it after are unchanged."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        here = kit.at(wx, 'lawn')
        rnd.integers(len(LAWN_GREENS)), rnd.uniform(0.4, 1.4)
        mix = [['leaf', 1.0], [LAWN_GREENS[int(here.integers(len(LAWN_GREENS)))], float(here.uniform(0.4, 1.4))]]
        dark = max([max(0.0, 1 - abs(wx - sx) / (hw + 120)) for sx, hw, _ in shade()] + [0.0])
        if dark:
            mix.append(['moss', round(1.2 * dark, 2)])
        if 1500 <= wx <= 3400:
            rnd.uniform(0.5, 1.2)
            mix.append(['olive', round(float(here.uniform(0.5, 1.2)), 2)])
        stops.append([x, [[i, round(w, 2)] for i, w in mix]])
    return stops


def shade_ops(x0, x1, rnd):
    """Each tree's shade on the lawn, cast to the right and toward us: a broken blot of level strokes, light spots let through it. Drawn
    for the tree's place (kit.at), so the two pieces either side of a join draw the same blots; the piece's stream is stepped as before."""
    ops = []
    for sx, hw, k in shade():
        if not (x0 - 400 <= sx <= x1 + 400) or bare(sx):
            if x0 - 2 * hw <= sx <= x1 + 2 * hw and not bare(sx):
                ops += tree_shade(sx, hw, k, kit.at(sx, 'shade'))
            continue
        tree_shade(sx, hw, k, rnd)
        ops += tree_shade(sx, hw, k, kit.at(sx, 'shade'))
    return ops


def tree_shade(sx, hw, k, rnd):
    """One tree's shade blots, drawn from rnd."""
    far, near = G - FAR, G + NEAR
    ops = []
    for _ in range(int(rnd.integers(3, 6))):
        cx = sx + hw * 0.35 + rnd.uniform(-hw * 0.6, hw * 0.6)
        cy = far + (near - far) * min(0.95, k + rnd.uniform(0.0, 0.3))
        rx, ry = hw * rnd.uniform(0.3, 0.6), (near - far) * rnd.uniform(0.07, 0.16)
        blot = [oblique.at(cx + rx * np.cos(t) * rnd.uniform(0.8, 1.15), cy + ry * np.sin(t) * rnd.uniform(0.8, 1.15), G) for t in np.linspace(0, 2 * np.pi, 9)[:-1]]
        ops.append(dict(Op='hatch', Region=blot, Angle=0, Lo=0.25, Hi=round(float(rnd.uniform(0.5, 0.75)), 2), Passes=3, Spacing=2.6, Rim=0.5))
    return ops


def paseo_ops(x0, x1, rnd):
    """A gravel paseo along his line from x0 to x1: the grass cleared off it, its edges ragged where the lawn grows over, the gravel fine."""
    far, near = G - PASEO_FAR, G + PASEO_NEAR
    xs = np.arange(x0, x1 + 1, 40.0)
    fe = [oblique.at(x, far + rnd.uniform(-2, 2), G) for x in xs]
    ne = [oblique.at(x, near + rnd.uniform(-2, 2), G) for x in xs]
    ops = [dict(Op='fill', Points=fe + ne[::-1])]
    for edge, w in ((fe, 0.9), (ne, 1.2)):
        i = 0
        while i < len(edge) - 2:
            j = min(len(edge), i + int(rnd.integers(3, 7)))
            if j - i >= 3 and rnd.random() < 0.6:
                ops.append(dict(Op='outline', Points=edge[i:j], Width=w, Weight=0.6))
            i = j
    for _ in range(int((x1 - x0) * 0.07)):
        y = rnd.uniform(far + 2, near - 2)
        k = (y - far) / (near - far)
        ops.append(dict(Op='pebble', At=oblique.at(rnd.uniform(x0, x1), y, G), R=round(float(1.5 + 0.8 * k * rnd.uniform(0.6, 1.3)), 1), Flat=0.5))
    return ops


#--- What one piece alone scatters on its lawn keeps this far from its ends, so no tuft or leaf is cut by the join.
EDGE = 40


def lawn_ops(x0, rnd):
    """What lies on the lawn of the piece at x0, in world x and y: shade, the walks, tufts let grow, fallen leaves, a few flowers."""
    x1 = x0 + W
    far, near = G - FAR, G + NEAR
    ops = []
    for a, b in PASEOS:
        if a < x1 + 60 and b > x0 - 60:
            ops += paseo_ops(max(a, x0 - 60), min(b, x1 + 60), rnd)
    ops += shade_ops(x0, x1, rnd)
    #--- Tufts the scythe missed, longer nearer.
    for _ in range(int(rnd.integers(8, 14))):
        x, y = rnd.uniform(x0 + EDGE, x1 - EDGE), rnd.uniform(far + 10, near - 8)
        if bare(x, 60) or (any(a <= x <= b for a, b in PASEOS) and G - PASEO_FAR - 8 < y < G + PASEO_NEAR + 8):
            continue
        k = (y - far) / (near - far)
        ops.append(oblique.tuft(x, y - 6 - 8 * k, y, G, k))
    #--- Leaves fallen under the trees, flecks of dark; under the palms a frond or two lying.
    for sx, hw, k in shade():
        if not (x0 <= sx <= x1) or bare(sx, 60):
            continue
        for _ in range(int(hw / 6)):
            y = far + (near - far) * min(0.97, k + rnd.uniform(0.0, 0.35))
            kk = (y - far) / (near - far)
            ops.append(dict(Op='pebble', At=oblique.at(float(np.clip(sx + rnd.uniform(-hw, hw * 1.3), x0 + EDGE, x1 - EDGE)), y, G), R=round(float(1.5 + 2.0 * kk), 1),
                            Flat=0.3))
    #--- Clover heads in the lawn before the house and the ceiba: specks of paper left in the strokes, a dot in each.
    for _ in range(40 if x0 <= 9300 and x1 >= 7500 else 0):
        x, y = rnd.uniform(max(x0 + EDGE, 7500), min(x1 - EDGE, 10900)), rnd.choice([rnd.uniform(far + 20, G - PASEO_FAR - 6), rnd.uniform(G + PASEO_NEAR + 4, near - 8)])
        r = 1.2 + 1.8 * (y - far) / (near - far)
        ops.append(dict(Op='fill', Points=[oblique.at(x + r * np.cos(t), y + r * 0.6 * np.sin(t), G) for t in np.linspace(0, 2 * np.pi, 7)[:-1]]))
        ops.append(dict(Op='dot', At=oblique.at(x, y, G), R=round(r * 0.35, 1)))
    return ops


def grass_runs(x0, rnd):
    """The grass over his feet grows in runs, mown short between them, never a row the length of the garden."""
    runs, x = [], float(rnd.uniform(0, 200))
    while x < W:
        b = min(W, x + rnd.uniform(140, 520))
        if not bare(x0 + (x + b) / 2):
            runs.append([round(x), round(b)])
        x = b + rnd.uniform(60, 260)
    return runs


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = AT + k * W
        rnd = np.random.default_rng(16000 + k)
        xs = sorted(set([x for x in range(0, W + 1, 100)] + [x - x0 for x in (TRENCH[0] - 30, TRENCH[0] + 20, TRENCH[1] - 20, TRENCH[1] + 30, POOL[0] - 30,
                                                                              POOL[0] + 30, POOL[1] - 30, POOL[1] + 30) if 0 < x - x0 < W]))
        line = [[x, round(walk(x0 + x), 1)] for x in xs]
        #--- The garden's lawn on the plane, the earth brown under it; greens only (his ask for the end).
        op = {'Clods': 3, 'Patch': 0.5}
        #--- The track worn from the gate through the camp to the bamboo, gone before the Zanja.
        if x0 < THICKET_X:
            op.update(Ruts=[0.46, 0.6], RutsTo=[min(W + 60, THICKET_X + 200 - x0)] * 2)
        p = dict(Stem=f'QM{chr(65 + k)}', Word='EARTH', Id=f'the quinta ground {k}', Note='L16, la Quinta de los Molinos: the garden.', Line=PLANE.walk_line(x0, line),
                 Paper='brown', Tread={'Paper': 'leaf', 'PaperStops': lawn_paper(x0, rnd)}, Ground={'Roots': 1, 'Hints': ['conduit', 'seam']}, Grass=True,
                 GrassRuns=grass_runs(x0, rnd), TreadOp=op, TreadExtra=lawn_ops(x0, rnd), Bottom=960)
        p['TreadDepth'] = PLANE.depth_in(x0, W, p['Line'])
        pieces.append(p)
    plan = dict(X=AT, N=N, Width=W, TreadFar=FAR, TreadNear=NEAR, TreadOp=dict(Patch=0.2, Clods=4), Pieces=pieces)
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')


def standing(id_, x, tex, depth=0.99, back=FAR, sink=6, flip=False, scale=1.0, **kw):
    w, h = kit.size(tex)
    return kit.still(id_, x, walk(x + w * scale / 2) - back - round(h * scale) + sink, tex, Depth=depth, Passable=True, Scale=scale, **({'FlipX': True} if flip else {}), **kw)


def on_line(id_, x, tex, sink=4, scale=1.0, **kw):
    w, h = kit.size(tex)
    return kit.still(id_, x, round(walk(x + w * scale / 2) - h * scale + sink), tex, Scale=scale, **kw)


#--- The garden behind his line: palms, trees, the house, the mill; at their depths, greens and his drawings. Their feet go under the lawn's far
#--- edge (back under 0), the jagüey's under the Zanja's water, so no view shows them end.
BEHIND = [(150, 'Palm05', 0.93, -26, 1.0, False), (620, 'Palm04', 0.95, -26, 1.0, True), (1150, 'Palm06', 0.92, -26, 1.0, False), (1700, 'BP144MANGO', 0.9, -26, 1.0, False),
          (2300, 'Tree01', 0.94, -26, 0.9, True), (2900, 'BP171LAUREL', 0.9, -26, 0.7, False), (3150, 'Palm03', 0.95, -26, 1.0, False), (4600, 'BP066JAGUEY', 0.88, -10, 1.0, False),
          (6300, 'Palm05', 0.9, -26, 1.0, True), (7600, 'BP144MANGO', 0.9, -26, 1.0, True), (9000, 'Palm06', 0.93, -26, 1.0, True), (9500, 'Palm04', 0.94, -26, 1.0, False),
          (10700, 'Palm02', 0.95, -26, 1.0, True)]
BAMBOOS = [(3250, 0.97, False), (3720, 0.975, True), (5900, 0.97, False), (7400, 0.97, True)]
#--- The near palms coloured by tools/drawings/inkcolor.py (2026-12-06, his ask), no longer washed grey.
NEARBY = [(700, 'Palm05Color', False), (2450, 'BP068TREEFERN', False), (3480, 'BP1305BAMBOO', True), (5000, 'BP068TREEFERN', True), (7750, 'Palm03Color', False),
          (9100, 'BP068TREEFERN', False), (10600, 'Palm06Color', True)]


def garden():
    out = [standing('the quinta gate', 120, 'BP1300GATE', depth=0.985, back=FAR - 10),
           standing('the house', 7700, 'BP1321HOUSE', depth=0.9, back=FAR + 30),
           standing('the mill', MILL_X - 80, 'BP1312MILL', depth=0.96, back=FAR + 10),
           standing('the ceiba', CEIBA_X, 'BP090CEIBA', depth=0.992, back=24, sink=30, scale=1.3)]
    for k, (x, tex, depth, back, scale, flip) in enumerate(BEHIND):
        out.append(standing(f'garden tree {k}', x, tex, depth=depth, back=FAR + back, sink=12, scale=scale, flip=flip))
    for k, (x, depth, flip) in enumerate(BAMBOOS):
        out.append(standing(f'bamboo clump {k}', x, 'BP1305BAMBOO', depth=depth, back=FAR - 20, sink=8, flip=flip))
    #--- The veterans' camp: shelters, rifles stacked, fogones burning, cajones to sit on.
    for k, x in enumerate((1600, 2700)):
        out.append(standing(f'camp shelter {k}', x, 'BP1304SHELTER', depth=0.995, back=FAR - 16, sink=4))
    for k, x in enumerate((1950, 2380, 3050)):
        out.append(standing(f'camp rifles {k}', x, 'BP1301RIFLES', depth=0.997, back=96, sink=2))
    fw, fh = kit.size('BP1302FOGON')
    for k, x in enumerate((2150, 2900)):
        out.append(standing(f'camp fogon {k}', x, 'BP1302FOGON', depth=0.998, back=70, sink=2, Flame=26, FlameAt=list(Q.FOGON_FIRE), Glow=120,
                            GlowAt=list(Q.FOGON_FIRE), GlowColor='#FFB060'))
    #--- The flower beds, dry till the water runs, then in flower; the pond; his flower and his tree.
    bw, _ = kit.size('BP1322BEDDRY')
    for k, x in enumerate(range(BEDS[0], BEDS[1], bw + 30)):
        #--- On the world's own depth (a depth prop is scenery and never swaps), lifted onto the plane's far half.
        for tex, kw in (('BP1322BEDDRY', dict(BreaksOn='sluice.open', BreaksInto='Vanish')), ('BP1323BEDBLOOM', dict(HiddenUntil='sluice.open'))):
            w, h = kit.size(tex)
            out.append(kit.still(f'bed {tex[6:].lower()} {k}', x, round(walk(x) - 60 - h + 2), tex, Passable=True, **kw))
    out.append(standing('the pond rim far', POND[0] - 120, 'BP1325POND', depth=0.999, back=90, sink=0))
    #--- The Zanja's stone sides at the trench's banks.
    for k, x in enumerate((TRENCH[0] - 30, TRENCH[1] - 30)):
        out.append(kit.still(f'zanja side {k}', x, G - 20, 'BP1311ZANJA', Passable=True))
    return out


def front_things():
    out = []
    for k, (x, tex, flip) in enumerate(NEARBY):
        w, h = kit.size(tex)
        out.append(kit.still(f'near {k}', x, G + 150 - h, tex, Depth=1.3, Darkness=0.0, Fade=0.1 if tex.startswith('Palm') else 0.2, Passable=True, Sway=1.0,
                             **({'FlipX': True} if flip else {})))
    return out


def ways():
    """The machete's cut, the sluice and its bucket, the millstone, the mill's wheel and hoist, the aqueduct, the grotto."""
    tw, th = kit.size('BP1306THICKET')
    bw, bh = kit.size('BP1308BOARD')
    kw, kh = kit.size('BP1309BUCKET')
    sw, sh = kit.size('BP1307SLUICE')
    mw, mh = kit.size('BP1310MILLSTONE')
    wheel_w, wheel_h = kit.size('BP1313WHEEL')
    hw, hh = kit.size('BP1314HOIST')
    tow_w, tow_h = kit.size('BP1315TOWER')
    aw, ah = kit.size('BP1316AQUEDUCT')
    sheave = (SLUICE_X + Q.SLUICE_SHEAVE[0], G - sh + Q.SLUICE_SHEAVE[1])
    #--- Hung at his head's height it closes the walk, and stops the millstone beside it; its top is out of a jump's reach from the walk (185
    #--- over it) and an easy one from the stone (81 over it). A car is only landed on, never caught by the hands.
    bucket_bottom = G - 80
    BK = 1.25
    out = [on_line('the bamboo thicket', THICKET_X, 'BP1306THICKET', BreaksOn='bamboo.cut', BreaksInto='Leaves'),
           kit.still('the sluice frame', SLUICE_X, G + 4 - sh, 'BP1307SLUICE', Passable=True),
           #--- The board is the riser in the Zanja's head; the bucket over the walk the one that drops: as heavy as each other, so each holds.
           {'kind': 'pulley', 'Id': 'the sluice board', 'Position': [TRENCH[0] - 26, TRENCH_BED - bh], 'Ropes': 'the bucket', 'Wheel': list(sheave), 'Rise': 150, 'Drop': 0,
            'Speed': 90, 'Deadband': 0.1, 'Ballast': 0.5, 'TextureName': 'BP1308BOARD', 'Scale': 1, 'Intent': 'Pulley', 'Passable': True},
           {'kind': 'pulley', 'Id': 'the bucket', 'Position': [BUCKET_X, bucket_bottom - round(kh * BK)], 'Wheel': [SLUICE_X + sw - 22, G - sh + 64], 'Rise': 0, 'Drop': BUCKET_DROP,
            'Ballast': 0.5, 'Reaches': 'sluice.open', 'TextureName': 'BP1309BUCKET', 'Scale': BK, 'Intent': 'Pulley'},
           {'kind': 'pushable', 'Id': 'the millstone', 'Position': [MILLSTONE_X, G - mh], 'TextureName': 'BP1310MILLSTONE', 'Scale': 1, 'Intent': 'Pushable', 'Weight': 1.6,
            'Wheel': 'BP1919MILLSTONEFACE', 'WheelAt': [64, 52]},
           #--- The water: falling past the raised board into the trench, the trench filled to wading.
           {'kind': 'falls', 'Id': 'sluice fall', 'Position': [TRENCH[0] - 20, G - 40], 'Size': [44, TRENCH_BED - G + 40], 'HiddenUntil': 'sluice.open', 'Intent': 'Falls'},
           {'kind': 'water', 'Id': 'the zanja', 'Position': [TRENCH[0] - 10, WATER_TOP], 'Size': [TRENCH[1] - TRENCH[0] + 20, TRENCH_BED - WATER_TOP + 6], 'Look': 'Clear', 'Hue': 'Green',
            'Wade': True, 'Shore': True, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water', 'Face': 16,
            'Foam': 0.5, 'HiddenUntil': 'sluice.open'},
           #--- The mill: its wheel turning once the water runs; the hoist's tower and its board.
           kit.still('the mill wheel', WHEEL_X, G - 30 - wheel_h, 'BP1313WHEEL', Depth=0.975, Passable=True, Spin=-40, SpinsAfter='sluice.open'),
           standing('the hoist tower', HOIST_X - 40, 'BP1315TOWER', depth=0.995, back=20, sink=4),
           {'kind': 'moving', 'Id': 'the hoist', 'Speed': [0, -90], 'Position': [HOIST_X, G - hh - 2], 'DisplacementTo': [HOIST_X, AQUEDUCT_TOP - hh],
            'ActiveForMotion': False, 'StartsOn': 'mill.turns', 'StartsMovingIf': 'mill.turns', 'HangsFrom': [HOIST_X - 40 + Q.TOWER_SHEAVE[0], G - tow_h + Q.TOWER_SHEAVE[1] + 4],
            'TextureName': 'BP1314HOIST', 'Scale': 1, 'Intent': 'Moving'}]
    #--- The aqueduct's spans, he walks on their top; its east end pours into the grotto.
    for k, x in enumerate(range(AQUEDUCT[0], AQUEDUCT[1], aw)):
        out.append(kit.still(f'aqueduct span {k}', x, AQUEDUCT_TOP - Q.AQUEDUCT_TOP, 'BP1316AQUEDUCT', Passable=True))
    out.append(kit.still('the aqueduct top', AQUEDUCT[0], AQUEDUCT_TOP, CLEAR, Box=[0, 0, AQUEDUCT[1] - AQUEDUCT[0], 14]))
    out.append({'kind': 'falls', 'Id': 'grotto fall', 'Position': [AQUEDUCT[1] - 10, AQUEDUCT_TOP + 10], 'Size': [56, WATER_TOP - AQUEDUCT_TOP + 90], 'HiddenUntil': 'sluice.open',
                'Intent': 'Falls'})
    #--- The grotto: the arch behind, the west mass under the aqueduct's end, ledges down to the pool, its water.
    out += [standing('the grotto arch', POOL[0] - 300, 'BP1319ROCKARCH', depth=0.985, back=FAR - 20, sink=20),
            on_line('the grotto west', ROCK_WEST, 'BP1317ROCKWEST', sink=0, scale=0.8),
            kit.still('grotto ledge high', AQUEDUCT[1] - 280, AQUEDUCT_TOP + 150, 'BP1318ROCKSTEP'),
            kit.still('grotto ledge low', POOL[0] - 140, G - 140, 'BP1318ROCKSTEP', Scale=0.8),
            kit.still('grotto ledge behind the fall', AQUEDUCT[1] + 60, G - 230, 'BP1318ROCKSTEP', Scale=0.5),
            {'kind': 'water', 'Id': 'the grotto pool', 'Position': [POOL[0] - 20, G - 10], 'Size': [POOL[1] - POOL[0] + 40, POOL_BED - G + 16], 'Look': 'Clear', 'Hue': 'Green', 'Wade': True,
             'Shore': True, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water', 'Face': 16, 'Foam': 0.6},
            standing('grotto east', POOL[1] + 10, 'BP1320ROCKEAST', depth=0.99, back=40, sink=10, scale=0.8),
            kit.pickup('the letter to gomez', AQUEDUCT[1] + 90, G - 230 - 56, 'PR091PAGE', Page='sacrificio'),
            #--- The ramo, in flower once the water has come to the beds; laid at the ceiba's foot at the end.
            kit.pickup('the flowers of the beds', BEDS[0] + 300, G - 40, 'BP1324RAMO', Item='ramo', HiddenUntil='sluice.open'),
            on_line('the ramo at the ceiba', SIT_X + 60, 'BP1324RAMO', sink=2, Passable=True, HiddenUntil='quinta.end'),
            kit.still('the garden wall', GARDEN_WALL, G - 700, 'BP1326CLEARWALL')]
    return out


#--- Where the veterans sit in the camp, (x, back).
CAMP_SEATS = [(1820, 80), (2060, 100), (2250, 64), (2560, 92), (2980, 84), (3140, 104)]


def camp_seats():
    """The cajones the veterans sit on, a tread's kind and listed after the lawn's: over the lawn, behind the men."""
    out = [standing(f'camp cajon {k}', x - 28, kit.CAJONES[k % 2], depth=1, back=back, sink=0, Tread=True) for k, (x, back) in enumerate(CAMP_SEATS)]
    for o in out:
        del o['Depth']
    return out


def street(id_, x0, x1, count, people, wardrobe=MAMBISES, vehicles=(), **kw):
    return kit.creature(id_, 'Street', x0, G, 'BP1076LINENTORSO', Scale=0.5, MinX=x0, MaxX=x1, Count=count, Wardrobe=wardrobe, Holds=[folk.FLAG, folk.PARASOL],
                        Pavement=[FAR - 30, FAR - 6], Road=[40, 90], Near=[-50, -16], Vehicles=list(vehicles), People=list(people), Flags=0.02, **kw)


def people():
    gate = street('the gate', 0, 1500, 0, [dict(Rig='BP1078MAMBI', X=560, Back=70, Stays=True, Salutes=True, FlipX=True),
                                         dict(Rig='BP1157MAMBIC', X=860, Back=70, Stays=True, Salutes=True, FlipX=True)])
    seated = [dict(Rig=MAMBISES[k % 4], X=x, Back=back + 2, Sits=40, Stays=True, FlipX=k % 2 == 0) for k, (x, back) in enumerate(CAMP_SEATS)]
    horses = [dict(Kind=greet.RIDER, Horse=HORSES[k], X=x, Back=FAR - 10, Way=w, Parked=True, Rig=MAMBISES[k]) for k, (x, w) in enumerate(((1450, 1), (3300, -1)))]
    camp = street('the camp', 1450, 3400, 6, seated + [dict(Rig='BP1223VETERAN', X=2500, Back=60, Stays=True, Salutes=True)], vehicles=horses)
    #--- The one who brings the flag: falls in behind him in the camp and keeps with him as far as the mill.
    flag = street('the flag', 1500, HOIST_X - 120, 0, [dict(Rig='BP1079MAMBIB', X=2620, Back=40, Stays=True, FlipX=True, Holds='flag', Escorts=150)])
    #--- At the ceiba he is waiting with it when Gómez comes round by the grotto; a lady and a gardener about the lawn.
    lawn = street('the lawn', 7500, GARDEN_WALL - 40, 3, [dict(Rig='BP1079MAMBIB', X=SIT_X + 150, Back=40, Stays=True, FlipX=True, Holds='flag', Salutes=True),
                                                       dict(Rig='BP1086LADY', X=8400, Back=100, Holds='parasol'), dict(Rig='BP1081WORKER', X=8100, Back=80, Stays=True)],
                  wardrobe=['BP1081WORKER', 'BP1086LADY', 'BP1089GIRL', 'BP1083DANDY', 'BP1078MAMBI'])
    birds = [kit.creature('garden tocororo', 'Perch', 2240, G - 330, 'BP072TOCORORO', Scale=0.8, Frames=4, Startle=280, Pace=300),
             kit.creature('mill tocororo', 'Perch', 4700, G - 360, 'BP072TOCORORO', Scale=0.8, Frames=4, Startle=280, Pace=300),
             kit.creature('lawn zunzun', 'Perch', 8200, G - 120, 'BP074ZUNZUN', Scale=0.9, Frames=2, Hovers=True, Startle=140, Pace=380),
             kit.creature('ceiba zunzun', 'Perch', 9800, G - 140, 'BP074ZUNZUN', Scale=0.9, Frames=2, Hovers=True, Startle=140, Pace=380)]
    #--- His drawings, alive in the garden: the flower machine in the beds, the tree in the wind by the pond.
    his = [kit.creature('the flower machine', 'Machine', BEDS[1] - 120, G - 630 + 24, 'FlowerMachineBase'),
           kit.creature('the wind tree', 'Machine', POND[1] + 120, G - 590 + 24, 'WindTreeBase')]
    return [gate, camp, flag, lawn] + birds + his


def signals():
    triggers = [dict(OnUse='bamboo.cut', RequiresItem='machete', OnLacking='machete.lacking', Once=True, Position=[THICKET_X - 120, G - 200], Size=[150, 200]),
                dict(OnEnter='bamboo.seen', Once=True, Until='bamboo.cut', Position=[THICKET_X - 320, G - 200], Size=[120, 200]),
                dict(OnEnter='sluice.seen', Once=True, Until='sluice.open', Position=[TRENCH[0] - 160, G - 200], Size=[120, 200]),
                dict(OnEnter='aqueduct.seen', Once=True, Until='sluice.open', Position=[HOIST_X - 200, G - 200], Size=[120, 200]),
                dict(OnUse='quinta.end', Verb='offer', RequiresItem='ramo', OnLacking='ramo.lacking', Once=True, Position=[SIT_X - 80, G - 200], Size=[160, 200])]
    reactions = [dict(On='bamboo.seen', Text='El bambú ha cerrado el paseo.', TextSeconds=3.0),
                 dict(On='machete.lacking', Text='Hace falta un machete.', TextSeconds=3.0),
                 dict(On='bamboo.cut', Cue='smw_thud', Shake=0.4),
                 dict(On='sluice.seen', Text='La Zanja está seca. La compuerta, cerrada.', TextSeconds=3.5),
                 dict(On='sluice.open', Shake=0.6, Text='El agua corre otra vez por la Zanja.', TextSeconds=3.5, Voice='Narration'),
                 dict(On='sluice.open', Delay=2.5, Publish='mill.turns'),
                 dict(On='aqueduct.seen', Text='El molino viejo. Sin agua, no anda.', TextSeconds=3.5),
                 dict(On='ramo.lacking', Text='Faltan las flores.', TextSeconds=3.0),
                 dict(On='quinta.end', Sits=True),
                 dict(On='quinta.end', Delay=7.0, Fade=3.0, FadeHold=2.0), dict(On='quinta.end', Delay=10.5, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    def layer(rate, name, fade):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(4)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade)
    return plane.lifted([layer(0.12, 'Layer0', 0.2), layer(0.38, 'Layer1', 0.1), layer(0.6, 'Layer2', 0.04)], lift=FAR - plane.STRIP[0])


def main():
    write_plan()
    triggers, reactions = signals()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Quinta de los Molinos',
        Chapter=dict(Place='Quinta de los Molinos', Date='marzo de 1899', SignatureInk='turquesa', Carries=['machete'], CardSeconds=4.4, CombatEnabled=False,
                     IsFinal=True, Closing='Poster', Player=GOMEZ),
        PlayerStart=[300, G - 168],
        Checkpoints=[[x, G - 175] for x in (1600, 3400, 5300, 7700, 9400)],
        TopY=-1200, Framing=640, Haze='#E2EAD2', DeathY=1470, CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Reveals=[dict(From=1500, To=3300, Zoom=0.72, Above=820), dict(From=HOIST_X - 200, To=POOL[1] + 100, Zoom=0.62, Above=1100),
                 dict(From=CEIBA_X - 400, To=END, Zoom=0.6, Above=1100)],
    )
    treads = kit.ground(level, [PLAN], 920)
    level['WorldObjects'] += garden() + people() + ways()
    level['WorldObjects'] += front_things()
    level['WorldObjects'] += treads + camp_seats()
    kit.write(level, 'L14')


main()
