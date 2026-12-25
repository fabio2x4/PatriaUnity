"""Cuts Marti's cut-out parts out of their sheet (tools/sprites/sources/MartiParts01.png) into art/marti."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tools" / "sprites" / "sources" / "MartiParts01.png"
OUT = ROOT / "art" / "marti"

# Each part's box on the source sheet: left, top, right, bottom.
BOXES = {
    "arm_bare": (55, 35, 240, 480),
    "far_arm": (275, 95, 450, 475),
    "far_leg": (790, 95, 965, 525),
    "coat_tail": (990, 55, 1280, 530),
    "torso": (1285, 5, 1510, 535),
    "head": (0, 570, 240, 940),
    "near_leg": (570, 585, 770, 1005),
    "near_arm": (850, 600, 1070, 1000),
    "head_speaking": (1090, 615, 1326, 965),
    "open_hand": (1345, 815, 1532, 925),
}

# The sheet's "thigh" pieces have a knee of their own drawn halfway down, and its "shin" pieces are whole legs, hip to shoe:
# put together they showed two knees (Fabio, 2026-12-21). The whole legs are used, split at the knee they are drawn with,
# in the cut leg's own pixels: a point on the line and its normal down the shin; the halves overlap so the thigh hides the seam.
KNEES = {
    "far_leg": ((68, 175), (0.1, 1)),
    "near_leg": ((78, 180), (0.12, 1)),
}
# The texture test leaves pinholes in the dark crease at the knee; inside the outline by more than this, a leg is solid.
SOLID_INSIDE = 4


def box_mean(a, r):
    """Mean over a (2r+1) square window, by summed-area table."""
    p = np.pad(a, r + 1, mode="edge").cumsum(0).cumsum(1)
    n = 2 * r + 1
    s = p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n]
    return s[: a.shape[0], : a.shape[1]] / (n * n)


def cut(rgb, box, close=0):
    l, t, r, b = box
    crop = rgb.crop(box)
    g = np.asarray(crop.convert("L")).astype(np.float32)

    # Hatching and engraving are busy; the background and its glow are smooth.
    m = box_mean(g, 4)
    var = box_mean(g * g, 4) - m * m
    busy = (np.sqrt(np.maximum(var, 0)) > 22) | (g > 200)

    mask = Image.fromarray((busy * 255).astype(np.uint8))
    mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))

    # Keep the largest piece: flood each blob and measure it.
    arr = np.asarray(mask) > 0
    best, best_n = None, 0
    seen = np.zeros_like(arr)
    ys, xs = np.nonzero(arr)
    for y, x in zip(ys[::97], xs[::97]):
        if seen[y, x]:
            continue
        probe = Image.fromarray(arr.astype(np.uint8) * 255).copy()
        ImageDraw.floodfill(probe, (int(x), int(y)), 128)
        blob = np.asarray(probe) == 128
        seen |= blob
        if blob.sum() > best_n:
            best, best_n = blob, blob.sum()

    # Fill holes: whatever the border cannot reach is inside.
    outside = Image.fromarray((~best).astype(np.uint8) * 255)
    outside = Image.fromarray(np.pad(np.asarray(outside), 1, constant_values=255)).copy()
    ImageDraw.floodfill(outside, (0, 0), 128)
    solid = np.asarray(outside)[1:-1, 1:-1] != 128
    if close:
        # Close the notches the texture test bites out of flat dark edges, then round the outline off.
        m = Image.fromarray(solid.astype(np.uint8) * 255)
        m = m.filter(ImageFilter.MaxFilter(close)).filter(ImageFilter.MinFilter(close))
        closed = np.asarray(m.filter(ImageFilter.GaussianBlur(close / 3))) > 127
        # Only dark hatching may be added back; a hollow it bridged over the glow stays out.
        solid = solid | (closed & (box_mean(g, 3) < 95))

    # Reach out over the black contour drawn round every part, but not the grey glow past it.
    core = Image.fromarray(solid.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5))
    keep = Image.fromarray(solid.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(9))
    core, keep = np.asarray(core) > 0, np.asarray(keep) > 0
    ink = np.clip((48.0 - g) / 30.0, 0.0, 1.0)
    alpha = np.where(core, 1.0, np.where(keep, ink, 0.0))
    alpha = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))

    out = crop.convert("RGBA")
    out.putalpha(alpha)
    return out.crop(out.getbbox())


def solid(part, inside):
    """The part with every pixel deeper than `inside` within its outline made opaque, its colour as cut."""
    a = np.asarray(part).copy()
    m = Image.fromarray(((a[..., 3] > 100) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    outside = Image.fromarray(np.pad(np.asarray(m), 1, constant_values=0)).copy()
    ImageDraw.floodfill(outside, (0, 0), 128)
    filled = Image.fromarray(((np.asarray(outside)[1:-1, 1:-1] != 128) * 255).astype(np.uint8))
    core = np.asarray(filled.filter(ImageFilter.MinFilter(2 * inside + 1))) > 0
    a[..., 3] = np.where(core, 255, a[..., 3])
    return Image.fromarray(a)


def main():
    from gomez_parts import split_leg
    OUT.mkdir(parents=True, exist_ok=True)
    rgb = Image.open(SOURCE).convert("RGB")
    only = sys.argv[1:] or list(BOXES)
    for name in only:
        part = cut(rgb, BOXES[name])
        if name in KNEES:
            part = solid(part, SOLID_INSIDE)
        part.save(OUT / f"{name}.png")
        print(f"{name:14s} {part.size}")
        if name in KNEES:
            side = name.split("_")[0]
            # Each half keeps the whole leg's frame, so the knee and ankle read the same in both.
            for half, img in zip(("thigh", "shin"), split_leg(part, *KNEES[name])):
                img.save(OUT / f"{side}_{half}.png")


if __name__ == "__main__":
    main()
