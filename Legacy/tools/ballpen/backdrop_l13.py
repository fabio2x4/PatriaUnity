"""L13's backdrop, Havana on 24 February 1899 (folder 0016): a clear morning over the city, the bay's mouth far off with El Morro on its
headland and the lighthouse, the wreck of the Maine in the bay, then the roofs of the old city in rows, flat azoteas and their parapets, bell towers, a dome, royal palms
in the courtyards. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L13
"""
import numpy as np

from backdrop import Layer, Wave, P, scatter, sky_card
import landscape as L
from havana_ways import maine

FOLDER = '0016'
FADES = {'Layer0': 0.2, 'Layer1': 0.1, 'Layer2': 0.04}


def morro(x, y, w):
    """El Morro far off on its rock over the bay's mouth: the castle's long low walls, the lighthouse tall at its point."""
    s = w / 300.0
    p = lambda a, b: L.r1([x + a * s, y + b * s])
    ops = [{'Op': 'form', 'Points': [p(-40, 30), p(0, 0), p(60, -10), p(240, -14), p(300, 0), p(320, 30)], 'Lo': 0.15, 'Hi': 0.6, 'Width': 0.8, 'Passes': 2},
           {'Op': 'form', 'Points': [p(20, 0), p(30, -40), p(250, -44), p(262, -10)], 'Sharp': True, 'Fine': True, 'Lo': 0.05, 'Hi': 0.45, 'Width': 0.8, 'Passes': 2},
           {'Op': 'form', 'Points': [p(36, -40), p(40, -150), p(62, -150), p(66, -40)], 'Sharp': True, 'Fine': True, 'Lo': 0.02, 'Hi': 0.35, 'Width': 0.8, 'Passes': 2},
           {'Op': 'form', 'Points': [p(34, -150), p(51, -172), p(68, -150)], 'Lo': 0.3, 'Hi': 0.8, 'Width': 0.8, 'Passes': 2}]
    for b in (-24, -34):
        ops.append({'Op': 'outline', 'Points': [p(34, b), p(256, b - 2)], 'Width': 0.6, 'Weight': 0.5, 'Retrace': 0})
    return ops


def dome(rnd, x, y, w):
    """A church dome far off on its drum, the lantern and its cross."""
    h = w * 0.9
    ops = [{'Op': 'form', 'Points': [L.r1([x, y + 2]), L.r1([x, y - h * 0.4]), L.r1([x + w, y - h * 0.4]), L.r1([x + w, y + 2])], 'Sharp': True, 'Fine': True,
            'Lo': 0.02, 'Hi': 0.3, 'Width': 0.9},
           {'Op': 'form', 'Points': [L.r1([x - 2, y - h * 0.4]), L.r1([x + w * 0.1, y - h * 0.75]), L.r1([x + w * 0.5, y - h * 0.95]), L.r1([x + w * 0.9, y - h * 0.75]),
                                     L.r1([x + w + 2, y - h * 0.4])], 'Lo': 0.1, 'Hi': 0.65, 'Width': 1.0},
           {'Op': 'outline', 'Points': [L.r1([x + w * 0.5, y - h * 0.95]), L.r1([x + w * 0.5, y - h * 1.12])], 'Width': 0.9, 'Retrace': 0}]
    return ops


def roofs(layer, card_papers, seed, base, n, size, towers=0, domes=0, palms=0):
    """A row of the city's roofs: flat houses of two and three storeys shoulder to shoulder, towers and domes among them."""
    rnd = np.random.default_rng(seed)
    w = Wave(rnd, base, ((2, 6), (5, 4)), (8, 30, 2.0))
    cards = [layer.card(paper, seed + 10 * i) for i, paper in enumerate(card_papers)]
    x = 0.0
    while x < P:
        hw = rnd.uniform(*size)
        hh = hw * rnd.uniform(0.55, 1.0)
        cards[int(rnd.integers(len(cards)))].feature(x + hw / 2, hw, L.house(rnd, x, w.at(x + hw / 2) + 6, hw, hh, 'flat'))
        x += hw * rnd.uniform(0.82, 0.98)
    for tx in scatter(rnd, towers, 600):
        tw = rnd.uniform(size[0] * 0.5, size[0] * 0.7)
        cards[0].feature(tx, tw * 2, L.tower(rnd, tx - tw / 2, w.at(tx) - size[0] * 0.5, tw, tw * 3.2))
    for dx in scatter(rnd, domes, 1400):
        dw = size[1] * 0.9
        cards[-1].feature(dx, dw, dome(rnd, dx - dw / 2, w.at(dx) - size[0] * 0.6, dw))
    if palms:
        green = layer.card('havgreen', seed + 99)
        for px in scatter(rnd, palms, 300):
            h = rnd.uniform(size[1] * 1.1, size[1] * 1.6)
            green.feature(px, h * 0.4, L.royal_palm(rnd, px, w.at(px) + 4, h, rnd.uniform(-0.04, 0.04)))
    return layer


def sky():
    layer = Layer('Layer0', 768, 'A clear February morning over Havana: the sky in strokes, the bay far off with El Morro and its lighthouse, the city low.')
    sky_card(layer, 51611, horizon=420, top=0.24)
    rnd = np.random.default_rng(51612)
    sea = layer.card('havbay', 51613)
    sea.ridge(Wave(rnd, 430, ((1, 0),), (2, 3, 0.2)), lo=0.05, hi=0.3, fall=60, slope=0.3, spacing=3.2, crest=0.6, crest_weight=0.6, width=0.5, angle=4)
    castle = layer.card('stonelight', 51614)
    for x in scatter(rnd, 1, 4000):
        castle.feature(x, 220, morro(x, 430, 320))
    roofs(layer, ['stonelight', 'stonedark'], 51620, 446, 0, (40, 70), towers=5, domes=2)
    #--- The Maine's wreck in the bay, twice round the panorama so the roofs and the squares that look out over the city find it; on the water's
    #--- line, a card over the city's far roofs so it stands up out of the bay.
    #--- Drawn by havana_ways.maine, from his postcards (2026-12-03), as the harbour picture's: the iron dark, the drum and the plates light.
    wreck, lit = layer.card('chitin', 51615), layer.card('stonelight', 51616)
    for x in (900.0, 3700.0):
        dark, light = maine(x, 486, 0.36)
        wreck.feature(x, 140, dark)
        lit.feature(x, 140, light)
    return layer


def city():
    return roofs(Layer('Layer1', 960, 'The roofs of the old city in rows: flat azoteas and parapets, bell towers, a dome, palms in the courtyards.'),
                 ['stonelight', 'beige', 'stonedark', 'papel'], 51630, 560, 0, (90, 160), towers=6, domes=2, palms=8)


def near():
    return roofs(Layer('Layer2', 960, 'The nearer roofs over the street, big: parapets, a tower, palms between them.'),
                 ['beige', 'stonelight', 'firebrick', 'havgreen', 'brown', 'stonedark'], 51640, 680, 0, (180, 300), towers=3, domes=1, palms=5)


def layers():
    return [sky(), city(), near()]
