"""The life bottle on the status bar (Fabio, 2026-12-15, after Legacy of Kain: Defiance's blood orb and its tube): an old chubby bottle
of glass lying on its side, its neck running on into a long sealed cone, held by an iron collar. The blood is not drawn: the game pours it
into BP1887BOTTLEMASK (the inside, paper only) and lays the glass over it.

    py tools/ballpen/hud.py          # writes the drawings and their sheet entries, then: py tools/ballpen/build.py BP1887BOTTLE BP1887BOTTLEMASK --register

The geometry is in HUD pixels (the bar is drawn at half the printed size); StatusMenu.cs reads NECK, TIP and the belly's rows from here.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from redraw import enlarged
import landing

W, H = 230, 92
#--- The belly's middle and radii, where the neck starts and ends, the cone's tip and the cone's half height at its mouth.
BELLY, RX, RY = np.array([44.0, 51.0]), 38.0, 35.0
NECK0, NECK1, NECK_HALF = 78.0, 100.0, 10.0
TIP, MOUTH_HALF = 221.0, 13.0
GLASS = 2.6
#--- Drawn this many times the HUD's size: printed at twice it, for a 4K frame, and drawn by the game at half.
DRAW, PRINT = 4, 2


def centre_y(x):
    """The cone curls up a little toward its tip, like a horn."""
    t = np.clip((x - NECK1) / (TIP - NECK1), 0, 1)
    return BELLY[1] - 7.0 * t * t


def inside(grow=0.0):
    """The inside of the glass as one closed outline, grown outward by grow (the outer wall)."""
    top, bottom = [], []
    #--- The belly from the neck's underside round the back to its top side.
    a0 = np.arcsin((NECK_HALF + grow) / (RY + grow))
    belly = [[BELLY[0] + (RX + grow) * np.cos(t), BELLY[1] + (RY + grow) * np.sin(t)] for t in np.linspace(a0, 2 * np.pi - a0, 70)]
    for x in np.linspace(NECK0 - 2, TIP, 60):
        if x < NECK1:
            half = NECK_HALF + grow
        else:
            t = (x - NECK1) / (TIP - NECK1)
            half = (MOUTH_HALF * (1 - t) ** 1.25 + 1.2 * t) + grow
        c = centre_y(x)
        top.append([x, c - half])
        bottom.append([x, c + half])
    #--- Back along the bottom from the tip, round the belly, out along the top to the tip.
    outline = np.vstack([np.array(bottom[::-1]), np.array(belly), np.array(top), [[TIP + grow + 1.5, centre_y(TIP)]]])
    return landing.dense(outline, step=3.0)


def glass():
    """The glass: outer and inner walls, worked dark along the bottom, molded ribs round the belly, paper glints on the upper left,
    the lip at the cone's mouth and a bead sealing its tip."""
    ops = []
    outer, inner = inside(GLASS), inside(0.0)
    sx = lambda pts: [r1(p) for p in pts]
    #--- The wall's thickness, shaded heavier on the lower side, as glass thickens where it rests.
    ops.append({'Op': 'hatch', 'Region': sx(np.vstack([outer[outer[:, 1] > BELLY[1] + 6], inner[inner[:, 1] > BELLY[1] + 6][::-1]])), 'Lo': 0.4, 'Hi': 0.9})
    ops.append({'Op': 'outline', 'Points': sx(outer), 'Closed': True, 'Width': 2.0, 'Shade': 0.8})
    ops.append({'Op': 'outline', 'Points': sx(inner), 'Closed': True, 'Width': 0.7, 'Retrace': 0})
    #--- Molded ribs down the belly, curving with it.
    for k in np.linspace(-0.75, 0.55, 6):
        x = BELLY[0] + RX * k
        h = RY * np.sqrt(max(0.0, 1 - k * k)) - 3
        ops.append({'Op': 'outline', 'Points': sx([[x - 3, BELLY[1] - h], [x + 1.5 * (1 - abs(k)), BELLY[1]], [x - 3, BELLY[1] + h]]), 'Width': 0.6, 'Retrace': 0})
    #--- Glints: paper streaks on the upper left of the belly and along the top of the cone.
    for pts in ([[20, 33], [27, 24], [37, 19], [34, 23], [26, 29], [22, 37]], [[17, 45], [18, 40], [20, 40], [19, 45]],
                [[112, 40.5], [150, 37], [185, 39], [150, 38.5]]):
        ops.append({'Op': 'fill', 'Points': pts})
        ops.append({'Op': 'outline', 'Points': pts, 'Closed': True, 'Width': 0.5, 'Retrace': 0})
    #--- The lip where the neck widens into the cone, and the bead that seals the tip.
    c = centre_y(NECK1)
    ops.append({'Op': 'tube', 'Spine': [[NECK1 + 1, c - MOUTH_HALF - 3], [NECK1 + 1, c + MOUTH_HALF + 3]], 'Width': 4, 'Style': 'groove', 'Ribs': 0.5})
    ops.append({'Op': 'ball', 'At': [TIP + GLASS + 2, centre_y(TIP)], 'R': 3.2})
    return ops


def collar():
    """The iron collar round the neck with its nuts, and a short conduit from it into a socket on the belly's crown."""
    c = BELLY[1]
    x = (NECK0 + NECK1) / 2
    ops = [{'Op': 'tube', 'Spine': [[x, c - NECK_HALF - 7], [x, c + NECK_HALF + 7]], 'Width': 11, 'Style': 'groove', 'Ribs': 0.3, 'Bands': [0.2, 0.8]},
           {'Op': 'nut', 'At': [x, c - NECK_HALF - 10], 'R': 3.4},
           {'Op': 'nut', 'At': [x, c + NECK_HALF + 10], 'R': 3.4},
           {'Op': 'conduit', 'Start': [BELLY[0] + 8, BELLY[1] - RY - 1], 'End': [x - 2, c - NECK_HALF - 13], 'Width': 4, 'Sag': -0.35, 'Ends': ['socket', 'flange']}]
    return ops


def mask():
    #--- Out to the outer wall, so the blood meets the glass's edge and runs into the tip.
    return [{'Op': 'fill', 'Points': [r1(p) for p in inside(GLASS)]}]


def card(paper, ops, seed, manner=True):
    doc = {'Size': [W * DRAW, H * DRAW], 'Print': [W * PRINT, H * PRINT], 'Seed': seed, 'Paper': paper, 'Ops': [enlarged(o, DRAW) for o in ops]}
    if manner:
        doc['Manner'] = 'biomech'
    return doc


def build():
    note = "The life bottle on the status bar: Defiance's blood orb as an old chubby bottle whose neck runs into a sealed cone (hud.py)."
    write('BP1887BOTTLE', dict({'Note': note}, **card('papel', glass(), 1887)))
    write('BP1887BOTTLE_1', dict({'Note': 'Its iron collar, stacked over it.'}, **card('gris', collar(), 1888)))
    write('BP1887BOTTLEMASK', dict({'Note': "The bottle's inside, paper only: the game pours the blood into it."}, **card('papel', mask(), 1889, manner=False)))
    upsert([{'Name': 'BP1887BOTTLE', 'Note': note, 'Stack': ['BP1887BOTTLE_1'], 'Plain': 'glass: clear inside, the blood shows through it'},
            {'Name': 'BP1887BOTTLEMASK', 'Note': "The life bottle's inside, a mask the game fills.", 'Plain': 'a mask'}])
    print('wrote BP1887BOTTLE, BP1887BOTTLEMASK')


if __name__ == '__main__':
    build()
