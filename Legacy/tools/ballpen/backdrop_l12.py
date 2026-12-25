"""L12's backdrop, La Trocha de Júcaro a Morón, the night of 29 November 1895 and the grey dawn after it (folder 0021): the flat plain north of
Ciego de Ávila under the moon, the line of forts going off across it with a sentry's light in each, a heliograph tower's lamp far off, and
the monte nearer. The night is in the sky (Fabio, 2026-11-05); the dawn is its own sky layer, shown past the railway. After his
references in game refs\\Cuba refs\\trocha. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L12
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, crowns, scatter, night_card
import landscape as L

FOLDER = '0021'
FADES = {'Layer0': 0.08, 'LayerDawn': 0.12, 'Layer1': 0.10, 'Layer2': 0.04}
#--- A sentry's lamp far off, and the heliograph's.
LAMP = (255, 196, 120)


def blockhouse(rnd, x, y, h):
    """A blockhouse far off as his photographs have it: the white block, the roof on posts, the atalaya; its light added as a glow."""
    w = h * 0.7
    ops = [{'Op': 'form', 'Points': [L.r1([x, y + 1]), L.r1([x, y - h * 0.42]), L.r1([x + w, y - h * 0.42]), L.r1([x + w, y + 1])], 'Sharp': True, 'Fine': True,
            'Lo': 0.02, 'Hi': 0.35, 'Width': 0.8, 'Passes': 2},
           {'Op': 'form', 'Points': [L.r1([x - w * 0.12, y - h * 0.6]), L.r1([x + w * 1.12, y - h * 0.62]), L.r1([x + w, y - h * 0.68]), L.r1([x, y - h * 0.67])],
            'Sharp': True, 'Lo': 0.3, 'Hi': 0.8, 'Width': 0.8, 'Passes': 2}]
    for px in (x + 2, x + w - 2):
        ops.append({'Op': 'outline', 'Points': [L.r1([px, y - h * 0.42]), L.r1([px, y - h * 0.6])], 'Width': 0.8, 'Retrace': 0})
    cx = x + w / 2
    ops += [{'Op': 'outline', 'Points': [L.r1([cx - w * 0.15, y - h * 0.66]), L.r1([cx - w * 0.1, y - h * 0.86])], 'Width': 0.8, 'Retrace': 0},
            {'Op': 'outline', 'Points': [L.r1([cx + w * 0.15, y - h * 0.66]), L.r1([cx + w * 0.1, y - h * 0.86])], 'Width': 0.8, 'Retrace': 0},
            {'Op': 'form', 'Points': [L.r1([cx - w * 0.17, y - h * 0.86]), L.r1([cx + w * 0.17, y - h * 0.86]), L.r1([cx + w * 0.17, y - h * 0.97]),
                                      L.r1([cx - w * 0.17, y - h * 0.97])], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.8, 'Width': 0.8, 'Passes': 2},
            {'Op': 'form', 'Points': [L.r1([cx - w * 0.24, y - h * 0.97]), L.r1([cx + w * 0.24, y - h * 0.97]), L.r1([cx, y - h * 1.08])], 'Sharp': True, 'Lo': 0.3,
             'Hi': 0.8, 'Width': 0.8}]
    return ops, (cx, y - h * 0.92)


def far_land(card, rnd, base):
    """The far land north of the line: flat, monte all along it in low crowns, and the Loma de Cunagua standing alone over it toward
    Morón, so the far edge is land and never a sea's ruled horizon (Fabio, 2026-12-09: "like looking at the sea")."""
    a = Wave(rnd, base, ((1, 3), (3, 2)), (6, 60, 1.0), [crowns(rnd, 16, var=0.6, rise=0.5), crowns(rnd, 46, var=0.5, rise=0.25), peak(1500, 46, 340),
                                                          peak(1900, 22, 200), peak(4300, 14, 260)])
    card.ridge(a, lo=0.1, hi=0.62, fall=50, spacing=3.0, crest=1.0, crest_weight=0.8, width=0.55, flat=600, angle=84)
    card.canopy(a, size=6, depth=40, lo=0.1, hi=0.5, density=0.9, width=0.5)
    return a


def sky():
    layer = Layer('Layer0', 768, 'The night over the trocha: stars, the moon, a few moonlit clouds, the flat monte far off with the Loma de Cunagua '
                  'over it and the line of forts across it.')
    night_card(layer, 21211, horizon=420, moon=(900, 110, 18))
    rnd = np.random.default_rng(21212)
    a = far_land(layer.card('nightfar', 21213), rnd, 470)
    #--- The line of forts going off across the plain, a light in each, smaller as they go.
    line = layer.card('night', 21214)
    for k, x in enumerate(np.linspace(300, P - 300, 9)):
        h = 26 + 18 * abs(np.sin(k * 0.9))
        ops, lamp = blockhouse(rnd, x, a.at(x) + 2, h)
        line.feature(x, h, ops)
        layer.glows.append((lamp[0], lamp[1], 22, LAMP, 0.8))
    #--- The heliograph tower far off, its lamp.
    tx = 2600
    line.feature(tx, 20, [{'Op': 'outline', 'Points': [L.r1([tx - 6, a.at(tx)]), L.r1([tx - 2, a.at(tx) - 90])], 'Width': 0.9, 'Retrace': 0},
                          {'Op': 'outline', 'Points': [L.r1([tx + 6, a.at(tx)]), L.r1([tx + 2, a.at(tx) - 90])], 'Width': 0.9, 'Retrace': 0},
                          {'Op': 'form', 'Points': [L.r1([tx - 6, a.at(tx) - 90]), L.r1([tx + 6, a.at(tx) - 90]), L.r1([tx + 6, a.at(tx) - 100]),
                                                    L.r1([tx - 6, a.at(tx) - 100])], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.8, 'Width': 0.8}])
    layer.glows.append((tx, a.at(tx) - 95, 30, (255, 230, 170), 0.9))
    return layer


def dawn():
    """The grey dawn on the far side of the line: a pale band low over the plain, the clouds lit from under, the plain still dark."""
    layer = Layer('LayerDawn', 768, 'Grey dawn on the savanna past the trocha: a pale band over the flat land, clouds lit from below.')
    layer.card('fog', 21221).op({'Op': 'sky', 'Horizon': 430, 'Top': 0.45})
    rnd = np.random.default_rng(21222)
    clouds = layer.card('duskcloud', 21223)
    for x in scatter(rnd, 8, 500):
        w = rnd.uniform(260, 520)
        clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(200, 300), w, rnd.uniform(40, 80), 0.6, 0.4))
    a = far_land(layer.card('fogfar', 21224), rnd, 470)
    far = layer.cards[-1]
    for x in scatter(rnd, 10, 300):
        h = rnd.uniform(40, 70)
        far.feature(x, h * 0.4, L.royal_palm(rnd, x, a.at(x) + 4, h, rnd.uniform(-0.04, 0.04)))
    return layer


def plain():
    """The plain as his photographs of the trocha have it: flat land, the monte standing along it in dark masses of crowns, groves and lone
    trees, royal palms in twos and threes over them; in front, the savanna's grass upright in tussocks, marabú in thickets."""
    layer = Layer('Layer1', 960, 'The plain north of Ciego de Ávila: the monte along it in dark crowns, groves, royal palms over them, the savanna '
                  'grass and marabú in front.')
    rnd = np.random.default_rng(21231)
    #--- The monte: a skyline of crowns, heaped and uneven, worked dark, with crowns under crowns down into it.
    wood = layer.card('leafdark', 21232)
    m = Wave(rnd, 546, ((2, 8), (5, 6), (9, 4)), (10, 50, 2.0), [crowns(rnd, 30, var=0.6, rise=0.55), crowns(rnd, 11, rise=0.35)])
    wood.ridge(m, lo=0.2, hi=0.75, fall=70, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.9, width=0.62, angle=80)
    wood.canopy(m, size=9, depth=90, lo=0.15, hi=0.6, density=0.9, width=0.6)
    for x0 in scatter(rnd, 16, 220):
        for k in range(int(rnd.integers(1, 4))):
            h = rnd.uniform(100, 160)
            x = x0 + k * rnd.uniform(14, 30)
            wood.feature(x, h * 0.4, L.royal_palm(rnd, x, m.at(x) + rnd.uniform(18, 40), h, rnd.uniform(-0.05, 0.05)))
    for x in scatter(rnd, 10, 320):
        h = rnd.uniform(70, 110)
        wood.feature(x, h, L.tree(rnd, x, m.at(x) + rnd.uniform(20, 36), h))
    #--- The savanna in front of it: grass standing up, thickets, a tree alone now and then.
    grass = layer.card('moss', 21233)
    p = Wave(rnd, 604, ((2, 6), (5, 4), (11, 2)), (10, 50, 1.2), [crowns(rnd, 60, var=0.7, rise=0.12)])
    grass.ridge(p, lo=0.04, hi=0.4, fall=70, slope=0.9, spacing=3.2, crest=0.9, crest_weight=0.75, width=0.6, angle=84)
    grass.grass(p, spacing=[6, 14], clump=[4, 9], height=[8, 18], lean=0.3)
    for x in scatter(rnd, 22, 160):
        h = rnd.uniform(26, 48)
        grass.feature(x, h * 1.2, L.bush(rnd, x, p.at(x) + rnd.uniform(4, 14), h * rnd.uniform(1.4, 2.4), h, 0.15, 0.8))
    for x in scatter(rnd, 6, 600):
        h = rnd.uniform(80, 120)
        grass.feature(x, h, L.tree(rnd, x, p.at(x) + rnd.uniform(8, 16), h))
    for x in scatter(rnd, 7, 500):
        h = rnd.uniform(130, 190)
        grass.feature(x, h * 0.4, L.royal_palm(rnd, x, p.at(x) + rnd.uniform(10, 20), h, rnd.uniform(-0.05, 0.05)))
    return layer


def monte():
    layer = Layer('Layer2', 960, 'The monte at the edge of the cleared strip: dark crowns, royal palms over them, marabú at their foot.')
    rnd = np.random.default_rng(21241)
    for i, (base, swell, hi) in enumerate(((600, 16, 0.55), (700, 12, 0.6))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.6), (9, swell * 0.3)), (10, 40, 3.0), [crowns(rnd, 14 + 4 * i, rise=0.3)])
        green = layer.card('moss' if i == 0 else 'leafdark', 21242 + i * 10)
        green.ridge(w, lo=0.06, hi=hi, fall=90, slope=0.9, spacing=2.8, crest=1.1, crest_weight=0.85, width=0.62, angle=64)
        green.canopy(w, size=9 + 3 * i, depth=140, lo=0.08, hi=0.5, density=0.8, width=0.6)
        for x in scatter(rnd, 4 - i, 400):
            h = rnd.uniform(160, 230) * (1 + i * 0.3)
            green.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 20), h, rnd.uniform(-0.04, 0.04)))
    return layer


def layers():
    return [sky(), dawn(), plain(), monte()]
