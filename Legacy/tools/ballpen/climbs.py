"""Roots he climbs, each drawn to its own face's height so nothing repeats and nothing is cut square: let down from a clump in the
soil over the lip, some hugging the face, some hanging free and bowed out, forking into each other, some ending short in frayed
tips, the rest splaying their feet into the ground. The climbable itself is drawn with BP488CLIMBCLEAR, nothing, under the picture.

Each picture's wall is at WALL from its own west edge (side 1, the rock east of the face) or from its east edge (side -1), and its
lip is LIP from its top: place it at (wall - WALL, lip - LIP), or (wall - (W - WALL), lip - LIP) for side -1. Run:
    py tools/ballpen/climbs.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from countryside import card, plain

W = 150
WALL = 104
LIP = 28


def root_climb(seed, face_h, side=1, n=6):
    rnd = np.random.default_rng(seed)
    floor = LIP + face_h
    H = floor + 12
    ops, spines = [], []
    #--- The shadow in the corner under the lip, where the roots come over.
    ops.append(op('scribble', region=[[WALL - 8, LIP + 2], [WALL + 2, LIP + 2], [WALL + 2, LIP + 30], [WALL - 5, LIP + 16]], density=0.8))
    #--- Where each hangs, spread across the climb unevenly; one or two thick, the rest of every size down to a cord.
    xs = np.sort(rnd.uniform(WALL - 54, WALL - 4, n))[::-1]
    sizes = rnd.permutation([rnd.uniform(14, 18)] + [rnd.uniform(4, 12) for _ in range(n - 1)])
    for i, (x, w0) in enumerate(zip(xs, sizes)):
        reach = w0 > 7 or rnd.random() < 0.35
        #--- Most come over the lip from the soil; some out of the face itself, lower down, from a crack.
        if i < 2 or rnd.random() < 0.45:
            head = [r1([WALL + rnd.uniform(8, 42), LIP + rnd.uniform(-3, 2)]), r1([WALL + rnd.uniform(-3, 5), LIP - rnd.uniform(2, 10)])]
            y0 = LIP + rnd.uniform(10, 28)
        else:
            y0 = LIP + rnd.uniform(40, face_h * 0.45)
            x = WALL - rnd.uniform(6, 16)
            head = [r1([WALL + 4, y0 - 30]), r1([WALL - 3, y0 - 14])]
            ops.append(op('scribble', region=[[WALL - 6, y0 - 36], [WALL + 2, y0 - 38], [WALL + 2, y0 - 16], [WALL - 4, y0 - 20]], density=0.9))
        y1 = floor if reach else y0 + (floor - y0) * rnd.uniform(0.35, 0.8)
        drift = rnd.uniform(-26, 26)
        k = max(3, int((y1 - y0) / 40))
        ph, fr, amp = rnd.uniform(0, 6.3), rnd.uniform(2.0, 7.0), rnd.uniform(4, 13)
        bow = 0 if x > WALL - 14 else rnd.uniform(0, 14)
        body = [r1([np.clip(x + drift * t - bow * np.sin(np.pi * t) + amp * np.sin(t * fr + ph), WALL - 64, WALL - 2), y0 + (y1 - y0) * t])
                for t in np.linspace(0, 1, k + 1)]
        pts = head + body
        if reach:
            out = -rnd.uniform(6, 30) if rnd.random() < 0.7 else rnd.uniform(4, 12)
            pts = pts[:-1] + [r1([pts[-1][0] + out * 0.35, floor - 16]), r1([pts[-1][0] + out, floor + 4])]
            ops.append(op('tube', spine=pts, width=[w0 * 0.75, w0, w0 * 0.8, w0 * 0.6, w0 * 0.9], style='groove', ribs=0.45, hi=0.75))
        else:
            ops.append(op('tube', spine=pts, width=[w0, w0 * 0.8, 2.4], style='groove', ribs=0.45, hi=0.75, cap2='fray'))
            for _ in range(int(rnd.integers(2, 4))):
                ops.append(op('root', start=r1([pts[-1][0] + rnd.uniform(-2, 2), pts[-1][1] - 2]), angle=float(rnd.uniform(70, 110)),
                              length=float(rnd.uniform(16, 44)), width=1.1, depth=1))
        spines.append((pts, w0))
    #--- Where one root met another it grew into it: a Y off one, down and across, on to the ground or ending in a frayed tip.
    for _ in range(max(2, n // 2)):
        pts, w0 = spines[int(rnd.integers(0, len(spines)))]
        k = int(rnd.integers(3, max(4, len(pts) - 2)))
        p = np.array(pts[k], float)
        across = rnd.choice([-1, 1]) * rnd.uniform(10, 26)
        y1 = floor + 4 if rnd.random() < 0.5 else p[1] + rnd.uniform(40, 120)
        y1 = min(y1, floor + 4)
        mid = [r1(p + [across * 0.5, (y1 - p[1]) * 0.25]), r1(p + [across, (y1 - p[1]) * 0.6]), r1([p[0] + across * 1.1, y1])]
        wb = max(3.0, w0 * 0.55)
        ops.append(op('tube', spine=[r1(p)] + mid, width=[wb, wb * 0.8, wb * 0.6], style='groove', ribs=0.5, hi=0.75, cap2=None if y1 >= floor else 'fray'))
    #--- Rootlets off the strands.
    for _ in range(int(face_h / 35)):
        pts, _ = spines[int(rnd.integers(0, len(spines)))]
        p = pts[int(rnd.integers(3, len(pts)))]
        ops.append(op('root', start=r1(p), angle=float(rnd.uniform(60, 120)), length=float(rnd.uniform(14, 34)), width=1.0, depth=1))
    #--- The soil heaped and torn where they come out of the top.
    for _ in range(5):
        ops.append(op('pebble', at=r1([WALL + rnd.uniform(6, 44), LIP + rnd.uniform(-1, 3)]), r=round(float(rnd.uniform(2.5, 5)), 1), flat=0.7))
    if side < 0:
        ops = [mirror(o) for o in ops]
    return [card(W, H, seed, 'brown', ops)]


def mirror(o):
    out = dict(o)
    for k in ('Points', 'Spine', 'Region'):
        if k in o:
            out[k] = [[round(W - x, 1), y] for x, y in o[k]]
    for k in ('At', 'Start'):
        if k in o:
            out[k] = [round(W - o[k][0], 1), o[k][1]]
    if 'Angle' in o:
        out['Angle'] = round(180 - o['Angle'], 1)
    return out


def clear(seed):
    return [card(8, 8, seed, 'papel', [])]


#--- Each climb's face height in its level: L4 from tools/levels/l4.py's faces (asserted there), the others from their levels.
DRAWINGS = [
    ('BP488CLIMBCLEAR', 'Nothing drawn: a climbable under a drawing of its own (the BP489- roots).', lambda: clear(4881)),
    ('BP489ROOTSCVA', 'L4 los repechos: roots down the tall face at 5019, 360 high, rock east.', lambda: root_climb(4891, 360, 1, 6)),
    ('BP490ROOTSCVB', 'L4 la bajada: roots down the tall face at 13047, 420 high, rock west.', lambda: root_climb(4901, 420, -1, 7)),
    ('BP491ROOTSCVC', 'L4 la cuesta: roots down the tall face at 22637, 250 high, rock east.', lambda: root_climb(4911, 250, 1, 5)),
    ('BP492ROOTSRVW', 'L3 la cañada alta: roots down the ravine\'s west wall at 51129, 340 high, rock west.', lambda: root_climb(4921, 340, -1, 6)),
    ('BP493ROOTSRVE', 'L3 la cañada alta: roots down the ravine\'s east wall at 51469, 340 high, rock east.', lambda: root_climb(4931, 340, 1, 6)),
    ('BP643ROOTSSIMAW', 'L4 the inner galleries: roots down the west wall of the flooded sima, 260 high, rock west.', lambda: root_climb(6431, 260, -1, 6)),
    ('BP644ROOTSSIMAE', 'L4 the inner galleries: roots down the east wall of the flooded sima, 260 high, rock east.', lambda: root_climb(6441, 260, 1, 5)),
    ('BP494ROOTSSTACK', 'L3 the stone stack: roots down its west side at 55950, 523 high, the stack east.', lambda: root_climb(4941, 523, 1, 7)),
]


def build(only=()):
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **plain(make()[0])))
        entries.append({'Name': name, 'Note': note})
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
