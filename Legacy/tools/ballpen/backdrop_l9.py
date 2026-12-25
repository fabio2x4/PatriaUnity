"""L9's backdrop, La Mejorana on 5 May 1895 (folder 0019; CHAPTERS_PLAN.md "Proposed 2026-12-06", DIARIO.md 5 May): the valley of
Dos Caminos in the afternoon, the mountains blue to the south, clouds piling up over them for the rain that comes at night; the cane and
the potreros of the ingenio, its chimney and sheds, royal palms; nearer, mangos and guásimas and the bohíos of the batey. The day goes to a
stormy dusk (LayerDusk) as they ride on to sleep. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L9
"""
import numpy as np

from backdrop import Layer, Wave, peak, crowns, scatter, sky_card
import landscape as L
from backdrop_l7 import chimney, plain_band

FOLDER = '0019'
FADES = {'Layer0': 0.22, 'LayerDusk': 0.12, 'Layer1': 0.10, 'Layer2': 0.04}


def thunderheads(layer, paper, seed, n, base, height):
    """Clouds piled high over the mountains, flat underneath, for the rain at night."""
    rnd = np.random.default_rng(seed)
    clouds = layer.card(paper, seed)
    for x in scatter(rnd, n, 380):
        w = rnd.uniform(260, 520)
        clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(*base), w, rnd.uniform(*height), 0.6, 0.45))


def ranges(layer, far_paper, near_paper, seed):
    """The mountains south of the valley in two ranges, long and rounded, the nearer with monte on its crest."""
    rnd = np.random.default_rng(seed)
    far = layer.card(far_paper, seed + 1)
    a = Wave(rnd, 300, ((1, 30), (2, 24), (5, 14)), (6, 70, 5.0), [peak(x, rnd.uniform(90, 170), rnd.uniform(420, 700)) for x in scatter(rnd, 4, 1100)])
    far.ridge(a, lo=0.08, hi=0.5, fall=90, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    near = layer.card(near_paper, seed + 2)
    b = Wave(rnd, 390, ((1, 22), (3, 20), (7, 10)), (8, 70, 4.0), [peak(x, rnd.uniform(50, 100), rnd.uniform(300, 520)) for x in scatter(rnd, 6, 700)])
    near.ridge(b, lo=0.06, hi=0.58, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(b, size=5, depth=100, lo=0.06, hi=0.32, density=0.5, width=0.55)
    return b


def sky():
    layer = Layer('Layer0', 768, 'Afternoon over the valley of Dos Caminos: the sky in strokes, clouds piling up over the blue mountains to the south.')
    sky_card(layer, 51911, horizon=440, top=0.26, wisps=(330, 400))
    thunderheads(layer, 'papel', 51912, 6, (230, 300), (90, 170))
    ranges(layer, 'gris', 'turquesa', 51913)
    return layer


def dusk():
    """The storm coming at dusk: a low warm light under a lid of cloud, the mountains dark."""
    layer = Layer('LayerDusk', 768, 'Dusk over La Mejorana: the rain coming, a lid of dark cloud over a low warm light, the mountains gone dark.')
    layer.card('dusk', 51951).op({'Op': 'sky', 'Horizon': 440, 'Top': 0.5})
    thunderheads(layer, 'fog', 51952, 9, (160, 260), (120, 220))
    ranges(layer, 'duskfar', 'dusknear', 51953)
    layer.glows.append((2600, 420, 520, (240, 200, 150), 0.25))
    return layer


def valley():
    layer = Layer('Layer1', 960, "The ingenio's land: bands of cane on the flat, potreros, royal palms, the chimney and its sheds, bohíos.")
    rnd = np.random.default_rng(51921)
    w = plain_band(layer.card('lime', 51922), rnd, 520, 10, 0.45, [16, 30])
    mill = layer.card('brown', 51923)
    for x in scatter(rnd, 2, 2400):
        mill.feature(x, 200, chimney(rnd, x, w.at(x) + 6, rnd.uniform(150, 190)))
    houses = layer.card('papel', 51924)
    for x in scatter(rnd, 4, 1000):
        hw = rnd.uniform(60, 90)
        houses.feature(x, hw * 1.4, L.house(rnd, x - hw / 2, w.at(x) + 8, hw, hw * 0.85, 'thatch'))
    pasture = layer.card('turquesa', 51925)
    p = Wave(rnd, 600, ((2, 16), (5, 10), (9, 5)), (10, 50, 2.0), [crowns(rnd, 14, rise=0.25)])
    pasture.ridge(p, lo=0.04, hi=0.5, fall=80, slope=0.9, spacing=2.9, crest=1.0, crest_weight=0.8, width=0.62, angle=64)
    pasture.grass(p, spacing=[10, 22], clump=[4, 8], height=[6, 14], lean=0.3)
    for x in scatter(rnd, 12, 260):
        h = rnd.uniform(90, 140)
        pasture.feature(x, h * 0.4, L.royal_palm(rnd, x, p.at(x) + rnd.uniform(6, 16), h, rnd.uniform(-0.04, 0.04)))
    for x in scatter(rnd, 6, 400):
        h = rnd.uniform(60, 90)
        pasture.feature(x, h, L.tree(rnd, x, p.at(x) + rnd.uniform(4, 12), h))
    return layer


def batey():
    layer = Layer('Layer2', 960, 'The near potreros round the batey: rolling grass, mangos and guásimas, royal palms big over them.')
    rnd = np.random.default_rng(51931)
    for i, (base, swell, hi) in enumerate(((580, 18, 0.5), (680, 14, 0.55))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 12 + 4 * i, rise=0.3)])
        green = layer.card('turquesa' if i == 0 else 'verde', 51932 + i * 10)
        green.ridge(w, lo=0.04, hi=hi, fall=90, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.grass(w, spacing=[10, 22], clump=[4, 8], height=[8, 18], lean=0.3)
        for x in scatter(rnd, 6 - i, 320):
            h = rnd.uniform(150, 220) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 20), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 5, 460):
            h = rnd.uniform(80, 120) * (1 + i * 0.3)
            green.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
    return layer


def layers():
    return [sky(), dusk(), valley(), batey()]
