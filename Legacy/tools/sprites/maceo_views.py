"""Cuts Maceo's front and back views out of his rig sheet (tools/sprites/sources/MaceoRig01.png) into art/maceo: the back of his coat,
a sleeve and fist seen from behind for the ladder and vine (ClimbBack, ClimbVine), and his front coat with its arms, fist, front and
three-quarter heads for the turn (Turn). Writes the points the rig hangs them from into back.json (torso) and front.json.

    py tools/sprites/maceo_views.py      (then back_parts.py maceo for the back of his head)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from back_parts import fill
from maceo_parts import cut

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tools" / "sprites" / "sources" / "MaceoRig01.png"
OUT = ROOT / "art" / "maceo"

# Each piece's box on the rig sheet: left, top, right, bottom.
BOXES = {
    "back_torso": (925, 5, 1270, 500),
    "back_arm": (1255, 170, 1405, 615),
    "back_hand": (1395, 625, 1536, 950),
    "front_torso": (560, 0, 935, 500),
    "front_head": (35, 5, 270, 330),
    "three_head": (290, 5, 530, 330),
}

# In each cut piece's own pixels: what is erased (polygons), then the points the rig reads.
# The back coat's sleeves hang at its sides: off along the line of his body, the epaulettes kept on the shoulders.
BACK_SIDE = [(48, 62), (62, 90), (64, 200), (78, 265), (95, 275), (96, 312), (75, 380), (52, 460), (52, 483)]
PIECES = {
    "back_torso": dict(erase=[[(0, 0), (40, 0), (44, 58)] + BACK_SIDE + [(0, 483)],
                              [(335, 0), (295, 0), (291, 58)] + [(335 - x, y) for x, y in BACK_SIDE] + [(335, 483)]],
                       points=dict(a=(167, 322), b=(167, 15), shoulders=[(80, 98), (255, 98)], hips=[(125, 322), (209, 322)], hem=483)),
    # A sleeve from behind, split at the elbow; the fist under its cuff. Its drawn round shoulder is kept (a straight cut there showed as a
    # hard line with the arm raised) and its epaulette painted over with the sleeve's own cloth (the coat's is on his shoulder).
    "back_arm": dict(mend=[([(48, 62), (80, 4), (122, 8), (118, 30), (84, 72)], (70, 90, 130, 170))],
                     points=dict(shoulder=(96, 58), elbow=(92, 235), wrist=(48, 405))),
    "back_hand": dict(erase=[[(0, 0), (138, 0), (138, 252), (0, 252)]], points=dict(wrist=(100, 256), knuckles=(104, 312))),
    # The front coat keeps its arms; fists go at the cuffs.
    "front_torso": dict(points=dict(neck=(172, 18), hip=(172, 335), cuffs=[(40, 458), (330, 458)])),
    # Each head's collar off, under the coat's own.
    "front_head": dict(erase=[[(0, 252), (60, 246), (112, 257), (165, 246), (224, 238), (224, 325), (0, 325)]],
                       points=dict(neck=(112, 250), crown=(112, 3))),
    "three_head": dict(erase=[[(0, 276), (80, 272), (237, 232), (237, 319), (0, 319)]], points=dict(neck=(165, 255), crown=(165, 3))),
}


def main():
    sheet = Image.open(SOURCE).convert("RGB")
    front = {}
    for name, box in BOXES.items():
        part = cut(sheet, box)
        d = ImageDraw.Draw(part)
        for shape in PIECES[name].get("erase", []):
            d.polygon([tuple(p) for p in shape], fill=(0, 0, 0, 0))
        for shape, box in PIECES[name].get("mend", []):
            #--- Cloth laid over the shape, only where the piece has ink, so its own contour stays.
            mask = Image.new("L", part.size, 0)
            ImageDraw.Draw(mask).polygon([tuple(p) for p in shape], fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(3))
            cloth = np.asarray(fill(part.crop(box), part.size, 31)).astype(np.float64)
            a = np.asarray(part).astype(np.float64)
            solid = a[..., 3] > 128
            #--- In the tone of the cloth round it, and the contour inked again where the painted-over piece reached the edge.
            ring = solid & (np.asarray(mask.filter(ImageFilter.MaxFilter(25))) > 0) & (np.asarray(mask) == 0)
            cloth[..., :3] *= a[ring][:, :3].mean() / max(1.0, cloth[solid][:, :3].mean())
            k = np.asarray(mask).astype(np.float64)[..., None] / 255.0
            a[..., :3] = a[..., :3] * (1 - k) + np.clip(cloth[..., :3], 0, 255) * k
            rim = np.asarray(part.getchannel("A").filter(ImageFilter.MinFilter(9))) < 128
            near = np.asarray(mask.filter(ImageFilter.MaxFilter(9))) > 0
            a[..., :3][rim & solid & near] = (18, 16, 14)
            part = Image.fromarray(a.astype(np.uint8))
        part.save(OUT / f"{name}.png")
        print(f"{name:12s} {part.size}")
        if name != "back_torso":
            front[name] = PIECES[name]["points"]
    back = OUT / "back.json"
    points = json.loads(back.read_text(encoding="utf-8")) if back.exists() else {}
    points["torso"] = PIECES["back_torso"]["points"]
    back.write_text(json.dumps(points, indent=1), encoding="utf-8")
    (OUT / "front.json").write_text(json.dumps(front, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
