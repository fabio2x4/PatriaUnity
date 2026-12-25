"""La loma at the end of L1's coast road (PATRIA 3.4d, milestone 10): the carboneros' camp under the rise, the jagüey on its top, and Cabo
Haitiano's lights far off over the bay from it (Fabio, 2026-11-03: "go with the proposal, let's add all of that after the forest").

The carboneros are the ones who hung the deadfall: their kiln smokes at the foot of the loma, their cart of sacks stands by it, and their
box is up in the jagüey. Laid by tools/levels/l1_loma.py. Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it:
    py tools/ballpen/carbonera.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from forest import ellipse, fissures, roots_down, FPAD
from hills import leaf_cluster, crown

KILN = (360, 140)
#--- Where its smoke leaves it, in picture pixels: the chimney and a vent low on the west side.
KILN_SMOKE = ((176, 10), (70, 96))
RANCHO = (340, 230)
SACKS = (170, 76)
#--- The cart is pushable, so its whole box is solid: its top row is the sacks' flat top he stands on, low enough to jump onto.
CART = (240, 130)
#--- The jagüey on the loma's top: its picture, where its trunk's middle stands (picture x), the ground row, the west limb's end the root
#--- hangs from, and where the high limb leaves the trunk.
TREE = (760, 700)
TREE_TRUNK = 470
TREE_GROUND = 692
TREE_KNOT = (130, 548)
TREE_LIMB = (TREE_TRUNK + 90, 488)
#--- The high limb he walks east to the box: its top is its first row.
LIMB = (460, 56)
ROOTS = (44, 96)
LIGHTS = (1100, 200)
#--- The lit windows of the town far off, picture pixels, for the glows the level hangs on them.
LIGHTS_AT = ((240, 120), (520, 104), (760, 128))


def kiln(seed):
    """The carbonera: wood stacked in a dome and covered with earth and sod, smouldering for days. Clods in rows round it, two vents near
    its foot, and at the top the chimney, which is a short ribbed pipe."""
    rnd = np.random.default_rng(seed)
    W, H = KILN
    dome = [r1([W / 2 + (W / 2 - 8) * np.cos(a), H - 6 - (H - 22) * abs(np.sin(a)) ** 0.8]) for a in np.linspace(0, np.pi, 19)]
    ops = [{'Op': 'scribble', 'Region': [[6, H - 12], [W - 6, H - 12], [W - 4, H], [4, H]], 'Density': 0.9},
           {'Op': 'form', 'Points': dome, 'Lo': 0.08, 'Hi': 0.8, 'Width': 2.0}]
    #--- The sod: short arcs in courses round the dome, each clod dark at its foot.
    for k in range(1, 7):
        t = k / 7
        ry = (H - 22) * (1 - t)
        rx = (W / 2 - 8) * np.sqrt(max(0.0, 1 - t ** 1.6))
        a = 0.15
        while a < np.pi - 0.15:
            da = rnd.uniform(0.12, 0.22)
            pts = [[W / 2 + rx * np.cos(b), H - 6 - ry * abs(np.sin(b)) ** 0.8 - (H - 22) * t * 0.95] for b in np.linspace(a, a + da, 4)]
            ops.append({'Op': 'outline', 'Points': [r1(p) for p in pts], 'Width': round(rnd.uniform(0.9, 1.4), 2), 'Shade': 0.5})
            a += da + rnd.uniform(0.02, 0.06)
    for x, y in ((70, 104), (290, 112)):
        ops.append({'Op': 'port', 'At': [x, y], 'R': 8})
        ops.append({'Op': 'scribble', 'Region': [[x - 5, y - 3], [x + 5, y - 3], [x + 5, y + 3], [x - 5, y + 3]], 'Density': 1.3})
    ops.append({'Op': 'tube', 'Spine': [[176, 40], [178, 20], [176, 2]], 'Width': [28, 22], 'Ribs': 0.22, 'Bands': [0.3], 'Cap2': 'socket'})
    for k in range(4):
        x = rnd.uniform(40, W - 40)
        ops.append({'Op': 'pebble', 'At': r1([x, H - 8]), 'R': round(rnd.uniform(3, 6), 1)})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def rancho(seed):
    """The carboneros' lean-to: a guano roof sloping back on four forked posts, a hammock slung under it, sacks against the back post."""
    W, H = RANCHO
    ops = []
    for x, top in ((30, 70), (W - 34, 30), (110, 60), (W - 100, 36)):
        ops.append({'Op': 'tube', 'Spine': [[x, H + 4], [x + 2, top]], 'Width': 10, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.8, 'Cap2': 'fray'})
    ops.append({'Op': 'thatch', 'Points': [[2, 74], [W - 2, 8], [W - 2, 66], [8, 132]], 'Course': 12, 'Angle': 100, 'Fringe': 16})
    ops.append({'Op': 'shadow', 'Points': [[8, 132], [W - 2, 66], [W - 2, 116], [8, 182]], 'Edge': [[8, 132], [W - 2, 66]], 'Reach': 40, 'Hi': 0.8})
    #--- The hammock between the front posts, sagging.
    ops.append({'Op': 'tube', 'Spine': [[32, 120], [100, 168], [190, 172], [W - 36, 110]], 'Width': [6, 22, 22, 6], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6})
    for k, (x, y) in enumerate(((W - 70, H - 30), (W - 110, H - 26))):
        ops.append({'Op': 'form', 'Points': ellipse(x, y, 24, 22, 16, 0.08, np.random.default_rng(seed + k)), 'Lo': 0.1, 'Hi': 0.7})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def sack(rnd, x, y, rx, ry):
    """A jute sack of charcoal: a lumpy bag tied at the neck, its weave in short strokes, black showing at the tie."""
    pts = [r1([x + rx * np.cos(a) * rnd.uniform(0.92, 1.06), y + ry * np.sin(a) * rnd.uniform(0.9, 1.04)]) for a in np.linspace(0, 2 * np.pi, 15)[:-1]]
    ops = [{'Op': 'form', 'Points': pts, 'Lo': 0.06, 'Hi': 0.7, 'Angle': 20, 'Width': 1.6}]
    for k in range(5):
        yy = y - ry * 0.6 + k * ry * 0.3
        ops.append({'Op': 'outline', 'Points': [r1([x - rx * 0.7, yy]), r1([x, yy + rnd.uniform(-2, 2)]), r1([x + rx * 0.7, yy])], 'Width': 0.6, 'Shade': 0.3})
    ops.append({'Op': 'tube', 'Spine': [r1([x - 6, y - ry + 2]), r1([x + 6, y - ry - 2])], 'Width': 5, 'Ribs': 0.5})
    return ops


def sacks(seed):
    """Three sacks of charcoal by the cart, two lying and one on them."""
    rnd = np.random.default_rng(seed)
    W, H = SACKS
    ops = [{'Op': 'scribble', 'Region': [[4, H - 8], [W - 4, H - 8], [W - 4, H], [4, H]], 'Density': 0.9}]
    for x, y, rx, ry in ((46, 52, 42, 22), (122, 54, 44, 20), (86, 28, 40, 20)):
        ops += sack(rnd, x, y, rx, ry)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def cart(seed):
    """The carboneros' cart: a box bed on two wheels heaped flat with sacks, its shafts on the ground. Pushable, so the sacks' top is its
    top row, where he stands."""
    rnd = np.random.default_rng(seed)
    W, H = CART
    ops = [{'Op': 'scribble', 'Region': [[40, H - 8], [W - 40, H - 8], [W - 30, H], [30, H]], 'Density': 0.8}]
    #--- The shafts, east, resting on the ground.
    ops.append({'Op': 'tube', 'Spine': [[W - 60, 80], [W - 20, 108], [W - 2, H - 4]], 'Width': [10, 7], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Cap2': 'fray'})
    ops.append({'Op': 'wall', 'Points': [[14, 40], [W - 30, 40], [W - 30, 86], [14, 86]], 'Grain': 0})
    ops.append({'Op': 'courses', 'Points': [[14, 40], [W - 30, 40], [W - 30, 86], [14, 86]], 'Course': 12, 'Block': 80, 'Weight': 0.6})
    ops.append({'Op': 'rivets', 'Path': [[20, 82], [W - 36, 82]], 'Spacing': 12, 'R': 1.4})
    #--- The sacks heaped to a flat top, one row lying, one on it.
    for x, y, rx, ry in ((44, 30, 36, 17), (110, 31, 38, 17), (174, 30, 34, 17)):
        ops += sack(rnd, x, y, rx, ry)
    for x, y, rx, ry in ((70, 13, 40, 13), (146, 13, 42, 13)):
        ops += sack(rnd, x, y, rx, ry)
    c = np.array([104.0, 98.0])
    for a in np.linspace(0, np.pi, 7)[:-1]:
        d = np.array([np.cos(a), np.sin(a)]) * 27
        ops.append({'Op': 'tube', 'Spine': [r1(c - d), r1(c + d)], 'Width': 3.5, 'Ribs': 0})
    ops.append({'Op': 'outline', 'Points': [r1(c + 30 * np.array([np.cos(a), np.sin(a)])) for a in np.linspace(0, 2 * np.pi, 25)], 'Closed': True, 'Width': 3.8})
    ops.append({'Op': 'port', 'At': r1(c), 'R': 6, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def jaguey(seed):
    """The jagüey on the loma's top, on his line: the host's trunk gone inside a net of its ribbed roots, a long limb out west over the face
    (its aerial root hangs from the end), the high limb east leaving it (BP343 is the limb itself), a crown above the view."""
    rnd = np.random.default_rng(seed)
    W, H = TREE
    t, g = TREE_TRUNK, TREE_GROUND
    kx, ky = TREE_KNOT
    lx, ly = TREE_LIMB
    ops = [{'Op': 'scribble', 'Region': [[t - 160, g - 8], [t + 160, g - 8], [t + 170, H], [t - 170, H]], 'Density': 0.9}]
    #--- The west limb out over the face, sagging a little to the knot the root hangs from, a frayed tip past it.
    west = [[t - 20, 330], [t - 140, 400], [t - 240, 470], [kx + 40, ky - 22], [kx, ky], [kx - 60, ky + 10]]
    ops.append({'Op': 'tube', 'Spine': west, 'Width': [52, 16], 'Style': 'groove', 'Ribs': 0.42, 'Hi': 0.72, 'Cap2': 'fray'})
    ops.append({'Op': 'tube', 'Spine': [[t + 30, 300], [t + 100, 250], [t + 170, 180]], 'Width': [40, 18], 'Style': 'groove', 'Ribs': 0.42, 'Hi': 0.72})
    ops.append({'Op': 'tube', 'Spine': [[t + 10, ly - 90], [t + 50, ly - 20], [lx + 16, ly + 22]], 'Width': [50, 42], 'Style': 'groove', 'Ribs': 0.42, 'Hi': 0.72})
    #--- The host's trunk and the net of roots over it, flaring at the foot into roots that run into the earth.
    spine = [[t, -10], [t, H + 10]]
    ops.append({'Op': 'tube', 'Spine': [[t, g + 10], [t - 8, 500], [t + 4, 300], [t - 6, 120]], 'Width': [120, 92, 80], 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6})
    for op in roots_down(rnd, [[t, 0], [t, g]], 80, 9, 700, (1, 2, 3)):
        op['Spine'] = [p for p in op['Spine'] if 130 <= p[1] <= g + 4]
        if len(op['Spine']) > 2:
            ops.append(op)
    for k in range(6):
        side = (-1, 1)[k % 2]
        x = t + side * rnd.uniform(20, 50)
        ops.append({'Op': 'tube', 'Spine': [r1([x, g - 120]), r1([x + side * rnd.uniform(30, 60), g - 40]), r1([x + side * rnd.uniform(80, 150), g - 2])],
                    'Width': [round(rnd.uniform(10, 16), 1), 7], 'Ribs': 0.42, 'Bow': 0.45})
    #--- Aerial roots hanging from the west limb, short of the ground, frayed.
    for x, l in ((t - 120, 120), (t - 220, 70), (kx + 200, 90)):
        y = float(np.interp(x, [p[0] for p in west[::-1]], [p[1] for p in west[::-1]]))
        ops.append({'Op': 'tube', 'Spine': [r1([x, y + 8]), r1([x + rnd.uniform(-6, 6), y + l * 0.5]), r1([x + rnd.uniform(-8, 8), y + l])], 'Width': [6, 3], 'Ribs': 0.5, 'Cap2': 'fray'})
    ops.append({'Op': 'port', 'At': [kx + 8, ky - 4], 'R': 9, 'Ribbed': True})
    ops.append({'Op': 'port', 'At': [t - 10, 420], 'R': 12, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def jaguey_crown(seed):
    """The jagüey's crown on turquesa, stacked over BP342: it keeps its leaves in the dry season, lumps of them over the limbs."""
    rnd = np.random.default_rng(seed)
    W, H = TREE
    t = TREE_TRUNK
    lumps = [(t - 260, 130, 150, 70), (t - 70, 70, 180, 80), (t + 150, 120, 150, 70), (t - 160, 210, 120, 52), (t + 40, 200, 140, 58), (t - 330, 250, 90, 40)]
    ops = crown(rnd, lumps, 8, 0.1, 0.75)
    for x in (t - 120, t - 240, t + 90):
        ops += leaf_cluster(rnd, np.array([x, 290.0]), 3, 18)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'turquesa', 'Ops': ops}


def high_limb(seed):
    """The jagüey's high limb, the one-way ledge he walks east to the box: its top along the first rows, thick at the trunk (west), thinning
    east to a frayed tip, roots hanging under it."""
    rnd = np.random.default_rng(seed)
    W, H = LIMB
    spine = [[-6, 22], [140, 17], [300, 13], [W - 40, 10], [W + 4, 6]]
    ops = [{'Op': 'tube', 'Spine': spine, 'Width': [42, 12], 'Style': 'groove', 'Ribs': 0.42, 'Hi': 0.7, 'Bands': [0.3], 'Cap2': 'fray'}]
    for x in (120, 250, 380):
        ops.append({'Op': 'tube', 'Spine': [r1([x, 24]), r1([x + rnd.uniform(-4, 4), 40]), r1([x + rnd.uniform(-6, 6), H - 2])], 'Width': [5, 3], 'Ribs': 0.5, 'Cap2': 'fray'})
    ops += leaf_cluster(rnd, np.array([W - 30.0, 8.0]), 4, 16)
    ops.append({'Op': 'port', 'At': [200, 16], 'R': 5, 'Ribbed': True})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def climb_roots(seed):
    """A section of the jagüey's hanging roots he climbs: three ribbed cords twisted loosely, ribbed evenly so the sections join."""
    W, H = ROOTS
    ops = []
    for k, ph in enumerate((0.0, 2.1, 4.2)):
        pts = [[W / 2 + 12 * np.sin(2 * np.pi * y / H + ph), y] for y in np.linspace(-H / 2, H * 1.5, 13)]
        ops.append({'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': 9, 'Ribs': 0.5, 'Bow': 0.45})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def lights(seed):
    """Cabo Haitiano far off over the bay at nightfall, seen from the loma: the low cape dark, roofs and a tower along the shore, the town's
    windows the only paper left, where the level hangs its glows."""
    rnd = np.random.default_rng(seed)
    W, H = LIGHTS
    cape = [[0, H], [0, 110], [120, 96], [300, 104], [420, 82], [560, 90], [700, 70], [860, 92], [1000, 84], [W, 110], [W, H]]
    ops = [{'Op': 'form', 'Points': cape, 'Lo': 0.5, 'Hi': 1.0, 'Passes': 4, 'Spacing': 2.4, 'Width': 1.2}]
    for cx, n in ((240, 9), (520, 12), (760, 8)):
        for k in range(n):
            x = cx + rnd.uniform(-70, 70)
            y = 120 + rnd.uniform(-20, 16)
            w, h = rnd.uniform(14, 30), rnd.uniform(12, 22)
            ops.append({'Op': 'form', 'Points': [r1([x, y]), r1([x + w / 2, y - h * 0.5]), r1([x + w, y]), r1([x + w, y + h]), r1([x, y + h])], 'Sharp': True,
                        'Lo': 0.6, 'Hi': 1.0, 'Passes': 3, 'Width': 1.0})
            for wx in (x + w * 0.22, x + w * 0.62):
                ops.append({'Op': 'fill', 'Points': [r1([wx, y + h * 0.3]), r1([wx + 8, y + h * 0.3]), r1([wx + 8, y + h * 0.3 + 9]), r1([wx, y + h * 0.3 + 9])]})
    ops.append({'Op': 'form', 'Points': [[506, 108], [506, 60], [514, 48], [522, 60], [522, 108]], 'Sharp': True, 'Lo': 0.6, 'Hi': 1.0, 'Passes': 3})
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


DRAWINGS = [
    ('BP338KILN', "The carboneros' kiln, a dome of earth and sod smouldering, its chimney a ribbed pipe: behind his line.", lambda: kiln(3381), {}),
    ('BP339RANCHO', "The carboneros' lean-to, guano on forked posts, a hammock under it: behind.", lambda: rancho(3391), {}),
    ('BP340SACKS', 'Three sacks of charcoal by the cart.', lambda: sacks(3401), {}),
    ('BP341CARTSACKS', "The carboneros' cart heaped flat with sacks: pushable, the step up the loma's face.", lambda: cart(3411), {}),
    ('BP342JAGUEY', "The jagüey on the loma's top, his line: the root hangs from its west limb's knot, the high limb leaves it east.", lambda: jaguey(3421),
     {'Stack': ['BP346JAGUEYCROWN']}),
    ('BP346JAGUEYCROWN', "The jagüey's crown on turquesa, stacked over BP342.", lambda: jaguey_crown(3461), {}),
    ('BP343JAGUEYLIMB', "The jagüey's high limb, one-way, the box on it.", lambda: high_limb(3431), {}),
    ('BP344JAGUEYROOTS', "A section of the jagüey's hanging roots, climbable up to the high limb.", lambda: climb_roots(3441), {}),
    ('BP345CABOLIGHTS', "Cabo Haitiano far off over the bay at nightfall, its windows lit: far behind, seen from the loma.", lambda: lights(3451), {'Mipmaps': True}),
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
