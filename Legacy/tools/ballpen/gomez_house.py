"""Gómez's house in L1 through the church's lens (Fabio, 2026-12-15: "through the lens ... as if the camera was on the left of the house,
so the house has the same oblique orientation that the church and logs"). One untilted camera west in the yard (tools/ballpen/lens.py):
the west end falls away to its far corner at the left, the gallery open at that end; the long front faces the view flat behind its
posts and balustrade, the door ajar on the lamp inside; the hipped roof of clay tiles is seen from a little above, its west hip lit.
What he liked of the house drawn 2026-11-20 is kept: the masonry plinth and steps on gris, lime-washed boards on papel, the gallery,
the louvred windows in pairs, the tiles on copperdark. It stands on a patch of the yard's earth drawn in the same lens.

A point is (s, v, t): s into the depth from his line (far negative), v up from the yard, t east of the house's west wall. Run:
    py tools/ballpen/gomez_house.py
    py tools/ballpen/build.py BP1895GOMEZHOUSE --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from countryside import boxd, plain
from ingenio import op, box
from lens import Lens

NAME = 'BP1895GOMEZHOUSE'
#--- The house's west wall stands at X0 on his line's x (the lens's reference), the yard's ground under the steps at GROUND.
X0, GROUND = 380, 640
LENS = Lens(X0, GROUND)

#--- Into the depth: the plinth's front, the posts, the front wall behind the gallery, the back wall; along: the house's length TL.
S_PLINTH, S_POST, S_WALL, S_BACK = -40, -52, -170, -470
TL = 560
#--- Up: the gallery floor on the plinth, the eaves, the ridge; the roof's overhang past the walls and posts.
FLOOR, EAVE, RIDGE = 44, 314, 446
OVER = 20
S_EAVE, S_EAVE_BACK = S_POST + 18, S_BACK - OVER
S_MID = (S_EAVE + S_EAVE_BACK) / 2
HIP = (S_EAVE - S_EAVE_BACK) / 2
RT0, RT1 = -OVER + HIP, TL + OVER - HIP
#--- The front wall's openings by t: the door (ajar), the louvred windows in two pairs; the posts; the steps before the door.
DOOR = (245, 315, 262)
WINDOWS = ((66, 108), (114, 156), (404, 446), (452, 494))
WIN_V = (78, 262)
POSTS = (0, 118, 228, 332, 442, TL)
STEPS = 3
#--- The west wall's window, by s.
WEST_WIN = (-360, -300)
#--- The yard's earth under it: s from the path's far edge (22 over his line) back, t round the house.
APRON = (-68, -760, -380, TL + 300)


def W(s, v, t=0.0):
    x, y = LENS.world(s, v, t)
    return r1([x - AT[0], y - AT[1]])


def _edges():
    pts = [LENS.world(APRON[1], 0, APRON[2]), LENS.world(APRON[1], 0, APRON[3]), LENS.world(APRON[0], 0, APRON[3]),
           LENS.world(APRON[0], 0, APRON[2]), LENS.world(S_MID, RIDGE + 20, RT0), LENS.world(S_EAVE, EAVE, TL + OVER + 10)]
    return pts


_E = _edges()
AT = (math.floor(min(p[0] for p in _E)) - 20, math.floor(min(p[1] for p in _E)) - 30)
SIZE = (math.ceil(max(p[0] for p in _E)) + 20 - AT[0], GROUND + 24 - AT[1])


def quad(s0, s1, v0, v1, t):
    """A box on a face across his way (at t), from s0 to s1."""
    return [W(s0, v0, t), W(s1, v0, t), W(s1, v1, t), W(s0, v1, t)]


def front(t0, t1, v0, v1, s):
    """A box on a face along his way (at s), from t0 to t1."""
    return [W(s, v0, t0), W(s, v0, t1), W(s, v1, t1), W(s, v1, t0)]


def flat(s0, s1, t0, t1, v):
    """A level box at height v."""
    return [W(s0, v, t0), W(s0, v, t1), W(s1, v, t1), W(s1, v, t0)]


def line(a, b, width=1.0, weight=0.7):
    return op('outline', points=[a, b], closed=False, width=width, weight=weight)


def card(seed, paper, ops):
    return dict(Size=list(SIZE), Seed=seed, Paper=paper, Ops=ops, Supersample=2)


#--- The yard -------------------------------------------------------------------------------------------------------------------------

def apron(seed):
    """The yard's packed earth under the house, ragged at its edges, swept, stones and grass at its rim; the house's shade cast east and
    back on it from the upper left."""
    rnd = np.random.default_rng(seed)
    near, far, west, east = APRON
    rim = []
    for f in np.linspace(0, 1, 16):
        rim.append(W(far + rnd.uniform(-30, 40), 0, west + (east - west) * f))
    for f in np.linspace(0, 1, 6)[1:]:
        rim.append(W(far + (near - far) * f, 0, east + rnd.uniform(-90, 30) * f))
    for f in np.linspace(1, 0, 16):
        rim.append(W(near, 0, west + (east - west) * f + rnd.uniform(-8, 8)))
    for f in np.linspace(1, 0, 6)[1:-1]:
        rim.append(W(far + (near - far) * f, 0, west + rnd.uniform(-30, 120) * (1 - f)))
    ops = [op('fill', points=rim), op('hatch', region=rim, lo=0.04, hi=0.22, spacing=3.4, angle=8)]
    #--- Swept arcs of a broom before the steps, and a worn way from the steps to the street.
    for k in range(9):
        c = rnd.uniform(DOOR[0] - 160, DOOR[1] + 180)
        s0 = rnd.uniform(-140, -40)
        ops.append(op('outline', points=[W(s0, 0, c - 40), W(s0 - 10, 0, c), W(s0, 0, c + 40)], closed=False, width=0.7, weight=0.45))
    #--- The house's shade on the earth: east of its east end and back, and under the plinth's west side.
    foot = [W(S_PLINTH, 0, TL + 12), W(S_EAVE_BACK, 0, TL + 12), W(S_EAVE_BACK - 40, 0, TL + 170), W(S_PLINTH - 10, 0, TL + 120)]
    ops.append(op('shadow', points=foot, edge=[foot[0], foot[1]], reach=110, hi=0.7, sharp=False))
    ops.append(op('scribble', region=[W(S_PLINTH, 0, TL + 12), W(S_BACK - 12, 0, TL + 12), W(S_BACK - 12, 0, TL + 30), W(S_PLINTH, 0, TL + 26)], density=0.7))
    #--- Stones and tufts on the rim and along the plinth.
    for _ in range(22):
        s, t = rnd.uniform(far + 40, near - 6), rnd.uniform(west + 20, east - 20)
        if S_BACK - 30 < s < S_PLINTH + 6 and -20 < t < TL + 20:
            continue
        ops.append(op('pebble', at=W(s, 0, t), r=rnd.uniform(2.0, 4.5), flat=0.6))
    for t0, t1, s in ((west + 10, -30, S_PLINTH - 30), (TL + 30, east - 20, S_PLINTH - 60), (west + 40, east - 60, far + 30)):
        ops.append(op('grass', line=[W(s, 0, t0), W(s - 40, 0, t1)], spacing=[14, 40], clump=[3, 7], height=[6, 16]))
    ops.append(op('grass', line=[W(S_PLINTH - 6, 0, -14), W(S_BACK - 8, 0, -14)], spacing=[10, 26], clump=[3, 6], height=[5, 12]))
    return card(seed, 'ocre', ops)


#--- The plinth and the steps ---------------------------------------------------------------------------------------------------------

def plinth(seed):
    """The masonry plinth: its front and lit west face coursed, the gallery's floor of square tiles on it, the three steps to the door."""
    rnd = np.random.default_rng(seed)
    w0, w1 = -12, TL + 12
    west = quad(S_PLINTH, S_BACK - 12, 0, FLOOR, w0)
    fronts = front(w0, w1, 0, FLOOR, S_PLINTH)
    ops = [op('form', points=west, sharp=True, lo=0.03, hi=0.3, angle=4, along=[W(S_PLINTH, 22, w0), W(S_BACK, 22, w0)]),
           op('form', points=fronts, sharp=True, lo=0.12, hi=0.5)]
    for v in (14, 29):
        ops.append(line(W(S_PLINTH, v, w0), W(S_BACK - 12, v, w0), 0.7, 0.5))
        ops.append(line(W(S_PLINTH, v, w0), W(S_PLINTH, v, w1), 0.7, 0.5))
    for k, v in enumerate((0, 14, 29)):
        s = S_PLINTH - rnd.uniform(0, 40)
        while s > S_BACK:
            ops.append(line(W(s, v + 1, w0), W(s, min(FLOOR, v + 14) - 1, w0), 0.6, 0.45))
            s -= rnd.uniform(40, 70)
        t = w0 + rnd.uniform(0, 40)
        while t < w1:
            ops.append(line(W(S_PLINTH, v + 1, t), W(S_PLINTH, min(FLOOR, v + 14) - 1, t), 0.6, 0.45))
            t += rnd.uniform(40, 70)
    #--- The coping along the top, proud of both faces.
    ops.append(op('form', points=front(w0 - 4, w1 + 4, FLOOR - 6, FLOOR, S_PLINTH + 3), sharp=True, fine=True, lo=0.1, hi=0.45))
    ops.append(op('form', points=quad(S_PLINTH + 3, S_BACK - 14, FLOOR - 6, FLOOR, w0 - 4), sharp=True, fine=True, lo=0.02, hi=0.25))
    #--- The gallery's floor: square tiles in the lens, darker toward the wall, the wall's shade on it.
    deck = flat(S_PLINTH, S_WALL, w0, w1, FLOOR)
    ops.append(op('form', points=deck, sharp=True, fine=True, lo=0.15, hi=0.45, angle=0))
    for s in np.arange(S_PLINTH - 22, S_WALL, -22):
        ops.append(line(W(s, FLOOR, w0), W(s, FLOOR, w1), 0.6, 0.5))
    for t in np.arange(w0 + 22, w1, 22):
        ops.append(line(W(S_PLINTH, FLOOR, t), W(S_WALL, FLOOR, t), 0.6, 0.5))
    ops.append(op('shadow', points=flat(S_WALL + 50, S_WALL, w0, w1, FLOOR), edge=[W(S_WALL, FLOOR, w0), W(S_WALL, FLOOR, w1)], reach=24, hi=0.7))
    #--- Damp up the foot.
    wave = [W(S_PLINTH, 8 + 5 * math.sin(t / 37.0) + rnd.uniform(-2, 2), t) for t in np.linspace(w0, w1, 30)]
    ops.append(op('hatch', region=wave + [W(S_PLINTH, 0, w1), W(S_PLINTH, 0, w0)], angle=75, spacing=2.4, lo=0.25, hi=0.5))
    #--- The steps, top first back to front, each its lit west end, its tread and its riser.
    t0, t1 = DOOR[0] - 14, DOOR[1] + 14
    rise = FLOOR / (STEPS + 1)
    for k in range(STEPS):
        top = FLOOR - rise * (k + 1)
        s_back, s_front = S_PLINTH + 12 * k, S_PLINTH + 12 * (k + 1)
        ops += [op('form', points=quad(s_back, s_front, 0, top, t0), sharp=True, lo=0.02, hi=0.25),
                op('form', points=flat(s_back, s_front, t0, t1, top), sharp=True, fine=True, lo=0.02, hi=0.2, angle=0),
                op('form', points=front(t0, t1, 0, top, s_front), sharp=True, lo=0.15, hi=0.5),
                line(W(s_front, top, t0), W(s_front, top, t1), 1.6, 1.0)]
    ops.append(op('scribble', region=[W(S_PLINTH + 12 * STEPS, 0, t1), W(S_PLINTH + 12 * STEPS, 3, t1), W(S_PLINTH, 3, t1 + 30), W(S_PLINTH, 0, t1 + 30)], density=0.6))
    return card(seed, 'gris', ops)


#--- The walls, the gallery ------------------------------------------------------------------------------------------------------------

def louvred(P, t0, t1, v0, v1):
    """A louvred window on a face, P(a, v) the face's points: its frame, the slats, the shade in its top."""
    hole = [P(t0, v0), P(t1, v0), P(t1, v1), P(t0, v1)]
    ops = [op('form', points=hole, sharp=True, lo=0.3, hi=0.7, angle=0)]
    for v in np.arange(v0 + 6, v1 - 2, 7):
        ops.append(op('outline', points=[P(t0 + 2, v), P(t1 - 2, v - 3)], closed=False, width=1.2, weight=0.9))
    mid = (t0 + t1) / 2
    ops += [line(P(mid, v0), P(mid, v1), 1.4, 1.0), op('outline', points=hole, closed=True, width=2.0, curve=False),
            op('shadow', points=[P(t0, v1), P(t1, v1), P(t1, v1 - 22), P(t0, v1 - 22)], edge=[P(t0, v1), P(t1, v1)], reach=18, hi=0.6),
            op('form', points=[P(t0 - 5, v0 - 8), P(t1 + 5, v0 - 8), P(t1 + 5, v0), P(t0 - 5, v0)], sharp=True, fine=True, lo=0.05, hi=0.35)]
    return ops


def boards_west(rnd):
    """The west wall's boards, upright, each line drawn in the lens."""
    ops = []
    s = S_WALL - 3
    while s > S_BACK + 4:
        ops.append(line(W(s, FLOOR + 2, 0), W(s, EAVE - 2, 0), 0.8, 0.55 + rnd.uniform(-0.1, 0.1)))
        s -= 15 + rnd.uniform(-1, 1)
    return ops


def walls(seed):
    """The house's west wall lit, its boards and window; the front wall in the gallery's shade, the door ajar on the lamp-lit sala, the
    windows in pairs; the posts and the balustrade along the front and across the gallery's open west end."""
    rnd = np.random.default_rng(seed)
    westw = quad(S_WALL, S_BACK, FLOOR, EAVE, 0)
    ops = [op('wall', points=westw, grain=90, lo=0.02, hi=0.22, base=40)] + boards_west(rnd)
    ops += louvred(lambda a, v: W(a, v, 0), WEST_WIN[0], WEST_WIN[1], WIN_V[0] + 20, WIN_V[1] - 10)
    ops.append(op('shadow', points=quad(S_WALL, S_BACK, EAVE, EAVE - 40, 0), edge=[W(S_WALL, EAVE, 0), W(S_BACK, EAVE, 0)], reach=30, hi=0.75))
    ops.append(op('outline', points=westw, closed=True, width=2.0, curve=False))
    #--- The front wall behind the gallery, boards in the shade of the roof.
    fw = front(0, TL, FLOOR, EAVE, S_WALL)
    ops += [op('wall', points=fw, grain=90, lo=0.1, hi=0.42, base=60), op('courses', points=fw, course=13, angle=90, joints=False, weight=0.5)]
    for a, b in WINDOWS:
        ops += louvred(lambda a, v: W(S_WALL, v, a), a, b, *WIN_V)
    #--- The door: the dark of the sala, the leaf swung in against the far jamb, the lamp's light on the floor and the leaf's edge.
    d0, d1, dv = DOOR
    hole = front(d0, d1, FLOOR, dv, S_WALL)
    ops += [op('form', points=hole, sharp=True, lo=0.75, hi=1.0, passes=4, spacing=2.2, angle=80)]
    leaf = [W(S_WALL, FLOOR, d1 - 2), W(S_WALL - 40, FLOOR, d1 - 6), W(S_WALL - 40, dv - 4, d1 - 6), W(S_WALL, dv, d1 - 2)]
    ops += [op('form', points=leaf, sharp=True, lo=0.35, hi=0.75, angle=90)]
    for v in (FLOOR + 50, dv - 50):
        ops.append(op('rivets', path=[W(S_WALL - 4, v, d1 - 3), W(S_WALL - 36, v, d1 - 6)], spacing=8, r=1.0))
    ops += [op('outline', points=hole, closed=True, width=2.4, curve=False),
            op('form', points=front(d0 - 8, d1 + 8, dv, dv + 14, S_WALL + 2), sharp=True, lo=0.12, hi=0.5),
            op('form', points=front(d0 - 6, d0, FLOOR, dv, S_WALL + 2), sharp=True, fine=True, lo=0.05, hi=0.3),
            op('form', points=front(d1, d1 + 6, FLOOR, dv, S_WALL + 2), sharp=True, fine=True, lo=0.2, hi=0.5)]
    #--- The roof's shade down the front wall and the gallery's floor's edge.
    ops.append(op('shadow', points=front(0, TL, EAVE, EAVE - 150, S_WALL), edge=[W(S_WALL, EAVE, 0), W(S_WALL, EAVE, TL)], reach=130, hi=0.85))
    ops.append(op('outline', points=[W(S_WALL, FLOOR, 0), W(S_WALL, FLOOR, TL)], closed=False, width=1.6))
    #--- The gallery's west end: the rail from the corner post back to the wall, its balusters in the lens.
    rail = 92
    ops.append(op('form', points=quad(S_POST, S_WALL, rail - 6, rail, 0), sharp=True, fine=True, lo=0.02, hi=0.3))
    s = S_POST - 10
    while s > S_WALL + 4:
        ops.append(op('tube', spine=[W(s, rail - 6, 0), W(s, FLOOR, 0)], width=4, style='groove', ribs=0.7, hi=0.45, contour=0.9))
        s -= 12
    #--- The posts and the balustrade along the front, open at the steps.
    for t in POSTS:
        ops.append(op('shadow', points=front(t + 5, t + 22, FLOOR, EAVE, S_WALL), edge=[W(S_WALL, EAVE, t + 5), W(S_WALL, FLOOR, t + 5)], reach=12, hi=0.45))
    for a, b in ((0, DOOR[0] - 14), (DOOR[1] + 14, TL)):
        ops.append(op('tube', spine=[W(S_POST, rail - 3, a + 5), W(S_POST, rail - 3, b - 5)], width=6, style='groove', ribs=0.5, hi=0.55))
        for t in np.arange(a + 12, b - 6, 12):
            ops.append(op('tube', spine=[W(S_POST, rail - 6, t), W(S_POST, FLOOR, t)], width=4, style='groove', ribs=0.7, hi=0.5, contour=0.9))
    for t in POSTS:
        ops.append(op('tube', spine=[W(S_POST, FLOOR, t), W(S_POST, EAVE + 2, t)], width=11, style='groove', ribs=0.4, hi=0.6))
        ops.append(op('form', points=front(t - 9, t + 9, FLOOR, FLOOR + 10, S_POST), sharp=True, fine=True, lo=0.1, hi=0.45))
    #--- The beam the rafters rest on over the posts.
    ops.append(op('form', points=front(-8, TL + 8, EAVE - 14, EAVE + 2, S_POST), sharp=True, lo=0.25, hi=0.65, angle=0))
    ops.append(op('form', points=quad(S_POST, S_WALL, EAVE - 14, EAVE + 2, -8), sharp=True, lo=0.05, hi=0.35))
    return card(seed, 'papel', ops)


def lamp(seed):
    """The sala's lamp light through the door ajar, where those who stay are: a warm, dim glow on the far wall inside, brightest away
    from the leaf, and on the floor at the threshold."""
    d0, d1, dv = DOOR
    x0, y0 = W(S_WALL, dv - 24, d0 + 8)
    x1, y1 = W(S_WALL, FLOOR + 4, d1 - 40)
    room = boxd(x0, y0, x1, y1)
    sill = flat(S_WALL + 22, S_WALL, d0 + 4, d1 - 34, FLOOR + 0.5)
    ops = [op('fill', points=room), op('hatch', region=room, lo=0.25, hi=0.6, spacing=2.4, angle=84),
           op('shadow', points=box(x1 - 10, y0, x1, y1), edge=[[x1, y0], [x1, y1]], reach=10, hi=0.7),
           op('shadow', points=box(x0, y0, x1, y0 + 30), edge=[[x0, y0], [x1, y0]], reach=30, hi=0.8),
           op('fill', points=sill), op('hatch', region=sill, lo=0.12, hi=0.4, spacing=2.6, angle=0)]
    return card(seed, 'colonial', ops)


#--- The roof ---------------------------------------------------------------------------------------------------------------------------

def roof(seed):
    """The hipped roof of clay tiles: the front slope from the eave over the posts up to the ridge, the west hip lit, the hips and the ridge
    capped with grooved tiles, the fascia under the front eave riveted as before."""
    front_slope = [W(S_EAVE, EAVE, -OVER), W(S_EAVE, EAVE, TL + OVER), W(S_MID, RIDGE, RT1), W(S_MID, RIDGE, RT0)]
    hip = [W(S_EAVE, EAVE, -OVER), W(S_MID, RIDGE, RT0), W(S_EAVE_BACK, EAVE, -OVER)]
    ops = [op('tiles', points=hip, width=12, angle=90, hi=0.55),
           op('tiles', points=front_slope, width=12, angle=90, hi=0.8),
           op('shadow', points=[W(S_EAVE, EAVE, -OVER), W(S_MID, RIDGE, RT0), W(S_MID, RIDGE - 30, RT0 + 30), W(S_EAVE, EAVE, -OVER + 40)],
              edge=[W(S_EAVE, EAVE, -OVER), W(S_MID, RIDGE, RT0)], reach=16, hi=0.5)]
    for a, b in ((W(S_EAVE, EAVE, -OVER), W(S_MID, RIDGE, RT0)), (W(S_EAVE_BACK, EAVE, -OVER), W(S_MID, RIDGE, RT0)),
                 (W(S_MID, RIDGE, RT0), W(S_MID, RIDGE, RT1)), (W(S_MID, RIDGE, RT1), W(S_EAVE, EAVE, TL + OVER))):
        ops.append(op('tube', spine=[a, b], width=10, style='groove', ribs=0.5, hi=0.7))
    #--- The fascia: along the front under the tiles' lip, and back along the west eave.
    ops += [op('form', points=front(-OVER, TL + OVER, EAVE - 14, EAVE, S_EAVE), sharp=True, fine=True, lo=0.15, hi=0.55),
            op('rivets', path=[W(S_EAVE, EAVE - 7, -OVER + 6), W(S_EAVE, EAVE - 7, TL + OVER - 6)], spacing=18, r=1.3),
            op('form', points=quad(S_EAVE, S_EAVE_BACK, EAVE - 14, EAVE, -OVER), sharp=True, fine=True, lo=0.03, hi=0.3),
            line(W(S_EAVE, EAVE - 14, -OVER), W(S_EAVE, EAVE - 14, TL + OVER), 2.2, 1.0)]
    #--- A ribbed vent where the ridge meets the west hip, the house's one piece of the machine.
    ops.append(op('port', at=W(S_MID, RIDGE + 4, RT0 + 6), r=7, ribbed=True))
    return card(seed, 'copperdark', ops)


NOTE = ("Gómez's house in L1 through the church's lens: camera west in the yard, the west end and the gallery's open end falling away "
        "to the left, the long front flat behind posts and balustrade, the door ajar on the lamp-lit sala, the hipped tile roof from a "
        "little above; on its patch of the yard's earth.")


def build():
    cards = [apron(18951), plinth(18952), walls(18953), lamp(18954), roof(18955)]
    stack = []
    for i, doc in enumerate(cards):
        part = NAME if i == 0 else f'{NAME}_{i}'
        write(part, dict({"Note": NOTE if i == 0 else f"Card {i} of {NAME}, stacked over it."}, **plain(doc)))
        if i:
            stack.append(part)
    upsert([dict(Name=NAME, Note=NOTE, Stack=stack, Mipmaps=True)])
    print('wrote', NAME, 'at', AT, 'size', SIZE)


if __name__ == '__main__':
    build()
