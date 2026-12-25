"""The casa de calderas at L5's ingenio seen as L2's church is (Fabio, 2026-11-20: "apply the same 3D approach and entrance/cross-view
band/sweep beat we have for the church in L2 to the refinery"): through one camera standing west on the batey, looking straight along
his way with no tilt (church.py's lens, buildings-through-a-lens). The west gable is edge on to his way and falls away to its far
corner, the loft opening he leaps into off the hoist rope in it, the hoist beam out over the rope; past the near corner the long south
wall faces the view flat, in shade, and runs out of the frame east; its tiled roof is seen from above, the ventilator along the ridge,
the chimney behind. Going in, the threshold's band is the gable cut through (wall_cut) and its inner face (wall_face).

A point is (s, v, t): s along the gable from the opening's middle (far negative, near positive), v up from the batey's ground, t east
along his way; pixels at the opening. The level reads its numbers from here (tools/levels/l7_ingenio.py). Run:
    py tools/ballpen/casa.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
    py tools/ballpen/casa.py --near        (after BP875 is rebaked)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from countryside import boxd, plain
from ingenio import op, box, brick_patch, GROUND, WALL_W, WALL_T, SILL, WIN_TOP, PIVOT
from church import D, S, PERSP_F, CAM_T, PERSP_TILT, chunk, twice

#--- The gable's outer face on his line is the west wall (WALL_W); its far corner SF, its near SN; the eaves EAVE over the batey, the
#--- ridge RIDGE over the gable's middle; the south wall from the near corner east SOUTH_T, past where any view from the batey reaches.
SF, SN = -520, 300
EAVE, RIDGE = 670, 920
MID = (SF + SN) / 2
SOUTH_T = 1500
#--- The loft opening in the gable, centred on his line: OPEN_S across, from the sill (his landing, SILL) to the lintel (WIN_TOP).
OPEN_S = 120
SILL_V, LINTEL_V = GROUND - SILL, GROUND - WIN_TOP
#--- The ventilator along the ridge: its south face at VENT_S, VENT_H tall, its own roof back to the ridge line.
VENT_S, VENT_H = MID + 80, 70
#--- The chimney behind the building, out of its north side: where it stands, its foot's and crown's breadth, its crown.
CHIMNEY = (-1000, 1500)
CHIMNEY_W, CHIMNEY_TOP = (130, 80), 1720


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
    """The eye's height over the foot that runs the gable's foot at the plane's slant, as the church's does."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w = _camera(mid)
        a, b = w(-100, 0), w(100, 0)
        lo, hi = (mid, hi) if (b[1] - a[1]) / (b[0] - a[0]) < S / D else (lo, mid)
    return (lo + hi) / 2


EYE = _eye()
_WORLD = _camera(EYE)
_EDGE = [_WORLD(SF - 30, 0), _WORLD(SF, RIDGE), _WORLD(*CHIMNEY[:1], CHIMNEY_TOP + 40, CHIMNEY[1]), _WORLD(SN + 60, 0, SOUTH_T),
         _WORLD(SN + 40, EAVE + 40, SOUTH_T)]
FRONT_AT = (math.floor(min(p[0] for p in _EDGE)) - 20, math.floor(min(p[1] for p in _EDGE)) - 20)
FRONT_W, FRONT_H = math.ceil(max(p[0] for p in _EDGE)) + 20 - FRONT_AT[0], 860 - FRONT_AT[1]


def world(s, v, t=0.0):
    return _WORLD(s, v, t)


def W(s, v, t=0.0):
    """A point of the casa in its picture."""
    x, y = _WORLD(s, v, t)
    return r1([x - FRONT_AT[0], y - FRONT_AT[1]])


def quad(s0, s1, v0, v1, t=0.0):
    """A box on the gable (or t behind its face)."""
    return [W(s0, v0, t), W(s1, v0, t), W(s1, v1, t), W(s0, v1, t)]


def south(t, v, s=SN):
    """A point on the south wall, t east of the near corner, or on something standing out of it to s."""
    return W(s, v, t)


def sbox(t0, t1, v0, v1, s=SN):
    return [south(t0, v0, s), south(t1, v0, s), south(t1, v1, s), south(t0, v1, s)]


def gable_v(s):
    """The gable's top at s: the eaves at its corners, the ridge over its middle."""
    return EAVE + (RIDGE - EAVE) * (1 - abs(s - MID) / (MID - SF))


def card(W_, H_, seed, paper, ops, **kw):
    return dict(Size=[W_, H_], Seed=seed, Paper=paper, Ops=ops, **kw)


def coursed(rnd, s0, s1, v0, v1, course=18, block=(40, 70), t=0.0, weight=0.3):
    """Brick courses on the gable between s0 and s1, v0 and v1, each drawn in the perspective, the joints staggered."""
    out = []
    v, k = v0, 0
    while v < v1 - 4:
        top = min(v + course, v1)
        if top < v1:
            out.append(op('outline', points=[W(s0, top, t), W(s1, top, t)], closed=False, width=0.7, weight=weight))
        s = s0 + rnd.uniform(0, block[0])
        while s < s1 - 10:
            out.append(op('outline', points=[W(s, v + 1, t), W(s, top - 1, t)], closed=False, width=0.7, weight=weight * 0.8))
            s += rnd.uniform(*block)
        v, k = top, k + 1
    return out


def patch(rnd, s, v, ws, hv):
    """Where the lime has come off the gable: a ragged patch of the brick under it, its courses in the perspective."""
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    rim = [W(s + math.cos(q) * ws / 2 * rnd.uniform(0.7, 1.1), v + math.sin(q) * hv / 2 * rnd.uniform(0.7, 1.1)) for q in a]
    ops = [op('hatch', region=rim, lo=0.14, hi=0.38, spacing=3.0, angle=20)]
    for k in range(-3, 4):
        vv = v + k * 9
        if abs(k * 9) < hv / 2 - 3:
            half = ws / 2 * math.sqrt(max(0.0, 1 - (k * 9 / (hv / 2)) ** 2)) * 0.85
            ops.append(op('outline', points=[W(s - half, vv), W(s + half, vv)], closed=False, width=0.7, weight=0.55))
    return ops


def stain(rnd, s, v, length, w):
    """A damp run down the lime from a ledge on the gable, narrowing as it goes."""
    return op('hatch', region=[W(s - w / 2, v), W(s + w / 2, v), W(s + w * 0.1, v - length), W(s - w * 0.1, v - length)],
              angle=90 + rnd.uniform(-3, 3), spacing=2.4, lo=0.12, hi=0.36, length=[16, 40])


#--- The gable, the roof and the chimney --------------------------------------------------------------------------------------------

def chimney(seed):
    """The boiling house's brick chimney behind the roof, tapering, coursed, a band near its crown, its shadow side darker."""
    rnd = np.random.default_rng(seed)
    cs, ct = CHIMNEY
    w0, w1 = CHIMNEY_W
    foot = RIDGE - 120
    body = [W(cs, foot, ct - w0 / 2), W(cs, CHIMNEY_TOP, ct - w1 / 2), W(cs, CHIMNEY_TOP, ct + w1 / 2), W(cs, foot, ct + w0 / 2)]
    ops = [op('form', points=body, sharp=True, fine=True, lo=0.16, hi=0.55, along=[W(cs, CHIMNEY_TOP, ct), W(cs, foot, ct)]),
           op('courses', points=body, course=10, block=26, weight=0.4)]
    for v0 in (CHIMNEY_TOP - 70, CHIMNEY_TOP - 6):
        ops.append(op('form', points=[W(cs, v0, ct - w1 / 2 - 8), W(cs, v0, ct + w1 / 2 + 8), W(cs, v0 + 14, ct + w1 / 2 + 8), W(cs, v0 + 14, ct - w1 / 2 - 8)],
                      sharp=True, lo=0.3, hi=0.8))
    for _ in range(3):
        ops.append(op('dot', at=r1(W(cs, rnd.uniform(foot + 200, CHIMNEY_TOP - 100), ct + rnd.uniform(-20, 20))), r=1.2))
    return card(FRONT_W, FRONT_H, seed, 'brown', ops, Supersample=2)


def roof(seed):
    """The south slope of the roof, seen from above from so far back, its tiles running up it, the eave's board, the ventilator along the
    ridge with its louvres and its own little roof; and on the gable's far side the verge."""
    t1 = SOUTH_T + 1200
    eave = [south(-24, EAVE - 6, SN + 24), south(t1, EAVE - 6, SN + 24)]
    ridge = [W(MID, RIDGE, -10), W(MID, RIDGE, t1)]
    slope = [eave[0], eave[1], ridge[1], ridge[0]]
    ops = [op('tiles', points=slope, width=12, angle=90, hi=0.72),
           op('shadow', points=[ridge[0], ridge[1], r1([ridge[1][0], ridge[1][1] + 40]), r1([ridge[0][0], ridge[0][1] + 40])], edge=ridge, reach=40, hi=0.55),
           op('outline', points=ridge, closed=False, width=2.0)]
    #--- Zinc sheets nailed over broken tiles here and there.
    rnd = np.random.default_rng(seed)
    for t in (260, 640, 1080):
        a, b = t + rnd.uniform(-30, 30), t + rnd.uniform(110, 170)
        v0 = rnd.uniform(0.2, 0.6)
        lo = [W(SN + 24 + (MID - SN - 24) * v0, EAVE + (RIDGE - EAVE) * v0, a), W(SN + 24 + (MID - SN - 24) * v0, EAVE + (RIDGE - EAVE) * v0, b)]
        v1 = v0 + 0.18
        hi = [W(SN + 24 + (MID - SN - 24) * v1, EAVE + (RIDGE - EAVE) * v1, b), W(SN + 24 + (MID - SN - 24) * v1, EAVE + (RIDGE - EAVE) * v1, a)]
        ops += [op('form', points=lo + hi, sharp=True, lo=0.04, hi=0.3, angle=4), op('rivets', path=[r1([lo[0][0] + 6, lo[0][1] - 4]), r1([lo[1][0] - 6, lo[1][1] - 4])], spacing=14, r=1.1)]
    #--- The eave's board under the tiles' lip, and its shade on the wall.
    board = [south(-24, EAVE - 6, SN + 24), south(t1, EAVE - 6, SN + 24), south(t1, EAVE - 26, SN + 24), south(-24, EAVE - 26, SN + 24)]
    ops += [op('form', points=board, sharp=True, lo=0.25, hi=0.7, angle=0), op('outline', points=[board[0], board[1]], closed=False, width=2.2)]
    return card(FRONT_W, FRONT_H, seed, 'rust', ops, Supersample=2)


def ventilator(seed):
    """The ventilator along the ridge: its south face of louvres between posts, its own tiled roof, its boarded west end over the apex."""
    t1 = SOUTH_T + 1200
    ops = []
    vs, vh = VENT_S, VENT_H
    face_ = [W(vs, RIDGE - 10, 0), W(vs, RIDGE - 10, t1), W(vs, RIDGE + vh, t1), W(vs, RIDGE + vh, 0)]
    ops.append(op('form', points=face_, sharp=True, lo=0.3, hi=0.7, angle=0))
    t = 0
    while t < t1:
        ops.append(op('outline', points=[W(vs, RIDGE - 8, t), W(vs, RIDGE + vh - 2, t)], closed=False, width=1.8))
        for v in np.arange(RIDGE + 2, RIDGE + vh - 4, 10):
            ops.append(op('outline', points=[W(vs, v, t + 4), W(vs, v, t + 76)], closed=False, width=1.1, weight=0.9))
        t += 80
    top = [W(vs + 16, RIDGE + vh, -14), W(vs + 16, RIDGE + vh, t1), W(MID - 40, RIDGE + vh + 26, t1), W(MID - 40, RIDGE + vh + 26, -14)]
    ops += [op('tiles', points=top, width=10, angle=90, hi=0.7), op('outline', points=[top[0], top[1]], closed=False, width=2.0)]
    #--- Its west end over the gable's apex, boarded, under its own little gable.
    north = 2 * MID - vs
    end = [W(north, RIDGE - 10), W(vs, RIDGE - 10), W(vs, RIDGE + vh), W(MID, RIDGE + vh + 30), W(north, RIDGE + vh)]
    ops += [op('form', points=end, sharp=True, lo=0.08, hi=0.4, angle=90), op('outline', points=end, closed=True, width=2.0, curve=False)]
    return card(FRONT_W, FRONT_H, seed, 'bark', ops, Supersample=2)


def gable(seed):
    """The west gable in lime over brick, lit from the batey: the loft opening with its shutter swung back, the hoist beam out over the
    rope on its knee brace, the block, quoins at both corners, brick showing where the lime is off, damp up from the foot, the tiles'
    verge along its top."""
    rnd = np.random.default_rng(seed)
    o = OPEN_S / 2
    outline_ = [W(SF, 0), W(SN, 0), W(SN, EAVE), W(MID, RIDGE), W(SF, EAVE)]
    ops = [op('wall', points=outline_, grain=0, lo=0.02, hi=0.26, base=50)]
    ops += coursed(rnd, SF + 4, SN - 4, 0, 60, course=16, weight=0.4)
    for _ in range(6):
        s, v = rnd.uniform(SF + 60, SN - 60), rnd.uniform(90, EAVE - 40)
        if not (-o - 50 < s < o + 50 and SILL_V - 40 < v < LINTEL_V + 60):
            ops += patch(rnd, s, v, rnd.uniform(50, 90), rnd.uniform(34, 56))
    #--- The damp risen at the foot.
    wave = [W(s, 46 + 22 * math.sin(s / 41.0) + rnd.uniform(-6, 6)) for s in np.linspace(SF, SN, 40)]
    ops.append(op('hatch', region=wave + [W(SN, 0), W(SF, 0)], angle=75, spacing=2.4, lo=0.25, hi=0.55))
    #--- Quoins down both corners, long and short.
    for s0, sign in ((SF, 1), (SN, -1)):
        for k, v in enumerate(range(12, EAVE - 30, 34)):
            w = 46 if k % 2 else 28
            ops.append(op('form', points=quad(s0, s0 + sign * w, v, v + 30), sharp=True, lo=0.04, hi=0.22))
    #--- Stains run down from the verge.
    for _ in range(10):
        s = rnd.uniform(SF + 30, SN - 30)
        ops.append(stain(rnd, s, gable_v(s) - 14, rnd.uniform(60, 220), rnd.uniform(10, 26)))
    #--- The verge: the tiles' ends along the gable's top, a little proud of the face, dark under.
    for a, b in ((SF - 20, MID), (MID, SN + 24)):
        va, vb = gable_v(a), gable_v(b)
        strip = [W(a, va - 6, -6), W(b, vb - 6, -6), W(b, vb + 16, -6), W(a, va + 16, -6)]
        ops += [op('form', points=strip, sharp=True, lo=0.3, hi=0.75), op('outline', points=[strip[3], strip[2]], closed=False, width=2.2),
                op('shadow', points=[W(a, va - 6), W(b, vb - 6), W(b, vb - 30), W(a, va - 30)], edge=[W(a, va - 6), W(b, vb - 6)], reach=22, hi=0.6)]
    #--- The loft opening: dark, the far jamb's reveal lit, the sill's top, the lintel; the shutter swung back flat on the far side.
    hole = quad(-o, o, SILL_V, LINTEL_V)
    reveal = [W(-o, SILL_V, 0), W(-o, SILL_V, WALL_T), W(-o, LINTEL_V, WALL_T), W(-o, LINTEL_V, 0)]
    sill = [W(-o, SILL_V, 0), W(o, SILL_V, 0), W(o, SILL_V, WALL_T), W(-o, SILL_V, WALL_T)]
    ops += [op('form', points=hole, sharp=True, lo=0.8, hi=1.0, passes=4, spacing=2.2, angle=80),
            op('form', points=reveal, sharp=True, lo=0.1, hi=0.42, angle=4), op('form', points=sill, sharp=True, lo=0.05, hi=0.3, angle=0),
            op('outline', points=hole, closed=True, width=2.2, curve=False)]
    ops += [op('form', points=quad(-o - 10, o + 10, LINTEL_V, LINTEL_V + 18), sharp=True, lo=0.2, hi=0.6),
            op('rivets', path=[W(-o - 4, LINTEL_V + 9), W(o + 4, LINTEL_V + 9)], spacing=14, r=1.2),
            op('form', points=quad(-o - 8, o + 8, SILL_V - 14, SILL_V), sharp=True, lo=0.18, hi=0.55)]
    leaf = quad(-o - OPEN_S + 6, -o - 4, SILL_V + 6, LINTEL_V - 6, -5)
    ops += [op('form', points=leaf, sharp=True, lo=0.1, hi=0.42, angle=90)]
    for f in np.linspace(0.12, 0.88, 6):
        s = -o - OPEN_S + 6 + (OPEN_S - 10) * f
        ops.append(op('outline', points=[W(s, SILL_V + 8, -5), W(s, LINTEL_V - 8, -5)], closed=False, width=0.8, weight=0.7))
    for v in (SILL_V + 40, LINTEL_V - 40):
        ops += [op('outline', points=[W(-o - OPEN_S + 10, v, -5), W(-o - 2, v, -5)], closed=False, width=1.6),
                op('rivets', path=[W(-o - OPEN_S + 14, v, -5), W(-o - 6, v, -5)], spacing=10, r=1.1)]
    #--- The hoist beam out over the rope, its near side and its end, the knee brace under it to the wall, the block and the pivot.
    px, py = PIVOT
    bv0, bv1, bt = GROUND - py + 22, GROUND - py + 46, PIVOT[0] - WALL_W - 34
    ops += [op('form', points=[W(10, bv0, bt), W(10, bv0, 0), W(10, bv1, 0), W(10, bv1, bt)], sharp=True, lo=0.2, hi=0.7, angle=0),
            op('form', points=[W(-10, bv0, bt), W(10, bv0, bt), W(10, bv1, bt), W(-10, bv1, bt)], sharp=True, lo=0.1, hi=0.4),
            op('tube', spine=[W(10, bv0 + 2, bt + 20), W(10, bv0 - 60, -4), W(10, bv0 - 74, 0)], width=11, style='groove', ribs=0.5, hi=0.7),
            op('rivets', path=[W(10, bv1 - 6, bt + 6), W(10, bv1 - 6, -4)], spacing=16, r=1.4)]
    ops += [op('form', points=[W(0, bv0, -53), W(0, bv0, -43), W(0, bv0 - 12, -43), W(0, bv0 - 12, -53)], sharp=True, lo=0.4, hi=0.9),
            op('port', at=W(0, GROUND - py + 9, px - WALL_W), r=10, ribbed=True)]
    #--- The steam pipe out of the gable near the corner and down it into the ground, banded, a ribbed socket where it leaves the brick.
    ops += [op('tube', spine=[W(SN - 70, EAVE - 160, -10), W(SN - 72, 300, -10), W(SN - 70, -4, -10)], width=18, style='groove', bands=[0.3, 0.7], hi=0.8),
            op('port', at=W(SN - 70, EAVE - 154, -12), r=13, ribbed=True)]
    return card(FRONT_W, FRONT_H, seed, 'papel', ops, Supersample=2)


def south_wall(seed):
    """The long south wall facing the view, lime gone grey in shade: quoins at the near corner, tall louvred windows, the main door
    under its segmental arch, planked and barred, brick showing where the lime is off, the damp at its foot, a string course at the
    loft's floor."""
    rnd = np.random.default_rng(seed)
    end = SOUTH_T + 200
    k = abs(south(0, 100)[1] - south(0, 0)[1]) / 100.0
    top, foot = south(-2, EAVE - 24), south(end, -2)
    ops = [op('wall', points=sbox(0, end, 0, EAVE - 26), grain=0, lo=0.2, hi=0.46, base=70),
           op('hatch', region=boxd(top[0], top[1], foot[0], foot[1]), lo=0.22, hi=0.46, spacing=2.6, angle=68)]
    for _ in range(7):
        a = south(rnd.uniform(60, end - 60), rnd.uniform(90, EAVE - 90))
        ops += brick_patch(rnd, a[0], a[1], rnd.uniform(70, 120) * k, rnd.uniform(40, 70) * k)
    #--- The string course along the loft's floor, the shade it casts.
    ops += [op('shadow', points=sbox(0, end, STRING - 26, STRING - 6), edge=[south(0, STRING - 6), south(end, STRING - 6)], reach=14, hi=0.6),
            op('form', points=sbox(0, end, STRING - 6, STRING + 10), sharp=True, lo=0.22, hi=0.55)]
    #--- The tall windows, louvred, under round arches, their sills; the door.
    for m in WINDOWS:
        a, b = south(m - 50, 560), south(m + 50, 300)
        ops.append(op('opening', at=r1(a), size=[round(b[0] - a[0]), round(b[1] - a[1])], arch='round', depth=12, louvers=12))
        ops.append(op('form', points=sbox(m - 58, m + 58, 284, 300), sharp=True, lo=0.15, hi=0.5))
    a, b = south(DOOR_T - 90, 300), south(DOOR_T + 90, 0)
    ops += [op('opening', at=r1(a), size=[round(b[0] - a[0]), round(b[1] - a[1])], arch='segment', depth=14, door=True, plank=12),
            op('form', points=sbox(DOOR_T - 96, DOOR_T + 96, 140, 156), sharp=True, lo=0.4, hi=0.9),
            op('rivets', path=[south(DOOR_T - 88, 148), south(DOOR_T + 88, 148)], spacing=18, r=1.6)]
    #--- The damp risen at the foot; the shade under the eave.
    wave = [south(t, 60 + 26 * math.sin(t / 61.0) + rnd.uniform(-8, 8)) for t in np.linspace(0, end, 50)]
    ops += [op('hatch', region=wave + [south(end, 0), south(0, 0)], angle=75, spacing=2.6, lo=0.12, hi=0.34),
            op('shadow', points=sbox(0, end, EAVE - 110, EAVE - 26), edge=[south(0, EAVE - 26), south(end, EAVE - 26)], reach=60, hi=0.8)]
    #--- Quoins down the near corner, turned toward the view.
    for i, v in enumerate(range(12, EAVE - 40, 34)):
        ops.append(op('form', points=sbox(0, 46 if i % 2 else 28, v, v + 30), sharp=True, lo=0.12, hi=0.4))
    ops.append(op('outline', points=[south(0, 0), south(0, EAVE - 26)], closed=False, width=2.2))
    return card(FRONT_W, FRONT_H, seed, 'gris', ops, Supersample=2)


#--- Along the south wall: the string course at the loft's floor (level with it at the near corner, where the band rests), the windows, the door.
STRING = 419
WINDOWS = (190, 560, 1180)
DOOR_T = 860


#--- The gable cut through, the threshold's band ---------------------------------------------------------------------------------------
#--- As the church's (Fabio, 2026-11-20, game refs/wall images.jpg), in the casa's own masonry: from the batey in, the lime render, a
#--- brick facing, the rubble core of the 1850s wall, the brick lining, the soot-black plaster of the mill hall; the loft's floor beam let
#--- into its inner half at the floor's height, an iron tie through it under the eaves with its anchor plate outside, a steam pipe of his
#--- ribbed kind through the core. Cut at NEAR, BAND_W across; the wall seen at his line is BAND_W / NEAR thick.
NEAR = 1.3
BAND_W = 84
THICK = round(BAND_W / NEAR, 2)
BAND_TOP, BAND_BOTTOM = -760, 900
LAYERS = (0.0, 0.08, 0.30, 0.68, 0.88, 1.0)
FACE_W = 220
#--- Where the band rests as he crosses: on the south wall where the gable's inner face meets it.
BAND_REST = round(world(SN, 0, THICK)[0])


def wall_cut(seed, w, top, bottom):
    """The slice w wide from world y top to bottom, its layers upright all the way down, lit from the batey's side."""
    rnd = np.random.default_rng(seed)
    H = bottom - top
    xs = [round(w * f) for f in LAYERS]
    #--- The core: rubble and broken brick packed in lime.
    a, b = xs[2], xs[3]
    core = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.3, hi=0.6, passes=2, angle=84)]
    room = (b - a) / 2.0
    for _ in range(int(H * (b - a) / 420)):
        r = rnd.uniform(0.3, 0.8) * room
        core += chunk(rnd, rnd.uniform(a + r * 0.8, b - r * 0.8), rnd.uniform(r, H - r), r, flat=rnd.uniform(0.5, 0.9), lo=0.1, hi=0.45)
    cards = [card(w, H, seed, 'bark', core)]
    #--- Brick facing and lining, header and stretcher, the facing lit, the lining darker.
    for k, (i, paper, lo) in enumerate(((1, 'brickcut', 0.12), (3, 'brickdark', 0.3))):
        a, b = xs[i], xs[i + 1]
        cards.append(card(w, H, seed + 1 + k, paper, [op('fill', points=boxd(a, 0, b, H)),
                                                       op('form', points=box(a, 0, b, H), sharp=True, lo=lo, hi=0.55, passes=2, angle=86),
                                                       op('courses', points=box(a, 0, b, H), course=11, block=max(8, (b - a) // 2), weight=0.7)]))
    #--- The render outside, pale; the plaster inside, blackened by the furnaces' soot.
    a, b = xs[0], xs[1]
    skin = [op('fill', points=boxd(a, 0, b, H)), op('form', points=box(a, 0, b, H), sharp=True, lo=0.04, hi=0.26, angle=90)]
    for _ in range(int(H / 150)):
        y = rnd.uniform(20, H - 40)
        skin.append(op('outline', points=[[a, y], [b, y + rnd.uniform(2, 7)]], closed=False, width=0.8, weight=0.6))
    cards.append(card(w, H, seed + 3, 'papel', skin))
    a, b = xs[4], xs[5]
    cards.append(card(w, H, seed + 4, 'gris', [op('fill', points=boxd(a, 0, b, H)), op('hatch', region=boxd(a, 0, b, H), lo=0.5, hi=0.85, passes=3, angle=88)]))
    #--- The joins between the layers, firm, each casting a little shade on the next one in.
    joins = []
    for x in xs[1:-1]:
        joins += [op('shadow', points=box(x, 0, x + 6, H), edge=[[x, 0], [x, H]], reach=6, hi=0.7), op('outline', points=[[x, 0], [x, H]], closed=False, width=1.8)]
    joins += [op('outline', points=[[0.6, 0], [0.6, H]], closed=False, width=1.4), op('outline', points=[[w - 0.6, 0], [w - 0.6, H]], closed=False, width=2.2)]
    cards.append(card(w, H, seed + 5, 'papel', joins))
    #--- The loft's floor beam let into the inner half, level with the string course where the band rests: its end grain, its strap.
    y0, y1 = (world(SN, v, THICK)[1] - top for v in (STRING + 10, STRING - 26))
    cards.append(card(w, H, seed + 6, 'brown', beam_end(rnd, xs[2] + 4, w, y0, y1)))
    #--- The iron tie under the eaves, its anchor plate on the render.
    yt = world(SN, EAVE - 70, THICK)[1] - top
    cards.append(card(w, H, seed + 7, 'negro', [op('form', points=box(0, yt - 3, w - 2, yt + 3), sharp=True, lo=0.5, hi=0.9, angle=0),
                                                 op('form', points=box(0, yt - 22, 6, yt + 22), sharp=True, lo=0.4, hi=0.85),
                                                 op('rivets', path=[[3, yt - 16], [3, yt + 16]], spacing=16, r=1.3)], Light=(-0.6, -0.8)))
    #--- His ribbed steam pipe through the core under the beam.
    cards.append(twice(w, H, seed + 8, 'jamb', pipe(xs, y1)))
    #--- Darker up into the roof's shade.
    dark = world(SN, EAVE - 40, THICK)[1] - top
    cards.append(card(w, H, seed + 9, 'papel', [op('hatch', region=boxd(-2, -2, w + 2, dark), angle=84, lo=0.45, hi=0.75, passes=2),
                                                op('shadow', points=box(0, dark - 2, w, dark + 60), edge=[[0, dark - 2], [w, dark - 2]], reach=60, hi=0.7)]))
    return cards


def beam_end(rnd, x0, w, y0, y1):
    """A squared timber's end let into the wall from x0 to the inner face, y0 to y1: rings round its heart, checks, an iron strap."""
    cx, cy = (x0 + w) / 2 + 6, (y0 + y1) / 2
    ops = [op('shadow', points=box(x0, y1, w, y1 + 10), edge=[[x0, y1], [w, y1]], reach=10, hi=0.85),
           op('fill', points=boxd(x0, y0, w, y1)), op('form', points=box(x0, y0, w, y1), sharp=True, lo=0.08, hi=0.4, passes=2)]
    for r in np.arange(4, (y1 - y0) * 0.8, 4.5):
        pts = [[cx + math.cos(a) * r * rnd.uniform(0.95, 1.05), cy + math.sin(a) * r * 0.9] for a in np.linspace(0, 2 * math.pi, 20)]
        pts = [[min(max(px, x0 + 1), w - 1), min(max(py, y0 + 1), y1 - 1)] for px, py in pts]
        ops.append(op('outline', points=pts, closed=True, width=0.6, weight=0.5))
    ops += [op('outline', points=[[cx, cy], [cx + 3, y0 + 2]], closed=False, width=1.0), op('outline', points=[[cx - 2, cy], [x0 + 2, cy + 4]], closed=False, width=0.9),
            op('form', points=box(x0 + 2, y0 + 3, x0 + 8, y1 - 3), sharp=True, lo=0.5, hi=0.9), op('rivets', path=[[x0 + 5, y0 + 7], [x0 + 5, y1 - 7]], spacing=12, r=1.1),
            op('outline', points=[[x0, y0], [w, y0]], closed=False, width=2.0), op('outline', points=[[x0, y1], [w, y1]], closed=False, width=2.4)]
    return ops


def pipe(xs, y):
    """A steam pipe through the core under the beam (y), down out of the facing and into the lining, drawn at twice the size, its shade on the core."""
    a, b = xs[2], xs[3]
    spine = [[a - 4, y + 90], [a + 12, y + 150], [b - 12, y + 230], [b + 10, y + 280]]
    s2, wd = [[2 * px, 2 * py] for px, py in spine], 15
    return [op('shadow', points=[[px + 2 * wd * 0.2, py + 2 * wd * 0.9] for px, py in s2] + [[px - 2 * wd * 0.3, py + 2 * wd * 0.1] for px, py in s2[::-1]],
               edge=[[px, py + wd] for px, py in s2], reach=2 * wd * 0.8, hi=0.8, sharp=False),
            op('tube', spine=s2, width=2 * wd, style='groove', ribs=0.3, cap='socket', cap2='fray', bands=[0.2, 0.8], hi=0.95)]


def wall_face(seed, w, top, bottom):
    """The gable's inner face from the cut (left) back to his line (right): plaster blackened by the mill's soot, strokes along the run,
    darker toward the hall, cracks."""
    rnd = np.random.default_rng(seed)
    H = bottom - top
    ops = [op('fill', points=boxd(0, 0, w, H)), op('hatch', region=boxd(-2, -2, w + 2, H + 2), lo=0.2, hi=0.55, spacing=2.6, angle=2.0),
           op('shadow', points=box(0, 0, w, H), edge=[[w, 0], [w, H]], reach=w * 0.95, hi=0.9)]
    for _ in range(int(H / 80)):
        y, x = rnd.uniform(10, H - 10), rnd.uniform(0, w * 0.6)
        ops.append(op('outline', points=[[x, y], [x + rnd.uniform(40, 110), y + rnd.uniform(-2, 2)]], closed=False, width=0.9, weight=0.6))
    ops.append(op('shadow', points=box(0, 0, 10, H), edge=[[0, 0], [0, H]], reach=10, hi=0.8))
    return [card(w, H, seed, 'jamb', ops)]


#--- Past the gable's face he is behind what of it is nearer the view (the church's 'through the wall.jpg'): the opening's near jamb and
#--- the wall on from it, from the lintel down, are drawn over him (NEAR_PLATE, cut from the baked casa).
NEAR_PLATE = 'BP876CASANEAR'
NEAR_X = round(world(OPEN_S / 2, SILL_V)[0])
NEAR_TOP = round(world(OPEN_S / 2, LINTEL_V)[1])

NOTE = "L5, the ingenio's casa de calderas"
DRAWINGS = [
    ('BP875CASA', NOTE + ': seen as the church is, through one untilted camera west on the batey: the west gable edge on, falling away to its far corner, the loft opening and the hoist beam over the rope; past the near corner the long south wall in shade; the tiled roof from above, the ventilator, the chimney behind.',
     lambda: [chimney(8751), roof(8752), ventilator(8755), south_wall(8753), gable(8754)], {}),
    ('BP877CASAWALLCUT', NOTE + ": the gable cut through at NEAR, the threshold's band: render, brick facing, rubble core, brick lining, sooty plaster; the loft's beam end, an iron tie, a ribbed steam pipe.",
     lambda: wall_cut(8771, BAND_W, BAND_TOP, BAND_BOTTOM), {}),
    ('BP878CASAWALLFACE', NOTE + ": the gable's inner face from the band's cut back to his line, stretched across as much as shows.",
     lambda: wall_face(8781, FACE_W, BAND_TOP, BAND_BOTTOM), {}),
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
    """NEAR_PLATE from the baked casa: rerun after BP875 is redrawn."""
    from PIL import Image
    images = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
    import pictures
    a = np.asarray(Image.open(pictures.place('BP875CASA.png')).convert('RGBA')).copy()
    a[:NEAR_TOP - FRONT_AT[1]] = 0
    a[:, :NEAR_X - FRONT_AT[0]] = 0
    Image.fromarray(a, 'RGBA').save(pictures.place(NEAR_PLATE + '.png'))
    print('wrote', NEAR_PLATE)


if __name__ == '__main__':
    if sys.argv[1:] == ['--near']:
        near_plate()
    else:
        build(set(sys.argv[1:]))
