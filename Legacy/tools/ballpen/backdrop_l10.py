"""L10's backdrop, Baraguá y el Cauto, 7 to 9 May 1895 (folder 0020; DIARIO.md): the Sabana de Bio in hard rain, "concha verde, con el
monte en torno, y palmeras en él ... A la derecha, por lo alto de la sierra espesa, la cresta de pinos. Lluvia recia." A low grey sky of
rain cloud; the sierra in two ranges, pines along the nearer one's crest; the green bowl of the sabana with royal palms; nearer, the monte
round it, mangos and guásimas and palms. Built on La Mejorana's (backdrop_l9.py), without its ingenio and batey. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L10
"""
import numpy as np

from backdrop import Layer, Wave, peak, crowns, scatter, sky_card
import landscape as L
from backdrop_l9 import thunderheads

FOLDER = '0020'
FADES = {'Layer0': 0.22, 'Layer1': 0.10, 'LayerMangoes': 0.07, 'Layer2': 0.04}


def sierra(layer, seed):
    """The sierra in two ranges, the far one grey in the rain, the nearer one dark with monte and the crest of pines along its top."""
    rnd = np.random.default_rng(seed)
    far = layer.card('gris', seed + 1)
    a = Wave(rnd, 330, ((1, 30), (2, 24), (5, 14)), (6, 70, 5.0), [peak(x, rnd.uniform(80, 150), rnd.uniform(420, 700)) for x in scatter(rnd, 4, 1100)])
    far.ridge(a, lo=0.08, hi=0.45, fall=90, spacing=3.0, crest=0.9, crest_weight=0.7, width=0.6, mist=0.6)
    near = layer.card('teal', seed + 2)
    b = Wave(rnd, 400, ((1, 22), (3, 20), (7, 10)), (8, 70, 4.0), [peak(x, rnd.uniform(60, 120), rnd.uniform(320, 560)) for x in scatter(rnd, 5, 800)])
    near.ridge(b, lo=0.06, hi=0.58, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.firs(b, size=7, depth=60, lo=0.12, hi=0.7)
    return b


def mango(rnd, x, y, h):
    """A mango far off (Fabio, 2026-12-08: the mangoes in the background layers too): broader than tall, a short trunk forking low into
    heavy limbs, a dense dark dome of lumps hanging almost to the ground; and where its fruit hangs under the crown's edge."""
    w = h * rnd.uniform(1.45, 1.8)
    fork = [x + rnd.uniform(-2, 2), y - h * 0.16]
    ops = [{'Op': 'tube', 'Spine': [L.r1([x, y + 2]), L.r1(fork)], 'Width': [max(2.5, h * 0.11), max(2.0, h * 0.09)], 'Ribs': 0, 'Contour': 0.9}]
    for side in (-1, 1):
        ops.append({'Op': 'tube', 'Spine': [L.r1(fork), L.r1([x + side * w * 0.2, y - h * 0.46])], 'Width': [max(1.6, h * 0.06), max(1.0, h * 0.03)],
                    'Ribs': 0, 'Contour': 0.8})
    lumps = []
    #--- The dome, then its skirt: lumps hanging low all round, down to a fifth of its height off the ground, over the limbs.
    for i in range(int(rnd.integers(14, 20))):
        u = rnd.uniform(-1, 1)
        cx = x + u * w * 0.42
        cy = y - h * (0.4 + 0.5 * np.sqrt(1 - u * u) * rnd.uniform(0.75, 1.0))
        lumps.append((cx, cy, w * rnd.uniform(0.11, 0.17), h * rnd.uniform(0.11, 0.17)))
    for u in np.linspace(-0.9, 0.9, int(rnd.integers(5, 8))):
        lumps.append((x + u * w * 0.44 + rnd.uniform(-3, 3), y - h * rnd.uniform(0.32, 0.4), w * rnd.uniform(0.12, 0.16), h * rnd.uniform(0.12, 0.15)))
    lumps.sort(key=lambda l: l[1])
    #--- The crown's dark heart, so no sky shows through between its lumps.
    ops.append({'Op': 'form', 'Points': [L.r1([x + w * 0.4 * np.cos(a), y - h * 0.58 + h * 0.28 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 17)[:-1]],
                'Lo': 0.5, 'Hi': 0.95, 'Passes': 2, 'Width': 0.6, 'Fine': True})
    for cx, cy, rx, ry in lumps:
        pts = [L.r1([cx + rx * np.cos(a) * rnd.uniform(0.82, 1.14), cy + ry * np.sin(a) * rnd.uniform(0.82, 1.14)]) for a in np.linspace(0, 2 * np.pi, 14)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': 0.2, 'Hi': 0.85, 'Passes': 2, 'Width': 0.8, 'Fine': True})
    low = sorted(lumps, key=lambda l: -(l[1] + l[3]))[:6]
    fruit = []
    for _ in range(int(rnd.integers(3, 7))):
        cx, cy, rx, ry = low[int(rnd.integers(len(low)))]
        fx, fy = cx + rx * rnd.uniform(-0.6, 0.6), cy + ry * rnd.uniform(0.5, 0.9)
        r = max(1.0, h * 0.018)
        #--- Hung from its shoulder, the long axis 15 degrees counter-clockwise from straight down, as baragua.HANG.
        t = np.radians(15 + rnd.uniform(-6, 6))
        d, n = np.array([np.sin(t), np.cos(t)]), np.array([np.cos(t), -np.sin(t)])
        c = np.array([fx, fy]) + d * r * 1.2
        fruit.append({'Op': 'form', 'Points': [L.r1(c + d * r * 1.2 * np.cos(a) + n * r * 0.8 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]],
                      'Lo': 0.0, 'Hi': 0.4, 'Passes': 1, 'Width': 0.5})
    return ops, fruit


def groves(layer, rnd, wave, n, gap, size, seed, lift=(4, 12)):
    """Mangoes in twos and threes along a skyline, on their own dark card, their fruit on ocre over them."""
    crowns_card, fruit_card = layer.card('leafdark', seed), layer.card('ocre', seed + 1)
    for x0 in scatter(rnd, n, gap):
        for k in range(int(rnd.integers(1, 4))):
            h = rnd.uniform(*size)
            x = x0 + k * h * rnd.uniform(1.1, 1.5)
            ops, fruit = mango(rnd, x, wave.at(x) + rnd.uniform(*lift), h)
            crowns_card.feature(x, h, ops)
            fruit_card.feature(x, h, fruit)


def sky():
    layer = Layer('Layer0', 768, 'Hard rain over the Sabana de Bio: a low grey sky, rain cloud along the sierra, the crest of pines on its top.')
    sky_card(layer, 52011, horizon=440, top=0.4, wisps=(300, 380))
    thunderheads(layer, 'fog', 52012, 9, (200, 300), (80, 150))
    sierra(layer, 52013)
    return layer


def sabana():
    layer = Layer('Layer1', 960, 'The Sabana de Bio: the green bowl of the plain, royal palms standing in it, a few trees.')
    rnd = np.random.default_rng(52021)
    grass = layer.card('leaf', 52022)
    p = Wave(rnd, 560, ((2, 14), (5, 9), (9, 5)), (10, 50, 2.0), [crowns(rnd, 10, rise=0.2)])
    grass.ridge(p, lo=0.04, hi=0.45, fall=80, slope=0.9, spacing=2.9, crest=1.0, crest_weight=0.8, width=0.62, angle=64)
    grass.grass(p, spacing=[10, 22], clump=[4, 8], height=[6, 14], lean=0.3)
    for x in scatter(rnd, 16, 220):
        h = rnd.uniform(90, 150)
        grass.feature(x, h * 0.4, L.royal_palm(rnd, x, p.at(x) + rnd.uniform(6, 16), h, rnd.uniform(-0.05, 0.05)))
    for x in scatter(rnd, 5, 500):
        h = rnd.uniform(60, 90)
        grass.feature(x, h, L.tree(rnd, x, p.at(x) + rnd.uniform(4, 12), h))
    groves(layer, np.random.default_rng(52025), p, 6, 600, (46, 70), 52026)
    return layer


def monte():
    layer = Layer('Layer2', 960, 'The monte round the sabana: rolling green, mangos and guásimas, royal palms big over them.')
    rnd = np.random.default_rng(52031)
    for i, (base, swell, hi) in enumerate(((590, 20, 0.5), (690, 14, 0.55))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 14 + 4 * i, rise=0.3)])
        green = layer.card('turquesa' if i == 0 else 'verde', 52032 + i * 10)
        green.ridge(w, lo=0.04, hi=hi, fall=90, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.grass(w, spacing=[10, 22], clump=[4, 8], height=[8, 18], lean=0.3)
        for x in scatter(rnd, 5 - i, 340):
            h = rnd.uniform(150, 220) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 20), h, rnd.uniform(-0.04, 0.04)))
        for x in scatter(rnd, 7, 400):
            h = rnd.uniform(80, 130) * (1 + i * 0.3)
            green.feature(x, h, L.tree(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
        groves(layer, np.random.default_rng(52051 + i), w, 4 + i, 800, (80 * (1 + i * 0.3), 120 * (1 + i * 0.3)), 52052 + i * 10, (4, 14))
    return layer


def mangoes():
    """Baraguá's mangoes far off, groves standing over the monte, shown only as the road comes to them (l10.py, Shown); no ground of
    their own, their feet under the monte's ridge."""
    layer = Layer('LayerMangoes', 960, "Baraguá's mangoes far off over the monte, groves in twos and threes, fruit under the crowns.")
    rnd = np.random.default_rng(52061)
    w = Wave(rnd, 612, ((2, 10), (5, 6), (9, 3)), (10, 30, 2.0), [crowns(rnd, 8, rise=0.2)])
    groves(layer, np.random.default_rng(52062), w, 12, 400, (90, 140), 52063, (0, 6))
    return layer


def layers():
    return [sky(), sabana(), mangoes(), monte()]
