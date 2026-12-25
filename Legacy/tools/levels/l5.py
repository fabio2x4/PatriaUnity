"""Builds L5, Rancho de Tavera (CHAPTERS_PLAN.md; DIARIO.md 14 April, "Día mambí"): from the Tacre below the cave over the three lomas to
Tavera's rancho at nightfall. Writes PMGuanabo2x4/Content/Levels/L5.json whole, and the ground's plan art/ballpen/plans/L5_tavera.json.

West to east, in the game's x:
- 0-3200 the Tacre at five in the morning: the cave's fire left behind, the river crossed to the waist and crossed back, bagás on the banks.
- 3200-9200 la altísima loma, "de yaya de hoja fina, majagua de Cuba, y cupey": the long first climb; the first jutía in a lechero (6300).
- 9200-10400 the first crest: the naranja agria, a page on the rock past it, the view.
- 10400-15100 down into a saddle and up the second loma.
- 15100-17800 a dip and the third loma, the highest.
- 17800-21200 the Sao del Nejesial: old palms, mangos and oranges; the camp on yaguas, Guerra's rancho, the fire; Ruenes' men, "¡Ah hermanos!".
- 21200-24400 loma abajo, tibisial abajo, into the dusk.
- 24400-27200 Tavera's rancho, where the chapter ends on "una paloma y una estrella"; past it the vereda of plátanos, left for the 15th.
Art: tools/ballpen/tavera.py (BP887-BP890), cave.py's cupey, bagá, naranja agria, yaguas, old lean-to and fire; backdrop_l5.py (0014). Run:
    py tools/levels/l5.py
    py tools/ballpen/build.py <the BP891-BP941 ground pieces> --register
"""
import json

import numpy as np

import kit
import plane
import tavera as art

AT, PIECES, W = 0, 17, 1600
END = AT + PIECES * W
N = 891
PLAN = kit.plan('L5_tavera')
FOLDER = '0014'
#--- The dusk comes on over the way down (the sky layer only, never a world dark).
DUSK_FROM = 20600
RANCHO_X = 24400
#--- The Mayor General (15 April): Gómez waits under the plátanos before the rancho, on Martí's line; they embrace this far apart, hip
#--- to hip (tools/sprites/marti_poses.py embrace), for these seconds.
GOMEZ_X, EMBRACE_GAP, EMBRACE_SECONDS = 24130, 50, 4.6

#--- The walk line through these points (x, y), eased by a monotone cubic so no bench overshoots and no pitch is steeper than about 0.45.
CONTROL = [(0, 690), (600, 690), (880, 764), (1260, 766), (1540, 690), (1980, 690), (2260, 764), (2580, 766), (2860, 690), (3200, 680),
           (3600, 640), (4400, 470), (4800, 430), (5600, 240), (6300, 210), (7000, 30), (7500, -110), (8300, -320), (8900, -440), (9300, -470),
           (10000, -480), (10400, -430), (11000, -260), (11500, -170), (11900, -180), (12600, -330), (13300, -470), (13700, -500), (14300, -660),
           (14700, -700), (15100, -690), (15600, -560), (15950, -540), (16300, -600), (16900, -760), (17400, -860), (17800, -850), (18300, -760),
           (18800, -705), (19500, -700), (20200, -712), (21200, -690), (21800, -560), (22600, -330), (23400, -90), (24100, 150), (24500, 200),
           (END, 200)]
#--- The two fords, "A la cintura cruzamos el río, y recruzamos por él": the bed this far under the water, about his waist.
FORDS = [(600, 1540), (1980, 2860)]
WATER_Y = 700

STRETCHES = [(0, 'the Tacre'), (3200, 'la altísima loma'), (9200, 'the first crest'), (10400, 'the second loma'), (15100, 'the third loma'),
             (17800, 'the Sao del Nejesial'), (21200, 'loma abajo'), (24400, "Tavera's rancho")]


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
    """Deep everywhere but across the fords, where the river cuts over his line and the top face narrows to the old strip."""
    far, near = plane.FAR, plane.NEAR
    sf, sn = plane.STRIP
    spans = [(0, far, near)]
    for a, b in FORDS:
        spans += [(a - 60, far, near), (a + 60, sf, sn), (b - 60, sf, sn), (b + 60, far, near)]
    return plane.Plane(spans + [(END, far, near)])


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = AT + k * W
        mid = x0 + W / 2
        pieces.append(dict(Stem=f'TV{chr(65 + k)}', Word='EARTH', Id=f'the tavera ground {k}', Note=f'L5, Rancho de Tavera: {stretch(mid)}.',
                           Line=[[x, round(line_y(x0 + x))] for x in range(0, W + 1, 100)], Paper='umber', Tread={'Paper': 'ocre'},
                           Ground={'Roots': 2}, **({'Grass': False} if any(a - 100 <= mid <= b + 100 for a, b in FORDS) else {}),
                           #--- Under the fords the bed comes near the world's bottom: drawn deeper, so its earth has room for its stones.
                           **({'Bottom': 960} if any(a < x0 + W and b > x0 for a, b in FORDS) else {})))
    plan = the_plane().deepen(dict(X=AT, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Pieces=pieces))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    steep = max(abs(line_y(x + 20) - line_y(x)) / 20 for x in range(0, END - 20, 20))
    print(f'  steepest pitch {steep:.2f}')


def fords():
    """Each ford's water, from where the banks go under it, down to the bed: Wade, so he walks across it to the waist."""
    out = []
    for k, (a, b) in enumerate(FORDS):
        xs = [x for x in range(a, b + 1, 4) if line_y(x) > WATER_Y]
        x0, x1 = xs[0], xs[-1]
        bed = max(line_y(x) for x in xs)
        out.append({'kind': 'water', 'Id': f'tacre ford {k}', 'Position': [x0, WATER_Y], 'Size': [x1 - x0, round(bed - WATER_Y) + 20], 'Look': 'Clear', 'Hue': 'Green', 'Wade': True,
                    'Shore': True, 'Current': 30, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'})
    return out


#--- The climb's trees, in turn, so no two neighbours are the same drawing.
CLIMB_TREES = (('BP887YAYA', 0.9), ('BP888MAJAGUA', 0.86), ('BP467CUPEY', 0.92), ('BP887YAYA', 0.84), ('BP468BAGA', 0.88), ('BP888MAJAGUA', 0.9),
               ('BP467CUPEY', 0.86))
FLOOR = ('BP053BROMELIA', 'BP052FERN', 'BP054FLOWERS')


def climb(p, name, x0, x1, step=430, offset=0):
    """A loma's slope: the diary's trees behind his line in turn, plants along it, now and then a tree fern or malanga swaying in front."""
    out = []
    for k, x in enumerate(range(x0, x1, step)):
        tex, depth = CLIMB_TREES[(k + offset) % len(CLIMB_TREES)]
        out.append(p.behind(f'{name} tree {k}', x, tex, depth, (k + offset) % 3 == 1))
    for k, x in enumerate(range(x0 + 180, x1, 640)):
        out.append(p.on_line(f'{name} plant {k}', x, FLOOR[k % 3], Passable=True))
    for k, x in enumerate(range(x0 + 300, x1, 1700)):
        tex = ('BP068TREEFERN', 'BP069MALANGA')[k % 2]
        out.append(p.front(f'{name} front {k}', x, tex, 1.28, 1.1, 640 if k % 2 == 0 else 180))
    return out


def tacre(p):
    """Five in the morning below the cave: the fire nearly out and the beds of leaves, the river twice, bagás high on
    its banks, caña brava."""
    #--- No farallón behind: a drawing that ends shows its edge against the sky as the view moves on.
    out = [p.on_line('tacre fire', 180, 'BP464FIREPIT', Passable=True), p.on_line('tacre leaf bed', 330, 'BP466LEAFBED', Passable=True)]
    for k, (x, depth, flip) in enumerate(((480, 0.9, False), (1380, 0.86, True), (2180, 0.9, False), (2900, 0.86, True))):
        out.append(p.behind(f'tacre baga {k}', x, 'BP468BAGA', depth, flip))
    out += [p.behind('tacre canas back 0', 1640, 'BP093CANASBACK', 0.86), p.behind('tacre yagruma', 2450, 'BP091YAGRUMA', 0.8),
            p.front('tacre canas 0', 1020, 'BP092CANAS', 1.3, 1.2, 700), p.front('tacre canas 1', 2440, 'BP092CANAS', 1.35, 1.2, 700),
            p.front('tacre fern', 3050, 'BP068TREEFERN', 1.3, 1.1, 640)]
    out += fords()
    out.append(kit.creature('tacre garza', 'Flock', 1800, -500, 'BP056GARZA', Scale=0.6, Depth=0.5, Count=1, Frames=2, Beats=4, Pace=300, WakesAtX=900,
                            MinX=1800, MaxX=-1200))
    return out


def lechero(p):
    """'Vemos, acurrucada en un lechero, la primera jutía': the lechero on his line at the bench, the jutía in its fork; she runs up it as
    he comes."""
    x = 6250
    tree = p.on_line('loma lechero', x, 'BP889LECHERO', sink=10, Passable=True)
    fx, fy = art.LECHERO_FORK
    lx, ly = tree['Position']
    return [tree, kit.creature('loma jutia', 'Perch', lx + fx, ly + fy + 6, 'BP076JUTIA', Scale=0.8, Frames=4, Startle=260, FleesUp=True, Pace=170)]


def crest_one(p):
    """The first crest: the naranja agria José twists the fruit from with a pole, a palm, and past them a rock with a page on top."""
    out = [p.on_line('crest naranja', 9520, 'BP469ORANGETREE', sink=10, Passable=True), p.behind('crest palm 0', 9250, 'Palm05', 0.9),
           p.behind('crest palm 1', 10150, 'Palm03', 0.93, True)]
    rock = p.on_line('crest rock', 9940, 'BP131OUTCROP')
    rx, ry = rock['Position']
    out += [rock, kit.pickup('crest page', rx + 70, ry - 62, 'PR091PAGE', Page='climbing')]
    return out


def sao(p):
    """The Sao del Nejesial, 'lindo rincón, claro en el monte, de palmas viejas, mangos, y naranjas': the camp on yaguas, Guerra's rancho
    of horquetas, the fire for the jutía, a page in the rancho; cotorras over the clearing."""
    g = p.ground
    out = []
    for k, (x, tex, depth, flip) in enumerate(((18150, 'Palm02', 0.93, False), (18900, 'Palm04', 0.9, True), (19850, 'Palm06', 0.95, False),
                                                (20650, 'Palm05', 0.9, True), (21150, 'Palm02', 0.88, True))):
        out.append(p.behind(f'sao palm {k}', x, tex, depth, flip))
    out += [p.behind('sao mango 0', 18500, 'BP144MANGO', 0.82), p.behind('sao mango 1', 20250, 'BP144MANGO', 0.8, True),
            p.on_line('sao naranja 0', 18350, 'BP469ORANGETREE', sink=10, Passable=True), p.on_line('sao naranja 1', 21000, 'BP469ORANGETREE', sink=10, Passable=True)]
    for k, x in enumerate((19300, 19620, 19940)):
        out.append(p.on_line(f'sao yaguas {k}', x, 'BP465YAGUAS', sink=4, Passable=True))
    shelter = p.on_line('sao rancho guerra', 19000, 'BP463OLDSHELTER', sink=6, Passable=True)
    sx, sy = shelter['Position']
    out += [shelter, kit.pickup('sao page', sx + 250, sy + 250 - 60 - 10, 'PR091PAGE', Page='yaguas'),
            p.on_line('sao fire', 20320, 'BP464FIREPIT', Passable=True), p.on_line('sao leaf bed', 20460, 'BP466LEAFBED', Passable=True)]
    out.append(kit.creature('sao cotorras', 'Flock', 20000, -1700, 'BP071COTORRA', Scale=0.55, Depth=0.5, Count=6, Frames=2, Beats=6, Pace=320, WakesAtX=18600,
                            MinX=20000, MaxX=16000))
    out.append(kit.leaves('sao leaves', 18200, 21000, -1500, round(g(19500)), 0.2))
    return out


def descent(p):
    """Loma abajo, tibisial abajo: the climbing cane thick on both hands (caña brava stands in for the tibisí), the trees thinning."""
    out = climb(p, 'abajo', 21300, 24000, step=520, offset=3)
    for k, x in enumerate((21600, 22350, 23100, 23800)):
        out.append(p.front(f'abajo tibisi {k}', x, 'BP092CANAS', 1.3 + 0.05 * (k % 2), 1.3, 700))
    for k, x in enumerate((21900, 22700, 23500)):
        out.append(p.behind(f'abajo tibisi back {k}', x, 'BP093CANASBACK', 0.86 + 0.03 * (k % 2), k % 2 == 1))
    return out


def rancho(p):
    """Tavera's rancho at nightfall, its candles lit, plátanos round it; the vereda of plátanos past it, toward the cañada (the 15th)."""
    cx, cy = art.RANCHO_CANDLE
    out = [p.on_line('tavera rancho', RANCHO_X, 'BP890RANCHO', sink=6, Passable=True, Glow=140, GlowStrength=0.8, GlowAt=[cx + 17, cy])]
    out += [p.behind('tavera platano 0', 24050, 'BP143PLATANOBACK', 0.88), p.behind('tavera mango', 25200, 'BP144MANGO', 0.82, True),
            p.front('tavera platano front', 25150, 'BP142PLATANO', 1.3, 1.0, 680)]
    for k, x in enumerate(range(25500, END - 300, 380)):
        out.append(p.behind(f'vereda platano {k}', x, ('BP143PLATANOBACK', 'BP142PLATANO')[k % 2], 0.9 + 0.04 * (k % 2), k % 3 == 1))
    #--- Gómez under the plátanos before the rancho at nightfall, from his own sheet, turning to Martí as he comes down; on his line, for
    #--- the embrace (Fabio, 2026-12-06).
    out.append(kit.creature('gomez at the rancho', 'Leader', GOMEZ_X, round(line_y(GOMEZ_X)), 'SS004GOMEZ', FlipX=True, EmbracesOn='mayor.general',
                            EmbraceSeconds=EMBRACE_SECONDS))
    return out


def wild(p):
    """The monte's own (BEATS_PLAN.md, 2026-12-15): a nest low on the climb to learn it by, jíbaros on the bench, two asleep under a nest
    in the saddle (a stone from afar looses the wasps on them), the majá on the second loma, a jabalí on the third with a nest at the end
    of its ground, and at dusk a pack that wakes behind him and runs him down the tibisial past a last nest."""
    g = p.ground
    out = []
    #--- The climb: a heap of stones, then a guayacán with an avispero low enough for the stick.
    out.append(kit.stones('loma stones', 3560, round(g(3610)) - 40))
    tree = p.on_line('loma guayacan', 3820, 'BP240GUAYACAN', sink=10, Passable=True)
    out += [tree, kit.nest('loma nest', tree, 0.45)]
    #--- The bench: two jíbaros lying in the shade past the lechero, stones before them (a knock behind him draws them off).
    out.append(kit.stones('bench stones', 6650, round(g(6700)) - 40))
    out += kit.jibaros('bench jibaro', (7350, 7520), g, 6450, 8500)
    #--- The saddle: two asleep under a mango with a nest in it; the stones before them.
    out.append(kit.stones('saddle stones', 11950, round(g(12000)) - 40))
    mango = p.on_line('saddle mango', 12520, 'BP1520MANGO', sink=10, Passable=True)
    out += [mango, kit.nest('saddle nest', mango, 0.35)]
    out += kit.jibaros('saddle jibaro', (12680, 12820), g, 11900, 13500)
    #--- The second loma: the majá along the path.
    out.append(dict(kind='creature', Id='loma maja', Species='Boa', Intent='Creature', Position=[13650, round(g(13650))], BurrowX=13900, Hits=2, Damage=10, Scale=1))
    #--- The third loma: a jabalí rooting on the slope, and at the far end of its ground a guayacán with a nest.
    out.append(kit.jabali('third jabali', 15950, round(g(15950)), 15500, 16800))
    tree = p.on_line('third guayacan', 16620, 'BP240GUAYACAN', sink=10, Passable=True)
    out += [tree, kit.nest('third nest', tree, 0.55)]
    #--- Loma abajo at dusk: stones, then three jíbaros lying in the tibisí that wake as he passes and run him down to the rancho's
    #--- plátanos; a last nest low over the way.
    out.append(kit.stones('abajo stones', 21250, round(g(21300)) - 40))
    out += kit.jibaros('abajo jibaro', (21520, 21600, 21680), g, 21300, 24000, damage=6)
    tree = p.on_line('abajo guayacan', 22900, 'BP240GUAYACAN', sink=10, Passable=True)
    out += [tree, kit.nest('abajo nest', tree, 0.45)]
    return out


#--- The diary over the walk, where it happened (DIARIO.md, 14 April): x, signal, line.
CAPTIONS = [
    (700, 'tacre.ford', 'A la cintura cruzamos el río, y recruzamos por él: bagás altos a la orilla.'),
    (3500, 'loma.climb', 'Luego, a zapato nuevo, bien cargado, la altísima loma, de yaya de hoja fina, majagua de Cuba, y cupey, de piña estrellada.'),
    (5900, 'loma.jutia', 'Vemos, acurrucada en un lechero, la primera jutía.'),
    (9400, 'crest.naranja', "Comemos naranja agria, que José coge retorciéndolas con una vara: '¡qué dulce!'"),
    (18700, 'sao.reached', 'Por las 3 lomas llegamos al Sao del Nejesial: lindo rincón, claro en el monte, de palmas viejas, mangos, y naranjas.'),
    (20400, 'sao.hermanos', "De pronto hombres: '¡Ah hermanos!'"),
    (21500, 'abajo.goes', 'Sigo con mi rifle y mis 100 cápsulas, loma abajo, tibisial abajo.'),
]


def signals():
    triggers, reactions = [], []
    for x, signal, line in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=4.5 if len(line) < 70 else 6.0, Voice='Diary'))
    #--- The Mayor General (DIARIO.md, 15 April): at dusk under the plátanos Gómez names him, and they embrace.
    at = GOMEZ_X - EMBRACE_GAP
    triggers.append(dict(Position=[at - 6, -2000], Size=[12, 3200], OnEnter='mayor.general', Once=True))
    reactions += [dict(On='mayor.general', Embrace=EMBRACE_SECONDS, EmbraceX=at, EmbraceSide=1),
                  dict(On='mayor.general', Text='Al pie del monte, en la vereda sombreada de plátanos, el General lo nombra Mayor General.', TextSeconds=3.0, Voice='Narration'),
                  dict(On='mayor.general', Delay=3.0, Text='Lo abrazo. Me abrazan todos.', TextSeconds=3.5, Voice='Diary')]
    #--- The chapter ends as he sits in the hammock across the rancho's entrance and looks out (DIARIO.md, 14 April; 2026-12-14).
    hammock = RANCHO_X + art.RANCHO_DOOR
    triggers.append(dict(Position=[hammock - 110, round(line_y(hammock)) - 200], Size=[220, 200], OnUse='tavera.ends', Verb='sit', Once=True))
    reactions += [dict(On='tavera.ends', Sits=True),
                  dict(On='tavera.ends', Delay=1.2, Text='Miro del rancho afuera, y veo, en lo alto de la cresta atrás, una paloma y una estrella.', TextSeconds=5.0, Voice='Diary'),
                  dict(On='tavera.ends', Delay=6.0, Fade=2.5, FadeHold=2.0), dict(On='tavera.ends', Delay=9.0, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    def layer(rate, name, fade, n=4, **span):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **span)
    return plane.lifted([layer(0.12, 'Layer0', 0.22), layer(0.12, 'LayerDusk', 0.1, Shown=[DUSK_FROM, 1000000, 2400]), layer(0.38, 'Layer1', 0.10),
                         layer(0.6, 'Layer2', 0.04), kit.far_grass()])


def main():
    write_plan()
    triggers, reactions = signals()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Rancho de Tavera',
        Chapter=dict(Place='Rancho de Tavera', Date='14 y 15 de abril de 1895', Epigraph='Subir lomas hermana hombres.',
                     Carries=['backpack', 'revolver', 'rope', 'lantern', 'compass'], SignatureInk='ocre', CardSeconds=4.4, CombatEnabled=True, Next='L6'),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (3300, 6300, 9700, 11700, 14700, 17500, 19400, 22000, 24100)],
        TopY=-1700, Haze='#EFE7D6', DeathY=1470, CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Reveals=[dict(From=8800, To=10500, Zoom=0.6, Reach=900), dict(From=14200, To=15300, Zoom=0.6, Reach=900), dict(From=16900, To=18100, Zoom=0.55, Reach=900),
                 dict(From=21200, To=22400, Zoom=0.6, Reach=900)],
    )
    treads = kit.ground(level, [PLAN], 790)
    p = kit.Place(level)
    level['WorldObjects'] += tacre(p)
    level['WorldObjects'] += climb(p, 'loma', 3300, 9200) + lechero(p) + crest_one(p)
    level['WorldObjects'] += climb(p, 'saddle', 10500, 15100, offset=2) + [p.behind('saddle ceiba', 11250, 'BP090CEIBA', 0.8),
                                                                           p.behind('saddle yagruma', 11850, 'BP091YAGRUMA', 0.84, True),
                                                                           p.behind('crest two palm', 14700, 'Palm06', 0.92)]
    level['WorldObjects'] += climb(p, 'third', 15200, 17800, offset=5) + [p.on_line('third flowers', 17250, 'BP075FLOWERBUSH', Passable=True),
                                                                          kit.creature('third zunzun', 'Perch', 17300, round(p.ground(17300) - 120), 'BP074ZUNZUN',
                                                                                       Scale=0.9, Frames=2, Hovers=True, Startle=140, Pace=380)]
    level['WorldObjects'] += sao(p) + descent(p) + rancho(p) + wild(p)
    level['WorldObjects'] += treads
    kit.write(level, 'L5')


main()
