"""L4's backdrop, the climb from Cajobabo to the Cueva de Juan Ramírez (folder 0012; DIARIO.md, 12 April): the Purial close now, in
ranges folded all round; the dry coastal hills they climb "por repechos", thorn scrub and cardones on umber; and the Tacre's valley
nearer, monte with royal palms. The far ranges are in the sky's own layer, which does not move up or down, so they stay
on the horizon as he climbs and the nearer land falls away under him. The day runs from the night at the house (LayerNight) to the
evening at the cave (LayerDusk), in the sky only. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L4
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, crowns, scatter, sky_card, night_card
import landscape as L

FOLDER = '0012'
FADES = {'Layer0': 0.22, 'LayerNight': 0.08, 'LayerDusk': 0.1, 'Layer1': 0.10, 'Layer2': 0.04}


def ranges(layer, far_paper, near_paper):
    """The Purial in three ranges, high and close, the nearest forested, a few royal palms standing up on its crest."""
    rnd = np.random.default_rng(40112)
    far = layer.card(far_paper, 40113)
    a = Wave(rnd, 220, ((1, 30), (2, 26), (5, 18)), (6, 70, 7.0), [peak(x, rnd.uniform(90, 140), rnd.uniform(240, 420)) for x in scatter(rnd, 4, 1000)])
    far.ridge(a, lo=0.08, hi=0.55, fall=80, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    b = Wave(rnd, 285, ((1, 24), (3, 28), (7, 14)), (8, 70, 7.0), [peak(x, rnd.uniform(50, 90), rnd.uniform(200, 320)) for x in scatter(rnd, 5, 800)])
    far.ridge(b, lo=0.1, hi=0.62, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near = layer.card(near_paper, 40114)
    c = Wave(rnd, 345, ((2, 24), (5, 18), (9, 10)), (10, 80, 5.0), [crowns(rnd, 16, rise=0.3)])
    near.ridge(c, lo=0.04, hi=0.55, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(c, size=7, depth=110, lo=0.06, hi=0.35, density=0.6, width=0.55)
    for x in scatter(rnd, 10, 300):
        h = rnd.uniform(26, 44)
        near.feature(x, h * 0.4, L.royal_palm(rnd, x, c.at(x) + rnd.uniform(2, 8), h, rnd.uniform(-0.03, 0.03)))
    #--- The foothills under them, forest then dry slopes: the nearer layers fall away as he climbs and leave these in view, never a bare foot.
    woods = layer.card(foot_papers.get(near_paper, 'turquesa'), 40115)
    d = Wave(rnd, 430, ((2, 20), (6, 14), (11, 8)), (12, 80, 4.0), [crowns(rnd, 14, rise=0.35)])
    woods.ridge(d, lo=0.06, hi=0.55, fall=90, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    woods.canopy(d, size=8, depth=260, lo=0.08, hi=0.42, density=0.7, width=0.58)
    dry = layer.card(foot_papers.get(far_paper, 'umber'), 40116)
    e = Wave(rnd, 560, ((2, 18), (5, 14), (9, 8)), (10, 60, 4.0), [crowns(rnd, 10, rise=0.25)])
    dry.ridge(e, lo=0.05, hi=0.55, fall=90, slope=0.9, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.62, angle=66)
    dry.canopy(e, size=6, depth=200, lo=0.06, hi=0.4, density=0.5, width=0.6)
    for x in scatter(rnd, 16, 200):
        h = rnd.uniform(26, 44)
        dry.feature(x, h * 0.5, L.cardon(rnd, x, e.at(x) + rnd.uniform(4, 16), h, int(rnd.integers(1, 4))))
    return a, b, c


#--- The foothills' papers by the light of each sky: by day forest and umber, by night and at dusk the night's and dusk's own.
foot_papers = {'gris': 'turquesa', 'papel': 'umber', 'nightnear': 'nightnear', 'nightfar': 'nightfar', 'dusknear': 'dusknear', 'duskfar': 'duskfar'}


def sky():
    layer = Layer('Layer0', 768, 'The day over the Purial: the sky in strokes with its clouds, three ranges close and high, folded all round.')
    sky_card(layer, 40111)
    ranges(layer, 'papel', 'gris')
    return layer


def night():
    layer = Layer('LayerNight', 768, 'Three in the morning at the house: stars, the moon going down, moonlit clouds, the same ranges by night.')
    night_card(layer, 40141, moon=(4300, 150, 18))
    ranges(layer, 'nightfar', 'nightnear')
    return layer


def dusk():
    """Six in the evening at the cave: the sky's strokes on the dusk card, heavier overhead, clouds lit from under, the ranges dark against it."""
    layer = Layer('LayerDusk', 768, 'Six in the evening at the cave: a warm sky, clouds lit from under, the ranges gone dark against it.')
    rnd = np.random.default_rng(40151)
    layer.card('dusk', 40151).op({'Op': 'sky', 'Horizon': 330, 'Top': 0.45})
    clouds = layer.card('duskcloud', 40152)
    for n, ys, ws, hs, flat in ((5, (110, 160), (300, 500), (90, 140), 0.2), (9, (185, 225), (150, 300), (40, 70), 0.5)):
        for x in scatter(rnd, n, ws[0] * 1.2):
            w = rnd.uniform(*ws)
            clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(*ys), w, rnd.uniform(*hs), flat, 0.5))
    for x in scatter(rnd, 7, 600):
        w = rnd.uniform(220, 520)
        clouds.feature(x, w, L.wisp(rnd, x, rnd.uniform(250, 285), w, rnd.uniform(4, 8)))
    ranges(layer, 'duskfar', 'dusknear')
    #--- The sun just gone behind the ranges to the west, its light still on the air over them.
    layer.glows.append((900, 300, 420, (250, 214, 160), 0.35))
    return layer


def hills():
    layer = Layer('Layer1', 960, 'The dry coastal hills of Imías: umber slopes of thorn scrub, cardones on the skylines.')
    rnd = np.random.default_rng(40121)
    card = layer.card('umber', 40122)
    for base, swell, hi, fall, cacti, ch in ((330, 34, 0.45, 70, 26, (30, 50)), (450, 30, 0.5, 80, 20, (46, 76)), (580, 24, 0.55, 90, 14, (70, 110))):
        w = Wave(rnd, base, ((1, swell), (3, swell * 0.8), (6, swell * 0.5)), (8, 60, 5.0), [crowns(rnd, 12, rise=0.22)])
        card.ridge(w, lo=0.04, hi=hi, fall=fall, slope=0.9, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.62, angle=66)
        card.canopy(w, size=6, depth=fall * 2.4, lo=0.06, hi=0.4, density=0.45, width=0.6)
        for x in scatter(rnd, cacti, 50):
            h = rnd.uniform(*ch)
            card.feature(x, h * 0.5, L.cardon(rnd, x, w.at(x) + rnd.uniform(4, 22), h, int(rnd.integers(1, 4))))
        for x in scatter(rnd, cacti, 40):
            bw = rnd.uniform(*ch) * 0.8
            card.feature(x, bw, L.bush(rnd, x, w.at(x) + rnd.uniform(3, 20), bw, bw * 0.45, 0.08, 0.55))
    return layer


def valley():
    layer = Layer('Layer2', 960, "The Tacre's valley: monte on the near slopes, royal palms and big trees out of it.")
    rnd = np.random.default_rng(40131)
    for i, (base, swell, hi) in enumerate(((440, 30, 0.5), (560, 24, 0.55), (690, 18, 0.58))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 10 + 4 * i, rise=0.35)])
        green = layer.card('turquesa', 40132 + i * 10)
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
    return [sky(), night(), dusk(), hills(), valley()]
