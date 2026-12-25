"""L11's backdrop, Dos Ríos, 13 to 18 May 1895 (folder 0022; DIARIO.md): the potreros by the two rivers, "aún ricos en reses", under
a sky that turns from light to rain and back; the Sierra Maestra far off and blue to the south; the potreros with royal palms and lone
ceibas, the monte along the rivers nearer. Built on Baraguá's (backdrop_l10.py), without its mangoes. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L11
"""
import numpy as np

from backdrop import Layer, Wave, peak, crowns, scatter, sky_card
import landscape as L

FOLDER = '0022'
FADES = {'Layer0': 0.22, 'Layer1': 0.10, 'Layer2': 0.04}


def sierra(layer, seed):
    """The Sierra Maestra far off: two ranges, the far one blue, the nearer one dark with monte, no pines on it."""
    rnd = np.random.default_rng(seed)
    far = layer.card('tealfar', seed + 1)
    a = Wave(rnd, 360, ((1, 34), (2, 26), (5, 14)), (6, 70, 5.0), [peak(x, rnd.uniform(90, 170), rnd.uniform(480, 760)) for x in scatter(rnd, 4, 1100)])
    far.ridge(a, lo=0.06, hi=0.42, fall=90, spacing=3.0, crest=0.9, crest_weight=0.7, width=0.6, mist=0.6)
    near = layer.card('teal', seed + 2)
    b = Wave(rnd, 420, ((1, 22), (3, 18), (7, 10)), (8, 70, 4.0), [peak(x, rnd.uniform(50, 100), rnd.uniform(320, 560)) for x in scatter(rnd, 5, 800)])
    near.ridge(b, lo=0.06, hi=0.55, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    return b


def sky():
    layer = Layer('Layer0', 768, 'Over the Contramaestre: a high May sky with rain cloud along the Sierra Maestra, blue far off to the south.')
    sky_card(layer, 53011, horizon=430, top=0.35, wisps=(300, 380))
    sierra(layer, 53013)
    return layer


def potreros():
    layer = Layer('Layer1', 960, 'The potreros of the two rivers: open grass, royal palms standing in it, a lone ceiba or guásima, cattle far off.')
    rnd = np.random.default_rng(53021)
    grass = layer.card('leaf', 53022)
    p = Wave(rnd, 572, ((2, 12), (5, 8), (9, 4)), (10, 50, 2.0), [crowns(rnd, 10, rise=0.2)])
    grass.ridge(p, lo=0.04, hi=0.45, fall=80, slope=0.9, spacing=2.9, crest=1.0, crest_weight=0.8, width=0.62, angle=64)
    grass.grass(p, spacing=[10, 22], clump=[4, 8], height=[6, 14], lean=0.3)
    for x in scatter(rnd, 18, 200):
        h = rnd.uniform(90, 150)
        grass.feature(x, h * 0.4, L.royal_palm(rnd, x, p.at(x) + rnd.uniform(6, 16), h, rnd.uniform(-0.05, 0.05)))
    for x in scatter(rnd, 6, 520):
        h = rnd.uniform(70, 110)
        grass.feature(x, h, L.tree(rnd, x, p.at(x) + rnd.uniform(4, 12), h))
    return layer


def monte():
    layer = Layer('Layer2', 960, 'The monte along the rivers: rolling green, the dark groves of the banks, royal palms big over them.')
    rnd = np.random.default_rng(53031)
    for i, (base, swell, hi) in enumerate(((594, 18, 0.5), (694, 14, 0.55))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 14 + 4 * i, rise=0.3)])
        green = layer.card('turquesa' if i == 0 else 'verde', 53032 + i * 10)
        green.ridge(w, lo=0.04, hi=hi, fall=90, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.grass(w, spacing=[10, 22], clump=[4, 8], height=[8, 18], lean=0.3)
        for x in scatter(rnd, 5 - i, 340):
            h = rnd.uniform(150, 220) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 20), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 8, 360):
            h = rnd.uniform(80, 130) * (1 + i * 0.3)
            green.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
    return layer


def layers():
    return [sky(), potreros(), monte()]
