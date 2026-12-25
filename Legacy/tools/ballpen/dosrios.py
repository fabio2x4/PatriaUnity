"""L11, Dos Ríos, 13 to 18 May 1895 (CHAPTERS_PLAN.md "L11, Dos Ríos"; DIARIO.md): what was not drawn already. The great ceiba of
Bellito's old camp at the Boca de Dos Ríos with a hollow up its trunk, the dead limb rolled to its foot; the balseros' raft of trunks
they cannot float; their squared timber stacked on the bank; the pilón at Rosalío Pacheco's house; the low table Martí writes at; the
two rivers meeting far below the crest, the clear Contramaestre into the turbid Cauto.
Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/dosrios.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import upsert, write, r1
from buildings import op, box
from countryside import card, plain, foot
import woods

#--- The ceiba: its picture, the trunk's foot in it, and the hollow up the trunk: its floor's height over the foot, its half width.
CEIBA = (760, 880)
CEIBA_FOOT = 380
HOLLOW_UP = 370
HOLLOW_HALF = 40
#--- The dead limb he rolls to the ceiba's foot: the step up to the hollow.
TOCON = (190, 112)
#--- The balseros' raft: the size of L1's log (BP023LOG), so it floats as that one does.
BALSA = (380, 92)
MADERA = (440, 150)
PILON = (96, 150)
MESITA = (180, 100)
#--- The two rivers meeting, far below the crest: the picture, and its foot (the row the potrero's edge runs along).
CONFLUENCE = (1700, 340)


def r1s(pts):
    return [r1(p) for p in pts]


def ceiba(seed):
    """The great ceiba of Bellito's old camp, "arboleda oscura, y una gran ceiba": plank buttresses flaring out at its foot, the grey
    trunk swelling and thorned, its limbs out nearly level at the top under a thin May crown; up the trunk a hollow with a worn lip of
    wood he can stand on. A collar of the machine round the trunk under the hollow, a socket in the fork. Bark on gris, the crown on
    leaf, the hollow's inside on umber."""
    rnd = np.random.default_rng(seed)
    W, H = CEIBA
    fx = CEIBA_FOOT
    fork_y = 300
    wood = []
    #--- The buttresses, back ones first: flat flaring walls running out from the trunk to the ground, each shaded on its own.
    for side, reach, top, tone in ((-1, 210, 520, (0.25, 0.8)), (1, 230, 540, (0.15, 0.7)), (-1, 140, 600, (0.1, 0.6)), (1, 120, 620, (0.08, 0.55))):
        x0 = fx + side * 30
        x1 = fx + side * reach
        pts = [[x0, top], [x0 + side * 20, top + 60], [x1 - side * 40, H - 40], [x1, H - 6], [x0 - side * 6, H - 4]]
        wood.append(op('form', points=r1s(pts), lo=tone[0], hi=tone[1], passes=3, width=1.5, along=r1s([[x0, top], [x1, H - 6]])))
        wood.append(op('outline', points=r1s([[x0 + side * 4, top + 30], [x0 + side * 60, H - 120], [x1 - side * 30, H - 20]]), closed=False, width=1.0, weight=0.6))
    #--- The trunk: a swelling grey pipe, wider at the foot; a collar under the hollow.
    wood += woods.trunk(rnd, fx, H - 10, fork_y, 118, 84, 0.0, bands=(0.5,), ribs=0.0, hi=0.85)
    #--- Fissures up the trunk and the ceiba's thorns, short cones on the young bark.
    for k in range(11):
        x = fx + rnd.uniform(-44, 44)
        y0 = rnd.uniform(fork_y + 30, H - 120)
        wood.append(op('outline', points=r1s([[x, y0], [x + rnd.uniform(-4, 4), y0 + rnd.uniform(40, 110)]]), closed=False, width=0.9, weight=0.55))
    for k in range(26):
        x = fx + rnd.uniform(-50, 50)
        y = rnd.uniform(fork_y + 20, H - 200)
        s = 1 if x > fx else -1
        wood.append(op('form', points=r1s([[x, y - 3], [x + s * 7, y], [x, y + 3]]), lo=0.3, hi=0.9, passes=1, width=0.6, sharp=True))
    #--- The limbs out from the fork, nearly level, crooked, the near ones grooved conduits; a socket in the fork.
    for ex, ey, w in ((-330, 150, 30), (-220, 70, 24), (-60, 30, 22), (140, 40, 24), (300, 110, 28), (350, 220, 20)):
        mid = [fx + ex * 0.55 + rnd.uniform(-20, 20), (fork_y + ey) / 2 - rnd.uniform(10, 40)]
        wood.append(op('tube', spine=r1s([[fx, fork_y + 20], mid, [fx + ex, ey]]), width=[w, 6], style='groove', ribs=0.4, hi=0.8, cap2='fray'))
    wood.append(op('port', at=r1([fx + 4, fork_y + 30]), r=12, ribbed=True))
    #--- The hollow's dark mouth up the trunk, its lip of worn wood lit on top (stood on), the shadow it casts under it.
    hy = H - HOLLOW_UP
    mouth = woods.ring(rnd, fx, hy - 52, HOLLOW_HALF - 4, 54, 15, (0.9, 1.08))
    wood.append(op('shadow', points=r1s([[fx - 46, hy], [fx + 46, hy], [fx + 44, hy + 26], [fx - 44, hy + 26]]), edge=r1s([[fx - 46, hy + 2], [fx + 46, hy + 2]]), reach=20, hi=0.8))
    wood += foot(W, H)
    hollow = [op('form', points=mouth, lo=0.75, hi=1.0, passes=3, width=1.8),
              op('scribble', region=r1s([[fx - 26, hy - 90], [fx + 20, hy - 96], [fx + 28, hy - 30], [fx - 24, hy - 24]]), density=1.2),
              op('form', points=r1s([[fx - HOLLOW_HALF - 6, hy - 6], [fx, hy - 14], [fx + HOLLOW_HALF + 6, hy - 6], [fx + HOLLOW_HALF + 2, hy + 6],
                                     [fx - HOLLOW_HALF - 2, hy + 6]]), lo=0.02, hi=0.45, passes=2, width=1.4, angle=10)]
    for k in range(5):
        a = fx - HOLLOW_HALF + 8 + k * 16
        hollow.append(op('outline', points=r1s([[a, hy - 8], [a + 6, hy - 4]]), closed=False, width=0.8, weight=0.6))
    #--- The thin May crown: a few lumps over the limbs' ends, sky through it.
    lumps = woods.lumps_in(rnd, fx, 6, 250, W - 60, woods.PROFILES['wide'], 62, 0.0, 0.7)
    leaves = woods.crown(rnd, lumps, 0.08, 0.7, 3, 12, 4)
    return [card(W, H, seed, 'gris', wood), card(W, H, seed + 1, 'umber', hollow), card(W, H, seed + 2, 'leaf', leaves)]


def log_body(rnd, x0, x1, cy, r0, r1_, n=18):
    """A trunk lying along x: its top and bottom edges, a little uneven."""
    xs = np.linspace(x0, x1, n)
    rad = [r0 + (r1_ - r0) * (x - x0) / (x1 - x0) for x in xs]
    top = [[x, cy - r + rnd.normal(0, 0.8)] for x, r in zip(xs, rad)]
    bot = [[x, cy + r + rnd.normal(0, 0.6)] for x, r in zip(xs, rad)]
    return xs, rad, top, bot


def bark_marks(rnd, ops, xs, rad, cy, n_checks=30):
    """Fissures along the bark, closer where the round turns away and heavier in the shade under it; checks across the plates."""
    for v in (-0.85, -0.6, -0.3, 0.0, 0.3, 0.55, 0.78, 0.92):
        pts = [r1([x + rnd.normal(0, 1.0), cy + v * r + rnd.normal(0, 0.8)]) for x, r in zip(xs[1:-1], rad[1:-1])]
        ops.append(op('outline', points=pts, closed=False, width=round(0.8 + 0.5 * (v + 1) / 2, 2), weight=round(0.45 + 0.4 * (v + 1) / 2, 2)))
    for _ in range(n_checks):
        k = int(rnd.integers(1, len(xs) - 1))
        x, r = xs[k] + rnd.uniform(-6, 6), rad[k]
        v = rnd.uniform(-0.8, 0.8)
        y = cy + v * r
        ops.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(-2, 2), y + rnd.uniform(3, 8) * (1 - abs(v))]]), closed=False, width=0.8, weight=0.5))


def end_face(rnd, cx, cy, rx, ry, broken=False):
    """A trunk's end seen a little from the side: the wood's face with its rings and a check; broken, a ragged edge of splinters."""
    ops = [op('form', points=woods.ring(rnd, cx, cy, rx, ry, 14, (0.94, 1.04) if not broken else (0.75, 1.15)), lo=0.04, hi=0.35, passes=2, width=1.3, angle=20)]
    for t in (0.35, 0.65):
        ops.append(op('outline', points=woods.ring(rnd, cx, cy, rx * t, ry * t, 11, (0.92, 1.06)), closed=True, width=0.7, weight=0.55))
    ops.append(op('outline', points=r1s([[cx, cy], [cx + rx * 0.9, cy - ry * 0.3]]), closed=False, width=0.9, weight=0.8))
    if broken:
        for k in range(5):
            a = rnd.uniform(-1.2, 1.2)
            p = [cx + rx * np.cos(a), cy + ry * np.sin(a)]
            ops.append(op('form', points=r1s([p, [p[0] + rnd.uniform(6, 14), p[1] - 2], [p[0] + 1, p[1] + 3]]), lo=0.05, hi=0.4, passes=1, width=0.7, sharp=True))
    return ops


def tocon(seed):
    """A short length of a dead limb fallen in the camp, as heavy as a man can roll: bark in fissures shaded round, one end broken off
    in splinters, the other sawn long ago and grey, a stub, a ribbed knot, moss along its top, grass up along its foot, its shadow."""
    rnd = np.random.default_rng(seed)
    W, H = TOCON
    x0, x1, cy = 22, W - 26, 60
    xs, rad, top, bot = log_body(rnd, x0, x1, cy, 44, 48, 12)
    body = r1s(top) + r1s(bot[::-1])
    bark = [op('scribble', region=r1s([[x0 - 6, H - 14], [x1 + 14, H - 14], [x1 + 24, H - 2], [x0 - 16, H - 2]]), density=0.8),
            op('form', points=body, along=r1s([[x0, cy], [x1, cy]]), lo=0.08, hi=0.62, rim=0.4, passes=3, width=2.0)]
    bark_marks(rnd, bark, xs, rad, cy, 22)
    bark.append(op('hatch', region=r1s([[x, cy + 0.3 * r] for x, r in zip(xs, rad)] + [[x, cy + 0.88 * r] for x, r in zip(xs[::-1], rad[::-1])]),
                   along=r1s([[x0, cy], [x1, cy]]), lo=0.25, hi=0.5, passes=1))
    bark.append(op('tube', spine=r1s([[x0 + 80, cy - 40], [x0 + 70, cy - 56]]), width=[12, 10], style='groove', ribs=0.3, hi=0.8, cap2='fray'))
    bark.append(op('port', at=r1([x0 + 120, cy + 8]), r=6, ribbed=True))
    bark.append(op('grass', line=r1s([[x0 - 10, H - 4], [x1 + 18, H - 4]]), spacing=[12, 26], clump=[2, 5], height=[6, 14], lean=0.35))
    wood = end_face(rnd, x1, cy, 13, 47) + end_face(rnd, x0, cy, 12, 44, broken=True)
    moss = [op('form', points=r1s([[x0 + 20, cy - 44], [x0 + 70, cy - 50], [x1 - 30, cy - 48], [x1 - 40, cy - 40], [x0 + 30, cy - 38]]), lo=0.1, hi=0.5, passes=1,
               width=0.7)]
    return [card(W, H, seed, 'snag', bark), card(W, H, seed + 1, 'beige', wood), card(W, H, seed + 2, 'moss', moss)]


def balsa(seed):
    """The balseros' raft: three cedar trunks lashed side by side with bejuco, seen along them, the near one whole, the two behind it
    showing over it; crossbars pegged at both ends, the pole they cannot work it off with lying along it. Bark on brown, the sawn ends
    and the pole on beige."""
    rnd = np.random.default_rng(seed)
    W, H = BALSA
    x0, x1 = 16, W - 16
    bark = []
    #--- The two trunks behind, higher in the picture, darker.
    for cy, r, tone in ((30, 18, (0.3, 0.8)), (40, 22, (0.2, 0.7))):
        xs, rad, top, bot = log_body(rnd, x0 + 8, x1 - 8, cy, r, r + 1, 14)
        bark.append(op('form', points=r1s(top) + r1s(bot[::-1]), along=r1s([[x0, cy], [x1, cy]]), lo=tone[0], hi=tone[1], passes=2, width=1.4))
    xs, rad, top, bot = log_body(rnd, x0, x1, 60, 28, 30, 18)
    bark.append(op('form', points=r1s(top) + r1s(bot[::-1]), along=r1s([[x0, 60], [x1, 60]]), lo=0.06, hi=0.6, rim=0.4, passes=3, width=2.0))
    bark_marks(rnd, bark, xs, rad, 60, 40)
    bark.append(op('hatch', region=r1s([[x, 60 + 0.3 * r] for x, r in zip(xs, rad)] + [[x, 60 + 0.9 * r] for x, r in zip(xs[::-1], rad[::-1])]),
                   along=r1s([[x0, 60], [x1, 60]]), lo=0.22, hi=0.5, passes=1))
    #--- The lashings of bejuco round all three, and the crossbars' pegged ends.
    for a in (60, W // 2, W - 60):
        a += rnd.uniform(-6, 6)
        bark.append(op('outline', points=r1s([[a - 6, 90], [a - 2, 40], [a + 2, 14], [a + 6, 34], [a + 4, 88]]), closed=False, width=2.0, weight=1.0, shade=0.7))
    bark.append(op('shadow', points=r1s([[x0, 82], [x1, 82], [x1, H], [x0, H]]), edge=r1s([[x0, 84], [x1, 84]]), reach=8, hi=0.6))
    wood = end_face(rnd, x1, 60, 10, 29) + end_face(rnd, x0, 60, 10, 28)
    #--- The pole lying along the top, its foot frayed.
    wood.append(op('tube', spine=r1s([[40, 26], [W / 2, 22], [W - 30, 18]]), width=[7, 5], style='groove', ribs=0.0, hi=0.6, cap2='fray'))
    return [card(W, H, seed, 'brown', bark), card(W, H, seed + 1, 'beige', wood)]


def madera(seed):
    """The balseros' timber stacked on the bank behind them: cedar trunks cut to length and piled crosswise, their sawn ends toward the
    view, each end with its rings, a check from the pith and the bark round it; the shade between the logs scribbled dark, a pole leaning
    on the pile, grass round its foot, its shadow. Bark on brown, the sawn ends on beige."""
    rnd = np.random.default_rng(seed)
    W, H = MADERA
    bark, ends = [op('scribble', region=r1s([[8, H - 14], [W - 8, H - 18], [W, H], [0, H]]), density=0.9)], []
    rows = [(H - 30, 6, 27), (H - 78, 5, 26), (H - 124, 3, 24)]
    for k, (cy, n, r) in enumerate(rows):
        x = 42 + k * 27
        for j in range(n):
            cx = x + j * (2 * r + 4) + rnd.uniform(-3, 3)
            rr = r * rnd.uniform(0.9, 1.08)
            bark.append(op('scribble', region=r1s([[cx - rr, cy + rr * 0.6], [cx + rr + 10, cy + rr * 0.5], [cx + rr + 12, cy + rr + 4], [cx - rr, cy + rr + 4]]),
                           density=0.6))
            bark.append(op('form', points=woods.ring(rnd, cx + 4, cy - 2, rr + 4, rr + 3, 14, (0.92, 1.06)), lo=0.3, hi=0.85, passes=2, width=1.4))
            ends += end_face(rnd, cx, cy, rr * 0.86, rr * 0.86, broken=rnd.random() < 0.15)
    bark.append(op('tube', spine=r1s([[W - 36, H - 4], [W - 14, 12]]), width=[8, 6], style='groove', ribs=0.0, hi=0.7, cap2='fray'))
    bark.append(op('grass', line=r1s([[0, H - 2], [W, H - 2]]), spacing=[12, 28], clump=[3, 6], height=[8, 18], lean=0.3))
    return [card(W, H, seed, 'brown', bark), card(W, H, seed + 1, 'beige', ends)]


def pilon(seed):
    """The pilón at Rosalío Pacheco's house, where his wife pounds the coffee: a length of trunk hollowed at the top, waisted, standing
    on the trodden earth; the long mano of hard wood leaning in its mouth; beans spilt at its foot. Wood on brown, the bowl and the beans
    on umber."""
    rnd = np.random.default_rng(seed)
    W, H = PILON
    cx = 44
    body = [[cx - 30, 74], [cx - 26, 96], [cx - 20, 112], [cx - 26, 132], [cx - 30, H - 6], [cx + 30, H - 6], [cx + 26, 132], [cx + 20, 112], [cx + 26, 96],
            [cx + 30, 74]]
    wood = [op('scribble', region=r1s([[cx - 40, H - 8], [cx + 46, H - 8], [cx + 50, H], [cx - 44, H]]), density=0.8),
            op('tube', spine=r1s([[cx + 6, 84], [cx + 30, 40], [cx + 44, 4]]), width=[11, 9], style='groove', ribs=0.0, hi=0.7, cap2='ball'),
            op('form', points=r1s(body), along=r1s([[cx, 74], [cx, H - 6]]), lo=0.08, hi=0.62, rim=0.4, passes=3, width=1.8)]
    for k in range(6):
        x = cx + rnd.uniform(-22, 22)
        wood.append(op('outline', points=r1s([[x, rnd.uniform(80, 100)], [x + rnd.uniform(-2, 2), rnd.uniform(120, 140)]]), closed=False, width=0.8, weight=0.55))
    wood.append(op('port', at=r1([cx - 4, 122]), r=5, ribbed=True))
    bowl = [op('form', points=woods.ring(rnd, cx, 74, 30, 7, 14, (0.97, 1.03)), lo=0.5, hi=0.95, passes=2, width=1.4)]
    for _ in range(10):
        bowl.append(op('pebble', at=r1([cx + rnd.uniform(-40, 46), H - rnd.uniform(3, 8)]), r=2.2, flat=0.6))
    return [card(W, H, seed, 'brown', wood), card(W, H, seed + 1, 'umber', bowl)]


def mesita(seed):
    """The low table in Martí's rancho on the 18th: a board of cedar on four forked sticks driven into the earth, his sheets on it, the
    top one half written, the inkwell, the pen laid across, Valentín's jarro of hot sweet water with fig leaves, a candle's stub. Wood on
    ocre, the paper and the tin on papel."""
    rnd = np.random.default_rng(seed)
    W, H = MESITA
    wood = [op('scribble', region=r1s([[4, H - 8], [W - 4, H - 8], [W, H], [0, H]]), density=0.7)]
    for x in (18, 40, W - 40, W - 20):
        far = x in (40, W - 40)
        wood.append(op('tube', spine=r1s([[x + rnd.uniform(-2, 2), H - 2], [x, 52]]), width=6 if far else 8, ribs=0, hi=0.5 if far else 0.75))
        wood.append(op('outline', points=r1s([[x - 6, 48], [x, 54], [x + 6, 48]]), closed=False, width=1.2, weight=0.9))
    wood.append(op('form', points=r1s([[6, 46], [W - 6, 44], [W - 4, 56], [8, 58]]), sharp=True, lo=0.1, hi=0.6, angle=4))
    wood.append(op('shadow', points=r1s([[8, 58], [W - 4, 56], [W - 4, 72], [8, 74]]), edge=r1s([[8, 58], [W - 4, 56]]), reach=12, hi=0.7))
    wood.append(op('outline', points=r1s([[10, 51], [W - 10, 49]]), closed=False, width=0.8, weight=0.5))
    paper = [op('form', points=r1s([[30, 44], [36, 36], [92, 34], [90, 43]]), lo=0.0, hi=0.2, passes=1, width=0.9, sharp=True),
             op('form', points=r1s([[44, 43], [50, 33], [108, 31], [104, 42]]), lo=0.0, hi=0.15, passes=1, width=1.0, sharp=True)]
    #--- His hand on the top sheet, in short lines, only half way down it.
    for k in range(4):
        y = 34.5 + k * 2
        paper.append(op('outline', points=r1s([[54 + k * 0.6, y], [100 - k * 3 - (14 if k == 3 else 0), y - 0.6]]), closed=False, width=0.5, weight=0.4))
    paper += [op('form', points=r1s([[116, 44], [116, 32], [130, 32], [130, 44]]), lo=0.5, hi=0.9, passes=2, width=1.0, sharp=True),
              op('outline', points=r1s([[96, 30], [126, 22]]), closed=False, width=1.4, weight=1.0),
              op('form', points=r1s([[140, 44], [138, 18], [166, 18], [164, 44]]), along=r1s([[152, 18], [152, 44]]), lo=0.1, hi=0.6, passes=2, width=1.2),
              op('outline', points=r1s([[166, 24], [174, 28], [172, 38], [164, 40]]), closed=False, width=1.6, weight=1.0)]
    #--- The fig leaves over the jarro's rim.
    paper += woods.spray(rnd, np.array([152.0, 18.0]), 3, 8, 0.05, 0.6, up=True)
    paper.append(op('form', points=r1s([[18, 44], [18, 30], [24, 30], [24, 44]]), lo=0.02, hi=0.3, passes=1, width=0.8))
    return [card(W, H, seed, 'ocre', wood), card(W, H, seed + 1, 'papel', paper)]


def confluence(seed):
    """The Boca de Dos Ríos far below the crest (13 May: "donde, con un ancho recodo al frente, se encuentran los dos ríos: el
    Contramaestre entra allí al Cauto"): the potrero falling away in front, the wide turbid Cauto across the picture in its bend under
    torn red barrancas, the thin clear Contramaestre coming in from the right between its banks and meeting it, the line where the two
    waters run side by side before they mix; monte on the far bank, royal palms, groves closing both ends. Grass on verde, the Cauto on
    umber, the Contramaestre on turquesa, the barrancas on brickcut, the far monte on leafdark."""
    rnd = np.random.default_rng(seed)
    W, H = CONFLUENCE
    cauto_top, cauto_bot = 150, 206
    meet = 1060
    far, bank, cauto, contra, near = [], [], [], [], []
    #--- Every band stops E in from the card's ends, behind the groves, so its sides are trees, never a cut (Fabio, 2026-12-11).
    E = 56
    #--- The far monte along the top, crowns over the barranca, palms standing over it.
    xs = np.linspace(E, W - E, 60)
    crest = [[x, 96 + 14 * np.sin(x / 160) + rnd.normal(0, 4)] for x in xs]
    far.append(op('form', points=r1s(crest + [[W - E, cauto_top - 4], [E, cauto_top - 4]]), lo=0.25, hi=0.8, passes=2, width=1.0, fine=True, sharp=True))
    for x in np.linspace(E + 30, W - E - 30, 34):
        y = 96 + 14 * np.sin(x / 160)
        far.append(op('form', points=woods.ring(rnd, x + rnd.uniform(-10, 10), y + 4, rnd.uniform(18, 30), rnd.uniform(12, 18), 12, (0.8, 1.15)), lo=0.2, hi=0.85,
                      passes=2, width=0.7, fine=True))
    for x in np.linspace(80, W - 80, 9):
        x += rnd.uniform(-40, 40)
        h = rnd.uniform(46, 70)
        y = 100 + 14 * np.sin(x / 160)
        far.append(op('tube', spine=r1s([[x, y], [x + rnd.uniform(-3, 3), y - h]]), width=[3.2, 2.4], ribs=0, hi=0.6))
        far += woods.spray(rnd, np.array([x, y - h]), 7, 18, 0.1, 0.8, up=True)
    #--- The barranca under it, torn red earth in gullies down to the water.
    bk = [[x, cauto_top - 10 + rnd.normal(0, 3)] for x in xs]
    bank.append(op('form', points=r1s(bk + [[W - E, cauto_top + 4], [E, cauto_top + 4]]), lo=0.15, hi=0.7, passes=2, width=0.8, angle=95, sharp=True))
    for x in np.linspace(E + 20, W - E - 20, 40):
        bank.append(op('outline', points=r1s([[x, cauto_top - 8], [x + rnd.uniform(-3, 3), cauto_top + 2]]), closed=False, width=0.7, weight=0.6))
    #--- The Cauto: wide and turbid, level strokes, darker under the far bank, pale where it catches the sky.
    #--- The water runs on under the near potrero's edge, so no sky shows between them.
    cauto.append(op('form', points=r1s([[E, cauto_top], [W - E, cauto_top], [W - E, cauto_bot + 70], [E, cauto_bot + 70]]), lo=0.15, hi=0.55, passes=2, width=0.8, angle=2,
                    sharp=True))
    cauto.append(op('shadow', points=r1s([[E, cauto_top], [W - E, cauto_top], [W - E, cauto_top + 18], [E, cauto_top + 18]]), edge=r1s([[E, cauto_top], [W - E, cauto_top]]),
                    reach=14, hi=0.7))
    for _ in range(40):
        x, y = rnd.uniform(E + 20, W - E - 60), rnd.uniform(cauto_top + 16, cauto_bot - 6)
        cauto.append(op('outline', points=r1s([[x, y], [x + rnd.uniform(20, 60), y + rnd.uniform(-0.5, 0.5)]]), closed=False, width=0.6, weight=0.45))
    #--- The Contramaestre: in from the right between its banks, narrowing as it comes from near to far, into the Cauto at the bend.
    c_left = [[meet - 40, cauto_bot - 2], [meet + 60, 240], [meet + 200, 290], [meet + 420, H - 8]]
    c_right = [[meet + 640, H - 8], [meet + 360, 272], [meet + 170, 228], [meet + 60, cauto_bot - 2]]
    contra.append(op('form', points=r1s(c_left + c_right), lo=0.02, hi=0.3, passes=2, width=1.0, along=r1s([[meet + 520, H - 8], [meet + 10, cauto_bot]])))
    #--- Clear water: the bed's stones seen through it, and the seam where it runs beside the brown before it mixes.
    for _ in range(18):
        t = rnd.uniform(0.15, 0.95)
        a = np.array(c_left[0]) * (1 - t) + np.array(c_left[-1]) * t
        b = np.array(c_right[-1]) * (1 - t) + np.array(c_right[0]) * t
        p = a + (b - a) * rnd.uniform(0.2, 0.8)
        contra.append(op('pebble', at=r1(p), r=rnd.uniform(2, 4), flat=0.5))
    contra.append(op('form', points=r1s([[meet - 40, cauto_bot - 2], [meet + 60, cauto_bot - 2], [meet - 80, cauto_bot - 16], [meet - 380, cauto_bot - 12],
                                         [meet - 160, cauto_bot - 6]]), lo=0.0, hi=0.25, passes=1, width=0.6))
    #--- The near potrero falling away to the water, grass along its edge; the Contramaestre's channel is cut through it afterwards.
    edge = [[x, cauto_bot + 6 + 22 * abs(np.sin(x / 300)) + rnd.normal(0, 3)] for x in np.linspace(E, W - E, 50)]
    near.append(op('form', points=r1s(edge + [[W - E, H], [E, H]]), lo=0.06, hi=0.5, passes=2, width=1.0, angle=70, sharp=True))
    near.append(op('grass', line=r1s([p for p in edge if not meet - 60 < p[0] < meet + 660]), spacing=[12, 26], clump=[3, 6], height=[6, 14], lean=0.3))
    #--- Groves close both ends inside the card, their outer sides crowns and a ragged undergrowth, so its sides are trees, never a cut.
    for x0, x1, out in ((0, 200, 1), (W - 220, W, -1)):
        o = x0 if out == 1 else x1
        for x in np.linspace(x0 + 70, x1 - 70, 7):
            y = rnd.uniform(60, 120)
            near.append(op('form', points=woods.ring(rnd, x, y + 60, rnd.uniform(40, 54), rnd.uniform(60, 110), 14, (0.8, 1.15)), lo=0.2, hi=0.85, passes=2, width=1.0,
                           fine=True))
        rag = [[o + out * (E - 34 + rnd.uniform(0, 16)), y] for y in np.linspace(130, H - 4, 9)]
        inner = x1 if out == 1 else x0
        near.append(op('form', points=r1s(rag + [[o + out * (E - 20), H - 2], [inner, H - 2], [inner, 120]]), lo=0.3, hi=0.85, passes=2, width=0.8, fine=True))
    #--- The Contramaestre's banks, dark under the potrero's edge either side of it.
    contra.insert(0, op('form', points=r1s([[c_left[0][0] - 20, c_left[0][1]], [c_left[1][0] - 26, c_left[1][1]], [c_left[2][0] - 34, c_left[2][1]],
                                            [c_left[3][0] - 50, H], [c_right[0][0] + 50, H], [c_right[1][0] + 34, c_right[1][1]], [c_right[2][0] + 26, c_right[2][1]],
                                            [c_right[3][0] + 20, c_right[3][1]]]), lo=0.35, hi=0.85, passes=2, width=1.0, angle=100))
    return [card(W, H, seed, 'leafdark', far), card(W, H, seed + 1, 'brickcut', bank), card(W, H, seed + 2, 'brown', cauto),
            card(W, H, seed + 4, 'verde', near), card(W, H, seed + 3, 'turquesa', contra)]


DRAWINGS = [
    ('BP1780CEIBAHUECA', "L11 Dos Ríos: the great ceiba of Bellito's old camp on his line, plank buttresses, a hollow up its trunk whose lip he stands on; "
     'bark on gris, the hollow on umber, a thin crown on leaf.', lambda: ceiba(17801), {'Mipmaps': True}),
    ('BP1781TOCON', "L11 Dos Ríos: a length of dead limb in Bellito's camp, pushable: rolled to the ceiba's foot it is the step up to the hollow.",
     lambda: tocon(17811), {}),
    ('BP1782BALSA', "L11 Dos Ríos: the balseros' raft of three cedar trunks lashed with bejuco, the size of L1's log; pushed into the Contramaestre it floats.",
     lambda: balsa(17821), {}),
    ('BP1783MADERA', "L11 Dos Ríos: the balseros' squared timber stacked on the bank, behind his line.", lambda: madera(17831), {}),
    ('BP1784PILON', "L11 Dos Ríos: the pilón at Rosalío Pacheco's house, its mano leaning in it, coffee spilt; behind his line.", lambda: pilon(17841), {}),
    ('BP1785MESITA', 'L11 Dos Ríos: the low table in his rancho on 18 May, the letter to Mercado half written, the inkwell and pen, '
     "Valentín's jarro with fig leaves.", lambda: mesita(17851), {}),
    ('BP1786CONFLUENCE', 'L11 Dos Ríos: the Boca de Dos Ríos seen from the crest, the clear Contramaestre into the turbid Cauto; a far depth prop.',
     lambda: confluence(17861), {'Mipmaps': True}),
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
