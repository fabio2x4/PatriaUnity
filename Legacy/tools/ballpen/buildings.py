"""Writes the buildings of L1 and L2 and L3's bohío as ballpen drawings (art/ballpen/<Name>.json) and adds them to art/ballpen.json.

Drawn in the flower sheet's manner (2026-10-28): tiles as rows of grooved pipes, columns and drainpipes as grooved pipes, openings
deep in shadow, a cast shadow under every cornice and eave, and in each one a piece of the machine (a ribbed eye for a window, a
conduit down a wall, a riveted strap, a ridge that frays like a cut hose). Sizes and the places the level leans on are kept:
Mercier's balcony and roof (the drainpipe is the climbable's own picture), Gómez's house's footprint, the hut where the oar leans, and the bohío's door, now drawn
inside its house.enter volume.
Run: py tools/ballpen/buildings.py, then py tools/ballpen/build.py BP015CHURCH ... --register
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from architecture import arched
from pen import smooth

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
SOURCE = os.path.join(ROOT, 'art', 'ballpen')
SHEET = os.path.join(ROOT, 'art', 'ballpen.json')


def op(name, **kw):
    return dict(Op=name, **{''.join(p.capitalize() for p in k.split('_')): v for k, v in kw.items()})


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def under(x0, x1, y, reach, hi=0.85):
    """The shadow a cornice or eave along y casts on the wall below it."""
    return op('shadow', points=box(x0, y, x1, y + reach + 4), edge=[[x0, y + 1], [x1, y + 1]], reach=reach, hi=hi)


def frame(x, y, w, h, arch, lo=0.06, hi=0.4):
    """A stone surround a little larger than its opening."""
    return op('form', points=[[round(a, 1), round(b, 1)] for a, b in arched(x, y, w, h, arch)], sharp=True, fine=True, lo=lo, hi=hi, width=1.6)


def curve(points):
    """A curved outline as the many short sides a sharp op takes."""
    return [[round(x, 1), round(y, 1)] for x, y in smooth(points, step=6.0)]


def bell(cx, top, h):
    w = h * 0.5
    pts = [[cx - w, top + h], [cx - w * 0.8, top + h * 0.7], [cx - w * 0.55, top + h * 0.25], [cx, top], [cx + w * 0.55, top + h * 0.25], [cx + w * 0.8, top + h * 0.7], [cx + w, top + h]]
    return [op('form', points=pts, along=[[cx, top - 2], [cx, top + h + 2]], lo=0.1, hi=0.9, width=1.4),
            op('ball', at=[cx, top + h + 3], r=max(2.5, h * 0.08))]


def church():
    """A colonial church, gable to the street, the bell tower on its east side."""
    ops = [
        op('wall', points=box(24, 236, 360, 620)),
        op('courses', points=box(24, 236, 360, 620), course=18, block=52, weight=0.45),
        op('wall', points=curve([[14, 236], [60, 204], [118, 176], [150, 146], [192, 110], [234, 146], [266, 176], [324, 204], [370, 236]])),
        op('ball', at=[192, 102], r=9),
        op('port', at=[192, 188], r=26, ribbed=True),
        op('form', points=box(14, 228, 370, 246), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(24, 360, 246, 28),
    ]
    for x in (70, 314):
        ops += [op('form', points=[[x - 16, 246], [x + 16, 246], [x + 13, 262], [x - 13, 262]], sharp=True, fine=True, lo=0.1, hi=0.6),
                op('shadow', points=box(x + 12, 262, x + 26, 592), edge=[[x + 12, 262], [x + 12, 592]], reach=12, hi=0.7),
                op('tube', spine=[[x, 262], [x, 592]], width=24, style='groove', ribs=0.5, hi=0.85),
                op('form', points=[[x - 16, 592], [x + 16, 592], [x + 19, 608], [x - 19, 608]], sharp=True, fine=True, lo=0.1, hi=0.6)]
    ops += [
        frame(136, 404, 112, 206, 'round'),
        op('opening', at=[148, 420], size=[88, 190], arch='round', depth=16, door=True, plank=8),
        op('opening', at=[98, 300], size=[36, 72], arch='round', depth=8, bars=2),
        op('opening', at=[250, 300], size=[36, 72], arch='round', depth=8, bars=2),
        op('form', points=[[118, 606], [266, 606], [274, 620], [110, 620]], sharp=True, fine=True, lo=0.05, hi=0.45),
        # The tower: shaft, belfry with its bell, a dome lit from the west, the cross.
        op('wall', points=box(360, 252, 500, 620)),
        op('courses', points=box(360, 252, 500, 620), course=18, block=40, weight=0.45),
        op('opening', at=[414, 340], size=[32, 58], depth=8, louvers=4),
        op('wall', points=box(368, 126, 492, 242)),
        op('opening', at=[398, 144], size=[64, 98], arch='round', depth=14),
        op('tube', spine=[[404, 164], [456, 164]], width=8, style='groove', hi=0.8),
    ] + bell(430, 168, 40) + [
        op('form', points=box(354, 238, 506, 254), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(360, 500, 254, 24),
        op('form', points=box(360, 112, 500, 128), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(368, 492, 128, 18),
        op('form', points=[[372, 112], [378, 88], [394, 68], [430, 54], [466, 68], [482, 88], [488, 112]], along=[[430, 50], [430, 114]], lo=0.05, hi=0.85, width=1.6),
        op('outline', points=[[405, 110], [408, 86], [418, 66], [430, 56]], width=0.9, weight=0.8),
        op('outline', points=[[455, 110], [452, 86], [442, 66], [430, 56]], width=0.9, weight=0.8),
        op('tube', spine=[[430, 48], [430, 8]], width=5, style='groove', ribs=0.6),
        op('tube', spine=[[420, 20], [440, 20]], width=5, style='groove', ribs=0.6),
        op('ball', at=[430, 50], r=7),
        # The machine in it: a conduit down the joint of nave and tower, frayed where it leaves the belfry.
        op('tube', spine=[[357, 134], [355, 400], [358, 612]], width=10, style='groove', bands=[0.3, 0.7], cap='fray', cap2='socket'),
    ]
    return dict(Note='A colonial church on the watchers\' street in Cabo Haitiano: gable to the street, a bell tower east, the oculus a ribbed eye.',
                Size=[520, 620], Seed=1561, Paper='papel', Ops=ops)


def chapel():
    """A smaller chapel with an espadaña, its bell hung from a grooved yoke."""
    ops = [
        op('form', points=[[10, 262], [36, 252], [36, 480], [4, 480]], sharp=True, fine=True, lo=0.1, hi=0.55),
        op('form', points=[[344, 252], [370, 262], [376, 480], [344, 480]], sharp=True, fine=True, lo=0.1, hi=0.55),
        op('wall', points=box(22, 190, 358, 480)),
        op('courses', points=box(22, 190, 358, 480), course=16, block=48, weight=0.45),
        op('wall', points=[[60, 192], [60, 152], [104, 144], [140, 120], [140, 44], [190, 30], [240, 44], [240, 120], [276, 144], [320, 152], [320, 192]]),
        op('courses', points=[[140, 44], [240, 44], [240, 190], [140, 190]], course=14, block=34, weight=0.4),
        op('opening', at=[162, 64], size=[56, 86], arch='round', depth=12),
        op('tube', spine=[[166, 92], [214, 92]], width=8, style='groove', hi=0.8),
    ] + bell(190, 96, 34) + [
        op('rivets', path=[[150, 166], [230, 166]], spacing=10, r=1.6),
        op('form', points=[[132, 46], [190, 22], [248, 46], [190, 36]], fine=True, lo=0.1, hi=0.6, width=1.4),
        op('tube', spine=[[190, 30], [190, 2]], width=5, style='groove', ribs=0.6),
        op('tube', spine=[[180, 12], [200, 12]], width=5, style='groove', ribs=0.6),
        op('form', points=box(14, 184, 366, 198), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(22, 358, 198, 24),
        op('port', at=[190, 270], r=16, ribbed=True),
        frame(140, 318, 100, 162, 'round'),
        op('opening', at=[150, 330], size=[80, 150], arch='round', depth=14, door=True, plank=8),
        op('opening', at=[66, 250], size=[40, 66], depth=8, louvers=4),
        op('opening', at=[274, 250], size=[40, 66], depth=8, louvers=4),
        op('form', points=[[128, 468], [252, 468], [260, 480], [120, 480]], sharp=True, fine=True, lo=0.05, hi=0.45),
    ]
    return dict(Note='A chapel on the watchers\' street in Cabo Haitiano: an espadaña with its bell on a grooved yoke, buttresses, a ribbed eye over the door.',
                Size=[380, 480], Seed=1697, Paper='gris', Ops=ops)


def mercier():
    """Mercier's house: the roof he climbs to, the balcony Lola weeps on, the drainpipe between them at its west end."""
    ops = [
        op('wall', points=box(6, 52, 454, 200)),
        op('wall', points=box(6, 214, 454, 480)),
        op('courses', points=box(6, 240, 454, 480), course=22, block=64, weight=0.5),
        op('tiles', points=box(0, 6, 460, 40), width=12),
        op('form', points=box(0, 40, 460, 52), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(6, 454, 52, 26),
    ]
    for x in (130, 240, 350):
        ops.append(op('opening', at=[x, 74], size=[52, 126], depth=10, louvers=5))
    ops += [
        op('form', points=box(20, 200, 440, 214), sharp=True, fine=True, lo=0.15, hi=0.6),
        under(20, 440, 214, 24),
    ]
    for x in (34, 130, 226, 322, 426):
        ops.append(op('form', points=[[x - 6, 214], [x + 6, 214], [x + 2, 232], [x - 2, 232]], sharp=True, fine=True, lo=0.2, hi=0.7, width=1.2))
    for x in range(30, 436, 16):
        ops.append(op('tube', spine=[[x, 172], [x, 199]], width=4, style='groove', ribs=0.7, hi=0.6, contour=0.9))
    ops += [
        op('tube', spine=[[20, 168], [440, 168]], width=6, style='groove', ribs=0.5, hi=0.7),
        op('opening', at=[52, 330], size=[64, 150], arch='segment', depth=12, door=True, plank=8),
        frame(186, 308, 90, 172, 'round'),
        op('opening', at=[196, 320], size=[70, 160], arch='round', depth=16),
        op('opening', at=[330, 330], size=[60, 90], depth=10, bars=3),
    ]
    return dict(Note="Millevoye Mercier's house in Cabo Haitiano: the tiled roof he reaches by the drainpipe, the balcony Lola weeps on.",
                Size=[460, 480], Seed=1895, Paper='turquesa', Ops=ops)


def drainpipe():
    """The drainpipe up Mercier's house, drawn as the climbable's own picture, the length of the climb (56 to 262)."""
    return dict(Note="The drainpipe he climbs from Mercier's balcony to the roof: a grooved pipe, collared, the climbable's picture.",
                Size=[40, 206], Seed=3, Paper='turquesa', Ops=[
                    op('tube', spine=[[20, 2], [20, 120], [21, 204]], width=13, style='groove', bands=[0.12, 0.45, 0.8]),
                    op('form', points=[[8, 0], [32, 0], [28, 12], [12, 12]], sharp=True, fine=True, lo=0.15, hi=0.7, width=1.4)])


def doorway():
    """A deep doorway alone in the street: cover from a watcher's lantern."""
    outer = [[4, 174], [4, 40], [20, 14], [48, 4], [76, 14], [92, 40], [92, 174]]
    return dict(Note="A deep stone doorway on the watchers' street: cover from a lantern, its arch dark to the back.",
                Size=[96, 176], Seed=12, Paper='gris', Ops=[
                    op('form', points=outer, sharp=True, fine=True, lo=0.05, hi=0.45),
                    op('courses', points=outer, course=16, block=30, weight=0.45),
                    op('opening', at=[16, 24], size=[64, 152], arch='round', depth=24),
                    op('form', points=[[42, 4], [54, 4], [52, 24], [44, 24]], sharp=True, fine=True, lo=0.1, hi=0.6, width=1.3)])


def gomez():
    """A wooden house in Montecristi: a hipped roof of barrel tiles, plank walls, shutters."""
    return dict(Note="A wooden house in Montecristi, Gómez's and its neighbours: barrel tiles, planks, louvred shutters, a downpipe of the machine.",
                Size=[420, 300], Seed=1895, Paper='ocre', Ops=[
                    op('wall', points=box(26, 116, 394, 298), grain=90),
                    op('courses', points=box(26, 116, 394, 298), course=10, angle=90, joints=False, weight=0.6),
                    op('tiles', points=[[40, 22], [380, 22], [414, 118], [6, 118]], width=12),
                    op('tube', spine=[[36, 22], [384, 22]], width=10, style='groove', ribs=0.5),
                    under(26, 394, 118, 30),
                    op('tube', spine=[[30, 118], [30, 298]], width=12, style='groove', ribs=0.6, hi=0.75),
                    op('tube', spine=[[390, 118], [390, 298]], width=12, style='groove', ribs=0.6, hi=0.75),
                    op('opening', at=[182, 170], size=[58, 128], depth=10, door=True, plank=7),
                    op('opening', at=[74, 160], size=[58, 64], depth=8, louvers=5),
                    op('opening', at=[288, 160], size=[58, 64], depth=8, louvers=5),
                    op('tube', spine=[[406, 112], [406, 292]], width=9, style='groove', bands=[0.5], cap2='socket'),
                    op('form', points=[[170, 290], [252, 290], [258, 300], [164, 300]], sharp=True, fine=True, lo=0.05, hi=0.45)])


def hut():
    """The fisherman's hut on the coast road: a small bohío of thatch and boards, where the oar leans."""
    return dict(Note="The fisherman's hut on the coast road, a small bohío: guano thatch, a ridge like a cut hose, yagua boards.",
                Size=[260, 200], Seed=7, Paper='ocre', Ops=[
                    op('wall', points=box(22, 92, 238, 198), grain=90),
                    op('courses', points=box(22, 92, 238, 198), course=9, angle=90, joints=False, weight=0.65),
                    under(22, 238, 94, 26),
                    op('opening', at=[100, 120], size=[46, 78], depth=10),
                    op('tube', spine=[[26, 92], [26, 198]], width=9, style='groove', ribs=0.6, hi=0.8),
                    op('tube', spine=[[234, 92], [234, 198]], width=9, style='groove', ribs=0.6, hi=0.8),
                    op('thatch', points=[[36, 16], [224, 16], [256, 98], [4, 98]], course=13, fringe=8),
                    op('tube', spine=[[30, 15], [230, 15]], width=9, style='groove', cap='fray', cap2='fray', hi=0.85)])


def bohio():
    """The bohío at the end of L3: thatch, boards, the door he lies down inside."""
    return dict(Note="The bohío they reached at the end of L3, 'Llegamos a una casa': thatch over boards, its open door within house.enter.",
                Size=[380, 262], Seed=1895, Paper='ocre', Ops=[
                    op('wall', points=box(36, 116, 344, 258), grain=90),
                    op('courses', points=box(36, 116, 344, 258), course=10, angle=90, joints=False, weight=0.65),
                    under(36, 344, 118, 30),
                    op('opening', at=[52, 146], size=[54, 112], depth=12),
                    op('opening', at=[230, 152], size=[62, 52], depth=8, louvers=5),
                    op('tube', spine=[[40, 116], [40, 258]], width=10, style='groove', ribs=0.6, hi=0.8),
                    op('tube', spine=[[196, 116], [196, 258]], width=10, style='groove', ribs=0.6, hi=0.8),
                    op('tube', spine=[[340, 116], [340, 258]], width=10, style='groove', ribs=0.6, hi=0.8),
                    op('thatch', points=[[70, 10], [310, 10], [378, 122], [2, 122]], course=15, fringe=9),
                    op('tube', spine=[[62, 9], [318, 9]], width=10, style='groove', cap='fray', cap2='fray', hi=0.85)])


def galerie(paper, seed):
    """A maison à galerie of the Cap: an arcade of stone over the walk, a wooden storey above with louvred doors onto a balcony, a hipped roof."""
    ops = [
        op('wall', points=box(20, 296, 540, 512)),
        op('courses', points=box(20, 296, 540, 512), course=20, block=60, weight=0.45),
        op('wall', points=box(20, 104, 540, 290), grain=90),
        op('courses', points=box(20, 104, 540, 290), course=11, angle=90, joints=False, weight=0.55),
        op('tiles', points=[[64, 18], [496, 18], [554, 96], [6, 96]], width=12),
        op('tube', spine=[[60, 18], [500, 18]], width=10, style='groove', ribs=0.5),
        op('form', points=box(2, 94, 558, 106), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(20, 540, 106, 26),
    ]
    for x in (54, 176, 298, 420):
        ops.append(op('opening', at=[x, 124], size=[66, 152], depth=10, louvers=5))
    ops += [op('form', points=box(8, 282, 552, 296), sharp=True, fine=True, lo=0.12, hi=0.6), under(20, 540, 296, 30)]
    for x in range(16, 548, 14):
        ops.append(op('tube', spine=[[x, 250], [x, 281]], width=4, style='groove', ribs=0.7, hi=0.6, contour=0.9))
    ops.append(op('tube', spine=[[10, 248], [550, 248]], width=7, style='groove', ribs=0.5, hi=0.7))
    for k in range(4):
        x = 36 + k * 126
        ops += [frame(x - 8, 320, 116, 194, 'round'), op('opening', at=[x, 330], size=[100, 184], arch='round', depth=24)]
    #--- The machine in it: rivets along the balcony's beam, a downpipe ending in a socket.
    ops += [op('rivets', path=[[16, 289], [544, 289]], spacing=16, r=1.4),
            op('tube', spine=[[548, 100], [548, 508]], width=9, style='groove', bands=[0.4], cap2='socket'),
            op('form', points=box(6, 508, 554, 520), sharp=True, fine=True, lo=0.05, hi=0.45)]
    return dict(Note="A maison à galerie in Cabo Haitiano: a stone arcade over the walk, a wooden storey with louvred doors on a balcony, a hipped roof of tiles.",
                Size=[560, 520], Seed=seed, Paper=paper, Ops=ops)


def balcon(paper, seed):
    """A stone town house of two storeys, tall shuttered doors on both, an iron balcony across the upper one, a low roof behind a cornice."""
    ops = [
        op('tiles', points=[[40, 2], [360, 2], [394, 44], [6, 44]], width=12),
        op('wall', points=box(12, 56, 388, 496)),
        op('courses', points=box(12, 56, 388, 496), course=20, block=58, weight=0.45),
        op('form', points=box(0, 42, 400, 58), sharp=True, fine=True, lo=0.12, hi=0.55),
        op('tube', spine=[[2, 50], [398, 50]], width=9, style='groove', ribs=0.5, hi=0.8),
        under(12, 388, 58, 26),
    ]
    for x in (50, 168, 286):
        ops.append(op('opening', at=[x, 92], size=[64, 152], arch='segment', depth=10, louvers=5))
    ops += [op('form', points=box(26, 244, 374, 256), sharp=True, fine=True, lo=0.15, hi=0.6), under(30, 370, 256, 22)]
    for x in range(32, 372, 9):
        ops.append(op('tube', spine=[[x, 214], [x, 243]], width=2.6, ribs=0))
    ops.append(op('tube', spine=[[28, 212], [372, 212]], width=5, style='groove', ribs=0.5, hi=0.7))
    #--- The ironwork's rosettes are the machine: small ribbed sockets along the rail.
    for x in range(56, 360, 52):
        ops.append(op('port', at=[x, 228], r=6, ribbed=True))
    ops += [
        op('form', points=box(6, 270, 394, 280), sharp=True, fine=True, lo=0.12, hi=0.5),
        under(12, 388, 280, 18),
        frame(152, 304, 96, 192, 'segment'),
        op('opening', at=[160, 312], size=[80, 184], arch='segment', depth=14, door=True, plank=8),
        op('opening', at=[50, 330], size=[64, 120], depth=10, bars=3),
        op('opening', at=[286, 330], size=[64, 120], depth=10, bars=3),
        op('form', points=[[150, 490], [250, 490], [256, 500], [144, 500]], sharp=True, fine=True, lo=0.05, hi=0.45),
    ]
    return dict(Note="A stone town house in Cabo Haitiano: two storeys of tall shuttered doors, an iron balcony with rosettes, a cornice over a low roof.",
                Size=[400, 500], Seed=seed, Paper=paper, Ops=ops)


def magasin(paper, seed):
    """A merchant's warehouse near the quay: one tall storey of stone, three great arched doors, a loft with a hoist beam and its wheel."""
    ops = [
        op('tiles', points=[[70, 12], [470, 12], [532, 92], [8, 92]], width=12),
        op('tube', spine=[[66, 12], [474, 12]], width=10, style='groove', ribs=0.5),
        op('wall', points=box(236, 22, 304, 92)),
        op('opening', at=[250, 38], size=[40, 50], depth=8, door=True, plank=7),
        op('tiles', points=[[226, 8], [314, 8], [322, 26], [218, 26]], width=10),
        op('form', points=box(2, 90, 538, 102), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(16, 524, 102, 28),
        op('wall', points=box(16, 102, 524, 436)),
        op('courses', points=box(16, 102, 524, 436), course=22, block=74, weight=0.5),
    ]
    for x in (40, 210, 380):
        ops += [frame(x - 10, 186, 140, 250, 'round'), op('opening', at=[x, 196], size=[120, 240], arch='round', depth=18, door=True, plank=9)]
    #--- The hoist: a beam out of the loft, its wheel a ribbed socket, the rope down with a hook.
    ops += [op('tube', spine=[[296, 30], [372, 30]], width=10, style='groove', ribs=0.5, hi=0.8, cap2='ball'),
            op('port', at=[360, 42], r=9, ribbed=True),
            op('outline', points=[[369, 44], [369, 150]], width=1.2),
            op('ball', at=[369, 154], r=4),
            op('rivets', path=[[30, 146], [510, 146]], spacing=22, r=1.8),
            op('form', points=box(6, 430, 534, 440), sharp=True, fine=True, lo=0.05, hi=0.45)]
    return dict(Note="A merchant's warehouse in Cabo Haitiano: stone, three great arched doors, a hoist beam with its wheel and hook out of the loft.",
                Size=[540, 440], Seed=seed, Paper=paper, Ops=ops)


def case(paper, seed):
    """A small wooden house raised on a stone plinth: a galerie on posts, fretwork hung under the eave, a steep hipped roof with a dormer."""
    ops = [
        op('wall', points=box(30, 178, 350, 330), grain=90),
        op('courses', points=box(30, 178, 350, 330), course=10, angle=90, joints=False, weight=0.6),
        op('tiles', points=[[72, 30], [308, 30], [376, 172], [4, 172]], width=12),
        op('tube', spine=[[68, 30], [312, 30]], width=10, style='groove', ribs=0.5, cap='fray', cap2='fray'),
        op('wall', points=box(160, 74, 220, 132)),
        op('opening', at=[172, 86], size=[36, 42], depth=6, louvers=4),
        op('tiles', points=[[152, 58], [228, 58], [236, 76], [144, 76]], width=10),
        op('form', points=box(0, 170, 380, 182), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(30, 350, 182, 30),
    ]
    #--- The fretwork, a row of cut drops along the eave.
    for x in range(10, 372, 14):
        ops.append(op('form', points=[[x, 182], [x + 10, 182], [x + 5, 194]], sharp=True, lo=0.05, hi=0.4, passes=1, width=1.0))
    ops += [op('opening', at=[64, 196], size=[56, 134], depth=10, louvers=5),
            op('opening', at=[260, 196], size=[56, 134], depth=10, louvers=5),
            op('opening', at=[160, 214], size=[60, 76], depth=8, bars=3)]
    for x in range(22, 360, 12):
        ops.append(op('tube', spine=[[x, 294], [x, 328]], width=3.6, style='groove', ribs=0.7, hi=0.6, contour=0.9))
    ops.append(op('tube', spine=[[14, 292], [366, 292]], width=6, style='groove', ribs=0.5, hi=0.7))
    for x in (18, 130, 250, 362):
        ops.append(op('tube', spine=[[x, 182], [x, 330]], width=10, style='groove', ribs=0.5, hi=0.8, bands=[0.15]))
    ops += [op('wall', points=box(10, 330, 370, 398)),
            op('courses', points=box(10, 330, 370, 398), course=17, block=46, weight=0.45),
            op('form', points=[[150, 330], [230, 330], [230, 352], [240, 352], [240, 376], [250, 376], [250, 398], [130, 398], [130, 376], [140, 376], [140, 352], [150, 352]],
               sharp=True, fine=True, lo=0.05, hi=0.45),
            op('port', at=[340, 364], r=8, ribbed=True)]
    return dict(Note="A small wooden house in Cabo Haitiano on a stone plinth: a galerie on posts, fretwork under the eave, a steep tiled roof and a dormer.",
                Size=[380, 400], Seed=seed, Paper=paper, Ops=ops)


def maison(paper, seed):
    """A house of two storeys, stone below, the upper one a wooden gallery under the roof's overhang, closed by jalousies to waist height."""
    ops = [
        op('wall', points=box(20, 316, 460, 536)),
        op('courses', points=box(20, 316, 460, 536), course=20, block=56, weight=0.45),
        op('wall', points=box(30, 110, 450, 300), grain=90),
        op('courses', points=box(30, 110, 450, 300), course=10, angle=90, joints=False, weight=0.55),
    ]
    for x in (70, 210, 350):
        ops.append(op('opening', at=[x, 130], size=[60, 150], depth=10, louvers=5))
    ops += [
        op('tiles', points=[[54, 8], [426, 8], [478, 108], [2, 108]], width=12),
        op('tube', spine=[[50, 8], [430, 8]], width=10, style='groove', ribs=0.5),
        op('form', points=box(0, 104, 480, 116), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(30, 450, 116, 34),
        op('wall', points=box(8, 250, 472, 302)),
        op('courses', points=box(8, 250, 472, 302), course=6, joints=False, weight=0.7),
    ]
    for x in (14, 166, 314, 466):
        ops.append(op('tube', spine=[[x, 116], [x, 302]], width=11, style='groove', ribs=0.5, hi=0.8))
    ops += [
        op('form', points=box(2, 300, 478, 316), sharp=True, fine=True, lo=0.12, hi=0.6),
        op('rivets', path=[[10, 308], [470, 308]], spacing=14, r=1.5),
        under(20, 460, 316, 30),
        frame(192, 348, 96, 188, 'segment'),
        op('opening', at=[200, 356], size=[80, 180], arch='segment', depth=14, door=True, plank=8),
        op('opening', at=[64, 372], size=[60, 100], depth=10, bars=3),
        op('opening', at=[356, 372], size=[60, 100], depth=10, bars=3),
        op('tube', spine=[[30, 320], [30, 532]], width=9, style='groove', bands=[0.5], cap2='socket'),
        op('form', points=[[190, 530], [290, 530], [296, 540], [184, 540]], sharp=True, fine=True, lo=0.05, hi=0.45),
    ]
    return dict(Note="A house in Cabo Haitiano: stone below, above a wooden gallery under the roof's overhang, closed by jalousies to the waist.",
                Size=[480, 540], Seed=seed, Paper=paper, Ops=ops)


BUILDINGS = {
    'BP015CHURCH': church,
    'BP016CHAPEL': chapel,
    'BP017HOUSEMERCIER': mercier,
    'BP018DOORWAY': doorway,
    'BP019HOUSEMC': gomez,
    #--- BP020HUT, the fisherman's hut, is montecristi.py's since 2026-11-20 (two cards: grey boards, brown guano).
    'BP021BOHIO': bohio,
    'BP022DRAINPIPE': drainpipe,
    #--- The watchers' streets as the Cap was built, French and no two alike side by side (Fabio, 2026-10-29).
    'BP198GALERIE': lambda: galerie('turquesa', 1981),
    'BP198GALERIEB': lambda: galerie('brown', 1982),
    'BP199BALCON': lambda: balcon('ocre', 1991),
    'BP200MAGASIN': lambda: magasin('gris', 2001),
    'BP201CASE': lambda: case('papel', 2011),
    'BP201CASEB': lambda: case('turquesa', 2012),
    'BP202MAISON': lambda: maison('rojo', 2021),
}


def write(name, doc):
    """One op to a line, so the file reads like the others."""
    lines = ['{', ' "Note": %s,' % json.dumps(doc['Note'], ensure_ascii=False), ' "Size": %s, "Seed": %d, "Paper": %s,' % (json.dumps(doc['Size']), doc['Seed'], json.dumps(doc['Paper'])), ' "Ops": [']
    lines.append(',\n'.join('  ' + json.dumps(o, ensure_ascii=False) for o in doc['Ops']))
    lines += [' ]', '}']
    open(os.path.join(SOURCE, name + '.json'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')


def main():
    only = set(sys.argv[1:])
    book = json.load(open(SHEET, encoding='utf-8'))
    have = {e['Name'] for e in book['Drawings']}
    added = []
    for name, make in BUILDINGS.items():
        if only and name not in only:
            continue
        doc = make()
        write(name, doc)
        if name not in have:
            book['Drawings'].append(dict(Name=name, Note=doc['Note']))
            added.append(name)
        print(f'{name:20s} {doc["Size"][0]}x{doc["Size"][1]}  {len(doc["Ops"])} ops')
    if added:
        text = open(SHEET, encoding='utf-8').read().rstrip()
        tail = text.rfind(']')
        entries = ''.join(',\n    {\n      "Name": %s,\n      "Note": %s\n    }' % (json.dumps(n), json.dumps(next(e['Note'] for e in book['Drawings'] if e['Name'] == n), ensure_ascii=False)) for n in added)
        body = text[:tail].rstrip()
        open(SHEET, 'w', encoding='utf-8', newline='\n').write(body + entries + '\n  ' + text[tail:] + '\n')
        json.load(open(SHEET, encoding='utf-8'))
        print('added to the sheet:', ', '.join(added))


if __name__ == '__main__':
    main()
