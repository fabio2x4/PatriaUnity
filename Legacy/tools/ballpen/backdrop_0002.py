"""Folder 0002 (L23), the photographs redrawn in pen (Fabio, 2026-11-10): a slope of tall larches standing out of red woods in a white
haze, a dark wooded hill at the edge; in front, trees of every kind a tile, green, bare, dead, a pine, red and orange in their autumn;
nearest, the six trees 0001 has (the same photographs). Each layer keeps its photographs' size and colours and gains a third tile after
their pattern. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py 0002
"""
import numpy as np

from backdrop import Layer, Wave, peak, scatter
from backdrop_0001 import trees, six, land, DEEP
import woods

FOLDER = '0002'
FADES = {'Layer0': 0.0, 'Layer1': 0.0, 'Layer2': 0.0}


def larches():
    layer = Layer('Layer0', 900, 'Larches in the haze: the white sky, a dark wooded hill, red woods below, tall larches out of them, red scrub at the foot.',
                  tiles=3, w=1573, ext='jpg')
    Q = layer.w * layer.tiles
    rnd = np.random.default_rng(20011)
    layer.card('mist', 20012).op({'Op': 'sky', 'Horizon': 420, 'Top': 0.1, 'Spacing': 3.8})
    #--- The wooded hill at the seams, where the photograph had it on its edge; firs on its crest.
    hill = Wave(rnd, 560, ((1, 14), (4, 10)), (6, 40, 3.0), [peak(0, 360, 330), peak(Q * 0.67, 200, 260), woods.spires(rnd, 16, rise=1.4, period=Q)], period=Q)
    far = layer.card('tealfar', 20013)
    far.ridge(hill, lo=0.08, hi=0.55, fall=160, spacing=3.0, crest=0.9, crest_weight=0.6, width=0.6, mist=0.8)
    far.firs(hill, size=9, depth=320, lo=0.12, hi=0.6)
    #--- The red woods under the hill in two ranks, packed shoulder to shoulder, the far one in the haze with no contour.
    for paper, base, hs, lo, hi, fall, contour, sd in (('rustfar', 545, (40, 90), 0.02, 0.3, 80, False, 20014), ('rust', 635, (60, 130), 0.06, 0.55, 100, True, 20015)):
        w = Wave(rnd, base, ((2, 10), (5, 8)), (8, 30, 2.0), period=Q)
        card = layer.card(paper, sd)
        card.ridge(w, lo=lo * 0.6, hi=hi * 0.7, fall=fall, flat=30, spacing=3.0, crest=0, width=0.6, mist=0.9)
        for row in range(2):
            x = rnd.uniform(0, 30)
            while x < Q:
                h = rnd.uniform(*hs)
                fw = h * rnd.uniform(0.4, 0.6)
                card.feature(x, fw, woods.spruce(rnd, x, w.at(x) + h * rnd.uniform(0.2, 0.32) + row * fall * 0.25, h, fw, lo, hi, contour))
                x += fw * rnd.uniform(0.45, 0.8)
    stems = layer.card('teal', 20016)
    for x in scatter(rnd, 34, 70, period=Q):
        h = rnd.uniform(280, 660)
        base = rnd.uniform(650, 740)
        stems.feature(x, h * 0.3, woods.larch(rnd, x, base, h, rnd.uniform(-0.04, 0.04) * h))
    for x in scatter(rnd, 9, 300, period=Q):
        h = rnd.uniform(80, 140)
        stems.feature(x, h * 0.4, woods.spruce(rnd, x, rnd.uniform(700, 740), h, h * 0.42))
    near = Wave(rnd, 790, ((3, 18), (7, 10)), (10, 40, 2.0), period=Q)
    scrub = layer.card('redleaf', 20017)
    scrub.ridge(near, lo=0.15, hi=0.7, fall=140, flat=30, spacing=2.9, crest=0, width=0.62, mist=0.6)
    #--- The red scrub in front: small bushes crowded along the foot, two rows, the near one bigger.
    for row, (n, ws, dy) in enumerate(((70, (60, 120), (-40, -10)), (48, (90, 170), (0, 40)))):
        for x in scatter(rnd, n, Q / n * 0.6, period=Q):
            bw = rnd.uniform(*ws)
            scrub.feature(x, bw, woods.shrub(rnd, x, near.at(x) + rnd.uniform(*dy), bw, bw * rnd.uniform(0.6, 0.9)))
    front = layer.card('teal', 20018)
    for x in scatter(rnd, 4, 900, period=Q):
        h = rnd.uniform(140, 200)
        front.feature(x, h * 0.4, woods.spruce(rnd, x, 900, h, h * 0.4))
    return layer


#--- Six trees a tile: a green crown, bare ones, a pine or a red crown, dead snags with the machine grown into them.
MIXED = [
    [dict(kind='broad', x=528, base=850, top=185, w=620, cb=600, paper='lime', profile='wide', trunk=40, lean=-0.55, crown_lean=0.0),
     dict(kind='bare', x=1070, base=815, top=40, w=760, fork=560, trunk=30, limbs=5, spread=28, depth=4, ribs=0.25),
     dict(kind='bare', x=1527, base=814, top=568, w=330, fork=740, trunk=12, limbs=4, depth=3, ribs=0),
     dict(kind='pine', x=1981, base=850, top=0, w=640, trunk=22, paper='pinegreen', lo=0.25, hi=0.95),
     dict(kind='snag', x=2602, base=850, top=5, w=520, trunk=50, fork=420, bark='snag', arms=((132, 0.6), (50, 0.55), (98, 0.3)), bands=(0.22,),
          ops=[{'Op': 'port', 'At': [2604, 430], 'R': 13, 'Ribbed': True}]),
     dict(kind='bare', x=3223, base=850, top=238, w=880, fork=640, trunk=26, limbs=6, spread=26, depth=4, ribs=0.25)],
    [dict(kind='bare', x=423, base=845, top=240, w=630, fork=640, trunk=18, limbs=5, depth=4, ribs=0),
     dict(kind='broad', x=674, base=850, top=13, w=640, cb=674, paper='darkleaf', glint='orange', trunk=22, lo=0.2, hi=0.9),
     dict(kind='snag', x=1413, base=845, top=15, w=490, trunk=40, fork=500, bark='snag', arms=((135, 0.7), (55, 0.6))),
     dict(kind='broad', x=2113, base=850, top=5, w=740, cb=687, paper='maple', profile='round', trunk=18),
     dict(kind='broad', x=2919, base=850, top=13, w=780, cb=760, paper='darkleaf', glint='orange', trunk=24, lo=0.2, hi=0.9),
     dict(kind='broad', x=3302, base=850, top=13, w=570, cb=700, paper='darkleaf', glint='orange', trunk=20, lean=0.08, lo=0.2, hi=0.9)],
    [dict(kind='snag', x=300, base=850, top=60, w=420, trunk=44, fork=450, bark='snag', arms=((128, 0.6), (58, 0.5)), plate=(0.25, 0.45)),
     dict(kind='broad', x=900, base=850, top=120, w=600, cb=620, paper='lime', profile='wide', trunk=30),
     dict(kind='bare', x=1550, base=840, top=50, w=760, fork=560, trunk=28, limbs=5, spread=30, depth=4, ribs=0.25),
     dict(kind='broad', x=2250, base=850, top=120, w=560, cb=690, paper='maple', profile='round', trunk=16),
     dict(kind='pine', x=2850, base=850, top=20, w=560, trunk=20, paper='pinegreen', lo=0.25, hi=0.95),
     dict(kind='broad', x=3350, base=850, top=60, w=520, cb=700, paper='darkleaf', glint='orange', trunk=20, lo=0.2, hi=0.9)],
]


def mixed():
    layer = Layer('Layer1', 851 + DEEP, 'Six trees a tile: green, bare, dead, a pine, red and orange in their autumn.', tiles=3, w=3699)
    return trees(land(layer, 20190, 'Layer1'), MIXED, 20100)


def layers():
    return [larches(), mixed(), six()]
