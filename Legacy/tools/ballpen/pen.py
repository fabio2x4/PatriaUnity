"""Ballpoint engine: strokes laid as ink on a supersampled sheet, printed as Fabio's scans are (negro pen, papel body, gaps clear).

Ink builds up the way a ballpoint's does: every pass adds density, coverage is 1 - exp(-density), and the paper's tooth
skips the light strokes. The print uses the pen setup approved for his drawings (tools/drawings/ink_cutouts.py),
so a drawing made here stands next to one of his without a seam.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INKS = {
    'rojo': (179, 47, 38),
    'turquesa': (22, 112, 106),
    'ocre': (184, 129, 28),
    'negro': (20, 17, 14),
    'papel': (239, 231, 214),
    'gris': (184, 180, 172),   # stone, outside the silkscreen set: a light grey Fabio asked for on 2026-10-27
    'brown': (112, 64, 44),    # palm trunks in the palmar, outside the set: Fabio asked for brown and crimson beside rojo on 2026-10-29
    'crimson': (138, 22, 46),
    'copper': (164, 84, 66),      # rojo toned down for the almácigos' peeling bark in L1: Fabio found them too red, 2026-11-20
    'copperdark': (124, 58, 64),  # crimson toned down the same way
    'colonial': (226, 186, 98),   # colonial lime wash, a pale yellow: the old church's front in L2 after Fabio's photograph (2026-11-17)
    'coral': (176, 162, 132),     # old coral stone gone grey and ochre: the church's front in L2 after his Santo Domingo photograph (2026-11-18)
    'coralpale': (198, 186, 158), # its dressed stone, paler
    'brickdark': (74, 48, 42),    # brick in the dark of a wall's cut: the church's lining (2026-11-20)
    'brickcut': (138, 84, 64),    # the same brick in the band's cut, lit from the street: layers that read apart (2026-11-20)
    'coralshade': (104, 97, 90),  # the same stone in shade: the church's south wall, facing the view at night (2026-11-20)
    'concrete': (156, 156, 150),  # lime concrete, a cool grey: the architrave through the church's west wall in the band (2026-11-20)
    'lichen': (118, 126, 84),     # lichen and moss on its ledges
    'silk': (218, 216, 206),      # old spider silk, greyed with dust: the church's webs
    'chitin': (54, 46, 40),       # the great spider's hide, brown going black
    'nave': (104, 80, 46),        # the church's floor inside, the earth under its roof: darker than umber, in its own colour (2026-11-18)
    'section': (34, 33, 40),      # the church's west wall cut where he walks, as Inside's halls are: dark, not black
    'sectionlit': (64, 66, 80),   # its outer edge, in the moonlight from the street
    'jamb': (62, 61, 70),         # the far side of the passage through the wall, lit from the door
    'umber': (156, 108, 28),   # ocre gone darker, for a land layer behind an ocre one: Fabio asked for L1's hills darker on 2026-11-05
    'night': (68, 78, 106),    # the night sky and its far land, by moonlight: Fabio asked for the night in the sky, not a dark filter, 2026-11-05
    'nightfar': (56, 63, 86),
    'nightnear': (45, 51, 70),
    'verde': (96, 120, 46),    # the near grass, the green of the photographed grass it replaces: Fabio asked for it in pen on 2026-11-06
    'moss': (75, 93, 61),      # the far grass (Layer4): drawn, it averages the grey green of the photographed strip it replaces, 2026-11-06
    'moonlit': (104, 113, 138),
    'dusk': (214, 156, 118),      # L4's sky at six in the evening, when they reached the cave (Gómez's diary): the sky in the sky layer, as the night is
    'duskcloud': (236, 196, 160),
    'duskfar': (140, 104, 106),
    'dusknear': (108, 80, 86),
    #--- The old photographed folders 0001BG/0001 and 0002 redrawn in pen, each card the colour of the photograph it replaces, 2026-11-10.
    'fog': (222, 225, 229),       # 0001's misted pines: the fog, the far ranks, the near ones
    'fogfar': (162, 171, 179),
    'pine': (92, 101, 108),
    'mist': (236, 246, 246),      # 0002's larch slope: the white haze, the far hill, the red woods, the larches and spruces, the red scrub
    'tealfar': (138, 158, 158),
    'rustfar': (168, 136, 134),
    'rust': (164, 100, 96),
    'teal': (76, 93, 94),
    'redleaf': (150, 62, 56),
    'leafdark': (70, 90, 44),     # the photographed trees of Layer1 and Layer2: dark crowns, olive, bright greens, bark
    'olive': (120, 108, 58),
    'leaf': (136, 162, 84),
    'leaflight': (156, 190, 92),
    'leafgrey': (148, 164, 124),
    'lime': (158, 176, 66),
    'pinegreen': (58, 68, 58),
    'darkleaf': (50, 60, 42),
    'orange': (202, 108, 44),
    'maple': (156, 50, 26),
    'bark': (100, 94, 78),
    'snag': (150, 132, 106),
    #--- The people on the square before L2's church (tools/ballpen/square.py, 2026-11-20): dark skin, a lighter one, an indigo skirt.
    'skin': (92, 60, 44),
    'skinwarm': (146, 100, 70),
    'indigo': (62, 72, 108),
    'skinpale': (188, 140, 106),  # the paler townspeople of Havana (2026-12-01)
    'khaki': (150, 132, 92),      # the American soldiers' campaign dress in Havana, 1899
    'flagblue': (44, 62, 122),    # the Cuban flag's blue stripes
    #--- Havana's own palette (Fabio, 2026-12-01: "more gray, light and dark, beige, firebrick, brown, black, green", no ocre).
    'stonelight': (196, 192, 184),
    'stonedark': (112, 110, 106),
    'beige': (216, 200, 170),
    'firebrick': (164, 52, 40),
    'havgreen': (72, 98, 74),
    'havbay': (34, 66, 78),       # the bay of Havana, dark blue green (Fabio, 2026-12-02: seen from the roofs)
    'stempale': (192, 198, 136),  # the creeper's pale stems, after his reference (2026-12-11)
    'pinkpuff': (218, 150, 188),  # the mimosa's pink flower heads (2026-12-11)
    'sierra': (46, 112, 58),      # L3's wooded mountains behind the falls, a green that stays green through the haze (2026-12-11)
    #--- The dogs' and the jabalí's coats, a dog's collar, tongue, the boar's eye (tools/ballpen/beasts.py, 2026-12-23).
    'dogtan': (176, 138, 96),
    'boarhide': (118, 96, 74),
    'strap': (110, 58, 42),
    'tongue': (168, 80, 74),
    'ember': (201, 138, 60),
}
FLOOR, FULL = 0.08, 0.45   # coverage that is paper / that prints solid, as ink_cutouts.py
CORE = 2.3                 # density at the middle of a weight-1 stroke: about 90% coverage


def rgb(spec, paper=None):
    """A colour from an ink's name, [r, g, b], '#rrggbb', a mix [[ink, weight], ...] or {"Mix": [a, b], "By": share of b}; "paper" is the card's own."""
    if isinstance(spec, str):
        if spec == 'paper':
            return paper
        if spec.startswith('#'):
            return np.array([int(spec[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
        return np.array(INKS[spec], np.float32)
    if isinstance(spec, dict):
        a, b = (rgb(c, paper) for c in spec['Mix'])
        return a * (1 - spec['By']) + b * spec['By']
    if len(spec) == 3 and all(isinstance(v, (int, float)) for v in spec):
        return np.array(spec, np.float32)
    return sum(rgb(c, paper) * w for c, w in spec) / sum(w for _, w in spec)


#--- print() has an rgb of its own.
rgb_of = rgb


def colour_along(spec, u, paper=None):
    """A colour for each x in u: one colour, or stops [[x, colour], ...] eased between along x."""
    if isinstance(spec, list) and spec and isinstance(spec[0], list) and isinstance(spec[0][0], (int, float)) and not isinstance(spec[0][1], (int, float)):
        xs = [s[0] for s in spec]
        cols = [rgb(s[1], None if paper is None else paper[0, 0]) for s in spec]
        return np.stack([np.interp(u, xs, [c[k] for c in cols]) for k in range(3)], -1).astype(np.float32)
    c = rgb(spec, paper)
    return c if c is not None and c.ndim == 3 else np.broadcast_to(c, (len(u), 3)).astype(np.float32)


def resample(p, step):
    p = np.asarray(p, float)
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] == 0:
        return p[:1].copy()
    t = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1))
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])


def smooth(points, closed=False, step=1.5):
    """Catmull-Rom through the points, resampled about every step pixels."""
    p = np.asarray(points, float)
    if len(p) < 3:
        return resample(p, step)
    p = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1:i + 3]
        n = max(2, int(np.hypot(*(p2 - p1)) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(p[-2][None])
    return resample(np.vstack(out), step)


def normals(p):
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    return np.column_stack([-d[:, 1], d[:, 0]]), d


def box(a, r, axis):
    if r < 1:
        return a
    a = np.swapaxes(a, 0, axis)
    c = np.cumsum(np.pad(a, [(r + 1, r), (0, 0)], mode='edge'), axis=0, dtype=np.float64)
    return np.swapaxes(((c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)).astype(np.float32), 0, axis)


def blur(a, sigma):
    """Three box passes each way, which is a Gaussian near enough at any radius."""
    r = max(0, int(round(np.sqrt(12 * sigma * sigma / 3 + 1) / 2 - 0.5)))
    for axis in (0, 1):
        for _ in range(3):
            a = box(a, r, axis)
    return a


def gauss(a, sigma):
    """A true Gaussian, for the small radii a pen line uses."""
    r = max(1, int(np.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k = (k / k.sum()).astype(np.float32)
    for axis in (0, 1):
        a = np.swapaxes(a, 0, axis)
        pad, n = np.pad(a, [(r, r), (0, 0)]), a.shape[0]
        out = np.zeros_like(a)
        for j in range(2 * r + 1):
            out += k[j] * pad[j:j + n]
        a = np.swapaxes(out, 0, axis)
    return a


class Sheet:
    """One drawing: its pen marks, its body (the paper inside it) and the light it is shaded for."""

    def __init__(self, w, h, seed=1895, ss=3, light=(-0.6, -0.8), paper='papel', paper_to=None, paper_across=None, out=None, paper_stops=None, sheer=1.0, joins='',
                 paper_rise=None, paper_field=None):
        self.w, self.h, self.ss = int(w), int(h), ss
        #--- The sides ('x', 'y') across which this picture goes on in another, a tile or its repeat: tone never changes toward them.
        self.joins = joins or ''
        #--- The size it prints at, when the level scales it: drawn at the size seen, printed at the size the level stretches.
        self.out = tuple(out) if out else (self.w, self.h)
        self.rnd = np.random.default_rng(seed)
        l = np.asarray(light, float)
        self.shadow = -l / np.hypot(*l)
        self.paper = paper
        #--- A card that turns from one paper to another across [x0, x1], so a red stretch meets ocre ground without a seam.
        self.paper_to, self.paper_across = paper_to, paper_across
        #--- [[x, [[ink, weight], ...]], ...]: a paper that wanders along x through mixes of the inks, so a long face is never one colour.
        self.paper_stops = paper_stops
        #--- {"Top": line, "Bottom": line, "Stops": [[t, colour], ...]}: a paper turning with height between two lines (t 0 on Top, 1 on Bottom),
        #--- so land seen further back takes the colour of the land behind it (tools/ballpen/verge.py).
        self.paper_rise = paper_rise
        #--- Two soils in ragged patches by world x and y, one giving way to the other along a passage (tools/ballpen/passage.py).
        self.paper_field = paper_field
        #--- How much of the drawing covers what is behind it: under 1 for a thing you see through, as old silk is (L2's webs, 2026-11-18).
        self.sheer = float(sheer)
        self.marks = {}
        self.under = None
        self.body = Image.new('L', (self.w * ss, self.h * ss), 0)
        self._draw = ImageDraw.Draw(self.body)

    #--- The paper inside the drawing; clear=True cuts it back out, for sky enclosed between two trunks.
    #--- A shape filled later stands in front: the marks already made under it are taken back, as he would not have drawn them.
    #--- cut=True is a hole cut through the card with a knife, the ink on it gone with the paper: sky enclosed by a photograph's limbs.
    def fill(self, points, clear=False, front=True, cut=False):
        s = self.ss
        poly = [(x * s, y * s) for x, y in np.asarray(points, float)]
        self._draw.polygon(poly, fill=0 if clear or cut else 255)
        if (clear and not cut) or not front or not self.marks:
            return
        q = np.asarray(poly)
        x0, y0 = np.floor(q.min(axis=0)).astype(int) - 2
        x1, y1 = np.ceil(q.max(axis=0)).astype(int) + 2
        im = Image.new('L', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
        hide = np.asarray(im.filter(ImageFilter.MinFilter(2 * s + 1))) > 127
        for m in self.marks.values():
            xs, ys, am = np.concatenate(m[0]), np.concatenate(m[1]), np.concatenate(m[2])
            xi, yi = xs.astype(int) - x0, ys.astype(int) - y0
            inside = (xi >= 0) & (xi < hide.shape[1]) & (yi >= 0) & (yi < hide.shape[0])
            gone = np.zeros(len(xs), bool)
            gone[inside] = hide[yi[inside], xi[inside]]
            m[0], m[1], m[2] = [xs[~gone]], [ys[~gone]], [am[~gone]]

    def mask(self, points):
        """A region at sheet size, for clipping strokes and building tone."""
        im = Image.new('L', (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(x, y) for x, y in np.asarray(points, float)], fill=255)
        return np.asarray(im) > 127

    def pen(self, pts, width=1.0, weight=1.0, taper=(5, 9), wobble=0.35, tone=None, clip=None, shade=0.0, closed=False):
        """One stroke. tone is a field (sheet-size array) or callable that scales the pressure; shade weights the side facing away from the light."""
        p = np.asarray(pts, float)
        if len(p) < 2:
            return
        step = 0.5 / self.ss
        p = resample(p, step)
        n, d = normals(p)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        L = s[-1]
        if L < 0.5:
            return
        r = self.rnd
        if wobble:
            k1, k2 = r.uniform(30, 90), r.uniform(9, 20)
            off = wobble * (np.sin(2 * np.pi * s / k1 + r.uniform(0, 6.3)) + 0.4 * np.sin(2 * np.pi * s / k2 + r.uniform(0, 6.3)))
            p = p + n * off[:, None]
        a = np.ones_like(s)
        if not closed:
            tin, tout = min(taper[0], L * 0.35), min(taper[1], L * 0.45)
            if tin > 0:
                a *= np.clip(s / tin, 0, 1) ** 0.6
            if tout > 0:
                a *= np.clip((L - s) / tout, 0, 1) ** 0.6
        a *= weight * (1 + 0.12 * np.sin(2 * np.pi * s / r.uniform(25, 60) + r.uniform(0, 6.3)))
        if shade:
            face = n @ self.shadow
            if closed and _area(p) < 0:
                face = -face
            a *= (1 - shade) + 2 * shade * np.clip(face if closed else np.abs(face), 0, 1)
        if tone is not None:
            a *= self._field(tone, p)
        if clip is not None:
            a *= self._field(clip.astype(np.float32), p)
        keep = a > 0.002
        if not keep.any():
            return
        lam = CORE * np.sqrt(2 * np.pi) * self._sigma(width)
        m = self.marks.setdefault(round(width, 2), [[], [], []])
        m[0].append(p[keep, 0] * self.ss)
        m[1].append(p[keep, 1] * self.ss)
        m[2].append(a[keep] * lam * step * self.ss)

    def dot(self, x, y, r, weight=1.2):
        """A rivet or a pore: a tight spiral, which a ballpoint fills solid."""
        t = np.linspace(0, 2.6 * 2 * np.pi, max(12, int(r * 18)))
        rr = r * (0.15 + 0.85 * t / t[-1])
        self.pen(np.column_stack([x + rr * np.cos(t), y + rr * np.sin(t)]), width=0.9, weight=weight, taper=(0, 0), wobble=0)

    def _sigma(self, width):
        return max(0.45, 0.42 * width * self.ss)

    def _field(self, f, p):
        if callable(f):
            return f(p[:, 0], p[:, 1])
        x = np.clip(p[:, 0].astype(int), 0, self.w - 1)
        y = np.clip(p[:, 1].astype(int), 0, self.h - 1)
        return f[y, x]

    def coverage(self):
        """Ink coverage at sheet size, 0..1."""
        W, H = self.w * self.ss, self.h * self.ss
        total = np.zeros((H, W), np.float32)
        for width, (xs, ys, am) in self.marks.items():
            xs, ys, am = np.concatenate(xs), np.concatenate(ys), np.concatenate(am)
            x0, y0 = np.floor(xs).astype(int), np.floor(ys).astype(int)
            fx, fy = xs - x0, ys - y0
            idx, wts = [], []
            for dx, dy, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                xx, yy = x0 + dx, y0 + dy
                ok = (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                idx.append(yy[ok] * W + xx[ok])
                wts.append((am * wt)[ok])
            grid = np.bincount(np.concatenate(idx), np.concatenate(wts), W * H).reshape(H, W).astype(np.float32)
            total += gauss(grid, self._sigma(width))
        #--- The paper's tooth: a ballpoint skips the high points, so light strokes go grainy and heavy ones stay solid.
        tooth = blur(self.rnd.random((H, W)).astype(np.float32), 0.7)
        tooth = 0.6 + 0.4 * (tooth - tooth.min()) / max(1e-6, np.ptp(tooth))
        cov = 1 - np.exp(-total * tooth)
        return np.asarray(Image.fromarray(cov.astype(np.float32), 'F').resize(self.out, Image.BOX), np.float32)

    def risen(self, pap):
        """The paper turned with height by PaperRise, from the colour on its Top line to the one on its Bottom line."""
        W, H = self.out
        pap = np.broadcast_to(pap, (H, W, 3)).astype(np.float32)
        pr = self.paper_rise
        u = np.arange(W) * self.w / W
        line = lambda pts: np.interp(u, [p[0] for p in pts], [p[1] for p in pts])
        top, bottom = line(pr['Top']), line(pr['Bottom'])
        t = np.clip(((np.arange(H) * self.h / H)[:, None] - top[None]) / np.maximum(bottom - top, 1.0)[None], 0, 1)[..., None]
        stops = sorted(pr['Stops'], key=lambda s: s[0])
        cols = [colour_along(c, u, pap) for _, c in stops]
        cols = [c if c.ndim == 3 else c[None] for c in cols]
        out = np.broadcast_to(cols[0], pap.shape).copy()
        for (t0, _), (t1, _), c0, c1 in zip(stops, stops[1:], cols, cols[1:]):
            s = np.clip((t - t0) / max(t1 - t0, 1e-6), 0, 1)
            s = s * s * (3 - 2 * s)
            out = np.where(t >= t0, c0 * (1 - s) + c1 * s, out)
        return out.astype(np.float32)

    def print(self):
        """The finished drawing: pen in negro over the paper of its body, clear everywhere else."""
        pen = np.clip((self.coverage() - FLOOR) / (FULL - FLOOR), 0, 1)
        fill = np.asarray(self.body.resize(self.out, Image.BOX), np.float32) / 255
        a = pen + fill * (1 - pen)
        neg, pap = np.array(INKS['negro'], np.float32), np.array(INKS[self.paper], np.float32)
        if self.paper_to:
            x0, x1 = self.paper_across or (0, self.w)
            W, H = self.out
            t = np.clip((np.arange(W) * self.w / W - x0) / max(1.0, x1 - x0), 0, 1)
            t = (t * t * (3 - 2 * t))[None, :, None]
            pap = (pap * (1 - t) + np.array(INKS[self.paper_to], np.float32) * t) * np.ones((H, 1, 1), np.float32)
        if self.paper_stops:
            W, H = self.out
            xs = [x for x, _ in self.paper_stops]
            cols = [sum(np.array(INKS[i], np.float32) * w for i, w in mix) / sum(w for _, w in mix) for _, mix in self.paper_stops]
            u = np.arange(W) * self.w / W
            pap = np.stack([np.interp(u, xs, [c[k] for c in cols]) for k in range(3)], -1).astype(np.float32)[None] * np.ones((H, 1, 1), np.float32)
        if self.paper_rise:
            pap = self.risen(pap)
        if self.paper_field:
            import passage
            pap = passage.paper(*self.out, self.paper_field, rgb_of)
        #--- Under a patch worked solid the paper is near black too, so the grain of the pen shows no colour through it.
        pap = np.where(self.under[..., None], neg * 0.9 + pap * 0.1, pap) if self.under is not None else pap
        rgb = (neg * pen[..., None] + pap * (fill * (1 - pen))[..., None]) / np.maximum(a, 1e-6)[..., None]
        rgb = np.where(a[..., None] > 0, rgb, neg)
        return Image.fromarray(np.dstack([np.round(rgb), np.round(a * self.sheer * 255)]).astype(np.uint8), 'RGBA')


def _area(p):
    return 0.5 * np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])
