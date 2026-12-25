"""L4's deeper galleries (Fabio, 2026-11-12: "a couple of beats... leave the mechanisms established for multiple usages"): the
boarded way of the Guerra Grande's people pried open a plank at a time, the rock it is set in, and the old ladder of poles pushed
over onto the high ground; from BP680. The chute is ground (tools/levels/l4.py) and its vault is in cave.py (BP686-BP690).

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/deeper.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from countryside import card, pole, lash, plain
from cave import dense, cobbles, beds

#--- The ladder: as long as reaches past the high ground's lip leaning, two rails apart, its rungs this far apart.
LADDER_W, LADDER_H, RUNG = 70, 600, 54
#--- The boards across the way: their size, each plank's rows top to bottom, and the order they come off (the lowest first, so the
#--- gap they leave is at the foot, to crawl under).
BOARDS_W, BOARDS_H = 160, 262
PLANKS = [(22, 58), (62, 98), (102, 138), (142, 178), (182, 218), (222, 258)]
TORN = (5, 4, 3)
#--- The rock the boards are set under: wider than they are, down from out of the view to their top.
LINTEL_W, LINTEL_H = 300, 780


def ladder(seed):
    """An escalera de mano of the campesinos: two rough poles, crooked as they were cut, rungs of thinner poles lashed on with
    bejuco at each rail, one rung gone and one cracked. Drawn upright; it stands leaning and is pushed over."""
    rnd = np.random.default_rng(seed)
    W, H = LADDER_W, LADDER_H
    rails = [pole(rnd, [12, H - 1], [15, 3], 10, bend=3.0, style='groove', ribs=0.3, hi=0.75),
             pole(rnd, [58, H - 1], [55, 3], 10, bend=3.0, style='groove', ribs=0.3, hi=0.75)]
    rungs, y = [], H - 40
    k = 0
    while y > 30:
        if k != 7:
            a, b = [6, y + rnd.uniform(-2, 2)], [64, y + rnd.uniform(-2, 2)]
            rungs.append(pole(rnd, a, b, 6, bend=1.5, style='groove', ribs=0.3, hi=0.7))
            rungs += [lash(13, a[1]), lash(57, b[1])]
            if k == 3:
                #--- Cracked across, still holding.
                rungs.append(op('outline', points=[[30, a[1] - 3], [34, a[1] + 1], [37, a[1] - 2], [40, a[1] + 3]], width=1.2, weight=1.0))
        else:
            #--- A rung gone: the stubs of its lashing on each rail.
            rungs += [lash(13, y), lash(57, y)]
        y -= RUNG * rnd.uniform(0.92, 1.08)
        k += 1
    rungs.append(op('scribble', region=dense([[2, H - 8], [W - 2, H - 8], [W - 2, H - 1], [2, H - 1]]), density=0.5))
    return [card(W, H, seed, 'brown', rails + rungs)]


def plank(rnd, k, stub=False):
    """One plank across the posts: its ends broken unevenly past them, the grain along it, a nail at each post. A stub is what a
    torn one left at the west post: a short splintered end, still nailed."""
    y0, y1 = PLANKS[k]
    if stub:
        x1 = rnd.uniform(34, 48)
        pts = [[6, y0 + 1], [x1 - 6, y0], [x1, y0 + 6], [x1 - 8, y0 + 14], [x1 + 2, y0 + 22], [x1 - 4, y1], [6, y1 - 1]]
        return [op('form', points=[r1(p) for p in pts], sharp=True, lo=0.08, hi=0.5, width=1.3),
                op('dot', at=[16, round((y0 + y1) / 2)], r=1.8)]
    a, b = rnd.uniform(2, 8), BOARDS_W - rnd.uniform(2, 8)
    pts = [[a, y0 + rnd.uniform(0, 2)], [b, y0 + rnd.uniform(0, 2)], [b + rnd.uniform(-3, 2), (y0 + y1) / 2], [b - rnd.uniform(0, 3), y1],
           [a + rnd.uniform(0, 3), y1], [a - rnd.uniform(-2, 2), (y0 + y1) / 2]]
    ops = [op('form', points=[r1(p) for p in pts], sharp=True, lo=0.05, hi=0.45, width=1.4)]
    for _ in range(3):
        g = rnd.uniform(y0 + 6, y1 - 6)
        x = rnd.uniform(a + 10, b - 70)
        ops.append(op('outline', points=[r1([x, g]), r1([x + 30, g + rnd.uniform(-1.5, 1.5)]), r1([x + rnd.uniform(50, 80), g + rnd.uniform(-1, 1)])], width=0.8, weight=0.6))
    #--- A knot, and the gap under it dark.
    kx = rnd.uniform(a + 30, b - 30)
    ops.append(op('form', points=[r1([kx + 5 * np.cos(t), (y0 + y1) / 2 + 3 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 7)[:-1]], lo=0.3, hi=0.8, width=0.9))
    ops += [op('dot', at=[16, round((y0 + y1) / 2)], r=1.8), op('dot', at=[BOARDS_W - 16, round((y0 + y1) / 2)], r=1.8)]
    return ops


def boards(seed, torn):
    """The boarded way: two horcones in the floor, a beam across their heads, weathered planks nailed between them, gaps dark.
    torn: how many have come off, the lowest first, each leaving its stub at the west post."""
    rnd = np.random.default_rng(seed)
    W, H = BOARDS_W, BOARDS_H
    posts = [pole(rnd, [16, H + 2], [17, 4], 18, bend=2.0, style='groove', ribs=0.3, hi=0.8),
             pole(rnd, [W - 16, H + 2], [W - 18, 4], 18, bend=2.0, style='groove', ribs=0.3, hi=0.8),
             pole(rnd, [2, 12], [W - 2, 10], 12, bend=1.5, style='groove', ribs=0.3, hi=0.75)]
    #--- The dark between the planks, and behind where they are gone: the passage beyond.
    behind = [op('form', points=[[22, 16], [W - 22, 16], [W - 22, H - 1], [22, H - 1]], sharp=True, lo=0.7, hi=1.0, passes=4, spacing=2.2, width=1.0, rim=0.1),
              op('scribble', region=dense([[24, 18], [W - 24, 18], [W - 24, H - 2], [24, H - 2]]), density=0.8)]
    gone = TORN[:torn]
    wood = []
    for k in range(len(PLANKS)):
        #--- The same plank drawn the same way whichever stage, each from its own seed.
        r = np.random.default_rng((seed, k))
        wood += plank(r, k, stub=k in gone)
    return [card(W, H, seed, 'gris', behind + wood), card(W, H, seed + 1, 'brown', posts)]


def lintel(seed):
    """The rock the boarded way is set under: the vault come down in a ragged mass, its underside the way's head, cobbles in it, in
    heavy pen as the rock over every section."""
    rnd = np.random.default_rng(seed)
    W, H = LINTEL_W, LINTEL_H
    west = [r1([10 + 26 * np.sin(y / 70.0) ** 2 + rnd.uniform(0, 8), y]) for y in np.linspace(0, H - 40, 12)]
    east = [r1([W - 10 - 22 * np.sin(y / 63.0 + 1) ** 2 - rnd.uniform(0, 8), y]) for y in np.linspace(H - 40, 0, 12)]
    under = [r1([x, H - 1 - rnd.uniform(0, 5)]) for x in np.linspace(40, W - 40, 9)]
    poly = [[west[0][0], 0]] + west[1:] + [[34, H - 6]] + under + [[W - 34, H - 6]] + east[:-1] + [[east[-1][0], 0]]
    #--- Pale as the cave's floor rock, so it stands in front of the dark vault as rock come down, not as more of the dark.
    ops = [op('form', points=poly, sharp=True, fine=True, lo=0.1, hi=0.62, width=2.4, rim=0.4)]
    ops += beds(rnd, poly, 0, W, 30, H - 40, gap=(40, 80), weight=0.7)
    ops += cobbles(rnd, poly, 0, W, 20, H - 30, 34, r=(4, 10))
    #--- The dark under its head, where the way goes in.
    ops.append(op('shadow', points=[[30, H - 60], [W - 30, H - 60], [W - 30, H - 2], [30, H - 2]], edge=[[30, H - 2], [W - 30, H - 2]], reach=40, hi=0.8))
    #--- Its underside lit a little by what is beyond, its knobs and a root through it.
    for x in np.linspace(60, W - 60, 4):
        ops.append(op('form', points=[r1([x - 9, H - 8]), r1([x + 9, H - 8]), r1([x + 3, H - 1])], lo=0.5, hi=1.0))
    ops.append(op('root', start=[W * 0.62, H - 30], angle=96.0, length=60.0, width=1.3, depth=2))
    return [card(W, H, seed, 'gris', ops)]


DRAWINGS = [
    ('BP680LADDER', 'L4, the deeper galleries: an escalera de mano of rough poles, rungs lashed with bejuco, one gone; it stands leaning west and is pushed over onto the high ground (Lean/LeansTo).',
     lambda: ladder(6801), {}),
    ('BP681BOARDS', 'L4, the deeper galleries: the way boarded by the Guerra Grande\'s people, horcones, a beam and six planks nailed across; pried off a plank at a time (kind "boards").',
     lambda: boards(6811, 0), {}),
    ('BP682BOARDSA', 'L4: the boarded way with its lowest plank torn off, the stub left at the west post.', lambda: boards(6811, 1), {}),
    ('BP683BOARDSB', 'L4: the boarded way with two planks torn off.', lambda: boards(6811, 2), {}),
    ('BP684BOARDSC', 'L4: the boarded way with three planks off, open at its foot to crawl under (Gap).', lambda: boards(6811, 3), {}),
    ('BP685LINTEL', 'L4: the rock the boarded way is set under, from out of the view down to the boards\' top; solid, so the way is only through them.',
     lambda: lintel(6851), {}),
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
