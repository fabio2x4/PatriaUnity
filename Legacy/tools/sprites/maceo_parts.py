"""Cuts Maceo's cut-out parts out of their sheet (tools/sprites/sources/MaceoParts03.png) into art/maceo."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from gomez_parts import split_leg
from marti_parts import box_mean

ROOT = Path(__file__).resolve().parents[2]
# His third sheet (2026-12-22, "Engraved Revolutionary Soldier Parts Sheet 2"): the torso drawn near profile, heads, arms and legs.
SOURCE = ROOT / "tools" / "sprites" / "sources" / "MaceoParts03.png"
SOURCES = {}
OUT = ROOT / "art" / "maceo"

# Each part's box on the source sheet: left, top, right, bottom.
BOXES = {
    "far_arm": (305, 10, 535, 515),
    "near_arm": (40, 10, 305, 515),
    "far_leg": (560, 0, 780, 560),
    "torso": (1140, 0, 1490, 625),
    "head": (0, 560, 345, 1012),
    "head_speaking": (338, 560, 710, 1012),
    "open_hand": (1330, 795, 1515, 950),
}

# His sheet's ground is a smooth airbrushed glow, dark and bright, and every part is engraved and ringed in black: the ground
# is what a flood from the box's edge reaches through smooth pixels lighter than the ring.
SMOOTH, RING = 3.5, 12

# His legs are drawn whole like Gomez's, split at the knee in the cut leg's own pixels: a point and the normal down the shin.
KNEES = {
    "far_leg": ((100, 258), (0.21, 1)),
}

# The coat has no tail of its own on this sheet: the back panel of the torso's skirt, behind its vent, hangs as one (torso pixels).
TAIL = (150, 412, 240, 622)

# His other leg is drawn locked back at the knee, so both legs are cut from the straighter far one.
NEAR_FROM_FAR = True


def cut(rgb, box):
    crop = rgb.crop(box)
    g = np.asarray(crop.convert("L")).astype(np.float32)
    m = box_mean(g, 1)
    std = np.sqrt(np.maximum(box_mean(g * g, 1) - m * m, 0))
    open_ = (std < SMOOTH) & (g > RING)
    probe = Image.fromarray(np.pad(open_, 1, constant_values=True).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(probe, (0, 0), 128)
    ground = np.asarray(probe)[1:-1, 1:-1] == 128

    # The largest piece that is not ground, its holes filled, its outline eased.
    solid = Image.fromarray((~ground).astype(np.uint8) * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    arr = np.asarray(solid) > 0
    best, best_n, seen = None, 0, np.zeros_like(arr)
    ys, xs = np.nonzero(arr)
    for y, x in zip(ys[::53], xs[::53]):
        if seen[y, x]:
            continue
        probe = Image.fromarray(arr.astype(np.uint8) * 255).copy()
        ImageDraw.floodfill(probe, (int(x), int(y)), 128)
        blob = np.asarray(probe) == 128
        seen |= blob
        if blob.sum() > best_n:
            best, best_n = blob, blob.sum()
    outside = Image.fromarray(np.pad(~best, 1, constant_values=True).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(outside, (0, 0), 128)
    solid = np.asarray(outside)[1:-1, 1:-1] != 128
    alpha = Image.fromarray(solid.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.8))
    out = crop.convert("RGBA")
    out.putalpha(alpha)
    return out.crop(out.getbbox())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheets = {}
    only = sys.argv[1:] or list(BOXES)
    for name in only:
        source = SOURCES.get(name, SOURCE)
        if source not in sheets:
            sheets[source] = Image.open(source).convert("RGB")
        part = cut(sheets[source], BOXES[name])
        part.save(OUT / f"{name}.png")
        print(f"{name:14s} {part.size}")
        if name == "torso":
            part.crop(TAIL).save(OUT / "coat_tail.png")
        if name in KNEES:
            side = name.split("_")[0]
            for half, img in zip(("thigh", "shin"), split_leg(part, *KNEES[name])):
                img.save(OUT / f"{side}_{half}.png")
                if NEAR_FROM_FAR and side == "far":
                    img.save(OUT / f"near_{half}.png")


if __name__ == "__main__":
    main()
