"""The chain-link fence across his way at the end of L21 (Fabio, 2026-12-05, Inside's oblique fence): it runs into the depth across the whole
plane, seen through the church's camera (lens.py), so it falls away from its near post down at the right to its far post up at the left.
Galvanised posts and a top rail, the mesh in diamonds and nothing between the wires, so he and the ground show through it.

Two pictures of the same size: the half behind his line (BP1393FENCE, the still) and the half in front of it (BP1394FENCENEAR, its
FrontTexture, drawn over him). The level script (tools/levels/l21_beats.py) takes FENCE_X, TOP and the picture's corner from here.
    py tools/ballpen/fence.py
    py tools/ballpen/build.py BP1393FENCE BP1394FENCENEAR --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from lens import Lens

#--- Where it crosses his line, the ground he walks, and how tall it stands over it (out of a jump's and a ledge catch's reach).
FENCE_X, GROUND = 24700, 712
TOP = 330
LENS = Lens(FENCE_X, GROUND)
SF, SN = LENS.far_near(76, 70)
#--- The mesh: wires a CELL apart along the fence and up it, crossing as diamonds a little taller than wide.
CELL, TALL = 15.0, 1.35
POSTS = (SF, -40.0, SN)

_corners = [LENS.world(s, v) for s in (SF, SN) for v in (-6, TOP + 14)]
AT = (math.floor(min(p[0] for p in _corners)) - 24, math.floor(min(p[1] for p in _corners)) - 16)
SIZE = (math.ceil(max(p[0] for p in _corners)) + 24 - AT[0], math.ceil(max(p[1] for p in _corners)) + 12 - AT[1])


def P(s, v):
    x, y = LENS.world(s, v)
    return r1([x - AT[0], y - AT[1]])


def scale_at(s):
    return LENS.f / (LENS.f - s)


def wires(s0, s1, rnd):
    """The two families of wires between s0 and s1, each a straight line on the fence and so a straight line in the picture."""
    ops = []
    span = (SN - SF) + TOP / TALL
    for family in (1, -1):
        c = -span
        while c < span:
            #--- A wire is s = c + family * v / TALL; clipped to the panel and to [s0, s1].
            lo, hi = 2.0, TOP - 2.0
            pts = []
            for v in (lo, hi):
                pts.append((c + family * v / TALL, v))
            (sa, va), (sb, vb) = pts
            ta = 0.0
            tb = 1.0
            for bound, keep_above in ((s0, True), (s1, False)):
                da, db = sa - bound, sb - bound
                if not keep_above:
                    da, db = -da, -db
                if da < 0 and db < 0:
                    ta, tb = 1.0, 0.0
                    break
                if da < 0:
                    ta = max(ta, da / (da - db))
                elif db < 0:
                    tb = min(tb, da / (da - db))
            if tb - ta > 0.02:
                a = (sa + (sb - sa) * ta, va + (vb - va) * ta)
                b = (sa + (sb - sa) * tb, va + (vb - va) * tb)
                w = 1.05 * scale_at((a[0] + b[0]) / 2)
                ops.append(op('outline', points=[P(*a), P((a[0] + b[0]) / 2 + rnd.uniform(-0.4, 0.4), (a[1] + b[1]) / 2), P(*b)],
                              width=round(w, 2), weight=0.9, shade=0.3))
            c += CELL
    return ops


def post(s, rnd):
    k = scale_at(s)
    return [op('tube', spine=[P(s, -6), P(s, TOP * 0.5), P(s, TOP + 10)], width=round(7 * k, 1), style='groove', ribs=0.0, hi=0.7,
               cap2='ball'),
            op('scribble', region=[P(s - 10, -6), P(s + 10, -6), P(s + 10, 4), P(s - 10, 4)], density=0.5)]


def half(s0, s1, seed):
    rnd = np.random.default_rng(seed)
    ops = wires(s0, s1, rnd)
    #--- The tension wire along the foot and the rail along the top, over the mesh.
    ops.append(op('outline', points=[P(s0, 3), P((s0 + s1) / 2, 2), P(s1, 3)], width=1.1))
    ops.append(op('tube', spine=[P(s0, TOP), P(s1, TOP)], width=round(5 * scale_at((s0 + s1) / 2), 1), style='groove', ribs=0.0, hi=0.7))
    #--- The twisted knuckles over the rail.
    s = s0
    while s < s1 - 2:
        ops.append(op('outline', points=[P(s, TOP + 1), P(s + CELL * 0.5, TOP + 6), P(s + CELL, TOP + 1)], width=0.7, weight=0.5))
        s += CELL
    for p in POSTS:
        if s0 <= p < s1 or (p == SN and s1 == SN):
            ops += post(p, rnd)
    return ops


def main():
    names = []
    for name, (s0, s1), seed, note in (
            ('BP1393FENCE', (SF, 0.0), 1393, 'L21 end: the chain-link fence across his way, the half behind his line (far post, mesh, rail), seen through lens.py.'),
            ('BP1394FENCENEAR', (0.0, SN), 1394, 'The chain-link fence\'s half in front of his line, drawn over him (FrontTexture of BP1393FENCE).')):
        write(name, {'Note': note, 'Size': list(SIZE), 'Seed': seed, 'Paper': 'gris', 'Ops': half(s0, s1, seed)})
        names.append({'Name': name, 'Note': note})
    upsert(names)
    print('fence at', AT, SIZE, 'far/near', round(SF, 1), round(SN, 1))


if __name__ == '__main__':
    main()
