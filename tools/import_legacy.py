"""Copy the MonoGame game into Legacy/ as a read-only reference, from C:/Users/Fabio/source/repos/pmguanabo2x4 (never written to).

Legacy/ is replaced whole on every run, so nothing is ever edited there; the Unity code under Assets/ is copied out of it and changed there.
Images and audio are not copied here: import_art.py brings only what a slice uses into Assets/.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path("C:/Users/Fabio/source/repos/pmguanabo2x4")
ROOT = Path(__file__).resolve().parent.parent
LEGACY = ROOT / "Legacy"

#--- Folders copied (source relative), and the names never copied inside them.
TREES = ["PMGuanabo2x4", "tools", "PMNGInk", ".claude/skills"]
SKIP_DIRS = {"bin", "obj", "Images", "Audio", "__pycache__", ".venv", "publish"}
SKIP_EXT = {".pyc", ".dll", ".exe", ".pdb", ".cache", ".xnb"}


def wanted(path: Path) -> bool:
    return not (set(path.parts) & SKIP_DIRS) and path.suffix.lower() not in SKIP_EXT


def copy_tree(rel: str) -> int:
    count = 0
    for src in (SOURCE / rel).rglob("*"):
        if src.is_file() and wanted(src.relative_to(SOURCE)):
            dst = LEGACY / src.relative_to(SOURCE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if not SOURCE.is_dir():
        print(f"no source at {SOURCE}")
        return 1
    if LEGACY.exists():
        shutil.rmtree(LEGACY)
    LEGACY.mkdir()
    totals = {rel: copy_tree(rel) for rel in TREES}
    docs = LEGACY / "docs"
    docs.mkdir()
    for md in SOURCE.glob("*.md"):
        shutil.copy2(md, docs / md.name)
    commit = subprocess.run(["git", "-C", str(SOURCE), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(SOURCE), "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
    (LEGACY / "SOURCE.txt").write_text(
        f"Copied from {SOURCE}\nCommit {commit}{' plus uncommitted changes' if dirty else ''}\n", encoding="utf-8")
    for rel, n in totals.items():
        print(f"{n:6} files  {rel}")
    print(f"{len(list(docs.glob('*.md'))):6} docs")
    print(f"source commit {commit[:10]}{' (dirty)' if dirty else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
