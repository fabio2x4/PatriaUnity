"""Copy the pictures a slice uses from the MonoGame game into Assets/StreamingAssets/Content/Images/, keeping its folders (Backdrops, Terrain, Props, ...).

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
ART = ROOT / "Assets" / "StreamingAssets" / "Content" / "Images"


def picture_index() -> dict:
    index = {}
    #--- PNG first; a JPG or BMP (13 and 1 in the game) is taken where no PNG has its name.
    for pattern in ("*.png", "*.jpg", "*.bmp"):
        for picture in IMAGES.rglob(pattern):
            if "Unused" not in picture.parts:
                index.setdefault(picture.stem, picture)
    return index


def expand(names: set, index: dict) -> set:
    """The pictures named, plus those a rig prefix names in code (BP860PALOMA gives BP860PALOMAHEAD, ...WING)."""
    picked = {index[n] for n in names if n in index}
    stems = sorted(index)
    for n in names:
        if len(n) >= 6 and n not in index and n[:2].isalpha() and not n.startswith("SS"):
            picked |= {index[s] for s in stems if s.startswith(n)}
    return picked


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


def write_mipmapped() -> None:
    """Images/mipmapped.txt: the pictures Content.mgcb builds with GenerateMipmaps=True, by asset name, for ContentManager."""
    names, current = [], None
    for line in (SOURCE / "Content" / "Content.mgcb").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#begin "):
            current = line[7:].strip()
        elif line.strip() == "/processorParam:GenerateMipmaps=True" and current:
            names.append(current.rsplit(".", 1)[0])
    ART.mkdir(parents=True, exist_ok=True)
    (ART / "mipmapped.txt").write_text("\n".join(sorted(names)) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", default="L2")
    parser.add_argument("--span", nargs=2, type=float, default=[-1e9, 1e9], help="x range of the objects taken; the default is the whole chapter, since its ground is built from all of them")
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
            for literal in re.findall(r'"((?:[^"\\\n]|\\.)*)"', cs.read_text(encoding="utf-8-sig", errors="ignore")):
                names.update(re.findall(r"[A-Za-z0-9_]+", literal))
    picked = expand(names, index)
    #--- Pictures a rig file names, for the rigs among those picked.
    for rig in (SOURCE / "Content" / "Rigs").glob("*.json"):
        if rig.name.split(".")[0] in names or rig.name.split(".")[0] in {p.stem for p in picked}:
            found = set()
            strings_in(json.loads(rig.read_text(encoding="utf-8-sig")), found)
            picked |= expand(found, index)
    backdrop = IMAGES / "Backdrops" / level.get("LevelContentLocation", "")
    picked |= set(backdrop.rglob("*.png")) if backdrop.is_dir() else set()
    picked |= set((IMAGES / "Interface").rglob("*.png"))
    picked |= {p for p in index.values() if p.stem.startswith(args.man)}
    copied = same = 0
    size = 0
    #--- prebuilt.txt names PNGs holding MonoGame's built pixels (PatriaHeadless --pixel-parity DIR --fix); a fresh copy leaves it.
    prebuilt_list = ART / "prebuilt.txt"
    prebuilt = set(prebuilt_list.read_text(encoding="utf-8").split()) if prebuilt_list.exists() else set()
    fresh = set()
    for src in sorted(picked):
        dst = (ART / src.relative_to(IMAGES)).with_suffix(".png")
        size += src.stat().st_size
        if src.suffix.lower() != ".png":
            #--- One decoder for every build: a JPG or BMP goes in as the PNG of its pixels.
            if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
                same += 1
                continue
            from PIL import Image
            dst.parent.mkdir(parents=True, exist_ok=True)
            Image.open(src).convert("RGBA").save(dst)
            fresh.add(dst)
            copied += 1
            continue
        key = "Images/" + dst.relative_to(ART).with_suffix("").as_posix()
        if dst.exists() and (filecmp.cmp(src, dst, shallow=False) or (key in prebuilt and dst.stat().st_mtime >= src.stat().st_mtime)):
            same += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        fresh.add(dst)
        copied += 1
    left = {k for k in prebuilt if (ART / (k[len("Images/"):] + ".png")) not in fresh}
    if left != prebuilt:
        prebuilt_list.write_text("".join(k + "\n" for k in sorted(left)), encoding="utf-8")
        print(f"{len(prebuilt) - len(left)} prebuilt pictures recopied: run PatriaHeadless --pixel-parity <MonoGame xnb Images> --fix")
    by_folder = {}
    for src in picked:
        top = src.relative_to(IMAGES).parts[0]
        by_folder[top] = by_folder.get(top, 0) + 1
    write_mipmapped()
    print(f"{len(picked)} pictures ({size / 2**20:.0f} MB): {copied} copied, {same} already the same")
    print("  " + ", ".join(f"{k} {v}" for k, v in sorted(by_folder.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
