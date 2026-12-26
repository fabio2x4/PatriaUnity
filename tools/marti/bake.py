"""Bakes Martí's sheets for this repo with his own heads (heads.py): every row in every look, his riders and the status portrait.

    py -3 tools/marti/bake.py              bakes into Build/marti, checks it, and leaves the game's pictures alone
    py -3 tools/marti/bake.py --install    the same, then puts them in Assets/StreamingAssets/Content

His parts are read from the MonoGame repo (art/marti), the builders from Legacy/tools with photo.py from here over them; neither is
written to. The cells, grips, pads and spans are the ones the sheets have now, so he plays the same: only where a row lies on a page moves.
tools/import_art.py and tools/import_content.py would bring the old heads back: run this with --install after them.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GAME = Path("C:/Users/Fabio/source/repos/pmguanabo2x4")
CONTENT = ROOT / "Assets" / "StreamingAssets" / "Content"
BOX = ROOT / "Build" / "marti"
BAKED = BOX / "PMGuanabo2x4" / "Content"
MAN = "SS003MARTI"
sys.path.insert(0, str(HERE))
import heads  # noqa: E402


def lay_out():
    """The builders' own folders, as they expect them, in Build/marti."""
    if BOX.exists():
        shutil.rmtree(BOX)
    shutil.copytree(ROOT / "Legacy" / "tools", BOX / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(HERE / "photo.py", BOX / "tools" / "sprites" / "photo.py")
    shutil.copytree(GAME / "art" / "marti", BOX / "art" / "marti", ignore=shutil.ignore_patterns("photo"))
    heads.make(GAME / "art" / "marti", BOX / "art" / "marti")
    for folder, pattern in (("Images/Sprites", f"{MAN}*.png"), ("Images/*", "BP176*.png"), ("Rigs", "*.json"), ("Images/Interface", "MN013PORTRAIT.png")):
        for f in CONTENT.glob(f"{folder}/{pattern}"):
            to = BAKED / f.relative_to(CONTENT)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, to)
    #--- What only the builders read of the machete (its sheath) stays in the MonoGame repo.
    shutil.copytree(GAME / "art" / "tool_inputs", BOX / "art" / "tool_inputs", ignore=lambda d, names: [n for n in names if not n.startswith("BP176")])


def run(looks):
    env = dict(os.environ, PATRIA_LIB=str(GAME / "inspections" / "realism" / "lib"), PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    #--- Eight workers in all: eighteen ran the machine out of memory with the game open (2026-12-26). The two photographs share their poses.
    jobs = {n: subprocess.Popen([sys.executable, str(BOX / "tools" / "sprites" / "photo.py"), n, "marti", "--jobs", jobs_], cwd=BOX, env=env,
                                stdout=open(BOX / f"{n}.log", "w"), stderr=subprocess.STDOUT) for n, jobs_ in looks}
    for n, p in jobs.items():
        if p.wait():
            sys.exit(f"{n} failed: see {BOX / f'{n}.log'}")
    if not any(n == "PEN" for n, _ in looks):
        return
    #--- The pen's, baked beside the sheet whose cells it follows, takes its name.
    sprites, rigs = BAKED / "Images" / "Sprites", BAKED / "Rigs"
    for old in list(sprites.glob(f"{MAN}_INK*.png")):
        old.unlink()
    for folder in (sprites, rigs):
        for f in list(folder.glob(f"{MAN}*_PEN*")):
            to = f.with_name(f.name.replace("_PEN", "_INK"))
            if f.suffix == ".json":
                to.write_text(f.read_text(encoding="utf-8").replace("_PEN", "_INK"), encoding="utf-8", newline="\n")
                f.unlink()
            else:
                f.replace(to)


def check():
    """What the code reads of each sheet is what it was, but for where a row lies on a page."""
    fine = True
    for look in ("SEPIA", "ETCHED", "INK"):
        was, now = (json.loads((c / "Rigs" / f"{MAN}_{look}.anim.json").read_text(encoding="utf-8")) for c in (CONTENT, BAKED))
        plain = lambda t: ({k: v for k, v in t.items() if k not in ("Rows", "Pages")},
                           [{k: (v[3:] if k == "Front" else v) for k, v in r.items() if k != "At"} for r in t["Rows"]])
        same = plain(was) == plain(now)
        fine &= same
        print(look, len(now["Rows"]), "rows,", len(now["Pages"]), "pages:", "cells, grips, pads and spans the same" if same else "THE TABLE DIFFERS")
        cut = [l.strip() for l in (BOX / f"{'PEN' if look == 'INK' else 'SEPIA,ETCHED'}.log").read_text().splitlines() if "cut" in l]
        if cut:
            print("  cut:", "; ".join(cut))
    return fine


def install():
    """Only his own files, each under the name it had; a page no sheet names any more goes, with its .meta."""
    done = 0
    for folder, pattern in (("Images/Sprites", f"{MAN}*.png"), ("Rigs", f"{MAN}*.json"), ("Images/Interface", "MN013PORTRAIT.png")):
        names = {f.name for f in (BAKED / folder).glob(pattern)}
        for old in (CONTENT / folder).glob(pattern):
            if old.name not in names:
                old.unlink()
                old.with_name(old.name + ".meta").unlink(missing_ok=True)
                print("gone", old.name)
        for n in sorted(names):
            shutil.copy2(BAKED / folder / n, CONTENT / folder / n)
            done += 1
    print(done, "files installed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--pen", action="store_true", help="bake only the pen's again, over what Build/marti holds")
    ap.add_argument("--baked", action="store_true", help="use what Build/marti holds already")
    args = ap.parse_args()
    if args.pen:
        shutil.copy2(HERE / "photo.py", BOX / "tools" / "sprites" / "photo.py")
        heads.make(GAME / "art" / "marti", BOX / "art" / "marti")
        run([("PEN", "7")])
    elif not args.baked:
        lay_out()
        run([("SEPIA,ETCHED", "5"), ("PEN", "3")])
    if check() and args.install:
        install()
