"""Cuts Gomez's cut-out parts out of their sheet (tools/sprites/sources/GomezParts01.png) into art/gomez."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from marti_parts import cut

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tools" / "sprites" / "sources" / "GomezParts01.png"
OUT = ROOT / "art" / "gomez"

# Each part's box on the source sheet: left, top, right, bottom.
BOXES = {
    "arm_bare": (50, 20, 255, 495),
    "far_arm": (270, 30, 465, 525),
    "far_leg": (525, 5, 735, 555),
    "coat_tail": (790, 5, 1125, 560),
    "torso": (1125, 0, 1530, 555),
    "head": (15, 555, 345, 975),
    "head_speaking": (365, 555, 690, 975),
    "near_leg": (686, 570, 862, 1010),
    "near_arm": (1095, 570, 1360, 1000),
    "open_hand": (1345, 790, 1536, 935),
}

# His glow is brighter than Marti's and the texture test bites deeper into his flat dark edges.
CLOSE = 15

# His legs are drawn whole, shoe and all; each is split at the knee, in the cut leg's own pixels: a point on the line,
# and the line's normal pointing down the shin. The halves overlap so the thigh, drawn over the shin, hides the seam.
KNEES = {
    "far_leg": ((95, 275), (0.15, 1)),
    "near_leg": ((80, 215), (0.05, 1)),
}
KNEE_OVERLAP = 14

# The coat tail is drawn lighter than the coat it hangs from.
TONE = {"coat_tail": 0.72}


def split_leg(leg, at, normal):
    a = np.asarray(leg).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = (xx - at[0]) * normal[0] + (yy - at[1]) * normal[1]
    thigh, shin = a.copy(), a.copy()
    thigh[..., 3] = np.where(d < KNEE_OVERLAP, thigh[..., 3], 0)
    shin[..., 3] = np.where(d > -KNEE_OVERLAP, shin[..., 3], 0)
    return Image.fromarray(thigh), Image.fromarray(shin)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rgb = Image.open(SOURCE).convert("RGB")
    only = sys.argv[1:] or list(BOXES)
    for name in only:
        part = cut(rgb, BOXES[name], close=CLOSE)
        if name in TONE:
            a = np.asarray(part).astype(np.float32)
            a[..., :3] *= TONE[name]
            part = Image.fromarray(a.astype(np.uint8))
        part.save(OUT / f"{name}.png")
        print(f"{name:14s} {part.size}")
        if name in KNEES:
            side = name.split("_")[0]
            # Each half keeps the whole leg's frame, so the knee and ankle read the same in both.
            for half, img in zip(("thigh", "shin"), split_leg(part, *KNEES[name])):
                img.save(OUT / f"{side}_{half}.png")


if __name__ == "__main__":
    main()
