"""Copy the pictures a slice uses from the MonoGame game into Assets/Patria/Art/, keeping its folders (Backdrops, Terrain, Props, ...).

What is taken: every picture named in the level's objects within the span, every picture whose name appears as a string in the game's
code (common textures, creature parts, the HUD), the level's backdrop folder, the man's sheets in every look, and the whole Interface
folder. The source is only read. Run again after the MonoGame art changes; files already the same are left alone.
"""
import argparse
import filecmp
import json
import re
import shutil
import sys
from pathlib import Path

SOURCE = Path("C:/Users/Fabio/source/repos/pmguanabo2x4/PMGuanabo2x4")
IMAGES = SOURCE / "Content" / "Images"
ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "Assets" / "Patria" / "Art"


def picture_index() -> dict:
    index = {}
    for png in IMAGES.rglob("*.png"):
        if "Unused" not in png.parts:
            index.setdefault(png.stem, png)
    return index


def strings_in(value, found: set):
    if isinstance(value, str):
        found.add(value)
    elif isinstance(value, list):
        for v in value:
            strings_in(v, found)
    elif isinstance(value, dict):
        for v in value.values():
            strings_in(v, found)


def in_span(obj: dict, a: float, b: float) -> bool:
    pos = obj.get("Position")
    return isinstance(pos, list) and len(pos) >= 1 and a <= pos[0] <= b


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", default="L2")
    parser.add_argument("--span", nargs=2, type=float, default=[7000, 20000])
    parser.add_argument("--man", default="SS003MARTI")
    args = parser.parse_args()
    index = picture_index()
    level = json.loads((SOURCE / "Content" / "Levels" / f"{args.level}.json").read_text(encoding="utf-8-sig"))
    names = set()
    for obj in level.get("WorldObjects", []):
        if in_span(obj, *args.span):
            strings_in(obj, names)
    for key in ("Thresholds", "Lights", "BackGroundList", "Moods"):
        strings_in(level.get(key, []), names)
    for cs in SOURCE.rglob("*.cs"):
        if "obj" not in cs.parts and "bin" not in cs.parts:
            names.update(re.findall(r'"([A-Za-z0-9_]+)"', cs.read_text(encoding="utf-8-sig", errors="ignore")))
    picked = {index[n] for n in names if n in index}
    #--- Pictures a rig file names, for the rigs among those picked.
    for rig in (SOURCE / "Content" / "Rigs").glob("*.json"):
        if rig.name.split(".")[0] in {p.stem for p in picked}:
            found = set()
            strings_in(json.loads(rig.read_text(encoding="utf-8-sig")), found)
            picked |= {index[n] for n in found if n in index}
    backdrop = IMAGES / "Backdrops" / level.get("LevelContentLocation", "")
    picked |= set(backdrop.rglob("*.png")) if backdrop.is_dir() else set()
    picked |= set((IMAGES / "Interface").rglob("*.png"))
    picked |= {p for p in index.values() if p.stem.startswith(args.man)}
    copied = same = 0
    size = 0
    for src in sorted(picked):
        dst = ART / src.relative_to(IMAGES)
        size += src.stat().st_size
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            same += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1
    by_folder = {}
    for src in picked:
        top = src.relative_to(IMAGES).parts[0]
        by_folder[top] = by_folder.get(top, 0) + 1
    print(f"{len(picked)} pictures ({size / 2**20:.0f} MB): {copied} copied, {same} already the same")
    print("  " + ", ".join(f"{k} {v}" for k, v in sorted(by_folder.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
