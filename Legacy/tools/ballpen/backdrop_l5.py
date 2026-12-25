"""L5's backdrop, the three lomas from the Tacre to Tavera's rancho (folder 0014; DIARIO.md, 14 April; CHAPTERS_PLAN.md): the
mountains of Imías all round and high, "monte plegado a todo el rededor", forested to their crests with royal palms standing out of them;
nearer, the green slopes of the lomas they climb, yaya, majagua and cupey. The far ranges are in the sky's own layer, which does not move
up or down, so they stay on the horizon as he climbs. The day goes to dusk on the way down to the rancho (LayerDusk), in the sky only, and
on the dusk's crest the diary's last lines of the day, "una paloma y una estrella". Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L5
"""
import numpy as np

from backdrop import Layer, Wave, P, W, peak, crowns, scatter, sky_card
import landscape as L

FOLDER = '0014'
FADES = {'Layer0': 0.22, 'LayerDusk': 0.1, 'Layer1': 0.10, 'Layer2': 0.04}


def ranges(layer, far_paper, near_paper, foot_paper):
    """The sierra in three ranges, higher than the cave's and green to the top, royal palms on the nearest crest."""
    rnd = np.random.default_rng(50112)
    far = layer.card(far_paper, 50113)
    a = Wave(rnd, 200, ((1, 34), (2, 28), (5, 18)), (6, 70, 7.0), [peak(x, rnd.uniform(110, 170), rnd.uniform(260, 460)) for x in scatter(rnd, 5, 900)])
    far.ridge(a, lo=0.08, hi=0.55, fall=80, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    b = Wave(rnd, 268, ((1, 26), (3, 30), (7, 14)), (8, 70, 7.0), [peak(x, rnd.uniform(70, 120), rnd.uniform(220, 340)) for x in scatter(rnd, 6, 700)])
    far.ridge(b, lo=0.1, hi=0.62, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near = layer.card(near_paper, 50114)
    c = Wave(rnd, 330, ((2, 28), (5, 20), (9, 10)), (10, 80, 5.0), [crowns(rnd, 16, rise=0.32)])
    near.ridge(c, lo=0.04, hi=0.55, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(c, size=7, depth=120, lo=0.06, hi=0.35, density=0.7, width=0.55)
    for x in scatter(rnd, 14, 260):
        h = rnd.uniform(26, 46)
        near.feature(x, h * 0.4, L.royal_palm(rnd, x, c.at(x) + rnd.uniform(2, 8), h, rnd.uniform(-0.03, 0.03)))
    #--- The forested foothills under them: the nearer layers fall away as he climbs and leave these in view, never a bare foot.
    woods = layer.card(foot_paper, 50115)
    d = Wave(rnd, 420, ((2, 22), (6, 14), (11, 8)), (12, 80, 4.0), [crowns(rnd, 14, rise=0.35)])
    woods.ridge(d, lo=0.06, hi=0.55, fall=90, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    woods.canopy(d, size=8, depth=300, lo=0.08, hi=0.42, density=0.75, width=0.58)
    for x in scatter(rnd, 10, 400):
        h = rnd.uniform(30, 50)
        woods.feature(x, h * 0.4, L.royal_palm(rnd, x, d.at(x) + rnd.uniform(4, 12), h, rnd.uniform(-0.04, 0.04)))
    return c


def sky():
    layer = Layer('Layer0', 768, 'The day over the lomas of Imías: the sky in strokes with its clouds, the sierra in three ranges, green to the crests.')
    sky_card(layer, 50111)
    ranges(layer, 'papel', 'gris', 'turquesa')
    return layer


def star_and_dove(rnd, layer, crest):
    """'en lo alto de la cresta atrás, una paloma y una estrella': a star cut out of the dusk over the near crest, and a dove sitting on
    the crest under it, once every screen of the panorama so one pair is always in view at the rancho."""
    lights = layer.card('papel', 50161)
    birds = layer.card('dusknear', 50162)
    for k in range(4):
        x = k * W + W * 0.62 + rnd.uniform(-60, 60)
        y = crest.at(x)
        sx, sy, s = x + 18, y - 96, 3.2
        lights.feature(sx, 8, [{'Op': 'fill', 'Points': [L.r1([sx - s, sy]), L.r1([sx - s * 0.3, sy - s * 0.3]), L.r1([sx, sy - s * 2.2]), L.r1([sx + s * 0.3, sy - s * 0.3]),
                                                          L.r1([sx + s, sy]), L.r1([sx + s * 0.3, sy + s * 0.3]), L.r1([sx, sy + s * 2.2]), L.r1([sx - s * 0.3, sy + s * 0.3])]}])
        layer.glows.append((sx, sy, 26, (255, 238, 200), 0.45))
        #--- The dove on the crest, facing west, its tail up: a small dark shape against the lit sky.
        body = [[x - 9, y - 6], [x - 4, y - 11], [x + 4, y - 11], [x + 9, y - 8], [x + 15, y - 14], [x + 14, y - 6], [x + 4, y - 2], [x - 6, y - 2]]
        birds.feature(x, 20, [{'Op': 'form', 'Points': [L.r1(p) for p in body], 'Lo': 0.7, 'Hi': 1.0, 'Passes': 2, 'Width': 0.8},
                              {'Op': 'form', 'Points': [L.r1(p) for p in [[x - 10, y - 12], [x - 6, y - 15], [x - 3, y - 11], [x - 7, y - 8]]], 'Lo': 0.7, 'Hi': 1.0,
                               'Passes': 2, 'Width': 0.8}])


def dusk():
    """The way down to the rancho: the sky's strokes on the dusk card, clouds lit from under, the ranges dark against it, the star and the dove."""
    layer = Layer('LayerDusk', 768, 'Dusk over the lomas going down to Tavera\'s rancho: a warm sky, the ranges dark against it, a dove and a star on the crest.')
    rnd = np.random.default_rng(50151)
    layer.card('dusk', 50151).op({'Op': 'sky', 'Horizon': 330, 'Top': 0.45})
    clouds = layer.card('duskcloud', 50152)
    for n, ys, ws, hs, flat in ((5, (110, 160), (300, 500), (90, 140), 0.2), (9, (185, 225), (150, 300), (40, 70), 0.5)):
        for x in scatter(rnd, n, ws[0] * 1.2):
            w = rnd.uniform(*ws)
            clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(*ys), w, rnd.uniform(*hs), flat, 0.5))
    crest = ranges(layer, 'duskfar', 'dusknear', 'dusknear')
    star_and_dove(rnd, layer, crest)
    layer.glows.append((1200, 300, 420, (250, 214, 160), 0.35))
    return layer


def slopes():
    layer = Layer('Layer1', 960, 'The lomas they climb, green: forest on the slopes, yayas and cupeyes, royal palms on the skylines.')
    rnd = np.random.default_rng(50121)
    for i, (base, swell, hi) in enumerate(((330, 34, 0.45), (450, 28, 0.5), (580, 22, 0.55))):
        w = Wave(rnd, base, ((1, swell), (3, swell * 0.8), (6, swell * 0.5)), (8, 60, 5.0), [crowns(rnd, 12 + 3 * i, rise=0.3)])
        card = layer.card('turquesa' if i != 1 else 'gris', 50122 + 10 * i)
        card.ridge(w, lo=0.04, hi=hi, fall=80, slope=0.9, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.62, angle=66)
        card.canopy(w, size=7 + 2 * i, depth=200, lo=0.06, hi=0.4, density=0.7, width=0.6)
        for x in scatter(rnd, 9 - 2 * i, 240):
            h = rnd.uniform(60, 100) * (1 + i * 0.3)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 16), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 6, 300):
            h = rnd.uniform(40, 70) * (1 + i * 0.3)
            card.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
    return layer


def valley():
    layer = Layer('Layer2', 960, "The nearer lomas: monte to the skyline, royal palms and big trees standing out of it.")
    rnd = np.random.default_rng(50131)
    for i, (base, swell, hi) in enumerate(((440, 30, 0.5), (560, 24, 0.55), (690, 18, 0.58))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 10 + 4 * i, rise=0.35)])
        green = layer.card('turquesa', 50132 + i * 10)
        green.ridge(w, lo=0.04, hi=hi, fall=90, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.canopy(w, size=8 + 3 * i, depth=160, lo=0.06, hi=0.38, density=0.7, width=0.6)
        for x in scatter(rnd, 7 - i, 260):
            h = rnd.uniform(110, 170) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 20), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 5, 400):
            h = rnd.uniform(60, 100) * (1 + i * 0.3)
            green.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
    return layer


def layers():
    return [sky(), dusk(), slopes(), valley()]
