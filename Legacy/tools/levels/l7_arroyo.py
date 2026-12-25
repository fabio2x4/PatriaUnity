"""Arroyo Hondo, the first stretch of L7 (CHAPTERS_PLAN.md 2026-12-04, DIARIO.md 25 April 1895, "Jornada de guerra"), laid by l7.py in
front of the cañaveral, which starts at WIDTH. The fight is heard, never fought: José Maceo and Periquito Pérez against Copello's column,
out of sight; the shots strike the trunks and the ground near him.

West to east, in the game's x:
- 0-2000 the monte: "Las espinas nos tajaban. Los bejucos nos ahorcaban y azotaban." Marabú, aroma and thorns on his line and behind,
  lianas hanging in front.
- 2000-2980 the arroyo hondo: a deep bed, waded to the waist, bagás and caña brava on its banks.
- 2980-4800 the wood of jigüeras (tools/ballpen/arroyo.py), their gourds emptied on the ground. At eleven, "redondo tiroteo".
- 4800-5600 the stain on the path, and his line about it.
- 5600-6400 the monte thinning toward the cane; the plane narrows to the cañaveral's tread.
Ground BP1364-BP1375 from the plan art/ballpen/plans/L7_arroyo.json:
    py tools/levels/l7.py
    py tools/ballpen/build.py <the BP1364-BP1375 ground pieces> --register
"""
import json

import numpy as np

import kit
import plane

WIDTH = 6400
W, PIECES = 1600, 4
N = 1364
PLAN = kit.plan('L7_arroyo')
#--- The walk line through these points, eased by a monotone cubic; it meets the cañaveral's line (693 at its x 0) at WIDTH.
CONTROL = [(0, 690), (500, 688), (900, 676), (1300, 682), (1700, 690), (2000, 690), (2280, 764), (2700, 766), (2980, 690), (3300, 686),
           (3900, 680), (4500, 688), (5100, 694), (5700, 690), (WIDTH, 693)]
#--- The arroyo, "hondo": its bed this far under the water, about his waist.
FORD = (2000, 2980)
WATER_Y = 700
#--- The cañaveral's tread (l7.py), which the plane narrows to over the last stretch.
CANE_TREAD = (34, 42)

STRETCHES = [(0, 'the monte of thorns'), (2000, 'the arroyo'), (2980, 'the jigüeras'), (4800, 'the stain on the path'), (5600, 'toward the cane')]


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
    """Deep, but across the arroyo, where the water cuts over his line, and toward the cane, where it meets the cañaveral's old tread."""
    far, near = plane.FAR, plane.NEAR
    sf, sn = plane.STRIP
    a, b = FORD
    return plane.Plane([(0, far, near), (a - 60, far, near), (a + 60, sf, sn), (b - 60, sf, sn), (b + 60, far, near), (5600, far, near),
                        (WIDTH, *CANE_TREAD)])


#--- The tread's far edge takes a share of the land behind it (0001's rows: verge.land at the far edge) and tussocks; the verge is laid in l7.py.
VERGE = dict(Land=[117, 126, 87], Blend=0.3)


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = k * W
        mid = x0 + W / 2
        wet = FORD[0] < x0 + W and FORD[1] > x0
        pieces.append(dict(Stem=f'AH{chr(65 + k)}', Word='EARTH', Id=f'the arroyo ground {k}', Note=f'L7, Arroyo Hondo: {stretch(mid)}.',
                           Line=[[x, round(line_y(x0 + x))] for x in range(0, W + 1, 100)], Paper='umber', Tread={'Paper': 'ocre'},
                           Ground={'Roots': 3}, **({'Grass': False} if wet else {}),
                           #--- Under the arroyo the bed comes near the world's bottom: drawn deeper, so its earth has room for its stones.
                           **({'Bottom': 960} if wet else {})))
    plan = the_plane().deepen(dict(X=0, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Pieces=pieces,
                                     Verge=VERGE))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    return PLAN


def arroyo_water():
    """The arroyo's water, from where the banks go under it down to the bed: Wade, so he walks across it to the waist."""
    a, b = FORD
    xs = [x for x in range(a, b + 1, 4) if line_y(x) > WATER_Y]
    x0, x1 = xs[0], xs[-1]
    bed = max(line_y(x) for x in xs)
    return {'kind': 'water', 'Id': 'arroyo hondo water', 'Position': [x0, WATER_Y], 'Size': [x1 - x0, round(bed - WATER_Y) + 20], 'Look': 'Clear', 'Hue': 'Green', 'Wade': True,
            'Shore': True, 'Current': 20, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}


def hung(id_, x, tex, depth, sway, low):
    """Hanging into the top of the frame from the canopy, its foot `low` down from the frame's top (the old framing; reframe keeps it)."""
    w, h = kit.size(tex)
    return kit.still(id_, x, low - h, tex, Depth=depth, Sway=sway, SwayPivot=[w // 2, 0])


def monte(p):
    """'Las espinas nos tajaban. Los bejucos nos ahorcaban y azotaban': the monte close round him, thorns at his feet, lianas in his face."""
    out = [p.behind('arroyo ceiba', 120, 'BP090CEIBA', 0.82), p.behind('arroyo bayahonda', 760, 'BP247BAYAHONDA', 0.9),
           p.behind('arroyo guasima', 1180, 'BP141GUASIMA', 0.86, True), p.behind('arroyo yagruma', 1640, 'BP091YAGRUMA', 0.8)]
    for k, (x, tex, depth) in enumerate(((380, 'BP495MARABU', 0.95), (980, 'BP587MARABUC', 0.94), (1420, 'BP496MARABUB', 0.95), (1830, 'BP495MARABU', 0.94))):
        out.append(p.behind(f'arroyo marabu back {k}', x, tex, depth, k % 2 == 1))
    for k, (x, tex) in enumerate(((560, 'BP497AROMA'), (840, 'BP132THORNS'), (1250, 'BP588MARABUD'), (1560, 'BP132THORNS'), (1760, 'BP497AROMA'))):
        out.append(p.on_line(f'arroyo thorns {k}', x, tex, Passable=True))
    for k, (x, depth, low) in enumerate(((300, 1.35, 300), (690, 1.4, 360), (1080, 1.3, 260), (1500, 1.38, 330), (1900, 1.32, 290))):
        out.append(hung(f'arroyo liana {k}', x, 'BP070LIANAFRONT', depth, 1.0 + 0.2 * (k % 2), low))
    out.append(p.front('arroyo fern', 1350, 'BP068TREEFERN', 1.3, 1.1, 640))
    return out


def arroyo(p):
    """The arroyo hondo: down its bank into the water to the waist and up the other, bagás high on both, caña brava."""
    out = [p.behind('arroyo baga 0', 1860, 'BP468BAGA', 0.9), p.behind('arroyo canas back', 2300, 'BP093CANASBACK', 0.86),
           p.behind('arroyo baga 1', 2820, 'BP468BAGA', 0.88, True),
           p.front('arroyo canas 0', 2080, 'BP092CANAS', 1.3, 1.2, 700), p.front('arroyo canas 1', 2760, 'BP092CANAS', 1.35, 1.2, 700)]
    out.append(arroyo_water())
    return out


#--- The jigüera on his line, whose trunk the shots strike (its trunk's middle in its picture: x 350).
SHOT_TREE = 3760
JIGUERAS = ((3020, 'BP1360JIGUERA', 0.88, False), (3460, 'BP1361JIGUERAB', 0.93, True), (4180, 'BP1360JIGUERA', 0.9, True), (4560, 'BP1361JIGUERAB', 0.86, False))


def jigueras(p):
    """The wood of jigüeras, the gourds the men emptied on the ground; one güira on his line, where the shots come in."""
    out = [p.behind(f'arroyo jiguera {k}', x, tex, depth, flip) for k, (x, tex, depth, flip) in enumerate(JIGUERAS)]
    out.append(p.on_line('arroyo jiguera line', SHOT_TREE - 350, 'BP1360JIGUERA', sink=10, Passable=True))
    out += [p.on_line('arroyo gourds 0', 3300, 'BP1362GOURDS', sink=12, Passable=True), p.on_line('arroyo gourds 1', 4380, 'BP1362GOURDS', sink=12, Passable=True)]
    out.append(p.front('arroyo canas 2', 4700, 'BP092CANAS', 1.32, 1.1, 700))
    return out


#--- Where the monte's rows of trees give way to the cane plain behind: the cut falls behind the trunk of a ceiba on his line (its trunk's
#--- middle at x 375 of its picture), so the backdrop's edge never shows.
SEAM = 5880
SEAM_TRUNK = 375
#--- 0001's two rows of trees, as L8 borrows them (backdrop_l8.py), over the monte in place of the near cane plain.
ROWS = [dict(ScrollRate=0.6, TexturesNames=[f'0001\\Layer1_{k}' for k in range(3)], Type='Top', Scale=0.62, StretchToDesignWidth=False,
             Fade=0.08, Lift=-76, Cut=[0, SEAM]),
        dict(ScrollRate=0.72, TexturesNames=[f'0001\\Layer2_{k}' for k in range(3)], Type='Top', Scale=0.72, StretchToDesignWidth=False,
             Fade=0.03, Lift=18, Cut=[0, SEAM])]


def monte_rows(level):
    """The monte's horizon: the near cane plain (Layer2) starts at SEAM, and 0001's rows of trees stand in front of the far plain up to it."""
    layers = level['BackGroundList']
    for layer in layers:
        if layer['TexturesNames'][0] == 'Layer2_0' and layer.get('Cut', [None])[0] == 0:
            layer['Cut'] = [SEAM] + layer['Cut'][1:]
    at = next(i for i, l in enumerate(layers) if l['TexturesNames'][0] == 'Layer1_0' and l.get('Cut', [None])[0] == 0) + 1
    level['BackGroundList'] = layers[:at] + ROWS + layers[at:]


def edge(p):
    """The monte thinning toward the cane: a guásima, marabú, a bromelia; the ceiba at the seam on his line; the cañaveral's own ceiba
    stands just past WIDTH."""
    out = [p.behind('arroyo guasima east', 5600, 'BP141GUASIMA', 0.86), p.behind('arroyo marabu east', 5300, 'BP587MARABUC', 0.95),
           p.on_line('arroyo ceiba seam', SEAM - SEAM_TRUNK, 'BP090CEIBA', sink=10, Passable=True)]
    out += [p.on_line('arroyo marabu line', 5960, 'BP496MARABUB', Passable=True), p.on_line('arroyo bromelia', 6200, 'BP053BROMELIA', Passable=True)]
    out.append(hung('arroyo liana east', 5480, 'BP070LIANAFRONT', 1.34, 1.1, 280))
    return out


def stain(p):
    """'¿cómo no me inspira horror, la mancha de sangre que vi en el camino?': flat on the plane's near half, a little under his line.
    Laid after the treads, so the near tread does not cover it."""
    x = 5040
    return kit.still('arroyo stain', x, round(p.ground(x + 90)) + 2, 'BP1363STAIN', Passable=True)


#--- The diary over the walk, where it happened (DIARIO.md, 25 April): x, signal, line.
CAPTIONS = [
    (420, 'arroyo.thorns', 'Las espinas nos tajaban. Los bejucos nos ahorcaban y azotaban.'),
    (4960, 'arroyo.stain', '¿Cómo no me inspira horror, la mancha de sangre que vi en el camino?'),
]
SHOTS_AT = 3380
#--- The shots, after the trigger: seconds, where (x, y over the ground there; None at the trunk), and how hard the view shakes.
SHOTS = [(0.8, None, 2), (1.5, 3940, 1), (2.1, None, 3), (3.4, 3600, 1), (4.2, None, 2), (4.9, 4120, 1)]


def fight(p):
    """At eleven, 'redondo tiroteo': the shots come in through the trees, splinters off the güira's trunk on his line and earth off the
    ground near him; the closest makes him flinch. Then the boy and the old man."""
    trunk_x = SHOT_TREE
    trunk_y = round(p.ground(trunk_x)) - 110
    triggers = [dict(Position=[SHOTS_AT, -2000], Size=[120, 3200], OnEnter='arroyo.shots', Once=True)]
    reactions = [dict(On='arroyo.shots', Text='A las once, redondo tiroteo.', TextSeconds=4.0, Voice='Diary')]
    emitters = []
    for k, (t, x, shake) in enumerate(SHOTS):
        signal = f'arroyo.shot.{k}'
        reactions.append(dict(On='arroyo.shots', Delay=t, Publish=signal))
        reactions.append(dict(On=signal, Shake=shake, **({'Flinch': True} if k == 2 else {})))
        at = [trunk_x + (-14 if k % 2 else 12), trunk_y - 30 * (k % 3)] if x is None else [x, round(p.ground(x)) - 6]
        emitters.append(dict(Name=f'the shot {k}', Position=at, Shape='Smoke', DurationMs=700, Interval=[8, 16], VelocityX=[-0.9, 0.9], VelocityY=[-1.4, -0.4],
                             RotationSpeed=[-0.02, 0.02], Acceleration=[0, 0.05], Drag=0.95, FadeIn=False, FadeOut=True, ScaleFrom=0.12, ScaleTo=0.35,
                             ScaleStartMs=0, Opacity=200, BurstsOn=signal))
    reactions += [dict(On='arroyo.shots', Delay=6.0, Text='¡Qué bonito es un tiroteo de lejos!', TextSeconds=3.5, Voice='Diary'),
                  dict(On='arroyo.shots', Delay=9.8, Text='Más bonito es de cerca.', TextSeconds=3.5, Voice='Diary')]
    return triggers, reactions, emitters


def signals():
    triggers, reactions = [], []
    for x, signal, line in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=4.5 if len(line) < 70 else 6.0, Voice='Diary'))
    return triggers, reactions


def lay(level):
    """Lays the stretch from x 0 into a level whose cañaveral already stands from WIDTH: its ground at the head, its drawings, water,
    treads and the stain after everything; its signals and the fight's bursts. Returns the checkpoints it adds."""
    treads = kit.ground(level, [write_plan()], 790)
    monte_rows(level)
    p = kit.Place(level)
    objects = []
    for part in (monte, arroyo, jigueras, edge):
        objects += part(p)
    level['WorldObjects'] += objects + treads + [stain(p)]
    t, r = signals()
    ft, fr, fe = fight(p)
    level['Triggers'] = t + ft + level['Triggers']
    level['Reactions'] = r + fr + level['Reactions']
    level['Emitters'] = fe + level.get('Emitters', [])
    steep = max(abs(line_y(x + 20) - line_y(x)) / 20 for x in range(0, WIDTH - 20, 20))
    print(f'  arroyo: steepest pitch {steep:.2f}')
    return [[x, round(line_y(x)) - 175] for x in (1600, 3200, 4800)]
