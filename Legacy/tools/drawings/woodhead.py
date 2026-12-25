"""The wood head (his "wooden guitar arm head", 2026-11-22) as a machine at L8's monte edge (L5 until 2026-11-22): the natural scan, its mouth opening on a
slow breath and letting smoke out to the air while it is open; shut, no smoke.

From his drawing, all of it his pen on the wood:
- Jaw: the lower lip, its corners and the chin drop together as one jaw (his ask, 2026-11-22: the lip must move, not only the gap);
  the dark slit between the lips is stretched into the open mouth and darkened inside as it opens (the stretch alone read as dragged
  pixels); the neck's top collar takes up the drop so nothing below it moves. The machine sets it 0..1 on its breath (Breath in the file).
- Smoke: let out at the mouth by the game while the mouth is open (Smoke in the file).
Baked at DENSITY times the game's size, for the native frame (his 4K monitor draws it ~2.4-2.8x).
Writes WoodHead*.png and WoodHead.machine.json in Content/Images, a GIF to the cutouts folder. Run: py tools/drawings/woodhead.py
"""
import os

import numpy as np

import animate

SRC = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\natural\wood_head.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'WoodHead'
#--- His full size to the game's: the same ~280 tall as the Head01 it replaces.
SCALE = 0.1
DENSITY = 3
#--- The line between the upper lip (the band under the nose) and the lower lip (the two lobes under it), his pixels: its middle, half
#--- its thickness; the jaw's half width where it drops whole (lip corners and
#--- jawline) and where not at all (the cheeks).
SLIT_X, SLIT_Y, SLIT_HALF = 825, 1592, 9
INNER, OUTER = 190, 280
#--- Beside the mouth the drop is spread over this much cheek either side of the lips' line, so the jawline lengthens and no rows streak.
CHEEK_HALF = 110
#--- How far the jaw drops when open (his pixels), and the neck's top collar that takes the drop up.
DROP = 100
CHIN_FROM, CHIN_TO = 1900, 2010
#--- The inside of the open mouth: its half width, how dark at full open, and the colour (the wood's own darkest brown).
MOUTH_HALF, MOUTH_DARK, MOUTH_INK = 135, 0.88, (0.09, 0.05, 0.03)
#--- The patch, on the 50 grid.
JAW_BOX = (500, 1450, 1150, 2050)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def jaw(d):
    """The lower lip dropped by `DROP` x u: the slit's band stretched over the gap, the chin below pressed into its last rows."""
    cx, y0 = d.at((SLIT_X, SLIT_Y))
    top, s = y0 - SLIT_HALF, 2 * SLIT_HALF
    _, c0 = d.at((0, CHIN_FROM))
    _, c1 = d.at((0, CHIN_TO))

    def warp(u):
        D = DROP * u

        def f(x, y):
            dx = np.abs(x - cx)
            across = smooth((OUTER - dx) / (OUTER - INNER))
            h = SLIT_HALF + (CHEEK_HALF - SLIT_HALF) * smooth((dx - (MOUTH_HALF - 15)) / 60)
            t, th = y0 - h, 2 * h
            band = t + (y - t) * th / (th + D)
            below = y - D * (1 - smooth((y - c0) / (c1 - c0)))
            src = np.where(y < t, y, np.where(y < t + th + D, band, below))
            return x, y + (src - y) * across
        return [f]

    def shade(u):
        """A soft oval over the gap the lip has dropped from, darker the wider it opens."""
        x0, y0, x1, y1 = (int(v) for v in (*d.at(JAW_BOX[:2]), *d.at(JAW_BOX[2:])))
        x, y = d.xx[y0:y1, x0:x1], d.yy[y0:y1, x0:x1]
        half = (s + DROP * u) / 2
        r = np.hypot((x - cx) / MOUTH_HALF, (y - (top + half)) / max(1.0, half))
        return MOUTH_DARK * u * smooth((1 - r) / 0.45), MOUTH_INK
    d.patch('Jaw', JAW_BOX, 10, warp, drive='Jaw', period=1.0, shade=shade)


def main():
    os.makedirs(OUT, exist_ok=True)
    d = animate.Drawing(SRC, SCALE, gutter=1, density=DENSITY, inset=False, covered=True)
    jaw(d)
    mouth = d.game(d.at((SLIT_X, SLIT_Y + DROP * 0.5)))
    extra = {
        'Foot': round(d.size[1] * SCALE),
        #--- Seconds shut, opening, open, closing.
        'Breath': {'Shut': 4.5, 'Opening': 1.0, 'Open': 3.2, 'Closing': 1.1},
        #--- Puffs out of the mouth, the breeze taking them east off the face before they rise and spread; per-frame velocities as the
        #--- level's emitters.
        'Smoke': {'At': mouth, 'DurationMs': 4500, 'Interval': [45, 85], 'VelocityX': [1.1, 1.5], 'VelocityY': [-0.12, 0.0],
                  'Acceleration': [0.002, -0.007], 'Drag': 0.988, 'RotationSpeed': [-0.006, 0.006], 'ScaleFrom': 0.03, 'ScaleTo': 0.6,
                  'ScaleStartMs': 0, 'Opacity': 155},
    }
    d.write(PREFIX, extra, preview=os.path.join(OUT, 'woodhead_patches.gif'))


if __name__ == '__main__':
    main()
