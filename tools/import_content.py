"""Copy the game's data into Assets/StreamingAssets/Content/: the JSON (levels, rigs, characters, scenes, chapters, items, ...), the
built fonts (MonoGame's .xnb, read as they are) and the audio. The MonoGame repo and its build are only read.
"""
import filecmp
import shutil
import sys
from pathlib import Path

SOURCE = Path("C:/Users/Fabio/source/repos/pmguanabo2x4/PMGuanabo2x4/Content")
BUILT = SOURCE / "bin" / "DesktopGL" / "Content"
ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "Assets" / "StreamingAssets" / "Content"

#--- (source folder, glob, destination below Content)
SETS = [
    (SOURCE, "*.json", "."),
    (SOURCE / "Levels", "*.json", "Levels"),
    (SOURCE / "Rigs", "*.json", "Rigs"),
    (SOURCE / "Characters", "*.json", "Characters"),
    (SOURCE / "Scenes", "*.json", "Scenes"),
    (BUILT / "Fonts", "*.xnb", "Fonts"),
    (SOURCE / "Fonts", "*-OFL.txt", "Fonts"),
    (SOURCE / "Audio", "*.wav", "Audio"),
    (SOURCE / "Audio", "*.WAV", "Audio"),
    (SOURCE / "Audio", "*.mp3", "Audio"),
]


def main() -> int:
    copied = same = 0
    for folder, pattern, dest in SETS:
        for src in folder.glob(pattern):
            dst = CONTENT / dest / src.name
            if dst.exists() and filecmp.cmp(src, dst, shallow=False):
                same += 1
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    print(f"{copied} copied, {same} already the same")
    return 0


if __name__ == "__main__":
    sys.exit(main())
