"""Skins for the one crate object (kit.crate): each drawn after a part of Fabio's own drawings - the bee-cat's thorax, wing and abdomen, the
guitar head's mouth, eyes and cords - at four times its size in the game, so the ribs stay fine on his screen (Scale 0.25 in the level).

    py tools/ballpen/crates.py --preview DIR [NAME ...]          # draw them to DIR only, nothing in the game changes
    py tools/ballpen/crates.py --preview DIR --game [NAME ...]   # and put them in the game (GAME, Content.mgcb); --drawn: from DIR as it is
"""
import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')   # eight at once, each with its own threads, ran out of memory
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

K = 4
M = 5   # clear margin inside the card, so no contour is cut by it


def op(name, **kw):
    clean = lambda v: [[round(float(x), 1), round(float(y), 1)] for x, y in v]
    out = {'Op': name}
    for k, v in kw.items():
        if k in ('points', 'spine', 'region', 'path', 'along', 'edge', 'line') and v is not None:
            v = clean(v)
        elif k in ('at', 'start', 'end', 'corner'):
            v = [round(float(v[0]), 1), round(float(v[1]), 1)]
        out[''.join(p.capitalize() for p in k.split('_'))] = v
    return out


def quad(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def oval(x, y, rx, ry, n=28, a0=0, a1=2 * np.pi):
    t = np.linspace(a0, a1, n, endpoint=a1 - a0 < 6.2)
    return [[x + rx * np.cos(a), y + ry * np.sin(a)] for a in t]


def dense(pts, step=5.0):
    """Points close along straight sides, so a fill keeps its corners."""
    out = []
    for a, b in zip(np.array(pts, float), np.roll(np.array(pts, float), -1, 0)):
        out += [a + (b - a) * f for f in np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / step)), endpoint=False)]
    return out


def curve(*pts):
    from pen import smooth
    return smooth(np.array(pts, float), step=6.0)


class Skin:
    """Cards laid back to front; every op drawn inside the box."""

    def __init__(self, w, h, seed):
        self.w, self.h = w * K, h * K
        self.r = np.random.default_rng(seed)
        self.seed = seed
        self.cards = []

    def card(self, paper):
        self.ops = []
        self.cards.append((paper, self.ops))

    def add(self, name, **kw):
        self.ops.append(op(name, **kw))

    def clip(self, pts):
        return np.clip(np.asarray(pts, float), [M, M], [self.w - M, self.h - M])

    def line(self, pts, w=2.0, weight=1.0):
        self.add('outline', points=self.clip(pts), width=w, weight=weight)

    def board(self, x0, y0, x1, y1, lo=0.08, hi=0.8, nails=True):
        """A plank worked along its grain: rounded, its grain bending round a knot, checks at its ends, a dark lower lip."""
        r, up = self.r, (x1 - x0) < (y1 - y0)
        mid = [[(x0 + x1) / 2, y0], [(x0 + x1) / 2, y1]] if up else [[x0, (y0 + y1) / 2], [x1, (y0 + y1) / 2]]
        self.add('form', points=quad(x0, y0, x1, y1), sharp=True, along=mid, lo=lo, hi=hi, width=3.2)
        L, T = (y1 - y0, x1 - x0) if up else (x1 - x0, y1 - y0)
        at = lambda s, t: [x0 + t, y0 + s] if up else [x0 + s, y0 + t]
        ks, kt = r.uniform(0.2, 0.8) * L, r.uniform(0.35, 0.65) * T
        for t in np.linspace(0.14, 0.86, max(3, int(T / 9))) * T:
            s = np.linspace(4, L - 4, 14)
            push = np.sign(t - kt or 1) * T * 0.16 * np.exp(-((s - ks) / (T * 0.55)) ** 2)
            a, b = sorted(r.integers(0, 14, 2))
            if b - a < 5:
                a, b = 0, 13
            self.line([at(si, np.clip(t + p + r.normal(0, 0.5), 2, T - 2)) for si, p in zip(s[a:b + 1], push[a:b + 1])], w=1.3, weight=0.8)
        for q in (1.0, 0.5):
            self.add('outline', points=[at(ks + T * 0.2 * q * np.cos(a), kt + T * 0.1 * q * np.sin(a)) for a in np.linspace(0, 6.28, 12)], width=1.5)
        for e in (0, L):
            for _ in range(2):
                t, n = r.uniform(0.2, 0.8) * T, r.uniform(12, 34)
                self.line([at(e, t), at(abs(e - n * 0.5), t + r.normal(0, 1.5)), at(abs(e - n), t + r.normal(0, 2))], w=2.2)
        if nails:
            for s in (11, L - 11):
                self.add('dot', at=at(s, T * 0.5), r=2.8)

    def box(self, top=26, rows=4, lo=0.08, hi=0.8, post=44):
        """The box itself: its top seen a little from above, boards across the front, a post at each side casting on them."""
        w, h = self.w, self.h
        self.outer = [[M + 12, M], [w - M - 12, M], [w - M, top], [w - M, h - M], [M, h - M], [M, top]]
        self.add('fill', points=dense(self.outer))
        self.add('form', points=[[M + 12, M], [w - M - 12, M], [w - M, top], [M, top]], sharp=True, along=[[M, top / 2], [w - M, top / 2]], lo=0.0, hi=0.4, width=3)
        for f in (0.36, 0.7):
            self.line([[M + 8, M + (top - M) * f], [w - M - 8, M + (top - M) * f]], w=1.8)
        ys = np.linspace(top, h - M, rows + 1)
        for k in range(rows):
            self.board(M, ys[k] + 1, w - M, ys[k + 1] - 1, lo=lo + 0.05 * k, hi=hi)
            if k:
                self.cast([[M, ys[k]], [w - M, ys[k]]], 12)
        if post:
            self.posts(top, post)
        self.cast([[M, top], [w - M, top]], 16)

    def posts(self, top, post):
        w, h = self.w, self.h
        self.cast([[M + post, top], [M + post, h - M]], 20, side=(1, 0))
        self.board(M, top, M + post, h - M, lo=0.05, hi=0.75, nails=False)
        self.cast([[w - M - post, top], [w - M - post, h - M]], 12, side=(-1, 0))
        self.board(w - M - post, top, w - M, h - M, lo=0.25, hi=1.0, nails=False)

    def cast(self, edge, reach=20, side=(0, 1), hi=1.0):
        e = np.asarray(edge, float)
        far = e + np.asarray(side, float) * reach
        self.add('shadow', points=self.clip(np.vstack([e, far[::-1]])), edge=self.clip(e), reach=reach, hi=hi)

    def pipe(self, spine, width, ribs=0.2, hi=1.0, shade=True, **kw):
        """His ribbed hose, its shadow thrown down and right first."""
        sp = curve(*spine)
        g = max(np.atleast_1d(width))
        if shade:
            for off in (0.35, 0.6):
                e = sp + np.array([g * off, g * off])
                self.add('shadow', points=self.clip(np.vstack([e, (e + [g * 0.4, g * 0.5])[::-1]])), edge=self.clip(e), reach=g * 0.7, hi=1.0, sharp=False)
        self.add('tube', spine=sp[::2] if len(sp) > 12 else sp, width=width, ribs=ribs, style='groove', hi=hi, contour=2.8, **kw)

    def fur(self, path, length=16, lean=(0, 1), every=2.6, w=1.4):
        """The bee-cat's short coat: flicked hairs off a line."""
        p = np.asarray(path, float)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        for s in np.arange(0, d[-1], every):
            a = np.array([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]) + self.r.normal(0, 1.2, 2)
            v = np.asarray(lean, float) * length * self.r.uniform(0.5, 1.2) + self.r.normal(0, length * 0.18, 2)
            self.line([a, a + v * 0.6 + self.r.normal(0, 1, 2), a + v], w=w, weight=1.1)

    def plate(self, pts, lo=0.08, hi=0.7, rivets=True, **kw):
        """A riveted plate, as on the bee-cat's abdomen."""
        p = np.asarray(pts, float)
        self.cast(p[[3, 2]], 10)
        self.add('form', points=p, sharp=True, lo=lo, hi=hi, width=2.8, **kw)
        c = p.mean(0)
        if rivets:
            for q in p:
                self.add('dot', at=q + (c - q) * 0.2, r=2.6)

    def eye(self, x, y, rx, ry, look=0.0):
        """The guitar head's eye: a dark socket, heavy lids, a worked iris, a square glint."""
        self.add('form', points=oval(x, y, rx * 1.45, ry * 1.75), lo=0.55, hi=1.0, rim=0.1, width=2.0)
        almond = [[x - rx, y + ry * 0.1], [x - rx * 0.5, y - ry * 0.75], [x + rx * 0.1, y - ry], [x + rx * 0.7, y - ry * 0.55], [x + rx, y + ry * 0.15],
                  [x + rx * 0.4, y + ry * 0.8], [x - rx * 0.4, y + ry * 0.8]]
        self.add('form', points=almond, lo=0.0, hi=0.4, width=4.0)
        self.add('port', at=[x + look * rx, y - ry * 0.05], r=ry * 0.8, ribbed=True)
        for q in (1.3, 1.55):
            self.line(oval(x, y + ry * 0.15, rx * q * 0.85, ry * q, 16, np.pi * 1.08, np.pi * 1.92), w=2.6)
            self.line(oval(x, y, rx * q * 0.8, ry * q * 0.85, 16, np.pi * 0.12, np.pi * 0.88), w=1.8)

    def drip(self, x, y, length, w):
        """Molasses run down a face: black, one lit stripe, a fat drop at its foot casting on the wood."""
        y1 = min(y + length, self.h - M - 4)
        n = w * 0.32
        pts = [[x - w * 0.8, y], [x + w * 0.8, y], [x + n, y + w], [x + n, y1 - w * 1.5], [x + w * 0.62, y1 - w * 0.5], [x + w * 0.3, y1], [x - w * 0.3, y1],
               [x - w * 0.62, y1 - w * 0.5], [x - n, y1 - w * 1.5], [x - n, y + w]]
        self.cast([[x + n, y + w], [x + n, y1 - w * 0.4]], w * 0.6, side=(1, 0.2))
        self.add('form', points=self.clip(pts), along=[[x, y], [x, y1]], lo=0.35, hi=1.0, rim=0.3, width=2.4)


def thorax():
    """The bee-cat's thorax: the front broken open on a dark cage of ribs, a pale segmented strap across it, fur round the break."""
    s = Skin(96, 90, 1)
    s.card('snag')
    s.box()
    hole = oval(192, 196, 138, 122, 34) + s.r.normal(0, 5, (34, 2))
    s.add('fill', points=hole)
    s.add('scribble', region=hole, density=1.7)
    s.add('hatch', region=hole, lo=0.8, hi=1.0)
    s.add('outline', points=hole, closed=True, width=4.5)
    s.card('beige')
    for k, y in enumerate((112, 148, 186, 224, 260, 292)):
        half = 118 * np.sqrt(max(0.1, 1 - ((y - 196) / 128) ** 2))
        s.pipe([[192 - half, y - 18], [192 - half * 0.5, y + 10], [192, y + 18], [192 + half * 0.5, y + 10], [192 + half, y - 18]], [12, 29, 12], ribs=0.24, hi=0.85)
    a, b = curve([74, 236], [130, 176], [210, 134], [316, 116]), curve([92, 268], [150, 214], [222, 176], [322, 160])
    s.add('shadow', points=np.vstack([b, (b + [4, 20])[::-1]]), edge=b, reach=20, hi=1.0, sharp=False)
    s.add('form', points=np.vstack([a, b[::-1]]), lo=0.0, hi=0.55, width=4)
    for f in np.linspace(0.08, 0.92, 9):
        p, q = a[int(f * (len(a) - 1))], b[int(f * (len(b) - 1))]
        s.add('shadow', points=[p, q, q + [12, -5], p + [12, -5]], edge=[p, q], reach=12, hi=0.95, sharp=False)
        s.line([p, (p + q) / 2 + [5, 0], q], w=2.4)
    for x, y in ((66, 104), (322, 300)):
        s.add('nut', at=[x, y], r=11)
    ring = np.array(hole + hole[:1]) if isinstance(hole, list) else np.vstack([hole, hole[:1]])
    c = np.array([192, 196])
    for k in range(len(ring) - 1):
        v = (ring[k] - c) / np.hypot(*(ring[k] - c))
        s.fur(ring[k:k + 2], 17, lean=v, every=3)
    return s


def wing():
    """The bee-cat's wing for a front: ribbed veins parting it into cells, each shaded from one corner, in a frame of old boards."""
    s = Skin(96, 90, 2)
    s.card('gris')
    s.box(rows=3, post=0)
    x0, y0, x1, y1 = 42, 58, 342, 326
    s.add('fill', points=quad(x0, y0, x1, y1))
    r = s.r
    nx, ny = 4, 4
    g = np.zeros((ny + 1, nx + 1, 2))
    for j in range(ny + 1):
        for i in range(nx + 1):
            g[j, i] = [x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny]
            if 0 < i < nx:
                g[j, i, 0] += (18 if j % 2 else -18) + r.normal(0, 7)
            if 0 < j < ny:
                g[j, i, 1] += (16 if i % 2 else -16) + r.normal(0, 6)
    for j in range(ny):
        for i in range(nx):
            cell = np.array([g[j, i], g[j, i + 1], g[j + 1, i + 1], g[j + 1, i]])
            dark = (i + j * 2) % 5 in (0, 3)
            s.add('form', points=cell, sharp=True, angle=float(r.uniform(20, 70)), lo=0.35 if dark else 0.0, hi=1.0 if dark else 0.6, rim=0.6, width=1.5)
            for corner, to in ((0, 2), (0, 1), (0, 3)):
                p, q = cell[corner], cell[to]
                s.line([p, p + (q - p) * 0.55], w=1.1, weight=0.6)
    veins = [g[j] for j in range(1, ny)] + [g[:, i] for i in range(1, nx)]
    for n, v in enumerate(veins):
        s.pipe(v, 12 if n % 3 else 17, ribs=0.42, hi=0.95)
    for j in range(1, ny):
        for i in range(1, nx):
            s.add('ball', at=g[j, i], r=9 + 2 * ((i + j) % 2))
    for x, y, u, v in ((M, 27, 384 - M, 62), (M, 320, 384 - M, 360 - M)):
        s.board(x, y, u, v, lo=0.1, hi=0.85)
        s.cast([[x, v], [u, v]], 16)
    s.posts(27, 40)
    for x in (25, 359):
        for y in (46, 337):
            s.add('nut', at=[x, y], r=11)
    return s


def abdomen():
    """The bee-cat's abdomen for a front: bowed bands, a furred black one after each pale plate, riveted squares let into them, a stinger's
    pale tip at the foot."""
    s = Skin(96, 90, 3)
    s.card('ocre')
    w, h = s.w, s.h
    s.box(rows=1, post=0)
    ys = np.linspace(27, h - M, 8)
    bow = lambda y, d: [[x, min(h - M, y + d * (1 - ((x - w / 2) / (w / 2)) ** 2))] for x in np.linspace(M, w - M, 15)]
    d = 18
    for k in range(7):
        a, b = bow(ys[k], d if k else 0), bow(ys[k + 1], d if k < 6 else 0)
        dark = k % 2 == 1
        body = a + b[::-1]
        s.add('fill', points=body)
        if dark:
            s.add('hatch', region=dense(body, 8), lo=0.8, hi=1.0, angle=80)
        else:
            #--- Lit in the middle and turning away at both sides, as the abdomen does.
            for x0, x1 in ((M, 130), (250, w - M)):
                side = [q for q in a if x0 <= q[0] <= x1] + [q for q in b[::-1] if x0 <= q[0] <= x1]
                e = [side[0], side[-1]] if x0 == M else [side[len(side) // 2 - 1], side[len(side) // 2]]
                s.add('shadow', points=side, edge=e, reach=120, hi=0.85, sharp=True)
            s.cast(a, 14)
        s.line(a, w=3.4)
        s.line(b, w=3.4)
    for k in (1, 3, 5):
        s.fur(bow(ys[k] + 2, d), 13, lean=(0.1, -1), every=2.6)
        s.fur(bow(ys[k + 1] - 2, d), 15, lean=(0.1, 1), every=2.6)
    for k, x in ((2, 84), (2, 232), (4, 150), (4, 296), (0, 190)):
        y0, y1 = bow(ys[k], d if k else 0), bow(ys[k + 1], d)
        at = lambda c, xx: np.interp(xx, [p[0] for p in c], [p[1] for p in c])
        s.plate([[x, at(y0, x) + 8], [x + 44, at(y0, x + 44) + 8], [x + 42, at(y1, x + 42) - 8], [x + 2, at(y1, x) - 8]], lo=0.0, hi=0.5)
    s.pipe([[24, 27], [16, 120], [18, 230], [26, h - M - 4]], 24, ribs=0.22)
    s.pipe([[w - 24, 27], [w - 17, 120], [w - 19, 230], [w - 26, h - M - 4]], 24, ribs=0.22)
    return s


def molasses():
    """The guitar head's mouth in the front of a cane crate: lips and teeth, miel de purga running from it, his ribbed cords down each side."""
    s = Skin(96, 90, 4)
    s.card('umber')
    s.box(lo=0.12, hi=0.9, post=0)
    #--- A dark worked round the mouth, so the lips stand out of the boards.
    s.add('hatch', region=oval(192, 150, 128, 88), lo=0.35, hi=0.95)
    for n, (x, dx) in enumerate(((26, 6), (54, 14), (358, -6), (330, -14))):
        s.pipe([[x, 28], [x + dx, 110], [x - dx * 0.6, 220], [x, 350]], 25 if n % 2 == 0 else 20, ribs=0.24)
    s.pipe([[84, 46], [140, 72], [192, 62], [244, 72], [300, 46]], 20, ribs=0.26)
    s.card('copper')
    upper = [[92, 150], [130, 112], [166, 98], [192, 110], [218, 98], [254, 112], [292, 150], [244, 138], [192, 142], [140, 138]]
    lower = [[92, 150], [130, 196], [192, 210], [254, 196], [292, 150], [280, 190], [240, 232], [192, 242], [144, 232], [104, 190]]
    s.add('form', points=upper, along=[[92, 130], [192, 122], [292, 130]], lo=0.1, hi=0.85, width=4)
    s.add('form', points=lower, along=[[104, 200], [192, 226], [280, 200]], lo=0.0, hi=0.85, width=4)
    for x in np.linspace(112, 272, 17):
        e = 1 - ((x - 192) / 100) ** 2
        s.line([[x, 206 + 24 * e - 12], [x + 1, 206 + 24 * e + 2]], w=1.5)
        s.line([[x, 132 - 22 * e], [x, 140 - 14 * e]], w=1.5)
    s.card('beige')
    mouth = [[100, 151], [140, 139], [192, 143], [244, 139], [284, 151], [252, 192], [192, 206], [132, 192]]
    s.add('fill', points=mouth)
    s.add('scribble', region=mouth, density=2.2)
    s.add('hatch', region=mouth, lo=0.9, hi=1.0)
    for x, t, b in ((124, 146, 166), (146, 142, 171), (169, 143, 175), (193, 144, 177), (217, 143, 170), (240, 142, 168)):
        s.add('form', points=[[x - 9, t], [x + 11, t], [x + 10, b - 5], [x + 5, b], [x - 4, b], [x - 9, b - 5]], lo=0.0, hi=0.6, width=2.8)
    s.card('chitin')
    pool = [[122, 188], [160, 196], [192, 199], [226, 196], [262, 186], [270, 208], [252, 236], [222, 244], [192, 248], [160, 244], [130, 234], [114, 208]]
    s.add('form', points=pool, along=[[116, 212], [192, 226], [268, 212]], lo=0.3, hi=1.0, width=3)
    for x, ln, wd in ((136, 72, 17), (166, 108, 22), (196, 126, 28), (226, 84, 18), (250, 112, 21)):
        s.drip(x, 226, ln, wd)
    for x, ln, wd in ((92, 34, 13), (292, 52, 14), (120, 22, 10)):
        s.drip(x, 22, ln, wd)
    s.card('papel')
    for g in ([[140, 212], [166, 220], [192, 222]], [[210, 222], [226, 219]], [[134, 246], [134, 282]], [[162, 250], [162, 310]], [[190, 250], [190, 326]], [[222, 248], [222, 292]], [[246, 246], [246, 316]]):
        a = curve(*g)
        s.add('form', points=np.vstack([a, a[::-1] + [3.5, 3]]), lo=0.0, hi=0.05, passes=1, width=0.6)
    s.card('chitin')
    foot = [[126, 354], [150, 344], [196, 338], [246, 342], [284, 354]]
    s.add('form', points=foot, lo=0.5, hi=1.0, width=2.6)
    return s


def face():
    """The guitar head looking out of a crate: his two eyes between the boards, the long lit nose, the net and the coil of his scalp above."""
    s = Skin(96, 90, 5)
    s.card('colonial')
    s.box(rows=3, lo=0.1, hi=0.8)
    s.cast([[50, 116], [334, 116]], 40)
    s.add('hatch', region=quad(50, 112, 334, 268), lo=0.35, hi=1.0)
    #--- The cheeks and brow left as his lit rounds.
    for x in (112, 268):
        s.add('form', points=oval(x, 266, 40, 30), lo=0.0, hi=1.0, rim=1.0, width=0.8)
        s.add('shadow', points=oval(x, 266, 42, 32, 20, 0, np.pi), edge=oval(x, 266, 42, 32, 20, 0, np.pi), reach=26, hi=1.0, sharp=False)
    s.eye(116, 178, 40, 24, 0.12)
    s.eye(268, 178, 40, 24, -0.12)
    s.pipe([[192, 122], [190, 170], [192, 214], [192, 238]], [24, 22, 30, 46], ribs=0.0, hi=1.0)
    for y in range(212, 236, 6):
        s.line([[176, y], [192, y + 4], [208, y]], w=1.8)
    for x, q in ((168, 13), (216, 13), (192, 22)):
        s.add('ball', at=[x, 246 + (22 - q) * 0.3], r=q)
    #--- Scalp: the net at the west, the ribbed coil at the east.
    s.add('fill', points=quad(52, 32, 150, 108))
    s.add('hatch', region=quad(52, 32, 150, 108), lo=0.75, hi=1.0)
    for k in range(5):
        s.pipe([[54 + 24 * k, 34], [50 + 22 * k, 70], [54 + 20 * k, 106]], 8, ribs=0.4, hi=0.6, shade=False)
    for y in (48, 70, 92):
        s.pipe([[52, y], [100, y - 5], [150, y + 4]], 8, ribs=0.4, hi=0.6, shade=False)
    s.pipe([[166, 98], [186, 48], [240, 40], [270, 74], [330, 88]], [30, 44, 36], ribs=0.16)
    s.pipe([[62, 318], [130, 302], [192, 324], [254, 302], [322, 318]], [12, 22, 12], ribs=0.24)
    for x in (27, 357):
        for y in (48, 330):
            s.add('nut', at=[x, y], r=11)
    return s


def hoses():
    """A crate overgrown by his hoses: thick ribbed pipes in and out of sockets in the boards, plaited over each other, one cut and frayed."""
    s = Skin(96, 90, 6)
    s.card('turquesa')
    s.box(lo=0.2, hi=0.95)
    s.card('beige')
    for x, y in ((92, 80), (300, 72), (84, 292), (304, 300), (206, 318)):
        s.add('port', at=[x, y], r=25, ribbed=True)
    s.pipe([[92, 80], [130, 170], [240, 180], [304, 300]], 36, ribs=0.18)
    s.pipe([[300, 72], [276, 160], [150, 176], [84, 292]], 34, ribs=0.18)
    s.pipe([[18, 196], [90, 212], [170, 250], [206, 318]], [18, 24], ribs=0.22)
    s.pipe([[150, 28], [176, 84], [168, 120], [240, 128], [366, 176]], [18, 20, 26], ribs=0.22)
    s.pipe([[238, 238], [270, 226], [312, 222]], 20, ribs=0.22, cap2='fray')
    s.add('strap', path=[[208, 120], [222, 148]], width=12)
    for x, y in ((26, 48), (358, 48), (26, 332), (358, 332)):
        s.add('nut', at=[x, y], r=13)
    for x in (120, 260):
        s.add('ball', at=[x, 336], r=11)
    return s


def spine():
    """The carboneros' crate, burnt: charred boards checked into scales, a backbone grown up the middle and ribs clasping it from both sides."""
    s = Skin(96, 90, 7)
    s.card('bark')
    s.box(lo=0.4, hi=1.0)
    #--- Char: the checks burnt wood splits into.
    for _ in range(110):
        x, y = s.r.uniform(52, 330), s.r.uniform(34, 348)
        s.line([[x, y], [x + s.r.normal(0, 4), y + 8], [x + s.r.normal(0, 5), y + s.r.uniform(12, 20)]], w=2.4, weight=1.1)
    s.card('papel')
    for y in (76, 122, 168, 214, 260, 304):
        half = 142 - abs(y - 180) * 0.25
        for q in (-1, 1):
            s.pipe([[192 + q * 14, y - 8], [192 + q * half * 0.55, y - 20], [192 + q * half, y + 6], [192 + q * half * 0.93, y + 30]], [19, 17, 9], ribs=0.34, hi=0.85, cap2='ball')
    s.cast([[214, 40], [214, 346]], 20, side=(1, 0))
    s.add('vertebrae', path=[[192, 32], [194, 110], [190, 200], [194, 280], [192, 350]], width=50, gap=0.72)
    for x, y in ((26, 60), (358, 60), (26, 320), (358, 320)):
        s.add('nut', at=[x, y], r=12)
    return s


def fruit(paper='orange', wood='beige', seed=8):
    """A fruit crate of open slats, mangoes crowding behind them, each worked round with a ribbed stalk."""
    s = Skin(96, 90, seed)
    w, h = s.w, s.h
    s.card('brown')
    s.box(rows=1, post=0)
    inside = dense(quad(M + 6, 40, w - M - 6, h - M - 6))
    s.add('scribble', region=inside, density=2.0)
    s.add('hatch', region=inside, lo=0.9, hi=1.0)
    s.card(paper)
    for y, xs in ((100, (92, 192, 294)), (212, (62, 160, 262, 340)), (312, (100, 202, 300))):
        for x in xs:
            c = np.array([x + s.r.normal(0, 5), y + s.r.normal(0, 5)])
            t = s.r.uniform(-0.6, 0.6)
            turn = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
            egg = np.array([[-52, 4], [-40, -28], [-8, -42], [28, -36], [50, -10], [46, 18], [20, 38], [-18, 40], [-44, 26]]) @ turn + c
            s.add('form', points=egg, lo=0.0, hi=1.0, rim=0.9, width=4.5)
            low = curve(*(np.array([[50, -10], [46, 18], [20, 38], [-18, 40], [-44, 26]]) @ turn + c))
            s.add('shadow', points=np.vstack([low, (low * 0.45 + c * 0.55)[::-1]]), edge=low, reach=30, hi=1.0, sharp=False)
            s.pipe(np.array([[-8, -34], [-6, -48], [4, -56]]) @ turn + c, 10, ribs=0.4, shade=False)
            for _ in range(8):
                s.add('dot', at=c + [s.r.normal(-6, 16), s.r.normal(-6, 11)], r=1.6)
    s.card(wood)
    for y0 in (28, 146, 252, 330):
        y1 = min(y0 + 25, h - M)
        s.cast([[M, y1], [w - M, y1]], 16)
        s.board(M, y0, w - M, y1, lo=0.05, hi=0.8)
    s.posts(27, 40)
    s.pipe([[25, 66], [110, 120], [250, 96], [359, 150]], 15, ribs=0.3)
    s.pipe([[25, 300], [120, 262], [260, 306], [359, 262]], 15, ribs=0.3)
    for x, y in ((25, 66), (359, 150), (25, 300), (359, 262)):
        s.add('port', at=[x, y], r=15, ribbed=True)
    return s


def sea():
    """The ship's crate the sea brought in: grey split boards, hoses wrapped round it like arms with their suckers out, barnacles each a small
    ribbed eye, weed over its top."""
    s = Skin(118, 98, 9)
    w, h = s.w, s.h
    s.card('coral')
    s.box(top=36, rows=4, lo=0.1, hi=0.9, post=48)
    s.card('copperdark')
    arms = [([[14, 318], [120, 262], [230, 300], [330, 232], [456, 262]], [44, 34, 22]), ([[456, 78], [350, 132], [260, 92], [170, 152], [70, 122], [44, 178], [82, 204]], [46, 34, 14])]
    for sp, wd in arms:
        s.pipe(sp, wd, ribs=0.2)
        c = curve(*sp)
        for f in np.linspace(0.06, 0.88, 13):
            p = c[int(f * (len(c) - 1))]
            g = np.interp(f, np.linspace(0, 1, len(wd)), wd)
            s.add('port', at=p + [0, g * 0.32], r=max(4.5, g * 0.2))
    s.card('papel')
    for _ in range(36):
        x, y = s.r.uniform(18, w - 18), h - 16 - abs(s.r.normal(0, 26))
        s.add('port', at=[x, y], r=float(s.r.uniform(6, 12)), ribbed=True)
    s.card('olive')
    for x in np.linspace(26, w - 34, 13):
        n = s.r.uniform(30, 84)
        a = curve([x, 10], [x + s.r.normal(0, 7), 10 + n * 0.5], [x + s.r.normal(0, 14), 12 + n])
        g = np.linspace(8, 2, len(a))[:, None] * [1, 0]
        s.add('form', points=np.vstack([a - g, (a + g)[::-1]]), lo=0.0, hi=0.6, width=2.0)
        s.line(a, w=1.3)
        for f in (0.45, 0.75):
            s.add('ball', at=a[int(f * len(a))] + [s.r.choice([-9, 9]), 0], r=6.5)
    return s


def market():
    """The tall crate on Havana's market: two tiers, the upper a drum of coiled hose behind bars, the lower his ribbed cords clamped under a
    riveted band, as the guitar's neck, an eye let into the band."""
    s = Skin(112, 152, 10)
    w, h = s.w, s.h
    s.card('brown')
    s.box(top=34, rows=6, lo=0.15, hi=0.95, post=40)
    s.add('scribble', region=dense(quad(50, 80, w - 50, 272)), density=1.8)
    s.add('hatch', region=dense(quad(50, 80, w - 50, 272)), lo=0.85, hi=1.0)
    s.card('beige')
    a = np.linspace(0, 6.4 * np.pi, 60)
    s.pipe([[w / 2 + np.cos(q) * (160 - 6.6 * q), 176 + np.sin(q) * (88 - 3.3 * q)] for q in a], [30, 26, 20], ribs=0.2, shade=False)
    for x in np.linspace(96, w - 96, 5):
        s.pipe([[x, 74], [x, 180], [x, 276]], 14, ribs=0, hi=0.9)
    for y in (56, 270):
        s.cast([[M, y + 32], [w - M, y + 32]], 20)
        s.board(M, y, w - M, y + 32, lo=0.05, hi=0.8)
    for k, x in enumerate(np.linspace(66, w - 66, 8)):
        s.pipe([[x, 304], [x + (6 if k % 2 else -6), 410], [x, 510], [x, h - 34]], 34, ribs=0.2)
    s.card('gris')
    y0, y1 = 386, 456
    s.cast([[M, y1], [w - M, y1]], 26)
    s.add('form', points=quad(M, y0, w - M, y1), sharp=True, along=[[M, 421], [w - M, 421]], lo=0.05, hi=0.95, width=4)
    for y in (y0 + 10, y1 - 10):
        s.add('rivets', path=[[20, y], [w - 20, y]], spacing=22, r=3.4)
    s.add('port', at=[w / 2, 421], r=30, ribbed=True)
    for x in (52, w - 52):
        s.add('nut', at=[x, 421], r=17)
    s.card('brown')
    s.board(M, h - 40, w - M, h - M, lo=0.2, hi=1.0)
    return s


def hung():
    """The cajón hung in the ingenio: iron pipes crossing it from corner to corner into one great ribbed eye, nuts, molasses crept from it."""
    s = Skin(132, 104, 11)
    w, h = s.w, s.h
    s.card('copper')
    s.box(top=30, rows=4, lo=0.15, hi=0.95, post=52)
    s.card('gris')
    c = np.array([w / 2, 222.0])
    for q in ([60, 60], [w - 60, 60], [60, h - 44], [w - 60, h - 44]):
        q = np.array(q, float)
        n = np.array([-(q - c)[1], (q - c)[0]]) * 0.1
        s.pipe([q, (q + c) / 2 + n, c], [30, 38], ribs=0.18)
    for q in ([w / 2, 34], [w / 2, h - 10]):
        s.pipe([q, (np.array(q) + c) / 2, c], 26, ribs=0.22)
    s.add('form', points=oval(*c, 92, 92, 40), lo=0.2, hi=1.0, width=4)
    for a in np.arange(12) * np.pi / 6:
        s.add('nut', at=c + np.array([np.cos(a), np.sin(a)]) * 76, r=9)
    s.add('port', at=c, r=58, ribbed=True)
    for q in ('tl', 'tr', 'bl', 'br'):
        s.add('bracket', corner=[M if q[1] == 'l' else w - M, 31 if q[0] == 't' else h - M], size=78, arm=26, quadrant=q)
    s.card('chitin')
    for x, ln, wd in ((226, 62, 16), (262, 86, 22), (300, 56, 15)):
        s.drip(x, 270, ln, wd)
    return s


def coil():
    """One fat hose of the guitar's scalp coiled into the whole front of a crate, round and in to a socket, its tail out under the lid."""
    s = Skin(96, 90, 13)
    s.card('firebrick')
    s.box(lo=0.35, hi=1.0)
    s.card('beige')
    s.pipe([[366, 62], [300, 52], [192, 52]] + [[192 + np.cos(q) * (140 - 6.4 * (q + 1.5)), 196 + np.sin(q) * (134 - 6.4 * (q + 1.5))] for q in np.linspace(-1.1, 14.2, 44)],
           [30, 38, 36, 26], ribs=0.17)
    s.add('port', at=[192, 196], r=28, ribbed=True)
    s.add('strap', path=[[250, 306], [300, 342]], width=14)
    for x, y in ((26, 48), (358, 336), (26, 336)):
        s.add('nut', at=[x, y], r=12)
    return s


def fruitgreen():
    """The same crate of green mangoes in red slats."""
    return fruit('lime', 'copper', 18)


def cajoneye():
    """A camp cajón with a hose plugged from a ribbed eye to its corner; the eye east, clear of the man sitting on it."""
    s = Skin(80, 42, 14)
    w, h = s.w, s.h
    s.card('umber')
    s.box(top=26, rows=2, lo=0.1, hi=0.95, post=0)
    s.card('beige')
    s.pipe([[202, 94], [130, 130], [90, 70], [20, 104]], [26, 18], ribs=0.2)
    s.add('port', at=[228, 92], r=42, ribbed=True)
    s.add('port', at=[24, 106], r=15, ribbed=True)
    s.card('gris')
    for q in ('tl', 'tr', 'bl', 'br'):
        s.add('bracket', corner=[M if q[1] == 'l' else w - M, 28 if q[0] == 't' else h - M], size=36, arm=14, quadrant=q)
    return s


def cajon():
    """The low camp cajón he sits on: two boards, a ribbed handle between sockets, straps."""
    s = Skin(80, 42, 12)
    w, h = s.w, s.h
    s.card('snag')
    s.box(top=26, rows=2, lo=0.1, hi=0.9, post=34)
    s.card('gris')
    for x in (100, 220):
        s.add('strap', path=[[x, 28], [x, h - M]], width=15, spacing=18)
    s.pipe([[126, 66], [138, 108], [182, 108], [194, 66]], 17, ribs=0.24)
    for x in (126, 194):
        s.add('port', at=[x, 66], r=14, ribbed=True)
    for x in (22, w - 22):
        s.add('nut', at=[x, 92], r=10)
    return s


#--- Each skin's texture, and the card and drawn box (inclusive, game px) of the picture it took over, which it fills exactly: the box is what
#--- he pushes and stands on, so a new look never changes how a crate behaves.
BOARD, CAMP = ((96, 90), (2, 4, 94, 87)), ((80, 42), (0, 2, 79, 41))
GAME = {
    'HOSES': ('BP1930CRATEHOSES', *BOARD), 'SPINE': ('BP1931CRATESPINE', *BOARD), 'FACE': ('BP1932CRATEFACE', *BOARD),
    'FRUIT': ('BP1933CRATEFRUIT', *BOARD), 'WING': ('BP1934CRATEWING', *BOARD), 'FRUITGREEN': ('BP1935CRATEFRUITGREEN', *BOARD),
    'SEA': ('BP1936CRATESEA', (118, 98), (8, 3, 116, 97)), 'COIL': ('BP1937CRATECOIL', *BOARD), 'MOLASSES': ('BP1938CRATEMOLASSES', *BOARD),
    'HUNG': ('BP1939CRATEHUNG', (132, 104), (4, 4, 127, 100)), 'THORAX': ('BP1940CRATETHORAX', *BOARD), 'ABDOMEN': ('BP1941CRATEABDOMEN', *BOARD),
    'MARKET': ('BP1942CRATEMARKET', (134, 162), (12, 12, 121, 161)), 'CAJON': ('BP1943CAJONHANDLE', *CAMP), 'CAJONEYE': ('BP1944CAJONEYE', *CAMP)}
#--- Textures printed K times their size in the game: kit.py gives them their Scale and their size as he sees it.
PRINTED = {row[0] for row in GAME.values()}


def fit(name, out):
    """The drawn skin laid into the drawn box of the picture it takes over, as a texture of the game."""
    from PIL import Image
    texture, card, (x0, y0, x1, y1) = GAME[name]
    im = Image.open(os.path.join(out, name + '.png'))
    im = im.crop(im.getchannel('A').point(lambda a: 255 * (a >= 128)).getbbox()).resize(((x1 - x0 + 1) * K, (y1 - y0 + 1) * K), Image.LANCZOS)
    whole = Image.new('RGBA', (card[0] * K, card[1] * K))
    whole.paste(im, (x0 * K, y0 * K))
    whole.save(os.path.join(HERE, '..', '..', 'PMGuanabo2x4', 'Content', 'Images', 'Props', texture + '.png'))
    return texture


SKINS = {f.__name__.upper(): f for f in (thorax, wing, abdomen, molasses, face, hoses, spine, fruit, sea, market, hung, cajon, coil, fruitgreen, cajoneye)}


def render(job):
    """One skin drawn whole, its cards laid over each other."""
    name, out = job
    from PIL import Image
    import build
    s = SKINS[name]()
    whole = Image.new('RGBA', (s.w, s.h))
    for k, (paper, ops) in enumerate(s.cards):
        with open(os.path.join(out, f'{name}_{k}.json'), 'w', encoding='utf-8') as f:
            json.dump({'Size': [s.w, s.h], 'Seed': 1895 + s.seed * 10 + k, 'Paper': paper, 'Manner': 'biomech', 'Ops': ops}, f)
        im = build.draw(f'{name}_{k}', out).convert('RGBA')
        whole.alpha_composite(im)
    #--- Nothing outside the box: the game takes its body from what is drawn.
    from PIL import ImageChops, ImageDraw, ImageFilter
    mask = Image.new('L', whole.size)
    ImageDraw.Draw(mask).polygon([tuple(q) for q in s.outer], fill=255)
    whole.putalpha(ImageChops.multiply(whole.getchannel('A'), mask.filter(ImageFilter.MaxFilter(5))))
    whole.save(os.path.join(out, name + '.png'))
    return name


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('names', nargs='*')
    ap.add_argument('--preview', required=True)
    ap.add_argument('--game', action='store_true')
    ap.add_argument('--drawn', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.preview, exist_ok=True)
    names = a.names or list(SKINS)
    if not a.drawn:
        with ProcessPoolExecutor(8) as pool:
            for n in pool.map(render, [(n, a.preview) for n in names]):
                print(n)
    if a.game:
        import build
        textures = [fit(n, a.preview) for n in names]
        build.register(textures, dict.fromkeys(textures, True))
