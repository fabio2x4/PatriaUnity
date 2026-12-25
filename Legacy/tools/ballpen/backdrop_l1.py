"""L1's backdrop, Montecristi (folder 0009): the dry northwest of Santo Domingo. The Cordillera Septentrional far off, low tablelands
on the plain in front of it, dry hills of thorn scrub and cardones, and the near plain with big cardones, bayahondas and magueys.
El Morro stands on the plain behind the hills (2026-11-06; it was a depth prop in front of them). LayerNight is the same far land at night, with
Cabo Haitiano's lights on the horizon; the level fades it in over the day's sky from the loma (seam.py). Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L1
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, plateau, crowns, scatter, sky_card, night_card
import landscape as L

FOLDER = '0009'
#--- No haze in L1 (2026-11-06): the level lays every layer unwashed.
FADES = {'Layer0': 0.0, 'LayerNight': 0.0, 'Layer1': 0.0, 'Layer2': 0.0}


def ranges(layer, far_paper, near_paper):
    """The Cordillera Septentrional in two ranges and the plain in front with its tablelands, the same skylines by day and by night."""
    rnd = np.random.default_rng(10112)
    far = layer.card(far_paper, 10113)
    a = Wave(rnd, 250, ((1, 18), (2, 16), (4, 12)), (6, 60, 5.0), [peak(x, rnd.uniform(30, 50), rnd.uniform(400, 700)) for x in scatter(rnd, 3, 1400)])
    far.ridge(a, lo=0.08, hi=0.52, fall=80, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    b = Wave(rnd, 305, ((1, 14), (3, 16), (6, 10)), (8, 60, 4.0))
    far.ridge(b, lo=0.1, hi=0.6, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    #--- The plain in front, low tablelands standing on it, their cliffs shaded, scrub dotted over it.
    near = layer.card(near_paper, 10114)
    mesas = [plateau(x, x + rnd.uniform(160, 420), rnd.uniform(30, 60), rnd.uniform(30, 60)) for x in scatter(rnd, 6, 700)]
    c = Wave(rnd, 372, ((2, 8), (5, 6)), (8, 60, 2.5), mesas)
    near.ridge(c, lo=0.04, hi=0.55, fall=60, slope=1.0, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(c, size=4, depth=120, lo=0.06, hi=0.35, density=0.45, width=0.55)
    near.feature(MORRO, 340, morro(np.random.default_rng(10115), MORRO, c.at(MORRO) + 12))
    return b, far, c, near


#--- Where El Morro stands in the panorama: where the old depth prop (x 5800, 0.42) stood on screen, so it is seen over the town.
MORRO = 1350


def morro(rnd, cx, foot):
    """El Morro de Montecristi on the plain, its foot at foot: a long flat top with scrub on its rim, a cliff of buttresses of every
    width cut by gullies that start at the rim or below it and open into fans, faint bedding across the rock, a talus apron at the foot
    with scrub on it. The hills in front hide the apron, so the rim and the upper cliff carry it."""
    W, H = 590, 190
    P = lambda u, v: L.r1([cx + u - W / 2, foot + v - H])
    #--- The skyline: talus rising to the cliff, a rounded shoulder, the top level but never ruled, the east shoulder in shadow.
    sky = [[0, H], [40, 172], [90, 150], [128, 124], [146, 92], [158, 58], [170, 32], [186, 16], [206, 9]]
    for u in np.arange(230, 440, 22):
        sky.append([u, 9 + rnd.uniform(-2.5, 2.5)])
    sky += [[458, 11], [476, 24], [488, 52], [498, 88], [516, 118], [552, 148], [590, H]]
    su, sv = np.array([p[0] for p in sky], float), np.array([p[1] for p in sky], float)
    rim = lambda u: float(np.interp(u, su, sv))
    apron = lambda u: 112 + 26 * abs((u - 320) / 200) ** 2
    ops = [{'Op': 'form', 'Points': [P(u, v) for u, v in sky], 'Lo': 0.03, 'Hi': 0.3, 'Passes': 2, 'Width': 1.4, 'Fine': True}]
    #--- The gullies, spaced unevenly; between each two a buttress, its shadow side (east) hatched so it stands round.
    us, u = [], 160 + rnd.uniform(0, 8)
    while u < 494:
        us.append(u)
        u += rnd.uniform(12, 40)
    #--- Each buttress's east side in shade, a plane of its own width that dies out down into the talus at its own height.
    for a, b in zip(us, us[1:]):
        lo, hi = rim(b) + 1, apron(b) - rnd.uniform(-6, 26)
        if hi - lo < 20:
            continue
        w, w2 = (b - a) * rnd.uniform(0.35, 0.6), (b - a) * rnd.uniform(0.15, 0.45)
        ops.append({'Op': 'hatch', 'Region': [P(b - w, lo + 3), P(b, lo), P(b + 1, hi), P(b - w2, hi + 10)], 'Angle': 84,
                    'Spacing': 2.0, 'Passes': 3, 'Lo': rnd.uniform(0.2, 0.32), 'Hi': rnd.uniform(0.5, 0.75), 'Width': 0.5, 'Weight': 0.8})
    #--- The clefts between them: a thin line, darkest at the rim where the gully is cut deepest, fading as it opens down.
    for u in us:
        v0 = rim(u) + (rnd.uniform(0, 4) if rnd.random() < 0.7 else rnd.uniform(16, 44))
        v1 = apron(u) - rnd.uniform(-4, 30)
        if v1 - v0 < 14:
            continue
        vs = np.linspace(v0, v1, int(max(4, (v1 - v0) / 10)))
        drift = rnd.uniform(-0.06, 0.06)
        axis = [P(u + drift * (v - v0) + rnd.normal(0, 0.9), v) for v in vs]
        cut = int(len(axis) * rnd.uniform(0.35, 0.6)) + 1
        ops.append({'Op': 'outline', 'Points': axis[:cut + 1], 'Width': rnd.uniform(0.6, 0.85), 'Weight': rnd.uniform(0.7, 0.95), 'Retrace': 0.15})
        ops.append({'Op': 'outline', 'Points': axis[cut:], 'Width': 0.45, 'Weight': rnd.uniform(0.35, 0.55), 'Retrace': 0.0})
    #--- Under the rim, the overhang's shade.
    ops.append({'Op': 'shadow', 'Points': [P(196, 10), P(452, 10), P(452, 26), P(196, 24)], 'Edge': [P(196, 10), P(452, 10)], 'Reach': 12, 'Hi': 0.45})
    #--- The talus: low strokes across the apron, darker toward the foot.
    tal = [P(u, apron(u)) for u in np.arange(120, 520, 20)] + [P(560, H), P(30, H)]
    ops.append({'Op': 'hatch', 'Region': tal, 'Angle': 14, 'Spacing': 2.4, 'Passes': 2, 'Lo': 0.08, 'Hi': 0.4, 'Width': 0.5, 'Weight': 0.7})
    #--- Scrub on the rim, breaking the skyline, and on the apron: a few small open lumps, no dark tangle at this distance.
    def scrub(u, v, w):
        out = []
        for _ in range(int(rnd.integers(2, 4))):
            x, rx, ry = u + rnd.uniform(-w / 2, w / 2), w * rnd.uniform(0.2, 0.32), w * rnd.uniform(0.14, 0.22)
            y = v - ry * rnd.uniform(0.4, 0.9)
            out.append({'Op': 'form', 'Points': [P(x + rx * np.cos(t) * rnd.uniform(0.8, 1.15), min(v + 1, y + ry * np.sin(t) * rnd.uniform(0.8, 1.15)))
                                                 for t in np.linspace(0, 2 * np.pi, 10)[:-1]], 'Lo': 0.1, 'Hi': 0.45, 'Passes': 1, 'Width': 0.6, 'Fine': True})
        return out
    for u in np.sort(rnd.uniform(196, 460, 11)):
        ops += scrub(u, rim(u) + 2, rnd.uniform(10, 22))
    for u in np.sort(rnd.uniform(40, 560, 14)):
        v = max(rim(u), apron(u)) + rnd.uniform(6, 34)
        if v < H - 6:
            ops += scrub(u, v, rnd.uniform(12, 26))
    return ops


def sky():
    layer = Layer('Layer0', 768, 'Montecristi far off: the sky in strokes with its clouds, the Cordillera Septentrional, tablelands on the plain.')
    sky_card(layer, 10111, top=0.26)
    ranges(layer, 'papel', 'gris')
    return layer


#--- Where Cabo Haitiano's lights stand in the night panorama: in view from the loma's top (camera about 21500, so x 2580 at 0.12) on,
#--- on the far range's face, as the loma's hills in front leave only it in view.
TOWN = (3150, 3470)
TOWN_DROP = 30


def night():
    layer = Layer('LayerNight', 768, "The same far land at night from the loma on: stars, the moon, moonlit clouds, and Cabo Haitiano's windows lit on the horizon.")
    night_card(layer, 10141, moon=(2900, 96, 20))
    b, far, c, near = ranges(layer, 'nightfar', 'nightnear')
    rnd = np.random.default_rng(10142)
    windows = layer.card('ocre', 10143)
    for x in scatter(rnd, 22, 11, *TOWN):
        w = rnd.uniform(8, 15)
        h = w * rnd.uniform(0.55, 0.75)
        y = min(b.at(x) + TOWN_DROP + rnd.uniform(-6, 6), c.at(x) - 2)
        far.feature(x, w * 1.2, L.house(rnd, x - w / 2, y, w, h, 'flat' if rnd.random() < 0.4 else 'tile', lo=0.2, hi=0.6))
        for _ in range(int(rnd.integers(1, 3))):
            wx, wy = x - w / 2 + w * rnd.uniform(0.15, 0.7), y - h * rnd.uniform(0.35, 0.65)
            windows.feature(wx, 4, [{'Op': 'fill', 'Points': [L.r1([wx, wy]), L.r1([wx + 2.2, wy]), L.r1([wx + 2.2, wy + 2.0]), L.r1([wx, wy + 2.0])]}])
            layer.glows.append((wx + 1.1, wy + 1.0, rnd.uniform(7, 11), (255, 204, 128), 0.45))
    tx = sum(TOWN) / 2
    far.feature(tx, 10, L.tower(rnd, tx - 3, b.at(tx) + TOWN_DROP - 4, 6, 26))
    #--- The town's light on the air over it.
    layer.glows.append((tx, b.at(tx) + TOWN_DROP - 10, 190, (196, 160, 112), 0.18))
    return layer


def hills():
    layer = Layer('Layer1', 960, 'The dry hills: umber slopes of thorn scrub, flat-topped lomas, cardones on the skylines; darker than the plain in front.')
    rnd = np.random.default_rng(10121)
    card = layer.card('umber', 10122)
    for base, swell, hi, fall, cacti, ch in ((300, 30, 0.45, 70, 28, (34, 56)), (420, 26, 0.5, 80, 22, (52, 84)), (560, 22, 0.55, 90, 14, (80, 120))):
        mesas = [plateau(x, x + rnd.uniform(120, 360), rnd.uniform(40, 90), rnd.uniform(40, 80), rnd.uniform(2, 5)) for x in scatter(rnd, 4, 900)]
        w = Wave(rnd, base, ((1, swell), (3, swell * 0.7), (6, swell * 0.4)), (8, 60, 4.0), mesas + [crowns(rnd, 12, rise=0.2)])
        card.ridge(w, lo=0.04, hi=hi, fall=fall, slope=0.9, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.62, angle=66)
        card.canopy(w, size=7, depth=fall * 2.6, lo=0.06, hi=0.4, density=0.45, width=0.6)
        for x in scatter(rnd, cacti, 50):
            h = rnd.uniform(*ch)
            card.feature(x, h * 0.5, L.cardon(rnd, x, w.at(x) + rnd.uniform(4, 24), h, int(rnd.integers(1, 4))))
        for x in scatter(rnd, cacti, 40):
            bw = rnd.uniform(*ch) * 0.8
            card.feature(x, bw, L.bush(rnd, x, w.at(x) + rnd.uniform(3, 20), bw, bw * 0.45, 0.08, 0.55))
    return layer


def plain():
    layer = Layer('Layer2', 960, 'The near plain: ocre ground in low swells, big cardones (one collared, the machine), bayahondas spreading flat, magueys.')
    rnd = np.random.default_rng(10131)
    for i, (base, swell, hi, big, trees, aloes) in enumerate(((430, 26, 0.5, 9, 7, 10), (550, 20, 0.55, 6, 5, 8), (680, 16, 0.58, 4, 3, 6))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0))
        ground = layer.card('ocre', 10132 + i * 10)
        ground.ridge(w, lo=0.04, hi=hi, fall=90, slope=0.9, spacing=2.8, flat=150, crest=1.3, crest_weight=0.9, width=0.62, angle=64)
        ground.grass(w, spacing=[50, 140], height=[6, 14], lean=0.3)
        for x in scatter(rnd, trees, 300):
            h = rnd.uniform(90, 140) * (1 + i * 0.25)
            ground.feature(x, h, L.bayahonda(rnd, x, w.at(x) + rnd.uniform(4, 14), h))
        green = layer.card('turquesa', 10133 + i * 10)
        for j, x in enumerate(scatter(rnd, big, 200)):
            h = rnd.uniform(110, 200) * (1 + i * 0.25)
            green.feature(x, h * 0.5, L.cardon(rnd, x, w.at(x) + rnd.uniform(4, 14), h, int(rnd.integers(1, 4)), band=(i == 1 and j == 2)))
        for x in scatter(rnd, aloes + 4, 120):
            bw = rnd.uniform(50, 110) * (1 + i * 0.3)
            green.feature(x, bw, L.bush(rnd, x, w.at(x) + rnd.uniform(4, 16), bw, bw * rnd.uniform(0.35, 0.5), 0.1, 0.65))
        for x in scatter(rnd, aloes, 140):
            h = rnd.uniform(26, 44) * (1 + i * 0.3)
            green.feature(x, h, L.maguey(rnd, x, w.at(x) + rnd.uniform(4, 16), h))
    return layer


def layers():
    return [sky(), night(), hills(), plain()]
