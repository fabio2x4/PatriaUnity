"""The steam particle (Fabio, 2026-12-11, L3's lift: "let's that smoke look more like steam"): a soft white puff whose alpha falls to
nothing at a lumpy edge, so a few of them read as vapour where 11SMK, an opaque grey square, read as smoke. Writes
Content/Images/Interface/12STEAM.png; the emitters' Shape "Steam" draws it.
    py tools/media/steam.py
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'PMGuanabo2x4', 'Content', 'Images', 'Interface', '12STEAM.png')
S = 256
#--- Papel gone whiter: vapour over the sand, never a grey.
WHITE = (246, 243, 236)


def noise(rnd, octaves=5):
    """Smooth value noise, 0..1, summed over octaves."""
    out = np.zeros((S, S))
    amp, total = 1.0, 0.0
    for k in range(octaves):
        n = 4 * 2 ** k
        grid = rnd.random((n + 1, n + 1))
        im = Image.fromarray((grid * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)
        out += amp * np.asarray(im, float) / 255
        total += amp
        amp *= 0.5
    return out / total


def main():
    rnd = np.random.default_rng(1211)
    y, x = np.mgrid[0:S, 0:S] / (S - 1) * 2 - 1
    r = np.hypot(x, y)
    n = noise(rnd)
    #--- A lumpy edge: the radius it fades by wanders with the noise; the core is thin too, so the middle never goes solid.
    edge = 0.82 + 0.36 * (n - 0.5)
    a = np.minimum(np.clip(1 - r / np.maximum(edge, 0.2), 0, 1) * 2.2, 1.0)
    #--- Patchy all through, as vapour is, and no hot middle: a lit core read as a glowing ball (2026-12-11).
    a *= (0.2 + 0.8 * noise(rnd, 5)) ** 1.6
    a = np.clip(a / a.max() * 0.85, 0, 1)
    rgb = np.zeros((S, S, 3))
    shade = 0.93 + 0.07 * n
    for i, c in enumerate(WHITE):
        rgb[..., i] = c * shade
    img = np.dstack([rgb, a * 255]).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(OUT)
    print('wrote', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
