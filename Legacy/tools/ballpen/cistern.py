"""The cistern in L21 (Fabio, 2026-12-05, Inside's flooded room): a walled concrete tank across the whole plane, seen through the church's
camera (lens.py), its near side open to the view. He climbs in over the low west wall; a lever on the floor opens the sluice in the back
wall, the water comes in and rises, and floating up on it he reaches the rope off the girder and gets out over the high east wall.

The game draws the water (WaterObject's Plane look) through the same lens, so the surface lies inside these walls at any height.
Pictures (art/ballpen/<Name>.json and sheet entries; change this and rerun it):
    BP1380CISTERN        back wall, floor, east wall, girder, sluice pipe: behind him; solid only in the east wall (Box)
    BP1381CISTERNWEST    the low west wall's half behind his line, solid (Box)
    BP1382CISTERNWESTNEAR  its half in front of his line, drawn over him
    BP1383LEVERUP / BP1384LEVERDOWN  the sluice lever before and after
    py tools/ballpen/cistern.py
    py tools/ballpen/build.py BP1380CISTERN BP1381CISTERNWEST BP1382CISTERNWESTNEAR BP1383LEVERUP BP1384LEVERDOWN --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from countryside import boxd
from lens import Lens

#--- The inside of the west wall is the lens's reference; the floor is the ground he walks.
X0, GROUND = 19560, 712
LENS = Lens(X0, GROUND)
SF, SN = LENS.far_near(76, 70)
#--- Inside from t 0 to INNER, walls WALL thick; the west wall low enough to climb in over from a step, the east one out of reach.
INNER, WALL = 700, 60
WEST_TOP, EAST_TOP, BACK_TOP = 332, 430, 640
#--- The sluice's mouth in the back wall (s, v, t), where the water pours from.
SLUICE = (SF + 30, 372, 560)
#--- The girder run out from the back wall over the water, and the rope's pivot under its end on his line.
GIRDER_T, GIRDER_V = 668, 560
PIVOT = LENS.world(0, GIRDER_V - 10, GIRDER_T)
#--- The lever on the floor, and its rod back to the sluice.
LEVER_T = 210
LEVER_SIZE = (150, 100)


def frame(points, pad=40, below=12):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    at = (math.floor(min(xs)) - pad, math.floor(min(ys)) - pad)
    return at, (math.ceil(max(xs)) + pad - at[0], math.ceil(max(ys)) + below - at[1])


def scale_at(s):
    return LENS.f / (LENS.f - s)


class Pic:
    def __init__(self, at):
        self.at = at

    def P(self, s, v, t):
        x, y = LENS.world(s, v, t)
        return r1([x - self.at[0], y - self.at[1]])

    def quad_t(self, t, s0, s1, v0, v1, n=10):
        """A face across his way (t fixed), running into the depth: as many points along it as boxd gives a box."""
        return [self.P(s, v0, t) for s in np.linspace(s0, s1, n)] + [self.P(s1, v, t) for s in [0] for v in np.linspace(v0, v1, n)][1:] \
            + [self.P(s, v1, t) for s in np.linspace(s1, s0, n)][1:] + [self.P(s0, v, t) for v in np.linspace(v1, v0, n)][1:-1]

    def quad_s(self, s, t0, t1, v0, v1, n=10):
        """A face along his way (s fixed), flat to the view."""
        return [self.P(s, v0, t) for t in np.linspace(t0, t1, n)] + [self.P(s, v, t1) for v in np.linspace(v0, v1, n)][1:] \
            + [self.P(s, v1, t) for t in np.linspace(t1, t0, n)][1:] + [self.P(s, v, t0) for v in np.linspace(v1, v0, n)][1:-1]

    def quad_v(self, v, t0, t1, s0, s1, n=10):
        """A level face (a wall's top, the floor)."""
        return [self.P(s0, v, t) for t in np.linspace(t0, t1, n)] + [self.P(s, v, t1) for s in np.linspace(s0, s1, n)][1:] \
            + [self.P(s1, v, t) for t in np.linspace(t1, t0, n)][1:] + [self.P(s, v, t0) for s in np.linspace(s1, s0, n)][1:-1]


def slant(p, s0, s1, v, t):
    """The angle a line running into the depth at height v makes in the picture: what wall grain and courses follow on a face across his way."""
    a, b = p.P(s0, v, t), p.P(s1, v, t)
    return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1)


def stains(p, rnd, face_pts, n, x_span, top, bottom):
    ops = []
    for _ in range(n):
        x = rnd.uniform(*x_span)
        y0 = top + rnd.uniform(14, 40)
        ln = rnd.uniform(60, bottom - y0)
        w = rnd.uniform(3, 9)
        ops.append(op('hatch', region=[r1([x, y0]), r1([x + w, y0]), r1([x + w * 0.7, y0 + ln]), r1([x + 1, y0 + ln * 0.9])], lo=0.35, hi=0.8, angle=90, spacing=2.2))
    return ops


def cistern():
    pts = [LENS.world(s, v, t) for s in (SF, SN) for v in (0, BACK_TOP + 10) for t in (-WALL, INNER + WALL)]
    at, size = frame(pts, below=24)
    p = Pic(at)
    rnd = np.random.default_rng(1380)
    ops = []
    #--- The back wall, from behind the west wall to past the east one: cast concrete in lifts, stained down from the sluice.
    back = p.quad_s(SF, -WALL - 20, INNER + WALL + 20, 0, BACK_TOP)
    ops.append(op('wall', points=back, grain=0, lo=0.28, hi=0.62, base=80))
    ops.append(op('courses', points=back, course=round(64 * scale_at(SF)), block=round(150 * scale_at(SF)), weight=0.4))
    bx0, bx1 = p.P(SF, 0, 0)[0], p.P(SF, 0, INNER)[0]
    ops += stains(p, rnd, back, 9, (bx0, bx1), p.P(SF, BACK_TOP, 0)[1], p.P(SF, 0, 0)[1])
    #--- The floor: wet concrete, darker toward the back, a drain grate in it.
    floor = p.quad_v(0, 0, INNER, SF, SN)
    ops.append(op('form', points=floor, lo=0.1, hi=0.45, angle=slant(p, SF, SN, 0, 300), sharp=True, rim=0.1))
    ops.append(op('shadow', points=p.quad_v(0, 0, INNER, SF, SF + 90), edge=[p.P(SF, 0, 0), p.P(SF, 0, INNER)], reach=30))
    grate = p.quad_v(0, 330, 400, -60, -20)
    ops.append(op('form', points=grate, lo=0.6, hi=1.0, sharp=True))
    for k in range(6):
        t = 334 + k * 11
        ops.append(op('outline', points=[p.P(-58, 0, t), p.P(-22, 0, t)], width=1.0))
    #--- The east wall: its inner face lit from the upper left, coursed; its top seen from above; its near end in shade.
    east = p.quad_t(INNER, SF, SN, 0, EAST_TOP)
    ops.append(op('wall', points=east, grain=slant(p, SF, SN, 200, INNER), lo=0.06, hi=0.36, base=60))
    ops.append(op('courses', points=east, course=40, block=110, angle=slant(p, SF, SN, 200, INNER), weight=0.35))
    ops.append(op('form', points=p.quad_v(EAST_TOP, INNER, INNER + WALL, SF, SN), lo=0.0, hi=0.2, sharp=True, rim=0.3))
    ops.append(op('wall', points=p.quad_s(SN, INNER, INNER + WALL, 0, EAST_TOP), grain=90, lo=0.45, hi=0.8, base=40))
    #--- Rust from the girder's foot, and the tide marks the water leaves on the east wall.
    for v in (180, 260, 340):
        ops.append(op('outline', points=[p.P(SF + 4, v, INNER), p.P(0, v - 1, INNER), p.P(SN - 4, v, INNER)], width=0.6, weight=0.4))
    #--- The sluice: an iron pipe out of the back wall, its gate wheel, and the rod from the lever along the floor and up the wall.
    ms, mv, mt = SLUICE
    ops.append(op('tube', spine=[p.P(SF, mv, mt), p.P(ms, mv, mt)], width=round(30 * scale_at(SF)), style='groove', ribs=0.35, hi=0.7, cap2='socket'))
    ops.append(op('port', at=p.P(ms, mv, mt), r=round(12 * scale_at(ms), 1), ribbed=True))
    ops.append(op('tube', spine=[p.P(SF, mv + 34, mt - 40), p.P(SF, mv + 34, mt + 40)], width=8, style='groove', ribs=0.4, hi=0.8))
    rod = [p.P(0, 4, LEVER_T), p.P(SF + 6, 4, LEVER_T), p.P(SF + 6, 4, mt - 20), p.P(SF + 6, mv + 30, mt - 20)]
    for a, b in zip(rod, rod[1:]):
        ops.append(op('tube', spine=[a, b], width=5, style='groove', ribs=0.0, hi=0.8))
    ops.append(op('rivets', path=[p.P(SF + 6, 60, mt - 20), p.P(SF + 6, mv, mt - 20)], spacing=28, r=1.6))
    #--- The girder run out from the back wall over the water, braced, and the block the rope hangs from at its end on his line.
    gs = [p.P(SF, GIRDER_V, GIRDER_T), p.P(-90, GIRDER_V, GIRDER_T), p.P(6, GIRDER_V, GIRDER_T)]
    ops.append(op('tube', spine=gs, width=13, style='groove', ribs=0.25, hi=0.75, bands=[0.1, 0.55]))
    ops.append(op('tube', spine=[p.P(SF, GIRDER_V - 150, GIRDER_T), p.P(-110, GIRDER_V - 6, GIRDER_T)], width=7, style='groove', ribs=0.3, hi=0.8))
    ops.append(op('rivets', path=[p.P(SF + 10, GIRDER_V + 3, GIRDER_T), p.P(-6, GIRDER_V + 3, GIRDER_T)], spacing=16, r=1.4))
    ops.append(op('port', at=p.P(0, GIRDER_V - 8, GIRDER_T), r=6))
    box = [round(LENS.world(0, EAST_TOP, INNER)[0] - at[0]), round(LENS.world(0, EAST_TOP, INNER)[1] - at[1]), WALL, EAST_TOP]
    return {'Note': 'L21: the cistern, back wall, floor and east wall in lens.py\'s camera; solid only in the east wall.', 'Size': list(size),
            'Seed': 1380, 'Paper': 'gris', 'Ops': ops}, at, box


def west_wall():
    pts = [LENS.world(s, v, t) for s in (SF, SN) for v in (0, WEST_TOP) for t in (-WALL, 0)]
    at, size = frame(pts, below=24)
    p = Pic(at)
    halves = []
    for s0, s1, seed in ((SF, 0.0, 1381), (0.0, SN, 1382)):
        ops = []
        outer = p.quad_t(-WALL, s0, s1, 0, WEST_TOP)
        ops.append(op('wall', points=outer, grain=slant(p, SF, SN, 160, -WALL), lo=0.12, hi=0.45, base=50))
        ops.append(op('courses', points=outer, course=40, block=110, angle=slant(p, SF, SN, 160, -WALL), weight=0.35))
        ops.append(op('form', points=p.quad_v(WEST_TOP, -WALL, 0, s0, s1), lo=0.0, hi=0.2, sharp=True, rim=0.3))
        if s1 == SN:
            ops.append(op('wall', points=p.quad_s(SN, -WALL, 0, 0, WEST_TOP), grain=90, lo=0.4, hi=0.75, base=40))
        halves.append(ops)
    box = [round(LENS.world(0, WEST_TOP, -WALL)[0] - at[0]), round(LENS.world(0, WEST_TOP, -WALL)[1] - at[1]), WALL, WEST_TOP]
    return halves, at, size, box


def lever(down):
    """A cast lever on a riveted base: up (shut) leaning west, down (open) leaning east."""
    w, h = LEVER_SIZE
    pivot = (w / 2, h - 22)
    a = math.radians(55 if down else -35)
    tip = (pivot[0] + math.sin(a) * 64, pivot[1] - math.cos(a) * 64)
    ops = [op('form', points=[[10, h - 4], [w - 10, h - 4], [w - 16, h - 24], [16, h - 24]], lo=0.3, hi=0.7, sharp=True),
           op('tube', spine=[r1(pivot), r1(tip)], width=7, style='groove', ribs=0.0, hi=0.8, cap2='ball'),
           op('port', at=r1(pivot), r=7, ribbed=True),
           op('rivets', path=[[16, h - 10], [w - 16, h - 10]], spacing=8, r=1.4)]
    return {'Note': 'L21 cistern: the sluice lever, ' + ('thrown (open).' if down else 'shut.'), 'Size': [w, h], 'Seed': 1383 + int(down), 'Paper': 'gris', 'Ops': ops}


def main():
    doc, at, box = cistern()
    write('BP1380CISTERN', doc)
    names = [{'Name': 'BP1380CISTERN', 'Note': doc['Note']}]
    halves, wat, wsize, wbox = west_wall()
    for name, ops, note in (('BP1381CISTERNWEST', halves[0], 'L21 cistern: the low west wall, its half behind his line; solid.'),
                            ('BP1382CISTERNWESTNEAR', halves[1], 'L21 cistern: the low west wall, its half in front of his line, drawn over him.')):
        write(name, {'Note': note, 'Size': list(wsize), 'Seed': 1381, 'Paper': 'gris', 'Ops': ops})
        names.append({'Name': name, 'Note': note})
    for name, down in (('BP1383LEVERUP', False), ('BP1384LEVERDOWN', True)):
        d = lever(down)
        write(name, d)
        names.append({'Name': name, 'Note': d['Note']})
    upsert(names)
    print('cistern at', at, doc['Size'], 'box', box, '| west at', wat, wsize, 'box', wbox, '| pivot', [round(c) for c in PIVOT], '| SF SN', round(SF, 1), round(SN, 1))


if __name__ == '__main__':
    main()
