"""The ingenio at the east end of L5 (INGENIO_PLAN.md): the casa de calderas he gets into by a rope to its loft window, its halls
inside (the engine and its flywheel, the trapiche, the cane wagon, the gallery over the furnaces, the purging house), the way out
over the lean-to's roof, and the flooded batey after it. Drawn after Inside's farm (Fabio's refs, game refs/inside/group 2), in pen.

The world numbers the level is laid by live here too, so a picture and the solid it stands for cannot drift apart:
tools/levels/l7_ingenio.py imports them. Writes each art/ballpen/<Name>.json and its sheet entry; change this and rerun it:
    py tools/ballpen/ingenio.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from countryside import boxd

#--- The world: his line through the batey and the halls, the west wall and its loft window, the rope's beam.
GROUND = 690
WALL_W, WALL_E, WALL_T = 20800, 34800, 40
SILL, WIN_TOP = 310, 128
PIVOT = (20752, 104)
ROPE = 640
#--- Four halls, no hole in any floor (Fabio, 2026-11-13): each partition is a wall the height of the building with its way through low.
P1, P2, P3 = 24800, 28400, 31800
#--- The loft he comes in on and the ladder down off it; the mill hall under it.
LOFT = (WALL_W + WALL_T, 21520)
LOFT_LADDER = LOFT[1] + 2
#--- The wagon's rails end at a buffer short of the gallery: stood on the wagon there, its edge is a jump and a reach away; from the floor it is not.
BUFFER_X = 23200
WAGON_X = BUFFER_X - 480
GALLERY_Y = 330
GALLERY = (BUFFER_X + 80, P1)
#--- The shutters in the first two partitions, the lever on the gallery that rolls up the first, the plate in the floor that holds up the second.
SHUTTER = (120, 230)
#--- The lever stands well back along the gallery from the shutter it works, both still in one view (Fabio, 2026-11-13).
LEVER_X = P1 - 560
PLATE = (P2 - 620, 220)
#--- The purging house (Fabio, 2026-11-14): two arc lamps on masts at the back sweep the floor, each its own stretch; a watchman on his
#--- lookout between them lets his dog loose on whoever their light finds; hogsheads to hide in under each sweep.
#--- Each lamp: its mast's x, the floor it sweeps from and to.
LAMPS = ((29380, 28860, 29860), (30830, 30360, 31360))
LAMP_Y = 170
LAMP_MAST = (80, GROUND - LAMP_Y + 26)
#--- The lamp's picture, pointing down from its trunnion at (W/2, 24); the lens 52 below it.
ARC_LAMP = (60, 92)
LOOKOUT_X, LOOKOUT_Y = 30010, 250
LOOKOUT = (220, GROUND - LOOKOUT_Y + 100 + 6)
WATCHMAN = (76, 130)
COVERS = (28990, 29340, 29690, 30430, 30790, 31150)
#--- The sugar store: the hoist up to the east loft, its opening, the lean-to's roof.
EAST_LOFT_Y = 230
EAST_LOFT = (WALL_E - 340, WALL_E)
BOARD = (160, 28)
BOARD_X = EAST_LOFT[0] - BOARD[0] - 4
#--- The east wall's old opening, kept only for BP701's drawing, which is no longer laid.
EXIT_TOP = 62
#--- The way out over the roofs (Fabio, 2026-11-14, Inside's "getting out"): no ladder and no door; the sugar store's east end is open
#--- under its eave beam, the east loft's floor running out onto the next building's roof, which rises from its gutter up to the ridge
#--- in front of the casa's back range; along the long roof past the vent stacks, and off its end into the mud. The view may rise to TOP_Y.
TOP_Y = -1100
ROOF_Y = -170
#--- The casa's upper body ends over the open end, its face down to the store's eave beam.
GABLE_X = WALL_E + WALL_T
#--- The halls show under the store's roof from SPLIT_X east, the day over it; west of it they fill the view as before.
SPLIT_X = 33200
RIDGE_Y, LOW_Y = -400, -340
EDGE_X = 37120
#--- The gutter where the next roof meets the wall, and where its slope reaches the ridge, about 30 degrees up.
GUTTER_X = WALL_E + WALL_T + 40
RIDGE_X = GUTTER_X + 1090
#--- The line he walks out of the store, west to east: the floor's end, the gutter, up the slope, along the ridge, down a step, to the end.
ROOF_LINE = ((WALL_E, EAST_LOFT_Y), (GUTTER_X, EAST_LOFT_Y), (RIDGE_X, RIDGE_Y), (36420, RIDGE_Y), (36420, LOW_Y), (EDGE_X, LOW_Y))
#--- The pictures of the roofs: the gable down to the eave beam and its cathead, then the two lengths of roof east of the wall, split on the ridge; corners in the world.
CATHEAD_X = GABLE_X + 120
GABLE_AT, GABLE_SIZE = (33100, -1160), (CATHEAD_X + 20 - 33100, ROOF_Y + 130 + 1160)
#--- The casa's back range behind the roof he climbs, stepping down east and gone behind the slope before the ridge: the store's back
#--- wall turns into it at WALL_E, so the open end shows building, never the hills (Inside's tall block behind the roof).
BACK_X1 = 35900
BACK_AT, BACK_SIZE = (WALL_E - 16, -560), (BACK_X1 - (WALL_E - 16), 300 + 560)
#--- The range behind the long roof, set further back and lighter, the boiling house's chimney out of it; its foot behind the roof's face.
FAR_X0, FAR_X1, FAR_TOP, FAR_FOOT = 36120, 37060, -1120, -200
FAR_AT, FAR_SIZE = (FAR_X0, FAR_TOP), (FAR_X1 - FAR_X0, FAR_FOOT - FAR_TOP)
ROOF_SPLIT = 36040
ROOFW_AT, ROOFE_AT = (WALL_E - 10, -840), (ROOF_SPLIT - 10, -840)
ROOF_FOOT = GROUND + 30
#--- Where the vent stacks stand on the ridge and the long roof, and how tall.
STACKS = ((36190, 300), (36380, 380), (36860, 220))
#--- The flooded batey, a wedge (Fabio, 2026-11-13): deepest at MUD_FLOOR where he comes down off the roofs' end, its bed rising
#--- steadily east to meet the plain at MUD[1], where the mud runs out to nothing; the mud stands at MUD_Y, a little under the plain.
MUD = (EDGE_X, EDGE_X + 1200)
MUD_FLOOR = 784
MUD_Y = 710
#--- How far east of the end wall the bed is deepest: a running leap off the roof comes down about 500 out, a walk off nearer.
MUD_DROP = 380

#--- The pictures that stand for the building, and their corners in the world.
FACADE = (1300, 1110)
FACADE_AT = (WALL_W - 160, GROUND - 1100)
#--- The dark that closes the view past each end wall while he is inside, drawn small and printed at DARK_SCALE.
DARK = (400, 480)
DARK_SCALE = 2.5
DARK_W_AT = (WALL_W + WALL_T - DARK[0] * DARK_SCALE, -410)
DARK_E_AT = (WALL_E, -410)


def op(name, **kw):
    return dict({'Op': name}, **{''.join(w.capitalize() for w in k.split('_')): v for k, v in kw.items()})


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def foot(W, H, x0=6, x1=None):
    x1 = W - 6 if x1 is None else x1
    return op('scribble', region=[[x0, H - 10], [x1, H - 10], [x1 + 4, H], [x0 - 4, H]], density=0.8)


def brick_patch(rnd, cx, cy, w, h):
    """Where the lime has come off a wall: a ragged patch of the brick under it, coursed."""
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    rim = [r1([cx + np.cos(t) * w / 2 * rnd.uniform(0.7, 1.1), cy + np.sin(t) * h / 2 * rnd.uniform(0.7, 1.1)]) for t in a]
    return [op('hatch', region=rim, lo=0.12, hi=0.35, spacing=3.2), op('courses', points=rim, course=9, block=24, weight=0.5)]


def chimney(rnd, x, base, top, w0, w1):
    """The mill's brick chimney: tapering, coursed, a band near its crown, darker down its shadow side."""
    body = [[x - w0 / 2, base], [x - w1 / 2, top], [x + w1 / 2, top], [x + w0 / 2, base]]
    ops = [op('form', points=body, sharp=True, fine=True, lo=0.14, hi=0.55, along=[[x, top], [x, base]]),
           op('courses', points=body, course=11, block=30, weight=0.45)]
    ops.append(op('form', points=box(x - w1 / 2 - 6, top + 26, x + w1 / 2 + 6, top + 40), sharp=True, lo=0.3, hi=0.8))
    return ops


def facade(seed):
    """The casa de calderas from the batey: its west corner, the hoist beam out over the rope, the loft's opening with its shutter
    swung back, tall louvred windows, the main door barred, a tiled roof under its ventilator, the chimney behind, a steam pipe
    ribbed like a hose down the wall."""
    rnd = np.random.default_rng(seed)
    W, H = FACADE
    fx, fy = FACADE_AT
    c, g, eave, ridge = WALL_W - fx, GROUND - fy, 430, 172

    def px(x, y):
        return [x - fx, y - fy]
    ops = chimney(rnd, 1022, ridge + 20, 4, 86, 58)
    #--- The ventilator along the ridge, its louvres, its own little roof.
    ops += [op('wall', points=box(430, 112, W, ridge + 4), lo=0.1, hi=0.45, grain=90),
            op('opening', at=[446, 122], size=[W - 460, 40], depth=8, louvers=8),
            op('tiles', points=[[408, 116], [W, 116], [W, 86], [418, 86]], width=12, hi=0.7)]
    ops += [op('tiles', points=[[c - 22, eave + 10], [W, eave + 10], [W, ridge], [c - 12, ridge]], width=15, hi=0.75),
            op('outline', points=[[c - 22, eave + 10], [W, eave + 10]], width=2.0)]
    ops += [op('wall', points=box(c, eave, W, g), lo=0.04, hi=0.3),
            op('courses', points=box(c, g - 190, W, g), course=17, block=50, weight=0.4)]
    for cx, cy, w, h in ((560, 520, 90, 54), (900, 690, 70, 46), (1180, 860, 60, 40), (330, 830, 74, 50)):
        ops += brick_patch(rnd, cx, cy, w, h)
    ops.append(op('shadow', points=box(c, eave + 8, W, eave + 70), edge=[[c, eave + 10], [W, eave + 10]], reach=46, hi=0.85))
    #--- Quoins down the corner, alternating long and short.
    for k, y in enumerate(range(eave + 14, g - 20, 38)):
        ops.append(op('form', points=box(c, y, c + (40 if k % 2 else 26), y + 34), sharp=True, lo=0.04, hi=0.22))
    #--- The tall windows, louvred; the main door under a segmental arch, planked and barred.
    for x in (440, 770, 1100):
        ops.append(op('opening', at=[x, 580], size=[100, 220], arch='round', depth=12, louvers=12))
        ops.append(op('form', points=box(x - 8, 800, x + 108, 812), sharp=True, lo=0.1, hi=0.4))
    ops.append(op('opening', at=[560, 880], size=[170, g - 880], arch='segment', depth=14, door=True, plank=12))
    ops.append(op('form', points=box(548, 980, 742, 996), sharp=True, lo=0.4, hi=0.9))
    ops.append(op('rivets', path=[[556, 988], [736, 988]], spacing=20, r=1.6))
    #--- The loft's opening: dark, its shutter swung back against the wall, the hoist beam over it on a knee brace.
    ox0, oy0 = px(WALL_W + 8, WIN_TOP)
    ox1, oy1 = px(WALL_W + 104, SILL)
    ops.append(op('opening', at=[ox0, oy0], size=[ox1 - ox0, oy1 - oy0], depth=16))
    ops.append(op('scribble', region=boxd(ox0 + 4, oy0 + 6, ox1 - 16, oy1), density=1.0))
    ops.append(op('form', points=box(ox1 + 4, oy0 + 4, ox1 + 62, oy1 - 2), sharp=True, lo=0.08, hi=0.4, angle=90))
    ops.append(op('courses', points=box(ox1 + 4, oy0 + 4, ox1 + 62, oy1 - 2), angle=90, joints=False, course=14, weight=0.55))
    for f in (0.25, 0.75):
        y = oy0 + (oy1 - oy0) * f
        ops.append(op('outline', points=[[ox1 + 4, y], [ox1 + 58, y]], width=1.6))
        ops.append(op('rivets', path=[[ox1 + 8, y], [ox1 + 54, y]], spacing=10, r=1.1))
    ops.append(op('form', points=box(ox0 - 6, oy1, ox1 + 6, oy1 + 12), sharp=True, lo=0.2, hi=0.6))
    bx, by = px(*PIVOT)
    ops.append(op('form', points=box(bx - 46, by - 46, c + 60, by - 26), sharp=True, lo=0.25, hi=0.8, angle=0))
    ops.append(op('tube', spine=[[bx - 30, by - 28], [c - 10, by + 40], [c + 2, by + 54]], width=11, style='groove', ribs=0.5, hi=0.7))
    ops.append(op('rivets', path=[[bx - 40, by - 36], [c + 50, by - 36]], spacing=18, r=1.5))
    #--- The block the rope runs over: a ribbed eye in an iron strap, the rope's pivot under it.
    ops.append(op('form', points=box(bx - 5, by - 28, bx + 5, by - 14), sharp=True, lo=0.4, hi=0.9))
    ops.append(op('port', at=[bx, by - 9], r=10, ribbed=True))
    #--- The steam pipe out of the wall and down it to the ground, banded, a socket where it leaves the masonry.
    ops.append(op('tube', spine=[[1236, 470], [1240, 700], [1238, g + 4]], width=18, style='groove', bands=[0.25, 0.6], hi=0.8))
    ops.append(op('port', at=[1236, 466], r=13, ribbed=True))
    ops.append(foot(W, H, c))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def roof_y(x):
    """The roof line he walks at x, from the store's floor end east; the higher side at the step."""
    for (x0, y0), (x1, y1) in zip(ROOF_LINE, ROOF_LINE[1:]):
        if x0 < x1 and x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ROOF_Y if x < ROOF_LINE[0][0] else LOW_Y


def gable(seed):
    """The casa de calderas' upper body over the sugar store, seen from the next roof as he comes out (Inside's tall building over
    the roofs): the high block with its louvred ventilators, a step down to a lower block, the iron water tank on stilts over it, a
    cornice at each step; dark, the day behind it. Its foot is the store's eave beam over the open east end he comes out by, a
    cathead out over it with its block and hook."""
    rnd = np.random.default_rng(seed)
    W, H = GABLE_SIZE
    gx, gy = GABLE_AT

    def p(x, y):
        return [x - gx, y - gy]
    step_x, low_top = 33980, -760
    r = ROOF_Y - gy
    high = [p(gx - 4, gy - 4), p(step_x, gy - 4), p(step_x, low_top - 12), p(step_x, ROOF_Y), p(gx - 4, ROOF_Y)]
    low = [p(step_x - 2, low_top + 10), p(GABLE_X, low_top + 10), p(GABLE_X, ROOF_Y), p(step_x - 2, ROOF_Y)]
    ops = [op('form', points=high, sharp=True, lo=0.5, hi=0.92, along=[p(33500, gy), p(33500, ROOF_Y)]),
           op('form', points=low, sharp=True, lo=0.42, hi=0.9, along=[p(34300, low_top), p(34300, ROOF_Y)]),
           op('courses', points=low, course=17, block=50, weight=0.3)]
    #--- Louvred ventilators high on the tall block, shuttered windows on the low one.
    for x in (33260, 33600):
        ops.append(op('opening', at=p(x, -1060), size=[130, 220], arch='round', depth=12, louvers=11))
    for x in (34140, 34400):
        ops.append(op('opening', at=p(x, -640), size=[96, 190], depth=10, louvers=10))
    #--- The cornices at the step and over the gable, overhanging east.
    ops.append(op('form', points=[p(step_x - 30, low_top - 14), p(GABLE_X + 22, low_top - 14), p(GABLE_X + 22, low_top + 8), p(step_x - 30, low_top + 8)],
                  sharp=True, lo=0.15, hi=0.55))
    ops.append(op('outline', points=[p(step_x - 30, low_top - 14), p(GABLE_X + 22, low_top - 14)], width=2.0))
    ops.append(op('form', points=[p(gx - 4, -1130), p(step_x + 24, -1130), p(step_x + 24, -1108), p(gx - 4, -1108)], sharp=True, lo=0.15, hi=0.55))
    #--- The water tank on its stilts over the low block, a hopper underneath: Inside's tank, riveted iron of the 1890s.
    tx0, tx1 = 34150, 34470
    for x in (tx0 + 20, tx0 + 120, tx1 - 120, tx1 - 20):
        ops.append(op('tube', spine=[[*p(x, low_top - 12)], [*p(x, -950)]], width=12, style='groove', ribs=0.4, hi=0.75))
    for a, b in ((tx0 + 20, tx0 + 120), (tx1 - 120, tx1 - 20), (tx0 + 120, tx1 - 120)):
        ops.append(op('outline', points=[p(a, low_top - 14), p(b, -945)], width=1.1))
        ops.append(op('outline', points=[p(b, low_top - 14), p(a, -945)], width=1.1))
    body = [p(tx0, -1100), p(tx1, -1100), p(tx1, -1000), p((tx0 + tx1) / 2 + 26, -930), p((tx0 + tx1) / 2 - 26, -930), p(tx0, -1000)]
    ops.append(op('form', points=body, sharp=True, lo=0.3, hi=0.85, along=[p(tx0, -1050), p(tx1, -1050)]))
    for y in (-1076, -1040, -1004):
        ops.append(op('rivets', path=[p(tx0 + 8, y), p(tx1 - 8, y)], spacing=14, r=1.3))
    ops.append(op('form', points=[p(tx0 - 10, -1100), p(tx1 + 10, -1100), p((tx0 + tx1) / 2, -1142)], sharp=True, lo=0.25, hi=0.75))
    ops.append(op('tube', spine=[[*p((tx0 + tx1) / 2, -932)], [*p((tx0 + tx1) / 2 + 6, low_top - 12)]], width=14, style='groove', bands=[0.5], hi=0.8))
    #--- The foot of the gable on the store's roof, its flashing, out to the gable's face.
    ops.append(op('form', points=[p(gx - 4, r + gy - 16), p(GABLE_X + 4, r + gy - 16), p(GABLE_X + 4, ROOF_Y + 6), p(gx - 4, ROOF_Y + 6)], sharp=True, lo=0.2, hi=0.6))
    #--- The store's eave beam under it, its end let out past the face: the open end's head, no wall under it.
    beam = [p(gx - 4, ROOF_Y + 6), p(GABLE_X + 26, ROOF_Y + 6), p(GABLE_X + 26, ROOF_Y + 30), p(gx - 4, ROOF_Y + 30)]
    ops.append(op('form', points=beam, sharp=True, lo=0.3, hi=0.75, angle=0))
    ops.append(op('form', points=box(*p(GABLE_X + 8, ROOF_Y + 8), *p(GABLE_X + 26, ROOF_Y + 28)), sharp=True, lo=0.1, hi=0.4))
    #--- The cathead over the open end for hoisting the hogsheads out: a beam out of the face, its brace, the block, the rope and hook.
    cy = ROOF_Y - 70
    ops.append(op('form', points=[p(GABLE_X - 10, cy - 12), p(CATHEAD_X, cy - 10), p(CATHEAD_X, cy + 10), p(GABLE_X - 10, cy + 12)], sharp=True, lo=0.3, hi=0.8, angle=0))
    ops.append(op('form', points=[p(GABLE_X, ROOF_Y - 6), p(GABLE_X + 74, cy + 8), p(GABLE_X + 88, cy + 10), p(GABLE_X, ROOF_Y + 6)], sharp=True, lo=0.3, hi=0.8))
    ops.append(op('ball', at=p(CATHEAD_X - 14, cy + 20), r=9))
    ops.append(op('outline', points=[p(CATHEAD_X - 14, cy + 28), p(CATHEAD_X - 13, ROOF_Y + 96)], width=1.4))
    ops.append(op('outline', points=[p(CATHEAD_X - 13, ROOF_Y + 96), p(CATHEAD_X - 13, ROOF_Y + 110), p(CATHEAD_X - 6, ROOF_Y + 116), p(CATHEAD_X + 1, ROOF_Y + 108)], width=2.0))
    for _ in range(8):
        ops.append(op('dot', at=r1([rnd.uniform(40, W - 80), rnd.uniform(60, r - 60)]), r=1.3))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Supersample': 2, 'Ops': ops}


def roofs(seed, x0, x1, at):
    """A length of the ingenio's roofs he walks out on, x0 to x1 (Inside's "getting out"): the tiles seen a little from above, the
    eave's board, the building dark under it to the ground; at the store's open east end, the end of its floor and the gutter where
    the roof comes down to it; along the ridge zinc patches nailed over the tiles and the vent stacks on their guy wires; at the end,
    the eave over the drop and the end wall going down into the mud."""
    rnd = np.random.default_rng(seed)
    ax, ay = at
    W, H = x1 - ax + 30, ROOF_FOOT - ay

    def p(x, y):
        return r1([x - ax, y - ay])
    far, eave = 30, 14
    #--- The building under the roof, from the store's east wall (west of it the halls show) to the end wall: dark to its foot.
    #--- Run off the picture at a split with the next length, so the hatching is as close at its edge as inside and the two meet with no seam.
    f0, f1 = max(x0 - (40 if x0 > WALL_E else 0), WALL_E), min(x1 + (60 if x1 < EDGE_X else 0), EDGE_X)
    top = [(f0, roof_y(f0))] + [q for q in ROOF_LINE if f0 < q[0] < f1] + [(f1, roof_y(f1))]
    face = [p(x, y + eave) for x, y in top] + [p(f1, ROOF_FOOT), p(f0, ROOF_FOOT)]
    ops = [op('form', points=face, sharp=True, lo=0.72, hi=1.0, rim=0.0, passes=4, spacing=2.2)]
    #--- Boards down the face, faint, all near black.
    for x in np.arange(f0 + 40, f1 - 20, 90):
        ops.append(op('outline', points=[p(x, roof_y(x) + eave + 20), p(x + rnd.uniform(-2, 2), ROOF_FOOT - 30)], width=0.7, weight=0.5))
    if x0 <= WALL_E < x1:
        #--- The store's floor beam running out past its open end, and the zinc gutter past it where the roof comes down to it.
        s = EAST_LOFT_Y
        ops.append(op('form', points=[p(WALL_E - 4, s), p(GABLE_X + 6, s), p(GABLE_X + 4, s + 18), p(WALL_E - 4, s + 18)], sharp=True, lo=0.2, hi=0.6, angle=0))
        ops.append(op('outline', points=[p(WALL_E - 4, s + 1), p(GABLE_X + 6, s + 1)], width=2.0))
        ops.append(op('form', points=[p(GABLE_X, s + 2), p(GUTTER_X + 6, s + 2), p(GUTTER_X + 6, s + 16), p(GABLE_X, s + 16)], sharp=True, lo=0.06, hi=0.35))
        ops.append(op('rivets', path=[p(GABLE_X + 6, s + 9), p(GUTTER_X, s + 9)], spacing=14, r=1.1))
    #--- The tiles, a band seen from a little above, and the eave's board under its near edge; the step down is a short wall of tiles' ends.
    for (a, ya), (b, yb) in zip(ROOF_LINE, ROOF_LINE[1:]):
        #--- From the sill to the gutter is stone and zinc, drawn above.
        if a == WALL_E:
            continue
        lo_, hi_ = max(a, x0), min(b, x1)
        if b == a and x0 <= a <= x1:
            ops.append(op('form', points=[p(a - 2, ya - far), p(a + 4, ya - far), p(a + 4, yb + eave), p(a - 2, yb + eave)], sharp=True, lo=0.4, hi=0.9))
            continue
        if hi_ <= lo_:
            continue
        y0, y1 = ya + (yb - ya) * (lo_ - a) / (b - a), ya + (yb - ya) * (hi_ - a) / (b - a)
        end = 16 if hi_ == EDGE_X else 0
        ang = 90 - np.degrees(np.arctan2(y1 - y0, hi_ - lo_))
        ops.append(op('tiles', points=[p(lo_, y0 - far), p(hi_ + end, y1 - far), p(hi_ + end, y1 + 2), p(lo_, y0 + 2)], width=12, angle=float(ang), hi=0.7))
        ops.append(op('form', points=[p(lo_, y0 + 2), p(hi_ + end, y1 + 2), p(hi_ + end, y1 + eave), p(lo_, y0 + eave)], sharp=True, lo=0.25, hi=0.75))
        ops.append(op('outline', points=[p(lo_, y0 + 1), p(hi_ + end, y1 + 1)], width=2.0))
    #--- Zinc sheets nailed over the broken tiles along the ridge, one board laid across.
    for x in (36540, 36980):
        if x0 <= x - 40 and x + 150 <= x1:
            w = rnd.uniform(90, 150)
            y = roof_y(x)
            ops.append(op('form', points=[p(x, y - far + 4), p(x + w, y - far + 2), p(x + w + 4, y - 2), p(x - 2, y)], sharp=True, lo=0.06, hi=0.35))
            ops.append(op('rivets', path=[p(x + 6, y - far + 8), p(x + w - 6, y - far + 6)], spacing=16, r=1.2))
    if x0 <= 36290 <= x1:
        y = roof_y(36290)
        ops.append(op('form', points=[p(36226, y - 6), p(36350, y - far - 6), p(36358, y - far + 2), p(36232, y + 2)], sharp=True, lo=0.2, hi=0.6))
    #--- The vent stacks, sheet iron, each on its guy wires to the tiles.
    for sx, h in STACKS:
        if not x0 + 130 <= sx <= x1 - 130:
            continue
        base = roof_y(sx) - 8
        top = base - h
        ops.append(op('tube', spine=[[*p(sx, base)], [*p(sx + rnd.uniform(-3, 3), (base + top) / 2)], [*p(sx, top + 20)]], width=24, style='groove',
                      bands=[0.2, 0.55, 0.85], hi=0.8))
        ops.append(op('form', points=[p(sx - 30, top + 22), p(sx + 30, top + 22), p(sx + 18, top - 4), p(sx - 18, top - 4)], sharp=True, lo=0.3, hi=0.85))
        ops.append(op('form', points=box(*p(sx - 16, top - 16), *p(sx + 16, top - 4)), sharp=True, lo=0.4, hi=0.9))
        tie = top + h * 0.3
        for dx in (-130, 120):
            ops.append(op('outline', points=[p(sx, tie), p(sx + dx * 0.5, (tie + roof_y(sx + dx)) / 2 + 6), p(sx + dx, roof_y(sx + dx) - 10)], width=0.9, weight=0.8))
            ops.append(op('ball', at=p(sx + dx, roof_y(sx + dx) - 10), r=3))
        ops.append(op('ball', at=p(sx, tie), r=4))
    if x0 < EDGE_X <= x1:
        #--- The end wall's corner, straight down into the mud.
        ops.append(op('outline', points=[p(EDGE_X, LOW_Y + eave), p(EDGE_X, ROOF_FOOT)], width=2.2))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Supersample': 2, 'Ops': ops}


def back_range(seed):
    """The casa's back range behind the roof he climbs out onto (Inside's tall block behind the roof): the store's back wall turns
    its corner into it at WALL_E, it steps down east and its lean-to shoulder slopes away behind the ridge; set back, so lighter than
    the gable; shuttered windows, a downpipe, a cornice at each step. Its foot is behind the roof's dark face."""
    rnd = np.random.default_rng(seed)
    W, H = BACK_SIZE
    bx, by = BACK_AT

    def p(x, y):
        return [x - bx, y - by]
    x0, step, shoulder, top, low = WALL_E - 16, 35300, 35570, -520, -380
    body = [p(x0, top), p(step, top), p(step, low), p(shoulder, low), p(BACK_X1, -250), p(BACK_X1, 300), p(x0, 300)]
    ops = [op('form', points=body, sharp=True, lo=0.24, hi=0.66, along=[p(35100, top), p(35100, 300)]),
           op('courses', points=body, course=17, block=50, weight=0.22)]
    #--- The cornices at the top and the step, and the shoulder's eave board down to where the roof hides it.
    ops.append(op('form', points=box(*p(x0, top - 14), *p(step + 22, top + 8)), sharp=True, lo=0.12, hi=0.45))
    ops.append(op('outline', points=[p(x0, top - 14), p(step + 22, top - 14)], width=1.8))
    ops.append(op('form', points=box(*p(step - 4, low - 14), *p(shoulder + 18, low + 8)), sharp=True, lo=0.12, hi=0.45))
    ops.append(op('form', points=[p(shoulder, low - 10), p(BACK_X1, -262), p(BACK_X1, -240), p(shoulder, low + 10)], sharp=True, lo=0.15, hi=0.5))
    for at, size, n in (((35010, -470), (84, 160), 9), ((35400, -330), (76, 140), 8), ((34960, -200), (84, 150), 8)):
        ops.append(op('opening', at=p(*at), size=list(size), depth=10, louvers=n))
    ops.append(op('tube', spine=[[*p(step - 12, top + 10)], [*p(step - 12, 300)]], width=10, style='groove', bands=[0.3, 0.7], hi=0.7))
    for _ in range(6):
        ops.append(op('dot', at=r1([rnd.uniform(40, W - 120), rnd.uniform(40, H - 200)]), r=1.2))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Supersample': 2, 'Ops': ops}


def far_range(seed):
    """The range behind the long roof, set further back than the back range and lighter for it (Inside's buildings in the haze): the
    purging house's tall block under its louvred lantern, a lean-to east of it, the boiling house's brick chimney rising between.
    Its foot is behind the roof's face, so only what stands over the roof is seen."""
    rnd = np.random.default_rng(seed)
    W, H = FAR_SIZE
    ax, ay = FAR_AT

    def p(x, y):
        return [x - ax, y - ay]
    light = dict(sharp=True, width=1.2, rim=0.0)
    block = [p(FAR_X0, -640), p(36660, -640), p(36660, FAR_FOOT), p(FAR_X0, FAR_FOOT)]
    ops = [op('form', points=block, lo=0.1, hi=0.36, **light), op('courses', points=block, course=18, block=52, weight=0.15)]
    ops.append(op('form', points=[p(36250, -712), p(36530, -712), p(36550, -640), p(36230, -640)], lo=0.12, hi=0.4, **light))
    for x in (36290, 36370, 36450):
        ops.append(op('opening', at=p(x, -704), size=[56, 56], depth=6, louvers=5, width=1.2))
    ops.append(op('form', points=box(*p(FAR_X0 - 6, -652), *p(36672, -636)), lo=0.08, hi=0.3, **light))
    ops.append(op('opening', at=p(36200, -560), size=[70, 130], depth=8, louvers=7, width=1.2))
    shed = [p(36640, -470), p(FAR_X1, -420), p(FAR_X1, FAR_FOOT), p(36640, FAR_FOOT)]
    ops += [op('form', points=shed, lo=0.12, hi=0.38, **light), op('courses', points=shed, course=18, block=52, weight=0.15)]
    #--- The chimney, tapering, coursed, its band near the crown.
    cx, w0, w1, top = 36800, 110, 62, FAR_TOP + 20
    stack = [p(cx - w0 / 2, FAR_FOOT), p(cx - w1 / 2, top), p(cx + w1 / 2, top), p(cx + w0 / 2, FAR_FOOT)]
    ops.append(op('form', points=stack, lo=0.1, hi=0.4, along=[p(cx, top), p(cx, FAR_FOOT)], **light))
    ops.append(op('courses', points=stack, course=13, block=32, weight=0.18))
    ops.append(op('form', points=box(*p(cx - w1 / 2 - 8, top + 30), *p(cx + w1 / 2 + 8, top + 46)), lo=0.12, hi=0.4, **light))
    for _ in range(4):
        ops.append(op('dot', at=r1([rnd.uniform(30, W - 30), rnd.uniform(500, H - 40)]), r=1.0))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Supersample': 2, 'Ops': ops}

def dark(seed, west=True):
    """The inside of an end wall closing the view while he is in the halls: dark masonry, a pilaster's edge toward the room."""
    rnd = np.random.default_rng(seed)
    W, H = DARK
    ops = [op('fill', points=boxd(-2, -2, W + 2, H + 2)), op('hatch', region=boxd(-4, -4, W + 4, H + 4), lo=0.75, hi=1.0, passes=4, spacing=2.2),
           op('scribble', region=boxd(-4, -4, W + 4, H + 4), density=0.7)]
    pilaster = box(W - 22, 0, W, H) if west else box(0, 0, 22, H)
    ops.append(op('courses', points=pilaster, course=8, block=22, weight=0.35))
    for _ in range(6):
        ops.append(op('dot', at=r1([rnd.uniform(20, W - 20), rnd.uniform(20, H - 20)]), r=1.4))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'negro', 'Ops': ops}


def window_light(seed, west=True):
    """The daylight in the wall's opening as he sees it from inside, a card stacked on the dark."""
    W, H = DARK
    if west:
        x0, x1 = W - (WALL_T / DARK_SCALE), W + 2
        y0, y1 = (WIN_TOP - DARK_W_AT[1]) / DARK_SCALE, (SILL - DARK_W_AT[1]) / DARK_SCALE
    else:
        x0, x1 = -2, WALL_T / DARK_SCALE
        y0, y1 = (EXIT_TOP - DARK_E_AT[1]) / DARK_SCALE, (EAST_LOFT_Y - DARK_E_AT[1]) / DARK_SCALE
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': [op('fill', points=boxd(x0, y0, x1, y1)),
                                                                     op('hatch', region=boxd(x0, y0, x1, y1), lo=0.02, hi=0.12, spacing=3)]}


def slab(seed, h):
    """A length of the end wall's thickness, the solid he cannot pass: brick laid in lime, dark."""
    W = WALL_T
    return {'Size': [W, h], 'Seed': seed, 'Paper': 'brown', 'Ops': [op('form', points=box(0, 0, W, h), sharp=True, lo=0.5, hi=0.95),
                                                                    op('courses', points=box(0, 0, W, h), course=9, block=20, weight=0.6)]}


def floor(seed, w):
    """A loft's floor of boards on joists, his footing: its top the first row, plank ends and the joists' shadow under."""
    H = 28
    ops = [op('form', points=box(0, 0, w, H - 4), sharp=True, fine=True, lo=0.1, hi=0.5)]
    for x in range(30, w, 58):
        ops.append(op('outline', points=[[x, 2], [x + 1, H - 6]], width=0.9))
    ops.append(op('rivets', path=[[10, 8], [w - 10, 8]], spacing=58, r=1.3))
    ops.append(op('scribble', region=boxd(0, H - 6, w, H), density=0.8))
    return {'Size': [w, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def sack_rim(rnd, cx, cy, w, h):
    """A full sack lying on its side: a pillow sagging onto what it lies on, its four corners pulled into ears."""
    hw, hh = w / 2, h / 2
    e = min(w, h) * 0.16
    pts = [[cx - hw - e * 0.7, cy - hh - e * 0.2], [cx - hw + e * 0.9, cy - hh + e * 0.5]]
    pts += [[cx - hw + w * t, cy - hh - h * 0.1 * np.sin(np.pi * t) + rnd.uniform(-1.5, 1.5)] for t in (0.25, 0.5, 0.75)]
    pts += [[cx + hw - e * 0.9, cy - hh + e * 0.5], [cx + hw + e * 0.7, cy - hh - e * 0.1], [cx + hw - e * 0.2, cy - hh + e * 1.3]]
    pts += [[cx + hw + h * 0.1, cy + rnd.uniform(-2, 2)], [cx + hw - e * 0.2, cy + hh - e * 1.0], [cx + hw + e * 0.5, cy + hh + e * 0.1]]
    pts += [[cx + hw - e * 0.9, cy + hh - e * 0.1]] + [[cx - hw + w * t, cy + hh + h * 0.04 * np.sin(np.pi * t)] for t in (0.7, 0.3)]
    pts += [[cx - hw + e * 0.9, cy + hh - e * 0.1], [cx - hw - e * 0.5, cy + hh + e * 0.1], [cx - hw + e * 0.2, cy + hh - e * 1.0],
            [cx - hw - h * 0.1, cy + rnd.uniform(-2, 2)], [cx - hw + e * 0.2, cy - hh + e * 1.3]]
    return [r1(p) for p in pts]


def sack(rnd, cx, cy, w, h, tie=False, patch=False, band=True):
    """A jute sack of sugar (the 1890s' stamped bag): lengthwise strokes shaded round, the weave crossing them, folds drawn into its
    ears, a stencilled band round it, and the seam across one end sewn in stitches that have grown into a little riveted track."""
    rim = sack_rim(rnd, cx, cy, w, h)
    hw, hh = w / 2, h / 2
    ops = [op('form', points=rim, lo=0.06, hi=0.88, rim=0.45, width=1.7, along=[r1([cx - hw, cy - 2]), r1([cx + hw, cy + 2])]),
           op('hatch', region=rim, angle=-28, spacing=3.6, passes=1, lo=0.02, hi=0.3, length=[6, 14])]
    #--- The stencilled band, two lines round the bag a third along it, its tone darker than the jute.
    bx = cx - hw * 0.35 + rnd.uniform(-4, 4)
    if band:
        strip = [r1([bx - 7, cy - hh - h * 0.06]), r1([bx + 7, cy - hh - h * 0.06]), r1([bx + 9, cy + hh + 1]), r1([bx - 5, cy + hh + 1])]
        ops.append(op('hatch', region=strip, angle=80, spacing=2.2, passes=2, lo=0.3, hi=0.7))
    #--- Folds into the ears: short creases fanning in from each corner, dark where they turn under.
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        ex, ey = cx + sx * (hw + 2), cy + sy * (hh - 2)
        for k in range(3):
            a = np.radians(rnd.uniform(-22, 22) + (180 if sx > 0 else 0) + sy * (-14 if sx > 0 else 14))
            ln = rnd.uniform(0.2, 0.42) * h
            mid = [ex + np.cos(a) * ln * 0.5, ey + np.sin(a) * ln * 0.5 + rnd.uniform(-2, 2)]
            ops.append(op('outline', points=[r1([ex, ey]), r1(mid), r1([ex + np.cos(a) * ln, ey + np.sin(a) * ln])], width=0.8, weight=0.8))
    #--- One long sag fold across its belly, a cast of shade under it.
    fy = cy + hh * 0.25
    ops.append(op('shadow', points=[r1([cx - hw * 0.5, fy]), r1([cx + hw * 0.55, fy - 3]), r1([cx + hw * 0.5, fy + 8]), r1([cx - hw * 0.45, fy + 9])],
                  edge=[r1([cx - hw * 0.5, fy]), r1([cx + hw * 0.55, fy - 3])], reach=8, hi=0.55, sharp=False))
    ops.append(op('outline', points=[r1([cx - hw * 0.5, fy]), r1([cx, fy + 2]), r1([cx + hw * 0.55, fy - 3])], width=0.9))
    #--- The seam sewn across the east end: its stitches a small track, rivets for the knots.
    sx = cx + hw * 0.72
    ops.append(op('track', path=[r1([sx - 2, cy - hh + 2]), r1([sx + 2, cy]), r1([sx - 1, cy + hh - 3])], width=6, rung=4))
    if tie:
        #--- The neck gathered and bound: a short ribbed collar round it, the cord's ends frayed.
        nx, ny = cx - hw - 4, cy - hh + 4
        ops.append(op('tube', spine=[r1([nx + 8, ny + 6]), r1([nx - 4, ny - 4])], width=9, style='groove', ribs=0.35, bands=[0.5], hi=0.8))
    if patch:
        #--- A tear sewn over with a square of sacking, its edge stitched in dots.
        px, py = cx + rnd.uniform(-0.1, 0.15) * w, cy - hh * 0.1
        sq = [r1([px - 11, py - 8]), r1([px + 12, py - 9]), r1([px + 11, py + 9]), r1([px - 12, py + 8])]
        ops.append(op('form', points=sq, sharp=True, lo=0.04, hi=0.3, angle=30, width=1.1))
        ops.append(op('rivets', path=sq + [sq[0]], spacing=5, r=0.9))
    return ops


def sacks(seed):
    """Sacks of sugar stacked on the loft and in the store: three lying and one on them, one slumped at the end, sugar spilt at its
    corner; each upper one casts its shade on the ones it lies on."""
    rnd = np.random.default_rng(seed)
    W, H = 210, 110
    ops = [op('scribble', region=[[8, H - 12], [W - 6, H - 12], [W - 2, H], [4, H]], density=0.9)]
    for cx, cy, w, h, kw in ((50, 80, 82, 50, {}), (130, 82, 84, 48, {'patch': True}), (184, 88, 46, 38, {'tie': True})):
        ops += sack(rnd, cx, cy, w, h, **kw)
    #--- The top sack's shade on the two under it, then the sack itself.
    ops.append(op('shadow', points=[[52, 52], [134, 52], [134, 72], [52, 72]], edge=[[54, 56], [88, 60], [132, 56]], reach=14, hi=0.85, sharp=False))
    ops += sack(rnd, 90, 36, 80, 46, tie=True)
    #--- Sugar run out of the slumped one's ear: a little heap of paper, its grains dotted.
    heap = [[150, H - 4], [158, H - 12], [166, H - 14], [174, H - 8], [178, H - 4]]
    ops.append(op('form', points=heap, lo=0.0, hi=0.12, passes=1, width=1.0))
    for _ in range(14):
        ops.append(op('dot', at=r1([rnd.uniform(148, 182), rnd.uniform(H - 13, H - 3)]), r=0.7))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def backing(pts):
    """The dark between sacks in a pile, laid first, so a joint reads as shadow and never as a hole."""
    return [op('fill', points=pts), op('hatch', region=pts, lo=0.7, hi=1.0, passes=3, spacing=2.4), op('scribble', region=pts, density=0.6)]


def heap(seed):
    """A big pile of sugar sacks bonded like brick, four, three, two and one, each course over the joints of the one under it, the
    upper ones settled a little east; plump and uneven, so it reads as sacks and not as masonry."""
    rnd = np.random.default_rng(seed)
    W, H = 410, 210
    w, h, pitch, step = 94, 54, 84, 42
    base = H - 32
    ops = [op('scribble', region=[[6, H - 12], [W - 6, H - 12], [W - 2, H], [2, H]], density=0.9)]
    courses = []
    for k, n in enumerate((4, 3, 2, 1)):
        x0 = W / 2 - pitch * (n - 1) / 2 + (0, 8, 14, 26)[k]
        courses.append((base - step * k, [x0 + pitch * i + rnd.uniform(-6, 6) for i in range(n)]))
    #--- The dark between them, course by course, kept inside the sacks' outline.
    for cy, xs in courses:
        ops += backing(boxd(xs[0] - w / 2 + 12, cy - h / 2 + 8, xs[-1] + w / 2 - 12, cy + h / 2 - 4))
    for k, (cy, xs) in enumerate(courses):
        if k:
            #--- The course's shade on the one under it.
            y = cy + h / 2 - 8
            ops.append(op('shadow', points=boxd(xs[0] - w / 2 + 6, y, xs[-1] + w / 2 - 6, y + 14), edge=[[xs[0] - w / 2 + 6, y + 1], [xs[-1] + w / 2 - 6, y + 1]],
                          reach=10, hi=0.5, sharp=False))
        for i, x in enumerate(xs):
            ops += sack(rnd, x, cy + rnd.uniform(-3, 3), w + rnd.uniform(-8, 6), h + rnd.uniform(-5, 3), tie=(k, i) in ((3, 0), (0, 0), (1, 2)),
                        patch=(k, i) in ((0, 2), (2, 1)), band=(k, i) in ((0, 1), (1, 0), (2, 1), (3, 0)))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def turn(ops, cx, cy):
    """Ops stood on end about (cx, cy): what ran east now runs up."""
    def p(q):
        return r1([cx + (q[1] - cy), cy - (q[0] - cx)])
    out = []
    for o in ops:
        o = dict(o)
        for k in ('Points', 'Region', 'Along', 'Path', 'Spine', 'Edge'):
            if k in o:
                o[k] = [p(q) for q in o[k]]
        if 'At' in o:
            o['At'] = p(o['At'])
        if 'Angle' in o:
            o['Angle'] = o['Angle'] + 90
        out.append(o)
    return out


def sack_end(rnd, cx, cy, w, h, mark=False):
    """A sack laid crosswise, its sewn end out: a cushion, the seam stitched across its top pulled into two ears, creases running down
    from the seam, the face shaded round; mark stencils the estate's letter on it."""
    hw, hh = w / 2, h / 2
    e = min(w, h) * 0.14
    rim = [[cx - hw - e * 0.6, cy - hh - e * 0.5], [cx - hw + w * 0.3, cy - hh + rnd.uniform(0, 2)], [cx, cy - hh - 1.5],
           [cx + hw - w * 0.3, cy - hh + rnd.uniform(0, 2)], [cx + hw + e * 0.6, cy - hh - e * 0.4], [cx + hw - e * 0.2, cy - hh + e * 1.4],
           [cx + hw + e * 0.5, cy + rnd.uniform(-2, 2)], [cx + hw + e * 0.2, cy + hh - e * 0.6], [cx + hw - e * 0.4, cy + hh + e * 0.3],
           [cx, cy + hh + e * 0.3], [cx - hw + e * 0.4, cy + hh + e * 0.3], [cx - hw - e * 0.2, cy + hh - e * 0.6],
           [cx - hw - e * 0.5, cy + rnd.uniform(-2, 2)], [cx - hw + e * 0.2, cy - hh + e * 1.4]]
    rim = [r1(p) for p in rim]
    ops = [op('form', points=rim, lo=0.06, hi=0.8, rim=0.45, width=1.7, along=[r1([cx + rnd.uniform(-3, 3), cy - hh]), r1([cx, cy + hh])]),
           op('hatch', region=rim, angle=-30, spacing=3.6, passes=1, lo=0.02, hi=0.26, length=[5, 11])]
    #--- The seam across the top, ear to ear: its stitches a little track.
    sy = cy - hh + e * 1.1
    ops.append(op('track', path=[r1([cx - hw + e, sy]), r1([cx, sy + 2]), r1([cx + hw - e, sy])], width=5, rung=4))
    #--- Creases running down from the seam, and the belly sagging under them.
    for t in (-0.3, 0.05, 0.32):
        x = cx + t * w + rnd.uniform(-3, 3)
        ops.append(op('outline', points=[r1([x, sy + 4]), r1([x + rnd.uniform(-4, 4), cy + rnd.uniform(0, 6)]), r1([x + rnd.uniform(-6, 6), cy + hh * 0.7])],
                      width=0.8, weight=0.8))
    ops.append(op('outline', points=[r1([cx - hw * 0.6, cy + hh * 0.55]), r1([cx, cy + hh * 0.68]), r1([cx + hw * 0.6, cy + hh * 0.5])], width=0.9, weight=0.7))
    if mark:
        #--- The estate's mark stencilled on, a short band darker than the jute.
        ops.append(op('hatch', region=[r1([cx - 12, cy + 1]), r1([cx + 11, cy]), r1([cx + 12, cy + 8]), r1([cx - 11, cy + 9])], angle=10, spacing=2.2,
                      passes=2, lo=0.3, hi=0.7))
    return ops


def bank(seed):
    """A bank of sugar sacks laid crosswise, their sewn ends out, three courses square-faced; two sacks lying lengthwise on its top over
    the west end, one stood on end against the east."""
    rnd = np.random.default_rng(seed)
    W, H = 420, 210
    w, h, cols, rows = 60, 48, 6, 3
    x0, base = 42, H - 30
    pitch, step = 57, 43
    right = x0 + pitch * (cols - 1)
    ops = [op('scribble', region=[[6, H - 12], [W - 6, H - 12], [W - 2, H], [2, H]], density=0.9)]
    ops += backing(boxd(x0 - w / 2 + 8, base - step * (rows - 1) - h / 2 + 6, right + w / 2 - 8, base + h / 2 - 4))
    for k in range(rows):
        cy = base - step * k
        for i in range(cols):
            ops += sack_end(rnd, x0 + pitch * i + rnd.uniform(-3, 3), cy + rnd.uniform(-2, 2), w + rnd.uniform(-4, 3), h + rnd.uniform(-3, 2),
                            mark=(k, i) in ((0, 1), (1, 4), (2, 2)))
        #--- The course above shades this one's top.
        y = cy - h / 2 + 4
        if k < rows - 1:
            ops.append(op('shadow', points=boxd(x0 - w / 2 + 4, y, right + w / 2 - 4, y + 12), edge=[[x0 - w / 2 + 4, y + 1], [right + w / 2 - 4, y + 1]],
                          reach=8, hi=0.45, sharp=False))
    #--- The two lying on top over the west end, their shade on the ends under them.
    top = base - step * (rows - 1) - h / 2
    ops.append(op('shadow', points=boxd(x0 - 24, top + 2, x0 + 176, top + 16), edge=[[x0 - 24, top + 3], [x0 + 176, top + 3]], reach=10, hi=0.55, sharp=False))
    ops += sack(rnd, x0 + 26, top - 20, 92, 48, tie=True)
    ops += sack(rnd, x0 + 112, top - 22, 90, 50, patch=True, band=False)
    #--- One stood on end against the east face, its seam up, leaning on the bank.
    ex, ey = right + w / 2 + 24, base - 26
    ops.append(op('shadow', points=boxd(ex - 34, ey - 52, ex - 20, ey + 46), edge=[[ex - 26, ey - 50], [ex - 26, ey + 46]], reach=10, hi=0.6, sharp=False))
    ops += turn(sack(rnd, ex, ey, 104, 50, band=False), ex, ey)
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The flywheel: its picture and middle, which the level spins it about.
WHEEL = 400


def flywheel(seed):
    """The engine's flywheel: a heavy rim, six spokes, the hub on the shaft; the rim ribbed like a hose, a socket at the hub."""
    W = WHEEL
    cx = cy = W / 2
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda r: [r1([cx + np.cos(t) * r, cy + np.sin(t) * r]) for t in a]
    ops = [op('form', points=ring(W / 2 - 4), lo=0.3, hi=0.9), op('fill', points=ring(W / 2 - 34), clear=True)]
    for k in range(6):
        t = k * np.pi / 3 + 0.2
        ops.append(op('tube', spine=[r1([cx + np.cos(t) * 30, cy + np.sin(t) * 30]), r1([cx + np.cos(t) * (W / 2 - 30), cy + np.sin(t) * (W / 2 - 30)])],
                      width=[22, 14], style='groove', ribs=0.4, hi=0.8))
    ops.append(op('ball', at=[cx, cy], r=34))
    ops.append(op('port', at=[cx, cy], r=18, ribbed=True))
    ops.append(op('rivets', path=ring(W / 2 - 18) + [ring(W / 2 - 18)[0]], spacing=24, r=1.6))
    return {'Size': [W, W], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def engine(seed):
    """The horizontal steam engine on its masonry bed: the cylinder lagged in staves, the piston rod, the crosshead in its guides,
    the connecting rod to the crank at the flywheel's shaft, the ball governor over the steam chest."""
    W, H = 700, 330
    g = H - 6
    #--- The masonry bed and the iron bedplate along its top, riveted, casting its shade down the brick.
    ops = [op('form', points=box(10, g - 70, W - 10, g), sharp=True, lo=0.12, hi=0.6),
           op('courses', points=box(10, g - 70, W - 10, g), course=14, block=40, weight=0.45),
           op('shadow', points=box(10, g - 62, W - 10, g - 40), edge=[[10, g - 62], [W - 10, g - 62]], reach=14, hi=0.8),
           op('form', points=box(14, g - 76, W - 14, g - 62), sharp=True, lo=0.3, hi=0.85, angle=0),
           op('rivets', path=[[20, g - 69], [W - 20, g - 69]], spacing=24, r=1.6)]
    #--- The steam up out of the bed from the boilers by a ribbed hose, round into the chest, collared where it meets it.
    ops.append(op('tube', spine=[[262, g - 74], [266, g - 200], [244, g - 240], [168, g - 238]], width=[18, 14], style='groove', ribs=0.3, bands=[0.12, 0.85], hi=0.8))
    #--- The cylinder lying on its feet, lagged in staves, shaded round with the light on its top; its end covers bolted round.
    cyl = box(30, g - 200, 220, g - 76)
    ops.append(op('form', points=cyl, sharp=True, lo=0.06, hi=0.85, rim=0.4, along=[[30, g - 138], [220, g - 138]], fine=True))
    ops.append(op('courses', points=box(44, g - 198, 206, g - 78), angle=90, joints=False, course=12, weight=0.45))
    for y in (g - 170, g - 110):
        ops.append(op('tube', spine=[[44, y], [206, y]], width=6, style='groove', ribs=0.4, hi=0.6))
    for x in (38, 212):
        ops.append(op('tube', spine=[[x, g - 206], [x, g - 70]], width=16, style='groove', ribs=0.35, hi=0.75))
        ops.append(op('rivets', path=[[x, g - 196], [x, g - 82]], spacing=12, r=1.4))
    ops.append(op('port', at=[38, g - 138], r=9, ribbed=True))
    #--- The steam chest on its back, the valve rod out of it, the governor whirling over it.
    ops.append(op('form', points=box(90, g - 252, 170, g - 200), sharp=True, lo=0.25, hi=0.85, fine=True))
    ops.append(op('rivets', path=[[96, g - 244], [164, g - 244]], spacing=10, r=1.3))
    ops.append(op('tube', spine=[[170, g - 226], [250, g - 226]], width=5, ribs=0, cap2='ball'))
    ops.append(op('tube', spine=[[130, g - 252], [130, g - 302]], width=7, style='groove', ribs=0.6, hi=0.7))
    for s in (-1, 1):
        ops.append(op('tube', spine=[[130, g - 298], [130 + s * 30, g - 270]], width=4, ribs=0))
        ops.append(op('tube', spine=[[130, g - 276], [130 + s * 22, g - 268]], width=3, ribs=0))
        ops.append(op('ball', at=[130 + s * 34, g - 266], r=11))
    #--- The piston rod, the crosshead sliding in its guides, the connecting rod to the crank.
    ops.append(op('tube', spine=[[220, g - 138], [420, g - 138]], width=12, style='groove', ribs=0.3, hi=0.9))
    for y in (g - 166, g - 108):
        ops.append(op('form', points=box(380, y - 5, 510, y + 5), sharp=True, lo=0.3, hi=0.85, angle=0))
        ops.append(op('rivets', path=[[386, y], [504, y]], spacing=18, r=1.3))
    for x in (390, 500):
        ops.append(op('tube', spine=[[x, g - 104], [x, g - 74]], width=10, style='groove', ribs=0.4, hi=0.7))
    ops.append(op('form', points=box(420, g - 160, 470, g - 114), sharp=True, lo=0.2, hi=0.8))
    ops.append(op('port', at=[445, g - 137], r=8, ribbed=True))
    ops.append(op('tube', spine=[[470, g - 137], [W - 70, g - 200]], width=[20, 14], style='groove', ribs=0.3, bands=[0.15, 0.85], hi=0.8, cap='ball', cap2='ball'))
    #--- The crank's bearing pedestal under the flywheel's shaft.
    ops.append(op('form', points=[[W - 120, g - 76], [W - 106, g - 176], [W - 34, g - 176], [W - 20, g - 76]], sharp=True, lo=0.25, hi=0.85, fine=True))
    ops.append(op('rivets', path=[[W - 110, g - 90], [W - 30, g - 90]], spacing=14, r=1.5))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def trapiche(seed):
    """The mill: three iron rollers in their heavy cheeks, the crown wheels over them, the cane carrier climbing to their mouth on its
    chain of slats, guarapo running off below into the trough."""
    W, H = 620, 470
    g = H - 6
    rnd = np.random.default_rng(seed)
    #--- The cane carrier climbing to the mouth: its chain of slats, cut cane lying across them.
    ops = [op('track', path=[[10, g - 20], [200, g - 160], [330, g - 300]], width=34, rung=10)]
    for k in range(7):
        u = rnd.uniform(0.1, 0.9)
        x, y = 10 + 320 * u, g - 20 - 280 * u
        ops.append(op('tube', spine=[r1([x - 14, y - 12]), r1([x + 16, y - 20])], width=5, style='groove', ribs=0.9, bands=[0.5], hi=0.7))
    #--- The housing between the cheeks, dark, so the rollers stand off it.
    ops.append(op('form', points=[[300, g], [320, g - 380], [560, g - 380], [590, g]], sharp=True, lo=0.4, hi=0.92, fine=True))
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    for cx, cy, r in ((400, g - 250, 54), (500, g - 250, 54), (450, g - 334, 54)):
        #--- The crown wheel on the roller's end: teeth round its rim, the disc shaded round, a ribbed eye at the hub on its bearing.
        ops.append(op('outline', points=[r1([cx + np.cos(t) * (r + (5 if k % 2 else 0)), cy + np.sin(t) * (r + (5 if k % 2 else 0))]) for k, t in enumerate(a)],
                      closed=True, width=1.4, curve=False))
        ops.append(op('form', points=[r1([cx + np.cos(t) * r, cy + np.sin(t) * r]) for t in a[::2]], lo=0.08, hi=0.85, rim=0.45))
        ops.append(op('outline', points=[r1([cx + np.cos(t) * r * 0.72, cy + np.sin(t) * r * 0.72]) for t in a[::2]], closed=True, width=1.0, weight=0.8))
        for t in np.linspace(0.3, 0.3 + 2 * np.pi, 6, endpoint=False):
            ops.append(op('tube', spine=[r1([cx + np.cos(t) * 18, cy + np.sin(t) * 18]), r1([cx + np.cos(t) * r * 0.7, cy + np.sin(t) * r * 0.7])], width=[9, 6],
                          style='groove', ribs=0.5, hi=0.75))
        ops.append(op('port', at=[cx, cy], r=15, ribbed=True))
    #--- Where the rollers meet, the nip dark; the cheeks either side, cast iron posts ribbed and collared, bolted down their faces.
    ops.append(op('scribble', region=[[440, g - 300], [460, g - 300], [462, g - 262], [438, g - 262]], density=1.0))
    for cx in (360, 540):
        ops.append(op('tube', spine=[[cx, g + 2], [cx, g - 420]], width=36, style='groove', ribs=0.28, bands=[0.08, 0.55, 0.92], hi=0.8))
        ops.append(op('form', points=box(cx - 24, g - 432, cx + 24, g - 414), sharp=True, lo=0.35, hi=0.9))
        ops.append(op('rivets', path=[[cx - 12, g - 400], [cx - 12, g - 20]], spacing=30, r=1.7))
    #--- The cap across the cheeks' heads, its wedges and its screw.
    ops.append(op('form', points=box(330, g - 440, 572, g - 420), sharp=True, lo=0.3, hi=0.85, angle=0))
    ops.append(op('rivets', path=[[340, g - 430], [562, g - 430]], spacing=22, r=1.6))
    ops.append(op('tube', spine=[[450, g - 418], [450, g - 392]], width=12, style='groove', ribs=0.4, hi=0.7, cap2='ball'))
    #--- The trough the guarapo runs into: riveted iron, the juice dark in it, a spout off its end.
    ops.append(op('form', points=[[300, g - 120], [600, g - 120], [590, g - 70], [310, g - 70]], sharp=True, lo=0.2, hi=0.7, angle=0))
    ops.append(op('rivets', path=[[316, g - 84], [584, g - 84]], spacing=16, r=1.4))
    ops.append(op('form', points=[[306, g - 120], [594, g - 120], [590, g - 108], [310, g - 108]], sharp=True, lo=0.7, hi=1.0, rim=0.0))
    ops.append(op('tube', spine=[[596, g - 96], [612, g - 88], [616, g - 66]], width=[10, 8], style='groove', ribs=0.4, hi=0.75, cap2='socket'))
    ops.append(foot(W, H, 280))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The cane wagon: its picture; pushable, so its whole box is solid and its top is where he stands.
WAGON = (240, 128)


#--- The pushed wagon's wheels are their own picture, turned by the game about these hubs (picture pixels).
WAGON_HUBS, WHEEL_R = ((46, 108), (WAGON[0] - 46, 108)), 19


def wheel_ops(rnd, x, y, r=WHEEL_R):
    """A flanged iron wheel: flange, tread, six spokes with the dark between them, a ribbed eye at the hub."""
    k = r / 19
    ring = lambda q: [r1([x + np.cos(t) * q * k, y + np.sin(t) * q * k]) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
    ops = [op('form', points=ring(19), lo=0.45, hi=0.95, rim=0.2, width=1.6), op('form', points=ring(14), lo=0.05, hi=0.55, rim=0.4, width=1.1)]
    for t in np.linspace(0.4, 0.4 + 2 * np.pi, 6, endpoint=False):
        ops.append(op('tube', spine=[r1([x + np.cos(t) * 5 * k, y + np.sin(t) * 5 * k]), r1([x + np.cos(t) * 13 * k, y + np.sin(t) * 13 * k])], width=3.2 * k, ribs=0))
    ops.append(op('port', at=[x, y], r=6 * k, ribbed=True))
    return ops


def wagon_wheel(seed):
    """One wheel of the wagon, alone and square on its hub: spokes wide apart and a counterweight riveted between two, so it is seen to turn."""
    rnd = np.random.default_rng(seed)
    n = 2 * WHEEL_R + 14
    c = n / 2
    ring = lambda q, a0=0.0, a1=2 * np.pi, m=30: [r1([c + np.cos(t) * q, c + np.sin(t) * q]) for t in np.linspace(a0, a1, m, endpoint=False)]
    ops = [op('form', points=ring(WHEEL_R + 1), lo=0.45, hi=0.95, rim=0.2, width=1.6), op('form', points=ring(15), lo=0.0, hi=0.12, rim=0.1, width=1.1)]
    ops.append(op('scribble', region=ring(12.5), density=0.95))
    ops.append(op('form', points=[[c, c]] + ring(13.5, 0.55, 1.75, 8), sharp=True, lo=0.1, hi=0.5, width=1.0))
    for t in np.linspace(0.1, 0.1 + 2 * np.pi, 5, endpoint=False):
        ops.append(op('tube', spine=[r1([c + np.cos(t) * 4, c + np.sin(t) * 4]), r1([c + np.cos(t) * 14.5, c + np.sin(t) * 14.5])], width=4.4, ribs=0))
    ops.append(op('port', at=[c, c], r=6, ribbed=True))
    return {'Size': [n, n], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def wagon(seed, load=True, wheels=True):
    """A cane wagon of the mill's narrow-gauge line: a plank box on an iron frame, four flanged wheels, loaded with cut cane."""
    rnd = np.random.default_rng(seed)
    W, H = WAGON
    ops = []
    if load:
        for k in range(26):
            y = rnd.uniform(4, 30)
            x0 = rnd.uniform(4, 40)
            ops.append(op('tube', spine=[r1([x0, y + rnd.uniform(-3, 3)]), r1([W - rnd.uniform(4, 40), y + rnd.uniform(-3, 3)])], width=rnd.uniform(5, 8),
                          style='groove', ribs=0.9, bands=[float(rnd.uniform(0.2, 0.4)), float(rnd.uniform(0.6, 0.8))], hi=0.7))
    #--- The box: planks lengthwise shaded darker toward the foot, the load's shade along its top, stakes ribbed and collared, iron straps at its corners.
    ops.append(op('form', points=box(8, 30, W - 8, 92), sharp=True, lo=0.1, hi=0.6, angle=90, fine=True))
    ops.append(op('courses', points=box(8, 30, W - 8, 92), angle=0, joints=False, course=15, weight=0.55))
    if load:
        ops.append(op('shadow', points=box(8, 30, W - 8, 44), edge=[[8, 31], [W - 8, 31]], reach=10, hi=0.8))
    for k in range(8):
        x, y = rnd.uniform(24, W - 24), 30 + 15 * rnd.integers(0, 4) + rnd.uniform(3, 11)
        ops.append(op('outline', points=[r1([x, y]), r1([x + rnd.uniform(10, 26), y + rnd.uniform(-1, 1)])], width=0.6, weight=0.5))
    for x in (12, W / 2, W - 12):
        ops.append(op('tube', spine=[[x, 26], [x, 94]], width=9, style='groove', ribs=0.45, bands=[0.15], hi=0.6))
    for x0, x1 in ((8, 34), (W - 34, W - 8)):
        for y in (34, 84):
            ops.append(op('form', points=box(x0, y - 4, x1, y + 4), sharp=True, lo=0.3, hi=0.8, angle=0, width=1.1))
            ops.append(op('rivets', path=[[x0 + 4, y], [x1 - 4, y]], spacing=7, r=1.1))
    #--- Under the frame dark; the wheels: flange, rim, six spokes, a ribbed eye at the hub, its axle box riveted over it.
    if wheels:
        ops.append(op('scribble', region=boxd(20, 100, W - 20, 122), density=0.9))
    else:
        #--- The game's wheels go over this: the sole bar under the frame, a brake rod between the axles, the axles' horn plates.
        ops.append(op('form', points=box(24, 98, W - 24, 107), sharp=True, lo=0.55, hi=1.0, angle=0))
        ops.append(op('tube', spine=[[46, 112], [W - 46, 112]], width=4, style='groove', ribs=0.3, hi=0.9))
        for x, _ in WAGON_HUBS:
            ops.append(op('form', points=[[x - 16, 99], [x + 16, 99], [x + 9, 116], [x - 9, 116]], sharp=True, lo=0.5, hi=1.0, width=1.1))
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    for x in (46, W - 46) if wheels else ():
        ops.append(op('form', points=[r1([x + np.cos(t) * 19, 108 + np.sin(t) * 19]) for t in a], lo=0.45, hi=0.95, rim=0.2, width=1.6))
        ops.append(op('form', points=[r1([x + np.cos(t) * 14, 108 + np.sin(t) * 14]) for t in a], lo=0.05, hi=0.55, rim=0.4, width=1.1))
        for t in np.linspace(0.4, 0.4 + 2 * np.pi, 6, endpoint=False):
            ops.append(op('tube', spine=[r1([x + np.cos(t) * 5, 108 + np.sin(t) * 5]), r1([x + np.cos(t) * 13, 108 + np.sin(t) * 13])], width=3.2, ribs=0))
        ops.append(op('port', at=[x, 108], r=6, ribbed=True))
        ops.append(op('form', points=box(x - 13, 96, x + 13, 104), sharp=True, lo=0.35, hi=0.9, width=1.1))
    #--- The frame: channel iron, riveted, the buffers out of each end on short ribbed stems.
    ops.append(op('form', points=box(2, 90, W - 2, 100), sharp=True, lo=0.4, hi=0.9, angle=0))
    ops.append(op('rivets', path=[[10, 95], [W - 10, 95]], spacing=12, r=1.3))
    for x0, x1 in ((16, 5), (W - 16, W - 5)):
        ops.append(op('tube', spine=[[x0, 104], [x1, 104]], width=6, style='groove', ribs=0.5, hi=0.7, cap2='ball'))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def rails(seed, w=400):
    """The mill's narrow-gauge rails along the ground, on sleepers, seen a little from above."""
    H = 22
    return {'Size': [w, H], 'Seed': seed, 'Paper': 'brown', 'Ops': [op('track', path=[[-10, 11], [w + 10, 11]], width=18, rung=14)]}


#--- The gallery's floor, one length of it, and its railing behind him.
CATWALK = (360, 24)


def catwalk(seed):
    W, H = CATWALK
    ops = [op('form', points=box(0, 0, W, H - 6), sharp=True, fine=True, lo=0.15, hi=0.55)]
    for x in range(24, W, 40):
        ops.append(op('outline', points=[[x, 2], [x, H - 8]], width=0.8))
    ops.append(op('tube', spine=[[0, H - 4], [W, H - 4]], width=8, style='groove', ribs=0.3, hi=0.8))
    ops.append(op('rivets', path=[[6, H - 4], [W - 6, H - 4]], spacing=20, r=1.3))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


def railing(seed):
    """The gallery's railing, behind him: iron stanchions, two rails, and hangers down from the trusses."""
    W, H = CATWALK[0], 300
    ops = []
    for x in (6, W / 2, W - 6):
        ops.append(op('tube', spine=[[x, 0], [x, H - 82]], width=4, ribs=0))
        ops.append(op('tube', spine=[[x, H - 82], [x, H]], width=7, style='groove', ribs=0.6, hi=0.7))
    for y in (H - 76, H - 40):
        ops.append(op('tube', spine=[[-4, y], [W + 4, y]], width=6, style='groove', ribs=0.4, hi=0.8))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The buffer at the end of the rails: low, so it stops the wagon and lifts him nowhere.
TOPE = (64, 46)


def tope(seed):
    W, H = TOPE
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': [
        op('form', points=box(4, 6, W - 4, H - 2), sharp=True, lo=0.2, hi=0.75, angle=90),
        op('courses', points=box(4, 6, W - 4, H - 2), angle=90, joints=False, course=12, weight=0.5),
        op('tube', spine=[[0, 18], [W, 18]], width=9, style='groove', ribs=0.4, hi=0.7, cap='ball', cap2='ball'),
        op('rivets', path=[[10, 30], [W - 10, 30]], spacing=14, r=1.5)]}


#--- The kettle battery standing on the boiling house floor: one bay of it, behind his line.
TACHOS = (400, 300)


def tachos(seed):
    """One bay of the tren jamaiquino: the masonry bench on the floor with two copper kettles set in its top, steam off them, the
    fire mouths low in its face glowing."""
    rnd = np.random.default_rng(seed)
    W, H = TACHOS
    rim = 110
    ops = [op('form', points=box(-6, rim, W + 6, H), sharp=True, lo=0.2, hi=0.75),
           op('courses', points=box(-6, rim, W + 6, H), course=13, block=36, weight=0.5)]
    for cx in (W * 0.27, W * 0.73):
        a = np.linspace(np.pi, 2 * np.pi, 20)
        bowl = [r1([cx + np.cos(t) * 82, rim + 2 - np.sin(t) * 46]) for t in a]
        ops.append(op('form', points=[[cx - 92, rim - 4], [cx + 92, rim - 4]] + bowl[::-1][1:-1], lo=0.15, hi=0.6, along=[[cx - 80, rim + 20], [cx + 80, rim + 20]]))
        ops.append(op('tube', spine=[[cx - 94, rim - 2], [cx + 94, rim - 2]], width=10, style='groove', ribs=0.3, hi=0.9))
        #--- The fire mouth under each kettle: an arch in the bench's face, the fire's paper the level glows at.
        ops.append(op('opening', at=[cx - 34, H - 96], size=[68, 84], arch='round', depth=10))
        ops.append(op('fill', points=box(cx - 22, H - 62, cx + 22, H - 16)))
    for k in range(5):
        x = rnd.uniform(40, W - 40)
        ops.append(op('outline', points=[r1([x, rim - 10]), r1([x + rnd.uniform(-14, 14), rim - 50]), r1([x + rnd.uniform(-20, 20), rim - 84])], width=0.6, weight=0.5))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


#--- Where the fire is in a bay of the battery, picture pixels: the level lights it there.
TACHOS_FIRES = ((108, 262), (292, 262))


#--- The shutter seen as the plane is (Fabio, 2026-12-14: the flat face read "nintendo NES style"; side view or 2.5D oblique): the way
#--- through the partition runs into the depth, so its face recedes up and to the left at the church front's slant (oblique.RUN px left
#--- per px up) over SHUTTER_DEEP; its near edge, the slats' wavy profile, is the side view. Same box as before, so the Door is unchanged.
SHUTTER_DEEP = 40
SHUTTER_RUN = 230 / 110


def shutter_face(W, H):
    """The face's four corners in the picture: near foot, far foot, far head, near head."""
    dx = SHUTTER_DEEP * SHUTTER_RUN
    near, far = W / 2 + dx / 2, W / 2 - dx / 2
    return (near, H - 3), (far, H - 3 - SHUTTER_DEEP), (far, 2), (near, 2 + SHUTTER_DEEP)


def shutter(seed):
    """A rolling iron shutter across the way through a partition, seen into the depth: corrugated slats running away from him, the guides
    at its near and far edge, the bottom bar with its handle, the slats' edges wavy down the near side."""
    W, H = SHUTTER
    (nx, ny), (fx, fy), (fx2, fy2), (nx2, ny2) = shutter_face(W, H)
    face = [[nx, ny], [fx, fy], [fx2, fy2], [nx2, ny2]]
    ops = [op('shadow', points=[[nx + 2, ny2], [nx + 14, ny2 + 10], [nx + 14, H], [nx + 2, H]], edge=[[nx + 2, ny2], [nx + 2, H]], reach=12, hi=0.6),
           op('form', points=[r1(p) for p in face], sharp=True, fine=True, lo=0.18, hi=0.62, angle=-26, rim=0.3)]
    #--- The slats: each a groove running into the depth, its shadow under it, a lit ridge over; darker toward the foot.
    rise = (fy - ny) / (fx - nx)
    k = 0
    y = ny2 + 8
    while y < ny - 22:
        a, b = [nx - 2, y], [fx + 2, y + rise * (fx - nx - 4)]
        ops.append(op('outline', points=[r1(a), r1(b)], width=1.1 + 0.3 * (k % 2), weight=0.8, shade=0.4))
        ops.append(op('hatch', region=[r1(a), r1(b), r1([b[0], b[1] + 3.5]), r1([a[0], a[1] + 3.5])], angle=-26, lo=0.2, hi=0.42 + 0.22 * (y / H), spacing=1.8))
        y += 9
        k += 1
    #--- The near edge: the slats' profile, a wave down the face's near side, the light catching each bulge.
    wave = [[nx + 2.5 * np.sin(t / 9 * 2 * np.pi), t] for t in np.arange(ny2, ny, 2.0)]
    ops.append(op('outline', points=[r1(p) for p in wave], width=1.8, weight=1.0, shade=0.7))
    #--- The bottom bar: a heavier slat along the foot, riveted, the handle on its near end.
    bar = [[nx + 3, ny - 15], [fx - 1, fy - 15], [fx - 1, fy], [nx + 3, ny]]
    ops.append(op('form', points=[r1(p) for p in bar], sharp=True, lo=0.4, hi=0.92, angle=-26))
    ops.append(op('rivets', path=[r1([nx - 8, ny - 8]), r1([fx + 8, fy - 8 - rise * 0])], spacing=12, r=1.3))
    ops.append(op('tube', spine=[r1([nx - 4, ny - 26]), r1([nx + 8, ny - 30]), r1([nx + 10, ny - 18])], width=5, ribs=0, cap2='ball'))
    #--- The guides: grooved channels the slats run in, the far one set back and up, darker; the near one down to the floor.
    ops.append(op('tube', spine=[[fx - 2, fy2 - 6], [fx - 2, fy + 2]], width=8, style='groove', ribs=0.45, hi=0.85))
    ops.append(op('tube', spine=[[nx + 4, ny2 - 6], [nx + 4, H]], width=11, style='groove', ribs=0.4, hi=0.7))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def drum(seed):
    """The drum the shutter winds onto, into the depth over the way through: a box of sheet iron along its top, the coil's end at its near
    end, rolled slats showing, a bracket under each end."""
    W, H = SHUTTER[0] + 30, 90
    dx = SHUTTER_DEEP * SHUTTER_RUN
    #--- In the drum's picture (15 left of the shutter's, 40 over its top, as placed): each end sits on the face's head under it.
    r = 13
    near = [15 + SHUTTER[0] / 2 + dx / 2, 40 + 2 + SHUTTER_DEEP - r + 1]
    far = [15 + SHUTTER[0] / 2 - dx / 2, 40 + 2 - r + 1]
    ops = [op('shadow', points=[[near[0] - 6, near[1] + r], [near[0] + 12, near[1] + r], [near[0] + 12, H], [near[0] - 6, H]], edge=[[near[0] - 6, near[1] + r], [near[0] + 12, near[1] + r]], reach=8, hi=0.6),
           op('tube', spine=[r1(far), r1(near)], width=2 * r, style='groove', ribs=0.18, hi=0.85, bands=[0.12, 0.88])]
    #--- The coil's end: a disc, the slats' turns in it, the axle's socket.
    a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ops.append(op('form', points=[r1([near[0] + np.cos(t) * r * 0.55, near[1] + np.sin(t) * r]) for t in a], lo=0.15, hi=0.6, rim=0.4))
    for k in (0.75, 0.5):
        ops.append(op('outline', points=[r1([near[0] + np.cos(t) * r * 0.55 * k, near[1] + np.sin(t) * r * k]) for t in list(a) + [a[0]]], width=0.9, weight=0.6))
    ops.append(op('port', at=r1(near), r=3.5))
    #--- The brackets it hangs on, bolted to the partition.
    for p in (near, far):
        ops.append(op('tube', spine=[r1([p[0], p[1] + r - 2]), r1([p[0] + 2, min(H - 2, p[1] + r + 9)])], width=5, ribs=0, cap2='ball'))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The gallery and the landing past the shutter as decks into the depth (Fabio, 2026-12-14: the shutter was 2.5D and the "flying
#--- platform" it sits on a flat 2D strip): the top face runs back DECK_FAR over his line at the shutter's slant and DECK_NEAR under it,
#--- the girder's face under that. His line and the solid stay where the old 24-high strip was (the still's Box).
DECK_FAR, DECK_NEAR, DECK_GIRDER = SHUTTER_DEEP, 10, 18
DECK_PAD = 6
#--- Where the two decks meet, world x on his line: the line under the shutter's foot, which stands on the far half.
DECK_JOIN = P1 + WALL_T // 2 + round(SHUTTER_DEEP * SHUTTER_RUN / 2)
#--- Each deck: its drawn span and its solid span along his line, world x.
GALLERY_DECK = ((GALLERY[0], DECK_JOIN), GALLERY)
LANDING_DECK = ((DECK_JOIN, P1 + WALL_T + CATWALK[0]), (P1 + WALL_T, P1 + WALL_T + CATWALK[0]))


def deck_origin(drawn):
    """The deck picture's top left in the world, for its drawn span."""
    return round(drawn[0] - SHUTTER_RUN * DECK_FAR) - DECK_PAD, GALLERY_Y - DECK_FAR - DECK_PAD


def deck_box(spans):
    """The still's Box: the old strip's solid, in the deck picture's pixels."""
    (drawn, solid), (ox, oy) = spans, deck_origin(spans[0])
    return [solid[0] - ox, GALLERY_Y - oy, solid[1] - solid[0], CATWALK[1]]


def deck(seed, spans, east_face=False):
    """A length of the gallery's deck seen a little from above: boards running along it, their butt joints into the depth, the iron
    girder along its front riveted, and at a free east end the girder's end running back. Its ends are cut along the slant."""
    rnd = np.random.default_rng(seed)
    (a, b), _ = spans
    ox, oy = deck_origin(spans[0])
    line = GALLERY_Y - oy
    run = SHUTTER_RUN
    W = int(np.ceil(b - a + run * (DECK_FAR + DECK_NEAR))) + 2 * DECK_PAD + 2
    H = DECK_FAR + DECK_NEAR + DECK_GIRDER + 2 * DECK_PAD
    at = lambda x, y: r1([x - ox + run * (y - line), y])
    far, near = line - DECK_FAR, line + DECK_NEAR
    top = [at(a, far), at(b, far), at(b, near), at(a, near)]
    ops = [op('form', points=top, sharp=True, fine=True, lo=0.1, hi=0.5, angle=0, rim=0.3)]
    #--- The boards: seams along x at each board's width, butt joints staggered into the depth, a nail pair by each.
    rows = np.linspace(far, near, 6)
    for y in rows[1:-1]:
        ops.append(op('outline', points=[at(a, y), at(b, y)], width=0.8, weight=0.6, shade=0.3))
    for y0, y1 in zip(rows, rows[1:]):
        x = a + rnd.uniform(20, 160)
        while x < b - 20:
            ops.append(op('outline', points=[at(x, y0 + 0.5), at(x, y1 - 0.5)], width=0.8, weight=0.7, shade=0.4))
            for xx in (x - 5, x + 5):
                ops.append(op('pebble', at=at(xx, (y0 + y1) / 2), r=0.9, flat=0.6))
            x += rnd.uniform(150, 260)
    #--- Shade along the far edge, where the boards go under the railing's foot, and worn bright along his line.
    ops.append(op('hatch', region=[at(a, far), at(b, far), at(b, far + 7), at(a, far + 7)], angle=-26, lo=0.15, hi=0.45, spacing=2.4))
    #--- The girder along the front: an iron channel, its flange lit, a row of rivets, a groove along its foot.
    gx0, gx1 = at(a, near)[0], at(b, near)[0]
    ops.append(op('form', points=box(gx0, near, gx1, near + DECK_GIRDER), sharp=True, lo=0.35, hi=0.85, angle=0))
    ops.append(op('rivets', path=[[gx0 + 6, near + 7], [gx1 - 6, near + 7]], spacing=20, r=1.3))
    ops.append(op('tube', spine=[[gx0, near + DECK_GIRDER - 3], [gx1, near + DECK_GIRDER - 3]], width=6, style='groove', ribs=0.3, hi=0.8))
    if east_face:
        #--- The free east end: the girder's end running back under the boards, in shade.
        e = [at(b, near), at(b, far), [at(b, far)[0], far + DECK_GIRDER], [gx1, near + DECK_GIRDER]]
        ops.append(op('form', points=e, sharp=True, lo=0.5, hi=0.95, angle=-26))
        ops.append(op('outline', points=[at(b, near), at(b, far)], width=1.4, weight=0.9, shade=0.5))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': ops}


#--- The lever's picture: its foot on the gallery; up, then pulled down.
LEVER = (80, 130)


def lever(seed):
    """A cast-iron lever's quadrant and foot, bolted to the gallery; its arm (lever_arm) turns on the port."""
    W, H = LEVER
    g = H - 4
    ops = [op('form', points=[[10, g], [14, g - 30], [W - 14, g - 30], [W - 10, g]], sharp=True, lo=0.25, hi=0.8),
           op('rivets', path=[[18, g - 12], [W - 18, g - 12]], spacing=14, r=1.5)]
    a = np.linspace(np.pi * 1.05, np.pi * 1.95, 12)
    ops.append(op('tube', spine=[r1([W / 2 + np.cos(t) * 30, g - 28 + np.sin(t) * 30]) for t in a], width=6, style='groove', ribs=0.5, hi=0.7))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The lever's arm, drawn upright: its card, its pivot there, and the angles it stands at up and thrown (degrees from upright), its knob where
#--- his hands close (ExertGrip) and where they bring it down to.
LEVER_ARM = (28, 124)
LEVER_ARM_AT = (14, 110)
LEVER_AT = (LEVER[0] / 2, LEVER[1] - 30)
LEVER_UP = float(np.degrees(np.arctan2(12 - LEVER_AT[0], LEVER_AT[1] - 8)))
LEVER_DOWN = float(np.degrees(np.arctan2(LEVER[0] - 8 - LEVER_AT[0], LEVER_AT[1] - (LEVER[1] - 64))))
LEVER_DOWN_LENGTH = float(np.hypot(LEVER[0] - 8 - LEVER_AT[0], LEVER_AT[1] - (LEVER[1] - 64)) / np.hypot(12 - LEVER_AT[0], LEVER_AT[1] - 8))


def lever_arm(seed):
    """The arm: a grooved iron bar from its ribbed hub to the ball he hauls on, worn bright at the grip."""
    W, H = LEVER_ARM
    x, y = LEVER_ARM_AT
    knob = y - float(np.hypot(12 - LEVER_AT[0], LEVER_AT[1] - 8))
    ops = [op('tube', spine=[[x, y], [x, knob]], width=[10, 7], style='groove', ribs=0.4, hi=0.8, cap2='ball'), op('port', at=[x, y], r=8, ribbed=True)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def plate(seed):
    """An iron plate let into the boiling house floor, on a spring under it: riveted, worn bright down the middle."""
    W, H = PLATE[1], 18
    ops = [op('form', points=box(0, 4, W, H), sharp=True, lo=0.3, hi=0.8, angle=0),
           op('form', points=box(10, 0, W - 10, 8), sharp=True, lo=0.05, hi=0.35),
           op('rivets', path=[[8, 12], [W - 8, 12]], spacing=16, r=1.5)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The hoist's frame: its picture's height, standing on the floor; the wheel at its head, picture pixels.
HOIST = (440, GROUND - 10)
HOIST_WHEEL = (290, 46)


def hoist(seed):
    """The sugar store's hoist: two posts and a beam, knee braces, the sheave at its head the rope runs over, a brake chain's bracket."""
    W, H = HOIST
    ops = []
    for x in (30, W - 30):
        ops.append(op('tube', spine=[[x, H + 4], [x, 20]], width=22, style='groove', ribs=0.4, hi=0.7))
    ops.append(op('form', points=box(0, 10, W, 34), sharp=True, lo=0.25, hi=0.8, angle=0))
    ops.append(op('rivets', path=[[10, 22], [W - 10, 22]], spacing=20, r=1.6))
    for x0, x1 in ((30, 110), (W - 30, W - 110)):
        ops.append(op('tube', spine=[[x0, 120], [x1, 34]], width=10, style='groove', ribs=0.5, hi=0.7))
    wx, wy = HOIST_WHEEL
    ops.append(op('form', points=box(wx - 6, 30, wx + 6, wy), sharp=True, lo=0.4, hi=0.9))
    ops.append(op('ball', at=[wx, wy], r=26))
    ops.append(op('port', at=[wx, wy], r=12, ribbed=True))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def centrifuge(seed):
    """A pair of centrifugal drums for purging the sugar, on their iron bench, belts up to the shafting overhead: the new machine of the 1890s."""
    W, H = 300, 330
    g = H - 6
    a = np.linspace(0, 2 * np.pi, 26, endpoint=False)
    ell = lambda cx, cy, rx, ry: [r1([cx + np.cos(t) * rx, cy + np.sin(t) * ry]) for t in a]
    #--- The iron stand: a riveted top plate on three ribbed legs, dark under it.
    ops = [op('scribble', region=boxd(14, g - 48, W - 14, g), density=0.9)]
    for x in (22, W / 2, W - 22):
        ops.append(op('tube', spine=[[x, g - 50], [x, g + 2]], width=[16, 22], style='groove', ribs=0.35, bands=[0.15], hi=0.7))
    ops.append(op('tube', spine=[[22, g - 22], [W - 22, g - 22]], width=6, ribs=0))
    ops.append(op('form', points=box(6, g - 62, W - 6, g - 46), sharp=True, lo=0.25, hi=0.75, angle=0))
    ops.append(op('rivets', path=[[14, g - 54], [W - 14, g - 54]], spacing=12, r=1.4))
    for cx in (80, 220):
        top, bot = g - 150, g - 64
        #--- The belts first, up from the pulley to the shafting off the top of the picture.
        ops.append(op('outline', points=[[cx - 22, g - 236], [cx - 34, 0]], width=1.6))
        ops.append(op('outline', points=[[cx + 22, g - 236], [cx + 32, 0]], width=1.6))
        #--- The curb: a cylinder seen a little from above, shaded round, lit from the west, riveted down its seams.
        ops.append(op('form', points=[[cx - 56, top], [cx + 56, top], [cx + 56, bot - 4], [cx + 40, bot + 2], [cx - 40, bot + 2], [cx - 56, bot - 4]],
                      lo=0.06, hi=0.85, rim=0.4, along=[[cx - 56, (top + bot) / 2], [cx + 56, (top + bot) / 2]], fine=True))
        for x in (cx - 30, cx + 18):
            ops.append(op('rivets', path=[[x, top + 12], [x + (2 if x > cx else -2), bot - 6]], spacing=8, r=1.2))
        #--- The open top: the basket inside dark, its perforated wall dotted in rows, the spindle's hub at the middle.
        ops.append(op('form', points=ell(cx, top, 56, 11), lo=0.55, hi=1.0, rim=0.1, width=1.6))
        for k, r in enumerate((44, 34)):
            for t in np.linspace(np.pi * 1.1, np.pi * 1.9, 9 - k * 2):
                ops.append(op('dot', at=r1([cx + np.cos(t) * r, top + 2 + np.sin(t) * r * 0.18]), r=0.9))
        ops.append(op('fill', points=ell(cx, top - 1, 9, 3)))
        #--- The hoops round it, each casting a little shade down the curb.
        for y in (top + 18, bot - 14):
            ops.append(op('shadow', points=box(cx - 56, y, cx + 56, y + 9), edge=[[cx - 56, y + 3], [cx, y + 7], [cx + 56, y + 3]], reach=6, hi=0.7, sharp=False))
            ops.append(op('tube', spine=[[cx - 58, y], [cx, y + 4], [cx + 58, y]], width=8, style='groove', ribs=0.3, hi=0.8))
        #--- The sight-glass on the curb's face grown into a ribbed eye; the spout at the foot the purged syrup runs from.
        ops.append(op('port', at=[cx - 12, (top + bot) / 2 + 2], r=8, ribbed=True))
        ops.append(op('tube', spine=[[cx + 30, bot - 6], [cx + 54, bot + 4], [cx + 62, bot + 12]], width=[9, 7], style='groove', ribs=0.4, hi=0.75, cap2='socket'))
        #--- The spindle up from the hub, a ribbed hose with a collar, the cone pulley on it.
        ops.append(op('tube', spine=[[cx, top - 2], [cx + 1, g - 200], [cx, g - 226]], width=[12, 9], style='groove', ribs=0.45, bands=[0.4], hi=0.75))
        ops.append(op('tube', spine=[[cx - 24, g - 234], [cx + 24, g - 234]], width=14, style='groove', ribs=0.3, hi=0.85))
        ops.append(op('tube', spine=[[cx - 16, g - 246], [cx + 16, g - 246]], width=10, style='groove', ribs=0.3, hi=0.85))
        ops.append(op('port', at=[cx, g - 234], r=5))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def hormas(seed):
    """The purging house's racks: two tiers of clay sugar-cone moulds set point down through a plank, each over its bellied jar, the
    sugar white in their mouths, molasses dripping from their points; the uprights ribbed and collared, a ribbed conduit along the foot
    that the jars' syrup is carried off by."""
    rnd = np.random.default_rng(seed)
    W, H = 440, 270
    g = H - 6
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    ell = lambda cx, cy, rx, ry: [r1([cx + np.cos(t) * rx, cy + np.sin(t) * ry]) for t in a]
    ops = []
    for x in (8, W / 2, W - 8):
        ops.append(op('tube', spine=[[x, 36], [x, g + 2]], width=11, style='groove', ribs=0.45, bands=[0.12, 0.5], hi=0.65))
    ops.append(op('tube', spine=[[2, 40], [W - 2, 40]], width=6, ribs=0))
    for row, y in enumerate((54, 154)):
        xs = np.arange(30, W - 20, 52)
        #--- The jars under the points: narrow mouths, bellies, lit from the west.
        for x in xs:
            jx = x + rnd.uniform(-1.5, 1.5)
            jar = [r1([jx - 5, y + 68]), r1([jx + 5, y + 68]), r1([jx + 8, y + 72]), r1([jx + 13, y + 80]), r1([jx + 11, y + 90]), r1([jx + 7, y + 94]),
                   r1([jx - 7, y + 94]), r1([jx - 11, y + 90]), r1([jx - 13, y + 80]), r1([jx - 8, y + 72])]
            ops.append(op('form', points=jar, lo=0.1, hi=0.85, rim=0.4, along=[[jx, y + 68], [jx, y + 94]], width=1.3))
            ops.append(op('form', points=ell(jx, y + 68, 5, 1.8), lo=0.7, hi=1.0, rim=0.0, width=0.9))
            ops.append(op('outline', points=[r1([jx - 12, y + 79]), r1([jx, y + 82]), r1([jx + 12, y + 79])], width=0.7, weight=0.6))
        #--- The cones, point down, strokes running down them, shaded round; a clay rib below the lip.
        for k, x in enumerate(xs):
            x += rnd.uniform(-2, 2)
            cone = [r1([x - 17, y]), r1([x + 17, y]), r1([x + 3, y + 58]), r1([x, y + 64]), r1([x - 3, y + 58])]
            ops.append(op('form', points=cone, lo=0.08, hi=0.92, rim=0.45, spacing=2.6, along=[[x, y], [x, y + 64]], width=1.4))
            ops.append(op('tube', spine=[r1([x - 15, y + 7]), r1([x, y + 9]), r1([x + 15, y + 7])], width=4, style='groove', ribs=0.6, hi=0.6))
            if rnd.uniform() < 0.25:
                ops.append(op('outline', points=[r1([x + 6, y + 12]), r1([x + 3, y + 22]), r1([x + 5, y + 30])], width=0.7))
            #--- The mouth a little from above: the clay lip and the sugar in it, paper, grained.
            ops.append(op('form', points=ell(x, y, 17, 3.5), lo=0.0, hi=0.1, passes=1, width=1.2))
            for _ in range(3):
                ops.append(op('dot', at=r1([x + rnd.uniform(-10, 10), y + rnd.uniform(-1.5, 1.5)]), r=0.6))
            #--- Molasses from the point down into the jar.
            ops.append(op('tube', spine=[r1([x, y + 64]), r1([x + 0.5, y + 67])], width=2.2, ribs=0))
        #--- The plank the cones are set through, its grain, nails at each upright, and the shade it casts down the cones under it.
        ops.append(op('shadow', points=box(4, y + 50, W - 4, y + 62), edge=[[4, y + 51], [W - 4, y + 51]], reach=8, hi=0.75))
        ops.append(op('form', points=box(4, y + 42, W - 4, y + 51), sharp=True, lo=0.15, hi=0.6, angle=0, fine=True))
        ops.append(op('outline', points=[[6, y + 46 + rnd.uniform(-1, 1)], [W * 0.4, y + 47], [W - 6, y + 46]], width=0.6, weight=0.5))
        ops.append(op('rivets', path=[[8, y + 46], [W - 8, y + 46]], spacing=W / 2 - 8, r=1.8))
    #--- The conduit along the foot carrying the syrup off, ribbed, a socket where it meets each upright.
    ops.append(op('tube', spine=[[-4, g - 8], [W / 2, g - 6], [W + 4, g - 8]], width=10, style='groove', ribs=0.3, hi=0.8))
    for x in (8, W / 2, W - 8):
        ops.append(op('port', at=[x, g - 7], r=7, ribbed=True))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'umber', 'Ops': ops}


#--- A hogshead of sugar: cover from the watcher's light.
BOCOY = (104, 128)


def bocoy(seed):
    """A hogshead of sugar: staves seen round the barrel, each shaded round on its own and the whole lit from the west, the head's rim
    seen a little from above, iron hoops riveted at their joints casting their shade down the wood, molasses run from the chime in
    dark tears, and on the bilge the bung grown into a ribbed socket, a split stave held by a riveted plate."""
    rnd = np.random.default_rng(seed)
    W, H = BOCOY
    bulge = [[8, 4], [W / 2, 0], [W - 8, 4], [W - 1, H * 0.5], [W - 8, H - 4], [W / 2, H], [8, H - 4], [1, H * 0.5]]
    ops = [op('form', points=bulge, along=[[W / 2, 0], [W / 2, H]], lo=0.06, hi=0.7, width=1.9)]
    #--- The staves: edges where a cylinder's would fall, so they narrow toward the sides, bulging at the bilge.
    ys = np.linspace(3, H - 3, 9)
    edge = lambda f, y: W / 2 + f * (W / 2 - 2) * (0.85 + 0.15 * np.sin(np.pi * y / H))
    fs = np.sin(np.linspace(-np.pi / 2, np.pi / 2, 10))
    for k, (f0, f1) in enumerate(zip(fs, fs[1:])):
        u = k / (len(fs) - 2)
        stave = [r1([edge(f0, y) + 0.6, y]) for y in ys] + [r1([edge(f1, y) - 0.6, y]) for y in ys[::-1]]
        mid = [r1([edge((f0 + f1) / 2, y), y]) for y in (ys[0], ys[4], ys[-1])]
        ops.append(op('hatch', region=stave, along=mid, lo=0.03 + 0.4 * u ** 1.5, hi=0.35 + 0.6 * u, rim=0.25))
        if k:
            ops.append(op('outline', points=[r1([edge(f0, y), y]) for y in ys[1:-1]], width=1.0, weight=0.9))
    #--- The head's rim, a little from above: the chime dark inside, the head boards across it.
    a = np.linspace(0, 2 * np.pi, 22, endpoint=False)
    head = [r1([W / 2 + np.cos(t) * (W / 2 - 10), 6 + np.sin(t) * 4]) for t in a]
    ops.append(op('form', points=head, lo=0.35, hi=0.85, width=1.4))
    for x in (W * 0.36, W * 0.62):
        ops.append(op('outline', points=[r1([x, 3]), r1([x + 2, 11])], width=0.8))
    #--- Molasses run down from the chime between the hoops, in dark tears.
    for x, ln in ((W * 0.22, 30), (W * 0.58, 48), (W * 0.8, 22)):
        x += rnd.uniform(-3, 3)
        tear = [r1([x - 3, 10]), r1([x + 3, 10]), r1([x + 2.5, 10 + ln * 0.7]), r1([x + 4, 10 + ln]), r1([x, 13 + ln]), r1([x - 3.5, 10 + ln]),
                r1([x - 2, 10 + ln * 0.7])]
        ops.append(op('form', points=tear, lo=0.6, hi=1.0, width=0.9, rim=0.0))
    #--- The bilge: the bung grown into a ribbed socket; a split stave held by a riveted plate.
    ops.append(op('port', at=[W * 0.44, H * 0.5], r=7, ribbed=True))
    pl = [r1([W * 0.62, H * 0.4]), r1([W * 0.8, H * 0.39]), r1([W * 0.81, H * 0.6]), r1([W * 0.63, H * 0.61])]
    ops.append(op('form', points=pl, sharp=True, lo=0.25, hi=0.7, angle=0, width=1.2))
    for x in (W * 0.65, W * 0.78):
        ops.append(op('rivets', path=[r1([x, H * 0.43]), r1([x, H * 0.58])], spacing=7, r=1.2))
    ops.append(op('outline', points=[r1([W * 0.7, H * 0.3]), r1([W * 0.71, H * 0.4])], width=0.9))
    ops.append(op('outline', points=[r1([W * 0.72, H * 0.61]), r1([W * 0.71, H * 0.72])], width=0.9))
    #--- The hoops, a pair at each chime: iron, grooved, each casting its shade down the staves, riveted where its ends lap.
    for y in (17, 29, H - 31, H - 18):
        sag = 4 if y < H / 2 else 2
        dx = (0.85 + 0.15 * np.sin(np.pi * y / H)) * (W / 2 - 2)
        x0, x1 = W / 2 - dx - 1, W / 2 + dx + 1
        ops.append(op('shadow', points=[r1([x0, y]), r1([x1, y]), r1([x1, y + 10]), r1([x0, y + 10])], edge=[r1([x0, y + 3]), r1([W / 2, y + sag + 3]), r1([x1, y + 3])],
                      reach=7, hi=0.75, sharp=False))
        ops.append(op('tube', spine=[r1([x0, y]), r1([W / 2, y + sag]), r1([x1, y])], width=6.5, style='groove', ribs=0.35, hi=0.65))
        ops.append(op('rivets', path=[r1([W * 0.28 + rnd.uniform(-4, 4), y + 2]), r1([W * 0.28 + rnd.uniform(4, 8), y + 2.5])], spacing=5, r=1.3))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'umber', 'Ops': ops}


def lamp_mast(seed):
    """An iron lattice mast bolted to the purging house floor at the back, the fork at its head the arc lamp turns in, its cable down it."""
    W, H = LAMP_MAST
    c, top, g = W / 2, 26, H - 6
    ops = []
    for x0, x1 in ((c - 26, c - 12), (c + 26, c + 12)):
        ops.append(op('tube', spine=[[x0, g + 2], [x1, top + 30]], width=7, style='groove', ribs=0.3, hi=0.7))
    y, k = g - 20, 0
    while y > top + 50:
        t0, t1 = (g - y) / (g - top - 30), (g - y + 40) / (g - top - 30)
        l0, r1_ = c - 26 + 14 * t0, c + 26 - 14 * t0
        l1, r1b = c - 26 + 14 * min(1, t1), c + 26 - 14 * min(1, t1)
        a, b = ([l0, y], [r1b, y - 40]) if k % 2 == 0 else ([r1_, y], [l1, y - 40])
        ops.append(op('outline', points=[r1(a), r1(b)], width=1.6))
        ops.append(op('outline', points=[r1([l0, y]), r1([r1_, y])], width=1.2))
        y, k = y - 40, k + 1
    #--- The head: a plate across the mast, the fork up from it round the trunnion at (c, 24).
    ops.append(op('form', points=box(c - 20, top + 24, c + 20, top + 34), sharp=True, lo=0.3, hi=0.9))
    ops.append(op('tube', spine=[[c - 22, top + 26], [c - 24, top], [c - 16, 22]], width=6, style='groove', ribs=0.3, hi=0.8))
    ops.append(op('tube', spine=[[c + 22, top + 26], [c + 24, top], [c + 16, 22]], width=6, style='groove', ribs=0.3, hi=0.8))
    ops.append(op('tube', spine=[[c + 18, top + 34], [c + 30, top + 120], [c + 24, g - 40], [c + 34, g + 2]], width=3, ribs=0))
    ops.append(op('form', points=box(c - 34, g - 8, c + 34, g + 2), sharp=True, lo=0.3, hi=0.8))
    ops.append(op('rivets', path=[[c - 28, g - 3], [c + 28, g - 3]], spacing=14, r=1.5))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def arc_lamp(seed):
    """The arc lamp's housing, pointing down from its trunnion: a vented cap, the drum, the lens in its rim at the foot. Turned in play."""
    W, H = ARC_LAMP
    c = W / 2
    ops = [op('form', points=[[c - 12, 0], [c + 12, 0], [c + 16, 10], [c - 16, 10]], sharp=True, lo=0.3, hi=0.9),
           op('form', points=box(c - 20, 10, c + 20, 70), sharp=True, lo=0.12, hi=0.7, along=[[c - 20, 40], [c + 20, 40]]),
           op('rivets', path=[[c - 14, 18], [c + 14, 18]], spacing=7, r=1.2),
           op('form', points=box(c - 26, 68, c + 26, 82), sharp=True, lo=0.35, hi=0.95),
           op('form', points=box(c - 20, 82, c + 20, 86), sharp=True, lo=0.0, hi=0.08, passes=1),
           op('port', at=[c, 24], r=7, ribbed=True)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def lookout(seed):
    """The watchman's lookout over the purging house floor: four posts braced across, a plank platform, a rail round it, a ladder up."""
    W, H = LOOKOUT
    p, g = 100, H - 6
    ops = []
    for x in (22, 64, W - 64, W - 22):
        ops.append(op('tube', spine=[[x, g + 2], [x + (6 if x < W / 2 else -6), p]], width=10, style='groove', ribs=0.45, hi=0.6))
    for y0, y1 in ((g - 20, p + 120), (p + 120, g - 20)):
        ops.append(op('tube', spine=[[24, y0], [W - 24, y1]], width=5, ribs=0))
    ops.append(op('tube', spine=[[26, p + 120], [W - 26, p + 120]], width=5, ribs=0))
    ops.append(op('form', points=box(4, p, W - 4, p + 14), sharp=True, lo=0.2, hi=0.7, angle=0))
    for x in (8, W / 2, W - 8):
        ops.append(op('tube', spine=[[x, p + 2], [x, 18]], width=6, style='groove', ribs=0.4, hi=0.7))
    ops.append(op('tube', spine=[[4, 20], [W - 4, 20]], width=7, style='groove', ribs=0.3, hi=0.8))
    ops.append(op('tube', spine=[[6, 60], [W - 6, 60]], width=4, ribs=0))
    for x in (W - 44, W - 16):
        ops.append(op('tube', spine=[[x, g + 2], [x, p + 4]], width=5, ribs=0))
    for y in range(g - 16, p + 20, -30):
        ops.append(op('outline', points=[[W - 44, y], [W - 16, y]], width=2.2))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'umber', 'Ops': ops}


def watchman(seed, shouting=False):
    """The watchman on his lookout, seen side on looking west over the floor: a hat, a jacket, a machete at his hip; shouting, his
    hand cupped at his mouth and his other arm thrown out over the floor."""
    W, H = WATCHMAN
    g = H - 2
    ops = [op('form', points=[[24, g], [28, g - 52], [44, g - 52], [48, g], [40, g], [36, g - 30], [32, g]], lo=0.1, hi=0.8),
           op('form', points=[[22, g - 50], [20, g - 88], [28, g - 100], [46, g - 100], [52, g - 86], [50, g - 50]], lo=0.12, hi=0.8),
           op('form', points=[[30, g - 100], [30, g - 114], [38, g - 120], [46, g - 114], [44, g - 100]], lo=0.1, hi=0.7),
           op('form', points=[[18, g - 116], [56, g - 116], [52, g - 112], [22, g - 112]], sharp=True, lo=0.3, hi=0.95),
           op('form', points=[[28, g - 116], [30, g - 128], [44, g - 128], [46, g - 116]], lo=0.2, hi=0.9),
           op('tube', spine=[[48, g - 60], [56, g - 26], [60, g - 10]], width=4, ribs=0)]
    if shouting:
        ops.append(op('tube', spine=[[26, g - 94], [14, g - 102], [26, g - 110]], width=7, ribs=0))
        ops.append(op('tube', spine=[[30, g - 92], [8, g - 84], [0, g - 74]], width=7, ribs=0))
        ops.append(op('form', points=[[22, g - 112], [16, g - 108], [16, g - 102], [22, g - 104]], lo=0.0, hi=0.2, passes=1))
    else:
        ops.append(op('tube', spine=[[26, g - 94], [22, g - 70], [26, g - 52]], width=7, ribs=0))
        ops.append(op('tube', spine=[[46, g - 94], [52, g - 72], [46, g - 56]], width=7, ribs=0))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The chain hanging by the east ladder, and where its handle is (picture pixels): pulled, it lets the hoisted ladder down.
CHAIN = (36, 330)


def chain(seed):
    W, H = CHAIN
    ops = [op('track', path=[[W / 2, -6], [W / 2, H - 46]], width=10, rung=8)]
    ops.append(op('tube', spine=[[W / 2, H - 50], [W / 2 - 10, H - 30], [W / 2, H - 6], [W / 2 + 12, H - 24]], width=7, style='groove', ribs=0.5, hi=0.7))
    ops.append(op('ball', at=[W / 2, H - 50], r=7))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- The hall lamps, hung from the roof on a chain the game draws and swings: the lamp from its ring down, its globe under the shade, one link.
HALL_LAMP, HALL_GLOBE, HALL_LINK = (136, 116), (64, 68), (26, 22)
#--- In the lamp's picture: the ring the chain takes it by, and the globe's middle.
HALL_LAMP_RING, HALL_LAMP_BULB = (68, 14), (68, 80)


def moved(o, dx, dy):
    """An op shifted on its card."""
    by = lambda p: [round(p[0] + dx, 1), round(p[1] + dy, 1)]
    return {k: by(v) if k == 'At' else [by(p) for p in v] if k in ('Points', 'Path', 'Spine', 'Along', 'Region') else v for k, v in o.items()}


def hall_lamp(seed):
    """A mill lamp: a ring, a finned iron cap, a wide enamelled shade dark on its shadow side, three wires of a cage round where the globe is."""
    W, H = HALL_LAMP
    c = W / 2
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    ops = [op('outline', points=[r1([c + np.cos(t) * 5, 6 + np.sin(t) * 5.5]) for t in a], closed=True, width=2.4),
           op('tube', spine=[[c, 13], [c, 24]], width=8, style='groove', ribs=0.4, hi=0.8)]
    #--- The cap: three fins, each wider than the last.
    for k, (y, r) in enumerate(((22, 11), (28, 15), (34, 19))):
        ops.append(op('form', points=box(c - r, y, c + r, y + 5), sharp=True, lo=0.25, hi=0.95, along=[[c - r, y], [c + r, y]]))
    shade = [[c - 18, 39], [c + 18, 39], [c + 34, 50], [c + 56, 62], [c + 57, 67], [c - 57, 67], [c - 56, 62], [c - 34, 50]]
    ops.append(op('form', points=shade, sharp=True, lo=0.05, hi=0.85, width=1.6, along=[[c - 57, 54], [c + 57, 54]]))
    for u in (-0.72, -0.4, 0.05, 0.42, 0.75):
        ops.append(op('outline', points=[r1([c + u * 17, 41]), r1([c + u * 35, 51]), r1([c + u * 56, 63])], width=0.8, weight=0.6))
    ops.append(op('form', points=box(c - 58, 63, c + 58, 69), sharp=True, lo=0.35, hi=0.95, angle=0, width=1.2))
    ops.append(op('rivets', path=[[c - 50, 66], [c + 50, 66]], spacing=12, r=1.1))
    #--- The cage's wires round the globe and its ball at the foot.
    for u in (-1, -0.35, 0.35, 1):
        ops.append(op('outline', points=[r1([c + u * 23, 69]), r1([c + u * 24, 80]), r1([c + u * 15, 92]), r1([c + u * 2, 98])], width=1.2))
    ops.append(op('outline', points=[[c - 24, 80], [c, 84], [c + 24, 80]], width=1.0))
    ops.append(op('ball', at=[c, 99], r=3.4))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': [moved(o, 0, 8) for o in ops]}


def hall_globe(seed):
    """The lamp's glass globe, lit: paper, a few strokes round its shadow side, the mantle in it."""
    W, H = HALL_GLOBE
    a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ops = [op('form', points=[r1([W / 2 + np.cos(t) * 23, H / 2 + np.sin(t) * 26]) for t in a], lo=0.0, hi=0.16, passes=1, width=1.2),
           op('outline', points=[[W / 2 - 5, 14], [W / 2 - 6, 30], [W / 2, 36], [W / 2 + 6, 30], [W / 2 + 5, 14]], width=0.8, weight=0.5)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops}


def hall_link(seed):
    """One length of the lamps' chain, tiled down it: a link seen flat and the next seen edge on."""
    W, H = HALL_LINK
    c = W / 2
    flat = [r1([c + np.cos(t) * 4.6, 7.5 + np.sin(t) * 6.2]) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': [
        op('tube', spine=flat + flat[:2], width=3.6, ribs=0), op('tube', spine=[[c, 11.5], [c, H + 1]], width=4.4, ribs=0), op('tube', spine=[[c, -1], [c, 3.5]], width=4.4, ribs=0)]}


def bell(seed):
    """The ingenio's bell in its frame of two posts and a beam, the rope off its wheel: the batey's clock."""
    W, H = 180, 330
    g = H - 6
    ops = [op('tube', spine=[[30, g + 4], [34, 40]], width=16, style='groove', ribs=0.45, hi=0.7),
           op('tube', spine=[[150, g + 4], [146, 40]], width=16, style='groove', ribs=0.45, hi=0.7),
           op('form', points=box(14, 30, 166, 50), sharp=True, lo=0.2, hi=0.7)]
    ops.append(op('form', points=[[70, 60], [110, 60], [126, 150], [54, 150]], lo=0.1, hi=0.8, along=[[90, 60], [90, 150]]))
    ops.append(op('port', at=[90, 54], r=10, ribbed=True))
    ops.append(op('ball', at=[90, 158], r=8))
    ops.append(op('tube', spine=[[110, 56], [140, 140], [132, 240]], width=3, ribs=0, cap2='fray'))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def bagazo(seed):
    """A heap of bagasse, the crushed cane dried for the furnaces: a long mound combed in fibres, a fork stuck in it."""
    rnd = np.random.default_rng(seed)
    W, H = 340, 130
    g = H - 6
    mound = [[0, g], [40, g - 50], [120, g - 96], [220, g - 104], [300, g - 60], [W, g]]
    ops = [op('form', points=mound, lo=0.06, hi=0.55, along=[[0, g - 40], [W, g - 40]])]
    for k in range(40):
        x = rnd.uniform(30, W - 30)
        y = rnd.uniform(g - 90, g - 10)
        ops.append(op('outline', points=[r1([x, y]), r1([x + rnd.uniform(8, 22), y + rnd.uniform(-4, 4)])], width=0.6, weight=0.5))
    ops.append(op('tube', spine=[[236, g - 96], [270, g - 190]], width=4, ribs=0))
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def tank(seed):
    """A molasses tank on four legs, iron plates riveted in courses, a ladder up its side, a pipe off its foot: the flood round it."""
    W, H = 320, 470
    g = H - 6
    ops = []
    for x in (40, W - 40, 100, W - 100):
        ops.append(op('tube', spine=[[x, g + 4], [x, 200]], width=14, style='groove', ribs=0.4, hi=0.6))
    ops.append(op('tube', spine=[[40, g - 60], [W - 40, 260]], width=6, ribs=0))
    body = [[16, 30], [W - 16, 30], [W - 10, 210], [10, 210]]
    ops.append(op('form', points=body, sharp=True, lo=0.12, hi=0.7, along=[[W / 2, 30], [W / 2, 210]]))
    for y in (70, 120, 170):
        ops.append(op('rivets', path=[[18, y], [W - 18, y]], spacing=14, r=1.3))
    ops.append(op('form', points=[[10, 30], [W / 2, 6], [W - 10, 30]], sharp=True, lo=0.3, hi=0.8))
    ops.append(op('track', path=[[W - 30, 210], [W - 30, 30]], width=16, rung=12))
    ops.append(op('tube', spine=[[W / 2, 212], [W / 2 + 10, 300], [W - 10, 330], [W + 20, 332]], width=14, style='groove', bands=[0.5], hi=0.8))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def fence(seed):
    """A board fence round the batey, the boards uneven, one leaning out, the rails behind them."""
    rnd = np.random.default_rng(seed)
    W, H = 420, 190
    g = H - 6
    ops = [op('tube', spine=[[-4, 60], [W + 4, 64]], width=8, ribs=0), op('tube', spine=[[-4, 140], [W + 4, 138]], width=8, ribs=0)]
    x = 2
    while x < W - 10:
        w = rnd.uniform(22, 32)
        top = rnd.uniform(4, 30)
        lean = rnd.uniform(-3, 3) if rnd.uniform() > 0.12 else rnd.uniform(10, 18)
        ops.append(op('form', points=[r1([x + lean, top]), r1([x + w + lean, top + rnd.uniform(-4, 4)]), r1([x + w, g]), r1([x, g])], sharp=True, lo=0.06, hi=0.5, angle=90))
        x += w + rnd.uniform(1, 5)
    ops.append(foot(W, H))
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


#--- Name, note, drawing, and the sheet entry's extra fields.
DRAWINGS = [
    ('BP698INGENIO', 'The casa de calderas from the batey (L5): the hoist beam over the rope, the loft opening he swings into, the chimney behind.',
     lambda: facade(6981), {}),
    ('BP768ROOFGABLE', "The casa's upper body over the sugar store, down to the eave beam over the open east end he comes out by (L5): stepped, a water tank on stilts, a cathead.",
     lambda: gable(7681), {}),
    ('BP769ROOFWEST', "The ingenio's roofs out of the store's open end (L5): the floor's end, the gutter, the slope up, the ridge; dark under them.",
     lambda: roofs(7691, WALL_E, ROOF_SPLIT, ROOFW_AT), {}),
    ('BP776BACKRANGE', "The casa's back range behind the roof he climbs out onto (L5): the store's back wall turning its corner into it, stepping down east.",
     lambda: back_range(7761), {}),
    ('BP777FARRANGE', 'The range behind the long roof, further back and lighter (L5): the purging house under its lantern, a lean-to, the chimney.',
     lambda: far_range(7771), {}),
    ('BP770ROOFEAST', "The ingenio's long roof (L5): zinc patches, vent stacks on guy wires, a step down, the end over the drop into the mud.",
     lambda: roofs(7701, ROOF_SPLIT, EDGE_X, ROOFE_AT), {}),
    ('BP700INGENIODARKW', 'Inside the west end wall, closing the view while he is in the halls; the loft opening\'s daylight stacked on it.',
     lambda: dark(7001, True), {'Stack': ['BP700INGENIODARKW_1']}),
    ('BP700INGENIODARKW_1', 'The daylight in the loft opening, seen from inside.', lambda: window_light(7002, True), {}),
    ('BP701INGENIODARKE', 'Inside the east end wall, closing the view while he is in the halls; the way out\'s daylight stacked on it.',
     lambda: dark(7011, False), {'Stack': ['BP701INGENIODARKE_1']}),
    ('BP701INGENIODARKE_1', 'The daylight in the east opening, seen from inside.', lambda: window_light(7012, False), {}),
    ('BP702WALLLOW', 'The west end wall under the loft opening, its thickness: solid.', lambda: slab(7021, GROUND + 10 - SILL), {}),
    ('BP703WALLHIGH', 'The end walls over their openings, their thickness: solid.', lambda: slab(7031, 540), {}),
    ('BP704LOFTFLOOR', "A loft's floor of boards on joists, his footing.", lambda: floor(7041, 340), {}),
    ('BP705SACKS', 'Sacks of sugar stacked on the loft.', lambda: sacks(7051), {}),
    ('BP778SACKHEAP', 'A big pile of sugar sacks in the store, bonded four, three, two, one.', lambda: heap(7781), {}),
    ('BP779SACKBANK', 'A bank of sugar sacks in the store, sewn ends out, two lying on top and one on end.', lambda: bank(7791), {}),
    ('BP706FLYWHEEL', "The engine's flywheel, spun about its middle.", lambda: flywheel(7061), {'Mipmaps': True}),
    ('BP707ENGINE', 'The horizontal steam engine on its bed, governor and crank.', lambda: engine(7071), {}),
    ('BP708TRAPICHE', 'The mill: three rollers in their cheeks, the cane carrier climbing to them.', lambda: trapiche(7081), {}),
    ('BP709WAGON', 'A cane wagon of the narrow-gauge line, loaded: pushable, the step up to the gallery.', lambda: wagon(7091), {}),
    ('BP710RAILS', "The mill's narrow-gauge rails on their sleepers.", lambda: rails(7101), {}),
    ('BP711CATWALK', "A length of the mill hall's gallery floor.", lambda: catwalk(7111), {}),
    ('BP712RAILING', "The gallery's railing and hangers, behind him.", lambda: railing(7121), {}),
    ('BP1883GALLERYDECK', "The mill hall's gallery as a deck into the depth at the shutter's slant, boards on an iron girder.",
     lambda: deck(18831, GALLERY_DECK), {}),
    ('BP1884LANDINGDECK', "The landing past the first shutter, the same deck, its east end running back.", lambda: deck(18841, LANDING_DECK, True), {}),
    ('BP713TACHOS', 'One bay of the kettle battery on the boiling house floor, its fire mouths glowing.', lambda: tachos(7131), {}),
    ('BP714HORMAS', "The purging house's racks of sugar-cone moulds.", lambda: hormas(7141), {}),
    ('BP715BOCOY', 'A hogshead of sugar: cover from the watcher, the weight on the plate, the hoist\'s counterweight.', lambda: bocoy(7151), {}),
    ('BP1906WAGONBODY', "The cane wagon he pushes, without its wheels: the game turns them (BP1907WAGONWHEEL).", lambda: wagon(7091, wheels=False), {}),
    ('BP1907WAGONWHEEL', "The pushed cane wagon's wheel, turned by the ground it covers.", lambda: wagon_wheel(19071), {}),
    ('BP1908HALLLAMP', "The mill halls' lamp, from the ring its chain takes it by (the HungLamp creature).", lambda: hall_lamp(19081), {}),
    ('BP1909HALLGLOBE', "The hall lamp's lit globe, drawn behind its cage.", lambda: hall_globe(19091), {}),
    ('BP1910HALLLINK', "One length of the hall lamps' chain, tiled by the game.", lambda: hall_link(19101), {'Bleed': 'TB'}),
    ('BP716CHAIN', "The hoist's brake chain.", lambda: chain(7161), {}),
    ('BP717CAMPANA', "The ingenio's bell in its frame, in the batey.", lambda: bell(7171), {}),
    ('BP718BAGAZO', 'A heap of bagasse in the batey.', lambda: bagazo(7181), {}),
    ('BP719TANQUE', 'A molasses tank on legs, in the flood.', lambda: tank(7191), {}),
    ('BP720CERCA', 'A board fence round the batey.', lambda: fence(7201), {'Mipmaps': True}),
    ('BP721TOPE', 'The buffer at the end of the mill rails: it stops the wagon.', lambda: tope(7211), {}),
    ('BP760SHUTTER', 'A rolling iron shutter across the way through a partition (a Door that Rises), its face into the depth at the plane\'s slant.', lambda: shutter(7601), {}),
    ('BP761SHUTTERDRUM', 'The drum a shutter winds onto, over the way through, running into the depth, the coil\'s end toward him.', lambda: drum(7611), {}),
    ('BP762LEVER', "The ingenio's lever: its quadrant and foot.", lambda: lever(7621), {}),
    ('BP1917LEVERARM', "The ingenio's lever: its arm, turned on its hub by the game.", lambda: lever_arm(19171), {}),
    ('BP764PLATE', 'The iron plate in the boiling house floor that holds the second shutter up.', lambda: plate(7641), {}),
    ('BP765HOISTBOARD', "The sugar hoist's board, which he rides up to the east loft.", lambda: floor(7651, BOARD[0]), {}),
    ('BP766HOIST', "The sugar hoist's frame and sheave.", lambda: hoist(7661), {}),
    ('BP767CENTRIFUGA', 'A pair of centrifugal drums in the purging house.', lambda: centrifuge(7671), {}),
    ('BP771LAMPMAST', "An arc lamp's lattice mast at the back of the purging house, the fork its lamp turns in.", lambda: lamp_mast(7711), {}),
    ('BP772ARCLAMP', "The purging house's arc lamp, pointing down from its trunnion; turned with its beam (a Searchlight).", lambda: arc_lamp(7721), {}),
    ('BP773LOOKOUT', "The watchman's lookout over the purging house floor, the ladder up it.", lambda: lookout(7731), {}),
    ('BP774WATCHMAN', 'The watchman on his lookout, looking out over the floor.', lambda: watchman(7741), {}),
    ('BP775WATCHMANSHOUT', 'The watchman shouting, his arm thrown out: the lamps have found someone.', lambda: watchman(7741, True), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        #--- A stacked card is only a drawing its parent lays over itself, never a texture of its own.
        if not name.endswith('_1'):
            entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
