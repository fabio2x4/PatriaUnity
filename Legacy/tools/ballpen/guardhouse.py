"""The garita on the road past the loma (PATRIA 3.4d, milestone 11): the border post on its stilts, its ladder and lookout deck, the water
barrel at its foot, the dead guásima the wind leaves the map in, and the map itself (Fabio, 2026-11-03: "Maybe the map. And make it a
requirement same as the compass ... the wind thing for the map should happen later").

Laid by tools/levels/l1_garita.py. Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it:
    py tools/ballpen/guardhouse.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from forest import ellipse, fissures, branch

#--- The garita: its picture, the ground row, the deck's top in picture rows (300 over the ground), and the deck's span across it.
GARITA = (320, 600)
GARITA_GROUND = 592
GARITA_DECK = GARITA_GROUND - 300
DECK_X = (28, 300)
#--- Where the map lies on the bench under the deck, and the farol's flame, picture pixels.
BENCH_MAP = (236, GARITA_GROUND - 58)
FAROL = (176, GARITA_DECK + 92)
DECK = (DECK_X[1] - DECK_X[0], 22)
RUNG = (56, 30)
BARREL = (84, 112)
#--- The dead guásima: its picture, where its trunk's middle stands, the ground row, and where the limb leaves the trunk (its top).
TREE = (560, 760)
TREE_TRUNK = 420
TREE_GROUND = 752
TREE_LIMB = (TREE_TRUNK - 30, TREE_GROUND - 360)
#--- The limb he walks out on: its top is its first row, thick at the trunk (east), thinning west to the broken tip.
LIMB = (300, 54)
MAP = (44, 36)


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def garita(seed):
    """The border post: a plank hut up on four posts, a guano roof over it, the posts braced in an X, a bench at the foot of the east pair
    and the farol hung under the deck on a short ribbed hose."""
    rnd = np.random.default_rng(seed)
    W, H = GARITA
    g, d = GARITA_GROUND, GARITA_DECK
    ops = [{'Op': 'scribble', 'Region': [[10, g - 6], [W - 6, g - 6], [W - 4, H], [8, H]], 'Density': 0.9}]
    #--- The back pair of posts first, so the front ones cover them, and the braces between the front pair.
    for x in (DECK_X[0] + 40, DECK_X[1] - 40):
        ops.append({'Op': 'tube', 'Spine': [[x, g + 4], [x + 1, d + 10]], 'Width': 12, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.6})
    for a, b in (((DECK_X[0] + 14, g - 10), (DECK_X[1] - 14, d + 30)), ((DECK_X[0] + 14, d + 30), (DECK_X[1] - 14, g - 10))):
        ops.append({'Op': 'tube', 'Spine': [list(a), list(b)], 'Width': 8, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.7})
    for x in (DECK_X[0] + 8, DECK_X[1] - 8):
        ops.append({'Op': 'tube', 'Spine': [[x, g + 6], [x - 1, (g + d) / 2], [x, d - 4]], 'Width': 16, 'Style': 'groove', 'Ribs': 0.42, 'Hi': 0.75})
    #--- The bench against the east posts, on two legs, a plank seat.
    bx0, bx1, by = 196, 292, g - 34
    for x in (bx0 + 8, bx1 - 8):
        ops.append({'Op': 'tube', 'Spine': [[x, g + 2], [x, by + 4]], 'Width': 6, 'Ribs': 0})
    ops.append({'Op': 'form', 'Points': box(bx0, by - 6, bx1, by + 4), 'Sharp': True, 'Fine': True, 'Lo': 0.1, 'Hi': 0.5})
    #--- The deck's beam under the hut, riveted where the posts take it.
    ops.append({'Op': 'form', 'Points': box(DECK_X[0] - 6, d, DECK_X[1] + 6, d + 20), 'Sharp': True, 'Lo': 0.2, 'Hi': 0.8})
    ops.append({'Op': 'rivets', 'Path': [[DECK_X[0], d + 10], [DECK_X[1], d + 10]], 'Spacing': 22, 'R': 1.5})
    ops.append({'Op': 'shadow', 'Points': box(DECK_X[0], d + 20, DECK_X[1], d + 60), 'Edge': [[DECK_X[0], d + 20], [DECK_X[1], d + 20]], 'Reach': 34, 'Hi': 0.8})
    #--- The hut on the deck: plank walls to his waist at the front, open above, a window in the back wall; the roof well over his head.
    wx0, wx1 = DECK_X[0] + 6, DECK_X[1] - 6
    ops.append({'Op': 'wall', 'Points': box(wx0, d - 200, wx1, d), 'Grain': 90, 'Lo': 0.06, 'Hi': 0.4})
    ops.append({'Op': 'courses', 'Points': box(wx0, d - 200, wx1, d), 'Angle': 90, 'Joints': False, 'Course': 18, 'Weight': 0.5})
    ops.append({'Op': 'opening', 'At': [wx0 + 70, d - 170], 'Size': [130, 70], 'Depth': 10, 'Louvers': 9})
    ops.append({'Op': 'shadow', 'Points': box(wx0, d - 200, wx1, d - 150), 'Edge': [[wx0, d - 200], [wx1, d - 200]], 'Reach': 40, 'Hi': 0.85})
    ops.append({'Op': 'form', 'Points': box(wx0, d - 70, wx1, d - 2), 'Sharp': True, 'Lo': 0.05, 'Hi': 0.35, 'Angle': 90})
    ops.append({'Op': 'courses', 'Points': box(wx0, d - 70, wx1, d - 2), 'Angle': 90, 'Joints': False, 'Course': 20, 'Weight': 0.6})
    ops.append({'Op': 'tube', 'Spine': [[wx0 - 4, d - 72], [wx1 + 4, d - 72]], 'Width': 8, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.7})
    ops.append({'Op': 'thatch', 'Points': [[0, d - 196], [W / 2, 8], [W, d - 196], [W - 10, d - 180], [10, d - 180]], 'Course': 14, 'Angle': 90, 'Fringe': 14})
    ops.append({'Op': 'tube', 'Spine': [[W / 2 - 30, 18], [W / 2, 6], [W / 2 + 30, 18]], 'Width': 10, 'Ribs': 0.3, 'Cap': 'fray', 'Cap2': 'fray'})
    #--- The farol under the deck, on a short ribbed hose from the beam: its flame is the paper the level glows at.
    fx, fy = FAROL
    ops.append({'Op': 'tube', 'Spine': [[fx, d + 20], [fx + 3, fy - 40], [fx, fy - 24]], 'Width': 5, 'Ribs': 0.5})
    ops.append({'Op': 'form', 'Points': [[fx - 14, fy - 24], [fx + 14, fy - 24], [fx + 16, fy + 20], [fx - 16, fy + 20]], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.9})
    ops.append({'Op': 'fill', 'Points': [[fx - 8, fy - 14], [fx + 8, fy - 14], [fx + 9, fy + 12], [fx - 9, fy + 12]]})
    ops.append({'Op': 'form', 'Points': [[fx - 18, fy - 24], [fx, fy - 34], [fx + 18, fy - 24]], 'Sharp': True, 'Lo': 0.5, 'Hi': 1.0})
    for k in range(4):
        x = rnd.uniform(30, W - 30)
        ops.append({'Op': 'pebble', 'At': r1([x, g - 2]), 'R': round(rnd.uniform(3, 5), 1)})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def deck(seed):
    """The garita's deck, the one-way floor he climbs up to: plank ends along it, its top the first row."""
    W, H = DECK
    ops = [{'Op': 'form', 'Points': box(0, 0, W, H - 2), 'Sharp': True, 'Fine': True, 'Lo': 0.1, 'Hi': 0.55}]
    for x in range(14, W, 26):
        ops.append({'Op': 'outline', 'Points': [[x, 2], [x + 1, H - 4]], 'Width': 0.9})
    ops.append({'Op': 'rivets', 'Path': [[8, H / 2], [W - 8, H / 2]], 'Spacing': 26, 'R': 1.3})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def rung(seed):
    """One rung of the garita's ladder, rough poles lashed, repeated down the climbable."""
    W, H = RUNG
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': [
        {'Op': 'tube', 'Spine': [[8, 0], [8, H]], 'Width': 7, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.7},
        {'Op': 'tube', 'Spine': [[W - 8, 0], [W - 8, H]], 'Width': 7, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.7},
        {'Op': 'tube', 'Spine': [[6, 16], [W / 2, 17], [W - 6, 15]], 'Width': 6, 'Ribs': 0.4},
        {'Op': 'dot', 'At': [8, 16], 'R': 2.4}, {'Op': 'dot', 'At': [W - 8, 15], 'R': 2.4}]}


def barrel(seed):
    """The garita's water barrel, staves bound by three iron hoops riveted at the joint: pushable, so its whole box is solid."""
    rnd = np.random.default_rng(seed)
    W, H = BARREL
    bulge = [[6, 4], [W / 2, 0], [W - 6, 4], [W - 1, H * 0.5], [W - 6, H - 4], [W / 2, H], [6, H - 4], [1, H * 0.5]]
    ops = [{'Op': 'form', 'Points': bulge, 'Along': [[W / 2, 0], [W / 2, H]], 'Lo': 0.08, 'Hi': 0.8, 'Width': 1.8}]
    for x in np.linspace(14, W - 14, 6):
        bow = (x - W / 2) * 0.12
        ops.append({'Op': 'outline', 'Points': [r1([x - bow, 4]), r1([x + bow, H / 2]), r1([x - bow, H - 4])], 'Width': 0.8})
    for y in (14, H / 2, H - 14):
        ops.append({'Op': 'tube', 'Spine': [[2, y], [W / 2, y + 3], [W - 2, y]], 'Width': 7, 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6})
        ops.append({'Op': 'dot', 'At': r1([W * 0.3 + rnd.uniform(-3, 3), y + 2]), 'R': 1.6})
    ops.append({'Op': 'form', 'Points': ellipse(W / 2, 5, W / 2 - 8, 4, 18, 0.03, rnd), 'Lo': 0.3, 'Hi': 0.8, 'Width': 1.2})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def guasima(seed):
    """A guásima dead on its feet by the road, on his line: grey, the bark gone in patches, bare forks above the view, a ribbed hose
    grown out of a split in it; the limb he walks (BP361) leaves it west, under a socket where an old limb broke."""
    rnd = np.random.default_rng(seed)
    W, H = TREE
    t, g = TREE_TRUNK, TREE_GROUND
    lx, ly = TREE_LIMB
    ops = [{'Op': 'scribble', 'Region': [[t - 120, g - 10], [t + 110, g - 10], [t + 120, H], [t - 130, H]], 'Density': 0.9}]
    #--- The forks above, drawn first so the trunk covers where they leave it.
    top = np.array([t + 6.0, 150.0])
    for ang, length, width in ((118, 190, 26), (78, 170, 24), (148, 150, 18), (40, 130, 16)):
        branch(rnd, ops, top, ang, length, width, 2, 0.0)
    trunk = [[t - 28, 150], [t + 34, 150], [t + 30, 260], [t + 44, 420], [t + 46, 560], [t + 70, g - 40], [t + 110, g], [t - 120, g], [t - 70, g - 40],
             [t - 52, 560], [t - 40, 420], [t - 34, 260]]
    ops.append({'Op': 'form', 'Points': trunk, 'Along': [[t, 140], [t, g]], 'Lo': 0.1, 'Hi': 0.85, 'Width': 2.2})
    #--- The flare into buttress roots at the foot, each its own ridge.
    for dx, w in ((-96, 22), (-50, 18), (52, 18), (90, 20)):
        ops.append({'Op': 'tube', 'Spine': [[t + dx * 0.3, g - 120], [t + dx * 0.8, g - 40], [t + dx * 1.15, g - 2]], 'Width': [w * 0.6, w], 'Ribs': 0, 'Hi': 0.6})
    ops += fissures(rnd, t - 32, t + 34, g - 20, 7, 1.0, 170)
    #--- Patches where the bark has gone, paper with a firm edge, and the split the hose comes out of.
    for cx, cy, ry in ((t - 14, 300, 46), (t + 12, 500, 60)):
        ops.append({'Op': 'form', 'Points': ellipse(cx, cy, 10, ry, 14, 0.25, rnd), 'Lo': 0.0, 'Hi': 0.1, 'Width': 1.0})
        ops.append({'Op': 'outline', 'Points': [r1([cx - 4, cy - ry * 0.6]), r1([cx + 2, cy]), r1([cx - 3, cy + ry * 0.6])], 'Width': 0.7})
    ops.append({'Op': 'scribble', 'Region': [[t + 18, 560], [t + 30, 556], [t + 32, 620], [t + 20, 626]], 'Density': 1.2})
    ops.append({'Op': 'tube', 'Spine': [[t + 26, 600], [t + 70, 620], [t + 90, 680], [t + 70, g - 4]], 'Width': [12, 8], 'Ribs': 0.42, 'Cap2': 'fray'})
    ops.append({'Op': 'port', 'At': [t + 2, ly - 90], 'R': 11, 'Ribbed': True})
    #--- The limb's shadow on the trunk under where it leaves.
    ops.append({'Op': 'shadow', 'Points': [[t - 44, ly + 46], [t + 8, ly + 46], [t + 8, ly + 100], [t - 44, ly + 100]], 'Edge': [[t - 44, ly + 46], [t + 8, ly + 46]],
                'Reach': 40, 'Hi': 0.7})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def limb(seed):
    """The guásima's dead limb, the one-way ledge the map sits on: its top along the first rows, thick at the trunk (east), broken off at
    the west in splinters, twigs under it."""
    rnd = np.random.default_rng(seed)
    W, H = LIMB
    ops = [{'Op': 'tube', 'Spine': [[W + 6, 26], [200, 22], [90, 18], [4, 14]], 'Width': [50, 26], 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.72, 'Cap2': 'fray'}]
    for x in (60, 150, 240):
        ops.append({'Op': 'tube', 'Spine': [r1([x, 28]), r1([x - rnd.uniform(8, 18), 42]), r1([x - rnd.uniform(20, 34), H - 2])], 'Width': [5, 2.5], 'Ribs': 0, 'Cap2': 'fray'})
    ops.append({'Op': 'port', 'At': [170, 20], 'R': 5, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def map_(seed):
    """The map of the road to the Cape: a sheet folded in four, lying open a little, the coast on it, the road a dotted line to a cross."""
    W, H = MAP

    def at(pts):
        return [r1([x * W / 60, y * H / 48]) for x, y in pts]
    ops = [{'Op': 'form', 'Points': at([[3, 8], [58, 3], [57, 44], [2, 46]]), 'Sharp': True, 'Lo': 0.0, 'Hi': 0.1, 'Width': 1.3}]
    ops.append({'Op': 'outline', 'Points': at([[30, 6], [30, 45]]), 'Width': 0.7})
    ops.append({'Op': 'outline', 'Points': at([[3, 26], [57, 24]]), 'Width': 0.6})
    coast = at([[6, 30], [16, 24], [26, 27], [36, 18], [48, 21], [54, 14]])
    ops.append({'Op': 'outline', 'Points': coast, 'Width': 0.9})
    ops.append({'Op': 'hatch', 'Region': coast + at([[54, 8], [6, 11]]), 'Lo': 0.05, 'Hi': 0.15, 'Spacing': 4})
    ops.append({'Op': 'rivets', 'Path': at([[8, 38], [22, 34], [34, 36], [48, 32]]), 'Spacing': 4, 'R': 0.7})
    ops.append({'Op': 'outline', 'Points': at([[46, 28], [52, 36]]), 'Width': 1.0})
    ops.append({'Op': 'outline', 'Points': at([[52, 28], [46, 36]]), 'Width': 1.0})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


DRAWINGS = [
    ('BP356GARITA', 'The garita by the road past the loma: a plank hut up on four posts under guano, a bench at its foot, the farol under its deck.',
     lambda: garita(3561), {}),
    ('BP357GARITADECK', "The garita's deck, one-way: he climbs its ladder onto it.", lambda: deck(3571), {}),
    ('BP358GARITARUNG', "One rung of the garita's ladder, repeated down the climbable.", lambda: rung(3581), {}),
    ('BP359BARREL', "The garita's water barrel: pushable, the step up to the guásima's limb.", lambda: barrel(3591), {}),
    ('BP360GUASIMA', 'A dead guásima by the road, his line: its limb (BP361) leaves it west, the map caught on it.', lambda: guasima(3601), {}),
    ('BP361GUASIMALIMB', "The guásima's dead limb, one-way, the map on it.", lambda: limb(3611), {}),
    ('BP362MAP', 'El mapa: the road to the Cape on a sheet folded in four. The pickup, its drift on the wind and its icon.', lambda: map_(3621), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
