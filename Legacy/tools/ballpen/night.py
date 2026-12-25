"""L4's cave, its night and the way out (PUZZLES_PLAN.md L4-3, L4-4): the leaves the wind piled at the back of the cave, the fire pit
burning, the stack of cardona torches left by the men of '68, the dead vine choking the back gallery, the machete on an older
shelter's forked post, the gallery's vault, the cleft at the cliff's foot and the green vine over it; from BP570.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/night.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from hills import leaf_cluster
from countryside import card, pole, plain
from cave import section, dense
from traps import litter

#--- The lit fire's flame in BP571's pixels, for its Glow; the dead vine's and the green curtain's sizes, which are what hold him.
FLAME_GLOW = (75, 40)
#--- Where the engine's moving flames stand: the foot of the fire in BP571, the head of the torch in BP593.
FIRE_FOOT = (75, 90)
TORCH_HEAD = (15, 24)
#--- The stones that close the back of the cave until the night brings them down: as wide and tall as what holds him.
CHOKE_W, CHOKE_H = 250, 400
VINE_W, VINE_H = 130, 380
#--- The farallón's ledge over the Tacre's arm: as wide as what holds him, plus the rock it breaks back into at each end.
LEDGE_W, LEDGE_H, LEDGE_PAD = 170, 64, 10
CURTAIN_W, CURTAIN_H = 170, 250


def dry_leaf(rnd, c, L, a):
    """One dry leaf, big enough to read as a leaf: pointed, curled a little at the edge, its stalk and midrib in pen."""
    d = np.array([np.cos(a), np.sin(a)])
    n = np.array([-d[1], d[0]])
    curl = rnd.uniform(-0.12, 0.12)
    base, tip = c - d * L * 0.5, c + d * L * 0.5
    pts = [base, c - d * L * 0.15 + n * L * (0.26 + curl), tip, c - d * L * 0.15 - n * L * (0.22 - curl)]
    ops = [op('form', points=[r1(p) for p in pts], along=[r1(base), r1(tip)], lo=0.04, hi=0.5, passes=1, width=0.9)]
    ops.append(op('outline', points=[r1(base - d * L * 0.18), r1(base), r1(c + d * L * 0.3)], width=0.8, weight=0.7))
    return ops


def leaf_pile(seed):
    """The dry leaves the wind piled in the cave's back corner, heaped highest against the rock: the armful for the fire pit. Each leaf
    drawn whole, with its stalk, so the pile reads as leaves and not stones; two cards, brown and ocre, for dead leaves of two ages."""
    rnd = np.random.default_rng(seed)
    W, H = 260, 90
    G = H - 4
    brown = [op('scribble', region=[[20, G - 8], [W - 8, G - 30], [W - 4, G], [10, G]], density=0.5)]
    ocre = []
    for k in range(70):
        x = rnd.uniform(16, W - 14)
        #--- Banked up against the east, where the wind left them.
        top = min(G - 8, G - 66 * ((x - 10) / (W - 20)) ** 1.6 - 8 * np.sin(x / 19.0) - 6)
        y = rnd.uniform(top, G - 6)
        (ocre if k % 3 else brown).extend(dry_leaf(rnd, np.array([x, y]), rnd.uniform(16, 26), rnd.uniform(-np.pi, np.pi)))
    return [card(W, H, seed, 'brown', brown), card(W, H, seed + 1, 'ocre', ocre)]


def armful(seed):
    """An armful of those leaves in his hand, a loose bundle against his chest, stalks hanging out of it."""
    rnd = np.random.default_rng(seed)
    W, H = 60, 46
    brown, ocre = [], []
    for k in range(16):
        c = np.array([30 + rnd.normal(0, 10), 24 + rnd.normal(0, 7)])
        (ocre if k % 3 else brown).extend(dry_leaf(rnd, np.clip(c, [12, 12], [W - 12, H - 10]), rnd.uniform(14, 20), rnd.uniform(-np.pi, np.pi)))
    return [card(W, H, seed, 'brown', brown), card(W, H, seed + 1, 'ocre', ocre)]


def tongue(rnd, x, base, top, w):
    """One tongue of flame: wide at its foot, licking up to a point that leans with the draught."""
    lean = rnd.uniform(-10, 10)
    pts = [[x - w, base], [x - w * 0.8, base - (base - top) * 0.4], [x - w * 0.3 + lean * 0.5, base - (base - top) * 0.75], [x + lean, top],
           [x + w * 0.35 + lean * 0.5, base - (base - top) * 0.7], [x + w * 0.85, base - (base - top) * 0.35], [x + w, base]]
    return op('form', points=[r1(p) for p in pts], along=[r1([x, base]), r1([x + lean, top])], lo=0.02, hi=0.3, passes=1, width=1.0)


def fire_lit(seed):
    """The fire pit of three stones burning: the leaves caught, sticks laid in, a low bed of flame between the stones in pen. The
    tall flames over it are the engine's, moving (Flame on the still, at FIRE_FOOT). Three cards: the stones and sticks on gris,
    the bed of flame on ocre, its hearts on rojo."""
    rnd = np.random.default_rng(seed)
    W, H = 150, 110
    G = H - 4
    stones = [op('scribble', region=[[30, G - 14], [120, G - 14], [130, G], [20, G]], density=0.5)]
    for a, b in (([40, G - 6], [104, G - 26]), ([46, G - 24], [110, G - 8]), ([60, G - 4], [92, G - 30])):
        stones.append(op('tube', spine=[a, b], width=6, ribs=0, hi=1.0, cap2='fray'))
    for x, y, r in ((24, G - 14, 16), (126, G - 16, 17), (76, G - 8, 12)):
        stones.append(op('form', points=[r1([x + r * np.cos(t) * rnd.uniform(0.9, 1.1), y + r * 0.8 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 10)[:-1]], lo=0.08, hi=0.75))
    flames = [tongue(rnd, x, G - 10, G - 10 - rnd.uniform(16, 30), rnd.uniform(9, 13)) for x in (46, 58, 70, 82, 94, 104)]
    hearts = [tongue(rnd, x, G - 12, G - 12 - rnd.uniform(8, 16), rnd.uniform(5, 7)) for x in (54, 66, 78, 90, 100)]
    return [card(W, H, seed, 'gris', stones), card(W, H, seed + 1, 'ocre', flames), card(W, H, seed + 2, 'rojo', hearts)]


def torch_head(rnd, x, y, a, w):
    """A torch's head at x, y on an arm leaning at a: thicker than the arm, bound with cord, blackened from being lit before."""
    d = np.array([np.sin(a), -np.cos(a)])
    ops = [op('tube', spine=[r1([x, y]), r1([x + d[0] * 12, y + d[1] * 12]), r1([x + d[0] * 22, y + d[1] * 22])], width=[w + 3, w + 4], style='groove', ribs=0.3,
              hi=0.3, bands=[0.12], cap2='fray')]
    tip = np.array([x, y]) + d * 22
    side = np.array([w / 2 + 2, 0])
    ops.append(op('form', points=[r1(tip - d * 12 - side), r1(tip - side * 0.7), r1(tip + side * 0.7), r1(tip - d * 12 + side)], lo=0.75, hi=1.0, passes=4, spacing=2.2))
    return ops


def torches(seed):
    """The camp's stack of cardona torches, left by the men of '68: dry hollow arms of cardón leaning together against the rock,
    ribbed, each head bound with cord and blackened from being lit before, so they read as torches."""
    rnd = np.random.default_rng(seed)
    W, H = 120, 150
    G = H - 4
    ops = [op('scribble', region=[[16, G - 6], [W - 10, G - 6], [W - 4, G], [10, G]], density=0.6)]
    for k in range(6):
        x = 22 + k * 14 + rnd.uniform(-4, 4)
        top = np.array([x + 16 + rnd.uniform(-6, 6) - k * 2, rnd.uniform(34, 56)])
        ops.append(op('tube', spine=[r1([x, G]), r1([(x + top[0]) / 2 + rnd.uniform(-2, 2), (G + top[1]) / 2]), r1(top)], width=[11, 9], style='groove', ribs=0.18,
                      hi=0.6, cap='fray'))
        ops += torch_head(rnd, top[0], top[1], np.arctan2(top[0] - x, G - top[1]), 9)
    return [card(W, H, seed, 'ocre', ops)]


def torch_lit(seed, lit=True):
    """A cardona torch in his hand: a short dry arm of cardón, ribbed, its head bound with cord and charred; the flame on it is the
    engine's, moving (Flame in Items.json, at TORCH_HEAD). Held at 0.7 of its height, so his fist closes low on the arm, and leant
    ahead of him by its Tilt. The arm on brown, a coal at its head on rojo."""
    rnd = np.random.default_rng(seed)
    W, H = 30, 74
    arm = [op('tube', spine=[[15, H - 2], [15, 50], [15, 32]], width=[9, 10], style='groove', ribs=0.24, hi=0.55, cap='fray', contour=1.8)]
    arm += torch_head(rnd, 15, 32, 0.0, 10)
    coal = [op('form', points=[[10, 14], [12, 8], [15, 5], [18, 8], [20, 14], [15, 17]], lo=0.0, hi=0.2, passes=1, width=0.9)]
    #--- The dry cardón is pale, so the arm shows in the cave's dark (Fabio, 2026-11-11: "I cannot see the cardón stick").
    return [card(W, H, seed, 'ocre', arm)] + ([card(W, H, seed + 1, 'rojo', coal)] if lit else [])


def boulder(rnd, cx, cy, rx, ry):
    """One fallen block of the conglomerate: lumpy, a flat or two on it, cobbles showing in its face."""
    n = int(rnd.integers(7, 11))
    turn = rnd.uniform(0, 6.3)
    pts = [r1([cx + rx * rnd.uniform(0.8, 1.12) * np.cos(a + turn), cy + ry * rnd.uniform(0.8, 1.12) * np.sin(a + turn)]) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    ops = [op('form', points=pts, sharp=bool(rnd.random() < 0.5), lo=0.22, hi=0.95, width=1.9)]
    for _ in range(int(rx * ry / 420)):
        a, f = rnd.uniform(0, 6.3), rnd.uniform(0, 0.6)
        ops.append(op('pebble', at=r1([cx + rx * f * np.cos(a), cy + ry * f * np.sin(a)]), r=round(float(rnd.uniform(3, 7)), 1), flat=0.7))
    return ops


def choke(seed):
    """The back of the cave closed by a fall of blocks from the vault, floor to roof, wedged; dead roots down over it. It stands until
    the night's roar of stones brings it down (river.risen). Its picture is what holds him."""
    rnd = np.random.default_rng(seed)
    W, H = CHOKE_W, CHOKE_H
    edge_w = [r1([18 + 26 * np.sin(y / 61.0) + 60 * (1 - y / H) ** 1.5, y]) for y in np.linspace(0, H - 2, 12)]
    edge_e = [r1([W - 8 - 14 * np.sin(y / 47.0 + 1) - 22 * (1 - y / H), y]) for y in np.linspace(H - 2, 0, 12)]
    whole = edge_w + edge_e
    ops = [op('form', points=whole, sharp=True, lo=0.7, hi=1.0, passes=4, spacing=2.2, width=2.0), op('scribble', region=whole, density=0.8)]
    #--- Blocks from the top down, so each lies on the ones under it.
    y = 46.0
    while y < H - 20:
        ry = rnd.uniform(34, 52)
        lo, hi = 30 + 60 * (1 - y / H) ** 1.5, W - 24
        x = lo + rnd.uniform(20, 50)
        while x < hi - 20:
            rx = rnd.uniform(38, 66)
            ops += boulder(rnd, min(x, hi - rx * 0.7), y + rnd.uniform(-8, 8), rx, ry)
            x += rx * rnd.uniform(1.25, 1.6)
        y += ry * rnd.uniform(1.15, 1.4)
    for x in (70, 128, 190):
        ops.append(op('root', start=r1([x + rnd.uniform(-10, 10), 2]), angle=float(rnd.uniform(80, 100)), length=float(rnd.uniform(90, 200)), width=1.6, depth=2))
    ops.append(op('scribble', region=[[10, H - 16], [W - 4, H - 18], [W - 2, H], [6, H]], density=0.7))
    return [card(W, H, seed, 'gris', ops)]


def rubble(seed):
    """What the night left of the choke: its blocks down in a low heap he walks through, dust and small stones spilt west of it."""
    rnd = np.random.default_rng(seed)
    W, H = 360, 96
    G = H - 4
    ops = [op('scribble', region=[[20, G - 8], [W - 14, G - 10], [W - 4, G], [8, G]], density=0.6)]
    for cx, ry in ((250, 34), (300, 26), (196, 28), (138, 20), (90, 14)):
        ops += boulder(rnd, cx, G - ry * 0.8, ry * rnd.uniform(1.2, 1.6), ry)
    for _ in range(26):
        x = rnd.uniform(14, W - 20)
        ops.append(op('pebble', at=r1([x, G - rnd.uniform(3, 10)]), r=round(float(rnd.uniform(3, 7)), 1), flat=0.7))
    return [card(W, H, seed, 'gris', ops)]


def dead_vine(seed):
    """A dead vine choking the back gallery's mouth: dry lianas let down from the roots through the vault, grey and twisted, tangled
    into a mat thick enough that a kick or the farol does nothing to it. Fire takes it."""
    rnd = np.random.default_rng(seed)
    W, H = VINE_W, VINE_H
    ops = []
    for k, x in enumerate(np.linspace(8, W - 8, 16) + rnd.uniform(-5, 5, 16)):
        pts = [r1([x + rnd.uniform(-6, 6), 0])]
        for t in np.linspace(0.15, 1, 6):
            pts.append(r1([np.clip(x + rnd.uniform(-22, 22) * t + 8 * np.sin(t * 7 + k), 4, W - 4), H * t + (rnd.uniform(-30, 0) if t == 1 and k % 3 == 0 else 0)]))
        ops.append(op('tube', spine=pts, width=[float(rnd.uniform(4, 7)), float(rnd.uniform(3, 5))], style='groove', ribs=0.5, hi=0.55, contour=1.7, cap2='fray'))
    #--- Turned round each other where they hang, and dead tendrils curling off them.
    for _ in range(26):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(20, H - 30)
        ops.append(op('root', start=r1([x, y]), angle=float(rnd.uniform(20, 160)), length=float(rnd.uniform(16, 40)), width=1.0, depth=1))
    ops.append(op('scribble', region=[[6, H - 24], [W - 6, H - 30], [W - 2, H], [2, H]], density=0.5))
    #--- On ocre, dry as straw, so it shows across the gallery's dark (Fabio, 2026-11-11: "I cannot see the roots").
    return [card(W, H, seed, 'ocre', ops)]


def machete(seed):
    """The machete of the Guerra Grande, rusted, in its leather vaina, the hilt bound with cord: leaning against the forked post's foot,
    its point in the dust."""
    W, H = 46, 104
    ops = [op('form', points=[[8, 100], [6, 92], [26, 30], [34, 28], [40, 34], [20, 100]], lo=0.08, hi=0.5, angle=70, width=2.0)]
    ops.append(op('outline', points=[[14, 92], [24, 60], [33, 34]], width=0.9, weight=0.7))
    ops.append(op('tube', spine=[[33, 30], [42, 6]], width=8, style='groove', ribs=0.6, hi=0.8))
    ops.append(op('outline', points=[[32, 22], [40, 25]], width=1.2))
    ops.append(op('outline', points=[[35, 15], [43, 18]], width=1.2))
    #--- On ocre, pale, so it shows in the gallery's dark (Fabio, 2026-11-11: "I cannot see the machete").
    return [card(W, H, seed, 'ocre', ops)]


def forked_post(seed):
    """A forked post of an older shelter, before the one in the camp, still standing in the gallery, its pole long gone."""
    rnd = np.random.default_rng(seed)
    W, H = 80, 190
    G = H - 4
    ops = [op('scribble', region=[[22, G - 8], [58, G - 8], [62, G], [18, G]], density=0.6)]
    ops.append(pole(rnd, [40, G], [42, 40], 10, ribs=0.5, style='groove', hi=0.7))
    ops.append(pole(rnd, [42, 44], [22, 10], 6, ribs=0.5, style='groove', hi=0.7, cap2='fray'))
    ops.append(pole(rnd, [42, 44], [64, 14], 6, ribs=0.5, style='groove', hi=0.7, cap2='fray'))
    return [card(W, H, seed, 'brown', ops)]


def cleft(seed):
    """The cleft at the farallón's foot, a slit of dark running back into the rock, its jambs of conglomerate, cobbles in them; a
    cold breath of the river out of it."""
    rnd = np.random.default_rng(seed)
    W, H = 180, 280
    #--- A mouth he could walk into, as tall as he is before it narrows up into a crack, wandering as a joint in the rock does.
    ts = np.linspace(0, 1, 13)
    mid = lambda t: W / 2 + 12 * np.sin(t * 4.0 + 0.5)
    half = lambda t: 4 + 46 * (1 - t ** 2.2) * (1 - t) ** 0.35 + 3 * np.sin(t * 13)
    slit = [r1([mid(t) - half(t), H - 2 - (H - 10) * t]) for t in ts] + [r1([mid(t) + half(t), H - 2 - (H - 10) * t]) for t in ts[::-1]]
    ops = [op('shadow', points=slit, edge=slit[:13], reach=18, hi=0.6)]
    for _ in range(12):
        x, y = rnd.uniform(30, W - 30), rnd.uniform(H * 0.3, H - 20)
        ops.append(op('pebble', at=r1([x, y]), r=round(float(rnd.uniform(3, 8)), 1), flat=round(float(rnd.uniform(0.55, 0.85)), 2)))
    ops.append(op('form', points=slit, lo=0.75, hi=1.0, passes=4, spacing=2.2))
    ops.append(op('scribble', region=slit, density=1.0))
    #--- Cracks running off it into the face.
    for k in range(5):
        p = slit[int(rnd.integers(1, len(slit) - 1))]
        ops.append(op('outline', points=[p, r1([p[0] + rnd.uniform(-40, 40), p[1] + rnd.uniform(-30, 10)])], width=1.0, weight=0.8))
    return [card(W, H, seed, 'gris', ops)]


def green_vine(seed):
    """A green vine let down over the cleft, living and tough: lianas twisted together, leaves on them; the farol does not move it, a
    machete cuts it. The stems on brown, the leaves on moss."""
    rnd = np.random.default_rng(seed)
    W, H = CURTAIN_W, CURTAIN_H
    stems, leaves = [], []
    #--- Hanging thinner in the middle and stopping short there, so the dark of the cleft shows between them.
    for k, x in enumerate(np.linspace(12, W - 12, 9) + rnd.uniform(-5, 5, 9)):
        y0 = rnd.uniform(4, 34)
        inner = abs(x - W / 2) < W * 0.28
        y1 = rnd.uniform(H * 0.45, H * 0.75) if inner else H - 4 if rnd.random() < 0.6 else rnd.uniform(H * 0.6, H * 0.9)
        pts = [r1([x, y0])] + [r1([np.clip(x + rnd.uniform(-16, 16) * t + 6 * np.sin(t * 6 + k), 6, W - 6), y0 + (y1 - y0) * t]) for t in np.linspace(0.2, 1, 5)]
        leaves += leaf_cluster(rnd, np.array(pts[0], float) + rnd.normal(0, 3, 2), 4, 14, lo=0.02, hi=0.3)
        stems.append(op('tube', spine=pts, width=[float(rnd.uniform(5, 8)), float(rnd.uniform(3, 5))], style='groove', ribs=0.5, hi=0.6, contour=1.1))
        for p in pts[1::2]:
            leaves += leaf_cluster(rnd, np.array(p, float) + rnd.normal(0, 4, 2), 3, 13, lo=0.02, hi=0.3)
    return [card(W, H, seed, 'brown', stems), card(W, H, seed + 1, 'moss', leaves)]


def ledge(seed):
    """A ledge of the farallón jutting over the Tacre's arm: its top worn level, grass and a bromelia on it, its underside ragged
    and in shade, breaking back into the face at both ends; the page lies on it."""
    rnd = np.random.default_rng(seed)
    W, H = LEDGE_W, LEDGE_H
    under = [r1([x, 10 + (H - 14) * np.sin(np.pi * x / W) ** 0.7 + rnd.uniform(-5, 5)]) for x in np.linspace(W - 2, 2, 9)]
    rock = [[0, 6], [10, 2], [W * 0.5, 0], [W - 10, 2], [W, 6]] + under
    ops = [op('form', points=rock, lo=0.1, hi=0.7)]
    ops.append(op('shadow', points=rock[5:] + [[2, 10]], edge=rock[5:], reach=16, hi=0.8))
    for _ in range(8):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(16, H * 0.6)
        ops.append(op('pebble', at=r1([x, y]), r=round(float(rnd.uniform(3, 7)), 1), flat=0.7))
    ops.append(op('grass', line=[[16, 4], [W - 16, 4]], spacing=[8, 16], height=[8, 20], lean=0.3))
    ops += leaf_cluster(rnd, np.array([W - 30, 2.0]), 5, 15)
    return [card(W, H, seed, 'gris', ops)]


DRAWINGS = [
    ('BP570LEAFPILE', 'L4: dry leaves the wind piled in the cave\'s back corner; E takes an armful for the fire pit.', lambda: leaf_pile(5601)),
    ('BP592ARMFUL', 'L4: an armful of dry leaves in his hand (Hands: leaves), for the fire pit.', lambda: armful(5921)),
    ('BP593TORCHLIT', 'L4: a cardona torch in his hand (Hands: fire), its flame the engine\'s; his fist at 0.7 of its height.', lambda: torch_lit(5931)),
    ('BP599TORCHHELD', 'L4: a cardona torch unlit in his hand (Hands: torch), taken from the stack with E; carried to the fire it lights.', lambda: torch_lit(5991, lit=False)),
    ('BP597CHOKE', 'L4: a fall of blocks closing the back of the cave floor to roof, until the night brings it down (river.risen).', lambda: choke(5971)),
    ('BP598RUBBLE', 'L4: the choke fallen, a low heap of blocks and dust in the morning; passable.', lambda: rubble(5981)),
    ('BP571FIREPITLIT', 'L4: the fire pit burning once the leaves catch (fire.lit); its flame is the Glow at FLAME_GLOW.', lambda: fire_lit(5611)),
    ('BP572TORCHES', 'L4: the stack of cardona torches left by the men of \'68, heads bound and blackened; a torch renews at its foot.',
     lambda: torches(5621)),
    ('BP573DEADVINE', 'L4: a dead dry vine choking the back gallery; solid until fire burns it (vine.burned).', lambda: dead_vine(5631)),
    ('BP574MACHETE', 'L4: the machete of the Ten Years\' War in its leather sheath; the pickup at the forked post.', lambda: machete(5641)),
    ('BP575FORKEDPOST', 'L4: a forked post of an older shelter in the back gallery; the machete leans at its foot.', lambda: forked_post(5651)),
    ('BP576GALLERY', 'L4: the back gallery in section past the camp\'s vault, low and dark; its east end closes.', lambda: section(5661, 900, end=True, bays=[(330, 3, 50.0, 0.62, -0.3, 1.1, True, False, False)], legs=1)),
    ('BP577CLEFT', 'L4: the cleft at the farallón\'s foot, a slit of dark into the rock; E through it to the vera once the curtain is cut.', lambda: cleft(5671)),
    ('BP580LEDGE', 'L4: a ledge of the farallón over the Tacre\'s arm, out of reach from the dry bed; the risen water reaches it at dawn.', lambda: ledge(5801)),
    ('BP578GREENVINE', 'L4: a green vine over the cleft; a machete cuts it (curtain.cut).', lambda: green_vine(5681)),
]


def build(only=()):
    entries = []
    for name, note, make in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {})))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
