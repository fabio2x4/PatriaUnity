"""Builds L12, La Trocha de Júcaro a Morón (CHAPTERS_PLAN.md "L12, La Trocha de Júcaro a Morón"; the beats proposed 2026-12-06), played as
Maceo on the night of 29 November 1895 and the dawn after it. Writes PMGuanabo2x4/Content/Levels/L12.json whole and the ground's plan
art/ballpen/plans/L12_trocha.json. Was a placeholder of L1's garita in chapters.py; authored 2026-12-08 after Fabio's references in
game refs\\Cuba refs\\trocha ("note there is a railroad, barracks, etc"); made longer on 2026-12-10 for the telegraph and the abatis.

The line across the island is the boss, an institution: the Spanish are only lanterns and voices. A crossing "sin una baja", not a
battle. West to east, in the game's x:
- 0-4400 the monte at night with the column; the vanguard of zapadores opening the way, Maceo cutting with them: three marabús close
  across the path, low and tucked in the ground with their leaves showing until he comes near, when each comes up at him and sways;
  the machete cuts each down in two blows (the Thicket creature, tools/ballpen/plants.py; 2026-12-10, Fabio: never an action with
  nothing he does; the guao went to L6 and L7 the same day). Grass that parts as he walks (Rustle.cs) in the monte, at its edge, past
  the line and on the savanna.
- 4400-5600 the monte's edge: the view draws back over the cleared strip, the forts going off across the plain, a light in each.
- 5600-12800 the cleared strip between two forts, stumps and felled trunks left lying: the blockhouse of his photographs (white block,
  triangular loopholes, the atalaya) and the Fuerte Central's stockade and barracks with the octagonal blockhouse at its corner. Each
  sentry's linterna sorda sweeps slowly near its fort, only to be seen (Lantern with no WakeSignal: decorative since 2026-12-09, Fabio:
  the watched strip repeated the Ingenio's searchlights, and no beat ever puts him back); the call "¡Centinela, alerta!" goes down the line.
  Between the forts, in the dark between the sweeps, the military telegraph on its poles (2026-12-10): a felled trunk lies across a
  high stump by a pole; his weight tips its far end up onto the pole's crossarm, he climbs it and cuts the wire with the machete. The
  heliograph tower goes on calling, and no one answers. Not a gate: walking past is fine.
- 12800-14800 the zanja and the railway: the military railway comes out from behind the Fuerte Central on its low bank behind the plane,
  runs along it and curves away north into the monte, its telegraph beside it (no train since 2026-12-09); the ditch, and the
  embankment beyond it too high to climb: a felled trunk pushed into the ditch is the step up; a stone trinchera past it. Then the
  column crosses.
- 14800-20000 the far side at grey dawn: the column's men; the tala (2026-12-10), felled trees heaped across the way, crowns out and
  limbs sharpened, the biggest trunk pinned across his line by crossed limbs. The machete cuts the lashing, the trunk rolls away east
  down the slope into a hollow, the zapadores drag the crowns aside, the riders file through and the golden horse is led up to him.
- 20000-24400 the ride across the savanna at dawn.
- 24400-27200 Lázaro López: Gómez's camp, its fires; Maceo gets down, Gómez comes to him and they embrace; he mounts a bay and rides on, the end.
Art: tools/ballpen/trocha.py (BP1605-BP1624), tools/ballpen/trocha_beats.py (BP1625-BP1629, BP1684-BP1693), the ground from BP1700
(plan L12_trocha), the backdrop 0021 by tools/ballpen/backdrop_l12.py.
Run:
    py tools/levels/l12.py
    py tools/ballpen/build.py <the ground pieces it prints> --register
"""
import json
import os
import random
import sys

import numpy as np

import kit
import plane
import seam

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import trocha as art
import trocha_beats as beats

W, PIECES = 1600, 17
END = W * PIECES
N = 1700
PLAN = kit.plan('L12_trocha')
FOLDER = '0021'
MACEO, GOMEZ = 'SS005MACEO', 'SS004GOMEZ'
BAY, BLACK, WHITE, GOLD = 'BP942HORSE', 'BP943HORSEB', 'BP944HORSEW', 'BP945HORSEG'
RIDER = 'BP1265RIDER'
MAMBISES = ['BP1078MAMBI', 'BP1079MAMBIB', 'BP1157MAMBIC', 'BP1223VETERAN']
CLEAR = 'BP1326CLEARWALL'
G = 560

#--- The stretches.
MONTE = (0, 4400)
EDGE = (4400, 5600)
STRIP = (5600, 12800)
RAIL = (12800, 14800)
BEYOND = (14800, 20000)
SABANA = (20000, 24400)
CAMP = (24400, END)
#--- The marabús across the path, close together (Fabio, 2026-12-10: "a couple of marabus or 3 or 4 together"): x, scale; two blows each.
MARABUS = ((1500, 1.0), (1650, 0.9), (1800, 1.06))
MARABU_HITS = 2
#--- The grass that parts as he walks (Rustle.cs), (x0, x1): never on the cleared strip, the ditch or round the tala's trunk.
GRASS = [(180, 1360), (1940, 4380), (4420, 5500), (14950, 17300), (19300, 24300)]
#--- The two forts and their lanterns' slow sweeps near them, only to be seen.
BLOCK_X, OCT_X = 6500, 11100
SWEEP_A, SWEEP_B = (5800, 7100), (10500, 11800)
#--- Left lying on the strip when it was cleared: (x, kind), a felled trunk or a stump on his line, which he walks past.
LYING = [(5950, 'F'), (6950, 'S'), (7250, 'F'), (10750, 'S'), (11750, 'F'), (12250, 'S')]
#--- The telegraph between the forts: its poles; the one whose crossarm the seesaw reaches, and the seesaw's pivot (the stump's notch).
POLES = [6921 + 600 * k for k in range(7)]
CUT_POLE = 9321
PIVOT_X, PIVOT_UP = 9030, 150
#--- The ditch and the embankment: the ditch's near edge, its floor, the far wall; the embankment's top, its east slope's foot.
DITCH = (13400, 13550)
DEPTH, BANK = 60, 320
FLOOR = G + DEPTH
TOP = G - BANK
CREST = (DITCH[1], DITCH[1] + 360)
FOOT = CREST[1] + 560
#--- The left of the trunk's sawn end, what is pushed.
LOG_X = 13128
#--- The railway behind the plane: its straight tiles from behind the stockade, then the curve north; how deep it is drawn.
RAILS_FROM, RAIL_TILES, RAIL_DEPTH, RAIL_LIFT = 11100, 2, 0.94, 60
FIELD_TILES = 2
#--- The tala: the big trunk's middle on his line; the rise it stands at the top of, the slope it rolls down and the hollow at its foot it
#--- comes to rest in.
TALA = 17960
TALA_RISE = G - 30
SLOPE = (TALA - 80, beats.PIT_LIPS[0])
#--- The hollow at the foot of the slope: a swale across the plane, a bed a little wider than the trunk between worn rounded banks
#--- (half cosines), deep enough that the trunk lying in the bed has its top about level with the near rim. The far bank stands higher
#--- than the near one, so the trunk rolling in climbs it only part way and rocks back into the bed, where it comes to rest by itself
#--- (a resting roller starts again only on steep ground, so it stops where the banks flatten into the bed).
BANK, BED = 200, 140
PIT = beats.PIT_LIPS
assert PIT[1] - PIT[0] == 2 * BANK + BED
PIT_LIP, PIT_EAST, PIT_DEEP = G + 30, G - 20, 127


def swale(step=10):
    """The walk line through the hollow, west rim to east rim."""
    bottom = PIT_LIP + PIT_DEEP
    out = []
    for x in range(PIT[0], PIT[1] + 1, step):
        u = x - PIT[0]
        if u <= BANK:
            y = PIT_LIP + (bottom - PIT_LIP) * (1 - np.cos(np.pi * u / BANK)) / 2
        elif u <= BANK + BED:
            y = bottom
        else:
            y = bottom + (PIT_EAST - bottom) * (1 - np.cos(np.pi * (u - BANK - BED) / BANK)) / 2
        out.append((x, round(float(y), 1)))
    return out

#--- The ride: on the golden horse past the tala, off it at Gómez's camp; the horse kept with the column west of the tala till it is open.
MOUNT_FROM, MOUNT_TO = 19400, 24950
HORSE_WAITS = 16100
DAWN_FROM = 15400
GOMEZ_X = 25700
EMBRACE_GAP, EMBRACE_SECONDS = 50, 4.6
#--- A bay saddled at the camp's east end: he mounts it and rides on, which ends the chapter (2026-12-14).
CAMP_HORSE = 26450

#--- The walk line: eased by a monotone cubic (pchip) between the ditch's and the tala's corners, which are its own (straight).
PROFILE = [
    ('pchip', [(0, G + 10), (900, G), (1800, G + 14), (2700, G - 4), (3600, G + 8), (4400, G), (5600, G), (6400, G + 4), (6800, G), (10600, G),
               (11400, G - 2), (12800, G), (DITCH[0] - 200, G), (DITCH[0], G)]),
    ('line', [(DITCH[0], G), (DITCH[0] + 6, FLOOR), (DITCH[1] - 6, FLOOR), (DITCH[1], TOP), (CREST[1], TOP), (FOOT, G)]),
    ('pchip', [(FOOT, G), (FOOT + 400, G), (15600, G + 10), (16600, G - 12), (17300, TALA_RISE), (SLOPE[0], TALA_RISE)]),
    ('line', [(SLOPE[0], TALA_RISE)] + swale()),
    ('pchip', [(PIT[1], PIT_EAST), (19300, G + 6), (20000, G + 10), (20800, G - 10), (22400, G + 6), (24000, G), (CAMP[0] + 600, G), (END, G)]),
]
CUT = PROFILE[1][1]
KNOTS = [x for kind, pts in PROFILE if kind == 'line' for x, _ in pts]

STRETCHES = [(0, 'the monte at night, the column'), (EDGE[0], "the monte's edge"), (STRIP[0], 'the cleared strip between the forts'),
             (RAIL[0], 'the zanja and the railway'), (BEYOND[0], 'the far side, the column crossing, the tala'), (SABANA[0], 'the savanna at dawn'),
             (CAMP[0], "Lázaro López, Gómez's camp")]


def _pchip(points):
    xs = np.array([p[0] for p in points], float)
    ys = np.array([p[1] for p in points], float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    return xs, ys, h, m


def _eval(c, x):
    xs, ys, h, m = c
    i = int(np.clip(np.searchsorted(xs, x, side='right') - 1, 0, len(xs) - 2))
    t = min(1.0, max(0.0, (x - xs[i]) / h[i]))
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return float(h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1])


SEGMENTS = [(pts[0][0], pts[-1][0], kind, _pchip(pts) if kind == 'pchip' else pts) for kind, pts in PROFILE]


def line_y(x):
    for x0, x1, kind, c in SEGMENTS:
        if x <= x1 or (x0, x1) == SEGMENTS[-1][:2]:
            if kind == 'pchip':
                return _eval(c, x)
            return float(np.interp(x, [p[0] for p in c], [p[1] for p in c]))


def stretch(x):
    return [name for x0, name in STRETCHES if x0 <= x][-1]


PLANE = plane.Plane([(0, plane.FAR, plane.NEAR), (END, plane.FAR, plane.NEAR)])


def ramp(x, a, b, c, d):
    def ease(t):
        t = min(1.0, max(0.0, t))
        return t * t * (3 - 2 * t)
    return ease((x - a) / (b - a)) * (1.0 - ease((x - c) / (d - c)))


#--- The strip cleared and trodden, the ditch's spoil and the embankment's ballast, then the savanna's grass; each worked into the next.
BARE = (STRIP[0] - 600, STRIP[0] + 200, RAIL[1] - 200, RAIL[1] + 400)
BALLAST = (DITCH[0] - 300, DITCH[0], FOOT, FOOT + 300)
#--- The tala's ground: trodden and chopped bare round the heap, chips and earth, going back to grass either side.
CHOPPED = (TALA - 900, TALA - 400, PIT[1] + 300, PIT[1] + 800)


def tread_paper(x0):
    """The plane's greens, bare earth and ballast as paper stops, each drawn for its place in the world (kit.at), so the stops two
    pieces share past their join are the same and the colour runs on across it."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'tread')
        bare, stone = max(ramp(wx, *BARE), 0.7 * ramp(wx, *CHOPPED)), ramp(wx, *BALLAST)
        green = max(0.0, 1.0 - bare - stone)
        mix = {}
        for weight, part in ((bare, [['umber', 1.0], ['olive', float(rnd.uniform(0.3, 0.8))]]), (stone, [['gris', 1.0], ['brown', float(rnd.uniform(0.3, 0.7))]]),
                             (green, [['moss', 1.0], [('leaf', 'verde', 'olive')[int(rnd.integers(3))], float(rnd.uniform(0.4, 1.0))]])):
            for ink, w in part:
                mix[ink] = mix.get(ink, 0.0) + weight * w
        stops.append([x, [[i, round(w, 2)] for i, w in mix.items() if w > 0.01]])
    return stops


def path_paper(x0):
    """The path's mud as paper stops, each drawn for its place in the world, as tread_paper's."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'path')
        bare = max(ramp(wx, *BARE), ramp(wx, *BALLAST), ramp(wx, *CHOPPED))
        mix = [['brown', 1.0], ['olive', round(float(rnd.uniform(0.5, 1.0)) * (1 - bare), 2) + 0.01], ['umber', round(0.6 * bare, 2) + 0.01]]
        stops.append([x, mix])
    return stops


RELIEF = dict(Seed=1129, Far=56, Near=48, Lobe=90, Path=[16, 12], Tufts=60, TuftHeight=44, RimHeight=46, Stones=3, Puddles=0.6, Roots=6, BankStones=3, Prints=40,
              Calm=[dict(From=DITCH[0] - 300, To=FOOT + 200, Edges=0.6, Path=0.0), dict(From=BLOCK_X - 200, To=DITCH[0] - 300, Edges=0.2),
                    dict(From=TALA - 500, To=PIT[1] + 300, Edges=0.5, Path=0.0), dict(From=CAMP[0] + 400, To=END, Edges=0.2)])


def earth_paper(x0):
    """The earth's paper across a piece: umber, turning brown through the ditch's spoil and the embankment, so no seam shows a change."""
    return [[x, [['umber', round(1.0 - ramp(x0 + x, *BALLAST), 2) + 0.01], ['brown', round(ramp(x0 + x, *BALLAST), 2) + 0.01]]] for x in range(-160, W + 171, 160)]


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = k * W
        mid = x0 + W / 2
        steps = [x for x, _ in CUT if DITCH[0] <= x <= DITCH[1]]
        xs = sorted(set(list(range(0, W + 1, 100)) + [x - x0 for x in KNOTS if x0 < x < x0 + W] + [x - x0 + d for x in steps for d in (-1, 1) if x0 < x + d < x0 + W]))
        bare = BARE[1] <= mid <= BARE[2]
        piece = dict(Stem=f'TR{chr(65 + k)}', Word='EARTH', Id=f'the trocha ground {x0}', Note=f'L12, La Trocha: {stretch(mid)}.',
                     Line=[[x, round(line_y(x0 + x))] for x in xs], Paper='umber',
                     Tread={'Paper': 'moss', 'PaperStops': tread_paper(x0)}, Ground={'Roots': 2, 'Hints': ['conduit', 'seam', 'port', 'track']},
                     Path={'Paper': 'brown', 'PaperStops': path_paper(x0)}, **({'Grass': False} if bare else {}))
        if x0 <= DITCH[0] < x0 + W or x0 <= FOOT < x0 + W or x0 <= PIT[0] < x0 + W:
            piece['Bottom'] = 1200
        if BALLAST[0] < x0 + W + 170 and x0 - 160 < BALLAST[3]:
            piece['EarthStops'] = earth_paper(x0)
        pieces.append(piece)
    plan = PLANE.deepen(dict(X=0, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Relief=RELIEF, Pieces=pieces))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')


#--- Horses, as L9 and L10 lay them: each its own distance back on the plane.
BACKS = random.Random(12).sample(range(8, plane.FAR - 5), plane.FAR - 13)


def horses(id_, spec, startle, roam):
    out = []
    for k, (x, coat) in enumerate(spec):
        back = BACKS.pop()
        out.append(kit.creature(f'{id_} {k}', 'Animal', x, round(line_y(x) - back), coat + 'BODY', Back=back, Startle=startle + (k * 50 if startle > 0 else 0),
                                MinX=roam[0], MaxX=roam[1], FlipX=bool(k % 2)))
    return out


def trees(p, id_, spec):
    return [p.behind(f'{id_} {k}', x, tex, depth, flip) for k, (x, tex, depth, flip) in enumerate(spec)]


def standing(id_, x, tex, depth, back, sink=6, flip=False, **kw):
    """A thing standing on the plane `back` px behind his line, its foot seen on the ground."""
    w, h = kit.size(tex)
    return kit.still(id_, x, round(line_y(x + w / 2)) - back - h + sink, tex, Depth=depth, Passable=True, **({'FlipX': True} if flip else {}), **kw)


def street(id_, x0, x1, count, people, vehicles=(), **kw):
    """The column's men (the Street rigs of L13 and L14, mambises only), standing, seated, walking behind his line."""
    far = plane.FAR
    return kit.creature(id_, 'Street', x0, round(line_y(x0)), 'BP1076LINENTORSO', Scale=0.5, MinX=x0, MaxX=x1, Count=count,
                        Wardrobe=MAMBISES, Holds=[], Pavement=[far - 24, far - 4], Road=[30, far - 30],
                        Near=[far - 24, far - 4], Vehicles=list(vehicles), People=list(people), Flags=0.0, **kw)


#--- The stretches ------------------------------------------------------------------------------------------------------------------------

def monte(p):
    """The monte at night: dark trees behind, marabú, the column's men waiting and the vanguard at the first plant; the marabús
    across the path, which come up out of the ground as he nears them and which the machete cuts down."""
    out = trees(p, 'monte tree', ((200, 'BP141GUASIMA', 0.86, False), (700, 'Palm05', 0.92, True), (1150, 'BP090CEIBA', 0.8, False), (2000, 'BP888MAJAGUA', 0.86, True),
                                  (2500, 'Palm02', 0.9, False), (2900, 'BP091YAGRUMA', 0.84, False), (3700, 'BP144MANGO', 0.84, True), (4100, 'Palm06', 0.93, False)))
    for k, x in enumerate((900, 2300, 3900)):
        out.append(p.behind(f'monte marabu {k}', x, ('BP1612TANGLEB', 'BP1611TANGLE')[k % 2], 0.95, k % 2 == 1, Scale=0.7))
    seated = [dict(X=x, Back=b, Stays=True, FlipX=False) for x, b in ((520, 40), (760, 60), (980, 30))]
    out.append(street('the column waits', 400, 1300, 3, seated))
    #--- The vanguard at the walls: zapadores facing them, the práctico at the front.
    out.append(street('the vanguard', 1250, 1480, 0, [dict(X=1330, Back=30, Stays=True), dict(X=1420, Back=50, Stays=True)]))
    for k, (x, scale) in enumerate(MARABUS):
        out.append(kit.creature(f'the marabu {k + 1}', 'Thicket', x, round(line_y(x)) + 4, 'BP1763MARABUA', Rig='BP1763MARABU', Scale=scale,
                                Hits=MARABU_HITS, HurtSignal=f'thicket.marabu.{k + 1}.hurt', CutSignal=f'thicket.marabu.{k + 1}.cut'))
    return out


def grass():
    """Low grass over each GRASS stretch, its line following his: blades that part as he walks through and sway in the wind."""
    out = []
    for k, (x0, x1) in enumerate(GRASS):
        xs = list(range(x0, x1, 80)) + [x1]
        out.append({'kind': 'grass', 'Id': f'grass {k + 1}', 'TextureName': 'BP1680GRASSBLADES', 'Scale': 1, 'Intent': 'Grass',
                    'Line': [[x, round(line_y(x))] for x in xs], 'Far': 48, 'Near': 34, 'Density': 13, 'Height': [22, 40], 'Seed': 12 + k})
    return out


def edge(p):
    """The monte thinning to the strip: the last trees."""
    return trees(p, 'edge tree', ((4500, 'Palm04', 0.9, False), (4950, 'BP141GUASIMA', 0.86, True), (5400, 'Palm03', 0.93, False)))


def lantern(id_, fort, mark, sweep, phase, call):
    """The sentry's lantern in its fort: hung where the fort's picture has its lantern, sweeping its span slowly; it sees no one."""
    hx, hy = art.LANTERN_HANG
    x, y = fort['Position'][0] + mark[0], fort['Position'][1] + mark[1] + 4
    return kit.creature(id_, 'Lantern', x, y, 'BP1610LANTERN', MinX=sweep[0], MaxX=sweep[1], Pace=70, Phase=phase, CallSignal=call, Marks=[hx, hy])


#--- The heliograph's lamp calling down the line in long and short flashes (seconds lit, dark, lit, dark...), with no one to answer
#--- once the wire is cut.
BLINK = [0.5, 0.35, 0.5, 0.35, 1.2, 1.6]


def strip(p):
    """The cleared strip between two forts: the blockhouse and its lantern, the Fuerte Central's stockade and barracks, the octagonal
    blockhouse at its corner and its lantern; felled trunks and stumps lying on it; the heliograph tower far behind."""
    far = plane.FAR
    out = [p.behind('the heliograph tower', 12100, 'BP1609HELIOTOWER', 0.78, Glow=60, GlowAt=list(art.TOWER_LAMP), GlowColor='#FFE6AA', Blink=BLINK)]
    out += [p.behind(f'barracks {k}', x, 'BP1607BARRACKS', d, flip) for k, (x, d, flip) in enumerate(((10650, 0.96, False), (11350, 0.95, True)))]
    pw = 790
    x, k = 10350, 0
    while x < 11400:
        out.append(p.behind(f'stockade {k}', x, 'BP1608PALISADE', 0.99))
        x += pw / 0.99
        k += 1
    block = standing('the blockhouse', BLOCK_X - art.BLOCKHOUSE[0] // 2, 'BP1605BLOCKHOUSE', 0.998, far - 12)
    octagon = standing('the octagonal blockhouse', OCT_X - art.OCTAGON[0] // 2, 'BP1606OCTAGON', 0.997, far - 8)
    out += [block, octagon]
    out.append(lantern('the blockhouse lantern', block, art.BLOCK_LANTERN, SWEEP_A, 0.3, 'trocha.call.a'))
    out.append(lantern('the octagon lantern', octagon, art.OCT_LANTERN, SWEEP_B, 1.2, 'trocha.call.b'))
    #--- How far each picture's foot reaches under his line: the trunk's underside and the stumps' roots a little in front of it.
    for k, (x, kind) in enumerate(LYING):
        tex, sink = ('BP1613FELLED', 32) if kind == 'F' else (('BP1623STUMP', 'BP1624STUMPB')[k % 4 // 2], 12)
        out.append(p.on_line(f'strip lying {k}', x - kit.size(tex)[0] // 2, tex, sink=sink, Passable=True))
    return out


def pole_top(x):
    """Where a pole's picture stands: its foot POLE_BACK behind his line at x."""
    fx, fy = beats.POLE_FOOT
    return x - fx, round(line_y(x)) - beats.POLE_BACK - fy


def tie(x):
    """Where a pole's near wire is tied, on its near insulator's groove."""
    px, py = pole_top(x)
    return px + beats.INS_NEAR[0], py + beats.INS_NEAR[1] + beats.TIE_DY


def telegraph(p):
    """The military telegraph from the blockhouse to the Fuerte Central: poles standing on the plane, a little behind his line, their
    crossarms going into the depth so the near end is over his line; the wire's spans pole to pole. By CUT_POLE a felled trunk lies across
    a chest-high stump, its east end on the ground by the pole: his weight past the stump tips that end up onto the crossarm, where it
    catches; he climbs it and the machete cuts the wire, and the two spans either side fall. Stills on his line (not depth props), since
    the spans break and the fallen wire shows."""
    out = []
    for k, x in enumerate(POLES):
        out.append(kit.still(f'telegraph pole {k}', *pole_top(x), 'BP1625TELEPOLE', Passable=True))
    for k, (a, b) in enumerate(zip(POLES, POLES[1:])):
        tx, ty = tie(a)
        cut = CUT_POLE in (a, b)
        out.append(kit.still(f'telegraph span {k}', tx - beats.WIRE_NEAR[0], ty - beats.WIRE_NEAR[1], 'BP1626TELEWIRE', Passable=True,
                             **({'BreaksOn': 'trocha.wire.cut', 'BreaksInto': 'Vanish'} if cut else {})))
    #--- The fallen wire: the west span hanging from the pole west of the cut, the east span from the pole east of it.
    for k, (x, tex, s) in enumerate(((CUT_POLE - beats.SPAN, 'BP1627WIREFALLENW', 1), (CUT_POLE + beats.SPAN, 'BP1628WIREFALLENE', -1))):
        tx, ty = tie(x)
        fx, fy = beats.FALLEN_TIE[s]
        out.append(kit.still(f'the fallen wire {k}', tx - fx, ty - fy, tex, Passable=True, HiddenUntil='trocha.wire.cut',
                             Arrives=dict(Stretch=[1, 0.14], About=[4 if s > 0 else 705, 8], Seconds=0.55, Way='Falls')))
    #--- The seesaw: resting east end down; Catch is the tilt at which its east end lies on the crossarm, and there it stays.
    sw, sh = beats.SEESAW
    tilt = round(float(np.degrees(np.arcsin(PIVOT_UP / (beats.SEESAW_PIN[0] - beats.SEESAW_ENDS[0])))), 1)
    out.append({'kind': 'trough', 'Id': 'the seesaw trunk', 'Pivot': [PIVOT_X, round(line_y(PIVOT_X)) - PIVOT_UP], 'Pin': list(beats.SEESAW_PIN),
                'Rim': beats.SEESAW_RIM, 'FarRim': beats.SEESAW_RIM, 'Bed': beats.SEESAW_RIM + 4, 'Belly': beats.SEESAW_PIN[1], 'Ends': list(beats.SEESAW_ENDS),
                'Angle': tilt, 'MaxTilt': tilt, 'Catch': -tilt, 'CatchSignal': 'trocha.seesaw.caught', 'Lean': SEESAW_LEAN, 'Mass': SEESAW_MASS,
                'TextureName': 'BP1629SEESAWLOG', 'StandTexture': 'BP1684SEESAWSTUMP', 'StandPin': list(beats.STUMP_PIN), 'Scale': 1, 'Intent': 'Trough'})
    return out


#--- The seesaw's own weight toward its east end (kg at the end), and its mass: it rests east end down until he is well past the stump.
SEESAW_LEAN, SEESAW_MASS = 15, 120
#--- Where the machete reaches the wire: over the crossarm's near end, above any jump from the ground or the stump.
WIRE_REACH = (CUT_POLE - 150, G - 560, 160, 150)


def rails(p):
    """The military railway behind the plane: straight tiles out from behind the stockade, then the curve north into the monte; all at
    one height so their rails meet, lifted from the lowest any tile's foot needs until the bank's foot meets the far ground."""
    #--- The curve where it has stood; the straight stretches back from it W / depth apart, so they meet rather than overlap.
    curve = RAILS_FROM + RAIL_TILES * art.RAIL_STRAIGHT[0]
    tiles = [(round(curve - (RAIL_TILES - k) * art.RAIL_STRAIGHT[0] / RAIL_DEPTH), 'BP1615RAILWAY') for k in range(RAIL_TILES)]
    tiles.append((curve, 'BP1616RAILCURVE'))
    #--- Its land goes on east with no track and sinks into the plane past the embankment (2026-12-09, Fabio); W / depth apart, so they meet.
    x = tiles[-1][0] + art.RAIL_CURVE[0] / RAIL_DEPTH
    for k in range(FIELD_TILES + 1):
        tiles.append((round(x) - 2, 'BP1621RAILFIELDEND' if k == FIELD_TILES else 'BP1620RAILFIELD'))
        x += art.RAIL_FIELD[0] / RAIL_DEPTH
    y = max(p.behind('', x, tex, RAIL_DEPTH)['Position'][1] for x, tex in tiles[:RAIL_TILES + 1]) - RAIL_LIFT
    return [kit.still(f'the railway {k}', x, y, tex, Depth=RAIL_DEPTH, Passable=True) for k, (x, tex) in enumerate(tiles)]


def railway(p):
    """The zanja and the railway: the railway behind, the trunk for the ditch, the walls a body is stopped by, the stone trinchera past
    the embankment. The embankment stands higher over the near ground than any jump reaches; from the ditch floor more so; from the trunk lying in
    the ditch, within a jump."""
    out = [standing('the trinchera', FOOT + 180, 'BP1619TRINCHERA', 0.996, plane.FAR - 14)] + rails(p)
    out += trees(p, 'rail palm', ((12700, 'Palm05', 0.9, False), (14700, 'Palm02', 0.92, True)))
    lw, lh = art.LOG
    bx, by, bw, bh = art.LOG_BOX
    #--- Its sawn end turns as it rolls, and its bark with it: the Skin laid on its body as a mesh (2026-12-09, Fabio: "it doesn't spin",
    #--- "the surface of the stem stays still"). The box is its middle, so it lies across the middle of the plane's depth.
    (cx, cy), reach = art.LOG_END, art.LOG_REACH
    out.append(dict(kind='pushable', Id='the trunk for the ditch', Position=[LOG_X - bx, G - lh + (lh - by - bh)], TextureName='BP1617LOG', Scale=1, Intent='Pushable',
                    Weight=1.2, Box=[bx, by, bw, bh], Wheel='BP1618LOGEND', WheelAt=list(art.LOG_END), Skin='BP1622LOGBARK',
                    SkinAxis=[cx, cy, art.LOG_R, cx, cy - reach, art.LOG_RF]))
    out.append(kit.still('the ditch going away', *art.DITCH_FAR_AT, 'BP1614DITCHFAR', Passable=True))
    out += [kit.still('the ditch near wall', DITCH[0] - 40, G, CLEAR, Box=[0, 0, 40, DEPTH]),
            kit.still('the ditch far wall', DITCH[1], TOP, CLEAR, Box=[0, 0, 40, DEPTH + BANK])]
    return out


def beyond(p):
    """Past the line: the column's men crossing behind him; trees on the far side as the grey dawn comes."""
    out = trees(p, 'beyond tree', ((15100, 'Palm06', 0.92, False), (15700, 'BP141GUASIMA', 0.86, True), (16500, 'Palm03', 0.9, False), (17100, 'Palm04', 0.93, True),
                                   (19100, 'BP144MANGO', 0.84, False), (19750, 'Palm02', 0.9, True)))
    #--- Standing, not walking about: a walker would wander on east among the horses held at the tala and be drawn over a saddle.
    out.append(street('the column crosses', 14900, 15900, 0, [dict(X=15700, Back=34, Stays=True), dict(X=15840, Back=52, Stays=True, FlipX=True)]))
    out += horses('column horses', [(15000, BAY), (15250, WHITE), (15450, BLACK)], 220, (14900, 15500))
    return out


#--- The tala: the drag crowns (left x, which way the zapadores haul it), how far and how fast; the zapadores (x, back, which crown),
#--- who go on east at a jog once the crowns are aside, gone once out of sight; the riders held west of it (x, back, horse, rig), clear
#--- of where the zapadores end; the golden horse west of them all, a man at its head. Nobody is drawn over a horse: the zapadores go
#--- first, and the riders only once they are out of sight; then the horse, led slower than the riders ride, who are gone for good.
CROWN_BACK = 30
CROWNS = [(TALA - 360, -1), (TALA + 40, 1)]
DRAG_RUN, DRAG_LIFT, DRAG_PACE = 260, 30, 45
SAPPERS = [(17250, 14, 0), (17350, 18, 0), (17455, 12, 1), (17550, 16, 1)]
SAPPERS_ON = 260
HELD = [(16560, 62, 0, 0), (16760, 58, 1, 1), (16960, 64, 2, 2)]
RELEASE_ROLL = 70
#--- Where the wall he stops at stands west of the trunk's middle: past its chopped end's disc.
WALL_OFF = 240
#--- When the zapadores come forward after the cut, when they haul, when the way is open, when the horse is led up.
SAPPERS_AFTER, DRAG_AFTER, ON_AFTER, OPEN_AFTER, HORSE_AFTER = 2.5, 6.0, 12.5, 18.0, 22.0


def tala(p):
    """The tala across the way: the heap of felled trees behind his line, their limbs reaching over the near half; the biggest trunk across
    his line, pinned by crossed limbs lashed with bejuco, and a wall no jump goes over. The machete cuts the lashing: the limbs split
    away, the trunk rolls east down the slope into the hollow, the wall goes; the zapadores come up and drag two crowns aside; the held
    riders file through east, and the golden horse is led up to him."""
    far = plane.FAR
    bx, by, bw, bh = beats.BIG_BOX
    out = [standing('the tala', TALA - beats.HEAP_TRUNK_X, 'BP1685ABATIS', 0.996, far - 6, sink=14)]
    #--- The branch tips over the near half, either side of the trunk.
    nw, nh = beats.NEAR_TIPS
    out += [kit.still('the tala near west', TALA - bw // 2 - nw, round(line_y(TALA - 300)) + 26 - nh, 'BP1686ABATISNEAR', Passable=True),
            kit.still('the tala near east', TALA + bw // 2, round(line_y(TALA + 200)) + 26 - round(nh * 0.75), 'BP1687ABATISNEARB', Passable=True, Scale=0.75)]
    for k, (x, way) in enumerate(CROWNS):
        dw, dh = beats.DRAG
        y = round(line_y(x + dw / 2)) - CROWN_BACK - dh + 10
        out.append({'kind': 'moving', 'Id': f'the drag crown {k}', 'Position': [x, y], 'Speed': [way * DRAG_PACE, -DRAG_PACE * DRAG_LIFT / DRAG_RUN],
                    'DisplacementTo': [x + way * DRAG_RUN, y - DRAG_LIFT], 'ActiveForMotion': False, 'StartsOn': 'abatis.drag', 'Once': True, 'Passable': True,
                    'TextureName': ('BP1692DRAGCROWN', 'BP1693DRAGCROWNB')[k], 'Scale': 1, 'Intent': 'Moving'})
    pw, ph = beats.PIN_LIMBS
    out.append(kit.still('the pinning limbs', TALA - beats.PIN_TRUNK_X, round(line_y(TALA)) + 8 - ph, 'BP1691PINLIMBS', Passable=True,
                         BreaksOn='abatis.cut', BreaksInto='Leaves'))
    #--- Held by the limbs on the slope; let go, it starts off at RELEASE_ROLL (the slope keeps it going, too gentle to start it).
    (cx, cy), (fx, fy) = beats.BIG_END, beats.BIG_FAR
    out.append(dict(kind='pushable', Id='the tala trunk', Position=[TALA - bx - bw // 2, round(line_y(TALA)) - by - bh], TextureName='BP1688BIGLOG', Scale=1,
                    Intent='Pushable', Weight=2.5, Round=True, Rolls=RELEASE_ROLL, Hangs=True, FallsOn='abatis.cut', Box=[bx, by, bw, bh], Wheel='BP1689BIGLOGEND',
                    WheelAt=list(beats.BIG_END), Skin='BP1690BIGLOGBARK', SkinAxis=[cx, cy, beats.BIG_R, fx, fy, beats.BIG_RF], SkinRound=beats.BIG_ROUND))
    #--- West of the trunk's chopped end (its near end, in front of his line), so he stands beside it, never in it.
    out.append(kit.still('the tala wall', TALA - WALL_OFF, TALA_RISE - 1600, CLEAR, Box=[0, 0, 40, 1600], BreaksOn='abatis.cut', BreaksInto='Vanish'))
    #--- Drawn as ground (Tread), so the riders going down into the hollow pass in front of it, and under the treads listed after it.
    out.append(kit.still('the hollow going away', *beats.PIT_FAR_AT, 'BP1694PITFAR', Tread=True))
    #--- The column held at the tala: zapadores who come up and haul, riders who wait until the way is open.
    sappers = []
    for x, back, crown in SAPPERS:
        cxw, way = CROWNS[crown]
        grip = cxw + (beats.DRAG[0] - 20 if way > 0 else 20) + (back - 14) * 3
        sappers.append(dict(X=x, Back=back, Stays=True, Walks=[dict(On='abatis.zapadores', X=grip, Pace=0), dict(On='abatis.drag', X=grip + way * DRAG_RUN,
                                                                                                                       Pace=DRAG_PACE),
                                                                   dict(On='abatis.onward', X=END + 2000, Pace=SAPPERS_ON)]))
    #--- On the horse's near side at its head, so the rein runs short and nobody is drawn over its saddle.
    leader = dict(X=HORSE_WAITS + 150, Back=-22, Stays=True, Leads='maceo rides on')
    riders = [dict(Kind=RIDER, Horse=(BLACK, WHITE, BLACK)[h], X=x, Back=back, Way=1, Rig=MAMBISES[r], WaitsUntil='abatis.open') for x, back, h, r in HELD]
    #--- Wide, so the riders go on far east before they come round again out of sight.
    out.append(street('the column at the tala', 16300, 23800, 0, sappers + [leader], riders))
    out.append(kit.creature('maceo rides on', 'Mount', HORSE_WAITS, round(line_y(HORSE_WAITS)), GOLD + 'BODY', Mount=GOLD, Rider=MACEO + 'RIDE',
                            MountFrom=MOUNT_FROM, MountTo=MOUNT_TO, ComesOn='abatis.horse', ComesFrom=HORSE_WAITS))
    return out


def sabana(p):
    """The savanna at dawn: royal palms standing apart, a guásima, the grass."""
    out = trees(p, 'sabana tree', ((20300, 'Palm04', 0.9, False), (21000, 'Palm05', 0.93, True), (21700, 'BP141GUASIMA', 0.85, False), (22400, 'Palm06', 0.92, False),
                                   (23100, 'Palm03', 0.9, True), (23800, 'BP144MANGO', 0.84, False), (24300, 'Palm04', 0.93, True)))
    for k, x in enumerate((20700, 22100, 23500)):
        out.append(p.on_line(f'sabana flowers {k}', x, ('BP075FLOWERBUSH', 'BP054FLOWERS')[k % 2], Passable=True))
    return out


FIRES = [((24850, 50), [(24730, 66), (25050, 60), (24910, 88)]), ((25950, 52), [(25830, 70), (26120, 62), (26000, 90)])]


def camp(p):
    """Lázaro López at dawn: Gómez's camp, its fires and the men at them, the horses; Gómez comes out to Maceo."""
    out = trees(p, 'camp tree', ((24600, 'BP090CEIBA', 0.8, False), (25400, 'Palm05', 0.92, True), (26600, 'BP144MANGO', 0.84, False), (27000, 'Palm02', 0.9, True)))
    seated = []
    for k, ((fx, fback), seats) in enumerate(FIRES):
        fw, fh = kit.size('BP1302FOGON')
        out.append(standing(f'camp fogon {k}', fx, 'BP1302FOGON', 0.998, fback, sink=2, Flame=26, FlameAt=[60, 74], Glow=120, GlowAt=[60, 74], GlowColor='#FFB060'))
        for j, (x, back) in enumerate(seats):
            out.append(standing(f'camp cajon {k} {j}', x - 28, kit.CAJONES[(k + j) % 2], 0.9985, back, sink=0))
            seated.append(dict(X=x, Back=back + 2, Sits=40, Stays=True, FlipX=x > fx + fw / 2))
    out.append(street("gomez's camp", 24500, 26500, 2, seated))
    out += [p.behind('camp rancho', 26400, 'BP339RANCHO', 0.97), standing('camp rifles', 25300, 'BP1301RIFLES', 0.997, 60, sink=2)]
    out += horses('camp horses', [(26700, BAY), (26850, WHITE), (27000, BLACK)], 220, (26500, 27150))
    out.append(kit.creature('maceo rides west', 'Mount', CAMP_HORSE, round(line_y(CAMP_HORSE)), BAY + 'BODY', Mount=BAY, Rider=MACEO + 'RIDE',
                            MountFrom=CAMP_HORSE - 120, MountTo=END, ComesOn='trocha.ends', ComesFrom=CAMP_HORSE))
    out.append(kit.creature('gomez at lazaro lopez', 'Leader', GOMEZ_X, round(line_y(GOMEZ_X)), GOMEZ, FlipX=True, EmbracesOn='trocha.embrace',
                            EmbraceSeconds=EMBRACE_SECONDS))
    return out


#--- What is said, where (the chapter is told; no diary covers it).
CAPTIONS = [
    (420, 'trocha.night', '29 de noviembre. La columna invasora llega a la trocha.', 'Narration'),
    (MARABUS[0][0] - 330, 'trocha.vanguard', 'La vanguardia abre camino al machete.', 'Narration'),
    (EDGE[0] + 500, 'trocha.line', 'La trocha de Júcaro a Morón: de mar a mar, fuertes, zanja y ferrocarril.', 'Narration'),
    (STRIP[0] + 60, 'trocha.strip', 'Entre fuerte y fuerte, la faja desmontada. Las linternas de los centinelas barren la noche.', 'Narration'),
    (POLES[2] - 200, 'trocha.telegraph', 'El telégrafo de la trocha lleva el aviso de fuerte en fuerte.', 'Narration'),
    (DITCH[0] - 520, 'trocha.zanja', 'La zanja, y la vía del ferrocarril militar a lo largo de la trocha.', 'Narration'),
    (FOOT + 80, 'trocha.crossed', 'Los zapadores echan troncos en la zanja. La columna cruza la trocha.', 'Narration'),
    (DAWN_FROM + 200, 'trocha.dawn', 'Amanece del otro lado de la trocha.', 'Narration'),
    (TALA - 900, 'trocha.tala', 'Una tala cierra el camino: árboles derribados, las ramas aguzadas.', None),
    (CAMP[0] + 100, 'trocha.camp', 'Lázaro López, 30 de noviembre: el campamento del General en Jefe.', 'Narration'),
]


def signals():
    triggers, reactions = [], []
    for x, signal, line, voice in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=4.5, **({'Voice': voice} if voice else {})))
    #--- The machete at the marabús: each blow, and the last.
    for k in range(1, len(MARABUS) + 1):
        name = f'marabu.{k}'
        reactions += [dict(On=f'thicket.{name}.hurt', Cue='smw_thud', Shake=0.12), dict(On=f'thicket.{name}.cut', Cue='smw_thud', Shake=0.3, Remember=True)]
    #--- The sentries' calls down the line, once each, as their sweeps turn.
    reactions += [dict(On='trocha.call.a', Once=True, Text='¡Centinela, alerta!', TextSeconds=2.4, Voice='Narration'),
                  dict(On='trocha.call.b', Once=True, Text='¡Alerta está!', TextSeconds=2.4, Voice='Narration')]
    #--- The wire: only from the trunk caught on the crossarm. Past the Fuerte Central the call goes down the line, and no one answers.
    x, y, w, h = WIRE_REACH
    triggers += [dict(OnUse='trocha.wire.cut', RequiresItem='machete', Once=True, After='trocha.seesaw.caught', Position=[x, y], Size=[w, h]),
                 dict(Position=[OCT_X + 900, -2000], Size=[120, 3200], OnEnter='trocha.unanswered', After='trocha.wire.cut', Once=True)]
    reactions += [dict(On='trocha.wire.cut', Cue='smw_thud', Shake=0.15, Remember=True),
                  dict(On='trocha.wire.cut', Delay=0.8, Text='El alambre cae. La torre sigue llamando, y nadie contesta.', TextSeconds=4.5, Voice='Narration'),
                  dict(On='trocha.unanswered', Text='¡Centinela, alerta!', TextSeconds=2.4, Voice='Narration'),
                  dict(On='trocha.unanswered', Delay=3.2, Text='Nadie contesta.', TextSeconds=2.6, Voice='Narration')]
    #--- The tala: the lashing cut, the zapadores up, the crowns hauled aside, the way open.
    triggers.append(dict(OnUse='abatis.cut', RequiresItem='machete', Once=True, Position=[TALA - WALL_OFF - 120, TALA_RISE - 230], Size=[200, 230]))
    reactions += [dict(On='abatis.cut', Cue='smw_thud', Shake=0.35, Remember=True),
                  dict(On='abatis.cut', Delay=0.6, Text='Las ramas ceden: el tronco rueda cuesta abajo.', TextSeconds=4.0, Voice='Narration'),
                  dict(On='abatis.cut', Delay=SAPPERS_AFTER, Publish='abatis.zapadores'),
                  dict(On='abatis.cut', Delay=DRAG_AFTER, Publish='abatis.drag'),
                  dict(On='abatis.drag', Text='Los zapadores apartan la tala.', TextSeconds=4.0, Voice='Narration'),
                  dict(On='abatis.cut', Delay=ON_AFTER, Publish='abatis.onward', Remember=True),
                  dict(On='abatis.cut', Delay=OPEN_AFTER, Publish='abatis.open', Remember=True),
                  dict(On='abatis.open', Text='Pasan los caballos, sin una baja.', TextSeconds=4.5, Voice='Narration'),
                  dict(On='abatis.cut', Delay=HORSE_AFTER, Publish='abatis.horse', Remember=True)]
    #--- Gómez: he comes up, they embrace; mounting the bay at the camp's east end ends the chapter.
    at = GOMEZ_X - EMBRACE_GAP
    triggers += [dict(Position=[at - 6, -2000], Size=[12, 3200], OnEnter='trocha.embrace', Once=True),
                 dict(Position=[CAMP_HORSE - 120, round(line_y(CAMP_HORSE)) - 200], Size=[240, 200], OnUse='trocha.ends', Verb='mount', Once=True)]
    reactions += [dict(On='trocha.embrace', Embrace=EMBRACE_SECONDS, EmbraceX=at, EmbraceSide=1),
                  dict(On='trocha.embrace', Delay=0.6, Text='Maceo y Gómez se abrazan.', TextSeconds=4.0, Voice='Narration'),
                  dict(On='trocha.ends', Delay=0.8, Text='Desde aquí, la invasión sigue hacia el occidente.', TextSeconds=4.5, Voice='Narration'),
                  dict(On='trocha.ends', Delay=4.0, Fade=2.0, FadeHold=2.0), dict(On='trocha.ends', Delay=6.5, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    def layer(rate, name, fade, n=4, **span):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **span)
    return plane.lifted([layer(0.12, 'Layer0', 0.08), layer(0.12, 'LayerDawn', 0.12, Shown=[DAWN_FROM, 1000000, 2400]), layer(0.38, 'Layer1', 0.10),
                         layer(0.6, 'Layer2', 0.04), kit.far_grass()])


def main():
    write_plan()
    triggers, reactions = signals()
    night = (-4000, DAWN_FROM + 1200)
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='La Trocha',
        Chapter=dict(Place='La Trocha de Júcaro a Morón', Date='noviembre de 1895', Epigraph='La libertad no se mendiga: se conquista con el filo del machete.',
                     SignatureInk='rojo', Player=MACEO, Carries=['revolver', 'machete'], CardSeconds=4.4, CombatEnabled=True, Next='L13'),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (2200, 4000, 5400, 7900, 8500, 10200, 12900, FOOT + 300, 15800, 17200, 19800, 22000, 24200)],
        DeathY=1470, BottomY=1100, Deeps=[[DITCH[0] - 200, DITCH[1] + 60]], TopY=-900, Framing=640, Haze='#E2E2DA',
        CueName='Super_Metroid_Maridia_Sandy_Desert', Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Moods=[[night[0], night[1], 1400] + seam.NIGHT_MOOD[1:]], Hazes=[dict(seam.haze(*night), Fall=1400)],
        Reveals=[dict(From=EDGE[0] + 300, To=STRIP[0] + 400, Zoom=0.75, Above=860), dict(From=PIVOT_X - 450, To=CUT_POLE + 150, Zoom=0.8, Reach=500),
                 #--- Drawn back over the hollow (too shallow for a drop reveal), so the trunk lying in it is seen whole, its near end
                 #--- and all, not cut by the frame's foot.
                 dict(From=PIT[0] - 600, To=PIT[1] + 300, Zoom=0.72, Above=890)],
    )
    treads = kit.ground(level, [PLAN], 790)
    p = kit.Place(level)
    level['WorldObjects'] += monte(p) + edge(p) + strip(p) + telegraph(p) + railway(p) + beyond(p) + tala(p) + sabana(p) + camp(p) + grass()
    level['WorldObjects'] += treads
    kit.write(level, 'L12')
    names = sorted({o['TextureName'] for o in level['WorldObjects'] if o['TextureName'][:6] in {f'BP{n}' for n in range(N, N + 3 * PIECES)}})
    print('  ground:', ' '.join(n for n in names if not n.endswith(('FAR', 'NEAR'))))


main()
