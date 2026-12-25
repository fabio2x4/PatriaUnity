"""The ballpen vocabulary: the marks Fabio's drawings are made of, and the biomechanical pieces he grows into them.

Every op takes the sheet first and works in sheet pixels, y down. A drawing file names these ops in order (see build.py).
"""
import numpy as np
from pen import smooth, resample, normals, blur

HATCH = ((0.0, 0, 1.0), (0.38, 52, 1.15), (0.66, -38, 1.3))   # each pass: tone it starts at, turn from the first, spacing


def form_tone(sheet, m, lo=0.08, hi=0.85, rim=0.35):
    """Tone over a region: dark on the side away from the light, darker still at that rim, the lit side left to the paper."""
    t = np.zeros(m.shape, np.float32)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return t
    x0, x1, y0, y1 = max(0, xs.min() - 8), min(sheet.w, xs.max() + 9), max(0, ys.min() - 8), min(sheet.h, ys.max() + 9)
    sub = m[y0:y1, x0:x1]
    sx, sy = sheet.shadow
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    cx, cy = xs.mean(), ys.mean()
    #--- A shape cut by a side the drawing Joins goes on in the next picture: its light cannot change toward that side, or each join is
    #--- a hard line, dark against light (L12's railway land, 2026-12-09). It is shaded across the other way only, about its middle.
    joins = getattr(sheet, 'joins', '')
    if 'x' in joins and (xs.min() == 0 or xs.max() == sheet.w - 1):
        sx, cy = 0.0, (ys.min() + ys.max()) / 2
    if 'y' in joins and (ys.min() == 0 or ys.max() == sheet.h - 1):
        sy, cx = 0.0, (xs.min() + xs.max()) / 2
    ext = max(1.0, np.abs((xs - cx) * sx + (ys - cy) * sy).max())
    u = np.clip(0.5 + 0.5 * ((X - cx) * sx + (Y - cy) * sy) / ext, 0, 1)
    r = max(2, int(min(x1 - x0, y1 - y0) * 0.12))
    edge = 1 - np.clip(blur(sub.astype(np.float32), r) * 2, 0, 1)
    v = lo + (hi - lo) * u ** 1.4 + rim * edge * np.clip(2 * u - 1, 0, 1)
    t[y0:y1, x0:x1] = np.where(sub, np.clip(v, 0, 1), 0)
    return t


def parallel(sheet, tone, angle, spacing, length=(12, 36), width=0.8, weight=0.9, bow=0.8, jitter=4, bleed=0):
    """Short parallel strokes at an angle wherever tone is above nothing, each as heavy as the tone under it.
    bleed: strokes start up to that far past the left and right edges, reading the edge's tone, so no faint fringe shows there."""
    ys, xs = np.nonzero(tone > 0.02)
    if not len(xs):
        return
    r = sheet.rnd
    th = np.radians(angle)
    d, n = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    corners = np.array([[xs.min() - bleed, ys.min()], [xs.max() + bleed, ys.min()], [xs.min() - bleed, ys.max()], [xs.max() + bleed, ys.max()]], float)
    pn, pd = corners @ n, corners @ d
    c = pn.min() + r.uniform(0, spacing)
    t = np.arange(pd.min() - 2, pd.max() + 2, 1.0)
    while c < pn.max():
        pts = c * n + t[:, None] * d
        xi, yi = pts[:, 0].astype(int), pts[:, 1].astype(int)
        ok = (xi >= -bleed) & (xi < sheet.w + bleed) & (yi >= 0) & (yi < sheet.h)
        xi = np.clip(xi, 0, sheet.w - 1)
        on = np.zeros(len(t), bool)
        on[ok] = tone[yi[ok], xi[ok]] > 0.02
        for a, b in runs(on):
            pos = a
            while pos < b - 2:
                end = min(b, pos + int(r.uniform(*length)))
                stroke(sheet, pts[pos], pts[end - 1], n, width, weight, tone, bow, jitter)
                pos = end + int(r.uniform(-2, 4))
        c += spacing * r.uniform(0.8, 1.2)


def runs(on):
    e = np.diff(np.concatenate([[0], on.astype(np.int8), [0]]))
    return zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0])


def swirl(sheet, x, y):
    """A slow field of turns, so a run of hatching shifts direction in patches as a hand's does."""
    if getattr(sheet, '_swirl', None) is None:
        f = blur(sheet.rnd.random((sheet.h, sheet.w)).astype(np.float32), 40)
        sheet._swirl = (f - f.mean()) / max(1e-6, f.std())
    #--- Level at a joined side (Joins x): the next picture's strokes come in level there too, so no turn of the hand stops at a line (2026-12-10).
    calm = float(np.clip(min(x, sheet.w - x) / 120, 0, 1)) if 'x' in getattr(sheet, 'joins', '') else 1.0
    return calm * sheet._swirl[int(np.clip(y, 0, sheet.h - 1)), int(np.clip(x, 0, sheet.w - 1))]


def stroke(sheet, a, b, n, width, weight, tone, bow, jitter):
    r = sheet.rnd
    turn = np.radians(r.uniform(-jitter, jitter) + 9 * swirl(sheet, *a))
    v = b - a
    v = np.array([v[0] * np.cos(turn) - v[1] * np.sin(turn), v[0] * np.sin(turn) + v[1] * np.cos(turn)])
    m = a + v / 2 + n * r.uniform(-bow, bow)
    sheet.pen(smooth([a, m, a + v], step=1.0), width=width, weight=weight * r.uniform(0.8, 1.1), taper=(3, 6), tone=tone, wobble=0.15)


def hatch(sheet, region=None, m=None, tone=None, angle=62, spacing=3.0, length=(12, 36), passes=3, width=0.8, weight=0.9, lo=0.08, hi=0.85, rim=0.35, along=None):
    """Tone built the ballpoint way: one pass of strokes, then crossing passes only where it is darker.
    along runs the strokes down a spine and shades it round, as form's does, with no contour: one limb of a branching log."""
    if m is None:
        m = sheet.mask(smooth(region, closed=True))
    if along is not None:
        lengthwise(sheet, round_tone(across(sheet, along, m), lo, hi) * m, along, spacing=spacing * 0.65, passes=passes)
        return
    if tone is None:
        tone = form_tone(sheet, m, lo, hi, rim)
    #--- Across a side the drawing Joins, strokes come in from past it as they would on one sheet, or the hatching thins at the join.
    bleed = 48 if 'x' in getattr(sheet, 'joins', '') else 0
    for thr, turn, grow in HATCH[:passes]:
        field = np.clip((tone - thr) / (1 - thr) * 1.5, 0, 1) * m
        parallel(sheet, field, angle + turn, spacing * grow, length, width, weight, bleed=bleed)


def outline(sheet, points, closed=False, width=1.6, weight=1.0, shade=0.5, pieces=(70, 200), retrace=0.3, curve=True):
    """A contour as a hand draws it: in overlapping pieces, retraced here and there, heavier on the side away from the light."""
    p = smooth(points, closed=closed, step=1.0) if curve else resample(np.vstack([points, points[:1]]) if closed else points, 1.0)
    if closed:
        p = np.vstack([p, p[:12]])
    r = sheet.rnd
    i = 0
    while i < len(p) - 2:
        j = min(len(p), i + int(r.uniform(*pieces)))
        seg = p[max(0, i - 4):j]
        sheet.pen(seg, width=width, weight=weight, taper=(4, 6), shade=shade, wobble=0.3)
        if r.random() < retrace:
            sheet.pen(seg + r.normal(0, 0.5, 2), width=width * 0.7, weight=weight * 0.6, taper=(8, 10), shade=shade, wobble=0.4)
        i = j
    return p


def form(sheet, points, angle=62, spacing=3.0, lo=0.08, hi=0.85, rim=0.35, width=1.6, passes=3, fill=True, along=None, sharp=False, fine=False):
    """A closed shape drawn and shaded: paper inside, its contour, its tone in hatching.
    along gives it a spine: strokes run down it and it is shaded round, as his leaves are. sharp keeps straight edges and corners;
    fine lays the hatching closer and thinner, as on the flower sheet."""
    p = shape(points, sharp)
    if fill:
        sheet.fill(p)
    m = sheet.mask(p)
    if along is not None:
        lengthwise(sheet, round_tone(across(sheet, along, m), lo, hi) * m, along, spacing=spacing * 0.65)
    elif fine:
        hatch(sheet, m=m, angle=angle, spacing=spacing * 0.65, length=(16, 48), passes=passes, width=0.6, lo=lo, hi=hi, rim=rim)
    else:
        hatch(sheet, m=m, angle=angle, spacing=spacing, passes=passes, lo=lo, hi=hi, rim=rim)
    outline(sheet, points, closed=True, width=width, curve=not sharp)


def shape(points, sharp=False):
    """A closed outline: through the points as a curve, or sharp, straight from corner to corner."""
    return resample(np.vstack([points, points[:1]]), 1.0) if sharp else smooth(points, closed=True)


#--- The flower sheet's manner (2026-10-28): strokes that run along a form, a round form shaded with its lit stripe and its
#--- core shadow, pipes as dense grooves, and shadows cast where one part lies over another.
def across(sheet, spine, m):
    """Where each pixel of a region lies across a spine: -1 at its lit edge, 1 at its shadow edge, 0 down the middle."""
    sp = smooth(spine, step=2.0)
    n, _ = normals(sp)
    ys, xs = np.nonzero(m)
    out = np.zeros(m.shape, np.float32)
    if not len(xs):
        return out
    P = np.column_stack([xs, ys]).astype(np.float32) + 0.5
    S = sp.astype(np.float32)
    j = np.empty(len(P), int)
    for k in range(0, len(P), 4096):
        j[k:k + 4096] = np.argmin(((P[k:k + 4096, None, :] - S[None]) ** 2).sum(-1), axis=1)
    off = ((P - S[j]) * n[j]).sum(1)
    #--- Each side's half width at each sample of the spine, steadied along it.
    half = np.ones((len(sp), 2))
    for side, sel in ((0, off < 0), (1, off >= 0)):
        np.maximum.at(half[:, side], j[sel], np.abs(off[sel]))
        k = np.ones(9) / 9
        half[:, side] = np.maximum(np.convolve(np.pad(half[:, side], 4, mode='edge'), k, 'valid'), 1)
    u = np.clip(off / np.where(off < 0, half[j, 0], half[j, 1]), -1, 1)
    out[ys, xs] = u * np.clip((n[j] @ sheet.shadow) * 1.6, -1, 1)
    return out


def round_tone(s, lo=0.1, hi=0.9):
    """A round form's tone across it: the paper in a stripe on the lit side, the core shadow past the middle, a little light bounced back at the far edge."""
    t = np.clip((s + 0.55) / 1.2, 0, 1)
    v = lo + (hi - lo) * t * t * (3 - 2 * t)
    v *= 1 - 0.8 * np.exp(-((s + 0.4) / 0.22) ** 2)
    v -= 0.22 * (hi - lo) * np.exp(-((s - 0.93) / 0.12) ** 2)
    return np.clip(v, 0, 1).astype(np.float32)


def lengthwise(sheet, tone, spine, spacing=2.2, length=(18, 54), width=0.6, weight=0.7, passes=3, cross=40):
    """Tone in strokes running along a spine: offset copies of it broken where the tone is light, a second pass between them where
    it is darker, and short crossing strokes only in the darkest."""
    sp = smooth(spine, step=1.0)
    if len(sp) < 2:
        return
    a, b = sp[1] - sp[0], sp[-1] - sp[-2]
    a, b = a / max(1e-6, np.hypot(*a)), b / max(1e-6, np.hypot(*b))
    sp = np.vstack([sp[0] - a * np.arange(40, 0, -1)[:, None], sp, sp[-1] + b * np.arange(1, 41)[:, None]])
    n, _ = normals(sp)
    ys, xs = np.nonzero(tone > 0.02)
    if not len(xs):
        return
    r = sheet.rnd
    pick = r.choice(len(xs), min(len(xs), 3000), replace=False)
    P = np.column_stack([xs[pick], ys[pick]]).astype(np.float32)
    S = sp.astype(np.float32)
    j = np.argmin(((P[:, None, :] - S[None]) ** 2).sum(-1), axis=1)
    off = ((P - S[j]) * n[j]).sum(1)
    lo, hi = off.min() - 3, off.max() + 3
    d = sp[-1] - sp[0]
    turn = np.degrees(np.arctan2(d[1], d[0]))
    for k, (thr, shift, grow) in enumerate(((0.0, 0.0, 1.0), (0.4, 0.5, 1.1), (0.68, 0.25, 1.3))[:passes]):
        field = np.clip((tone - thr) / (1 - thr) * (1.0 if k == 0 else 1.3), 0, 1)
        if k == 2:
            parallel(sheet, field, turn + cross, spacing * 1.3, (6, 16), width, weight)
            continue
        c = lo + spacing * (shift + r.uniform(0, 0.3))
        while c < hi:
            pts = sp + n * c
            xi, yi = pts[:, 0].astype(int), pts[:, 1].astype(int)
            ok = (xi >= 0) & (xi < sheet.w) & (yi >= 0) & (yi < sheet.h)
            on = np.zeros(len(pts), bool)
            on[ok] = field[yi[ok], xi[ok]] > 0.02
            for s0, s1 in runs(on):
                pos = s0
                while pos < s1 - 2:
                    end = min(s1, pos + int(r.uniform(*length)))
                    sheet.pen(pts[pos:end] + r.normal(0, 0.3, 2), width=width, weight=weight * r.uniform(0.8, 1.1), taper=(4, 8), tone=field, wobble=0.2)
                    pos = end + int(r.uniform(-3, 3))
            c += spacing * grow * r.uniform(0.85, 1.15)


def shadow(sheet, points, edge, reach=18, hi=0.95, lo=0.0, sharp=True, spacing=1.8):
    """A shadow cast on what is already drawn, darkest at the edge that casts it and gone by reach: under a cornice, a leaf, an eave."""
    m = sheet.mask(shape(points, sharp))
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    e = resample(np.asarray(edge, float), 1.0).astype(np.float32)
    P = np.column_stack([xs, ys]).astype(np.float32) + 0.5
    dist = np.empty(len(P), np.float32)
    for k in range(0, len(P), 4096):
        dist[k:k + 4096] = np.sqrt(((P[k:k + 4096, None, :] - e[None]) ** 2).sum(-1).min(1))
    tone = np.zeros(m.shape, np.float32)
    tone[ys, xs] = lo + (hi - lo) * (1 - np.clip(dist / reach, 0, 1)) ** 1.3
    lengthwise(sheet, tone, edge, spacing=spacing)


def tube(sheet, spine, width=16, ribs=None, bow=0.35, cap=None, cap2=None, bands=(), plate=None, body=True, weight=1.0, contour=1.4, style='rib', hi=0.95, even=False):
    """A ribbed conduit, his signature piece: two contours, and C-shaped ribs that are firm on the shadow side and fade before the lit one.
    style 'groove' is the flower sheet's pipe: shaded round in strokes along it, and grooves close together, dark across the shadow
    side and thinning to paper ridges in the lit stripe; hi is its darkest, lower for a pale pipe such as a clay tile.
    even spaces the ribs exactly ribs x width from the start, so a strand cut to a multiple of that repeats."""
    groove = style == 'groove'
    ribs = (0.2 if groove else 0.22) if ribs is None else ribs
    sp = smooth(spine, step=1.0)
    n, d = normals(sp)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    L = s[-1]
    ws = np.atleast_1d(np.asarray(width, float))
    w = np.interp(s, np.linspace(0, L, len(ws)), ws) if len(ws) > 1 else np.full(len(s), ws[0])
    left, right = sp + n * (w / 2)[:, None], sp - n * (w / 2)[:, None]
    if body:
        sheet.fill(np.vstack([left, right[::-1]]))
    tone = None
    if groove:
        m = sheet.mask(np.vstack([left, right[::-1]]))
        T = round_tone(across(sheet, sp[::4] if len(sp) > 8 else sp, m), 0.12, hi) * m
        lengthwise(sheet, np.clip((T - 0.2) * 1.6, 0, 1) * m, sp, spacing=max(1.5, w.mean() * 0.07), length=(10, 40), width=0.6, weight=1.0)
        #--- Outside the body the groove keeps its weight, so it meets the contour.
        tone = np.where(m, np.clip(0.05 + 1.3 * T, 0, 1.3), 1.0).astype(np.float32)
    outline(sheet, left, width=contour, weight=weight, pieces=(80, 260), curve=False)
    outline(sheet, right, width=contour, weight=weight, pieces=(80, 260), curve=False)
    r = sheet.rnd
    face = n @ sheet.shadow
    if ribs:
        at = 0.0 if even else r.uniform(0, 3)
        while at < L - 1:
            i = int(np.searchsorted(s, at))
            if groove:
                rib(sheet, sp[i], d[i], n[i], w[i], bow, face[i] > 0, weight * 0.8, full=True, tone=tone, width=max(0.7, w[i] * 0.04))
            else:
                rib(sheet, sp[i], d[i], n[i], w[i], bow, face[i] > 0, weight, full=w[i] < 9)
            at += ribs * w[i] if even else max(2.6 if groove else 2.2, ribs * w[i]) * r.uniform(0.85, 1.15)
    for f in bands:
        i = int(np.searchsorted(s, f * L))
        band(sheet, sp[i], d[i], n[i], w[i], bow)
    if plate:
        a, b = (int(np.searchsorted(s, f * L)) for f in plate)
        for f in plate:
            i = int(np.searchsorted(s, f * L))
            band(sheet, sp[i], d[i], n[i], w[i], bow)
        lit = -np.sign(face[(a + b) // 2]) or 1
        k = a + 6
        while k < b - 6:
            sheet.dot(*(sp[k] + n[k] * lit * w[k] * 0.15 + d[k] * bow * w[k] * 0.3), max(1.0, w[k] * 0.07))
            k += max(6, int(w[k] * 0.55))
    for end, cp in ((0, cap), (-1, cap2)):
        if cp:
            out = -d[end] if end == 0 else d[end]
            CAPS[cp](sheet, sp[end], out, n[end], w[end])
    return sp, w


def rib(sheet, c, d, n, w, bow, left_dark, weight, full=False, tone=None, width=1.0):
    a, b = (c + n * w / 2, c - n * w / 2) if left_dark else (c - n * w / 2, c + n * w / 2)
    mid = c + d * bow * w
    ctl = 2 * mid - (a + b) / 2
    t = np.linspace(0, 1, 18)[:, None]
    arc = (1 - t) ** 2 * a + 2 * (1 - t) * t * ctl + t * t * b
    reach = 1.0 if full else sheet.rnd.uniform(0.72, 0.95)
    taper = (0.5, w * 0.35 * reach) if tone is None else (0.5, 1.0)
    sheet.pen(arc[:max(3, int(len(arc) * reach))], width=width, weight=1.25 * weight * sheet.rnd.uniform(0.85, 1.1), taper=taper, wobble=0.1, tone=tone)


def band(sheet, c, d, n, w, bow):
    """A collar round a trunk or a hose: two arcs a little wider than it, dark between."""
    for k in (-0.07, 0.07):
        rib(sheet, c + d * w * k, d, n, w + 4, bow, True, 1.1, full=True)
    for k in np.linspace(-0.05, 0.05, 4):
        rib(sheet, c + d * w * k, d, n, w + 2, bow, True, 0.9, full=True)


def ball(sheet, at, r, weight=1.0):
    """A sphere: contour, and arcs round the lit spot that thicken toward the shadow side."""
    at = np.asarray(at, float)
    t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = at + np.column_stack([np.cos(t), np.sin(t)]) * r * (1 + sheet.rnd.normal(0, 0.02, len(t)))[:, None]
    sheet.fill(ring)
    hatch(sheet, m=sheet.mask(ring), spacing=2.6, length=(5, 14), passes=2, lo=0.0, hi=0.75, rim=0.4)
    outline(sheet, ring, closed=True, width=1.3, weight=weight)
    sx, sy = sheet.shadow
    lit = at - np.array([sx, sy]) * r * 0.35
    toward = np.arctan2(sy, sx)
    for k in np.linspace(0.4, 0.95, max(3, int(r * 0.7 / 2.8))):
        span = 0.9 + 1.2 * k
        a = toward + np.linspace(-span, span, 24)
        arc = lit + np.column_stack([np.cos(a), np.sin(a)]) * r * k * 1.25
        inside = np.hypot(*(arc - at).T) < r * 0.97
        if inside.sum() > 3:
            sheet.pen(arc[inside], width=0.8, weight=0.25 + 0.6 * k, taper=(6, 6), wobble=0.1)


def port(sheet, at, r, ribbed=False):
    """A socket: a ring, a ring inside it, and a dark pupil, like the three in his tree's fork.
    ribbed grooves the outer ring all round, dark on the shadow side, as the eye on the flower sheet."""
    at = np.asarray(at, float)
    t = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    u = np.column_stack([np.cos(t), np.sin(t)])
    sheet.fill(at + u * r)
    outline(sheet, at + u * r, closed=True, width=1.3)
    outline(sheet, at + u * r * 0.62, closed=True, width=1.0, retrace=0)
    sx, sy = sheet.shadow
    toward = np.arctan2(sy, sx)
    if ribbed and r > 10:
        #--- His eye's pupil: worked dark, a small square of paper left where the light catches it.
        c = at + np.array([sx, sy]) * r * 0.08
        pupil = sheet.mask(c + u * r * 0.3)
        Y, X = np.mgrid[0:sheet.h, 0:sheet.w]
        glint = (np.abs(X - (c[0] - sx * r * 0.12)) < r * 0.07) & (np.abs(Y - (c[1] - sy * r * 0.12)) < r * 0.07)
        lengthwise(sheet, (pupil & ~glint).astype(np.float32), [c - [r, 0], c + [r, 0]], spacing=1.2, passes=2)
        lengthwise(sheet, (pupil & ~glint).astype(np.float32), [c - [0, r], c + [0, r]], spacing=1.4, passes=1)
        outline(sheet, c + u * r * 0.3, closed=True, width=1.1, retrace=0)
    if ribbed:
        for a in np.arange(sheet.rnd.uniform(0, 0.1), 2 * np.pi, max(0.05, 3.4 / r)):
            v = np.array([np.cos(a), np.sin(a)])
            k = 0.12 + 0.85 * max(0.0, v @ sheet.shadow) ** 1.5
            sheet.pen([at + v * r * 0.64, at + v * r * 0.97], width=0.8, weight=k, taper=(0.5, r * 0.1), wobble=0.05)
    for k in np.linspace(0.66, 0.95, 4):
        a = toward + np.linspace(-1.6, 1.6, 20)
        sheet.pen(at + np.column_stack([np.cos(a), np.sin(a)]) * r * k, width=0.8, weight=0.7, taper=(3, 3), wobble=0.05)
    if not (ribbed and r > 10):
        sheet.dot(*(at + np.array([sx, sy]) * r * 0.08), r * 0.3, weight=1.4)


def rivets(sheet, path, spacing=14, r=1.6):
    p = smooth(path, step=1.0)
    for k in range(int(sheet.rnd.uniform(0, spacing / 2)), len(p), max(2, int(spacing))):
        sheet.dot(*p[k], r * sheet.rnd.uniform(0.85, 1.1))


def track(sheet, path, width=16, rung=6.0):
    """A root grown into a riveted track: two rails, rungs between them, rivets down the middle (his palm roots)."""
    sp = smooth(path, step=1.0)
    n, d = normals(sp)
    sheet.fill(np.vstack([sp + n * width / 2, (sp - n * width / 2)[::-1]]))
    for off in (0.5, 0.33, -0.33, -0.5):
        outline(sheet, sp + n * width * off, width=1.3 if abs(off) == 0.5 else 0.9, pieces=(60, 160), curve=False)
    r = sheet.rnd
    k = 0
    while k < len(sp):
        for side in (1, -1):
            a, b = sp[k] + n[k] * width * 0.5 * side, sp[k] + n[k] * width * 0.33 * side
            sheet.pen([a, b], width=1.1, weight=1.3, taper=(0.2, 0.2), wobble=0)
        k += max(2, int(rung * r.uniform(0.85, 1.15)))
    #--- Its shadow side, worked along its length.
    side = 1 if (n[len(n) // 2] @ sheet.shadow) > 0 else -1
    for off in (0.15, 0.24):
        outline(sheet, sp + n * width * off * side, width=0.8, weight=0.5, shade=0, pieces=(20, 50), retrace=0, curve=False)
    rivets(sheet, sp, spacing=width * 1.1, r=width * 0.09)


def fray(sheet, at, out, n, w, count=None, length=None):
    """A cut end coming apart into fibres, as his conduits do where they leave the head."""
    r = sheet.rnd
    at = np.asarray(at, float)
    for k in range(count or max(5, int(w * 0.7))):
        base = at + n * w * r.uniform(-0.45, 0.45)
        ang = np.arctan2(out[1], out[0]) + r.normal(0, 0.45)
        ln = (length or w * 1.6) * r.uniform(0.5, 1.2)
        tip = base + np.array([np.cos(ang), np.sin(ang)]) * ln
        mid = (base + tip) / 2 + n * r.normal(0, ln * 0.12)
        sheet.pen(smooth([base, mid, tip], step=1.0), width=0.7, weight=1.0, taper=(0.5, ln * 0.8), wobble=0.2)


def socket(sheet, at, out, n, w):
    """An open end seen a little from the side: an ellipse with a dark mouth."""
    t = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    e = at + out * 1.5 + n * (np.cos(t) * w * 0.55)[:, None] + out * (np.sin(t) * w * 0.22)[:, None]
    sheet.fill(e)
    outline(sheet, e, closed=True, width=1.3, retrace=0)
    sheet.dot(*(at + out * 1.5), w * 0.25, weight=1.5)


CAPS = {
    'ball': lambda sheet, at, out, n, w: ball(sheet, at + out * w * 0.6, w * 0.7),
    'fray': fray,
    'socket': socket,
}


def scribble(sheet, m, tone=None, density=1.0, width=0.8):
    """Dark tangles for the deepest shadow: hair, the foot of a trunk, the earth under a stone."""
    tone = m.astype(np.float32) if tone is None else tone * m
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    r = sheet.rnd
    for _ in range(int(len(xs) * density / 300) + 1):
        k = r.integers(len(xs))
        p, h = [np.array([xs[k], ys[k]], float)], r.uniform(0, 6.3)
        for _ in range(int(r.uniform(30, 90))):
            h += r.normal(0, 0.9)
            p.append(p[-1] + 1.6 * np.array([np.cos(h), np.sin(h)]))
        sheet.pen(np.array(p), width=width, weight=0.9, taper=(3, 3), tone=tone, wobble=0)


def grass(sheet, line, spacing=(30, 90), clump=(4, 9), height=(10, 28), lean=0.25, x0=None, x1=None, width=0.85):
    """Clumps of blades flicked up from a line, firm at the root and gone at the tip."""
    p = smooth(line, step=1.0)
    r = sheet.rnd
    x = (x0 if x0 is not None else p[:, 0].min()) + r.uniform(0, spacing[0])
    end = x1 if x1 is not None else p[:, 0].max()
    while x < end:
        y = np.interp(x, p[:, 0], p[:, 1])
        for b in range(int(r.integers(clump[0], clump[1] + 1))):
            h = r.uniform(*height)
            base = np.array([x + b * 2.6 + r.uniform(-1, 1), y + 1.5])
            tip = base + np.array([(lean + r.normal(0, 0.35)) * h, -h])
            mid = base + (tip - base) * 0.55 + np.array([r.normal(0, h * 0.18), 0])
            sheet.pen(smooth([base, mid, tip], step=1.0), width=width, weight=1.15, taper=(0.5, h * 0.8), wobble=0.15)
        x += r.uniform(*spacing)


def pebble(sheet, at, r, flat=0.7, keepout=None):
    rnd = sheet.rnd
    at = np.asarray(at, float)
    t = np.sort(rnd.uniform(0, 2 * np.pi, 7))
    pts = at + np.column_stack([np.cos(t), np.sin(t) * flat]) * (r * rnd.uniform(0.75, 1.15, len(t)))[:, None]
    p = smooth(pts, closed=True)
    sheet.fill(p)
    m = sheet.mask(p)
    hatch(sheet, m=m, spacing=2.4, length=(4, 12), passes=2, lo=0.0, hi=0.8)
    outline(sheet, pts, closed=True, width=1.2, retrace=0.1)
    if keepout is not None:
        keepout |= m
    return m


def root(sheet, start, angle, length, width=1.6, depth=3, clip=None):
    """A root wandering down and splitting, thinner each time."""
    r = sheet.rnd
    p, h = [np.asarray(start, float)], np.radians(angle)
    for _ in range(int(length / 4)):
        h += r.normal(0, 0.18)
        p.append(p[-1] + 4 * np.array([np.cos(h), np.sin(h)]))
    p = np.array(p)
    sheet.pen(smooth(p, step=1.0), width=width, weight=1.0, taper=(2, length * 0.5), clip=clip, wobble=0.3)
    if depth > 0:
        for _ in range(int(r.integers(1, 3))):
            k = int(r.uniform(0.25, 0.8) * len(p))
            root(sheet, p[k], np.degrees(h) + r.choice([-1, 1]) * r.uniform(25, 55), length * r.uniform(0.35, 0.6), max(0.7, width * 0.7), depth - 1, clip)


def span(line, x0, x1, step=2.0):
    """The line run straight on past both ends, so a piece's sides fall off the canvas."""
    p = smooth(line, step=step)
    return np.vstack([[x0, p[0, 1]], p, [x1, p[-1, 1]]])


def ground(sheet, line, depth=340, lo=0.05, hi=0.6, pebbles=1.0, roots=0, hints=None, grass_on=False, spacing=3.2, tone_line=None, bleed=0):
    """A ground piece: paper below his line, the line drawn heavy, earth that darkens with depth, stones, and a buried hint of machine.
    tone_line: a smoother line the depth and the strata are measured from, so the earth under a rock step runs on unbroken."""
    w, h, r = sheet.w, sheet.h, sheet.rnd
    #--- A piece that Joins its neighbours brings its strokes in from past the sides, as on one sheet.
    bleed = bleed or (48 if 'x' in getattr(sheet, 'joins', '') else 0)
    top = span(line, -12, w + 12)
    poly = np.vstack([top, [[w + 12, h + 12], [-12, h + 12]]])
    sheet.fill(poly)
    m = sheet.mask(poly)
    surf = lambda x: np.interp(x, top[:, 0], top[:, 1])
    if tone_line is not None:
        soft = span(tone_line, -12, w + 12)
        deep = lambda x: np.interp(x, soft[:, 0], soft[:, 1])
    else:
        deep = surf
    keep = np.zeros_like(m)
    for kind in (hints if hints is not None else default_hints(r, w)):
        place(sheet, surf, keep, HINTS[kind])
    room = grow_mask(keep, 14)
    stones = [pebble(sheet, (x, y), rr, keepout=keep) for x, y, rr in scatter(r, surf, w, h, pebbles) if not room[int(y), int(x)]]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    below = Y - surf(X)
    sunk = below if tone_line is None else Y - deep(X)
    patch = blur(r.random((h, w)).astype(np.float32), 26)
    patch = (patch - patch.mean()) / max(1e-6, patch.std())
    #--- No patches at the sides, so the next piece meets this one at the same tone.
    patch *= np.clip(np.minimum(X, w - X) / 90, 0, 1)
    tone = lo + (hi - lo) * np.clip(sunk / depth, 0, 1) ** 0.8 + 0.3 * np.exp(-np.maximum(below, 0) / 9) + 0.14 * patch
    #--- The earth round whatever is buried in it, and under each stone, is darker, as his cast shadows are.
    tone += 0.3 * np.clip(blur(keep.astype(np.float32), 7) * 3, 0, 1)
    for s in stones:
        tone += 0.35 * np.clip(blur(s.astype(np.float32), 5) * 3, 0, 1) * (Y > np.median(np.nonzero(s)[0]))
    tone = np.clip(tone, 0, 1) * (m & ~keep)
    strata(sheet, deep, w, h, tone)
    for thr, turn, grow in HATCH:
        field = np.clip((tone - thr - 0.1) / (1 - thr) * 1.5, 0, 1)
        parallel(sheet, field, 8 + turn * 1.2, spacing * grow, (16, 48), 0.8, 0.85, bleed=bleed)
    for _ in range(int(roots)):
        x = r.uniform(30, w - 30)
        root(sheet, (x, surf(x) + 2), r.uniform(70, 110), r.uniform(50, 140), clip=m & ~keep)
    outline(sheet, top, width=2.1, weight=1.15, shade=0.3, pieces=(120, 320), curve=False)
    if grass_on:
        grass(sheet, top, x0=0, x1=w)


def strata(sheet, surf, w, h, tone):
    """Long strokes that follow the surface down, wider apart as they go, the way his ground lines run."""
    r = sheet.rnd
    xs = np.arange(-6, w + 6, 1.0)
    depth, gap = 7.0, 7.0
    while depth < h:
        ys = surf(xs) + depth + 2.5 * np.sin(xs / r.uniform(60, 140) + r.uniform(0, 6.3))
        pts = np.column_stack([xs, ys])
        xi, yi = np.clip(xs.astype(int), 0, w - 1), np.clip(ys.astype(int), 0, h - 1)
        on = (ys < h) & (tone[yi, xi] > 0.05) & (r.random(len(xs)) > 0.0)
        for a, b in runs(on):
            pos = a
            while pos < b - 4:
                end = min(b, pos + int(r.uniform(25, 90)))
                if r.random() < 0.7:
                    sheet.pen(pts[pos:end], width=0.9, weight=0.8, taper=(6, 10), tone=tone * 1.3, wobble=0.4)
                pos = end + int(r.uniform(4, 30))
        depth += gap
        gap *= 1.12


def scatter(r, surf, w, h, amount):
    out = []
    for _ in range(int(w / 90 * amount)):
        x = r.uniform(10, w - 10)
        y = r.uniform(surf(x) + 18, min(h - 6, surf(x) + 260))
        if y < h - 6:
            out.append((x, y, r.uniform(7, 15) * (1.6 if r.random() < 0.15 else 1)))
    return out


def default_hints(r, w):
    kinds = ['conduit', 'seam', 'port', 'track']
    r.shuffle(kinds)
    return kinds[:max(1, round(w / 900))]


#--- The hints of machine in the earth: never more than one or two a piece, and drawn in the same pen as the earth round them.
#--- Each proposes a place and its footprint; place() tries again where it would cross another.
def place(sheet, surf, keep, propose, tries=12):
    """keep gets the piece itself, so the earth's hatching stops at it; the room asked for is only checked."""
    for _ in range(tries):
        m, draw = propose(sheet, surf)
        if not (grow_mask(m, 10) & keep).any():
            keep |= m
            draw()
            return


def band_mask(sheet, p, half):
    n, _ = normals(p)
    return sheet.mask(np.vstack([p + n * half, (p - n * half)[::-1]]))


def hint_conduit(sheet, surf):
    r, w = sheet.rnd, sheet.w
    x0 = r.uniform(0.05, 0.6) * w
    xs = np.linspace(x0, min(w - 30, x0 + r.uniform(240, 520)), 6)
    spine = np.column_stack([xs, surf(xs) + r.uniform(50, 120) + r.normal(0, 14, len(xs))])
    wd = r.uniform(13, 20)
    return band_mask(sheet, smooth(spine), wd / 2 + 1), lambda: tube(sheet, spine, wd, cap='socket', cap2='fray', bands=(r.uniform(0.3, 0.7),))


def hint_seam(sheet, surf):
    r, w = sheet.rnd, sheet.w
    x0 = r.uniform(0.05, 0.6) * w
    xs = np.linspace(x0, min(w - 20, x0 + r.uniform(160, 320)), 5)
    upper = np.column_stack([xs, surf(xs) + r.uniform(40, 100)])
    lower = upper + [0, r.uniform(26, 44)]
    plate = np.vstack([upper, lower[::-1]])
    m = sheet.mask(smooth(plate, closed=True))

    def draw():
        sheet.fill(smooth(plate, closed=True))
        hatch(sheet, m=m, angle=-30, spacing=2.6, passes=2, lo=0.15, hi=0.6, rim=0.2)
        outline(sheet, plate, closed=True, width=1.5)
        rivets(sheet, upper + [0, 6], spacing=15, r=1.6)
        rivets(sheet, lower - [0, 6], spacing=15, r=1.6)
    return m, draw


def hint_port(sheet, surf):
    r = sheet.rnd
    x = r.uniform(0.1, 0.9) * sheet.w
    y = surf(x) + r.uniform(50, 110)
    rr = r.uniform(18, 26)
    t = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    m = sheet.mask(np.array([x, y]) + np.column_stack([np.cos(t), np.sin(t) * 0.75]) * rr * 1.3)

    def draw():
        pebble(sheet, (x, y), rr * 1.35, flat=0.75)
        port(sheet, (x, y), rr * 0.55)
    return m, draw


def hint_track(sheet, surf):
    r = sheet.rnd
    x = r.uniform(0.1, 0.8) * sheet.w
    pts = [(x, surf(x) + 4)]
    h = np.radians(r.uniform(55, 80))
    for _ in range(5):
        h += r.normal(0, 0.25)
        pts.append((pts[-1][0] + 40 * np.cos(h), pts[-1][1] + 40 * np.sin(h)))
    wd = r.uniform(13, 17)
    return band_mask(sheet, smooth(pts), wd / 2 + 1), lambda: track(sheet, pts, wd)


def grow_mask(m, r):
    return blur(m.astype(np.float32), r) > 0.02


#--- The bee sheet (Bee (1), his cat-bee): what its thorax and abdomen are made of, for rock and earth cut open.
def rib_bay(r, at, count, gap, drop, lean, bow=0.95, slope=0.0):
    """A bay of ribs laid out: each rib's spine and outline, and the outline of the whole."""
    at = np.asarray(at, float)
    side = 1.0 if lean >= 0 else -1.0
    ts = np.linspace(0, 1, 11)
    spines, polys = [], []
    for k in range(count):
        u = (k + 0.5) / count
        d = drop * (0.6 + 0.4 * np.sin(np.pi * u)) * r.uniform(0.95, 1.05)
        head = at + [k * gap, k * gap * slope - 14 * np.sin(np.pi * u)]
        foot = head + [lean * d + (u - 0.5) * gap * 1.4, d]
        sp = np.array([head + (foot - head) * t + [side * gap * bow * np.sin(np.pi * t), 0] for t in ts])
        wd = gap * (0.46 + 0.44 * np.sin(np.pi * ts) ** 0.7)
        n, _ = normals(sp)
        spines.append(sp)
        polys.append(np.vstack([sp + n * wd[:, None] / 2, (sp - n * wd[:, None] / 2)[::-1]]))
    pad = gap * 0.55
    west = spines[0] - [pad, 0] if side > 0 else spines[0] - [pad * 1.6, 0]
    east = spines[-1] + [pad * 1.6, 0] if side > 0 else spines[-1] + [pad, 0]
    hull = np.vstack([[sp[0] - [0, 6] for sp in spines], east, [sp[-1] + [0, 8] for sp in spines[::-1]], west[::-1]])
    return spines, polys, smooth(hull, closed=True)


def ribs(sheet, at, count=6, gap=28, drop=140, lean=0.2, eye=True, dark=1.0, lo=0.1, hi=1.0, bay=None, bow=0.95, strap=True, band=True, slope=0.0):
    """The bee's thorax from inside: fat ribs side by side bowing down from a line, each shaded round, the slits between them and
    the hollow under them worked black, a smooth band crossing them, a ticked strap along their heads, a ribbed eye beside it.
    at: the head of the first rib; lean: how far their feet swing east."""
    spines, polys, hull = bay or rib_bay(sheet.rnd, at, count, gap, drop, lean, bow, slope)
    m = sheet.mask(hull)
    sheet.fill(hull)
    hatch(sheet, m=m, angle=72, spacing=1.9, passes=4, lo=0.6 * dark, hi=1.0 * dark, rim=0.1)
    scribble(sheet, m, density=1.1 * dark)
    outline(sheet, hull, closed=True, width=1.6)
    for sp, poly in zip(spines, polys):
        form(sheet, poly, along=sp, lo=lo, hi=hi, width=1.6)
    #--- The band across them, smooth and pale, as the long arcs over the bee's flank.
    if count > 3 and band:
        pts = [sp[3] for sp in spines]
        tube(sheet, [pts[0] - [gap * 1.1, -gap * 0.2]] + pts + [pts[-1] + [gap * 1.1, gap * 0.2]], max(8.0, gap * 0.24), ribs=0, style='groove', hi=min(1.0, 0.55 + lo * 1.2), contour=1.3)
    if strap:
        track(sheet, [spines[0][0] - [gap * 0.8, 2]] + [sp[0] - [0, 9] for sp in spines] + [spines[-1][0] + [gap * 0.8, -2]], 11)
    if eye:
        c = spines[0][0] + [-gap * 1.35, drop * 0.2]

        port(sheet, c, gap * 0.55, ribbed=True)
    return m


def plates(sheet, spine, width=90, bands=4, rivet=True, shade=0.0):
    """The bee's abdomen: broad bands side by side along a spine, dark and light by turns and never the same breadth, each shaded
    round along its length, a riveted patch let into the light ones, a ticked strap down one edge."""
    r = sheet.rnd
    sp = smooth(spine, step=1.0)
    n, d = normals(sp)
    share = r.uniform(0.6, 1.4, bands) * np.where(np.arange(bands) % 2, 0.75, 1.25)
    edges = (np.concatenate([[0], np.cumsum(share)]) / share.sum() - 0.5) * width
    whole = np.vstack([sp + n * edges[0], (sp + n * edges[-1])[::-1]])
    sheet.fill(whole)
    for k in range(bands):
        a, b = sp + n * edges[k], sp + n * edges[k + 1]
        m = sheet.mask(np.vstack([a, b[::-1]]))
        mid = (a + b) / 2
        T = round_tone(across(sheet, mid[::6], m), 0.5 if k % 2 else 0.03 + shade, 1.0 if k % 2 else min(1.0, 0.5 + shade)) * m
        lengthwise(sheet, T, mid, spacing=1.7 if k % 2 else 2.4, passes=3 if k % 2 else 2)
        outline(sheet, a, width=1.3, pieces=(60, 180), curve=False)
        if rivet and k % 2 == 0 and len(sp) > 90:
            #--- A patch riveted on, its corners square, as on the bee's lighter bands.
            i = int(r.uniform(0.1, 0.6) * len(sp))
            j = min(len(sp) - 1, i + int(r.uniform(34, 60)))
            inset = (edges[k + 1] - edges[k]) * 0.16
            patch = np.vstack([a[i:j] + n[i:j] * inset, (b[i:j] - n[i:j] * inset)[::-1]])
            sheet.fill(patch)
            if shade:
                hatch(sheet, m=sheet.mask(patch), angle=20, spacing=2.6, passes=1, lo=shade * 0.6, hi=shade, rim=0.1)
            outline(sheet, patch, closed=True, width=1.2, retrace=0, curve=False)
            rivets(sheet, a[i + 4:j - 3] + n[i + 4:j - 3] * (inset + 4), spacing=8, r=1.4)
            rivets(sheet, b[i + 4:j - 3] - n[i + 4:j - 3] * (inset + 4), spacing=8, r=1.4)
    outline(sheet, sp + n * edges[-1], width=1.5, pieces=(60, 180), curve=False)
    track(sheet, sp + n * (edges[0] - 6), 10)
    return sheet.mask(whole)


def hint_ribs(sheet, surf):
    """No two alike: few ribs or many, thin or fat, long or short, bowed much or little, with or without the strap, the band, the eye."""
    r, w = sheet.rnd, sheet.w
    count = int(r.integers(3, 9))
    gap = r.uniform(20, 34)
    drop = r.uniform(70, 170)
    lean = r.uniform(-0.45, 0.45)
    bow = r.uniform(0.4, 1.1)
    eye, strap, band = bool(r.random() < 0.4), bool(r.random() < 0.5), bool(r.random() < 0.6)
    x = r.uniform(90, max(91, w - count * gap - 110))
    #--- Under the lowest ground over it, so no step or pit cuts through it.
    y = max(surf(x + k) for k in np.arange(-gap * 2, count * gap + gap * 2, 10)) + r.uniform(60, 110)
    bay = rib_bay(r, (x, y), count, gap, drop, lean, bow)
    m = sheet.mask(bay[2])
    if eye:
        t = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        m |= sheet.mask(bay[0][0][0] + [-gap * 1.35, drop * 0.2] + np.column_stack([np.cos(t), np.sin(t)]) * gap * 0.62)
    if strap:
        m |= band_mask(sheet, smooth([bay[0][0][0] - [gap * 0.8, 2]] + [sp[0] - [0, 9] for sp in bay[0]] + [bay[0][-1][0] + [gap * 0.8, -2]]), 8)
    return m, lambda: ribs(sheet, (x, y), count, gap, drop, lean, bay=bay, eye=eye, strap=strap, band=band)


def hint_plates(sheet, surf):
    r, w = sheet.rnd, sheet.w
    x0 = r.uniform(0.05, 0.6) * w
    xs = np.linspace(x0, min(w - 30, x0 + r.uniform(230, 420)), 6)
    width = r.uniform(70, 110)
    sag = r.uniform(18, 46)
    #--- Under the lowest ground over it, dipping a little east as a bed does, so no step kinks it.
    low = max(surf(x) for x in np.arange(xs[0] - 20, xs[-1] + 20, 10))
    spine = np.column_stack([xs, low + width / 2 + r.uniform(50, 90) + 0.06 * (xs - xs[0]) + sag * np.sin(np.pi * (xs - xs[0]) / (xs[-1] - xs[0]))])
    bands = int(r.integers(3, 6))
    return band_mask(sheet, smooth(spine), width / 2 + 12), lambda: plates(sheet, spine, width, bands, shade=0.1)


HINTS = {'conduit': hint_conduit, 'seam': hint_seam, 'port': hint_port, 'track': hint_track, 'ribs': hint_ribs, 'plates': hint_plates}


#--- A tread's far edge stepping more than WALL between two of its points is walked down in steps of WALL (stepped()).
WALL = 24


def stepped(edge):
    """The edge with every steep step walked in short ones, so the curve through it turns at the step's top instead of swinging over it:
    through a 300px drop it rose 24px over the corner and ran off the card (L1's arroyo, 2026-12-01); through steps of 24 it swings 3."""
    edge = [tuple(p) for p in edge]
    out = [edge[0]]
    for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
        n = int(abs(y1 - y0) // WALL)
        out += [(x0 + (x1 - x0) * k / (n + 1), y0 + (y1 - y0) * k / (n + 1)) for k in range(1, n + 1)]
        out.append((x1, y1))
    return out


def tread(sheet, far, near, lo=0.06, hi=0.55, patch=0.1, ruts=(), clods=0, ruts_to=None, far_line=1.0, faces=(), near_line=1.0):
    """A top face seen a little from above: short level strokes, sparse at the far edge and closer toward the heavy near one.
    patch: how much the tone wanders in blotches; ruts: where cart ruts run, as fractions from the far edge to the near; clods: per 1000px;
    ruts_to: per rut, the x it fades out by, as at a paving's edge; far_line: how firm the far edge is drawn (relief.py's ragged one, lighter);
    near_line: how firm the near edge is drawn (sand rolling on into sand, lighter);
    faces: [x0, x1, lit] where a step's earth face runs into the depth (relief.earthworks): its grain down it, darker unless it faces the light."""
    w, h, r = sheet.w, sheet.h, sheet.rnd
    f, nr = span(stepped(far), -12, w + 12), span(near, -12, w + 12)
    poly = np.vstack([f, nr[::-1]])
    sheet.fill(poly)
    m = sheet.mask(poly)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    fy, ny = np.interp(X, f[:, 0], f[:, 1]), np.interp(X, nr[:, 0], nr[:, 1])
    k = np.clip((Y - fy) / np.maximum(ny - fy, 1), 0, 1)
    blot = blur(r.random((h, w)).astype(np.float32), 18)
    blot = (blot - blot.mean()) / max(1e-6, blot.std()) * np.clip(np.minimum(X, w - X) / 90, 0, 1)
    tone = lo + (hi - lo) * k ** 1.5 + patch * blot
    #--- A rut is a trough worn by the wheels: dark on its far wall where the light does not reach, pale on the near one; wider nearer.
    paths = []
    for i, kr in enumerate(ruts):
        xs = np.arange(-12, w + 13, 40.0)
        wander = np.convolve(r.normal(0, 1, len(xs)), np.ones(5) / 5, 'same') * 0.09
        kx = np.interp(X, xs, kr + wander)
        d = (k - kx) / (0.05 + 0.04 * kx)
        end = ruts_to[i] if ruts_to else w + 60
        fade = np.clip((end - X) / 60, 0, 1)
        tone = tone + fade * (0.42 * np.exp(-(d + 0.5) ** 2 * 2) - 0.2 * np.exp(-(d - 0.9) ** 2 * 2))
        keep = xs < end - 30
        paths.append((xs[keep], (kr + wander)[keep]))
    tone = np.clip(tone, 0, 1) * m
    #--- A step's face: the level strokes thinned on it, its own grain running down it, worked dark where it turns from the light.
    on_face = np.zeros_like(tone)
    for a, b, lit in faces:
        on_face = np.maximum(on_face, np.clip(np.minimum(X - a + 6, b + 6 - X) / 10, 0, 1))
    if len(faces):
        dark = np.zeros_like(tone)
        for a, b, lit in faces:
            dark = np.maximum(dark, np.clip(np.minimum(X - a + 6, b + 6 - X) / 10, 0, 1) * (0.3 if lit else 0.75))
        grain = np.clip((dark + 0.25 * blot) * m, 0, 1)
        tone = tone * (1 - 0.6 * on_face)
        parallel(sheet, np.clip(grain * 1.5, 0, 1), 86, 2.8, (6, 22), 0.8, 0.85, bow=0.5, jitter=4)
    #--- A tread goes on in its neighbours (Joins): its strokes come in from past the sides, or the hatching thins to a line at each join.
    bleed = 48 if 'x' in getattr(sheet, 'joins', '') else 0
    parallel(sheet, np.clip(tone * 1.6, 0, 1), 1, 3.4, (8, 30), 0.8, 0.8, bow=0.4, jitter=3, bleed=bleed)
    parallel(sheet, np.clip((tone - 0.35) * 2.5, 0, 1), -14, 4.0, (6, 18), 0.8, 0.8, bow=0.3, jitter=4, bleed=bleed)
    for xs, kk in paths:
        fx, nx = np.interp(xs, f[:, 0], f[:, 1]), np.interp(xs, nr[:, 0], nr[:, 1])
        edge = np.column_stack([xs, fx + (nx - fx) * (kk - 0.03)])
        i = 0
        while i < len(edge) - 2:
            j = min(len(edge), i + int(r.integers(3, 9)))
            if r.random() < 0.4:
                sheet.pen(resample(edge[i:j], 1.0), width=0.4 + 0.6 * kk.mean(), weight=0.5, taper=(10, 14), wobble=0.6)
            i = j
    #--- Clods and stones lying on it, smaller and flatter toward the far edge, as the face recedes.
    for _ in range(int(clods * w / 1000)):
        x = r.uniform(30, w - 30)
        fy0, ny0 = np.interp(x, f[:, 0], f[:, 1]), np.interp(x, nr[:, 0], nr[:, 1])
        kc = r.uniform(0.08, 0.92) ** 0.8
        pebble(sheet, (x, fy0 + (ny0 - fy0) * kc), (1.6 + 4.5 * kc) * r.uniform(0.7, 1.3), flat=0.35 + 0.25 * kc)
    #--- The far edge is the ground's horizon against the sky, so it is drawn firm too, only lighter than the near one.
    outline(sheet, f, width=1.5 * far_line, weight=1.0 * far_line, shade=0, pieces=(120, 300), curve=False)
    outline(sheet, nr, width=1.9 * near_line, weight=1.1 * near_line, shade=0.2, pieces=(120, 300), curve=False)
