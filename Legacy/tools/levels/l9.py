"""Builds L9, La Mejorana (CHAPTERS_PLAN.md "Proposed 2026-12-06"; DIARIO.md, 5 May 1895), played as Martí: the one day the three men
stand together in the game. Maceo had called them to Bocuey and rode out to meet them; they stopped at the ingenio La Mejorana, whose
owner gave a feast; after it the talk went badly for Martí ("me hiere, y me repugna"); at dusk they rode on toward Maceo's camp and slept
in a poor rancho in the rain. Writes PMGuanabo2x4/Content/Levels/L9.json whole and the ground's plan art/ballpen/plans/L10_mejorana.json.

Maceo and Gómez are each met once (Fabio, 2026-12-07: "they show up again, not sure if they teleported or if they are twins"): Maceo
rides out and gallops off east out of sight, and the two stand together only at the chapter's end.

West to east, in the game's x:
- 0-2800 the road from the west across the potreros.
- 2800-5200 Maceo rides out on the golden horse to meet him, reins in before Martí, turns and gallops back east, faster than Martí can
  run, out of sight (Rider HaltX, TurnsOn, Gallop).
- 5200-7000 the cane of the ingenio, the escort's horses grazing at its edge.
- 7000-11200 the batey en fiesta: the old trapiche, the mambí camp at its fogones, hens, the owner's table, the flamboyán in flower with
  a catauro on its low limb (the ox cart, pushed east until it rests against the brick tendal at the trunk, is the step up; pushed off
  the limb's end, the catauro breaks and the page is in it), the casa
  de vivienda behind.
- 11200-16800 at dusk he mounts and rides on toward Maceo's forces, the rain coming in.
- 16800-19200 the rancho fangoso: Maceo and Gómez wait by it, the golden horse tied; Maceo embraces him; on the leaf bed under its
  roof the talk, told in two lines, and he lies down on "como echados, y con ideas tristes, dormimos", the chapter's end.
Art: tools/ballpen/mejorana.py (BP1467-BP1471), backdrop_l9.py (0019), the ground from BP1480. Run:
    py tools/levels/l9.py
    py tools/ballpen/build.py <the ground pieces it prints> --register
"""
import json
import os
import random
import sys

import numpy as np

import kit
import plane

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import mejorana as art

AT, PIECES, W = 0, 12, 1600
END = AT + PIECES * W
N = 1480
PLAN = kit.plan('L10_mejorana')
FOLDER = '0019'
G = 690
MARTI, GOMEZ, MACEO = 'SS003MARTI', 'SS004GOMEZ', 'SS005MACEO'
BAY, BLACK, WHITE, GOLD = 'BP942HORSE', 'BP943HORSEB', 'BP944HORSEW', 'BP945HORSEG'

#--- Maceo rides out: woken as Martí comes to MEET, he reins in at HALT and gallops back east as Martí comes to LEADS, gone once past
#--- GONE_PAST and out of sight; Martí runs 360 px/s (measured 2026-12-07), so the gallop outruns him but not by much (950 was too fast).
MEET, MACEO_FROM, HALT, LEADS = 2900, 4900, 3780, 3560
GALLOP, GONE_PAST = 500, 4400
#--- The batey, flat.
BATEY = (7000, 11200)
TRAPICHE_X = 7080
TABLE_X = 7900
CART_X = 8720
TREE_X = 9520
HOUSE_X = 9900
#--- The ride at dusk: on at MOUNT_FROM, off at the rancho.
MOUNT_FROM, MOUNT_TO = 11500, 16700
DUSK_FROM = 10800
RAIN_FROM = 12400
RANCHO_X = 17300
#--- Maceo and Gómez before the rancho, the chapter's only meeting with them both; the leaf bed under its roof, the golden horse east.
MACEO_X, GOMEZ_X, GOLD_X = 17000, 17220, 18050
BED_X = RANCHO_X + 120
EMBRACE_GAP, EMBRACE_SECONDS = 50, 4.6

#--- The walk line through these points (x, y), eased by a monotone cubic: rolling potreros, the batey flat, a dip and a rise at dusk.
CONTROL = [(0, 690), (1200, 676), (2200, 650), (3000, 664), (3800, 690), (4800, 700), (5600, 690), (6400, 684), (BATEY[0], G), (BATEY[1], G),
           (12200, 676), (13200, 650), (14200, 662), (15200, 690), (16200, 700), (17000, 694), (END, 694)]

STRETCHES = [(0, 'the road from Bocuey'), (2800, 'Maceo rides out'), (5200, 'the cane of the ingenio'), (BATEY[0], 'the batey en fiesta'),
             (BATEY[1], 'the ride at dusk'), (16800, 'the rancho fangoso')]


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


PLANE = plane.Plane([(0, plane.FAR, plane.NEAR), (END, plane.FAR, plane.NEAR)])


def tread_paper(x0):
    """The batey's earth trodden bare between the potreros' greens; the mud of the rancho at the end; each stop drawn for its place (kit.at)."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'tread')
        if BATEY[0] + 200 <= wx <= BATEY[1] - 200:
            mix = [['ocre', 1.0], ['umber', float(rnd.uniform(0.3, 0.9))]]
        elif wx >= 16600:
            mix = [['umber', 1.0], ['brown', float(rnd.uniform(0.4, 1.0))]]
        else:
            mix = [['verde', 1.0], [('leaf', 'moss', 'olive')[int(rnd.integers(3))], float(rnd.uniform(0.4, 1.2))]]
        stops.append([x, [[i, round(w, 2)] for i, w in mix]])
    return stops


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = AT + k * W
        mid = x0 + W / 2
        pieces.append(dict(Stem=f'MR{chr(65 + k)}', Word='EARTH', Id=f'the mejorana ground {k}', Note=f'L9, La Mejorana: {stretch(mid)}.',
                           Line=[[x, round(line_y(x0 + x))] for x in range(0, W + 1, 100)], Paper='umber',
                           Tread={'Paper': 'verde', 'PaperStops': tread_paper(x0)}, Ground={'Roots': 2, 'Hints': ['conduit', 'seam', 'port', 'track']},
                           **({'Grass': False} if BATEY[0] <= mid <= BATEY[1] or mid >= 16600 else {})))
    plan = PLANE.deepen(dict(X=AT, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Pieces=pieces))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    steep = max(abs(line_y(x + 20) - line_y(x)) / 20 for x in range(0, END - 20, 20))
    print(f'  steepest pitch {steep:.2f}')


#--- Horses, as L8 lays them: each its own distance back on the plane, so none flickers where they cross.
BACKS = random.Random(5).sample(range(8, plane.FAR - 5), plane.FAR - 13)


def horses(p, id_, spec, startle, roam):
    out = []
    for k, (x, coat) in enumerate(spec):
        back = BACKS.pop()
        out.append(kit.creature(f'{id_} {k}', 'Animal', x, round(p.ground(x) - back), coat + 'BODY', Back=back,
                                Startle=startle + (k * 50 if startle > 0 else 0), MinX=roam[0], MaxX=roam[1], FlipX=bool(k % 2)))
    return out


def trees(p, id_, spec):
    return [p.behind(f'{id_} {k}', x, tex, depth, flip) for k, (x, tex, depth, flip) in enumerate(spec)]


#--- The stretches ------------------------------------------------------------------------------------------------------------------------

def road(p):
    """The road from the west across the potreros, palms and a ceiba, horses grazing."""
    out = trees(p, 'road tree', ((200, 'Palm05', 0.92, False), (900, 'BP144MANGO', 0.84, True), (1500, 'Palm02', 0.9, False), (2100, 'BP090CEIBA', 0.8, False),
                                 (2700, 'Palm06', 0.93, True)))
    out += [p.on_line('road flowers', 1300, 'BP054FLOWERS', Passable=True), p.front('road front fern', 1750, 'BP068TREEFERN', 1.3, 1.1, 640)]
    out += horses(p, 'road horses', [(1700, BAY), (1840, BLACK)], -1, (1550, 2000))
    return out


def wild(p):
    """The road's own (BEATS_PLAN.md, 2026-12-15), before Maceo rides out: stones on the road, jíbaros asleep under the ceiba, a nest in
    the mango past them. A stone at the nest sets the wasps on the dogs; one that falls short wakes them."""
    g = p.ground
    out = [kit.stones('road stones', 700, round(g(750)) - 40)]
    out += kit.jibaros('road jibaro', (2050, 2200), g, 1100, 2750)
    tree = p.on_line('road nest mango', 2080, 'BP1520MANGO', sink=8, Passable=True)
    return out + [tree, kit.nest('road nest', tree, 0.35)]


def meeting(p):
    """Maceo on the golden horse, woken as Martí comes over the rise: he rides west to meet him, reins in, then turns and gallops off east."""
    out = trees(p, 'meeting tree', ((3100, 'Palm03', 0.9, False), (3900, 'BP141GUASIMA', 0.85, True), (4600, 'Palm04', 0.92, False), (5100, 'Palm05', 0.9, True)))
    out.append(kit.creature('maceo rides out', 'Rider', MACEO_FROM, round(line_y(MACEO_FROM)), GOLD + 'BODY', Back=14, Mount=GOLD, Rider=MACEO + 'RIDE',
                            WakesOn='maceo.comes', TurnsOn='maceo.leads', HaltX=HALT, Pace=240, Gallop=GALLOP, FleeSignal='maceo.rides', MinX=0, MaxX=GONE_PAST,
                            FlipX=True))
    return out


def cane(p):
    """The ingenio's cane at the edge of the batey: the cane walls behind, a loaded cart by them, the escort's horses grazing."""
    #--- Its ends drawn, as L7's fields are: no ruled edge where the cane starts or stops.
    out = kit.cane_wall(p, 'cane wall', 5200, 6900, 0.9)
    out.append(p.on_line('cane cart loaded', 6200, 'BP395CARRETACARGA', Passable=True, Depth=0.99))
    out += trees(p, 'cane palm', ((5600, 'Palm02', 0.94, False), (6600, 'Palm06', 0.95, True)))
    out += horses(p, 'escort horses', [(5700, BAY), (5850, WHITE), (6000, BLACK), (6500, BAY)], 220, (5300, 6900))
    return out


def street(id_, x0, x1, count, people, vehicles=()):
    """The men of the camp (the Street rigs of L13 and L14, mambises only), seated, standing, about."""
    far = plane.FAR
    return kit.creature(id_, 'Street', x0, G, 'BP1076LINENTORSO', Scale=0.5, MinX=x0, MaxX=x1, Count=count,
                        Wardrobe=['BP1078MAMBI', 'BP1079MAMBIB', 'BP1157MAMBIC', 'BP1223VETERAN'], Holds=[], Pavement=[far - 24, far - 4], Road=[30, far - 30],
                        Near=[-50, -16], Vehicles=list(vehicles), People=list(people), Flags=0.0)


def batey(p):
    """The batey en fiesta: the trapiche under its shed, the camp at its fogones, hens, the owner's table, the flamboyán and its catauro, the
    house behind."""
    _, th = kit.size('BP708TRAPICHE')
    out = [kit.still('batey trapiche', TRAPICHE_X, G + 6 - round(th * 0.8) - 60, 'BP708TRAPICHE', Scale=0.8, Depth=0.97, Passable=True)]
    out += trees(p, 'batey tree', ((7600, 'BP144MANGO', 0.86, False), (8300, 'Palm05', 0.93, True), (11000, 'BP144MANGO', 0.84, True)))
    out.append(p.behind('batey bohio', 7350, 'BP382BOHIOPORTALB', 0.95))
    for k, x in enumerate((7480, 8120)):
        fw, fh = kit.size('BP1302FOGON')
        out.append(kit.still(f'batey fogon {k}', x, G - 60 - fh + 2, 'BP1302FOGON', Depth=0.998, Passable=True, Flame=26, FlameAt=[60, 74], Glow=120,
                             GlowAt=[60, 74], GlowColor='#FFB060'))
    seats = [(7380, 70), (7560, 84), (7700, 60), (8040, 78), (8200, 90)]
    seated = [dict(X=x, Back=back, Sits=40, Stays=True, FlipX=k % 2 == 0) for k, (x, back) in enumerate(seats)]
    parked = [dict(Kind='BP1265RIDER', Horse=h, X=x, Back=plane.FAR - 8, Way=w, Parked=True, Rig='BP1078MAMBI') for x, h, w in ((7250, BAY, 1), (8400, BLACK, -1))]
    out.append(street('the camp', 7100, 8700, 8, seated + [dict(Rig='BP1223VETERAN', X=7820, Back=40, Stays=True, Salutes=True)], parked))
    for k, (x, tex) in enumerate(((7650, 'BP145GALLINA'), (7740, 'BP146GALLINAB'), (8300, 'BP145GALLINA'), (8900, 'BP146GALLINAB'))):
        out.append(kit.creature(f'batey hen {k}', 'Perch', x, round(line_y(x)) + 2, tex, Frames=4, Startle=200, Pace=240, Runs=True))
    out.append(p.on_line('the feast table', TABLE_X, 'BP1471MESA', sink=4, Passable=True))
    #--- The flamboyán on his line, its low limb out west to stand on, the catauro on the limb; the cart west of it is the step up.
    tw, thh = art.TREE
    tree_y = round(line_y(TREE_X)) + 8 - thh
    trunk_x = TREE_X - art.TRUNK[0]
    limb_x, limb_top = TREE_X + art.LIMB_AT[0], round(line_y(TREE_X)) + 8 + art.LIMB_AT[1]
    out += [kit.still('the flamboyan', trunk_x, tree_y, 'BP1467FLAMBOYAN', Passable=True),
            kit.still('the flamboyan limb', limb_x, limb_top, 'BP1468FLAMBOYANLIMB', OneWay=True)]
    cw, ch = kit.size('BP1469CATAURO')
    out.append(dict(kind='pushable', Id='the catauro', Position=[limb_x + 150, limb_top - ch + 2], TextureName='BP1469CATAURO', Scale=1, Intent='Pushable', Weight=0.6,
                    BreaksOnLanding=200, BreaksInto='Planks', BreakSignal='catauro.open'))
    out.append(kit.pickup('the torn page', limb_x - 60, G - 56, 'PR091PAGE', Page='torn', HiddenUntil='catauro.open'))
    #--- The tendal just east of the trunk: he hops onto it; the cart, pushed east, comes to rest against it under the limb.
    out.append(p.on_line('the tendal', TREE_X + 30, 'BP1472TENDAL', sink=4))
    kw, kh = kit.size('BP254CARRETA')
    out.append({'kind': 'pushable', 'Id': 'the batey cart', 'Position': [CART_X, int(p.ground(CART_X + kw / 2)) - kh], 'TextureName': 'BP254CARRETA', 'Scale': 1,
                'Intent': 'Pushable', 'Weight': 1.0, 'Wheel': 'BP254CARRETAWHEEL', 'WheelAt': [208, 104], 'Box': [15, 2, 283, 129]})
    #--- The house behind his line.
    out.append(p.behind('the casa de vivienda', HOUSE_X, 'BP1470CASAMEJORANA', 0.97))
    return out


def ride(p):
    """At dusk his horse waits for him at the batey's end; he rides on east over the potreros as the rain comes in."""
    out = [kit.creature('marti rides on', 'Mount', MOUNT_FROM, round(line_y(MOUNT_FROM)), WHITE + 'BODY', Mount=WHITE, Rider=MARTI + 'RIDE',
                        MountFrom=MOUNT_FROM, MountTo=MOUNT_TO)]
    out += trees(p, 'ride tree', ((11800, 'Palm04', 0.92, False), (12600, 'BP141GUASIMA', 0.85, False), (13400, 'Palm02', 0.9, True),
                                  (14300, 'BP090CEIBA', 0.8, True), (15100, 'Palm06', 0.93, False), (16000, 'BP144MANGO', 0.84, False)))
    return out


def rancho(p):
    """The poor rancho they slept in, open to the rain, the mud round it; Maceo and Gómez before it, from their sheets, and the golden horse."""
    out = [p.behind('the rancho fangoso', RANCHO_X, 'BP339RANCHO', 0.97), p.on_line('rancho leaf bed', BED_X, 'BP466LEAFBED', Passable=True)]
    out.append(kit.creature('maceo at the rancho', 'Leader', MACEO_X, round(line_y(MACEO_X)), MACEO, FlipX=True, EmbracesOn='mejorana.embrace',
                            EmbraceSeconds=EMBRACE_SECONDS))
    out.append(kit.creature('gomez at the rancho', 'Leader', GOMEZ_X, round(line_y(GOMEZ_X)), GOMEZ, FlipX=True))
    out += horses(p, 'the golden horse tied', [(GOLD_X, GOLD)], -1, (GOLD_X - 50, GOLD_X + 50))
    out += trees(p, 'rancho tree', ((16450, 'Palm05', 0.92, True), (18100, 'Palm03', 0.9, False), (18800, 'BP144MANGO', 0.84, True)))
    return out


#--- What is said, where (DIARIO.md, 5 May; the diary's words only where checked against the transcription, the rest told).
CAPTIONS = [
    (600, 'mejorana.road', 'Maceo los ha citado en Bocuey.', 'Narration'),
    (BATEY[0] + 200, 'mejorana.batey', 'En La Mejorana, el dueño del ingenio da de comer a la tropa.', 'Narration'),
]


def signals():
    triggers, reactions = [], []
    for x, signal, line, voice in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=4.0, **({'Voice': voice} if voice else {})))
    #--- Maceo rides out to meet him.
    triggers += [dict(Position=[MEET, -2000], Size=[120, 3200], OnEnter='maceo.comes', Once=True),
                 dict(Position=[LEADS, -2000], Size=[120, 3200], OnEnter='maceo.leads', Once=True)]
    reactions += [dict(On='maceo.comes', Text='Maceo sale a su encuentro.', TextSeconds=3.0, Voice='Narration'),
                  dict(On='maceo.comes', Delay=3.2, Text='Maceo, en un caballo dorado, en traje de holanda gris.', TextSeconds=4.5, Voice='Diary'),
                  dict(On='maceo.rides', Text='Maceo vuelve grupas y parte al galope.', TextSeconds=3.0, Voice='Narration')]
    #--- Dusk: he rides on; the rain comes in over the ride (Moods).
    triggers.append(dict(Position=[MOUNT_FROM - 300, -2000], Size=[120, 3200], OnEnter='mejorana.dusk', Once=True))
    reactions.append(dict(On='mejorana.dusk', Text='Al caer la tarde, sigue hacia las fuerzas de Maceo.', TextSeconds=4.0, Voice='Narration'))
    #--- At the rancho: Maceo embraces him; then the talk, in two lines, and the night, the chapter's end.
    at = MACEO_X - EMBRACE_GAP
    triggers += [dict(Position=[at - 6, -2000], Size=[12, 3200], OnEnter='mejorana.embrace', Once=True),
                 dict(Position=[BED_X - 20, round(line_y(BED_X + 80)) - 200], Size=[200, 200], OnUse='mejorana.talk', Verb='sit', Once=True)]
    #--- He sits on the leaf bed under the rancho's roof for the talk (2026-12-14: a press starts it); then he lies back on it.
    reactions += [dict(On='mejorana.embrace', Embrace=EMBRACE_SECONDS, EmbraceX=at, EmbraceSide=1),
                  dict(On='mejorana.talk', Sits=True),
                  dict(On='mejorana.talk', Text='Maceo habla de cómo ha de gobernarse la guerra.', TextSeconds=4.0, Voice='Narration'),
                  dict(On='mejorana.talk', Delay=4.2, Text='Me hiere, y me repugna.', TextSeconds=3.5, Voice='Diary'),
                  dict(On='mejorana.talk', Delay=8.2, Text='Y así, como echados, y con ideas tristes, dormimos.', TextSeconds=5.0, Voice='Diary'),
                  dict(On='mejorana.talk', Delay=8.4, LieDown=True),
                  dict(On='mejorana.talk', Delay=11.7, Fade=2.5, FadeHold=2.0), dict(On='mejorana.talk', Delay=14.7, EndsChapter=True)]
    return triggers, reactions


def moods():
    """No rain over the day; it comes in from RAIN_FROM: [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]."""
    return [[-4000, RAIN_FROM, 1400, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0]]


def backdrop():
    def layer(rate, name, fade, n=4, **span):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **span)
    return plane.lifted([layer(0.12, 'Layer0', 0.22), layer(0.12, 'LayerDusk', 0.12, Shown=[DUSK_FROM, 1000000, 2400]), layer(0.38, 'Layer1', 0.10),
                         layer(0.6, 'Layer2', 0.04), kit.far_grass()])


def main():
    write_plan()
    triggers, reactions = signals()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='La Mejorana',
        Chapter=dict(Place='La Mejorana', Date='5 de mayo de 1895', Epigraph='En un caballo dorado, en traje de holanda gris.', SignatureInk='ocre',
                     CardSeconds=4.4, CombatEnabled=True, Next='L10', Rain=0.7, Lightning=14.0),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (2600, 5000, 7200, 8400, 11000, 13600, 16400)],
        TopY=-900, Framing=640, Haze='#EFE6D2', DeathY=1470, CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[], Moods=moods(),
        Reveals=[dict(From=HOUSE_X - 200, To=BATEY[1] + 60, Zoom=0.7, Above=700)],
    )
    treads = kit.ground(level, [PLAN], 790)
    p = kit.Place(level)
    level['WorldObjects'] += road(p) + wild(p) + meeting(p) + cane(p) + batey(p) + ride(p) + rancho(p)
    level['WorldObjects'] += treads
    kit.write(level, 'L9')


main()
