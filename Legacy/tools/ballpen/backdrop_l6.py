"""L6's backdrop, la recia loma de Pavano (folder 0018; DIARIO.md, 18 April; Fabio, 2026-12-06: "aggressive green mountains, pits,
peaks"): the sierra over the río Jobo as sharp green teeth, ranks of them, steep and forested to their tips, gorges cut between them, the
Pomalito standing highest; nearer, the slopes he climbs, green going dark in the gorges. The day goes to dusk over the cumbre (LayerDusk),
for the night the chapter ends on. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L6
"""
import numpy as np

from backdrop import Layer, Wave, P, W, peak, crowns, scatter, sky_card
import landscape as L

FOLDER = '0018'
FADES = {'Layer0': 0.2, 'LayerDusk': 0.1, 'Layer1': 0.08, 'Layer2': 0.03}


def teeth(rnd, n, height, width, gap):
    """Peaks standing out sharp: tall and narrow, each its own."""
    return [peak(x, rnd.uniform(*height), rnd.uniform(*width)) for x in scatter(rnd, n, gap)]


def ranges(layer, far_paper, near_paper, foot_paper):
    """Three ranks of green teeth, the far ones pale with distance, gorges between them."""
    rnd = np.random.default_rng(60112)
    far = layer.card(far_paper, 60113)
    a = Wave(rnd, 260, ((1, 30), (3, 30), (7, 18)), (9, 70, 6.0), teeth(rnd, 9, (170, 280), (70, 150), 420))
    far.ridge(a, lo=0.1, hi=0.6, fall=80, spacing=2.8, crest=1.0, crest_weight=0.85, width=0.6, angle=70)
    near = layer.card(near_paper, 60114)
    #--- The Pomalito: one tooth taller than all, once each screen so it is always somewhere in view.
    b = Wave(rnd, 340, ((2, 30), (5, 24), (11, 12)), (12, 70, 5.0),
             teeth(rnd, 8, (150, 230), (50, 110), 380) + [peak(k * W + W * 0.4, 300, 90) for k in range(4)])
    near.ridge(b, lo=0.06, hi=0.62, fall=80, spacing=2.7, crest=1.1, crest_weight=0.9, width=0.62, angle=72)
    near.canopy(b, size=6, depth=110, lo=0.08, hi=0.4, density=0.7, width=0.55)
    for x in scatter(rnd, 12, 260):
        h = rnd.uniform(26, 44)
        near.feature(x, h * 0.4, L.royal_palm(rnd, x, b.at(x) + rnd.uniform(3, 9), h, rnd.uniform(-0.04, 0.04)))
    foot = layer.card(foot_paper, 60115)
    c = Wave(rnd, 450, ((2, 24), (6, 18), (13, 9)), (14, 80, 4.0), teeth(rnd, 10, (90, 160), (40, 90), 330) + [crowns(rnd, 12, rise=0.3)])
    foot.ridge(c, lo=0.08, hi=0.6, fall=90, spacing=2.7, crest=1.1, crest_weight=0.9, width=0.6, angle=70)
    foot.canopy(c, size=7, depth=300, lo=0.1, hi=0.45, density=0.75, width=0.58)
    return b


def sky():
    layer = Layer('Layer0', 768, "The day over the loma de Pavano: the sky in strokes, the sierra's green teeth in three ranks, the Pomalito highest.")
    sky_card(layer, 60111)
    ranges(layer, 'leafgrey', 'leaf', 'leafdark')
    return layer


def dusk():
    """Over the cumbre at evening: a warm sky, the teeth dark against it."""
    layer = Layer('LayerDusk', 768, "Dusk over the loma de Pavano: a warm sky, the green teeth gone dark against it.")
    rnd = np.random.default_rng(60151)
    layer.card('dusk', 60151).op({'Op': 'sky', 'Horizon': 330, 'Top': 0.45})
    clouds = layer.card('duskcloud', 60152)
    for x in scatter(rnd, 7, 260):
        w = rnd.uniform(180, 380)
        clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(110, 210), w, rnd.uniform(40, 110), 0.4, 0.5))
    ranges(layer, 'duskfar', 'dusknear', 'darkleaf')
    layer.glows.append((1200, 300, 420, (250, 214, 160), 0.3))
    return layer


def slopes():
    layer = Layer('Layer1', 960, "Pavano's slopes, steep and green: monte to the tips, gorges dark between them, palms on the skylines.")
    rnd = np.random.default_rng(60121)
    for i, (base, swell, hi, paper) in enumerate(((330, 34, 0.5, 'leaf'), (470, 28, 0.55, 'verde'), (600, 22, 0.6, 'leafdark'))):
        w = Wave(rnd, base, ((1, swell), (4, swell * 0.9), (8, swell * 0.5)), (9, 60, 5.0),
                 teeth(rnd, 7 - i, (110 - 20 * i, 200 - 30 * i), (60, 120), 420) + [crowns(rnd, 11 + 3 * i, rise=0.3)])
        card = layer.card(paper, 60122 + 10 * i)
        card.ridge(w, lo=0.06, hi=hi, fall=80, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=70)
        card.canopy(w, size=7 + 2 * i, depth=220, lo=0.08, hi=0.42, density=0.72, width=0.6)
        for x in scatter(rnd, 8 - 2 * i, 260):
            h = rnd.uniform(60, 100) * (1 + i * 0.3)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 16), h, rnd.uniform(-0.04, 0.04)))
    return layer


def valley():
    layer = Layer('Layer2', 960, "The nearer shoulders of the loma: green, rocky at their tips, big trees standing out of the monte.")
    rnd = np.random.default_rng(60131)
    for i, (base, swell, hi, paper) in enumerate(((450, 30, 0.55, 'verde'), (580, 24, 0.6, 'leafdark'), (700, 18, 0.62, 'darkleaf'))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (10, swell * 0.3)), (10, 40, 3.0),
                 teeth(rnd, 5 - i, (80, 140), (50, 100), 520) + [crowns(rnd, 10 + 4 * i, rise=0.35)])
        green = layer.card(paper, 60132 + i * 10)
        green.ridge(w, lo=0.06, hi=hi, fall=90, slope=0.9, spacing=2.7, crest=1.1, crest_weight=0.88, width=0.62, angle=68)
        green.canopy(w, size=8 + 3 * i, depth=170, lo=0.08, hi=0.4, density=0.72, width=0.6)
        for x in scatter(rnd, 5 - i, 300):
            h = rnd.uniform(60, 100) * (1 + i * 0.3)
            green.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
    return layer


def layers():
    return [sky(), dusk(), slopes(), valley()]
