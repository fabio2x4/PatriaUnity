"""The old church at the end of Cabo Haitiano's second street (L2, CHURCH_PLAN.md): closed down and boarded up, its west front
turned across his way and seen at a slant as the boarded gate was (gate.py, Inside's door), its portal planked over and pried open
a plank at a time; inside, the dark nave under webs, the fallen ceiling, the crossing where the great spider holds the web he climbs
to the tower door, and out onto the sacristy's flat roof. Colonial, with no cross and nothing of the rite in it (Fabio, 2026-11-14).

The world numbers the level is laid by live here too, so a picture and the solid it stands for cannot drift apart:
tools/levels/l2_church.py imports them. Writes each art/ballpen/<Name>.json and its sheet entry; change this and rerun it:
    py tools/ballpen/church.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from countryside import boxd, pole, plain
from ingenio import op, box, brick_patch

#--- The street and the church's floor, and the stretch of L2 the church takes (everything east of it moved 8000 east).
GROUND = 660
C0, C1 = 8800, 20000

#--- The plane's slant (oblique.RUN): whatever runs into the depth on the ground he walks runs D across for S up. The front's foot runs
#--- along it, so the forecourt's flags meet the front where they should.
D, S = 575, 275
#--- The church as Inside's buildings are (Fabio, 2026-11-20, 'try A', game refs/bugs/inside entering): its west front across his way,
#--- edge on to it, seen from the street west of it, so the face falls away to the far corner at the left and the portal he walks
#--- through is in it; past the near corner, close to the portal, the long south wall faces the view flat and in shade, nearer than
#--- his line: going in, it is the outside that comes away from the nave behind it. A point is (s, v, t): s along the front from the
#--- portal's middle (far negative, near positive), v up from its foot, t east along his way; units are pixels at the portal.
#--- (2026-11-18 to -20 the front was turned 40 degrees with the camera tilted up: its lit face covered the screen where the nave goes.)
DOOR_X = 9475
#--- The camera: its distance, how far west of the portal it stands along his way, no tilt (verticals stay upright, as his walking
#--- through them does); the eye's height over the foot is found so the foot runs at the plane's slant.
PERSP_F, CAM_T, PERSP_TILT = 1600.0, -1230.0, 0.0
#--- The front from its far corner (SF) to its near one (SN), the cornice HIGH over the foot, the tower and the espadaña over that; the
#--- south wall from the near corner east SOUTH_T, past where any view of it from the street reaches.
SF, SN, HIGH = -450, 300, 1000
SOUTH_T = 1300
#--- The portal's stack is drawn by P(u, v) in its own frame, centred on the face: u 0-1 spans PORTAL across. Its opening from U0 to U1,
#--- the arch springing at SPRING and its crown at DOOR.
PORTAL = 322
U0, U1, SPRING, DOOR = 0.2, 0.8, 330, 410


def _camera(eye):
    ph = math.radians(PERSP_TILT)

    def raw(s, v, t=0.0):
        x = t - CAM_T
        z = PERSP_F - s
        y = v - eye
        yc = y * math.cos(ph) - z * math.sin(ph)
        zc = y * math.sin(ph) + z * math.cos(ph)
        return PERSP_F * x / zc, PERSP_F * yc / zc
    x0, y0 = raw(0, 0)
    k = 1.0 / (raw(0, 1)[1] - y0)
    return lambda s, v, t=0.0: (DOOR_X + (raw(s, v, t)[0] - x0) * k, GROUND - (raw(s, v, t)[1] - y0) * k)


def _eye():
    """The eye's height over the foot that runs the foot at the plane's slant by the portal."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w = _camera(mid)
        a, b = w(-100, 0), w(100, 0)
        lo, hi = (mid, hi) if (b[1] - a[1]) / (b[0] - a[0]) < S / D else (lo, mid)
    return (lo + hi) / 2


PERSP_EYE = _eye()
_WORLD = _camera(PERSP_EYE)
#--- The picture's corner in the world and its size: from past the far corner and over the tower's ball to the south wall's end and
#--- under the frame.
_EDGE = [_WORLD(SF - 30, 0), _WORLD(-373, HIGH + 500), _WORLD(SN + 60, 0, SOUTH_T), _WORLD(SN, HIGH + 60, 0)]
FRONT_AT = (math.floor(min(p[0] for p in _EDGE)) - 20, math.floor(min(p[1] for p in _EDGE)) - 20)
FRONT_W, FRONT_H = math.ceil(max(p[0] for p in _EDGE)) - FRONT_AT[0], 800 - FRONT_AT[1]


def world(s, v, t=0.0):
    """A point of the front in the world."""
    return _WORLD(s, v, t)


def W(s, v, t=0.0):
    """A point of the front in its picture."""
    x, y = _WORLD(s, v, t)
    return r1([x - FRONT_AT[0], y - FRONT_AT[1]])


def P(u, v):
    """A point on the face in the portal's frame: u 0-1 across PORTAL, centred on the portal."""
    return W((u - 0.5) * PORTAL, v)


def face(u0, u1, v0, v1):
    return [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]


def quad(s0, s1, v0, v1, t=0.0):
    """A box on the face (or at depth t behind it)."""
    return [W(s0, v0, t), W(s1, v0, t), W(s1, v1, t), W(s0, v1, t)]


def side(s, t0, t1, v0, v1):
    """A box on a face turned toward the view at s, running back into the building from t0 to t1."""
    return [W(s, v0, t0), W(s, v0, t1), W(s, v1, t1), W(s, v1, t0)]


def arch_v(u, u0, u1, spring, crown):
    """The height of an arch springing between u0 and u1 at u, on the face."""
    m, h = (u0 + u1) / 2, (u1 - u0) / 2
    t = np.clip((u - m) / h, -1, 1)
    return spring + (crown - spring) * math.sqrt(max(0.0, 1 - t * t))


def arch_face(u0, u1, v0, spring, crown, n=18):
    """The outline of an arched opening on the face in the portal's frame, its foot at v0."""
    us = np.linspace(u0, u1, n)
    return [P(u0, v0)] + [P(u, arch_v(u, u0, u1, spring, crown)) for u in us] + [P(u1, v0)]


def arch_s(s0, s1, v0, spring, crown, t=0.0, n=18):
    """An arched opening on the face by s, its foot at v0."""
    ss = np.linspace(s0, s1, n)
    return [W(s0, v0, t)] + [W(s, arch_v(s, s0, s1, spring, crown), t) for s in ss] + [W(s1, v0, t)]


def card(W_, H_, seed, paper, ops, **kw):
    return dict(Size=[W_, H_], Seed=seed, Paper=paper, Ops=ops, **kw)


#--- The planks over the portal, every one its own: [(u, v) at one end, (u, v) at the other] along its middle, its breadth, its wood, its seed.
#--- The first PRIED come off, in that order, and leave the way open under the rest: the others are nailed out of his way, above
#--- his head where he walks through (u 0.4-0.6) or off to the side of it.
PLANKS = [
    #--- Nailed high, they stay: a broad board of yellow pine across the arch, two old ones crossed over its crown, a scrap at the far jamb.
    dict(a=(U0 - 0.05, 306), b=(U1 + 0.06, 300), w=52, paper='umber', seed=1, knots=2),
    dict(a=(U0 - 0.02, 338), b=(U1 + 0.03, 402), w=26, paper='bark', seed=2, knots=1),
    dict(a=(U0 - 0.02, 408), b=(U1 + 0.04, 340), w=30, paper='maple', seed=3, knots=0, paint=True),
    dict(a=(U0 - 0.07, 150), b=(U0 + 0.09, 214), w=22, paper='rust', seed=4, knots=0),
    #--- In his way, and pried off: a sound board nailed corner to corner, and over it a rotten one across the middle.
    dict(a=(U0 - 0.04, 34), b=(U1 + 0.05, 200), w=36, paper='brown', seed=5, knots=1),
    dict(a=(U0 - 0.05, 98), b=(U1 + 0.05, 84), w=42, paper='snag', seed=6, knots=0, rotten=True),
]
#--- The order they come off in: the rotten one first and at once, then the sound one, which fights.
PRIED, PULLS = [5, 4], [0.7, 1.9]
#--- The solid column where he meets it [x, y, w, h] in the picture, from the cornice down to his line at the portal's middle, and the
#--- rows open at its foot once the pried planks are off: the portal, walked through upright under the planks that stay.
_FOOT = W(0, 0)
_TOP = W(0, HIGH)
BODY = [round(DOOR_X - 23 - FRONT_AT[0]), round(_TOP[1]), 46, round(_FOOT[1] - _TOP[1])]
GAP = 236
#--- The inside of the west wall: the column's east side.
WALL_W = FRONT_AT[0] + BODY[0] + BODY[2]
#--- The way up into the portal (Fabio, 2026-11-20: he crossed through the wall, not the door): the plinth runs across the portal, so the
#--- dark starts PLINTH over the foot. From RAMP_RUN west of the far jamb his line rises straight to the dark's middle (the far jamb to
#--- the leaf, LEAF_U) on the plinth, keeps that height to the front's near corner (coming down while the street still showed, he walked
#--- down its stone) and runs back down to his line over RAMP_DOWN inside.
PLINTH, LEAF_U = 44, 0.63
RAMP_RUN, RAMP_DOWN = 50, 250
_SILL = world(((U0 + LEAF_U) / 2 - 0.5) * PORTAL, PLINTH)
_CORNER = round(world(SN, 0)[0])
RAMP = [[round(world((U0 - 0.5) * PORTAL, PLINTH)[0]) - RAMP_RUN, GROUND], [round(_SILL[0]), round(_SILL[1])], [_CORNER, round(_SILL[1])],
        [_CORNER + RAMP_DOWN, GROUND]]
#--- Past the face he is behind everything of it nearer the view (Fabio, 2026-11-20, 'through the wall.jpg'): the leaf, the near jamb
#--- and the wall on from it are drawn over him (NEAR_PLATE, cut from the front and its last planks) from the leaf's far edge east, from
#--- NEAR_TOP (under the planks that stay, over his head on the sill) down.
NEAR_PLATE = 'BP859CHURCHFRONTNEAR'
NEAR_TOP = 430
NEAR_X = round(world((LEAF_U - 0.5) * PORTAL, 0)[0])
#--- The ramp's clear picture: its collision reaches no further than the picture.
RAMP_AT = (RAMP[0][0] - 4, RAMP[1][1] - 40)
RAMP_SIZE = (RAMP[-1][0] + 4 - RAMP_AT[0], GROUND + 20 - RAMP_AT[1])

#--- Inside, west to east: the choir loft over the way in, the nave, the fallen ceiling across it, the crossing.
CHOIR_AT, CHOIR = (WALL_W + 4, 230), (820, 430)
#--- The fallen ceiling: its upended coffers a sheer face HEAP_H over the floor, out of reach from the floor and in reach from the chest;
#--- a short top, then rubble down east to the floor.
HEAP_X, HEAP_TOP, HEAP_FLAT, HEAP_END = 11900, 300, 12100, 12620
HEAP_AT, HEAP = (HEAP_X - 20, HEAP_TOP - 20), (HEAP_END - HEAP_X + 40, GROUND + 20 - HEAP_TOP + 20)
CHEST = (130, 110)
CHEST_X = 11300
#--- The crossing: the tribune on the west pier, the hanging board beside it on the chandelier's chain, the great web in the east arch,
#--- the tower door high in the east wall behind the web's edge.
TRIBUNE, TRIBUNE_Y = (17060, 17300), 420
TRIBUNE_AT, TRIBUNE_SIZE = (TRIBUNE[0], TRIBUNE_Y - 110), (TRIBUNE[1] - TRIBUNE[0], GROUND + 20 - TRIBUNE_Y + 110)
BOARD_X, BOARD = TRIBUNE[1], (160, 28)
BOARD_DROP = GROUND - BOARD[1] - TRIBUNE_Y
#--- The sheave in the vault both ends of the chain run over, and the chandelier hanging in the web's west edge.
WHEEL = (17620, -40)
SHEAVE = (150, 120)
CHANDELIER = (220, 190)
CHANDELIER_AT = (17730, 330)
WALL_E, WALL_T = 18460, 48
SILL, LINTEL = 340, 140
WEB_AT, WEB = (17620, -300), (WALL_E - 17620, GROUND + 4 + 300)
#--- The hub where the spider waits, high in the web.
HUB = (18050, -10)
#--- The strands down the east wall he climbs, to the tower door's sill.
CLIMB = (WALL_E - 96, WALL_E - 4)
#--- Out: the sacristy's flat roof level with the door's sill, then a tiled lean-to stepping down east, off its eave to the street.
AZOTEA = (WALL_E + WALL_T, 19320)
LEANTO = (AZOTEA[1], 19700, SILL + 16, 500)
#--- The bell tower and the apse behind the roof he comes out on, so the doorway shows building and the roof has it at his back.
TOWER_AT, TOWER = (WALL_E - 24, -900), (700, SILL + 40 + 900)
#--- The dark that closes the view past the west wall while he is inside, drawn small and printed at DARK_SCALE; down past the near edge
#--- of the plane before the church (730), so the forecourt never shows under it.
DARK, DARK_SCALE = (400, 480), 2.5
DARK_AT = (WALL_W - DARK[0] * DARK_SCALE, -470)
#--- The west wall cut on his line as he goes in (Fabio, 2026-11-18, after Inside): the street west of it, the nave east, the wall's
#--- thickness between. From the door's solid column east SECTION_T, from SECTION_TOP down to the plane's far edge (70 over his line).
SECTION_X, SECTION_T, SECTION_TOP = FRONT_AT[0] + BODY[0], 110, -500
SECTION_H = GROUND - 70 - SECTION_TOP
#--- A colonial bust on its pedestal in the left corner past the way in, against the wall's inner face, its foot on the plane's far half
#--- (Fabio, 2026-11-18: so the frame does not widen from the doorway to the nave all at once).
#--- Drawn at twice the size seen and printed at BUST_SCALE, as the gargoyle is (Fabio, 2026-11-18: the bust looked poor beside it).
BUST = (190, 330)
BUST_SCALE = 0.5
BUST_DRAW = (round(BUST[0] / BUST_SCALE), round(BUST[1] / BUST_SCALE))
#--- Clear of the wall's inner face, which the threshold's band covers from inside.
BUST_AT = (SECTION_X + SECTION_T + 6, GROUND - 36 - BUST[1])
#--- The spider: the body (head up, as seen on its web), and its leg segments, each pointing right from its root; counted at the old
#--- size (FEMUR, TIBIA, TARSUS, the hips, the pivot) and drawn SPIDER_D times it, for the detail (2026-12-14).
SPIDER_D = 2
FEMUR, TIBIA, TARSUS = (124, 26), (140, 20), (130, 14)
SPIDER_BODY = (180 * SPIDER_D, 280 * SPIDER_D)
#--- Where on the body the legs root, right side, top to bottom; the left is mirrored.
SPIDER_HIPS = ((116, 52), (122, 68), (122, 84), (116, 100))
SPIDER_PIVOT = (90, 122)


#--- The front --------------------------------------------------------------------------------------------------------------------------
#--- Old coral stone, not paint (Fabio, 2026-11-18, after his photograph of a church in Santo Domingo, game refs/churches/3.jpg): ashlar
#--- gone grey and ochre, streaked black down from every ledge, damp risen at the foot, lichen on the ledges. Pilasters and blind arches
#--- across it, the portal in dressed stone, a cornice and a parapet of merlons; at the far corner a bell tower with its bells and a
#--- small dome, over the portal an espadaña with one bell left (the other lies inside, fallen). No cross, no saints.
PILASTERS = ((-450, -404), (-216, -176), (176, 216), (258, 300))
STRING = 520
#--- The blind arches in the bays: s from, to, spring, crown; about the portal's size, so the portal stays the great opening.
BLIND = ((-374, -242, 230, 300),)
TOWER_S, TOWER_T = (-450, -296), 150
TOWER_UP = (180, 196, 350, 366, 394, 446)


def slant(v, s0=-200.0, s1=200.0):
    """The angle in the picture of a level line on the face at height v."""
    a, b = W(s0, v), W(s1, v)
    return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1)


def streak(rnd, s, v, length, w, lo=0.16, hi=0.46):
    """A black stain run down the stone from a ledge: narrowing and fading as it goes."""
    ss = s + rnd.uniform(-w * 0.3, w * 0.3)
    return op('hatch', region=[W(s - w / 2, v), W(s + w / 2, v), W(ss + w * 0.15, v - length * 0.6), W(ss + w * 0.05, v - length),
                               W(ss - w * 0.1, v - length * 0.9), W(ss - w * 0.2, v - length * 0.5)],
              angle=90 + rnd.uniform(-4, 4), spacing=2.2, lo=lo, hi=hi, length=[18, 50])


def stains(rnd, spans, v, n, length=(60, 260), w=(10, 34)):
    """Stains run down from a ledge at v, n of them along the spans of s."""
    out = []
    for _ in range(n):
        s0, s1 = spans[int(rnd.integers(0, len(spans)))]
        out.append(streak(rnd, rnd.uniform(s0, s1), v, rnd.uniform(*length), rnd.uniform(*w)))
    return out


def coursed(rnd, s0, s1, v0, v1, course=34, block=(60, 110), t=0.0, weight=0.4):
    """Ashlar courses on the face between s0 and s1, v0 and v1, each line drawn in the perspective, joints staggered."""
    out = []
    v = v0
    k = 0
    while v < v1 - 4:
        top = min(v + course + rnd.uniform(-3, 3), v1)
        if top < v1:
            out.append(op('outline', points=[W(s0, top, t), W(s1, top, t)], closed=False, width=0.8, weight=weight))
        s = s0 + (rnd.uniform(0, block[0]) if k % 2 else rnd.uniform(block[0] * 0.4, block[1]))
        while s < s1 - 12:
            out.append(op('outline', points=[W(s, v + 1, t), W(s, top - 1, t)], closed=False, width=0.8, weight=weight * 0.9))
            s += rnd.uniform(*block)
        v, k = top, k + 1
    return out


def bell_shape(top, w, h):
    """A bell hanging from its crown at top (picture), w across its lip, h tall."""
    x, y = top
    pts = [[x - w * 0.18, y], [x + w * 0.18, y], [x + w * 0.3, y + h * 0.25], [x + w * 0.33, y + h * 0.65], [x + w * 0.5, y + h * 0.92], [x + w * 0.46, y + h],
           [x - w * 0.46, y + h], [x - w * 0.5, y + h * 0.92], [x - w * 0.33, y + h * 0.65], [x - w * 0.3, y + h * 0.25]]
    return [r1(p) for p in pts]


def front_wall(seed):
    """The face, the tower and the espadaña in the old stone: coursed, the openings and blind arches dark, stained black from the ledges,
    the damp risen at the foot."""
    rnd = np.random.default_rng(seed)
    ops = []
    ts0, ts1 = TOWER_S
    h1, h2, h3, h4, h5, h6 = (HIGH + d for d in TOWER_UP)
    #--- The tower: its side toward the view first (in shade), then its face; the belfry's arches open, the dome over them.
    ops += [op('wall', points=side(ts1, 0, TOWER_T, HIGH - 10, h4), grain=90, lo=0.3, hi=0.6, base=30),
            op('wall', points=quad(ts0, ts1, HIGH - 10, h4), grain=slant(h1), lo=0.06, hi=0.36, base=30)]
    ops += coursed(rnd, ts0, ts1, HIGH, h4, course=30, block=(40, 80))
    for v in range(HIGH + 30, round(h4), 30):
        ops.append(op('outline', points=[W(ts1, v, 0), W(ts1, v, TOWER_T)], closed=False, width=0.8, weight=0.5))
    ops += [op('form', points=arch_s(ts0 + 50, ts1 - 50, h2 + 10, h3 - 70, h3 - 16), sharp=True, lo=0.82, hi=1.0, passes=4, spacing=2.2),
            op('form', points=[W(ts1, h2 + 10, 50), W(ts1, h2 + 10, 170)] + [W(ts1, arch_v(t, 50, 170, h3 - 70, h3 - 16), t) for t in np.linspace(170, 50, 14)],
               sharp=True, lo=0.85, hi=1.0, passes=4, spacing=2.2),
            op('form', points=[W((ts0 + ts1) / 2 - 8, HIGH + 80), W((ts0 + ts1) / 2 + 8, HIGH + 80), W((ts0 + ts1) / 2 + 8, HIGH + 190), W((ts0 + ts1) / 2 - 8, HIGH + 190)],
               sharp=True, lo=0.8, hi=1.0)]
    #--- The dome on its drum: a half round over the drum, a lantern on it, the ball.
    dc = (ts0 + ts1) / 2
    ops += [op('wall', points=quad(dc - 70, dc + 70, h4, h5), grain=slant(h5), lo=0.1, hi=0.4, base=20),
            op('form', points=[W(dc - 74 * math.cos(a), h5 + (h6 - h5) * math.sin(a)) for a in np.linspace(0, math.pi, 16)], along=[W(dc, h5), W(dc, h6)],
               lo=0.08, hi=0.75, width=1.6),
            op('form', points=quad(dc - 14, dc + 14, h6 - 4, h6 + 28), sharp=True, lo=0.2, hi=0.6),
            op('ball', at=W(dc, h6 + 40), r=8)]
    for a in np.linspace(0.25, math.pi - 0.25, 5):
        ops.append(op('outline', points=[W(dc - 74 * math.cos(a) * 0.98, h5 + 2), W(dc - 30 * math.cos(a), h6 - 18)], closed=False, width=0.8, weight=0.6))
    #--- The espadaña over the portal: its side toward the view, then its face, the shoulders curving in to its upper stage.
    sh = [(170 - 52 * math.sin(a), HIGH + 170 - 130 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 8)]
    es = [(-s_, v) for s_, v in sh[::-1]][::-1] + [(-118, HIGH + 300), (118, HIGH + 300)] + sh[::-1]
    es = [(-170, HIGH + 10)] + es + [(170, HIGH + 10)]
    ops += [op('wall', points=side(118, 0, 34, HIGH + 170, HIGH + 300), grain=90, lo=0.3, hi=0.6, base=20),
            op('wall', points=[W(s_, v) for s_, v in es], grain=slant(HIGH + 150), lo=0.06, hi=0.36, base=30)]
    ops += coursed(rnd, -116, 116, HIGH + 40, HIGH + 298, course=30, block=(40, 70))
    for a, b in ((-92, -20), (20, 92)):
        ops.append(op('form', points=arch_s(a, b, HIGH + 120, HIGH + 210, HIGH + 250), sharp=True, lo=0.82, hi=1.0, passes=4, spacing=2.2))
    #--- The face, coursed all over.
    ops.append(op('wall', points=quad(SF, SN, 0, HIGH), grain=slant(500), lo=0.06, hi=0.38, base=60))
    ops += coursed(rnd, SF, SN, 44, HIGH - 30)
    #--- Blind arches in the bays either side of the portal and past them, their backs in shade; high windows over them, dark.
    for s0, s1, v1, crown in BLIND:
        ops.append(op('form', points=arch_s(s0, s1, 44, v1, crown), sharp=True, lo=0.38, hi=0.72, passes=3, angle=slant(200) + 70))
        m = (s0 + s1) / 2
        w = (s1 - s0) * 0.22
        ops.append(op('form', points=arch_s(m - w, m + w, 620, 730, 770), sharp=True, lo=0.82, hi=1.0, passes=4, spacing=2.2))
    #--- The portal's soffit and its dark, the leaves gone in.
    ops.append(op('form', points=arch_face(U0 - 0.02, U1 + 0.02, 0, SPRING, DOOR + 4), sharp=True, lo=0.25, hi=0.6, angle=90))
    ops += [op('form', points=arch_face(U0, U1, 0, SPRING, DOOR), sharp=True, lo=0.78, hi=1.0, passes=4, spacing=2.2, width=1.1, rim=0.1),
            op('scribble', region=[P(U0 + 0.03, 4), P(U1 - 0.03, 4), P(U1 - 0.03, SPRING - 20), P(U0 + 0.03, SPRING - 20)], density=1.0)]
    #--- The window over the portal, its old shutter half open in the dark.
    ops.append(op('form', points=arch_s(-44, 44, 600, 720, 760), sharp=True, lo=0.8, hi=1.0, passes=4, spacing=2.2))
    #--- Stains: down from the cornice, the string course, the sills, the tower's ledges and the espadaña's; the damp at the foot.
    bays = ((SF, SN),)
    ops += stains(rnd, bays, HIGH - 30, 22, length=(80, 340), w=(24, 70))
    ops += stains(rnd, bays, STRING - 6, 14, length=(50, 200), w=(20, 56))
    ops += stains(rnd, ((ts0, ts1),), h2 + 4, 4, length=(40, 160)) + stains(rnd, ((ts0, ts1),), h1, 3, length=(40, 140))
    ops += stains(rnd, ((-118, 118),), HIGH + 298, 5, length=(40, 160), w=(8, 20))
    for s0, s1 in [b[:2] for b in BLIND] + [(-44, 44)]:
        m = (s0 + s1) / 2
        ops += [streak(rnd, m + rnd.uniform(-20, 20), 600, rnd.uniform(60, 160), 16) for _ in range(2)]
    wave = [W(s, 60 + 34 * math.sin(s / 61.0) + rnd.uniform(-10, 10)) for s in np.linspace(SF, SN, 40)]
    ops.append(op('hatch', region=wave + [W(SN, 0), W(SF, 0)], angle=slant(40) + 75, spacing=2.4, lo=0.25, hi=0.6))
    for _ in range(14):
        s, v = rnd.uniform(SF, SN), rnd.uniform(100, HIGH - 80)
        r = rnd.uniform(12, 34)
        ops.append(op('hatch', region=[W(s + r * math.cos(a) * rnd.uniform(0.6, 1.1), v + r * 0.7 * math.sin(a) * rnd.uniform(0.6, 1.1)) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)],
                      lo=0.18, hi=0.45, spacing=2.6))
    #--- A fig rooted in the cornice, its roots down the face; cracks.
    ops += [op('root', start=W(-150, HIGH - 30), angle=86.0, length=220.0, width=1.8, depth=3),
            op('root', start=W(236, HIGH - 30), angle=86.0, length=160.0, width=1.4, depth=2)]
    for _ in range(5):
        a = W(rnd.uniform(SF + 40, SN - 200), rnd.uniform(STRING + 60, HIGH - 60))
        ops.append(op('outline', points=[a, r1([a[0] + 5, a[1] + 18]), r1([a[0] + 2, a[1] + 34]), r1([a[0] + 8, a[1] + 52])], closed=False, width=1.0, weight=0.7))
    ops.append(op('scribble', region=[W(SF, 10), W(SN, 10), W(SN, -4), W(SF, -4)], density=0.7))
    return card(FRONT_W, FRONT_H, seed, 'coral', ops)


def front_dressed(seed):
    """The dressed stone, paler, standing proud of the face: the plinth, pilasters, the string course, the cornice and the parapet's
    merlons, the portal (pilasters, voussoirs, imposts, the entablature), the window surrounds, the copings of the tower and the
    espadaña; stained as the face is."""
    rnd = np.random.default_rng(seed)
    ops = [op('form', points=quad(SF, SN, 0, 44), sharp=True, lo=0.12, hi=0.5, angle=slant(20)),
           op('shadow', points=quad(SF, SN, 44, 64), edge=[W(SF, 44), W(SN, 44)], reach=10, hi=0.5)]
    #--- Pilasters plinth to cornice, a shadow down their near side.
    for a, b in PILASTERS:
        ops += [op('shadow', points=quad(b, b + 22, 44, HIGH - 30), edge=[W(b, 44), W(b, HIGH - 30)], reach=14, hi=0.6),
                op('form', points=quad(a, b, 44, HIGH - 30), sharp=True, fine=True, lo=0.08, hi=0.4, angle=90),
                op('form', points=quad(a - 6, b + 6, 44, 90), sharp=True, lo=0.1, hi=0.45),
                op('form', points=quad(a - 6, b + 6, HIGH - 70, HIGH - 30), sharp=True, lo=0.1, hi=0.5)]
    #--- The string course between the storeys, its shadow under it.
    ops += [op('shadow', points=quad(SF, SN, STRING - 30, STRING - 6), edge=[W(SF, STRING - 6), W(SN, STRING - 6)], reach=16, hi=0.7),
            op('form', points=quad(SF - 6, SN, STRING - 6, STRING + 12), sharp=True, lo=0.1, hi=0.5)]
    #--- The cornice over the face, steps of moulding, the deep shadow it casts; the parapet over it, merlons and pinnacles.
    ops += [op('shadow', points=quad(SF, SN, HIGH - 76, HIGH - 30), edge=[W(SF, HIGH - 30), W(SN, HIGH - 30)], reach=34, hi=0.85),
            op('form', points=quad(SF - 8, SN, HIGH - 30, HIGH - 12), sharp=True, lo=0.12, hi=0.55),
            op('form', points=quad(SF - 14, SN, HIGH - 12, HIGH + 10), sharp=True, lo=0.08, hi=0.45)]
    s = SF + 10
    while s < SN:
        if not (-160 < s < 160) and not (TOWER_S[0] - 10 < s < TOWER_S[1] + 10):
            ops.append(op('form', points=[W(s, HIGH + 10), W(s + 30, HIGH + 10), W(s + 30, HIGH + 34), W(s + 15, HIGH + 46), W(s, HIGH + 34)], sharp=True, lo=0.08, hi=0.45))
        s += 90
    for a, b in PILASTERS[2:]:
        m = (a + b) / 2
        ops += [op('form', points=quad(m - 16, m + 16, HIGH + 10, HIGH + 30), sharp=True, lo=0.1, hi=0.5), op('ball', at=W(m, HIGH + 42), r=7)]
    #--- The portal: pilasters on pedestals, the imposts, the voussoirs and keystone, the entablature and its cornice.
    pairs = ((U0 - 0.09, U0 - 0.01), (U1 + 0.01, U1 + 0.09))
    for a, b in pairs:
        ops += [op('form', points=face(a - 0.015, b + 0.015, 0, 110), sharp=True, lo=0.08, hi=0.42),
                op('form', points=face(a, b, 110, SPRING + 110), sharp=True, fine=True, lo=0.05, hi=0.36, angle=90),
                op('form', points=face(a - 0.02, b + 0.02, SPRING + 110, SPRING + 128), sharp=True, lo=0.1, hi=0.55)]
    ops += [op('form', points=face(U0 - 0.035, U0 + 0.005, SPRING - 12, SPRING + 2), sharp=True, lo=0.1, hi=0.5),
            op('form', points=face(U1 - 0.005, U1 + 0.035, SPRING - 12, SPRING + 2), sharp=True, lo=0.1, hi=0.5)]
    us = np.linspace(U0 - 0.03, U1 + 0.03, 12)
    for k, (a, b) in enumerate(zip(us, us[1:])):
        lo_a, lo_b = arch_v(a, U0 - 0.03, U1 + 0.03, SPRING, DOOR + 6), arch_v(b, U0 - 0.03, U1 + 0.03, SPRING, DOOR + 6)
        hi_a, hi_b = arch_v(a, U0 - 0.075, U1 + 0.075, SPRING, DOOR + 36), arch_v(b, U0 - 0.075, U1 + 0.075, SPRING, DOOR + 36)
        ops.append(op('form', points=[P(a, lo_a), P(b, lo_b), P(b, hi_b), P(a, hi_a)], sharp=True, lo=0.1 + 0.08 * (k % 3), hi=0.5))
    e = SPRING + 150
    ops += [op('form', points=face(0.46, 0.54, DOOR + 2, DOOR + 50), sharp=True, lo=0.1, hi=0.5),
            op('shadow', points=face(U0 - 0.13, U1 + 0.13, e - 40, e - 6), edge=[P(U0 - 0.13, e - 6), P(U1 + 0.13, e - 6)], reach=16, hi=0.7),
            op('form', points=face(U0 - 0.13, U1 + 0.13, e - 6, e + 24), sharp=True, fine=True, lo=0.1, hi=0.5, angle=slant(e)),
            op('form', points=face(U0 - 0.16, U1 + 0.16, e + 24, e + 40), sharp=True, lo=0.1, hi=0.55)]
    #--- The windows' surrounds and sills: over the portal, and over each blind arch.
    for m, w in [(0, 44)] + [((b[0] + b[1]) / 2, (b[1] - b[0]) * 0.22) for b in BLIND]:
        ops += [op('outline', points=arch_s(m - w - 10, m + w + 10, 610, 720, 776)[1:-1], closed=False, width=2.4),
                op('form', points=quad(m - w - 16, m + w + 16, 590, 606), sharp=True, lo=0.1, hi=0.5)]
    #--- The blind arches' rings.
    for s0, s1, v1, crown in BLIND:
        ops.append(op('outline', points=arch_s(s0 - 8, s1 + 8, 44, v1, crown + 14)[1:-1], closed=False, width=2.8))
    #--- A small curved pediment over the window, a ball on it.
    ops.append(op('form', points=[W(-70, 790), W(70, 790)] + [W(70 * math.cos(a), 790 + 50 * math.sin(a)) for a in np.linspace(0.0, math.pi, 12)],
                  sharp=True, lo=0.08, hi=0.45))
    #--- The tower's string courses and cornice, the belfry's ring, the espadaña's coping and its arches' rings.
    ts0, ts1 = TOWER_S
    h1, h2, h3, h4 = (HIGH + d for d in TOWER_UP[:4])
    for v0, v1 in ((h1, h2), (h3, h4)):
        ops += [op('form', points=side(ts1, 0, TOWER_T, v0, v1), sharp=True, lo=0.3, hi=0.65),
                op('form', points=quad(ts0 - 8, ts1, v0, v1), sharp=True, lo=0.1, hi=0.5)]
    ops.append(op('outline', points=arch_s(ts0 + 42, ts1 - 42, h2 + 10, h3 - 70, h3 - 6)[1:-1], closed=False, width=2.4))
    ops += [op('form', points=quad(-124, 124, HIGH + 298, HIGH + 314), sharp=True, lo=0.1, hi=0.5),
            op('form', points=[W(-64, HIGH + 314), W(64, HIGH + 314), W(0, HIGH + 348)], sharp=True, lo=0.08, hi=0.45),
            op('form', points=quad(-176, 176, HIGH + 10, HIGH + 34), sharp=True, lo=0.1, hi=0.5)]
    for k in (-1, 1):
        ops += [op('ball', at=W(k * 172, HIGH + 50), r=9), op('ball', at=W(k * 122, HIGH + 326), r=7)]
    for a, b in ((-92, -20), (20, 92)):
        ops.append(op('outline', points=arch_s(a - 6, b + 6, HIGH + 120, HIGH + 210, HIGH + 258)[1:-1], closed=False, width=2.2))
    #--- The stains over the dressed stone as well.
    ops += stains(rnd, ((SF, SN),), HIGH - 12, 16, length=(40, 200), w=(8, 26))
    ops += stains(rnd, ((SF, SN),), STRING + 10, 10, length=(30, 120), w=(8, 22))
    return card(FRONT_W, FRONT_H, seed, 'coralpale', ops)


def front_lichen(seed):
    """Lichen and moss on the ledges: the cornice, the parapet, the string course, the plinth, the tower's ledges; grass in the joints."""
    rnd = np.random.default_rng(seed)
    ops = []
    for v, n, spans in ((HIGH + 10, 18, ((SF, SN),)), (STRING + 12, 12, ((SF, SN),)), (44, 14, ((SF, SN),)), (HIGH + 250, 3, (TOWER_S,)),
                        (HIGH + 450, 3, (TOWER_S,)), (HIGH + 314, 3, ((-118, 118),))):
        for _ in range(n):
            s0, s1 = spans[0]
            s = rnd.uniform(s0, s1)
            w = rnd.uniform(14, 46)
            h = rnd.uniform(5, 14)
            pts = [W(s - w / 2, v + rnd.uniform(-2, 2)), W(s - w * 0.2, v + h * 0.5), W(s + w * 0.3, v + h * 0.4), W(s + w / 2, v), W(s + w * 0.25, v - h * 1.8),
                   W(s - w * 0.15, v - h * 1.2)]
            ops += [op('fill', points=pts), op('hatch', region=pts, lo=0.2, hi=0.5, spacing=2.2, angle=slant(v) + 80)]
    ops.append(op('grass', line=[W(SF, HIGH + 12), W(SN, HIGH + 12)], spacing=[60, 160], clump=[3, 6], height=[8, 20], lean=0.3))
    ops.append(op('grass', line=[W(SF, 2), W(SN, 2)], spacing=[40, 120], clump=[4, 8], height=[10, 26], lean=0.3))
    return card(FRONT_W, FRONT_H, seed, 'lichen', ops)


def front_bells(seed):
    """The bells left in the tower's belfry and in the espadaña's far arch, on their grooved yokes; the near arch's bell is the one
    lying in the nave."""
    ops = []
    ts0, ts1 = TOWER_S
    h2, h3 = HIGH + TOWER_UP[1], HIGH + TOWER_UP[2]
    hangs = [(W((ts0 + ts1) / 2, h3 - 30), 66, 74), (W(ts1, h3 - 30, 110), 46, 62), (W(-56, HIGH + 198), 42, 50)]
    for (x, y), w, h in hangs:
        ops += [op('tube', spine=[[x - w * 0.55, y - 6], [x + w * 0.55, y - 6]], width=8, style='groove', ribs=0.4, hi=0.8),
                op('form', points=bell_shape([x, y], w, h), along=[[x, y], [x, y + h]], lo=0.15, hi=0.9, width=1.5),
                op('outline', points=[[x - w * 0.4, y + h * 0.82], [x + w * 0.4, y + h * 0.82]], closed=False, width=0.9, weight=0.7),
                op('ball', at=[x + 3, y + h + 6], r=4)]
    #--- An old lantern on a bracket by the portal, unlit.
    lx, ly = W(150, 340)
    ops += [op('tube', spine=[[lx - 24, ly - 22], [lx - 6, ly - 26], [lx + 4, ly - 22]], width=6, ribs=0.5, cap2='ball', hi=0.8),
            op('form', points=[[lx - 10, ly - 4], [lx + 10, ly - 4], [lx + 15, ly + 6], [lx - 15, ly + 6]], sharp=True, lo=0.3, hi=0.8),
            op('form', points=box(lx - 12, ly + 6, lx + 12, ly + 44), sharp=True, lo=0.55, hi=0.95),
            op('form', points=[[lx - 14, ly + 44], [lx + 14, ly + 44], [lx + 6, ly + 54], [lx - 6, ly + 54]], sharp=True, lo=0.3, hi=0.8)]
    return card(FRONT_W, FRONT_H, seed, 'olive', ops, Weight='heavy')


def front_leaf(seed):
    """One leaf of the old door standing ajar inside the dark of the portal, toward its near jamb: carved panels, studs, in shadow."""
    u0, u1, v1 = LEAF_U, 0.78, SPRING - 8
    ops = [op('form', points=face(u0, u1, 4, v1), sharp=True, lo=0.45, hi=0.9, angle=90, passes=3)]
    for k, (a, b) in enumerate(((20, 90), (104, 190), (204, v1 - 16))):
        ops += [op('form', points=face(u0 + 0.02, u1 - 0.02, a, b), sharp=True, lo=0.55, hi=0.95, width=1.2),
                op('outline', points=[P(u0 + 0.03, (a + b) / 2), P((u0 + u1) / 2, b - 6), P(u1 - 0.03, (a + b) / 2), P((u0 + u1) / 2, a + 6)], closed=True,
                   width=1.0, weight=0.6)]
    ops.append(op('rivets', path=[P(u0 + 0.01, v1 - 10), P(u0 + 0.01, 14)], spacing=22, r=1.4))
    #--- The old shutter of the window over the portal, half open in its dark.
    ops += [op('form', points=quad(-36, -2, 606, 716), sharp=True, lo=0.45, hi=0.85, angle=90, passes=3)]
    for v in range(616, 712, 12):
        ops.append(op('outline', points=[W(-34, v), W(-4, v + 4)], closed=False, width=0.8, weight=0.6))
    return card(FRONT_W, FRONT_H, seed, 'brown', ops)


#--- The south wall, past the near corner: buttresses standing out toward the view, high windows between them, the cornice and parapet
#--- carried round from the front. It faces the view, so the light from the upper left only grazes it: in shade, the buttresses' west
#--- sides lit, each casting its shade east along the wall.
BUTTRESSES, BUTTRESS_W, BUTTRESS_OUT = (220, 680, 1140), 74, 56
SOUTH_WINDOWS = (90, 450, 910)


def south(t, v, s=SN):
    """A point on the south wall t east of the near corner, or on a buttress's face standing out to s."""
    return W(s, v, t)


def sbox(t0, t1, v0, v1, s=SN):
    return [south(t0, v0, s), south(t1, v0, s), south(t1, v1, s), south(t0, v1, s)]


def south_arch(t0, t1, v0, spring, crown, n=18):
    ts = np.linspace(t0, t1, n)
    return [south(t0, v0)] + [south(t, arch_v(t, t0, t1, spring, crown)) for t in ts] + [south(t1, v0)]


def south_streak(rnd, t, v, length, w, lo=0.2, hi=0.5):
    tt = t + rnd.uniform(-w * 0.3, w * 0.3)
    return op('hatch', region=[south(t - w / 2, v), south(t + w / 2, v), south(tt + w * 0.15, v - length * 0.6), south(tt + w * 0.05, v - length),
                               south(tt - w * 0.05, v - length), south(tt - w * 0.15, v - length * 0.6)], angle=90, lo=lo, hi=hi, spacing=2.4)


def south_wall(seed):
    """The south wall in shade, from the near corner east out of the picture."""
    rnd = np.random.default_rng(seed)
    end = SOUTH_T + 200
    #--- The courses at the size seen: the wall stands nearer than his line, so a course is taller than on the front by the portal.
    k = abs(south(0, 100)[1] - south(0, 0)[1]) / 100.0
    top, foot = south(-2, HIGH - 28), south(end, -2)
    ops = [op('wall', points=sbox(0, end, 0, HIGH - 30), grain=0, lo=0.22, hi=0.5, base=60),
           op('hatch', region=boxd(top[0], top[1], foot[0], foot[1]), lo=0.28, hi=0.55, spacing=2.6, angle=68),
           op('courses', points=sbox(0, end, 44, HIGH - 30), course=round(34 * k), block=round(84 * k), weight=0.35)]
    #--- The high windows, dark, their sills and the stains run down from them.
    for m in SOUTH_WINDOWS:
        ops += [op('form', points=south_arch(m - 40, m + 40, 600, 730, 778), sharp=True, lo=0.82, hi=1.0, passes=4, spacing=2.2),
                op('outline', points=south_arch(m - 50, m + 50, 610, 730, 792)[1:-1], closed=False, width=2.2),
                op('form', points=sbox(m - 56, m + 56, 584, 600), sharp=True, lo=0.25, hi=0.6)]
        ops += [south_streak(rnd, m + rnd.uniform(-30, 30), 584, rnd.uniform(80, 200), 18) for _ in range(2)]
    #--- The plinth, the string course and the cornice carried round from the front, the parapet's merlons over it.
    ops += [op('form', points=sbox(0, end, 0, 44), sharp=True, lo=0.3, hi=0.62),
            op('shadow', points=sbox(0, end, STRING - 30, STRING - 6), edge=[south(0, STRING - 6), south(end, STRING - 6)], reach=16, hi=0.7),
            op('form', points=sbox(0, end, STRING - 6, STRING + 12), sharp=True, lo=0.22, hi=0.55),
            op('shadow', points=sbox(0, end, HIGH - 76, HIGH - 30), edge=[south(0, HIGH - 30), south(end, HIGH - 30)], reach=34, hi=0.9),
            op('form', points=sbox(0, end, HIGH - 30, HIGH - 12), sharp=True, lo=0.25, hi=0.6),
            op('form', points=sbox(0, end, HIGH - 12, HIGH + 10), sharp=True, lo=0.2, hi=0.55)]
    t = 40
    while t < end:
        ops.append(op('form', points=[south(t, HIGH + 10), south(t + 30, HIGH + 10), south(t + 30, HIGH + 34), south(t + 15, HIGH + 46), south(t, HIGH + 34)],
                      sharp=True, lo=0.2, hi=0.55))
        t += 90
    #--- Stains from the cornice and the string course; the damp risen at the foot.
    for v, n, length in ((HIGH - 30, 26, (80, 360)), (STRING - 6, 16, (50, 200))):
        ops += [south_streak(rnd, rnd.uniform(0, end), v, rnd.uniform(*length), rnd.uniform(20, 60)) for _ in range(n)]
    wave = [south(t, 70 + 30 * math.sin(t / 53.0) + rnd.uniform(-10, 10)) for t in np.linspace(0, end, 50)]
    ops.append(op('hatch', region=wave + [south(end, 0), south(0, 0)], angle=75, spacing=2.4, lo=0.35, hi=0.7))
    #--- The buttresses, over the wall: the shade each casts east along it, its west side lit, its face, its sloped cap.
    lo_v, hi_v = HIGH - 340, HIGH - 200
    for tb in BUTTRESSES:
        o = SN + BUTTRESS_OUT
        ops += [op('shadow', points=sbox(tb + BUTTRESS_W, tb + BUTTRESS_W + 70, 0, hi_v), edge=[south(tb + BUTTRESS_W, 0), south(tb + BUTTRESS_W, hi_v)], reach=60, hi=0.8),
                op('wall', points=[W(SN, 0, tb), W(o, 0, tb), W(o, lo_v, tb), W(SN, hi_v, tb)], grain=0, lo=0.04, hi=0.26, base=40)]
        #--- Its lit side's courses run back to the far point, as the front's do.
        for v in range(44, lo_v, 36):
            ops.append(op('outline', points=[W(SN, v, tb), W(o, v, tb)], closed=False, width=0.8, weight=0.4))
        ops += [                op('wall', points=sbox(tb, tb + BUTTRESS_W, 0, lo_v, s=o), grain=0, lo=0.25, hi=0.55, base=40),
                op('courses', points=sbox(tb, tb + BUTTRESS_W, 44, lo_v, s=o), course=round(36 * k), block=round(40 * k), weight=0.35),
                op('form', points=[W(o, lo_v, tb), W(o, lo_v, tb + BUTTRESS_W), W(SN, hi_v, tb + BUTTRESS_W), W(SN, hi_v, tb)], sharp=True, lo=0.08, hi=0.4),
                op('outline', points=[W(o, 0, tb), W(o, lo_v, tb), W(SN, hi_v, tb)], closed=False, width=1.8)]
        ops += [south_streak(rnd, tb + rnd.uniform(10, BUTTRESS_W - 10), lo_v, rnd.uniform(60, 160), 16)]
    #--- Grass on the cornice, a fig's roots down from it, cracks; the corner's edge.
    ops += [op('grass', line=[south(0, HIGH + 12), south(end, HIGH + 12)], spacing=[70, 180], clump=[3, 6], height=[8, 20], lean=0.3),
            op('root', start=south(560, HIGH - 30), angle=88.0, length=200.0, width=1.6, depth=3)]
    for _ in range(5):
        a = south(rnd.uniform(40, end - 100), rnd.uniform(STRING + 60, HIGH - 80))
        ops.append(op('outline', points=[a, r1([a[0] + 5, a[1] + 18]), r1([a[0] + 2, a[1] + 34]), r1([a[0] + 8, a[1] + 52])], closed=False, width=1.0, weight=0.7))
    ops.append(op('outline', points=[south(0, 0), south(0, HIGH + 10)], closed=False, width=2.0))
    return card(FRONT_W, FRONT_H, seed, 'coralshade', ops)


def door_plank(spec):
    """One plank nailed across the portal, its own wood on its own card: its ends broken past the jambs, the grain along it, its knots,
    its nails rusting down the wood; a rotten one split at an end and eaten."""
    rnd = np.random.default_rng((7811, spec['seed']))
    (ua, va), (ub, vb), w = spec['a'], spec['b'], spec['w']
    n = 6
    us, vs = np.linspace(ua, ub, n + 1), np.linspace(va, vb, n + 1)
    j = lambda s: float(rnd.uniform(-s, s))
    top = [P(u, v + w / 2 + j(1.2)) for u, v in zip(us, vs)]
    bot = [P(u, v - w / 2 + j(1.2)) for u, v in zip(us, vs)]
    #--- The far end broken off ragged, the near one sawn or, rotten, split in two.
    end_b = [P(ub + 0.012, vb + w * 0.2), P(ub - 0.006, vb), P(ub + 0.01, vb - w * 0.25)]
    if spec.get('rotten'):
        end_b = [P(ub + 0.02, vb + w * 0.3), P(ub - 0.05, vb + w * 0.05), P(ub + 0.015, vb - w * 0.15)]
    end_a = [P(ua - 0.008, va - w * 0.2), P(ua + 0.006, va + w * 0.1)]
    pts = top + end_b + bot[::-1] + end_a
    mid_a, mid_b = P(ua, va), P(ub, vb)
    lo, hi = (0.18, 0.7) if spec.get('rotten') else (0.06, 0.48)
    ops = [op('shadow', points=[P(ua, va - w / 2), P(ub, vb - w / 2), P(ub, vb - w / 2 - 12), P(ua, va - w / 2 - 12)],
              edge=[P(ua, va - w / 2), P(ub, vb - w / 2)], reach=10, hi=0.65),
           op('form', points=pts, sharp=True, along=[mid_a, mid_b], lo=lo, hi=hi, width=1.5)]
    #--- Grain lines along it, broken.
    for _ in range(3 + int(rnd.integers(0, 3))):
        t0 = rnd.uniform(0.02, 0.5)
        t1 = min(0.98, t0 + rnd.uniform(0.2, 0.5))
        off = rnd.uniform(-w * 0.35, w * 0.35)
        a, b = P(ua + (ub - ua) * t0, va + (vb - va) * t0 + off), P(ua + (ub - ua) * t1, va + (vb - va) * t1 + off + j(1.5))
        ops.append(op('outline', points=[a, b], closed=False, width=0.8, weight=0.6))
    for _ in range(spec.get('knots', 0)):
        t = rnd.uniform(0.2, 0.8)
        c = P(ua + (ub - ua) * t, va + (vb - va) * t + j(w * 0.2))
        r = rnd.uniform(3, 6)
        ops += [op('form', points=[r1([c[0] + r * 1.8 * math.cos(q), c[1] + r * math.sin(q)]) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)], lo=0.5, hi=0.95,
                   width=1.0),
                op('outline', points=[r1([c[0] + r * 3 * math.cos(q), c[1] + r * 1.6 * math.sin(q)]) for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)],
                   closed=True, width=0.7, weight=0.5)]
    if spec.get('rotten'):
        for _ in range(9):
            t = rnd.uniform(0.1, 0.9)
            ops.append(op('dot', at=P(ua + (ub - ua) * t, va + (vb - va) * t + j(w * 0.35)), r=float(rnd.uniform(1.2, 2.4))))
    if spec.get('paint'):
        #--- Old paint, flaked off down to the grey wood in patches.
        for _ in range(4):
            t = rnd.uniform(0.1, 0.85)
            c = P(ua + (ub - ua) * t, va + (vb - va) * t + j(w * 0.2))
            ops.append(op('hatch', region=[r1([c[0] + rnd.uniform(8, 16) * math.cos(q), c[1] + rnd.uniform(3, 7) * math.sin(q)]) for q in np.linspace(0, 2 * math.pi, 9, endpoint=False)],
                          lo=0.3, hi=0.6, spacing=2.4))
    #--- Nails, one to three at each end where it crosses a jamb, rust run down from each.
    for t in (0.07, 0.93):
        for _ in range(1 + int(rnd.integers(0, 3))):
            c = P(ua + (ub - ua) * (t + j(0.02)), va + (vb - va) * t + j(w * 0.3))
            ops += [op('dot', at=c, r=float(rnd.uniform(1.8, 2.6))), op('outline', points=[[c[0], c[1] + 3], [c[0] + j(1), c[1] + rnd.uniform(6, 12)]], closed=False, width=0.6, weight=0.4)]
    return card(FRONT_W, FRONT_H, 78110 + spec["seed"], spec['paper'], ops)


def boards(torn):
    """The planks over the portal, each on its own card, the first `torn` of PRIED pried off; the old hasp's eye on the near jamb."""
    gone = set(PRIED[:torn])
    order = [k for k in range(len(PLANKS)) if k not in PRIED] + PRIED[::-1]
    cards = [door_plank(PLANKS[k]) for k in order if k not in gone]
    cards[0]['Ops'] = cards[0]['Ops'] + [op('port', at=P(U1 + 0.03, 170), r=6, ribbed=True)]
    return cards


#--- Inside ----------------------------------------------------------------------------------------------------------------------------

def dark(seed):
    """The inside of the west wall closing the view while he is in: dark masonry, the choir loft's beam ends in it."""
    rnd = np.random.default_rng(seed)
    W, H = DARK
    ops = [op('fill', points=boxd(-2, -2, W + 2, H + 2)), op('hatch', region=boxd(-4, -4, W + 4, H + 4), lo=0.75, hi=1.0, passes=4, spacing=2.2),
           op('scribble', region=boxd(-4, -4, W + 4, H + 4), density=0.7), op('courses', points=box(W - 22, 0, W, H), course=8, block=22, weight=0.35)]
    for _ in range(6):
        ops.append(op('dot', at=r1([rnd.uniform(20, W - 20), rnd.uniform(20, H - 20)]), r=1.4))
    return card(W, H, seed, 'negro', ops)


def section(seed):
    """The west wall cut where he walks through it: rubble masonry over the portal's crown, lit at its outer edge; under the crown the
    passage, its far side in stone lit from the door, the soffit's shade under the crown."""
    W, H = SECTION_T, SECTION_H
    crown, spring = GROUND - DOOR - SECTION_TOP, GROUND - SPRING - SECTION_TOP
    wall = card(W, H, seed, 'sectionlit', [op('fill', points=boxd(0, 0, W, crown + 2)),
                                           op('form', points=box(0, 0, W, crown + 2), sharp=True, lo=0.12, hi=0.38, passes=2),
                                           op('courses', points=box(0, 0, W, crown), course=13, block=30, weight=0.3)],
                PaperTo='section', PaperAcross=[2, 44])
    passage = card(W, H, seed + 1, 'jamb', [op('fill', points=boxd(0, crown, W, H)),
                                            op('form', points=box(0, crown, W, H), sharp=True, lo=0.05, hi=0.3, passes=2),
                                            op('courses', points=box(0, spring, W, H), course=15, block=34, weight=0.6),
                                            op('shadow', points=box(0, crown, W, spring + 40), edge=[[0, crown], [W, crown]], reach=spring + 40 - crown, hi=0.8),
                                            op('shadow', points=box(0, H - 30, W, H), edge=[[0, H], [W, H]], reach=30, hi=0.5)],
                   PaperTo='section', PaperAcross=[20, W])
    return [wall, passage]


#--- The wall sliced through, as Inside's walls are when the view goes through them (Fabio, 2026-11-20, game refs/wall images.jpg: a wall
#--- cut open, its layers standing side by side): from the street in, the lime render, the dressed coral facing, the rubble core, the
#--- brick lining, the plaster, each a slab of its own from the top of the view to its foot. Cut at NEAR (nearer than his line, so it
#--- slides out of the view as he walks in), where the wall's SECTION_T shows NEAR times as wide: BAND_W.
NEAR = 1.3
#--- Drawn thinner than SECTION_T at NEAR (Fabio, 2026-11-20: at least 10 px thinner).
BAND_W = 128
BAND_BOTTOM = 900
LAYERS = (0.0, 0.07, 0.33, 0.70, 0.90, 1.0)
#--- The wall's inner face from the cut back to his line, drawn this wide and stretched across as much of it as shows.
FACE_W = 260
#--- Where the band rests as he crosses: on the front's south wall where the west wall's inner face meets it, a wall's thickness east of
#--- the near corner (Fabio, 2026-11-20, 'band max.jpg').
BAND_REST = round(world(SN, 0, SECTION_T)[0])


def wall_cut(seed, w, top, bottom):
    """The slice w wide from world y top to bottom, its layers upright all the way down; a card for each, lit from the street side."""
    rnd = np.random.default_rng(seed)
    H = bottom - top
    xs = [round(w * f) for f in LAYERS]
    #--- The rubble core: stones of every size packed in lime mortar.
    a, b = xs[2], xs[3]
    core = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.3, hi=0.6, passes=2, angle=84)]
    room = (b - a) / 2.0
    for _ in range(int(H * (b - a) / 520)):
        r = rnd.uniform(0.3, 0.75) * room
        core += chunk(rnd, rnd.uniform(a + r * 0.8, b - r * 0.8), rnd.uniform(r, H - r), r, flat=rnd.uniform(0.6, 1.0), lo=0.1, hi=0.45)
    cards = [card(w, H, seed, 'coralshade', core)]
    #--- The dressed coral facing: one block deep, a joint at every course, pitted.
    a, b = xs[1], xs[2]
    facing = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.08, hi=0.42, passes=2, angle=86)]
    y = rnd.uniform(0, 34)
    while y < H:
        facing.append(op('outline', points=[[a, y], [b, y + rnd.uniform(-1, 1)]], closed=False, width=1.4, weight=0.8))
        facing.append(op('shadow', points=box(a, y, b, y + 6), edge=[[a, y], [b, y]], reach=6, hi=0.6))
        y += 34
    for _ in range(int(H * (b - a) / 700)):
        facing.append(op('dot', at=r1([rnd.uniform(a + 3, b - 3), rnd.uniform(3, H - 3)]), r=float(rnd.uniform(0.8, 1.8))))
    cards.append(card(w, H, seed + 1, 'coral', facing))
    #--- The brick lining, header and stretcher.
    a, b = xs[3], xs[4]
    cards.append(card(w, H, seed + 2, 'brickcut', [op('fill', points=boxd(a, 0, b, H)),
                                                   op('form', points=box(a, 0, b, H), sharp=True, lo=0.15, hi=0.5, passes=2, angle=86),
                                                   op('courses', points=box(a, 0, b, H), course=12, block=max(8, (b - a) // 2), weight=0.7)]))
    #--- The render outside, the plaster inside: thin skins, paler, cracked here and there.
    for k, (a, b, paper) in enumerate(((xs[0], xs[1], 'coralpale'), (xs[4], xs[5], 'gris'))):
        skin = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.04, hi=0.3, angle=90)]
        for _ in range(int(H / 160)):
            y = rnd.uniform(20, H - 40)
            skin.append(op('outline', points=[[a, y], [(a + b) / 2, y + rnd.uniform(3, 9)], [b, y + rnd.uniform(0, 5)]], closed=False, width=0.8, weight=0.6))
        cards.append(card(w, H, seed + 3 + k, paper, skin))
    #--- The joins between the slabs, firm, and each slab's shade cast on the next one in from the street.
    joins = []
    for x in xs[1:-1]:
        joins.append(op('shadow', points=box(x, 0, x + 7, H), edge=[[x, 0], [x, H]], reach=7, hi=0.7))
        joins.append(op('outline', points=[[x, 0], [x, H]], closed=False, width=1.8))
    joins += [op('outline', points=[[0.6, 0], [0.6, H]], closed=False, width=1.4), op('outline', points=[[w - 0.6, 0], [w - 0.6, H]], closed=False, width=2.2)]
    cards.append(card(w, H, seed + 5, 'papel', joins))
    #--- Fabio's marks on the band (2026-11-20, 'band.jpg'): a concrete architrave across it at the string course, his ribbed pipes through
    #--- the core below it, and the top end darker.
    y0, y1 = (world(SN, v, SECTION_T)[1] - top for v in (STRING + 12, STRING - 16))
    cards.append(card(w, H, seed + 6, 'concrete', architrave(rnd, w, y0, y1)))
    cards.append(twice(w, H, seed + 7, 'jamb', pipes(w, y1, xs)))
    dark = 20 - top
    cards.append(card(w, H, seed + 8, 'papel', [op('hatch', region=boxd(-2, -2, w + 2, dark), angle=84, lo=0.45, hi=0.75, passes=2),
                                                op('shadow', points=box(0, dark - 2, w, dark + 60), edge=[[0, dark - 2], [w, dark - 2]], reach=60, hi=0.7)]))
    return cards


def architrave(rnd, w, y0, y1):
    """A lime-concrete beam right through the wall's thickness, top y0 to y1: two fasciae, the upper casting a little shade on the
    lower, the board marks of its formwork, grit and a crack; its shadow cast on the layers under it."""
    h = y1 - y0
    ops = [op('shadow', points=box(0, y1, w, y1 + 12), edge=[[0, y1], [w, y1]], reach=12, hi=0.85),
           op('fill', points=boxd(0, y0, w, y1)), op('form', points=box(0, y0, w, y1), sharp=True, lo=0.06, hi=0.34, passes=2, angle=4)]
    for f in (0.5,):
        y = y0 + h * f
        ops += [op('shadow', points=box(0, y, w, y + 4), edge=[[0, y], [w, y]], reach=4, hi=0.6),
                op('outline', points=[[0, y], [w, y + rnd.uniform(-0.6, 0.6)]], closed=False, width=1.2, weight=0.8)]
    for f in (0.25, 0.75):
        y = y0 + h * f + rnd.uniform(-2, 2)
        ops.append(op('outline', points=[[rnd.uniform(2, 20), y], [rnd.uniform(w - 30, w - 4), y + rnd.uniform(-1, 1)]], closed=False, width=0.6, weight=0.4))
    for _ in range(int(w * h / 90)):
        ops.append(op('dot', at=r1([rnd.uniform(3, w - 3), rnd.uniform(y0 + 3, y1 - 3)]), r=float(rnd.uniform(0.6, 1.4))))
    x = rnd.uniform(w * 0.55, w * 0.7)
    ops += [op('outline', points=[[x, y0], [x - 4, y0 + h * 0.35], [x + 3, y0 + h * 0.6], [x - 2, y1]], closed=False, width=1.0, weight=0.8),
            op('outline', points=[[0, y0], [w, y0]], closed=False, width=2.0), op('outline', points=[[0, y1], [w, y1]], closed=False, width=2.4),
            op('outline', points=[[0.6, y0], [0.6, y1]], closed=False, width=1.4), op('outline', points=[[w - 0.6, y0], [w - 0.6, y1]], closed=False, width=2.2)]
    return ops


def pipes(w, y, xs):
    """His ribbed pipes through the rubble core under the architrave (y), as his arrows on 'band.jpg' go: a long one down from the
    core's street side into the brick, a short one lower down; drawn at twice the size, each with its shade cast on the core."""
    a, b = xs[2], xs[3]
    runs = [([[a + 4, y + 52], [a + 14, y + 140], [b - 14, y + 250], [b + 6, y + 318]], 17, 'fray', 'socket', [0.12, 0.88]),
            ([[a + 2, y + 424], [(a + b) / 2, y + 446], [b + 8, y + 474]], 15, 'socket', 'socket', [0.5])]
    ops = []
    for spine, wd, c0, c1, bands in runs:
        s2 = [[2 * px, 2 * py] for px, py in spine]
        ops.append(op('shadow', points=[[px + 2 * wd * 0.2, py + 2 * wd * 0.9] for px, py in s2] + [[px - 2 * wd * 0.3, py + 2 * wd * 0.1] for px, py in s2[::-1]],
                      edge=[[px, py + wd] for px, py in s2], reach=2 * wd * 0.8, hi=0.8, sharp=False))
        ops.append(op('tube', spine=s2, width=2 * wd, style='groove', ribs=0.3, cap=c0, cap2=c1, bands=bands, hi=0.95))
    return ops


def wall_face(seed, w, top, bottom):
    """The wall's inner face seen running back from the cut (left) to his line (right): old plaster, its strokes along the run, darker
    as it goes into the church, cracks along it."""
    rnd = np.random.default_rng(seed)
    H = bottom - top
    ops = [op('fill', points=boxd(0, 0, w, H))]
    ops.append(op('hatch', region=boxd(-2, -2, w + 2, H + 2), lo=0.15, hi=0.5, spacing=2.6, angle=2.0))
    ops.append(op('shadow', points=box(0, 0, w, H), edge=[[w, 0], [w, H]], reach=w * 0.95, hi=0.9))
    for _ in range(int(H / 90)):
        y, x = rnd.uniform(10, H - 10), rnd.uniform(0, w * 0.6)
        ops.append(op('outline', points=[[x, y], [x + rnd.uniform(40, 120), y + rnd.uniform(-2, 2)]], closed=False, width=0.9, weight=0.6))
    ops.append(op('shadow', points=box(0, 0, 10, H), edge=[[0, 0], [0, H]], reach=10, hi=0.8))
    return [card(w, H, seed, 'jamb', ops)]


def stain(x, y, length, w=7):
    """A damp streak run down from a ledge: a narrow run of strokes, darkest where it leaves the ledge."""
    return op('hatch', region=[[x, y], [x + w, y], [x + w * 0.6, y + length], [x + w * 0.3, y + length]], angle=88, lo=0.35, hi=0.7, spacing=2.0, passes=2)


def bust(seed):
    """A colonial gentleman's bust in the old coral stone, drawn at twice its size (BUST_DRAW) in his ribbed manner, after the gargoyle:
    a periwig whose side rolls are ribbed conduits, the queue tied in a ribbon; the face turned three quarters to the door, eyes blank,
    the nose broken off; a jabot of fluted folds, the coat's lapels and buttons, a mantle over the far shoulder, the chest cut round; a
    turned socle; the pedestal's cornice chipped, its cartouche worn blank but for a ribbed socket; damp streaks down every ledge."""
    W, H = BUST_DRAW
    rnd = np.random.default_rng(seed)
    G_ = dict(style='groove', ribs=0.2, hi=0.9)
    #--- The pedestal: plinth and its torus, the die and its cartouche, the cornice with a corner broken off.
    ops = [op('form', points=box(26, 622, W - 26, H), sharp=True, lo=0.25, hi=0.75),
           op('tube', spine=[[38, 610], [W - 38, 610]], width=22, ribs=0, hi=0.9),
           op('form', points=box(64, 458, W - 64, 600), sharp=True, fine=True, lo=0.12, hi=0.55, angle=70),
           op('hatch', region=boxd(W - 104, 462, W - 66, 598), angle=90, lo=0.35, hi=0.7, spacing=2.2),
           op('shadow', points=box(64, 458, W - 64, 500), edge=[[64, 458], [W - 64, 458]], reach=40, hi=0.85),
           op('shadow', points=box(38, 600, W - 38, 622), edge=[[38, 620], [W - 38, 620]], reach=14, hi=0.6)]
    #--- The cartouche: a scrolled oval frame, its field worn smooth, letters gone to scratches, a ribbed socket where the arms were.
    cx, cy = W / 2, 530
    oval = [[cx + 84 * math.cos(t), cy + 50 * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    ops += [op('form', points=[r1(p) for p in oval], lo=0.05, hi=0.4, fine=True),
            op('tube', spine=[r1(p) for p in oval + oval[:1]], width=9, **G_),
            op('tube', spine=[[cx - 84, cy - 6], [cx - 102, cy - 22], [cx - 96, cy - 38], [cx - 84, cy - 30]], width=[9, 5], **G_),
            op('tube', spine=[[cx + 84, cy + 6], [cx + 102, cy + 22], [cx + 96, cy + 38], [cx + 84, cy + 30]], width=[9, 5], **G_),
            op('port', at=[cx, cy], r=20, ribbed=True)]
    for k in range(5):
        y = cy - 26 + k * 12
        if k != 2:
            x = cx - 64 + rnd.uniform(0, 10)
            ops.append(op('outline', points=[[x, y], [x + rnd.uniform(18, 34), y + rnd.uniform(-1, 1)]], closed=False, width=1.0, weight=0.5))
            x = cx + 30 + rnd.uniform(0, 8)
            ops.append(op('outline', points=[[x, y], [x + rnd.uniform(14, 28), y + rnd.uniform(-1, 1)]], closed=False, width=1.0, weight=0.5))
    corn = [[40, 432], [W - 66, 432], [W - 52, 444], [W - 40, 450], [W - 40, 458], [40, 458]]
    ops += [op('form', points=corn, sharp=True, lo=0.15, hi=0.6, angle=0),
            op('tube', spine=[[46, 424], [W - 46, 424]], width=16, ribs=0, hi=0.9),
            op('form', points=box(54, 400, W - 54, 418), sharp=True, lo=0.1, hi=0.5, angle=0),
            op('scribble', region=[[W - 66, 432], [W - 52, 444], [W - 40, 450], [W - 40, 436], [W - 54, 430]], density=0.7),
            op('shadow', points=box(54, 418, W - 54, 434), edge=[[54, 418], [W - 54, 418]], reach=12, hi=0.7)]
    ops += [stain(x, 458, rnd.uniform(60, 130)) for x in (84, 132, 226, 268, 296)]
    #--- The socle: a torus foot, a hollow neck, a fillet under the bust.
    ops += [op('tube', spine=[[124, 392], [W - 124, 392]], width=20, ribs=0, hi=0.9),
            op('form', points=[[146, 384], [W - 146, 384], [W - 158, 364], [W - 150, 350], [150, 350], [158, 364]], lo=0.08, hi=0.75,
               along=[[W / 2, 350], [W / 2, 384]]),
            op('form', points=box(132, 338, W - 132, 352), sharp=True, lo=0.1, hi=0.55, angle=0),
            op('shadow', points=box(132, 352, W - 132, 372), edge=[[132, 352], [W - 132, 352]], reach=16, hi=0.8),
            op('shadow', points=box(56, 400, W - 56, 412), edge=[[124, 400], [W - 124, 400]], reach=10, hi=0.6)]
    #--- The chest cut round under the coat; the coat, its lapels; the waistcoat between them, buttoned.
    chest_ = [[30, 296], [44, 248], [80, 222], [130, 206], [160, 200], [226, 200], [262, 210], [316, 228], [346, 262], [354, 300], [338, 326],
              [292, 342], [230, 348], [160, 348], [96, 342], [48, 326]]
    ops += [op('form', points=chest_, lo=0.1, hi=0.85, along=[[40, 300], [190, 214], [350, 300]]),
            op('form', points=[[150, 222], [230, 222], [224, 340], [158, 340]], lo=0.2, hi=0.65, fine=True, angle=80),
            op('outline', points=[[150, 214], [122, 262], [138, 300], [158, 344]], closed=False, width=2.0, weight=1),
            op('outline', points=[[232, 214], [252, 262], [238, 300], [224, 344]], closed=False, width=2.0, weight=1),
            op('shadow', points=[[150, 214], [122, 262], [138, 300], [158, 344], [176, 344], [170, 260]], edge=[[150, 214], [122, 262], [138, 300], [158, 344]],
               reach=14, hi=0.7)]
    for y in (262, 288, 314):
        ops.append(op('ball', at=[214, y], r=6))
    #--- The mantle thrown over the far shoulder and down across to the cut, its folds.
    mantle = [[244, 206], [300, 214], [340, 240], [356, 284], [344, 326], [300, 344], [252, 348], [238, 318], [262, 290], [258, 248]]
    ops += [op('form', points=mantle, lo=0.15, hi=0.92, along=[[250, 210], [330, 260], [290, 344]]),
            op('outline', points=[[268, 220], [300, 260], [296, 300], [270, 340]], closed=False, width=1.6, weight=0.9),
            op('outline', points=[[300, 226], [330, 270], [326, 312]], closed=False, width=1.4, weight=0.8),
            op('shadow', points=[[238, 318], [262, 290], [258, 248], [244, 206], [228, 214], [236, 300]], edge=[[244, 206], [258, 248], [262, 290], [238, 318]],
               reach=16, hi=0.8),
            #--- A crack down through the shoulder.
            op('outline', points=[[318, 230], [308, 252], [314, 268], [300, 292], [304, 310]], closed=False, width=1.6, weight=1),
            op('shadow', points=[[30, 296], [48, 326], [96, 342], [160, 348], [230, 348], [292, 342], [338, 326], [354, 300], [354, 352], [30, 352]],
               edge=[[48, 326], [96, 342], [160, 348], [230, 348], [292, 342], [338, 326]], reach=8, hi=0.9)]
    #--- The jabot falling from the throat in fluted folds.
    ops += [op('form', points=[[170, 206], [212, 206], [228, 246], [236, 290], [210, 306], [182, 308], [154, 292], [158, 246]], lo=0.02, hi=0.45,
               along=[[192, 206], [192, 306]])]
    for x0, x1, w in ((178, 162, 9), (194, 186, 12), (210, 214, 10), (222, 232, 8)):
        ops.append(op('tube', spine=[[x0, 212], [(x0 + x1) / 2 + rnd.uniform(-5, 5), 240], [(x0 + x1) / 2 + rnd.uniform(-5, 5), 272], [x1, 300]],
                      width=[w * 0.6, w], style='groove', ribs=0.35, hi=0.55))
    ops.append(op('outline', points=[[154, 292], [166, 300], [174, 296], [184, 308], [196, 302], [208, 308], [220, 298], [236, 290]], closed=False, width=1.6,
                  weight=0.9))
    #--- The neck and the cravat's band round it.
    ops += [op('form', points=[[164, 168], [220, 160], [226, 206], [168, 212]], lo=0.2, hi=0.75),
            op('tube', spine=[[160, 204], [192, 212], [228, 202]], width=16, **G_)]
    #--- The wig: its mass behind the head, falling to the shoulder; the queue down the back in a ribbon; the side rolls ribbed conduits.
    wig = [[120, 72], [132, 36], [170, 14], [222, 12], [264, 32], [290, 70], [298, 118], [306, 168], [300, 214], [272, 226], [244, 214], [232, 168],
           [226, 110], [200, 74], [156, 66]]
    ops += [op('tube', spine=[[288, 160], [300, 196], [296, 232]], width=[22, 16], **G_),
            op('tube', spine=[[300, 150], [316, 184], [314, 222]], width=[20, 14], **G_),
            op('form', points=wig, lo=0.15, hi=0.92, along=[[176, 18], [262, 60], [296, 210]]),
            op('shadow', points=[[232, 168], [244, 214], [272, 226], [300, 214], [306, 236], [262, 244], [226, 214]],
               edge=[[244, 214], [272, 226], [300, 214]], reach=18, hi=0.85)]
    for k, y in enumerate((96, 126, 156, 186)):
        ops.append(op('tube', spine=[[236 + 2 * k, y], [262, y - 6], [292 + 3 * k, y + 2]], width=24, **G_))
    ops.append(op('tube', spine=[[130, 66], [168, 46], [214, 50], [240, 70]], width=[18, 14], **G_))
    #--- The face, three quarters to the door: the brow, the blank eyes, the nose broken off, the mouth, the chin; lit from the upper
    #--- left, the far cheek in shade under the rolls.
    face = [[138, 68], [160, 60], [190, 58], [216, 68], [232, 92], [238, 122], [234, 154], [222, 180], [200, 196], [172, 202], [150, 198], [136, 188],
            [132, 178], [134, 170], [129, 164], [131, 157], [127, 151], [124, 143], [117, 136], [119, 124], [127, 113], [126, 100], [128, 84]]
    ops += [op('form', points=face, lo=0.03, hi=0.45, fine=True, angle=55),
            op('hatch', region=[[214, 72], [230, 92], [237, 122], [233, 154], [221, 180], [200, 195], [192, 176], [204, 150], [210, 120], [206, 92]],
               lo=0.18, hi=0.55, spacing=2.4, angle=100),
            op('shadow', points=[[130, 96], [174, 92], [174, 116], [130, 118]], edge=[[132, 96], [150, 90], [172, 94]], reach=14, hi=0.75),
            op('shadow', points=[[186, 94], [222, 94], [222, 116], [186, 116]], edge=[[188, 94], [206, 90], [220, 96]], reach=14, hi=0.75),
            op('outline', points=[[130, 96], [150, 89], [172, 94]], closed=False, width=2.2, weight=1),
            op('outline', points=[[186, 94], [206, 89], [222, 96]], closed=False, width=2.0, weight=1),
            op('outline', points=[[140, 110], [151, 105], [162, 109]], closed=False, width=1.4, weight=0.9),
            op('outline', points=[[194, 108], [204, 104], [214, 108]], closed=False, width=1.3, weight=0.8),
            op('dot', at=[150, 110], r=2.4), op('dot', at=[203, 109], r=2.2),
            #--- The nose's bridge, its break a rough dark face, the nostril's shade under it.
            op('outline', points=[[172, 96], [160, 114], [140, 126], [122, 130]], closed=False, width=1.6, weight=0.9),
            op('scribble', region=[[114, 128], [126, 124], [134, 134], [128, 142], [118, 140]], density=0.8),
            op('shadow', points=[[124, 140], [150, 136], [150, 150], [128, 150]], edge=[[124, 140], [150, 136]], reach=10, hi=0.75),
            op('outline', points=[[150, 134], [158, 148], [150, 152]], closed=False, width=1.2, weight=0.8),
            op('outline', points=[[128, 158], [142, 155], [158, 160]], closed=False, width=1.8, weight=1),
            op('shadow', points=[[128, 164], [156, 164], [156, 176], [128, 176]], edge=[[130, 165], [154, 165]], reach=10, hi=0.6),
            op('outline', points=[[170, 138], [174, 160], [168, 176]], closed=False, width=1.0, weight=0.6),
            op('shadow', points=[[144, 194], [166, 202], [202, 196], [226, 176], [230, 212], [160, 214]], edge=[[144, 194], [166, 202], [202, 196], [226, 176]],
               reach=16, hi=0.85)]
    #--- Damp down the face and the shoulders; the dirt at the foot.
    ops += [stain(70, 230, 70), stain(318, 236, 60), op('scribble', region=boxd(20, H - 14, W - 20, H), density=0.9)]
    return [card(W, H, seed, 'coral', ops)]


#--- The gargoyle on the forecourt west of the front (Fabio, 2026-11-18, game refs/bugs/statue.jpg): its size, where it stands. Smaller
#--- and in his ribbed manner after his first look (the skull-bird sheet, Document_2026-10-24_232928).
#--- Drawn at twice the size seen and printed at GARGOYLE_SCALE, so the ribs are as fine as his pen's (Mipmaps).
GARGOYLE = (340, 460)
GARGOYLE_SCALE = 0.5
GARGOYLE_X = 9005


def blade(p0, p1, w):
    """A pointed blade from p0 to its tip p1, w across at its widest: the flower sheet's leaf."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    side = [(0.3, 0.45), (0.6, 0.5), (0.85, 0.28)]
    left = [[x0 + dx * t + nx * w * k, y0 + dy * t + ny * w * k] for t, k in side]
    right = [[x0 + dx * t - nx * w * k, y0 + dy * t - ny * w * k] for t, k in reversed(side)]
    return [[x0, y0]] + left + [[x1, y1]] + right


def ring(c, r, n=16):
    """A closed loop of points round c, for a ribbed ring drawn as a tube."""
    return [[c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)] for k in range(n + 1)]


def gargoyle(seed):
    """A gargoyle come down from the eaves onto a pedestal, in his ribbed manner: a horned skull with a ribbed socket for an eye, the jaw
    open on its teeth, the throat a ribbed hose (the gutter it was cut for), a ribbed ring at the nape; the spine a ribbed conduit down the
    hunched back; the wing's arm and fingers ribbed conduits over a dark membrane; the forearm and shin hoses to the claws on the cap; the
    tail a conduit ending in a ring over the die; damp streaks down the old stone. Ribs show only on a hose 28 or more across here."""
    W, H = GARGOYLE
    G_ = dict(style='groove', ribs=0.16, hi=0.95)
    F_ = dict(style='groove', ribs=0.3, hi=0.95)
    ops = [op('form', points=box(40, 424, W - 40, H), sharp=True, lo=0.2, hi=0.7),
           op('form', points=box(52, 408, W - 52, 428), sharp=True, lo=0.15, hi=0.6),
           op('form', points=box(68, 320, W - 68, 412), sharp=True, fine=True, lo=0.1, hi=0.55),
           op('hatch', region=boxd(84, 328, 96, 392), angle=90, lo=0.3, hi=0.6),
           op('hatch', region=boxd(236, 328, 252, 408), angle=90, lo=0.35, hi=0.65),
           op('hatch', region=boxd(160, 328, 168, 370), angle=90, lo=0.25, hi=0.5),
           op('outline', points=[[178, 324], [170, 356], [180, 380], [172, 408]], closed=False, width=1.2, weight=0.9),
           op('form', points=box(52, 296, W - 52, 324), sharp=True, lo=0.15, hi=0.65),
           op('shadow', points=box(68, 324, W - 68, 356), edge=[[68, 324], [W - 68, 324]], reach=28, hi=0.8),
           #--- The wing raised behind: the membrane scalloped between the fingers, dark, its strokes along them.
           op('form', points=[[206, 214], [222, 120], [238, 72], [200, 12], [244, 46], [290, 16], [292, 72], [330, 108], [302, 140], [322, 206], [284, 210], [258, 240]],
              lo=0.35, hi=0.95, along=[[230, 220], [250, 70], [290, 20]]),
           #--- The tail over the die's edge to its ring.
           op('tube', spine=[[262, 288], [298, 294], [314, 330], [304, 362]], width=[30, 22], **G_),
           op('tube', spine=ring((298, 384), 17, 20), width=12, **F_),
           #--- The haunch, round; the shin a hose to the hind claws.
           op('form', points=[[200, 284], [196, 238], [214, 206], [250, 196], [282, 214], [292, 252], [280, 284], [250, 296]], lo=0.12, hi=0.9),
           op('tube', spine=[[266, 262], [252, 284], [236, 298]], width=[30, 26], **G_)]
    for x in (218, 230, 242):
        ops.append(op('outline', points=[[x, 298], [x - 6, 314]], closed=False, width=2.4, weight=1))
    #--- The hunched body, the ribcage showing, the spine a conduit down the back.
    ops.append(op('form', points=[[150, 298], [140, 254], [148, 212], [176, 180], [212, 170], [244, 184], [254, 222], [240, 268], [214, 296]], lo=0.12, hi=0.88))
    for k in range(4):
        ops.append(op('outline', points=[[164 + 2 * k, 214 + 16 * k], [192, 224 + 16 * k], [222 - 4 * k, 214 + 16 * k]], closed=False, width=1.6, weight=0.8))
    ops += [op('tube', spine=[[262, 240], [248, 198], [216, 172], [178, 164]], width=[30, 26], **G_),
            op('shadow', points=box(60, 296, W - 60, 318), edge=[[60, 296], [W - 60, 296]], reach=20, hi=0.85),
            #--- The wing's arm and fingers over the membrane, a socket at the wrist.
            op('tube', spine=[[214, 200], [222, 136], [238, 72]], width=[30, 22], **G_),
            op('tube', spine=[[238, 72], [222, 40], [200, 12]], width=[14, 6], **F_),
            op('tube', spine=[[238, 72], [262, 40], [290, 16]], width=[14, 6], **F_),
            op('tube', spine=[[238, 72], [286, 86], [330, 108]], width=[14, 6], **F_),
            op('tube', spine=[[238, 72], [284, 136], [322, 206]], width=[12, 5], **F_),
            op('port', at=[238, 72], r=10, ribbed=True),
            #--- The shoulder and the forearm, a hose down to the claws over the cap's edge.
            op('form', points=[[148, 196], [176, 184], [198, 206], [192, 238], [166, 250], [144, 232]], lo=0.1, hi=0.88),
            op('tube', spine=[[168, 228], [148, 264], [138, 298]], width=[32, 26], **G_)]
    for x in (120, 132, 144, 156):
        ops.append(op('outline', points=[[x, 298], [x - 4, 318]], closed=False, width=2.6, weight=1))
    #--- The throat a ribbed hose to the head, the ring at the nape; the horns, ribbed, swept back.
    ops += [op('tube', spine=[[180, 200], [170, 166], [150, 144], [126, 136]], width=[44, 36], **G_),
            op('tube', spine=ring((152, 104), 13), width=8, **F_),
            op('tube', spine=[[118, 88], [132, 56], [160, 36], [194, 34]], width=[24, 6], style='rib', ribs=0.3, hi=0.95),
            op('tube', spine=[[98, 82], [102, 50], [122, 26], [150, 14]], width=[22, 6], style='rib', ribs=0.3, hi=0.95),
            #--- The skull: the lower jaw, the open mouth, the teeth; the upper jaw, its nasal slot; the cranium, its socket, brow, cheekbone.
            op('form', points=[[34, 174], [62, 166], [92, 160], [100, 182], [70, 198], [42, 192]], lo=0.15, hi=0.88),
            op('form', points=[[86, 112], [58, 118], [30, 132], [12, 150], [22, 162], [60, 160], [94, 154]], lo=0.08, hi=0.8, along=[[92, 132], [14, 154]]),
            op('scribble', region=[[24, 162], [60, 160], [94, 156], [92, 164], [64, 170], [36, 176]], density=1),
            op('form', points=[[24, 142], [40, 132], [52, 130], [50, 140], [34, 150]], lo=0.85, hi=1.0)]
    for k in range(3):
        ops.append(op('outline', points=[[58 + 9 * k, 118 + 2 * k], [54 + 9 * k, 134], [60 + 9 * k, 150]], closed=False, width=1.6, weight=0.9))
    for x in range(24, 90, 11):
        ops.append(op('form', points=[[x, 159], [x + 4.5, 171 + (12 if x in (24, 57) else 0)], [x + 9, 159]], sharp=True, lo=0.0, hi=0.25))
    for x in range(38, 94, 12):
        ops.append(op('form', points=[[x, 172], [x + 5, 161], [x + 10, 172]], sharp=True, lo=0.0, hi=0.25))
    ops += [op('form', points=[[72, 122], [82, 96], [106, 82], [134, 86], [154, 110], [150, 146], [130, 168], [102, 172], [82, 158]], lo=0.1, hi=0.94),
            op('port', at=[114, 124], r=24, ribbed=True),
            op('outline', points=[[76, 104], [100, 88], [128, 92]], closed=False, width=3.0, weight=1),
            op('outline', points=[[86, 152], [104, 160], [124, 158]], closed=False, width=1.6, weight=0.9),
            op('shadow', points=[[80, 104], [128, 94], [128, 112], [80, 118]], edge=[[80, 104], [126, 94]], reach=12, hi=0.6),
            op('shadow', points=[[84, 158], [136, 166], [136, 186], [84, 180]], edge=[[84, 158], [136, 166]], reach=18, hi=0.8),
            op('scribble', region=boxd(28, H - 14, W - 28, H), density=0.9)]
    return [card(W, H, seed, 'coral', ops)]


#--- The street's clutter seen close in front, coming up out of the bottom of the view where the grass was (Fabio, 2026-11-18).
def cannon_bollard(seed, W=100, H=300):
    """An old cannon set muzzle up at the street's corner as a bollard, a ball rusted into its mouth."""
    ops = [op('tube', spine=[[W / 2, H], [W / 2, 34]], width=[50, 36], ribs=0, bands=[0.12, 0.5, 0.82], hi=0.95),
           op('form', points=[[22, 44], [78, 44], [82, 28], [18, 28]], sharp=True, lo=0.2, hi=0.85),
           op('ball', at=[W / 2, 22], r=15),
           op('shadow', points=box(14, 44, 86, 70), edge=[[14, 44], [86, 44]], reach=24, hi=0.8),
           op('hatch', region=boxd(56, 80, 64, 200), angle=90, lo=0.3, hi=0.6)]
    return card(W, H, seed, 'jamb', ops)


def hitching_post(seed, W=90, H=280):
    """A stone hitching post, its top rounded and worn, an iron ring hung off a staple."""
    ops = [op('form', points=[[18, H], [20, 40], [30, 16], [46, 8], [62, 16], [72, 40], [74, H]], lo=0.1, hi=0.7, along=[[46, 10], [46, H]]),
           op('form', points=box(14, 62, 78, 76), sharp=True, lo=0.2, hi=0.7),
           op('shadow', points=box(18, 76, 74, 100), edge=[[18, 76], [74, 76]], reach=20, hi=0.75),
           op('dot', at=[46, 92], r=4),
           op('outline', points=[[46, 94], [30, 108], [28, 130], [42, 144], [58, 140], [64, 118], [56, 100]], closed=True, width=2.6, weight=1),
           op('hatch', region=boxd(56, 110, 64, 230), angle=90, lo=0.3, hi=0.6)]
    return card(W, H, seed, 'coral', ops)


def crates(seed, W=320, H=280):
    """Crates stacked against a barrel, waiting for the quay: planks, battens, a stencil worn off."""
    ops = [op('form', points=[[14, H], [10, 140], [18, 104], [80, 98], [100, 104], [104, 140], [102, H]], lo=0.1, hi=0.75, along=[[56, 100], [56, H]]),
           op('outline', points=[[12, 120], [56, 126], [104, 120]], closed=False, width=2.4, weight=1),
           op('outline', points=[[10, 220], [56, 228], [102, 220]], closed=False, width=2.4, weight=1),
           op('rivets', path=[[16, 122], [100, 122]], spacing=14, r=1.6),
           op('form', points=box(110, 150, 300, H), sharp=True, lo=0.12, hi=0.6),
           op('courses', points=box(110, 150, 300, H), course=26, block=400, angle=0, weight=0.5, joints=False),
           op('outline', points=[[116, 156], [294, H - 6]], closed=False, width=2.2, weight=1),
           op('form', points=[[140, 60], [270, 52], [276, 150], [146, 152]], sharp=True, lo=0.1, hi=0.55),
           op('courses', points=[[140, 60], [270, 52], [276, 150], [146, 152]], course=24, block=400, angle=-3, weight=0.5, joints=False),
           op('outline', points=[[146, 66], [270, 146]], closed=False, width=2.0, weight=1),
           op('shadow', points=box(110, 150, 300, 176), edge=[[110, 150], [300, 150]], reach=24, hi=0.8),
           op('shadow', points=box(102, 104, 124, H), edge=[[102, 104], [102, H]], reach=20, hi=0.7)]
    return card(W, H, seed, 'brown', ops)


def railing(seed, W=460, H=260):
    """A length of wrought-iron railing on its stone kerb, spear-headed bars between two rails, one bar bent out: the kerb, the iron
    stacked over it on its own dark card."""
    kerb = [op('form', points=box(0, 200, W, H), sharp=True, lo=0.15, hi=0.6),
            op('form', points=box(0, 192, W, 204), sharp=True, lo=0.2, hi=0.7),
            op('scribble', region=boxd(0, H - 10, W, H), density=0.8)]
    iron = [op('tube', spine=[[0, 64], [W, 64]], width=7, ribs=0, hi=0.95),
            op('tube', spine=[[0, 176], [W, 176]], width=7, ribs=0, hi=0.95)]
    for k, x in enumerate(range(18, W, 36)):
        top = [x + 18, 40] if k == 7 else [x, 34]
        iron.append(op('tube', spine=[[x, 194], [x, 120], top], width=6, ribs=0, hi=0.95))
        iron.append(op('form', points=[[top[0] - 7, top[1] + 4], [top[0], top[1] - 14], [top[0] + 7, top[1] + 4]], sharp=True, lo=0.4, hi=0.95))
    for x in range(36, W - 18, 72):
        iron.append(op('outline', points=[[x - 14, 172], [x - 16, 156], [x - 4, 150], [x, 160], [x + 4, 150], [x + 16, 156], [x + 14, 172]], closed=False, width=2.4, weight=1))
    return [card(W, H, seed, 'coral', kerb), card(W, H, seed + 1, 'jamb', iron)]


def slab(seed, h, w=WALL_T):
    """A length of a wall's thickness, the solid he cannot pass: rubble stone in lime, dark."""
    return card(w, h, seed, 'gris', [op('form', points=box(0, 0, w, h), sharp=True, lo=0.5, hi=0.92), op('courses', points=box(0, 0, w, h), course=11, block=26, weight=0.6)])


def choir(seed):
    """The choir loft over the way in, seen from under it: the balustrade along its front, the beam it stands on and the joists' ends,
    three posts down to the floor, braced."""
    rnd = np.random.default_rng(seed)
    W, H = CHOIR
    ops = [op('form', points=box(0, 0, W, 8), sharp=True, lo=0.2, hi=0.6)]
    for x in range(14, W - 6, 26):
        ops.append(op('tube', spine=[[x, 8], [x, 76]], width=[11, 8], style='groove', ribs=0.5, bands=[0.2, 0.75], hi=0.7))
    ops += [op('form', points=box(-4, 74, W + 4, 86), sharp=True, lo=0.15, hi=0.6),
            op('form', points=box(0, 86, W, 124), sharp=True, fine=True, lo=0.25, hi=0.75, angle=0),
            op('shadow', points=box(0, 124, W, 160), edge=[[0, 124], [W, 124]], reach=30, hi=0.9)]
    for x in range(20, W, 64):
        ops.append(op('form', points=box(x, 124, x + 18, 142), sharp=True, lo=0.5, hi=0.95))
    for k, x in enumerate((90, 420, 750)):
        ops.append(pole(rnd, [x, 124], [x + rnd.uniform(-4, 4), H], 24, bend=2.0, style='groove', ribs=0.25, hi=0.75))
        ops.append(pole(rnd, [x + 8, 200], [x + 80, 130], 9, bend=1.0))
        ops.append(op('scribble', region=[[x - 16, H - 10], [x + 16, H - 10], [x + 20, H], [x - 20, H]], density=0.9))
    #--- One baluster gone, another hanging by its peg.
    ops.append(op('fill', points=box(300, 10, 318, 72), clear=True))
    ops.append(op('tube', spine=[[352, 40], [372, 98]], width=[9, 7], style='groove', ribs=0.5, hi=0.7))
    return card(W, H, seed, 'brown', ops)


#--- The webs: old silk, fine and seen through, greyed with dust (Fabio, 2026-11-18: less cartoony). Threads a fraction of a pixel to
#--- a pixel wide that wander a little, never a ruled spiral; dust caught where they cross in grey films; the cards printed Sheer, so
#--- the dark shows through them.
WEB_SHEER = 0.72


def strand(a, b, w=0.55):
    """One thread of a web: a thin ribbon of silk from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    n = np.array([-t[1], t[0]]) / max(1e-6, np.hypot(*t)) * w
    return op('fill', points=[r1(a + n), r1(b + n), r1(b - n), r1(a - n)])


def thread(rnd, a, b, sag=0.0, w=0.55, n=None, wander=1.2):
    """A thread hung from a to b: sagging by sag in its middle, wandering a little off its line, as silk lies."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = n or max(2, int(np.hypot(*(b - a)) / 40))
    d = b - a
    nrm = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d))
    pts = [a + d * t + np.array([0, sag * 4 * t * (1 - t)]) + nrm * (rnd.uniform(-wander, wander) if 0 < t < 1 else 0) for t in np.linspace(0, 1, n + 1)]
    return [strand(p, q, w * rnd.uniform(0.7, 1.15)) for p, q in zip(pts, pts[1:])]



def film(rnd, c, rx, ry, tone=(0.4, 0.75)):
    """A grey film of dust caught in the silk round c: paper, its tone in fine strokes, no contour."""
    pts = [r1([c[0] + rx * math.cos(a) * rnd.uniform(0.55, 1.1), c[1] + ry * math.sin(a) * rnd.uniform(0.55, 1.1)]) for a in np.linspace(0, 2 * math.pi, 11, endpoint=False)]
    return [op('fill', points=pts), op('hatch', region=pts, lo=tone[0], hi=tone[1], spacing=2.2, angle=float(rnd.uniform(40, 140)), length=[8, 22])]


def lint(rnd, at, r=2.0):
    """A speck of dust or a husk caught on a thread."""
    return op('dot', at=r1([at[0] + rnd.uniform(-1, 1), at[1] + rnd.uniform(-1, 1)]), r=float(r * rnd.uniform(0.6, 1.2)))


def tangle(rnd, anchors, n, w=0.5, sag=(0, 10)):
    """A cobweb's tangle: threads between anchors at random, crossing, the shorter ones many."""
    ops = []
    anchors = [np.asarray(p, float) for p in anchors]
    for _ in range(n):
        i, j = rnd.choice(len(anchors), 2, replace=False)
        a, b = anchors[i], anchors[j]
        if np.hypot(*(b - a)) > rnd.uniform(120, 420):
            continue
        ops += thread(rnd, a, b, rnd.uniform(*sag), w)
    return ops


def corner_web(seed, w, h):
    """A cobweb in a corner: a dense tangle where the beam meets the wall, thinning out, a dusty sheet in the angle, threads hanging."""
    rnd = np.random.default_rng(seed)
    ops = []
    #--- The anchors: along the top and down the wall, crowded toward the corner; loose points out in the air where threads meet.
    anchors = [[w * rnd.uniform(0, 1) ** 1.6, rnd.uniform(0, 5)] for _ in range(14)] + [[rnd.uniform(0, 5), h * rnd.uniform(0, 1) ** 1.6] for _ in range(14)]
    anchors += [[w * rnd.uniform(0.05, 0.6) * rnd.uniform(0.3, 1), h * rnd.uniform(0.05, 0.6) * rnd.uniform(0.3, 1)] for _ in range(26)]
    for k in range(2):
        ops += film(rnd, (w * rnd.uniform(0.06, 0.16), h * rnd.uniform(0.06, 0.16)), w * rnd.uniform(0.05, 0.1), h * rnd.uniform(0.04, 0.08), (0.1, 0.32))
    ops += tangle(rnd, anchors, 160, 0.45)
    #--- The sheet's edge, sagging from top to wall, torn in places, threads hanging from it.
    for t in np.linspace(0.3, 0.9, 4):
        a, b = [w * t * rnd.uniform(0.8, 1.1), 2], [2, h * t * rnd.uniform(0.8, 1.1)]
        if rnd.random() < 0.75:
            ops += thread(rnd, a, b, rnd.uniform(10, 30) * t, 0.6)
    for _ in range(7):
        a = anchors[int(rnd.integers(0, len(anchors)))]
        ops += thread(rnd, a, [a[0] + rnd.uniform(-8, 8), a[1] + rnd.uniform(30, 110)], 0, 0.45)
    for _ in range(40):
        a = anchors[int(rnd.integers(0, len(anchors)))]
        ops.append(lint(rnd, a, 1.4))
    return card(w, h, seed, 'silk', ops, Sheer=WEB_SHEER)


def beam_web(seed, w, h):
    """A cobweb hung under a beam out in the nave: anchored along the top only, a tangle thickest under the middle, thinning down to
    loose threads; no wall beside it, so nothing of it is cut by the card's sides or foot."""
    rnd = np.random.default_rng(seed)
    ops = []
    m = 26
    tops = [[w / 2 + (w / 2 - m) * rnd.uniform(-1, 1) ** 3, rnd.uniform(0, 4)] for _ in range(16)]
    hang = [[w / 2 + (w / 2 - m) * rnd.uniform(-0.85, 0.85) * rnd.uniform(0.3, 1), h * 0.62 * rnd.uniform(0.1, 1) ** 1.3] for _ in range(26)]
    for k in range(2):
        ops += film(rnd, (w / 2 + rnd.uniform(-30, 30), h * rnd.uniform(0.08, 0.2)), w * rnd.uniform(0.06, 0.1), h * rnd.uniform(0.04, 0.07), (0.1, 0.32))
    ops += tangle(rnd, tops + hang, 150, 0.45)
    #--- The sheet's sagging edges from the beam out to either side, and threads hanging off it, none to the card's foot.
    for t in np.linspace(0.35, 0.9, 4):
        for side in (-1, 1):
            if rnd.random() < 0.75:
                ops += thread(rnd, [w / 2 + side * (w / 2 - m) * t, 2], [w / 2 + side * (w / 2 - m) * t * 0.35, h * 0.55 * t], rnd.uniform(10, 26) * t, 0.6)
    for _ in range(8):
        a = hang[int(rnd.integers(0, len(hang)))]
        ops += thread(rnd, a, [a[0] + rnd.uniform(-8, 8), min(h - m, a[1] + rnd.uniform(30, 100))], 0, 0.45)
    for _ in range(40):
        a = (tops + hang)[int(rnd.integers(0, len(tops) + len(hang)))]
        ops.append(lint(rnd, a, 1.4))
    return card(w, h, seed, 'silk', ops, Sheer=WEB_SHEER)


def veil(seed, w=360, h=540):
    """A torn cobweb hanging from above like a rag: threads gathered into strands and drooping loops, dust in films, lint, frayed at the foot."""
    rnd = np.random.default_rng(seed)
    ops = []
    tops = sorted(rnd.uniform(4, w - 4, 11))
    feet = []
    for x in tops:
        foot = [x + rnd.uniform(-40, 40), h * rnd.uniform(0.35, 0.98)]
        feet.append(foot)
        ops += thread(rnd, [x, 2], foot, 0, 0.5, wander=2.0)
        #--- Each strand frays at its foot into a few short threads.
        for _ in range(int(rnd.integers(1, 4))):
            ops += thread(rnd, foot, [foot[0] + rnd.uniform(-14, 14), foot[1] + rnd.uniform(10, 40)], 0, 0.35)
    for k in range(14):
        i = int(rnd.integers(0, len(tops) - 1))
        ya, yb = rnd.uniform(0.05, 0.8) * h, rnd.uniform(0.05, 0.8) * h
        ya, yb = min(ya, feet[i][1]), min(yb, feet[i + 1][1])
        ops += thread(rnd, [tops[i] + (feet[i][0] - tops[i]) * ya / h, ya], [tops[i + 1] + (feet[i + 1][0] - tops[i + 1]) * yb / h, yb], rnd.uniform(6, 30), 0.4)
    for _ in range(4):
        i = int(rnd.integers(0, len(tops)))
        ops += film(rnd, ((tops[i] + feet[i][0]) / 2, rnd.uniform(0.1, 0.45) * h), rnd.uniform(10, 26), rnd.uniform(18, 50), (0.4, 0.75))
    for _ in range(30):
        i = int(rnd.integers(0, len(tops)))
        t = rnd.uniform(0.1, 1.0)
        ops.append(lint(rnd, [tops[i] + (feet[i][0] - tops[i]) * t, feet[i][1] * t], 1.6))
    return card(w, h, seed, 'silk', ops, Sheer=0.6)


def rag(seed, w, h, side=0.0, strands=11, loops=14, least=0.35):
    """A torn web as veil() is, but every one its own: its strands crowded and longest toward one side (side -1 west, 1 east, 0 even),
    how many, how many loops between them, the shortest strand a share of the card."""
    rnd = np.random.default_rng(seed)
    ops = []
    tops = np.sort(rnd.uniform(0, 1, strands))
    tops = tops if side == 0 else tops ** (1 + 1.4 * abs(side)) if side < 0 else 1 - (1 - tops) ** (1 + 1.4 * side)
    tops = sorted(20 + (w - 40) * t for t in tops)
    feet = []
    for x in tops:
        u = x / w
        near = 1.0 if side == 0 else 1 - abs(side) * (u if side < 0 else 1 - u)
        foot = [min(w - 26, max(26, x + rnd.uniform(-34, 34) + side * 26)), h * max(0.14, rnd.uniform(least, 0.9) * near)]
        feet.append(foot)
        ops += thread(rnd, [x, 2], foot, 0, 0.5, wander=2.0)
        for _ in range(int(rnd.integers(1, 4))):
            ops += thread(rnd, foot, [min(w - 14, max(14, foot[0] + rnd.uniform(-12, 12))), min(h - 14, foot[1] + rnd.uniform(10, 36))], 0, 0.35)
    at = lambda i, y: [tops[i] + (feet[i][0] - tops[i]) * y / feet[i][1], y]
    for _ in range(loops):
        i = int(rnd.integers(0, len(tops) - 1))
        j = min(len(tops) - 1, i + int(rnd.integers(1, 3)))
        ops += thread(rnd, at(i, feet[i][1] * rnd.uniform(0.05, 0.95)), at(j, feet[j][1] * rnd.uniform(0.05, 0.95)), rnd.uniform(6, 34), 0.4)
    for _ in range(4):
        i = int(rnd.integers(0, len(tops)))
        ops += film(rnd, at(i, feet[i][1] * rnd.uniform(0.1, 0.5)), rnd.uniform(8, 20), rnd.uniform(14, 40), (0.4, 0.75))
    for _ in range(26):
        i = int(rnd.integers(0, len(tops)))
        ops.append(lint(rnd, at(i, feet[i][1] * rnd.uniform(0.1, 1.0)), 1.6))
    return card(w, h, seed, 'silk', ops, Sheer=0.6)


def orb_web(seed, w, h, hub, torn):
    """An orb web slung from the beam: a hub off its middle, spokes of every length out to the beam and to anchor lines, a spiral laid
    unevenly and torn away over the arc `torn` (degrees), where the loose ends hang."""
    rnd = np.random.default_rng(seed)
    hx, hy = hub
    ops, spokes = [], []
    for a in np.cumsum(rnd.uniform(0.75, 1.3, 17)) * 360 / 17.4:
        t = math.radians(a)
        d = np.array([math.cos(t), math.sin(t)])
        most = min([(hy - 2) / -d[1]] if d[1] < -0.05 else [1e9]) if d[1] < -0.05 else (h - 24 - hy) / d[1] if d[1] > 0.05 else 1e9
        most = min(most, (w - 24 - hx) / d[0] if d[0] > 0.05 else (hx - 24) / -d[0] if d[0] < -0.05 else 1e9)
        reach = most if d[1] < -0.05 else most * rnd.uniform(0.62, 0.95)
        gone = torn[0] <= a % 360 <= torn[1]
        spokes.append((a, d, reach * (rnd.uniform(0.3, 0.5) if gone else 1), gone))
        ops += thread(rnd, hub, np.add(hub, d * spokes[-1][2]), 0, 0.55 if not gone else 0.4, wander=1.6)
        if gone:
            end = np.add(hub, d * spokes[-1][2])
            ops += thread(rnd, end, [end[0] + rnd.uniform(-10, 10), min(h - 14, end[1] + rnd.uniform(40, 110))], 0, 0.4)
    #--- The frame between the spokes' ends, and the spiral: turns wider apart outward, sagging, some threads missing.
    for (a, d, m, g), (b, e, n, k) in zip(spokes, spokes[1:] + spokes[:1]):
        if g or k:
            continue
        ops += thread(rnd, np.add(hub, d * m), np.add(hub, e * n), rnd.uniform(3, 12), 0.5)
        r = rnd.uniform(9, 13)
        while r < min(m, n) * 0.93:
            if rnd.random() < 0.88:
                ops += thread(rnd, np.add(hub, d * r), np.add(hub, e * r * rnd.uniform(0.97, 1.04)), r * 0.035, 0.36, n=2, wander=0.4)
            r += rnd.uniform(6.5, 11) + r * 0.03
    ops += film(rnd, hub, 9, 7, (0.1, 0.35))
    for _ in range(24):
        a, d, m, g = spokes[int(rnd.integers(0, len(spokes)))]
        ops.append(lint(rnd, np.add(hub, d * m * rnd.uniform(0.1, 0.9)), 1.4))
    return card(w, h, seed, 'silk', ops, Sheer=WEB_SHEER)


def slung_web(seed, w, h, low):
    """A cobweb slung from the beam to one side: a dusty hammock from high on the west to `low` down on the east, its tangle in the sag,
    long threads trailing off the low end."""
    rnd = np.random.default_rng(seed)
    ops = []
    edge = lambda u: np.array([22 + (w - 60) * u, 3 + low * u ** 1.3 + 46 * math.sin(math.pi * u)])
    for k in range(5):
        ops += thread(rnd, edge(0.02 * k) * [1, 0.2], edge(1 - 0.05 * k), 18 + 16 * k, 0.55)
    tops = [[rnd.uniform(20, w - 30), rnd.uniform(0, 4)] for _ in range(20)]
    sag = [edge(rnd.uniform(0.12, 1.0)) + rnd.uniform(-14, 26, 2) * [1, 1] for _ in range(26)]
    sag = [[min(w - 26, max(20, p[0])), min(h * 0.72, max(6, p[1]))] for p in sag]
    ops += tangle(rnd, tops[:8] + sag, 120, 0.42)
    for p in tops:
        ops += thread(rnd, p, sag[int(rnd.integers(0, len(sag)))], rnd.uniform(0, 8), 0.4)
    for _ in range(3):
        ops += film(rnd, edge(rnd.uniform(0.35, 0.8)) + [0, 10], rnd.uniform(16, 30), rnd.uniform(6, 11), (0.12, 0.4))
    for _ in range(9):
        p = edge(rnd.uniform(0.55, 1.0))
        ops += thread(rnd, p, [min(w - 14, p[0] + rnd.uniform(-14, 8)), min(h - 14, p[1] + rnd.uniform(40, 150))], 0, 0.42)
    for _ in range(36):
        ops.append(lint(rnd, sag[int(rnd.integers(0, len(sag)))], 1.4))
    return card(w, h, seed, 'silk', ops, Sheer=WEB_SHEER)


def cocoon(rnd, top, length, width):
    """A thing wrapped in silk hanging on its thread: a lumpy bundle, grey with dust, the silk wound round it in loose turns."""
    x, y = top
    pts = []
    for t in np.linspace(0, 2 * math.pi, 16, endpoint=False):
        bulge = 0.75 + 0.35 * math.sin(3 * t + rnd.uniform(0, 1)) * rnd.uniform(0.5, 1)
        pts.append(r1([x + math.sin(t) * width / 2 * bulge, y + length / 2 - math.cos(t) * length / 2 * rnd.uniform(0.92, 1.05)]))
    ops = [op('form', points=pts, along=[[x, y], [x, y + length]], lo=0.4, hi=0.8, width=0.7, passes=3)]
    for k in range(6):
        yy = y + length * rnd.uniform(0.1, 0.9)
        ops += thread(rnd, [x - width / 2 - 2, yy], [x + width / 2 + 2, yy + rnd.uniform(-10, 10)], 3, 0.4, n=3)
    return ops


def great_web(seed):
    """The great web filling the crossing's east arch from the floor to the vault: an old orb web, its spokes uneven, its spiral laid
    by a spider that never ruled a line, whole high up and torn below, dust in it, things wrapped and hung in it; the anchor lines down
    the east wall that he climbs, a rope of many threads."""
    rnd = np.random.default_rng(seed)
    W_, H_ = WEB
    hx, hy = HUB[0] - WEB_AT[0], HUB[1] - WEB_AT[1]
    R, cy = W_ / 2 - 8, 330

    def reach(a):
        d = np.array([math.cos(a), math.sin(a)])
        for t in np.arange(4, 2000, 2.0):
            x, y = hx + d[0] * t, hy + d[1] * t
            if x < 6 or x > W_ - 6 or y > H_ - 6 or (y < cy and math.hypot(x - W_ / 2, y - cy) > R):
                return t
        return 2000

    ops = []
    #--- The frame thread round the arch, doubled in places.
    arc = [[W_ / 2 + math.cos(t) * R, cy + math.sin(t) * R] for t in np.linspace(math.pi, 2 * math.pi, 18)]
    for p, q in zip(arc, arc[1:]):
        ops += thread(rnd, p, q, 2, 0.7)
    n = 23
    spokes = []
    a = rnd.uniform(0, 0.3)
    for k in range(n):
        a += 2 * math.pi / n * rnd.uniform(0.7, 1.3)
        full = reach(a)
        low = math.sin(a)
        length = full if low < 0.3 else full * rnd.uniform(0.3, 0.75) if rnd.random() < 0.7 else full
        spokes.append((a, length))
        end = [hx + math.cos(a) * length, hy + math.sin(a) * length]
        ops += thread(rnd, [hx, hy], end, rnd.uniform(-3, 3), 0.6, wander=0.8)
        if length < full:
            ops += thread(rnd, end, [end[0] + rnd.uniform(-20, 20), end[1] + rnd.uniform(40, 120)], 0, 0.4, wander=2.0)
    spokes.sort()
    #--- The spiral, turn by turn: the spacing wanders, a turn skips a sector or two, the lower turns mostly gone.
    r = 26.0
    while r < 760:
        pts = [(a, r * rnd.uniform(0.93, 1.07) if r * 1.02 < length else None) for a, length in spokes]
        for (a, p), (b, q) in zip(pts, pts[1:] + pts[:1]):
            if p is None or q is None:
                continue
            lowness = max(math.sin(a), math.sin(b))
            if rnd.random() < 0.1 + 0.45 * max(0.0, lowness):
                continue
            pa = [hx + math.cos(a) * p, hy + math.sin(a) * p]
            pb = [hx + math.cos(b) * q, hy + math.sin(b) * q]
            ops += thread(rnd, pa, pb, rnd.uniform(0.5, 3) + r * 0.008, 0.34, n=2, wander=0.9)
            if rnd.random() < 0.04:
                ops.append(lint(rnd, pa, 1.8))
        r *= rnd.uniform(1.06, 1.14)
    #--- The hub: a dense pad of silk, grey.
    ops += film(rnd, (hx, hy), 16, 14, (0.45, 0.8))
    #--- Dust gathered low, where the web is torn: films and lint on the broken threads.
    for _ in range(2):
        ops += film(rnd, (rnd.uniform(0.15, 0.85) * W_, rnd.uniform(0.55, 0.85) * H_), rnd.uniform(10, 22), rnd.uniform(6, 12), (0.3, 0.55))
    for x in (W_ * 0.1, W_ * 0.45):
        ops += thread(rnd, [x + rnd.uniform(-20, 20), H_ * 0.62], [x + rnd.uniform(-40, 40), H_ - 4], 0, 0.5, wander=3.0)
    #--- The climb: anchor lines down the east wall to the floor, each a rope of threads twisting about each other, bound across.
    cx0, cx1 = CLIMB[0] - WEB_AT[0], CLIMB[1] - WEB_AT[0]
    sill = SILL - WEB_AT[1]
    tops = [cx0 + 10, cx0 + 40, cx1 - 30, cx1 - 6]
    feet = [cx0 - 40, cx1 - 10, cx0 + 20, cx1 + 2]
    lines = []
    for a, b in zip(tops, feet):
        p, q = [a, sill - 60 + rnd.uniform(-20, 20)], [b, H_ - 4]
        lines.append((p, q))
        for _ in range(5):
            ops += thread(rnd, [p[0] + rnd.uniform(-4, 4), p[1]], [q[0] + rnd.uniform(-6, 6), q[1]], 0, 0.8, n=12, wander=3.0)
    for _ in range(18):
        y = rnd.uniform(sill - 30, H_ - 30)
        (p0, q0), (p1, q1) = [lines[i] for i in rnd.choice(len(lines), 2, replace=False)]
        t0, t1 = (y - p0[1]) / (q0[1] - p0[1]), (y + rnd.choice([-1, 1]) * rnd.uniform(60, 140) - p1[1]) / (q1[1] - p1[1])
        t0, t1 = min(max(t0, 0), 1), min(max(t1, 0), 1)
        a = [p0[0] + (q0[0] - p0[0]) * t0, p0[1] + (q0[1] - p0[1]) * t0]
        b = [p1[0] + (q1[0] - p1[0]) * t1, p1[1] + (q1[1] - p1[1]) * t1]
        ops += thread(rnd, a, b, rnd.uniform(2, 14), 0.5, n=4)
    for p, q in lines:
        for _ in range(1):
            t = rnd.uniform(0.1, 0.9)
            ops += film(rnd, (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), rnd.uniform(6, 12), rnd.uniform(14, 30), (0.4, 0.7))
    #--- Wrapped things hung in it.
    for x, y, l, w in ((hx - 160, hy + 240, 70, 26), (hx + 120, hy + 300, 54, 22), (hx + 40, hy + 120, 40, 18), (hx - 300, hy + 420, 90, 34),
                       (hx + 230, hy + 160, 60, 24)):
        ops += thread(rnd, [x, y - 30], [x, y], 0, 0.45)
        ops += cocoon(rnd, (x, y), l, w)
    return card(W_, H_, seed, 'silk', ops, Sheer=0.66)


def twice(W_, H_, seed, paper, ops, **kw):
    """A card drawn at twice the size it is printed at, so its strokes are as fine as the gargoyle's (Fabio, 2026-11-18: the inside
    drawn with the same care); the picture and every solid laid by it keep their size."""
    return card(2 * W_, 2 * H_, seed, paper, ops, Print=[W_, H_], **kw)


def strip(p0, p1, a, b):
    """The band between offsets a and b off the line p0-p1, toward its lower side: a plank's face, a beam's side."""
    (x0, y0), (x1, y1) = p0, p1
    n = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / n, (x1 - x0) / n
    return [r1([x0 + nx * a, y0 + ny * a]), r1([x1 + nx * a, y1 + ny * a]), r1([x1 + nx * b, y1 + ny * b]), r1([x0 + nx * b, y0 + ny * b])]


def chunk(rnd, cx, cy, r, flat=0.75, lo=0.1, hi=0.8):
    """A broken stone or a lump of plaster: an angular shape, a facet edge across it, its shadow cast down and right."""
    a = np.sort(rnd.uniform(0, 2 * math.pi, 6))
    pts = [r1([cx + math.cos(t) * r * rnd.uniform(0.7, 1.1), cy + math.sin(t) * r * flat * rnd.uniform(0.7, 1.1)]) for t in a]
    low = sorted(pts, key=lambda p: -p[1])[:3]
    low.sort()
    k = int(rnd.integers(0, 6))
    return [op('shadow', points=[low[0], low[-1], [low[-1][0] + r * 0.5, low[-1][1] + r * 0.4], [low[0][0] + r * 0.3, low[0][1] + r * 0.45]],
               edge=[low[0], low[-1]], reach=r * 0.45, hi=0.85),
            op('form', points=pts, sharp=True, lo=lo, hi=hi, angle=float(rnd.uniform(40, 80))),
            op('outline', points=[pts[k], r1([cx + rnd.uniform(-r, r) * 0.3, cy + rnd.uniform(-r, r) * 0.2]), pts[(k + 3) % 6]], closed=False, width=1.2,
               weight=0.7)]


def shard(rnd, x, y, length, w, angle):
    """A piece of a barrel tile: a short grooved pipe broken at both ends."""
    a = math.radians(angle)
    return op('tube', spine=[[x, y], r1([x + math.cos(a) * length / 2, y + math.sin(a) * length / 2 + rnd.uniform(-2, 2)]),
                             r1([x + math.cos(a) * length, y + math.sin(a) * length])], width=w, style='groove', ribs=0.3, hi=0.75)


def column(seed, h=1160):
    """A Tuscan column of the nave, close in front, drawn at twice its size: the abacus and the echinus rounded under it, the neck and
    its astragal, the shaft swelling and shaded round, its lime flaked off to the brick in places and cracked, a riveted iron collar
    clamped round a split, damp risen up its foot; the torus and the plinth."""
    rnd = np.random.default_rng(seed)
    W, H = 300, 2 * h
    ax = W / 2
    ops = [op('form', points=box(6, 0, W - 6, 96), sharp=True, fine=True, lo=0.12, hi=0.6, angle=0),
           op('tube', spine=[[24, 124], [W - 24, 124]], width=56, ribs=0, hi=0.9),
           op('shadow', points=box(24, 96, W - 24, 120), edge=[[24, 96], [W - 24, 96]], reach=18, hi=0.85),
           op('form', points=box(52, 152, W - 52, 200), sharp=True, lo=0.08, hi=0.7, along=[[ax, 150], [ax, 200]]),
           op('tube', spine=[[48, 210], [W - 48, 210]], width=18, ribs=0, hi=0.9),
           op('shadow', points=box(52, 152, W - 52, 174), edge=[[52, 152], [W - 52, 152]], reach=18, hi=0.9)]
    top, foot = 222, H - 118
    sh = [[52, top]] + [[52 - 8 * math.sin(math.pi * t) - 6 * t, top + t * (foot - top)] for t in np.linspace(0.1, 1, 9)] + \
         [[W - 52 + 8 * math.sin(math.pi * t) + 6 * t, top + t * (foot - top)] for t in np.linspace(1, 0.1, 9)] + [[W - 52, top]]
    ops += [op('form', points=[r1(p) for p in sh], along=[[ax, top], [ax, foot]], lo=0.06, hi=0.8, fine=True, sharp=True),
            op('shadow', points=box(46, top, W - 46, top + 40), edge=[[46, top], [W - 46, top]], reach=30, hi=0.8)]
    #--- The lime come off to the brick, a crack down the shaft, the iron collar over the split.
    for cy in (rnd.uniform(500, 800), rnd.uniform(1500, 1800)):
        ops += brick_patch(rnd, ax + rnd.uniform(-40, 20), cy, rnd.uniform(70, 110), rnd.uniform(110, 200))
    crack = [[ax + 30, 900]]
    for _ in range(9):
        crack.append(r1([crack[-1][0] + rnd.uniform(-16, 16), crack[-1][1] + rnd.uniform(40, 70)]))
    ops.append(op('outline', points=crack, closed=False, width=2.0, weight=1))
    ops += [op('tube', spine=[[38, 1220], [W - 38, 1220]], width=40, ribs=0, bands=[0.02, 0.98], hi=0.95),
            op('rivets', path=[[60, 1220], [W - 60, 1220]], spacing=34, r=3.2),
            op('shadow', points=box(44, 1240, W - 44, 1270), edge=[[44, 1240], [W - 44, 1240]], reach=24, hi=0.8)]
    damp = [[40, foot]] + [[x, foot - 260 + 40 * math.sin(x / 23.0) + rnd.uniform(-20, 20)] for x in np.linspace(40, W - 40, 9)] + [[W - 40, foot]]
    ops.append(op('hatch', region=[r1(p) for p in damp], lo=0.15, hi=0.45, angle=80, spacing=3.0, passes=2))
    ops += [stain(x, top + 10, rnd.uniform(160, 420), 10) for x in (78, 118, 196)]
    ops += [op('tube', spine=[[20, H - 92], [W - 20, H - 92]], width=48, ribs=0, hi=0.9),
            op('form', points=box(10, H - 66, W - 10, H), sharp=True, lo=0.2, hi=0.75, angle=10),
            op('shadow', points=box(10, H - 66, W - 10, H - 44), edge=[[10, H - 66], [W - 10, H - 66]], reach=20, hi=0.8)]
    return twice(W // 2, h, seed, 'coral', ops)


def heap(seed):
    """The fallen ceiling across the nave, drawn at twice its size: a length of the coffered wooden ceiling come down on its edge, its
    coffers the sheer west face, each sunk in two steps with a rosette whose heart is a ribbed socket, one broken through to the laths;
    the rubble of the vault heaped down east to the floor, stones and plaster with bits of moulding, tile shards and laths; the beam that
    held it lying down the heap, squared, strapped in iron, its end split. Its outline is the solid's (HEAP_*)."""
    rnd = np.random.default_rng(seed)
    W, H = HEAP[0] * 2, HEAP[1] * 2
    top, flat = 40, (HEAP_FLAT - HEAP_AT[0]) * 2
    x0, x1 = 40, 440
    #--- The panel: boards behind, its edge's thickness on the right, the coffers.
    panel = [op('form', points=box(x0, top, x1, H), sharp=True, fine=True, lo=0.25, hi=0.65, angle=90),
             op('form', points=[[x1, top + 4], [x1 + 28, top + 18], [x1 + 28, H], [x1, H]], sharp=True, lo=0.55, hi=0.95, angle=90)]
    for row, y in enumerate(range(top + 36, H - 120, 146)):
        for col, x in enumerate((x0 + 22, x0 + 206)):
            s = 168
            broken = (row, col) == (2, 1)
            panel += [op('form', points=box(x, y, x + s, y + 126), sharp=True, lo=0.2, hi=0.55, width=2.0),
                      op('form', points=box(x + 16, y + 14, x + s - 16, y + 112), sharp=True, lo=0.35, hi=0.75),
                      op('form', points=box(x + 32, y + 28, x + s - 32, y + 98), sharp=True, lo=0.5, hi=0.9),
                      op('shadow', points=[[x + 16, y + 14], [x + s - 16, y + 14], [x + s - 16, y + 40], [x + 40, y + 40], [x + 40, y + 112], [x + 16, y + 112]],
                         edge=[[x + 16, y + 112], [x + 16, y + 14], [x + s - 16, y + 14]], reach=22, hi=0.9)]
            cx, cy = x + s / 2, y + 63
            if broken:
                hole = [[cx - 40, cy - 30], [cx + 10, cy - 38], [cx + 44, cy - 6], [cx + 30, cy + 32], [cx - 20, cy + 36], [cx - 46, cy + 4]]
                panel += [op('scribble', region=hole, density=1.0)]
                for k in range(4):
                    panel.append(pole(rnd, [cx - 44, cy - 26 + k * 18], [cx + 40, cy - 22 + k * 18], 6, bend=1.5, hi=0.6))
                continue
            for k in range(8):
                t = k * math.pi / 4 + 0.2
                panel.append(op('form', points=blade([cx + 12 * math.cos(t), cy + 12 * math.sin(t)], [cx + 32 * math.cos(t), cy + 30 * math.sin(t)], 14),
                                lo=0.05, hi=0.5))
            panel.append(op('port', at=[cx, cy], r=13, ribbed=True))
    #--- Its moulded top edge, broken off ragged at the right.
    panel += [op('tube', spine=[[x0 - 12, top - 4], [x1 - 40, top - 2], [x1 + 4, top + 6]], width=30, style='groove', ribs=0.3, hi=0.8, cap2='fray'),
              op('shadow', points=box(x0, top + 10, x1, top + 44), edge=[[x0, top + 10], [x1, top + 12]], reach=30, hi=0.85)]
    #--- The heap down east: its mass, then what lies on it.
    slope = [[x1 + 20, top + 10], [flat, top + 16], [W - 20, H - 36], [W, H], [x1 + 20, H]]
    surf = lambda x: top + 16 if x < flat else top + 16 + (x - flat) / (W - 20 - flat) * (H - 52 - top - 16)
    heap_ = [op('form', points=slope, sharp=True, lo=0.3, hi=0.8, angle=-35, passes=3),
             op('scribble', region=[[x1 + 20, H - 140], [x1 + 400, H - 120], [x1 + 30, H - 20]], density=0.6)]
    #--- Under the beam and its shadow (about 110 down its slope) and on to the floor.
    for _ in range(110):
        x = rnd.uniform(x1 + 50, W - 60)
        y = surf(x) + rnd.uniform(90, 520)
        if y > H - 26:
            continue
        r = rnd.uniform(14, 40)
        if rnd.random() < 0.18:
            #--- A lump of the ceiling's plaster with its moulding still on it.
            heap_ += chunk(rnd, x, y, r * 1.3, lo=0.02, hi=0.45)
            heap_.append(op('tube', spine=[[x - r, y - r * 0.2], [x + r * 0.9, y - r * 0.3]], width=r * 0.35, ribs=0.5, hi=0.7))
        else:
            heap_ += chunk(rnd, x, y, r)
    heap_.append(op('scribble', region=[[x1 + 20, H - 18], [W, H - 18], [W, H], [x1 + 20, H]], density=0.9))
    wood = []
    for _ in range(26):
        x = rnd.uniform(x1 + 60, W - 80)
        y = surf(x) + rnd.uniform(14, 90)
        if y < H - 30:
            wood.append(shard(rnd, x, y, rnd.uniform(34, 60), rnd.uniform(14, 22), rnd.uniform(-30, 50)))
    for _ in range(5):
        x = rnd.uniform(x1 + 120, W - 200)
        y = surf(x) + rnd.uniform(10, 50)
        wood.append(pole(rnd, [x, y], [x + rnd.uniform(90, 160), y + rnd.uniform(-60, 20)], 7, bend=2.0, hi=0.7, cap2='fray'))
    #--- The beam: its lit top face, its side in shade, iron straps riveted round it, the end split.
    b0, b1 = (x1 - 30, top + 50), (W - 70, H - 66)
    wood += [op('shadow', points=strip(b0, b1, 60, 100), edge=strip(b0, b1, 60, 60)[:2], reach=34, hi=0.9),
             op('form', points=strip(b0, b1, 26, 62), sharp=True, lo=0.4, hi=0.9, along=[list(b0), list(b1)]),
             op('form', points=strip(b0, b1, 0, 26), sharp=True, lo=0.08, hi=0.45, along=[list(b0), list(b1)])]
    for t in (0.22, 0.6):
        p = [b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t]
        q = [p[0] + (b1[0] - b0[0]) * 0.035, p[1] + (b1[1] - b0[1]) * 0.035]
        wood += [op('form', points=strip(p, q, -2, 64), sharp=True, lo=0.6, hi=0.95),
                 op('rivets', path=[r1([(p[0] + q[0]) / 2 + 6, (p[1] + q[1]) / 2 + 8]), r1([(p[0] + q[0]) / 2 - 20, (p[1] + q[1]) / 2 + 52])], spacing=20, r=3.0)]
    end = strip(b1, [b1[0] + 30, b1[1] + 22], -4, 64)
    wood += [op('form', points=end, sharp=True, lo=0.2, hi=0.6),
             op('outline', points=[[b1[0] + 8, b1[1] + 14], [b1[0] + 18, b1[1] + 30], [b1[0] + 10, b1[1] + 46]], closed=False, width=1.6, weight=1)]
    return [twice(HEAP[0], HEAP[1], seed, 'brown', panel), twice(HEAP[0], HEAP[1], seed + 1, 'coral', heap_), twice(HEAP[0], HEAP[1], seed + 2, 'brown', wood)]


def chest(seed):
    """An old iron-bound chest of the sacristy, pushable, drawn at twice its size: its lid barrelled, planked lengthwise, two straps over
    it riveted and turned at the corners, a lock plate with a ribbed socket for a keyhole, the hasp hanging; the grain, the wear."""
    W, H = CHEST[0] * 2, CHEST[1] * 2
    lid = [[4, 60], [10, 34], [40, 18], [W / 2, 12], [W - 40, 18], [W - 10, 34], [W - 4, 60]]
    ops = [op('form', points=lid, lo=0.05, hi=0.5, along=[[6, 46], [W - 6, 46]]),
           op('outline', points=[[8, 44], [W / 2, 26], [W - 8, 44]], closed=False, width=1.4, weight=0.7),
           op('form', points=box(4, 60, W - 4, H - 6), sharp=True, fine=True, lo=0.12, hi=0.6, angle=0),
           op('courses', points=box(4, 66, W - 4, H - 10), course=34, block=600, weight=0.55, joints=False),
           op('hatch', region=boxd(W - 40, 64, W - 6, H - 8), angle=90, lo=0.35, hi=0.7),
           op('shadow', points=box(4, 60, W - 4, 84), edge=[[4, 60], [W - 4, 60]], reach=20, hi=0.85),
           op('form', points=box(0, 58, W, 70), sharp=True, lo=0.3, hi=0.8)]
    for x in (34, W - 54):
        ops += [op('form', points=[[x, 16], [x + 20, 14], [x + 20, H - 6], [x, H - 6]], sharp=True, lo=0.55, hi=0.95),
                op('rivets', path=[[x + 10, 26], [x + 10, H - 16]], spacing=20, r=2.6)]
    for x0, sx in ((4, 1), (W - 4, -1)):
        ops.append(op('form', points=[[x0, H - 6], [x0, H - 46], [x0 + sx * 12, H - 46], [x0 + sx * 12, H - 18], [x0 + sx * 40, H - 18], [x0 + sx * 40, H - 6]],
                      sharp=True, lo=0.55, hi=0.95))
    ops += [op('form', points=box(W / 2 - 26, 70, W / 2 + 26, 130), sharp=True, lo=0.45, hi=0.85),
            op('rivets', path=[[W / 2 - 18, 78], [W / 2 + 18, 78]], spacing=36, r=2.6),
            op('rivets', path=[[W / 2 - 18, 122], [W / 2 + 18, 122]], spacing=36, r=2.6),
            op('port', at=[W / 2, 100], r=13, ribbed=True),
            op('tube', spine=[[W / 2, 30], [W / 2 + 3, 56], [W / 2, 74]], width=10, ribs=0, hi=0.9, cap2='ball'),
            op('scribble', region=[[0, H - 14], [W, H - 14], [W, H], [0, H]], density=0.9)]
    return twice(CHEST[0], CHEST[1], seed, 'brown', ops)


def baluster(x, y0, y1, w):
    """A turned stone baluster from y0 to y1, w at its belly: a vase shaded round."""
    h = y1 - y0
    prof = [(0.0, 0.42), (0.08, 0.42), (0.12, 0.28), (0.3, 0.38), (0.55, 0.5), (0.75, 0.38), (0.86, 0.24), (0.9, 0.42), (1.0, 0.42)]
    pts = [[x - w * k, y0 + h * t] for t, k in prof] + [[x + w * k, y0 + h * t] for t, k in reversed(prof)]
    return op('form', points=[r1(p) for p in pts], lo=0.05, hi=0.85, along=[[x, y0], [x, y1]])


def tribune(seed):
    """The pier's masonry base under the old tribune, drawn at twice its size: its top the floor he stands on, the stub of its stone
    balustrade behind, turned balusters, two gone and one broken; the cornice moulded under the floor; the pier in coursed blocks, each
    its own stone, stained down from the cornice; the plinth at its foot."""
    rnd = np.random.default_rng(seed)
    W, H = TRIBUNE_SIZE[0] * 2, TRIBUNE_SIZE[1] * 2
    t = 220
    ops = []
    for k, x in enumerate(range(24, W - 10, 56)):
        if k in (3, 6):
            continue
        if k == 5:
            ops += [baluster(x, t - 140, t, 22), op('scribble', region=[[x - 22, t - 140], [x + 22, t - 140], [x + 14, t - 96], [x - 18, t - 104]], density=1.0)]
        else:
            ops.append(baluster(x, t - 140, t, 22))
    ops += [op('form', points=[[0, t - 160], [W - 120, t - 160], [W - 100, t - 150], [W - 124, t - 140], [0, t - 140]], sharp=True, lo=0.1, hi=0.6, angle=0),
            op('shadow', points=box(0, t - 140, W - 120, t - 116), edge=[[0, t - 140], [W - 120, t - 140]], reach=20, hi=0.85),
            op('form', points=box(-4, t, W + 4, t + 18), sharp=True, lo=0.08, hi=0.5, angle=0),
            op('tube', spine=[[-4, t + 30], [W + 4, t + 30]], width=24, ribs=0, hi=0.9),
            op('form', points=box(4, t + 42, W - 4, H), sharp=True, lo=0.2, hi=0.55, angle=70)]
    y, row = t + 42, 0
    while y < H - 60:
        ch = rnd.uniform(52, 64)
        x = -rnd.uniform(0, 60) if row % 2 else 4
        while x < W - 4:
            bw = rnd.uniform(90, 130)
            a, b = max(4, x), min(W - 4, x + bw)
            ops.append(op('form', points=box(a + 2, y + 2, b - 2, min(y + ch, H - 60) - 2), sharp=True, lo=rnd.uniform(0.1, 0.25), hi=rnd.uniform(0.45, 0.7),
                          angle=float(rnd.uniform(50, 75)), width=1.4))
            x += bw
        y += ch
        row += 1
    ops += [op('hatch', region=boxd(W - 60, t + 42, W - 4, H - 60), angle=90, lo=0.35, hi=0.7),
            op('shadow', points=box(4, t + 42, W - 4, t + 90), edge=[[4, t + 42], [W - 4, t + 42]], reach=40, hi=0.85)]
    ops += [stain(x, t + 42, rnd.uniform(120, 300), 10) for x in (60, 170, 300, 400)]
    ops += [op('tube', spine=[[-4, H - 52], [W + 4, H - 52]], width=22, ribs=0, hi=0.9),
            op('form', points=box(-4, H - 40, W + 4, H), sharp=True, lo=0.25, hi=0.75),
            op('scribble', region=[[0, H - 16], [W, H - 16], [W, H], [0, H]], density=0.8)]
    return twice(TRIBUNE_SIZE[0], TRIBUNE_SIZE[1], seed, 'coral', ops)


def chandelier(seed):
    """The iron chandelier, hung on its chain: a ring at the top, a stem of knops, six arms curling out to a hoop of candle cups, the
    candles burned down to stubs; webbing caught in its arms. A car on the chain over the sheave."""
    rnd = np.random.default_rng(seed)
    W, H = CHANDELIER
    cx = W / 2
    ops = [op('form', points=[r1([cx + 9 * math.cos(t), 12 + 9 * math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], lo=0.4, hi=0.9, width=1.4),
           op('tube', spine=[[cx, 20], [cx, H - 40]], width=10, style='groove', ribs=0.3, bands=[0.2, 0.45, 0.7], hi=0.7),
           op('ball', at=[cx, H - 34], r=13)]
    hoop = H - 70
    for k in range(6):
        a = k / 5
        tip = [12 + a * (W - 24), hoop + 10 * math.sin(math.pi * a)]
        ops.append(op('tube', spine=[[cx, 70 + 6 * abs(a - 0.5)], [cx + (tip[0] - cx) * 0.5, 54], r1(tip)], width=6, style='groove', ribs=0.4, hi=0.8))
        ops += [op('form', points=box(tip[0] - 9, tip[1] - 8, tip[0] + 9, tip[1] + 4), sharp=True, lo=0.3, hi=0.8),
                op('form', points=box(tip[0] - 4, tip[1] - 8 - rnd.uniform(6, 22), tip[0] + 4, tip[1] - 8), sharp=True, lo=0.02, hi=0.2)]
    ops.append(op('tube', spine=[[10, hoop + 6], [cx, hoop + 22], [W - 10, hoop + 6]], width=7, style='groove', ribs=0.4, hi=0.8))
    for k in range(5):
        x = rnd.uniform(20, W - 20)
        ops.append(op('outline', points=[[x, hoop + 10], [x + rnd.uniform(-10, 10), hoop + rnd.uniform(40, 80)]], closed=False, width=0.6, weight=0.3))
    return card(W, H, seed, 'gris', ops, Weight='heavy')


def sheave(seed):
    """The sheave in the vault the chandelier's chain runs over: a ribbed iron wheel in its strap, bolted under a tie-beam."""
    W, H = SHEAVE
    return card(W, H, seed, 'gris', [op('form', points=box(0, 0, W, 34), sharp=True, fine=True, lo=0.2, hi=0.7, angle=0),
                                     op('form', points=box(W / 2 - 26, 34, W / 2 + 26, 58), sharp=True, lo=0.3, hi=0.8),
                                     op('rivets', path=[[W / 2 - 20, 46], [W / 2 + 20, 46]], spacing=10, r=1.6),
                                     op('port', at=[W / 2, 80], r=34, ribbed=True)], Weight='heavy')


def bell(seed):
    """The church's bell fallen from the espadaña, lying on its side on the nave floor, drawn at twice its size: bronze gone green,
    shaded round along its axis, the raised rings at the shoulder and over the sound bow, the worn band of its inscription; the canons
    on its crown ribbed loops, the broken stub of the headstock still bolted to them; the mouth dark, the clapper in it; cracked up from
    the lip."""
    rnd = np.random.default_rng(seed)
    W, H = 360, 260
    c = 126
    top = [[56, 96], [66, 76], [98, 64], [150, 60], [206, 50], [250, 34], [282, 16], [306, 8]]
    up = lambda x: float(np.interp(x, [p[0] for p in top], [p[1] for p in top]))
    body = top + [[318, 30], [324, c], [318, 2 * c - 30]] + [[x, 2 * c - y] for x, y in reversed(top)]
    yoke = [op('form', points=box(2, 62, 40, 190), sharp=True, lo=0.25, hi=0.75, angle=90),
            op('form', points=box(40, 70, 52, 182), sharp=True, lo=0.55, hi=0.95),
            op('form', points=box(12, 62, 26, 190), sharp=True, lo=0.6, hi=0.95),
            op('rivets', path=[[19, 74], [19, 180]], spacing=22, r=2.6),
            op('tube', spine=[[2, 60], [10, 52], [30, 54]], width=8, ribs=0, cap2='fray'),
            op('scribble', region=[[0, 200], [60, 200], [60, 212], [0, 212]], density=0.8)]
    ops = [op('tube', spine=ring((44, 98), 16, 14), width=10, style='groove', ribs=0.3, hi=0.85),
           op('tube', spine=ring((44, 154), 16, 14), width=10, style='groove', ribs=0.3, hi=0.85),
           op('form', points=body, along=[[52, c], [324, c]], lo=0.1, hi=0.9, width=2.0),
           op('form', points=box(48, 92, 62, 160), sharp=True, lo=0.3, hi=0.8)]
    for x, w in ((96, 8), (112, 6), (238, 8), (282, 10)):
        y = up(x) + 2
        ops.append(op('tube', spine=[[x, y], [x + 8, c], [x, 2 * c - y]], width=w, style='groove', ribs=0.4, hi=0.8))
    for k in range(9):
        x = 128 + k * 11
        ops.append(op('outline', points=[[x, up(x) + 26 + rnd.uniform(0, 8)], [x + rnd.uniform(-2, 2), up(x) + 38]], closed=False, width=1.2, weight=0.6))
    mouth = [[316 + 22 * math.cos(t), c + 114 * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    ops += [op('form', points=[r1(p) for p in mouth], lo=0.85, hi=1.0, passes=4),
            op('outline', points=[r1([316 + 18 * math.cos(t), c + 108 * math.sin(t)]) for t in np.linspace(-1.9, 1.2, 10)], closed=False, width=1.4,
               weight=0.4),
            op('ball', at=[322, c + 54], r=17),
            #--- Green running down from the rings, the crack up from the lip.
            op('hatch', region=[[150, 70], [170, 66], [168, 120], [154, 126]], lo=0.3, hi=0.6, angle=80),
            op('hatch', region=[[240, 50], [256, 44], [256, 110], [244, 116]], lo=0.3, hi=0.6, angle=80),
            op('outline', points=[[306, 236], [292, 214], [298, 196], [278, 178], [272, 160], [258, 150]], closed=False, width=2.2, weight=1),
            op('shadow', points=[[306, 236], [292, 214], [298, 196], [278, 178], [272, 160], [266, 168], [286, 196], [282, 216]],
               edge=[[306, 236], [292, 214], [298, 196], [278, 178]], reach=8, hi=0.8),
            op('scribble', region=[[50, 2 * c - 6], [330, 2 * c - 4], [330, H], [50, H]], density=0.9)]
    return [twice(W // 2, H // 2, seed, 'brown', yoke), twice(W // 2, H // 2, seed + 1, 'olive', ops)]


def plank(p0, p1, face, edge, lo=0.1, hi=0.55):
    """A bench's plank from p0 to p1 along its top edge: the lit top face seen a little from above, the front edge in shade, the grain."""
    ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    return [op('form', points=strip(p0, p1, 0, face), sharp=True, fine=True, lo=lo, hi=hi * 0.7, angle=ang),
            op('form', points=strip(p0, p1, face, face + edge), sharp=True, lo=lo + 0.25, hi=min(1.0, hi + 0.3), angle=ang),
            op('shadow', points=strip(p0, p1, face + edge, face + edge + 26), edge=strip(p0, p1, face + edge, face + edge)[:2], reach=22, hi=0.85)]


def leg(x, y0, y1, w=16, lean=0.0, cap=None):
    """A bench's turned leg: a pipe with turned rings."""
    return op('tube', spine=[[x, y0], [x + lean / 2, (y0 + y1) / 2], [x + lean, y1]], width=w, ribs=0, bands=[0.18, 0.5, 0.82], hi=0.9,
              **({'cap2': cap} if cap else {}))


def pews(seed):
    """Benches piled where they were dragged and left, drawn at twice their size: one on the floor, one across it tilted, one upside
    down on top with a leg snapped, a back broken off leaning on the pile; turned legs, planks shaded and grained, shadows cast down."""
    rnd = np.random.default_rng(seed)
    W, H = 880, 360
    ops = []
    #--- The back broken off, behind the pile: two rails, slats between.
    a0, a1 = [520, 70], [870, 14]
    for k in range(6):
        t = 0.08 + k * 0.17
        p = [a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t]
        ops.append(op('form', points=strip(p, [p[0] + 26, p[1] - 4], 10, 90), sharp=True, lo=0.2, hi=0.7, angle=80))
    ops += plank(a0, a1, 8, 14) + plank([a0[0], a0[1] + 88], [a1[0], a1[1] + 88], 8, 14)
    #--- The bottom bench on the floor.
    ops += [leg(x, 292, H - 6) for x in (70, 420, 780)]
    ops += [op('tube', spine=[[70, 324], [780, 324]], width=10, ribs=0, hi=0.85)]
    ops += plank([30, 250], [820, 254], 14, 26)
    #--- The second across it, tilted.
    ops += [leg(160, 200, 252, lean=-8), leg(690, 186, 254, lean=10)]
    ops += plank([100, 166], [760, 146], 14, 24)
    #--- The third upside down on top, a leg snapped and frayed.
    ops += [leg(260, 104, 26), leg(640, 92, 12), leg(450, 98, 60, cap='fray')]
    ops += [op('tube', spine=[[260, 52], [640, 42]], width=9, ribs=0, hi=0.85)]
    ops += plank([210, 100], [700, 88], 6, 22, lo=0.25, hi=0.8)
    for _ in range(5):
        x = rnd.uniform(60, 760)
        ops.append(op('outline', points=[[x, 254 + rnd.uniform(4, 10)], [x + rnd.uniform(30, 70), 254 + rnd.uniform(4, 12)]], closed=False, width=1.0, weight=0.6))
    ops.append(op('scribble', region=[[20, H - 16], [W - 40, H - 16], [W - 40, H], [20, H]], density=0.9))
    return twice(W // 2, H // 2, seed, 'brown', ops)


def rubble(seed, W=280, H=80):
    """A spill of the vault's fallen stones, plaster and tiles on the floor, drawn at twice its size: a low mound of grit, broken stones
    each with its facet and its shadow, a lump of plaster with its moulding, tile shards, dust at its edges."""
    rnd = np.random.default_rng(seed)
    W2, H2 = W * 2, H * 2
    mound = [[0, H2], [50, H2 - 40], [140, H2 - 72], [W2 * 0.5, H2 - 92], [W2 - 140, H2 - 68], [W2 - 50, H2 - 34], [W2, H2]]
    stone = [op('form', points=mound, lo=0.3, hi=0.75, angle=-20)]
    for _ in range(18):
        x = rnd.uniform(50, W2 - 50)
        y = H2 - rnd.uniform(14, 70) * (1 - abs(x - W2 / 2) / W2)
        stone += chunk(rnd, x, y, rnd.uniform(10, 24))
    stone += chunk(rnd, W2 * 0.42, H2 - 64, 30, lo=0.02, hi=0.45)
    stone += [op('tube', spine=[[W2 * 0.42 - 26, H2 - 70], [W2 * 0.42 + 24, H2 - 74]], width=12, ribs=0.5, hi=0.7),
              op('scribble', region=[[10, H2 - 10], [W2 - 10, H2 - 10], [W2, H2], [0, H2]], density=0.9)]
    for _ in range(26):
        stone.append(op('dot', at=[rnd.uniform(10, W2 - 10), H2 - rnd.uniform(4, 22)], r=rnd.uniform(1.2, 2.4)))
    tiles = [shard(rnd, rnd.uniform(60, W2 - 120), H2 - rnd.uniform(30, 70), rnd.uniform(36, 56), rnd.uniform(14, 20), rnd.uniform(-25, 25)) for _ in range(7)]
    return [twice(W, H, seed, 'coral', stone), twice(W, H, seed + 1, 'brown', tiles)]


def east_wall(seed, h):
    return slab(seed, h)


#--- The nave's second length (2026-11-18): past the fallen ceiling the roof has come down too, its timbers and tiles jammed from the
#--- floor to the broken vault, a great tie-beam wedged across under them a crawl's height off the floor.
#--- Under it on hands and knees (the crouch, PATRIA 3.4b) is the only way on; past it the nave under the broken roof.
#--- The solid is the column JAM_X..JAM_X + JAM_W from the vault down to the beam's underside, and the beam ends flush with it, so he
#--- is stopped where its end meets his head (Fabio, 2026-11-18); the picture runs OVER past it each side (rafters high up and leaning
#--- down, low rubble either side of the hole), all of it passable.
JAM_X, JAM_W, JAM_TOP, JAM_OVER = 14300, 360, -760, 330
#--- The beam's underside over the floor: low enough that standing he is stopped, high enough that crouched (69 tall) he passes.
JAM_LID = 95
JAM_H = GROUND - JAM_LID - JAM_TOP
JAM = (JAM_W + 2 * JAM_OVER, JAM_H + JAM_LID + 12)


def _ragged(rnd, x, y0, y1, j, step=40):
    return [[x + rnd.uniform(-j, j), y] for y in np.arange(y0, y1, step)]


def fallen_roof(seed):
    """The jam: the dark of the broken vault in a ragged mass, sheets of barrel tiles still on their battens, rafters fallen every way
    and jutting out of it, two leaning down to the floor; lumps of the vault caught in it; the tie-beam across its foot."""
    rnd = np.random.default_rng(seed)
    W_, H_ = JAM
    o, w, lid = JAM_OVER, JAM_W, JAM_H
    #--- The dark mass, its sides ragged, wider high up where the vault broke.
    left = _ragged(rnd, o - 20, 0, lid - 40, 34)
    right = _ragged(rnd, o + w + 20, 0, lid - 40, 34)
    mass = [[o - 120, -4], [o + w + 120, -4]] + right + [[o + w + 10, lid - 40], [o - 10, lid - 40]] + left[::-1]
    mass = [r1(p) for p in mass]
    ops = [op('fill', points=mass), op('hatch', region=mass, lo=0.72, hi=1.0, passes=4, spacing=2.2), op('scribble', region=mass, density=0.5)]
    #--- Sheets of tiles come down still nailed to their battens, tipped every way.
    for _ in range(8):
        cx, cy = rnd.uniform(o + 10, o + w - 10), rnd.uniform(60, lid - 170)
        a = rnd.uniform(-0.9, 0.9)
        sw, sh = rnd.uniform(90, 170), rnd.uniform(60, 110)
        c, s = math.cos(a), math.sin(a)
        pts = [r1([cx + c * x - s * y, cy + s * x + c * y]) for x, y in ((-sw / 2, -sh / 2), (sw / 2, -sh / 2), (sw / 2, sh / 2), (-sw / 2, sh / 2))]
        ops.append(op('tiles', points=pts, width=12, angle=round(90 + math.degrees(a), 1), hi=0.85))
    #--- Lumps of the vault's rubble and plaster caught in it.
    for _ in range(30):
        ops.append(op('pebble', at=[float(rnd.uniform(o, o + w)), float(rnd.uniform(20, lid - 70))], r=float(rnd.uniform(8, 22)), flat=0.6))
    #--- Rafters, grooved, broken at their ends, lying every way across it and jutting out past its sides, never down past its sides
    #--- to his head, where nothing stops him.
    def clear(e):
        return o - 10 <= e[0] <= o + w + 10 or e[1] < lid - 200
    for k in range(18):
        for _ in range(40):
            a = rnd.uniform(0.15, math.pi - 0.15)
            L = rnd.uniform(240, 560)
            cx, cy = rnd.uniform(o - 30, o + w + 30), rnd.uniform(0, lid - 140)
            p = [cx - math.cos(a) * L / 2, cy - math.sin(a) * L / 2]
            q = [cx + math.cos(a) * L / 2, cy + math.sin(a) * L / 2]
            if clear(p) and clear(q):
                break
        ops.append(op('tube', spine=[r1(p), r1([(p[0] + q[0]) / 2 + rnd.uniform(-6, 6), (p[1] + q[1]) / 2]), r1(q)], width=float(rnd.uniform(16, 30)), style='groove',
                      ribs=0.3, cap='fray', cap2='fray', hi=0.85))
    #--- Two rafters leaning down out of it to the floor, clear of the way under the beam.
    floor = lid + JAM_LID
    for x0, x1, y1 in ((o - 210, o + 40, lid - 330), (o + w + 200, o + w - 30, lid - 280)):
        ops.append(op('tube', spine=[[x0, floor - 2], r1([(x0 + x1) / 2, (floor + y1) / 2 - 8]), [x1, y1]], width=26.0, style='groove', ribs=0.3, cap='fray', hi=0.85))
    #--- Webs grown over it.
    for _ in range(3):
        x, y = rnd.uniform(o, o + w - 140), rnd.uniform(lid - 520, lid - 170)
        ops += tangle(rnd, [[x + rnd.uniform(0, 140), y + rnd.uniform(0, 140)] for _ in range(12)], 40, 0.45)
    #--- The tie-beam across its foot, the jam's width and no more, its ends flush with the solid: square, adzed, a strap of iron at its
    #--- middle, its ends sawn.
    b0, b1 = o - 4, o + w + 4
    ops += [op('form', points=[[b0, lid - 52], [b1, lid - 48], [b1 + 4, lid], [b0 - 2, lid + 2]], sharp=True, fine=True, lo=0.2, hi=0.7, angle=0),
            op('form', points=box(o + w / 2 - 12, lid - 54, o + w / 2 + 12, lid + 1), sharp=True, lo=0.55, hi=0.95),
            op('rivets', path=[[o + w / 2, lid - 46], [o + w / 2, lid - 6]], spacing=12, r=1.6),
            op('form', points=[[b0 - 6, lid - 50], [b0 + 6, lid - 52], [b0 + 2, lid + 2], [b0 - 8, lid]], lo=0.4, hi=0.8)]
    for _ in range(6):
        x = rnd.uniform(b0 + 20, b1 - 60)
        ops.append(op('outline', points=[[x, lid - 46], [x + rnd.uniform(30, 70), lid - 44 + rnd.uniform(-3, 3)]], closed=False, width=0.8, weight=0.6))
    #--- Threads hanging from the beam's underside, short: nothing in his way.
    for _ in range(6):
        x = rnd.uniform(o + 10, o + w - 10)
        ops += thread(rnd, [x, lid], [x + rnd.uniform(-4, 4), lid + rnd.uniform(10, 26)], 0, 0.45)
    return card(W_, H_, seed, 'brown', ops)


def jam_rubble(seed):
    """The rubble spilt either side of the hole, low, its ends running out into the floor well inside the card, the way under the
    beam clear: broken stone, tiles, chips, dust."""
    rnd = np.random.default_rng(seed)
    W_, H_ = JAM
    o, w, lid = JAM_OVER, JAM_W, JAM_H
    floor = lid + JAM_LID
    ops = []
    for c, s in ((o - 150, 1), (o + w + 150, -1)):
        #--- Highest toward the hole, its tails long and thin; bedded a little into the floor.
        top = floor - 52
        crest = sorted([c + 15 * s, c + 55 * s])
        heap = [[c - 165, floor + 4], [c - 125, floor - 6], [c - 80, floor - 24], [crest[0], top + 4 * s], [crest[1], top - 4 * s],
                [c + 80, floor - 24], [c + 125, floor - 6], [c + 165, floor + 4]]
        ops.append(op('form', points=[r1([x + rnd.uniform(-5, 5), y + rnd.uniform(-3, 3) * (y < floor)]) for x, y in heap], lo=0.25, hi=0.7, angle=-30))
        ops.append(op('scribble', region=[[c - 175, floor - 2], [c + 175, floor - 2], [c + 175, floor + 6], [c - 175, floor + 6]], density=0.6))
        for _ in range(14):
            x = rnd.uniform(c - 110, c + 110)
            y = rnd.uniform(max(top + 10, floor - 44 + abs(x - c) * 0.3), floor - 4)
            if rnd.random() < 0.45:
                ops.append(op('tube', spine=[[x, y], [x + rnd.uniform(14, 30), y + rnd.uniform(-6, 6)]], width=9, style='groove', ribs=0.5, hi=0.7))
            else:
                ops.append(op('pebble', at=[x, y], r=rnd.uniform(5, 13), flat=0.7))
    #--- The floor under the beam: dust and a few chips, low.
    ops.append(op('scribble', region=[[o - 20, floor - 6], [o + w + 20, floor - 6], [o + w + 20, floor + 2], [o - 20, floor + 2]], density=0.5))
    for _ in range(8):
        ops.append(op('pebble', at=[float(rnd.uniform(o, o + w)), float(rnd.uniform(floor - 8, floor - 2))], r=float(rnd.uniform(2, 5)), flat=0.6))
    return card(W_, H_, seed, 'gris', ops)


#--- Out -------------------------------------------------------------------------------------------------------------------------------

def azotea(seed):
    """The sacristy against the church's east end, its flat roof level with the tower door's sill: whitewashed, the roof's edge a
    moulding, a barred window, a stone spout out of the parapet line."""
    rnd = np.random.default_rng(seed)
    W, H = AZOTEA[1] - AZOTEA[0], GROUND + 20 - SILL
    ops = [op('form', points=box(0, 0, W, 16), sharp=True, lo=0.08, hi=0.45),
           op('wall', points=box(0, 16, W, H), lo=0.04, hi=0.32),
           op('shadow', points=box(0, 16, W, 60), edge=[[0, 16], [W, 16]], reach=34, hi=0.8),
           op('opening', at=[W * 0.55, 90], size=[70, 110], depth=10, bars=3),
           op('tube', spine=[[W - 70, 8], [W - 8, 18]], width=12, style='groove', ribs=0.4, cap2='socket', hi=0.7),
           #--- Its east corner drawn, the face beyond it in shade (Fabio, 2026-12-11: it showed cut off over the lean-to).
           op('shadow', points=box(W - 46, 16, W, H), edge=[[W, 16], [W, H]], reach=40, hi=0.7),
           op('outline', points=[[W - 2, 0], [W - 2, H]], width=1.6)]
    for cx, cy, w, h in ((120, 160, 120, 70), (470, 240, 90, 60)):
        ops += brick_patch(rnd, cx, cy, w, h)
    ops.append(op('scribble', region=[[0, H - 12], [W, H - 12], [W, H], [0, H]], density=0.8))
    return card(W, H, seed, 'papel', ops)


def leanto(seed):
    """A tiled lean-to against the sacristy, stepping down east toward the street, on a planked wall."""
    x0, x1, y0, y1 = LEANTO
    W, H = x1 - x0 + 20, GROUND + 20 - y0
    ops = [op('wall', points=[[0, y1 - y0 + 10], [W - 30, y1 - y0 + 10], [W - 30, H], [0, H]], grain=90, lo=0.1, hi=0.45),
           op('courses', points=[[0, y1 - y0 + 10], [W - 30, y1 - y0 + 10], [W - 30, H], [0, H]], angle=90, joints=False, course=14, weight=0.5),
           op('tiles', points=[[0, 0], [x1 - x0, y1 - y0], [x1 - x0, y1 - y0 + 18], [0, 18]], width=14, angle=90 - math.degrees(math.atan2(y1 - y0, x1 - x0)), hi=0.75),
           op('shadow', points=[[0, 18], [W - 30, y1 - y0 + 18], [W - 30, y1 - y0 + 60], [0, 60]], edge=[[0, 18], [W - 30, y1 - y0 + 18]], reach=30, hi=0.8),
           op('scribble', region=[[0, H - 12], [W - 30, H - 12], [W - 30, H], [0, H]], density=0.8)]
    return card(W, H, seed, 'ocre', ops)


def tower(seed):
    """The bell tower over the church's east end and the apse beside it, seen behind the sacristy's roof: the shaft in ocre lime gone
    to stone in places, quoined, its belfry's arches empty, a small dome with a ball for a finial, a fig's roots down from the belfry;
    the apse lower, its tiled roof under the night, a buttress and a high window."""
    rnd = np.random.default_rng(seed)
    W, H = TOWER
    t0, t1 = 30, 290
    belfry, apse = 330, 980
    ops = [op('tiles', points=[[t1 - 10, apse], [W, apse + 70], [W, apse + 30], [t1 - 10, apse - 40]], width=15, hi=0.75),
           op('wall', points=box(t1, apse, W, H), lo=0.08, hi=0.42),
           op('shadow', points=box(t1, apse, t1 + 70, H), edge=[[t1, apse], [t1, H]], reach=60, hi=0.85),
           op('shadow', points=box(t1, apse + 20, W, apse + 70), edge=[[t1, apse + 24], [W, apse + 74]], reach=36, hi=0.8),
           op('opening', at=[460, apse + 90], size=[64, 110], arch='round', depth=12, bars=2),
           op('wall', points=box(t0, belfry, t1, H), lo=0.06, hi=0.38),
           op('form', points=box(t0 - 10, belfry - 16, t1 + 10, belfry), sharp=True, lo=0.1, hi=0.55),
           op('wall', points=box(t0 + 16, 120, t1 - 16, belfry - 16), lo=0.08, hi=0.4)]
    for x in (t0 + 34, t0 + 144):
        ops.append(op('opening', at=[x, 160], size=[80, 150], arch='round', depth=16))
    ops += [op('form', points=box(t0 + 6, 104, t1 - 6, 120), sharp=True, lo=0.1, hi=0.55),
            op('form', points=[r1([(t0 + t1) / 2 + math.cos(a) * 104, 104 + math.sin(a) * 80]) for a in np.linspace(math.pi, 2 * math.pi, 20)],
               along=[[(t0 + t1) / 2, 18], [(t0 + t1) / 2, 104]], lo=0.05, hi=0.8, width=1.6),
            op('ball', at=[(t0 + t1) / 2, 18], r=8)]
    #--- Quoins down both corners of the shaft, a string course at each stage, a slit window, a blind arch low.
    for k, y in enumerate(range(belfry + 6, H - 20, 40)):
        for x, w in ((t0, 34 if k % 2 else 22), (t1 - (34 if k % 2 else 22), 34 if k % 2 else 22)):
            ops.append(op('form', points=box(x, y, x + w, y + 36), sharp=True, lo=0.04, hi=0.25))
    for y in (640, 960):
        ops += [op('form', points=box(t0 - 6, y, t1 + 6, y + 14), sharp=True, lo=0.1, hi=0.55),
                op('shadow', points=box(t0, y + 14, t1, y + 40), edge=[[t0, y + 14], [t1, y + 14]], reach=20, hi=0.75)]
    ops += [op('opening', at=[(t0 + t1) / 2 - 16, 720], size=[32, 120], arch='round', depth=10),
            op('form', points=[r1(p) for p in [[t0 + 60, H], [t0 + 60, 1090], [(t0 + t1) / 2, 1050], [t1 - 60, 1090], [t1 - 60, H]]], sharp=True, lo=0.3, hi=0.7)]
    #--- A buttress against the apse.
    body = [[600, H], [600, apse + 160], [620, apse + 130], [620, apse + 60], [670, apse + 60], [670, apse + 130], [690, apse + 160], [690, H]]
    ops += [op('form', points=body, sharp=True, fine=True, lo=0.08, hi=0.45, angle=90), op('courses', points=body, course=20, block=40, weight=0.4)]
    for cx, cy, w, h in ((150, 520, 90, 70), (170, 860, 80, 60), (400, 1150, 100, 70)):
        ops += brick_patch(rnd, cx, cy, w, h)
    ops += [op('shadow', points=box(t0, belfry, t1, belfry + 50), edge=[[t0, belfry], [t1, belfry]], reach=34, hi=0.85),
            op('root', start=[t0 + 30, belfry + 2], angle=90.0, length=260.0, width=1.8, depth=3),
            op('root', start=[t0 + 44, belfry + 2], angle=84.0, length=180.0, width=1.4, depth=2),
            op('tube', spine=[[t1 + 4, apse + 40], [t1 + 2, H - 6]], width=12, style='groove', bands=[0.3, 0.7], cap='fray', hi=0.8)]
    return card(W, H, seed, 'ocre', ops)


#--- The spider ---------------------------------------------------------------------------------------------------------------------------
#--- Drawn as a real one, not a toy (Fabio, 2026-11-18: more scary and realistic, half hidden at the top, harmless), then made a machine in
#--- his manner (2026-12-14: smaller, more detailed, like the bee-cat and the head mill): the abdomen in riveted bands like the bee-cat's,
#--- orange plates over a dark hide like the head mill's card, the carapace a riveted plate with ribbed grooves, the eyes ribbed sockets,
#--- the fangs and palps ribbed hoses, a ribbed socket at every hip and the spinnerets, the legs ribbed hoses sleeved in plates.
#--- Drawn at SPIDER_D times the size the code counts in (SPIDER_PIVOT, SPIDER_HIPS, the eyes, the legs' lengths); the Spider creature
#--- divides its Scale by the picture's density. The Spider creature hangs it head down at the top of its web.

def spider_outline(cx):
    """The body's two parts, head up, in drawn pixels: the cephalothorax rounded, narrowing to its eyes; the abdomen, a long egg."""
    D = SPIDER_D
    ce = [r1([cx + math.sin(t) * 34 * D * (0.8 + 0.2 * math.sin(t)) * (0.85 if math.cos(t) > 0.5 else 1.0), (72 - math.cos(t) * 46) * D])
          for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    ab = [r1([cx + math.sin(t) * 56 * D * (1 - 0.22 * max(0.0, -math.cos(t))), (196 - math.cos(t) * 70 * (1 + 0.1 * max(0.0, -math.cos(t)))) * D])
          for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    return ce, ab


def abdomen_half(y):
    """The abdomen's half width at a drawn y."""
    D = SPIDER_D
    t = np.linspace(0, math.pi, 400)
    ys = (196 - np.cos(t) * 70 * (1 + 0.1 * np.maximum(0.0, -np.cos(t)))) * D
    ws = np.sin(t) * 56 * D * (1 - 0.22 * np.maximum(0.0, -np.cos(t)))
    return float(np.interp(y, ys, ws))


def spider_band(cx, y0, y1, inset=0.94, bow=5.0):
    """A band of the abdomen between two drawn y, its edges bowed toward the tail as a ring round a round body is."""
    D = SPIDER_D
    w0, w1 = abdomen_half(y0) * inset, abdomen_half(y1) * inset
    us = np.linspace(-1, 1, 11)
    top = [r1([cx + u * w0, y0 + bow * D * (1 - u * u)]) for u in us]
    bottom = [r1([cx + u * w1, y1 + bow * D * (1 - u * u)]) for u in us[::-1]]
    return top + bottom


SPIDER_PLATES = [(134, 150), (157, 178), (186, 210), (218, 240), (247, 260)]


def spider_hide(seed):
    """The dark hide under the plates (card 0): the abdomen and carapace worked near black, the ribbed pedicel between them, a few
    fibres frayed out at the seams, a ribbed socket at each hip for its leg."""
    rnd = np.random.default_rng(seed)
    D = SPIDER_D
    W_, H_ = SPIDER_BODY
    cx = W_ / 2
    ce, ab = spider_outline(cx)
    ops = bristles(rnd, ab, (cx, 196 * D), 60, (3 * D, 7 * D)) + bristles(rnd, ce, (cx, 72 * D), 24, (2 * D, 5 * D))
    ops += [op('form', points=ab, along=[[cx, 126 * D], [cx, 266 * D]], lo=0.6, hi=1.0, passes=4, spacing=2.4),
            op('tube', spine=[[cx, 108 * D], [cx, 134 * D]], width=18 * D, style='groove', ribs=0.18, hi=0.9, bands=[0.5]),
            op('form', points=ce, along=[[cx, 26 * D], [cx, 118 * D]], lo=0.55, hi=1.0, passes=4, spacing=2.4)]
    for hx, hy in SPIDER_HIPS:
        for x in (hx, 2 * 90 - hx):
            ops.append(op('port', at=[x * D, hy * D], r=6.5 * D, ribbed=True))
    return card(W_, H_, seed, 'chitin', ops, Weight='heavy')


def spider_plates(seed):
    """The orange plates over it (card 1): the abdomen's bands shaded round along their length, riveted at their foot, a groove between
    the halves; the carapace plate with its ribbed ridge and grooves out from the fovea, riveted at its rim; the spinnerets' socket and
    its frayed hoses; the fangs and palps ribbed hoses; the eyes ribbed sockets."""
    rnd = np.random.default_rng(seed)
    D = SPIDER_D
    W_, H_ = SPIDER_BODY
    cx = W_ / 2
    ops = []
    for k, (y0, y1) in enumerate(SPIDER_PLATES):
        band = spider_band(cx, y0 * D, y1 * D)
        w = abdomen_half((y0 + y1) / 2 * D)
        ops += [op('form', points=band, along=[[cx - w, (y0 + y1) / 2 * D], [cx + w, (y0 + y1) / 2 * D]], lo=0.12, hi=0.82, spacing=2.2),
                op('rivets', path=[r1([cx + u * abdomen_half(y1 * D) * 0.8, y1 * D - 3 * D + 4.2 * D * (1 - u * u)]) for u in np.linspace(-1, 1, 9)],
                   spacing=9 * D, r=1.4 * D),
                op('outline', points=[[cx, y0 * D + 5 * D], [cx, y1 * D + 4 * D]], closed=False, width=1.0, weight=0.7)]
    #--- The spinnerets: a ribbed socket at the tail, three short hoses frayed into silk.
    for dx in (-7, 0, 7):
        ops.append(op('tube', spine=[[cx + dx * D, 262 * D], [cx + dx * 1.6 * D, 274 * D]], width=[5 * D, 3 * D], style='groove', ribs=0.5, hi=0.8, cap2='fray'))
    ops.append(op('port', at=[cx, 262 * D], r=8 * D, ribbed=True))
    #--- The carapace: a plate inside the hide's edge, its ribbed ridge, the grooves out from the fovea, rivets round its rim.
    plate = [r1([cx + math.sin(t) * 29 * D * (0.8 + 0.2 * math.sin(t)) * (0.85 if math.cos(t) > 0.5 else 1.0), (74 - math.cos(t) * 40) * D])
             for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    ops.append(op('form', points=plate, along=[[cx, 34 * D], [cx, 114 * D]], lo=0.12, hi=0.85, spacing=2.2))
    for a in (-2.3, -1.6, -0.9, 0.9, 1.6, 2.3):
        ops.append(op('tube', spine=[[cx + math.sin(a) * 8 * D, (84 - math.cos(a) * 8) * D], [cx + math.sin(a) * 24 * D, (84 - math.cos(a) * 28) * D]],
                      width=[4 * D, 2.5 * D], style='groove', ribs=0.5, hi=0.7))
    ops += [op('tube', spine=[[cx, 58 * D], [cx, 108 * D]], width=[7 * D, 9 * D], style='rib', ribs=0.3, hi=0.95),
            op('port', at=[cx, 84 * D], r=5 * D, ribbed=True),
            op('rivets', path=[r1([cx + math.sin(t) * 25 * D, (74 - math.cos(t) * 35) * D]) for t in np.linspace(0.9, 2 * math.pi - 0.9, 14)],
               spacing=8 * D, r=1.2 * D)]
    #--- The palps, ribbed hoses ending in a ball, and the chelicerae, heavy ribbed hoses with their fangs folded in, hooked and dark.
    for sd in (-1, 1):
        ops += [op('tube', spine=[[cx + sd * 14 * D, 34 * D], [cx + sd * 26 * D, 18 * D], [cx + sd * 24 * D, 3 * D]], width=[8 * D, 5 * D], style='groove',
                   ribs=0.35, hi=0.95, cap2='ball'),
                op('tube', spine=[[cx + sd * 8 * D, 32 * D], [cx + sd * 10 * D, 20 * D], [cx + sd * 8 * D, 11 * D]], width=[12 * D, 8 * D], style='rib',
                   ribs=0.3, hi=0.95, bands=[0.15]),
                op('form', points=[r1([cx + sd * 11 * D, 12 * D]), r1([cx + sd * 6 * D, 3 * D]), r1([cx + sd * 1 * D, 4 * D]),
                                   r1([cx + sd * 5 * D, 7 * D]), r1([cx + sd * 8 * D, 12 * D])], sharp=True, lo=0.7, hi=1.0)]
    #--- The eyes: two great ribbed sockets in front, the rest smaller in a curve behind.
    for k, (dx, dy, r) in enumerate(((-6, 36, 4.2), (6, 36, 4.2), (-15, 42, 3.0), (15, 42, 3.0), (-9, 48, 2.4), (9, 48, 2.4), (-19, 52, 2.2), (19, 52, 2.2))):
        ops.append(op('port', at=[cx + dx * D, dy * D], r=r * D * (1.25 if k < 2 else 1.0), ribbed=k < 4) if k < 4 else op('ball', at=[cx + dx * D, dy * D], r=r * D))
    return card(W_, H_, seed, 'orange', ops)


def bristles(rnd, pts, centre, n, reach=(4, 11)):
    out = []
    for _ in range(n):
        p = np.asarray(pts[int(rnd.integers(0, len(pts)))], float)
        d = p - np.asarray(centre, float)
        d /= max(1e-6, np.hypot(*d))
        q = p + d * rnd.uniform(*reach) + np.array([rnd.uniform(-2, 2), rnd.uniform(-2, 2)])
        out.append(op('outline', points=[r1(p - d * 2), r1(q)], closed=False, width=0.7, weight=1.0))
    return out


def spider_leg(seed, size, root, tip, joint=True, hair=1.0):
    """One segment of a leg, pointing right from its root, in drawn pixels: a ribbed hose tapering, collared at both ends, a riveted
    sleeve over its middle on the orange card, a ball at its far joint (or, the foot, a hooked claw), a few fibres frayed out."""
    rnd = np.random.default_rng(seed)
    D = SPIDER_D
    W_, H_ = size[0] * D, size[1] * D
    m = H_ / 2
    root, tip = root * D, tip * D
    hide = []
    for _ in range(int(W_ / 14 * hair)):
        x = rnd.uniform(8 * D, W_ - 8 * D)
        sd = 1 if rnd.random() < 0.5 else -1
        half = root / 2 + (tip - root) / 2 * x / W_
        hide.append(op('outline', points=[[x, m + sd * (half - 1)], [x + rnd.uniform(2, 5) * D, m + sd * min(m - 3 * D, half + rnd.uniform(2, 5) * D)]], closed=False,
                       width=0.6, weight=0.9))
    end = W_ - (tip * 1.2 + 3 * D if joint else 8 * D)
    hide.append(op('tube', spine=[[3 * D, m], [W_ * 0.5, m - 0.5 * D], [end, m]], width=[root, tip], style='rib', ribs=0.28, hi=0.95,
                   bands=[0.06, 0.94], **({'cap2': 'ball'} if joint else {})))
    if not joint:
        hide.append(op('form', points=[[end - 2 * D, m - tip * 0.4], [W_ - 2 * D, m - tip * 0.2], [W_ - 1 * D, m + tip * 0.6], [W_ - 5 * D, m + tip * 0.1],
                                       [end - 2 * D, m + tip * 0.4]], sharp=True, lo=0.7, hi=1.0))
    a, b = W_ * 0.3, W_ * 0.58
    ha, hb = (root / 2 + (tip - root) / 2 * a / W_) * 1.12, (root / 2 + (tip - root) / 2 * b / W_) * 1.12
    sleeve = [[a, m - ha], [b, m - hb], [b, m + hb], [a, m + ha]]
    plates = [op('form', points=sleeve, sharp=True, along=[[a, m], [b, m]], lo=0.15, hi=0.85, spacing=2.0),
              op('rivets', path=[[a + 4 * D, m + ha * 0.6], [b - 4 * D, m + hb * 0.6]], spacing=7 * D, r=1.1 * D),
              op('outline', points=[[a + 3 * D, m - ha], [a + 3 * D, m + ha]], closed=False, width=1.0, weight=0.8)]
    return [card(W_, H_, seed, 'chitin', hide, Weight='heavy'), card(W_, H_, seed + 1, 'orange', plates)]


NOTE = 'L2, the old church at the end of the second street'
DRAWINGS = [
    ('BP780CHURCHFRONT', NOTE + ': its west front across his way, edge on to it and falling away to the far corner, old coral stone stained black, a bell tower at its far corner and an espadaña over the portal; past the near corner the south wall in shade, buttressed, running out of the frame on the right.',
     lambda: [south_wall(7806), front_wall(7801), front_leaf(7803), front_dressed(7802), front_lichen(7805), front_bells(7804)], {}),
    ('BP781CHURCHBOARDS', NOTE + ': the six planks over the portal (kind "boards"), each its own wood; PRIED/BODY/GAP in church.py.', lambda: boards(0), {}),
    ('BP782CHURCHBOARDSA', NOTE + ': the planks over the portal, the rotten one across the middle pried off.', lambda: boards(1), {}),
    ('BP783CHURCHBOARDSB', NOTE + ': the planks over the portal, the rotten one and the corner-to-corner one off: the way in is open under the rest.', lambda: boards(2), {}),
    ('BP787CHURCHDARKW', 'Inside the church\'s west wall, closing the view while he is in.', lambda: [dark(7871)], {}),
    ('BP788CHURCHWALL', 'A length of the church\'s wall, its thickness: solid.', lambda: [slab(7881, 540)], {}),
    ('BP856CHURCHWALLCUT', 'The church\'s west wall cut through at NEAR, the threshold\'s band: render, coral facing, rubble core, brick lining, plaster, upright from the top of the view to past its foot.',
     lambda: wall_cut(7886, BAND_W, SECTION_TOP, BAND_BOTTOM), {}),
    ('BP858CHURCHSILLCLEAR', 'Nothing drawn: the ramp up onto the plinth into the church\'s portal and down inside (RAMP in church.py).',
     lambda: [card(*RAMP_SIZE, 8581, 'papel', [])], {}),
    ('BP857CHURCHWALLFACE','The church\'s west wall\'s inner face running from the band\'s cut back to his line, stretched across as much as shows.',
     lambda: wall_face(7887, FACE_W, SECTION_TOP, BAND_BOTTOM), {}),
    ('BP850CHURCHBUST', "A colonial gentleman's bust on its pedestal in the left corner past the church's way in, the old stone worn and streaked.", lambda: bust(8501), {'Mipmaps': True}),
    ('BP851GARGOYLE', 'A gargoyle on a pedestal on the forecourt west of the church front, in his ribbed manner: horned skull, ribbed socket eye, hose throat, bat wing on ribbed fingers; drawn at 2x, laid at Scale 0.5.',
     lambda: gargoyle(8511), {'Mipmaps': True}),
    ('BP852CANNONBOLLARD', 'An old cannon set muzzle up as a bollard, close in front at the foot of the view before the church.', lambda: [cannon_bollard(8521)], {}),
    ('BP853HITCHINGPOST', 'A stone hitching post with an iron ring, close in front at the foot of the view before the church.', lambda: [hitching_post(8531)], {}),
    ('BP854CRATES', 'Crates stacked against a barrel, close in front at the foot of the view before the church.', lambda: [crates(8541)], {}),
    ('BP855RAILING', 'A length of wrought-iron railing on its kerb, close in front at the foot of the view before the church.', lambda: railing(8551), {}),
    ('BP789CHURCHWALLLOW', 'The church\'s east wall under the tower door: solid.', lambda: [slab(7891, GROUND + 20 - SILL)], {}),
    ('BP790CHOIR', 'The choir loft over the church\'s way in, seen from under it.', lambda: [choir(7901), corner_web(7902, CHOIR[0], CHOIR[1])], {}),
    ('BP791WEBCORNER', 'A web across a corner of the church, pale on the dark.', lambda: [corner_web(7911, 300, 300)], {}),
    ('BP1842WEBBEAM', 'A cobweb hung under a beam out in the nave, anchored along the top only; a small spider lives in it.', lambda: [beam_web(18421, 320, 280)], {'Bleed': 'T'}),
    ('BP792WEBVEIL', 'A torn web hanging like a sheet in the church, swaying in front.', lambda: [veil(7921)], {}),
    ('BP1911WEBORB', "An orb web slung from a beam in the nave, its hub off its middle, its low east side torn.", lambda: [orb_web(19111, 380, 330, (150, 128), (15, 75))], {'Bleed': 'T'}),
    ('BP1912WEBSLUNG', 'A cobweb slung from a beam down to one side like a hammock, threads trailing off its low end.', lambda: [slung_web(19121, 460, 330, 130)], {'Bleed': 'T'}),
    ('BP1913WEBRAGWEST', 'A torn web hanging in front, its strands crowded and longest on the west.', lambda: [rag(19131, 300, 640, -0.8, 12, 16)], {'Bleed': 'T'}),
    ('BP1914WEBRAGTHIN', 'A few strands of old web hanging in front, hardly joined.', lambda: [rag(19141, 200, 460, 0.3, 5, 3, 0.25)], {'Bleed': 'T'}),
    ('BP1915WEBRAGWIDE', 'A broad torn web hanging in front, low on the east, looped across.', lambda: [rag(19151, 560, 420, 0.6, 17, 30, 0.3)], {'Bleed': 'T'}),
    ('BP793GREATWEB', "The great web in the crossing's east arch: the spider's, things wrapped in it, the anchor lines he climbs.", lambda: [great_web(7931)], {}),
    ('BP794COLUMN', 'A Tuscan column of the nave, close in front of him.', lambda: [column(7941, 1500)], {}),
    ('BP795FALLENCEILING', 'The fallen coffered ceiling across the nave: its sheer west face, the beam and rubble down east (solid).', lambda: heap(7951), {}),
    ('BP796CHEST', 'An iron-bound chest in the church, pushable: the step up to the fallen ceiling.', lambda: [chest(7961)], {}),
    ('BP797TRIBUNE', "The masonry base of the crossing's tribune, his footing beside the chandelier's board.", lambda: [tribune(7971)], {}),
    ('BP798CHANDELIER', "The church's iron chandelier on its chain, a pulley car: moved, it shakes the web and the spider goes to it.", lambda: [chandelier(7981)], {}),
    ('BP799SHEAVE', "The sheave in the crossing's vault the chandelier's chain runs over.", lambda: [sheave(7991)], {}),
    ('BP800FALLENBELL', "The church's bell, fallen from the espadaña, lying cracked on the nave floor.", lambda: bell(8001),
     {'Pad': [12, 0, 0, 0]}),  # the yoke ran off the card's left edge; l2_church.py sets it 6 further left
    ('BP801PEWS', 'Broken benches piled in the church.', lambda: [pews(8011)], {}),
    ('BP802RUBBLE', 'Fallen tiles and stones on the church floor.', lambda: rubble(8021), {}),
    ('BP803AZOTEA', "The sacristy against the church's east end, its flat roof level with the tower door's sill (solid).", lambda: [azotea(8031)], {}),
    ('BP804LEANTO', 'A tiled lean-to stepping down east from the sacristy to the street (solid).', lambda: [leanto(8041)], {}),
    ('BP805CHURCHTOWER', "The church's bell tower and apse behind the sacristy's roof, once he is in.", lambda: [tower(8051)], {}),
    ('BP806SPIDERBODY', 'The great spider, drawn head up at SPIDER_D times its counted size (the Spider creature hangs it head down and draws its legs).', lambda: [spider_hide(8061), spider_plates(8062)], {'Mipmaps': True}),
    ('BP807SPIDERFEMUR', "The spider's upper leg, pointing right from its root.", lambda: spider_leg(8071, FEMUR, 20, 14), {'Mipmaps': True}),
    ('BP808SPIDERTIBIA', "The spider's middle leg, pointing right from its knee.", lambda: spider_leg(8081, TIBIA, 14, 9), {'Mipmaps': True}),
    ('BP846SPIDERTARSUS', "The spider's foot, pointing right from its joint, thin, ending in a hooked claw.", lambda: spider_leg(8461, TARSUS, 9, 4, joint=False, hair=1.3), {'Mipmaps': True}),
    ('BP847FALLENROOF', "The church's roof come down into the nave's second length, jammed to the vault on a fallen tie-beam he crawls under, the rubble it rests on (solid: JAM_X, JAM_W).",
     lambda: [fallen_roof(8471), jam_rubble(8481)], {}),
    ('BP848JAMSOLID', "Clear: the fallen roof's solid column, JAM_W across from the vault down to the beam's underside (a still's box, as L25's lid).",
     lambda: [card(JAM_W, JAM_H, 8482, 'papel', [])], {}),
    ('BP809CHURCHWALLHIGH', "The church's east wall over the tower door, up out of the view: solid.", lambda: [slab(8091, LINTEL + 900)], {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        cards = make()
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({"Note": note if i == 0 else f"Card {i} of {name}, stacked over it."}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


def near_plate():
    """NEAR_PLATE from the baked front with its open door's planks over it: rerun after either is redrawn."""
    from PIL import Image
    images = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
    import pictures
    im = Image.open(pictures.place('BP780CHURCHFRONT.png')).convert('RGBA')
    im.alpha_composite(Image.open(pictures.place('BP783CHURCHBOARDSB.png')).convert('RGBA'))
    a = np.asarray(im).copy()
    a[:NEAR_TOP - FRONT_AT[1]] = 0
    a[:, :NEAR_X - FRONT_AT[0]] = 0
    Image.fromarray(a, 'RGBA').save(pictures.place(NEAR_PLATE + '.png'))
    print('wrote', NEAR_PLATE)


if __name__ == '__main__':
    if sys.argv[1:] == ['--near']:
        near_plate()
    else:
        build(set(sys.argv[1:]))
