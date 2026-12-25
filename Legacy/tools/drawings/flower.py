"""His flower machine (round5 flower_machine_600, 2026-11-30) as a machine stirring like a plant in the wind: the whole flower leans on
its foot, the ring on its tall stalk sways behind the lean, the skull on its neck nods out of step, the crown of petals opens and closes
a little on a slow breath; the lowest petals and the foot stay still.

Nothing is drawn: every frame is his pen and paper, bent. The cut is already at game size (600 tall), so it is baked 1:1, never shrunk.
Writes FlowerMachine*.png and FlowerMachine.machine.json in Content/Images, a GIF to the cutouts folder. Run: py tools/drawings/flower.py
"""
import os

import numpy as np

import animate

SRC = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\flower_machine_600.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'FlowerMachine'
PAD = (30, 30, 20, 0)
SNAP = 10
#--- The patch: all but the foot, on the 10 grid; below STILL_ROW nothing moves, eased over FADE rows above it.
BOX = (-30, -30, 430, 480)
STILL_ROW, FADE = 480, 260
#--- The whole flower leans on its foot, degrees.
FOOT, LEAN = (235, 600), 1.1
#--- The ring's stalk: its outline (his pixels), where it rises out of the petals, its sway and a quicker tremble, degrees.
STALK = [(198, 0), (322, 0), (322, 120), (256, 150), (244, 215), (240, 282), (206, 282), (206, 200), (214, 120)]
STALK_ROOT, STALK_SWAY, STALK_TREMBLE = (225, 262), 4.0, 1.0
#--- The skull's neck: its outline, where it leaves the petals, its nod and a second, quicker nod.
NECK = [(0, 178), (172, 178), (206, 238), (234, 292), (238, 330), (212, 338), (162, 292), (118, 300), (0, 322)]
NECK_ROOT, NOD, NOD2 = (220, 326), 5.0, 1.8
#--- The crown of petals: its middle, the radius it opens from, its breath (a share of its size) and a flutter by side, degrees.
CROWN, CROWN_NEAR, CROWN_FAR, CROWN_FLOOR = (245, 372), 55, 170, 470
BREATH, PETAL = 0.028, 1.6
FRAMES, PERIOD = 24, 4.8


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def stir(d):
    lean = smooth((d.at((0, STILL_ROW))[1] - d.yy) / FADE)
    crown = d.radial(CROWN, CROWN_NEAR, CROWN_FAR) * smooth((d.at((0, CROWN_FLOOR))[1] - d.yy) / 90)
    side = np.sign(d.xx - d.at(CROWN)[0])
    stalk = d.mask([STALK], 24) * d.radial(STALK_ROOT, 30, 230)
    neck = d.mask([NECK], 20) * d.radial(NECK_ROOT, 25, 200)
    r = np.radians

    def warp(u):
        w = 2 * np.pi * u
        return [d.turn(FOOT, r(LEAN) * np.sin(w), lean),
                d.swell(CROWN, BREATH * np.sin(2 * w - 0.6), crown),
                d.turn(CROWN, r(PETAL) * side * np.sin(2 * w + 0.9), crown),
                d.turn(STALK_ROOT, r(STALK_SWAY) * np.sin(w - 0.8) + r(STALK_TREMBLE) * np.sin(3 * w), stalk),
                d.turn(NECK_ROOT, r(NOD) * np.sin(w + 2.0) + r(NOD2) * np.sin(2 * w + 0.5), neck)]
    d.patch('Stir', BOX, FRAMES, warp, period=PERIOD)


def main():
    os.makedirs(OUT, exist_ok=True)
    d = animate.Drawing(SRC, 1.0, snap=SNAP, pad=PAD, gutter=1, inset=False, covered=True)
    stir(d)
    d.write(PREFIX, {'Foot': d.size[1], 'Haze': 0}, preview=os.path.join(OUT, 'flower_machine.gif'))


if __name__ == '__main__':
    main()
