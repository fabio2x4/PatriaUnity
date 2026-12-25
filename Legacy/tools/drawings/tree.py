"""His bare tree (round5 tree_560, 2026-11-30) as a machine swaying in the wind: the crown leans on the trunk's fork, each branch lagging
the one below it, the left and right limbs out of step, the tips fluttering on top; the trunk stands still.

Nothing is drawn: every frame is his pen and paper, bent. The cut is already at game size (560 tall), so it is baked 1:1, never shrunk.
Writes WindTree*.png and WindTree.machine.json in Content/Images, a GIF to the cutouts folder. Run: py tools/drawings/tree.py
"""
import os

import numpy as np

import animate

SRC = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\tree_560.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'WindTree'
#--- Room round the cut (left, top, right, bottom) so the tips never leave the canvas.
PAD = (30, 30, 30, 0)
SNAP = 10
#--- The fork the crown sways on, his pixels; the radius inside which nothing moves and where it moves in full; the row below which
#--- nothing moves (the collar), eased over FADE rows above it.
FORK = (295, 405)
STILL, FULL = 40, 430
COLLAR, FADE = 398, 70
#--- The patch: the crown, down to the collar, on the 10 grid.
CROWN = (-30, -30, 610, 400)
#--- The sway in degrees: the whole crown once a period, the tips' flutter twice; how far behind (in cycles) the tips are.
SWAY, FLUTTER, LAG = 2.2, 1.0, 0.14
FRAMES, PERIOD = 24, 4.2


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def sway(d):
    k = d.radial(FORK, STILL, FULL, 1.3) * smooth((d.at((0, COLLAR))[1] - d.yy) / FADE)
    side = np.sign(d.xx - d.at(FORK)[0])

    def warp(u):
        a = np.radians(SWAY) * np.sin(2 * np.pi * (u - LAG * k))
        a = a + np.radians(FLUTTER) * k * k * np.sin(2 * np.pi * (2 * u - 0.3 * k) + 1.2 * side)
        return [d.turn(FORK, a, k)]
    d.patch('Crown', CROWN, FRAMES, warp, period=PERIOD)


def main():
    os.makedirs(OUT, exist_ok=True)
    d = animate.Drawing(SRC, 1.0, snap=SNAP, pad=PAD, gutter=1, inset=False, covered=True)
    sway(d)
    d.write(PREFIX, {'Foot': d.size[1], 'Haze': 0}, preview=os.path.join(OUT, 'windtree.gif'))


if __name__ == '__main__':
    main()
