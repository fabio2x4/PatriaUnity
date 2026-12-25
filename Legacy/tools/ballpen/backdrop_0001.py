"""Folder 0001 (L21, L22), the photographs redrawn in pen (Fabio, 2026-11-10): ranks of pines going up into the fog, two broad trees a
tile in front of them, six trees of all kinds a tile nearest. Each layer keeps its photographs' size and colours and gains a third tile
after their pattern. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py 0001
"""
import numpy as np

from backdrop import Layer, Wave, scatter
import woods
from landscape import shift

FOLDER = '0001'
FADES = {'Layer0': 0.42, 'Layer1': 0.3, 'Layer2': 0.2}
SKY_W, TREE_H = 1390, 851


def pines():
    layer = Layer('Layer0', 900, 'Pines in the fog: the fog in level strokes, rank under rank of firs coming out of it, darker and nearer down to the foot.',
                  tiles=3, w=SKY_W, ext='jpg')
    Q = layer.w * layer.tiles
    rnd = np.random.default_rng(10011)
    #--- The fog light overhead and greying down into the woods, as the photograph's.
    layer.card('fog', 10012).op({'Op': 'sky', 'Horizon': 900, 'Top': 0.03, 'Bottom': 0.3, 'Spacing': 3.4, 'Length': [90, 260]})
    #--- Rank under rank: a band of misted wood, firs standing up out of it, the next band's mist over their feet.
    for i, (base, n, hs, paper, lo, hi, fall, contour) in enumerate(((330, 80, (40, 95), 'fog', 0.02, 0.16, 60, False),
                                                                    (405, 70, (50, 120), 'fogfar', 0.03, 0.26, 70, False),
                                                                    (485, 62, (60, 150), 'fogfar', 0.06, 0.4, 80, False),
                                                                    (575, 52, (80, 180), 'pine', 0.12, 0.6, 100, True),
                                                                    (675, 44, (100, 220), 'pine', 0.28, 0.85, 140, True),
                                                                    (785, 36, (120, 270), 'pine', 0.5, 0.98, 200, True))):
        card = layer.card(paper, 10020 + i)
        w = Wave(rnd, base, ((1, 16), (3, 10)), (6, 24, 2.0), period=Q)
        card.ridge(w, lo=lo * 0.6, hi=hi * 0.75, fall=fall, flat=30, spacing=3.0, crest=0, width=0.6, mist=0.9)
        #--- Packed shoulder to shoulder, two or three rows deep, the back row first.
        for row in range(3 if contour else 2):
            x = rnd.uniform(0, 40)
            while x < Q:
                h = rnd.uniform(*hs) * (0.85 + 0.15 * row)
                fw = h * rnd.uniform(0.3, 0.4)
                card.feature(x, fw, woods.spruce(rnd, x, w.at(x) + h * rnd.uniform(0.2, 0.32) + row * fall * 0.18, h, fw, lo, hi, contour))
                x += fw * rnd.uniform(0.45, 0.85)
    return layer


def trees(layer, specs, seed):
    """Each tree on cards of its own, in tile k at k widths along."""
    rnd = np.random.default_rng(seed)
    for k, tile in enumerate(specs):
        for i, s in enumerate(tile):
            s = dict(s)
            x0 = s['x']
            s['x'] = x0 + k * layer.w
            cx = s['x'] + s.get('lean', 0.0) * (s['base'] - s['top']) * 0.5
            reach = abs(cx - s['x']) + s['w'] / 2 + 60
            extra = s.pop('ops', [])
            for j, (paper, ops) in enumerate(woods.tree(rnd, s)):
                if j == 0 and extra:
                    ops = ops + [shift(o, k * layer.w) for o in extra]
                layer.card(paper, seed + 100 * k + 10 * i + j).feature((cx + s['x']) / 2, reach, ops)
    return layer


#--- Two broad trees a tile: tile 0 dark and olive, tile 1 both dark, tile 2 olive and dark, the machine in a trunk's collar or plate.
PAIRS = [
    [dict(kind='broad', x=290, base=850, top=15, w=580, cb=640, paper='leafdark', profile='oval', trunk=24, bands=(0.3,)),
     dict(kind='broad', x=862, base=850, top=25, w=500, cb=690, paper='olive', profile='tiered', trunk=22)],
    [dict(kind='broad', x=297, base=848, top=30, w=540, cb=560, paper='leafdark', profile='round', trunk=22),
     dict(kind='broad', x=755, base=838, top=9, w=520, cb=640, paper='leafdark', profile='oval', trunk=22, lean=0.11)],
    [dict(kind='broad', x=330, base=846, top=22, w=560, cb=600, paper='olive', profile='oval', trunk=24),
     dict(kind='broad', x=880, base=850, top=40, w=470, cb=660, paper='leafdark', profile='tiered', trunk=22, plate=(0.3, 0.5))],
]

#--- Six trees a tile, every one of another kind: clumps, cones, an airy one, a flowering one, a dead one.
SIX = [
    [dict(kind='multi', x=255, base=832, top=15, w=470, cb=560, paper='leaf', profile='column', stems=5, trunk=10, size=40, holes=4, hi=0.7, sparse=0.7),
     dict(kind='multi', x=700, base=825, top=20, w=330, cb=380, paper='leaflight', profile='oval', stems=3, trunk=9, size=50, leaf=26),
     dict(kind='broad', x=1062, base=850, top=0, w=500, cb=720, paper='leafgrey', profile='tiered', trunk=10, size=38, holes=4, hi=0.7, sparse=0.85, limbs=7),
     dict(kind='flower', x=2350, base=835, top=10, w=510, cb=660, paper='leaf', profile='round', trunk=10, lean=0.03, lo=0.15, hi=0.85),
     dict(kind='cone', x=2812, base=820, top=30, w=380, cb=600, paper='leaflight', trunk=12),
     dict(kind='cone', x=3200, base=817, top=6, w=280, cb=620, paper='leaflight', trunk=10, size=34)],
    [dict(kind='broad', x=268, base=835, top=15, w=540, cb=540, paper='leaf', profile='round', trunk=18, bands=(0.4,)),
     dict(kind='broad', x=805, base=835, top=18, w=450, cb=470, paper='leaf', profile='oval', trunk=12, leaf=28, lo=0.15, hi=0.9),
     dict(kind='broad', x=1155, base=850, top=275, w=320, cb=680, paper='leafgrey', profile='oval', trunk=8, size=30, holes=4, hi=0.7, sparse=0.85, limbs=6),
     dict(kind='cone', x=1736, base=850, top=0, w=460, cb=700, paper='leaflight', trunk=12),
     dict(kind='multi', x=2375, base=850, top=0, w=400, cb=720, paper='leaf', profile='column', stems=3, trunk=10, size=40),
     dict(kind='bare', x=3092, base=844, top=27, w=740, fork=520, trunk=30, limbs=5, spread=32, depth=4, ribs=0.25,
          ops=[{'Op': 'port', 'At': [3094, 528], 'R': 11, 'Ribbed': True}])],
    [dict(kind='cone', x=230, base=840, top=20, w=400, cb=640, paper='leaflight', trunk=12),
     dict(kind='flower', x=700, base=835, top=60, w=420, cb=600, paper='leaf', profile='round', trunk=10, lo=0.15, hi=0.85),
     dict(kind='multi', x=1100, base=850, top=10, w=360, cb=600, paper='leafgrey', profile='column', stems=3, trunk=9, size=36, holes=6, hi=0.7),
     dict(kind='broad', x=1800, base=840, top=15, w=560, cb=560, paper='leaf', profile='round', trunk=18),
     dict(kind='broad', x=2420, base=850, top=120, w=420, cb=700, paper='leafgrey', profile='tiered', trunk=9, size=34, holes=4, hi=0.7, sparse=0.85, limbs=6),
     dict(kind='bare', x=3080, base=845, top=260, w=400, fork=640, trunk=16, limbs=4, depth=3, ribs=0.25)],
]


#--- The ground each row stands on (Fabio, 2026-11-25: the trees were floating): a wide strip of land along the foot of the tiles, its crest
#--- under the trunks' feet, drawn first so the trees stand over it. (crest y, paper) by layer.
LAND = {'Layer1': (772, 'moss'), 'Layer2': (764, 'lichen')}
#--- The land runs on DEEP under the old foot, so no straight cut rises into the view when it scrolls up or the view draws back
#--- (Fabio, 2026-11-25: the strips still floated in places); the rows are laid by their tops, so nothing above moves.
DEEP = 400


def land(layer, seed, name=None):
    """A wide strip of grassy land at the foot of a row of trees, wrapping at the layer's own width."""
    base, paper = LAND[name or layer.name]
    rnd = np.random.default_rng(seed)
    w = Wave(rnd, base, ((1, 8), (2, 6), (5, 4)), (7, 30, 2.4), period=layer.w * layer.tiles)
    layer.card(paper, seed).ridge(w, lo=0.16, hi=0.62, fall=46, flat=70, spacing=3.0, crest=1.0, width=0.6)
    return layer


def pairs():
    layer = Layer('Layer1', TREE_H + DEEP, 'Two broad trees a tile, dark green and olive, tall slender trunks, on a strip of land.', tiles=3, w=1368)
    return trees(land(layer, 10190), PAIRS, 10100)


def six():
    layer = Layer('Layer2', TREE_H + DEEP, 'Six trees a tile, every one another kind: clumps, cones, an airy one, one in flower, a dead one; on a strip of land.', tiles=3, w=3500)
    return trees(land(layer, 10290), SIX, 10200)


def layers():
    return [pines(), pairs(), six()]
