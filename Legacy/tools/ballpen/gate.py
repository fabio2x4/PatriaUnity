"""The boarded gate (Fabio, 2026-11-13: the boards moved out of L4's cave into the town, "not flat but more like in the angle" of
Inside's door): a yard wall of Cabo Haitiano running away from the view across his way, seen at a slant, its portón boarded up
with planks pried off a plank at a time (kind "boards"). From BP692.

The wall's face is drawn as a parallelogram: its far end up and to the west, its near end down and to the east, where the wall's
cut end faces the view. A point on the face is P(u, v): u across the wall's depth, far 0 to near 1, v up from its foot.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/gate.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op, box
from countryside import card, pole, plain
from cave import dense

#--- The face: its far edge at X0, D across, falling S over it; the wall HIGH tall, its cut end END wide.
X0, D, S, HIGH, END = 14, 150, 120, 360, 22
#--- The wall's top at the far edge, and its foot there.
TOP = 26
FOOT = TOP + HIGH
W, H = X0 + D + END + 10, FOOT + S + 8
SLANT = math.degrees(math.atan2(S, D))
#--- The portón: across the face from U0 to U1, DOOR tall.
U0, U1, DOOR = 0.12, 0.86, 250
#--- Each plank's height on the face [from, to], lowest first; the lowest three come off, leaving the gap at the foot.
PLANKS = [(4, 38), (46, 80), (88, 122), (132, 166), (174, 208), (216, 248)]
TORN = (0, 1, 2)
#--- Where he meets it: the middle of the face, its foot in the picture, and the solid column there [x, y, w, h] (the wall's top
#--- runs on above the portón, out of reach, so the way is only through it).
MID = 0.5
MID_FOOT = FOOT + S * MID
BODY = [round(X0 + D * 0.4), round(TOP + S * 0.4), round(D * 0.2), round(MID_FOOT - TOP - S * 0.4)]
GAP = round(PLANKS[TORN[-1] + 1][0])


def P(u, v):
    """A point on the face: u across its depth, v up from its foot."""
    return r1([X0 + D * u, FOOT + S * u - v])


def face(u0, u1, v0, v1):
    return [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]


def rows(v0, v1, u=MID):
    """The picture rows a band of the face covers at u, top first."""
    return [round(FOOT + S * u - v1), round(FOOT + S * u - v0)]


def wall(seed):
    """The wall: whitewash fallen off in places to its courses, the cap of tiles along its top, the cut end toward the view, and the
    portón's dark beyond its jambs."""
    rnd = np.random.default_rng(seed)
    #--- Run on under the cap, which covers the corners the op rounds off.
    whole = face(0, 1, 0, HIGH + 16)
    ops = [op('wall', points=whole, grain=SLANT, lo=0.12, hi=0.5, base=40),
           op('courses', points=face(0.02, 0.5, HIGH * 0.55, HIGH * 0.9), course=16, block=40, angle=SLANT, weight=0.4),
           op('courses', points=face(0.55, 0.98, 6, 70), course=16, block=40, angle=SLANT, weight=0.45)]
    #--- The cut end, square to the view: paler, lit.
    ex = X0 + D
    end = [[ex, TOP + S], [ex + END, TOP + S - 4], [ex + END, FOOT + S - 2], [ex, FOOT + S]]
    ops += [op('wall', points=end, grain=90, lo=0.02, hi=0.22, base=20),
            op('courses', points=[[ex + 1, FOOT + S - 90], [ex + END - 1, FOOT + S - 92], [ex + END - 1, FOOT + S - 3], [ex + 1, FOOT + S - 1]],
               course=16, block=END, weight=0.5)]
    #--- The cap: a band of masonry over the top, its edge of grooved tiles, and the shadow it casts on the face.
    cap = [[X0 - 6, TOP - 14], [ex + END + 6, TOP + S - 18], [ex + END + 6, TOP + S + 2], [X0 - 6, TOP + 4]]
    ops += [op('shadow', points=face(0, 1, HIGH - 30, HIGH), edge=[P(0, HIGH), P(1, HIGH)], reach=26, hi=0.85),
            op('form', points=cap, sharp=True, lo=0.1, hi=0.6, width=1.6),
            op('tube', spine=[[X0 - 4, TOP - 12], [ex + END + 4, TOP + S - 16]], width=9, style='groove', ribs=0.6, hi=0.7)]
    #--- The way beyond the portón, dark, and the dark worked deepest low down where he crawls.
    hole = face(U0, U1, 0, DOOR)
    ops += [op('form', points=hole, sharp=True, lo=0.72, hi=1.0, passes=4, spacing=2.2, width=1.0, rim=0.1),
            op('scribble', region=dense(face(U0 + 0.02, U1 - 0.02, 2, DOOR * 0.6)), density=0.8)]
    #--- Cracks in the whitewash, and a root of the wall's own fig down from the cap.
    for _ in range(3):
        u, v = rnd.uniform(0.1, 0.9), rnd.uniform(DOOR + 30, HIGH - 30)
        a = P(u, v)
        ops.append(op('outline', points=[a, r1([a[0] + 6, a[1] + 14]), r1([a[0] + 3, a[1] + 26]), r1([a[0] + 9, a[1] + 40])], closed=False, width=1.0, weight=0.7))
    ops.append(op('root', start=P(0.3, HIGH - 4), angle=92.0, length=70.0, width=1.4, depth=2))
    return ops


def plank(rnd, k, stub=False):
    """One plank nailed across the jambs, its ends broken unevenly past them, grain along it, a nail at each jamb. A stub is what a
    torn one left at the far jamb: a short splintered end, still nailed."""
    v0, v1 = PLANKS[k]
    a = U0 - rnd.uniform(0.02, 0.05)
    if stub:
        b = U0 + rnd.uniform(0.08, 0.13)
        pts = [P(a, v0 + 1), P(b - 0.03, v0), P(b, v0 + 7), P(b - 0.04, (v0 + v1) / 2), P(b + 0.01, v1 - 6), P(b - 0.02, v1), P(a, v1 - 1)]
        return [op('form', points=pts, sharp=True, lo=0.1, hi=0.55, width=1.3), op('dot', at=P(U0 + 0.03, (v0 + v1) / 2), r=1.8)]
    b = U1 + rnd.uniform(0.02, 0.06)
    j = lambda: rnd.uniform(-1.5, 1.5)
    pts = [P(a, v0 + j()), P(b, v0 + j()), P(b + rnd.uniform(-0.02, 0.01), (v0 + v1) / 2), P(b - rnd.uniform(0, 0.02), v1 + j()),
           P(a + rnd.uniform(0, 0.02), v1 + j()), P(a - rnd.uniform(-0.01, 0.01), (v0 + v1) / 2)]
    ops = [op('form', points=pts, sharp=True, lo=0.08, hi=0.5, width=1.4, angle=SLANT)]
    for _ in range(3):
        u, g = rnd.uniform(a + 0.05, b - 0.4), rnd.uniform(v0 + 6, v1 - 6)
        ops.append(op('outline', points=[P(u, g), P(u + 0.2, g + rnd.uniform(-1.5, 1.5)), P(u + rnd.uniform(0.3, 0.45), g + rnd.uniform(-1, 1))],
                      closed=False, width=0.8, weight=0.6))
    ku = rnd.uniform(a + 0.15, b - 0.15)
    kx, ky = P(ku, (v0 + v1) / 2)
    ops.append(op('form', points=[r1([kx + 5 * np.cos(t), ky + 3 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 7)[:-1]], lo=0.3, hi=0.8, width=0.9))
    #--- The shadow it casts on what is behind, under its lower edge.
    ops.append(op('shadow', points=face(a, b, v0 - 8, v0), edge=[P(a, v0), P(b, v0)], reach=8, hi=0.6))
    ops += [op('dot', at=P(U0 + 0.03, (v0 + v1) / 2), r=1.8), op('dot', at=P(U1 - 0.02, (v0 + v1) / 2), r=1.8)]
    return ops


def boarded(seed, torn):
    """The portón: two jambs and a lintel, the planks across, the lowest torn ones leaving stubs at the far jamb.
    torn: how many have come off."""
    rnd = np.random.default_rng(seed)
    #--- The jambs stand upright, so they are drawn as posts; the lintel lies along the face.
    jambs = [pole(rnd, P(U0, -2), P(U0, DOOR + 12), 12, bend=1.0, style='groove', ribs=0.3, hi=0.75),
             pole(rnd, P(U1, -2), P(U1, DOOR + 12), 14, bend=1.0, style='groove', ribs=0.3, hi=0.8)]
    lintel = [op('form', points=face(U0 - 0.06, U1 + 0.06, DOOR + 2, DOOR + 16), sharp=True, lo=0.1, hi=0.6, width=1.5, angle=SLANT),
              op('shadow', points=face(U0, U1, DOOR - 14, DOOR + 2), edge=[P(U0, DOOR + 2), P(U1, DOOR + 2)], reach=14, hi=0.8)]
    #--- The machine in it: the old hasp's eye on the near jamb, a ribbed socket, its strap riveted to the top plank.
    hasp = [op('rivets', path=[P(U1 - 0.3, 232), P(U1 - 0.02, 232)], spacing=9, r=1.5), op('port', at=P(U1, 150), r=7, ribbed=True)]
    wood = []
    for k in range(len(PLANKS)):
        #--- The same plank drawn the same way whichever stage, each from its own seed.
        wood += plank(np.random.default_rng((seed, k)), k, stub=k in TORN[:torn])
    return [card(W, H, seed, 'brown', wood + lintel + jambs + hasp)]


def gate(seed, torn):
    return [card(W, H, seed, 'ocre', wall(seed))] + boarded(seed + 1, torn)


NOTE = "L2, the edge of Cabo Haitiano: a yard wall across his way seen at a slant (Inside's door), its portón boarded"
DRAWINGS = [
    ('BP692GATE', NOTE + '; pried off a plank at a time (kind "boards", Body/Gap in tools/ballpen/gate.py).', lambda: gate(6921, 0), {}),
    ('BP693GATEA', 'L2: the boarded gate with its lowest plank torn off, the stub left at the far jamb.', lambda: gate(6921, 1), {}),
    ('BP694GATEB', 'L2: the boarded gate with two planks torn off.', lambda: gate(6921, 2), {}),
    ('BP695GATEC', 'L2: the boarded gate with three planks off, open at its foot to crawl under (Gap).', lambda: gate(6921, 3), {}),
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
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
