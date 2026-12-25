"""Builds L8, Camino de La Mejorana (Fabio, 2026-11-24): played as Maceo, the morning of 5 May 1895, from his camp in the coffee country
behind Santiago to La Mejorana, where Martí and Gómez wait. Writes PMGuanabo2x4/Content/Levels/L8.json whole and the ground's plan
art/ballpen/plans/L9_mejorana.json.

West to east, in the game's x:
- 0-2600 Maceo's camp at first light: the golden horse saddled, the escort's horses picketed, the rancho, the fire.
- 2600-6400 the camino real across the potreros: horses in groups and alone, royal palms, a ceiba, mangos.
- 6400-8000 the arroyo, forded.
- 8000-11400 up through the monte's edge, more horses.
- 11400-12800 the vega: rows of tobacco in flower before the casa de tabaco, the camera drawn back to look up at it.
- 12800-16000 the casa de tabaco: in through its great doorway (a threshold, no door), 3000 straight along the barn under the tiers of
  hanging leaves, out at the east gable.
- 16000-17400 the colgadizo, the guano carried on east over open sides: a cajón hung from its beam swings as he comes and falls.
- 17400-20400 up through the cafetal under its plátanos and mangos.
- 20400-24000 down toward La Mejorana; he mounts his golden horse past the gate under Martí's line of the day, the end.
Art: tools/ballpen/tabaco.py (BP946-BP958), the horses in tools/ballpen/animals.py (BP942-BP945), backdrop_l8.py (0015) with 0001's
rows of trees borrowed by name; the player is SS005MACEO (tools/sprites/maceo.py). Run:
    py tools/levels/l8.py
    py tools/ballpen/build.py <the BP959-BP1003 ground pieces> --register
"""
import json
import os
import random
import sys

import numpy as np

import kit
import plane

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import tabaco as art

AT, PIECES, W = 0, 15, 1600
END = AT + PIECES * W
N = 959
PLAN = kit.plan('L9_mejorana')
FOLDER = '0015'
G = art.GROUND
MACEO = 'SS005MACEO'
#--- The way through the house: in at the west gable's face, out past the east gable's.
IN = 'tabaco.in'
DOOR = kit.Threshold('the tabaco doorway', art.WALL_W, art.THICK, seconds=1.4, band='BP947TABACOWALLCUT', band_top=art.BAND_TOP, face='BP948TABACOWALLFACE',
                     near=art.NEAR, anchor=art.BAND_REST)
HOUSE = (art.WALL_W, art.EAST_X)
#--- The colgadizo: the barn's nave floor running on under it and turning to the road's earth across its last stretch, no straight seam.
ANNEX = art.ANNEX
FLOOR_ENDS = (ANNEX[1] - 500, ANNEX[1] + 100)
#--- Coming up through the vega the camera draws back to look up at the house, as at the church and the casa de calderas.
LOOK = (11300, 12500)
#--- His golden horse waits saddled past the gate; he mounts it there and the chapter ends as he rides in to La Mejorana (2026-12-14).
GATE_GOLD = 22520

#--- The walk line through these points (x, y), eased by a monotone cubic; flat from the vega through the house.
CONTROL = [(0, 690), (1200, 690), (2000, 664), (2800, 630), (3600, 652), (4400, 690), (5200, 702), (6000, 684), (6480, 690), (6760, 764), (7420, 766),
           (7700, 690), (8000, 688), (8800, 650), (9600, 612), (10400, 630), (11000, 676), (11400, G), (17600, G), (18200, 650), (18800, 566),
           (19300, 506), (19600, 476), (20400, 500), (21200, 582), (22000, 642), (22800, 680), (END, 690)]
FORD = (6480, 7700)
WATER_Y = 700

STRETCHES = [(0, "Maceo's camp"), (2600, 'the potreros'), (6400, 'the arroyo'), (8000, "the monte's edge"), (11400, 'the vega'), (12800, 'the casa de tabaco'),
             (16000, 'the colgadizo'), (17400, 'the cafetal'), (20400, 'down toward La Mejorana')]


def _pchip():
    xs = np.array([p[0] for p in CONTROL], float)
    ys = np.array([p[1] for p in CONTROL], float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = d[0], d[-1]
    return xs, ys, h, m


XS, YS, H, M = _pchip()


def line_y(x):
    i = int(np.clip(np.searchsorted(XS, x, side='right') - 1, 0, len(XS) - 2))
    t = (x - XS[i]) / H[i]
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return float(h00 * YS[i] + h10 * H[i] * M[i] + h01 * YS[i + 1] + h11 * H[i] * M[i + 1])


def stretch(x):
    return [name for x0, name in STRETCHES if x0 <= x][-1]


def the_plane():
    """Deep everywhere; deeper again round the house and its colgadizo, whose gable's foot runs from 157 over his line to 153 under it at the plane's
    slant; across the ford narrowed to the old strip."""
    far, near = plane.FAR, plane.NEAR
    sf, sn = plane.STRIP
    a, b = FORD
    return plane.Plane([(0, far, near), (a - 60, far, near), (a + 60, sf, sn), (b - 60, sf, sn), (b + 60, far, near), (11600, far, near),
                        (12200, 170, 165), (art.ANNEX[1] - 300, 170, 165), (art.ANNEX[1] + 400, far, near), (END, far, near)])


def bottom(x0):
    """A piece drawn deeper than 790 where its line and the plane's near half under it come within 60 of that, or over the ford."""
    pl = the_plane()
    low = max(line_y(x) + pl.near(x) for x in range(x0, x0 + W + 1, 50))
    if x0 < FORD[1] and x0 + W > FORD[0]:
        low = max(low, 900)
    return int(np.ceil((low + 60) / 10) * 10) if low + 60 > 790 else 0


PLANE = the_plane()


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = AT + k * W
        mid = x0 + W / 2
        inside = HOUSE[0] <= mid <= ANNEX[1]
        tread = {'Paper': 'nave'} if inside else {'Paper': 'ocre'}
        if x0 < FLOOR_ENDS[1] and x0 + W > FLOOR_ENDS[0]:
            tread.update(PaperTo='ocre', PaperAcross=[FLOOR_ENDS[0] - x0, FLOOR_ENDS[1] - x0])
        ford = FORD[0] - 100 <= mid <= FORD[1] + 100 or (x0 < FORD[1] and x0 + W > FORD[0])
        pieces.append(dict(Stem=f'MJ{chr(65 + k)}', Word='EARTH', Id=f'the mejorana ground {k}', Note=f'L9, Camino de La Mejorana: {stretch(mid)}.',
                           Line=[[x, round(line_y(x0 + x))] for x in range(0, W + 1, 100)], Paper='umber',
                           Tread=tread, Ground={'Roots': 1 if inside else 2, 'Hints': ['conduit', 'seam', 'port', 'track']},
                           **({'Grass': False} if inside or ford else {}), **({'Bottom': bottom(x0)} if bottom(x0) else {})))
    plan = the_plane().deepen(dict(X=AT, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Pieces=pieces))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    steep = max(abs(line_y(x + 20) - line_y(x)) / 20 for x in range(0, END - 20, 20))
    print(f'  steepest pitch {steep:.2f}')


#--- Horses ------------------------------------------------------------------------------------------------------------------------------
BAY, BLACK, WHITE, GOLD = 'BP942HORSEBODY', 'BP943HORSEBBODY', 'BP944HORSEWBODY', 'BP945HORSEGBODY'
#--- Every horse stands on the plane he walks (Fabio, 2026-11-24: none floating behind it), each its own distance back from his line, no two
#--- the same, so the nearer is always drawn over the further and none flickers where they cross.
BACKS = random.Random(9).sample(range(8, plane.FAR - 5), plane.FAR - 13)


def horses(p, id_, spec, startle, roam):
    """Horses on the plane (the Animal rig, jointed): grazing, ambling, looking up, off at a run when he comes within startle (below zero
    they only look up: picketed, or too far off to care). spec is (x, coat) a horse."""
    out = []
    for k, (x, coat) in enumerate(spec):
        back = BACKS.pop()
        out.append(kit.creature(f'{id_} {k}', 'Animal', x, round(p.ground(x) - back), coat, Back=back,
                                Startle=startle + (k * 50 if startle > 0 else 0), MinX=roam[0], MaxX=roam[1], FlipX=bool(k % 2)))
    return out


#--- The stretches ------------------------------------------------------------------------------------------------------------------------

def camp(p):
    """First light in Maceo's camp: his golden horse saddled by the rancho, the escort's horses picketed, the fire still smoking, palms."""
    out = [p.on_line('camp rancho', 980, 'BP463OLDSHELTER', sink=6, Passable=True), p.on_line('camp fire', 1560, 'BP464FIREPIT', Passable=True),
           p.on_line('camp leaf bed', 1700, 'BP466LEAFBED', Passable=True), p.on_line('camp yaguas', 2250, 'BP465YAGUAS', sink=4, Passable=True)]
    for k, (x, tex, depth, flip) in enumerate(((150, 'Palm05', 0.92, False), (820, 'Palm02', 0.9, True), (1900, 'Palm04', 0.93, False),
                                                (2500, 'Palm06', 0.9, True))):
        out.append(p.behind(f'camp palm {k}', x, tex, depth, flip))
    out += [p.behind('camp mango', 1250, 'BP144MANGO', 0.82, True), p.front('camp front fern', 1300, 'BP068TREEFERN', 1.3, 1.1, 640)]
    out += horses(p, 'the golden horse', [(620, GOLD)], -1, (560, 720))
    out += horses(p, 'the escort horses', [(1880, BAY), (2060, BLACK), (2240, WHITE)], -1, (1800, 2360))
    return out


def potreros(p):
    """The camino real across the potreros: a herd grazing on the near grass that runs as he comes, another far off, a white horse alone
    under the ceiba; royal palms, mangos."""
    out = []
    for k, (x, tex, depth, flip) in enumerate(((2800, 'Palm03', 0.9, False), (3500, 'Palm06', 0.93, True), (4750, 'Palm02', 0.9, False),
                                                (5600, 'Palm05', 0.92, True), (6200, 'Palm04', 0.9, False))):
        out.append(p.behind(f'potrero palm {k}', x, tex, depth, flip))
    out += [p.behind('potrero ceiba', 4300, 'BP090CEIBA', 0.8), p.behind('potrero mango 0', 3050, 'BP144MANGO', 0.84),
            p.behind('potrero mango 1', 5900, 'BP144MANGO', 0.82, True), p.front('potrero front palm', 4100, 'BP068TREEFERN', 1.3, 1.0, 600)]
    out += horses(p, 'the near herd', [(3200, BAY), (3330, WHITE), (3480, BLACK), (3620, BAY), (3760, BAY)], 260, (2900, 5000))
    out += horses(p, 'the far herd', [(4900, WHITE), (5060, BAY), (5180, BLACK)], -1, (4600, 5600))
    out += horses(p, 'the white horse alone', [(4420, WHITE)], -1, (4200, 4700))
    return out


def ford(p):
    """The arroyo to the knee and over: cañas on the banks, a bay drinking at the near edge, bagás."""
    a, b = FORD
    xs = [x for x in range(a, b + 1, 4) if line_y(x) > WATER_Y]
    x0, x1 = xs[0], xs[-1]
    bed = max(line_y(x) for x in xs)
    out = [{'kind': 'water', 'Id': 'the arroyo', 'Position': [x0, WATER_Y], 'Size': [x1 - x0, round(bed - WATER_Y) + 20], 'Look': 'Clear', 'Hue': 'Green', 'Wade': True, 'Shore': True,
            'Current': 30, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}]
    out += [p.behind('arroyo baga 0', 6300, 'BP468BAGA', 0.9), p.behind('arroyo baga 1', 7800, 'BP468BAGA', 0.86, True),
            p.behind('arroyo canas back', 7000, 'BP093CANASBACK', 0.86), p.front('arroyo canas 0', 6560, 'BP092CANAS', 1.3, 1.2, 700),
            p.front('arroyo canas 1', 7720, 'BP092CANAS', 1.35, 1.2, 700)]
    out += horses(p, 'the drinking bay', [(6380, BAY)], 220, (6100, 6440))
    return out


def monte_edge(p):
    """Up through the monte's edge: big trees behind, a black horse loose on the way, three grazing in a clearing behind."""
    out = []
    for k, (x, tex, depth, flip) in enumerate(((8300, 'BP091YAGRUMA', 0.84, False), (8900, 'Palm03', 0.92, True), (9500, 'BP090CEIBA', 0.8, True),
                                                (10200, 'Palm05', 0.9, False), (10800, 'BP144MANGO', 0.84, False), (11200, 'Palm02', 0.92, True))):
        out.append(p.behind(f'edge tree {k}', x, tex, depth, flip))
    out += [p.on_line('edge flowers', 9100, 'BP054FLOWERS', Passable=True), p.on_line('edge fern', 10500, 'BP052FERN', Passable=True),
            p.front('edge front fern', 9800, 'BP068TREEFERN', 1.3, 1.1, 640)]
    out += horses(p, 'the black horse', [(9000, BLACK)], 240, (8400, 10800))
    out += horses(p, 'the clearing horses', [(10100, BAY), (10260, WHITE), (10400, BAY)], -1, (9900, 10700))
    return out


def vega(p):
    """The vega before the house: rows of tobacco in flower and topped running back into the depth, a bohío behind, palms."""
    out = [p.behind('vega bohio', 11100, 'BP021BOHIO', 0.86), p.behind('vega palm 0', 11500, 'Palm06', 0.93), p.behind('vega palm 1', 12350, 'Palm04', 0.9, True)]
    plants = ('BP957TABACOPLANT', 'BP958TABACOPLANTB')
    for row, (depth, step, x0) in enumerate(((0.84, 150, 11050), (0.9, 130, 11120), (0.95, 120, 11180))):
        for k, x in enumerate(range(x0, 12300, step)):
            out.append(p.behind(f'vega row {row} plant {k}', x, plants[(k + row) % 2], depth, bool((k + row) % 3 == 1)))
    for k, x in enumerate(range(11200, 12250, 170)):
        out.append(p.on_line(f'vega line plant {k}', x, plants[k % 2], sink=10, Passable=True))
    for k, x in enumerate((11300, 11900)):
        out.append(p.front(f'vega front plant {k}', x, plants[k % 2], 1.28, 0.6, 170))
    return out


#--- The house --------------------------------------------------------------------------------------------------------------------------
#--- The barn's dim, multiplied into what stands far back inside it: the far tiers darker than the near.
SHADE = {0.7: '#5E5246', 0.8: '#7A6C5C', 0.9: '#9A8A78', 1.0: '#C2B4A0'}
#--- The tiers' rails over his line, as seen at each depth, and how they turn green, yellow, brown going up.
TIERS = [(0.7, (560, 750, 940)), (0.8, (420, 600, 780)), (0.9, (340, 520, 700)), (1.0, (440, 640, 840))]
TEXTURES = ('BP952TIERYELLOW', 'BP951TIERGREEN', 'BP953TIERBROWN', 'BP952TIERYELLOW')


#--- The horcones, each its own (Fabio, 2026-11-24: "the columns look identical and at same distance"): three kinds, by weight.
HORCONES = (('BP954HORCON', 0.5), ('BP1004HORCONB', 0.25), ('BP1005HORCONC', 0.25))
#--- The barn's floor, back to front, his things left about it: (x, picture, how far behind his line its foot stands, sink).
FLOOR = [(13180, 'BP1007ESCALERA', 150, 0), (14620, 'BP396CARRETACAJA', 140, 0), (14120, 'BP1010HAMACA', 135, -60), (15520, 'BP1008CUJES', 128, 0),
         (13560, 'BP1006TERCIOS', 112, 0), (13840, 'BP1006TERCIOS', 96, 0), (15150, 'BP1009BANCO', 66, 0),
         (14300, 'BP359BARREL', 60, 0), (14390, 'BP340SACKS', 48, 2), (15700, 'BP398RUEDA', 34, 6)]
#--- His things on the floor take the barn's dim, a little deeper the further back they stand.
FLOOR_SHADE = ('#C2B4A0', '#A89A86')


def inside(p):
    """In the barn: the tiers hung along it at four depths up into the dark, the horcones holding them at uneven bays, sartas swaying
    close in front from out of the top of the view, and the floor with what the vegueros leave on it; all of it only inside the
    doorway's sweep and cut at the east gable."""
    a, b = HOUSE
    rnd = random.Random(1895)
    tw, _ = kit.size('BP951TIERGREEN')
    out = []
    for depth, rails in TIERS:
        #--- A depth prop at d is drawn its own size and slides d as far as the view: laid tw / d apart they meet on the screen.
        reach = 700 / depth
        for row, rail in enumerate(rails):
            base = TEXTURES[(row + int(depth * 10)) % len(TEXTURES)]
            x = a - reach
            k = 0
            while x < b + reach:
                #--- Bay by bay its own: mostly the row's colour, some a shade on, some half taken down.
                roll = rnd.random()
                tex = base if roll < 0.6 else 'BP1011TIERSPARSE' if roll < 0.75 else TEXTURES[(row + int(depth * 10) + rnd.choice((1, 2))) % len(TEXTURES)]
                out.append(kit.still(f'tier {depth:g} {row} {k}', x, G - rail, tex, Depth=depth, Passable=True, Tint=SHADE[depth], Cut=[a, b]))
                x += tw / depth
                k += 1
    names, weights = zip(*HORCONES)
    #--- The floor's things stand behind his line, so the horcones on it are laid after them.
    line = []
    for depth, step in ((0.8, 380), (0.9, 420), (1.0, 460)):
        reach = 700 / depth
        x = a - reach + rnd.uniform(0, step) / depth
        k = 0
        while x < b + reach:
            tex = rnd.choices(names, weights)[0]
            _, hh = kit.size(tex)
            flip = depth < 1 and rnd.random() < 0.5
            (line if depth == 1 else out).append(kit.still(f'horcon {depth:g} {k}', round(x), G + 8 - hh + rnd.randint(-6, 6), tex, Depth=depth, Passable=True, Tint=SHADE[depth],
                                 Cut=[a, b], **({'FlipX': True} if flip else {})))
            x += step * rnd.uniform(0.55, 1.5) / depth
            k += 1
    for k, (x, tex, back, sink) in enumerate(FLOOR):
        _, h = kit.size(tex)
        out.append(kit.still(f'barn floor {k}', x, G - back - h + sink, tex, Passable=True, Tint=FLOOR_SHADE[back > 100], Cut=[a, b]))
    out += line
    x = a + 260
    k = 0
    while x < b - 200:
        tex = rnd.choice(('BP955SARTA', 'BP956SARTAB'))
        o = p.front(f'sarta front {k}', x, tex, round(rnd.uniform(1.2, 1.36), 2), round(rnd.uniform(0.6, 1.0), 2), rnd.randint(720, 800))
        out.append(dict(o, Cut=[a, b]))
        x += rnd.randint(330, 760)
        k += 1
    for k, x in enumerate((a + 420, a + 1290, a + 1730, b - 520)):
        out.append(p.on_line(f'barn leaf bed {k}', x, 'BP466LEAFBED', Passable=True))
    return [dict(o, Inside=DOOR.id) for o in out]


def house():
    """Laid after the treads: the house seen from the vega, its doorway's near horcón over him once he is past the face; the east gable
    he walks out of, seen from both sides."""
    ex, _ = art.EAST
    return [kit.still('the casa de tabaco', *art.FRONT_AT, 'BP946TABACO', Passable=True, Outside=DOOR.id),
            kit.still('the casa de tabaco near', *art.FRONT_AT, art.NEAR_PLATE, FrontTexture=art.NEAR_PLATE, Passable=True, Outside=DOOR.id),
            kit.still('the east gable', art.EAST_X - ex // 2, art.EAST_TOP, 'BP949TABACOEAST', Passable=True)]


def lights():
    """The day in blades through the cracks of the side and down from the vents under the ridge, behind the world on the barn's dim;
    out of the east doorway as he comes to it."""
    def shaft(x, y, w, h, rake, strength, count):
        return dict(Kind='Shaft', Position=[x, y], Size=[w, h], Rake=rake, Color='#F0DEB0', Strength=strength, Count=count, Inside=DOOR.id, Behind=True)
    a, b = HOUSE
    rnd = random.Random(1896)
    xs = [a + 260]
    while xs[-1] < b - 600:
        xs.append(xs[-1] + rnd.randint(280, 640))
    out = [shaft(x, G - 900, rnd.randint(60, 130), 860, rnd.choice((-1, 1)) * rnd.randint(10, 22), round(rnd.uniform(0.16, 0.28), 2), 12) for x in xs]
    out.append(shaft(b - 260, G - 420, 220, 420, -30, 0.3, 20))
    out.append(shaft(a + 30, G - 420, 200, 420, 30, 0.28, 18))
    return out


#--- The colgadizo -------------------------------------------------------------------------------------------------------------------------
#--- The cajón on its rope (Fabio, 2026-11-25, L21's hung crate after the swinging one): it starts to shake (no swing) when he is WARNS away (close, his ask) and the
#--- rope parts SWAYS later; walked up to it falls ahead of him, run under it and it falls on him.
BOX = 'BP1939CRATEHUNG'
ROPE = 150
WARNS, SWAYS = 340, 0.55


def colgadizo(p):
    """Past the east gable: the lean-to with its beam and horcones, tercios and a leaf bed under it, the cajón hung from the beam."""
    bw, bh = kit.size(BOX)
    top = art.BEAM_Y + 10
    #--- The tercios stand 96 back on the floor, so the lean-to's last horcón (on his line) is drawn over them (Fabio, 2026-11-25).
    out = [kit.still('colgadizo tercios', ANNEX[0] + 1060, G - 96 - kit.size('BP1006TERCIOS')[1], 'BP1006TERCIOS', Passable=True, Tint=FLOOR_SHADE[1]),
           kit.still('the colgadizo', *art.ANNEX_AT, 'BP1012COLGADIZO', Passable=True),
           p.on_line('colgadizo leaf bed', ANNEX[0] + 300, 'BP466LEAFBED', Passable=True),
           kit.crate('the hung cajon', art.BOX_X - bw // 2, top + ROPE, BOX, Hangs=True,
                     Rope=[art.BOX_X, top], Warns=WARNS, Sways=SWAYS, Hurts=25, ReleaseSignal='cajon.falls', ImpactSignal='cajon.lands')]
    return out


#--- The rest of the road -----------------------------------------------------------------------------------------------------------------

def cafetal(p):
    """Up through the cafetal: plátanos shading it, mangos and an orange tree, palms over all; horses in a cerca behind, a bay loose."""
    out = []
    for k, x in enumerate(range(17500, 20300, 360)):
        out.append(p.behind(f'cafetal platano {k}', x, ('BP143PLATANOBACK', 'BP142PLATANO')[k % 2], 0.88 + 0.05 * (k % 2), k % 3 == 1))
    for k, (x, tex, depth, flip) in enumerate(((17800, 'BP144MANGO', 0.8, False), (18300, 'Palm05', 0.92, True), (18600, 'BP144MANGO', 0.82, True),
                                                (19400, 'Palm02', 0.92, False), (20100, 'Palm06', 0.9, True))):
        out.append(p.behind(f'cafetal tree {k}', x, tex, depth, flip))
    out += [p.on_line('cafetal naranja', 18950, 'BP469ORANGETREE', sink=10, Passable=True), p.front('cafetal front platano', 18500, 'BP142PLATANO', 1.3, 1.0, 680)]
    out += horses(p, 'the cerca horses', [(18000, WHITE), (18140, BAY), (18260, BLACK), (18400, BAY)], -1, (17800, 18700))
    out += horses(p, 'the loose bay', [(19600, BAY)], 260, (18900, 20600))
    return out


def descent(p):
    """Down toward La Mejorana: palms and a ceiba, two horses at a gate, his golden horse waiting past it."""
    out = []
    for k, (x, tex, depth, flip) in enumerate(((20700, 'Palm04', 0.92, False), (21300, 'BP090CEIBA', 0.8, False), (21900, 'Palm03', 0.9, True),
                                                (22500, 'Palm06', 0.93, False), (23200, 'Palm05', 0.9, True))):
        out.append(p.behind(f'descent tree {k}', x, tex, depth, flip))
    out += horses(p, 'the gate horses', [(22100, BLACK), (22260, WHITE)], -1, (21950, 22400))
    out.append(kit.creature('maceo mounts', 'Mount', GATE_GOLD, round(line_y(GATE_GOLD)), GOLD, Mount=GOLD[:-4], Rider=MACEO + 'RIDE',
                            MountFrom=GATE_GOLD - 120, MountTo=END, ComesOn='maceo.mounts', ComesFrom=GATE_GOLD))
    return out


#--- What the machete cuts, in patches: x, kind, scale, blows. The second marabú is the one that shakes the nest down.
MARABU = [(5575, 'marabu', 0.9, 1), (5700, 'marabu', 1.0, 2), (5830, 'marabu', 0.9, 2)]
GUAO = [(8560, 'guao green', 0.95, 1), (8665, 'guao', 1.05, 2), (8770, 'guao green', 1.0, 1)]


def wild(p):
    """The road's own (BEATS_PLAN.md, 2026-12-15): the machete's chapter. A patch of marabú under
    a mango whose nest the cutting shakes down on him; a patch of guao at the monte's edge and jíbaros past it, stones before them; in the
    cafetal a jabalí among the plátanos, fallen mangoes to throw it."""
    g = p.ground
    out = []
    #--- The nest hangs out of the blade's reach, over the marabú: the cutting shakes the tree.
    tree = p.on_line('potrero mango', 5340, 'BP144MANGO', sink=10, Passable=True)
    out += [tree, kit.nest('potrero nest', tree, 0.3, WakesOn='mejorana.marabu.2.cut'), *kit.patch('mejorana marabu', 'mejorana.marabu', MARABU, line_y)[0]]
    out += kit.patch('mejorana guao', 'mejorana.guao', GUAO, line_y)[0]
    out.append(kit.stones('edge stones', 9250, round(g(9300)) - 40))
    out += kit.jibaros('edge jibaro', (9950, 10100), g, 9300, 11300)
    for k, x in enumerate((17150, 17290, 17460)):
        out.append(kit.pickup(f'cafetal mango {k}', x, round(line_y(x)) + 4 - kit.size('BP1522MANGOFRUIT')[1], 'BP1522MANGOFRUIT', Item='mango', Renews=True))
    out.append(kit.jabali('cafetal jabali', 18300, round(g(18300)), 17700, 19300))
    return out


#--- Martí's line of the day as the chapter ends: Maceo riding in to La Mejorana (DIARIO.md, 5 May).
ENDING = 'Maceo llega, en un caballo dorado, en traje de holanda gris.'


def signals():
    a, b = HOUSE
    triggers = [dict(Position=[a + 8, -1400], Size=[END + 2000 - a, 2800], OnEnter=IN, Once=True),
                dict(Position=[GATE_GOLD - 120, round(line_y(GATE_GOLD)) - 200], Size=[240, 200], OnUse='maceo.mounts', Verb='mount', Once=True)]
    reactions = [dict(On=IN, Remember=True),
                 dict(On='cajon.falls', Shake=1.5), dict(On='cajon.lands', Cue='smw_thud', Shake=4.0),
                 dict(On='maceo.mounts', Delay=0.8, Text=ENDING, TextSeconds=5.0, Voice='Diary'),
                 dict(On='maceo.mounts', Delay=5.0, Fade=2.5, FadeHold=2.0), dict(On='maceo.mounts', Delay=8.0, EndsChapter=True)]
    return triggers, reactions


#--- 0001's two rows of trees (scale, lift): smaller than L21 has them, as further off, their feet at the plane's far edge so the trunks show.
TREES = ((0.62, -76), (0.72, 18))
#--- The far row's trunks are cut off at the foot of its pictures, so it scrolls with the land in front of it (Layer2, 0.6) and the cut
#--- stays under that land's crest when the view climbs or looks up (Fabio, 2026-11-24: the trees were floating).
FAR_TREES_RATE = 0.6


def backdrop():
    """The coffee country by day and 0001's rows of trees between its layers; inside the house the barn's dim, cut at the east gable."""
    def layer(rate, name, fade, n=4, **kw):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **kw)
    trees = [layer(FAR_TREES_RATE, '0001\\Layer1', 0.08, 3), layer(0.72, '0001\\Layer2', 0.03, 3)]
    outdoors = plane.lifted([layer(0.12, 'Layer0', 0.22), layer(0.38, 'Layer1', 0.10), trees[0], layer(0.6, 'Layer2', 0.04), trees[1]])
    for l, (scale, lift) in zip(outdoors[2::2], TREES):
        l['Scale'], l['Lift'] = scale, lift
    grass = kit.far_grass()
    far = END + 4000
    west, east = [0, art.EAST_X], [art.EAST_X, far]
    before = [dict(l, Cut=west, Outside=DOOR.id) for l in outdoors]
    tints = {'LayerIn0': '#5A4A3C', 'LayerIn1': '#7A6A5A'}
    inside_ = [dict(layer(0.12, 'LayerIn0', 0.0), Cut=west, Inside=DOOR.id, Tint=tints['LayerIn0']),
               dict(layer(0.45, 'LayerIn1', 0.0), Cut=west, Inside=DOOR.id, Tint=tints['LayerIn1'])]
    after = [dict(l, Cut=east) for l in outdoors]
    return before + inside_ + after + [dict(grass, Cut=west, Outside=DOOR.id), dict(grass, Cut=east)]


def main():
    write_plan()
    triggers, reactions = signals()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Camino de La Mejorana',
        Chapter=dict(Place='Camino de La Mejorana', Date='5 de mayo de 1895', Carries=['revolver', 'machete'], SignatureInk='ocre', CardSeconds=4.4,
                     CombatEnabled=True, Player=MACEO, Next='L9'),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (2700, 6200, 8200, 11200, art.WALL_W + 400, 14400, art.EAST_X + 200, ANNEX[1] + 300, 19400, 21600)],
        TopY=-900, Framing=640, Haze='#EFE7D6', DeathY=1470, CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Reveals=[dict(From=LOOK[0], To=LOOK[1], Zoom=0.6, Above=1100), dict(From=19000, To=20600, Zoom=0.62, Reach=900)],
    )
    treads = kit.ground(level, [PLAN], 790)
    p = kit.Place(level)
    level['WorldObjects'] += camp(p) + potreros(p) + ford(p) + monte_edge(p) + vega(p) + inside(p) + colgadizo(p) + cafetal(p) + descent(p) + wild(p)
    level['WorldObjects'] += treads + house()
    level['Thresholds'] = [DOOR.entry]
    level['Lights'] = lights()
    kit.write(level, 'L8')


main()
