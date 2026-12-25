"""L12, La Trocha de Júcaro a Morón, 29 and 30 November 1895 (CHAPTERS_PLAN.md "L12, La Trocha de Júcaro a Morón"), drawn after Fabio's
references in E:\\DVLPMNT\\Rotonda2x4\\Temp Images\\game refs\\Cuba refs\\trocha (2026-12-08: "note there is a railroad, barracks, etc"):
- the blockhouse of the photographs: a whitewashed block with triangular loopholes, a stair up its side, a roof on posts over its
  platform and a timber atalaya on top, the sentry's lantern in its box;
- the octagonal blockhouse of the ingenio Quesada engraving: two storeys, a wide tiled roof, a cupola with its own roof;
- the barracks and the stockade of the Fuerte Central engraving: long gabled board houses behind round-topped stakes;
- the paradero's railway (Cabanellas's drawing): rails and sleepers on a low bank behind the plane, running along it and then curving
  away north into the monte (2026-12-09, Fabio: no train; then, with nothing round it, "floating in the void"), the savanna and the
  monte drawn behind it on its own tiles; a stone trinchera by it;
- the heliograph tower of the photograph, far off; the marabú the vanguard cuts; felled trunks lying on the strip; the trunk pushed
  into the ditch, its sawn end a picture of its own that turns as it rolls; the ditch going away beyond the plane, fitted to the notch
  its cut makes in the plane's far edge.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/trocha.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op, box, under
from countryside import card, plain, post, boxd, foot

#--- The blockhouse: its picture, and the lantern's hanging point in the atalaya's box (the Lantern creature's Root).
BLOCKHOUSE = (420, 540)
BLOCK_LANTERN = (214, 92)
#--- The octagonal blockhouse: its picture, and the lantern at the cupola's window.
OCTAGON = (380, 420)
OCT_LANTERN = (190, 92)
BARRACKS = (660, 250)
PALISADE = (800, 190)
TOWER = (150, 440)
TOWER_LAMP = (75, 22)
#--- The bull's-eye lantern: its picture and where it hangs from (the top of its ring).
LANTERN = (34, 58)
LANTERN_HANG = (17, 6)
TANGLE = (220, 340)
FELLED = (330, 112)
#--- The two stumps left on the strip: their pictures.
STUMP, STUMP_B = (170, 130), (150, 112)
#--- The ditch going away from him beyond the plane, filling the notch its cut makes in the plane's far edge: placed at DITCH_FAR_AT in
#--- the world, its foot traced from the tread's own far edge there (relief.edges over L12's plan), so it sits in the notch exactly.
DITCH_FAR_AT, DITCH_FAR = (13390, 430), (128, 128)
DITCH_PIECE = 8
#--- The military railway behind the plane: a straight stretch that repeats along it, and the stretch that curves away north into the
#--- depth into the monte. Both share the picture's height and the rails' heights; RAIL_NORTH is where the curve's line goes off in it.
RAIL_STRAIGHT = (800, 250)
RAIL_CURVE = (560, 250)
RAIL_NORTH = 470
#--- The railway's land going on east past the curve with no track (2026-12-09, Fabio: it ended in a cut edge "that should extend more ...
#--- more connected to the player plane and the farther backgrounds"): a plain stretch that repeats, then one sinking into the plane.
RAIL_FIELD = (800, 250)
#--- The trunk for the ditch: seen end on, lying straight into the depth as the ditch does (2026-12-09, Fabio: the two "should be
#--- parallel"), its body going up the picture from the sawn near end, a disc of LOG_R round LOG_END drawn apart (BP1618LOGEND) and
#--- turned by the game as the trunk rolls (the pushable's Wheel); LOG_REACH up to the far end's middle, LOG_RF its radius there.
LOG = (160, 224)
LOG_END, LOG_R, LOG_RF, LOG_REACH = (80, 170), 50, 46, 104
#--- x, y, width, height in the picture: what is pushed and stood on, the trunk across at the middle of its length, so his line runs
#--- through its middle and the near end lies in front of it on the near half of the plane (2026-12-09, Fabio: it lay "too to the north").
LOG_BOX = [36, LOG_END[1] - LOG_REACH // 2 + (LOG_R + LOG_RF) // 2 - 100, 88, 100]
#--- The disc's own picture: the disc and a margin, its middle where the game turns it.
LOG_DISC = 2 * LOG_R + 4
#--- The bark unwrapped (the pushable's Skin): once round the trunk across it, near end at its foot, far end at its top. The game lays it
#--- on the body as a mesh turned with the Wheel and lit by a light that stays (2026-12-09, Fabio: a grey layer "stays still. Looks bad").
LOG_SKIN = (512, 256)
TRINCHERA = (420, 96)


def stair(x0, y0, x1, y1, n):
    """A plank stair up a wall's side: the stringer and its treads."""
    ops = [op('tube', spine=[[x0, y0], [x1, y1]], width=7, ribs=0), op('tube', spine=[[x0 + 12, y0], [x1 + 12, y1]], width=6, ribs=0)]
    for k in range(1, n):
        t = k / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        ops.append(op('outline', points=[[x - 2, y], [x + 16, y]], closed=False, width=2.0, weight=1.0))
    return ops


def loophole(x, y, w, h):
    """An aspillera as the photographs have them: a tall triangle point up, dark inside, its lit edge west."""
    return [op('form', points=[[x, y + h], [x + w / 2, y], [x + w, y + h]], sharp=True, lo=0.7, hi=1.0, passes=3, width=1.2),
            op('scribble', region=[[x + 2, y + h - 1], [x + w / 2, y + 6], [x + w - 2, y + h - 1]], density=0.8)]


def blockhouse(seed):
    """The blockhouse of the photographs: the whitewashed block, its east side going back in shade, triangular loopholes along it, the
    stair up its west side; the roof on posts over the platform; the atalaya on four braced legs, its board box and little roof, the
    lantern hanging in the box's open window. A socket where the legs meet the platform. Three cards: whitewash, timber, zinc."""
    rnd = np.random.default_rng(seed)
    W, H = BLOCKHOUSE
    x0, x1, top, base, side = 70, 330, 330, H - 6, 56
    wash = [op('wall', points=[[x1, top], [x1 + side, top - 14], [x1 + side, base - 14], [x1, base]], grain=0, lo=0.25, hi=0.6),
            op('wall', points=box(x0, top, x1, base), grain=0, lo=0.02, hi=0.3)]
    for k in range(7):
        wash += loophole(x0 + 18 + k * 35, top + 34, 18, 58)
    for k in range(2):
        wash += loophole(x1 + 14 + k * 22, top + 26 - k * 5, 12, 50)
    #--- Lime flaking off the foot, and rain stains down from the platform's edge.
    for _ in range(9):
        sx = rnd.uniform(x0 + 6, x1 - 10)
        wash.append(op('hatch', region=[[sx, top + 4], [sx + 6, top + 4], [sx + 4, top + rnd.uniform(30, 70)], [sx + 1, top + rnd.uniform(30, 70)]], lo=0.1,
                       hi=0.35, angle=90, spacing=2.4))
    wash.append(op('hatch', region=box(x0, base - 26, x1 + side, base), lo=0.15, hi=0.5, angle=20, spacing=2.6))
    wash.append(under(x0, x1 + side, top, 26, hi=0.8))
    wood = stair(x0 - 52, base - 2, x0 - 4, top + 4, 12)
    #--- The platform's roof on its posts, and the atalaya's legs going up through it to the box.
    ey, ry = top - 74, top - 112
    for x in (x0 + 8, x0 + 120, x1 - 40, x1 + side - 8):
        wood.append(post(x, ey + 6, top + 2 if x < x1 else top - 10, w=9))
    lx0, lx1, box_bot, box_top = 176, 252, 140, 70
    for a, b in ((lx0, lx0 + 14), (lx1, lx1 - 14)):
        wood.append(op('tube', spine=[[a, ry + 10], [b, box_bot]], width=9, ribs=0.5, style='groove', hi=0.8))
    for y0, y1 in ((ry + 6, (ry + box_bot) / 2), ((ry + box_bot) / 2, box_bot + 4)):
        wood.append(op('outline', points=[[lx0 + 4, y0], [lx1 - 8, y1]], closed=False, width=2.2, weight=1.0))
        wood.append(op('outline', points=[[lx1 - 4, y0], [lx0 + 8, y1]], closed=False, width=2.2, weight=1.0))
    wood.append(op('port', at=[(lx0 + lx1) / 2, ry - 4], r=9, ribbed=True))
    #--- The box: boards below, the window band open and dark, the lantern's hook in it.
    bx0, bx1 = lx0 - 6, lx1 + 6
    wood += [op('wall', points=box(bx0, box_top + 34, bx1, box_bot), grain=90),
             op('courses', points=box(bx0, box_top + 34, bx1, box_bot), course=8, angle=90, joints=False, weight=0.6, block=90),
             op('hatch', region=boxd(bx0 + 4, box_top + 4, bx1 - 4, box_top + 34), lo=0.8, hi=1.0, passes=4, spacing=2.0),
             post(bx0 + 2, box_top, box_bot, w=6), post(bx1 - 2, box_top, box_bot, w=6), post((bx0 + bx1) / 2, box_top, box_top + 34, w=4)]
    zinc = [op('form', points=[[x0 - 30, ey], [W - 16, ey - 10], [W - 40, ry], [x0 + 40, ry + 6]], sharp=True, lo=0.1, hi=0.55, angle=88),
            op('courses', points=[[x0 - 30, ey], [W - 16, ey - 10], [W - 40, ry], [x0 + 40, ry + 6]], course=9, angle=88, joints=False, weight=0.5, block=90),
            under(x0 - 20, W - 20, ey, 18, hi=0.9),
            op('form', points=[[bx0 - 18, box_top + 2], [bx1 + 18, box_top - 2], [(bx0 + bx1) / 2 + 4, box_top - 40]], sharp=True, lo=0.12, hi=0.6, angle=70),
            under(bx0 - 14, bx1 + 14, box_top, 14, hi=0.9)]
    wash += foot(W, H)
    return [card(W, H, seed, 'papel', wash), card(W, H, seed + 1, 'bark', wood), card(W, H, seed + 2, 'gris', zinc)]


def octagon(seed):
    """The octagonal blockhouse of the Quesada engraving: three faces seen, the west one lit, the east one in shade, slit loopholes in two
    rows; the wide tiled roof; the cupola of boards with its open band, the lantern in it, and its steep tiled cap."""
    W, H = OCTAGON
    base, top = H - 6, 210
    faces = [(60, 130, 0.0, 0.25), (130, 250, 0.02, 0.3), (250, 320, 0.25, 0.62)]
    wash = []
    for xa, xb, lo, hi in faces:
        wash.append(op('wall', points=[[xa, top + (4 if xa == 60 else 0)], [xb, top + (4 if xb == 320 else 0)], [xb, base], [xa, base]], grain=0, lo=lo, hi=hi))
        n = max(2, int((xb - xa) / 26))
        for k in range(n):
            x = xa + (xb - xa) * (k + 0.5) / n
            for y in (top + 44, top + 124):
                wash.append(op('form', points=[[x - 2, y], [x + 2, y], [x + 2, y + 34], [x - 2, y + 34]], sharp=True, lo=0.8, hi=1.0, passes=3, width=0.8))
    wash += [under(60, 320, top, 30, hi=0.9), op('hatch', region=box(60, base - 22, 320, base), lo=0.15, hi=0.45, angle=20, spacing=2.6)] + foot(W, H)
    tiles = [op('tiles', points=[[18, top + 8], [W - 18, top + 8], [258, 128], [122, 128]], width=11, hi=0.75),
             op('tiles', points=[[120, 66], [260, 66], [190, 12]], width=9, hi=0.75),
             under(130, 250, 66, 12, hi=0.9)]
    wood = [op('wall', points=box(132, 70, 248, 130), grain=90), op('courses', points=box(132, 70, 248, 130), course=7, angle=90, joints=False, weight=0.6, block=90),
            op('hatch', region=boxd(140, 76, 240, 104), lo=0.8, hi=1.0, passes=4, spacing=2.0)]
    for x in (140, 176, 204, 240):
        wood.append(post(x, 72, 104, w=5))
    return [card(W, H, seed, 'papel', wash), card(W, H, seed + 1, 'bark', wood), card(W, H, seed + 2, 'brickcut', tiles)]


def barracks(seed):
    """A barracks of the Fuerte Central engraving: a long board house under a corrugated roof, its gable end west going back, small dark
    windows along it, the ridge frayed like a cut hose at its east end."""
    W, H = BARRACKS
    x0, x1, eave, base, ridge = 90, 640, 140, H - 6, 64
    boards = [op('wall', points=[[x0, eave], [x0 - 70, eave - 12], [x0 - 70, base - 10], [x0, base]], grain=90, lo=0.08, hi=0.35),
              op('courses', points=[[x0, eave], [x0 - 70, eave - 12], [x0 - 70, base - 10], [x0, base]], course=9, angle=90, joints=False, weight=0.6, block=90),
              op('form', points=[[x0 - 70, eave - 12], [x0 - 36, ridge + 4], [x0, eave]], sharp=True, lo=0.08, hi=0.4, angle=90),
              op('wall', points=box(x0, eave, x1, base), grain=90, lo=0.15, hi=0.45),
              op('courses', points=box(x0, eave, x1, base), course=10, angle=90, joints=False, weight=0.6, block=90)]
    for k in range(6):
        x = x0 + 40 + k * 88
        boards += [op('hatch', region=boxd(x, eave + 30, x + 28, eave + 62), lo=0.8, hi=1.0, passes=4, spacing=2.0)]
    boards += [under(x0, x1, eave, 26, hi=0.95)] + foot(W, H)
    zinc = [op('form', points=[[x0 - 74, eave - 10], [x0 - 36, ridge], [x1 - 8, ridge], [x1 + 10, eave + 4], [x0, eave + 4]], sharp=True, lo=0.12, hi=0.6, angle=86),
            op('courses', points=[[x0, ridge], [x1 - 8, ridge], [x1 + 10, eave + 4], [x0, eave + 4]], course=7, angle=86, joints=False, weight=0.55, block=90),
            op('tube', spine=[[x0 - 36, ridge], [x1 - 4, ridge - 1]], width=6, ribs=0.4, style='groove', hi=0.8, cap2='fray')]
    return [card(W, H, seed, 'snag', boards), card(W, H, seed + 1, 'gris', zinc)]


def palisade(seed):
    """The estacada: stakes with round tops side by side, a little uneven, two rails behind them; it repeats, a stake whole at each edge."""
    rnd = np.random.default_rng(seed)
    W, H = PALISADE
    ops = [op('tube', spine=[[0, 70], [W, 68]], width=6, ribs=0), op('tube', spine=[[0, 150], [W, 152]], width=6, ribs=0)]
    x = 2
    while x < W - 4:
        w = rnd.uniform(15, 21)
        t = rnd.uniform(4, 22)
        r = w / 2
        pts = [[x, H - 2], [x, t + r]] + [r1([x + r - r * np.cos(a), t + r - r * np.sin(a)]) for a in np.linspace(0.3, np.pi - 0.3, 5)] + [[x + w, t + r], [x + w, H - 2]]
        ops.append(op('form', points=pts, lo=0.06, hi=0.6, passes=2, angle=88, width=1.1))
        x += w + rnd.uniform(0.5, 2.5)
    ops.append(op('scribble', region=[[0, H - 14], [W, H - 14], [W, H], [0, H]], density=0.5))
    return [card(W, H, seed, 'snag', ops)]


def tower(seed):
    """The heliograph tower far off: four storeys of timber legs and braces with a balcony at each, on a masonry foot, a box at the top
    where the lamp signals at night."""
    W, H = TOWER
    foot_top = H - 60
    wash = [op('wall', points=box(30, foot_top, 120, H - 4), grain=0, lo=0.05, hi=0.4)]
    wood = []
    levels = [foot_top, 300, 210, 130, 56]
    for i in range(4):
        y0, y1 = levels[i], levels[i + 1]
        a0, a1 = 42 + i * 5, 108 - i * 5
        b0, b1 = 42 + (i + 1) * 5, 108 - (i + 1) * 5
        wood += [op('tube', spine=[[a0, y0], [b0, y1]], width=4, ribs=0), op('tube', spine=[[a1, y0], [b1, y1]], width=4, ribs=0),
                 op('outline', points=[[a0, y0], [b1, y1]], closed=False, width=1.2), op('outline', points=[[a1, y0], [b0, y1]], closed=False, width=1.2),
                 op('form', points=[[b0 - 12, y1], [b1 + 12, y1], [b1 + 12, y1 + 9], [b0 - 12, y1 + 9]], sharp=True, lo=0.3, hi=0.8, passes=2, width=0.8)]
    wood += [op('form', points=box(52, 18, 98, 56), sharp=True, lo=0.25, hi=0.7), op('form', points=[[46, 20], [104, 20], [75, 4]], sharp=True, lo=0.3, hi=0.8)]
    return [card(W, H, seed, 'papel', wash), card(W, H, seed + 1, 'bark', wood)]


def lantern(seed):
    """The sentry's linterna sorda: a tin body with a chimney and cap, the ring it hangs by, the round lens to the front (down)."""
    W, H = LANTERN
    tin = [op('form', points=[[8, 24], [26, 24], [27, 48], [7, 48]], sharp=True, lo=0.25, hi=0.7, angle=90),
           op('form', points=[[12, 16], [22, 16], [24, 24], [10, 24]], sharp=True, lo=0.4, hi=0.85),
           op('outline', points=[[13, 16], [17, 7], [21, 16]], closed=False, width=1.6),
           op('ball', at=[17, 48], r=6)]
    return [card(W, H, seed, 'gris', tin)]


def tangle(seed):
    """The marabú grown over the old path, with bejucos through it: crooked thorny stems crossing, their thorns, the vines looping over
    them, dark inside; a ribbed conduit grown through it."""
    rnd = np.random.default_rng(seed)
    W, H = TANGLE
    rim = [[14, H - 2]]
    for a in np.linspace(np.pi * 0.98, np.pi * 0.02, 26):
        r = rnd.uniform(0.62, 1.0)
        rim.append(r1([W / 2 + (W / 2 - 14) * np.cos(a) * r, H - 10 - (H - 30) * np.sin(a) * r]))
    rim.append([W - 14, H - 2])
    ops = [op('form', points=rim, lo=0.45, hi=0.95, passes=3, width=1.2, sharp=True),
           op('scribble', region=[[30, H - 6], [40, 90], [100, 50], [170, 90], [180, H - 6]], density=1.0)]
    for _ in range(16):
        a = [rnd.uniform(10, W - 10), rnd.uniform(H - 30, H)]
        b = [rnd.uniform(10, W - 10), rnd.uniform(10, 90)]
        mid = [(a[0] + b[0]) / 2 + rnd.uniform(-30, 30), (a[1] + b[1]) / 2]
        ops.append(op('tube', spine=[r1(a), r1(mid), r1(b)], width=[5, 2], ribs=0, hi=0.7))
        for t in np.linspace(0.2, 0.9, 4):
            p = np.array(a) * (1 - t) + np.array(b) * t
            s = rnd.choice([-1, 1])
            ops.append(op('outline', points=[r1(p), r1(p + [s * 7, -5])], closed=False, width=1.0))
    for _ in range(5):
        y = rnd.uniform(30, 150)
        ops.append(op('tube', spine=[[0, y], [W * 0.3, y - rnd.uniform(-30, 30)], [W * 0.7, y + rnd.uniform(-30, 30)], [W, y + rnd.uniform(-20, 20)]],
                      width=3, ribs=0, hi=0.6))
    ops.append(op('tube', spine=[[20, 170], [100, 140], [180, 176]], width=[10, 6], style='groove', ribs=0.5, hi=0.8, cap2='fray'))
    return [card(W, H, seed, 'leafdark', ops)]


def _wobble(rnd, pts, s=0.8):
    return [r1([x + rnd.normal(0, s), y + rnd.normal(0, s)]) for x, y in pts]


def _splinters(rnd, base, out, n, length, spread):
    """Torn wood standing off a break: n jagged slivers from the line base, pointing along out, each a narrow sharp shape."""
    a, b = np.array(base[0], float), np.array(base[1], float)
    o = np.array(out, float) / np.linalg.norm(out)
    side = (b - a) / max(1e-6, np.linalg.norm(b - a))
    shapes = []
    for t in np.sort(rnd.uniform(0.05, 0.95, n)):
        p = a + (b - a) * t
        w = rnd.uniform(2.5, 5.0)
        tip = p + o * rnd.uniform(*length) + side * rnd.uniform(-spread, spread)
        shapes.append(r1s([p - side * w, p - side * w * 0.3 + o * 2, tip, p + side * w * 0.4 + o * 1.5, p + side * w]))
    return shapes


def felled(seed):
    """A trunk felled with the axe in clearing the strip and left lying along it: bark in long fissures and plates shaded round (lit on
    top from the upper left, the core shadow under its middle, light bounced back at its foot), a strip of bark torn off showing the
    wood, the butt chopped to a faceted point with its rings and checks, the crown end broken off in splinters with the stubs of its
    limbs, a bejuco wound round it, a ribbed knot, its shadow scribbled on the earth and grass come up along it."""
    rnd = np.random.default_rng(seed)
    W, H = FELLED
    x0, x1, cy = 34, W - 40, 60
    r0, r1_ = 22, 29

    def rad(x):
        return r0 + (r1_ - r0) * (x - x0) / (x1 - x0)

    xs = np.linspace(x0, x1, 22)
    top = [[x, cy - rad(x) + rnd.normal(0, 0.9)] for x in xs]
    bot = [[x, cy + rad(x) + rnd.normal(0, 0.7)] for x in xs]
    #--- The butt chopped from both sides to a blunt wedge: its two facets meet in a ridge a little past the body's end.
    ridge = [x1 + 22, cy - 2]
    butt = [[x1 + 6, cy - rad(x1) + 3], [x1 + 18, cy - 12], ridge, [x1 + 16, cy + 12], [x1 + 4, cy + rad(x1) - 2]]
    #--- The crown end broken off: a ragged edge.
    brk = [[x0 + rnd.uniform(-5, 5), cy + v * r0] for v in np.linspace(1, -1, 7)]
    body = _wobble(rnd, top) + r1s(butt) + _wobble(rnd, bot[::-1]) + r1s(brk)
    spine = [[x0, cy], [(x0 + x1) / 2, cy + 1], [x1, cy]]
    bark = [op('scribble', region=r1s([[x0 - 4, cy + r0 - 2], [x1 + 24, cy + r1_ - 4], [x1 + 40, cy + r1_ + 8], [W * 0.6, cy + r1_ + 14], [x0 + 20, cy + r0 + 12],
                                       [x0 - 12, cy + r0 + 6]]), density=0.7),
            op('shadow', points=r1s([[x0 - 10, cy + r0 - 4], [x1 + 30, cy + r1_ - 6], [x1 + 46, cy + r1_ + 20], [x0 - 4, cy + r0 + 18]]),
               edge=r1s([[x0 - 10, cy + r0 + 2], [x1 + 30, cy + r1_ + 2]]), reach=14, hi=0.75)]
    #--- A limb lying broken off behind it, then the stubs of the limbs still on it, back to front.
    bark.append(op('tube', spine=r1s([[x0 + 30, cy - 14], [x0 - 6, cy - 34], [6, cy - 40]]), width=[11, 6], style='groove', ribs=0.4, hi=0.75, cap2='fray'))
    bark.append(op('form', points=body, along=spine, lo=0.06, hi=0.6, rim=0.4, passes=3, width=2.0))
    #--- The fissures down the bark, closer toward its top and foot where the round turns away; the lower ones heavier, in the shade.
    for v in (-0.86, -0.7, -0.5, -0.27, -0.03, 0.2, 0.42, 0.62, 0.8, 0.92):
        y = [cy + v * rad(x) for x in xs]
        k0, k1 = int(rnd.integers(0, 3)), int(rnd.integers(19, 22))
        pts = [r1([x + rnd.normal(0, 1.2), yy + rnd.normal(0, 0.9)]) for x, yy in zip(xs[k0:k1], y[k0:k1])]
        w = 0.8 + 0.6 * (v + 1) / 2
        bark.append(op('outline', points=pts, closed=False, width=round(w, 2), weight=round(0.45 + 0.45 * (v + 1) / 2, 2)))
    #--- The bark's checking: short cracks across its plates, between the fissures.
    for _ in range(46):
        x = rnd.uniform(x0 + 10, x1 - 8)
        v = rnd.uniform(-0.8, 0.85)
        y = cy + v * rad(x)
        bark.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(-2, 2), y + rnd.uniform(4, 9) * (1 - abs(v))]]), closed=False, width=0.8, weight=0.55))
    #--- The core shadow along its underside and the light bounced back at the foot, worked over the round.
    bark.append(op('hatch', region=r1s([[x, cy + 0.25 * rad(x)] for x in xs] + [[x, cy + 0.86 * rad(x)] for x in xs[::-1]]), along=spine, lo=0.2, hi=0.45, passes=1))
    bark.append(op('shadow', points=r1s([[x, cy - rad(x)] for x in xs] + [[x, cy - rad(x) + 16] for x in xs[::-1]]),
                   edge=r1s([[x, cy - rad(x) - 2] for x in xs]), reach=4, hi=0.25))
    #--- The stubs: one sawn short, one snapped and splintered; the knot, ribbed, where a limb was.
    bark.append(op('tube', spine=r1s([[x0 + 108, cy - 16], [x0 + 96, cy - 36], [x0 + 90, cy - 44]]), width=[11, 8], style='groove', ribs=0.3, hi=0.8,
                   cap2='fray'))
    bark.append(op('tube', spine=r1s([[x0 + 190, cy - 22], [x0 + 204, cy - 40]]), width=[10, 9], style='groove', ribs=0.3, hi=0.8))
    bark.append(op('port', at=r1([x0 + 150, cy + 10]), r=7, ribbed=True))
    #--- The bejuco: wound twice round it, under at the foot and over the top, its leaves on a card of their own.
    vine = []
    for k in range(2):
        a = x0 + 46 + k * 92
        vine.append(r1s([[a - 18, cy + rad(a) + 6], [a - 6, cy + 0.2 * rad(a)], [a + 6, cy - 0.7 * rad(a)], [a + 16, cy - rad(a) - 1]]))
    for v in vine:
        bark.append(op('outline', points=v, closed=False, width=2.2, weight=1.0, shade=0.7))
    bark.append(op('outline', points=r1s([[vine[0][-1][0], vine[0][-1][1]], [vine[0][-1][0] + 40, cy - r0 - 8], [vine[1][0][0] + 6, cy + 8]]),
                   closed=False, width=1.3, weight=0.8))
    #--- Grass come up along its foot, in front of it.
    for a, b in ((x0 - 16, x0 + 60), (x0 + 130, x0 + 170), (x1 - 30, W - 6)):
        bark.append(op('grass', line=r1s([[a, cy + rad(a) + 8], [b, cy + rad(b) + 9]]), spacing=[12, 30], clump=[2, 5], height=[7, 16], lean=0.35))
    #--- The wood: the butt's two chopped facets, the near one lit, the far one in shade, the axe's bites across them, the rings and a
    #--- check run out from the pith; the torn strip of bark along the top; the break at the crown end and its splinters.
    wood = [op('form', points=r1s(butt[:3] + [[x1 + 2, cy - 2]]), lo=0.05, hi=0.35, passes=2, width=1.2, angle=20, sharp=True),
            op('form', points=r1s(butt[2:] + [[x1 + 2, cy - 2]]), lo=0.45, hi=0.8, passes=2, width=1.4, angle=150, sharp=True)]
    for t in (0.3, 0.55, 0.8):
        a, b = np.array(butt[0], float), np.array(ridge, float)
        p = a + (b - a) * t
        wood.append(op('outline', points=r1s([p + [-3, -5], p + [2, 6]]), closed=False, width=1.0, weight=0.8))
    for s in (6, 11, 16):
        wood.append(op('outline', points=r1s([[x1 + 4 + s * 0.5, cy - 2 - s], [x1 + 8 + s * 0.6, cy - 2], [x1 + 4 + s * 0.5, cy - 2 + s]]),
                       closed=False, width=0.7, weight=0.5))
    wood.append(op('outline', points=r1s([[x1 + 4, cy - 1], [x1 + 14, cy + 1], [x1 + 19, cy - 1]]), closed=False, width=1.3, weight=1.0))
    strip = r1s([[x0 + 124, cy - rad(x0 + 124) + 3], [x0 + 138, cy - rad(x0 + 138) + 1], [x0 + 160, cy - rad(x0 + 160) + 2], [x0 + 176, cy - rad(x0 + 176) + 1],
                 [x0 + 190, cy - rad(x0 + 190) + 4], [x0 + 178, cy - rad(x0 + 178) + 8], [x0 + 156, cy - rad(x0 + 156) + 10],
                 [x0 + 134, cy - rad(x0 + 134) + 7]])
    wood.append(op('form', points=strip, along=[[x0 + 120, cy - rad(x0 + 120) + 5], [x0 + 196, cy - rad(x0 + 196) + 5]], lo=0.15, hi=0.45, passes=2,
                   width=1.3, fine=True))
    wood.append(op('shadow', points=strip, edge=strip[-4:], reach=4, hi=0.7))
    for k in range(5):
        y = cy - rad(x0 + 157) + 4 + k * 1.3
        wood.append(op('outline', points=r1s([[x0 + 132 + 3 * k, y + rnd.normal(0, 0.4)], [x0 + 157, y + rnd.normal(0, 0.6)], [x0 + 182 - 2 * k, y + rnd.normal(0, 0.4)]]),
                       closed=False, width=0.6, weight=0.45))
    end = r1s([[x0 + 7, cy - r0 + 1], [x0 + 1, cy - r0 * 0.4], [x0 + 6, cy + 2], [x0 - 1, cy + r0 * 0.5], [x0 + 5, cy + r0 - 1], [x0 - 7, cy + r0 * 0.6],
               [x0 - 9, cy - r0 * 0.5]])
    wood.append(op('form', points=end, lo=0.1, hi=0.6, passes=2, width=1.2, angle=10))
    for s in _splinters(rnd, [[x0 - 4, cy - r0 + 4], [x0 - 4, cy + r0 - 4]], [-1, -0.15], 6, (8, 20), 4):
        wood.append(op('form', points=s, lo=0.08, hi=0.55, passes=2, width=1.0, angle=0, sharp=True))
    leaves = []
    for v in vine:
        for (ax, ay), (bx, by) in zip(v[:-1], v[1:]):
            mx, my = (ax + bx) / 2, (ay + by) / 2
            d = rnd.choice([-1, 1])
            leaf = r1s([[mx, my], [mx + d * 5, my - 5], [mx + d * 11, my - 4], [mx + d * 7, my + 1]])
            leaves.append(op('form', points=leaf, along=[leaf[0], leaf[2]], lo=0.2, hi=0.8, passes=2, width=1.0))
    return [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood), card(W, H, seed + 2, 'leafdark', leaves)]


def stump(seed, W, H, lean=0.0, sprout=True):
    """A stump left on the strip: chopped by the axe, so its top is two faces stepped where the tree broke, a sliver of torn wood
    standing at the step, the rings and checks on the lower face; bark fissured down it, shaded round (lit on the west, dark on the
    east), flaring into roots that go into the earth, one of them a ribbed conduit; its shadow scribbled to the east; a sprout of new
    leaves out of its side, grass round its foot."""
    rnd = np.random.default_rng(seed)
    cx, rx, top = W * 0.46, W * 0.3, H * 0.3
    ry = rx * 0.32
    foot = H - 12
    #--- The body: straight-ish sides from the face down, flaring into the roots at the foot.
    west = [[cx - rx + rnd.normal(0, 0.8) + lean * (t - 1) * 8, top + (foot - 18 - top) * t] for t in np.linspace(0, 1, 6)]
    east = [[cx + rx + rnd.normal(0, 0.8) + lean * (t - 1) * 8, top + (foot - 18 - top) * t] for t in np.linspace(1, 0, 6)]
    flare = r1s([[cx - rx - 10, foot - 6], [cx - rx - 26, foot + 2], [cx - rx - 8, foot + 4], [cx, foot + 6], [cx + rx + 10, foot + 4],
                 [cx + rx + 30, foot + 2], [cx + rx + 12, foot - 6]])
    face = [[cx + rx * np.cos(a), top + ry * np.sin(a)] for a in np.linspace(0, -np.pi, 12)]
    body = r1s(west) + flare + r1s(east) + r1s(face[1:-1])
    bark = [op('scribble', region=r1s([[cx, foot - 4], [cx + rx + 40, foot - 6], [W - 2, foot + 4], [W - 8, H - 1], [cx - rx, H - 1], [cx - rx - 20, foot + 2]]),
               density=0.7),
            op('shadow', points=r1s([[cx - rx - 20, foot - 2], [W - 4, foot - 2], [W - 4, H - 1], [cx - rx - 20, H - 1]]),
               edge=r1s([[cx - rx - 20, foot + 1], [W - 4, foot + 1]]), reach=10, hi=0.85)]
    #--- The roots, out from the flare into the earth, behind the body; one a ribbed conduit going under.
    for sx, ex, ey, w in ((-0.9, -1.7, 2, 9), (0.95, 1.85, 3, 10), (0.35, 1.1, 8, 7)):
        bark.append(op('tube', spine=r1s([[cx + sx * rx, foot - 8], [cx + (sx + ex) / 2 * rx, foot - 1], [cx + ex * rx, foot + ey]]), width=[w, 3],
                       style='groove', ribs=0.4, hi=0.85))
    bark.append(op('tube', spine=r1s([[cx - 0.4 * rx, foot - 4], [cx - 1.1 * rx, foot + 6], [cx - 1.4 * rx, foot + 10]]), width=[8, 5], ribs=0.3, style='rib',
                   cap2='socket'))
    bark.append(op('form', points=body, angle=95, lo=0.06, hi=0.75, rim=0.4, passes=3, width=2.0))
    #--- Fissures down the bark, closer toward the sides where the round turns away; the east ones heavier.
    for u in (-0.92, -0.75, -0.52, -0.25, 0.02, 0.28, 0.52, 0.72, 0.88):
        x = cx + u * rx
        y0 = top + ry * np.sqrt(max(0.0, 1 - u * u)) + rnd.uniform(1, 6)
        pts = [r1([x + u * 6 * t * t + rnd.normal(0, 1.0), y0 + (foot - 10 - y0) * t]) for t in np.linspace(0, 1, 6)]
        bark.append(op('outline', points=pts, closed=False, width=round(0.9 + 0.7 * (u + 1) / 2, 2), weight=round(0.45 + 0.5 * (u + 1) / 2, 2)))
    for _ in range(26):
        u = rnd.uniform(-0.85, 0.85)
        x, y = cx + u * rx, rnd.uniform(top + ry + 4, foot - 14)
        bark.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(3, 7) * (1 - abs(u)), y + rnd.uniform(-1, 1)]]), closed=False, width=0.8, weight=0.55))
    #--- The east side's shade worked over again, and the bark's rim round the face in shadow under the face's edge.
    bark.append(op('hatch', region=r1s([[cx + 0.3 * rx, top + ry], [cx + rx, top + 2], [cx + rx + 4, foot - 16], [cx + 0.35 * rx, foot - 14]]), angle=95,
                   lo=0.35, hi=0.7, passes=2))
    rim = [[cx + (rx - 0.5) * np.cos(a), top + ry * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 25)[:-1]]
    bark.append(op('form', points=r1s(rim), lo=0.5, hi=0.8, passes=2, width=1.3))
    bark.append(op('grass', line=r1s([[cx - rx - 30, foot + 2], [cx, foot + 6], [cx + rx + 34, foot + 2]]), spacing=[8, 20], clump=[3, 7], height=[8, 18], lean=0.3))
    #--- The face: two steps, the lower lit with its rings and checks, the higher standing at the back where the tree tore, a sliver on it.
    inner = [[cx + (rx - 4) * np.cos(a), top + (ry - 2) * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 25)[:-1]]
    wood = [op('form', points=r1s(inner), lo=0.03, hi=0.25, passes=2, width=1.0, angle=8, fine=True)]
    pith = (cx + rx * 0.12, top + ry * 0.1)
    for k, f in enumerate((0.15, 0.3, 0.46, 0.62, 0.78, 0.9)):
        ring = [[pith[0] + (rx - 4) * f * np.cos(a) * (1 + 0.04 * np.sin(3 * a + k)), pith[1] + (ry - 2) * f * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 21)[:-1]]
        wood.append(op('outline', points=r1s(ring), closed=True, width=0.7, weight=0.4 + 0.05 * k))
    for a in (0.6, 2.6, 4.3):
        a += rnd.uniform(-0.3, 0.3)
        wood.append(op('outline', points=r1s([[pith[0] + (rx - 4) * t * np.cos(a), pith[1] + (ry - 2) * t * np.sin(a)] for t in np.linspace(0.1, 0.95, 4)]),
                       closed=False, width=1.3, weight=1.0))
    step = r1s([[cx - rx * 0.55, top - ry * 0.75], [cx - rx * 0.2, top - ry * 0.95 - 6], [cx + rx * 0.25, top - ry * 0.9 - 9], [cx + rx * 0.7, top - ry * 0.6 - 3],
                [cx + rx * 0.8, top - ry * 0.55], [cx + rx * 0.25, top - ry * 0.25], [cx - rx * 0.3, top - ry * 0.3]])
    wood.append(op('form', points=step, lo=0.15, hi=0.6, passes=2, width=1.3, angle=20))
    wood.append(op('shadow', points=r1s([[cx - rx * 0.6, top - ry * 0.3], [cx + rx * 0.8, top - ry * 0.5], [cx + rx * 0.8, top + ry * 0.2], [cx - rx * 0.6, top + ry * 0.3]]),
                   edge=r1s([[cx - rx * 0.3, top - ry * 0.28], [cx + rx * 0.8, top - ry * 0.52]]), reach=6, hi=0.7))
    for s in _splinters(rnd, [[cx - rx * 0.15, top - ry * 0.95 - 4], [cx + rx * 0.5, top - ry * 0.8 - 6]], [0.15, -1], 4, (8, 18), 3):
        wood.append(op('form', points=s, lo=0.1, hi=0.6, passes=2, width=1.0, angle=80, sharp=True))
    cards = [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood)]
    if sprout:
        leaves = []
        base = (cx - rx + 4, top + (foot - top) * 0.55)
        leaves.append(op('outline', points=r1s([base, [base[0] - 10, base[1] - 10], [base[0] - 14, base[1] - 22]]), closed=False, width=1.4, weight=0.9))
        for (lx, ly), d in (((base[0] - 10, base[1] - 10), -1), ((base[0] - 14, base[1] - 22), -1), ((base[0] - 6, base[1] - 4), 1)):
            leaf = r1s([[lx, ly], [lx + d * 7, ly - 6], [lx + d * 15, ly - 5], [lx + d * 9, ly + 2]])
            leaves.append(op('form', points=leaf, along=[leaf[0], leaf[2]], lo=0.15, hi=0.75, passes=2, width=1.0))
        cards.append(card(W, H, seed + 2, 'leaf', leaves))
    return cards


def notch(piece=DITCH_PIECE):
    """The plane's far edge round the ditch (or round anything in the piece given: trocha_beats.py's hollow), in world x and y, from
    the plan L12_trocha as terrain.py draws it (relief.edges)."""
    import json
    import relief
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    plan = json.load(open(os.path.join(root, 'art', 'ballpen', 'plans', 'L12_trocha.json'), encoding='utf-8'))
    W = plan['Width']
    world = [(plan['X'] + k * W + x, y) for k, p in enumerate(plan['Pieces']) for x, y in p['Line']]
    world = [q for i, q in enumerate(world) if i == 0 or q[0] > world[i - 1][0]]
    p = plan['Pieces'][piece]
    x0 = plan['X'] + piece * W
    d = p['TreadDepth']
    fd = [float(np.interp(x, [v[0] for v in d], [v[1] for v in d])) for x, _ in p['Line']]
    nd = [float(np.interp(x, [v[0] for v in d], [v[2] for v in d])) for x, _ in p['Line']]
    e = relief.edges(relief.Relief(plan['Relief']), x0, W, [tuple(v) for v in p['Line']], fd, nd, world)
    return [(x + x0, y) for x, y in e['far']]


def ditch_far(seed):
    """The ditch going away beyond the plane, in the notch its cut makes in the plane's far edge: its floor narrowing into the depth
    with water lying along it, its west wall lit, the embankment's flank going away in shade on the east, grass along the west lip."""
    rnd = np.random.default_rng(seed)
    W, H = DITCH_FAR
    ox, oy = DITCH_FAR_AT
    far = [(x - ox, y - oy) for x, y in notch() if ox + 6 <= x <= ox + W - 6 and y >= oy + 8]
    #--- Where the floor runs, and where the walls stand, along the far edge.
    floor_y = max(y for _, y in far)
    flat = [x for x, y in far if y > floor_y - 4]
    fa, fb = min(flat), max(flat)
    west = far[0]
    east = far[-1]
    vp = (fa + (fb - fa) * 0.7, west[1] - 4)
    top = [list(west)] + [r1([west[0] + (vp[0] - west[0]) * t, west[1] - 3 * t + rnd.uniform(-1, 1)]) for t in np.linspace(0.2, 1.0, 5)]
    top += [r1([vp[0] + (east[0] - vp[0]) * t, vp[1] + (east[1] - vp[1]) * t ** 1.6]) for t in np.linspace(0.25, 1.0, 4)]
    region = top + [r1(q) for q in reversed(far)]
    ops = [op('form', points=region, lo=0.15, hi=0.5, passes=2, width=0.9, angle=80)]
    #--- The west wall going away, lit; the east flank, the embankment's, in shade; the floor between them, dark, narrowing.
    #--- The lines from the near ends to where they meet a little bowed and broken, as earth's are.
    def run(a, b, bow):
        return [r1([a[0] + (b[0] - a[0]) * t + bow * np.sin(np.pi * t) + rnd.normal(0, 0.6), a[1] + (b[1] - a[1]) * t]) for t in np.linspace(0, 1, 7)]
    ops.append(op('form', points=run(west, vp, 0)[:-1] + run(vp, (fa, floor_y), -3) + [r1(q) for q in far if q[0] < fa][::-1], lo=0.02, hi=0.3, passes=2,
                  width=0.4, angle=70))
    ops.append(op('form', points=[r1(vp)] + [r1(q) for q in top if q[0] > vp[0]] + [r1(q) for q in reversed(far) if q[0] >= fb] + run((fb, floor_y), vp, 3)[:-1],
                  lo=0.5, hi=0.95, passes=3, width=0.4, angle=96))
    ops.append(op('form', points=run((fa, floor_y), vp, -3)[:-1] + run(vp, (fb, floor_y), 3), lo=0.55, hi=0.9, passes=2, width=0.4, angle=0))
    #--- Water lying along the floor, a pale thread narrowing away.
    ops.append(op('outline', points=[r1([(fa + fb) / 2 + 4, floor_y - 3]), r1([vp[0] + 0.3 * ((fa + fb) / 2 - vp[0]), vp[1] + 0.3 * (floor_y - vp[1])]), r1(vp)],
                  closed=False, width=1.1, weight=0.5))
    ops.append(op('grass', line=[list(top[0]), list(top[4])], spacing=[6, 14], clump=[3, 6], height=[5, 11]))
    return [card(W, H, seed, 'umber', ops)]


#--- The railway's ground: Z is depth in px of lateral size at Z0, the bed's middle; y falls toward the horizon as Z0/Z.
HORIZON, DROP, Z0, GAUGE = 108, 104, 400.0, 36.0
#--- Where the line going north goes into the monte, and the monte's depth along it (2026-12-09, Fabio: run to the horizon with nothing
#--- round it, the curve "seems like it is floating in the void"): the track ends in the trees, never on the horizon.
Z_END, MONTE = 2500.0, (1900.0, 3400.0)
BED, TIE, BANK = 1.15 * GAUGE, 0.8 * GAUGE, 18
#--- The telegraph poles along it: their spacing along the line (dividing the straight stretch's width) and height at Z0.
POLE_GAP, POLE_H = 200.0, 60
#--- Past this depth the line narrows toward its own line too, so the straight stretch keeps its rails level and its ties upright.
Z_LEVEL = Z0 + BED


def rail_xy(X, Z, north):
    """A point of the railway's ground in the picture: across at X, `Z` deep; narrowing toward the line going north as it goes."""
    lat = min(1.0, Z_LEVEL / Z) ** 1.5
    return [round(north + (X - north) * lat, 1), round(HORIZON + DROP * Z0 / Z, 1)]


def rail_path(x0, x1, curve):
    """The bed's middle as (X, Z, along X, along Z) samples: straight from x0, then (curve) a quarter turn north and on to the horizon."""
    pts = [(x, Z0, 1.0, 0.0) for x in np.arange(x0, x1, 6.0)] + [(x1, Z0, 1.0, 0.0)]
    if curve:
        R = RAIL_NORTH - x1
        for a in np.linspace(0, np.pi / 2, 40)[1:]:
            pts.append((x1 + R * np.sin(a), Z0 + R - R * np.cos(a), float(np.cos(a)), float(np.sin(a))))
        z = Z0 + R
        while z < Z_END:
            z *= 1.035
            pts.append((float(RAIL_NORTH), z, 0.0, 1.0))
    return pts


def fade(Z):
    """How strong the pen is that deep: whole near, thinning into the dark toward the horizon."""
    return float(np.clip(1.0 - (Z - 700) / 3800, 0.25, 1.0))


def rail_side(pts, off, north):
    """The line `off` across from the bed's middle (positive to its left, away from him while it runs along), in the picture."""
    return [rail_xy(X - tz * off, Z + tx * off, north) for X, Z, tx, tz in pts]


def chunks(seq, n):
    return [seq[i:i + n + 1] for i in range(0, len(seq) - 1, n)]


def rails(W, H, seed, x0, x1, curve):
    """The railway on its low bank, running along behind the plane, and (curve) turning north into the dark: the bank's near face, the
    ballast bed, the sleepers closer as they go, two rails fading toward the horizon. Four cards: bank, ballast, sleepers, iron."""
    rnd = np.random.default_rng(seed)
    north = RAIL_NORTH if curve else W / 2
    pts = rail_path(x0, x1, curve)
    bank, ballast, ties, iron = [], [], [], []
    #--- The bank and the bed whole as far as 1100 deep, past it the bed alone and fainter, narrowing to its point on the horizon.
    for z0, z1, f, bed in ((0, 1100, 1.0, BED), (1100, 1e9, 0.45, 0.75 * GAUGE)):
        part = [p for p in pts if z0 <= p[1] <= z1 + 40]
        if len(part) < 2:
            continue
        near, far = rail_side(part, -bed, north), rail_side(part, bed, north)
        ballast.append(op('form', points=near + far[::-1], lo=0.1 * f, hi=0.55 * f, passes=2, width=0.9 * f, angle=10, sharp=True))
        if z0 == 0:
            foot = [[x, round(y + BANK * Z0 / Z, 1)] for (x, y), (_, Z, _, _) in zip(near, part)]
            bank.append(op('form', points=near + foot[::-1], lo=0.35, hi=0.85, passes=2, width=0.8, angle=80, sharp=True))
    bank.append(op('grass', line=[[0, H - 4], [W if not curve else x1, H - 4]], spacing=[12, 26], clump=[3, 7], height=[5, 11]))
    for _ in range(int(W / 10)):
        X, Z, tx, tz = pts[int(rnd.integers(len(pts)))]
        if Z > 1600:
            continue
        a = rnd.uniform(-BED + 4, BED - 4)
        ballast.append(op('pebble', at=rail_xy(X - tz * a, Z + tx * a, north), r=round(max(0.7, 1.8 * Z0 / Z), 1)))
    #--- Sleepers: one every half gauge along the line, while they still stand apart in the picture.
    run, last, seen = 0.0, None, None
    for X, Z, tx, tz in pts:
        if last is not None:
            run += float(np.hypot(X - last[0], Z - last[1]))
        last = (X, Z)
        if run < 0.5 * GAUGE:
            continue
        run = 0.0
        at = rail_xy(X, Z, north)
        if Z > 3000 or (seen is not None and np.hypot(at[0] - seen[0], at[1] - seen[1]) < 2.2):
            break
        seen = at
        d = 0.07 * GAUGE
        quad = [rail_xy(X - tz * c + tx * e, Z + tx * c + tz * e, north) for c, e in ((-TIE, -d), (TIE, -d), (TIE, d), (-TIE, d))]
        f = fade(Z)
        ties.append(op('form', points=quad, sharp=True, lo=0.2 * f, hi=0.6 * f, passes=2, width=0.7, angle=90 if tz < 0.5 else 0))
    for side in (-0.5, 0.5):
        line = rail_side(pts, side * GAUGE, north)
        for part in chunks(list(range(len(pts))), 10):
            Zm = pts[part[0]][1]
            iron.append(op('outline', points=[line[i] for i in part], closed=False, width=round(max(0.5, 2.2 * min(1.0, Z0 / Zm)), 1), weight=round(fade(Zm), 2)))
    #--- The telegraph along the line beyond it: a pole every POLE_GAP, shorter and closer as they go, the wire sagging between them.
    poles, wire = [], []
    level_top = rail_xy(0, Z0 + BED + 10, north)[1] - POLE_H * Z0 / (Z0 + BED + 10)
    sag = 0.06 * POLE_GAP
    tops = []
    run = (x0 - POLE_GAP / 2) % POLE_GAP
    last = None
    for X, Z, tx, tz in pts:
        if last is not None:
            run += float(np.hypot(X - last[0], Z - last[1]))
        last = (X, Z)
        if run < POLE_GAP or Z > MONTE[0]:
            continue
        run -= POLE_GAP
        k = Z0 / (Z + BED + 10)
        foot = rail_xy(X - tz * (BED + 10), Z + tx * (BED + 10), north)
        top = [foot[0], round(foot[1] - POLE_H * k, 1)]
        f = fade(Z)
        poles += [op('tube', spine=[foot, top], width=round(max(0.8, 4 * k), 1), ribs=0, hi=0.8 * f),
                  op('outline', points=[[top[0] - 7 * k, top[1] + 3 * k], [top[0] + 7 * k, top[1] + 3 * k]], closed=False, width=round(max(0.5, 1.6 * k), 1), weight=f)]
        tops.append(top)
    #--- Half spans from each edge, where the straight stretch's wire hangs lowest, so the tiles meet; then pole to pole.
    edges = [([0, round(level_top + sag, 1)], [POLE_GAP / 4, round(level_top + 0.75 * sag, 1)], tops[0])]
    if not curve:
        edges.append((tops[-1], [W - POLE_GAP / 4, round(level_top + 0.75 * sag, 1)], [W, round(level_top + sag, 1)]))
    for a, b in zip(tops, tops[1:]):
        dip = sag * min(1.0, abs(b[0] - a[0]) / POLE_GAP)
        edges.append((a, [round((a[0] + b[0]) / 2, 1), round((a[1] + b[1]) / 2 + dip, 1)], b))
    for a, mid, b in edges:
        wire.append(op('outline', points=[a, mid, b], closed=False, width=0.8, weight=round(0.6 * min(1.0, 0.3 + (b[1] - HORIZON) / DROP), 2)))
    top = field_top(W, H, north, curve)
    return joined([card(W, H, seed + 6, 'moss', field(W, H, top)), card(W, H, seed, 'umber', bank), card(W, H, seed + 1, 'gris', ballast),
            card(W, H, seed + 2, 'bark', ties + poles), card(W, H, seed + 3, 'nightnear', iron + wire), card(W, H, seed + 4, 'moss', land(rnd, W, pts, north, curve)),
            card(W, H, seed + 5, 'leafdark', monte(rnd, W, north, curve, top))])


def joined(cards):
    """The railway's land goes on from picture to picture along x (its repeats, the curve, the field), so none is shaded toward a side."""
    return [dict(c, Joins='x') for c in cards]


def field_top(W, H, north, curve, sink=None):
    """How high the savanna behind the line reaches in the picture at each x, as (xs, ys): to the monte's foot all along, the same at both
    edges so the tiles meet; `sink` (from, to) in the picture lowers it from there into the plane's far edge, as the woods end."""
    xs = np.arange(0, W + 1, 4.0)
    #--- A gentle wander, whole waves across the picture so it is the same height at both edges.
    y = rail_xy(0, MONTE[0], 0)[1] + 2.5 * np.sin(2 * np.pi * 3 * xs / W) * np.sin(np.pi * xs / W) + 1.5 * np.sin(2 * np.pi * 11 * xs / W + 1.3)
    if sink:
        t = np.clip((xs - sink[0]) / (sink[1] - sink[0]), 0, 1)
        #--- Not a ruled slope: the ground falls in low swells, as land going down to a river does.
        y = y + (H - y) * (t * t * (3 - 2 * t)) + 6 * np.sin(np.pi * t) * np.sin(3 * np.pi * t)
    return xs, y


def field(W, H, top):
    """The savanna behind the line, from the monte's foot down to the bank: its grass worked upright, tufts along its far edge."""
    xs, ys = top
    #--- Its sides and foot run off the picture, so no contour is drawn where two tiles meet.
    poly = [r1([-12, ys[0]])] + [r1([x, y]) for x, y in zip(xs[::4], ys[::4])] + [r1([W + 12, ys[-1]]), [W + 12, H + 12], [-12, H + 12]]
    ops = [op('form', points=poly, sharp=True, lo=0.05, hi=0.4, passes=2, width=0.3, angle=4)]
    #--- Rows of tufts going back, smaller as they go, where the field still lies behind the track.
    for Z, hgt in ((900, (4, 8)), (1250, (3, 6)), (MONTE[0], (3, 6))):
        y = rail_xy(0, Z, 0)[1]
        line = [r1([x, max(y, yy) + 1]) for x, yy in zip(xs[::4], ys[::4]) if yy < y + 2]
        if len(line) > 2:
            ops.append(op('grass', line=line, spacing=[5, 16], clump=[2, 5], height=list(hgt)))
    return ops


def land(rnd, W, pts, north, curve):
    """The ground the line runs over: grass along both sides of its bank, and beyond it scrub and marabú standing in the savanna,
    smaller as they go."""
    import landscape as L
    ops = []
    for side in (-1, 1):
        edge = [q for q in rail_side([p for p in pts if p[1] < 1400], side * (BED + 6), north)]
        for part in chunks(edge, 14):
            if len(part) > 2:
                ops.append(op('grass', line=[r1(q) for q in part], spacing=[8, 20], clump=[2, 5], height=[3, 8]))
    for _ in range(int(W / 90)):
        Z = rnd.uniform(Z0 + BED + 120, MONTE[0])
        X = rnd.uniform(0, W)
        if curve and abs(X - north) < 40 + 30 * Z0 / Z:
            continue
        x, y = rail_xy(X, Z, north if curve else W / 2)
        k = Z0 / Z
        h = rnd.uniform(40, 80) * k
        ops += L.bush(rnd, x, y, h * rnd.uniform(1.4, 2.4), h, 0.15, 0.8 * fade(Z))
    return ops


def monte(rnd, W, north, curve, top):
    """The monte behind the savanna, which the line goes into going north: crowns heaped along the field's far edge, thickest where the
    track ends in them, none at the picture's edges so the next tile's meet them; royal palms over them; past the curve, lower as the
    woods end."""
    import landscape as L
    xs, ys = top
    ops = []
    for X in np.arange(18, W - 18, 7.0):
        reach = np.exp(-((X - north) / 200) ** 2) if curve else 0.0
        if rnd.random() > 0.55 + 0.45 * reach:
            continue
        Z = rnd.uniform(*MONTE)
        y0 = float(np.interp(X, xs, ys))
        y = y0 - (rail_xy(0, MONTE[0], 0)[1] - rail_xy(0, Z, 0)[1])
        k = Z0 / Z
        low = 1.0 - min(1.0, (y0 - rail_xy(0, MONTE[0], 0)[1]) / 80)
        h = rnd.uniform(160, 300) * k * (0.7 + 0.5 * reach) * (0.4 + 0.6 * low)
        ops += L.tree(rnd, X, y, h, lo=0.15, hi=0.85) if rnd.random() < 0.3 else L.bush(rnd, X, y, h * rnd.uniform(1.2, 2.0), h * 0.7, 0.2, 0.85)
    for X in ((north - 260, north - 90, north + 50) if curve else (rnd.uniform(120, W - 120),)):
        Z = rnd.uniform(*MONTE)
        ops += L.royal_palm(rnd, X, rail_xy(0, Z, 0)[1], 520 * Z0 / Z, rnd.uniform(-0.04, 0.04))
    return ops


def scrub(rnd, W, n, top):
    """Scrub and marabú standing in the savanna with no line to keep clear: anywhere across, smaller as they go; none over the field's top."""
    import landscape as L
    xs, ys = top
    ops = []
    for _ in range(n):
        Z = rnd.uniform(Z0 + BED + 60, MONTE[0])
        x, y = float(rnd.uniform(10, W - 10)), rail_xy(0, Z, 0)[1]
        h = rnd.uniform(40, 80) * Z0 / Z
        if y < float(np.interp(x, xs, ys)) + 3:
            continue
        ops += L.bush(rnd, x, y, h * rnd.uniform(1.4, 2.4), h, 0.15, 0.8 * fade(Z))
    return ops


def plain_field(W, H, seed, sink=None):
    """The savanna and the monte the railway runs over, going on east past its curve with no track: the field, its scrub, the woods
    behind; `sink` lowers it all into the plane's far edge toward the picture's east end. Same cards as the railway's."""
    rnd = np.random.default_rng(seed)
    top = field_top(W, H, W / 2, False, sink)
    grass = field(W, H, top) + [op('grass', line=[[0, H - 4], [W, H - 4]], spacing=[12, 26], clump=[3, 7], height=[5, 11])]
    return joined([card(W, H, seed + 6, 'moss', grass), card(W, H, seed + 4, 'moss', scrub(rnd, W, int(W / 70), top)),
                   card(W, H, seed + 5, 'leafdark', monte(rnd, W, W / 2, False, top))])


def r1s(points):
    return [r1(p) for p in points]


def _ring(c, r, rnd, n=40, rough=0.04):
    """A ring round c of radius r, a little out of round, as wood grows."""
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    k = 1 + rough * (np.sin(3 * a + rnd.uniform(0, 6.3)) * 0.6 + np.sin(7 * a + rnd.uniform(0, 6.3)) * 0.4)
    return [r1([c[0] + r * k[i] * np.cos(a[i]), c[1] + r * k[i] * np.sin(a[i])]) for i in range(n)]


def _log_at(phi, t):
    """Where the bark at angle phi round the trunk (0 its top, growing toward the east side) lies in the picture, t of the way from
    the near end to the far one."""
    cx, cy = LOG_END
    r = LOG_R + (LOG_RF - LOG_R) * t
    return np.array([cx + r * np.sin(phi), cy - LOG_REACH * t - r * np.cos(phi)])


def log(seed):
    """A felled trunk lying straight into the depth, seen end on from over the plane: only what stays still as it rolls, its contour down
    both sides and round the far end, heavier on the east. Its bark is the Skin the game lays under this as it turns, lit there, and its
    near end is log_end, turned over it; a mark drawn here on the body would stay still while the bark ran under it."""
    W, H = LOG
    cx, cy = LOG_END
    R, Rf = LOG_R, LOG_RF
    far = (cx, cy - LOG_REACH)
    west = [r1([cx - R, cy]), r1([far[0] - Rf, far[1]])]
    arc = [r1([far[0] + Rf * np.cos(a), far[1] + Rf * np.sin(a)]) for a in np.linspace(np.pi, 2 * np.pi, 15)]
    east = [r1([far[0] + Rf, far[1]]), r1([cx + R, cy])]
    return [card(W, H, seed, 'bark', [op('outline', points=west + arc[1:-1] + east, closed=False, width=1.8, weight=1.0, shade=0.8)])]


def log_skin(seed):
    """The bark of the trunk unwrapped: across the picture once round it, down it from the far end to the near one. Grey-brown bark in
    long fissures that part and join, plates between them, two knots, worked flat: the game's light shades it round, so none is drawn
    here. Every mark stays clear of the sides, which meet round the back of the trunk."""
    rnd = np.random.default_rng(seed)
    W, H = LOG_SKIN
    ops = [op('fill', points=[[-4, -4], [W + 4, -4], [W + 4, H + 4], [-4, H + 4]]),
           op('hatch', region=[[-6, -6], [W + 6, -6], [W + 6, H + 6], [-6, H + 6]], lo=0.32, hi=0.32, rim=0, angle=90, spacing=2.6, passes=2)]
    #--- The fissures: a run down the trunk each, wandering, now and then splitting off a short branch that rejoins.
    xs = np.sort(rnd.uniform(14, W - 14, 30))
    for x0 in xs:
        y = np.linspace(-4, H + 4, 12)
        x = np.clip(x0 + np.cumsum(rnd.normal(0, 1.6, len(y))), 10, W - 10)
        heavy = rnd.uniform(0.6, 1.2)
        ops.append(op('outline', points=[r1([a, b]) for a, b in zip(x, y)], closed=False, width=round(1.0 + 0.9 * heavy, 2), weight=round(0.55 + 0.4 * heavy, 2)))
        if rnd.random() < 0.5:
            k = int(rnd.integers(2, 8))
            side = rnd.choice([-1, 1]) * rnd.uniform(5, 9)
            branch = [r1([x[k], y[k]]), r1([min(W - 10, max(10, x[k] + side)), (y[k] + y[k + 2]) / 2]), r1([x[k + 3], y[k + 3]])]
            ops.append(op('outline', points=branch, closed=False, width=0.9, weight=0.6))
    #--- Short cracks across the plates, the bark's checking.
    for _ in range(40):
        x, y = rnd.uniform(16, W - 30), rnd.uniform(6, H - 6)
        ops.append(op('outline', points=[r1([x, y]), r1([x + rnd.uniform(6, 14), y + rnd.normal(0, 1.5)])], closed=False, width=0.7, weight=0.5))
    for x, y, r in ((rnd.uniform(60, W / 2 - 40), rnd.uniform(60, 110), 9), (rnd.uniform(W / 2 + 40, W - 60), rnd.uniform(150, 200), 7)):
        ring = [r1([x + r * 0.7 * np.cos(a), y + r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]
        ops.append(op('form', points=ring, lo=0.55, hi=0.95, passes=3, width=1.0))
        ops.append(op('outline', points=[r1([x + 1.6 * r * 0.7 * np.cos(a), y + 1.5 * r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 15)[:-1]],
                      closed=True, width=0.8, weight=0.55))
    return [card(W, H, seed, 'bark', ops)]


def log_end(seed):
    """The trunk's sawn near end, turned by the game as it rolls: the bark's rim, the pale wood with its growth rings round a pith a
    little off the middle, cracks run out from it as the wood dried, a knot; so its turning shows."""
    rnd = np.random.default_rng(seed)
    S = LOG_DISC
    c = (S / 2, S / 2)
    R = LOG_R
    pith = (c[0] + 4, c[1] - 3)
    bark = [op('form', points=_ring(c, R, rnd, rough=0.025), lo=0.45, hi=0.95, width=1.8)]
    wood = [op('form', points=_ring(c, R - 7, rnd, rough=0.03), lo=0.02, hi=0.22, width=1.0, fine=True)]
    for k, r in enumerate((6, 11, 16, 21, 26, 31, 36, 40)):
        cc = (pith[0] + (c[0] - pith[0]) * r / (R - 7), pith[1] + (c[1] - pith[1]) * r / (R - 7))
        wood.append(op('outline', points=_ring(cc, r, rnd, rough=0.05), closed=True, width=0.7, weight=0.45 + 0.04 * k))
    wood.append(op('form', points=_ring(pith, 3, rnd, n=10), lo=0.7, hi=1.0, width=0.8))
    for a in (0.5, 2.3, 4.1):
        a += rnd.uniform(-0.3, 0.3)
        pts = []
        for t in np.linspace(0.12, 0.9, 6):
            r = (R - 7) * t
            pts.append(r1([pith[0] + r * np.cos(a) + rnd.normal(0, 0.8), pith[1] + r * np.sin(a) + rnd.normal(0, 0.8)]))
        wood.append(op('outline', points=pts, closed=False, width=1.4, weight=1.0))
    wood.append(op('form', points=_ring((c[0] - 22, c[1] + 17), 5, rnd, n=12), lo=0.5, hi=0.9, width=0.9))
    return [card(S, S, seed, 'bark', bark), card(S, S, seed + 1, 'snag', wood)]


def trinchera(seed):
    """The paradero's stone trinchera: dry stones piled into a low wall, a socket among them."""
    rnd = np.random.default_rng(seed)
    W, H = TRINCHERA
    ops = []
    for row, y in enumerate((70, 48, 26)):
        x = rnd.uniform(-8, 6) + row * 14
        while x < W - 20 - row * 18:
            w, h = rnd.uniform(26, 44), rnd.uniform(18, 26)
            ops.append(op('form', points=r1s([[x + w / 2 + w / 2 * np.cos(a) * rnd.uniform(0.85, 1.1), y + h / 2 * np.sin(a) * rnd.uniform(0.8, 1.1)]
                                               for a in np.linspace(0, 2 * np.pi, 11)[:-1]]), lo=0.1, hi=0.7, passes=2, width=1.0))
            x += w * rnd.uniform(0.85, 0.98)
    ops.append(op('port', at=[W * 0.6, 50], r=8, ribbed=True))
    ops.append(op('scribble', region=[[0, H - 10], [W, H - 10], [W, H], [0, H]], density=0.6))
    return [card(W, H, seed, 'stonedark', ops)]


DRAWINGS = [
    ('BP1605BLOCKHOUSE', "L12 La Trocha: the blockhouse of his photographs, whitewashed block, triangular loopholes, stair, roof on posts, the atalaya "
     "with the sentry's lantern in its box; behind his line.", lambda: blockhouse(16051), {'Mipmaps': True}),
    ('BP1606OCTAGON', 'L12 La Trocha: the octagonal blockhouse of the ingenio Quesada engraving, two storeys, tiled roof, cupola with its lantern; '
     'behind his line, at the stockade.', lambda: octagon(16061), {'Mipmaps': True}),
    ('BP1607BARRACKS', 'L12 La Trocha: a barracks of the Fuerte Central engraving, long board house under a corrugated roof; behind the stockade.',
     lambda: barracks(16071), {'Mipmaps': True}),
    ('BP1608PALISADE', "L12 La Trocha: the Fuerte Central's estacada, round-topped stakes; repeats side by side.", lambda: palisade(16081), {'Mipmaps': True}),
    ('BP1609HELIOTOWER', 'L12 La Trocha: the heliograph tower of the photograph, far off, its lamp signalling at night.', lambda: tower(16091), {'Mipmaps': True}),
    ('BP1610LANTERN', "L12 La Trocha: the sentry's linterna sorda, drawn by the Lantern creature turned toward its pool.", lambda: lantern(16101), {}),
    ('BP1611TANGLE', 'L12 La Trocha: marabú and bejucos over the old path; the machete opens it (BreaksOn).', lambda: tangle(16111), {}),
    ('BP1612TANGLEB', 'L12 La Trocha: a second thicket of marabú and bejucos.', lambda: tangle(16121), {}),
    ('BP1613FELLED', 'L12 La Trocha: a trunk felled with the axe in clearing the strip and left lying, its butt chopped to a point, its crown end '
     'broken off, a bejuco round it.', lambda: felled(16131), {}),
    ('BP1623STUMP', 'L12 La Trocha: a stump left on the strip, chopped, a sprout out of its side.', lambda: stump(16231, *STUMP), {}),
    ('BP1624STUMPB', 'L12 La Trocha: a lower stump left on the strip, leaning a little, no sprout.', lambda: stump(16241, *STUMP_B, lean=0.6, sprout=False), {}),
    ('BP1614DITCHFAR', 'L12 La Trocha: the ditch going away into the depth between the near ground and the embankment, over its floor.',
     lambda: ditch_far(16141), {}),
    ('BP1615RAILWAY', 'L12 La Trocha: the military railway on its low bank behind the plane, running along it; repeats side by side.',
     lambda: rails(*RAIL_STRAIGHT, 16151, -20, RAIL_STRAIGHT[0] + 20, False), {'Mipmaps': True}),
    ('BP1616RAILCURVE', 'L12 La Trocha: the military railway turning north off the straight stretch into the dark, to the horizon.',
     lambda: rails(*RAIL_CURVE, 16161, -20, 340, True), {'Mipmaps': True}),
    ('BP1620RAILFIELD', "L12 La Trocha: the savanna and monte behind the plane going on east past the railway's curve, no track; repeats.",
     lambda: plain_field(*RAIL_FIELD, 16201), {'Mipmaps': True}),
    ('BP1621RAILFIELDEND', 'L12 La Trocha: the savanna and monte behind the plane sinking into its far edge as the woods end, east of the embankment.',
     lambda: plain_field(*RAIL_FIELD, 16211, sink=(120, RAIL_FIELD[0] - 10)), {'Mipmaps': True}),
    ('BP1617LOG', 'L12 La Trocha: a felled trunk lying straight into the depth, pushable; it falls into the ditch and is the step up its far wall.', lambda: log(16171), {}),
    ('BP1618LOGEND', "L12 La Trocha: the trunk's sawn near end, its Wheel: turned by the game as it rolls.", lambda: log_end(16181), {}),
    ('BP1622LOGBARK', "L12 La Trocha: the trunk's bark unwrapped, once round it across, end to end down; the pushable's Skin, laid on it "
     "turning by the game.", lambda: log_skin(16221), {'Mipmaps': True, 'Bleed': 'LTR'}),
    ('BP1619TRINCHERA', "L12 La Trocha: the paradero's low wall of dry stones by the line.", lambda: trinchera(16191), {}),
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
