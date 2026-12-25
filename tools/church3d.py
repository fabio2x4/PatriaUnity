"""The L2 church as 3D faces, taken from church.py's own drawing (Legacy/tools/ballpen, only read and imported, never run to write).

church.py places every stroke of the front and the south wall through W(s, v, t): s along the front toward the camera (far corner
negative), v up from the foot, t east along his way, in pixels at the portal. This swaps W for one whose points remember (s, v, t), runs
the same card functions BP780CHURCHFRONT is drawn from, and keeps each op whose points all came through it:

- every 'wall' op is a face of the masonry (front, tower and its side, drum, espadaña, south wall, buttresses...);
- every other op (openings, stains, coursing, roots...) is kept too, as marks lying on those faces, for elevations (B) later.

Game space: X = DOOR_X + t, Y = GROUND - v (down), Z = s (toward the camera), all in world pixels; at s = 0 that is exact, since the
drawing's camera is normalised there. The camera church.py drew with is written too, so the drawing can be projected back (A).

    py -3 -I tools/church3d.py            writes Assets/StreamingAssets/Content/Church/church3d.json and shots/church3d.obj
"""
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BALLPEN = ROOT / "Legacy" / "tools" / "ballpen"
OUT = ROOT / "Assets" / "StreamingAssets" / "Content" / "Church" / "church3d.json"
OBJ = ROOT / "shots" / "church3d.obj"
sys.path.insert(0, str(BALLPEN))
import church  # noqa: E402

#--- The cards of BP780CHURCHFRONT, in its own order and seeds (church.DRAWINGS).
CARDS = [("south_wall", 7806), ("front_wall", 7801), ("front_leaf", 7803), ("front_dressed", 7802), ("front_lichen", 7805), ("front_bells", 7804)]


class Pt(list):
    """A picture point that remembers where on the building it is."""
    stv = None


_W = church.W


def W3(s, v, t=0.0):
    p = Pt(_W(s, v, t))
    p.stv = (float(s), float(v), float(t))
    return p


def game(stv):
    s, v, t = stv
    return [round(church.DOOR_X + t, 3), round(church.GROUND - v, 3), round(s, 3)]


def plane(points):
    """Which face a polygon lies on: t constant (the front's planes), s constant (the sides and the south wall), else free."""
    ss = {round(p[0], 2) for p in points}
    ts = {round(p[2], 2) for p in points}
    if len(ts) == 1:
        return {"Axis": "t", "At": ts.pop()}
    if len(ss) == 1:
        return {"Axis": "s", "At": ss.pop()}
    return {"Axis": "free", "At": None}


def lists_in(op):
    """Every point list an op carries (points, region, along), with its key."""
    for key in ("Points", "Region", "Along"):
        value = op.get(key)
        if isinstance(value, list) and value and all(isinstance(p, list) for p in value):
            yield key, value


def capture():
    church.W = W3
    faces, marks = [], []
    try:
        for name, seed in CARDS:
            card = getattr(church, name)(seed)
            for index, op in enumerate(card["Ops"]):
                for key, pts in lists_in(op):
                    if not all(isinstance(p, Pt) and p.stv for p in pts):
                        continue
                    stv = [p.stv for p in pts]
                    entry = {"Card": name, "Op": index, "Kind": op.get("Op"), "Key": key,
                             "Plane": plane(stv), "Points": [game(p) for p in stv], "Picture": [list(map(float, p)) for p in pts]}
                    (faces if entry["Kind"] == "wall" and key == "Points" else marks).append(entry)
    finally:
        church.W = _W
    return faces, marks


def camera():
    """church.py's camera in game space: where it stands, its focal length, untilted; its picture's corner in the world."""
    return {"Position": [church.DOOR_X + church.CAM_T, church.GROUND - church.PERSP_EYE, church.PERSP_F],
            "Focal": church.PERSP_F, "Tilt": church.PERSP_TILT, "FrontAt": list(church.FRONT_AT),
            "FrontSize": [church.FRONT_W, church.FRONT_H]}


def check(faces):
    """Each face's points projected through the written camera land where church.py drew them (to a hundredth of a pixel)."""
    worst = 0.0
    for f in faces:
        for (x, y, z), (px, py) in zip(f["Points"], f["Picture"]):
            wx, wy = church.world(z, church.GROUND - y, x - church.DOOR_X)
            worst = max(worst, abs(wx - church.FRONT_AT[0] - px), abs(wy - church.FRONT_AT[1] - py))
    return worst


def write_obj(faces, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# church3d.py: the L2 church's wall faces, game pixels / 100, y up, z toward the camera"]
    n = 0
    for f in faces:
        lines.append(f"g {f['Card']}_{f['Op']}")
        for x, y, z in f["Points"]:
            lines.append(f"v {x / 100:.4f} {-y / 100:.4f} {z / 100:.4f}")
        lines.append("f " + " ".join(str(n + i + 1) for i in range(len(f["Points"]))))
        n += len(f["Points"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    faces, marks = capture()
    worst = check(faces + marks)
    by_plane = {}
    for f in faces:
        key = f"{f['Plane']['Axis']}={f['Plane']['At']}"
        by_plane[key] = by_plane.get(key, 0) + 1
    doc = {"Note": "church3d.py: the church's faces in game space from church.py's own W(s, v, t). X = DOOR_X + t, Y = GROUND - v, Z = s toward the camera.",
           "DoorX": church.DOOR_X, "Ground": church.GROUND, "Camera": camera(), "Faces": faces, "Marks": marks}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    write_obj(faces, OBJ)
    print(f"{len(faces)} wall faces, {len(marks)} marks on them; reprojected within {worst:.3f} px")
    print("  faces by plane: " + ", ".join(f"{k} {v}" for k, v in sorted(by_plane.items())))
    print(f"  {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB), {OBJ.relative_to(ROOT)}")
    return 0 if worst < 0.06 else 1


if __name__ == "__main__":
    sys.exit(main())
