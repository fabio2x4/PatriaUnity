"""Checks a rig change against the code: renders every frame at two body lengths and reports what moved.

The code holds cell coordinates (ledge corner, rope grip, push hands, kick tip...) that the poses reach by IK, so they
hold while every IK target stays in reach. This renders each frame at TALL a and b and reports, per row, how far the
near hand moved, the IK targets out of reach (a clamp moves the point), and ink past the cell's left, top or bottom,
which the bake keeps as the row's Pad as long as it stays inside marti.MARGIN.

    py landmarks.py maceo 1.0 1.1
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np


def measure(who, tall):
    """Runs in a fresh process, since the bones are set from TALL when marti is imported."""
    import marti_poses as poses
    poses.LANDMARKS = True
    poses.TALL = tall
    __import__(who)
    import marti
    clamps = []
    ik = marti.ik

    def counting(root, target, l1, l2, bend):
        if math.dist(root, target) > l1 + l2 - 0.01 + 0.5:
            clamps.append(round(math.dist(root, target) - l1 - l2, 1))
        return ik(root, target, l1, l2, bend)

    marti.ik = counting
    rig = marti.Rig()
    out = {}
    for state, carry, fitted, length, _ in marti.ROWS:
        key = f"{state} {carry or ''}".strip()
        frames = []
        for p in poses.row(state, carry, fitted, length, rig):
            del clamps[:]
            cell, hand = marti.render(rig, p, fitted + marti.REACH)
            a = np.asarray(cell)[..., 3] > 8
            ys, xs = np.nonzero(a)
            d = marti.DENSITY
            frames.append(dict(hand=[round(hand[0], 2), round(hand[1], 2)], clamps=list(clamps),
                               left=round(xs.min() / d - marti.MARGIN, 1), top=round(ys.min() / d - marti.MARGIN, 1),
                               bottom=round((ys.max() + 1) / d - marti.MARGIN, 1)))
        out[key] = frames
    return out


def main():
    who, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    here = Path(__file__).resolve().parent
    runs = {}
    for t in (a, b):
        code = f"import sys, json; sys.path.insert(0, {str(here)!r}); import landmarks; print(json.dumps(landmarks.measure({who!r}, {t})))"
        res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=here)
        if res.returncode:
            sys.exit(res.stderr)
        runs[t] = json.loads(res.stdout.strip().splitlines()[-1])
    print(f"{who}: TALL {a} -> {b}; hand moved (max px), clamped IK targets, ink edges past the cell (left<0, top<0, bottom>160)")
    for key in runs[a]:
        fa, fb = runs[a][key], runs[b][key]
        moved = max(math.dist(x["hand"], y["hand"]) for x, y in zip(fa, fb))
        clamp_a = sum(len(f["clamps"]) for f in fa)
        clamp_b = sum(len(f["clamps"]) for f in fb)
        edge = lambda fs: (min(f["left"] for f in fs), min(f["top"] for f in fs), max(f["bottom"] for f in fs))
        ea, eb = edge(fa), edge(fb)
        if "-v" in sys.argv:
            print("    hands", [round(math.dist(x["hand"], y["hand"]), 1) for x, y in zip(fa, fb)])
        print(f"  {key:16s} hand {moved:5.1f}  clamps {clamp_a:2d} -> {clamp_b:2d}  "
              f"left {ea[0]:5.1f} -> {eb[0]:5.1f}  top {ea[1]:6.1f} -> {eb[1]:6.1f}  bottom {ea[2]:5.1f} -> {eb[2]:5.1f}")


if __name__ == "__main__":
    main()
