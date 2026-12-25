"""The Cuban countryside (COUNTRYSIDE_PLAN.md): bohíos, tobacco houses, wells and pumps, carts, the plow, the oxen and the cane, from BP381.

Drawn after Fabio's reference photographs (E:\\DVLPMNT\\Rotonda2x4\\Temp Images\\game refs\\Cuba refs), looked at, never traced.
A house is walls on one card and its guano on another, stacked: whitewash under brown thatch. Sized to him, 160 tall.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/countryside.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op, box, under
from landscape import shift as shift_op


def cumbrera(rnd, x0, x1, y, curl=14):
    """The ridge cap: folded yagua pieces lapped along the top, both ends curled up, and the ridge pole frayed like a cut hose out of the east one."""
    ops = [op('tube', spine=[[x0 - 4, y + 4], [x1 + 18, y + 2]], width=7, style='groove', ribs=0.5, hi=0.8, cap2='fray')]
    x = x0
    while x < x1:
        w = rnd.uniform(30, 42)
        h = rnd.uniform(6, 9)
        ops.append(op('form', points=[r1([x, y + h * 0.7]), r1([x + w * 0.1, y - h * 0.3]), r1([x + w * 0.9, y - h * 0.4]), r1([x + w, y + h * 0.6]),
                                      r1([x + w * 0.5, y + h * 0.9])], lo=0.03, hi=0.4, angle=8))
        x += w * rnd.uniform(0.8, 0.92)
    for e, s in ((x0, -1), (x1, 1)):
        ops.append(op('form', points=[r1([e, y + 6]), r1([e + s * curl * 0.6, y - curl * 0.5]), r1([e + s * curl, y - curl * 1.1]),
                                      r1([e + s * curl * 0.7, y - curl * 0.3]), r1([e - s * 4, y - 2])], lo=0.05, hi=0.5, angle=70))
    return ops


def hipped(rnd, front, eave, ridge, side, hip_dark=True, course=18, strand=1.8, shag=5, hang=1.4, fringe=16):
    """A hipped guano roof a little from the west: its front slope, the east hip going back in shadow, the cumbrera on top.
    front is (eave x0, eave x1), ridge (x0, x1, y); side how far the hip reaches east of the eave."""
    ex0, ex1 = front
    rx0, rx1, ry = ridge
    ops = []
    if side:
        ops.append(op('thatch', points=[[rx1, ry], [rx1 + side * 0.45, ry + 6], [ex1 + side, eave - 16], [ex1, eave]], course=course - 2, angle=64,
                      lo=0.25 if hip_dark else 0.1, hi=1.0, fringe=fringe * 0.7, strand=strand, shag=shag * 0.6, hang=hang * 0.6))
    ops.append(op('thatch', points=[[rx0, ry], [rx1, ry], [ex1, eave], [ex0, eave]], course=course, fringe=fringe, strand=strand, shag=shag, hang=hang))
    if side:
        ops.append(op('shadow', points=[[rx1 - 2, ry], [rx1 + 16, ry + 4], [ex1 + 14, eave - 2], [ex1 - 6, eave]], edge=[[rx1, ry], [ex1, eave]], reach=14, hi=0.7))
    return ops + cumbrera(rnd, rx0, rx1, ry)


def walls(x0, x1, top, base, side, grain=90, plank=10, plinth=True, side_drop=10):
    """Board walls: the front face, the east end going back in shade, the eave's deep shadow along the top, a darker plinth at the foot."""
    ops = []
    if side:
        quad = [[x1, top], [x1 + side, top - side_drop], [x1 + side, base - side_drop], [x1, base]]
        ops.append(op('wall', points=quad, grain=grain, lo=0.22, hi=0.6))
        ops.append(op('courses', points=quad, course=plank, angle=grain, joints=grain == 0, weight=0.7, block=90))
    ops.append(op('wall', points=box(x0, top, x1, base), grain=grain))
    ops.append(op('courses', points=box(x0, top, x1, base), course=plank, angle=grain, joints=grain == 0, weight=0.6, block=90))
    if plinth:
        ops.append(op('hatch', region=box(x0, base - 22, x1 + side, base), lo=0.2, hi=0.45, angle=20, spacing=2.6))
    ops.append(under(x0, x1 + side, top, 34, hi=0.95))
    return ops


def post(x, top, base, w=11):
    """A horcón: a rough round post, a grooved pipe of the machine."""
    return op('tube', spine=[[x, base], [x + 1, (top + base) / 2], [x, top]], width=[w, w - 2], style='groove', ribs=0.6, hi=0.75)


def boxd(x0, y0, x1, y1, n=12):
    """A box as many points along its sides, for the ops that smooth their region (hatch, scribble), so its corners stay square."""
    t = np.linspace(0, 1, n, endpoint=False)
    return [r1(p) for p in np.vstack([np.column_stack([x0 + (x1 - x0) * t, np.full(n, y0)]), np.column_stack([np.full(n, x1), y0 + (y1 - y0) * t]),
                                      np.column_stack([x1 - (x1 - x0) * t, np.full(n, y1)]), np.column_stack([np.full(n, x0), y1 - (y1 - y0) * t])])]


def doorway(x, top, w, h):
    """An open door, dark inside as in the photographs: the opening's cast shade, then the room scribbled black but for the lit far jamb."""
    return [op('opening', at=[x, top], size=[w, h], depth=12), op('hatch', region=boxd(x + 3, top + 3, x + w - 11, top + h), lo=0.75, hi=1.0, passes=4, spacing=2.0),
            op('scribble', region=boxd(x + 6, top + 6, x + w - 14, top + h), density=1.0)]


def foot(W, H):
    return [op('scribble', region=[[6, H - 8], [W - 6, H - 8], [W, H], [0, H]], density=0.6),
            op('grass', line=[[0, H - 1], [W, H - 1]], spacing=[14, 30], height=[8, 20])]


def bohio(seed):
    """The whitewashed bohío (photos 1 and 3): a steep shaggy hip over vertical boards, a dark plinth, the door and a window with balusters.
    Its door is where BP021BOHIO's is from the west, so it can stand in L3's farm inside house.enter."""
    rnd = np.random.default_rng(seed)
    W, H = 480, 390
    x0, x1, top, side = 36, 384, 236, 58
    wall = walls(x0, x1, top, H - 4, side) + [
        *doorway(52, H - 4 - 140, 64, 140),
        op('opening', at=[236, top + 46], size=[66, 56], depth=8, bars=5),
        post(x0 + 4, top, H - 4), post(x1 - 4, top, H - 4)] + foot(W, H)
    roof = hipped(rnd, (6, 412), top + 14, (150, 300, 22), side)
    return [dict(Size=[W, H], Seed=seed, Paper='papel', Ops=wall), dict(Size=[W, H], Seed=seed + 1, Paper='ocre', Ops=roof)]


def portal(seed, paper):
    """A bohío with its portal (photo 3): a lean-to on four horcones off the west end, a taburete under it, the house's boards behind."""
    rnd = np.random.default_rng(seed)
    W, H = 600, 380
    x0, x1, top, side = 200, 500, 226, 54
    wall = walls(x0, x1, top, H - 4, side) + [
        *doorway(226, H - 4 - 140, 62, 140),
        op('opening', at=[380, top + 44], size=[60, 54], depth=8, door=True, plank=6)]
    #--- The portal: the house's west wall in its shade, the lean-to's poles, the taburete.
    wall += [op('wall', points=box(40, top + 40, x0, H - 4), grain=90, lo=0.2, hi=0.5),
             op('courses', points=box(40, top + 40, x0, H - 4), course=10, angle=90, joints=False, weight=0.6),
             op('shadow', points=box(40, top + 40, x0, top + 110), edge=[[40, top + 41], [x0, top + 41]], reach=60, hi=0.9),
             op('form', points=[[96, H - 60], [140, H - 60], [140, H - 52], [96, H - 52]], sharp=True, lo=0.1, hi=0.5),
             op('tube', spine=[[100, H - 52], [98, H - 4]], width=5, ribs=0), op('tube', spine=[[136, H - 52], [138, H - 4]], width=5, ribs=0),
             op('form', points=[[98, H - 60], [102, H - 106], [134, H - 106], [138, H - 60]], sharp=True, lo=0.12, hi=0.55)]
    for x in (18, 70, 130):
        wall.append(post(x, top + 32, H - 4, 10))
    wall += [post(x0 + 4, top, H - 4), post(x1 - 4, top, H - 4)] + foot(W, H)
    roof = [op('thatch', points=[[x0 + 10, top + 4], [x0 + 10, top + 26], [4, top + 58], [4, top + 40]], course=14, angle=100, fringe=12, strand=1.6, shag=3, hang=1.2),
            op('tube', spine=[[2, top + 40], [x0 + 12, top + 6]], width=8, style='groove', ribs=0.5, hi=0.8, cap='fray')]
    roof += hipped(rnd, (172, 526), top + 14, (296, 410, 20), side)
    return [dict(Size=[W, H], Seed=seed, Paper=paper, Ops=wall), dict(Size=[W, H], Seed=seed + 1, Paper='ocre', Ops=roof)]


def choza(seed):
    """A small one: yagua and palm boards, one door, its guano coming down low."""
    rnd = np.random.default_rng(seed)
    W, H = 340, 300
    x0, x1, top, side = 30, 270, 176, 40
    wall = walls(x0, x1, top, H - 4, side, grain=0, plank=13, plinth=False) + [
        op('opening', at=[150, H - 4 - 130], size=[58, 130], depth=10, door=True, plank=7),
        post(x0 + 3, top, H - 4, 10), post(x1 - 3, top, H - 4, 10)] + foot(W, H)
    roof = hipped(rnd, (4, 292), top + 20, (110, 196, 26), side, course=16, fringe=18, hang=1.8)
    return [dict(Size=[W, H], Seed=seed, Paper='ocre', Ops=wall), dict(Size=[W, H], Seed=seed + 1, Paper='brown', Ops=roof)]


def tabla(seed):
    """Weathered horizontal palm boards, grey and gapped (photo 4), a plank door, a board shutter."""
    rnd = np.random.default_rng(seed)
    W, H = 500, 370
    x0, x1, top, side = 40, 410, 222, 52
    wall = walls(x0, x1, top, H - 4, side, grain=0, plank=15, plinth=False)
    #--- The gaps between the boards: dark slits here and there along the courses.
    for _ in range(14):
        y = top + 15 * int(rnd.integers(2, 9))
        a = rnd.uniform(x0 + 10, x1 - 60)
        wall.append(op('outline', points=[[round(a, 1), y], [round(a + rnd.uniform(20, 70), 1), y + rnd.uniform(-1, 1)]], width=2.2, weight=1.0))
    wall += [op('opening', at=[96, H - 4 - 146], size=[70, 146], depth=12, door=True, plank=9),
             op('opening', at=[270, top + 50], size=[62, 58], depth=8, door=True, plank=8),
             post(x0 + 4, top, H - 4), post(x1 - 4, top, H - 4)] + foot(W, H)
    roof = hipped(rnd, (8, 440), top + 16, (170, 290, 24), side, course=19, strand=2.0, shag=6, hang=1.6, fringe=18)
    return [dict(Size=[W, H], Seed=seed, Paper='gris', Ops=wall), dict(Size=[W, H], Seed=seed + 1, Paper='gris', Ops=roof)]


def doble(seed):
    """The double bohío (photo 1): a big house behind, a lower one in front of its west half, a third roof showing past both."""
    rnd = np.random.default_rng(seed)
    W, H = 720, 440
    back_wall = walls(300, 640, 270, H - 30, 0, plinth=True) + [op('opening', at=[520, 330], size=[60, 52], depth=8, bars=5)]
    #--- The third roof first, so the big one covers its foot.
    back_roof = [dict(hipped(rnd, (430, 716), 236, (520, 640, 14), 0, course=18, strand=1.7, shag=4)[0], Lo=0.35, Hi=1.0)] + \
        hipped(rnd, (170, 700), 286, (380, 540, 40), 0, course=20, strand=1.9)
    front_wall = walls(40, 380, 290, H - 4, 50) + [
        *doorway(150, H - 4 - 140, 64, 140),
        op('opening', at=[270, 330], size=[60, 54], depth=8, door=True, plank=6),
        post(44, 290, H - 4), post(376, 290, H - 4)] + foot(W, H)
    front_roof = hipped(rnd, (8, 404), 304, (130, 270, 92), 50)
    return [dict(Size=[W, H], Seed=seed, Paper='papel', Ops=back_wall), dict(Size=[W, H], Seed=seed + 1, Paper='ocre', Ops=back_roof),
            dict(Size=[W, H], Seed=seed + 2, Paper='papel', Ops=front_wall), dict(Size=[W, H], Seed=seed + 3, Paper='ocre', Ops=front_roof)]


def card(W, H, seed, paper, ops):
    return dict(Size=[W, H], Seed=seed, Paper=paper, Ops=ops)


def pole(rnd, a, b, w, bend=2.0, **kw):
    """A rough pole: a little crooked, its ends cut."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    n = np.array([-t[1], t[0]]) / max(1e-6, np.hypot(*t))
    mid = (a + b) / 2 + n * rnd.normal(0, bend)
    return op('tube', spine=[r1(a), r1(mid), r1(b)], width=w, ribs=kw.pop('ribs', 0), **kw)


def lash(x, y):
    """A rope lashing where two poles cross: a few turns round both."""
    return op('outline', points=[[x - 5, y - 4], [x + 5, y + 4], [x - 5, y + 4], [x + 5, y - 4]], closed=False, width=1.4, weight=1.0)


def ties(rnd, poly_x, y0, y1, gap):
    """The cujes across a thatched gable: thin poles tied on at intervals, each with the thatch's shadow under it."""
    ops, y = [], y0
    while y < y1:
        xa, xb = poly_x(y)
        ops.append(pole(rnd, [xa + 4, y], [xb - 4, y + rnd.uniform(-2, 2)], 4, bend=1.2))
        ops.append(op('shadow', points=box(xa + 4, y + 2, xb - 4, y + 12), edge=[[xa + 4, y + 2], [xb - 4, y + 2]], reach=8, hi=0.6))
        y += gap * rnd.uniform(0.85, 1.15)
    return ops


def tabaco(seed):
    """The casa de tabaco gable end on (photos 2 and 4): a tall front of weathered boards, the door low, two shutters high, the long
    guano slope going back east almost to the ground, its rim along the west rake. Machine: the ridge pole a grooved pipe frayed at
    the peak, a ribbed eye for the vent over the door."""
    rnd = np.random.default_rng(seed)
    W, H = 700, 640
    G = H - 4
    peak, wl, wr, foot_y = (210, 40), 40, 380, G - 190
    gable = [[wl, G], [wl, foot_y], peak, [wr, foot_y], [wr, G]]
    wall = [op('wall', points=[[wr, G - 150], [W - 30, G - 168], [W - 30, G - 14], [wr, G]], grain=0, lo=0.22, hi=0.6),
            op('courses', points=[[wr, G - 150], [W - 30, G - 168], [W - 30, G - 14], [wr, G]], course=15, block=110, weight=0.7),
            op('wall', points=gable, grain=0), op('courses', points=gable, course=16, block=120, weight=0.6),
            *doorway(176, G - 160, 70, 160),
            op('opening', at=[110, 250], size=[50, 70], depth=8, door=True, plank=8),
            op('opening', at=[262, 250], size=[50, 70], depth=8, door=True, plank=8),
            op('port', at=[211, 176], r=13, ribbed=True),
            post(wl + 4, foot_y, G), post(wr - 4, foot_y, G)] + foot(W, H)
    roof = [op('thatch', points=[peak, [W - 70, 70], [W - 6, G - 150], [wr + 6, G - 136]], course=20, angle=80, strand=2.0, shag=6, hang=1.4, fringe=18),
            op('shadow', points=[peak, [peak[0] + 30, peak[1] + 8], [wr + 30, G - 140], [wr, G - 136]], edge=[peak, [wr, G - 136]], reach=24, hi=0.8),
            op('thatch', points=[[peak[0] - 6, peak[1] - 6], [peak[0] + 10, peak[1] + 14], [wl - 6, foot_y + 34], [wl - 30, foot_y + 20]], course=14, angle=112, fringe=14, strand=1.6, shag=3, hang=1.2),
            op('tube', spine=[[peak[0] - 18, peak[1] - 2], [W - 66, 66]], width=8, style='groove', ribs=0.5, hi=0.85, cap='fray')]
    return [card(W, H, seed, 'gris', wall), card(W, H, seed + 1, 'ocre', roof)]


def tabaco_largo(seed):
    """The casa de tabaco from its long side (photo 3): the lit west gable, then one great slope of guano down to a low plank wall,
    a lean-to at the east end. For behind the fields."""
    rnd = np.random.default_rng(seed)
    W, H = 960, 480
    G = H - 4
    peak, wl, wr, eave = (130, 36), 30, 232, G - 140
    gable = [[wl, G], [wl, G - 170], peak, [wr, G - 170], [wr, G]]
    wall = [op('wall', points=box(wr, eave, W - 90, G), grain=0, lo=0.15, hi=0.5),
            op('courses', points=box(wr, eave, W - 90, G), course=14, block=120, weight=0.6),
            op('wall', points=gable, grain=0), op('courses', points=gable, course=15, block=110, weight=0.6),
            *doorway(104, G - 150, 60, 150), op('opening', at=[110, 170], size=[42, 56], depth=8, door=True, plank=7),
            op('wall', points=box(W - 90, G - 100, W - 10, G), grain=90, lo=0.2, hi=0.55)] + foot(W, H)
    roof = [op('thatch', points=[peak, [W - 110, 60], [W - 70, eave + 6], [wr - 4, eave + 14]], course=22, strand=2.1, shag=7, hang=1.5, fringe=20),
            op('thatch', points=[[peak[0] - 4, peak[1] - 4], [peak[0] + 10, peak[1] + 16], [wl - 4, G - 136], [wl - 26, G - 150]], course=14, angle=112, fringe=14, strand=1.6, shag=3),
            op('thatch', points=[[W - 96, G - 150], [W - 6, G - 104], [W - 6, G - 90], [W - 100, G - 120]], course=12, angle=100, fringe=12, strand=1.5, shag=3, hang=1.2),
            op('tube', spine=[[peak[0] - 16, peak[1] - 2], [W - 106, 56]], width=8, style='groove', ribs=0.5, hi=0.85, cap='fray')]
    return [card(W, H, seed, 'gris', wall), card(W, H, seed + 1, 'ocre', roof)]


def tabaco_paja(seed):
    """The all-thatch casa de tabaco (photo 1): an A to the ground, its gable thatched too and tied across with cujes, small dark vents."""
    rnd = np.random.default_rng(seed)
    W, H = 620, 520
    G = H - 4
    peak = (230, 30)
    def across(y):
        t = (y - peak[1]) / (G - peak[1])
        return peak[0] - t * 210, peak[0] + t * 150
    gable = [[20, G], peak, [380, G]]
    ops = [op('thatch', points=[peak, [W - 60, 50], [W - 6, G - 40], [380, G]], course=22, angle=78, lo=0.2, hi=1.0, strand=2.1, shag=7, hang=1.2, fringe=16),
           op('thatch', points=gable, course=20, strand=2.0, shag=6, hang=1.0, fringe=12),
           op('shadow', points=[peak, [peak[0] + 26, peak[1] + 10], [404, G - 6], [380, G]], edge=[peak, [380, G]], reach=22, hi=0.8)]
    ops += ties(rnd, across, 120, G - 30, 62)
    for x, y in ((206, 190), (262, 300), (150, 380)):
        ops.append(op('scribble', region=box(x, y, x + 14, y + 22), density=1.0))
    ops += [*doorway(196, G - 150, 66, 150), op('tube', spine=[[peak[0] - 16, peak[1] - 2], [W - 56, 46]], width=8, style='groove', ribs=0.5, hi=0.85, cap='fray')]
    return [card(W, H, seed, 'ocre', ops + foot(W, H))]


def masonry_well(rnd, cx, base, rx, h):
    """A round brocal of lime-washed stone seen a little from above: the face shaded round, the coping's ellipse, the mouth dark."""
    top = base - h
    ell = lambda r, y, ry: [r1([cx + r * np.cos(a), y + ry * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 33)[:-1]]
    body = [[cx - rx, top], *[r1([cx + rx * np.cos(a), top + 12 * np.sin(a)]) for a in np.linspace(np.pi, 0, 17)][1:-1], [cx + rx, top], [cx + rx, base],
            *[r1([cx + rx * np.cos(a), base + 10 * np.sin(a)]) for a in np.linspace(0, np.pi, 17)][1:-1], [cx - rx, base]]
    return [op('form', points=body, along=[[cx - rx, top + h / 2], [cx + rx, top + h / 2]], sharp=True, lo=0.03, hi=0.6),
            op('courses', points=body, course=16, block=34, weight=0.4),
            op('form', points=ell(rx + 6, top, 16), sharp=True, lo=0.02, hi=0.35),
            op('fill', points=ell(rx - 6, top - 1, 10)), op('hatch', region=ell(rx - 6, top - 1, 10), lo=0.8, hi=1.0, passes=4, spacing=1.8),
            op('scribble', region=ell(rx - 10, top, 7), density=1.0),
            op('shadow', points=box(cx - rx, top + 8, cx + rx, top + 30), edge=[[cx - rx, top + 9], [cx + rx, top + 9]], reach=16, hi=0.7)]


def pulley(cx, cy, r):
    """The roldana: a grooved wheel on its axle, the axle a ribbed eye."""
    rim = [r1([cx + r * np.cos(a), cy + r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 25)]
    return [op('tube', spine=rim, width=7, style='groove', ribs=0.3, hi=0.9),
            op('tube', spine=[[cx - r, cy], [cx + r, cy]], width=3, ribs=0), op('tube', spine=[[cx, cy - r], [cx, cy + r]], width=3, ribs=0),
            op('port', at=[cx, cy], r=6, ribbed=True)]


def pozo(seed):
    """The well by the house: a round brocal, two forked horcones and their crossbar, the roldana hung from it, the rope down into the dark
    and to the bucket on the rim. Machine: the pulley's axle a ribbed eye, the rope frayed at its knot."""
    rnd = np.random.default_rng(seed)
    W, H = 250, 330
    G = H - 4
    cx, rx, h = 125, 84, 92
    frame = []
    for x in (40, 210):
        frame += [pole(rnd, [x, G - 40], [x, 50], 12, style='groove', ribs=0.5, hi=0.8),
                  pole(rnd, [x, 52], [x - 10, 28], 7, bend=1, cap2='fray'), pole(rnd, [x, 52], [x + 10, 30], 7, bend=1, cap2='fray')]
    frame += [pole(rnd, [20, 44], [230, 42], 10, bend=1, style='groove', ribs=0.5, hi=0.8),
              op('form', points=box(cx - 6, 46, cx + 6, 72), sharp=True, lo=0.2, hi=0.7)]
    frame += pulley(cx, 88, 20)
    frame += [op('outline', points=[[cx + 20, 88], [cx + 21, 160], [cx + 20, G - h - 4]], width=1.8, weight=1.0),
              op('outline', points=[[cx - 20, 88], [cx - 34, 150], [cx - 52, G - h - 34]], width=1.8, weight=1.0),
              op('tube', spine=[[cx - 52, G - h - 34], [cx - 56, G - h - 24]], width=3, ribs=0, cap2='fray')]
    stone = masonry_well(rnd, cx, G - 6, rx, h)
    bucket = [op('form', points=[[cx - 72, G - h - 30], [cx - 40, G - h - 30], [cx - 44, G - h - 6], [cx - 68, G - h - 6]], sharp=True, lo=0.1, hi=0.7),
              op('tube', spine=[[cx - 71, G - h - 24], [cx - 41, G - h - 24]], width=3, ribs=0), op('tube', spine=[[cx - 69, G - h - 12], [cx - 43, G - h - 12]], width=3, ribs=0),
              op('outline', points=[[cx - 70, G - h - 30], [cx - 56, G - h - 40], [cx - 42, G - h - 30]], width=1.4)] + foot(W, H)
    return [card(W, H, seed, 'brown', frame), card(W, H, seed + 1, 'papel', stone), card(W, H, seed + 2, 'brown', bucket)]


def pozo_b(seed):
    """The poorer well: a curb of stacked field stones, one crooked forked post with an arm out over the mouth, the pulley on its end."""
    rnd = np.random.default_rng(seed)
    W, H = 230, 300
    G = H - 4
    frame = [pole(rnd, [36, G - 30], [44, 40], 13, bend=5, style='groove', ribs=0.5, hi=0.8),
             pole(rnd, [40, 54], [178, 46], 9, bend=3, cap2='fray'), pole(rnd, [44, 70], [80, 50], 6, bend=1)]
    frame += pulley(160, 70, 16) + [op('outline', points=[[176, 70], [177, 130], [176, G - 90]], width=1.8, weight=1.0)]
    stones = []
    for row, y in enumerate(range(G - 22, G - 100, -22)):
        x = 50 + (row % 2) * 14
        while x < 210:
            w = rnd.uniform(26, 40)
            stones.append(op('form', points=[r1([x, y + 20]), r1([x + 2, y + 2]), r1([x + w * 0.5, y - 1]), r1([x + w - 2, y + 3]), r1([x + w, y + 20])], lo=0.08, hi=0.7))
            x += w + 1
    stones += [op('form', points=[[52, G - 100], [210, G - 100], [204, G - 90], [58, G - 90]], sharp=True, lo=0.8, hi=1.0)] + foot(W, H)
    return [card(W, H, seed, 'brown', frame), card(W, H, seed + 1, 'gris', stones)]


def pump_ops(ox, oy):
    """The cast-iron pitcher pump from its foot at (ox, oy): bolted flange, standpipe, barrel, the spout ending in a beast's head (photo 2),
    the rod out of the cap, the curved handle on its link."""
    return [op('form', points=[[ox - 26, oy], [ox - 18, oy - 12], [ox + 18, oy - 12], [ox + 26, oy]], sharp=True, lo=0.2, hi=0.8),
            op('rivets', path=[[ox - 20, oy - 5], [ox + 20, oy - 5]], spacing=10, r=2.2),
            op('tube', spine=[[ox, oy - 12], [ox, oy - 92]], width=[14, 10], style='groove', ribs=0.4, hi=0.95, bands=[0.08]),
            op('tube', spine=[[ox, oy - 92], [ox, oy - 156]], width=[30, 28], style='groove', ribs=0.18, hi=0.9, bands=[0.12, 0.85]),
            op('form', points=box(ox - 18, oy - 164, ox + 18, oy - 156), sharp=True, lo=0.2, hi=0.7),
            op('tube', spine=[[ox - 12, oy - 122], [ox - 34, oy - 124], [ox - 46, oy - 116], [ox - 48, oy - 104]], width=[12, 9], style='groove', ribs=0.4, hi=0.9),
            op('form', points=[[ox - 56, oy - 104], [ox - 52, oy - 112], [ox - 42, oy - 110], [ox - 40, oy - 100], [ox - 46, oy - 94], [ox - 54, oy - 96]], lo=0.2, hi=0.9),
            op('dot', at=[ox - 48, oy - 106], r=1.6), op('outline', points=[[ox - 52, oy - 112], [ox - 56, oy - 118], [ox - 50, oy - 113]], width=1.2),
            op('dot', at=[ox - 50, oy - 86], r=1.4), op('dot', at=[ox - 49, oy - 74], r=1.2),
            op('tube', spine=[[ox + 2, oy - 164], [ox + 2, oy - 196]], width=4, ribs=0),
            op('tube', spine=[[ox + 14, oy - 150], [ox + 22, oy - 172], [ox + 16, oy - 196]], width=6, ribs=0),
            op('tube', spine=[[ox - 2, oy - 198], [ox + 16, oy - 204], [ox + 34, oy - 190], [ox + 44, oy - 150], [ox + 50, oy - 104]], width=[10, 7], style='groove', ribs=0.5, hi=0.9, cap2='ball')]


def bomba(seed):
    return [card(110, 220, seed, 'gris', pump_ops(60, 216) + foot(110, 220))]


def bomba_canoa(seed):
    """The pump on a plank well cover, a canoa (half a hollowed log) under its spout for the animals."""
    W, H = 300, 236
    G = H - 4
    wood = [op('wall', points=box(130, G - 26, 286, G), grain=0, lo=0.1, hi=0.5), op('courses', points=box(130, G - 26, 286, G), course=13, block=60, weight=0.6),
            under(130, 286, G - 26, 10, hi=0.6),
            op('form', points=[[8, G - 36], [150, G - 40], [154, G - 24], [140, G - 4], [18, G - 4], [4, G - 22]], lo=0.1, hi=0.8, along=[[8, G - 20], [154, G - 20]]),
            op('form', points=[[16, G - 34], [144, G - 38], [140, G - 30], [20, G - 28]], sharp=True, lo=0.75, hi=1.0),
            op('outline', points=[[24, G - 31], [138, G - 34]], width=1.0, weight=0.5)] + foot(W, H)
    return [card(W, H, seed, 'brown', wood), card(W, H, seed + 1, 'gris', pump_ops(220, G - 26))]


def wheel(rnd, cx, cy, R, spokes=12, far=False):
    """A carreta's wheel: felloes as a grooved ring, spokes as pipes, a great hub that is a ribbed eye; the far one only its rim, in shadow."""
    rim = [r1([cx + R * np.cos(a), cy + R * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 41)]
    if far:
        return [op('tube', spine=rim, width=11, style='groove', ribs=0.25, hi=1.0)]
    ops = []
    for a in np.linspace(0, 2 * np.pi, spokes, endpoint=False) + rnd.uniform(0, 0.5):
        d = np.array([np.cos(a), np.sin(a)])
        ops.append(op('tube', spine=[r1(np.array([cx, cy]) + d * 14), r1(np.array([cx, cy]) + d * (R - 4))], width=[7, 5], style='groove', ribs=0.5, hi=0.8))
    return ops + [op('tube', spine=rim, width=13, style='groove', ribs=0.22, hi=0.9), op('port', at=[cx, cy], r=16, ribbed=True)]


def stakes(rnd, x0, x1, bed, tall, rails, step=34, far=False):
    """The teleras: poles stood all round the bed, the end ones taller, with poles lashed across them."""
    ops, xs = [], list(np.arange(x0, x1 + 1, step))
    kw = dict(hi=1.0) if far else dict(hi=0.8)
    for i, x in enumerate(xs):
        t = tall + (22 if i in (0, len(xs) - 1) else rnd.uniform(-10, 10))
        ops.append(pole(rnd, [x, bed], [x + rnd.uniform(-3, 3), bed - t], 6 if far else 7, bend=1.5, cap2='fray', **kw))
    for y in rails:
        ops.append(pole(rnd, [x0 - 8, y], [x1 + 8, y + rnd.uniform(-3, 3)], 6 if far else 7, bend=2.5, **kw))
        if not far:
            ops += [lash(x, y) for x in xs[::2]]
    return ops


def bed_ops(x0, x1, top, G, R, tongue_to):
    """The bed's side beam and planks, the shade under it, the pértiga forward to where the yoke would be."""
    return [op('scribble', region=[[x0 + 20, G - 6], [x1 - 20, G - 6], [x1, G], [x0, G]], density=0.7),
            op('tube', spine=[[x1 - 10, top + 14], [tongue_to[0], tongue_to[1]]], width=[14, 9], style='groove', ribs=0.5, hi=0.8, cap2='fray'),
            op('wall', points=box(x0, top, x1, top + 26), grain=0, lo=0.1, hi=0.55), op('courses', points=box(x0, top, x1, top + 26), course=9, block=80, weight=0.6),
            under(x0, x1, top + 26, 14), op('rivets', path=[[x0 + 10, top + 13], [x1 - 10, top + 13]], spacing=40, r=1.8)]


def carreta(seed, load=False):
    """The cane cart (the carreta cañera of photos 2-8): two great wheels, a plank bed, stakes all round with poles lashed across, the pértiga forward.
    Loaded, the cane stacked lengthwise between the far stakes and the near ones, its ends ragged."""
    rnd = np.random.default_rng(seed)
    W, H = 700, 300
    G = H - 4
    R, cx = 74, 280
    x0, x1, top = 110, 470, G - R - 30
    back = [*wheel(rnd, cx - 16, G - R - 6, R, far=True)] + stakes(rnd, x0 + 10, x1 + 8, top + 2, 128, [top - 54, top - 100], far=True)
    back += bed_ops(x0, x1, top, G, R, (W - 4, top + 4))
    cards = [card(W, H, seed, 'brown', back)]
    if load:
        xs = np.linspace(x0 - 20, x1 + 24, 18)
        crest = [r1([x, top - 120 - 30 * np.sin(np.pi * (x - x0) / (x1 - x0)) + rnd.uniform(-10, 10)]) for x in xs]
        heap = [[x0 - 16, top + 4]] + crest + [[x1 + 26, top + 4]]
        cane = [op('fill', points=heap), op('hatch', region=heap, lo=0.55, hi=0.95, passes=3, spacing=2.4, angle=4)]
        for _ in range(150):
            a = rnd.uniform(x0 - 34, x0 + 160)
            b = a + rnd.uniform(200, 400)
            b = min(b, x1 + rnd.uniform(10, 40))
            ceiling = float(np.interp((a + b) / 2, xs, [c[1] for c in crest])) + 4
            y = rnd.uniform(ceiling, top - 2)
            yy = y + rnd.uniform(-6, 6)
            cane.append(op('tube', spine=[[round(a, 1), round(y, 1)], [round(b, 1), round(yy, 1)]], width=float(rnd.uniform(6, 9)), ribs=0,
                           bands=[round(float(f), 2) for f in sorted(rnd.uniform(0.08, 0.92, 4))], hi=0.6, cap2='fray' if rnd.random() < 0.35 else None))
            if a < x0 + 10 and rnd.random() < 0.6:
                cane.append(op('port', at=[round(a, 1), round(y, 1)], r=3.2))
        cards.append(card(W, H, seed + 1, 'ocre', [{k: v for k, v in c.items() if v is not None} for c in cane]))
    front = stakes(rnd, x0, x1, top + 4, 128, [top - 50, top - 96]) + wheel(rnd, cx, G - R, R) + foot(W, H)
    cards.append(card(W, H, seed + 2, 'brown', front))
    return cards


def caja(seed):
    """The boxed cart of the tobacco photograph: plank sides on the bed, corner posts, the same great wheels; weathered grey."""
    rnd = np.random.default_rng(seed)
    W, H = 620, 260
    G = H - 4
    R, cx = 72, 270
    x0, x1, top = 110, 440, G - R - 26
    back = [*wheel(rnd, cx - 16, G - R - 6, R, far=True)] + bed_ops(x0, x1, top, G, R, (W - 4, top + 6))
    sides = box(x0, top - 70, x1, top)
    back += [op('wall', points=sides, grain=0, lo=0.05, hi=0.45), op('courses', points=sides, course=14, block=110, weight=0.6),
             under(x0, x1, top - 70, 10, hi=0.6)]
    for x in (x0 + 4, (x0 + x1) / 2, x1 - 4):
        back.append(pole(rnd, [x, top + 20], [x, top - 80], 9, bend=1, style='groove', ribs=0.5, hi=0.8))
    back += wheel(rnd, cx, G - R, R) + foot(W, H)
    return [card(W, H, seed, 'gris', back)]


def rotate(points, angle, about):
    a = np.radians(angle)
    m = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return [r1(m @ (np.asarray(p, float) - about) + about) for p in points]


def rota(seed):
    """A cart left to rot: its near wheel off and leaning on the bed, the bed down on its axle end, stakes broken, weeds through it."""
    rnd = np.random.default_rng(seed)
    W, H = 620, 260
    G = H - 4
    piv = np.array([340, G - 70])
    tilt = lambda pts: rotate(pts, 8, piv)
    x0, x1, top = 120, 470, G - 70
    ops = [op('scribble', region=[[120, G - 8], [470, G - 30], [480, G - 22], [118, G]], density=0.6),
           op('tube', spine=tilt([[x1 - 10, top + 14]]) + [[W - 30, G - 8]], width=[13, 8], style='groove', ribs=0.5, hi=0.8, cap2='fray'),
           op('wall', points=tilt(box(x0, top, x1, top + 24)), grain=8, lo=0.12, hi=0.6), op('courses', points=tilt(box(x0, top, x1, top + 24)), course=9, block=80, angle=8, weight=0.6)]
    for i, x in enumerate(np.arange(x0 + 10, x1, 40)):
        t = rnd.uniform(30, 110) if i % 3 else rnd.uniform(10, 30)
        ops.append(op('tube', spine=tilt([[x, top + 2], [x + rnd.uniform(-6, 6), top - t]]), width=6, ribs=0, cap2='fray', hi=0.85))
    ops.append(op('tube', spine=tilt([[x0, top - 60], [x0 + 200, top - 56]]), width=6, ribs=0, cap2='fray', hi=0.85))
    #--- The wheel leaning on the bed's side, its foot in the grass.
    ops += [op('tube', spine=[r1([340 + 66 * np.cos(a) * 0.82, G - 70 + 66 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 41)], width=12, style='groove', ribs=0.22, hi=0.9)]
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        if a in (0,):
            continue
        ops.append(op('tube', spine=[r1([340 + 12 * np.cos(a) * 0.82, G - 70 + 12 * np.sin(a)]), r1([340 + 62 * np.cos(a) * 0.82, G - 70 + 62 * np.sin(a)])], width=[6, 4], ribs=0, hi=0.8))
    ops += [op('port', at=[340, G - 70], r=14, ribbed=True),
            op('grass', line=[[60, G - 1], [560, G - 1]], spacing=[8, 18], clump=[5, 10], height=[20, 46])]
    return [card(W, H, seed, 'brown', ops)]


def rueda(seed):
    """A loose cart wheel lying flat in the grass, seen nearly edge on: its rim an ellipse, spokes foreshortened, the hub standing up."""
    W, H = 190, 70
    cx, cy = 95, 42
    rim = [r1([cx + 84 * np.cos(a), cy + 18 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 41)]
    ops = [op('scribble', region=[[12, 52], [178, 52], [184, 62], [8, 62]], density=0.6)]
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        ops.append(op('tube', spine=[r1([cx + 14 * np.cos(a), cy + 4 * np.sin(a)]), r1([cx + 80 * np.cos(a), cy + 16 * np.sin(a)])], width=4, ribs=0, hi=0.8))
    ops += [op('tube', spine=rim, width=10, style='groove', ribs=0.25, hi=0.9), op('tube', spine=[[cx, cy + 2], [cx, cy - 12]], width=24, style='groove', ribs=0.3, hi=0.9),
            op('port', at=[cx, cy - 14], r=8, ribbed=True), op('grass', line=[[0, H - 4], [W, H - 4]], spacing=[8, 16], height=[10, 26])]
    return [card(W, H, seed, 'brown', ops)]


def arado_ops(rnd, T, G):
    """The arado criollo through the transform T: the iron share on the wooden sole, the stilt and its wedge, the one handle, the long
    beam forward to the yoke. Returns (wood, iron). Machine: the share's socket a riveted plate, the pin through the joint ball-tipped."""
    wood = [op('form', points=T([[120, G - 8], [138, G - 26], [262, G - 34], [282, G - 14], [266, G - 4]]), sharp=True, lo=0.1, hi=0.75),
            op('tube', spine=T([[268, G - 22], [300, G - 70], [342, G - 128], [356, G - 140]]), width=[13, 9], style='groove', ribs=0.4, hi=0.8, cap2='ball'),
            op('tube', spine=T([[338, G - 118], [364, G - 126]]), width=6, ribs=0, cap='ball', cap2='ball'),
            op('tube', spine=T([[232, G - 28], [236, G - 70]]), width=12, style='groove', ribs=0.5, hi=0.8),
            op('tube', spine=T([[262, G - 50], [180, G - 46], [90, G - 30], [8, G - 10]]), width=[15, 10], style='groove', ribs=0.35, hi=0.8, cap2='fray'),
            op('form', points=T([[226, G - 64], [246, G - 66], [244, G - 56], [228, G - 54]]), sharp=True, lo=0.3, hi=0.9),
            op('tube', spine=T([[236, G - 76], [236, G - 40]]), width=4, ribs=0, cap='ball', cap2='ball')]
    for x in (40, 58, 76):
        wood.append(op('dot', at=T([[x, G - 18 - (x - 8) * 0.25]])[0], r=2.2))
    iron = [op('form', points=T([[100, G - 2], [150, G - 26], [176, G - 22], [170, G - 8], [140, G - 2]]), sharp=True, lo=0.25, hi=0.95),
            op('rivets', path=T([[150, G - 18], [168, G - 14]]), spacing=8, r=1.8)]
    return wood, iron


def arado(seed, fallen=False):
    """The plow at the end of a furrow, unyoked: its share in the earth, the handle up behind, the beam's end down in the dirt.
    Fallen, it lies on its side in the weeds at a field's edge."""
    rnd = np.random.default_rng(seed)
    W, H = (400, 170) if not fallen else (420, 90)
    G = H - 4
    G0 = 166
    if fallen:
        T = lambda pts: [[round(x, 1), round(G - 6 - (G0 - y) * 0.3, 1)] for x, y in rotate(pts, -6, np.array([200.0, G0]))]
    else:
        T = lambda pts: [r1(p) for p in pts]
    wood, iron = arado_ops(rnd, T, G0 if fallen else G)
    ground = [op('scribble', region=[[20, G - 6], [W - 20, G - 6], [W, G], [0, G]], density=0.6)]
    grass = [op('grass', line=[[0, G - 1], [W, G - 1]], spacing=[8, 18] if fallen else [16, 34], clump=[5, 10], height=[14, 40] if fallen else [8, 18])]
    return [card(W, H, seed, 'brown', ground + wood), card(W, H, seed + 1, 'gris', iron + grass)]


def yugo(seed):
    """The yoke lying in the grass by a cart without its oxen: a beam carved to two brows, the iron ring at its middle for the pértiga,
    its lashings loose. Machine: the ring a ribbed eye."""
    rnd = np.random.default_rng(seed)
    W, H = 220, 70
    G = H - 4
    beam = [[6, G - 34], [18, G - 24], [50, G - 20], [80, G - 25], [110, G - 32], [140, G - 25], [170, G - 20], [202, G - 24], [214, G - 34],
            [210, G - 18], [176, G - 8], [150, G - 12], [110, G - 18], [70, G - 12], [44, G - 8], [10, G - 18]]
    ops = [op('scribble', region=[[10, G - 8], [210, G - 8], [214, G], [6, G]], density=0.6),
           op('form', points=beam, along=[[8, G - 26], [212, G - 26]], lo=0.08, hi=0.8),
           op('port', at=[110, G - 14], r=7, ribbed=True)]
    for x in (30, 76, 144, 190):
        ops.append(op('outline', points=[[x, G - 34], [x + 4, G - 18], [x + rnd.uniform(10, 24), G - 4], [x + rnd.uniform(24, 40), G - 2]], width=2.0, weight=1.0))
    ops.append(op('grass', line=[[0, G - 1], [W, G - 1]], spacing=[8, 16], height=[8, 20]))
    return [card(W, H, seed, 'brown', ops)]


def horqueta(seed):
    """The forked stick a cart's pértiga rests on while its oxen are away."""
    rnd = np.random.default_rng(seed)
    return [card(60, 140, seed, 'brown', [pole(rnd, [30, 136], [30, 30], 9, bend=2, style='groove', ribs=0.5, hi=0.8),
                                           pole(rnd, [30, 34], [14, 6], 6, bend=1, cap2='fray'), pole(rnd, [30, 34], [46, 8], 6, bend=1, cap2='fray'),
                                           op('grass', line=[[10, 137], [50, 137]], spacing=[8, 14], height=[6, 14])])]


def leaf(rnd, base, side, length, width, up=(10, 55), bend=(50, 110), dead=False):
    """A cane leaf as his leaves are drawn: a long blade along its own arching spine, widest a third of the way, its tip drooping.
    Dead, it hangs down the stalk, short and crumpled."""
    th = np.radians(side * (rnd.uniform(120, 165) if dead else rnd.uniform(*up)))
    turn = np.radians(side * (rnd.uniform(5, 25) if dead else rnd.uniform(*bend)))
    p, spine = np.asarray(base, float), []
    for t in np.linspace(0, 1, 14):
        spine.append(p.copy())
        a = th + turn * t ** 1.4 + (rnd.normal(0, 0.12) if dead else 0)
        p = p + np.array([np.sin(a), -np.cos(a)]) * length / 13
    spine = np.array(spine)
    d = np.gradient(spine, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(1e-6, np.hypot(d[:, 0], d[:, 1]))[:, None]
    t = np.linspace(0, 1, len(spine))
    w = width * np.sin(np.pi * np.minimum(1, t * 1.5 + 0.08)) ** 0.6 * (1 - 0.75 * t) + 0.6
    outline_pts = np.vstack([spine + n * w[:, None] / 2, (spine - n * w[:, None] / 2)[::-1]])
    return op('form', points=[r1(q) for q in outline_pts], along=[r1(q) for q in spine], fine=True, lo=0.04 if not dead else 0.15, hi=0.6 if not dead else 0.8, width=1.1)


def stalk(rnd, foot_x, foot_y, height, lean, width=7):
    """One cane: a pale jointed stalk, its nodes collars of the machine, a little bowed. Returns its spine."""
    top = np.array([foot_x + lean, foot_y - height])
    mid = np.array([foot_x + lean * 0.4 + rnd.normal(0, 4), foot_y - height * 0.5])
    spine = [r1([foot_x, foot_y]), r1(mid), r1(top)]
    nodes = list(np.round(np.cumsum(rnd.uniform(0.06, 0.1, 14)), 3))
    return spine, op('tube', spine=spine, width=[width, width - 2], ribs=0, bands=[float(b) for b in nodes if b < 0.96], hi=0.7)


def cane_clump(rnd, W, H, n, foot_y=None, spread=None, tall=(300, 380), plume=0):
    """A clump of standing cane: stalks on ocre, their leaves on turquesa fanning from the upper nodes, dead leaves hanging below.
    Returns (stalks, leaves[, plumes])."""
    foot_y = H - 4 if foot_y is None else foot_y
    spread = spread or W * 0.32
    stalks, leaves, plumes = [], [], []
    for i in range(n):
        x = W / 2 + rnd.uniform(-spread, spread)
        h = rnd.uniform(*tall)
        lean = (x - W / 2) * rnd.uniform(0.15, 0.4) + rnd.normal(0, 10)
        spine, tube = stalk(rnd, x, foot_y, h, lean, width=float(rnd.uniform(6, 8)))
        stalks.append(tube)
        a, b = np.asarray(spine[0], float), np.asarray(spine[2], float)
        for k in range(rnd.integers(5, 8)):
            t = rnd.uniform(0.62, 0.98)
            leaves.append(leaf(rnd, r1(a + (b - a) * t), 1 if rnd.random() < 0.5 + lean / 400 else -1, rnd.uniform(130, 220), rnd.uniform(9, 13)))
        for k in range(rnd.integers(1, 4)):
            t = rnd.uniform(0.2, 0.55)
            stalks.append(leaf(rnd, r1(a + (b - a) * t), 1 if rnd.random() < 0.5 else -1, rnd.uniform(60, 110), rnd.uniform(7, 10), dead=True))
        if i < plume:
            tip = b + np.array([rnd.normal(0, 6), -rnd.uniform(70, 110)])
            stalks.append(op('tube', spine=[r1(b), r1((b + tip) / 2 + np.array([rnd.normal(0, 3), 0])), r1(tip)], width=[3, 2], ribs=0))
            for k in range(11):
                s = tip + np.array([rnd.normal(0, 2), 4 + k * 6])
                e = s + np.array([rnd.normal(0, 8) + (k - 5) * 3.5, -rnd.uniform(44, 76)])
                m = (s + e) / 2 + np.array([rnd.normal(0, 3), 0])
                nrm = np.array([-(e - s)[1], (e - s)[0]]) / max(1e-6, np.hypot(*(e - s))) * rnd.uniform(1.6, 2.6)
                plumes.append(op('form', points=[r1(s), r1(m + nrm), r1(e), r1(m - nrm)], along=[r1(s), r1(e)], fine=True, lo=0.02, hi=0.3, width=0.8))
    return stalks, leaves, plumes


def cana(seed, w, n, plume=0):
    """A clump w wide at its foot, on a sheet with room for its leaves to arch out and up."""
    rnd = np.random.default_rng(seed)
    W, H = w + 300, 620 if plume else 540
    stalks, leaves, plumes = cane_clump(rnd, W, H, n, spread=w * 0.32, tall=(300, 370), plume=plume)
    base = [op('scribble', region=[[W / 2 - w * 0.4, H - 10], [W / 2 + w * 0.4, H - 10], [W / 2 + w * 0.45, H], [W / 2 - w * 0.45, H]], density=0.8)]
    cards = [card(W, H, seed, 'ocre', base + stalks), card(W, H, seed + 1, 'turquesa', leaves)]
    if plume:
        cards.append(card(W, H, seed + 2, 'papel', plumes))
    return cards


def wall_crest(W):
    """The top of the standing field across a guardarraya, whole waves across the sheet so it repeats."""
    return lambda x: 170 + 18 * np.sin(2 * np.pi * x / W * 3) + 10 * np.sin(2 * np.pi * x / W * 7 + 1.3)


def wall_stalk(seeds, x, G, h, lean, leaf_scale=1.0):
    """One stalk of the field and its leaves, from its own two seeds, so a copy of it draws the same."""
    r2 = np.random.default_rng(int(seeds[0]))
    spine, tube = stalk(r2, x, G, h, lean, width=6)
    a, b = np.asarray(spine[0], float), np.asarray(spine[2], float)
    r3 = np.random.default_rng(int(seeds[1]))
    leaves = []
    for k in range(7):
        t = r3.uniform(0.7, 0.98) if k < 4 else r3.uniform(0.25, 0.65)
        leaves.append(leaf(r3, r1(a + (b - a) * t), 1 if r3.random() < 0.5 else -1, r3.uniform(110, 180) * (1 if k < 4 else 0.7) * leaf_scale, r3.uniform(8, 11),
                           bend=(50, 110) if k < 4 else (80, 140)))
    return tube, leaves


def wall_stalks(rnd, W, G, crest):
    """The field's stalks in order as (x, stalk, leaves); those near an edge are drawn again a sheet off, so the sheet repeats."""
    step = 26
    for x in np.arange(-step, W + step, step):
        x = x + rnd.uniform(-8, 8)
        h = G - crest(x) + rnd.uniform(-10, 30)
        if h < 40:
            continue
        lean = rnd.normal(0, 12)
        copies = [x] + ([x + W] if x < 60 else []) + ([x - W] if x > W - 60 else [])
        seeds = rnd.integers(0, 1 << 30, 2)
        for c in copies:
            yield (c,) + wall_stalk(seeds, c, G, h, lean)


def cane_wall(seed, W=1600, H=440):
    """The standing field seen across a guardarraya: dark between the stalks, pale stalks in front, a ragged crest of leaves.
    It repeats: what falls off one edge is drawn again at the other."""
    rnd = np.random.default_rng(seed)
    G = H - 4
    crest = wall_crest(W)
    inside = [[0, G]] + [r1([x, crest(x) + 40]) for x in np.linspace(0, W, 41)] + [[W, G]]
    stalks = [op('fill', points=inside), op('hatch', region=inside, lo=0.7, hi=1.0, passes=4, spacing=2.0, angle=84)]
    leaves = []
    for _, tube, lv in wall_stalks(rnd, W, G, crest):
        stalks.append(tube)
        leaves += lv
    return [card(W, H, seed, 'ocre', stalks), card(W, H, seed + 1, 'turquesa', leaves)]


#--- An end sheet's first WALL_OVERLAP px (its last, at the west) draw the wall's own edge again, laid over it, so the wall runs on into
#--- its end with no seam; then the field runs to its edge and its stragglers over WALL_TAPER, leaves room past it. The level places
#--- the ends by these.
WALL_OVERLAP, WALL_TAPER, WALL_ROOM = 320, 360, 160


def cane_wall_end(seed, east, wall_seed=4151, W=1600, H=440):
    """Where a field ends at a guardarraya: the wall's edge drawn again, then the field at its full height to a ragged edge, the
    dark between the stalks stopping there behind the last of them, the edge stalks thick with leaves hanging out over it, and
    beyond it a few stalks standing apart at their own heights and a young shoot or two. Its own drawing at each end, so each runs
    on from the wall's edge."""
    G, OV, T, M = H - 4, WALL_OVERLAP, WALL_TAPER, WALL_ROOM
    WE = OV + T + M
    crest = wall_crest(W)
    rnd = np.random.default_rng(seed)
    #--- Sheet x to the wall's x; out is the way the field ends, +1 east, -1 west; how far out a sheet x is from the wall's edge.
    shift = OV - W if east else WE - OV
    out = 1 if east else -1
    edge0 = OV if east else WE - OV
    past = lambda x: (x - edge0) * out
    rim = T * 0.42
    #--- The dark between the stalks: the wall's own top to the rim, then down the rim, ragged.
    #--- Its rim a stalk's width inside the last full ones, so they stand at the very edge and their leaves hang over it.
    dark = rim - 40
    top = [r1([x, crest(x - shift) + 40]) for x in np.arange(0, WE + 1, 40.0) if past(x) <= dark - 30]
    ex = edge0 + out * dark
    for y in np.linspace(crest(ex - shift) + 40, G, 9):
        top.append(r1([ex + out * rnd.uniform(-26, 4), y]))
    top = sorted(top, key=lambda q: q[0]) if east else sorted(top, key=lambda q: -q[0])[::-1]
    inside = ([[0, G]] + top + [[ex - out * 8, G]]) if east else ([[ex - out * 8, G]] + top + [[WE, G]])
    stalks = [op('fill', points=inside), op('hatch', region=inside, lo=0.7, hi=1.0, passes=4, spacing=2.0, angle=84)]
    leaves = []
    #--- The wall's own stalks reaching into the overlap, leaves and all.
    near = (lambda x: x >= W - OV - 200) if east else (lambda x: x <= OV + 200)
    for x, tube, lv in wall_stalks(np.random.default_rng(wall_seed), W, G, crest):
        if near(x):
            stalks.append(shift_op(tube, shift))
            leaves += [shift_op(o, shift) for o in lv]
    #--- The field on to its rim at full height, then the stalks standing apart.
    d = 60.0
    while d < T * 0.92:
        x = edge0 + out * (d + rnd.uniform(-8, 8))
        full = G - crest(x - shift) + rnd.uniform(-10, 30)
        beyond = d > rim
        h = full * (rnd.uniform(0.92, 1.05) if not beyond else (rnd.uniform(0.25, 0.4) if rnd.random() < 0.2 else rnd.uniform(0.62, 1.0)))
        lean = rnd.normal(0, 12) + out * (rnd.uniform(8, 26) if d > rim - 60 else 0)
        seeds = rnd.integers(0, 1 << 30, 2)
        d += rnd.uniform(22, 30) if not beyond else rnd.uniform(26, 52)
        if beyond and rnd.random() < 0.3:
            continue
        spine, tube = stalk(np.random.default_rng(int(seeds[0])), x, G, h, lean, width=6)
        stalks.append(tube)
        a, b = np.asarray(spine[0], float), np.asarray(spine[2], float)
        r3 = np.random.default_rng(int(seeds[1]))
        #--- Leaves at the crown; down the stalk too near the rim, most of them hanging out over it, and a dead one or two.
        n_low = 6 if d > rim - 80 else 3
        for k in range(4 + n_low):
            crown = k < 4
            t = r3.uniform(0.7, 0.98) if crown else r3.uniform(0.25, 0.7)
            side = out if (not crown and r3.random() < 0.75) else (1 if r3.random() < 0.5 else -1)
            leaves.append(leaf(r3, r1(a + (b - a) * t), side, r3.uniform(110, 180) * (1 if crown else 0.8), r3.uniform(8, 11),
                               bend=(50, 110) if crown else (80, 140)))
        for k in range(int(r3.integers(0, 3))):
            stalks.append(leaf(r3, r1(a + (b - a) * r3.uniform(0.2, 0.5)), out if r3.random() < 0.6 else -out, r3.uniform(60, 100), r3.uniform(7, 10), dead=True))
    return [card(WE, H, seed, 'ocre', stalks), card(WE, H, seed + 1, 'turquesa', leaves)]


def cortada(seed):
    """Cut cane in the trash: two bundles lying tied with a cane leaf, and a heap ready for the cart."""
    rnd = np.random.default_rng(seed)
    W, H = 420, 120
    G = H - 4
    ops = [op('scribble', region=[[10, G - 8], [W - 10, G - 8], [W, G], [0, G]], density=0.6)]
    #--- The heap first, behind.
    for _ in range(40):
        a = rnd.uniform(220, 300)
        y = rnd.uniform(G - 70 + abs(a - 260) * 0.3, G - 6)
        ops.append(op('tube', spine=[[round(a, 1), round(y, 1)], [round(a + rnd.uniform(110, 160), 1), round(y + rnd.uniform(-10, 10), 1)]], width=float(rnd.uniform(5, 7)), ribs=0,
                      bands=[round(float(f), 2) for f in sorted(rnd.uniform(0.1, 0.9, 3))], hi=0.65))
    for bx, by in ((20, G - 10), (60, G - 34)):
        for k in range(9):
            y = by - k % 3 * 6 - rnd.uniform(0, 3)
            ops.append(op('tube', spine=[[bx + rnd.uniform(-6, 6), round(y, 1)], [bx + 170 + rnd.uniform(-8, 8), round(y - 6 + rnd.uniform(-2, 2), 1)]], width=6.5, ribs=0,
                          bands=[0.22, 0.47, 0.71], hi=0.65, cap='socket' if k == 4 else None))
        ops.append(op('outline', points=[[bx + 82, by - 20], [bx + 88, by + 4], [bx + 96, by - 22]], width=2.4, weight=1.0))
    ops = [{k: v for k, v in o.items() if v is not None} for o in ops]
    ops.append(op('grass', line=[[0, G - 1], [W, G - 1]], spacing=[10, 20], height=[6, 16]))
    return [card(W, H, seed, 'ocre', ops)]


def paja(seed, W=1600, H=60):
    """The trash of a cut field: dry leaves and broken cane lying every way over the ground, along his line; repeats."""
    rnd = np.random.default_rng(seed)
    G = H - 6
    ops = []
    for _ in range(int(W / 7)):
        x, y = rnd.uniform(-40, W + 40), rnd.uniform(G - 22, G)
        a = rnd.normal(0, 0.35) + (np.pi if rnd.random() < 0.5 else 0)
        L = rnd.uniform(30, 90)
        e = np.array([x, y]) + np.array([np.cos(a), np.sin(a) * 0.3]) * L
        for dx in ([0, W] if x < 90 else [0, -W] if x > W - 90 else [0]):
            if rnd.random() < 0.25:
                ops.append(op('tube', spine=[r1([x + dx, y]), r1(e + [dx, 0])], width=4, ribs=0, bands=[0.5], hi=0.6))
            else:
                ops.append(op('outline', points=[r1([x + dx, y]), r1((np.array([x + dx, y]) + e + [dx, 0]) / 2 + [0, rnd.normal(0, 2)]), r1(e + [dx, 0])], width=1.2, weight=0.9))
    return [card(W, H, seed, 'ocre', ops)]


#--- The ox, a cut-out rig the game plays live (Ox in WorldObjects/Creatures): each part drawn facing east about its own pivot.
#--- Pivots and attach points, in each part's own pixels. Written beside the images as <prefix>.rig.json for the game to read.
OX_RIG = {
    'Body': {'Origin': [138, 206], 'NeckAt': [214, 80], 'TailAt': [44, 66]},
    'Neck': {'Origin': [34, 50], 'HeadAt': [82, 42]},
    'Head': {'Origin': [13, 26], 'EarAt': [23, 25], 'FarEarAt': [20, 21], 'EyeAt': [33, 29], 'JawAt': [40, 56], 'YokeAt': [21, 17]},
    'Jaw': {'Origin': [3, 5]},
    'Ear': {'Origin': [27, 7]},
    'Tail': {'Origin': [10, 4], 'TipAt': [10, 82]},
    'Switch': {'Origin': [14, 3]},
    'Lid': {'Origin': [5, 3]},
    'Yoke': {'Origin': [17, 14]},
}
#--- The head and what hangs on it are drawn at HS of the first design, so the head is an ox's for the body.
HS = 0.65


def scaled(ops, k):
    """An op list drawn k times as large: its points, radii and widths."""
    pts = ('Points', 'Spine', 'Region', 'Path', 'Along', 'Edge', 'Line')
    out = []
    for o in ops:
        o = dict(o)
        for key in pts:
            if key in o:
                o[key] = [[round(x * k, 1), round(y * k, 1)] for x, y in o[key]]
        if 'At' in o:
            o['At'] = [round(o['At'][0] * k, 1), round(o['At'][1] * k, 1)]
        for key in ('R', 'Reach'):
            if key in o:
                o[key] = round(o[key] * max(k, 0.8), 2)
        if 'Width' in o and o['Op'] == 'tube':
            o['Width'] = [round(w * k, 1) for w in o['Width']] if isinstance(o['Width'], list) else round(o['Width'] * k, 1)
        out.append(o)
    return out


def coat(dark):
    """A coat's tones: the white cebú on papel shaded lightly, the dark criollo on brown worked closer."""
    return dict(lo=0.22, hi=0.95) if dark else dict(lo=0.04, hi=0.7)


def ox_body(seed, dark):
    """The body and legs, the far pair darker behind: the hump over the shoulders, the dewlap hanging, the ribs showing, the hooves black."""
    t = coat(dark)
    hind = [[38, 92], [74, 100], [70, 126], [62, 148], [66, 164], [64, 194], [68, 204], [52, 204], [54, 194], [52, 166], [44, 150], [36, 122]]
    fore = [[198, 116], [222, 120], [218, 146], [216, 166], [218, 194], [222, 204], [206, 204], [206, 194], [204, 168], [200, 146]]
    def leg(pts, dx, dy, far):
        p = [[x + dx, y + dy] for x, y in pts]
        sp = [[p[0][0] + 14, p[0][1] + 2], [p[0][0] + 16, 160 + dy], [p[0][0] + 16, 202 + dy]]
        return [op('form', points=p, along=sp, lo=t['lo'] + (0.3 if far else 0.05), hi=1.0 if far else t['hi'] + 0.1, width=1.5),
                op('scribble', region=[[p[6][0], 194 + dy], [p[5][0] + 2, 194 + dy], [p[6][0] + 2, 204 + dy], [p[7][0], 204 + dy]], density=1.0)]
    body = [[52, 62], [38, 74], [30, 92], [34, 112], [50, 124], [80, 128], [120, 132], [160, 134], [192, 128], [212, 132], [228, 128],
            [238, 104], [242, 76], [236, 38], [218, 28], [200, 30], [184, 44], [150, 52], [110, 54], [76, 56]]
    ops = [op('scribble', region=[[40, 200], [240, 200], [250, 208], [30, 208]], density=0.7)]
    ops += leg(hind, 18, -3, True) + leg(fore, -16, -3, True)
    ops += [op('form', points=body, along=[[34, 92], [120, 100], [200, 98], [240, 84]], width=1.8, **t)]
    ops += leg(hind, 0, 0, False) + leg(fore, 0, 0, False)
    ops += [op('shadow', points=[[60, 124], [200, 128], [200, 156], [60, 152]], edge=[[60, 126], [200, 130]], reach=20, hi=0.8),
            op('hatch', region=[[184, 46], [236, 40], [254, 58], [226, 70], [196, 64]], lo=0.15, hi=0.6, angle=110),
            op('outline', points=[[196, 64], [210, 110], [206, 140]], width=1.2, weight=0.7),
            op('outline', points=[[56, 70], [78, 100], [74, 130]], width=1.2, weight=0.7)]
    for x in (124, 146, 166):
        ops.append(op('outline', points=[[x - 6, 80], [x + 2, 98], [x, 120]], width=0.9, weight=0.4))
    return [card(300, 210, seed, 'brown' if dark else 'papel', ops)]


def ox_neck(seed, dark):
    """The neck and the dewlap hanging under it, a part of its own so the head can go down to the grass: pivots in the shoulder,
    its base tucked under the body's front, the head hung at its end. Drawn in the body's pixels less (180, 30)."""
    t = coat(dark)
    neck = [[196, 52], [236, 40], [256, 54], [272, 68], [276, 86], [266, 104], [258, 126], [250, 146], [240, 160], [226, 158], [212, 140], [200, 110], [194, 80]]
    ops = [op('form', points=neck, along=[[200, 80], [240, 74], [272, 78]], width=1.6, **t)]
    for k in range(3):
        ops.append(op('outline', points=[[244 - k * 6, 124 + k * 10], [236 - k * 4, 146 + k * 4], [226 - k * 2, 154 + k * 2]], width=1.0, weight=0.6))
    ops.append(op('hatch', region=[[200, 60], [236, 48], [244, 70], [210, 84]], lo=0.15, hi=0.55, angle=110))
    moved = []
    for o in ops:
        o = dict(o)
        for key in ('Points', 'Along', 'Region'):
            if key in o:
                o[key] = [[x - 180, y - 30] for x, y in o[key]]
        moved.append(o)
    return [card(110, 140, seed, 'brown' if dark else 'papel', moved)]


def ox_head(seed, dark, yoked=False):
    """The head hanging forward: forehead, a dark eye, the nostril and its iron ring (the machine: a ribbed eye), horns curving up and forward."""
    t = coat(dark)
    head = [[14, 28], [28, 18], [48, 20], [64, 30], [80, 46], [94, 62], [106, 74], [114, 86], [118, 100], [112, 110], [98, 112], [86, 104], [66, 94], [46, 82], [26, 68], [10, 50]]
    ops = [op('tube', spine=[[24, 26], [24, 12], [32, 2]], width=[8, 3], ribs=0, hi=1.0),
           op('form', points=head, along=[[20, 40], [60, 58], [110, 96]], width=1.6, **t),
           op('hatch', region=[[92, 66], [114, 88], [116, 104], [100, 106], [84, 90]], lo=0.4, hi=0.95, angle=40),
           op('form', points=[[44, 44], [50, 40], [56, 44], [50, 48]], sharp=False, lo=0.85, hi=1.0, width=1.2),
           op('dot', at=[51, 43], r=1.0),
           op('dot', at=[110, 94], r=3.0),
           op('port', at=[112, 103], r=5.5, ribbed=True),
           op('outline', points=[[114, 107], [102, 105], [90, 100]], width=1.2),
           op('tube', spine=[[30, 26], [38, 12], [48, 3], [60, 2]], width=[10, 4], ribs=0, hi=0.55 if not dark else 0.7),
           op('hatch', region=[[18, 28], [34, 22], [42, 30], [26, 38]], lo=0.3, hi=0.8, angle=120)]
    return [card(round(140 * HS), round(120 * HS), seed, 'brown' if dark else 'papel', scaled(ops, HS))]


def ox_small(seed, dark, part):
    """The small parts: the jaw, an ear, the tail, its switch, a shut eyelid."""
    t = coat(dark)
    paper = 'brown' if dark else 'papel'
    if part == 'Jaw':
        return [card(40, 20, seed, paper, scaled([op('form', points=[[2, 4], [20, 2], [44, 8], [56, 14], [54, 22], [40, 24], [20, 18], [4, 12]], along=[[4, 8], [54, 18]], **t)], HS))]
    if part == 'Ear':
        return [card(32, 16, seed, paper, scaled([op('form', points=[[46, 6], [30, 2], [12, 4], [2, 12], [12, 18], [30, 21], [46, 16]], along=[[44, 11], [4, 12]], **t),
                                                  op('hatch', region=[[30, 10], [12, 9], [8, 13], [30, 15]], lo=0.5, hi=0.9, angle=0)], HS))]
    if part == 'Tail':
        return [card(20, 86, seed, paper, [op('tube', spine=[[10, 2], [10, 44], [10, 84]], width=[8, 4], ribs=0, hi=0.9 if dark else 0.7)])]
    if part == 'Switch':
        hair = [op('form', points=[[10, 0], [18, 0], [24, 20], [22, 40], [14, 46], [6, 40], [4, 20]], along=[[14, 0], [14, 46]], lo=0.5, hi=1.0)]
        for k in range(7):
            hair.append(op('outline', points=[[14 + (k - 3) * 1.5, 4], [14 + (k - 3) * 2.5, 26], [14 + (k - 3) * 3.2, 44]], width=0.9, weight=0.8))
        return [card(28, 48, seed, 'brown', hair)]
    if part == 'Lid':
        return [card(10, 7, seed, paper, [op('form', points=[[1, 3.5], [5, 0.8], [9, 3.5], [5, 6]], lo=0.1, hi=0.6, width=1.0)])]


def ox_yoke(seed):
    """The yoke's end on the brow behind the horns, seen end on: the beam's cut end with a riveted plate, the lashings round the horns."""
    ops = [op('form', points=[[6, 10], [44, 6], [50, 20], [44, 36], [8, 38], [2, 24]], along=[[4, 22], [48, 22]], lo=0.1, hi=0.8),
           op('rivets', path=[[14, 14], [40, 12]], spacing=8, r=1.6)]
    for k in range(4):
        ops.append(op('outline', points=[[4 + k * 11, 4], [8 + k * 11, 22], [4 + k * 11, 40]], width=1.8, weight=1.0))
    return [card(34, 29, seed, 'brown', scaled(ops, HS))]


def write_rigs():
    """The rig beside the images, under each coat's prefix, for the game."""
    import json
    for prefix in ('BP402OX', 'BP403OX'):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Rigs', prefix + '.rig.json')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(Note='The ox rig: each part\'s pivot (Origin) and where the next one hangs, in that part\'s own pixels. Written by tools/ballpen/countryside.py.',
                           Parts=OX_RIG, Yoke='BP404OXYOKE'), f, indent=1)
            f.write('\n')


def ox_entries():
    out = []
    for prefix, dark, base in (('BP402OX', False, 4021), ('BP403OX', True, 4031)):
        who = 'the dark criollo, on brown' if dark else 'the white cebú, on papel'
        out.append((prefix + 'BODY', f'The ox, {who}: body and legs, the far pair darker; a part of the Ox rig.', lambda d=dark, b=base: ox_body(b, d), {}))
        out.append((prefix + 'HEAD', f'The ox, {who}: the head, horns and the iron nose ring; a part of the Ox rig.', lambda d=dark, b=base: ox_head(b + 1, d), {}))
        out.append((prefix + 'NECK', f'The ox, {who}: the neck and dewlap, pivoting in the shoulder; a part of the Ox rig.', lambda d=dark, b=base: ox_neck(b + 9, d), {}))
        for k, part in enumerate(('Jaw', 'Ear', 'Tail', 'Switch', 'Lid')):
            out.append((prefix + part.upper(), f'The ox, {who}: its {part.lower()}; a part of the Ox rig.', lambda d=dark, b=base, p=part, k=k: ox_small(b + 2 + k, d, p), {}))
    out.append(('BP404OXYOKE', "The yoke's end on a yoked ox's brow, the lashings round its horns; a part of the Ox rig.", lambda: ox_yoke(4041), {}))
    return out


#--- Name, note, the drawings stacked (the first is the entry, the rest its Stack), sheet extras.
DRAWINGS = [
    ('BP381BOHIO', "A whitewashed bohío: a steep shaggy guano hip, a cumbrera frayed at its pole, a dark plinth, a window with balusters. Its door is BP021BOHIO's from the west.",
     lambda: bohio(3811), {}),
    ('BP382BOHIOPORTAL', 'A bohío with a portal on four horcones off its west end, a taburete under it. On papel.', lambda: portal(3821, 'papel'), {}),
    ('BP382BOHIOPORTALB', 'The same bohío with its portal, the boards on ocre.', lambda: portal(3825, 'ocre'), {}),
    ('BP383CHOZA', 'A small bohío of yagua and palm boards, one plank door, its guano low.', lambda: choza(3831), {}),
    ('BP384BOHIOTABLA', 'A bohío of weathered horizontal palm boards, grey and gapped, a plank door and a board shutter.', lambda: tabla(3841), {}),
    ('BP385BOHIODOBLE', "The double bohío of a sitio: a big house behind, a lower one in front of its west half, a third roof past both.", lambda: doble(3851), {}),
    ('BP386TABACO', 'A casa de tabaco gable end on: a tall front of grey boards, the door low, two shutters high, the guano slope going back east.', lambda: tabaco(3861), {}),
    ('BP387TABACOLARGO', 'A casa de tabaco from its long side, for behind the fields: the lit west gable, the great guano slope, a lean-to east.',
     lambda: tabaco_largo(3871), {'Mipmaps': True}),
    ('BP388TABACOPAJA', 'The all-thatch casa de tabaco: an A to the ground, its gable thatched and tied with cujes. For far off.', lambda: tabaco_paja(3881), {'Mipmaps': True}),
    ('BP390POZO', 'The well by the house: a round lime-washed brocal, two forked horcones, the roldana on its crossbar, the rope, a bucket on the rim.', lambda: pozo(3901), {}),
    ('BP391POZOB', "A poorer well: a curb of field stones, one crooked forked post, its arm out over the mouth with the pulley.", lambda: pozo_b(3911), {}),
    ('BP392BOMBA', "A cast-iron pitcher pump, its spout ending in a beast's head, the curved handle on its link.", lambda: bomba(3921), {}),
    ('BP393BOMBACANOA', 'The pump on a plank well cover, a canoa of half a log under its spout.', lambda: bomba_canoa(3931), {}),
    ('BP394CARRETACANA', 'The cane cart empty: great wheels, a plank bed, stakes all round with poles lashed across, the pértiga forward.', lambda: carreta(3941), {}),
    ('BP394HORQUETA', "The forked stick a cart's pértiga rests on while its oxen are away.", lambda: horqueta(3945), {}),
    ('BP395CARRETACARGA', 'The cane cart loaded, the cane stacked lengthwise over its stakes, ragged ends out.', lambda: carreta(3951, load=True), {}),
    ('BP396CARRETACAJA', 'The boxed cart of the vegas and sitios: plank sides, corner posts, the great wheels; weathered grey.', lambda: caja(3961), {}),
    ('BP397CARRETAROTA', 'A cart left to rot: the bed down on its axle end, stakes broken, its wheel off and leaning on it, weeds through.', lambda: rota(3971), {}),
    ('BP398RUEDA', 'A loose cart wheel lying flat in the grass.', lambda: rueda(3981), {}),
    ('BP399ARADO', 'The arado criollo unyoked at a furrow: the iron share in the earth, the one handle up, the long beam down in the dirt.', lambda: arado(3991), {}),
    ('BP400ARADOCAIDO', 'The wooden plow lying on its side in the weeds at a field\'s edge.', lambda: arado(4001, fallen=True), {}),
    ('BP401YUGO', 'The yoke lying in the grass by a cart without its oxen, the iron ring at its middle, its lashings loose.', lambda: yugo(4011), {}),
    ('BP410CANA1', 'A clump of standing cane, narrow: jointed stalks on ocre, leaves on turquesa, dead leaves hanging. In front with Sway, or on his line.',
     lambda: cana(4101, 160, 4), {'Mipmaps': True}),
    ('BP411CANA2', 'A clump of standing cane.', lambda: cana(4111, 220, 6), {'Mipmaps': True}),
    ('BP412CANA3', 'A clump of standing cane, wide.', lambda: cana(4121, 280, 8), {'Mipmaps': True}),
    ('BP413CANA4', 'A clump of standing cane, the widest.', lambda: cana(4131, 340, 10), {'Mipmaps': True}),
    ('BP414CANAFLOR', "A clump of cane in flower, the guin's pale plumes over it.", lambda: cana(4141, 240, 6, plume=3), {'Mipmaps': True}),
    ('BP415CANAWALL', 'The standing field across a guardarraya, for depth 0.5-0.9: dark inside, pale stalks, a ragged crest of leaves; repeats without a seam.',
     lambda: cane_wall(4151), {'Mipmaps': True}),
    ('BP416CANAWALLEND', "The field's east end: BP415's east edge drawn again over it, the field at full height to a ragged leafy edge, stalks apart past it.",
     lambda: cane_wall_end(4161, True), {'Mipmaps': True}),
    ('BP419CANAWALLWEST', "The field's west end: BP415's west edge drawn again over it, its ragged leafy edge to the west.",
     lambda: cane_wall_end(4191, False), {'Mipmaps': True}),
    ('BP417CANACORTADA', 'Cut cane in the trash: two bundles tied with a leaf, and a heap ready for the cart.', lambda: cortada(4171), {}),
    ('BP418PAJA', "The cut field's trash along his line, dry leaves and broken cane lying every way; repeats.", lambda: paja(4181), {}),
]


def plain(o):
    """numpy numbers out of a drawing, rounded, so it writes as JSON."""
    if isinstance(o, dict):
        return {k: plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), 2)
    return o


def build(only=()):
    entries = []
    write_rigs()
    for name, note, make, extra in DRAWINGS + ox_entries():
        if only and name not in only:
            continue
        cards = make()
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
