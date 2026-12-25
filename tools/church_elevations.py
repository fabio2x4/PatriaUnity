"""The church's elevations (PLAN.md Step 2, B, decided 2026-12-24): each face of the L2 church drawn flat, straight on, in Fabio's own
strokes, as textures for the 3D faces church3d.py takes.

Nothing is redrawn by hand. church.py's six cards for BP780CHURCHFRONT are run again with W(s, v, t) swapped for a flat lens on one face
((s, v) for a face at constant t, (t, v) for one at constant s). Each op whose points lie on that face is kept, and so are ops built from
such points in picture space (cracks off a point, a bell's outline), as long as they fall on the face. Then the cards are drawn by the
ballpen renderer (Legacy/tools/ballpen/build.py draw(), imported, never run to write) and stacked in BP780's order. Hatch angles come
out level because slant() reads W too, as a wall seen straight on has them.

    py -3 -I tools/church_elevations.py [face ...]     faces as church3d.py names them: t=0.0, s=300.0, ...
writes Assets/StreamingAssets/Content/Church/Elevations/<face>.png and elevations.json (each face's rectangle: picture pixel
(u, v) = (s or t - U0 + MARGIN, V1 - v + MARGIN)). Size is in world pixels at the portal; the PNG has PRINT pixels to each, the same strokes
printed finer (the pen draws at SUPER), since the eye moves and the near faces come close at 4K. Faces can be drawn side by side, a run each.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BALLPEN = ROOT / "Legacy" / "tools" / "ballpen"
CHURCH = ROOT / "Assets" / "StreamingAssets" / "Content" / "Church"
OUT = CHURCH / "Elevations"
SCRATCH = ROOT / "Build" / "elevations"
sys.path.insert(0, str(BALLPEN))
import church  # noqa: E402
import build  # noqa: E402
from countryside import plain  # noqa: E402

CARDS = [("south_wall", 7806), ("front_wall", 7801), ("front_leaf", 7803), ("front_dressed", 7802), ("front_lichen", 7805), ("front_bells", 7804)]
MARGIN = 24
PRINT, SUPER = 2, 4
#--- A point lies on the face within this many pixels: buttress fronts stand 56 out from the wall, so far less than that.
ON = 0.6
_W = church.W


class Pt(list):
    stv = None


def faces():
    doc = json.loads((CHURCH / "church3d.json").read_text(encoding="utf-8"))
    planes = {}
    #--- The wall faces size each plane; the marks lying on a plane that has a face (cornice, merlons, sills) widen it.
    for f in doc["Faces"] + [m for m in doc["Marks"] if m["Key"] != "Along"]:
        p = f["Plane"]
        if f in doc["Marks"] and f"{p['Axis']}={p['At']}" not in planes:
            continue
        if p["Axis"] == "free":
            continue
        key = f"{p['Axis']}={p['At']}"
        #--- Game space back to the building's: X = DOOR_X + t, Y = GROUND - v, Z = s.
        for x, y, z in f["Points"]:
            u = z if p["Axis"] == "t" else x - doc["DoorX"]
            v = doc["Ground"] - y
            box = planes.setdefault(key, [p["Axis"], p["At"], u, u, v, v])
            box[2], box[3], box[4], box[5] = min(box[2], u), max(box[3], u), min(box[4], v), max(box[5], v)
    return planes


def flat(axis, u0, v1):
    def W(s, v, t=0.0):
        u = s if axis == "t" else t
        p = Pt(church.r1([u - u0 + MARGIN, v1 - v + MARGIN]))
        p.stv = (float(s), float(v), float(t))
        return p
    return W


def points_of(op):
    for key in ("Points", "Region", "Along"):
        value = op.get(key)
        if isinstance(value, list) and value and all(isinstance(p, list) for p in value):
            yield from value
    for key in ("At", "Start"):
        value = op.get(key)
        if isinstance(value, list) and len(value) == 2:
            yield value


def home_planes():
    """Each card's own face: the plane most of its marks lie on (south_wall the south wall, the front cards the front)."""
    doc = json.loads((CHURCH / "church3d.json").read_text(encoding="utf-8"))
    counts = {}
    for m in doc["Marks"] + doc["Faces"]:
        p = m["Plane"]
        if p["Axis"] != "free":
            card = counts.setdefault(m["Card"], {})
            key = (p["Axis"], p["At"])
            card[key] = card.get(key, 0) + 1
    return {card: max(c, key=c.get) for card, c in counts.items()}


HOME = home_planes()


def on(p, axis, at):
    return abs(p.stv[2 if axis == "t" else 0] - at) <= ON


def keep(op, axis, at, size, card):
    home = HOME.get(card, ("t", 0.0))
    at_home = home == (axis, at)
    pts = list(points_of(op))
    if not pts:
        return at_home
    tagged = [p for p in pts if isinstance(p, Pt) and p.stv]
    if tagged:
        if not all(on(p, axis, at) for p in tagged):
            return False
        #--- On the corner line the card's own face and this one share: it belongs to the card's face (the lantern by the portal).
        return at_home or home is None or not all(on(p, *home) for p in tagged)
    #--- Built in picture space from a point of its card's face (a bell, a crack): only on that face, where it falls on the card.
    if not at_home:
        return False
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs) >= -MARGIN and min(ys) >= -MARGIN and max(xs) <= size[0] + MARGIN and max(ys) <= size[1] + MARGIN


def elevation(key, axis, at, u0, u1, v0, v1):
    size = [round(u1 - u0) + 2 * MARGIN, round(v1 - v0) + 2 * MARGIN]
    church.W = flat(axis, u0, v1)
    image, kept, dropped = None, 0, 0
    try:
        for name, seed in CARDS:
            card = getattr(church, name)(seed)
            ops = [op for op in card["Ops"] if keep(op, axis, at, size, name)]
            kept += len(ops)
            dropped += len(card["Ops"]) - len(ops)
            if not ops:
                continue
            doc = {k: v for k, v in plain(card).items() if k not in ("Size", "Ops")}
            doc.update({"Size": size, "Print": [size[0] * PRINT, size[1] * PRINT], "Supersample": SUPER, "Ops": plain(ops)})
            part = f"{key.replace('=', '_').replace('.', '_')}_{name}"
            SCRATCH.mkdir(parents=True, exist_ok=True)
            (SCRATCH / f"{part}.json").write_text(json.dumps(doc), encoding="utf-8")
            drawn = build.draw(part, str(SCRATCH))
            image = drawn if image is None else image_over(image, drawn)
    finally:
        church.W = _W
    return image, size, kept, dropped


def image_over(under, over):
    under = under.copy()
    under.alpha_composite(over)
    return under


def main() -> int:
    asked = set(sys.argv[1:])
    planes = faces()
    OUT.mkdir(parents=True, exist_ok=True)
    index_path = CHURCH / "elevations.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    for key, (axis, at, u0, u1, v0, v1) in sorted(planes.items()):
        if asked and key not in asked:
            continue
        started = time.time()
        image, size, kept, dropped = elevation(key, axis, at, u0, u1, v0, v1)
        if image is None:
            print(f"{key}: nothing on it")
            continue
        name = key.replace("=", "_").replace(".", "_")
        image.save(OUT / f"{name}.png")
        index[key] = {"Picture": f"Church/Elevations/{name}", "Axis": axis, "At": at, "U0": u0, "V1": v1, "Margin": MARGIN, "Size": size}
        print(f"{key}: {size[0]}x{size[1]}, {kept} ops kept, {dropped} on other faces, {time.time() - started:.0f} s")
    #--- Only when a face's rectangle changed, so runs side by side do not write over each other.
    text = json.dumps(index, indent=1)
    if not index_path.exists() or index_path.read_text(encoding="utf-8") != text:
        index_path.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
