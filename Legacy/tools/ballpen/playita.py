"""L3's opening in pen (Fabio, 2026-11-30): the beach where they landed, the coral terrace that was the guitar's first half, the cliff and
valley that were its second, and the wreck's cargo in the valley.

- **The guitar's walk lines stand.** TERRAIN01 and TERRAIN02 carried the moon, the lift, the bone and the rock (PATRIA 3.4, the headstock,
  the bone, the rock), so the two pieces keep their Position, Scale 0.7 and Surfaces and only their picture changes: drawn at the size seen
  and printed at the photograph's size (`Print`), so every vertex lands where it was. The headstock is the lip of a wave-cut notch in the
  seboruco, the neck its back wall; the gully is a cleft in the rock.
- **The first piece keeps only the flat around the boat**: the fallen log from 690 to 1760, redrawn from its own silhouette with broken
  ends, lying in the sand. The crown rock, the log's head, its hump and the boulder are gone; new beach runs from the frame's edge to it
  and on to the terrace.
- **The plane has depth** over the new beach and the guitar's tops and floors (plane.FAR, plane.NEAR), easing to the old strip over the
  boat's flat, at the terrace's lips and faces, and where the valley meets the mossy rise.
- **The cargo** (2026-12-12, in place of the pulley): the wreck's crates in a heap hold the barrel at the shelf's height; a second
  barrel lying loose is rolled to its foot to climb it, a torn net hangs down its east side (BP1867-1870).
- **The beach before the terrace** (Fabio, 2026-12-06: "a few screens of typical cuban beach, lots of uva caletas, coconut trees,
  mangrove, birds eating small crustaceos, sand, dunes"): everything from 1580 east moved EAST (5000) to make room for it. Two dunes, the
  mangrove in the hollow between them, wet sand with crabs' holes where the sandpipers feed (shorebirds.py), the sand hole (rainholes.py,
  moved here from 1780 because it came too soon), a last rise and the descent to the terrace's foot.
- **The lift rises out of steam** (Fabio, 2026-12-06): the moon is gone; the crate stands on the deck itself, holding it down over a
  steaming fissure, and the deck is drawn in pen (it was GR014's photograph). Shove or drag the crate off and it rises out of the steam.
  Since 2026-12-11 the deck is a seboruco slab on an iron ram (BP1428), a lip of stones over the fissure (BP1429), and the crate a big
  old ship's crate that floated off.
- **The barrel, the hatch and the mast** (Fabio, 2026-12-11): the rock is a ship's barrel on L12's ditch trunk's body (BP1843-1845), the plate a
  hatch board in the sand (BP1846), the stump a broken mast among stones that the hatch levers over (BP1847-1848).

Writes each art/ballpen/<Name>.json and its sheet entry; tools/levels/l3_playita.py lays them into L3.json. Change this and rerun it:
    py tools/ballpen/playita.py
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'levels'))
import landing
import plane as P
import trocha
import trocha_beats
from palmar import write, r1
from terrain import upsert
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

IMAGES = landing.IMAGES

#--- The guitar's two pieces as L3.json has them: Position, Scale, the photograph's size, and the walk lines in its pixels.
#--- Its east end is Fabio's (2026-11-30, the bone and the second crate gone): past the crest the terrace climbs on to a peak of its own
#--- (v34, world 5546, 306), and a groove narrower than he is (v35-v37) parts it from the cliff's lip; the groove's far side runs up the
#--- cliff's face (v38) to just under the lip at 5597, 179, so the lip is a jump and a catch from the peak. Printed wider for it.
#--- Everything from here east stood EAST further west before the beach of 2026-12-06.
EAST = 5000


def e(x):
    return x + EAST


T1 = dict(pos=(e(2572), 184), size=(4330, 835), lines=[[[74, 822], [135, 746], [196, 689], [277, 665], [376, 646], [498, 637], [577, 651], [662, 665], [863, 723], [919, 748],
          [941, 766], [959, 789], [1059, 768], [1119, 692], [1145, 693], [1340, 741], [1443, 731], [2267, 705], [2345, 656], [2373, 581], [2361, 499], [1972, 193],
          [1913, 54], [1938, 34], [1972, 39], [1972, 39], [3106, 427], [3195, 440], [3320, 425], [3439, 389], [3831, 272], [3954, 240], [4083, 197], [4183, 171],
          [4249, 174], [4263, 223], [4283, 269], [4309, 226], [4319, 23]]])
PEAK, GROOVE = 34, (35, 36, 37, 38)
#--- The dome over the dip (its second line) was the guitar's head drawn over the ground; it is left out with the picture.
T2 = dict(pos=(e(5538), 130), size=(4393, 912), lines=[[[85, 70], [113, 49], [1077, 537], [1124, 561], [1806, 469], [1830, 493], [2062, 828], [2094, 849], [2132, 870],
          [3014, 870], [3235, 804], [3270, 818], [3307, 858], [3349, 884], [3419, 882], [3493, 840], [3603, 788], [3751, 757], [3880, 731], [4008, 727], [4156, 762],
          [4245, 807], [4315, 884]]])
K = 0.7


def world(piece, v):
    return (piece['pos'][0] + v[0] * K, piece['pos'][1] + v[1] * K)


def W(piece, i):
    return world(piece, piece['lines'][0][i])


#--- The fallen log as it lies: its picture's Position and Scale, and the stretch kept, in its printed pixels.
LOG = dict(pos=(100, 208), name='BP264FALLENLOG', x0=843, x1=2372)

#--- The new beach's walk line, world x and y: the flat round the boat is the log's own line (701 to 1653), as it was. Past it (2026-12-06)
#--- the first dune (crest 2600), the hollow with the mangrove, the second dune (crest 3700), the wet sand, the sand hole's rims at 690 (the
#--- hole is its own piece, HOLE), a last rise, and down to the terrace's foot as the beach went before.
BEACH = [(-20, 606), (140, 598), (300, 606), (460, 628), (600, 647), (701, 652), (967, 656), (1302, 692), (1450, 679), (1653, 682),
         (1900, 686), (2150, 684), (2330, 652), (2480, 628), (2600, 624), (2720, 640), (2860, 676), (3000, 688), (3200, 690), (3400, 654),
         (3560, 612), (3700, 598), (3820, 606), (3960, 640), (4120, 682), (4300, 692), (4560, 690), (4700, 690), (6520, 690), (6700, 676),
         (6860, 660), (7000, 664), (7150, 684), (7300, 692), (e(2420), 694), (e(2520), 740), (e(2600), 758), (e(2630), 757)]
BEACH_X0, BEACH_X1 = -20, e(2650)
#--- Where the beach of 2026-12-06 starts, east of the boat's flat.
NEW_X0 = 1580
#--- The sand hole (rainholes.py) is its own piece over HOLE; its floor from HOLE_FLOOR, its ramp down to it from 760 west of it.
HOLE = (4700, 6520)
HOLE_FLOOR = 5660
BOTTOM = 790

#--- The plane over each walkable line: (world x, far, near), eased between.
STRIP = P.STRIP
DEEP = (P.FAR, P.NEAR)
BEACH_PLANE = P.Plane([(-20, *DEEP), (560, *DEEP), (690, *STRIP), (1440, *STRIP), (1580, *DEEP), (e(2650), *DEEP)])
FLOOR_PLANE = P.Plane([(e(2600), *DEEP), (e(3880), *DEEP), (e(4080), 48, 40), (e(4162), 24, 16)])
#--- Every tread thins to nothing at a lip or the top of a face, so it never ends in a ruled edge.
HEAD_PLANE = P.Plane([(e(3911), 3, 3), (e(3990), 50, 42), (e(4040), *DEEP), (e(5440), *DEEP), (e(5510), 36, 28), (e(5546), 3, 3)])
PEAK_PLANE = P.Plane([(e(5597), 3, 3), (e(5660), 46, 38), (e(5720), *DEEP), (e(6770), *DEEP), (e(6819), 3, 3)])
VALLEY_PLANE = P.Plane([(e(6981), 3, 3), (e(7040), *DEEP), (e(8330), *DEEP), (e(8558), *STRIP)])


def at(line, x):
    xs, ys = [p[0] for p in line], [p[1] for p in line]
    return float(np.interp(x, xs, ys))


def A_at(pts, x):
    """A line's y at x, the line given as points (arrays or pairs)."""
    return float(np.interp(x, [p[0] for p in pts], [p[1] for p in pts]))


def dense(pts, step=5.0):
    return landing.dense(np.asarray(pts, float), step, closed=False)


def jag(rnd, pts, amp=3.0, step=9.0, closed=False):
    """A rock's edge: the line broken into short straight runs, each knocked a little off it, as coral rock fractures."""
    p = landing.dense(np.asarray(pts, float), step, closed=closed)
    d = np.gradient(p, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    off = rnd.uniform(-amp, amp, len(p))
    off[0] = off[-1] = 0 if not closed else off[0]
    return p + n * off[:, None]


def clip_runs(mask, pts, least=8, every=3):
    """The pieces of a path inside a mask, as outline points."""
    return [landing.thin(run, every) for run in landing.runs_inside(mask, landing.resample_path(np.asarray(pts, float)), least)]


#--- Seboruco: the dog's-tooth coral rock of the south coast. A form shaded from the upper left, beds across it, its face eaten into
#--- cavities, dark in their hollows with a lit lower lip, pits everywhere; darker on faces turned from the light.
def seboruco(rnd, poly, w, h, beds=48, holes=1.0, lo=0.1, hi=0.72, faces=(), hint=None, angle=68, joints=0):
    pts = [r1(q) for q in poly]
    ops = [{'Op': 'form', 'Points': pts, 'Sharp': True, 'Lo': lo, 'Hi': hi, 'Angle': angle, 'Width': 2.0, 'Spacing': 2.6}]
    m = landing.polymask((h, w), pts)
    inner = landing.shrink(m, 4)
    ys, xs = np.nonzero(inner)
    if len(xs) and joints:
        #--- Joints: the rock split into blocks, each crack shaded on its far side, its block a little darker or lighter than the next.
        x = xs.min() + rnd.uniform(0.4, 1.0) * joints
        while x < xs.max() - 40:
            col = np.nonzero(inner[:, int(x)])[0]
            if len(col) > 40:
                top_y, bot_y = col.min(), col.max()
                pts_j, y, xx = [], top_y + rnd.uniform(0, 30), x
                while y < bot_y:
                    pts_j.append([xx, y])
                    y += rnd.uniform(14, 34)
                    xx += rnd.normal(0, 7)
                for run in clip_runs(inner, pts_j, 20):
                    ops.append({'Op': 'outline', 'Points': run, 'Width': round(rnd.uniform(1.5, 2.2), 1), 'Weight': 1.1})
                    band = [[q[0] + 1, q[1]] for q in run] + [[q[0] + 16, q[1]] for q in run[::-1]]
                    ops.append({'Op': 'shadow', 'Points': [r1(q) for q in band], 'Edge': run, 'Reach': 14, 'Hi': 0.8})
            x += joints * rnd.uniform(0.6, 1.4)
    for f in faces:
        for fp in landing.outer(landing.polymask((h, w), f['Region']) & inner, least=60):
            ops.append(dict({'Op': 'hatch', 'Region': [r1(q) for q in fp]}, **{k: v for k, v in f.items() if k != 'Region'}))
    ys, xs = np.nonzero(inner)
    if not len(xs):
        return ops
    #--- Beds: long waved lines across, broken where the rock is broken.
    y0, y1 = ys.min(), ys.max()
    for y in np.arange(y0 + rnd.uniform(10, beds), y1, beds * rnd.uniform(0.8, 1.2)):
        line = [[x, y + 7 * np.sin(x / rnd.uniform(90, 160) + rnd.uniform(0, 6)) + rnd.normal(0, 1.2)] for x in np.arange(xs.min() - 10, xs.max() + 10, 24.0)]
        for run in clip_runs(inner, line, 30):
            if rnd.random() < 0.8:
                ops.append({'Op': 'outline', 'Points': run, 'Width': round(rnd.uniform(0.9, 1.4), 1), 'Weight': 0.8})
    #--- Fractures down the beds.
    for _ in range(int(len(xs) / 14000) + 1):
        j = rnd.integers(len(xs))
        p, hd = [np.array([xs[j], ys[j]], float)], np.pi / 2 + rnd.normal(0, 0.3)
        for _ in range(int(rnd.uniform(6, 16))):
            hd += rnd.normal(0, 0.3)
            p.append(p[-1] + rnd.uniform(5, 9) * np.array([np.cos(hd), np.sin(hd)]))
        for run in clip_runs(inner, p, 10):
            ops.append({'Op': 'outline', 'Points': run, 'Width': round(rnd.uniform(1.0, 1.6), 1)})
    #--- Cavities: the dark of each hollow worked in scribble, the rock's lip under it caught by the light.
    for _ in range(int(len(xs) / 520 * holes)):
        j = rnd.integers(len(xs))
        cx, cy = float(xs[j]), float(ys[j])
        rx = rnd.uniform(2.5, 12) * (1.6 if rnd.random() < 0.12 else 1.0)
        ry = rx * rnd.uniform(0.45, 0.75)
        t = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        ring = [[cx + rx * np.cos(a) * rnd.uniform(0.7, 1.2), cy + ry * np.sin(a) * rnd.uniform(0.7, 1.2)] for a in t]
        if not all(inner[int(min(max(y, 0), h - 1)), int(min(max(x, 0), w - 1))] for x, y in ring):
            continue
        if rx > 4:
            ops.append({'Op': 'scribble', 'Region': [r1(q) for q in ring], 'Density': round(rnd.uniform(1.2, 2.2), 1)})
            ops.append({'Op': 'outline', 'Points': [r1([cx - rx * 0.9, cy + ry * 0.4]), r1([cx, cy + ry * 1.15]), r1([cx + rx * 0.9, cy + ry * 0.4])], 'Width': 1.0, 'Weight': 0.9})
        else:
            ops.append({'Op': 'dot', 'At': r1([cx, cy]), 'R': round(rx * 0.55, 1)})
    for _ in range(int(len(xs) / 500 * holes)):
        j = rnd.integers(len(xs))
        ops.append({'Op': 'dot', 'At': [int(xs[j]), int(ys[j])], 'R': round(rnd.uniform(0.7, 1.6), 1)})
    if hint:
        ops += hint
    return ops


def shells_and_wrack(rnd, far, near, x0, x1, wrack=0.32, shells=6, coconuts=0.6, holes=4, sargazo=True):
    """What the sea leaves on a stony beach, lying on its top face in the face's own depth: a line of sargassum where the last tide
    reached, shells, a husked coconut, crabs' holes. far, near: the face's edges as (x, y) arrays on the tread's card; per 1000px."""
    ops = []
    fy = lambda x: float(np.interp(x, far[:, 0], far[:, 1]))
    ny = lambda x: float(np.interp(x, near[:, 0], near[:, 1]))
    depth = lambda x, k: fy(x) + (ny(x) - fy(x)) * k
    n = (x1 - x0) / 1000
    if sargazo:
        #--- The wrack line: clumps of weed, broken, wandering about a line a third of the way in.
        x = x0 + rnd.uniform(0, 40)
        drift = rnd.uniform(-0.06, 0.06)
        while x < x1:
            run = rnd.uniform(60, 220)
            e = min(x + run, x1)
            while x < e:
                k = np.clip(wrack + drift + 0.05 * np.sin(x / 70), 0.12, 0.8)
                y = depth(x, k)
                s = rnd.uniform(0.6, 1.0) * (0.6 + 0.8 * k)
                rx, ry = rnd.uniform(4, 11) * s, rnd.uniform(1.4, 3.0) * s
                ops.append({'Op': 'scribble', 'Region': [r1([x - rx, y]), r1([x - rx * 0.3, y - ry]), r1([x + rx, y - ry * 0.4]), r1([x + rx * 0.6, y + ry])], 'Density': round(rnd.uniform(0.6, 1.3), 1)})
                if rnd.random() < 0.35:
                    ops.append({'Op': 'outline', 'Points': [r1([x - rx, y + rnd.uniform(-1, 1)]), r1([x, y - ry * 1.4]), r1([x + rx * 1.3, y + rnd.uniform(-1, 1)])], 'Width': 0.8, 'Weight': 0.8})
                x += rnd.uniform(5, 13)
                drift += rnd.normal(0, 0.01)
            x += rnd.uniform(40, 160)
    for _ in range(int(shells * n + rnd.random())):
        x = rnd.uniform(x0 + 20, x1 - 20)
        k = rnd.uniform(0.15, 0.95)
        y = depth(x, k)
        s = 0.55 + 0.75 * k
        rx, ry = rnd.uniform(4, 7) * s, rnd.uniform(2.4, 3.6) * s
        #--- A fan shell seen a little from above: its ribs running to the hinge.
        fan = [r1([x - rx, y]), r1([x - rx * 0.7, y - ry]), r1([x + rx * 0.7, y - ry]), r1([x + rx, y]), r1([x, y + ry * 0.7])]
        ops.append({'Op': 'form', 'Points': fan, 'Lo': 0.0, 'Hi': 0.35, 'Passes': 1, 'Width': 1.0})
        for a in (-0.6, -0.2, 0.2, 0.6):
            ops.append({'Op': 'outline', 'Points': [r1([x, y + ry * 0.6]), r1([x + rx * a, y - ry * 0.8])], 'Width': 0.7, 'Weight': 0.7})
    for _ in range(int(coconuts * n + rnd.random())):
        x = rnd.uniform(x0 + 30, x1 - 30)
        k = rnd.uniform(0.3, 0.9)
        y = depth(x, k)
        s = 0.6 + 0.6 * k
        rx, ry = 9 * s, 6.5 * s
        nut = [r1([x + rx * np.cos(a) * rnd.uniform(0.9, 1.08), y - ry * 0.5 + ry * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]
        ops.append({'Op': 'form', 'Points': nut, 'Lo': 0.15, 'Hi': 0.85, 'Angle': 30})
        ops.append({'Op': 'outline', 'Points': [r1([x - rx * 0.6, y - ry * 0.9]), r1([x - rx * 0.1, y - ry * 1.3]), r1([x + rx * 0.5, y - ry * 1.0])], 'Width': 0.8})
        ops.append({'Op': 'shadow', 'Points': [r1([x - rx * 1.2, y + ry * 0.3]), r1([x + rx * 1.6, y + ry * 0.3]), r1([x + rx * 1.6, y + ry * 1.0]), r1([x - rx * 1.2, y + ry * 1.0])],
                    'Edge': [r1([x - rx, y + ry * 0.45]), r1([x + rx * 1.3, y + ry * 0.45])], 'Reach': 4})
    for _ in range(int(holes * n + rnd.random())):
        x = rnd.uniform(x0 + 20, x1 - 20)
        k = rnd.uniform(0.2, 0.9)
        y = depth(x, k)
        r = 1.6 + 1.6 * k
        ops.append({'Op': 'scribble', 'Region': [r1([x - r * 1.4, y]), r1([x, y - r * 0.6]), r1([x + r * 1.4, y]), r1([x, y + r * 0.6])], 'Density': 2.2})
        ops.append({'Op': 'outline', 'Points': [r1([x - r * 3, y + r * 0.8]), r1([x, y + r * 1.6]), r1([x + r * 3, y + r * 0.8])], 'Width': 0.7, 'Weight': 0.6})
    return ops


def rock_top(rnd, far, near, x0, x1, holes=40):
    """The terrace's top face: bare seboruco, pitted and cavitied, with sand caught in its hollows."""
    ops = []
    fy = lambda x: float(np.interp(x, far[:, 0], far[:, 1]))
    ny = lambda x: float(np.interp(x, near[:, 0], near[:, 1]))
    n = (x1 - x0) / 1000
    for _ in range(int(holes * n)):
        x = rnd.uniform(x0 + 10, x1 - 10)
        k = rnd.uniform(0.05, 0.95)
        y = fy(x) + (ny(x) - fy(x)) * k
        s = 0.5 + 0.9 * k
        rx, ry = rnd.uniform(3, 9) * s, rnd.uniform(1.2, 2.6) * s
        ops.append({'Op': 'scribble', 'Region': [r1([x - rx, y]), r1([x - rx * 0.2, y - ry]), r1([x + rx, y - ry * 0.3]), r1([x + rx * 0.4, y + ry])], 'Density': round(rnd.uniform(1.0, 2.0), 1)})
        ops.append({'Op': 'outline', 'Points': [r1([x - rx, y + ry * 0.5]), r1([x, y + ry * 1.3]), r1([x + rx, y + ry * 0.5])], 'Width': 0.8, 'Weight': 0.7})
    for _ in range(int(holes * 3 * n)):
        x = rnd.uniform(x0 + 10, x1 - 10)
        k = rnd.uniform(0.0, 1.0)
        ops.append({'Op': 'dot', 'At': r1([x, fy(x) + (ny(x) - fy(x)) * k]), 'R': round(rnd.uniform(0.6, 1.4), 1)})
    return ops


def tread(n, stem, line, plane, paper, op=None, extra=None, grass=None, note=''):
    """A walkable line's top face, deep on the plane, split along his line into FAR (behind him) and NEAR (passable, in front of what
    sinks), and the grass at its near edge: as tools/ballpen/terrain.py lays them. line: world (x, y). Returns sheet entries and objects."""
    line = [list(map(float, p)) for p in line]
    xs = sorted(set([p[0] for p in line] + [x for x in plane.xs if line[0][0] < x < line[-1][0]]))
    line = [[x, at(line, x)] for x in xs]
    fd = [plane.far(x) for x, _ in line]
    nd = [plane.near(x) for x, _ in line]
    x0 = int(np.floor(line[0][0])) - 6
    wid = int(np.ceil(line[-1][0])) + 6 - x0
    ty = int(np.floor(min(y - f for (_, y), f in zip(line, fd)))) - 8
    th = int(np.ceil(max(y + d for (_, y), d in zip(line, nd)))) - ty + 26
    tl = [[x - x0, y - ty] for x, y in line]
    far_edge = [r1([x, y - f]) for (x, y), f in zip(tl, fd)]
    near_edge = [r1([x, y + d]) for (x, y), d in zip(tl, nd)]
    t, l = f'BP{n:04d}TREAD{stem}', f'BP{n + 1:04d}LIP{stem}'
    ops = [dict({'Op': 'tread', 'Far': far_edge, 'Near': near_edge}, **(op or {}))]
    if extra:
        ops += extra(np.asarray(far_edge), np.asarray(near_edge), 0, wid)
    write(t, {'Note': f'The top face over {note}, seen a little from above.', 'Size': [wid, th], 'Seed': 1896 + n, 'Paper': paper, 'Ops': ops})
    lip = [[x, y + 6] for x, y in near_edge]
    fields = {k: v for k, v in (grass or {}).items() if k != 'Runs'}
    write(l, {'Note': f"Beach grass along {t}'s near edge, over his feet.", 'Size': [wid, th], 'Seed': 1897 + n,
              'Ops': [dict({'Op': 'grass', 'Line': lip, 'X0': a - x0, 'X1': b - x0}, **fields) for a, b in (grass or {}).get('Runs', [])]})
    #--- In the card's pixels: cut in world x (before 2026-12-11) every half but BA's was split flat at its first point's height.
    cut = [[round(x - x0, 1), round(y - ty)] for x, y in line] + [[wid + 10, round(line[-1][1] - ty)]]
    cut = [[-10, round(line[0][1] - ty)]] + cut
    entries = [{'Name': t + 'FAR', 'Note': f'Far half of {t}, above the line he walks: a Tread.', 'From': t, 'Line': cut, 'Keep': 'above'},
               {'Name': t + 'NEAR', 'Note': 'Near half of the same face, below his line: passable, in front of what sinks.', 'From': t, 'Line': cut, 'Keep': 'below'},
               {'Name': l, 'Note': f"Beach grass along {t}'s near edge, on its canvas."}]
    objs = [{'kind': 'still', 'Id': f'playita {stem.lower()} tread', 'Position': [x0, ty], 'TextureName': t + 'FAR', 'FrontTexture': l, 'Scale': 1, 'Intent': 'Still', 'Tread': True},
            {'kind': 'still', 'Id': f'playita {stem.lower()} tread near', 'Position': [x0, ty], 'TextureName': t + 'NEAR', 'Scale': 1, 'Intent': 'Still', 'Passable': True}]
    return entries, objs


def sand_top(y, near, h):
    """A ground's top under a tread: the near edge, kept on the card; never above his line, or the near half no longer hides it (2026-12-11)."""
    return min(y + near, max(h - 34, min(y + 6, h - 4)))


#--- The beach from the frame's edge to the terrace: sand and cobbles, the seboruco breaking through it, in two pieces.
def beach_piece(n, stem, x0, x1, seed, rocks):
    """A stretch of the beach's earth under the tread: ocre sand dark with depth and full of stones; seboruco outcrops on gris stacked
    over it where rocks says (world x0, x1, how high under the line, how deep)."""
    rnd = np.random.default_rng(seed)
    gy = int(np.floor(min(at(BEACH, x) for x in np.arange(x0, x1, 4)))) - 12
    w, h = x1 - x0, BOTTOM - gy
    near = lambda x: BEACH_PLANE.near(x)
    #--- Where the line is low the near half runs past the frame's foot: the sand's top is kept on the card, under the tread.
    top = [r1([x - x0, sand_top(at(BEACH, x) - gy, near(x), h)]) for x in np.arange(x0 - 20, x1 + 21, 20)]
    sand = {'Note': f'L3 beach under the landing, {x0} to {x1}: sand and stones.', 'Size': [w, h], 'Seed': seed, 'Paper': 'ocre', 'Joins': 'x',
            'Ops': [{'Op': 'ground', 'Line': top, 'Depth': 260, 'Lo': 0.05, 'Hi': 0.55, 'Pebbles': 2.6, 'Hints': []}]}
    rock_ops = []
    for rx0, rx1, sink, deep, hint in rocks:
        xs = np.arange(rx0, rx1 + 1, 18.0)
        topline = [[x - x0, at(BEACH, x) - gy + near(x) + sink + 14 * np.sin((x - rx0) / (rx1 - rx0) * np.pi) * -1] for x in xs]
        #--- Its foot clear of the card's sides, so the next piece's edge cuts no rock (2026-12-12, the join at 1580).
        poly = jag(rnd, topline, 3.5).tolist() + [[min(rx1 - x0 + 30, w - 10), h + 4], [max(rx0 - x0 - 30, 10), h + 4]]
        rock_ops += seboruco(rnd, poly, w, h, beds=40, holes=1.2, lo=0.18, hi=0.8, hint=hint)
    rock = {'Note': f'Seboruco through the beach, {x0} to {x1}; stacked over {stem}.', 'Size': [w, h], 'Seed': seed + 1, 'Paper': 'gris', 'Ops': rock_ops}
    ground_name, rock_name = f'BP{n:04d}BEACH{stem}', f'BP{n + 1:04d}BEACH{stem}ROCK'
    write(ground_name, sand)
    write(rock_name, rock)
    line = [[x, at(BEACH, x)] for x in sorted(set([x0 + 2, x1 - 2] + [p[0] for p in BEACH if x0 < p[0] < x1]))]
    surface = [[2, h - 2]] + [[int(round(x - x0)), int(round(y - gy))] for x, y in line] + [[w - 2, h - 2]]
    obj = {'kind': 'sloped', 'Id': f'playita beach {stem.lower()}', 'Position': [x0, gy], 'Surfaces': [{'Vertices': surface}], 'TextureName': ground_name, 'Scale': 1,
           'Intent': 'Sloped'}
    return [{'Name': ground_name, 'Note': sand['Note'], 'Stack': [rock_name]}], obj


def conduit(x, y, length, angle, width=16):
    """The biomechanical hint for a rock: a grooved conduit coming out of it and going back in, a collar on it."""
    a = np.radians(angle)
    pts = [[x, y], [x + length * 0.5 * np.cos(a), y + length * 0.5 * np.sin(a) - 8], [x + length * np.cos(a), y + length * np.sin(a)]]
    return [{'Op': 'tube', 'Spine': [r1(p) for p in pts], 'Width': [width, width * 0.8], 'Style': 'groove', 'Bands': [0.4], 'Hi': 0.85}]


#--- The terrace's and the cliff's cards run on under the view's foot (y 768) as sand, so their sand's top can lie under his line in the
#--- hollows, where the near half hides it (2026-12-11): the photographs' print, grown down, nothing above moved.
BELOW = 60


def deeper(piece):
    """The print size grown down by BELOW, and the card's height at K."""
    w, h = piece['size']
    return [w, h + BELOW], int(round((h + BELOW) * K))


#--- The terrace (TERRAIN01): the beach running to the foot of a seboruco terrace, its lip the old headstock, a notch under it.
def terrace(n):
    rnd = np.random.default_rng(1045)
    piece = T1
    Wd, Hd = int(round(piece['size'][0] * K)), int(round(piece['size'][1] * K))
    v = [np.array(p, float) * K for p in piece['lines'][0]]
    #--- The sand under everything: the floor's line, run on under the rock to the east and cut off past the terrace's end.
    floor = [r1(q) for q in v[:18]] + [r1([v[18][0], v[17][1] + 10]), r1([Wd + 20, v[17][1] + 20])]
    sand_ops = [{'Op': 'ground', 'Line': [[q[0], sand_top(q[1], FLOOR_PLANE.near(q[0] + piece['pos'][0]), deeper(piece)[1])] for q in floor], 'Depth': 240, 'Lo': 0.05, 'Hi': 0.55,
                 'Pebbles': 2.4, 'Hints': []},
                {'Op': 'fill', 'Points': [[v[GROOVE[0]][0], -10], [Wd + 30, -10], [Wd + 30, Hd + 10], [v[GROOVE[0]][0], Hd + 10]], 'Cut': True}]
    #--- The rock: the lip (headstock) to the crest and down the gully's west wall; the neck its foot; the notch's back wall under the lip.
    top = v[22:PEAK + 1]
    face = [v[17] + [6, 14], v[18], v[19], v[20]]
    under = [v[20], v[21], v[22]]
    rock_outline = jag(rnd, [q.tolist() for q in under], 2.5).tolist()[:-1] + [q.tolist() for q in top] \
        + jag(rnd, [v[GROOVE[0]].tolist(), [v[GROOVE[1]][0] - 6, v[GROOVE[1]][1] + 60], [v[GROOVE[1]][0] - 4, Hd + 6]], 3).tolist()[1:] + [[v[17][0] - 4, Hd + 6]] \
        + jag(rnd, [q.tolist() for q in face], 2.5).tolist()
    poly = landing.dense(np.asarray(rock_outline, float), 5.0)
    #--- The notch's back wall: set back under the lip, its west edge curving from the floor up into the lip's underside.
    tip = v[22]
    #--- It stands on the floor's far edge, so the floor's top face runs into the notch in front of it.
    ox = piece['pos'][0]
    floor_far = lambda x: A_at(v[:18], x) - FLOOR_PLANE.far(x + ox)
    fx0 = v[17][0] - 150
    back = jag(rnd, [[fx0, floor_far(fx0)], [tip[0] + 84, v[17][1] - 120], [tip[0] + 60, tip[1] + 170], [tip[0] + 34, tip[1] + 80], tip.tolist()], 4).tolist()
    foot = [[x, floor_far(x)] for x in np.arange(v[17][0], fx0, -12.0)]
    notch = back + jag(rnd, [q.tolist() for q in under[::-1]], 2.0).tolist()[1:] + [v[19].tolist(), v[18].tolist(), [v[17][0] + 6, floor_far(v[17][0])]] + foot
    hw, hh = Wd, Hd
    notch_ops = seboruco(rnd, landing.dense(np.asarray(notch, float), 5.0), hw, hh, beds=36, holes=1.4, lo=0.42, hi=0.95, angle=40)
    notch_ops.append({'Op': 'shadow', 'Points': [r1(q) for q in notch], 'Edge': [r1(q) for q in under[::-1]], 'Reach': 70, 'Hi': 1.0})
    faces = [{'Region': [r1(q) for q in [v[PEAK], v[GROOVE[0]], [v[GROOVE[1]][0], Hd], [v[PEAK][0] - 120, Hd], [v[PEAK][0] - 90, v[PEAK][1] + 50]]], 'Lo': 0.35, 'Hi': 0.9, 'Angle': 40},
             {'Region': [r1(q) for q in [v[20], v[21], v[22], [tip[0] + 60, tip[1] + 40], [v[20][0] - 30, v[20][1] + 20]]], 'Lo': 0.4, 'Hi': 0.95, 'Angle': 20}]
    hint = conduit(v[28][0] + 30, v[28][1] + 140, 150, 15, 18) + [{'Op': 'port', 'At': r1([v[27][0] + 70, v[27][1] + 100]), 'R': 15, 'Ribbed': True}]
    rock_ops = notch_ops + seboruco(rnd, poly, Wd, Hd, beds=52, holes=1.0, lo=0.14, hi=0.75, faces=faces, hint=hint, joints=210)
    #--- The groove: a cleft worked dark from the peak's edge down past the frame, under the cliff's face.
    cleft = [v[GROOVE[0]], v[GROOVE[1]], v[GROOVE[2]], v[GROOVE[3]], [v[GROOVE[3]][0] + 6, v[GROOVE[3]][1] - 12], [v[GROOVE[3]][0] + 8, Hd + 6], [v[GROOVE[1]][0] - 4, Hd + 6]]
    rock_ops.append({'Op': 'fill', 'Points': [r1(q) for q in cleft]})
    rock_ops.append({'Op': 'hatch', 'Region': [r1(q) for q in cleft], 'Lo': 0.75, 'Hi': 1.0, 'Angle': 80})
    rock_ops.append({'Op': 'scribble', 'Region': [r1(q) for q in cleft[1:]], 'Density': 1.3})
    #--- The lip's underside casts down over the face of the neck.
    rock_ops.append({'Op': 'shadow', 'Points': [r1(q) for q in [v[20], v[21], v[22], [tip[0] + 20, tip[1] + 40], [v[20][0] - 10, v[20][1] + 50]]],
                     'Edge': [r1(q) for q in under], 'Reach': 26})
    sand_name, rock_name = f'BP{n:04d}TERRACE', f'BP{n + 1:04d}TERRACEROCK'
    note = "L3's seboruco terrace over the beach, where TERRAIN01 (the guitar's first half) was: TERRAIN01's walk lines, printed at its size."
    write(sand_name, {'Note': note, 'Size': [Wd, deeper(piece)[1]], 'Seed': 1045, 'Paper': 'ocre', 'Print': deeper(piece)[0], 'Ops': sand_ops})
    write(rock_name, {'Note': 'The terrace\'s rock, stacked over ' + sand_name, 'Size': [Wd, deeper(piece)[1]], 'Seed': 1046, 'Paper': 'coral', 'Print': deeper(piece)[0], 'Ops': rock_ops})
    return [{'Name': sand_name, 'Note': note, 'Stack': [rock_name]}], sand_name


#--- The cliff (TERRAIN02): the far lip of the gully, the terrace's slope down to the valley, the valley's sand floor, the bump, the dip.
def cliff(n):
    rnd = np.random.default_rng(1047)
    piece = T2
    Wd, Hd = int(round(piece['size'][0] * K)), int(round(piece['size'][1] * K))
    v = [np.array(p, float) * K for p in piece['lines'][0]]
    ox = piece['pos'][0]
    floor = [r1([v[0][0] + 40, v[8][1] + 30])] + [r1(q) for q in v[6:]] + [r1([Wd + 20, v[22][1]])]
    sand_ops = [{'Op': 'ground', 'Line': [[q[0], sand_top(q[1], VALLEY_PLANE.near(q[0] + ox), deeper(piece)[1])] for q in floor], 'Depth': 240, 'Lo': 0.05, 'Hi': 0.55, 'Pebbles': 2.4, 'Hints': []},
                {'Op': 'fill', 'Points': [[-20, -10], [v[0][0] + 20, -10], [v[0][0] + 20, Hd + 10], [-20, Hd + 10]], 'Cut': True}]
    #--- The gully's east wall under the lip, the notch cut back into it; the slope; the wall down into the valley sinking into the sand.
    wall = jag(rnd, [[v[0][0] - 2, Hd + 6], [v[0][0] + 2, 420], [v[0][0] + 6, 250], [v[0][0] + 4, 120], [v[0][0] + 1, 74], v[0].tolist()], 3.0).tolist()
    down = jag(rnd, [v[5].tolist(), v[6].tolist(), [v[7][0] + 20, v[7][1] + 40], [v[7][0] + 60, Hd + 6]], 3).tolist()
    poly = landing.dense(np.asarray(wall[:-1] + [q.tolist() for q in v[0:6]] + down[1:], float), 5.0)
    faces = [{'Region': [r1(q) for q in [v[4], v[5], v[6], [v[7][0] + 60, Hd], [v[4][0] - 60, Hd], [v[4][0] - 30, v[4][1] + 60]]], 'Lo': 0.35, 'Hi': 0.9, 'Angle': 40},
             {'Region': [[v[0][0] - 10, 60], [v[0][0] + 70, 60], [v[0][0] + 70, Hd], [v[0][0] - 10, Hd]], 'Lo': 0.45, 'Hi': 0.95, 'Angle': 20}]
    hint = [{'Op': 'port', 'At': r1([v[3][0] + 120, v[3][1] + 120]), 'R': 17, 'Ribbed': True}]
    rock_ops = seboruco(rnd, poly, Wd, Hd, beds=52, holes=1.0, lo=0.14, hi=0.75, faces=faces, hint=hint, joints=210)
    rock_ops.append({'Op': 'shadow', 'Points': [r1(q) for q in [[v[0][0] - 10, 60], [v[0][0] + 80, 60], [v[0][0] + 80, 260], [v[0][0] - 10, 260]]],
                     'Edge': [r1(v[0]), r1([v[0][0] + 1, 74]), r1([v[0][0] + 4, 120])], 'Reach': 24, 'Hi': 0.6})
    #--- A low shelf of seboruco under the rise east of the dip, standing out of the sand.
    low = [r1([x, at([q.tolist() for q in v], x) + VALLEY_PLANE.near(x + ox) + 10]) for x in np.arange(v[15][0] + 20, v[21][0], 18.0)]
    low = jag(rnd, low, 3).tolist() + [[v[21][0] + 20, Hd + 6], [v[15][0], Hd + 6]]
    rock_ops += seboruco(rnd, landing.dense(np.asarray(low, float), 5.0), Wd, Hd, beds=34, holes=1.3, lo=0.2, hi=0.8,
                         hint=conduit(v[17][0], v[17][1] + 120, 120, -10, 14))
    sand_name, rock_name = f'BP{n:04d}CLIFF', f'BP{n + 1:04d}CLIFFROCK'
    note = "L3's seboruco cliff and the valley under it, where TERRAIN02 (the guitar's second half) was: TERRAIN02's walk line, printed at its size."
    write(sand_name, {'Note': note, 'Size': [Wd, deeper(piece)[1]], 'Seed': 1047, 'Paper': 'ocre', 'Print': deeper(piece)[0], 'Ops': sand_ops})
    write(rock_name, {'Note': "The cliff's rock, stacked over " + sand_name, 'Size': [Wd, deeper(piece)[1]], 'Seed': 1048, 'Paper': 'coral', 'Print': deeper(piece)[0], 'Ops': rock_ops})
    return [{'Name': sand_name, 'Note': note, 'Stack': [rock_name]}], sand_name


#--- The log's flat, kept: its silhouette from its own picture, cut out with broken ends, and drawn again by landing.py's recipe.
def log_middle(n):
    name = f'BP{n:04d}LOGFLAT'
    full = np.asarray(Image.open(pictures.place(LOG['name'] + '.png')).convert('RGBA'))[..., 3] > 127
    x0, x1 = LOG['x0'], LOG['x1']
    m = full[:, x0:x1].copy()
    h, w = m.shape
    rnd = np.random.default_rng(1044)
    #--- A break: the wood splintered across, a few long slivers standing out of it.
    for side in (0, 1):
        ys = np.arange(h)
        #--- Slanted across the grain, ragged, with slivers left standing out of it.
        edge = 20 + np.linspace(0, 1, h) ** 1.5 * 70 * (1 if side == 0 else -1) + np.cumsum(rnd.normal(0, 3.0, h))
        edge = edge - edge.min() + 10
        for y0 in rnd.integers(int(h * 0.55), h, 9):
            edge[max(0, y0 - 2):y0 + 2 + int(rnd.integers(0, 4))] -= rnd.uniform(18, 46)
        edge = np.clip(edge, 0, 140).astype(int)
        for y in ys:
            if side == 0:
                m[y, :edge[y]] = False
            else:
                m[y, w - edge[y]:] = False
    landing.alpha_cache = getattr(landing, 'alpha_cache', {})
    old = landing.alpha
    landing.alpha = lambda src: m if src == 'LOGFLAT' else old(src)
    shift = lambda pts: [[x - x0, y] for x, y in pts]
    piece = {'Name': name, 'Source': 'LOGFLAT', 'Scale': K, 'Seed': 1044,
             'Parts': [{'Name': 'log', 'Card': 'brown', 'Kind': 'wood', 'Lines': 30, 'Knots': 4, 'Splits': 5,
                        'Extra': [{'Op': 'port', 'At': [1330 - x0, 690], 'R': 15},
                                  {'Op': 'outline', 'Points': shift([[1500, 694], [1620, 698], [1750, 706]]), 'Width': 1.6},
                                  {'Op': 'rivets', 'Path': shift([[1508, 704], [1620, 708], [1745, 716]]), 'Spacing': 18, 'R': 2.0},
                                  {'Op': 'outline', 'Points': shift([[1500, 714], [1620, 718], [1750, 726]]), 'Width': 1.6}],
                        'Along': shift([[800, 560], [900, 650], [1150, 640], [1500, 680], [1900, 700], [2300, 640], [2500, 560]])},
                       {'Name': 'arm', 'Card': 'brown', 'Kind': 'wood', 'Region': shift([[1830, 330], [1885, 330], [2140, 560], [2140, 615], [2100, 632], [2040, 615], [1820, 365]]),
                        'Along': shift([[1865, 345], [1960, 450], [2040, 540], [2110, 610]])}]}
    docs, _, _ = landing.compose(piece)
    landing.alpha = old
    note = "L3's fallen log, the flat round the boat only (BP264FALLENLOG's 843 to 2372), broken off at both ends, lying in the sand."
    write(name, dict({'Note': note}, **docs[0]))
    return [{'Name': name, 'Note': note}], name


#--- Props on the beach.
def uva_caleta(n, stem, W, H, seed, leaves):
    """Uva caleta, the sea grape of every Cuban beach: grey stems twisting up out of the sand, round leathery leaves, each with its vein
    from the notch, the back ones dark, the front ones lit; on verde over a bark card."""
    rnd = np.random.default_rng(seed)
    base = np.array([W / 2, H + 4])
    stems, tips = [], []
    for k in range(6):
        a = np.radians(-90 + rnd.uniform(-62, 62))
        L = H * rnd.uniform(0.45, 0.75)
        mid = base + [rnd.uniform(-30, 30), 0] + L * 0.5 * np.array([np.cos(a) * 0.7, np.sin(a)])
        tip = base + L * np.array([np.cos(a) * 1.1, np.sin(a)])
        tip[1] = max(tip[1], H * 0.38)
        stems.append({'Op': 'tube', 'Spine': [r1(base + [rnd.uniform(-20, 20), 0]), r1(mid), r1(tip)], 'Width': [9, 4], 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.7})
        tips.append(tip)
    #--- The crown's dark heart first, so no sky shows between the leaves.
    cx, cy = W / 2, H * 0.42
    heart = [r1([cx + W * 0.36 * np.cos(t) * rnd.uniform(0.85, 1.0), cy + H * 0.27 * np.sin(t) * rnd.uniform(0.85, 1.0)]) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)]
    ops = [{'Op': 'form', 'Points': heart, 'Lo': 0.55, 'Hi': 1.0, 'Angle': 30}]
    for i in range(leaves):
        f = i / leaves
        a = rnd.uniform(0, 2 * np.pi)
        rr = np.sqrt(rnd.uniform(0.05, 1.0))
        x, y = cx + np.cos(a) * rr * W * 0.43, cy + np.sin(a) * rr * H * 0.36
        r = rnd.uniform(12, 20) * (0.8 + 0.4 * f) * (W / 360) ** 0.5
        tilt = rnd.uniform(-0.5, 0.5)
        ring = [r1([x + r * np.cos(t) * (1 + 0.08 * np.sin(3 * t)), y + r * np.sin(t) * (0.82 + 0.12 * np.cos(t + tilt))]) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]
        lo, hi = (0.4, 0.95) if f < 0.4 else (0.05, 0.6)
        ops.append({'Op': 'form', 'Points': ring, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Angle': round(rnd.uniform(20, 80)), 'Width': 1.3})
        notch = [x + r * 0.15 * np.cos(tilt + np.pi / 2), y + r * 0.9]
        ops.append({'Op': 'outline', 'Points': [r1(notch), r1([x + rnd.uniform(-2, 2), y - r * 0.1]), r1([x + rnd.uniform(-3, 3), y - r * 0.75])], 'Width': 0.9})
        for s in (-1, 1):
            ops.append({'Op': 'outline', 'Points': [r1([x, y + r * 0.2]), r1([x + s * r * 0.6, y - r * 0.15])], 'Width': 0.6, 'Weight': 0.7})
    #--- The seed grapes hang in a cluster from one stem.
    gx, gy = tips[0] + [0, 18]
    for k in range(9):
        ops.append({'Op': 'ball', 'At': r1([gx + rnd.uniform(-7, 7), gy + k * 3.2 + rnd.uniform(-2, 2)]), 'R': 3.2})
    stem_name, leaf_name = f'BP{n:04d}{stem}', f'BP{n + 1:04d}{stem}LEAVES'
    note = 'Uva caleta (sea grape) on the beach at L3\'s landing: grey stems on bark, round leaves stacked on verde.'
    write(stem_name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'bark', 'Ops': stems})
    write(leaf_name, {'Note': 'Its leaves, stacked over ' + stem_name, 'Size': [W, H], 'Seed': seed + 1, 'Paper': 'verde', 'Ops': ops})
    return [{'Name': stem_name, 'Note': note, 'Stack': [leaf_name], 'Mipmaps': True}]


def tuna(n, seed=1064):
    """Tuna brava (Opuntia), the prickly pear of the dry coast between Imías and Cajobabo, the driest in Cuba: paddles growing out of
    paddles, each shaded round, its areoles dotted in rows, a few red fruits on the top ones; on verde."""
    W, H = 220, 200
    rnd = np.random.default_rng(seed)
    #--- Paddles back to front: (centre x, y, half width, half height, lean in degrees, fruit).
    pads = [(70, 120, 26, 40, -24, 0), (150, 118, 24, 38, 22, 0), (112, 150, 34, 50, -4, 0), (60, 160, 26, 38, -40, 0), (166, 162, 28, 36, 36, 0),
            (100, 76, 22, 34, -10, 2), (140, 72, 20, 30, 18, 1), (88, 186, 30, 26, 0, 0), (140, 188, 30, 24, 8, 0)]
    ops = []
    for cx, cy, rx, ry, lean, fruit in pads:
        a = np.radians(lean)
        rot = lambda x, y: [cx + x * np.cos(a) - y * np.sin(a), cy + x * np.sin(a) + y * np.cos(a)]
        ring = [r1(rot(rx * np.cos(t) * rnd.uniform(0.95, 1.05), ry * np.sin(t) * (1.0 if np.sin(t) < 0 else 0.92))) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
        ops.append({'Op': 'form', 'Points': ring, 'Along': [r1(rot(0, ry * 0.9)), r1(rot(0, -ry * 0.9))], 'Lo': 0.08, 'Hi': 0.8})
        for row in (-0.55, 0.0, 0.55):
            for col in np.linspace(-0.7, 0.7, 4):
                if row * row + col * col < 0.75:
                    x, y = rot(rx * row, ry * col)
                    ops.append({'Op': 'dot', 'At': r1([x, y]), 'R': 1.3})
                    ops.append({'Op': 'outline', 'Points': [r1([x, y]), r1([x + rnd.choice([-5, 5]), y - rnd.uniform(2, 5)])], 'Width': 0.5, 'Weight': 0.8})
        for k in range(fruit):
            fx, fy = rot(rx * (k - 0.5) * 0.8, -ry * 1.05)
            ops.append({'Op': 'form', 'Points': [r1([fx - 6, fy + 4]), r1([fx - 5, fy - 8]), r1([fx, fy - 12]), r1([fx + 5, fy - 8]), r1([fx + 6, fy + 4])], 'Lo': 0.3, 'Hi': 0.9})
    ops.append({'Op': 'shadow', 'Points': [[20, 176], [200, 176], [200, H], [20, H]], 'Edge': [[30, H - 2], [190, H - 2]], 'Reach': 14})
    name = f'BP{n:04d}TUNA'
    note = "Tuna brava (prickly pear) on L3's dry seboruco, on verde."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'verde', 'Ops': ops})
    return [{'Name': name, 'Note': note, 'Mipmaps': True}]


def driftwood(n, seed=1065):
    """A bleached branch thrown up by the sea: shaded round along it, grain, a knot, one end splintered, the other a stub of root."""
    W, H = 300, 74
    spine = [[10, 50], [80, 40], [170, 44], [250, 32], [292, 20]]
    m = landing.polymask((H, W), [[8, 58], [80, 50], [170, 55], [252, 42], [294, 26], [290, 12], [248, 22], [168, 32], [80, 28], [12, 38]])
    ops = [{'Op': 'form', 'Points': [[8, 58], [80, 50], [170, 55], [252, 42], [294, 26], [290, 12], [248, 22], [168, 32], [80, 28], [12, 38]], 'Along': spine, 'Lo': 0.02, 'Hi': 0.6}]
    ops += landing.wood(np.random.default_rng(seed), m, spine, 20, lines=6, knots=1, hi=0.6, lo=0.02, splits=1)[1:]
    ops += [{'Op': 'tube', 'Spine': [[150, 40], [140, 20], [126, 8]], 'Width': [8, 4], 'Ribs': 0, 'Cap2': 'fray'},
            {'Op': 'shadow', 'Points': [[0, 50], [300, 30], [300, 74], [0, 74]], 'Edge': [[10, 60], [170, 58], [290, 30]], 'Reach': 12}]
    name = f'BP{n:04d}DRIFTWOOD'
    note = 'A bleached branch on L3\'s beach, on papel.'
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'papel', 'Ops': ops})
    return [{'Name': name, 'Note': note}]


def rocks(n, stem, W, H, seed, lumps):
    """A clutch of seboruco boulders sitting in the sand."""
    rnd = np.random.default_rng(seed)
    ops = []
    for cx, cy, rx, ry in lumps:
        pts = [[cx + rx * np.cos(a) * rnd.uniform(0.82, 1.1), cy + ry * min(np.sin(a), 0.65) * rnd.uniform(0.85, 1.1)] for a in np.linspace(np.pi, 3 * np.pi, 14, endpoint=False)]
        pts = jag(rnd, pts, 2.5, 7, closed=True)
        ops += seboruco(rnd, pts, W, H, beds=22, holes=2.0, lo=0.12, hi=0.82)
        ops.append({'Op': 'shadow', 'Points': [r1([cx - rx, cy]), r1([cx + rx * 1.2, cy]), r1([cx + rx * 1.2, H]), r1([cx - rx, H])],
                    'Edge': [r1([cx - rx * 0.6, cy + ry * 0.62]), r1([cx + rx * 0.9, cy + ry * 0.62])], 'Reach': 10})
    name = f'BP{n:04d}{stem}'
    note = 'Seboruco boulders in the sand at L3\'s landing, on gris.'
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops})
    return [{'Name': name, 'Note': note}]


#--- The cargo (Fabio, 2026-12-12: the pulley "doesn't look too good. I think I want a couple of standing barrels and crates there"; then
#--- the stepped rows were "too easy and manufactured ... If you fall down to the right, there is no way to come back"). The wreck's crates
#--- lie in a heap where the shelf was: a crate stood on end at its west, too high to jump or catch from the sand, and the barrel on the
#--- lid of the crate east of it, at the shelf's height, kept from going west by the tall one. The way up is a second barrel lying loose on
#--- the sand, rolled to the heap's foot; the way back from the east a torn cargo net hanging down that side. Two casks stand on their
#--- heads behind his line, scenery. Every crate fills the plane's depth, so a barrel lying into the depth lies on a lid.
FLOOR_Y = 739
CARGO_TOP = 485
CARGO_EAST = e(7790)
#--- The crates as drawn, in the order drawn: west x, top, east x, bottom (on the sand, FLOOR_Y, or on the crate under it).
CARGO_CRATES = ((e(7420), 640, e(7600), FLOOR_Y), (e(7600), 618, CARGO_EAST, FLOOR_Y), (e(7520), CARGO_TOP, CARGO_EAST, 618), (e(7420), 420, e(7520), 640))
#--- What he and the barrels meet: the tall crate on end with the one under it, and the rest; each from its top down to the sand.
#--- The tall one ends 136 west of the barrel: walking off it he lands behind the barrel, not with his hands on its top.
CARGO_SOLIDS = ((e(7420), 420, e(7520)), (e(7520), CARGO_TOP, CARGO_EAST))
#--- The net down the heap's east side: the climbable's west x, width, and its foot on the rising sand.
NET = (CARGO_EAST + 2, 44)
CARGO_AT = (e(7410), 420 - DEEP[0] - 10)
CARGO = (CARGO_EAST + 72 - CARGO_AT[0], FLOOR_Y + DEEP[1] - CARGO_AT[1] + 4)
#--- The casks: west x, width, height from where they stand to the head, number, name; set back on the plane's far half, behind him.
CASKS = ((e(7372), 72, 90, 1868, 'CASK'), (e(7296), 58, 64, 1869, 'KEG'))
CASK_M = 8
CASK_BACK = 40
#--- The loose barrel: its box's middle on the sand west of the heap.
LOOSE_MID = e(7200)


def r1s(points):
    return [r1(q) for q in points]


def floor_y(x):
    """The valley floor's line at world x."""
    return at([W(T2, i) for i in range(6, 23)], x)


def crate_front(rnd, x0, y0, x1, y1, bottom=None, low=False, brace=1, corner=False):
    """One crate's face toward the view: corner posts shaded round, planks across worked along the grain and darker toward their lower
    edges, a dark gap and shade under each, a batten braced across, nails; low, the tide's stain and barnacles at its foot. bottom, a
    line of (x, y) its foot is cut along where the sand covers it."""
    foot = bottom or [[x0, y1], [x1, y1]]
    face = [[x0, y0], [x1, y0]] + [r1(q) for q in foot[::-1]]
    ops = [{'Op': 'form', 'Points': face, 'Sharp': True, 'Lo': 0.05, 'Hi': 0.5, 'Angle': 60, 'Width': 1.9}]
    yb = max(q[1] for q in foot)
    planks = np.linspace(y0, yb, max(3, round((yb - y0) / 24)) + 1)
    for k, (a, b) in enumerate(zip(planks[:-1], planks[1:])):
        if a >= at(foot, x1 - 12) - 3 and a >= at(foot, x0 + 12) - 3:
            break
        low_edge = [r1([x, min(b - 1, at(foot, x))]) for x in np.linspace(x1 - 12, x0 + 12, 6)]
        ops.append({'Op': 'hatch', 'Region': [r1([x0 + 12, a + 1]), r1([x1 - 12, a + 1])] + low_edge, 'Angle': 2,
                    'Lo': 0.04 + 0.03 * k, 'Hi': 0.26 + 0.05 * k, 'Spacing': 2.6, 'Passes': 2})
        for _ in range(3):
            gx = rnd.uniform(x0 + 16, x1 - 50)
            hi = min(b, at(foot, gx + 44)) - 3
            if hi <= a + 3:
                continue
            gy = rnd.uniform(a + 3, hi)
            ops.append({'Op': 'outline', 'Points': [r1([gx, gy]), r1([gx + rnd.uniform(14, 26), gy + rnd.normal(0, 0.6)]), r1([gx + rnd.uniform(30, 44), gy + rnd.normal(0, 0.8)])],
                        'Width': 0.7, 'Weight': 0.7})
        if k:
            ops.append({'Op': 'shadow', 'Points': [r1([x0 + 12, a]), r1([x1 - 12, a]), r1([x1 - 12, a + 5]), r1([x0 + 12, a + 5])],
                        'Edge': [r1([x0 + 12, a]), r1([x1 - 12, a])], 'Reach': 4})
            ops.append({'Op': 'outline', 'Points': [r1([x0 + 12, a]), r1([(x0 + x1) / 2, a + rnd.normal(0, 0.5)]), r1([x1 - 12, a])], 'Width': 1.5, 'Weight': 1.1})
        for x in (x0 + 17, x1 - 17):
            ops.append({'Op': 'dot', 'At': r1([x + rnd.normal(0, 0.6), (a + b) / 2]), 'R': 1.2})
    #--- The batten braced across, from the foot of one post to the head of the other, its shade under it and a nail at each end.
    if brace:
        s = 1 if brace > 0 else -1
        a, b = ([x0 + 13, at(foot, x0 + 13) - 10], [x1 - 13, y0 + 10]) if s > 0 else ([x0 + 13, y0 + 10], [x1 - 13, at(foot, x1 - 13) - 10])
        d = np.array(b, float) - a
        n = np.array([-d[1], d[0]]) / np.hypot(*d) * 6
        band = [r1(np.array(a) + n), r1(np.array(b) + n), r1(np.array(b) - n), r1(np.array(a) - n)]
        ops.append({'Op': 'shadow', 'Points': [r1(np.array(a) - n), r1(np.array(b) - n), r1(np.array(b) - 2.4 * n), r1(np.array(a) - 2.4 * n)],
                    'Edge': [r1(np.array(a) - n), r1(np.array(b) - n)], 'Reach': 7, 'Hi': 0.8})
        ops.append({'Op': 'form', 'Points': band, 'Sharp': True, 'Along': [r1(a), r1(b)], 'Lo': 0.08, 'Hi': 0.5, 'Width': 1.5})
        for q in (a, b):
            ops.append({'Op': 'dot', 'At': r1(q), 'R': 1.4})
    #--- The corner posts, the west one lit, their grain down them, each casting its shade on the planks beside it.
    for c0, c1, lo, hi, west in ((x0, x0 + 12, 0.04, 0.45, True), (x1 - 12, x1, 0.28, 0.85, False)):
        post = [[c0, y0], [c1, y0]] + [r1([c1, at(foot, c1)]), r1([c0, at(foot, c0)])]
        ops.append({'Op': 'form', 'Points': post, 'Sharp': True, 'Lo': lo, 'Hi': hi, 'Angle': 88, 'Width': 1.6})
        for _ in range(2):
            gx = rnd.uniform(c0 + 3, c1 - 3)
            ops.append({'Op': 'outline', 'Points': [r1([gx, y0 + rnd.uniform(4, 20)]), r1([gx + rnd.normal(0, 0.8), at(foot, gx) - rnd.uniform(6, 20)])], 'Width': 0.6, 'Weight': 0.7})
        e0 = c1 if west else c0
        eb = min(at(foot, e0), at(foot, e0 + (6 if west else -6)))
        sh = [[e0, y0], [e0 + 6, y0], [e0 + 6, eb], [e0, eb]] if west else [[e0 - 6, y0], [e0, y0], [e0, eb], [e0 - 6, eb]]
        ops.append({'Op': 'shadow', 'Points': [r1(q) for q in sh], 'Edge': [r1([e0, y0]), r1([e0, eb])], 'Reach': 5, 'Hi': 0.7})
    #--- A plank split along its grain and a piece gone, the dark inside showing.
    k = int(rnd.integers(1, max(2, len(planks) - 2)))
    a, b = planks[k], planks[k + 1]
    gx = rnd.uniform(x0 + 30, x0 + (x1 - x0) * 0.45)
    gone = [[gx, a + 2], [gx + 12, (a + b) / 2 - 1], [gx + 28, (a + b) / 2 + 1], [gx + 36, b - 2], [gx + 6, b - 2]]
    ops.append({'Op': 'scribble', 'Region': [r1(q) for q in gone], 'Density': 2.0})
    ops.append({'Op': 'outline', 'Points': [r1(q) for q in gone[:4]], 'Width': 1.3, 'Weight': 1.0})
    #--- The stencil, faded: a diamond and broken bars, the paint gone in patches.
    cx, cy = (x0 + x1) / 2 + rnd.uniform(-20, 20), y0 + rnd.uniform(24, 40)
    ops.append({'Op': 'outline', 'Points': r1s([[cx - 14, cy], [cx, cy - 8], [cx + 14, cy], [cx, cy + 8]]), 'Closed': True, 'Width': 1.2, 'Weight': 0.6})
    for j in range(4):
        x = cx - 26 + j * 4 if j < 2 else cx + 18 + (j - 2) * 5
        ops.append({'Op': 'outline', 'Points': [r1([x, cy - 3]), r1([x + rnd.normal(0, 0.3), cy + 3])], 'Width': 1.4, 'Weight': 0.55})
    #--- An iron corner gone to rust and scaling, its nails, the rust weeping down from it.
    if corner:
        ops.append({'Op': 'form', 'Points': r1s([[x1 - 24, y0], [x1, y0], [x1, y0 + 24], [x1 - 8, y0 + 24], [x1 - 8, y0 + 8], [x1 - 24, y0 + 8]]), 'Sharp': True,
                    'Lo': 0.4, 'Hi': 0.95, 'Width': 1.4})
        ops.append({'Op': 'rivets', 'Path': r1s([[x1 - 20, y0 + 4], [x1 - 4, y0 + 4], [x1 - 4, y0 + 20]]), 'Spacing': 6, 'R': 1.1})
        ops.append({'Op': 'hatch', 'Region': r1s([[x1 - 7, y0 + 24], [x1 - 3, y0 + 24], [x1 - 4, y0 + 40], [x1 - 7, y0 + 34]]), 'Angle': 90, 'Lo': 0.4, 'Hi': 0.7})
    #--- The tide's stain over its lower part, a scum line where it stopped, barnacles crowding its foot.
    if low:
        tide = y0 + (yb - y0) * 0.5
        ops.append({'Op': 'hatch', 'Region': [r1([x0 + 1, tide]), r1([x1 - 1, tide - 3])] + [r1(q) for q in foot[::-1]], 'Angle': 120, 'Lo': 0.06, 'Hi': 0.22, 'Spacing': 3.4})
        ops.append({'Op': 'outline', 'Points': [r1([x, tide - 3 * (x - x0) / (x1 - x0) + rnd.normal(0, 0.9)]) for x in np.linspace(x0 + 2, x1 - 2, 9)], 'Width': 0.8, 'Weight': 0.6})
        for _ in range(int((x1 - x0) / 5)):
            x = rnd.uniform(x0 + 3, x1 - 3)
            y = at(foot, x) - 2 - abs(rnd.normal(0, 8))
            r = rnd.uniform(1.4, 2.8)
            ops.append({'Op': 'pebble', 'At': r1([x, y]), 'R': round(r, 1), 'Flat': 0.8})
            ops.append({'Op': 'dot', 'At': r1([x + 0.3, y - 0.4]), 'R': round(r * 0.35, 1)})
    return ops


def crate_lid(rnd, x0, x1, yf, yn, cv):
    """A crate's lid seen from above, from its near edge yn back to its far edge yf, its sides drawing in toward cv as they go back: boards
    laid across, closer as they go back; two cleats running into the depth with their nails and the shade each casts east; a board sprung
    at its far end, sand blown over it; lit, darkening toward the back, the near edge a hard lip."""
    k = lambda x, y: r1([cv + (x - cv) * (1 - 0.07 * (yn - y) / (yn - yf)), y])
    ops = [{'Op': 'form', 'Points': [k(x0, yf), k(x1, yf), k(x1, yn), k(x0, yn)], 'Sharp': True, 'Lo': 0.0, 'Hi': 0.22, 'Angle': 4, 'Fine': True, 'Width': 1.6}]
    ops.append({'Op': 'hatch', 'Region': [k(x0, yf), k(x1, yf), k(x1, yf + (yn - yf) * 0.3), k(x0, yf + (yn - yf) * 0.3)], 'Angle': 2, 'Lo': 0.14, 'Hi': 0.0, 'Spacing': 3.0})
    n = max(4, round((yn - yf) / 20))
    for j in range(1, n):
        y = yn - (yn - yf) * (1 - (1 - j / n) ** 1.5)
        ops.append({'Op': 'outline', 'Points': [k(x0 + 2, y), k((x0 + x1) / 2, y + rnd.normal(0, 0.4)), k(x1 - 2, y)], 'Width': round(1.3 - 0.5 * j / n, 2), 'Weight': 0.9})
        for _ in range(2):
            gx = rnd.uniform(x0 + 20, x1 - 50)
            gy = y + (yn - yf) * 0.05 * rnd.uniform(0.4, 1.2)
            ops.append({'Op': 'outline', 'Points': [k(gx, gy), k(gx + rnd.uniform(16, 36), gy + rnd.normal(0, 0.4))], 'Width': 0.6, 'Weight': 0.6})
    for cx in (x0 + 16, x1 - 16):
        ops.append({'Op': 'shadow', 'Points': [k(cx + 5, yf + 2), k(cx + 11, yf + 2), k(cx + 11, yn - 2), k(cx + 5, yn - 2)], 'Edge': [k(cx + 5, yf + 2), k(cx + 5, yn - 2)], 'Reach': 5, 'Hi': 0.55})
        ops.append({'Op': 'form', 'Points': [k(cx - 5, yf + 2), k(cx + 5, yf + 2), k(cx + 5, yn - 2), k(cx - 5, yn - 2)], 'Sharp': True, 'Lo': 0.05, 'Hi': 0.4, 'Angle': 88, 'Width': 1.2})
        ops.append({'Op': 'rivets', 'Path': [k(cx, yf + 8), k(cx, yn - 6)], 'Spacing': 20, 'R': 1.2})
    #--- One board sprung at its far end, the dark under it.
    x = rnd.uniform(x0 + 30, x1 - 40)
    ops.append({'Op': 'scribble', 'Region': [k(x - 14, yf + 2), k(x + 16, yf + 2), k(x + 14, yf + 9), k(x - 12, yf + 7)], 'Density': 1.6})
    #--- Sand blown over it, grit and shells, more toward the cleats.
    for _ in range(int((x1 - x0) / 7)):
        ops.append({'Op': 'pebble', 'At': k(rnd.uniform(x0 + 6, x1 - 6), rnd.uniform(yf + 6, yn - 6)), 'R': round(rnd.uniform(0.8, 1.6), 1), 'Flat': 0.7})
    ops.append({'Op': 'outline', 'Points': [k(x0, yf), k(x1, yf)], 'Width': 1.2, 'Weight': 0.8})
    ops.append({'Op': 'outline', 'Points': [k(x0 + 1, yn), k((x0 + x1) / 2, yn + 0.6), k(x1 - 1, yn)], 'Width': 2.0, 'Weight': 1.1})
    return ops


def net(rnd, p):
    """The torn cargo net down the heap's east side: hitched over the top crate's east end, hanging in a bag past the crates' side and
    lying on the sand in a heap of rope; tarred rope in a square mesh turned on its corner, knotted, a hole torn in it, ends frayed."""
    x0 = CARGO_EAST
    c = [np.array(p(*q), float) for q in ((x0 - 18, CARGO_TOP - 20), (x0 + 10, CARGO_TOP + 40), (x0 + 50, floor_y(x0 + 50) + 30), (x0 + 4, floor_y(x0) + 54))]
    bag = lambda u, v: (1 - u) * (1 - v) * c[0] + u * (1 - v) * c[1] + u * v * c[2] + (1 - u) * v * c[3] + np.array([14 * np.sin(np.pi * v) * (0.5 + u), 0])
    ops = [{'Op': 'shadow', 'Points': [r1(bag(u, v)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], 'Edge': [r1(bag(0, v)) for v in (0, 0.5, 1)], 'Reach': 10, 'Hi': 0.5, 'Sharp': False}]
    hole = (0.55, 0.45)
    n = 7
    for k in range(n + 1):
        t = k / n
        for line in ([bag(t, v) for v in np.linspace(0, 1, 16)], [bag(u, t) for u in np.linspace(0, 1, 8)]):
            pts = [r1(q + rnd.normal(0, 0.5, 2)) for q in line]
            ops.append({'Op': 'outline', 'Points': pts, 'Width': 1.6, 'Weight': 1.0, 'Shade': 0.7})
    for k in range(n + 1):
        for j in range(n + 1):
            u, v = k / n, j / n
            if abs(u - hole[0]) < 0.12 and abs(v - hole[1]) < 0.12:
                continue
            ops.append({'Op': 'dot', 'At': r1(bag(u, v)), 'R': 1.8})
    #--- The hole: the mesh there cut away, its ends frayed.
    h = [r1(bag(hole[0] + du, hole[1] + dv)) for du, dv in ((-0.1, -0.09), (0.09, -0.1), (0.1, 0.08), (-0.08, 0.1))]
    ops.append({'Op': 'fill', 'Points': h, 'Cut': True})
    for q in h:
        ops.append({'Op': 'outline', 'Points': [q, r1(np.array(q) + rnd.normal(0, 4, 2))], 'Width': 1.0, 'Weight': 0.9})
    #--- The rope it was hitched with, round the top crate's corner, and the slack lying on the sand.
    ops.append({'Op': 'tube', 'Spine': [p(x0 - 40, CARGO_TOP - 30), p(x0 - 16, CARGO_TOP - 22), p(x0 - 2, CARGO_TOP + 10), p(x0 + 8, CARGO_TOP + 44)], 'Width': 4.0, 'Ribs': 0.6, 'Hi': 0.6})
    foot = floor_y(x0 + 30) + 40
    for k in range(3):
        ring = [r1(np.array(p(x0 + 34 + k * 3, foot - k * 2), float) + [(22 - k * 5) * np.cos(a), (7 - k) * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 18)]
        ops.append({'Op': 'tube', 'Spine': ring, 'Width': 3.4, 'Ribs': 0.6, 'Hi': 0.6})
    return ops


def cargo(n, seed=1867):
    """The wreck's crates in a heap where the pulley stood: a big crate and a lower one sunk in the sand, a third across them that the
    barrel lies on, and a tall crate stood on end at the west, its lid over the rest; their joints anyhow, every lid filling the plane's
    depth; the lower ones stained by the tide and barnacled; the torn net down the east side; the heap's shade cast east. A second card
    for the sand drifted against it."""
    rnd = np.random.default_rng(seed)
    Wc, Hc = CARGO
    ox, oy = CARGO_AT
    p = lambda x, y: [round(x - ox, 1), round(y - oy, 1)]
    xb = CARGO_EAST
    foot = lambda x0, x1: [p(x, floor_y(x) + DEEP[1]) for x in np.linspace(x0, x1, 12)]
    cv = p((CARGO_CRATES[0][0] + xb) / 2, 0)[0]
    ops = []
    for k, (x0, top, x1, bottom) in enumerate(CARGO_CRATES):
        sand = bottom == FLOOR_Y
        y0, y1 = p(0, top + DEEP[1])[1], p(0, bottom + DEEP[1])[1]
        ops += crate_front(rnd, p(x0, 0)[0], y0, p(x1, 0)[0], y1, bottom=foot(x0, x1) if sand else None, low=sand, brace=1 if k % 2 == 0 else -1, corner=k == 2)
        if not sand:
            ops.append({'Op': 'shadow', 'Points': [p(x0, bottom + DEEP[1]), p(x1, bottom + DEEP[1]), p(x1, bottom + DEEP[1] + 10), p(x0, bottom + DEEP[1] + 10)],
                        'Edge': [p(x0, bottom + DEEP[1]), p(x1, bottom + DEEP[1])], 'Reach': 9, 'Hi': 0.85})
        ops += crate_lid(rnd, p(x0, 0)[0], p(x1, 0)[0], p(0, top - DEEP[0])[1], y0, cv)
        #--- Under the top crate's overhang the big crate's lid, in the dark of the gap.
        if k == 2:
            g0, g1 = CARGO_CRATES[0][2], x0
            ops.append({'Op': 'scribble', 'Region': [p(g1, 618 + DEEP[1]), p(g0, 618 + DEEP[1]), p(g0, 640 + DEEP[1]), p(g1, 640 + DEEP[1])], 'Density': 1.2})
    ops += net(rnd, p)
    #--- The heap's shade cast east over the sand, from its foot back into the depth, behind the net.
    e0 = p(xb, 0)[0] + 40
    g0, g1 = p(0, floor_y(xb + 40) - DEEP[0])[1], p(0, floor_y(xb + 40) + DEEP[1])[1]
    ops.insert(0, {'Op': 'hatch', 'Region': [[e0 - 40, g0 + 4], [e0, g0 + 20], [e0 + 18, g1 - 10], [e0 + 8, g1 - 2], [e0 - 40, g1]], 'Angle': 70, 'Lo': 0.15, 'Hi': 0.42, 'Spacing': 2.8})
    #--- The sand drifted against the crates on the sand, deepest at the ends, grass come up through it.
    xa0 = CARGO_CRATES[0][0]
    xs = np.linspace(xa0 - 10, xb + 24, 30)
    rise = [6 + 14 * max(0.0, 1 - (x - xa0 + 10) / 60) + 12 * max(0.0, 1 - (xb + 24 - x) / 70) + rnd.uniform(0, 4) for x in xs]
    lip = [p(x, floor_y(x) + DEEP[1] - h) for x, h in zip(xs, rise)]
    sand = [{'Op': 'form', 'Points': lip + [p(x, floor_y(x) + DEEP[1] + 2) for x in xs[::-1]], 'Lo': 0.04, 'Hi': 0.38, 'Rim': 0.1, 'Angle': 20, 'Width': 1.0},
            {'Op': 'grass', 'Line': lip, 'Spacing': [40, 90], 'Clump': [3, 6], 'Height': [8, 18], 'Lean': 0.3, 'Width': 0.8}]
    for _ in range(14):
        x = rnd.uniform(xa0, xb)
        sand.append({'Op': 'pebble', 'At': p(x, floor_y(x) + DEEP[1] - rnd.uniform(1, 6)), 'R': round(rnd.uniform(1.2, 2.4), 1), 'Flat': 0.7})
    name = f'BP{n:04d}CARGO'
    note = "L3's wreck crates in a heap where the pulley stood (2026-12-12): one on end at the west, the barrel on the lid east of it, a torn net down the east side."
    write(name, {'Note': note, 'Size': [Wc, Hc], 'Seed': seed, 'Paper': 'snag', 'Ops': ops})
    write(name + 'SAND', {'Note': 'The sand drifted against ' + name, 'Size': [Wc, Hc], 'Seed': seed + 1, 'Paper': 'ocre', 'Ops': sand})
    return [{'Name': name, 'Note': note, 'Stack': [name + 'SAND']}]


def cask_size(D, Hb):
    """A cask's card, its head's middle and its foot's middle in it, and how flat its rounds are seen from over the plane."""
    m = CASK_M
    ey = round(D * 0.21)
    return (D + 2 * m + 26, Hb + 2 * ey + 2 * m + 6), m + ey, m + ey + Hb, ey


def cask(n, seed, D, Hb, stem):
    """A cask off the wreck standing on its head in the sand, seen a little from above: staves each shaded round on its own and the whole lit
    from the west, bellied at the bilge; iron hoops in pairs at the chimes, rusted and weeping it; the head's boards inside the chime, the
    bung a ribbed eye; the tide's stain over its lower half, barnacles at its foot, a stave sprung; the sand drifted round its foot on a
    second card with its shade cast east."""
    rnd = np.random.default_rng(seed)
    (Wc, Hc), ty, fy, ey = cask_size(D, Hb)
    m = CASK_M
    cx = m + D / 2
    rad = lambda y: D / 2 * (0.93 + 0.07 * np.sin(np.pi * np.clip((y - ty) / Hb, 0, 1)))
    ys = np.linspace(ty, fy, 11)
    ring = lambda y, f: [cx + f * rad(y), y + ey * rad(y) / (D / 2) * np.sqrt(max(0.0, 1 - f * f))]
    fs = np.sin(np.linspace(-np.pi / 2, np.pi / 2, 12))
    back = [r1([cx + rad(ty) * np.cos(a), ty - ey * 0.93 * np.sin(a)]) for a in np.linspace(np.pi, 0, 15)]
    side_e = [r1([cx + rad(y), y]) for y in ys]
    front = [r1(ring(fy, f)) for f in np.linspace(1, -1, 17)]
    side_w = [r1([cx - rad(y), y]) for y in ys[::-1]]
    body = back + side_e[1:] + front[1:] + side_w[1:-1]
    ops = [{'Op': 'form', 'Points': body, 'Along': [[cx, ty], [cx, fy]], 'Lo': 0.06, 'Hi': 0.7, 'Width': 1.9}]
    #--- The staves, edges where a round body's fall, narrowing toward the sides; each worked along itself, darker to the east.
    for k, (f0, f1) in enumerate(zip(fs, fs[1:])):
        u = k / (len(fs) - 2)
        region = [r1(ring(y, f0)) for y in ys] + [r1(ring(y, f1)) for y in ys[::-1]]
        ops.append({'Op': 'hatch', 'Region': region, 'Along': [r1(ring(ys[0], (f0 + f1) / 2)), r1(ring(ys[-1], (f0 + f1) / 2))], 'Lo': 0.03 + 0.4 * u ** 1.5,
                    'Hi': 0.35 + 0.6 * u, 'Rim': 0.25})
        if k:
            ops.append({'Op': 'outline', 'Points': [r1(ring(y, f0)) for y in ys[1:]], 'Width': 1.0, 'Weight': 0.9})
    #--- One stave sprung at its foot, the dark of the inside showing.
    f = fs[3]
    ops.append({'Op': 'scribble', 'Region': [r1(ring(fy - 30, f)), r1(ring(fy - 30, fs[4])), r1(ring(fy - 4, fs[4])), r1(ring(fy - 12, f))], 'Density': 1.8})
    #--- The tide's stain, its scum line a round of the body.
    tide = ty + Hb * 0.52
    ops.append({'Op': 'hatch', 'Region': [r1(ring(tide, f)) for f in np.linspace(-1, 1, 11)] + front, 'Angle': 120, 'Lo': 0.06, 'Hi': 0.24, 'Spacing': 3.4})
    ops.append({'Op': 'outline', 'Points': [r1(np.array(ring(tide, f)) + [0, rnd.normal(0, 0.8)]) for f in np.linspace(-0.97, 0.97, 11)], 'Width': 0.8, 'Weight': 0.6})
    #--- The bung on the bilge, a ribbed eye.
    ops.append({'Op': 'port', 'At': r1(ring(ty + Hb * 0.4, -0.15)), 'R': round(D * 0.07, 1), 'Ribbed': True})
    #--- The hoops, a pair at each chime: iron, grooved, each a round of the body casting its shade down the staves; rust weeping from one.
    for y in (ty + 12, ty + 24, fy - 26, fy - 14):
        arc = [r1(ring(y, f)) for f in np.linspace(-1, 1, 15)]
        ops.append({'Op': 'shadow', 'Points': arc + [r1(np.array(q) + [0, 9]) for q in arc[::-1]], 'Edge': [r1(np.array(q) + [0, 3]) for q in arc], 'Reach': 7, 'Hi': 0.75, 'Sharp': False})
        ops.append({'Op': 'tube', 'Spine': arc, 'Width': 6.0, 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.7})
    for f in rnd.uniform(-0.6, 0.7, 4):
        q = np.array(ring(ty + 27, f))
        ops.append({'Op': 'hatch', 'Region': r1s([q + [-2, 0], q + [2, 0], q + [1.5, rnd.uniform(10, 22)], q + [-1.5, rnd.uniform(8, 16)]]), 'Angle': 90, 'Lo': 0.35, 'Hi': 0.6, 'Spacing': 2.2})
    #--- Barnacles crowding its foot, thinning up the staves.
    for _ in range(int(D / 3)):
        f = rnd.uniform(-0.95, 0.95)
        q = np.array(ring(fy - abs(rnd.normal(0, 7)) - 3, f))
        r = rnd.uniform(1.3, 2.6)
        ops.append({'Op': 'pebble', 'At': r1(q), 'R': round(r, 1), 'Flat': 0.8})
        ops.append({'Op': 'dot', 'At': r1(q + [0.3, -0.4]), 'R': round(r * 0.35, 1)})
    #--- The head: the chime round it dark, the boards inside lit, their joints across, a crack, the tap hole a ribbed eye, grit on it.
    rt = rad(ty)
    chime = [r1([cx + rt * np.cos(a), ty + ey * 0.93 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 30, endpoint=False)]
    inner = [r1([cx + (rt - 7) * np.cos(a), ty + (ey * 0.93 - 3) * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 30, endpoint=False)]
    ops.append({'Op': 'form', 'Points': chime, 'Lo': 0.35, 'Hi': 0.9, 'Angle': 45, 'Width': 1.8})
    head = [{'Op': 'form', 'Points': inner, 'Lo': 0.0, 'Hi': 0.3, 'Angle': 4, 'Fine': True, 'Width': 1.4}]
    hy = ey * 0.93 - 3
    for j in (-1, 0, 1):
        y = ty + j * hy * 0.42
        w = (rt - 7) * np.sqrt(max(0.0, 1 - (j * 0.42) ** 2))
        head.append({'Op': 'outline', 'Points': [r1([cx - w + 1, y]), r1([cx, y + rnd.normal(0, 0.4)]), r1([cx + w - 1, y])], 'Width': 1.2, 'Weight': 0.9})
    head.append({'Op': 'outline', 'Points': r1s([[cx - rt * 0.5, ty - hy * 0.2], [cx - rt * 0.2, ty - hy * 0.1], [cx, ty - hy * 0.3]]), 'Width': 1.0, 'Weight': 0.9})
    head.append({'Op': 'port', 'At': r1([cx + rt * 0.35, ty + hy * 0.25]), 'R': round(D * 0.045, 1), 'Ribbed': True})
    head.append({'Op': 'shadow', 'Points': inner, 'Edge': inner[17:27], 'Reach': 5, 'Hi': 0.6})
    for _ in range(int(D / 6)):
        a, r = rnd.uniform(0, 2 * np.pi), np.sqrt(rnd.uniform(0, 0.8))
        head.append({'Op': 'pebble', 'At': r1([cx + (rt - 9) * r * np.cos(a), ty + (hy - 2) * r * np.sin(a)]), 'R': round(rnd.uniform(0.8, 1.5), 1), 'Flat': 0.7})
    #--- The sand drifted round its foot, and its shade cast east over the sand.
    drift = [r1([cx + (rad(fy) + 8) * np.cos(a), fy + (ey + 6) * np.sin(a) - (8 + 6 * np.sin(a) ** 2 + rnd.uniform(0, 3)) * max(0.0, np.sin(a))])
             for a in np.linspace(0, np.pi, 17)]
    under = [r1([cx + (rad(fy) + 8) * np.cos(a), fy + (ey + 6) * np.sin(a)]) for a in np.linspace(np.pi, 0, 17)]
    sand = [{'Op': 'hatch', 'Region': r1s([[cx + D * 0.2, fy + ey * 0.2], [cx + D / 2 + 22, fy - ey * 0.6], [cx + D / 2 + 24, fy + ey * 0.3], [cx + D * 0.3, fy + ey + 4]]),
             'Angle': 70, 'Lo': 0.25, 'Hi': 0.55, 'Spacing': 2.6},
            {'Op': 'form', 'Points': [drift[0]] + [r1([q[0], q[1] - 10 + 4 * abs(np.cos(k / 16 * np.pi))]) for k, q in enumerate(drift[1:-1])] + [drift[-1]] + under[1:-1],
             'Lo': 0.04, 'Hi': 0.38, 'Rim': 0.1, 'Angle': 20, 'Width': 1.0},
            {'Op': 'grass', 'Line': [r1([q[0], q[1] - 10]) for q in drift[2:-2]], 'Spacing': [14, 30], 'Clump': [2, 4], 'Height': [6, 14], 'Lean': 0.3, 'Width': 0.8}]
    name = f'BP{n:04d}{stem}'
    note = f"A cask off the wreck standing on its head in L3's sand by the crates (2026-12-12): {D} across, {Hb} from his line to its head."
    write(name, {'Note': note, 'Size': [Wc, Hc], 'Seed': seed, 'Paper': 'snag', 'Ops': ops})
    write(name + 'HEAD', {'Note': 'Its head, stacked over ' + name, 'Size': [Wc, Hc], 'Seed': seed + 1, 'Paper': 'beige', 'Ops': head})
    write(name + 'SAND', {'Note': 'The sand round its foot, stacked over ' + name, 'Size': [Wc, Hc], 'Seed': seed + 2, 'Paper': 'ocre', 'Ops': sand})
    return [{'Name': name, 'Note': note, 'Stack': [name + 'HEAD', name + 'SAND']}]


def moon(n, seed=1074):
    """The moon he rolls (Moon01's size for its Scale 0.19, so it rolls as it did): a sphere shaded round, its seas worked in, craters
    dark on their near wall, rays from the youngest; that crater a ribbed eye. Drawn at 152 and printed at 800."""
    S = 152
    rnd = np.random.default_rng(seed)
    c, R = np.array([76.0, 76.0]), 74.0
    rim = [r1(c + R * np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2 * np.pi, 72, endpoint=False)]
    ops = [{'Op': 'form', 'Points': rim, 'Sharp': True, 'Lo': 0.02, 'Hi': 0.3, 'Angle': 50, 'Width': 1.8}]
    disc = landing.polymask((S, S), [r1(c + R * 0.97 * np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)])
    #--- Round: the core shadow past the middle, away from the light at the upper left, a little light bounced back at the rim.
    core = [r1(c + R * 0.98 * np.array([np.cos(t), np.sin(t)])) for t in np.linspace(-0.6, 2.2, 20)] + \
           [r1(c + R * 0.25 * np.array([np.cos(t), np.sin(t)]) + [8, 8]) for t in np.linspace(2.2, -0.6, 12)]
    ops.append({'Op': 'hatch', 'Region': core, 'Lo': 0.25, 'Hi': 0.7, 'Angle': -40})
    for cx, cy, rx, ry in ((54, 50, 26, 18), (92, 44, 20, 16), (100, 76, 24, 20), (64, 92, 18, 14), (40, 74, 12, 16)):
        blob = [[cx + rx * np.cos(t) * rnd.uniform(0.75, 1.15), cy + ry * np.sin(t) * rnd.uniform(0.75, 1.15)] for t in np.linspace(0, 2 * np.pi, 11, endpoint=False)]
        for poly in landing.outer(landing.polymask((S, S), blob) & disc, least=20):
            ops.append({'Op': 'hatch', 'Region': [r1(q) for q in poly], 'Lo': 0.45, 'Hi': 0.8, 'Angle': round(rnd.uniform(20, 70)), 'Spacing': 2.4})
    for _ in range(16):
        a, d = rnd.uniform(0, 2 * np.pi), np.sqrt(rnd.uniform(0, 0.6)) * R
        cx, cy = c + d * np.array([np.cos(a), np.sin(a)])
        r = rnd.uniform(2.0, 7.5)
        ring = [r1([cx + r * np.cos(t), cy + r * 0.85 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)]
        ops.append({'Op': 'outline', 'Points': ring, 'Closed': True, 'Width': 0.8, 'Weight': 0.8})
        ops.append({'Op': 'scribble', 'Region': [r1([cx - r * 0.8, cy - r * 0.2]), r1([cx - r * 0.2, cy - r * 0.8]), r1([cx + r * 0.1, cy - r * 0.3]), r1([cx - r * 0.4, cy + r * 0.2])], 'Density': 1.0})
    tycho = c + [10, 46]
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):
        e = tycho + rnd.uniform(18, 40) * np.array([np.cos(a), np.sin(a)])
        if disc[int(min(max(e[1], 0), S - 1)), int(min(max(e[0], 0), S - 1))]:
            ops.append({'Op': 'outline', 'Points': [r1(tycho + 6 * np.array([np.cos(a), np.sin(a)])), r1(e)], 'Width': 0.6, 'Weight': 0.5})
    ops.append({'Op': 'port', 'At': r1(tycho), 'R': 7, 'Ribbed': True})
    name = f'BP{n:04d}MOON'
    note = "L3's moon he rolls and drags, in pen at Moon01's size (printed 800x800 for its Scale 0.19): seas, craters, a ribbed eye for a crater."
    write(name, {'Note': note, 'Size': [S, S], 'Seed': seed, 'Paper': 'gris', 'Print': [800, 800], 'Ops': ops})
    return [{'Name': name, 'Note': note}]


#--- The crate (Fabio, 2026-12-11: "an old bigger crate that floated away from a ship"): its size in the game, drawn at it and printed at
#--- twice for Scale 0.5.
CRATE = (118, 98)


def crate(n, seed=1075):
    """A ship's crate the sea brought in: planks laid across between corner posts, gone grey and split, an iron corner gone to rust, a
    faded stencil, the tide's stain over its lower half with barnacles along its foot, a frayed rope round it and sargassum caught on top;
    a little of its top seen from above. A second card for the weed."""
    W, H = CRATE
    rnd = np.random.default_rng(seed)
    T = 9
    ops = [{'Op': 'form', 'Points': [[3, T], [W - 3, T], [W - 2, H - 1], [2, H - 1]], 'Sharp': True, 'Lo': 0.02, 'Hi': 0.4, 'Angle': 60, 'Width': 1.8}]
    #--- The top, a little seen from above: three boards along it, lit.
    ops.append({'Op': 'form', 'Points': [[7, 1], [W - 7, 1], [W - 3, T], [3, T]], 'Sharp': True, 'Lo': 0.0, 'Hi': 0.22, 'Angle': 4, 'Fine': True, 'Width': 1.4})
    for y in (3.8, 6.4):
        ops.append({'Op': 'outline', 'Points': [r1([7 - (y - 1) / 2, y]), r1([W / 2, y + rnd.normal(0, 0.3)]), r1([W - 7 + (y - 1) / 2, y])], 'Width': 0.8, 'Weight': 0.8})
    #--- The planks across, each worked along its grain and darker toward its lower edge, a dark gap between.
    planks = np.linspace(T, H - 1, 6)
    for k, (y0, y1) in enumerate(zip(planks[:-1], planks[1:])):
        ops.append({'Op': 'hatch', 'Region': [r1([14, y0 + 1]), r1([W - 14, y0 + 1]), r1([W - 14, y1 - 1]), r1([14, y1 - 1])], 'Angle': 2, 'Lo': 0.03 + 0.03 * k,
                    'Hi': 0.24 + 0.05 * k, 'Spacing': 2.6, 'Passes': 2})
        for _ in range(3):
            x0 = rnd.uniform(16, W - 60)
            y = rnd.uniform(y0 + 3, y1 - 3)
            ops.append({'Op': 'outline', 'Points': [r1([x0, y]), r1([x0 + rnd.uniform(14, 26), y + rnd.normal(0, 0.6)]), r1([x0 + rnd.uniform(30, 44), y + rnd.normal(0, 0.8)])],
                        'Width': 0.7, 'Weight': 0.7})
        if k:
            ops.append({'Op': 'shadow', 'Points': [r1([14, y0]), r1([W - 14, y0]), r1([W - 14, y0 + 5]), r1([14, y0 + 5])], 'Edge': [r1([14, y0]), r1([W - 14, y0])], 'Reach': 4})
            ops.append({'Op': 'outline', 'Points': [r1([14, y0]), r1([W / 2, y0 + rnd.normal(0, 0.5)]), r1([W - 14, y0])], 'Width': 1.6, 'Weight': 1.1})
        for x in (19, W - 19):
            ops.append({'Op': 'dot', 'At': r1([x + rnd.normal(0, 0.6), (y0 + y1) / 2]), 'R': 1.2})
    #--- One plank split along its grain and a piece gone, the dark inside showing.
    sy = (planks[2] + planks[3]) / 2
    gone = [[52, planks[2] + 2], [64, sy - 1], [80, sy + 1], [88, planks[3] - 2], [58, planks[3] - 2]]
    ops.append({'Op': 'scribble', 'Region': [r1(q) for q in gone], 'Density': 2.0})
    ops.append({'Op': 'outline', 'Points': [r1(q) for q in gone[:4]], 'Width': 1.3, 'Weight': 1.0})
    ops.append({'Op': 'outline', 'Points': [r1([30, sy + 1]), r1([52, planks[2] + 2])], 'Width': 0.9, 'Weight': 0.9})
    #--- The corner posts, shaded round, their grain down them.
    for x0, x1, lo, hi in ((3, 14, 0.04, 0.45), (W - 14, W - 3, 0.25, 0.8)):
        ops.append({'Op': 'form', 'Points': [[x0, T], [x1, T], [x1, H - 1], [x0, H - 1]], 'Sharp': True, 'Lo': lo, 'Hi': hi, 'Angle': 88, 'Width': 1.6})
        for _ in range(2):
            gx = rnd.uniform(x0 + 3, x1 - 3)
            ops.append({'Op': 'outline', 'Points': [r1([gx, rnd.uniform(T + 4, 40)]), r1([gx + rnd.normal(0, 0.8), rnd.uniform(60, H - 6)])], 'Width': 0.6, 'Weight': 0.7})
        ops.append({'Op': 'shadow', 'Points': [[x1, T], [x1 + 6, T], [x1 + 6, H - 1], [x1, H - 1]] if x0 < W / 2 else [[x0 - 6, T], [x0, T], [x0, H - 1], [x0 - 6, H - 1]],
                    'Edge': [[x1, T], [x1, H - 1]] if x0 < W / 2 else [[x0, T], [x0, H - 1]], 'Reach': 5, 'Hi': 0.7})
    #--- The stencil, faded: a diamond and broken bars, the paint gone in patches.
    cx, cy = 66, 30
    ops.append({'Op': 'outline', 'Points': [[cx - 14, cy], [cx, cy - 8], [cx + 14, cy], [cx, cy + 8]], 'Closed': True, 'Width': 1.2, 'Weight': 0.6})
    for k in range(4):
        x = cx - 26 + k * 4 if k < 2 else cx + 18 + (k - 2) * 5
        ops.append({'Op': 'outline', 'Points': [r1([x, cy - 3]), r1([x + rnd.normal(0, 0.3), cy + 3])], 'Width': 1.4, 'Weight': 0.55})
    #--- The iron corner at the upper east, gone to rust and scaling, its nails, the bracket's lower arm eaten away.
    ops.append({'Op': 'form', 'Points': [[W - 22, T], [W - 3, T], [W - 3, T + 22], [W - 9, T + 22], [W - 9, T + 7], [W - 22, T + 7]], 'Sharp': True, 'Lo': 0.4, 'Hi': 0.95, 'Width': 1.4})
    ops.append({'Op': 'rivets', 'Path': [[W - 18, T + 3.5], [W - 6, T + 3.5], [W - 6, T + 19]], 'Spacing': 6, 'R': 1.1})
    ops.append({'Op': 'port', 'At': [W - 6, T + 3.5], 'R': 2.6, 'Ribbed': True})
    ops.append({'Op': 'hatch', 'Region': [[W - 8, T + 22], [W - 4, T + 22], [W - 5, T + 34], [W - 8, T + 30]], 'Angle': 90, 'Lo': 0.4, 'Hi': 0.7})
    #--- The tide's stain over the lower half, and a scum line where it stopped.
    tide = H * 0.58
    ops.append({'Op': 'hatch', 'Region': [[3, tide], [W - 3, tide - 3], [W - 2, H - 1], [2, H - 1]], 'Angle': 120, 'Lo': 0.06, 'Hi': 0.22, 'Spacing': 3.4})
    ops.append({'Op': 'outline', 'Points': [r1([3, tide + rnd.normal(0, 0.6)]) ] + [r1([x, tide - 3 * x / W + rnd.normal(0, 0.9)]) for x in np.linspace(12, W - 12, 9)] + [r1([W - 3, tide - 3])],
                'Width': 0.8, 'Weight': 0.6})
    #--- Barnacles crowding its foot, thinning upward.
    for _ in range(26):
        x = rnd.uniform(4, W - 4)
        y = H - 2 - abs(rnd.normal(0, 7))
        r = rnd.uniform(1.4, 2.8)
        ops.append({'Op': 'pebble', 'At': r1([x, y]), 'R': round(r, 1), 'Flat': 0.8})
        ops.append({'Op': 'dot', 'At': r1([x + 0.3, y - 0.4]), 'R': round(r * 0.35, 1)})
    #--- The rope round it, frayed where it parted, and its knot.
    ry = 44
    rope = [r1([3, ry + 1]), r1([40, ry - 1]), r1([80, ry + 1]), r1([W - 3, ry])]
    ops.append({'Op': 'tube', 'Spine': rope, 'Width': 4, 'Ribs': 0.6, 'Hi': 0.8})
    ops.append({'Op': 'shadow', 'Points': [[3, ry + 2], [W - 3, ry + 2], [W - 3, ry + 7], [3, ry + 7]], 'Edge': [[3, ry + 2], [W - 3, ry + 2]], 'Reach': 4})
    ops.append({'Op': 'tube', 'Spine': [[34, ry], [31, ry + 9], [33, ry + 20]], 'Width': [4, 3], 'Ribs': 0.6, 'Cap2': 'fray', 'Hi': 0.8})
    ops.append({'Op': 'ball', 'At': [35, ry], 'R': 3.6})
    #--- The foot in the sand: the darkest along its lower edge.
    ops.append({'Op': 'shadow', 'Points': [[2, H - 6], [W - 2, H - 6], [W - 2, H - 1], [2, H - 1]], 'Edge': [[2, H - 1], [W - 2, H - 1]], 'Reach': 5, 'Hi': 0.8})
    weed = []
    #--- Sargassum caught over its top and hanging down the west corner: bladders on branched stems.
    for k in range(5):
        x = 8 + k * 6 + rnd.uniform(-2, 2)
        stem = [[x + 6, 2], [x + rnd.uniform(-2, 2), 10], [x + rnd.uniform(-4, 0), 18 + k * 4], [x + rnd.uniform(-5, 1), 24 + k * 6]]
        weed.append({'Op': 'tube', 'Spine': [r1(q) for q in stem], 'Width': [2.4, 1.4], 'Ribs': 0, 'Hi': 0.8})
        for t in rnd.uniform(0.2, 1.0, 4):
            q = np.array(stem[int(t * 3)], float) + [rnd.uniform(-3, 3), rnd.uniform(-2, 2)]
            weed.append({'Op': 'ball', 'At': r1(q), 'R': round(rnd.uniform(1.2, 2.0), 1)})
    for x in rnd.uniform(16, 50, 5):
        leaf = [r1([x, 2]), r1([x + 6, 0.5]), r1([x + 12, 3]), r1([x + 5, 4.5])]
        weed.append({'Op': 'form', 'Points': leaf, 'Lo': 0.15, 'Hi': 0.6, 'Width': 0.9})
    name = f'BP{n:04d}CRATE'
    note = "L3's ship's crate the sea brought in, on the lift's slab (Fabio, 2026-12-11): drawn at its game size 118x98, printed 236x196 for Scale 0.5."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'beige', 'Print': [W * 2, H * 2], 'Ops': ops})
    write(name + 'WEED', {'Note': 'Its sargassum, stacked over ' + name, 'Size': [W, H], 'Seed': seed + 1, 'Paper': 'olive', 'Print': [W * 2, H * 2], 'Ops': weed})
    return [{'Name': name, 'Note': note, 'Stack': [name + 'WEED']}]


def mangrove(n, stem, W, H, seed, leaves, roots=11):
    """Mangle rojo where the dunes hold back a little brackish water: a trunk that never reaches the ground, standing on arching stilt
    roots, drop roots hanging straight from the limbs, a crown of pointed leathery leaves in clumps at the twigs' ends, the long green
    pencils of its seedlings hanging under them; stems and roots on bark, leaves stacked on verde."""
    rnd = np.random.default_rng(seed)
    foot = H - 6
    hub = np.array([W * 0.5, H * 0.5])
    stems = []
    #--- The stilt roots: out of the trunk's lower half, arching up and over and down into the mud, the outer ones widest.
    for k in range(roots):
        f = (k + 0.5) / roots
        side = -1 if f < 0.5 else 1
        reach = (abs(f - 0.5) * 2) ** 0.8
        a = hub + [rnd.uniform(-10, 10), rnd.uniform(-10, 30)]
        land = np.array([W * 0.5 + side * reach * W * 0.46 + rnd.uniform(-14, 14), foot + rnd.uniform(-4, 3)])
        arch = (a + land) / 2 + [side * rnd.uniform(10, 40), -rnd.uniform(30, 70) * (0.4 + reach)]
        stems.append({'Op': 'tube', 'Spine': [r1(a), r1(arch), r1(land)], 'Width': [round(rnd.uniform(6, 9), 1), 3.5], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.75})
    #--- The trunk, short, splitting into limbs.
    top = hub + [0, -H * 0.16]
    stems.append({'Op': 'tube', 'Spine': [r1(hub + [0, 30]), r1(hub), r1(top)], 'Width': [16, 12], 'Style': 'groove', 'Ribs': 0.7, 'Hi': 0.7})
    tips = []
    for k in range(5):
        a = np.radians(-90 + (k - 2) * 30 + rnd.uniform(-10, 10))
        L = H * rnd.uniform(0.2, 0.3)
        tip = top + L * np.array([np.cos(a) * 1.5, np.sin(a)])
        stems.append({'Op': 'tube', 'Spine': [r1(top), r1((top + tip) / 2 + [0, -8]), r1(tip)], 'Width': [9, 4], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.7})
        tips.append(tip)
        #--- A drop root from the limb, straight down toward the mud.
        if k in (0, 4):
            d0 = (top + tip) / 2 + [rnd.uniform(-8, 8), 0]
            stems.append({'Op': 'tube', 'Spine': [r1(d0), r1(d0 + [rnd.uniform(-4, 4), (foot - d0[1]) * 0.6]), r1([d0[0] + rnd.uniform(-6, 6), foot - 4])],
                          'Width': [3.5, 2.5], 'Style': 'groove', 'Ribs': 0.2, 'Hi': 0.7})
    stems.append({'Op': 'shadow', 'Points': [[W * 0.04, foot - 10], [W * 0.96, foot - 10], [W * 0.96, H], [W * 0.04, H]], 'Edge': [[W * 0.06, foot], [W * 0.94, foot]], 'Reach': 12})
    #--- The crown: a dark heart, then leaves in clumps round the twigs, back ones dark and front ones lit.
    cx, cy = W * 0.5, H * 0.3
    heart = [r1([cx + W * 0.42 * np.cos(t) * rnd.uniform(0.85, 1.0), cy + H * 0.2 * np.sin(t) * rnd.uniform(0.8, 1.0)]) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    ops = [{'Op': 'form', 'Points': heart, 'Lo': 0.55, 'Hi': 1.0, 'Angle': 25}]
    for i in range(leaves):
        f = i / leaves
        a = rnd.uniform(0, 2 * np.pi)
        rr = np.sqrt(rnd.uniform(0.05, 1.0))
        x, y = cx + np.cos(a) * rr * W * 0.46, cy + np.sin(a) * rr * H * 0.24
        L, w = rnd.uniform(14, 22), rnd.uniform(5, 8)
        th = rnd.uniform(-np.pi, 0) if rnd.random() < 0.7 else rnd.uniform(0, np.pi)
        d, nrm = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
        b = np.array([x, y])
        leaf = [r1(b), r1(b + d * L * 0.3 + nrm * w), r1(b + d * L * 0.75 + nrm * w * 0.6), r1(b + d * L), r1(b + d * L * 0.75 - nrm * w * 0.6), r1(b + d * L * 0.3 - nrm * w)]
        lo, hi = (0.4, 0.95) if f < 0.45 else (0.05, 0.6)
        ops.append({'Op': 'form', 'Points': leaf, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Angle': round(np.degrees(th) + 90) % 180, 'Width': 1.2})
        ops.append({'Op': 'outline', 'Points': [r1(b + d * 1.5), r1(b + d * L * 0.9)], 'Width': 0.6, 'Weight': 0.7})
    #--- The seedlings, pencils hanging from the crown's underside.
    for _ in range(9):
        x = cx + rnd.uniform(-0.38, 0.38) * W
        y0 = cy + H * 0.16 + rnd.uniform(-6, 6)
        L = rnd.uniform(24, 44)
        ops.append({'Op': 'tube', 'Spine': [r1([x, y0]), r1([x + rnd.uniform(-2, 2), y0 + L])], 'Width': [3.2, 2.2], 'Style': 'groove', 'Ribs': 0.0, 'Hi': 0.6})
    stem_name, leaf_name = f'BP{n:04d}{stem}', f'BP{n + 1:04d}{stem}LEAVES'
    note = "Mangle rojo (red mangrove) in L3's dunes: stilt roots and drop roots on bark, its leaves and seedlings stacked on verde."
    write(stem_name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'bark', 'Ops': stems})
    write(leaf_name, {'Note': 'Its crown, stacked over ' + stem_name, 'Size': [W, H], 'Seed': seed + 1, 'Paper': 'verde', 'Ops': ops})
    return [{'Name': stem_name, 'Note': note, 'Stack': [leaf_name], 'Mipmaps': True}]


#--- The lift (Fabio, 2026-12-11: "something more appropriate and better drawn"): a slab of the beach's own seboruco on a ribbed ram that
#--- comes up out of the steaming fissure it lay in; the crate's weight on the slab held it shut. Each drawn at its size in the game and
#--- printed at twice, for Scale 0.5; the slab is the old deck's solid (314x27).
DECK = (314, 27)
RAM = (40, 500)
VENT = (380, 70)
LIP = (380, 30)


def lift_deck(n, seed=1426):
    """The slab: its top a little seen from above, pitted and lit; its face worked as seboruco, broken at its ends and along its foot,
    barnacled; the ram's riveted flange grown into its foot at the middle."""
    W, H = DECK
    rnd = np.random.default_rng(seed)
    far = [[3, 1.5], [W / 3, 1], [2 * W / 3, 1.5], [W - 3, 1.5]]
    foot = jag(rnd, [[W - 2, 22], [W * 0.8, 25], [W * 0.55, 24], [W * 0.3, 25.5], [2, 22]], 1.6, 7)
    poly = far + [[W - 0.5, 5], [W - 1.5, 14]] + [list(q) for q in foot] + [[0.5, 14], [1, 5]]
    ops = seboruco(rnd, poly, W, H, beds=11, holes=2.4, lo=0.22, hi=0.85, angle=72)
    top = [[3, 1.5], [W - 3, 1.5], [W - 1, 8], [1, 8]]
    ops.append({'Op': 'form', 'Points': top, 'Sharp': True, 'Lo': 0.0, 'Hi': 0.25, 'Angle': 8, 'Fine': True, 'Width': 1.2})
    for x in rnd.uniform(8, W - 8, 46):
        ops.append({'Op': 'dot', 'At': r1([x, rnd.uniform(3, 7)]), 'R': round(rnd.uniform(0.5, 1.2), 1)})
    for x in rnd.uniform(14, W - 14, 5):
        ops.append({'Op': 'scribble', 'Region': [r1([x - 4, 4.5]), r1([x, 3]), r1([x + 5, 4.5]), r1([x, 6.5])], 'Density': 1.5})
    ops.append({'Op': 'outline', 'Points': [r1(q) for q in jag(rnd, [[1, 8], [W / 2, 8.5], [W - 1, 8]], 0.6, 12)], 'Width': 1.6, 'Weight': 1.2})
    ops.append({'Op': 'shadow', 'Points': [[1, 8], [W - 1, 8], [W - 1, 14], [1, 14]], 'Edge': [[1, 8], [W - 1, 8]], 'Reach': 5, 'Hi': 0.8})
    #--- Its ends broken off: a fracture across each, the far side darker.
    for x, s in ((6, 1), (W - 6, -1)):
        ops.append({'Op': 'outline', 'Points': [r1([x, 9]), r1([x + s * 3, 15]), r1([x + s * 1, 21])], 'Width': 1.2, 'Weight': 1.0})
        ops.append({'Op': 'hatch', 'Region': [r1([x - s * 4, 9]), r1([x, 9]), r1([x + s * 1, 21]), r1([x - s * 4, 21])], 'Angle': 70, 'Lo': 0.4, 'Hi': 0.75})
    #--- Barnacles along its foot.
    for x in rnd.uniform(10, W - 10, 18):
        if abs(x - W / 2) > 30:
            ops.append({'Op': 'pebble', 'At': r1([x, rnd.uniform(19, 22)]), 'R': round(rnd.uniform(1.2, 2.2), 1), 'Flat': 0.8})
    #--- The ram's flange, riveted, grown into the stone at the middle of its foot.
    c = W / 2
    ops.append({'Op': 'form', 'Points': [[c - 26, 16], [c + 26, 16], [c + 22, 26], [c - 22, 26]], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.9, 'Angle': 80, 'Width': 1.6})
    ops.append({'Op': 'tube', 'Spine': [[c - 20, 21.5], [c + 20, 21.5]], 'Width': 6, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.75})
    ops.append({'Op': 'rivets', 'Path': [[c - 23, 18], [c + 23, 18]], 'Spacing': 9, 'R': 1.0})
    ops.append({'Op': 'shadow', 'Points': [[c - 26, 13], [c + 26, 13], [c + 26, 17], [c - 26, 17]], 'Edge': [[c - 26, 16], [c + 26, 16]], 'Reach': 3})
    name = f'BP{n:04d}LIFTDECK'
    note = "L3's lift, a slab of seboruco on its ram (Fabio, 2026-12-11): the old deck's 314x27, printed 628x54 for Scale 0.5."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'coral', 'Print': [W * 2, H * 2], 'Ops': ops})
    return [{'Name': name, 'Note': note, 'Bleed': 'LRT'}]


def lift_ram(n, seed=1428):
    """The ram under the slab, drawn by the game from the slab's foot down to where it goes into the fissure: a ribbed conduit in grooves,
    shaded round, banded and riveted along it, wet from the steam down its shadow side; its head flared under the flange."""
    W, H = RAM
    rnd = np.random.default_rng(seed)
    c = W / 2
    ops = [{'Op': 'tube', 'Spine': [[c, -4], [c, H / 2], [c, H + 4]], 'Width': 28, 'Style': 'groove', 'Ribs': 0.2, 'Bands': [0.18, 0.42, 0.66, 0.9],
            'Plate': [0.5, 0.6], 'Hi': 0.9}]
    for y in (0.53, 0.57):
        ops.append({'Op': 'rivets', 'Path': [[c - 10, H * y], [c + 10, H * y]], 'Spacing': 5, 'R': 1.0})
    #--- The wet: a darker run down the shadow side, drips standing on the bands.
    ops.append({'Op': 'hatch', 'Region': [[c + 6, 0], [c + 13, 0], [c + 13, H], [c + 6, H]], 'Angle': 88, 'Lo': 0.25, 'Hi': 0.55, 'Spacing': 2.6})
    for f in (0.18, 0.42, 0.66, 0.9):
        y = H * f
        ops.append({'Op': 'outline', 'Points': [r1([c + 9, y + 3]), r1([c + 9.5, y + 8 + rnd.uniform(0, 6)])], 'Width': 1.0, 'Weight': 0.9})
    #--- The head, flared to meet the flange.
    ops.append({'Op': 'form', 'Points': [[c - 20, 0], [c + 20, 0], [c + 15, 10], [c - 15, 10]], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.95, 'Angle': 75, 'Width': 1.6})
    ops.append({'Op': 'shadow', 'Points': [[c - 15, 10], [c + 15, 10], [c + 15, 20], [c - 15, 20]], 'Edge': [[c - 15, 10], [c + 15, 10]], 'Reach': 8})
    name = f'BP{n:04d}LIFTRAM'
    note = "The ram L3's lift rises on (2026-12-11): a ribbed grooved conduit, 40x500 in the game, printed 80x1000; the lift's Ram."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Print': [W * 2, H * 2], 'Ops': ops})
    return [{'Name': name, 'Note': note, 'Bleed': 'TB'}]


def lift_vent(n, seed=1427):
    """The fissure the slab lies in, on the floor's top face a little seen from above: its far wall of seboruco going down into the dark,
    the dark worked in scribble, wet stain and salt round its lips, shells; the ram's way down at the middle a ribbed socket."""
    W, H = VENT
    rnd = np.random.default_rng(seed)
    far = jag(rnd, [[18, 22], [W / 3, 20], [2 * W / 3, 21], [W - 18, 22]], 2.0, 9)
    near = jag(rnd, [[W - 18, 46], [W / 2, 47], [18, 46]], 2.0, 9)
    slot = [r1(q) for q in list(far) + list(near)]
    stain = [r1(q) for q in jag(rnd, [[4, 24], [40, 12], [W / 2, 9], [W - 40, 12], [W - 4, 24], [W - 30, 56], [W / 2, 60], [30, 56]], 3.0, 10, closed=True)]
    ops = [{'Op': 'hatch', 'Region': stain, 'Lo': 0.05, 'Hi': 0.32, 'Angle': 20, 'Spacing': 3.2},
           {'Op': 'fill', 'Points': slot},
           {'Op': 'scribble', 'Region': slot, 'Density': 2.2}]
    #--- The far wall going down: lit along its top, darker as it goes, beds across it.
    wall = [r1(q) for q in list(far)] + [r1([x, 33 + rnd.uniform(-2, 2)]) for x in np.linspace(W - 22, 22, 12)]
    ops.append({'Op': 'form', 'Points': wall, 'Lo': 0.35, 'Hi': 0.9, 'Angle': 80, 'Width': 1.2})
    for y in (25, 29):
        ops.append({'Op': 'outline', 'Points': [r1([x, y + rnd.normal(0, 0.8)]) for x in np.linspace(30, W - 30, 10)], 'Width': 0.8, 'Weight': 0.7})
    ops.append({'Op': 'outline', 'Points': [r1(q) for q in far], 'Width': 1.6, 'Weight': 1.2})
    ops.append({'Op': 'outline', 'Points': [r1(q) for q in near], 'Width': 1.4, 'Weight': 1.0})
    #--- Salt crusted on the lips: little pale chips with a dark pit.
    for x in rnd.uniform(24, W - 24, 18):
        y = (rnd.uniform(12, 19) if rnd.random() < 0.5 else rnd.uniform(49, 56))
        ops.append({'Op': 'pebble', 'At': r1([x, y]), 'R': round(rnd.uniform(1.2, 2.4), 1), 'Flat': 0.6})
    ops.append({'Op': 'port', 'At': [W / 2, 38], 'R': 12, 'Ribbed': True})
    name = f'BP{n:04d}LIFTVENT'
    note = "The steaming fissure L3's lift lies in (2026-12-11): a slot in the rock, its far wall going down, a ribbed socket for the ram."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'coral', 'Print': [W * 2, H * 2], 'Ops': ops})
    return [{'Name': name, 'Note': note}]


def lift_lip(n, seed=1429):
    """The fissure's near lip, laid over the slab's foot and the ram's: a row of seboruco stones set in the sand, the ram's ribbed collar
    among them at the middle, each stone's shadow on the sand under it."""
    W, H = LIP
    rnd = np.random.default_rng(seed)
    ops = []
    x = 6.0
    while x < W - 10:
        w = rnd.uniform(18, 40)
        if abs(x + w / 2 - W / 2) < 34:
            x = W / 2 + 26
            continue
        cx, top = x + w / 2, rnd.uniform(2, 6)
        rx, ry = w / 2, rnd.uniform(8, 12)
        pts = [[cx + rx * np.cos(a) * rnd.uniform(0.85, 1.08), top + ry + ry * min(np.sin(a), 0.55) * rnd.uniform(0.85, 1.08)] for a in np.linspace(np.pi, 3 * np.pi, 12, endpoint=False)]
        pts = jag(rnd, pts, 1.4, 5, closed=True)
        ops += seboruco(rnd, pts, W, H, beds=10, holes=2.4, lo=0.15, hi=0.8)
        ops.append({'Op': 'shadow', 'Points': [r1([cx - rx, top + ry]), r1([cx + rx * 1.15, top + ry]), r1([cx + rx * 1.15, H]), r1([cx - rx, H])],
                    'Edge': [r1([cx - rx * 0.7, top + ry * 1.5]), r1([cx + rx, top + ry * 1.5])], 'Reach': 6})
        x += w * rnd.uniform(0.75, 1.0)
    #--- The collar the ram goes down through: a grooved ring seen from the front, riveted, its shadow on the stones.
    c = W / 2
    ops.append({'Op': 'form', 'Points': [[c - 26, 3], [c + 26, 3], [c + 30, 13], [c + 24, 21], [c - 24, 21], [c - 30, 13]], 'Sharp': True, 'Lo': 0.25, 'Hi': 0.9, 'Angle': 80, 'Width': 1.8})
    ops.append({'Op': 'tube', 'Spine': [[c - 25, 9], [c, 10.5], [c + 25, 9]], 'Width': 8, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.8})
    ops.append({'Op': 'rivets', 'Path': [[c - 22, 17], [c + 22, 17]], 'Spacing': 8, 'R': 1.1})
    ops.append({'Op': 'shadow', 'Points': [[c - 30, 21], [c + 34, 21], [c + 34, H], [c - 30, H]], 'Edge': [[c - 24, 21], [c + 26, 21]], 'Reach': 6})
    name = f'BP{n:04d}LIFTLIP'
    note = "The near lip of the fissure L3's lift lies in (2026-12-11): seboruco stones and the ram's collar, laid over the slab's foot."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'coral', 'Print': [W * 2, H * 2], 'Ops': ops})
    return [{'Name': name, 'Note': note}]


#--- The barrel, the hatch and the mast (Fabio, 2026-12-11, the rock and plate beat: "the rock should be a bit bigger, and it should be a side
#--- wooden barrel that floated away from a ship ... the pressure plate should integrate with the ground well", the stump that burst "not
#--- the exploding trunk"). The barrel lies on its side as a rolling trunk does (trocha_beats.rolled_contour): its picture only its contour,
#--- its near head the Wheel the game turns, its staves the Skin laid round it, bellied by the seventh SkinAxis value.
#--- Since 2026-12-12 it is the body of L12's trunk for the ditch, the one Maceo pushes (trocha.LOG; Fabio: the tala's oblique body had "the
#--- wrong convexity, concavity. Use the one Maceo pushes in La Trocha"): lying straight into the depth, its near head below, the far end
#--- up the picture, the game's default round (no SkinRound); its picture, ends, radii and box are that trunk's, only bellied.
BARREL = trocha.LOG
B_SLANT = (0.0, -1.0)
B_LONG, B_R, B_RF, B_BELLY = trocha.LOG_REACH, trocha.LOG_R, trocha.LOG_RF, 6
B_NEAR = trocha.LOG_END
B_FAR = (round(B_NEAR[0] + B_LONG * B_SLANT[0], 1), round(B_NEAR[1] + B_LONG * B_SLANT[1], 1))
B_BOX = list(trocha.LOG_BOX)
#--- Six clear round the rim, so no pad moves its middle: the game turns it about its middle by half its width.
B_DISC = 2 * B_R + 12
B_SKIN = (512, 256)
HATCH = (150, 50)
MAST = (44, 478)
MAST_STONES = (100, 40)


def shifts_pad(name):
    """How much paper build.py added over a drawing's top (art/pad_shifts.json), to place what is measured in its picture."""
    sys.path.insert(0, os.path.join(HERE, '..', 'media'))
    import shifts
    return shifts.load().get(name, [0, 0, 0, 0])[1]


def shifts_left(name):
    """How much paper build.py added at a drawing's west side."""
    sys.path.insert(0, os.path.join(HERE, '..', 'media'))
    import shifts
    return shifts.load().get(name, [0, 0, 0, 0])[0]


def barrel(n, seed=1843):
    """The barrel lying into the depth, only what stays still as it rolls: its contour down both bellied sides and round the far end."""
    W, H = BARREL
    pts = trocha_beats.rolled_contour(B_NEAR, B_FAR, B_R, B_RF, B_SLANT, B_BELLY)
    name = f'BP{n:04d}BARREL'
    note = "L3's barrel from a ship, lying on its side into the depth on L12's ditch trunk's body (2026-12-12): its contour over its Skin, its head the Wheel."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'snag', 'Ops': [{'Op': 'outline', 'Points': pts, 'Closed': False, 'Width': 2.2, 'Weight': 1.0, 'Shade': 0.8}]})
    return [{'Name': name, 'Note': note, 'Plain': 'a contour over its Skin'}]


def barrel_head(n, seed=1844):
    """Its near head, turned by the game as it rolls: the stave ends round it and the croze, four boards across with their grain, a burnt
    brand, the tap hole a ribbed eye, a crack, barnacles at the rim. The end grain on snag under the boards on beige."""
    rnd = np.random.default_rng(seed)
    S, R = B_DISC, B_R
    c = np.array([S / 2, S / 2])
    ring = lambda r, k=40: [r1(c + r * np.array([np.cos(a), np.sin(a)])) for a in np.linspace(0, 2 * np.pi, k, endpoint=False)]
    chime = [{'Op': 'form', 'Points': ring(R), 'Lo': 0.35, 'Hi': 0.9, 'Angle': 45, 'Width': 2.0}]
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False) + rnd.uniform(-0.05, 0.05):
        u = np.array([np.cos(a), np.sin(a)])
        chime.append({'Op': 'outline', 'Points': [r1(c + u * (R - 9)), r1(c + u * (R - 0.5))], 'Width': 1.3, 'Weight': 1.0})
    head = [{'Op': 'form', 'Points': ring(R - 9), 'Lo': 0.02, 'Hi': 0.4, 'Angle': 50, 'Width': 1.8}]
    r9 = R - 9
    for x in (-r9 / 2, 0, r9 / 2):
        h = np.sqrt(max(r9 * r9 - x * x, 0))
        head.append({'Op': 'outline', 'Points': [r1(c + [x + rnd.normal(0, 0.4), -h + 1]), r1(c + [x, 0]), r1(c + [x + rnd.normal(0, 0.4), h - 1])], 'Width': 1.5, 'Weight': 1.0})
    for _ in range(14):
        x = rnd.uniform(-r9 + 6, r9 - 6)
        h = np.sqrt(max(r9 * r9 - x * x, 0)) - 3
        y0 = rnd.uniform(-h, h * 0.2)
        head.append({'Op': 'outline', 'Points': [r1(c + [x, y0]), r1(c + [x + rnd.normal(0, 0.6), y0 + rnd.uniform(10, 28)])], 'Width': 0.7, 'Weight': 0.6})
    #--- The shade toward the lower right, the side away from the light.
    head.append({'Op': 'hatch', 'Region': [r1(c + (r9 - 1) * np.array([np.cos(a), np.sin(a)])) for a in np.linspace(-0.4, 2.0, 14)] + [r1(c + [8, 8])],
                 'Angle': -40, 'Lo': 0.15, 'Hi': 0.45, 'Spacing': 2.6})
    head.append({'Op': 'shadow', 'Points': ring(R - 9, 24), 'Edge': [r1(c + (R - 9) * np.array([np.cos(a), np.sin(a)])) for a in np.linspace(-2.6, -0.6, 8)], 'Reach': 6})
    #--- A brand burnt in, faded: a ring and a mark through it.
    head.append({'Op': 'outline', 'Points': ring(12, 16), 'Closed': True, 'Width': 1.2, 'Weight': 0.55})
    head.append({'Op': 'outline', 'Points': [r1(c + [-7, 6]), r1(c + [0, -7]), r1(c + [7, 6])], 'Width': 1.4, 'Weight': 0.55})
    head.append({'Op': 'port', 'At': r1(c + [20, 22]), 'R': 5, 'Ribbed': True})
    head.append({'Op': 'outline', 'Points': [r1(c + [-30, -14]), r1(c + [-18, -10]), r1(c + [-8, -16])], 'Width': 1.2, 'Weight': 1.0})
    for _ in range(10):
        a = rnd.uniform(0.3, 1.6)
        q = c + (R - rnd.uniform(3, 8)) * np.array([np.cos(a), np.sin(a)])
        head.append({'Op': 'pebble', 'At': r1(q), 'R': round(rnd.uniform(1.4, 2.6), 1), 'Flat': 0.8})
    name = f'BP{n:04d}BARRELHEAD'
    note = "Its near head, the barrel's Wheel (2026-12-11): stave ends and croze, four boards, a brand, the tap hole a ribbed eye."
    write(name, {'Note': note, 'Size': [S, S], 'Seed': seed, 'Paper': 'snag', 'Ops': chime})
    write(name + 'BOARDS', {'Note': 'Its boards, stacked over ' + name, 'Size': [S, S], 'Seed': seed + 1, 'Paper': 'beige', 'Ops': head})
    return [{'Name': name, 'Note': note, 'Stack': [name + 'BOARDS']}]


def barrel_skin(n, seed=1845):
    """Its staves unwrapped, as trocha_beats.big_skin: sixteen staves with their joints and grain, four iron hoops gone to rust and
    weeping it, the bung a ribbed eye, barnacles and weed toward one end; worked flat, since the game lights it."""
    rnd = np.random.default_rng(seed)
    W, H = B_SKIN
    ops = [{'Op': 'fill', 'Points': [[-4, -4], [W + 4, -4], [W + 4, H + 4], [-4, H + 4]]},
           {'Op': 'hatch', 'Region': [[-6, -6], [W + 6, -6], [W + 6, H + 6], [-6, H + 6]], 'Lo': 0.14, 'Hi': 0.14, 'Rim': 0, 'Angle': 90, 'Spacing': 3.0, 'Passes': 1}]
    for k in range(16):
        x = k * W / 16 + rnd.normal(0, 0.8)
        ops.append({'Op': 'outline', 'Points': [r1([x, -4]), r1([x + rnd.normal(0, 0.6), H / 2]), r1([x, H + 4])], 'Width': 1.8, 'Weight': 1.1})
        for _ in range(3):
            gx = x + rnd.uniform(5, W / 16 - 5)
            y0 = rnd.uniform(0, H * 0.5)
            ops.append({'Op': 'outline', 'Points': [r1([gx, y0]), r1([gx + rnd.normal(0, 0.8), y0 + rnd.uniform(40, 110)])], 'Width': 0.7, 'Weight': 0.6})
    for f in (0.07, 0.25, 0.75, 0.93):
        y = H * f
        ops.append({'Op': 'form', 'Points': [[-4, y - 7], [W + 4, y - 7], [W + 4, y + 7], [-4, y + 7]], 'Sharp': True, 'Lo': 0.45, 'Hi': 0.6, 'Rim': 0, 'Angle': 0, 'Width': 1.4})
        ops.append({'Op': 'rivets', 'Path': [[8, y], [W - 8, y]], 'Spacing': 64, 'R': 1.4})
        for x in rnd.uniform(20, W - 20, 6):
            ops.append({'Op': 'hatch', 'Region': [r1([x - 3, y + 7]), r1([x + 3, y + 7]), r1([x + 2, y + 7 + rnd.uniform(10, 24)]), r1([x - 2, y + 7 + rnd.uniform(8, 18)])],
                        'Angle': 90, 'Lo': 0.3, 'Hi': 0.5, 'Spacing': 2.2})
    ops.append({'Op': 'port', 'At': [W * 0.3, H * 0.5], 'R': 9, 'Ribbed': True})
    for _ in range(40):
        ops.append({'Op': 'pebble', 'At': r1([rnd.uniform(40, W - 40), H - abs(rnd.normal(0, 14)) - 18]), 'R': round(rnd.uniform(1.4, 3.0), 1), 'Flat': 0.8})
    name = f'BP{n:04d}BARRELSKIN'
    note = "The barrel's staves unwrapped, its Skin (2026-12-11): staves, rusted hoops, the bung; worked flat."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'snag', 'Ops': ops})
    return [{'Name': name, 'Note': note, 'Mipmaps': True, 'Bleed': 'LTRB', 'Plain': 'a Skin, worked flat: the game lights it'}]


def hatch(n, seed=1846):
    """The plate: a hatch board off the wreck lying in the sand on the plane's far half, its planks along his way and two battens into the
    depth, nailed, a ring bolt, a split, barnacles at its end; sand drifted over its west end and along its near edge so it lies in the
    ground, not on it. Drawn at the trigger's size (the game stretches the art into its rect and squashes it as it is pressed)."""
    W, H = HATCH
    rnd = np.random.default_rng(seed)
    dx, dy = 34, -16
    a, b = np.array([6.0, 40.0]), np.array([112.0, 40.0])
    top = [r1(a), r1(b), r1(b + [dx, dy]), r1(a + [dx, dy])]
    ops = [{'Op': 'form', 'Points': top, 'Sharp': True, 'Lo': 0.05, 'Hi': 0.45, 'Angle': 2, 'Fine': True, 'Width': 1.6},
           {'Op': 'form', 'Points': [r1(a), r1(b), r1(b + [0, 4]), r1(a + [0, 4])], 'Sharp': True, 'Lo': 0.5, 'Hi': 0.9, 'Angle': 0, 'Width': 1.2},
           {'Op': 'form', 'Points': [r1(b), r1(b + [dx, dy]), r1(b + [dx, dy + 4]), r1(b + [0, 4])], 'Sharp': True, 'Lo': 0.35, 'Hi': 0.8, 'Angle': 60, 'Width': 1.2}]
    for f in (1 / 3, 2 / 3):
        ops.append({'Op': 'outline', 'Points': [r1(a + [dx * f, dy * f]), r1((a + b) / 2 + [dx * f, dy * f + rnd.normal(0, 0.3)]), r1(b + [dx * f, dy * f])], 'Width': 1.3, 'Weight': 1.0})
    for _ in range(9):
        f = rnd.uniform(0.08, 0.92)
        x0 = rnd.uniform(a[0] + 4, b[0] - 40)
        p = np.array([x0 + dx * f, 40 + dy * f])
        ops.append({'Op': 'outline', 'Points': [r1(p), r1(p + [rnd.uniform(18, 36), rnd.normal(0, 0.4)])], 'Width': 0.6, 'Weight': 0.6})
    for x in (26, 86):
        p, q = np.array([x, 40.0]), np.array([x + dx, 40.0 + dy])
        ops.append({'Op': 'outline', 'Points': [r1(p), r1(q)], 'Width': 2.2, 'Weight': 1.1})
        ops.append({'Op': 'shadow', 'Points': [r1(p), r1(q), r1(q + [7, 0]), r1(p + [7, 0])], 'Edge': [r1(p), r1(q)], 'Reach': 5})
        for f in (0.2, 0.5, 0.8):
            ops.append({'Op': 'dot', 'At': r1(p + (q - p) * f), 'R': 1.0})
    ops.append({'Op': 'port', 'At': r1(a + [64 + dx / 2, dy / 2]), 'R': 3.2, 'Ribbed': True})
    ops.append({'Op': 'outline', 'Points': [r1(a + [30 + dx * 0.55, dy * 0.55]), r1(a + [52 + dx * 0.5, dy * 0.5]), r1(a + [66 + dx * 0.56, dy * 0.56])], 'Width': 1.2, 'Weight': 1.0})
    for _ in range(8):
        f = rnd.uniform(0, 1)
        ops.append({'Op': 'pebble', 'At': r1(b + [dx * f + rnd.uniform(-6, 0), dy * f + rnd.uniform(0, 3)]), 'R': round(rnd.uniform(1.2, 2.0), 1), 'Flat': 0.8})
    #--- Its foot in the sand: dark along the near edge, under the end.
    ops.append({'Op': 'shadow', 'Points': [r1(a + [0, 4]), r1(b + [0, 4]), r1(b + [dx, dy + 4]), r1(b + [dx + 4, dy + 9]), r1(b + [0, 9]), r1(a + [0, 9])],
                'Edge': [r1(a + [0, 4]), r1(b + [0, 4]), r1(b + [dx, dy + 4])], 'Reach': 5, 'Hi': 0.8})
    #--- The sand drifted over it: a mound over its west end, a lip along its near edge, stippled, its own shadow side worked.
    sand = []
    mound = [[4, 46], [7, 37], [15, 32], [27, 32], [35, 38], [30, 46]]
    sand.append({'Op': 'form', 'Points': mound, 'Lo': 0.06, 'Hi': 0.4, 'Angle': 10, 'Width': 0.6})
    for x in np.linspace(14, 104, 6):
        w = rnd.uniform(10, 18)
        sand.append({'Op': 'form', 'Points': [r1([max(x - w, 4), 46]), r1([x - w * 0.4, 39.5 + rnd.uniform(0, 1.5)]), r1([x + w * 0.4, 39.5 + rnd.uniform(0, 1.5)]), r1([x + w, 46])],
                     'Lo': 0.05, 'Hi': 0.35, 'Angle': 8, 'Width': 0.6})
    for _ in range(30):
        sand.append({'Op': 'dot', 'At': r1([rnd.uniform(2, 110), rnd.uniform(41, 48)]), 'R': round(rnd.uniform(0.4, 0.9), 1)})
    name = f'BP{n:04d}HATCH'
    note = "L3's plate (2026-12-11): a hatch board off the wreck lying in the sand, sand drifted over it; the trigger's art at its 150x50."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'snag', 'Print': [W * 2, H * 2], 'Ops': ops})
    write(name + 'SAND', {'Note': 'The sand over it, stacked over ' + name, 'Size': [W, H], 'Seed': seed + 1, 'Paper': 'papel', 'Print': [W * 2, H * 2], 'Ops': sand})
    return [{'Name': name, 'Note': note, 'Stack': [name + 'SAND']}]


def mast(n, seed=1847):
    """The broken mast of a wreck stepped upright in the sand: shaded round along it, its grain and splits, broken off at the top in
    teeth, two iron bands, a sheave hole a ribbed eye, a frayed shroud hanging, barnacles and weed at its foot. Its heel stands on the
    hatch board's east end: weighed down, the board levers it over east. Its east side is the card's, so it lies on the ground once it
    has turned about the card's corner (StillObject.Topple); the stones at its foot are their own picture and stay."""
    W, H = MAST
    rnd = np.random.default_rng(seed)
    foot, tip = np.array([W - 22.0, H - 2.0]), np.array([W - 22.0, 34.0])
    d = (tip - foot) / np.hypot(*(tip - foot))
    nn = np.array([-d[1], d[0]])
    #--- Broken off square across, its end in teeth: spikes up along the grain, bites down between them.
    teeth = [tip + nn * s * 18 + d * (rnd.uniform(-2, 10) if k % 2 else rnd.uniform(-16, -8)) for k, s in enumerate(np.linspace(-1, 1, 9))]
    poly = [foot - nn * 20] + teeth + [foot + nn * 20]
    spine = [r1(foot), r1((foot + tip) / 2), r1(tip)]
    m = landing.polymask((H, W), [r1(q) for q in poly])
    ops = [{'Op': 'form', 'Points': [r1(q) for q in poly], 'Along': spine, 'Lo': 0.06, 'Hi': 0.85, 'Width': 2.0, 'Sharp': True}]
    ops += landing.wood(rnd, m, spine, 34, lines=8, knots=2, hi=0.7, lo=0.06, splits=2)[1:]
    for k in range(0, 9, 2):
        q = teeth[k]
        ops.append({'Op': 'outline', 'Points': [r1(q), r1(q - d * rnd.uniform(14, 30) + nn * rnd.normal(0, 1.5))], 'Width': 1.2, 'Weight': 1.0})
    ops.append({'Op': 'hatch', 'Region': [r1(q) for q in teeth] + [r1(tip + nn * 18 - d * 22), r1(tip - nn * 18 - d * 22)], 'Angle': 80, 'Lo': 0.3, 'Hi': 0.7, 'Spacing': 2.2})
    for y in (0.3, 0.62):
        p = foot + (tip - foot) * y
        ops.append({'Op': 'tube', 'Spine': [r1(p - nn * 19), r1(p + nn * 19)], 'Width': 8, 'Style': 'groove', 'Ribs': 0.45, 'Hi': 0.8})
        ops.append({'Op': 'rivets', 'Path': [r1(p - nn * 15 + d * 2), r1(p + nn * 15 + d * 2)], 'Spacing': 6.5, 'R': 1.0})
    ops.append({'Op': 'port', 'At': r1(foot + (tip - foot) * 0.86), 'R': 6, 'Ribbed': True})
    shroud = [foot + (tip - foot) * 0.8 - nn * 12, foot + (tip - foot) * 0.62 - nn * 17, foot + (tip - foot) * 0.45 - nn * 16]
    ops.append({'Op': 'tube', 'Spine': [r1(q) for q in shroud], 'Width': 3.4, 'Ribs': 0.6, 'Cap2': 'fray', 'Hi': 0.8})
    for _ in range(26):
        t = abs(rnd.normal(0, 0.06))
        ops.append({'Op': 'pebble', 'At': r1(foot + (tip - foot) * (0.03 + t) + nn * rnd.uniform(-15, 15)), 'R': round(rnd.uniform(1.3, 2.6), 1), 'Flat': 0.8})
    ops.append({'Op': 'shadow', 'Points': [r1(foot - nn * 20 + [0, -40]), r1(foot + nn * 20 + [0, -40]), r1(foot + nn * 20), r1(foot - nn * 20)], 'Edge': [r1(foot - nn * 20), r1(foot + nn * 20)], 'Reach': 22})
    name = f'BP{n:04d}MAST'
    note = "L3's broken mast in the sand (2026-12-11): it stands where the stump stood, and the barrel on the hatch board levers it over east."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'snag', 'Ops': ops})
    return [{'Name': name, 'Note': note, 'Bleed': 'LR'}]


def mast_stones(n, seed=1848):
    """The seboruco stones the mast was stepped between, and the sand heaped at its heel; they stay when it falls."""
    W, H = MAST_STONES
    rnd = np.random.default_rng(seed)
    ops = []
    for cx, rx, ry in ((18, 15, 13), (84, 13, 11), (66, 8, 6)):
        top = H - 3 - 2 * ry
        pts = [[cx + rx * np.cos(a) * rnd.uniform(0.85, 1.08), top + ry + ry * min(np.sin(a), 0.6) * rnd.uniform(0.85, 1.05)] for a in np.linspace(np.pi, 3 * np.pi, 12, endpoint=False)]
        ops += seboruco(rnd, jag(rnd, pts, 1.2, 5, closed=True), W, H, beds=10, holes=2.0, lo=0.15, hi=0.82)
        ops.append({'Op': 'shadow', 'Points': [r1([cx - rx, H - 8]), r1([cx + rx * 1.2, H - 8]), r1([cx + rx * 1.2, H]), r1([cx - rx, H])],
                    'Edge': [r1([cx - rx * 0.6, H - 4]), r1([cx + rx * 0.9, H - 4])], 'Reach': 5})
    name = f'BP{n:04d}MASTSTONES'
    note = "The stones at the foot of L3's mast (2026-12-11), laid over its heel; they stay when it falls."
    write(name, {'Note': note, 'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Ops': ops})
    return [{'Name': name, 'Note': note}]


#--- The treads, and what lies on them.
def beach_extra(seed, **kw):
    return lambda far, near, x0, x1: shells_and_wrack(np.random.default_rng(seed), far, near, x0, x1, **kw)


def top_extra(seed):
    return lambda far, near, x0, x1: rock_top(np.random.default_rng(seed), far, near, x0, x1)


BEACH_GRASS = {'Spacing': [70, 220], 'Clump': [2, 6], 'Height': [6, 18]}
#--- The dunes are held by grass, thicker and taller than the beach's.
DUNE_GRASS = {'Spacing': [26, 90], 'Clump': [3, 8], 'Height': [10, 28]}


def cut(line, x0, x1):
    """A walk line from x0 to x1, its ends where the line is there."""
    return [(x0, at(line, x0))] + [p for p in line if x0 < p[0] < x1] + [(x1, at(line, x1))]


def treads():
    entries, objs = [], []
    lines = {
        'BA': (1050, [p for p in BEACH if p[0] < NEW_X0] + [(NEW_X0, at(BEACH, NEW_X0))], BEACH_PLANE, 'ocre', beach_extra(1050), [(-20, 640), (1460, 1570)],
               'the landing beach'),
        'DU': (1416, cut(BEACH, NEW_X0, 3000), BEACH_PLANE, 'ocre', beach_extra(1416, wrack=0.5, shells=5, coconuts=1.4), [(1600, 1720), (2150, 2780), (2900, 2990)],
               'the dunes'),
        'WS': (1418, cut(BEACH, 3000, HOLE[0]), BEACH_PLANE, 'ocre', beach_extra(1418, wrack=0.3, shells=9, coconuts=0.8, holes=16), [(3250, 3950), (4560, 4690)],
               'the second dune and the wet sand'),
        'EA': (1420, cut(BEACH, HOLE[1], BEACH_X1), BEACH_PLANE, 'ocre', beach_extra(1420, coconuts=1.2), [(6560, 7300)], 'the last rise'),
        'FL': (1052, [W(T1, i) for i in range(18)], FLOOR_PLANE, 'ocre', beach_extra(1052, coconuts=1.0), [(e(2700), e(3150)), (e(3420), e(3800))], 'the beach under the terrace'),
        'HS': (1054, [W(T1, i) for i in range(22, PEAK + 1)], HEAD_PLANE, 'coral', top_extra(1054), [], 'the terrace'),
        'PK': (1056, [W(T2, i) for i in range(0, 6)], PEAK_PLANE, 'coral', top_extra(1056), [], 'the cliff'),
        'VL': (1058, [W(T2, i) for i in range(6, 23)], VALLEY_PLANE, 'ocre', beach_extra(1058, shells=4), [(e(7060), e(7600)), (e(8100), e(8500))], 'the valley'),
    }
    for stem, (n, line, plane, paper, extra, runs, note) in lines.items():
        grass = dict(DUNE_GRASS if stem in ('DU', 'WS') else BEACH_GRASS, Runs=runs) if runs else None
        op = {'Patch': 0.14, 'Clods': 10} if paper == 'ocre' else {'Patch': 0.3, 'Clods': 6, 'Lo': 0.22, 'Hi': 0.78}
        got, o = tread(n, stem, line, plane, paper, op=op, extra=extra, grass=grass, note=note)
        entries += got
        objs += o
    return entries, objs


def build():
    """Writes every drawing and its sheet entry; returns the level's new pieces by role, for tools/levels/l3_playita.py."""
    entries, out = [], {'beach': []}
    e, out['log'] = log_middle(1044)
    entries += e
    for n, stem, x0, x1, seed, rk in ((1040, 'A', BEACH_X0, 1300, 1040, [(30, 300, 30, 0, None), (980, 1240, 56, 0, None)]),
                                      (1042, 'B', 1300, NEW_X0, 1042, [(1330, 1550, 36, 0, conduit(120, 150, 110, 12, 13))]),
                                      (1410, 'C', NEW_X0, 3000, 1410, [(1700, 1880, 50, 0, None)]),
                                      (1412, 'D', 3000, HOLE[0], 1412, [(4330, 4560, 34, 0, conduit(1420, 160, 120, -8, 13))]),
                                      (1414, 'F', HOLE[1], BEACH_X1, 1414, [(7180, 7420, 44, 0, None)])):
        e, o = beach_piece(n, stem, x0, x1, seed, rk)
        entries += e
        out['beach'].append(o)
    e, out['terrace'] = terrace(1045)
    entries += e
    e, out['cliff'] = cliff(1047)
    entries += e
    e, out['treads'] = treads()
    entries += e
    entries += uva_caleta(1060, "UVACALETA", 360, 220, 1060, 110)
    entries += uva_caleta(1062, "UVACALETAB", 240, 150, 1062, 64)
    entries += tuna(1064)
    entries += driftwood(1065)
    entries += rocks(1066, 'SEBORUCO', 260, 120, 1066, [(70, 84, 58, 34), (160, 92, 70, 30), (226, 104, 30, 16)])
    entries += rocks(1067, 'SEBORUCOB', 180, 90, 1067, [(64, 64, 52, 26), (136, 74, 36, 18)])
    entries += cargo(1867) + sum((cask(nn, nn, D, Hb, stem) for _, D, Hb, nn, stem in CASKS), []) + barrel_head(1870, seed=1870)
    entries += moon(1074) + crate(1075)
    entries += mangrove(1422, 'MANGROVE', 420, 300, 1422, 150) + mangrove(1424, 'MANGROVEB', 300, 220, 1424, 90, roots=8)
    entries += lift_deck(1426) + lift_vent(1427) + lift_ram(1428) + lift_lip(1429)
    entries += barrel(1843) + barrel_head(1844) + barrel_skin(1845) + hatch(1846) + mast(1847) + mast_stones(1848)
    upsert(entries)
    print('wrote', len(entries), 'entries:', ' '.join(e['Name'] for e in entries))
    out['names'] = [e['Name'] for e in entries]
    return out


if __name__ == '__main__':
    build()
