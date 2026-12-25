"""Back-view parts for climbing a ladder facing it (the ClimbBack row): the back of the head and the back of the coat, made from each
man's own profile parts in art/<who> (Fabio, 2026-12-14). Each is built in its profile part's own pixels, so the rig scales it as it
scales the part it comes from: the head's hair, nape skin and collar, its ears set edge on at the sides; the coat's cloth with its
seam, vent and belt. Writes art/<who>/back_head.png, back_torso.png and back.json (the points the rig hangs limbs from).

    py tools/sprites/back_parts.py [marti gomez maceo] [--preview out.png]
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]

# Per man, in his profile parts' own pixels: the head's crown and neck (its SPEC b and a y), skull width from behind, the boxes the
# hair, the nape's skin, the collar's light band and the ear are taken from; the torso's neck and hip y (SPEC b and a), the coat's
# shoulder width and hem below the hip in torso lengths, its cloth box and a belt box (None for none), and his collar's make.
MEN = {
    "marti": dict(crown=8, neck=300, skull=150, hair=(150, 20, 215, 120), skin=(165, 200, 190, 230), band=(120, 235, 190, 260),
                  ear=(120, 135, 160, 200), top=35, hip=350, shoulders=0.72, hem=0.5, cloth=(150, 160, 200, 340), belt=None,
                  collar="shirt"),
    "gomez": dict(crown=10, neck=305, skull=190, hair=(220, 30, 270, 130), skin=(160, 240, 210, 280), band=(150, 265, 230, 285),
                  ear=(170, 135, 220, 210), top=40, hip=430, shoulders=0.72, hem=0.34, cloth=(285, 150, 360, 325),
                  belt=(110, 350, 240, 392), collar="piped"),
    #--- Maceo's coat from behind is drawn on his rig sheet (maceo_views.py): only the back of his head is made here.
    "maceo": dict(crown=8, neck=322, skull=200, hair=(220, 40, 290, 130), skin=(215, 255, 255, 285), band=("torso", (132, 50, 162, 68)),
                  ear=(200, 160, 262, 245), collar="white", drawn=True),
}


def fill(patch, size, seed, overlap=0.35):
    """The patch laid over a canvas of size in tiles that cross-fade where they overlap, each started at a random offset, so no seam
    or repeat reads; transparent parts of the patch give way to the tiles under them."""
    rnd = np.random.default_rng(seed)
    p = np.asarray(patch.convert("RGBA")).astype(np.float64) / 255.0
    #--- Its broad light taken out, the grain kept: a patch lit from one side would band the whole fill.
    blur = np.asarray(patch.convert("RGB").filter(ImageFilter.GaussianBlur(5))).astype(np.float64) / 255.0
    p[..., :3] = np.clip(p[..., :3] / np.maximum(blur, 0.04) * blur.reshape(-1, 3).mean(axis=0), 0.0, 1.0)
    ph, pw = p.shape[:2]
    W, H = size
    acc = np.zeros((H, W, 3))
    wt = np.zeros((H, W))
    ox, oy = max(1, int(pw * overlap)), max(1, int(ph * overlap))
    ramp = lambda n, o: np.minimum(1.0, np.minimum(np.arange(n) + 1, n - np.arange(n)) / o)
    win = ramp(ph, oy)[:, None] * ramp(pw, ox)[None, :]
    spots = [(x + int(rnd.integers(-pw // 3, pw // 3 + 1)), y + int(rnd.integers(-ph // 3, ph // 3 + 1)))
             for y in range(-ph, H + ph // 2, max(2, (ph - oy) // 2)) for x in range(-pw, W + pw // 2, max(2, (pw - ox) // 2))]
    rnd.shuffle(spots)
    for x, y in spots:
        if True:
            x0, y0 = max(0, x), max(0, y)
            x1, y1 = min(W, x + pw), min(H, y + ph)
            if x1 <= x0 or y1 <= y0:
                continue
            sub = p[y0 - y:y1 - y, x0 - x:x1 - x]
            w = win[y0 - y:y1 - y, x0 - x:x1 - x] * sub[..., 3] + 1e-4
            acc[y0:y1, x0:x1] += sub[..., :3] * w[..., None]
            wt[y0:y1, x0:x1] += w
    rgb = acc / wt[..., None]
    return Image.fromarray(np.dstack([np.round(rgb * 255), np.full((H, W), 255)]).astype(np.uint8))


def depth(alpha, steps, width):
    """How far inside the shape each pixel is, 0 at its edge to 1 at `steps` x `width` px in, by repeated erosion."""
    a = Image.fromarray(((alpha > 128) * 255).astype(np.uint8))
    out = np.zeros(alpha.shape)
    for k in range(1, steps + 1):
        a = a.filter(ImageFilter.MinFilter(width | 1))
        out += np.asarray(a) > 128
    return out / steps


def inked(img, contour, shade, light=None):
    """His parts' finish: a black contour `contour` px wide, the cloth darkened toward its edges by up to `shade`, and an optional
    (x, y, r, gain) soft light on it."""
    a = np.asarray(img).astype(np.float64)
    alpha = a[..., 3]
    d = depth(alpha, 6, 7)
    k = 1.0 - shade * (1.0 - d) ** 1.6
    if light:
        x, y, r, gain = light
        yy, xx = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]
        k = k * (1.0 + gain * np.clip(1.0 - np.hypot(xx - x, yy - y) / r, 0.0, 1.0) ** 2)
    a[..., :3] = np.clip(a[..., :3] * k[..., None], 0, 255)
    edge = np.asarray(Image.fromarray(((alpha > 128) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(contour * 2 + 1))) < 128
    a[..., :3][edge & (alpha > 128)] = (18, 16, 14)
    return Image.fromarray(a.astype(np.uint8))


def smooth(points, n=8):
    """A closed outline through the points, rounded (Catmull-Rom), so no corner of the polygon shows."""
    out, k = [], len(points)
    for i in range(k):
        p0, p1, p2, p3 = (np.asarray(points[(i + j) % k], float) for j in (-1, 0, 1, 2))
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    return out


def shape(size, points, fill_img, rounded=True):
    points = smooth(points) if rounded else points
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([tuple(map(float, p)) for p in points], fill=255)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(fill_img, (0, 0), mask)
    return out


def ellipse_pts(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48):
    return [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(a0, a1, n)]


def line(img, pts, width, colour, alpha=255):
    """A stroke over the picture, only where it has ink, as a pen line laid on it."""
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(over).line([tuple(p) for p in pts], fill=colour + (alpha,), width=width, joint="curve")
    over = over.filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(over).copy()
    a[..., 3] = (a[..., 3].astype(np.float64) * (np.asarray(img)[..., 3] / 255.0)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a))


def back_head(who, m):
    """The back of his head as the profile head's pixels: hair over a skull as wide as `skull`, the nape below it, the collar round
    the neck, the ears edge on at either side, at the profile's own crown and neck."""
    src = Image.open(ROOT / "art" / who / "head.png").convert("RGBA")
    crown, neck, W = m["crown"], m["neck"], m["skull"]
    span = neck - crown
    CW, CH = W + 80, neck + int(span * 0.2)
    cx = CW / 2
    hairline = crown + span * 0.74
    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    size = (CW, CH)
    #--- The ears, behind the skull's edge: each the profile ear pressed to a third of its width, the left one mirrored.
    ex0, ey0, ex1, ey1 = m["ear"]
    ear = src.crop(m["ear"])
    oval = Image.new("L", ear.size, 0)
    ImageDraw.Draw(oval).ellipse((ear.width * 0.08, 2, ear.width * 0.92, ear.height - 2), fill=255)
    ear.putalpha(Image.fromarray(np.minimum(np.asarray(ear.getchannel("A")), np.asarray(oval.filter(ImageFilter.GaussianBlur(1))))))
    ear = ear.resize((max(4, int(ear.width * 0.36)), ear.height), Image.LANCZOS)
    ear = inked(ear, 2, 0.25)
    for s in (-1, 1):
        e = ear if s > 0 else ear.transpose(Image.FLIP_LEFT_RIGHT)
        x = int(cx + s * (W / 2 - 4) - (0 if s > 0 else e.width))
        canvas.alpha_composite(e, (x, ey0))
    #--- The nape and the neck, skin, narrowing into the collar.
    skin = fill(src.crop(m["skin"]), size, 11)
    nw = W * 0.27
    nape = [(cx - nw * 1.2, hairline - span * 0.14), (cx + nw * 1.2, hairline - span * 0.14), (cx + nw * 1.05, hairline + span * 0.08),
            (cx + nw, neck + span * 0.05), (cx - nw, neck + span * 0.05), (cx - nw * 1.05, hairline + span * 0.08)]
    canvas.alpha_composite(inked(shape(size, nape, skin), 2, 0.35))
    #--- The skull's hair: round over the crown, drawn in at the jaw, its line at the nape a shallow curve.
    hair = fill(src.crop(m["hair"]), size, 12)
    cy = crown + (W / 2) * 0.98
    pts = ellipse_pts(cx, cy, W / 2, W / 2 * 0.98, math.pi, 2 * math.pi, 40)
    pts += [(cx + W * 0.49, cy + span * 0.12), (cx + W * 0.42, hairline - 6), (cx + W * 0.2, hairline + 4), (cx, hairline + 7),
            (cx - W * 0.2, hairline + 4), (cx - W * 0.42, hairline - 6), (cx - W * 0.49, cy + span * 0.12)]
    canvas.alpha_composite(inked(shape(size, pts, hair), 3, 0.45, (cx - W * 0.15, crown + W * 0.3, W * 0.45, 0.25)))
    #--- The collar round the neck from behind: its band, light, and for a coat collar the cloth under it.
    ctop, cbot = neck - span * 0.13, neck + span * 0.12
    cw0, cw1 = W * 0.36, W * 0.5
    part, box = m["band"] if isinstance(m["band"][0], str) else ("head", m["band"])
    band = fill(Image.open(ROOT / "art" / who / f"{part}.png").convert("RGBA").crop(box), size, 13)
    sag = span * 0.035
    collar = [(cx - cw0, ctop), (cx - cw0 * 0.5, ctop + sag * 0.8), (cx, ctop + sag), (cx + cw0 * 0.5, ctop + sag * 0.8), (cx + cw0, ctop),
              (cx + cw1, cbot), (cx + cw1 * 0.5, cbot + sag * 0.8), (cx, cbot + sag), (cx - cw1 * 0.5, cbot + sag * 0.8), (cx - cw1, cbot)]
    if m["collar"] == "white":
        canvas.alpha_composite(inked(shape(size, collar, band), 3, 0.35))
        y = ctop + span * 0.11
        line(canvas, [(cx - cw0 * 1.1, y), (cx - cw0 * 0.5, y + sag * 0.8), (cx, y + sag), (cx + cw0 * 0.5, y + sag * 0.8), (cx + cw0 * 1.1, y)], 3, (40, 36, 32), 200)
    else:
        cloth = fill(Image.open(ROOT / "art" / who / "torso.png").convert("RGBA").crop(m["cloth"]), size, 14)
        canvas.alpha_composite(inked(shape(size, collar, cloth), 3, 0.4))
        lip = span * (0.035 if m["collar"] == "shirt" else 0.025)
        strip = [(cx - cw0, ctop - lip), (cx, ctop + sag - lip), (cx + cw0, ctop - lip), (cx + cw0 * 1.02, ctop + lip), (cx, ctop + sag + lip), (cx - cw0 * 1.02, ctop + lip)]
        canvas.alpha_composite(inked(shape(size, strip, band), 1, 0.2))
    return canvas, dict(a=[round(cx, 1), neck], b=[round(cx, 1), crown])


def back_torso(who, m):
    """The back of his coat: shoulders `shoulders` torso lengths across, in to the waist, out over the hip to a hem `hem` lengths under
    it; the cloth of his own coat, the seam down its middle, the vent and his belt; the shoulder blades in a softer light."""
    src = Image.open(ROOT / "art" / who / "torso.png").convert("RGBA")
    top, hip = m["top"], m["hip"]
    L = hip - top
    SW = m["shoulders"] * L
    hem = hip + m["hem"] * L
    CW, CH = int(SW + 40), int(hem + 20)
    cx = CW / 2
    size = (CW, CH)
    cloth = fill(src.crop(m["cloth"]), size, 21)
    h = SW / 2
    ys = top + 0.1 * L
    pts = [(cx - h * 0.3, top), (cx, top + 0.01 * L), (cx + h * 0.3, top), (cx + h * 0.72, top + 0.09 * L), (cx + h * 0.96, ys + 0.06 * L),
           (cx + h, ys + 0.12 * L), (cx + h * 0.93, top + 0.42 * L), (cx + h * 0.8, hip - 0.12 * L), (cx + h * 0.86, hip + 0.04 * L),
           (cx + h * 0.95, hem), (cx - h * 0.95, hem), (cx - h * 0.86, hip + 0.04 * L), (cx - h * 0.8, hip - 0.12 * L),
           (cx - h * 0.93, top + 0.42 * L), (cx - h, ys + 0.12 * L), (cx - h * 0.96, ys + 0.06 * L), (cx - h * 0.72, top + 0.09 * L)]
    #--- The hem and the vent's corners stay square: only the shoulders, waist and hip are rounded.
    coat = shape(size, pts, cloth)
    hemline = Image.new("L", size, 0)
    ImageDraw.Draw(hemline).polygon([(cx - h * 0.95, hem), (cx + h * 0.95, hem), (cx + h * 0.9, hip + 0.2 * L), (cx - h * 0.9, hip + 0.2 * L)], fill=255)
    square = Image.new("RGBA", size, (0, 0, 0, 0))
    square.paste(cloth, (0, 0), hemline)
    coat.alpha_composite(square)
    #--- The seam down the back and the vent in the skirt, a fold either side of it; the back's own light on the blades.
    line(coat, [(cx, top + 4), (cx + 1, hip), (cx, hem - 2)], 4, (20, 18, 16), 210)
    line(coat, [(cx + 6, hip + 0.06 * L), (cx + 9, hem - 4)], 3, (30, 28, 26), 120)
    for s in (-1, 1):
        line(coat, [(cx + s * h * 0.55, top + 0.4 * L), (cx + s * h * 0.42, hip - 0.1 * L)], 3, (24, 22, 20), 90)
    if m["belt"]:
        belt = src.crop(m["belt"])
        bh = belt.height
        band = fill(belt, (CW, bh), 22, overlap=0.2)
        mask = Image.new("L", size, 0)
        mask.paste(coat.getchannel("A").crop((0, int(hip - 0.1 * L), CW, int(hip - 0.1 * L) + bh)), (0, int(hip - 0.1 * L)))
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        layer.paste(band, (0, int(hip - 0.1 * L)))
        coat.paste(layer, (0, 0), mask)
    coat = inked(coat, 4, 0.5, (cx - h * 0.35, top + 0.3 * L, h * 0.9, 0.18))
    points = dict(a=[round(cx, 1), hip], b=[round(cx, 1), top],
                  shoulders=[[round(cx - h * 0.78, 1), round(ys + 0.06 * L, 1)], [round(cx + h * 0.78, 1), round(ys + 0.06 * L, 1)]],
                  hips=[[round(cx - h * 0.42, 1), hip], [round(cx + h * 0.42, 1), hip]], hem=round(hem, 1))
    return coat, points


def make(who):
    m = MEN[who]
    head, hp = back_head(who, m)
    out = ROOT / "art" / who
    head.save(out / "back_head.png")
    if m.get("drawn"):
        #--- A drawn back keeps its own picture and points; only the head's are written.
        points = json.loads((out / "back.json").read_text(encoding="utf-8"))
        points["head"] = hp
        (out / "back.json").write_text(json.dumps(points, indent=1), encoding="utf-8")
        print(who, "back_head", head.size)
        return head, Image.open(out / "back_torso.png")
    torso, tp = back_torso(who, m)
    torso.save(out / "back_torso.png")
    (out / "back.json").write_text(json.dumps(dict(head=hp, torso=tp), indent=1), encoding="utf-8")
    print(who, "back_head", head.size, "back_torso", torso.size)
    return head, torso


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("who", nargs="*", default=list(MEN))
    ap.add_argument("--preview")
    args = ap.parse_args()
    made = [make(w) for w in args.who]
    if args.preview:
        W = sum(h.width + t.width + 40 for h, t in made)
        H = max(max(h.height, t.height) for h, t in made)
        c = Image.new("RGBA", (W, H), (214, 205, 186, 255))
        x = 0
        for h, t in made:
            c.alpha_composite(h, (x, 0))
            c.alpha_composite(t, (x + h.width + 10, 0))
            x += h.width + t.width + 40
        c.save(args.preview)
