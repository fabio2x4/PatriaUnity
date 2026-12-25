"""L3's backdrop, La Playita de Cajobabo (folder 0011): the Sierra del Purial far off over the sea, its forested foothills with royal
palms standing up out of them, and the dunes behind the beach with coconut palms and uva caleta. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L3
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, crowns, scatter, sky_card
import landscape as L

FOLDER = '0011'
FADES = {'Layer0': 0.22, 'Layer1': 0.10, 'Layer2': 0.04}


def sky():
    layer = Layer('Layer0', 768, 'La Playita far off: the sky in strokes with its clouds, the Sierra del Purial in three ranges to the foot.')
    sky_card(layer, 30111)
    rnd = np.random.default_rng(30112)
    #--- The farthest range on the sky's own paper, told from it by its strokes and its crest; the highest tops of the Purial stand out of it.
    far = layer.card('papel', 30113)
    a = Wave(rnd, 235, ((1, 26), (2, 22), (5, 18)), (6, 70, 7.0), [peak(x, rnd.uniform(80, 120), rnd.uniform(260, 420)) for x in scatter(rnd, 3, 1200)])
    far.ridge(a, lo=0.08, hi=0.55, fall=80, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    b = Wave(rnd, 300, ((1, 22), (3, 26), (7, 14)), (8, 70, 7.0), [peak(x, rnd.uniform(40, 70), rnd.uniform(200, 300)) for x in scatter(rnd, 4, 900)])
    far.ridge(b, lo=0.1, hi=0.62, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near = layer.card('gris', 30114)
    c = Wave(rnd, 365, ((2, 20), (5, 16), (9, 9)), (10, 80, 5.0), [crowns(rnd, 16, rise=0.3)])
    near.ridge(c, lo=0.04, hi=0.55, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(c, size=7, depth=110, lo=0.06, hi=0.35, density=0.6, width=0.55)
    return layer


def hills():
    layer = Layer('Layer1', 960, 'The foothills of the Purial: forested ridges one behind the other, royal palms standing up out of the woods.')
    rnd = np.random.default_rng(30121)
    card = layer.card('turquesa', 30122)
    for base, swell, size, hi, fall, palms, ph in ((310, 46, 22, 0.42, 70, 26, (70, 110)), (430, 38, 30, 0.46, 80, 22, (100, 150)), (560, 30, 38, 0.5, 90, 14, (140, 190))):
        w = Wave(rnd, base, ((1, swell), (2, swell * 0.8), (4, swell * 0.5)), (6, 50, 7.0), [crowns(rnd, size, rise=0.38)])
        card.ridge(w, lo=0.0, hi=hi, fall=fall, spacing=3.2, crest=1.0, crest_weight=0.75, width=0.62)
        card.canopy(w, size=size * 0.4, depth=fall * 3, lo=0.08, hi=0.42, density=0.8, width=0.6)
        for x in scatter(rnd, palms, 60):
            h = rnd.uniform(*ph)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 30), h, rnd.uniform(-0.04, 0.04)))
    return layer


def dunes():
    layer = Layer('Layer2', 960, 'The dunes behind the beach: three crests of papel sand, coconut palms leaning off them, uva caleta in clumps, grass on the crests.')
    rnd = np.random.default_rng(30131)
    for i, (base, swell, hi, palms, bushes) in enumerate(((430, 34, 0.5, 8, 16), (535, 28, 0.55, 6, 12), (660, 22, 0.58, 4, 8))):
        w = Wave(rnd, base, ((2, swell), (5, swell * 0.7), (9, swell * 0.35)), (10, 40, 3.0))
        sand = layer.card('papel', 30132 + i * 10)
        sand.ridge(w, lo=0.02, hi=hi, fall=95, slope=1.1, spacing=2.8, flat=150, crest=1.3, crest_weight=0.9, width=0.62, angle=60)
        sand.grass(w, spacing=[40, 110], height=[8, 18], lean=0.4)
        for x in scatter(rnd, palms, 160):
            h = rnd.uniform(100, 170) * (1 + i * 0.25)
            sand.feature(x, h * 0.6, L.coco_palm(rnd, x, w.at(x) + rnd.uniform(4, 14), h, rnd.choice([-1, 1]) * rnd.uniform(0.06, 0.2)))
        if i == 1:
            #--- The machine in the sand: a length of riveted track the dune has half buried.
            x = P * 0.62
            pts = [[x + d, w.at(x + d) + 30 + 0.02 * d] for d in np.linspace(-90, 90, 7)]
            sand.feature(x, 120, [{'Op': 'track', 'Path': [L.r1(p) for p in pts], 'Width': 9, 'Rung': 5}])
        green = layer.card('turquesa', 30133 + i * 10)
        for x in scatter(rnd, bushes, 120):
            bw = rnd.uniform(60, 130) * (1 + i * 0.25)
            green.feature(x, bw, L.uva(rnd, x, w.at(x) + rnd.uniform(4, 16), bw, bw * rnd.uniform(0.4, 0.55)))
    return layer


def layers():
    return [sky(), hills(), dunes()]
