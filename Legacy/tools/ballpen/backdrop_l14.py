"""L14's backdrop, the Quinta de los Molinos in March 1899 (folder 0017; CHAPTERS_PLAN.md): the garden inside the city, greens only as
the end asks (Fabio, 2026-12-04: "multi tones green, happy, still icaic carteles look"). A spring sky in strokes with its clouds, the
city's roofs low and far beyond the trees; the garden's trees in rows, the palms and the ceibas standing out of them; nearer, the canopy
over the walks, bamboo arching. All on the level: the Quinta is in the city, no hills behind it (2026-12-04). Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L14
"""
import numpy as np

from backdrop import Layer, Wave, P, crowns, scatter, sky_card
import landscape as L
from backdrop_l13 import roofs

FOLDER = '0017'
FADES = {'Layer0': 0.2, 'Layer1': 0.1, 'Layer2': 0.04}


def sky():
    layer = Layer('Layer0', 768, 'A March morning over the Quinta: the sky in strokes, clouds, the city low and far over the trees, the garden\'s far rows.')
    sky_card(layer, 51711, horizon=430, top=0.22)
    rnd = np.random.default_rng(51712)
    clouds = layer.card('papel', 51713)
    for x in scatter(rnd, 6, 500):
        w = rnd.uniform(260, 460)
        clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(120, 220), w, rnd.uniform(70, 120), 0.3, 0.4))
    roofs(layer, ['stonelight', 'leafgrey'], 51720, 452, 0, (36, 60), towers=3, domes=1)
    far = layer.card('leafgrey', 51714)
    w = Wave(rnd, 470, ((3, 2),), (12, 40, 1.0), [crowns(rnd, 30, var=0.5, rise=0.45)])
    far.ridge(w, lo=0.04, hi=0.4, fall=60, slope=0.8, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.55, angle=66)
    far.canopy(w, size=6, depth=100, lo=0.05, hi=0.32, density=0.7, width=0.5)
    for x in scatter(rnd, 16, 200):
        h = rnd.uniform(40, 70)
        far.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(2, 8), h, rnd.uniform(-0.04, 0.04)))
    return layer


def garden():
    layer = Layer('Layer1', 960, "Over the garden wall the city's roofs and towers, the quinta's trees in rows before them on flat ground; palms standing out.")
    rnd = np.random.default_rng(51721)
    #--- The Quinta is in the city (Fabio, 2026-12-04: no mountains behind it): the roofs of the calzada's houses over the wall, on the level.
    roofs(layer, ['leafgrey', 'stonelight'], 51740, 470, 0, (70, 120), towers=3, domes=1)
    for i, (base, size, paper) in enumerate(((488, 70, 'leaf'), (560, 96, 'lime'))):
        #--- The ground under them level: no swell, only the crowns' own heads standing up out of the row.
        w = Wave(rnd, base, ((3, 2),), (10, 30, 1.0), [crowns(rnd, size, var=0.5, rise=0.55)])
        card = layer.card(paper, 51722 + 10 * i)
        card.ridge(w, lo=0.04, hi=0.45, fall=80, slope=0.3, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.6, angle=66)
        card.canopy(w, size=8 + 2 * i, depth=200, lo=0.06, hi=0.4, density=0.75, width=0.6)
        for x in scatter(rnd, 10 - 2 * i, 220):
            h = rnd.uniform(110, 160) * (1 + i * 0.3)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(10, 20), h, rnd.uniform(-0.04, 0.04)))
    return layer


def walks():
    layer = Layer('Layer2', 960, "The trees over the garden's walks, near and dark green on the level: big crowns, bamboo arching, palms out of them.")
    rnd = np.random.default_rng(51731)
    for i, (base, size, paper) in enumerate(((520, 120, 'havgreen'), (620, 150, 'verde'))):
        w = Wave(rnd, base, ((3, 2),), (10, 30, 1.0), [crowns(rnd, size, var=0.5, rise=0.6)])
        green = layer.card(paper, 51732 + i * 10)
        green.ridge(w, lo=0.04, hi=0.5, fall=90, slope=0.3, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.canopy(w, size=9 + 3 * i, depth=160, lo=0.06, hi=0.38, density=0.75, width=0.6)
        for x in scatter(rnd, 6 - i, 280):
            h = rnd.uniform(170, 230) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(10, 24), h, rnd.uniform(-0.04, 0.04)))
    return layer


def layers():
    return [sky(), garden(), walks()]
