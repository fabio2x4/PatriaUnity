"""Martí's heads for the photographic looks (Fabio, 2026-12-24: "the mustache should end pointy, and the head is missing a curve at the
back"): the torn back of his hair closed into one round over the skull, filled with his own hair, and the moustache's end drawn out to a
point. Reads art/marti/head*.png, writes art/marti/photo/head*.png in the same pixels, so his rig is unchanged; the pen keeps its heads.

    py tools/sprites/marti_head.py [--preview out.png]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ART = Path(__file__).resolve().parents[2] / "art" / "marti"
# Finer than the part while a shape is drawn, so its edge is smooth.
FINE = 4
# Per head, in its own pixels facing left (the speaking one is drawn facing right, so it is worked mirrored): his hair's outline from the
# brow over the crown and the back of the skull to the nape; inside points that close it; and the moustache's end as
# its upper edge out to the point and its lower edge back.
HEADS = {
    "head": dict(mirror=False,
                 outline=[(22, 66), (27, 42), (44, 23), (74, 12), (110, 7), (146, 10), (177, 23), (201, 46), (216, 77), (221, 108), (217, 137),
                          (206, 163), (195, 184), (188, 203), (187, 222)],
                 inside=[(140, 222), (140, 190), (120, 160), (110, 100), (100, 62), (60, 58)],
                 tip=([(38, 204), (54, 209), (68, 219), (83, 228), (102, 231)], [(84, 236), (66, 236), (49, 230), (36, 222)])),
    "head_speaking": dict(mirror=True,
                          outline=[(38, 50), (40, 28), (54, 14), (84, 7), (118, 6), (150, 10), (180, 23), (203, 47), (217, 78), (222, 108),
                                   (218, 137), (207, 163), (197, 184), (190, 203), (189, 222)],
                          inside=[(140, 222), (140, 190), (125, 160), (115, 100), (105, 55), (70, 48)],
                          tip=([(26, 180), (40, 186), (54, 198), (68, 212), (87, 223)], [(68, 223), (50, 217), (36, 207), (24, 196)])),
}


def curve(points, n=14):
    """A line through the points, rounded, its ends kept."""
    p = [np.asarray(q, float) for q in [points[0]] + list(points) + [points[-1]]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return [tuple(q) for q in out] + [tuple(p[-1])]


def shape(size, points):
    m = Image.new("L", (size[0] * FINE, size[1] * FINE), 0)
    ImageDraw.Draw(m).polygon([(x * FINE, y * FINE) for x, y in points], fill=255)
    return np.asarray(m.resize(size, Image.LANCZOS)).astype(np.float64) / 255.0


def make(name):
    m = HEADS[name]
    img = Image.open(ART / f"{name}.png").convert("RGBA")
    img = img.transpose(Image.FLIP_LEFT_RIGHT) if m["mirror"] else img
    size = img.size
    a = np.asarray(img).astype(np.float64)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    line = curve(m["outline"])
    hair = shape(size, line + m["inside"])
    #--- His own hair laid under the drawn one, wherever the outline runs past it or its torn edge let the paper through.
    #--- It is the hair a little further in, turned over below the ear's height, where further in is his ear.
    own = a[np.clip(np.where(yy < 128, np.where(yy < 34, 68 - yy, yy), 256 - yy), 0, size[1] - 1), np.clip(xx - 45, 0, size[0] - 1)]
    keep = np.asarray(Image.fromarray(((a[..., 3] > 250) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2))) / 255.0
    back = np.clip((xx - 150) / 20.0, 0, 1) * hair * (1 - keep)
    a[..., :3] = a[..., :3] * (1 - back[..., None]) + own[..., :3] * back[..., None]
    a[..., 3] = np.maximum(a[..., 3], 255 * hair * (xx > 100))
    #--- Nothing of him past the outline: over his brow and behind it down to the nape.
    nape = m["outline"][-1][1]
    past = (yy < m["outline"][0][1]) | ((xx > 150) & (yy < nape))
    a[..., 3] = np.where(past, np.minimum(a[..., 3], 255 * np.maximum(hair, (xx < 150) & (yy > m["inside"][-1][1] - 3))), a[..., 3])
    #--- The moustache's end: his hair in the taper, darkest along its edges, combed by strokes that meet in the point.
    top, low = m["tip"]
    upper, lower = curve(top), curve([top[-1]] + low)
    tip = shape(size, upper + lower) * np.clip((xx - top[0][0]) / 14.0, 0, 1)
    ink = Image.new("L", (size[0] * FINE, size[1] * FINE), 12)
    d = ImageDraw.Draw(ink)
    u, w = np.array(upper), np.array(lower[::-1])
    w = np.array([w[int(round(i))] for i in np.linspace(0, len(w) - 1, len(u))])
    for k, share in enumerate(np.linspace(0.14, 0.86, 7)):
        run = u * (1 - share) + w * share
        d.line([tuple(q * FINE) for q in run[4 + 5 * (k % 3):-6 - 4 * (k % 2)]], fill=70 + 40 * (k % 3), width=2, joint="curve")
    ink = np.asarray(ink.resize(size, Image.LANCZOS)).astype(np.float64)
    a[..., :3] = a[..., :3] * (1 - tip[..., None]) + ink[..., None] * tip[..., None]
    out = Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8))
    out = out.transpose(Image.FLIP_LEFT_RIGHT) if m["mirror"] else out
    (ART / "photo").mkdir(exist_ok=True)
    out.save(ART / "photo" / f"{name}.png")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview")
    args = ap.parse_args()
    made = [make(n) for n in HEADS]
    if args.preview:
        page = Image.new("RGBA", (sum(i.width for i in made) * 3, max(i.height for i in made) * 3), (200, 170, 200, 255))
        x = 0
        for i in made:
            big = i.resize((i.width * 3, i.height * 3), Image.LANCZOS)
            page.alpha_composite(big, (x, 0))
            x += big.width
        page.save(args.preview)
