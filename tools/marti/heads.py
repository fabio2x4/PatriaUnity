"""Martí's heads after his photographs (Fabio, 2026-12-26: B3, "wiry, tousled"): in profile, speaking and from behind.

The heights are his own, measured on the portrait with his arms crossed and carried across to the profile, since a turned head keeps
them: the bare forehead, the crown (raised a little over the photograph, Fabio's ask), the moustache's lower edge, the short chin, the
ear. The depth of the skull and its back are judged. The face itself stays the pen's. The speaking head is the same head raised
RAISED degrees, so everything is laid on it by one turn; the one from behind has the same crown, ears and hair.

    py -3 tools/marti/heads.py FROM TO [--preview out.png]
FROM holds the drawn head.png, head_speaking.png and back_head.png (the MonoGame repo's art/marti, only read); TO gets the new ones and
heads.json: what each is made of, for photo.py, and where the wider speaking head hangs on his neck. bake.py runs it.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Finer than the part while a stroke is drawn.
FINE = 4
# Columns added behind each head for the rounder skull.
ROOM = dict(head=8, head_speaking=20)
# The speaking head against the profile, about the middle of the ear: degrees the face is raised, and where the ear is.
RAISED, EAR_AT, EAR_SPEAKING = 8.4, (141.0, 172.0), (147.0, 166.0)

# In the profile's own pixels, facing left.
BROW = [(17, 130), (19, 113), (22, 98), (27, 85), (35, 72), (44, 63)]
SKULL = [(43, 64), (50, 43), (70, 28), (99, 20), (129, 19), (161, 25), (190, 39), (210, 65), (220, 98), (222, 131), (215, 160), (206, 183), (195, 204), (188, 222)]
HAIRLINE = [(44, 66), (58, 63), (76, 63), (92, 66), (101, 77), (106, 92), (107, 110), (103, 128), (102, 145), (107, 160), (117, 167)]
# Where the hair ends round the ear, the inner edge the locks are laid toward.
INNER = [(104, 104), (118, 132), (140, 140), (160, 152), (170, 175), (178, 200), (184, 222)]
EAR = [(124, 170), (130, 158), (133, 146), (143, 140), (154, 144), (161, 158), (159, 173), (151, 188), (141, 200), (128, 204), (120, 197), (121, 182)]
EAR_SCALE, EAR_FOOT = 0.78, (134, 203)
MOUSTACHE_TOP = [(17, 201), (30, 199), (46, 205), (60, 215), (72, 222), (88, 224)]
MOUSTACHE_LOW = [(10, 212), (9, 228), (20, 240), (38, 242), (56, 238), (72, 232), (88, 224)]
MOSCA = [(32, 246), (41, 245), (41, 251), (38, 257), (33, 254)]
MOSCA_SPEAKING = [(38, 243), (48, 243), (48, 249), (45, 256), (40, 254), (37, 248)]
# The hair: how far the outline swells, how wild and how curled the locks are, their length and breadth, those standing off the skull, their light.
LUMP, TURN, CURL, LONG, BROAD, LOOSE, LIGHT = 3.6, 0.6, 1.7, 36, 6, 110, 1.7
# The locks' light on the pen's own sheet: at full light they shrink to grey there, an old man's; the photographs are lit by photo.py, which evens it.
PEN = 0.3
shade = 1.0
# From behind: half his skull from the crown down to the hair's end at the nape, about the middle column.
BEHIND_MID = 115
BEHIND = [(0, 19), (30, 22), (57, 36), (74, 60), (80, 90), (78, 122), (70, 155), (60, 184), (50, 208), (36, 222), (0, 227)]


def curve(points, n=16):
    p = [np.asarray(q, float) for q in [points[0]] + list(points) + [points[-1]]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out + [p[-1]])


def even(c, n):
    """n points along a line, the same distance apart."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])]


def heading(c):
    d = np.gradient(c, axis=0)
    return d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]


class Ink:
    """Pen strokes drawn fine: a tone, and where it lies."""

    def __init__(self, size, paper=12):
        self.size = size
        big = (size[0] * FINE, size[1] * FINE)
        self.tone, self.lies = Image.new("L", big, paper), Image.new("L", big, 0)
        self.dt, self.dl = ImageDraw.Draw(self.tone), ImageDraw.Draw(self.lies)

    def fill(self, points, tone=None, lay=True):
        q = [(x * FINE, y * FINE) for x, y in points]
        if tone is not None:
            self.dt.polygon(q, fill=int(tone))
        if lay:
            self.dl.polygon(q, fill=255)

    def line(self, points, tone, width, lay=True):
        q = [(x * FINE, y * FINE) for x, y in points]
        w = max(1, int(round(width * FINE)))
        self.dt.line(q, fill=int(tone), width=w, joint="curve")
        if lay:
            self.dl.line(q, fill=255, width=w, joint="curve")

    def get(self):
        return [np.asarray(i.resize(self.size, Image.LANCZOS)).astype(float) for i in (self.tone, self.lies)]


def mask(size, points, blur=0.0):
    i = Ink(size)
    i.fill(points)
    m = i.lies.filter(ImageFilter.GaussianBlur(blur * FINE)) if blur else i.lies
    return np.asarray(m.resize(size, Image.LANCZOS)) / 255.0


def lay(a, tone, m, solid=True):
    a[..., :3] = a[..., :3] * (1 - m[..., None]) + tone[..., None] * m[..., None]
    if solid:
        a[..., 3] = np.maximum(a[..., 3], 255 * m)


def lock(i, r, p, ang, long, broad, bend, light, phase, off=False):
    """One lock of hair about p: a dark leaf bent like an S, combed by strokes that shine at its bow."""
    f = np.linspace(0, 1, 18)
    th = ang + bend * (f - 0.35) * 1.6 + 0.42 * bend * np.sin(f * 7 + phase)
    step = np.c_[np.cos(th), np.sin(th)] * long / 18
    c = p + np.cumsum(step, 0) - step.sum(0) * 0.4
    n = np.c_[-np.sin(th), np.cos(th)]
    half = broad * 0.5 * np.sin(np.pi * np.clip(f * 0.86 + 0.1, 0, 1))
    i.fill(np.r_[c + n * half[:, None], (c - n * half[:, None])[::-1]], 8 + (r.choice([8, 8, 14, 48, 70]) - 8) * shade, off)
    for z in np.linspace(-0.72, 0.72, max(3, int(broad))):
        q = c + n * (half * z)[:, None]
        shine = np.exp(-((f - 0.45 - 0.12 * z) / 0.30) ** 2) * (1 - 0.55 * abs(z + 0.25)) * light * shade * r.uniform(0.55, 1.15)
        for j in range(17):
            if shine[j] > 0.13:
                i.line(q[j:j + 2], 12 + 235 * min(shine[j], 1), 0.32 + 0.5 * min(shine[j], 1.7), False)


def swell(outer, r):
    """The outline swelling where the locks lie, never at his brow or nape."""
    d, w, n = heading(outer), np.arange(len(outer)), len(outer)
    ph = r.uniform(0, 6.28, 3)
    bump = np.abs(np.sin(w * 0.13 + ph[0])) * 1.3 - 0.6 + 0.6 * np.sin(w * 0.31 + ph[1]) + 0.35 * np.sin(w * 0.55 + ph[2])
    bump = bump * np.clip(w / 14, 0, 1) * np.clip((n - 20 - w) / 25, 0, 1) * np.where(w > 70, 0.45, 1)
    return outer + np.c_[d[:, 1], -d[:, 0]] * (bump * LUMP)[:, None], ph


def profile(src, name):
    """The head seen from the side: src facing left. Returns it, its materials' shapes, facing left too."""
    r = np.random.default_rng(7)
    speaking = name == "head_speaking"
    W, H = src.width + ROOM[name], src.height
    size = (W, H)
    wide = Image.new("RGBA", size, (0, 0, 0, 0))
    wide.paste(src, (0, 0))
    a = np.asarray(wide).astype(float)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    #--- The profile's own places on this head, and back: X, Y are every pixel's place on the profile.
    c, s = (math.cos(math.radians(RAISED)), math.sin(math.radians(RAISED))) if speaking else (1.0, 0.0)
    here = EAR_SPEAKING if speaking else EAR_AT

    def on(points):
        p = np.asarray(points, float) - EAR_AT
        return np.c_[p[:, 0] * c - p[:, 1] * s + here[0], p[:, 1] * c + p[:, 0] * s + here[1]]
    dx, dy = xx - here[0], yy - here[1]
    X, Y = dx * c + dy * s + EAR_AT[0], dy * c - dx * s + EAR_AT[1]

    #--- His jaw drawn in: the chin a little smaller and higher.
    at = (50, 262) if speaking else (38, 262)
    g = np.exp(-(((xx - at[0]) / 26) ** 2 + ((yy - at[1]) / 17) ** 2)) * 3
    sx, sy = np.clip(xx - g, 0, W - 1.001), np.clip(yy + g, 0, H - 1.001)
    x0, y0 = sx.astype(int), sy.astype(int)
    fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    a = (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy

    line, brow = even(curve(on(HAIRLINE)), 80), even(curve(on(BROW)), 60)
    outer, ph = swell(even(curve(on(SKULL)), 160), r)
    inner = even(curve(on(INNER)), 160)
    #--- Nothing above the new skull.
    head = mask(size, list(brow) + list(outer) + list(on([(188, 240), (120, 240), (60, 240), (17, 150)])))
    a[..., 3] = np.where(Y < 128, 255 * head, np.where((Y < 222) & (X > 150), np.minimum(a[..., 3], 255 * head), a[..., 3]))
    #--- The bared forehead: white with a sparse stipple, thicker as it turns away at the brow and the temple, and its inked contour.
    skin = mask(size, list(brow) + list(line) + list(on([(121, 176), (90, 176), (84, 134), (60, 132)] if speaking else [(110, 168), (92, 166), (84, 134), (60, 132)])), 0.4)
    keep = np.clip((Y - 84) / 10, 0, 1) * np.clip((84 - X) / 8, 0, 1) * np.clip((X - 22 - np.maximum(0, (100 - Y) * 0.35)) / 5, 0, 1)
    i = Ink(size, 252)
    for _ in range(420):
        x, y, w = r.uniform(20, 116), r.uniform(48, 168), r.uniform(0.5, 1.0)
        if r.random() < 0.25 + 0.75 * math.exp(-((x - 22) / 22) ** 2) + 0.5 * math.exp(-((x - 100) / 14) ** 2):
            i.line(on([(x, y), (x + r.uniform(0.5, 1.8), y - r.uniform(0, 0.8))]), r.uniform(20, 110), w)
    lay(a, i.get()[0], skin * (1 - keep), False)
    i = Ink(size)
    i.line(brow + [1.2, 0.4], 10, 2.6)
    for _ in range(150):
        q = brow[r.integers(4, 60)] + [2 + abs(r.normal(0, 6)), r.normal(0, 2) + 2]
        i.line([q, q + [1.2, -0.6]], 40, 0.8)
    t, m = i.get()
    lay(a, t, m / 255 * head, False)

    #--- His hair, laid lock over lock from the nape forward.
    i = Ink(size)
    i.fill(list(outer) + list(on([(180, 208), (168, 196), (150, 190), (128, 172)])) + list(line[::-1]))
    spots = [(u + r.uniform(-1.6, 1.6), v + r.uniform(-0.05, 0.05)) for u in np.arange(-2, 160, 3.2) for v in np.arange(0, 1.3, 0.12)]
    spots.sort(key=lambda q: -q[0] + r.uniform(-9, 9))
    for u, v in spots:
        j = int(np.clip(u, 0, 157))
        p = outer[j] * (1 - v) + inner[j] * v
        d = (outer[j + 2] - outer[j]) * (1 - min(v, 1)) + (inner[j + 2] - inner[j]) * min(v, 1)
        near = np.clip((160 - j) / 40, 0.55, 1) * np.clip(1.15 - 0.3 * v, 0.6, 1)
        flow = TURN * (math.sin(p[0] * 0.075 + p[1] * 0.05 + ph[0]) + 0.7 * r.normal())
        lock(i, r, p, math.atan2(d[1], d[0]) + flow * near, LONG * near * r.uniform(0.75, 1.2), BROAD * near * r.uniform(0.8, 1.2),
             CURL * r.choice([-1, 1], p=[0.3, 0.7]) * r.uniform(0.5, 1.3), LIGHT * (0.45 + 0.55 * math.exp(-((v - 0.35) / 0.35) ** 2)), ph[1])
    #--- The temple down to the ear, short and brushed back.
    side = heading(line)
    for _ in range(90):
        j = int(r.integers(38, 79))
        p = line[j] + [r.uniform(1, 16), r.uniform(-3, 3)]
        lock(i, r, p, math.atan2(side[j][1], side[j][0]) - r.uniform(0.1, 1.0), r.uniform(12, 19), r.uniform(2.5, 4), r.uniform(-1, 1), LIGHT * 0.5, ph[1])
    for _ in range(LOOSE):
        j = int(r.integers(4, 128))
        d = outer[j + 2] - outer[j]
        lock(i, r, outer[j] - [3 if j > 70 else 0, 0], math.atan2(d[1], d[0]) - r.uniform(0, 0.45), r.uniform(9, 16), r.uniform(2.5, 4.5),
             r.uniform(0.4, 1.4) * CURL, 0.6, ph[1], True)
    d = heading(outer)
    nrm = np.c_[d[:, 1], -d[:, 0]]
    for _ in range(120):
        j, far = int(r.integers(2, 135)), abs(r.normal(0, 1.8)) + 0.6
        p = outer[j] - nrm[j] * 2
        i.line([p, p + nrm[j] * (1.2 + far * 0.45) + d[j] * (2 + far * 0.6), p + nrm[j] * (1.2 + far * 0.6) + d[j] * (4 + far * 1.6)], r.uniform(8, 60), 0.8)
    out = np.c_[side[:, 1], -side[:, 0]]
    for _ in range(300):
        j = int(r.integers(0, 78))
        p = line[j] + out[j] * 2
        i.line([p, p - out[j] * r.exponential(3.2) - side[j] * r.uniform(0, 3)], r.uniform(8, 50), 0.55)
    t, m = i.get()
    lay(a, t, m / 255 * (Y < 224))

    #--- His ear at its measured height, the drawn one made smaller about its lobe.
    foot = on([EAR_FOOT])[0]
    ear = foot + (on(EAR) - foot) * EAR_SCALE
    k = 1 / EAR_SCALE
    small = np.asarray(wide.transform(size, Image.AFFINE, (k, 0, foot[0] * (1 - k), 0, k, foot[1] * (1 - k)), Image.BICUBIC)).astype(float)
    m = mask(size, ear, 0.35)[..., None]
    a[..., :3] = a[..., :3] * (1 - m) + small[..., :3] * m

    #--- The mosca, a tuft under the lip.
    tuft = curve((MOSCA_SPEAKING + MOSCA_SPEAKING[:1]) if speaking else on(MOSCA + MOSCA[:1]))
    i = Ink(size)
    i.fill(tuft)
    end = tuft[np.argmax(tuft[:, 1])]
    for _ in range(60):
        x, y = r.uniform(tuft[:, 0].min() + 1, tuft[:, 0].max() - 1), r.uniform(tuft[:, 1].min(), tuft[:, 1].mean() + 2)
        i.line([(x, y), (x + (end[0] - x) * 0.35, y + 4), (x + (end[0] - x) * 0.7, y + r.uniform(6, 9))], r.choice([8, 12, 20, 25, 140]), 0.6, False)
    t, m = i.get()
    lay(a, t, m / 255)
    #--- The moustache, a full brush combed out to its point; raised off the open mouth when he speaks.
    low = [(x, y - (7 * min(1, max(0, (y - 224) / 14)) if speaking else 0)) for x, y in MOUSTACHE_LOW]
    up, lo = even(curve(on(MOUSTACHE_TOP)), 90), even(curve(on(low)), 90)
    i = Ink(size)
    i.fill(list(up) + list(lo[::-1]))
    for _ in range(330):
        z, st, n = r.random(), int(r.integers(0, 70)), int(r.integers(14, 34))
        k0 = np.arange(st, min(90, st + n))
        z = np.clip(z + (k0 - st) / n * 0.22 * (1 - k0 / 90), 0, 1.05)[:, None]
        v = r.random()
        i.line(up[k0] * (1 - z) + lo[k0] * z, 12 + (r.uniform(150, 235) - 12) * shade if v > 0.66 else r.uniform(8, 40), r.uniform(0.4, 0.75) if v > 0.66 else 0.8, v < 0.5)
    for _ in range(80):
        p = lo[int(r.integers(2, 74))] - [0, 2]
        i.line([p, p + [r.uniform(0, 2), 2 + r.uniform(0, 1.5)], p + [r.uniform(1, 4), 2.5 + r.uniform(1, 2.5)]], r.uniform(8, 40), 0.7)
    t, m = i.get()
    lay(a, t, m / 255)
    made = dict(forehead=list(brow) + list(line), ear=list(ear), moustache=list(up) + list(lo[::-1]), mosca=list(tuft))
    return Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)), made


def behind(src, drawn):
    """The head from behind: src's neck and collar under his hair and ears, the ears drawn's (the profile head as drawn)."""
    r = np.random.default_rng(11)
    size = src.size
    a = np.asarray(src).astype(float)
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(float)
    mid = BEHIND_MID
    #--- His nape carried up under where the hair now ends.
    neck = (np.abs(xx - mid) < 42) & (yy > 190) & (yy < 236)
    under = np.clip(np.where(yy < 236, 236 + np.abs((236 - yy) % 24 - 12), yy), 0, size[1] - 1).astype(int)
    fresh = a[under, xx.astype(int)]
    a[(yy < 229) | ((yy < 246) & (np.abs(xx - mid) > 43))] = 0
    a[neck] = fresh[neck]
    for x in (mid - 42, mid + 41):
        a[195:246, x - 1:x + 2, :3] = 14
    half = even(curve(BEHIND), 90)
    outer = np.r_[(half * [-1, 1])[::-1], half[1:]] + [mid, 0]
    d = heading(outer)
    n = np.arange(len(outer))
    #--- The profile's own wave, so the locks are the same hair.
    ph = np.random.default_rng(7).uniform(0, 6.28, 3)
    bump = (np.abs(np.sin(n * 0.17 + ph[0])) * 1.3 - 0.6 + 0.6 * np.sin(n * 0.37 + ph[1])) * np.clip(np.minimum(n - 22, len(n) - 22 - n) / 25, 0, 1)
    outer = outer + np.c_[d[:, 1], -d[:, 0]] * (bump * LUMP * 0.6)[:, None]
    #--- His ears edge on, standing out from the head as they do in every photograph, at the profile's height.
    ears = []
    one = drawn.crop((118, 138, 164, 206))
    oval = Image.new("L", one.size, 0)
    ImageDraw.Draw(oval).ellipse((3, 2, one.width - 3, one.height - 2), fill=255)
    one.putalpha(oval)
    tall = int(68 * EAR_SCALE)
    one = one.resize((21, tall), Image.LANCZOS)
    base = Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8))
    for sign in (-1, 1):
        x, y = mid + sign * 73 - 10, 203 - tall
        base.alpha_composite(one if sign > 0 else one.transpose(Image.FLIP_LEFT_RIGHT), (x, y))
        ears.append((x, y, x + 21, 203))
    a = np.asarray(base).astype(float)
    #--- The hair falls from the crown every way.
    i = Ink(size)
    i.fill(outer)
    top = np.array([mid + 6.0, 52.0])
    spots = [(x + r.uniform(-4, 4), y + r.uniform(-4, 4)) for y in range(14, 232, 7) for x in range(30, 204, 8)]
    spots.sort(key=lambda q: -q[1] + r.uniform(-12, 12))
    for p in spots:
        p = np.array(p)
        away = p - top
        near = np.clip((240 - p[1]) / 90, 0.5, 1)
        ang = math.atan2(away[1] + 25, away[0] * 0.8) + TURN * near * (math.sin(p[0] * 0.075 + p[1] * 0.05 + ph[0]) + 0.7 * r.normal())
        light = LIGHT * (0.4 + 0.6 * math.exp(-((p[1] - 70) / 60) ** 2)) * (1 - 0.5 * (abs(p[0] - mid) / 85) ** 2)
        lock(i, r, p, ang, LONG * near * r.uniform(0.75, 1.2), BROAD * near * r.uniform(0.8, 1.2), CURL * r.choice([-1, 1], p=[0.3, 0.7]) * r.uniform(0.4, 1.1), light, ph[1])
    d = heading(outer)
    for _ in range(90):
        j = int(r.integers(26, len(outer) - 26))
        way = d[j] if j > len(outer) / 2 else -d[j]
        lock(i, r, outer[j], math.atan2(way[1], way[0]) + r.uniform(-0.4, 0.4), r.uniform(8, 14), r.uniform(2.5, 4), r.uniform(-0.7, 0.7) * CURL, 0.6, ph[1], True)
    for _ in range(90):
        x = mid + r.uniform(-40, 40)
        y = np.interp(abs(x - mid), [0, 36, 50], [225, 220, 206])
        i.line([(x, y - 3), (x + r.uniform(-1.5, 1.5), y + r.exponential(3))], r.uniform(8, 40), 0.7)
    t, m = i.get()
    lay(a, t, m / 255)
    return Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)), ears


def make(source, out):
    """Both sets of heads: the photographs' in out, the pen's in out/pen."""
    global shade
    shade = PEN
    draw(source, out / "pen")
    shade = 1.0
    return draw(source, out)


def draw(source, out):
    pts = lambda q: [(round(float(x), 1), round(float(y), 1)) for x, y in q]
    drawn = Image.open(source / "head.png").convert("RGBA")
    head, m = profile(drawn, "head")
    ear = m["ear"]
    mats = {"head": [
        ("hair", "ALL"),
        ("skin", pts(m["forehead"]) + [(122, 166)] + pts(ear[1:9]) + [(160, 196), (195, 228), (100, 300), (80, 272), (25, 272), (0, 215), (0, 130)]),
        ("hair", [(18, 142), (34, 133), (64, 140), (62, 148), (36, 144), (20, 152)]), ("hair", pts(m["moustache"])), ("hair", pts(m["mosca"])),
        ("linen", [(88, 292), (190, 228), (200, 250), (108, 318), (96, 320)]), ("cloth", [(108, 316), (200, 248), (240, 240), (240, 363), (108, 363)]),
        ("hair", [(60, 320), (108, 312), (112, 363), (60, 363)])]}
    #--- The speaking head is drawn facing right: worked mirrored, its shapes given as it is drawn. The rest of its shapes are photo.py's own.
    said = Image.open(source / "head_speaking.png").convert("RGBA")
    speaking, m = profile(said.transpose(Image.FLIP_LEFT_RIGHT), "head_speaking")
    W, room = speaking.width, ROOM["head_speaking"]
    back = lambda q: [(round(W - 1 - x, 1), y) for x, y in pts(q)]
    over = lambda q: [(x + room, y) for x, y in q]
    mats["head_speaking"] = [
        ("hair", "ALL"),
        ("skin", back(m["forehead"]) + back([(127, 160)]) + back(m["ear"][1:9]) + over([(60, 192), (38, 206), (38, 235), (145, 290), (148, 275), (192, 272), (206, 235), (196, 205), (228, 172), (228, 150), (206, 118)])),
        ("hair", over([(150, 128), (165, 113), (196, 112), (197, 121), (168, 127)])), ("hair", over([(180, 212), (196, 210), (196, 222), (184, 224)])),
        ("hair", back(m["moustache"])), ("hair", back(m["mosca"])),
        ("linen", over([(36, 234), (145, 288), (140, 305), (125, 305), (34, 250)])), ("cloth", over([(20, 250), (34, 250), (125, 305), (155, 300), (155, 347), (20, 347)])),
        ("hair", over([(120, 303), (152, 300), (157, 347), (118, 347)]))]
    nape, ears = behind(Image.open(source / "back_head.png").convert("RGBA"), drawn)
    mats["back_head"] = [
        ("hair", "ALL"), ("skin", ears[0]), ("skin", ears[1]), ("hair", [(BEHIND_MID + s * x, y) for s, side in ((-1, BEHIND[::-1]), (1, BEHIND)) for x, y in side]),
        ("skin", [(72, 228), (100, 225), (130, 225), (158, 228), (172, 262), (58, 262)]),
        ("linen", [(53, 251), (70, 253), (118, 262), (165, 253), (180, 251), (181, 270), (150, 279), (118, 283), (85, 279), (52, 271)]),
        ("cloth", [(52, 272), (85, 280), (118, 284), (150, 280), (181, 271), (205, 358), (25, 358)])]
    out.mkdir(parents=True, exist_ok=True)
    made = dict(head=head, head_speaking=speaking.transpose(Image.FLIP_LEFT_RIGHT), back_head=nape)
    for name, img in made.items():
        img.save(out / f"{name}.png")
    #--- The room is on the left of the speaking head as drawn, so its neck and crown move by it; the other heads keep theirs.
    (out / "heads.json").write_text(json.dumps(dict(moved={"head_speaking": room}, materials=mats)), encoding="utf-8")
    return made


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--preview")
    args = ap.parse_args()
    made = make(args.source, args.out)
    if args.preview:
        page = Image.new("RGBA", (sum(i.width for i in made.values()) * 3, max(i.height for i in made.values()) * 3), (205, 190, 170, 255))
        x = 0
        for i in made.values():
            page.alpha_composite(i.resize((i.width * 3, i.height * 3), Image.LANCZOS), (x, 0))
            x += i.width * 3
        page.save(args.preview)
