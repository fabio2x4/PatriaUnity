"""A climbing vine across his way (Fabio, 2026-12-09: "beautiful vines with different color of greens that the player will climb onto ... like
the fence, in a 2.5D oblique way"): an aguinaldo blanco grown over a barbacoa of rough poles, seen through the church's camera (lens.py) as
the L21 fence is, falling away from its near post at the right to its far post up at the left. Its stems cross into a net he climbs as he
climbs the fence's mesh (the same fence kind: Up on it, over its top rail, down the far side); between them the ground shows through.

Two pictures of the same size, as the fence's: the half behind his line (BP1682VINE, the still) and the half in front (BP1683VINENEAR, its
FrontTexture). The leaves that stir as he climbs are not in them: BP1682VINE.leaves.json lists them, drawn by the game from
BP1681VINELEAVES (foliage.py) on springs (Rustle.cs). tools/levels/l21_beats.py takes VINE_X, TOP and AT from here.
    py tools/ballpen/vine.py
    py tools/ballpen/build.py BP1682VINE BP1683VINENEAR --register
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from lens import Lens

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

#--- Where it crosses his line, the ground, and how tall it stands (out of a jump's and a ledge catch's reach, as the fence).
VINE_X, GROUND = 25250, 712
TOP = 320
LENS = Lens(VINE_X, GROUND)
SF, SN = LENS.far_near(76, 70)
POSTS = (SF + 4, -46.0, SN - 4)
#--- The leaf greens of the picture, darkest first; the lit ones mostly on the upper left, as the light comes.
GREENS = ['darkleaf', 'leafdark', 'havgreen', 'verde', 'leaf', 'leaflight']

_corners = [LENS.world(s, v) for s in (SF, SN) for v in (-8, TOP + 30)]
AT = (math.floor(min(p[0] for p in _corners)) - 40, math.floor(min(p[1] for p in _corners)) - 30)
SIZE = (math.ceil(max(p[0] for p in _corners)) + 40 - AT[0], math.ceil(max(p[1] for p in _corners)) + 16 - AT[1])


def P(s, v):
    x, y = LENS.world(s, v)
    return r1([x - AT[0], y - AT[1]])


def k_at(s):
    return LENS.f / (LENS.f - s)


def pole(rnd, a, b, w):
    """A rough pole from (s, v) a to b, a little crooked, drawn through the lens."""
    pts = []
    for t in np.linspace(0, 1, 6):
        s = a[0] + (b[0] - a[0]) * t
        v = a[1] + (b[1] - a[1]) * t + (rnd.normal(0, 1.5) if 0 < t < 1 else 0)
        pts.append((s + (rnd.normal(0, 1.2) if 0 < t < 1 else 0), v))
    k = k_at((a[0] + b[0]) / 2)
    return [op('tube', spine=[P(*q) for q in pts], width=round(w * k, 1), ribs=0, hi=0.72)]


def lash(s, v, k):
    """Bejuco lashing where two poles cross."""
    return [op('outline', points=[P(s - 5, v + 5), P(s + 5, v - 5)], closed=False, width=round(1.3 * k, 2), weight=1.0),
            op('outline', points=[P(s - 5, v - 5), P(s + 5, v + 5)], closed=False, width=round(1.3 * k, 2), weight=1.0)]


def frame(rnd):
    ops = []
    for s in POSTS:
        ops += pole(rnd, (s, -8), (s, TOP + 16), 9)
        ops.append(op('scribble', region=[P(s - 9, -6), P(s + 9, -6), P(s + 9, 5), P(s - 9, 5)], density=0.5))
    for v in (TOP, TOP * 0.5):
        ops += pole(rnd, (SF - 6, v), (SN + 6, v - 3), 6)
        for s in POSTS:
            ops += lash(s, v, k_at(s))
    return ops


def stems(rnd):
    """The vine's stems as (s, v) paths from the ground up over the barbacoa: some climbing straight with a wander, some crossing on the
    slant, so together they are a net; a few go over the top rail and hang a little down the far side."""
    out = []
    span = SN - SF
    for i in range(16):
        s0 = SF + 8 + (span - 16) * (i + rnd.uniform(-0.3, 0.3)) / 15
        slope = rnd.choice([-1, 1]) * rnd.uniform(0.18, 0.5) if i % 3 else rnd.normal(0, 0.06)
        amp, freq, ph = rnd.uniform(3, 9), rnd.uniform(0.02, 0.045), rnd.uniform(0, 6.3)
        top = TOP + rnd.uniform(-6, 10)
        pts = []
        v = 0.0
        while v <= top:
            s = s0 + slope * v + amp * math.sin(v * freq + ph)
            #--- Turned back at the barbacoa's ends, as a stem finds the post and climbs it.
            if s < SF + 4 or s > SN - 4:
                slope = -slope
                s = min(max(s, SF + 4), SN - 4)
                s0 = s - slope * v - amp * math.sin(v * freq + ph)
            pts.append((s, v))
            v += 10
        if rnd.random() < 0.45:
            #--- Over the rail and hanging a little down past it.
            s_end, drop = pts[-1][0] + rnd.uniform(6, 16), rnd.uniform(30, 70)
            pts += [(s_end, top + 8), (s_end + 3, top - drop * 0.5), (s_end + 1, top - drop)]
        w = rnd.uniform(3.2, 5.0) if i % 4 == 0 else rnd.uniform(1.6, 2.6)
        out.append((pts, w))
    return out


def heart(rnd, c, size, angle):
    """A heart leaf at picture point c, `size` long, hanging at angle (radians, 0 down)."""
    L, wd = size, size * rnd.uniform(0.4, 0.5)
    ca, sa = math.cos(angle), math.sin(angle)

    def at(u, v):
        return r1([c[0] + u * ca - v * sa, c[1] + u * sa + v * ca])
    prof = [(0.0, 0.02), (0.32, -0.11), (0.72, -0.05), (0.98, 0.18), (0.9, 0.42), (0.58, 0.68), (0.22, 0.88), (0.0, 1.0)]
    pts = [at(u * wd, v * L) for u, v in prof] + [at(-u * wd, v * L) for u, v in prof[::-1]][1:-1]
    return [op('form', points=pts, along=[at(0, L), at(0, 0)], lo=0.05, hi=0.6, width=1.0, spacing=2.2, passes=2),
            op('outline', points=[at(0, 0), at(rnd.normal(0, 0.6), L * 0.5), at(0, L * 0.9)], closed=False, width=0.6, weight=0.6)]


def flower(rnd, c, k):
    """An aguinaldo blanco: a small white bell on a short stalk, nodding out from the stem, its mouth flared in five shallow lobes."""
    L = rnd.uniform(7.5, 10.0) * k
    ang = rnd.uniform(-1.1, 1.1) + (math.pi if rnd.random() < 0.25 else 0.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u, v):
        return r1([c[0] + u * ca - v * sa, c[1] + u * sa + v * ca])
    #--- Down its length v from the stalk; across it u, narrow at the base, flaring at the mouth.
    side = [(0.9, 0.0), (1.1, 0.35), (1.8, 0.7), (3.6, 0.95)]
    lobes = [at(3.6 * math.cos(t) * L / 8, L * (1.0 + 0.06 * math.sin(5 * t))) for t in np.linspace(0, np.pi, 7)]
    pts = [at(u * L / 8, v * L) for u, v in side] + lobes[1:-1] + [at(-u * L / 8, v * L) for u, v in side[::-1]]
    return [op('outline', points=[at(0, -L * 0.35), at(0, 0)], closed=False, width=round(0.8 * k, 2)),
            op('form', points=pts, along=[at(0, L), at(0, 0)], lo=0.0, hi=0.25, width=0.9, passes=1),
            op('outline', points=[at(0, L * 0.25), at(0, L * 0.9)], closed=False, width=0.5, weight=0.4)]


def half(s0, s1, seed):
    """One half's cards, from the frame back to the flowers, and its loose leaves for the game as [x, y, degrees, cell, size, front]."""
    rnd = np.random.default_rng(seed)
    full = np.random.default_rng(1682)
    poles, wood = frame(full), []
    greens = {g: [] for g in GREENS}
    flowers, loose = [], []
    cells = len(json.load(open(pictures.rig('BP1681VINELEAVES.rustle.json')))['Roots'])
    for pts, w in stems(full):
        mine = [q for q in pts if s0 - 2 <= q[0] <= s1 + 2]
        if len(mine) < 2:
            continue
        #--- Split where the stem leaves the half and comes back, so a piece never jumps across.
        runs, run = [], [mine[0]]
        for a, b in zip(mine, mine[1:]):
            if abs(b[1] - a[1]) > 40 or abs(b[0] - a[0]) > 20:
                runs.append(run)
                run = []
            run.append(b)
        runs.append(run)
        for run in runs:
            if len(run) < 2:
                continue
            k = k_at(run[0][0])
            wood.append(op('tube', spine=[P(*q) for q in run], width=[round(w * k, 1), round(max(1.2, w * 0.6) * k, 1)], ribs=0, hi=0.6))
            #--- Tendrils curling off it now and then.
            for q in run[2::5]:
                c = P(*q)
                d = rnd.choice([-1, 1])
                spiral = [r1([c[0] + d * (2 + 2.2 * t) * math.cos(t * 1.9), c[1] - 4 - (2 + 2.2 * t) * math.sin(t * 1.9)]) for t in np.linspace(0, 3.2, 9)]
                wood.append(op('outline', points=spiral, closed=False, width=0.7, weight=0.8))
            #--- Leaves along it, thick at the foot and thinner up: drawn ones in the picture, loose ones for the game.
            for j, (s, v) in enumerate(run):
                c = P(s, v)
                kk = k_at(s)
                dens = 0.75 - 0.35 * v / TOP
                if rnd.random() < dens:
                    lit = (v / TOP) * 0.6 + (s - SF) / (SN - SF) * -0.3 + rnd.normal(0, 0.35)
                    g = GREENS[int(np.clip(round(2.4 + lit * 3), 0, len(GREENS) - 1))]
                    greens[g] += heart(rnd, [c[0] + rnd.normal(0, 3), c[1] + rnd.normal(0, 2)], rnd.uniform(11, 17) * kk, rnd.normal(0, 0.9))
                if j % 2 == 0 and rnd.random() < 0.55:
                    loose.append([c[0] + rnd.normal(0, 2), c[1] + rnd.normal(0, 2), round(float(rnd.normal(0, 40)), 1), int(rnd.integers(cells)),
                                  round(float(kk * rnd.uniform(0.6, 0.85)), 2), 1 if s > 0 else 0])
                if v > TOP * 0.35 and rnd.random() < 0.06:
                    flowers += flower(rnd, [c[0] + rnd.normal(0, 4), c[1] + rnd.normal(0, 3)], kk)
            #--- One old stem gone to ribbed conduit for a stretch, a collar where it meets the rail: the machine in the vine.
            if w > 4.6 and len(run) > 12:
                seg = run[len(run) // 3: len(run) // 3 + 7]
                wood.append(op('tube', spine=[P(*q) for q in seg], width=round(w * 1.15 * k, 1), style='groove', bands=[0.5], hi=0.7))
    cards = [('bark', poles), ('olive', wood)] + [(g, greens[g]) for g in GREENS if greens[g]] + [('papel', flowers)]
    return [c for c in cards if c[1]], loose


def main():
    entries, leaves = [], []
    for name, (s0, s1), seed, note in (
            ('BP1682VINE', (SF, 0.0), 1682, 'L21 test: an aguinaldo vine over a barbacoa across his way, the half behind his line, seen through lens.py; climbed as a fence.'),
            ('BP1683VINENEAR', (0.0, SN), 1683, "The vine's half in front of his line, drawn over him (FrontTexture of BP1682VINE).")):
        cards, loose = half(s0, s1, seed)
        leaves += loose
        for j, (paper, ops) in enumerate(cards):
            part = name if j == 0 else f'{name}_{j}'
            write(part, {'Note': note if j == 0 else f'Card {j} of {name}, stacked over it.', 'Size': list(SIZE), 'Seed': seed + j, 'Paper': paper, 'Ops': ops})
        entries.append({'Name': name, 'Note': note, 'Stack': [f'{name}_{j}' for j in range(1, len(cards))]})
    upsert(entries)
    #--- The loose leaves far half first, each from the top down, so the lower overlap the upper.
    leaves.sort(key=lambda q: (q[5], q[1]))
    with open(pictures.rig('BP1682VINE.leaves.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'Atlas': 'BP1681VINELEAVES', 'Leaves': [[round(float(q[0]), 1), round(float(q[1]), 1)] + q[2:] for q in leaves]}, f)
        f.write('\n')
    print('vine at', AT, SIZE, 'far/near', round(SF, 1), round(SN, 1), len(leaves), 'loose leaves')


if __name__ == '__main__':
    main()
