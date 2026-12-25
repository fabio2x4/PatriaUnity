"""L9, La Mejorana on 5 May 1895 (CHAPTERS_PLAN.md "Proposed 2026-12-06"; DIARIO.md): the ingenio's batey en fiesta, the casa de
vivienda with its portal, a flamboyán in flower (they flower in May) whose low limb holds a catauro, the long table of the owner's feast.
The bohíos, the fogones, the carts, the hens and the horses are drawn already; these are what was missing.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/mejorana.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op, box, under
from countryside import card, plain, post, boxd, doorway, foot
import woods

#--- The flamboyán: its picture, the trunk's foot in it, and where the low limb (its own picture, one-way) meets the trunk.
TREE = (840, 640)
TRUNK = (500, 640)
#--- The low limb out west: its picture, and the world offset of its top-left from the trunk's foot.
LIMB = (340, 40)
LIMB_UP = 400
LIMB_AT = (-LIMB[0] + 14, -LIMB_UP)
#--- The tendal east of the flamboyán's trunk: a low floor of brick he hops onto, against which the cart comes to rest under the limb.
TENDAL = (520, 60)

#--- The casa de vivienda: its picture, the portal's floor in it (his line runs in front of the portal at this row).
HOUSE = (1180, 500)
HOUSE_FLOOR = 486
#--- The doorway in the middle of the portal, in the picture.
HOUSE_DOOR = (560, 330, 70, 150)


def flamboyan(seed):
    """A flamboyán in May: a short trunk splitting low into limbs that run out nearly level, the wide flat umbrella of fine leaves over
    them, red flower all over its top, long dark pods hanging under it, petals fallen round the foot. A socket in the fork. Three cards:
    the wood on bark, the leaves on leaf, the flowers on rojo."""
    rnd = np.random.default_rng(seed)
    W, H = TREE
    fx, fy = TRUNK[0], H - LIMB_UP - 40
    wood = woods.trunk(rnd, TRUNK[0], H - 6, fy, 46, 34, 0.0, bands=(0.62,))
    #--- The limbs out from the fork under the crown, nearly level, crooked; the west one low, toward the limb he walks.
    for ex, ey, w in ((-300, fy - 60, 20), (-200, fy - 130, 18), (-60, fy - 170, 16), (120, fy - 150, 17), (290, fy - 90, 20), (320, fy + 10, 22)):
        mid = [fx + ex * 0.5 + rnd.uniform(-20, 20), (fy + ey) / 2 - rnd.uniform(10, 30)]
        wood.append(op('tube', spine=[r1([fx, fy + 6]), r1(mid), r1([fx + ex, ey])], width=[w, 5], style='groove', ribs=0.45, hi=0.8, cap2='fray'))
    wood.append(op('port', at=r1([fx + 6, fy + 20]), r=11, ribbed=True))
    #--- The pods: long flat sabres hanging under the crown, dark.
    hung = [(rnd.uniform(fx - 360, fx + 330), rnd.uniform(fy - 60, fy - 10), rnd.uniform(40, 70), rnd.uniform(-10, 10)) for _ in range(14)]
    wood += foot(W, H)
    cx, top, cb = fx - 10, 18, fy - 40
    lumps = woods.lumps_in(rnd, cx, top, cb, W - 40, woods.PROFILES['wide'], 70, 0.0, 0.55)
    #--- Each pod starts inside the crown over it, never in the air under it.
    for px, py, L, bend in hung:
        over = [ly + ry * (1 - ((px - lx) / rx) ** 2) ** 0.5 for lx, ly, rx, ry, _ in lumps if abs(px - lx) < rx * 0.85]
        if over:
            py = min(py, max(over) - 12)
            wood.append(op('form', points=[r1([px - 2, py]), r1([px + 2, py]), r1([px + bend + 5, py + L]), r1([px + bend + 1, py + L + 4]), r1([px + bend - 3, py + L])],
                           lo=0.5, hi=0.95, passes=2, width=0.8))
    leaves = woods.crown(rnd, lumps, 0.08, 0.7, 4, 14, 3)
    flowers = []
    for lx, ly, rx, ry, edge in lumps:
        if rnd.random() < (0.9 if edge or ly < top + (cb - top) * 0.5 else 0.55):
            n = int(rnd.integers(2, 5))
            for k in range(n):
                hx, hy = lx + rnd.uniform(-rx * 0.7, rx * 0.7), ly - ry * rnd.uniform(-0.2, 0.7)
                flowers.append({'Op': 'form', 'Points': woods.ring(rnd, hx, hy, rx * rnd.uniform(0.22, 0.4), ry * rnd.uniform(0.2, 0.36), 9, (0.7, 1.25)),
                                'Lo': 0.02, 'Hi': 0.5, 'Passes': 1, 'Width': 0.7})
    #--- Petals fallen on the ground round the foot.
    for _ in range(40):
        px, py = rnd.uniform(fx - 380, fx + 320), rnd.uniform(H - 14, H - 3)
        flowers.append(op('form', points=[r1([px, py]), r1([px + 4, py - 2]), r1([px + 8, py]), r1([px + 4, py + 2])], lo=0.05, hi=0.5, passes=1, width=0.5))
    return [card(W, H, seed, 'bark', wood), card(W, H, seed + 1, 'leaf', leaves), card(W, H, seed + 2, 'rojo', flowers)]


def limb(seed):
    """The flamboyán's low limb out west, its top the picture's first row, so it is stood on: a grooved conduit thinning to a frayed end."""
    W, H = LIMB
    ops = [op('tube', spine=[[W - 2, 19], [W * 0.55, 17], [W * 0.2, 15], [40, 14]], width=[34, 12], style='groove', ribs=0.45, hi=0.8, cap2='fray'),
           op('rivets', path=[[W - 60, 19], [W - 150, 18]], spacing=16, r=1.6)]
    return [card(W, H, seed, 'bark', ops)]


def catauro(seed):
    """A catauro: a basket of yagua folded and tied, its mouth bound with a cord, something wrapped in it. On ocre."""
    W, H = 74, 60
    ops = [op('form', points=[[8, 14], [66, 12], [62, 56], [12, 58]], along=[[37, 12], [37, 58]], lo=0.1, hi=0.75, passes=2),
           op('outline', points=[[8, 14], [20, 6], [37, 10], [54, 4], [66, 12]], width=1.4),
           op('hatch', region=[[12, 6], [37, 10], [60, 6], [60, 14], [12, 16]], lo=0.3, hi=0.7, angle=10),
           op('tube', spine=[[6, 22], [37, 25], [68, 21]], width=4, ribs=0),
           op('shadow', points=[[10, 56], [64, 56], [64, 60], [10, 60]], edge=[[10, 56], [64, 56]], reach=4)]
    for x in range(16, 62, 9):
        ops.append(op('outline', points=[[x, 26], [x - 2, 54]], width=0.8))
    return [card(W, H, seed, 'ocre', ops)]


def casa(seed):
    """The casa de vivienda of the ingenio: a long low house of boards, whitewashed, under a hipped roof of clay tiles that runs on down
    over the portal along its front on rough horcones; doors and louvred windows in the shade of the portal, the floor of the portal a step
    up from the batey. One conduit grown down the east corner as a drainpipe. Two cards and the tiles: walls on papel, posts on ocre,
    tiles on brickcut."""
    rnd = np.random.default_rng(seed)
    W, H = HOUSE
    x0, x1, wall_top, side = 70, 1060, 170, 60
    floor = HOUSE_FLOOR
    walls = [op('wall', points=[[x1, wall_top], [x1 + side, wall_top - 12], [x1 + side, floor - 12], [x1, floor]], grain=90, lo=0.25, hi=0.62),
             op('courses', points=[[x1, wall_top], [x1 + side, wall_top - 12], [x1 + side, floor - 12], [x1, floor]], course=11, angle=90, joints=False, weight=0.7),
             op('wall', points=box(x0, wall_top, x1, floor), grain=90),
             op('courses', points=box(x0, wall_top, x1, floor), course=11, angle=90, joints=False, weight=0.55)]
    #--- The portal's shade on the wall behind it, deep under the roof.
    walls.append(op('hatch', region=boxd(x0, wall_top, x1, floor - 6), lo=0.12, hi=0.32, angle=15, spacing=3.4, passes=1))
    walls.append(under(x0, x1, wall_top, 90, hi=0.9))
    for k, x in enumerate((150, 330, 560, 780, 950)):
        if x == HOUSE_DOOR[0]:
            walls += doorway(x, HOUSE_DOOR[1], HOUSE_DOOR[2], HOUSE_DOOR[3])
        elif k % 2 == 0:
            walls.append(op('opening', at=[x, floor - 150], size=[66, 150], depth=12, door=True, plank=8))
        else:
            walls.append(op('opening', at=[x, wall_top + 90], size=[70, 90], depth=10, louvers=6))
    walls.append(op('tube', spine=[[x1 + side - 6, wall_top - 4], [x1 + side - 6, floor - 14]], width=9, style='groove', ribs=0.3, cap2='socket'))
    #--- The portal's floor: a low plinth of brick along the front, a step at the door.
    plinth = [op('form', points=box(20, floor - 4, x1 + side, H - 2), sharp=True, lo=0.15, hi=0.5, angle=5),
              op('courses', points=box(20, floor - 4, x1 + side, H - 2), course=6, block=30, weight=0.5)]
    posts = []
    for x in (34, 200, 370, 540, 700, 870, 1030, 1110):
        posts.append(post(x + rnd.uniform(-4, 4), 236, floor, 13))
    posts.append(op('tube', spine=[[24, 238], [1118, 232]], width=10, style='groove', ribs=0.5, hi=0.75))
    #--- The roof: its front slope down over the portal to the beam, the east hip going back in shade, the ridge a grooved pipe.
    roof = [op('tiles', points=[[1060, 40], [1150, 70], [1140, 228], [1120, 232]], width=12, angle=100, hi=0.9),
            op('tiles', points=[[230, 36], [1060, 36], [1124, 232], [14, 236]], width=13, angle=90, hi=0.8),
            op('shadow', points=[[1060, 36], [1080, 40], [1140, 230], [1120, 232]], edge=[[1060, 36], [1124, 232]], reach=16, hi=0.7),
            op('tube', spine=[[226, 34], [1064, 34]], width=10, style='groove', ribs=0.5, hi=0.8, cap='fray'),
            op('outline', points=[[14, 236], [1124, 232]], width=2.0)]
    return [card(W, H, seed, 'papel', walls + plinth), card(W, H, seed + 1, 'ocre', posts), card(W, H, seed + 2, 'brickcut', roof)]


def tendal(seed):
    """A tendal: the batey's old drying floor of brick laid on a low masonry step, worn at its west edge where carts have struck it,
    a drain grown into its face as a ribbed conduit. Brick on brickcut, its top on papel."""
    rnd = np.random.default_rng(seed)
    W, H = TENDAL
    face = [op('form', points=[[2, 10], [W - 2, 10], [W - 2, H - 1], [2, H - 1]], sharp=True, lo=0.12, hi=0.55, angle=8),
            op('courses', points=box(2, 12, W - 2, H - 1), course=9, block=26, weight=0.6),
            op('tube', spine=[[60, H - 14], [W - 80, H - 16]], width=8, style='groove', ribs=0.5, hi=0.8, cap='socket', cap2='fray')]
    for _ in range(5):
        x = rnd.uniform(4, 40)
        face.append(op('scribble', region=[[x, 12 + rnd.uniform(0, 20)], [x + 10, 14], [x + 8, 30], [x, 32]], density=0.6))
    top = [op('form', points=[[0, 0], [W, 0], [W - 2, 11], [2, 11]], sharp=True, lo=0.02, hi=0.3, angle=0),
           op('courses', points=box(2, 1, W - 2, 10), course=5, block=40, weight=0.4)]
    return [card(W, H, seed, 'brickcut', face), card(W, H, seed + 1, 'papel', top)]


def mesa(seed):
    """The owner's feast laid out in the batey: boards on two trestles, a cloth half over them, plates, gourds, a cazuela, a bottle of
    rum, a plucked hen on a board. Wood on ocre, the cloth and the crockery on papel."""
    rnd = np.random.default_rng(seed)
    W, H = 320, 104
    wood = [op('form', points=[[6, 34], [314, 30], [316, 44], [8, 48]], sharp=True, lo=0.1, hi=0.6, angle=4)]
    for x in (40, 270):
        wood += [op('tube', spine=[[x - 22, H - 2], [x + 18, 46]], width=6, ribs=0), op('tube', spine=[[x + 22, H - 2], [x - 18, 46]], width=6, ribs=0)]
    wood.append(op('shadow', points=[[8, 48], [316, 44], [316, 60], [8, 64]], edge=[[8, 48], [316, 44]], reach=12, hi=0.6))
    wood += [op('form', points=[[180, 32], [186, 6], [194, 6], [198, 32]], lo=0.4, hi=0.9, passes=2),
             op('form', points=[[220, 30], [226, 16], [262, 14], [268, 28]], lo=0.2, hi=0.7, passes=2, along=[[222, 22], [266, 22]])]
    cloth = [op('form', points=[[60, 32], [230, 30], [234, 52], [214, 58], [180, 54], [140, 60], [100, 54], [64, 58]], lo=0.03, hi=0.35, passes=2, angle=80)]
    for k, x in enumerate((76, 110, 150)):
        cloth.append(op('form', points=[r1([x + 14 * np.cos(a), 28 + 4 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]], lo=0.0, hi=0.3, passes=1, width=0.8))
    cloth += [op('ball', at=[40, 24], r=10), op('ball', at=[290, 22], r=11),
              op('form', points=[[120, 30], [124, 14], [158, 14], [162, 30]], lo=0.3, hi=0.85, passes=2)]
    for _ in range(6):
        cloth.append(op('dot', at=r1([rnd.uniform(70, 230), rnd.uniform(36, 50)]), r=1.2))
    return [card(W, H, seed, 'ocre', wood), card(W, H, seed + 1, 'papel', cloth)]


DRAWINGS = [
    ('BP1467FLAMBOYAN', 'L9 La Mejorana: a flamboyán in flower on his line in the batey, wide umbrella crown, pods; bark wood, leaf leaves, rojo flower. '
     'Its low limb out west is BP1468FLAMBOYANLIMB.', lambda: flamboyan(14671), {'Mipmaps': True}),
    ('BP1468FLAMBOYANLIMB', "L9 La Mejorana: the flamboyán's low limb out west, one-way, its top the first row; the catauro sits on it.", lambda: limb(14681), {}),
    ('BP1469CATAURO', 'L9 La Mejorana: a catauro of yagua tied at the mouth, pushable; breaks on landing with the torn page in it. On ocre.', lambda: catauro(14691), {}),
    ('BP1470CASAMEJORANA', 'L9 La Mejorana: the casa de vivienda of the ingenio, boards whitewashed under clay tiles, the portal along its front on horcones; '
     'behind his line.', lambda: casa(14701), {'Mipmaps': True}),
    ('BP1472TENDAL', "L9 La Mejorana: a low brick drying floor east of the flamboyán, solid; he hops onto it, the cart stops against it under the limb.",
     lambda: tendal(14721), {}),
    ('BP1471MESA', "L9 La Mejorana: the owner's feast on a table of boards and trestles in the batey, on his line.", lambda: mesa(14711), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
