"""L9's casa de tabaco, on the way to La Mejorana (Fabio, 2026-11-24: "a huge tobacco drying house with 3D entrance like the church
and the ingenio, no doors or puzzle to enter it, lots of tobacco leaves hanging being dried", a straight walk of 3000px inside).

Outside it is seen as L2's church and L8's casa de calderas are, through one untilted camera west on the vega (church.py's lens,
buildings-through-a-lens): the west gable of weathered boards edge on to his way, falling away to its far corner, its great doorway
open with no door in it; past the near corner the long south side in shade, the guano sweeping down over it almost to the ground,
its vents propped open; the ridge a grooved pipe frayed at the end. Going in, the threshold's band is the gable cut through (wall_cut)
and its inner face (wall_face), light through the cracks between its boards.

Inside, the tiers: rails along the barn from post to post, the cujes across them seen end on (ribbed sockets in a row), and from each
cuje the sartas of leaves hanging in a fringe, green, yellowing, cured brown; the horcones; and at the east end the gable again with
its doorway out (east_end).

A point outside is (s, v, t): s along the gable from the doorway's middle (far negative, near positive), v up from the vega, t east
along his way; pixels at the doorway. The level reads its numbers from here (tools/levels/l8.py). Run:
    py tools/ballpen/tabaco.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
    py tools/ballpen/tabaco.py --near        (after BP946 is rebaked)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from countryside import boxd, plain, cumbrera
from buildings import op, box
from church import D, S, PERSP_F, CAM_T, PERSP_TILT

#--- His line at the house, the gable's face on it and the east gable's; inside, a straight walk of 3000 between them.
GROUND = 690
WALL_W, EAST_X = 12800, 16000
#--- The gable's far and near corners, the eaves low over the vega, the ridge over its middle; the south side from the near corner east.
SF, SN = -580, 330
EAVE, RIDGE = 230, 930
MID = (SF + SN) / 2
SOUTH_T = 1700
#--- The doorway, centred on his line: OPEN_S across, DOOR_V high, no door in it.
OPEN_S, DOOR_V = 300, 390
#--- The boards and the frame behind them: the wall's thickness at his line.
WALL_T = 22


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
    return lambda s, v, t=0.0: (WALL_W + (raw(s, v, t)[0] - x0) * k, GROUND - (raw(s, v, t)[1] - y0) * k)


def _eye():
    """The eye's height over the vega that runs the gable's foot at the plane's slant, as the church's does."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w = _camera(mid)
        a, b = w(-100, 0), w(100, 0)
        lo, hi = (mid, hi) if (b[1] - a[1]) / (b[0] - a[0]) < S / D else (lo, mid)
    return (lo + hi) / 2


EYE = _eye()
_WORLD = _camera(EYE)
_EDGE = [_WORLD(SF - 60, 0), _WORLD(SF - 40, EAVE), _WORLD(MID, RIDGE + 40, -40), _WORLD(MID, RIDGE + 40, SOUTH_T), _WORLD(SN + 80, 0, SOUTH_T),
         _WORLD(SN + 80, EAVE - 40, SOUTH_T), _WORLD(SN + 80, -10, -40)]
FRONT_AT = (math.floor(min(p[0] for p in _EDGE)) - 20, math.floor(min(p[1] for p in _EDGE)) - 20)
FRONT_W, FRONT_H = math.ceil(max(p[0] for p in _EDGE)) + 20 - FRONT_AT[0], GROUND + 190 - FRONT_AT[1]


def world(s, v, t=0.0):
    return _WORLD(s, v, t)


def W(s, v, t=0.0):
    """A point of the house in its picture."""
    x, y = _WORLD(s, v, t)
    return r1([x - FRONT_AT[0], y - FRONT_AT[1]])


def quad(s0, s1, v0, v1, t=0.0):
    return [W(s0, v0, t), W(s1, v0, t), W(s1, v1, t), W(s0, v1, t)]


def south(t, v, s=SN):
    return W(s, v, t)


def sbox(t0, t1, v0, v1, s=SN):
    return [south(t0, v0, s), south(t1, v0, s), south(t1, v1, s), south(t0, v1, s)]


def gable_v(s):
    return EAVE + (RIDGE - EAVE) * (1 - abs(s - MID) / (MID - SF))


def card(W_, H_, seed, paper, ops, **kw):
    return dict(Size=[W_, H_], Seed=seed, Paper=paper, Ops=ops, **kw)


def angle_of(a, b):
    return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180, 1)


def horcon(spine, w, bands=(0.2, 0.8), plate=None):
    """A horcón: a rough round post, a grooved pipe of the machine, collared, a riveted plate let into it."""
    out = [op('tube', spine=spine, width=w, style='groove', ribs=0.55, bands=list(bands), hi=0.8)]
    if plate:
        out.append(op('tube', spine=spine, width=w, style='groove', ribs=0.0, plate=list(plate), hi=0.6))
    return out


#--- Outside: the roof, the south side and the gable -------------------------------------------------------------------------------

def roof(seed):
    """The south slope of guano seen from above from so far back, its courses running down it to a ragged eave low over the side
    wall; the cumbrera along the ridge, its pole a grooved pipe frayed past the gable; the verge's thatch along the gable's rakes."""
    rnd = np.random.default_rng(seed)
    t1 = SOUTH_T + 1400
    eave = [south(-40, EAVE - 30, SN + 70), south(t1, EAVE - 30, SN + 70)]
    ridge = [W(MID, RIDGE, -40), W(MID, RIDGE, t1)]
    slope = [ridge[0], ridge[1], eave[1], eave[0]]
    down = angle_of(W(MID, RIDGE, 300), south(300, EAVE - 30, SN + 70))
    ops = [op('thatch', points=slope, course=26, angle=down, lo=0.08, hi=0.95, strand=2.2, shag=8, hang=1.6, fringe=24),
           op('shadow', points=[ridge[0], ridge[1], r1([ridge[1][0], ridge[1][1] + 46]), r1([ridge[0][0], ridge[0][1] + 46])], edge=ridge, reach=46, hi=0.5)]
    #--- The verge: guano lapped over each rake of the gable, a little proud of the boards.
    for a, b, lift in ((SF - 40, MID, 0), (MID, SN + 70, 0)):
        va, vb = gable_v(a) - (30 if a == SN + 70 else 0), gable_v(b) - (30 if b == SN + 70 else 0)
        strip = [W(a, va + 30, -26), W(b, vb + 30, -26), W(b, vb - 26, -8), W(a, va - 26, -8)]
        ops.append(op('thatch', points=strip, course=14, angle=angle_of(strip[0], strip[3]), lo=0.1, hi=0.9, strand=1.8, shag=4, hang=1.2, fringe=14))
    y = ridge[0][1] - 4
    ops += cumbrera(rnd, ridge[0][0] - 20, ridge[1][0], y, curl=22)
    ops.append(op('tube', spine=[r1([ridge[0][0] - 60, y + 2]), r1([ridge[0][0] + 40, y + 2])], width=12, style='groove', ribs=0.45, hi=0.8, cap='fray',
                  bands=[0.6]))
    return card(FRONT_W, FRONT_H, seed, 'ocre', ops, Supersample=2)


def side(seed):
    """The long south side in the shade of the guano: weathered boards up to the eave, the vents along it propped open on sticks,
    dark inside, a leaf or two showing in them; the horcones at the near corner, the damp at the foot."""
    rnd = np.random.default_rng(seed)
    end = SOUTH_T + 400
    top = EAVE - 26
    ops = [op('wall', points=sbox(0, end, 0, top), grain=90, lo=0.24, hi=0.52, base=40),
           op('courses', points=sbox(0, end, 0, top), course=18, angle=90, joints=False, weight=0.65, block=90)]
    for t in range(240, end - 200, 380):
        t = t + rnd.uniform(-40, 40)
        hole = sbox(t, t + 150, 70, top - 20)
        flap = [south(t, top - 20), south(t + 150, top - 20), south(t + 150, top - 20, SN + 70), south(t, top - 20, SN + 70)]
        ops += [op('form', points=hole, sharp=True, lo=0.85, hi=1.0, passes=4, spacing=2.0, angle=80),
                op('outline', points=hole, closed=True, width=2.0, curve=False),
                op('form', points=[south(t, top - 20), south(t + 150, top - 20), south(t + 150, top - 20 - 70, SN + 60), south(t, top - 20 - 70, SN + 60)],
                   sharp=True, lo=0.2, hi=0.55, angle=90),
                op('tube', spine=[south(t + 75, 70, SN + 4), south(t + 75, top - 70, SN + 56)], width=5, ribs=0, hi=0.8)]
        #--- A sarta hanging just inside, its leaves catching the light from the vent.
        for k in range(3):
            lx = t + 30 + k * 40
            ops.append(op('form', points=[south(lx, top - 30, SN - 10), south(lx + 14, top - 34, SN - 10), south(lx + 10, 90, SN - 10),
                                          south(lx + 2, 86, SN - 10)], lo=0.3, hi=0.8, width=1.0))
    ops += [op('shadow', points=sbox(0, end, top - 70, top), edge=[south(0, top), south(end, top)], reach=70, hi=0.85),
            op('hatch', region=[south(t, 40 + 18 * math.sin(t / 53.0)) for t in np.linspace(0, end, 40)] + [south(end, 0), south(0, 0)], angle=75,
               spacing=2.6, lo=0.2, hi=0.5)]
    ops += horcon([south(0, -6, SN + 6), south(0, top + 10, SN + 6)], 20, plate=(0.35, 0.6))
    return card(FRONT_W, FRONT_H, seed, 'gris', ops, Supersample=2)


def gable(seed):
    """The west gable of weathered boards, lit from the vega: the great doorway with no door, dark inside but for the leaves hanging
    just past it; its frame of horcones and a lintel beam riveted to them; a vent high under the ridge with its flap up, a ribbed eye
    beside it; the corner posts; the damp up from the foot."""
    rnd = np.random.default_rng(seed)
    o = OPEN_S / 2
    outline_ = [W(SF, 0), W(SN, 0), W(SN, EAVE), W(MID, RIDGE), W(SF, EAVE)]
    ops = [op('wall', points=outline_, grain=90, lo=0.03, hi=0.3, base=60),
           op('courses', points=outline_, course=16, angle=90, joints=False, weight=0.6, block=90)]
    #--- Boards gone grey and split, a few patched across.
    for _ in range(7):
        s, v = rnd.uniform(SF + 40, SN - 40), rnd.uniform(60, EAVE + 300)
        if -o - 40 < s < o + 40 and v < DOOR_V + 50 or v > gable_v(s) - 60:
            continue
        ops += [op('form', points=quad(s - 30, s + 30, v, v + 14), sharp=True, lo=0.15, hi=0.5, angle=0),
                op('rivets', path=[W(s - 24, v + 7), W(s + 24, v + 7)], spacing=12, r=1.1)]
    for _ in range(14):
        s = rnd.uniform(SF + 30, SN - 30)
        v = rnd.uniform(40, gable_v(s) - 60)
        if -o - 20 < s < o + 20 and v < DOOR_V + 40:
            continue
        ops.append(op('outline', points=[W(s, v), W(s + rnd.uniform(-3, 3), v + rnd.uniform(30, 90))], closed=False, width=0.9, weight=0.8))
    wave = [W(s, 50 + 20 * math.sin(s / 37.0) + rnd.uniform(-6, 6)) for s in np.linspace(SF, SN, 40)]
    ops.append(op('hatch', region=wave + [W(SN, 0), W(SF, 0)], angle=75, spacing=2.4, lo=0.25, hi=0.55))
    #--- Shade under the verge.
    for a, b in ((SF, MID), (MID, SN)):
        ops.append(op('shadow', points=[W(a, gable_v(a) - 4), W(b, gable_v(b) - 4), W(b, gable_v(b) - 50), W(a, gable_v(a) - 50)],
                      edge=[W(a, gable_v(a) - 4), W(b, gable_v(b) - 4)], reach=40, hi=0.75))
    #--- The doorway: dark, the far jamb's reveal lit, the beaten floor's edge; leaves hanging just inside, catching the day.
    hole = quad(-o, o, 0, DOOR_V)
    reveal = [W(-o, 0, 0), W(-o, 0, WALL_T), W(-o, DOOR_V, WALL_T), W(-o, DOOR_V, 0)]
    ops += [op('form', points=hole, sharp=True, lo=0.82, hi=1.0, passes=4, spacing=2.2, angle=80),
            op('form', points=reveal, sharp=True, lo=0.1, hi=0.4, angle=90)]
    for k in range(9):
        s = -o + 18 + k * (OPEN_S - 36) / 8
        top, length = DOOR_V - 8, rnd.uniform(110, 170)
        ops.append(op('form', points=[W(s - 6, top, 40), W(s + 7, top, 40), W(s + 4, top - length, 40), W(s - 2, top - length - 6, 40)],
                      lo=0.45, hi=0.95, width=0.9))
    ops.append(op('outline', points=hole, closed=True, width=2.2, curve=False))
    #--- The frame: a horcón each side, the lintel across them with its rivets, its shade on the boards.
    ops += horcon([W(-o - 12, -6), W(-o - 12, DOOR_V + 40)], 22) + horcon([W(o + 12, -6), W(o + 12, DOOR_V + 40)], 24, plate=(0.4, 0.6))
    ops += [op('shadow', points=quad(-o - 30, o + 30, DOOR_V - 30, DOOR_V), edge=[W(-o - 30, DOOR_V), W(o + 30, DOOR_V)], reach=26, hi=0.7),
            op('form', points=quad(-o - 34, o + 34, DOOR_V, DOOR_V + 26), sharp=True, lo=0.25, hi=0.7, angle=0),
            op('rivets', path=[W(-o - 26, DOOR_V + 13), W(o + 26, DOOR_V + 13)], spacing=16, r=1.4)]
    #--- The vent under the ridge, its flap swung up, and the ribbed eye beside it.
    vs, vv = MID + 20, RIDGE - 230
    ops += [op('form', points=quad(vs - 60, vs + 60, vv, vv + 90), sharp=True, lo=0.85, hi=1.0, passes=4, spacing=2.2),
            op('form', points=[W(vs - 64, vv + 90), W(vs + 64, vv + 90), W(vs + 64, vv + 150, -30), W(vs - 64, vv + 150, -30)], sharp=True, lo=0.15, hi=0.5,
               angle=0),
            op('port', at=W(vs + 120, vv + 40), r=16, ribbed=True)]
    #--- The corner posts, and a conduit down the far one into the ground.
    ops += horcon([W(SF + 8, -6), W(SF + 8, EAVE + 10)], 18) + horcon([W(SN - 8, -6), W(SN - 8, EAVE + 10)], 22, plate=(0.3, 0.55))
    ops += [op('tube', spine=[W(SF + 40, EAVE + 120, -8), W(SF + 42, 160, -8), W(SF + 40, -6, -8)], width=12, style='groove', bands=[0.3, 0.7], hi=0.8),
            op('port', at=W(SF + 40, EAVE + 126, -10), r=9, ribbed=True)]
    return card(FRONT_W, FRONT_H, seed, 'gris', ops, Supersample=2)


#--- The gable cut through, the threshold's band ---------------------------------------------------------------------------------------
#--- From the vega in: the outer boards weathered grey, the frame behind them (a horcón's side with its lashings and a ribbed conduit up
#--- it), the inner boards dark with the cure's smoke. Cut at NEAR, BAND_W across; the wall seen at his line is BAND_W / NEAR thick.
NEAR = 1.3
BAND_W = 64
THICK = round(BAND_W / NEAR, 2)
BAND_TOP, BAND_BOTTOM = -760, 900
LAYERS = (0.0, 0.24, 0.74, 1.0)
FACE_W = 220
BAND_REST = round(world(SN, 0, THICK)[0])


def wall_cut(seed, w, top, bottom):
    rnd = np.random.default_rng(seed)
    H = bottom - top
    xs = [round(w * f) for f in LAYERS]
    out = []
    a, b = xs[0], xs[1]
    boards = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.04, hi=0.3, angle=90)]
    y = 0
    while y < H:
        y += rnd.uniform(80, 200)
        boards.append(op('outline', points=[[a, y], [b, y + rnd.uniform(-2, 2)]], closed=False, width=0.8, weight=0.7))
    out.append(card(w, H, seed, 'gris', boards))
    a, b = xs[1], xs[2]
    frame = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.25, hi=0.6, passes=2, angle=88),
             op('tube', spine=[[(a + b) / 2, -10], [(a + b) / 2, H + 10]], width=(b - a) * 0.8, style='groove', ribs=0.5, hi=0.7, bands=[0.2, 0.45, 0.7])]
    for k in range(int(H / 260)):
        yy = rnd.uniform(40, H - 40)
        frame.append(op('outline', points=[[a + 2, yy - 6], [b - 2, yy + 6], [a + 2, yy + 6], [b - 2, yy - 6]], closed=False, width=1.4))
    out.append(card(w, H, seed + 1, 'brown', frame))
    a, b = xs[2], xs[3]
    out.append(card(w, H, seed + 2, 'bark', [op('fill', points=boxd(a, 0, b, H)), op('hatch', region=boxd(a, 0, b, H), lo=0.5, hi=0.85, passes=3, angle=88)]))
    joins = []
    for x in xs[1:-1]:
        joins += [op('shadow', points=box(x, 0, x + 6, H), edge=[[x, 0], [x, H]], reach=6, hi=0.7), op('outline', points=[[x, 0], [x, H]], closed=False, width=1.8)]
    joins += [op('outline', points=[[0.6, 0], [0.6, H]], closed=False, width=1.4), op('outline', points=[[w - 0.6, 0], [w - 0.6, H]], closed=False, width=2.2)]
    #--- A ribbed conduit up the frame, out of the floor and into the roof's dark.
    joins.append(op('tube', spine=[[xs[1] + 6, H - 120], [xs[1] + 10, H * 0.5], [xs[2] - 6, 140]], width=9, style='groove', ribs=0.4, hi=0.8, bands=[0.5]))
    out.append(card(w, H, seed + 3, 'papel', joins))
    dark = world(SN, EAVE - 30, THICK)[1] - top
    out.append(card(w, H, seed + 4, 'papel', [op('hatch', region=boxd(-2, -2, w + 2, dark), angle=84, lo=0.45, hi=0.75, passes=2),
                                              op('shadow', points=box(0, dark - 2, w, dark + 60), edge=[[0, dark - 2], [w, dark - 2]], reach=60, hi=0.7)]))
    return out


def wall_face(seed, w, top, bottom):
    """The gable's inner face: boards dark with the cure's smoke, the day showing thin between them."""
    rnd = np.random.default_rng(seed)
    H = bottom - top
    ops = [op('fill', points=boxd(0, 0, w, H)), op('hatch', region=boxd(-2, -2, w + 2, H + 2), lo=0.35, hi=0.7, spacing=2.6, angle=88),
           op('shadow', points=box(0, 0, w, H), edge=[[w, 0], [w, H]], reach=w * 0.95, hi=0.9)]
    cracks = []
    x = rnd.uniform(6, 20)
    while x < w - 6:
        y0 = rnd.uniform(0, H * 0.3)
        cracks.append(op('fill', points=[[x - 0.8, y0], [x + 0.8, y0], [x + 0.6, y0 + rnd.uniform(H * 0.3, H * 0.7)], [x - 0.6, y0 + H * 0.3]]))
        x += rnd.uniform(16, 30)
    return [card(w, H, seed, 'bark', ops), card(w, H, seed + 1, 'colonial', cracks)]


#--- Past the gable's face he is behind what of it is nearer the view: the doorway's near horcón and the boards on from it, from the
#--- lintel down (NEAR_PLATE, cut from the baked house).
NEAR_PLATE = 'BP950TABACONEAR'
NEAR_X = round(world(OPEN_S / 2, 0)[0])
NEAR_TOP = round(world(OPEN_S / 2, DOOR_V)[1])


#--- Inside ------------------------------------------------------------------------------------------------------------------------------
#--- A tier as seen along the barn: the rail from post to post, the cujes across it end on, and their sartas hanging in a fringe. One
#--- strip TIER wide that repeats, its leaves wrapped across the seam; the level stacks them up the dark and down the barn.
TIER = (800, 190)
TIER_RAIL = 16


def leaf(rnd, x, y, length, width, lean):
    """A tobacco leaf hung by its stem: long, broad in its middle, curling as it dries, its midrib down it and its veins out."""
    tip = [x + lean * length, y + length]
    mid = [x + lean * length * 0.45 + rnd.uniform(-3, 3), y + length * 0.5]
    nx = width / 2
    pts = [[x - 2, y], [mid[0] - nx, mid[1] - length * 0.1], [mid[0] - nx * 0.8, mid[1] + length * 0.2], tip, [mid[0] + nx * 0.9, mid[1] + length * 0.2],
           [mid[0] + nx, mid[1] - length * 0.15], [x + 2, y]]
    ops = [op('form', points=[r1(p) for p in pts], along=[r1([x, y]), r1(mid), r1(tip)], lo=0.12, hi=0.75, width=0.9, fine=True),
           op('outline', points=[r1([x, y]), r1(mid), r1(tip)], closed=False, width=0.7, weight=0.6)]
    for f in (0.3, 0.5, 0.7):
        c = [x + (tip[0] - x) * f, y + length * f]
        ops.append(op('outline', points=[r1(c), r1([c[0] - nx * 0.7, c[1] - length * 0.06])], closed=False, width=0.5, weight=0.4))
    return ops


def tier(seed, paper, fill=1.0):
    """The tier: the rail along the top, the cuje ends on it as ribbed sockets, the leaves below; drawn wrapped so it repeats."""
    rnd = np.random.default_rng(seed)
    w, h = TIER
    leaves = []
    x = 0.0
    while x < w:
        if rnd.random() < fill:
            for _ in range(int(rnd.integers(2, 4))):
                xx = x + rnd.uniform(-5, 5)
                spec = (xx, TIER_RAIL + 10 + rnd.uniform(0, 6), rnd.uniform(110, 165), rnd.uniform(18, 28), rnd.uniform(-0.14, 0.14))
                for dx in (-w, 0, w):
                    if -40 < spec[0] + dx < w + 40:
                        leaves.append((spec[0] + dx,) + spec[1:])
        x += rnd.uniform(9, 16)
    rnd2 = np.random.default_rng(seed + 7)
    ops = []
    for lx, ly, length, width, lean in sorted(leaves, key=lambda l: l[2]):
        ops += leaf(rnd2, lx, ly, length, width, lean)
    #--- Where the fringe is thickest, the shade of the leaves in front on those behind.
    ops.append(op('shadow', points=box(-2, TIER_RAIL + 6, w + 2, TIER_RAIL + 40), edge=[[-2, TIER_RAIL + 6], [w + 2, TIER_RAIL + 6]], reach=34, hi=0.6))
    rail = [op('tube', spine=[[-20, TIER_RAIL], [w + 20, TIER_RAIL]], width=12, style='groove', ribs=0.3, hi=0.7, bands=[0.25, 0.75])]
    for k in range(int(w / 22)):
        rail.append(op('port', at=[11 + k * 22, TIER_RAIL + 8], r=4.5, ribbed=True))
    return [card(w, h, seed, paper, ops), card(w, h, seed + 1, 'bark', rail)]


def post(seed):
    """A horcón inside, floor to roof: a grooved pipe of the machine, two collars, a riveted plate, the fork at its head holding the
    beam; its foot dark in the beaten earth."""
    w, h = 70, 1100
    ops = horcon([[35, h - 4], [36, h * 0.5], [35, 40]], 30, bands=(0.15, 0.55, 0.85), plate=(0.6, 0.75))
    ops += [op('tube', spine=[[35, 60], [10, 6]], width=14, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
            op('tube', spine=[[35, 60], [62, 6]], width=14, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
            op('port', at=[35, h * 0.3], r=8, ribbed=True),
            op('scribble', region=[[8, h - 14], [62, h - 14], [66, h], [4, h]], density=0.8)]
    return [card(w, h, seed, 'brown', ops)]


def sarta(seed, paper):
    """A sarta close in front, hanging from out of the top of the view: the cuje's end, the string, the leaves in a bunch."""
    rnd = np.random.default_rng(seed)
    w, h = 220, 360
    ops = [op('tube', spine=[[-10, 14], [w + 10, 18]], width=16, style='groove', ribs=0.35, hi=0.7, bands=[0.3, 0.7])]
    rnd2 = np.random.default_rng(seed + 3)
    specs = sorted([(rnd.uniform(20, w - 20), 22 + rnd.uniform(0, 8), rnd.uniform(200, 320), rnd.uniform(34, 52), rnd.uniform(-0.12, 0.12)) for _ in range(9)],
                   key=lambda l: l[2])
    for lx, ly, length, width, lean in specs:
        ops += leaf(rnd2, lx, ly, length, width, lean)
    return [card(w, h, seed, paper, ops)]


def plant(seed, tall, flower):
    """A tobacco plant in the vega: broad leaves up a stalk, the lowest yellowing, the stalk a ribbed conduit of the machine, the pink
    flowers on top or topped off."""
    rnd = np.random.default_rng(seed)
    w, h = 300, tall + 40
    foot = [w / 2, h - 8]
    ops = [op('tube', spine=[r1(foot), r1([w / 2 + rnd.uniform(-4, 4), h - tall * 0.5]), r1([w / 2, h - tall])], width=[10, 5], style='groove', ribs=0.5, hi=0.8)]
    rnd2 = np.random.default_rng(seed + 5)
    leaves = []
    for k in range(7):
        f = 0.15 + k * 0.11
        y = h - 8 - tall * f
        side_ = 1 if k % 2 else -1
        length = (1 - f) * 120 + 40
        leaves.append((y, side_, length))
    for y, side_, length in leaves:
        #--- Broad and drooping: out and a little up from the stalk, then down to the tip, widest a third of the way.
        spine = np.array([[w / 2, y], [w / 2 + side_ * length * 0.35, y - length * 0.12], [w / 2 + side_ * length * 0.7, y - length * 0.02],
                          [w / 2 + side_ * length * 0.92, y + length * 0.3]])
        seg = np.diff(spine, axis=0)
        norm = np.array([[-d[1], d[0]] / np.hypot(*d) for d in seg] + [[-seg[-1][1], seg[-1][0]] / np.hypot(*seg[-1])])
        half = np.array([2, 0.5, 0.36, 0.0]) * length * 0.42
        half[0] = 2
        upper = spine + norm * half[:, None]
        lower = spine - norm * half[:, None]
        pts = [r1(q) for q in list(upper) + list(lower[::-1])]
        ops += [op('form', points=pts, along=[r1(q) for q in spine], lo=0.08, hi=0.6, width=1.0, fine=True),
                op('outline', points=[r1(q) for q in spine], closed=False, width=0.7, weight=0.6)]
        for f in (0.35, 0.6, 0.8):
            i = f * 3
            j = int(i)
            c = spine[j] + (spine[min(j + 1, 3)] - spine[j]) * (i - j)
            ops.append(op('outline', points=[r1(c), r1(c + norm[j] * length * 0.12 + [side_ * 4, 0])], closed=False, width=0.5, weight=0.4))
    if flower:
        for _ in range(6):
            fx, fy = w / 2 + rnd2.uniform(-18, 18), h - tall - rnd2.uniform(0, 26)
            ops += [op('outline', points=[r1([w / 2, h - tall + 4]), r1([fx, fy])], closed=False, width=0.8),
                    op('form', points=[r1([fx - 4, fy]), r1([fx, fy - 10]), r1([fx + 4, fy])], lo=0.05, hi=0.4, width=0.8)]
    ops.append(op('scribble', region=[[w / 2 - 30, h - 12], [w / 2 + 30, h - 12], [w / 2 + 40, h], [w / 2 - 40, h]], density=0.7))
    return [card(w, h, seed, 'lime', ops)]


#--- The east end, seen from inside going out and from the vega looking back: the gable cut at his line, its boards up into the dark
#--- over the doorway he walks out of, a horcón each side of it, the guano's eave hanging past it on the day side.
EAST = (200, 1500)
EAST_TOP = GROUND - 1300


def east_end(seed):
    """The gable as a slab of boards and frame over the doorway, its inner face in the barn's dark, a horcón each side of the way out
    and the lintel riveted across them, a ribbed conduit up the frame; on the day side the guano's end hanging down past it."""
    w, h = EAST
    door_top = h - 200 - DOOR_V
    x0, x1 = 40, 112
    wall = [[x0, 0], [x1, 0], [x1, door_top], [x0, door_top]]
    ops = [op('wall', points=wall, grain=90, lo=0.3, hi=0.7), op('courses', points=wall, course=14, angle=90, joints=False, weight=0.7, block=90),
           op('shadow', points=box(x0, 0, x0 + 30, door_top), edge=[[x0, 0], [x0, door_top]], reach=30, hi=0.9),
           op('tube', spine=[[x0 + 22, door_top - 30], [x0 + 24, door_top * 0.5], [x0 + 20, 20]], width=10, style='groove', ribs=0.4, hi=0.75, bands=[0.4]),
           op('shadow', points=box(x0 - 10, door_top + 26, x1 + 10, door_top + 70), edge=[[x0 - 10, door_top + 26], [x1 + 10, door_top + 26]], reach=40, hi=0.8),
           op('form', points=box(x0 - 14, door_top - 4, x1 + 14, door_top + 26), sharp=True, lo=0.25, hi=0.7, angle=0),
           op('rivets', path=[[x0 - 8, door_top + 11], [x1 + 8, door_top + 11]], spacing=14, r=1.3)]
    ops += horcon([[x0 + 4, h - 192], [x0 + 4, door_top - 20]], 24) + horcon([[x1 - 4, h - 192], [x1 - 4, door_top - 20]], 26, plate=(0.3, 0.6))
    thatch = [[x1 - 20, door_top - 420], [w, door_top - 330], [w, door_top - 40], [x1 + 6, door_top - 90]]
    roof = [op('thatch', points=thatch, course=20, angle=78, lo=0.12, hi=0.95, strand=2.2, shag=6, hang=1.6, fringe=26),
            op('shadow', points=[[x1, door_top - 90], [x1 + 30, door_top - 70], [x1 + 30, door_top + 40], [x1, door_top + 26]],
               edge=[[x1, door_top - 90], [x1, door_top + 26]], reach=26, hi=0.6)]
    return [card(w, h, seed, 'gris', ops), card(w, h, seed + 1, 'ocre', roof)]


#--- The barn's odd things (Fabio, 2026-11-24: "too symmetric and homogeneous, the columns look identical and at same distance ... more
#--- unique stuff"): horcones each its own, and what the vegueros leave about the floor.

def foot(w, h, half, density=0.8):
    """The dark where a thing stands in the beaten earth."""
    c = w / 2
    return op('scribble', region=[[c - half, h - 12], [c + half, h - 12], [c + half + 8, h], [c - half - 8, h]], density=density)


def post_crooked(seed):
    """A crooked horcón, thicker, its grain twisting: a knot socket, a split spliced with lashings, one arm of its fork sawn to a stub."""
    w, h = 110, 1100
    spine = [[52, h - 4], [42, h * 0.72], [60, h * 0.45], [50, h * 0.2], [56, 40]]
    ops = horcon(spine, 36, bands=(0.12, 0.8), plate=(0.3, 0.38))
    #--- The splice: lashings wound round where it was split.
    for k in range(6):
        y = h * 0.55 + k * 9
        ops.append(op('outline', points=[[34, y - 5], [76, y + 4]], closed=False, width=1.6, weight=1.0))
    ops += [op('shadow', points=box(30, h * 0.55 - 8, 80, h * 0.55 + 60), edge=[[30, h * 0.55 - 8], [80, h * 0.55 - 8]], reach=30, hi=0.6),
            op('port', at=[44, h * 0.34], r=7, ribbed=True),
            op('tube', spine=[[56, 60], [96, 8]], width=15, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
            op('tube', spine=[[56, 60], [30, 40]], width=14, style='groove', ribs=0.0, hi=0.7),
            foot(w, h, 28)]
    return [card(w, h, seed, 'brown', ops)]


def post_lantern(seed):
    """A thin straight horcón with its bark split down it, a cuje's stub lashed across, and a farol hung from a nail on it, unlit."""
    w, h = 130, 1100
    ops = horcon([[60, h - 4], [61, h * 0.5], [59, 30]], 24, bands=(0.4,))
    ops += [op('outline', points=[[56, h * 0.15], [58, h * 0.32], [55, h * 0.5]], closed=False, width=1.4, weight=1.0),
            op('tube', spine=[[20, h * 0.27], [104, h * 0.27 - 6]], width=9, style='groove', ribs=0.4, hi=0.75, cap='fray'),
            op('outline', points=[[46, h * 0.27 - 8], [74, h * 0.27 + 6], [46, h * 0.27 + 6], [74, h * 0.27 - 8]], closed=False, width=1.4)]
    #--- The farol: a nail, the wire down, the tin hood, the glass with the wick in it, the drip pan.
    nx, ny = 72, h * 0.44
    ops += [op('dot', at=[nx, ny], r=2.2), op('outline', points=[[nx, ny], [nx + 22, ny + 18]], closed=False, width=1.0),
            op('form', points=[[nx + 10, ny + 30], [nx + 22, ny + 18], [nx + 34, ny + 30]], sharp=True, lo=0.4, hi=0.8),
            op('form', points=box(nx + 12, ny + 30, nx + 32, ny + 58), sharp=True, lo=0.02, hi=0.25, angle=90),
            op('outline', points=[[nx + 22, ny + 30], [nx + 22, ny + 58]], closed=False, width=0.8),
            op('port', at=[nx + 22, ny + 48], r=4),
            op('form', points=box(nx + 9, ny + 58, nx + 35, ny + 64), sharp=True, lo=0.4, hi=0.85, angle=0),
            op('shadow', points=box(nx + 4, ny + 64, nx + 40, ny + 92), edge=[[nx + 4, ny + 64], [nx + 40, ny + 64]], reach=24, hi=0.5),
            foot(w, h, 22)]
    return [card(w, h, seed, 'bark', ops)]


def bale(x, y, w, h, rnd):
    """A tercio: a bale of cured leaf wrapped in yagua, the bark's grain along it, two ribbed straps of majagua round it."""
    pts = [[x + 6, y], [x + w - 6, y + 2], [x + w, y + 10], [x + w - 2, y + h - 6], [x + w - 8, y + h], [x + 8, y + h], [x, y + h - 8], [x + 2, y + 8]]
    ops = [op('form', points=[r1(p) for p in pts], angle=4, lo=0.12, hi=0.7, rim=0.4)]
    for k in range(5):
        yy = y + 10 + k * (h - 20) / 4 + rnd.uniform(-3, 3)
        ops.append(op('outline', points=[[x + 8, yy], [x + w * 0.5, yy + rnd.uniform(-2, 2)], [x + w - 8, yy]], closed=False, width=0.7, weight=0.5))
    for f in (0.28, 0.72):
        sx = x + w * f
        ops.append(op('tube', spine=[[sx, y - 2], [sx + 2, y + h + 2]], width=8, style='groove', ribs=0.6, hi=0.7))
    ops.append(op('shadow', points=box(x, y + h * 0.6, x + w, y + h), edge=[[x, y + h], [x + w, y + h]], reach=h * 0.4, hi=0.5))
    return ops


def tercios(seed):
    """Tercios stacked by the wall to go to market: two bales on the floor, one across them, the yagua's ends ragged."""
    rnd = np.random.default_rng(seed)
    w, h = 320, 200
    ops = bale(10, 112, 150, 82, rnd) + bale(158, 116, 150, 78, rnd) + bale(80, 34, 156, 80, rnd)
    ops += [op('shadow', points=box(10, 112, 310, 150), edge=[[80, 112], [236, 112]], reach=34, hi=0.7), foot(w, h, 150, 0.6)]
    return [card(w, h, seed, 'umber', ops)]


def ladder(seed):
    """A ladder of two rough poles and lashed rungs leaned up into the tiers, one rung gone."""
    rnd = np.random.default_rng(seed)
    w, h = 190, 760
    a0, a1, b0, b1 = np.array([24, h - 4]), np.array([128, 8]), np.array([76, h - 4]), np.array([176, 14])
    ops = [op('tube', spine=[r1(a0), r1((a0 + a1) / 2 + [3, 0]), r1(a1)], width=12, style='groove', ribs=0.4, hi=0.8, cap2='fray')]
    for k in range(11):
        if k == 6:
            continue
        f = 0.06 + k * 0.085
        p, q = a0 + (a1 - a0) * f, b0 + (b1 - b0) * (f + rnd.uniform(-0.01, 0.01))
        ops.append(op('tube', spine=[r1(p - [4, 0]), r1(q + [4, 0])], width=7, style='groove', ribs=0.5, hi=0.8))
        ops.append(op('outline', points=[r1(q + [-5, -5]), r1(q + [5, 5])], closed=False, width=1.2))
    ops += [op('tube', spine=[r1(b0), r1((b0 + b1) / 2 - [2, 0]), r1(b1)], width=12, style='groove', ribs=0.4, hi=0.8, bands=[0.5]), foot(w, h, 50, 0.6)]
    return [card(w, h, seed, 'bark', ops)]


def cujes(seed):
    """Cujes not in use, a sheaf of them leaned together against nothing but each other, their ends cut or frayed."""
    rnd = np.random.default_rng(seed)
    w, h = 240, 660
    ops = []
    for k in range(10):
        x0 = 70 + k * 10 + rnd.uniform(-6, 6)
        x1 = 120 + rnd.uniform(-90, 100)
        top = rnd.uniform(8, 90)
        ops.append(op('tube', spine=[[round(x0, 1), h - 4], [round(x1, 1), round(top, 1)]], width=round(rnd.uniform(6, 9), 1), style='groove',
                      ribs=round(rnd.uniform(0.0, 0.5), 2), hi=0.85, **({'cap2': 'fray'} if k % 3 == 0 else {})))
    ops += [op('outline', points=[[82, h * 0.62], [164, h * 0.6], [168, h * 0.64], [80, h * 0.66]], closed=True, width=1.6), foot(w, h, 60, 0.7)]
    return [card(w, h, seed, 'colonial', ops)]


def bench(seed):
    """The escogida's bench: rough boards on forked legs, manojos of cured leaf tied at the stem lying on it and over its edge, a
    taburete beside it with its seat of hide."""
    rnd = np.random.default_rng(seed)
    w, h = 420, 230
    wood = [op('tube', spine=[[40, h - 4], [44, 120]], width=12, style='groove', ribs=0.4, hi=0.8),
            op('tube', spine=[[290, h - 4], [286, 120]], width=12, style='groove', ribs=0.4, hi=0.8),
            op('form', points=box(14, 100, 316, 124), sharp=True, angle=0, lo=0.1, hi=0.55),
            op('outline', points=[[14, 112], [316, 113]], closed=False, width=0.8),
            op('shadow', points=box(14, 124, 316, 170), edge=[[14, 124], [316, 124]], reach=40, hi=0.8),
            op('rivets', path=[[24, 108], [306, 108]], spacing=40, r=1.3)]
    #--- The taburete: four legs, two rungs, the seat.
    for lx in (338, 352, 392, 406):
        wood.append(op('tube', spine=[[lx, h - 4], [lx + (4 if lx < 370 else -4), 150]], width=7, style='groove', ribs=0.3, hi=0.8))
    wood += [op('tube', spine=[[336, h - 40], [408, h - 40]], width=5, ribs=0, hi=0.8),
             op('form', points=[[330, 142], [414, 142], [410, 156], [334, 156]], sharp=True, lo=0.2, hi=0.6, angle=0),
             foot(w, h, 190, 0.5)]
    leaves = []
    rnd2 = np.random.default_rng(seed + 4)
    for k in range(7):
        x = 30 + k * 38 + rnd.uniform(-8, 8)
        for _ in range(3):
            leaves += leaf(rnd2, x + rnd.uniform(-6, 6), 100 + rnd.uniform(-2, 4), rnd.uniform(40, 70), rnd.uniform(12, 18), rnd.uniform(-0.3, 0.3))
        leaves.append(op('form', points=[[x - 9, 88], [x + 9, 88], [x + 5, 104], [x - 5, 104]], lo=0.3, hi=0.8))
    return [card(w, h, seed, 'bark', wood), card(w, h, seed + 1, 'umber', leaves)]


def hammock(seed):
    """A hammock of henequén slung across a bay from two cujes over it, sagging, the cords from its ends fanned to the rings."""
    w, h = 560, 300
    top = [[40, 150], [140, 200], [280, 222], [420, 200], [520, 150]]
    low = [[520, 150], [420, 236], [280, 262], [140, 236], [40, 150]]
    ops = [op('tube', spine=[[10, 10], [w - 10, 14]], width=10, style='groove', ribs=0.4, hi=0.8)]
    for end, sign in ((40, 1), (520, -1)):
        for k in range(6):
            ops.append(op('outline', points=[[end - sign * 30, 14], [end, 150 + (k - 3) * 2]], closed=False, width=0.6, weight=0.5))
        ops.append(op('port', at=[end - sign * 30, 16], r=5))
    ops += [op('form', points=[r1(p) for p in top + low[1:-1]], along=[[40, 150], [280, 240], [520, 150]], lo=0.1, hi=0.6, rim=0.4),
            op('shadow', points=[r1(p) for p in top + low[1:-1]], edge=top, reach=26, hi=0.5)]
    for k in range(9):
        x = 90 + k * 48
        ops.append(op('outline', points=[[x, 200 + 18 * math.sin(math.pi * (x - 40) / 480)], [x + 4, 238 + 22 * math.sin(math.pi * (x - 40) / 480)]],
                      closed=False, width=0.6, weight=0.5))
    return [card(w, h, seed, 'colonial', ops)]


#--- The colgadizo past the east gable (Fabio, 2026-11-25: the end looked abrupt, a flat line): the guano carried on east as a lean-to over
#--- open sides, its eave falling and its end cut on a slant; a tie beam on two horcones, the box hung from it on a rope.
ANNEX = (EAST_X, EAST_X + 1400)
ANNEX_CARD = (1600, 800)
ANNEX_AT = (EAST_X - 60, GROUND - 790)
#--- The tie beam's underside over his line, and where on it the box's rope is tied (world).
BEAM_Y = GROUND - 486
BOX_X = EAST_X + 760


def colgadizo(seed):
    """The lean-to under the guano seen from inside: the thatch's underside over the top, the varas under it, its eave falling east and
    its end cut on a slant up out of the view; the tie beam along it on two horcones; sartas drying from the eave."""
    rnd = np.random.default_rng(seed)
    w, h = ANNEX_CARD
    beam = BEAM_Y - ANNEX_AT[1]
    eave = lambda x: 330 + 120 * (x / 1380)
    #--- The end slants up and out of the view, ragged as the eave is: no straight cut anywhere.
    slant = [[1380 + (w - 1380) * f + rnd.uniform(-14, 14), eave(1380) * (1 - f) + rnd.uniform(-8, 8)] for f in np.linspace(0.08, 0.92, 9)]
    under = [[0, 0], [w, -10]] + slant[::-1] + [[1380, eave(1380)]] + [[x, eave(x) + rnd.uniform(-6, 6)] for x in range(1300, -1, -100)]
    ops = [op('thatch', points=[r1(p) for p in under], course=18, angle=96, lo=0.3, hi=0.95, strand=2.0, shag=7, hang=1.8, fringe=30),
           op('shadow', points=box(0, 0, w, 120), edge=[[0, 0], [w, 0]], reach=120, hi=0.8)]
    #--- The varas under the guano, running down to the eave, frayed past it.
    for x in range(60, 1380, 150):
        x += rnd.uniform(-20, 20)
        ops.append(op('tube', spine=[r1([x - 30, -6]), r1([x + 8, eave(x) + 14])], width=9, style='groove', ribs=0.3, hi=0.75, cap2='fray'))
    #--- The tie beam on its two horcones, collared and riveted, sagging a little.
    ops.append(op('tube', spine=[[20, beam], [760, beam + 5], [1360, beam]], width=18, style='groove', ribs=0.45, hi=0.8, bands=[0.08, 0.5, 0.92]))
    for x, wd in ((640, 30), (1330, 26)):
        ops += horcon([[x, h - 6], [x + rnd.uniform(-4, 4), beam + 200], [x, beam - 30]], wd, plate=(0.5, 0.62))
        ops += [op('tube', spine=[[x, beam - 20], [x - 26, beam - 60]], width=12, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
                op('tube', spine=[[x, beam - 20], [x + 24, beam - 62]], width=12, style='groove', ribs=0.5, hi=0.75, cap2='fray'),
                op('scribble', region=[[x - 26, h - 16], [x + 26, h - 16], [x + 32, h - 2], [x - 32, h - 2]], density=0.8)]
    #--- The knot the box's rope is tied with, lashed round the beam.
    k = BOX_X - ANNEX_AT[0]
    ops += [op('tube', spine=[[k - 12, beam - 12], [k + 12, beam + 12]], width=6, ribs=0.6, hi=0.8),
            op('tube', spine=[[k + 12, beam - 12], [k - 12, beam + 12]], width=6, ribs=0.6, hi=0.8)]
    return [card(w, h, seed, 'ocre', ops, Supersample=2)]


def cajon(seed):
    """A cajón of boards nailed up for the escogida's manojos, a rope tied round it both ways and knotted over the top."""
    rnd = np.random.default_rng(seed)
    w, h = 132, 104
    body = [[4, 10], [w - 4, 8], [w - 2, h - 4], [2, h - 2]]
    ops = [op('wall', points=body, grain=0, lo=0.25, hi=0.6), op('courses', points=body, course=24, angle=0, joints=False, weight=0.8, block=200)]
    for y in (14, h - 12):
        ops.append(op('rivets', path=[[12, y], [w - 12, y]], spacing=22, r=1.6))
    ops += [op('form', points=box(2, 4, 16, h - 2), sharp=True, lo=0.4, hi=0.8, angle=90),
            op('form', points=box(w - 16, 4, w - 2, h - 2), sharp=True, lo=0.4, hi=0.8, angle=90),
            op('shadow', points=box(2, h * 0.55, w - 2, h - 2), edge=[[2, h - 2], [w - 2, h - 2]], reach=h * 0.45, hi=0.6),
            op('outline', points=body, closed=True, width=2.0, curve=False)]
    #--- The rope: round it both ways, the knot on top where it is hung from.
    ops += [op('tube', spine=[[w / 2 + rnd.uniform(-3, 3), 0], [w / 2, h]], width=6, ribs=0.7, hi=0.8),
            op('tube', spine=[[0, h * 0.5], [w, h * 0.52]], width=6, ribs=0.7, hi=0.8),
            op('port', at=[w / 2, 8], r=7, ribbed=True)]
    return [card(w, h, seed, 'brown', ops)]


NOTE = "L9's casa de tabaco on the way to La Mejorana"
DRAWINGS = [
    ('BP946TABACO', NOTE + ': seen as the church is, through one untilted camera west on the vega: the west gable of boards edge on, its great doorway open, the long south side in the guano\'s shade, its vents propped open, the cumbrera frayed.',
     lambda: [roof(9461), side(9462), gable(9463)], {}),
    ('BP947TABACOWALLCUT', NOTE + ": the gable cut through at NEAR, the threshold's band: outer boards, the frame's horcón with its lashings, inner boards dark with smoke, a ribbed conduit.",
     lambda: wall_cut(9471, BAND_W, BAND_TOP, BAND_BOTTOM), {}),
    ('BP948TABACOWALLFACE', NOTE + ": the gable's inner face, the day thin between its boards, stretched across as much as shows.",
     lambda: wall_face(9481, FACE_W, BAND_TOP, BAND_BOTTOM), {}),
    ('BP951TIERGREEN', NOTE + ': a tier inside, the leaves green: the rail, the cuje ends as ribbed sockets, the sartas in a fringe. Repeats.',
     lambda: tier(9511, 'lime'), {'Mipmaps': True}),
    ('BP952TIERYELLOW', NOTE + ': a tier inside, the leaves yellowing. Repeats.', lambda: tier(9521, 'colonial'), {'Mipmaps': True}),
    ('BP953TIERBROWN', NOTE + ': a tier inside, the leaves cured brown. Repeats.', lambda: tier(9531, 'umber'), {'Mipmaps': True}),
    ('BP954HORCON', NOTE + ': a horcón inside, floor to roof, forked at its head; collars and a riveted plate.', lambda: post(9541), {'Mipmaps': True}),
    ('BP955SARTA', NOTE + ': a sarta close in front, hanging from the top of the view, the leaves yellowing.', lambda: sarta(9551, 'colonial'), {}),
    ('BP956SARTAB', NOTE + ': a sarta close in front, the leaves cured brown.', lambda: sarta(9561, 'umber'), {}),
    ('BP957TABACOPLANT', NOTE + ': a tobacco plant in the vega, in flower.', lambda: plant(9571, 190, True), {'Mipmaps': True}),
    ('BP958TABACOPLANTB', NOTE + ': a tobacco plant in the vega, topped, lower.', lambda: plant(9581, 150, False), {'Mipmaps': True}),
    ('BP949TABACOEAST', NOTE + ': the east gable cut at his line, the doorway out, the guano\'s eave past it.', lambda: east_end(9491), {}),
    ('BP1004HORCONB', NOTE + ': a crooked horcón inside, thicker, spliced with lashings, one arm of its fork sawn off.', lambda: post_crooked(10041),
     {'Mipmaps': True}),
    ('BP1005HORCONC', NOTE + ': a thin horcón inside, its bark split, a cuje stub lashed across it, a farol on a nail.', lambda: post_lantern(10051),
     {'Mipmaps': True}),
    ('BP1006TERCIOS', NOTE + ': tercios stacked on the floor, bales of cured leaf in yagua tied with majagua.', lambda: tercios(10061), {}),
    ('BP1007ESCALERA', NOTE + ': a ladder of poles leaned up into the tiers, a rung gone.', lambda: ladder(10071), {}),
    ('BP1008CUJES', NOTE + ': a sheaf of spare cujes leaned together on the floor.', lambda: cujes(10081), {}),
    ('BP1009BANCO', NOTE + ': the escogida\'s bench with manojos on it, a taburete beside it.', lambda: bench(10091), {}),
    ('BP1010HAMACA', NOTE + ': a hammock slung across a bay from a cuje over it.', lambda: hammock(10101), {}),
    ('BP1011TIERSPARSE', NOTE + ': a tier half taken down, the leaves cured brown, gaps along the rail. Repeats.', lambda: tier(10111, 'umber', 0.45),
     {'Mipmaps': True}),
    ('BP1012COLGADIZO', NOTE + ': the colgadizo past the east gable from inside, its guano falling east to a slanted end, the tie beam on two horcones.',
     lambda: colgadizo(10121), {}),
    ('BP1013CAJON', NOTE + ': a cajón of boards roped both ways, hung from the colgadizo\'s beam till it falls.', lambda: cajon(10131), {}),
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
    """NEAR_PLATE from the baked house: rerun after BP946 is redrawn."""
    from PIL import Image
    images = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
    import pictures
    a = np.asarray(Image.open(pictures.place('BP946TABACO.png')).convert('RGBA')).copy()
    a[:NEAR_TOP - FRONT_AT[1]] = 0
    a[:, :NEAR_X - FRONT_AT[0]] = 0
    Image.fromarray(a, 'RGBA').save(pictures.place(NEAR_PLATE + '.png'))
    print('wrote', NEAR_PLATE)


if __name__ == '__main__':
    if sys.argv[1:] == ['--near']:
        near_plate()
    else:
        build(set(sys.argv[1:]))
