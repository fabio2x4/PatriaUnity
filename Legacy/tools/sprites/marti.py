"""Bakes Marti's sheet (SS003MARTI) from his cut-out parts in art/marti, posed per row by the poses in marti_poses.py."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import marti_poses as poses
import pages

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ballpen"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "media"))
import pictures
import machete as MACHETE

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "art" / "marti"
IMAGES = ROOT / "PMGuanabo2x4" / "Content" / "Images"
SHEET = "SS003MARTI"
# The look these rows are drawn in, the end of every file name they are saved under (SS003MARTI_INK): INK is the pen, SEPIA is
# sepia.py's photograph. The levels and the code name only the man, and Services/Sheets/Looks.cs adds the look.
LOOK = "INK"
# The HUD's portrait strip: his Stand row cut to the old icon's 70x142 frames, read by StatusMenu.
PORTRAIT = IMAGES / "Interface" / "MN013PORTRAIT.png"
PORTRAIT_TOP, PORTRAIT_H = 16, 142
# Colour bits rounded off each channel before saving, to keep a big sheet under the repo's file limit (0 keeps all).
ROUND_BITS = 0

# State, carry, frame width, frames, loops: the row order and widths the code was fitted to.
ROWS = [
    ("Walk", None, 90, 12, True), ("Stand", None, 70, 24, True), ("ExertForce", None, 110, 8, False),
    ("Run", None, 100, 16, True), ("Kick", None, 110, 8, False), ("ClimbBack", None, 80, 8, True),
    ("Morph", None, 105, 6, False), ("Jump", None, 80, 10, True), ("Spit", None, 70, 6, False),
    ("TakeHit", None, 65, 6, False), ("OutOfBlood", None, 110, 6, False),
    ("Win", None, 90, 7, False), ("Push", None, 110, 12, True), ("ClimbLedge", None, 126, 7, False),
    ("ClimbRope", None, 80, 8, True), ("SwingRope", None, 116, 8, True), ("Strain", None, 110, 6, True),
    ("Swim", None, 158, 6, True), ("Crouch", None, 110, 7, False), ("LieDown", None, 135, 7, False),
    ("Crawl", None, 110, 8, True), ("Throw", None, 110, 8, False),
    ("Stand", "High", 70, 24, True), ("Walk", "High", 90, 12, True), ("Run", "High", 100, 16, True), ("Jump", "High", 80, 10, True),
    ("Stand", "Arms", 70, 24, True), ("Walk", "Arms", 90, 12, True), ("Run", "Arms", 100, 16, True), ("Jump", "Arms", 80, 10, True),
    ("Slide", None, 140, 6, True), ("PushLow", None, 110, 12, True), ("PushHigh", None, 110, 12, True),
    ("Crouch", "High", 110, 7, False), ("Crawl", "High", 110, 8, True),
    ("Wheel", None, 110, 12, True), ("FenceOver", None, 140, 8, False), ("Tread", None, 90, 12, True),
    ("Embrace", None, 110, 8, False), ("Machete", None, 110, 9, False),
    ("Scratch", None, 70, 20, False), ("Yawn", None, 70, 24, False), ("Stretch", None, 70, 24, False), ("Scuff", None, 70, 20, False),
]
# Rows whose hands are on a ledge, a rope or the water, or that lie him down: what he holds is put away in them (the code's
# HeldStowed). Every other row says where his near hand holds a thing (Grip) and has a Front, his near arm drawn over it.
STOWED = {"ClimbLedge", "ClimbRope", "ClimbBack", "ExertForce", "SwingRope", "Swim", "LieDown", "Wheel", "FenceOver", "Tread", "Embrace",
          "Scratch", "Yawn", "Stretch", "Scuff"}
# True for a man who always carries the machete in its vaina on his far hip, in every row (Maceo and Gomez, Fabio 2026-12-10).
ARMED = False
# A little colour over the grey parts, as dict(dark=rgb, light=rgb, amount=0..1) for tinted(); a part's own "tint" wins; None keeps them as cut.
TINT = None
# A gamma on each part's lightness by sheet, hue and black lines kept: Marti lit nearer Gomez (Fabio 2026-12-15, D1; D2 adds Inks.PlayerLighter).
LIFT = {"SS003MARTI": 1.35}

# Supersampling: parts are posed this many times finer than the sheet's texture pixels, so it must divide by DENSITY.
SS = 6
# Room a row is drawn with past its table width, and the clear columns kept past its widest frame's ink.
REACH, SPARE = 40, 2
# Texture pixels per sheet pixel: the table, the code and every Grip stay in sheet pixels; only the PNG is bigger. 3 since
# 2026-11-24, when sheets went onto pages under the repo's file limit: sharp up to 4K (a 160 cell is ~450 px tall there).
DENSITY = 3
ROW_H = 160
GROUND = 156
# Sheet pixels drawn past the cell's left, top and bottom, so nothing a pose reaches out with is cut; the bake keeps only
# the part with ink, as each row's Pad. The cell, its coordinates and his collider are unchanged by it.
MARGIN = 60

# Bone lengths in sheet pixels, for a man of about 136, long in the leg, grown by poses.TALL; the head keeps its scale.
THIGH, SHIN, TORSO, UPPER = (v * poses.TALL for v in (35.0, 34.0, 42.0, 23.0))
#--- Grown with the body when Marti and Gomez went to Maceo's 1.2 (Fabio, 2026-11-25: bigger, more detailed): 0.08 at 1.1.
# Then a little bigger, so the three heads read alike (Fabio, 2026-12-15, look B); Gómez and Maceo keep their own.
HEAD_SCALE = 0.094
# The head sits back on the neck so his ear is over his shoulder, not out ahead of it.
HEAD_AT = (-1.0, 1.5)
# True for a man whose back of the head takes his face's tint (dark hair, so only the nape's skin takes it).
BACK_FACE = False
# Degrees the head turns clockwise on the neck in every pose, to bring a chin drawn raised down level.
HEAD_TURN = 0.0
# Below the knee, the length over which the shin's back edge eases from the thigh's out to its own calf line.
KNEE_TAPER = 9.0
# Martí's thigh and shin widen, and his shoe's scale (on the shin's) and widen.
LEG_WIDEN = (0.55, 0.7)
SHOE = (0.565, 1.15)

# Source points are in each cut part's own pixels, before any flip; flipped parts face left on the source sheet.
# The torso is drawn three-quarter on, so it is narrowed towards a profile and the arm hangs from mid-depth, not its back.
SPEC = {
    "torso": dict(flip=True, a=(80, 350), b=(88, 35), length=TORSO, widen=0.8,
                  points=dict(neck=(88, 35), shoulder=(116, 88), tail=(118, 262)),
                  erase=[(150, 110, 224, 458), (166, 58, 224, 110)],
                  # The gap between his back and the sleeve drawn on the torso (the sleeve is erased): seen through when the far arm is raised.
                  mend=[(112, 110, 151, 405, 26)]),
    "coat_tail": dict(flip=True, a=(95, 215), b=(140, 450), scale_of="torso", widen=0.8, erase=[(0, 0, 220, 205)]),
    "head": dict(flip=True, a=(140, 300), b=(125, 8), scale=HEAD_SCALE),
    "head_speaking": dict(flip=False, a=(95, 295), b=(100, 8), scale=HEAD_SCALE),
    #--- Each leg is one whole leg split at its drawn knee (marti_parts.KNEES), thigh and shin in one frame. Drawn stout for its
    #--- length, it is narrowed to the old trouser; the shoe keeps the size and shape it had.
    "far_thigh": dict(flip=True, a=(48, 40), b=(68, 175), length=THIGH, widen=LEG_WIDEN[0]),
    "near_thigh": dict(flip=True, a=(99, 40), b=(78, 180), length=THIGH, widen=LEG_WIDEN[0]),
    "far_shin": dict(flip=True, a=(68, 175), b=(85, 352), length=SHIN, widen=LEG_WIDEN[1],
                     split=dict(at=(85, 352), normal=(0, 1)), foot=dict(toe=(5, 405), scale=SHOE[0], widen=SHOE[1])),
    "near_shin": dict(flip=True, a=(78, 180), b=(100, 357), length=SHIN, widen=LEG_WIDEN[1],
                      split=dict(at=(100, 357), normal=(0, 1)), foot=dict(toe=(5, 400), scale=SHOE[0], widen=SHOE[1])),
    "far_arm": dict(flip=True, a=(95, 30), b=(128, 200), length=UPPER,
                    elbow=(128, 200), wrist=(65, 295), knuckles=(45, 345)),
    "near_arm": dict(flip=False, a=(60, 30), b=(78, 205), length=UPPER,
                     elbow=(78, 205), wrist=(148, 298), knuckles=(160, 345)),
    "open_hand": dict(flip=False, a=(20, 75), b=(170, 40), scale_of="near_arm"),
}


def sheet_file():
    return f"{SHEET}_{LOOK}"


# How a picture is opened, mirrored and turned here; sepia.py puts its own in, for pictures that hold which way a surface faces.
def open_part(name):
    return Image.open(PARTS / f"{name}.png").convert("RGBA")


def mirrored(img, mx, resample=Image.BICUBIC):
    """The picture mirrored about the column mx."""
    return img.transform(img.size, Image.AFFINE, (-1, 0, 2 * mx, 0, 1, 0), resample=resample)


def flipped(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def spun(img, deg, center):
    return img.rotate(-deg, center=center, resample=Image.BICUBIC)


def unit(v):
    n = math.hypot(v[0], v[1])
    return (v[0] / n, v[1] / n) if n else (0.0, 0.0)


def angle(v):
    return math.atan2(v[1], v[0])


class Piece:
    """One drawn piece, resampled once to its supersampled size; placed by a pivot and a direction."""

    def __init__(self, image, a, b, scale, widen=1.0):
        k = scale * SS
        w, h = max(1, round(image.width * k * widen)), max(1, round(image.height * k))
        self.image = image.resize((w, h), Image.LANCZOS)
        self.k = (w / image.width, h / image.height)
        self.a = (a[0] * self.k[0], a[1] * self.k[1])
        self.b = (b[0] * self.k[0], b[1] * self.k[1])
        self.rest = angle((self.b[0] - self.a[0], self.b[1] - self.a[1]))
        self.scale = scale

    def matrix(self, at, direction):
        """Source to sheet: rotate the piece's own a->b onto direction and put a at `at` (sheet pixels)."""
        th = angle(direction) - self.rest
        return th, (at[0] * SS, at[1] * SS)

    def to_sheet(self, p_src, at, direction):
        """A point in the unscaled, unflipped-applied source, carried to sheet pixels."""
        th, (ax, ay) = self.matrix(at, direction)
        x, y = p_src[0] * self.k[0] - self.a[0], p_src[1] * self.k[1] - self.a[1]
        c, s = math.cos(th), math.sin(th)
        return ((ax + c * x - s * y) / SS, (ay + s * x + c * y) / SS)

    def layer(self, size, at, direction, stretch=1.0):
        """The piece alone on a clear canvas of `size`, placed; the canvas starts MARGIN left of and above the cell. A stretch under 1
        shortens it along its own a->b line, as a limb turned toward or away from the view."""
        th, (ax, ay) = self.matrix(at, direction)
        ax, ay = ax + MARGIN * SS, ay + MARGIN * SS
        if stretch != 1.0:
            # Sheet = A + R(th) R(rest) diag(stretch, 1) R(-rest) (p - a); inverted for PIL.
            r = self.rest
            cr, sr = math.cos(r), math.sin(r)
            Rr = np.array([[cr, -sr], [sr, cr]])
            M = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]) @ Rr @ np.diag([stretch, 1.0]) @ Rr.T
            Mi = np.linalg.inv(M)
            off = np.array(self.a) - Mi @ np.array([ax, ay])
            return self.image.transform(size, Image.AFFINE, (Mi[0, 0], Mi[0, 1], off[0], Mi[1, 0], Mi[1, 1], off[1]), resample=Image.BICUBIC)
        c, s = math.cos(th), math.sin(th)
        # Inverse map: sheet -> piece.
        ic = self.a[0] - (c * ax + s * ay)
        if_ = self.a[1] - (-s * ax + c * ay)
        return self.image.transform(size, Image.AFFINE, (c, s, ic, -s, c, if_), resample=Image.BICUBIC)

    def draw(self, canvas, at, direction, stretch=1.0):
        canvas.alpha_composite(self.layer(canvas.size, at, direction, stretch))


def load_part(name):
    spec = SPEC[name]
    img = open_part(name)
    w = img.width

    def fx(p):
        return (w - p[0], p[1]) if spec["flip"] else p

    before = np.asarray(img)[..., 3] > 0
    if "erase" in spec:
        d = ImageDraw.Draw(img)
        for shape in spec["erase"]:
            # A box (left, top, right, bottom), or a polygon as a list of points.
            if isinstance(shape[0], (int, float)):
                d.rectangle(tuple(shape), fill=(0, 0, 0, 0))
            else:
                d.polygon([tuple(p) for p in shape], fill=(0, 0, 0, 0))
    if "round" in spec:
        # A square corner the erase left, its top right (before any flip) at x, y, rounded to radius r.
        a = np.asarray(img).copy()
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        for x, y, r in spec["round"]:
            cut = (xx > x - r) & (yy < y + r) & (np.hypot(xx - (x - r), yy - (y + r)) > r)
            a[..., 3] = np.where(cut, 0, a[..., 3])
        img = Image.fromarray(a)
    if "cut_line" in spec:
        #--- Every edge the erase cut through the cloth inked as the drawing's own outline, cut_line source px wide.
        a = np.asarray(img).copy()
        cut = Image.fromarray(((before & (a[..., 3] == 0)) * 255).astype(np.uint8))
        width = spec["cut_line"]
        near = np.asarray(cut.filter(ImageFilter.MaxFilter(2 * width + 1))) > 0
        soft = np.asarray(cut.filter(ImageFilter.GaussianBlur(width * 0.6))).astype(np.float64) / 255.0
        k = np.where(near & (a[..., 3] > 0), np.clip(soft * 3.0, 0.0, 1.0), 0.0)[..., None]
        a[..., :3] = (a[..., :3] * (1.0 - 0.85 * k)).astype(np.uint8)
        img = Image.fromarray(a)
    if "mend" in spec:
        # Holes in the cloth inside a box filled column by column with the cloth dx to their left, so no ground shows through.
        a = np.asarray(img).copy()
        for l, t, r, b, dx in spec["mend"]:
            for x in range(l, r):
                hole = a[t:b, x, 3] < 250
                a[t:b, x][hole] = a[t:b, x - dx][hole]
        img = Image.fromarray(a)
    if "turn" in spec:
        img = turned(img, **spec["turn"])
    tint = spec.get("tint", TINT)
    if tint:
        img = tinted(img, **tint)
    img = lifted(img)
    if spec["flip"]:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img, fx


def turned(img, front, toward, edge, keep=(), smooth=31):
    """A part drawn three-quarter on, turned toward profile about its upright axis with no new drawing: in each row the far
    side (from its edge to the `front` line, as the buttons) is foreshortened and the near side spread to keep the row's
    breadth, by u -> u**p over the row's span to `edge`, p putting the front line `toward` of the way to the far edge. The
    spans are eased over `smooth` rows, so a row that reaches further (an epaulette) does not shear its neighbours; each
    (x, y, r) in keep, as a collar star, is carried whole to where its centre goes instead of spread with the cloth. The
    joints (pivots, points) stay: they are inside the body, not on its face."""
    a = np.asarray(img).astype(np.float64)
    out = a.copy()
    h, w = a.shape[:2]
    x = np.arange(w, dtype=np.float64)
    spans = {}
    for y in range(h):
        xs = np.nonzero(a[y, :edge + 1, 3] > 64)[0]
        if len(xs) >= 4 and xs.min() < front - 2:
            spans[y] = (float(xs.min()), float(min(edge, xs.max())))
    if not spans:
        return img
    rows = np.array(sorted(spans))
    lo, hi = np.array([spans[y][0] for y in rows]), np.array([spans[y][1] for y in rows])

    def eased(v, pick):
        """The furthest reach within half the window each side, then its mean: never inside a row's own ink."""
        k = smooth // 2
        far = np.array([pick(v[max(0, i - k):i + k + 1]) for i in range(len(v))])
        return np.array([far[max(0, i - k):i + k + 1].mean() for i in range(len(v))])

    lo, hi = np.minimum(eased(lo, np.min), lo), np.maximum(eased(hi, np.max), hi)
    maps = {}
    for y, L, R in zip(rows, lo, hi):
        uf = (front - L) / (R - L)
        if not 0.0 < uf < 1.0:
            continue
        p = math.log(uf * (1 - toward)) / math.log(uf)
        maps[y] = (L, R, p)
        sx = L + (R - L) * np.clip((x - L) / (R - L), 0.0, 1.0) ** (1 / p)
        inside = (x >= L) & (x <= R)
        for c in range(4):
            out[y, :, c] = np.where(inside, np.interp(sx, x, a[y, :, c]), a[y, :, c])
    for kx, ky, r in keep:
        L, R, p = maps[round(ky)]
        shift = L + (R - L) * ((kx - L) / (R - L)) ** p - kx
        yy, xx = np.mgrid[0:h, 0:w]
        #--- The drawing as it was, moved by shift, inside a disc feathered over its last 3 px.
        sx = np.clip(np.round(xx - shift).astype(int), 0, w - 1)
        moved = a[yy, sx]
        m = np.clip((r - np.hypot(xx - kx - shift, yy - ky)) / 3.0, 0.0, 1.0)[..., None]
        out = out * (1 - m) + moved * m
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


def tinted(img, dark, light, amount):
    """A little colour on a grey part, its alpha and lightness kept: the darks toward `dark` (cloth), the lights toward `light` (skin),
    pure black and white left alone."""
    a = np.asarray(img).astype(np.float64) / 255.0
    rgb = a[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    hue = lambda c: np.array(c, dtype=np.float64) / (np.array(c) @ np.array([0.299, 0.587, 0.114]))
    k = np.clip((lum - 0.3) / 0.45, 0.0, 1.0)[..., None]
    k = k * k * (3 - 2 * k)
    tone = (1 - k) * hue(dark) + k * hue(light)
    colour = np.clip(lum[..., None] * tone, 0.0, 1.0)
    weight = (amount * (1.0 - lum ** 8) * np.clip(lum * 6, 0.0, 1.0))[..., None]
    a[..., :3] = rgb + (colour - rgb) * weight
    return Image.fromarray(np.round(a * 255).astype(np.uint8))


def lifted(img):
    """A part lit by its sheet's LIFT, a gamma on lightness: its mid-tones come up, its hue, black lines and alpha stay."""
    g = LIFT.get(SHEET)
    if not g:
        return img
    a = np.asarray(img).astype(np.float64) / 255.0
    lum = np.maximum(a[..., :3] @ np.array([0.299, 0.587, 0.114]), 1e-6)
    a[..., :3] = np.clip(a[..., :3] * (lum ** (1.0 / g) / lum)[..., None], 0.0, 1.0)
    return Image.fromarray(np.round(a * 255).astype(np.uint8))


def flare(img, a, b, keys, about=0.0):
    """Widens each row about the a-b line moved by about, by a factor eased between keys of (source row, factor) and held
    past the end ones; returns the image and the map that carries a source point onto it."""
    w, h = img.size
    pad = math.ceil(w * (max(f for _, f in keys) - 1.0)) + 2

    def axis(y):
        return a[0] + about + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])

    def k(y):
        if y <= keys[0][0]:
            return keys[0][1]
        for (y0, f0), (y1, f1) in zip(keys, keys[1:]):
            if y <= y1:
                return f0 + (f1 - f0) * (0.5 - 0.5 * math.cos(math.pi * (y - y0) / (y1 - y0)))
        return keys[-1][1]

    out = Image.new("RGBA", (w + 2 * pad, h), (0, 0, 0, 0))
    for y in range(h):
        f, ax = k(y), axis(y)
        row = img.crop((0, y, w, y + 1))
        if f != 1.0:
            row = row.resize((round(w * f), 1), Image.LANCZOS)
        out.paste(row, (round(ax + pad - ax * f), y))

    def warp(p):
        return (axis(p[1]) + pad + (p[0] - axis(p[1])) * k(p[1]), p[1])

    return out, warp


class Rig:
    def __init__(self):
        self.thigh, self.shin, self.upper = THIGH, SHIN, UPPER
        self.pieces, self.points = {}, {}
        scales = {}
        for name in ["torso", "near_arm", "far_arm", "far_thigh", "near_thigh", "far_shin", "near_shin",
                     "head", "head_speaking", "coat_tail", "open_hand"]:
            spec = SPEC[name]
            img, fx = load_part(name)
            a, b = fx(spec["a"]), fx(spec["b"])
            if "length" in spec:
                scale = spec["length"] / math.dist(a, b)
            elif "scale_of" in spec:
                scale = scales[spec["scale_of"]]
            else:
                scale = spec["scale"]
            scales[name] = scale
            self.points[name] = {k: fx(v) for k, v in spec.get("points", {}).items()}
            if "flare" in spec:
                # About is a source x, before any flip, that the widening keeps still.
                about = spec["flare"].get("about")
                shift = fx((about, a[1]))[0] - a[0] if about is not None else 0.0
                img, warp = flare(img, a, b, spec["flare"]["keys"], shift)
                a, b = warp(a), warp(b)
                # Points named in keeps stay put, such as a shoulder, so the arm hangs back from a chest grown forward.
                keeps = spec["flare"].get("keeps", ())
                self.points[name] = {k: v if k in keeps else warp(v) for k, v in self.points[name].items()}

            if name.endswith("_arm"):
                self.split_arm(name, img, fx, scale)
            elif name.endswith("_shin"):
                self.split_shin(name, img, fx, scale)
            else:
                self.pieces[name] = Piece(img, a, b, scale, spec.get("widen", 1.0))
                self.points[name]["a"] = a
        self.machete()
        self.load_back(scales)
        self.load_front(scales)

    def load_back(self, scales):
        """The back of his head and coat (back_parts.py), for the rows that show his back: at the head's scale and the torso's length."""
        self.back = None
        spec = PARTS / "back.json"
        if not spec.exists():
            return
        points = json.loads(spec.read_text(encoding="utf-8"))
        h, t = points["head"], points["torso"]
        head = open_part("back_head")
        torso = open_part("back_torso")
        #--- The head is left as cut, unless BACK_FACE: a face's tint would turn white hair to skin.
        torso = lifted(tinted(torso, **TINT) if TINT else torso)
        if BACK_FACE and SPEC["head"].get("tint"):
            head = lifted(tinted(head, **SPEC["head"]["tint"]))
        self.pieces["back_head"] = Piece(head, h["a"], h["b"], scales["head"])
        self.pieces["back_torso"] = Piece(torso, t["a"], t["b"], TORSO / math.dist(t["a"], t["b"]))
        piece = self.pieces["back_torso"]
        at, up = (0.0, 0.0), (0.0, -1.0)
        self.back = dict(neck=piece.to_sheet(t["b"], at, up), shoulders=[piece.to_sheet(p, at, up) for p in t["shoulders"]],
                         hips=[piece.to_sheet(p, at, up) for p in t["hips"]])
        self.back["shoulder_up"] = self.back["shoulders"][1][1]
        #--- A sleeve and fist drawn from behind (maceo_views.py), for the arms; without them the profile arm is shortened.
        if not (PARTS / "back_arm.png").exists():
            return
        views = json.loads((PARTS / "front.json").read_text(encoding="utf-8"))
        arm, hand = views["back_arm"], views["back_hand"]
        sh, el, wr = arm["shoulder"], arm["elbow"], arm["wrist"]
        img = open_part("back_arm")
        img = lifted(tinted(img, **TINT) if TINT else img)
        scale = UPPER / math.dist(sh, el)
        upper, fore = halves(img, el, np.subtract(unit(np.subtract(wr, el)), unit(np.subtract(sh, el))), margin=10)
        widen = SPEC["near_arm"].get("widen", 1.0)
        self.pieces["back_arm_upper"] = Piece(upper, sh, el, scale, widen)
        self.pieces["back_arm_fore"] = Piece(fore, el, wr, scale, widen)
        fist = open_part("back_hand")
        face = SPEC["head"].get("tint")
        fist = lifted(tinted(fist, **face) if face else fist)
        self.pieces["back_hand"] = Piece(fist, hand["wrist"], hand["knuckles"], scale, widen)
        self.back["fore"] = math.dist(el, wr) * scale
        self.back["hand"] = math.dist(hand["wrist"], hand["knuckles"]) * scale

    def load_front(self, scales):
        """His front coat with its arms, a fist for each cuff and his front and three-quarter heads (maceo_views.py), for the Turn row:
        the coat at the torso's length, the heads at the profile head's crown-to-neck."""
        self.front = None
        spec = PARTS / "front.json"
        if not spec.exists() or "front_torso" not in json.loads(spec.read_text(encoding="utf-8")):
            return
        points = json.loads(spec.read_text(encoding="utf-8"))
        t = points["front_torso"]
        torso = open_part("front_torso")
        self.front = dict(torso=lifted(tinted(torso, **TINT) if TINT else torso), points=t, scale=TORSO / math.dist(t["neck"], t["hip"]))
        face = SPEC["head"].get("tint")
        head = SPEC["head"]
        crown_to_neck = math.dist(head["a"], head["b"]) * scales["head"]
        for name in ("front_head", "three_head"):
            p = points[name]
            img = open_part(name)
            img = lifted(tinted(img, **face) if face else img)
            neck, crown = p["neck"], p["crown"]
            if name == "three_head":
                #--- Drawn looking left; the row faces right.
                img = flipped(img)
                neck, crown = (img.width - neck[0], neck[1]), (img.width - crown[0], crown[1])
            self.pieces[name] = Piece(img, neck, crown, crown_to_neck / math.dist(neck, crown))
        h = points["back_hand"]
        fist = open_part("back_hand")
        self.front["fist"] = (lifted(tinted(fist, **face) if face else fist), h["wrist"], h["knuckles"])

    def low(self, name, at, direction):
        """The lowest ink of one piece placed so, in sheet pixels."""
        layer = self.pieces[name].layer(((MARGIN * 2 + 200) * SS, (MARGIN * 2 + ROW_H) * SS), at, direction)
        return layer.getbbox()[3] / SS - MARGIN

    def machete(self):
        """The machete and its vaina, full and empty (tools/ballpen/machete.py), one frame for all three so they swap in place."""
        scale = MACHETE.GRIP_TO_TIP / math.dist(MACHETE.MACHETE_GRIP, MACHETE.TIP)
        for key, name, a in (("machete", "BP1760MACHETE", MACHETE.MACHETE_GRIP), ("vaina_full", "BP1761VAINA", MACHETE.VAINA_MOUTH),
                             ("vaina_empty", "BP1762VAINAEMPTY", MACHETE.VAINA_MOUTH)):
            img = Image.open(pictures.path(name)).convert("RGBA")
            self.pieces[key] = Piece(img, a, (MACHETE.TIP[0], a[1]), scale)

    def split_arm(self, name, img, fx, scale):
        spec = SPEC[name]
        sh, el, wr, kn = fx(spec["a"]), fx(spec["elbow"]), fx(spec["wrist"]), fx(spec["knuckles"])
        n = np.subtract(unit(np.subtract(wr, el)), unit(np.subtract(sh, el)))
        upper, fore = halves(img, el, n, margin=10)
        widen = spec.get("widen", 1.0)
        self.pieces[name + "_upper"] = Piece(upper, sh, el, scale, widen)
        # A forearm and hand drawn big for its arm are shrunk on their own, from the elbow.
        fs = scale * spec.get("fore_scale", 1.0)
        self.pieces[name + "_fore"] = Piece(fore, el, wr, fs, widen)
        self.points[name] = dict(knuckles=kn, wrist=wr, elbow=el)
        self.fore_length = getattr(self, "fore_length", {})
        self.fore_length[name] = math.dist(el, wr) * fs
        self.hand_reach = getattr(self, "hand_reach", {})
        self.hand_reach[name] = math.dist(el, kn) * fs

    def split_shin(self, name, img, fx, scale):
        spec = SPEC[name]
        kn, an = fx(spec["a"]), fx(spec["b"])
        toe = fx(spec["foot"]["toe"])
        shin, foot = halves(img, an, (0, 1), margin=6)
        widen = spec.get("widen", 1.0)
        # A shoe drawn big for its leg is shrunk on its own, about the ankle.
        fs = scale * spec["foot"].get("scale", 1.0)
        self.pieces[name] = Piece(shin, kn, an, scale, widen)
        self.pieces[name.replace("shin", "foot")] = Piece(foot, an, toe, fs, spec["foot"].get("widen", widen))
        sole = np.nonzero(np.asarray(img)[..., 3] > 128)[0].max()
        self.sole = getattr(self, "sole", {})
        self.sole[name] = (sole - an[1]) * fs
        self.foot_dir = getattr(self, "foot_dir", {})
        self.foot_dir[name] = unit(np.subtract(toe, an))
        self.foot_len = getattr(self, "foot_len", {})
        self.foot_len[name] = math.dist(toe, an) * fs


def halves(img, at, normal, margin):
    """Splits a piece along a line: the part behind the line, and the part past it, each with an overlap."""
    a = np.asarray(img).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = ((xx - at[0]) * normal[0] + (yy - at[1]) * normal[1]).astype(np.float64)
    d /= max(1e-6, math.hypot(*normal))
    first, second = a.copy(), a.copy()
    first[..., 3] = np.where(d < margin, first[..., 3], 0)
    second[..., 3] = np.where(d > -margin, second[..., 3], 0)
    return Image.fromarray(first), Image.fromarray(second)


def ik(root, target, l1, l2, bend):
    """Two bones from root reaching for target; bend +1 puts the middle joint forward (+x), -1 back."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.01))
    base = math.atan2(dy, dx)
    cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    off = math.acos(cos_a)
    # In y-down coordinates, subtracting the offset from a downward bone swings the joint to +x.
    a1 = base - off if bend > 0 else base + off
    mid = (root[0] + l1 * math.cos(a1), root[1] + l1 * math.sin(a1))
    return mid


def down(deg):
    """A bone direction from an angle off straight down; positive swings it forward (+x)."""
    r = math.radians(deg)
    return (math.sin(r), math.cos(r))


# Points along his near hand a pose may hold a thing at, from the wrist (0) to the knuckles (1): through the middle of the
# closed fist, as a torch's shaft; or just out past the knuckles, so a stone shows from under his fingers.
HOLDS = {"fist": 0.62, "past": 1.25}


# Seen from behind, the profile trouser pressed to this share of its depth about its own line, and the shoe drawn from its heel; None
# keeps the profile leg and shoe (Martí, Gómez). The heel's breadth is the profile heel's length behind the ankle, twice, times BACK_HEEL.
BACK_LEGS = None
BACK_HEEL = 0.8
BACK_HEM = 3.0
HEEL_INK = (18, 16, 14)


# Where a climbing elbow points from behind (x out, y down, z into the view): forward to the rungs and a little out and down.
ELBOW_POLE = (0.35, 0.25, 0.9)


def reach_back(sh, hand, l1, l2, fist):
    """His arm from the shoulder to a hand closed on a rung poses.RUNG_DEPTH in front of it, the elbow toward ELBOW_POLE: the wrist
    and elbow on the screen, and the upper arm's and forearm's shown share of their lengths."""
    root = np.array([sh[0], sh[1], 0.0])
    grip = np.array([hand[0], hand[1], poses.RUNG_DEPTH])
    #--- The fist rises from the wrist straight up the rung's face, so the wrist is under the hand.
    target = grip + np.array([0.0, fist, 0.0])
    v = target - root
    d = min(np.linalg.norm(v), (l1 + l2) * 0.999)
    axis = v / max(1e-6, np.linalg.norm(v))
    target = root + axis * d
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pole = np.array(ELBOW_POLE)
    pole = pole - pole.dot(axis) * axis
    pole /= max(1e-6, np.linalg.norm(pole))
    elbow = root + axis * a + pole * h
    s1 = math.hypot(*(elbow - root)[:2]) / l1
    s2 = math.hypot(*(target - elbow)[:2]) / l2
    return (float(target[0]), float(target[1])), (float(elbow[0]), float(elbow[1])), s1, s2


def heel_shoe(rig):
    """His shoe from behind: the profile shoe's heel, from the ankle back, beside its own mirror, so the back of the shoe stands
    square under the trouser with no toe out to either side (Maceo, 2026-12-22: the toes stood out as peaks)."""
    if "heel_shoe" in rig.pieces:
        return rig.pieces["heel_shoe"]
    foot = rig.pieces["near_foot"]
    img = foot.image
    ax, ay = foot.a
    #--- The heel is on the side away from the toe.
    if foot.b[0] < ax:
        img = flipped(img)
        ax = img.width - ax
    heel = np.asarray(img)[:, :int(round(ax))]
    #--- From the first column the shoe fills a good share of: a stray sliver drawn off its heel would stand out at both sides.
    solid = heel[..., 3] > 128
    cols = np.nonzero(solid.sum(axis=0) >= 0.25 * solid.any(axis=1).sum())[0]
    heel = heel[:, cols.min():].copy()
    heel[..., 3][:, :2] = heel[..., 3][:, :2] // 2
    both = np.concatenate([heel, np.asarray(flipped(Image.fromarray(heel)))], axis=1)
    #--- Its counter carried up under the trouser by BACK_HEM, its top rows repeated, so no gap shows between hem and shoe.
    top = np.nonzero((both[..., 3] > 128).any(axis=1))[0].min()
    lift = int(round(BACK_HEM * SS))
    band = both[top + 2:top + 2 + lift]
    both = np.concatenate([both[:top + 2 - lift], band[::-1], both[top + 2:]], axis=0) if top + 2 >= lift else both
    pic = Image.fromarray(both)
    pic = pic.resize((max(2, round(pic.width * BACK_HEEL)), pic.height), Image.LANCZOS)
    #--- Its outline one rounded shape: the sole's tips, mirrored, stood out at both lower corners.
    box = pic.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    w, h = box[2] - box[0], box[3] - box[1]
    mask = Image.new("L", pic.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((box[0] + w * 0.04, box[1] - h, box[2] - w * 0.04, box[3] - 1), radius=w * 0.3, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(SS * 0.4))
    a = np.asarray(pic).copy()
    a[..., 3] = (a[..., 3].astype(np.float64) * np.asarray(mask) / 255.0).astype(np.uint8)
    #--- The cut through the shoe's sides inked as his contour.
    rim = (np.asarray(mask) < 250) & (np.asarray(mask) > 5) & (a[..., 3] > 40)
    if HEEL_INK:
        a[..., :3][rim] = HEEL_INK
    pic = Image.fromarray(a)
    piece = Piece(pic, (pic.width / 2, ay), (pic.width / 2, ay + 10), 1.0 / SS)
    rig.pieces["heel_shoe"] = piece
    return piece


def render_back(rig, pose, width):
    """A pose seen from behind (pose "back"): his limbs on the side nearer the right edge drawn as the near ones, those on the left
    the same mirrored about his middle; legs and arms, then the back of the coat over their roots, then the back of the head. A limb
    bent toward the rungs ahead of him shows shortened, not bent to the side. Returns the cell and his right hand."""
    size = ((MARGIN + width) * SS, (MARGIN + ROW_H + MARGIN) * SS)
    hip = pose["hip"]
    cx = hip[0]
    up = (0.0, -1.0)
    torso = rig.pieces["back_torso"]
    shoulders = [(hip[0] + p[0], hip[1] + p[1]) for p in rig.back["shoulders"]]
    hips = [(hip[0] + p[0], hip[1] + p[1]) for p in rig.back["hips"]]
    neck = (hip[0] + rig.back["neck"][0], hip[1] + rig.back["neck"][1])
    reach = rig.hand_reach["near_arm"]
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))

    def bend(root, target, l1, l2):
        """Two bones from root toward target, the joint bent into the view: how far down the first reaches on the screen."""
        d = target[1] - root[1]
        depth = poses.RUNG_DEPTH
        full = math.hypot(d, depth)
        if full >= l1 + l2:
            return d * l1 / (l1 + l2)
        cos_a = max(-1.0, min(1.0, (l1 * l1 + full * full - l2 * l2) / (2 * l1 * full)))
        a = math.atan2(depth, d) + math.acos(cos_a)
        return l1 * math.cos(a)

    def limbs(side):
        """One side's leg and arm on their own layer, worked out on the right and mirrored for the left."""
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        m = (lambda p: (2 * cx - p[0], p[1])) if side == 0 else (lambda p: p)
        h, ft = m(hips[side]), m(pose["feet"][side])
        sh, hand = m(shoulders[side]), m(pose["hands"][side])
        #--- The leg: the thigh's share of the drop shortened by the knee turned toward the rungs, the shin down to the foot.
        knee_y = h[1] + max(2.0, bend(h, ft, rig.thigh, rig.shin))
        knee = (lerp(h[0], ft[0], 0.45), knee_y)
        thigh, shin, foot = rig.pieces["near_thigh"], rig.pieces["near_shin"], rig.pieces["near_foot"]
        if BACK_LEGS:
            #--- The trouser pressed about its own line to a leg's breadth from behind, over the shoe seen from its heel.
            heel_shoe(rig).draw(layer, ft, (0.0, 1.0))
            leg = Image.new("RGBA", size, (0, 0, 0, 0))
            shin.draw(leg, knee, np.subtract(ft, knee), max(0.2, math.dist(knee, ft) / rig.shin))
            thigh.draw(leg, h, np.subtract(knee, h), max(0.12, math.dist(h, knee) / rig.thigh))
            #--- The shin's lowest rows hold the profile shoe's laced instep, which stood out past the hem as a spike: the trouser
            #--- ends BACK_HEM over the ankle, on the heel's top.
            la = np.asarray(leg).copy()
            rows = (np.arange(size[1]) / SS - MARGIN)[:, None]
            la[..., 3] = (la[..., 3] * np.clip((ft[1] - BACK_HEM - rows) * SS / 2.0, 0.0, 1.0)).astype(np.uint8)
            leg = Image.fromarray(la)
            lx = (lerp(h[0], ft[0], 0.5) + MARGIN) * SS
            layer.alpha_composite(leg.transform(size, Image.AFFINE, (1 / BACK_LEGS, 0, lx - lx / BACK_LEGS, 0, 1, 0), resample=Image.BICUBIC))
        else:
            shin.draw(layer, knee, np.subtract(ft, knee), max(0.2, math.dist(knee, ft) / rig.shin))
            foot.draw(layer, ft, (1.0, 0.25), 0.4)
            thigh.draw(layer, h, np.subtract(knee, h), max(0.12, math.dist(h, knee) / rig.thigh))
        #--- The arm: the elbow bent down and a little out, into the view, so a bone turned toward or away from it shows shortened.
        if "back_arm_upper" in rig.pieces:
            #--- His sleeve drawn from behind: the forearm shortened to reach the wrist, the fist on past it to the hold.
            fore, fist = rig.back["fore"], rig.back["hand"]
            if BACK_LEGS:
                #--- Worked out in depth, the hand on a rung RUNG_DEPTH in front of the shoulder and the elbow out, down and back, so
                #--- each bone shows its own length shortened by how far it turns into the view.
                wrist, elbow, s1, s2 = reach_back(sh, hand, rig.upper, fore, fist * HOLDS["fist"])
                u = unit(np.subtract(hand, wrist))
            else:
                d = math.dist(sh, hand)
                fold = math.sqrt(max(0.0, ((rig.upper + fore + fist) / 2) ** 2 - (d / 2) ** 2))
                elbow = (lerp(sh[0], hand[0], 0.5) + fold * 0.35, lerp(sh[1], hand[1], 0.5) + fold * 0.45)
                u = unit(np.subtract(hand, elbow))
                wrist = np.subtract(hand, np.multiply(u, fist))
                s1, s2 = math.dist(sh, elbow) / rig.upper, math.dist(elbow, wrist) / fore
            #--- The forearm goes in toward the rungs, so the upper arm is over it; the elbow's outside is one round, as a bent knee's.
            upper = rig.pieces["back_arm_upper"]
            ua = np.asarray(upper.layer(size, sh, np.subtract(elbow, sh), min(1.0, max(0.3, s1)))).copy()
            fa = np.asarray(rig.pieces["back_arm_fore"].layer(size, elbow, np.subtract(wrist, elbow), min(1.0, max(0.3, s2)))).copy()
            cap = knee_cap(upper, ua, fa, sh, elbow, tuple(wrist))
            rig.pieces["back_hand"].draw(layer, tuple(wrist), u)
            layer.alpha_composite(Image.fromarray(fa))
            if cap is not None:
                layer.alpha_composite(Image.fromarray(cap[0]), cap[1])
            layer.alpha_composite(Image.fromarray(ua))
            if side == 0:
                mx = (cx + MARGIN) * SS
                layer = mirrored(layer, mx)
            return layer
        d = math.dist(sh, hand)
        fold = math.sqrt(max(0.0, ((rig.upper + reach) / 2) ** 2 - (d / 2) ** 2))
        elbow = (lerp(sh[0], hand[0], 0.5) + fold * 0.35, lerp(sh[1], hand[1], 0.5) + fold * 0.45)
        src = rig.points["near_arm"]
        k = (np.subtract(src["knuckles"], src["elbow"]), np.subtract(src["wrist"], src["elbow"]))
        fa = angle(np.subtract(hand, elbow)) + angle(k[1]) - angle(k[0])
        if "near_arm_fore_whole" in rig.pieces:
            rig.pieces["near_arm_fore_whole"].draw(layer, elbow, (math.cos(fa), math.sin(fa)), min(1.0, max(0.4, math.dist(elbow, hand) / reach)))
        rig.pieces["near_arm_upper"].draw(layer, sh, np.subtract(elbow, sh), min(1.0, max(0.3, math.dist(sh, elbow) / rig.upper)))
        rig.pieces["near_arm_fore"].draw(layer, elbow, (math.cos(fa), math.sin(fa)), min(1.0, max(0.4, math.dist(elbow, hand) / reach)))
        if side == 0:
            mx = (cx + MARGIN) * SS
            layer = mirrored(layer, mx)
        return layer

    for side in (0, 1):
        canvas.alpha_composite(limbs(side))
    torso.draw(canvas, hip, up)
    #--- His vaina on the left hip, hung from the belt over the coat and swung a little out.
    if ARMED:
        rig.pieces["vaina_full"].draw(canvas, (hips[0][0] + 2, hips[0][1] - 4), unit((-0.3, 1.0)))
    rig.pieces["back_head"].draw(canvas, (neck[0] + HEAD_AT[0] * 0, neck[1] + HEAD_AT[1]), up)
    return canvas.reduce(SS // DENSITY), pose["hands"][1]


# Three-quarter on, the front coat is pressed to this share of its breadth; seen from the front each foot stands this far off his middle.
TURN_SQUEEZE = 0.72
TURN_FEET, TURN_LEG = 8.0, 0.62


def render_turn(rig, pose, width):
    """A frame of his turn through the front view (pose "turn": 0.5 three-quarter, 1 front, 1.5 the other three-quarter, which is the
    first mirrored about the cell's middle "axis"). Three-quarter on he keeps his stand's legs and the coat turns first, pressed narrower,
    his head three-quarter; from the front both legs stand straight, toes toward the view. The coat carries its own arms, a fist at each cuff."""
    view = pose["turn"]
    if view > 1.0:
        cell, hand = render_turn(rig, dict(pose, turn=2.0 - view), width)
        mx = (pose["axis"] + MARGIN) * DENSITY
        return mirrored(cell, mx), (2 * pose["axis"] - hand[0], hand[1])
    size = ((MARGIN + width) * SS, (MARGIN + ROW_H + MARGIN) * SS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    hip = pose["hip"]
    r = math.radians(pose.get("lean", 0.0))
    up = (math.sin(r), -math.cos(r))
    front = rig.front
    squeeze = lerp(TURN_SQUEEZE, 1.0, (view - 0.5) / 0.5)
    legs = None
    if view < 1.0:
        legs = render(rig, dict(pose["stand"], legs_only=True), width)[0]
    else:
        #--- One leg worked out on his right, the other the same mirrored: straight down, the shoe turned toward the view and shortened.
        #--- The profile trouser is as deep as his thigh is long; seen from the front it is pressed to TURN_LEG of that about its own line.
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        h = (hip[0] + TURN_FEET * 0.7, hip[1])
        ankle = (hip[0] + TURN_FEET, poses.ankle_y(rig, "near"))
        knee = (lerp(h[0], ankle[0], 0.5), lerp(h[1], ankle[1], THIGH / (THIGH + SHIN)))
        rig.pieces["near_shin"].draw(layer, knee, np.subtract(ankle, knee))
        rig.pieces["near_thigh"].draw(layer, h, np.subtract(knee, h))
        lx = (lerp(h[0], ankle[0], 0.5) + MARGIN) * SS
        layer = layer.transform(size, Image.AFFINE, (1 / TURN_LEG, 0, lx - lx / TURN_LEG, 0, 1, 0), resample=Image.BICUBIC)
        rig.pieces["near_foot"].draw(layer, ankle, (1.0, 0.8), 0.4)
        mx = (hip[0] + MARGIN) * SS
        canvas.alpha_composite(mirrored(layer, mx))
        canvas.alpha_composite(layer)
    key = round(squeeze, 3)
    pieces = front.setdefault("pieces", {})
    if key not in pieces:
        t = front["points"]
        img, wrist, knuckles = front["fist"]
        pieces[key] = (Piece(front["torso"], t["hip"], t["neck"], front["scale"], squeeze), Piece(img, wrist, knuckles, front["scale"], squeeze))
    torso, fist = pieces[key]
    #--- His vaina: behind him three-quarter on, as it hung in his stand; at his side from the front, under the coat's skirt and arm.
    if ARMED:
        if view < 1.0:
            mouth, hang = poses.belt(rig, pose["stand"])
        else:
            mouth, hang = (hip[0] + 9.0, hip[1] - 4.0), unit((0.2, 1.0))
        rig.pieces["vaina_full"].draw(canvas, mouth, hang)
    torso.draw(canvas, hip, up)
    for cuff in front["points"]["cuffs"]:
        fist.draw(canvas, torso.to_sheet(cuff, hip, up), (0.0, 1.0))
    neck = torso.to_sheet(front["points"]["neck"], hip, up)
    head = rig.pieces["front_head" if view >= 1.0 else "three_head"]
    hr = math.radians(pose.get("lean", 0.0) * 0.5 + (HEAD_TURN * 0.5 if view < 1.0 else 0.0))
    head.draw(canvas, (neck[0], neck[1] + HEAD_AT[1]), (math.sin(hr), -math.cos(hr)))
    cell = canvas.reduce(SS // DENSITY)
    if legs is not None:
        legs.alpha_composite(cell)
        cell = legs
    return cell, hip


def lerp(a, b, t):
    return a + (b - a) * t


def render(rig, pose, width, front=False):
    """Draws one pose into a cell; returns the cell and where his near hand closes (or the pose's hold), and with front the
    cell of what is drawn in front of a thing in that hand: his near arm, and his head when the arm is raised behind it."""
    if pose.get("back"):
        return render_back(rig, pose, width)
    if "turn" in pose:
        return render_turn(rig, pose, width)
    canvas = Image.new("RGBA", ((MARGIN + width) * SS, (MARGIN + ROW_H + MARGIN) * SS), (0, 0, 0, 0))
    hip = pose["hip"]
    lean = pose.get("lean", 0.0)
    r = math.radians(lean)
    up = (math.sin(r), -math.cos(r))
    torso = rig.pieces["torso"]
    neck = torso.to_sheet(rig.points["torso"]["neck"], hip, up)
    shoulder = torso.to_sheet(rig.points["torso"]["shoulder"], hip, up)
    tail_at = torso.to_sheet(rig.points["torso"]["tail"], hip, up)
    #--- A breath in: his chest drawn a share longer from the hip, neck and shoulders carried up with it.
    breath = pose.get("breath", 0.0)
    if breath:
        neck, shoulder, tail_at = (tuple(np.add(p, np.multiply(up, breath * np.dot(np.subtract(p, hip), up)))) for p in (neck, shoulder, tail_at))

    def leg(side):
        spec = pose[side + "_leg"]
        thigh, shin, foot = rig.pieces[side + "_thigh"], rig.pieces[side + "_shin"], rig.pieces[side + "_foot"]
        if spec[0] == "ik":
            ankle = (spec[1], spec[2])
            knee = ik(hip, ankle, THIGH, SHIN, +1)
        else:
            knee = np.add(hip, np.multiply(down(spec[1]), THIGH))
            ankle = tuple(np.add(knee, np.multiply(down(spec[1] - spec[2]), SHIN)))
        tilt = math.radians(spec[3] if len(spec) > 3 else 0.0)
        fd = rig.foot_dir[side + "_shin"]
        toe_dir = (fd[0] * math.cos(tilt) - fd[1] * math.sin(tilt), fd[0] * math.sin(tilt) + fd[1] * math.cos(tilt))
        return [("leg", thigh, shin, foot, hip, knee, ankle, toe_dir)]

    def arm(side, at):
        spec = pose[side + "_arm"]
        up_p, fore_p = rig.pieces[side + "_arm_upper"], rig.pieces[side + "_arm_fore"]
        reach = rig.hand_reach[side + "_arm"]
        if spec[0] == "ik":
            target = (spec[1], spec[2])
            bend = spec[3] if len(spec) > 3 else -1
            elbow = ik(at, target, UPPER, reach, bend)
            fore_dir = np.subtract(target, elbow)
        else:
            elbow = tuple(np.add(at, np.multiply(down(spec[1]), UPPER)))
            fore_dir = down(spec[1] + spec[2])
        fore_dir = unit(fore_dir)
        # The fore piece is placed by elbow->wrist; turn the reach line onto it.
        src = rig.points[side + "_arm"]
        k = (np.subtract(src["knuckles"], src["elbow"]), np.subtract(src["wrist"], src["elbow"]))
        twist = angle(k[1]) - angle(k[0])
        fa = angle(fore_dir) + twist
        wrist_dir = (math.cos(fa), math.sin(fa))
        hand = fore_p.to_sheet(src["knuckles"], elbow, wrist_dir)
        held = {k: fore_p.to_sheet(np.add(src["wrist"], np.multiply(np.subtract(src["knuckles"], src["wrist"]), t)), elbow, wrist_dir)
                for k, t in HOLDS.items()}
        return [(up_p, at, np.subtract(elbow, at)), (fore_p, elbow, wrist_dir)], (hand, held)

    def under(side, parts):
        """The whole forearm laid under a sleeve whose own fades in at the elbow (photo.py), so a sharp bend has no gap; the pen has none."""
        whole = rig.pieces.get(side + "_arm_fore_whole")
        return [(whole, *parts[1][1:])] if whole else []

    behind = pose.get("far_shoulder", (-2.0, 1.0))
    far_at = (shoulder[0] + behind[0], shoulder[1] + behind[1])
    far_arm, _ = arm("far", far_at)
    #--- The near shoulder moved for a pose: forward and down, so an arm raised before him turns its sleeve's top over the chest
    #--- and not out behind his neck (the Spit row, 2026-12-10).
    ahead = pose.get("near_shoulder", (0.0, 0.0))
    near_arm, (hand, held) = arm("near", (shoulder[0] + ahead[0], shoulder[1] + ahead[1]))

    draw = []
    draw += under("far", far_arm) + far_arm
    tail = rig.pieces["coat_tail"]
    if not pose.get("no_tail"):
        draw.append((tail, tail_at, down(lean * 0.7 + pose.get("tail", 0.0) - 4)))
    #--- A rider's far leg, on the horse's other side, drawn as a picture of its own (gomez_rider.py): alone, or left out.
    if pose.get("far_leg_only"):
        draw = []
    if not pose.get("no_far_leg"):
        draw += leg("far")
    if pose.get("far_leg_only"):
        for item in draw:
            draw_leg(canvas, *item[1:])
        return canvas.reduce(SS // DENSITY), shoulder
    draw += leg("near")
    draw.append((torso, hip, up))
    worn_at = len(draw)
    head = rig.pieces["head_speaking" if pose.get("speak") else "head"]
    hr = math.radians(lean * 0.5 + pose.get("head", 0.0) + HEAD_TURN)
    head_draw = (head, (neck[0] + HEAD_AT[0], neck[1] + HEAD_AT[1]), (math.sin(hr), -math.cos(hr)))
    # Arms raised past his neck go behind the head, or the hand covers his face.
    raised = hand[1] < neck[1] + 4 and abs(lean) < 45 and not pose.get("hand_over_head")
    if not raised:
        draw.append(head_draw)
    #--- Everything from his near arm on is in front of what that hand holds.
    near_from = len(draw)
    if pose.get("open_hand"):
        oh = rig.pieces["open_hand"]
        draw += near_arm[:1]
        e = near_arm[0][1] + near_arm[0][2]
        draw.append((oh, tuple(e), near_arm[1][2]))
    else:
        draw += under("near", near_arm) + near_arm
    if raised:
        draw.append(head_draw)
    #--- The weapon in his hand is drawn live by the game (Fabio, 2026-12-15: a stick for Martí until the machete), from the row's Weapon;
    #--- the vaina hangs from the belt over the coat, where it reads, on a man who carries one.
    worn = (pose.get("vaina") or "full") if ARMED else None
    if worn:
        mouth, hang = poses.belt(rig, pose)
        #--- Sitting or kneeling it would go through the floor: swung back about its mouth until its point rests on it.
        reach = (MACHETE.TIP[0] - MACHETE.VAINA_MOUTH[0]) * rig.pieces["vaina_full"].scale
        if mouth[1] < GROUND - 1 and mouth[1] + hang[1] * reach > GROUND - 1:
            th = math.pi - math.asin((GROUND - 1 - mouth[1]) / reach)
            hang = (math.cos(th), math.sin(th))
        draw.insert(worn_at, (rig.pieces["vaina_" + worn], mouth, hang))
        near_from += 1
    if pose.get("legs_only"):
        draw = [item for item in draw if item[0] == "leg"]
    layers = [canvas, Image.new("RGBA", canvas.size, (0, 0, 0, 0)) if front else None]
    for n, item in enumerate(draw):
        for target in ([canvas, layers[1]] if front and n >= near_from else [canvas]):
            if item[0] == "leg":
                draw_leg(target, *item[1:])
            else:
                piece, at, direction = item
                if piece is torso and "hem" in pose:
                    hemmed(target, torso.layer(target.size, tuple(at), tuple(direction), 1.0 + breath), hip, up, pose["hem"])
                else:
                    piece.draw(target, tuple(at), tuple(direction), 1.0 + breath if piece is torso else 1.0)
    if "hold" in pose:
        hand = held[pose["hold"]] if isinstance(pose["hold"], str) else pose["hold"]

    if "floor" in pose:
        # Nothing of a crouched man is under his soles; a shin's straight cut at the ankle can poke a corner past the shoe.
        for i, layer in enumerate(layers):
            if layer is not None:
                a = np.asarray(layer).copy()
                a[round((pose["floor"] + MARGIN) * SS):, :, 3] = 0
                layers[i] = Image.fromarray(a)
    if "spin" in pose:
        deg, cx, cy = pose["spin"]
        layers = [spun(l, deg, ((cx + MARGIN) * SS, (cy + MARGIN) * SS)) if l else l for l in layers]
        r = math.radians(deg)
        dx, dy = hand[0] - cx, hand[1] - cy
        hand = (cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r))
    if "fit" in pose:
        # Keep a spun pose inside its cell: centred on fit x, no lower than fit y.
        l, t, r, b = layers[0].getbbox()
        sx = pose["fit"][0] - ((l + r) / 2 / SS - MARGIN)
        sy = min(0.0, pose["fit"][1] - (b / SS - MARGIN))
        layers = [l.transform(l.size, Image.AFFINE, (1, 0, -sx * SS, 0, 1, -sy * SS)) if l else l for l in layers]
        hand = (hand[0] + sx, hand[1] + sy)
    if "rest" in pose:
        # Lying on something: moved up or down until his lowest ink is on that y.
        sy = pose["rest"] - (layers[0].getbbox()[3] / SS - MARGIN)
        layers = [l.transform(l.size, Image.AFFINE, (1, 0, 0, 0, 1, -sy * SS)) if l else l for l in layers]
        hand = (hand[0], hand[1] + sy)
    if "shift" in pose:
        sx, sy = pose["shift"]
        layers = [l.transform(l.size, Image.AFFINE, (1, 0, -sx * SS, 0, 1, -sy * SS)) if l else l for l in layers]
        hand = (hand[0] + sx, hand[1] + sy)
    if "mirror" in pose:
        # Seen from the other side of a line at that x: the fence crossed, he faces back the way he came.
        mx = (pose["mirror"] + MARGIN) * SS
        layers = [mirrored(l, mx, Image.NEAREST) if l else l for l in layers]
        hand = (2 * pose["mirror"] - hand[0], hand[1])

    cell = layers[0].reduce(SS // DENSITY)
    if front:
        return cell, hand, layers[1].reduce(SS // DENSITY)
    return cell, hand


def hemmed(canvas, layer, hip, up, below):
    """The torso with its coat cut off `below` sheet pixels under the hip along his back, so leaning far it does not stick
    out behind him; the coat tail, hanging on its own, is the skirt then."""
    yy, xx = np.mgrid[0:canvas.size[1], 0:canvas.size[0]]
    s = ((xx - (hip[0] + MARGIN) * SS) * up[0] + (yy - (hip[1] + MARGIN) * SS) * up[1]) / SS
    a = np.asarray(layer).copy()
    a[..., 3] = (a[..., 3] * np.clip((s + below) / 1.5, 0.0, 1.0)).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(a))


def draw_leg(canvas, thigh, shin, foot, hip, knee, ankle, toe_dir):
    """Shin and foot, then the thigh over them so the trouser runs on through the knee with no cap. The shin's top is
    wider than the thigh's end and stood out behind the knee as a bump, so its back edge is eased in to the thigh's."""
    size = canvas.size
    th = np.asarray(thigh.layer(size, hip, np.subtract(knee, hip))).copy()
    sh =np.asarray(shin.layer(size, knee, np.subtract(ankle, knee))).copy()
    u = unit(np.subtract(ankle, knee))
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    dx, dy = xx - (knee[0] + MARGIN) * SS, yy - (knee[1] + MARGIN) * SS
    along = (dx * u[0] + dy * u[1]) / SS
    behind = (-(dx * u[1]) + dy * u[0]) / SS
    taper = KNEE_TAPER

    def back(alpha, at):
        hit = (alpha > 128) & (np.abs(along - at) < 0.5)
        return behind[hit].max() if hit.any() else None

    thigh_back, calf_back = back(th[..., 3], 0.0), back(sh[..., 3], taper)
    if thigh_back is not None and calf_back is not None:
        allowed = thigh_back + (calf_back - thigh_back) * np.clip(along / taper, 0.0, 1.0)
        bump = (along < taper) & (behind > allowed) & (th[..., 3] < 128)
        sh[..., 3] = np.where(bump, 0, sh[..., 3])
    cap = knee_cap(thigh, th, sh, hip, knee, ankle)
    canvas.alpha_composite(Image.fromarray(sh))
    foot.draw(canvas, tuple(ankle), tuple(toe_dir))
    if cap is not None:
        canvas.alpha_composite(Image.fromarray(cap[0]), cap[1])
    canvas.alpha_composite(Image.fromarray(th))


# A knee bent past this many degrees is rounded by knee_cap; KNEE_LOG, set to a list, collects each knee's trimmed and filled sheet px.
KNEE_ROUND_FROM = 8.0
# The knee's outer corner rounded by this share of the leg's outer half-width there.
KNEE_ROUND = 0.5
# The round's contour: how wide (sheet px) and how dark (the cloth's colour times this) it is inked.
KNEE_LINE, KNEE_INK = 0.8, 0.15
KNEE_LOG = None


def knee_cap(thigh, th, sh, hip, knee, ankle):
    """The outside of a bent knee as one round: the thigh's square end and the shin's square top both poked past it as two
    peaks with a notch between (Fabio, 2026-12-21, the Jump tuck). Past a radius eased from the thigh's outer edge to the
    shin's, both are cut away; inside it the thigh's own trouser, swung through the bend about the knee, fills the notch.
    Cuts th and sh in place; returns the fill and where it goes, or None for a leg near straight."""
    t, u = unit(np.subtract(knee, hip)), unit(np.subtract(ankle, knee))
    bend = math.acos(max(-1.0, min(1.0, t[0] * u[0] + t[1] * u[1])))
    if math.degrees(bend) < KNEE_ROUND_FROM:
        return None
    o = unit(np.subtract(t, u))
    pt = (-t[1], t[0]) if -t[1] * o[0] + t[0] * o[1] > 0 else (t[1], -t[0])
    ps = (-u[1], u[0]) if -u[1] * o[0] + u[0] * o[1] > 0 else (u[1], -u[0])
    h, w = th.shape[:2]
    kx, ky = (knee[0] + MARGIN) * SS, (knee[1] + MARGIN) * SS
    reach = 30 * SS
    x0, x1 = max(0, int(kx - reach)), min(w, int(kx + reach))
    y0, y1 = max(0, int(ky - reach)), min(h, int(ky + reach))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx, dy = (xx - kx) / SS, (yy - ky) / SS
    along_t, along_u = dx * t[0] + dy * t[1], dx * u[0] + dy * u[1]
    side_t, side_u = dx * pt[0] + dy * pt[1], dx * ps[0] + dy * ps[1]
    ta, sa = th[y0:y1, x0:x1, 3], sh[y0:y1, x0:x1, 3]

    def edge(alpha, along, side, lo, hi):
        hit = (alpha > 128) & (along >= lo) & (along <= hi) & (side > 0)
        return side[hit].max() if hit.any() else None

    r_t, r_s = edge(ta, along_t, side_t, -3.0, -1.0), edge(sa, along_u, side_u, 1.0, 3.0)
    if r_t is None or r_s is None:
        return None
    wedge = (along_t > 0) & (along_u < 0)
    #--- The two outer edges run on straight to where they meet, and that corner is rounded by KNEE_ROUND of the narrower
    #--- edge's offset: the distance from the corner moved in by the radius, less the radius, is how far a pixel is outside.
    rho = KNEE_ROUND * min(r_t, r_s)
    m = np.array([[pt[0], pt[1]], [ps[0], ps[1]]])
    corner = np.linalg.solve(m, [r_t - rho, r_s - rho])
    over_t, over_s = side_t - (r_t - rho), side_u - (r_s - rho)
    cone = np.linalg.solve(m.T, np.stack([dx - corner[0], dy - corner[1]]).reshape(2, -1)).reshape(2, *dx.shape)
    out = np.where((cone[0] >= 0) & (cone[1] >= 0), np.hypot(dx - corner[0], dy - corner[1]), np.maximum(np.maximum(over_t, over_s), 0.0))
    #--- Folded deep the edges nearly turn back on themselves and their corner runs far out: there the knee is the round
    #--- about it, eased from the thigh's edge to the shin's.
    f = np.clip(np.arctan2(along_t, side_t) / bend, 0.0, 1.0)
    radius = r_t + (r_s - r_t) * f * f * (3 - 2 * f)
    past = np.maximum(out - rho, np.hypot(dx, dy) - radius)
    keep = np.where(wedge, np.clip(-past * SS / 1.5 + 0.5, 0.0, 1.0), 1.0)
    #--- The cut runs through the cloth's hatching, so it gets the drawing's own black contour, KNEE_LINE sheet px wide.
    ink = np.where(wedge, 1.0 - (1.0 - KNEE_INK) * np.clip((past + KNEE_LINE) * SS / 2.0, 0.0, 1.0), 1.0)[..., None]
    was = (ta > 128) | (sa > 128)
    trimmed = int(((ta > 128) & (keep < 0.5)).sum() + ((sa > 128) & (keep < 0.5)).sum())
    th[y0:y1, x0:x1, 3] = (ta * keep).astype(np.uint8)
    sh[y0:y1, x0:x1, 3] = (sa * keep).astype(np.uint8)
    th[y0:y1, x0:x1, :3] = (th[y0:y1, x0:x1, :3] * ink).astype(np.uint8)
    sh[y0:y1, x0:x1, :3] = (sh[y0:y1, x0:x1, :3] * ink).astype(np.uint8)
    #--- The fan: the thigh turned in steps from its own line to the shin's, its knee kept on the knee.
    length = math.dist(thigh.a, thigh.b) / SS
    turn = math.atan2(t[0] * u[1] - t[1] * u[0], t[0] * u[0] + t[1] * u[1])
    box = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    steps = max(2, math.ceil(math.degrees(bend) / 8))
    base = math.atan2(t[1], t[0])
    for i in range(1, steps):
        a = base + turn * i / steps
        d = (math.cos(a), math.sin(a))
        at = (knee[0] - d[0] * length - x0 / SS, knee[1] - d[1] * length - y0 / SS)
        box.alpha_composite(thigh.layer(box.size, at, d))
    fan = np.asarray(box).copy()
    fan[..., 3] = (fan[..., 3] * np.where(wedge, keep, 0.0)).astype(np.uint8)
    fan[..., :3] = (fan[..., :3] * ink).astype(np.uint8)
    if KNEE_LOG is not None:
        filled = int(((fan[..., 3] > 128) & ~was).sum())
        KNEE_LOG.append((trimmed / SS / SS, filled / SS / SS))
    return fan, (x0, y0)


def bake_portrait(rig):
    """Ten Stand frames at one texture pixel per sheet pixel, the strip StatusMenu animates in the top-left corner: the
    whole man from his crown to his soles, scaled down if he is taller than the strip, never stretched."""
    frames = poses.row("Stand", None, 70, 10, rig)
    size = (MARGIN + 70, MARGIN + ROW_H + MARGIN)
    canvases = [render(rig, p, 70)[0].resize(size, Image.LANCZOS).crop((MARGIN, 0, MARGIN + 70, size[1])) for p in frames]
    crown = min(np.nonzero(np.asarray(c)[..., 3] > 8)[0].min() for c in canvases) - 0.5
    crown = min(crown, MARGIN + PORTRAIT_TOP)
    tall = MARGIN + PORTRAIT_TOP + PORTRAIT_H - crown
    k = PORTRAIT_H / tall
    strip = Image.new("RGBA", (70 * len(frames), PORTRAIT_H), (0, 0, 0, 0))
    for f, canvas in enumerate(canvases):
        man = canvas.crop((0, round(crown), 70, round(crown + tall)))
        man = man.resize((round(70 * k), PORTRAIT_H), Image.LANCZOS)
        strip.alpha_composite(man, (70 * f + (70 - man.width) // 2, 0))
    strip.save(PORTRAIT)
    print("portrait", strip.size, "->", PORTRAIT.name)


# Where a hacho stuck in his belt hangs, below his standing hip, measured on Marti at TALL 1 (the code's old BeltHeight).
BELT_BELOW_HIP = 16.84
# Where the stone sits in his fist off the knuckles the rig gives, each Throw frame: the code's old ThrowHand less the
# knuckles on Marti at TALL 1, so a bake at TALL 1 gives the code's own numbers.
THROW_FIST = [(0, 0), (-8, 1), (-7, 3), (-8, 1), (-6, 1)]


def pad_of(drawn):
    """A row's ink past its cell, in sheet pixels: [left, top, bottom], each with SPARE clear pixels beyond the ink."""
    d = DENSITY
    alpha = [np.asarray(c)[..., 3] > 8 for c, _ in drawn]
    rows_ = [np.nonzero(a.any(axis=1))[0] for a in alpha]
    cols = [np.nonzero(a.any(axis=0))[0] for a in alpha]
    left = min(c.min() for c in cols) / d - MARGIN
    top = min(r.min() for r in rows_) / d - MARGIN
    bottom = max(r.max() + 1 for r in rows_) / d - MARGIN
    right = max(c.max() + 1 for c in cols) / d - MARGIN
    if min(c.min() for c in cols) == 0 or min(r.min() for r in rows_) == 0 or max(r.max() + 1 for r in rows_) == alpha[0].shape[0]:
        print("  warning: ink reaches the edge of MARGIN; the row is cut")
    out = lambda past: min(MARGIN, math.ceil(past) + SPARE) if past > 0 else 0
    return [out(-left), out(-top), out(bottom - ROW_H)], right


def front_strip(layers, pl, pt, width, pb, fixed=None):
    """A row's Front: its front layers cropped to the box their ink shares, side by side, and that box as [left, top, width,
    height] in sheet pixels off the cell's top left (left and top below zero reach into the Pad); None with no ink at all."""
    d = DENSITY
    if fixed:
        l, t, w, h = fixed
        strip = Image.new("RGBA", (w * len(layers) * d, h * d), (0, 0, 0, 0))
        for f, layer in enumerate(layers):
            strip.alpha_composite(layer.crop(((MARGIN + l) * d, (MARGIN + t) * d, (MARGIN + l + w) * d, (MARGIN + t + h) * d)), (f * w * d, 0))
        return strip, fixed
    boxes = [layer.crop(((MARGIN - pl) * d, (MARGIN - pt) * d, (MARGIN + width) * d, (MARGIN + ROW_H + pb) * d)).getbbox() for layer in layers]
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    l = min(b[0] for b in boxes) // d - SPARE
    t = min(b[1] for b in boxes) // d - SPARE
    r = -(-max(b[2] for b in boxes) // d) + SPARE
    b = -(-max(b[3] for b in boxes) // d) + SPARE
    l, t, r, b = max(0, l), max(0, t), min(pl + width, r), min(pt + ROW_H + pb, b)
    strip = Image.new("RGBA", ((r - l) * len(layers) * d, (b - t) * d), (0, 0, 0, 0))
    for f, layer in enumerate(layers):
        x0, y0 = MARGIN - pl + l, MARGIN - pt + t
        strip.alpha_composite(layer.crop((x0 * d, y0 * d, (x0 + r - l) * d, (y0 + b - t) * d)), (f * (r - l) * d, 0))
    return strip, [l - pl, t - pt, r - l, b - t]


def weapon_of(rig, frames, drawn):
    """The Machete row's weapon per frame, [x, y, degrees] in the cell: the fist and the blade's angle once it is in his hand; before,
    where the hilt sits at his belt and the way the blade hangs from it (the game draws a stick there on a man with no vaina)."""
    out = []
    for p, (_, hand) in zip(frames, drawn):
        if "blade" in p:
            out.append([round(hand[0], 1), round(hand[1], 1), round(p["blade"], 1)])
            continue
        mouth, hang = poses.belt(rig, p)
        grip = (mouth[0] - hang[0] * poses.HILT_GRIP, mouth[1] - hang[1] * poses.HILT_GRIP)
        out.append([round(grip[0], 1), round(grip[1], 1), round(math.degrees(math.atan2(hang[1], hang[0])), 1)])
    return out


def render_all(rig, frames, width, front):
    """Every frame of a row, each as render gives it; photo.py draws them its own way here."""
    return [render(rig, p, width, front=front) for p in frames]


def bake(preview, only=None):
    """Poses and writes every row; with only (row names), poses just those and copies every other row's cells from the sheet as
    it is, pixel for pixel, so a redrawn row leaves the rest of the sheet exactly as it was."""
    rig = Rig()
    rows, strips = [], []
    d = DENSITY
    kept = None
    #--- Another look keeps the pen sheet's own cells, so nothing the code reads from a table differs between them.
    mould = None
    if LOOK != "INK":
        mould, _, mould_d, _, mould_marks, boxes = pages.strips_of(f"{SHEET}_INK")
        if mould_d != d or [(r["State"], r.get("Carry")) for r in mould] != [(r[0], r[1]) for r in ROWS]:
            raise SystemExit(f"{SHEET}_INK has other rows or density: bake the pen first")
    if only:
        old_rows, old_strips, old_d, _, _, old_fronts = pages.strips_of(sheet_file())
        added = ROWS[len(old_rows):]
        #--- A row added at the end is posed with the rest kept: every row already in the sheet stays pixel for pixel.
        if old_d != d or len(old_rows) > len(ROWS) or any(r[0] not in only for r in added):
            raise SystemExit(f"{SHEET} is at density {old_d} with {len(old_rows)} rows; --only needs {d} and {len(ROWS)}: bake it whole")
        kept = list(zip(old_rows, old_strips, old_fronts))
    fronts = []
    for k, (state, carry, fitted, length, loop) in enumerate(ROWS):
        if kept and state not in only:
            row, strip, front = kept[k]
            if row["State"] != state or row.get("Carry") != carry:
                raise SystemExit(f"{SHEET} row {k} is {row['State']} {row.get('Carry')}, not {state} {carry}: bake it whole")
            rows.append(row)
            strips.append(strip)
            fronts.append(front)
            continue
        frames = poses.row(state, carry, fitted, length, rig)
        holding = state not in STOWED
        if holding and state != "Throw":
            for p in frames:
                p.setdefault("hold", "past")
        made = render_all(rig, frames, fitted + REACH, holding)
        drawn = [m[:2] for m in made]
        # Each row keeps all its ink: the extra columns on the right widen it, and ink past the left, top or bottom becomes
        # its Pad, art outside the cell the code never counts, so every coordinate the code reads from a cell stands.
        pad, right = pad_of(drawn)
        width = max(fitted, math.ceil(right) + SPARE)
        if mould:
            past = [n for n, a, b in zip(("left", "top", "bottom", "right"), pad + [right], mould[k].get("Pad", [0, 0, 0]) + [mould[k]["FrameWidth"]]) if a > b + SPARE]
            if past:
                print(f"  {state} {carry or ''}: ink past the pen's cell, cut on the", ", ".join(past))
            pad, width = mould[k].get("Pad", [0, 0, 0]), mould[k]["FrameWidth"]
        pl, pt, pb = pad
        cells = [c.crop(((MARGIN - pl) * d, (MARGIN - pt) * d, (MARGIN + width) * d, (MARGIN + ROW_H + pb) * d)) for c, _ in drawn]
        strip = Image.new("RGBA", ((pl + width) * length * d, (pt + ROW_H + pb) * d), (0, 0, 0, 0))
        for f, c in enumerate(cells):
            strip.alpha_composite(c, (f * (pl + width) * d, 0))
        entry = dict(State=state, Carry=carry, FrameWidth=width, FrameLength=length, Loop=loop)
        if carry is None:
            del entry["Carry"]
        if width > fitted:
            entry["Body"] = fitted
        if state in poses.HIPS:
            entry["HipX"] = poses.HIPS[state]
        if state == "Throw":
            # His fist until the stone leaves it, where the code draws the stone.
            entry["Grip"] = [[round(h[0] + o[0]), round(h[1] + o[1])] for (_, h), o in zip(drawn, THROW_FIST)]
        elif holding:
            entry["Grip"] = [[round(h[0]), round(h[1])] for _, h in drawn]
        if state == "Machete":
            entry["Weapon"] = weapon_of(rig, frames, drawn)
        if any(pad):
            entry["Pad"] = pad
        rows.append(dict(mould[k]) if mould else entry)
        strips.append(strip)
        fronts.append(front_strip([m[2] for m in made], pl, pt, width, pb, boxes[k][1] if mould and boxes[k] else None) if holding else None)
    poses.row("Stand", None, 70, 1, rig)
    marks = {"Belt": round(poses.HIP_Y + BELT_BELOW_HIP * poses.TALL, 1)}
    if ARMED:
        marks["Machete"] = 1
    if mould and marks != mould_marks:
        raise SystemExit(f"{sheet_file()}: marks {marks}, the pen's {mould_marks}: he is not posed at the same size")

    if preview:
        tall = [s.height // d for s in strips]
        width = max(s.width // d for s in strips)
        bg = Image.new("RGBA", (width, sum(tall)), (214, 205, 186, 255))
        dr = ImageDraw.Draw(bg)
        y0 = 0
        for r, s, h in zip(rows, strips, tall):
            pl, pt, _ = r.get("Pad", [0, 0, 0])
            w = pl + r["FrameWidth"]
            for f in range(r["FrameLength"]):
                dr.rectangle((f * w + pl, y0 + pt, f * w + w - 1, y0 + pt + ROW_H - 1), outline=(190, 180, 160, 255))
            dr.line([(0, y0 + pt + GROUND), (width, y0 + pt + GROUND)], fill=(150, 140, 120, 255))
            dr.text((2, y0 + 2), f"{r['State']} {r.get('Carry', '')} {r.get('Pad', '')}", fill=(120, 40, 30, 255))
            bg.alpha_composite(s.resize((s.width // d, h), Image.LANCZOS), (0, y0))
            for f, g in enumerate(r.get("Grip", [])):
                x, y = f * w + pl + g[0], y0 + pt + g[1]
                dr.ellipse((x - 2, y - 2, x + 2, y + 2), outline=(200, 30, 30, 255))
            y0 += h
        bg.save(preview)
        print("preview", preview)
        return

    print(f"baked {len(rows)} rows {sum(r['FrameLength'] for r in rows)} frames -> {sheet_file()}")
    pages.write(sheet_file(), rows, strips, DENSITY, ROW_H, ROUND_BITS, marks, fronts)
    if PORTRAIT and not only:
        bake_portrait(rig)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="write a preview over paper with cell lines instead of the sheet")
    ap.add_argument("--only", nargs="+", help="pose only these rows (as ClimbRope); every other row is kept from the sheet as it is")
    args = ap.parse_args()
    #--- The smooth run Maceo got for his jumping head, Marti's too since he went to 1.2 (2026-11-25).
    poses.RUN_BOB = 1.5
    bake(args.preview, args.only)
