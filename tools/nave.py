"""The nave of L2's church in 3D (PLAN.md Step 2, "The nave"): its surfaces drawn flat in the church's own pen, and where they stand.

The far wall is an arcade into the dark side aisle with a high window over each arch, as the flat layer it replaces (backdrop_l2.church_wall)
had it, in church.py's old coral stone; its openings are cut clean through, so the aisle and the night sky show behind it by the lens
alone. Over it the wooden ceiling: a slope of rafters and boards, and tie-beams in pairs across. The column is church.py's own BP794, printed
finer. Every surface is drawn by daylight; the dark and the moon are the shaders' (Host/Nave3D.cs), so the ink stays black.

    py -3 -I tools/nave.py [picture ...]
writes Assets/StreamingAssets/Content/Church/Nave/*.png, moon.png (what of the far wall lets the moon through), moon_deck.png (what of the loft does) and Church/nave.json.
Units are world pixels: X the world's, Y down, Z toward the eye with his line at 0. A picture has PRINT pixels to each.
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CHURCH = ROOT / "Assets" / "StreamingAssets" / "Content" / "Church"
OUT = CHURCH / "Nave"
SCRATCH = ROOT / "Build" / "nave"
sys.path.insert(0, str(ROOT / "Legacy" / "tools" / "ballpen"))
import church  # noqa: E402
import build  # noqa: E402
from church import op, pole, box, boxd, r1, stain, chunk, plank, thread, film  # noqa: E402
from countryside import plain  # noqa: E402
from ingenio import brick_patch  # noqa: E402

PRINT, SUPER = 2, 4

#--- The room. The arcade stands where the floor's drawn far edge is (70 over his line) for an eye EYE over the floor, as the plan's camera has it.
GROUND, DISTANCE, EYE = 660.0, 1600.0, 254.0
FLOOR_FAR = 70.0
WALL_Z = -round(DISTANCE * FLOOR_FAR / (EYE - FLOOR_FAR), 1)
WALL_THICK = 96.0
AISLE_Z = -1080.0
CORNICE = -40.0             # the wall-plate: the ceiling starts there
RIDGE, RIDGE_Z = -611.0, -150.0
WEST, EAST = 9550.0, 18460.0

#--- The bays: a pier, then the arch and the window over it.
BAY, FIRST, BAYS = 640, 9455, 14
PIER = 150
MID = PIER + (BAY - PIER) / 2
ARCH = (PIER + 26, BAY - 26, 432, 236)     # its sides, where it springs, its crown
WINDOW = (MID - 76, MID + 76, 62, -14, 200)  # its sides, where it springs, its crown, its sill
H = int(GROUND - CORNICE)
#--- Which bays let the moon in: o open, b broken through, h its shutter half off; s shuttered. The pool falls 0.4 * 609 east of its window,
#--- where the flat nave's shafts landed; further aslant, his shadow closed up into one more window bar.
MOON = (0.4, 0.8, 1.0)
PLAN = "osooshsbbbosos"


def y(world):
    """A world y in a bay's picture."""
    return world - CORNICE


def arch(x0, x1, spring, crown, foot, n=22):
    r = (x1 - x0) / 2
    return [[x0, y(foot)]] + [r1([x0 + r - math.cos(t) * r, y(spring) - math.sin(t) * (spring - crown)]) for t in np.linspace(0, math.pi, n)] + [[x1, y(foot)]]


def door():
    return arch(ARCH[0], ARCH[1], ARCH[2], ARCH[3], GROUND + 4)


def window():
    return arch(WINDOW[0], WINDOW[1], WINDOW[2], WINDOW[3], WINDOW[4])


def grown(points, by):
    """An opening's line moved out from its middle by so much, for the ring of stones round it."""
    p = np.asarray(points, float)
    c = np.array([(p[:, 0].min() + p[:, 0].max()) / 2, p[:, 1].max()])
    out = []
    for q in p:
        d = q - c
        n = np.hypot(*d)
        out.append(r1(q + d / max(1e-6, n) * by) if q[1] < p[:, 1].max() - 1 else r1([q[0] + math.copysign(by, d[0]), q[1]]))
    return out


def drawn(name, card, size):
    """A card of church.py's kind drawn PRINT pixels to a unit, a multiple of 4 each way: the player packs it in blocks."""
    doc = {k: v for k, v in plain(card).items() if k not in ("Size", "Print")}
    doc.update({"Size": card["Size"], "Print": [math.ceil(q * PRINT / 4) * 4 for q in size], "Supersample": SUPER if card["Size"][0] == size[0] else 2})
    SCRATCH.mkdir(parents=True, exist_ok=True)
    (SCRATCH / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")
    return build.draw(name, str(SCRATCH))


def cut(image, polygons):
    """The picture with those shapes, in units, cut clean out of it."""
    s = 4
    mask = Image.new("L", (image.width * s // 2, image.height * s // 2), 255)
    d = ImageDraw.Draw(mask)
    k = PRINT * s / 2
    for points in polygons:
        d.polygon([(px * k, py * k) for px, py in points], fill=0)
    mask = mask.resize(image.size, Image.LANCZOS)
    a = np.asarray(image).copy()
    a[..., 3] = (a[..., 3].astype(np.uint16) * np.asarray(mask) // 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def over(under, image):
    under = under.copy()
    under.alpha_composite(image)
    return under


def broken(seed):
    """The hole where the roof's fall took the window and the wall-plate with it: stepped by the courses, a stone out here, one left there."""
    rnd = np.random.default_rng(seed + 9)

    def side(x, out):
        points, q = [], -8.0
        while q < y(186):
            at = x + out * (rnd.uniform(-34, 22) + 30 * (1 - q / y(186)))
            deep = rnd.uniform(24, 38)
            points += [r1([at, q]), r1([at + rnd.uniform(-5, 5), q + deep])]
            q += deep
        return points
    left, right = side(MID - 112, -1), side(MID + 104, 1)
    px, foot = left[-1][0] + 14, []
    while px < right[-1][0] - 20:
        wide, q = rnd.uniform(26, 60), y(208) + rnd.uniform(-14, 10)
        foot += [r1([px, q]), r1([min(px + wide, right[-1][0] - 8), q + rnd.uniform(-4, 4)])]
        px += wide
    return left + foot + right[::-1]


def voussoirs(points, by, weight=0.7):
    """The joints of the ring of stones between an opening's line and the line grown from it."""
    a, b = np.asarray(points, float), np.asarray(grown(points, by), float)
    return [op("outline", points=[r1(p), r1(q)], closed=False, width=1.0, weight=weight) for p, q in list(zip(a, b))[2:-2:2]]


def bay(kind, seed):
    """One bay of the far wall: the pier with its pilaster, the arch, the window over it, the string course and the wall-plate."""
    rnd = np.random.default_rng(seed)
    W = BAY
    ops = [op("fill", points=boxd(-4, -4, W + 4, H + 4)),
           op("hatch", region=boxd(-4, -4, W + 4, H + 4), lo=0.08, hi=0.36, spacing=3.2, angle=86, passes=2),
           op("courses", points=boxd(-4, y(226), W + 4, H + 4), course=33, block=78, weight=0.32),
           op("courses", points=boxd(-4, 30, W + 4, y(212)), course=30, block=70, weight=0.26)]
    #--- The lime come off to the brick, stains from the string course and the plate.
    for _ in range(3):
        ops += brick_patch(rnd, rnd.uniform(40, W - 40), rnd.uniform(y(20), y(580)), rnd.uniform(60, 120), rnd.uniform(50, 110))
    ops += [stain(rnd.uniform(10, W - 20), y(232), rnd.uniform(50, 190), rnd.uniform(8, 20)) for _ in range(7)]
    ops += [stain(rnd.uniform(10, W - 20), 34, rnd.uniform(40, 170), rnd.uniform(8, 22)) for _ in range(6)]
    #--- The ring of stones round the arch, its shade on the wall.
    ring = grown(door(), 25)
    ops += [op("form", points=ring, sharp=True, lo=0.04, hi=0.3, passes=2, angle=40), op("outline", points=ring, closed=False, width=1.8, curve=False)]
    ops += voussoirs(door(), 25)
    #--- The string course, the pier and its capital, the damp up its foot.
    ops += [op("shadow", points=box(0, y(226), W, y(252)), edge=[[0, y(226)], [W, y(226)]], reach=22, hi=0.7),
            op("form", points=box(-6, y(212), W + 6, y(226)), sharp=True, lo=0.1, hi=0.5, angle=0),
            op("shadow", points=box(PIER - 14, y(436), PIER + 8, H), edge=[[PIER - 14, y(436)], [PIER - 14, H]], reach=16, hi=0.7),
            op("form", points=box(14, y(436), PIER - 14, H + 6), sharp=True, lo=0.05, hi=0.55, angle=90, passes=3),
            op("form", points=box(4, y(416), PIER - 4, y(436)), sharp=True, lo=0.06, hi=0.5, angle=0),
            op("form", points=box(10, y(404), PIER - 10, y(416)), sharp=True, lo=0.2, hi=0.65, angle=0),
            op("form", points=box(4, y(614), PIER - 4, H + 6), sharp=True, lo=0.12, hi=0.6, angle=4),
            op("hatch", region=[[16, y(612)]] + [r1([px, y(560) + rnd.uniform(-24, 24)]) for px in np.linspace(16, PIER - 16, 7)] + [[PIER - 16, y(612)]],
               lo=0.2, hi=0.5, angle=82, spacing=2.6, passes=2)]
    crack = [[PIER * 0.6, y(440)]]
    for _ in range(5):
        crack.append(r1([crack[-1][0] + rnd.uniform(-10, 10), crack[-1][1] + rnd.uniform(16, 34)]))
    ops.append(op("outline", points=crack, closed=False, width=1.2, weight=0.8))
    #--- The wall-plate and the carved brackets the tie-beams rest on, over each pier.
    trim = [op("shadow", points=box(0, 26, W, 48), edge=[[0, 26], [W, 26]], reach=20, hi=0.8),
            op("form", points=box(-6, 6, W + 6, 26), sharp=True, fine=True, lo=0.25, hi=0.8, angle=0)]
    for bx in (PIER / 2 - 27, PIER / 2 + 27):
        trim.append(op("form", points=[[bx - 13, 2], [bx + 13, 2], [bx + 13, 44], [bx + 6, 58], [bx - 6, 58], [bx - 13, 44]], sharp=True, lo=0.2, hi=0.8, angle=90))
    hole = broken(seed) if kind == "b" else window()
    if kind != "b":
        frame = grown(window(), 14)
        ops += [op("form", points=frame, sharp=True, lo=0.02, hi=0.24, passes=2, angle=70), op("outline", points=frame, closed=False, width=1.6, curve=False),
                op("form", points=box(WINDOW[0] - 26, y(WINDOW[4]), WINDOW[1] + 26, y(WINDOW[4]) + 10), sharp=True, lo=0.08, hi=0.5, angle=0)]
        ops += voussoirs(window(), 14, 0.5)
    else:
        #--- Its rim: the brick and rubble of the wall's core laid bare.
        rim = [r1([MID + (px - MID) * 1.2, y(90) + (py - y(90)) * 1.18]) for px, py in hole]
        ops += [op("fill", points=rim), op("hatch", region=rim, lo=0.3, hi=0.62, spacing=2.4, angle=50, passes=2), op("courses", points=rim, course=9, block=24, weight=0.7),
                op("outline", points=rim, closed=False, width=1.2, weight=0.7)]
        for px, py in hole[::2]:
            ops += chunk(rnd, px + (6 if px > MID else -6), py, rnd.uniform(8, 17))
    image = drawn(f"bay_{kind}_{seed}_wall", dict(Size=[W, H], Seed=seed, Paper="coral", Ops=ops), (W, H))
    image = over(image, drawn(f"bay_{kind}_{seed}_trim", dict(Size=[W, H], Seed=seed + 1, Paper="brown", Ops=trim), (W, H)))
    image = cut(image, [door(), hole])
    #--- What stands in the openings: the bars of the window, a shutter, a rafter fallen through; and the openings' own edges.
    edge = [op("outline", points=door(), closed=False, width=2.2, curve=False),
            op("outline", points=hole, closed=kind != "b", width=2.2, curve=False)]
    wood = []
    if kind != "b":
        for k, bx in enumerate(np.linspace(WINDOW[0] + 25, WINDOW[1] - 25, 5)):
            if (k + seed) % 5 == 3 and kind != "s":
                wood.append(op("tube", spine=[r1([bx, y(200)]), r1([bx + 5, y(142)])], width=8, style="groove", ribs=0.4, cap2="fray", hi=0.85))
                continue
            top = WINDOW[2] - (WINDOW[2] - WINDOW[3]) * math.sqrt(max(0.0, 1 - ((bx - MID) / 76) ** 2))
            wood.append(op("tube", spine=[r1([bx, y(top) - 3]), r1([bx, y(200) + 2])], width=8, style="groove", ribs=0.4, bands=[0.3, 0.62], hi=0.85))
        wood.append(op("form", points=box(WINDOW[0] - 2, y(118), WINDOW[1] + 2, y(126)), sharp=True, lo=0.2, hi=0.75, angle=0))
    if kind in "sh":
        #--- Boards with the light between them; the half shutter lost its left leaf and hangs out of true.
        x0 = WINDOW[0] - 4 if kind == "s" else MID + 4
        lean = 0.0 if kind == "s" else 10.0
        bx = x0
        while bx < WINDOW[1] + 2:
            wide = rnd.uniform(21, 30)
            top = WINDOW[3] - 4 + rnd.uniform(0, 8)
            wood.append(op("form", points=[r1([bx, y(top) + lean]), r1([bx + wide - 2.4, y(top) + lean]), r1([bx + wide - 2.4 - lean, y(204)]), r1([bx - lean, y(204)])],
                           sharp=True, lo=0.2, hi=0.8, angle=90))
            bx += wide
        for q in (40, 158):
            wood.append(op("form", points=[r1([x0 - 2, y(q) + lean]), r1([WINDOW[1] + 4, y(q)]), r1([WINDOW[1] + 4, y(q) + 13]), r1([x0 - 2, y(q) + 13 + lean])], sharp=True, lo=0.25, hi=0.8, angle=2))
    if kind == "b":
        wood.append(op("tube", spine=[r1([MID - 170, y(-36)]), r1([MID - 10, y(96)]), r1([MID + 128, y(232)])], width=20, style="groove", ribs=0.3, cap="fray", cap2="fray", hi=0.8))
        wood.append(op("tube", spine=[r1([MID + 40, -6]), r1([MID + 74, y(96)])], width=14, style="groove", ribs=0.3, cap2="fray", hi=0.8))
    clip = Image.new("L", image.size, 0)
    #--- Shutters and bars show only in their opening; a fallen rafter lies over the wall.
    card = drawn(f"bay_{kind}_{seed}_wood", dict(Size=[W, H], Seed=seed + 2, Paper="brown", Ops=wood), (W, H))
    if kind != "b":
        ImageDraw.Draw(clip).polygon([(px * PRINT, py * PRINT) for px, py in window()], fill=255)
        a = np.asarray(card).copy()
        a[..., 3] = np.minimum(a[..., 3], np.asarray(clip))
        card = Image.fromarray(a, "RGBA")
    image = over(image, card)
    return over(image, drawn(f"bay_{kind}_{seed}_edge", dict(Size=[W, H], Seed=seed + 3, Paper="coral", Ops=edge), (W, H)))


def aisle(seed):
    """The aisle's own wall, seen through the arches: old plaster, a blind altar in one bay and a tomb's tablet in the other."""
    rnd = np.random.default_rng(seed)
    W, h = 1280, 460
    at = lambda world: world - (GROUND - h)
    ops = [op("fill", points=boxd(-4, -4, W + 4, h + 4)), op("hatch", region=boxd(-4, -4, W + 4, h + 4), lo=0.12, hi=0.42, spacing=3.2, angle=80, passes=2),
           op("courses", points=boxd(-4, -4, W + 4, h + 4), course=34, block=84, weight=0.35)]
    for _ in range(6):
        ops += brick_patch(rnd, rnd.uniform(40, W - 40), rnd.uniform(60, h - 60), rnd.uniform(80, 150), rnd.uniform(60, 120))
    ax = 330
    ops += [op("form", points=box(ax - 120, at(300), ax + 120, at(660)), sharp=True, lo=0.05, hi=0.35, angle=88),
            op("form", points=[[ax - 140, at(300)], [ax, at(236)], [ax + 140, at(300)]], sharp=True, lo=0.08, hi=0.45),
            op("form", points=[[ax - 62, at(556)], [ax - 62, at(396)], [ax - 44, at(352)], [ax, at(332)], [ax + 44, at(352)], [ax + 62, at(396)], [ax + 62, at(556)]], sharp=True, lo=0.75, hi=1.0, passes=4),
            op("form", points=box(ax - 150, at(556), ax + 150, at(576)), sharp=True, lo=0.05, hi=0.4, angle=0),
            op("form", points=box(ax - 130, at(576), ax + 130, at(664)), sharp=True, lo=0.2, hi=0.6, angle=86)]
    for bx in (ax - 96, ax + 96):
        ops.append(op("tube", spine=[[bx, at(306)], [bx, at(552)]], width=24, style="groove", ribs=0.3, bands=[0.06, 0.94], hi=0.8))
    tx = 960
    ops += [op("form", points=box(tx - 80, at(390), tx + 80, at(530)), sharp=True, lo=0.03, hi=0.3), op("outline", points=box(tx - 68, at(402), tx + 68, at(518)), closed=True, width=1.2, curve=False)]
    for q in range(420, 510, 15):
        ops.append(op("outline", points=[[tx - 54, at(q)], [tx + rnd.uniform(20, 54), at(q)]], closed=False, width=1.6, weight=0.6))
    return drawn("aisle", dict(Size=[W, h], Seed=seed, Paper="coral", Ops=ops), (W, h))


def slope(seed):
    """The ceiling's slope: boards across, rafters running up it, a board or two gone. Its foot is the picture's foot."""
    rnd = np.random.default_rng(seed)
    W, h = 640, round(math.hypot(CORNICE - RIDGE, RIDGE_Z - WALL_Z))
    ops = [op("fill", points=boxd(-4, -4, W + 4, h + 4)), op("hatch", region=boxd(-4, -4, W + 4, h + 4), lo=0.35, hi=0.7, spacing=2.8, angle=2, passes=2)]
    q = 0.0
    while q < h:
        ops.append(op("outline", points=[[-4, q], [W + 4, q + rnd.uniform(-1, 1)]], closed=False, width=1.4, weight=0.9))
        q += rnd.uniform(20, 28)
    for k in range(3):
        bx = 40 * int(rnd.integers(1, 15))
        by = rnd.uniform(60, h - 80)
        ops.append(op("fill", points=boxd(bx, by, bx + 40, by + 24)))
        ops.append(op("hatch", region=boxd(bx, by, bx + 40, by + 24), lo=0.9, hi=1.0, spacing=2.0, passes=4))
    for k in range(W // 40):
        x = 20 + k * 40
        ops += [op("shadow", points=box(x + 7, 0, x + 22, h), edge=[[x + 7, 0], [x + 7, h]], reach=14, hi=0.8),
                op("tube", spine=[[x, -10], [x, h + 10]], width=14, style="groove", ribs=0.25, hi=0.85)]
    return drawn("slope", dict(Size=[W, h], Seed=seed, Paper="brown", Ops=ops), (W, h))


def slope_broken(image):
    """The slope where the roof came down: the boards gone between the rafters, some rafters with them."""
    rnd = np.random.default_rng(31117)
    h = image.height / PRINT
    holes = []
    for k in range(16):
        x = 20 + k * 40
        gone = k in (4, 5, 9, 12)
        a, b = rnd.uniform(-10, 60), h - rnd.uniform(8, 120)
        holes.append([r1([x + 8, a]), r1([x + 33, a + rnd.uniform(-14, 14)]), r1([x + 33, b]), r1([x + 8, b + rnd.uniform(-20, 14)])])
        if gone:
            holes.append([r1([x - 9, a]), r1([x + 9, a]), r1([x + 9, b - 60]), r1([x + 1, b - 30]), r1([x - 9, b - 74])])
    return cut(image, holes)


def beam(seed):
    """A tie-beam's length: its side over its underside, adzed, checked, a strap here and there."""
    rnd = np.random.default_rng(seed)
    W, h = 640, 60
    ops = [op("form", points=box(-8, 0, W + 8, 32), sharp=True, fine=True, lo=0.12, hi=0.62, angle=0), op("form", points=box(-8, 32, W + 8, 60), sharp=True, fine=True, lo=0.5, hi=0.95, angle=0)]
    for _ in range(9):
        x, q = rnd.uniform(0, W - 120), rnd.uniform(5, 27)
        ops.append(op("outline", points=[[x, q], [x + rnd.uniform(40, 120), q + rnd.uniform(-3, 3)]], closed=False, width=1.1, weight=0.8))
    ops += [op("form", points=box(210, 0, 226, 60), sharp=True, lo=0.6, hi=0.95), op("rivets", path=[[218, 5], [218, 28]], spacing=9, r=1.6)]
    return drawn("beam", dict(Size=[W, h], Seed=seed, Paper="brown", Ops=ops), (W, h))


def jamb(seed):
    """The thickness of the wall in an opening: stones a course high, across the picture from the room's edge in."""
    rnd = np.random.default_rng(seed)
    W, h = int(WALL_THICK), 512
    ops = [op("fill", points=boxd(-4, -4, W + 4, h + 4)), op("hatch", region=boxd(-4, -4, W + 4, h + 4), lo=0.15, hi=0.45, spacing=2.8, angle=4, passes=2)]
    for k, q in enumerate(range(0, h, 32)):
        ops.append(op("outline", points=[[-4, q], [W + 4, q]], closed=False, width=1.2, weight=0.7))
        ops.append(op("outline", points=[[W * (0.62 if k % 2 else 0.36) + rnd.uniform(-4, 4), q]] * 1 + [[W * (0.62 if k % 2 else 0.36), q + 32]], closed=False, width=1.0, weight=0.6))
    return drawn("jamb", dict(Size=[W, h], Seed=seed, Paper="coral", Ops=ops), (W, h))


def end(seed):
    """The nave's end walls, running back from his line to the arcade: plaster over coursed stone, a blind arch, the damp, a long crack."""
    rnd = np.random.default_rng(seed)
    W, h = round(-WALL_Z), round(GROUND - RIDGE)
    at = lambda world: world - RIDGE
    ops = [op("fill", points=boxd(-4, -4, W + 4, h + 4)), op("hatch", region=boxd(-4, -4, W + 4, h + 4), lo=0.12, hi=0.42, spacing=3.0, angle=84, passes=2),
           op("courses", points=boxd(-4, -4, W + 4, h + 4), course=34, block=80, weight=0.34)]
    for _ in range(9):
        ops += brick_patch(rnd, rnd.uniform(40, W - 40), rnd.uniform(at(-500), at(560)), rnd.uniform(80, 170), rnd.uniform(60, 140))
    niche = [[W * 0.3, at(560)], [W * 0.3, at(330)], [W * 0.36, at(270)], [W * 0.5, at(240)], [W * 0.64, at(270)], [W * 0.7, at(330)], [W * 0.7, at(560)]]
    ops += [op("form", points=niche, sharp=True, lo=0.4, hi=0.8, passes=3), op("form", points=box(W * 0.26, at(560), W * 0.74, at(574)), sharp=True, lo=0.08, hi=0.45),
            op("shadow", points=box(0, at(226), W, at(250)), edge=[[0, at(226)], [W, at(226)]], reach=20, hi=0.7),
            op("form", points=box(-6, at(212), W + 6, at(226)), sharp=True, lo=0.1, hi=0.5, angle=0),
            op("form", points=box(-6, at(614), W + 6, h + 6), sharp=True, lo=0.12, hi=0.55, angle=2)]
    ops += [stain(rnd.uniform(10, W - 30), at(228), rnd.uniform(80, 240), rnd.uniform(10, 26)) for _ in range(8)]
    crack = [[W * 0.8, at(-300)]]
    while crack[-1][1] < at(200):
        crack.append(r1([crack[-1][0] + rnd.uniform(-22, 18), crack[-1][1] + rnd.uniform(24, 50)]))
    ops.append(op("outline", points=crack, closed=False, width=1.8))
    return drawn("end", dict(Size=[W, h], Seed=seed, Paper="coral", Ops=ops), (W, h))


def sky(seed):
    """The night outside the windows, the moon somewhere up in it: thin cloud in long strokes."""
    rnd = np.random.default_rng(seed)
    W, h = 640, 400
    ops = [op("fill", points=boxd(-4, -4, W + 4, h + 4)), op("hatch", region=boxd(-4, -4, W + 4, h + 4), lo=0.0, hi=0.16, spacing=4.2, angle=6, passes=1)]
    return drawn("sky", dict(Size=[W, h], Seed=seed, Paper="moonlit", Ops=ops), (W, h))


def column():
    """church.py's column of the nave, BP794's very card, at twice its print."""
    card = church.column(7941, 1500)
    return drawn("column", card, (150, 1500))


#--- The choir loft. Its front stays church.choir's own card (BP790) on his line; behind that a deck on joists back to the arcade, two more
#--- rows of posts, and the side of it that looks down the nave. The numbers are the card's.
LOFT_WEST, LOFT_EAST, LOFT_RAIL, LOFT_BEAM, LOFT_BOARDS, LOFT_JOISTS = WEST, 10322.0, 230.0, 316.0, 354.0, 372.0
LOFT_POSTS = [9592.0, 9922.0, 10252.0]
JOIST_AT, JOIST_WIDE = [9595.0 + 64 * k for k in range(12)], 18.0
LOFT_MID = -420.0           # the row of posts between; clear of where the moon comes down
#--- The boards gone, in x and z. The moon of the first window falls on the deck; what gets through lands about his line, 153 east of the hole.
DECK_HOLES = [
    [[9858, -394], [10002, -394], [9994, -380], [10008, -364], [10040, -364], [10030, -349], [10042, -334], [10052, -334], [10044, -318], [10054, -304],
     [10078, -304], [10068, -289], [10080, -274], [10092, -274], [10084, -259], [10096, -244], [9950, -244], [9958, -260], [9936, -274], [9908, -274],
     [9918, -290], [9904, -304], [9888, -304], [9898, -320], [9884, -334], [9868, -334], [9878, -349], [9864, -364], [9850, -364], [9864, -380]],
    [[9900, -214], [10110, -215], [10110, -203], [9900, -202]],
    [[9985, -184], [10180, -184], [10180, -174], [9985, -174]],
]


def loft_deck(seed):
    """The deck from under: boards across the joists, their joints, the ones gone cut out. Its foot is his line."""
    rnd = np.random.default_rng(seed)
    W, h = int(LOFT_EAST - LOFT_WEST), round(-WALL_Z)
    ops = [op("fill", points=boxd(-4, -4, W + 4, h + 4)), op("hatch", region=boxd(-4, -4, W + 4, h + 4), lo=0.4, hi=0.75, spacing=2.8, angle=1, passes=2)]
    q = float(h % 30)
    while q < h:
        ops.append(op("outline", points=[[-4, q], [W + 4, q + rnd.uniform(-1, 1)]], closed=False, width=1.6, weight=0.9))
        for x in JOIST_AT:
            if rnd.random() < 0.2:
                ops.append(op("outline", points=[[x - LOFT_WEST, q], [x - LOFT_WEST, q + 30]], closed=False, width=1.4, weight=0.8))
        q += 30
    image = drawn("loft_deck", dict(Size=[W, h], Seed=seed, Paper="brown", Ops=ops), (W, h))
    return cut(image, [[(px - LOFT_WEST, pz + h) for px, pz in hole] for hole in DECK_HOLES])


def loft_side(seed):
    """The side that looks down the nave, from the arcade to his line: the card's own rail, balusters and beam, one baluster gone."""
    rnd = np.random.default_rng(seed)
    W, h = round(-WALL_Z), int(LOFT_BOARDS - LOFT_RAIL)
    ops = [op("form", points=box(0, 0, W, 8), sharp=True, lo=0.2, hi=0.6)]
    for x in range(12, W - 6, 26):
        if x // 26 != 13:
            ops.append(op("tube", spine=[[x, 8], [x + rnd.uniform(-1, 1), 76]], width=[11, 8], style="groove", ribs=0.5, bands=[0.2, 0.75], hi=0.7))
    ops += [op("form", points=box(-4, 74, W + 4, 86), sharp=True, lo=0.15, hi=0.6), op("form", points=box(0, 86, W, h), sharp=True, fine=True, lo=0.25, hi=0.75, angle=0)]
    return drawn("loft_side", dict(Size=[W, h], Seed=seed, Paper="brown", Ops=ops), (W, h))


def loft_post(seed):
    """A post of the rows behind, from the boards to the floor, with its brace: the card's."""
    rnd = np.random.default_rng(seed)
    W, h = 120, int(GROUND - LOFT_BOARDS)
    ops = [pole(rnd, [20, -4], [20, h], 24, bend=2.0, style="groove", ribs=0.25, hi=0.75), pole(rnd, [28, 76], [100, 6], 9, bend=1.0),
           op("scribble", region=[[6, h - 8], [34, h - 8], [38, h], [2, h]], density=0.9)]
    return drawn("loft_post", dict(Size=[W, h], Seed=seed, Paper="brown", Ops=ops), (W, h))


#--- What of the deck lets the moon through, over x and z, a pixel a unit: white past its edge and where boards are gone, the joists still across.
DECK_AREA = (9490.0, -640.0, 880.0, 680.0)


def moon_deck():
    s = 4
    x0, z0, w, h = DECK_AREA
    image = Image.new("L", (int(w) * s, int(h) * s), 255)
    d = ImageDraw.Draw(image)
    d.rectangle([0, 0, (LOFT_EAST - x0) * s, -z0 * s], fill=0)
    for hole in DECK_HOLES:
        d.polygon([((px - x0) * s, (pz - z0) * s) for px, pz in hole], fill=255)
    for x in JOIST_AT:
        d.rectangle([(x - JOIST_WIDE / 2 - x0) * s, 0, (x + JOIST_WIDE / 2 - x0) * s, -z0 * s], fill=0)
    image.filter(ImageFilter.GaussianBlur(2.0 * s)).resize((int(w), int(h)), Image.LANCZOS).save(OUT / "moon_deck.png")


#--- What fell in the nave, and the tribune: each keeps its drawn front on his line (BP795, BP847, BP797) and is given its depth behind it. The
#--- numbers are the cards'.
DEEP = 300.0
HEAP_X, HEAP_Y = church.HEAP_AT[0] + 20.0, church.HEAP_AT[1] + 20.0
HEAP_FOOT = church.HEAP_AT[0] + church.HEAP[0] - 10.0
SLOPE = [[float(church.HEAP_FLAT), church.HEAP_AT[1] + 28.0], [HEAP_FOOT, church.HEAP_AT[1] + church.HEAP[1] - 18.0]]
TRIBUNE = [float(church.TRIBUNE_AT[0]), church.TRIBUNE_AT[1] + 110.0, float(church.TRIBUNE_AT[0] + church.TRIBUNE_SIZE[0])]
RAIL = 80.0                 # the tribune's balustrade over its floor
JAM_X0, JAM_X1, JAM_TOP = float(church.JAM_X), float(church.JAM_X + church.JAM_W), float(church.JAM_TOP)
JAM_FOOT, JAM_MASS = GROUND - church.JAM_LID, GROUND - church.JAM_LID - 40.0


def heap_side(seed):
    """The fallen ceiling's sheer west face, running back: church.heap's coffers, three to a row, one broken through to the laths."""
    rnd = np.random.default_rng(seed)
    W, H = round(DEEP) * 2, round(GROUND - HEAP_Y) * 2
    ops = [op("form", points=box(0, 0, W, H), sharp=True, fine=True, lo=0.25, hi=0.65, angle=90)]
    for row, q in enumerate(range(36, H - 60, 146)):
        for col, x in enumerate((24, 208, 392)):
            s = 168
            ops += [op("form", points=box(x, q, x + s, q + 126), sharp=True, lo=0.2, hi=0.55, width=2.0), op("form", points=box(x + 16, q + 14, x + s - 16, q + 112), sharp=True, lo=0.35, hi=0.75),
                    op("form", points=box(x + 32, q + 28, x + s - 32, q + 98), sharp=True, lo=0.5, hi=0.9),
                    op("shadow", points=[[x + 16, q + 14], [x + s - 16, q + 14], [x + s - 16, q + 40], [x + 40, q + 40], [x + 40, q + 112], [x + 16, q + 112]],
                       edge=[[x + 16, q + 112], [x + 16, q + 14], [x + s - 16, q + 14]], reach=22, hi=0.9)]
            cx, cy = x + s / 2, q + 63
            if (row, col) in ((1, 0), (3, 1)):
                ops.append(op("scribble", region=[[cx - 40, cy - 30], [cx + 10, cy - 38], [cx + 44, cy - 6], [cx + 30, cy + 32], [cx - 20, cy + 36], [cx - 46, cy + 4]], density=1.0))
                ops += [pole(rnd, [cx - 44, cy - 26 + k * 18], [cx + 40, cy - 22 + k * 18], 6, bend=1.5, hi=0.6) for k in range(4)]
                continue
            for k in range(8):
                t = k * math.pi / 4 + 0.2
                ops.append(op("form", points=church.blade([cx + 12 * math.cos(t), cy + 12 * math.sin(t)], [cx + 32 * math.cos(t), cy + 30 * math.sin(t)], 14), lo=0.05, hi=0.5))
            ops.append(op("port", at=[cx, cy], r=13, ribbed=True))
    ops += [op("form", points=box(-4, 0, W + 4, 24), sharp=True, fine=True, lo=0.15, hi=0.7, angle=0), op("shadow", points=box(0, 24, W, 54), edge=[[0, 24], [W, 24]], reach=26, hi=0.85)]
    return drawn("heap_side", dict(Size=[W, H], Seed=seed, Paper="brown", Ops=ops), (W // 2, H // 2))


def ragged(rnd, length, depth, step):
    """What is cut off a picture's edge so that it ends as broken things do: points along it, 0 to depth in."""
    return [[q, rnd.uniform(0, depth)] for q in np.arange(-step, length + step * 2, step)]


def heap_slope(seed):
    """The rubble's slope down east, seen from over it: its top end left, its back edge the picture's top. Stones, tiles, laths, another beam."""
    rnd = np.random.default_rng(seed)
    (x0, y0), (x1, y1) = SLOPE
    W, H = round(math.hypot(x1 - x0, y1 - y0)) * 2, round(DEEP) * 2
    ops = [op("fill", points=boxd(-4, -4, W + 4, H + 4)), op("hatch", region=boxd(-4, -4, W + 4, H + 4), lo=0.2, hi=0.55, spacing=3.4, angle=-35, passes=2)]
    for _ in range(110):
        ops += chunk(rnd, rnd.uniform(10, W - 20), rnd.uniform(10, H - 10), rnd.uniform(12, 36))
    wood = [church.shard(rnd, rnd.uniform(20, W - 80), rnd.uniform(20, H - 20), rnd.uniform(34, 60), rnd.uniform(14, 22), rnd.uniform(-40, 60)) for _ in range(30)]
    for _ in range(8):
        x, q = rnd.uniform(40, W - 220), rnd.uniform(40, H - 40)
        wood.append(pole(rnd, [x, q], [x + rnd.uniform(90, 170), q + rnd.uniform(-60, 60)], 7, bend=2.0, hi=0.7, cap2="fray"))
    a, b = (40, 150), (W - 130, 250)
    wood += [op("shadow", points=church.strip(a, b, 58, 92), edge=church.strip(a, b, 58, 58)[:2], reach=30, hi=0.9),
             op("form", points=church.strip(a, b, 24, 60), sharp=True, lo=0.4, hi=0.9, along=[list(a), list(b)]), op("form", points=church.strip(a, b, 0, 24), sharp=True, lo=0.08, hi=0.45, along=[list(a), list(b)])]
    image = drawn("heap_slope_stone", dict(Size=[W, H], Seed=seed, Paper="coral", Ops=ops), (W // 2, H // 2))
    image = over(image, drawn("heap_slope_wood", dict(Size=[W, H], Seed=seed + 1, Paper="brown", Ops=wood), (W // 2, H // 2)))
    edge, toe = ragged(rnd, W / 2, 34, 16), ragged(rnd, H / 2, 46, 13)
    #--- Its toe runs out into the floor unevenly, further by his line than behind.
    return cut(image, [[[-9, -9]] + edge + [[W, -9]], [[W, -9]] + [[W / 2 - a - 40 * (1 - q / (H / 2)), q] for q, a in toe] + [[W, H]]])


def tribune_side(seed):
    """The tribune's side, running back: church.tribune's balustrade, cornice, blocks and plinth."""
    rnd = np.random.default_rng(seed)
    t = round(RAIL) * 2
    W, H = round(DEEP) * 2, t + round(GROUND - TRIBUNE[1]) * 2
    ops = [church.baluster(x, t - 140, t, 22) for k, x in enumerate(range(28, W - 40, 56)) if k not in (2, 7)]
    ops += [op("form", points=[[0, t - 160], [W - 190, t - 160], [W - 172, t - 150], [W - 194, t - 140], [0, t - 140]], sharp=True, lo=0.1, hi=0.6, angle=0),
            op("form", points=box(-4, t, W + 4, t + 18), sharp=True, lo=0.08, hi=0.5, angle=0), op("tube", spine=[[-4, t + 30], [W + 4, t + 30]], width=24, ribs=0, hi=0.9),
            op("form", points=box(0, t + 42, W, H), sharp=True, lo=0.2, hi=0.55, angle=70)]
    q, row = t + 42, 0
    while q < H - 60:
        tall, x = rnd.uniform(52, 64), -rnd.uniform(0, 60) if row % 2 else 0
        while x < W:
            wide = rnd.uniform(90, 130)
            a, b = max(0, x), min(W, x + wide)
            if b - a > 8:
                ops.append(op("form", points=box(a + 2, q + 2, b - 2, min(q + tall, H - 60) - 2), sharp=True, lo=rnd.uniform(0.1, 0.25), hi=rnd.uniform(0.45, 0.7), angle=float(rnd.uniform(50, 75)), width=1.4))
            x += wide
        q += tall
        row += 1
    ops.append(op("shadow", points=box(0, t + 42, W, t + 90), edge=[[0, t + 42], [W, t + 42]], reach=40, hi=0.85))
    ops += [stain(x, t + 42, rnd.uniform(120, 300), 10) for x in (90, 260, 410, 530)]
    ops += [op("tube", spine=[[-4, H - 52], [W + 4, H - 52]], width=22, ribs=0, hi=0.9), op("form", points=box(-4, H - 40, W + 4, H), sharp=True, lo=0.25, hi=0.75)]
    return drawn("tribune_side", dict(Size=[W, H], Seed=seed, Paper="coral", Ops=ops), (W // 2, H // 2))


def jam_side(seed):
    """The jammed roof's side, running back: church.fallen_roof's dark mass, tiles and rafters, its back edge ragged (the picture's left)."""
    rnd = np.random.default_rng(seed)
    W, H = round(DEEP), round(JAM_MASS - JAM_TOP)
    area = boxd(-4, -4, W + 4, H + 4)
    ops = [op("fill", points=area), op("hatch", region=area, lo=0.72, hi=1.0, passes=4, spacing=2.2), op("scribble", region=area, density=0.5)]
    for _ in range(9):
        cx, cy, a = rnd.uniform(40, W - 20), rnd.uniform(60, H - 80), rnd.uniform(-0.9, 0.9)
        sw, sh, c, s = rnd.uniform(90, 160), rnd.uniform(60, 110), math.cos(a), math.sin(a)
        ops.append(op("tiles", points=[r1([cx + c * px - s * py, cy + s * px + c * py]) for px, py in ((-sw / 2, -sh / 2), (sw / 2, -sh / 2), (sw / 2, sh / 2), (-sw / 2, sh / 2))],
                      width=12, angle=round(90 + math.degrees(a), 1), hi=0.85))
    ops += [op("pebble", at=[float(rnd.uniform(20, W)), float(rnd.uniform(20, H - 20))], r=float(rnd.uniform(8, 20)), flat=0.6) for _ in range(26)]
    for _ in range(15):
        a, long = rnd.uniform(0.3, math.pi - 0.3), rnd.uniform(160, 330)
        cx, cy = rnd.uniform(60, W - 40), rnd.uniform(40, H - 160)
        dx, dy = math.cos(a) * long / 2, math.sin(a) * long / 2
        ops.append(op("tube", spine=[r1([cx - dx, cy - dy]), r1([cx + dx, cy + dy])], width=float(rnd.uniform(16, 28)), style="groove", ribs=0.3, cap="fray", cap2="fray", hi=0.85))
    image = drawn("jam_side", dict(Size=[W, H], Seed=seed, Paper="brown", Ops=ops), (W, H))
    return cut(image, [[[-9, -99]] + [[b, a] for a, b in ragged(rnd, H, 40, 34)] + [[-9, H + 99]], [[-9, H + 9]] + [[a, H - b] for a, b in ragged(rnd, W, 22, 24)] + [[W + 40, H + 9]]])


def jam_back(seed):
    """More of the same fall behind it: church's own jam and rubble in another throw, a pixel to a unit, as far off and dark as it is."""
    W, H = church.JAM
    return over(drawn("jam_back_roof", church.fallen_roof(seed), (W / 2, H / 2)), drawn("jam_back_rubble", church.jam_rubble(seed + 1), (W / 2, H / 2)))


#--- The benches piled (BP801): the drawn pile stays on his line, and each bench goes PEW_DEEP back to its other legs. In the card's own units: each
#--- seat's top edge from end to end and how thick it is, bottom one first; and the rows between which that bench's legs are, for the row behind.
PEW_DEEP = 90.0
PEW_SEATS = [[15.0, 125.0, 410.0, 127.0, 20.0], [50.0, 83.0, 380.0, 73.0, 19.0], [105.0, 50.0, 350.0, 44.0, 14.0]]
PEW_ROWS = [[124.0, 178.0], [70.0, 127.0], [0.0, 68.0]]


def pew_back(seed):
    """church.pews' three benches again, as their far side is: legs, stretchers and seats' edges, without the broken back or the dirt."""
    ops = [church.leg(x, 292, 354) for x in (70, 420, 780)] + [op("tube", spine=[[70, 324], [780, 324]], width=10, ribs=0, hi=0.85)] + plank([30, 250], [820, 254], 14, 26)
    ops += [church.leg(160, 200, 252, lean=-8), church.leg(690, 186, 254, lean=10)] + plank([100, 166], [760, 146], 14, 24)
    ops += [church.leg(260, 104, 26), church.leg(640, 92, 12), op("tube", spine=[[260, 52], [640, 42]], width=9, ribs=0, hi=0.85)] + plank([210, 100], [700, 88], 6, 22, lo=0.25, hi=0.8)
    return drawn("pew_back", dict(Size=[880, 360], Seed=seed, Paper="brown", Ops=ops), (440, 180))


def pew_seat(seed):
    """A bench's seat from over it: two boards, their grain, worn at the front edge (the picture's foot)."""
    rnd = np.random.default_rng(seed)
    W, H = 800, round(PEW_DEEP) * 2
    ops = [op("form", points=box(0, 0, W, H * 0.47), sharp=True, fine=True, lo=0.12, hi=0.5, angle=0), op("form", points=box(0, H * 0.47, W, H), sharp=True, fine=True, lo=0.08, hi=0.4, angle=0)]
    for _ in range(16):
        x, q = rnd.uniform(0, W - 160), rnd.uniform(8, H - 8)
        ops.append(op("outline", points=[[x, q], [x + rnd.uniform(50, 160), q + rnd.uniform(-3, 3)]], closed=False, width=1.1, weight=0.7))
    return drawn("pew_seat", dict(Size=[W, H], Seed=seed, Paper="brown", Ops=ops), (W // 2, H // 2))


#--- The fallen bell (BP800), lying along x a little behind his line, in church.bell's own units halved: how far out its bronze goes along it.
BELL_PAD, BELL_Z, BELL_AXIS = 12.0, -66.0, 63.0
BELL_PROFILE = [[28.0, 0.0], [28.0, 15.0], [33.0, 25.0], [49.0, 31.0], [75.0, 33.0], [103.0, 38.0], [125.0, 46.0], [141.0, 55.0], [150.0, 58.5], [154.0, 59.0], [158.0, 57.0]]


def bell_side(seed):
    """church.bell's bronze without its mouth: the body right to its lip, its rings, inscription, green and crack."""
    rnd = np.random.default_rng(seed)
    c = 126
    top = [[2 * x, c - 2 * r] for x, r in BELL_PROFILE[1:]]
    up = lambda x: float(np.interp(x, [q[0] for q in top], [q[1] for q in top]))
    ops = [op("form", points=top + [[x, 2 * c - q] for x, q in reversed(top)], along=[[52, c], [324, c]], lo=0.1, hi=0.9, width=2.0)]
    for x, w in ((96, 8), (112, 6), (238, 8), (282, 10)):
        q = up(x) + 2
        ops.append(op("tube", spine=[[x, q], [x + 5, c], [x, 2 * c - q]], width=w, style="groove", ribs=0.4, hi=0.8))
    for k in range(9):
        x = 128 + k * 11
        ops.append(op("outline", points=[[x, up(x) + 26 + rnd.uniform(0, 8)], [x + rnd.uniform(-2, 2), up(x) + 38]], closed=False, width=1.2, weight=0.6))
    ops += [op("hatch", region=[[150, 70], [170, 66], [168, 120], [154, 126]], lo=0.3, hi=0.6, angle=80), op("hatch", region=[[240, 50], [256, 44], [256, 110], [244, 116]], lo=0.3, hi=0.6, angle=80),
            op("outline", points=[[312, 226], [292, 210], [298, 194], [278, 178], [272, 160], [258, 150]], closed=False, width=2.2, weight=1)]
    return drawn("bell_side", dict(Size=[360, 256], Seed=seed, Paper="olive", Ops=ops), (180, 128))


def bell_yoke(seed):
    """What is bolted to its crown: the headstock's stub in its irons, the canons' ribbed loops."""
    rnd = np.random.default_rng(seed)
    wood = [op("form", points=box(2, 62, 40, 190), sharp=True, lo=0.25, hi=0.75, angle=90), op("form", points=box(40, 70, 52, 182), sharp=True, lo=0.55, hi=0.95),
            op("form", points=box(12, 62, 26, 190), sharp=True, lo=0.6, hi=0.95), op("rivets", path=[[19, 74], [19, 180]], spacing=22, r=2.6)]
    loops = [op("tube", spine=church.ring((44, q), 16, 14), width=10, style="groove", ribs=0.3, hi=0.85) for q in (98, 154)] + [op("form", points=box(48, 92, 62, 160), sharp=True, lo=0.3, hi=0.8)]
    size = dict(Size=[64, 256], Seed=seed)
    return over(drawn("bell_yoke_wood", dict(Paper="brown", Ops=wood, **size), (32, 128)), drawn("bell_yoke_loops", dict(Paper="olive", Ops=loops, **size), (32, 128)))


def bell_mouth(seed):
    """Its mouth straight on: the lip's thickness, the dark within, the clapper lying at the bottom of it."""
    ring = lambda r: [r1([120 + r * math.cos(t), 120 + r * math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    ops = [op("form", points=ring(116), lo=0.1, hi=0.6, width=2.0), op("form", points=ring(101), lo=0.85, hi=1.0, passes=4),
           op("outline", points=[r1([120 + 92 * math.cos(t), 120 + 92 * math.sin(t)]) for t in np.linspace(-2.8, -0.6, 10)], closed=False, width=1.4, weight=0.4),
           op("tube", spine=[[122, 60], [126, 150]], width=9, ribs=0, hi=0.9), op("ball", at=[128, 176], r=19)]
    return drawn("bell_mouth", dict(Size=[240, 240], Seed=seed, Paper="olive", Ops=ops), (120, 120))


BAYPICS = {"o0": ("o", 31011), "o1": ("o", 31022), "s0": ("s", 31031), "s1": ("s", 31042), "h0": ("h", 31051), "b0": ("b", 31061), "b1": ("b", 31073)}
PICTURES = {f"bay_{k}": (lambda v=v: bay(*v)) for k, v in BAYPICS.items()}
PICTURES.update(aisle=lambda: aisle(31101), slope=lambda: slope(31111), slope_b=lambda: slope_broken(Image.open(OUT / 'slope.png')), beam=lambda: beam(31121), jamb=lambda: jamb(31131), end=lambda: end(31141), sky=lambda: sky(31151), column=column,
                loft_deck=lambda: loft_deck(31161), loft_side=lambda: loft_side(31171), loft_post=lambda: loft_post(31181),
                heap_side=lambda: heap_side(31191), heap_slope=lambda: heap_slope(31201), tribune_side=lambda: tribune_side(31211), jam_side=lambda: jam_side(31221),
                jam_back=lambda: jam_back(31231),
                pew_back=lambda: pew_back(8011), pew_seat=lambda: pew_seat(31241), bell_side=lambda: bell_side(8002), bell_yoke=lambda: bell_yoke(8001), bell_mouth=lambda: bell_mouth(31251))


def bays():
    """The bays west to east: each kind's pictures in turn, so no two alike stand side by side."""
    seen, out = {}, []
    for kind in PLAN:
        n = seen[kind] = seen.get(kind, -1) + 1
        of = [k for k in BAYPICS if k[0] == kind]
        out.append(of[n % len(of)])
    return out


#--- The moon's way through the far wall: a picture of the whole of it, MOON_PRINT pixels a unit, white where nothing stands in its way.
#--- Soft: the pools lie 900 from the windows, where the thin bars have nearly closed up and only the rafters still draw a line.
MOON_TOP, MOON_FOOT, MOON_PRINT = -56.0, 236.0, 0.5


def moon():
    s = 2
    whole = np.zeros((round((MOON_FOOT - MOON_TOP) * s), BAY * BAYS * s), np.float32)
    for k, name in enumerate(bays()):
        a = 1.0 - np.asarray(Image.open(OUT / f"bay_{name}.png").getchannel("A"), np.float32) / 255.0
        rows = a[:round((MOON_FOOT - CORNICE) * PRINT)].copy()
        rows[round((222 - CORNICE) * PRINT):] = 0.0
        #--- A shutter's cracks let a thread through, not a pool.
        if name[0] == "s":
            rows *= 0.35
        if name[0] == "b":
            whole[:round((CORNICE - MOON_TOP) * s), k * BAY * s:(k + 1) * BAY * s] = rows[4]
        whole[round((CORNICE - MOON_TOP) * s):, k * BAY * s:(k + 1) * BAY * s] = rows
    image = Image.fromarray((whole * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(9.0))
    image.resize((round(BAY * BAYS * MOON_PRINT), round((MOON_FOOT - MOON_TOP) * MOON_PRINT)), Image.LANCZOS).save(OUT / "moon.png")


def profile():
    """The column's outline: every few rows, how far its ink reaches each side of its middle, strokes that stray off the shaft left out."""
    a = np.asarray(Image.open(OUT / "column.png").getchannel("A")) > 128
    mid, rows = a.shape[1] // 2, []
    for r in range(a.shape[0]):
        left, right = np.flatnonzero(~a[r, :mid]), np.flatnonzero(~a[r, mid:])
        rows.append(((mid - left[-1] - 1 if len(left) else mid) / PRINT, (right[0] if len(right) else mid) / PRINT))
    rows = np.asarray(rows)
    return [[q, *(float(round(v, 1)) for v in np.median(rows[max(0, (q - 6) * PRINT):(q + 6) * PRINT], axis=0))] for q in range(0, 1501, 12)]


def main() -> int:
    asked = set(sys.argv[1:])
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in PICTURES.items():
        if asked and name not in asked:
            continue
        started = time.time()
        image = make()
        image.save(OUT / f"{name}.png")
        print(f"{name}: {image.width}x{image.height}, {time.time() - started:.0f} s", flush=True)
    if asked and "moon" not in asked:
        return 0
    moon()
    moon_deck()
    doc = {
        "Ground": GROUND, "Distance": DISTANCE, "Eye": EYE, "WallZ": WALL_Z, "WallThick": WALL_THICK, "AisleZ": AISLE_Z, "Cornice": CORNICE,
        "Ridge": RIDGE, "RidgeZ": RIDGE_Z, "West": WEST, "East": EAST, "Bay": BAY, "First": FIRST, "Pier": PIER, "Bays": bays(),
        "Arch": [[p[0], p[1] + CORNICE] for p in door()], "Window": [[p[0], p[1] + CORNICE] for p in window()],
        "Holes": {k: [[p[0], p[1] + CORNICE] for p in broken(v[1])] for k, v in BAYPICS.items() if v[0] == "b"},
        "Column": profile(), "Moon": list(MOON), "MoonTop": MOON_TOP, "MoonFoot": MOON_FOOT,
        "Loft": {"West": LOFT_WEST, "East": LOFT_EAST, "Rail": LOFT_RAIL, "Boards": LOFT_BOARDS, "Joists": LOFT_JOISTS, "Posts": LOFT_POSTS, "JoistAt": JOIST_AT,
                 "JoistWide": JOIST_WIDE, "Mid": LOFT_MID, "MoonArea": list(DECK_AREA)},
        "Fallen": {"Deep": DEEP, "HeapX": HEAP_X, "HeapY": HEAP_Y, "Slope": SLOPE, "Tribune": TRIBUNE, "Rail": RAIL, "Jam": [JAM_X0, JAM_X1, JAM_TOP, JAM_MASS, JAM_FOOT],
                   "JamBack": [JAM_X0 - church.JAM_OVER, JAM_TOP, church.JAM[0], church.JAM[1]]},
        "Pews": {"Deep": PEW_DEEP, "Seats": PEW_SEATS, "Rows": PEW_ROWS},
        "Bell": {"Pad": BELL_PAD, "Z": BELL_Z, "Axis": BELL_AXIS, "Profile": BELL_PROFILE},
    }
    (CHURCH / "nave.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
