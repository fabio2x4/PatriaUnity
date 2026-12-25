"""Builds L6, la Loma de Pavano (Fabio, 2026-12-06: "aggressive green mountains, pits, peaks, sporadic falling rocks, rolling down rocks,
dust, packets of dust and small rocks. Wind sound"; DIARIO.md, 18 April), played as Gómez. Writes PMGuanabo2x4/Content/Levels/L6.json
whole, and the ground's plan art/ballpen/plans/L6_pavano.json.

West to east, in the game's x:
- 0-1800 the río Jobo, "por altas lomas pasamos 6 veces el río Jobo": one ford to the waist; on the bank past it a patch of guao across the
  path, low in the ground until he nears it, when it comes up at him and his machete cuts it down in two blows (the Thicket creature,
  tools/ballpen/plants.py; moved here from L12 on 2026-12-10, Fabio).
- 1800-5600 the first climb, steep, a pit in it, to the first tooth (5600).
- 5600-9100 down into the gorge and up the Pomalito (9100), "con el Pomalito en lo alto".
- 9100-12000 the ridge: pits and teeth one after another.
- 12000-14000 the cumbre (13300) and its naranja, "en la cumbre la vista de naranja de China".
- 14000-16000 down to the clearing at dusk, where the chapter ends on the night: "La noche bella no deja dormir".
The loma sheds stones all along (WorldObjects/Creatures/Rockfall.cs): rocks now and then from over the view after a trickle of grit,
boulders rolling off the PEAKS, grit down the slopes, packets of dust the wind lifts; and the wind is heard (Chapter.Wind, tools/audio/wind.py).
Art: backdrop_l6.py (0018), tools/ballpen/rockfall.py (BP1433-BP1436), the ground BP1437 on. Run:
    py tools/levels/l6.py
    py tools/ballpen/build.py <the ground pieces it prints> --register
"""
import json

import numpy as np

import kit
import plane

AT, PIECES, W = 0, 10, 1600
END = AT + PIECES * W
N = 1437
PLAN = kit.plan('L6_pavano')
FOLDER = '0018'
GOMEZ = 'SS004GOMEZ'
DUSK_FROM = 12800

#--- The walk line through these points (x, y), eased by a monotone cubic: steep climbs, sharp teeth, pits between them.
CONTROL = [(0, 690), (550, 690), (800, 766), (1150, 768), (1450, 690), (1800, 680), (2400, 420), (2700, 380), (3100, 180), (3350, 150), (3700, 330),
           (3950, 340), (4300, 150), (4800, -80), (5200, -260), (5550, -430), (5650, -430), (6100, -200), (6700, 60), (6900, 90), (7100, 80),
           (7600, -160), (8200, -430), (8700, -640), (9050, -700), (9150, -700), (9500, -520), (9800, -420), (10000, -430), (10400, -640),
           (10650, -760), (10750, -755), (11100, -580), (11350, -500), (11550, -510), (12000, -760), (12500, -950), (13000, -1080),
           (13250, -1100), (13400, -1100), (13700, -1060), (14100, -880), (14600, -650), (15100, -530), (15600, -500), (END, -500)]
FORDS = [(550, 1450)]
WATER_Y = 700
#--- The teeth boulders roll off, x.
PEAKS = [5600, 9100, 10700, 13320]
#--- The pits, (x0, x1), where rolled stones come to rest and break.
PITS = [(3450, 4100), (6200, 7600), (9300, 10150), (10900, 11800)]

#--- The guao on the bank past the ford, a patch across his line: x, kind, scale, blows.
GUAO = [(1550, 'guao', 0.95, 1), (1655, 'guao green', 1.05, 2), (1765, 'guao', 1.0, 1)]

STRETCHES = [(0, 'the río Jobo'), (1800, 'the first climb'), (5600, 'the gorge and the Pomalito'), (9100, 'the ridge of teeth'),
             (12000, 'the cumbre'), (14000, 'down to the clearing')]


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
    """Deep everywhere but across the ford, where the river cuts over his line."""
    far, near = plane.FAR, plane.NEAR
    sf, sn = plane.STRIP
    spans = [(0, far, near)]
    for a, b in FORDS:
        spans += [(a - 60, far, near), (a + 60, sf, sn), (b - 60, sf, sn), (b + 60, far, near)]
    return plane.Plane(spans + [(END, far, near)])


#--- The tread's greens along the loma; the strip is never one green its whole length (Fabio, 2026-12-12: "too homogeneous"):
#--- silt and mud on the Jobo's banks, the earth scoured bare on the steep pitches, rock over every tooth, the ridge's grass dry,
#--- the cumbre's bright, the camp's trodden.
GREENS = ['verde', 'leaf', 'moss', 'leafdark']
BANK = (200, 450, 1550, 1950)
RIDGE_DRY = (9000, 9600, 11800, 12300)
CUMBRE = (12700, 13000, 13800, 14100)
CAMP = (14700, 15000, END, END + 300)


def ramp(x, a, b, c, d):
    """0 before a, rising to 1 by b, 1 to c, falling to 0 by d; eased."""
    def ease(t):
        t = min(1.0, max(0.0, t))
        return t * t * (3 - 2 * t)
    return ease((x - a) / (b - a)) * (1.0 - ease((x - c) / (d - c)))


def ground_kinds(wx):
    """How much of each kind of ground lies at world x: rock, bank, dry, camp, scoured, green, the cumbre's light (all eased)."""
    rock = max(ramp(wx, p - 420, p - 160, p + 160, p + 420) for p in PEAKS)
    steep = np.mean([abs(line_y(wx + d + 20) - line_y(wx + d - 20)) / 40 for d in (-120, 0, 120)])
    bank, dry, camp = ramp(wx, *BANK), ramp(wx, *RIDGE_DRY), ramp(wx, *CAMP)
    scour = float(np.clip((steep - 0.3) / 0.35, 0, 1)) * (1 - rock) * (1 - bank) * 0.8
    green = max(0.0, 1.0 - rock - bank - dry - camp - scour)
    return rock, bank, dry, camp, scour, green, ramp(wx, *CUMBRE)


def mixed(parts):
    mix = {}
    for weight, part in parts:
        for ink, w in part:
            mix[ink] = mix.get(ink, 0.0) + weight * w
    return [[i, round(w, 2)] for i, w in mix.items() if w > 0.01]


def tread_paper(x0):
    """The tread's paper stops, each drawn for its place in the world (kit.at), so two pieces agree past their join."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'tread')
        rock, bank, dry, camp, scour, green, top = ground_kinds(wx)
        stops.append([x, mixed([(rock, [['stonelight', 1.0], ['gris', float(rnd.uniform(0.4, 0.9))]]),
                                (bank, [['khaki', 1.0], ['brown', float(rnd.uniform(0.3, 0.7))]]),
                                (dry, [['olive', 1.0], ['khaki', float(rnd.uniform(0.3, 0.8))]]),
                                (camp, [['umber', 1.0], ['olive', float(rnd.uniform(0.4, 0.8))]]),
                                (scour, [['umber', 1.0], ['khaki', float(rnd.uniform(0.3, 0.6))]]),
                                (green, [['verde', 1.0], [GREENS[int(rnd.integers(len(GREENS)))], float(rnd.uniform(0.4, 1.3))],
                                         ['leaf', round(0.8 * top, 2)]])])])
    return stops


def path_paper(x0):
    """The trodden way along his line: earth through the grass, wet brown at the banks, bare rock over the teeth; drawn for its place."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'path')
        rock, bank, dry, camp, scour, green, top = ground_kinds(wx)
        soil = 1.0 - rock - bank
        stops.append([x, mixed([(rock, [['stonedark', 0.7], ['gris', 1.0]]), (bank, [['brown', 1.0], ['nave', float(rnd.uniform(0.2, 0.5))]]),
                                (max(0.0, soil), [['brown', 1.0], ['umber', float(rnd.uniform(0.4, 0.8))], ['olive', float(rnd.uniform(0.1, 0.4))]])])])
    return stops


#--- The plane in relief, as L10's: a ragged far edge, a lobed near rim over the earth's face, the trodden way, stones and tussocks
#--- across it; calm where the ford cuts across his line.
RELIEF = dict(Seed=1418, Far=56, Near=48, Lobe=90, Path=[16, 12], Tufts=60, TuftHeight=44, RimHeight=46, Stones=4, Puddles=0.3, Roots=6, BankStones=4,
              Prints=30, Calm=[dict(From=FORDS[0][0] - 150, To=FORDS[0][1] + 150, Edges=0.0, Path=0.0)])


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = AT + k * W
        mid = x0 + W / 2
        pieces.append(dict(Stem=f'PV{chr(65 + k)}', Word='EARTH', Id=f'the pavano ground {k}', Note=f'L6, Loma de Pavano: {stretch(mid)}.',
                           Line=[[x, round(line_y(x0 + x))] for x in range(0, W + 1, 100)], Paper='leafdark',
                           Tread={'Paper': 'verde', 'PaperStops': tread_paper(x0)}, Ground={'Roots': 2},
                           Path={'Paper': 'brown', 'PaperStops': path_paper(x0)},
                           **({'Grass': False} if any(a - 100 <= mid <= b + 100 for a, b in FORDS) else {}),
                           #--- Deeper where the ford is, or where the line runs so low that the relief's near rim would pass the world's foot.
                           **({'Bottom': 960} if any(a < x0 + W and b > x0 for a, b in FORDS) or max(line_y(x0 + x) for x in range(0, W + 1, 50)) > 600
                              else {})))
    plan = the_plane().deepen(dict(X=AT, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Relief=RELIEF, Pieces=pieces))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    steep = max(abs(line_y(x + 20) - line_y(x)) / 20 for x in range(0, END - 20, 20))
    print(f'  steepest pitch {steep:.2f}')


def fords():
    """The ford's water, from where the banks go under it, down to the bed: Wade, so he walks across it to the waist."""
    out = []
    for k, (a, b) in enumerate(FORDS):
        xs = [x for x in range(a, b + 1, 4) if line_y(x) > WATER_Y]
        x0, x1 = xs[0], xs[-1]
        bed = max(line_y(x) for x in xs)
        out.append({'kind': 'water', 'Id': f'jobo ford {k}', 'Position': [x0, WATER_Y], 'Size': [x1 - x0, round(bed - WATER_Y) + 20], 'Look': 'Clear', 'Hue': 'Green', 'Wade': True,
                    'Shore': True, 'Current': 40, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'})
    return out


#--- The trees on the loma, in turn (the diary's monte: cupey, paguá stands in by the yaya, majagua), and the rock that breaks through.
TREES = (('BP467CUPEY', 0.9), ('BP887YAYA', 0.86), ('BP888MAJAGUA', 0.92), ('BP467CUPEY', 0.84), ('BP468BAGA', 0.88), ('BP887YAYA', 0.9))
FLOOR = ('BP053BROMELIA', 'BP052FERN', 'BP054FLOWERS')
#--- The loma's own rocks (tools/ballpen/pavano.py), never FlipX'd: their light is drawn from the upper left.
ROCKS = ('BP1855LOMAROCKC', 'BP1853LOMAROCKA', 'BP1854LOMAROCKB')


def slopes(p, name, x0, x1, step=470, offset=0):
    """A stretch of the loma: trees behind his line in turn, outcrops of rock breaking through, plants along it, a fern swaying in front."""
    out = []
    for k, x in enumerate(range(x0, x1, step)):
        tex, depth = TREES[(k + offset) % len(TREES)]
        out.append(p.behind(f'{name} tree {k}', x, tex, depth, (k + offset) % 3 == 1))
    for k, x in enumerate(range(x0 + 240, x1, 900)):
        out.append(p.behind(f'{name} rock {k}', x, ROCKS[(k + offset) % len(ROCKS)], 0.95 + 0.02 * (k % 2)))
    for k, x in enumerate(range(x0 + 180, x1, 700)):
        out.append(p.on_line(f'{name} plant {k}', x, FLOOR[k % 3], Passable=True))
    for k, x in enumerate(range(x0 + 300, x1, 1900)):
        out.append(p.front(f'{name} front {k}', x, ('BP068TREEFERN', 'BP069MALANGA')[k % 2], 1.28, 1.1, 640 if k % 2 == 0 else 180))
    return out


def jobo(p):
    """The río Jobo below the loma: bagás high on its banks, caña brava."""
    out = []
    for k, (x, depth, flip) in enumerate(((380, 0.9, False), (1300, 0.86, True), (1750, 0.9, False))):
        out.append(p.behind(f'jobo baga {k}', x, 'BP468BAGA', depth, flip))
    out += [p.behind('jobo canas back', 1500, 'BP093CANASBACK', 0.86), p.front('jobo canas', 980, 'BP092CANAS', 1.3, 1.2, 700)]
    out += kit.patch('the guao', 'pavano.guao', GUAO, line_y)[0]
    return out + fords()


def cumbre(p):
    """The cumbre: the naranja on top, a palm, a rock, the view."""
    out = [p.on_line('cumbre naranja', 13150, 'BP469ORANGETREE', sink=10, Passable=True), p.behind('cumbre palm', 13600, 'Palm05', 0.92, True)]
    return out + [p.behind('cumbre rock', 13850, 'BP1853LOMAROCKA', 0.96)]


#--- The camp the chapter ends at (Fabio, 2026-12-12: "no ending object. Gomez needs to basically touch the end of the screen"): the fire
#--- burning in the dusk, seen from far off; Martí standing by it, awake ("la noche bella no deja dormir"); A on the leaf bed lies Gómez
#--- down, and the night ends the chapter.
FIRE_X, MARTI_X, BED_X = 15200, 15060, 15380


def clearing(p):
    """The clearing on the slope where they camp at dusk: the fire lit, Martí by it, the beds of leaves."""
    lx, ly = 75, 40
    return [p.on_line('clearing fire', FIRE_X, 'BP571FIREPITLIT', Passable=True, Glow=420, GlowStrength=1.0, GlowAt=[lx, ly], GlowColor='#FFA854', Flame=74,
                      FlameAt=[75, 90]),
            kit.creature('marti at the fire', 'Leader', MARTI_X, round(line_y(MARTI_X)), 'SS003MARTI', FlipX=True),
            p.on_line('clearing leaf bed 0', BED_X, 'BP466LEAFBED', Passable=True),
            p.on_line('clearing leaf bed 1', 15680, 'BP466LEAFBED', Passable=True), p.behind('clearing palm', 15500, 'Palm02', 0.9)]


def wild(p):
    """The loma's own (BEATS_PLAN.md, 2026-12-15), round the rockfall: a nest low on the first climb past its pit, so the wasps chase him up
    the steep pitch with stones coming down; jíbaros on the gorge floor past the Pomalito, stones before them; a jabalí on the cumbre."""
    g = p.ground
    out = [kit.stones('climb stones', 2700, round(g(2750)) - 40)]
    tree = p.on_line('climb guayacan', 4420, 'BP240GUAYACAN', sink=10, Passable=True)
    out += [tree, kit.nest('climb nest', tree, 0.45)]
    out.append(kit.stones('gorge stones', 7750, round(g(7800)) - 40))
    out += kit.jibaros('gorge jibaro', (8250, 8400), g, 7650, 9000)
    out.append(kit.jabali('cumbre jabali', 12600, round(g(12600)), 12150, 13150))
    return out


def rockfall():
    return [kit.creature('the loma sheds stones', 'Rockfall', 1800, round(line_y(1800)), 'BP1433ROCKFALLA', MinX=1800, MaxX=14600, Pace=5.5, Damage=10,
                         Peaks=PEAKS)]


CAPTIONS = [
    (700, 'jobo.ford', 'Por altas lomas pasamos 6 veces el río Jobo.'),
    (2000, 'pavano.climb', 'Subimos la recia loma de Pavano, con el Pomalito en lo alto.'),
    (12900, 'pavano.cumbre', 'Y en la cumbre la vista de naranja de China.'),
]


def signals():
    triggers, reactions = [], []
    for x, signal, line in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=4.5, Voice='Diary'))
    #--- The guao: told as he comes out of the ford; each blow of the machete, and the last.
    triggers.append(dict(Position=[GUAO[0][0] - 350, -2000], Size=[120, 3200], OnEnter='pavano.guao', Once=True))
    reactions += [dict(On='pavano.guao', Text='Un guao cierra el paso: su leche quema la piel.', TextSeconds=4.5),
                  *kit.patch('the guao', 'pavano.guao', GUAO, line_y)[1]]
    #--- The camp: Martí seen at the fire as he comes into the clearing; A on the leaf bed lies him down and the night ends the chapter.
    triggers.append(dict(Position=[MARTI_X - 520, -2000], Size=[120, 3200], OnEnter='pavano.camp', Once=True))
    reactions.append(dict(On='pavano.camp', Text='Martí vela junto al fuego.', TextSeconds=3.5))
    gy = round(line_y(BED_X + 120))
    triggers.append(dict(Position=[BED_X, gy - 220], Size=[240, 240], OnUse='pavano.sleeps', Once=True))
    reactions += [dict(On='pavano.sleeps', LieDown=True),
                  dict(On='pavano.sleeps', Delay=0.8, Text='La noche bella no deja dormir. Silba el grillo; el lagartijo quiquiquea, y su coro le responde.',
                       TextSeconds=5.5, Voice='Diary'),
                  dict(On='pavano.sleeps', Delay=4.8, Fade=2.5, FadeHold=2.0), dict(On='pavano.sleeps', Delay=7.8, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    def layer(rate, name, fade, n=4, **span):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **span)
    return plane.lifted([layer(0.12, 'Layer0', 0.2), layer(0.12, 'LayerDusk', 0.1, Shown=[DUSK_FROM, 1000000, 2400]), layer(0.38, 'Layer1', 0.08),
                         layer(0.6, 'Layer2', 0.03), kit.far_grass()])


def main():
    write_plan()
    triggers, reactions = signals()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Loma de Pavano',
        Chapter=dict(Place='Loma de Pavano', Date='18 de abril de 1895', Epigraph='La noche bella no deja dormir.', Carries=['revolver', 'machete'], SignatureInk='turquesa',
                     CardSeconds=4.0, CombatEnabled=True, Next='L7', Player=GOMEZ, Dust=0.12, Wind=0.7),
        PlayerStart=[300, round(line_y(300)) - 168],
        #--- From the highest ground under the 40px spawn body, so a checkpoint on an uphill slope does not start inside it.
        Checkpoints=[[x, round(min(line_y(x + d) for d in range(0, 41, 4))) - 175] for x in (1900, 3300, 5000, 7000, 8900, 10500, 12100, 13500, 15000)],
        TopY=-1900, Haze='#E6ECD8', DeathY=1470, CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Reveals=[dict(From=5300, To=5900, Zoom=0.6, Reach=900), dict(From=8800, To=9400, Zoom=0.6, Reach=900), dict(From=10400, To=10950, Zoom=0.62, Reach=900),
                 dict(From=12900, To=13800, Zoom=0.5, Reach=1100)],
    )
    treads = kit.ground(level, [PLAN], 790)
    p = kit.Place(level)
    level['WorldObjects'] += jobo(p)
    level['WorldObjects'] += slopes(p, 'climb', 1900, 5500) + slopes(p, 'gorge', 5800, 9000, offset=2) + slopes(p, 'ridge', 9200, 12000, offset=4)
    level['WorldObjects'] += slopes(p, 'summit', 12100, 14000, step=560, offset=1) + cumbre(p) + slopes(p, 'down', 14100, 15000, offset=3) + clearing(p)
    level['WorldObjects'] += rockfall() + wild(p)
    level['WorldObjects'] += treads
    kit.write(level, 'L6')


main()
