"""L8's backdrop, the ride to La Mejorana (folder 0015; CHAPTERS_PLAN.md, DIARIO.md 1 to 5 May): the coffee country behind Santiago
in the morning, the sierra high and blue in the north with royal palms on its nearer crests, rounded green lomas of cafetal and monte,
a casa de tabaco far off on a slope and, at the far end of the valley, an ingenio's chimney (La Mejorana's, where he is riding). Between
them in the level, the rows of trees he drew in pen for 0001 (Layer1 and Layer2 there, borrowed by name). Inside the casa de tabaco:
the dim of the barn (LayerIn0) and its far side (LayerIn1), boards with the day in their cracks, horcones, the tiers hung far off.
Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L8
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, crowns, scatter, sky_card
import landscape as L
from backdrop_l7 import chimney

FOLDER = '0015'
FADES = {'Layer0': 0.22, 'Layer1': 0.10, 'Layer2': 0.04, 'LayerIn0': 0.0, 'LayerIn1': 0.12}


def sky():
    layer = Layer('Layer0', 768, 'Morning over the coffee country behind Santiago: the sky in strokes, the sierra high and blue to the north, green lomas under it.')
    sky_card(layer, 50911, horizon=380, top=0.28)
    rnd = np.random.default_rng(50912)
    far = layer.card('papel', 50913)
    a = Wave(rnd, 250, ((1, 30), (2, 26), (5, 16)), (6, 70, 6.0), [peak(x, rnd.uniform(120, 200), rnd.uniform(320, 560)) for x in scatter(rnd, 4, 1100)])
    far.ridge(a, lo=0.08, hi=0.5, fall=90, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    mid = layer.card('gris', 50914)
    b = Wave(rnd, 330, ((1, 22), (3, 26), (7, 12)), (8, 70, 5.0), [peak(x, rnd.uniform(60, 110), rnd.uniform(260, 420)) for x in scatter(rnd, 6, 700)])
    mid.ridge(b, lo=0.08, hi=0.58, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    mid.canopy(b, size=5, depth=100, lo=0.06, hi=0.32, density=0.5, width=0.55)
    near = layer.card('turquesa', 50915)
    c = Wave(rnd, 410, ((2, 24), (5, 16), (9, 8)), (10, 80, 4.0), [crowns(rnd, 14, rise=0.32)])
    near.ridge(c, lo=0.04, hi=0.55, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(c, size=7, depth=140, lo=0.06, hi=0.35, density=0.7, width=0.55)
    for x in scatter(rnd, 16, 240):
        h = rnd.uniform(26, 44)
        near.feature(x, h * 0.4, L.royal_palm(rnd, x, c.at(x) + rnd.uniform(2, 8), h, rnd.uniform(-0.03, 0.03)))
    return layer


def lomas():
    layer = Layer('Layer1', 960, 'The lomas of cafetal and monte, royal palms on them, a casa de tabaco on a slope and an ingenio chimney at the end of the valley.')
    rnd = np.random.default_rng(50921)
    for i, (base, swell, hi) in enumerate(((430, 30, 0.45), (520, 24, 0.5), (610, 18, 0.55))):
        w = Wave(rnd, base, ((1, swell), (3, swell * 0.8), (6, swell * 0.5)), (8, 60, 4.0), [crowns(rnd, 11 + 3 * i, rise=0.3)])
        card = layer.card('turquesa' if i != 1 else 'gris', 50922 + 10 * i)
        card.ridge(w, lo=0.04, hi=hi, fall=80, slope=0.9, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.62, angle=66)
        card.canopy(w, size=6 + 2 * i, depth=200, lo=0.06, hi=0.4, density=0.65, width=0.6)
        for x in scatter(rnd, 9 - 2 * i, 260):
            h = rnd.uniform(60, 100) * (1 + i * 0.3)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 16), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 7, 300):
            h = rnd.uniform(40, 70) * (1 + i * 0.3)
            card.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
        if i == 1:
            houses = layer.card('papel', 50951)
            for x in scatter(rnd, 2, 2000):
                hw = rnd.uniform(70, 96)
                houses.feature(x, hw * 1.4, L.house(rnd, x - hw / 2, w.at(x) + 6, hw, hw * 0.9, 'thatch'))
            mill = layer.card('brown', 50952)
            for x in scatter(rnd, 1, 3000):
                mill.feature(x, 160, chimney(rnd, x, w.at(x) + 8, rnd.uniform(130, 160)))
    return layer


def potrero():
    layer = Layer('Layer2', 960, 'The near potreros: rolling grass, royal palms big over it, guásimas and a ceiba standing alone.')
    rnd = np.random.default_rng(50931)
    for i, (base, swell, hi) in enumerate(((560, 22, 0.5), (660, 16, 0.55))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 12 + 4 * i, rise=0.3)])
        green = layer.card('turquesa', 50932 + i * 10)
        green.ridge(w, lo=0.04, hi=hi, fall=90, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.grass(w, spacing=[10, 22], clump=[4, 8], height=[8, 18], lean=0.3)
        for x in scatter(rnd, 7 - i, 300):
            h = rnd.uniform(140, 210) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 20), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 4, 500):
            h = rnd.uniform(70, 110) * (1 + i * 0.3)
            green.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
    return layer


#--- Inside the casa de tabaco: shown once he is through the doorway, cut at the east gable. The floor is about here in the layers.
FLOOR = 600


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def barn_dark():
    layer = Layer('LayerIn0', 768, 'Inside the casa de tabaco: the warm dim under the guano.')
    layer.card('brickdark', 50961).op({'Op': 'sky', 'Horizon': 768, 'Top': 0.8})
    return layer


def fringe(rnd, x0, x1, top, depth):
    """A tier hung far off: the leaves' fringe as strokes down from the rail, its foot the leaves' tips in a ragged edge."""
    xs = np.arange(x0, x1 + 1, 7.0)
    tips = [L.r1([x, top + depth * rnd.uniform(0.7, 1.05)]) for x in xs]
    region = [L.r1([x0, top]), L.r1([x1, top])] + tips[::-1]
    return [{'Op': 'hatch', 'Region': region, 'Angle': 90, 'Spacing': 2.2, 'Lo': 0.3, 'Hi': 0.8},
            {'Op': 'outline', 'Points': tips, 'Width': 0.9, 'Weight': 0.8},
            {'Op': 'tube', 'Spine': [L.r1([x0, top]), L.r1([x1, top])], 'Width': 8, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.6}]


def barn_side():
    """The barn's far side: boards with the day thin in their cracks, the horcones and the rails between them, the tiers hung off them
    up into the dark, yellowing low and cured brown high."""
    layer = Layer('LayerIn1', 900, 'Inside the casa de tabaco: the far side of boards and the day in their cracks, horcones, rails, the tiers hung far off.')
    rnd = np.random.default_rng(50971)
    wall = layer.card('bark', 50972)
    wall.ridge(Wave(rnd, -40, ((1, 0),), (2, 3, 0.1)), lo=0.3, hi=0.65, fall=900, slope=0.5, spacing=3.0, crest=0.0, crest_weight=0.0, width=0.5, angle=88)
    light = layer.card('colonial', 50973)
    x = 0.0
    while x < P:
        y0 = rnd.uniform(80, 260)
        light.feature(x, 4, [{'Op': 'fill', 'Points': [L.r1([x - 0.7, y0]), L.r1([x + 0.7, y0]), L.r1([x + 0.5, FLOOR - 20]), L.r1([x - 0.5, FLOOR - 20])]}])
        layer.glows.append((x, (y0 + FLOOR) / 2, 30, (240, 214, 150), 0.12))
        x += rnd.uniform(26, 60)
    posts = layer.card('brown', 50974)
    step = P / 16
    for k in range(16):
        cx = k * step
        posts.feature(cx, 30, [{'Op': 'tube', 'Spine': [L.r1([cx, FLOOR + 10]), L.r1([cx, -20])], 'Width': 22, 'Style': 'groove', 'Ribs': 0.5, 'Bands': [0.3, 0.7], 'Hi': 0.6},
                               {'Op': 'port', 'At': L.r1([cx, 340]), 'R': 7, 'Ribbed': True}])
    for row, (top, depth, paper) in enumerate(((90, 90, 'umber'), (220, 100, 'umber'), (350, 110, 'colonial'), (470, 100, 'colonial'))):
        card = layer.card(paper, 50980 + row)
        for k in range(16):
            card.feature(k * step + step / 2, step / 2 + 10, fringe(rnd, k * step + 14, (k + 1) * step - 14, top, depth))
    return layer


def layers():
    return [sky(), lomas(), potrero(), barn_dark(), barn_side()]
