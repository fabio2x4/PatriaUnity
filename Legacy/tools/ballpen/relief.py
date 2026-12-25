"""The plane as a thing with depth and an irregular shape, not a strip with a ruled top (Fabio, 2026-12-08, for L10, after Trine 2's
"spider" and "plane" frames in E:\\DVLPMNT\\Rotonda2x4\\Temp Images\\game refs\\trine 2). His line and its collision never move; only the
picture round it does:
- the far edge is a ragged horizon: low mounds rising behind, grass standing up along it, never dipping under the plane's far edge;
- the near edge comes forward and goes back in lobes and lumps, and under it the earth shows its own face: dark under the rim's
  overhang, its grain running down, roots and stones in it, grass hanging over;
- across the top face the column's mud is churned along his line in a ragged run that comes and goes, rain stands in puddles, and
  tussocks of grass and stones lie everywhere, smaller and flatter toward the back; tussocks crowd the far edge and stand on the rim.
Every edge is a function of world x (noise()), so a piece meets the next with no seam. A plan turns it on with "Relief" (terrain.py):
    {"Seed", "Far", "Near", "Lobe" (the edges' play), "Path": [back, front] (the mud's), "Tufts", "TuftHeight", "RimHeight", "Stones",
     "Puddles", "Roots", "BankStones", "Prints", "Calm": [{"From", "To", "Edges", "Path"}, ...], "Earthworks": true}
Each step of the walk line is drawn as earth, never a box (earthworks(), 2026-12-09), unless "Earthworks" is false.
Calm scales the edges' and the mud's play inside [From, To], eased over EASE. A piece's "Path" holds the mud card's paper.
"""
import numpy as np

from pen import smooth, blur
import motifs as M

EASE = 300
#--- Room the tread's card keeps over the far edge's highest point for the grass standing on it, and under the near edge for what hangs.
TOP_ROOM, FOOT_ROOM = 24, 46


def _hash(i, seed):
    v = np.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    return (v - np.floor(v)) * 2 - 1


def noise(x, period, seed):
    """Smooth value noise in [-1, 1] along world x, the same wherever it is asked."""
    u = np.asarray(x, float) / period
    i = np.floor(u)
    t = u - i
    t = t * t * (3 - 2 * t)
    s = (seed * 7 + period) % 9973
    return _hash(i, s) * (1 - t) + _hash(i + 1, s) * t


class Relief:
    def __init__(self, spec):
        self.seed = spec.get('Seed', 1895)
        self.far_a, self.near_a, self.lobe = spec.get('Far', 24), spec.get('Near', 28), spec.get('Lobe', 56)
        self.path_back, self.path_front = spec.get('Path', [22, 16])
        self.calm = spec.get('Calm', [])
        #--- Steps drawn as earth (earthworks()), unless the plan says "Earthworks": false.
        self.works = spec.get('Earthworks', True)
        self.spec = spec

    def n(self, wx, period, k=0):
        return noise(wx, period, self.seed + k)

    def _calm(self, wx, key):
        f = np.ones_like(np.asarray(wx, float))
        for c in self.calm:
            v = c.get(key, 1.0)
            d = np.maximum(c['From'] - wx, wx - c['To'])
            k = np.clip(d / EASE, 0, 1)
            f = f * (v + (1 - v) * k * k * (3 - 2 * k))
        return f

    def far(self, wx):
        """How far over the plane's far edge the horizon rises: mounds, never more than 4 under it."""
        raw = 0.45 * self.n(wx, 520) + 0.3 * self.n(wx, 170, 1) + 0.25 * self.n(wx, 70, 2) + 0.1 * self.n(wx, 23, 16)
        return self.far_a * self._calm(wx, 'Edges') * np.maximum(raw + 0.3, -4.0 / max(1, self.far_a))

    def near(self, wx):
        """How far under the plane's near edge the rim comes: a slow swell, a lobe now and then, lumps."""
        raw = 0.45 * self.n(wx, 500, 3) + 0.3 * self.n(wx, 150, 4) + 0.25 * self.n(wx, 66, 5)
        lobe = np.maximum(0.0, (self.n(wx, 800, 6) - 0.1) / 0.9) ** 1.3
        lumps = 6.0 * np.abs(self.n(wx, 24, 7)) + 3.0 * np.abs(self.n(wx, 9, 17))
        return self._calm(wx, 'Edges') * (self.near_a * np.maximum(raw + 0.3, -0.55) + self.lobe * lobe + lumps)

    def trodden(self, wx):
        """How trodden the face is at x, 0 to 1: stretches churned to mud by the column, stretches where the grass stands."""
        return np.clip((self.n(wx, 520, 13) + 0.25) / 0.7, 0, 1) * self._calm(wx, 'Path')

    def path(self, wx):
        """The churned mud's far and near edges, as distances over and under his line: ragged, wide where the column trod most, gone
        where the grass stands."""
        g = self.trodden(wx)
        back = self.path_back + 12 * self.n(wx, 260, 9) + 6 * self.n(wx, 40, 10) + 3 * self.n(wx, 13, 14)
        front = self.path_front + 10 * self.n(wx, 230, 11) + 5 * self.n(wx, 36, 12) + 3 * self.n(wx, 11, 15)
        return g * np.maximum(back, 0), g * np.maximum(front, 0)


#--- The ops (build.py) ------------------------------------------------------------------------------------------------------------------

def _line(line, w):
    p = M.span(line, -12, w + 12)
    return lambda x: np.interp(x, p[:, 0], p[:, 1]), p


def bank(sheet, line, depth=90, roots=6, stones=3):
    """The earth's own face under the plane's near rim, seen straight on: darkest under the rim's overhang, its grain running down,
    roots and stones in it."""
    w, h, r = sheet.w, sheet.h, sheet.rnd
    surf, top = _line(line, w)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    below = Y - surf(X)
    inside = below > 1
    blot = blur(r.random((h, w)).astype(np.float32), 14)
    blot = (blot - blot.mean()) / max(1e-6, blot.std())
    tone = np.clip(1.05 * np.exp(-below / 26) + 0.6 * np.exp(-below / depth) * np.clip(0.75 + 0.25 * blot, 0, 1.4), 0, 1) * inside
    for thr, turn, grow in M.HATCH:
        M.parallel(sheet, np.clip((tone - thr) / (1 - thr) * 1.5, 0, 1), 86 + turn, 2.5 * grow, (5, 18), 0.8, 0.9, bow=0.5, jitter=7)
    for _ in range(int(stones * w / 1000)):
        x = r.uniform(20, w - 20)
        M.pebble(sheet, (x, surf(x) + r.uniform(12, depth * 0.8)), r.uniform(4, 10), flat=r.uniform(0.6, 0.85))
    for _ in range(int(roots * w / 1000)):
        x = r.uniform(20, w - 20)
        M.root(sheet, (x, surf(x) + 2), r.uniform(78, 102), r.uniform(18, 64), width=r.uniform(0.9, 1.6), depth=2, clip=inside)


def hang(sheet, line, spacing=(14, 50), length=(5, 15), x0=0, x1=None):
    """Blades hanging over the rim, falling down its face a little out from it."""
    r = sheet.rnd
    p = smooth(line, step=1.0)
    x, end = x0 + r.uniform(0, spacing[0]), (x1 if x1 is not None else p[:, 0].max())
    while x < end:
        y = np.interp(x, p[:, 0], p[:, 1])
        for b in range(int(r.integers(2, 6))):
            L = r.uniform(*length)
            base = np.array([x + b * 2.2 + r.uniform(-1, 1), y - 1.0])
            dx = r.normal(0.5, 0.5) * L * 0.35
            sheet.pen(smooth([base, base + np.array([dx * 0.5, L * 0.5]), base + np.array([dx, L])], step=1.0), width=0.7, weight=1.0,
                      taper=(0.5, L * 0.7), wobble=0.1)
        x += r.uniform(*spacing)


def tussock(sheet, x, y, h, w, lean=0.0):
    """A clump of the sabana's grass standing up: one spiky body filled with the card's paper (the tips, notched between), fine blades
    drawn up it, the foot dark where the blades crowd."""
    r = sheet.rnd
    n = max(5, int(w / 1.8 + r.integers(0, 4)))
    tips, bases = [], []
    for b in range(n):
        u = (b + r.uniform(-0.35, 0.35)) / max(1, n - 1) - 0.5
        hh = h * r.uniform(0.55, 1.0) * (1 - 0.6 * abs(u) ** 1.3)
        base = np.array([x + u * w * 0.7, y + r.uniform(0, 1.2)])
        tips.append(base + np.array([(lean + 1.5 * u + r.normal(0, 0.16)) * hh, -hh]))
        bases.append(base)
    order = np.argsort([t[0] for t in tips])
    tips = [tips[i] for i in order]
    bases = [bases[i] for i in order]
    body = [np.array([x - w * 0.45, y + 1.5])]
    for i, t in enumerate(tips):
        body.append(t)
        if i < len(tips) - 1:
            nxt = tips[i + 1]
            low = max(t[1], nxt[1])
            body.append(np.array([(t[0] + nxt[0]) / 2, low + (y - low) * r.uniform(0.25, 0.55)]))
    body.append(np.array([x + w * 0.45, y + 1.5]))
    sheet.fill(np.array(body))
    for base, tip in zip(bases, tips):
        if r.random() < 0.75:
            mid = base + (tip - base) * 0.5 + np.array([r.normal(0, 0.8), 0])
            sheet.pen(smooth([base, mid, tip], step=1.0), width=0.5, weight=0.9, taper=(0.5, np.hypot(*(tip - base)) * 0.6), wobble=0.08)
    M.outline(sheet, np.array(body[len(body) // 2:]), width=0.6, weight=0.7, shade=0.6, pieces=(15, 40), retrace=0.0, curve=False)
    for _ in range(int(w * 1.2)):
        a = np.array([x + r.uniform(-0.45, 0.45) * w, y + 1.0])
        sheet.pen([a, a + np.array([r.normal(0, 1.0), -h * r.uniform(0.1, 0.32)])], width=0.6, weight=0.95, taper=(0.3, 2), wobble=0.05)


def grasses(sheet, far, near, line, count=24, height=26, edge=1.0, rim=False):
    """Tussocks across the face, smaller toward the far edge and crowding along it, so the horizon is clumps and gaps, not a rule; none
    on the near half reaching up to his feet. rim: on the near edge itself, for the card drawn over him."""
    w, r = sheet.w, sheet.rnd
    fy, _ = _line(far, w)
    ny, _ = _line(near, w)
    ly, _ = _line(line, w)
    spots = []
    if rim:
        x = r.uniform(0, 60)
        while x < w - 10:
            spots.append((x, ny(x) + r.uniform(2, 7), r.uniform(0.75, 1.15)))
            x += r.uniform(30, 160)
    else:
        x = r.uniform(0, 20)
        while edge and x < w - 8:
            spots.append((x, fy(x) + r.uniform(1, 9), r.uniform(0.4, 0.75)))
            x += r.uniform(6, 44) / edge
        for _ in range(int(count * w / 1000)):
            k = r.uniform(0.05, 1.0) ** 0.9
            x = r.uniform(10, w - 10)
            spots.append((x, fy(x) + (ny(x) - fy(x)) * k, 0.35 + 0.65 * k))
    for x, y, s in sorted(spots, key=lambda q: q[1]):
        if not 6 < x < w - 6:
            continue
        hh = height * s * r.uniform(0.5, 1.15)
        if not rim and y > ly(x) - 2:
            hh = min(hh, y - ly(x) - 5)
            if hh < 4:
                continue
        tussock(sheet, x, y, hh, max(4.0, hh * r.uniform(0.45, 0.8)), lean=r.normal(0.15, 0.15))


def shrubs(sheet, far, near, count=5, height=(12, 30), width=(28, 96)):
    """Low scrub along a far edge, its crowns in lobes over it, so the horizon is clumps and gaps (tools/ballpen/verge.py): filled with the
    card's paper, hatched on the side away from the light, only its upper outline drawn, its foot lost in the land."""
    w, r = sheet.w, sheet.rnd
    fy, _ = _line(far, w)
    x = r.uniform(0, 140)
    while x < w:
        bw, bh = r.uniform(*width), r.uniform(*height)
        base = fy(x) + r.uniform(4, 10)
        lobes = [(r.uniform(0.15, 0.85), r.uniform(0.18, 0.38), bh * r.uniform(0.6, 1.0)) for _ in range(r.integers(2, 6))]
        ts = np.linspace(0, 1, 40)
        lift = np.max([hh * np.sqrt(np.clip(1 - ((ts - c) / rr) ** 2, 0, 1)) for c, rr, hh in lobes], 0)
        lift = np.maximum(lift, bh * 0.25 * np.sin(np.pi * ts))
        top = np.array([[x - bw / 2 + t * bw, base - l + r.normal(0, 0.6)] for t, l in zip(ts, lift)])
        poly = np.vstack([top, [[x + bw / 2, base + 6], [x - bw / 2, base + 6]]])
        if 6 < x < w - 6:
            sheet.fill(poly)
            M.hatch(sheet, region=poly, angle=62, spacing=2.6, length=(6, 16), passes=2, width=0.7, weight=0.85, lo=0.12, hi=0.7)
            M.outline(sheet, top, width=0.9, weight=0.8, shade=0.5, pieces=(20, 60), retrace=0.1, curve=False)
        x += bw * r.uniform(0.6, 1.0) + r.uniform(20, 1000 / max(count, 0.1))


def stones(sheet, far, near, count=3):
    """Stones lying on the face, smaller and flatter toward the far edge."""
    w, r = sheet.w, sheet.rnd
    fy, _ = _line(far, w)
    ny, _ = _line(near, w)
    for _ in range(int(count * w / 100)):
        x = r.uniform(14, w - 14)
        k = r.uniform(0.04, 0.96) ** 0.8
        M.pebble(sheet, (x, fy(x) + (ny(x) - fy(x)) * k), (1.2 + 5.2 * k) * r.uniform(0.7, 1.3) * (1.8 if r.random() < 0.08 else 1), flat=0.3 + 0.3 * k)


def patches(sheet, far, near, back, front, prints=40):
    """The mud the column has churned up along his line: one ragged run of it between back and front, pinching out where the grass
    stands, and clots of it flung either side; its far lip shaded where the mud sinks from the grass, hoof prints in it."""
    w, h, r = sheet.w, sheet.h, sheet.rnd
    fy, _ = _line(far, w)
    ny, _ = _line(near, w)
    by, _ = _line(back, w)
    fr, _ = _line(front, w)
    xs = np.arange(-12, w + 13, 2.0)
    bp, fp = np.column_stack([xs, by(xs)]), np.column_stack([xs, np.maximum(fr(xs), by(xs))])
    m = np.zeros((h, w), bool)
    run = np.vstack([bp, fp[::-1]])
    sheet.fill(run)
    m |= sheet.mask(run)
    clots = []
    for _ in range(int(w / 26)):
        x = r.uniform(8, w - 8)
        width = fr(x) - by(x)
        if width < 6:
            continue
        y = (by(x) if r.random() < 0.5 else fr(x)) + r.normal(0, 5)
        k = np.clip((y - fy(x)) / max(1, ny(x) - fy(x)), 0, 1)
        rx = r.uniform(5, 22) * (0.5 + 0.5 * k) * min(1.0, width / 30)
        ry = rx * r.uniform(0.2, 0.34)
        t = np.linspace(0, 2 * np.pi, 11)[:-1]
        pts = np.column_stack([x + rx * np.cos(t) * r.uniform(0.7, 1.2, len(t)), y + ry * np.sin(t) * r.uniform(0.6, 1.25, len(t))])
        p = smooth(pts, closed=True)
        sheet.fill(p)
        m |= sheet.mask(p)
        clots.append(p)
    up = np.vstack([np.zeros((1, w), bool), m[:-1]])
    shade = np.clip(blur((m & ~up).astype(np.float32), 2.5) * 6, 0, 1)
    blot = blur(r.random((h, w)).astype(np.float32), 10)
    blot = (blot - blot.mean()) / max(1e-6, blot.std())
    tone = np.clip(0.75 * shade + 0.22 + 0.12 * blot, 0, 1) * m
    M.parallel(sheet, np.clip(tone * 1.4, 0, 1), 2, 2.8, (5, 18), 0.75, 0.8, bow=0.3, jitter=4)
    ys, xs = np.nonzero(m)
    for _ in range(int(prints * w / 1000)) if len(xs) else ():
        i = int(r.integers(len(xs)))
        x, y = float(xs[i]), float(ys[i])
        k = np.clip((y - fy(x)) / max(1, ny(x) - fy(x)), 0, 1)
        s = 0.6 + 0.7 * k
        a = np.linspace(np.pi * 0.1, np.pi * 0.9, 8)
        sheet.pen(np.column_stack([x + 3.2 * s * np.cos(a), y - 1.3 * s * np.sin(a)]), width=0.8, weight=0.9, taper=(1, 1), wobble=0.1)
    #--- Its far lip drawn where it is a lip at all; the near one left to the change of paper.
    gap = (fp[:, 1] - bp[:, 1]) > 3
    for a_, b_ in M.runs(gap):
        if b_ - a_ > 4:
            M.outline(sheet, bp[a_:b_], width=0.85, weight=0.7, shade=0.2, pieces=(20, 80), retrace=0.0, curve=False)
    for p in clots:
        top = p[p[:, 1] < np.median(p[:, 1])]
        if len(top) > 3:
            sheet.pen(top[np.argsort(top[:, 0])], width=0.7, weight=0.55, taper=(2, 2), wobble=0.1)


def puddles(sheet, far, near, back=None, front=None, count=2.0, rings=2, faces=()):
    """Rain standing in the hollows: mostly in the mud, a few in the grass; flat ovals flatter toward the back, the far bank dark in
    them, rings where the drops fall."""
    w, h, r = sheet.w, sheet.h, sheet.rnd
    fy, _ = _line(far, w)
    ny, _ = _line(near, w)
    by = _line(back, w)[0] if back else None
    fr = _line(front, w)[0] if front else None
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(int(round(count * w / 1000 * r.uniform(0.6, 1.4)))):
        rx0 = r.uniform(18, 64)
        x = r.uniform(rx0 + 24, w - rx0 - 34)
        #--- Most in the mud along his line.
        if by is not None and r.random() < 0.7:
            y = by(x) + (fr(x) - by(x)) * r.uniform(0.2, 0.8)
        else:
            y = fy(x) + (ny(x) - fy(x)) * r.uniform(0.15, 0.9)
        k = np.clip((y - fy(x)) / max(1, ny(x) - fy(x)), 0, 1)
        s = 0.45 + 0.55 * k
        rx = rx0 * s
        #--- Water does not stand on a step's face.
        if any(a - rx - 40 < x < b + rx + 40 for a, b, _ in faces):
            continue
        ry = rx * r.uniform(0.13, 0.2) * (0.7 + 0.3 * k)
        t = np.linspace(0, 2 * np.pi, 15)[:-1]
        pts = np.column_stack([x + rx * np.cos(t) * r.uniform(0.8, 1.12, len(t)), y + ry * np.sin(t) * r.uniform(0.75, 1.15, len(t))])
        p = smooth(pts, closed=True)
        sheet.fill(p)
        m = sheet.mask(p)
        tone = 0.85 * np.exp(-np.maximum(Y - (y - ry), 0) / max(1.5, ry * 0.55)) * m
        M.parallel(sheet, np.clip(tone, 0, 1), 0, 2.0, (5, 18), 0.7, 0.8, bow=0.2, jitter=2)
        for _ in range(int(r.integers(0, rings + 1))):
            cx, cy = x + r.uniform(-0.6, 0.6) * rx, y + r.uniform(-0.2, 0.5) * ry
            rr = r.uniform(2, 5) * s
            a = np.linspace(0, 2 * np.pi, 20)
            sheet.pen(np.column_stack([cx + rr * np.cos(a), cy + rr * 0.32 * np.sin(a)]), width=0.5, weight=0.6, taper=(0, 0), wobble=0, closed=True)
        M.outline(sheet, pts, closed=True, width=0.9, weight=0.9, shade=0.6, pieces=(30, 90), retrace=0.15)


OPS = {'bank': bank, 'hang': hang, 'grasses': grasses, 'shrubs': shrubs, 'stones': stones, 'patches': patches, 'puddles': puddles}


#--- For terrain.py --------------------------------------------------------------------------------------------------------------------

STEP = 4.0

#--- Earthworks (Fabio, 2026-12-09, L12's ditch: "a total square ... like playing on a carton box world"). A step in the walk line is
#--- drawn as earth, never as a box: its face battered, gullied and bulging where it slumps, its crest worn round, its toe filled with
#--- what fell; any other sharp turn of the line worn round too. Only the picture moves: the walk line and its collision stay.
#--- A step: segments steeper than STEEP (about 72 degrees) rising RISE or more together.
RISE, STEEP = 36.0, 3.0
#--- Any other turn sharper than this many degrees is worn round over up to BEND px each side.
TURN, BEND = 12.0, 44.0


def steps(line):
    """The runs of steep segments in a world walk line, each (x, y) at its foot and (x, y) at its top, west to east."""
    out, run = [], None
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        dy = y1 - y0
        steep = abs(dy) >= STEEP * max(x1 - x0, 1e-6) and abs(dy) > 0
        if steep and run and np.sign(dy) == np.sign(run[3] - run[1]):
            run = (run[0], run[1], x1, y1)
            continue
        if run and abs(run[3] - run[1]) >= RISE:
            out.append(run)
        run = (x0, y0, x1, y1) if steep else None
    if run and abs(run[3] - run[1]) >= RISE:
        out.append(run)
    return out


def _bezier(a, c, b, n=10):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.asarray(a, float) + 2 * (1 - t) * t * np.asarray(c, float) + t * t * np.asarray(b, float)


def face(run, seed):
    """One step drawn as earth, as (x, y) points west to east from where its toe leaves the low ground to where its crest meets the
    high one; and how much of it is the face, (x0, x1, lit): lit when it faces west, toward the light."""
    xa, ya, xb, yb = run
    h = abs(yb - ya)
    lo, hi = max(ya, yb), min(ya, yb)
    s = 1.0 if yb < ya else -1.0
    xm = (xa + xb) / 2
    #--- In u, across the step from its low side to its high one: the batter all out over the low side, since he stands on the crest
    #--- where the line has it; the toe's fillet, and the crest worn round down the face more than back along the top.
    b = float(np.clip(0.13 * h, 8, 48))
    toe, crest = -b, 0.0
    rt, rc, back = float(np.clip(0.3 * h, 8, 36)), float(np.clip(0.2 * h, 6, 26)), float(np.clip(0.08 * h, 3, 8))
    k = (seed * 31 + int(xm)) % 9973
    ys = np.linspace(lo, hi, max(4, int(h / 5)))
    t = (lo - ys) / h
    amp = min(7.0, 2.0 + 0.03 * h)
    #--- Gullies and lumps down the face, and its belly slumped out toward the low side.
    u = toe + (crest - toe) * t + amp * (0.6 * noise(ys, 38, k) + 0.4 * noise(ys, 11, k + 1)) - 0.18 * b * np.sin(np.pi * t) ** 1.5
    #--- Never into the high ground near the top, or the crest would sink from under his feet.
    u = np.where(t > 0.6, np.minimum(u, crest), u)
    u[0], u[-1] = toe, crest
    body = np.column_stack([u, ys])
    #--- The toe's fillet from the low ground onto the face, and the crest worn round onto the high ground.
    i = int(np.searchsorted(-(body[:, 1] - lo), rt * 0.8))
    i = min(max(i, 1), len(body) - 3)
    j = int(np.searchsorted(-(body[:, 1] - lo), h - rc * 0.8))
    j = min(max(j, i + 1), len(body) - 2)
    pts = np.vstack([_bezier((toe - rt, lo), (toe, lo), body[i]), body[i + 1:j], _bezier(body[j], (crest, hi), (crest + back, hi))])
    x = xm + s * pts[:, 0]
    out = np.column_stack([x, pts[:, 1]])[::int(s)]
    #--- West to east and never doubling back, as a walk line runs.
    for q in range(1, len(out)):
        out[q, 0] = max(out[q, 0], out[q - 1, 0] + 0.2)
    return out, (min(xm + s * toe, xm + s * crest), max(xm + s * toe, xm + s * crest), s > 0)


def worn(line, at_x, r):
    """The line's corner at at_x worn round over r each side (less where its segments are shorter), as a few points."""
    p = np.asarray(line, float)
    i = int(np.argmin(np.abs(p[:, 0] - at_x)))
    a, c, b = p[i - 1], p[i], p[i + 1]
    ra, rb = min(r, 0.45 * np.hypot(*(c - a))), min(r, 0.45 * np.hypot(*(b - c)))
    da, db = (a - c) / max(1e-6, np.hypot(*(a - c))), (b - c) / max(1e-6, np.hypot(*(b - c)))
    return _bezier(c + da * ra, c, c + db * rb, 8)


def earthworks(world, seed):
    """The walk line as drawn: every step an earth face (face()), every other sharp turn worn round; and the faces, (x0, x1, lit)."""
    line = [tuple(map(float, q)) for q in world]
    runs = steps(line)
    cuts, faces = [], []
    for run in runs:
        pts, f = face(run, seed)
        cuts.append(pts)
        faces.append(f)
    #--- Plain turns, away from any step.
    near_step = lambda x: any(c[0, 0] - BEND <= x <= c[-1, 0] + BEND for c in cuts)
    for k in range(1, len(line) - 1):
        (x0, y0), (x1, y1), (x2, y2) = line[k - 1], line[k], line[k + 1]
        if x1 - x0 < 1 or x2 - x1 < 1 or near_step(x1):
            continue
        turn = np.degrees(abs(np.arctan2(y2 - y1, x2 - x1) - np.arctan2(y1 - y0, x1 - x0)))
        if turn > TURN:
            cuts.append(worn(line, x1, BEND))
    out = list(line)
    for c in sorted(cuts, key=lambda c: c[0, 0]):
        a, b = c[0, 0], c[-1, 0]
        out = [q for q in out if q[0] < a] + [tuple(q) for q in c] + [q for q in out if q[0] > b]
    return out, faces


def edges(rel, x0, W, line, fd, nd, world=None):
    """A piece's far edge, near edge and the mud's edges in world y at its x from -12 to W + 12, and its smooth near edge (the earth's tone
    line); line, fd, nd are the walk line and the plane's depth at the line's points. world: the whole plan's walk line in world x, so a
    step drawn as earth (earthworks()) runs on across the seam; and the faces this piece holds, in piece x, for the face's own shade."""
    lx = [x for x, _ in line]
    from terrain import at
    drawn, faces = earthworks(world if world is not None else [(x0 + x, y) for x, y in line], rel.seed) if rel.works else (None, [])
    xs = np.arange(-12, W + 12 + 0.1, STEP)
    if drawn:
        xs = np.unique(np.concatenate([xs, [x - x0 for x, _ in drawn if -12 < x - x0 < W + 12]]))
        ly = np.array([at(drawn, x0 + x) for x in xs])
    else:
        ly = np.array([at(line, x) for x in xs])
    wx = x0 + xs
    f, n = np.interp(xs, lx, fd), np.interp(xs, lx, nd)
    back, front = rel.path(wx)
    #--- No mud up a face.
    bare = np.ones_like(xs)
    for a, b, _ in faces:
        bare *= np.clip(np.maximum(a - 30 - wx, wx - b - 30) / 30, 0, 1)
    back, front = back * bare, front * bare
    pts = lambda ys: [[round(float(x), 1), round(float(y), 1)] for x, y in zip(xs, ys)]
    mine = [[round(a - x0, 1), round(b - x0, 1), lit] for a, b, lit in faces if b > x0 - 12 and a < x0 + W + 12]
    return dict(far=pts(ly - f - rel.far(wx)), near=pts(ly + n + rel.near(wx)), back=pts(ly - back), front=pts(ly + front),
                trodden=[[round(float(x), 1), round(float(v), 2)] for x, v in zip(xs, rel.trodden(wx))],
                smooth=pts(ly + n + rel.near_a * 0.45 * rel._calm(wx, 'Edges')), line=pts(ly), faces=mine)


def shifted(pts, dy):
    return [[x, round(y + dy, 1)] for x, y in pts]
