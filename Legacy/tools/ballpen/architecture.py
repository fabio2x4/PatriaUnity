"""Buildings in the flower sheet's manner: tiled roofs as rows of grooved pipes, deep openings in shadow, thatch, masonry and planks.

Every op takes the sheet first and works in sheet pixels, y down, like those in motifs.py; build.py names them in a drawing's Ops.
Outlines here are sharp unless said otherwise: a wall has corners.
"""
import numpy as np
from pen import smooth, resample
from motifs import shape, lengthwise, outline, tube, runs, scribble, rivets, form_tone


def arched(x, y, w, h, arch=None):
    """An opening's outline from its top left corner and size: square, or under a round or a shallow segmental arch."""
    if not arch:
        return np.array([[x, y + h], [x, y], [x + w, y], [x + w, y + h]], float)
    rise = w / 2 if arch == 'round' else w * 0.16
    t = np.linspace(np.pi, 2 * np.pi, 25)
    top = np.column_stack([x + w / 2 + np.cos(t) * w / 2, y + rise + np.sin(t) * rise])
    return np.vstack([[x, y + h], top, [x + w, y + h]])


def opening(sheet, at, size, arch=None, depth=10, bars=0, door=False, louvers=0, plank=7, width=1.8):
    """A door or window let into a wall: dark inside, the top and the side toward the light casting their shadow deep into it,
    the far jamb catching the light. door hangs planked leaves in it, louvers shuttered slats, bars turned balusters."""
    x, y = at
    w, h = size
    poly = arched(x, y, w, h, arch)
    sheet.fill(poly)
    m = sheet.mask(poly)
    sv = sheet.shadow * depth
    lit = m & sheet.mask(poly + sv)
    Y, X = np.mgrid[0:sheet.h, 0:sheet.w].astype(np.float32)
    if door:
        tone = np.where(lit, 0.28, 0.9) * m
    elif louvers:
        #--- Each slat throws a band of shadow on the one under it.
        band = ((Y - y) % louvers) / louvers
        tone = np.where(lit, 0.12 + 0.55 * (band > 0.55), 0.92) * m
    else:
        tone = np.where(lit, 0.6 + 0.25 * np.clip((Y - y) / max(1, h), 0, 1), 1.0) * m
    spine = [(x + w / 2, y - 6), (x + w / 2, y + h + 6)]
    lengthwise(sheet, tone.astype(np.float32), spine, spacing=1.9)
    if not door and not louvers:
        scribble(sheet, m & ~lit, density=0.5)
    if door:
        for px in np.arange(x + plank, x + w - 2, plank):
            col = m[:, int(px)]
            ys = np.nonzero(col)[0]
            if len(ys):
                outline(sheet, [(px, ys.min() + 2), (px, ys.max() - 1)], width=0.8, weight=0.8, shade=0, pieces=(30, 90), retrace=0, curve=False)
        #--- Strap hinges riveted across the leaves: the door's one piece of the machine.
        for f in (0.28, 0.72):
            yy = y + h * f
            outline(sheet, [(x + 3, yy), (x + w - 3, yy)], width=1.6, weight=1.0, shade=0, pieces=(40, 120), retrace=0, curve=False)
            rivets(sheet, [(x + 6, yy), (x + w - 6, yy)], spacing=max(6, plank), r=1.1)
    if louvers:
        for yy in np.arange(y + louvers, y + h - 1, louvers):
            xs = np.nonzero(m[int(yy)])[0]
            if len(xs) > 2:
                outline(sheet, [(xs.min() + 1, yy), (xs.max() - 1, yy)], width=0.9, weight=0.9, shade=0, pieces=(40, 120), retrace=0, curve=False)
    for i in range(bars):
        bx = x + w * (i + 1) / (bars + 1)
        top = np.nonzero(m[:, int(bx)])[0]
        if len(top):
            tube(sheet, [(bx, top.min() + 1), (bx, y + h - 1)], max(4.0, w * 0.1), ribs=0.6, style='groove', contour=0.9, hi=0.7)
    #--- The jamb on the far side, lit: the depth of the wall seen edge on.
    r = min(depth * 0.5, w * 0.15)
    side = 1 if sheet.shadow[0] > 0 else -1
    jx = x + w - r if side > 0 else x + r
    spring = y + (w / 2 if arch == 'round' else w * 0.16 if arch else 0)
    sheet.fill([(jx, spring), (x + w if side > 0 else x, spring), (x + w if side > 0 else x, y + h), (jx, y + h)])
    outline(sheet, [(jx, spring), (jx, y + h)], width=0.9, weight=0.8, shade=0, retrace=0, curve=False)
    outline(sheet, poly, closed=True, width=width, curve=False)


def tiles(sheet, points, width=12, angle=90, ends=True, gap=1.2, hi=0.8, length=3.2):
    """A roof of barrel tiles: rows of short grooved pipes running down the slope, each tile's open mouth lying over the one below
    it, the channels between the rows in shadow."""
    poly = shape(points, True)
    sheet.fill(poly)
    m = sheet.mask(poly)
    th = np.radians(angle)
    d, n = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    ys, xs = np.nonzero(m)
    P = np.column_stack([xs, ys]).astype(float)
    lengthwise(sheet, (m * 0.8).astype(np.float32), [P.mean(0) - d * 400, P.mean(0) + d * 400], spacing=1.9)
    on = P @ n
    t = np.arange((P @ d).min() - 2, (P @ d).max() + 2, 1.0)
    r = sheet.rnd
    c = on.min() + width * 0.6
    while c < on.max() - width * 0.3:
        pts = c * n + t[:, None] * d
        xi, yi = pts[:, 0].astype(int), pts[:, 1].astype(int)
        ok = (xi >= 0) & (xi < sheet.w) & (yi >= 0) & (yi < sheet.h)
        inside = np.zeros(len(t), bool)
        inside[ok] = m[yi[ok], xi[ok]]
        wd = width * r.uniform(0.92, 1.05)
        for a, b in runs(inside):
            if b - a <= width:
                continue
            #--- Laid from the eave up, so each tile above covers the one below and only its mouth shows.
            step = int(wd * length)
            cuts = list(range(b - 1, a, -step)) + [a]
            for lo_, hi_ in zip(cuts[1:], cuts[:-1]):
                if hi_ - lo_ < wd * 0.8:
                    continue
                tube(sheet, [pts[lo_], pts[min(hi_ + int(wd * 0.4), b - 1)]], [wd * 0.86, wd], ribs=0.5, style='groove', cap2='socket' if ends or hi_ < b - 1 else None, contour=1.1, hi=hi)
        c += wd * gap * r.uniform(0.95, 1.05)
    outline(sheet, poly, closed=True, width=1.6, curve=False)


def courses(sheet, points, course=14, block=44, angle=0, weight=0.55, joints=True, sharp=True):
    """Masonry or boards over a wall already drawn: broken lines along the courses and, for stone, the joints staggered between them."""
    m = sheet.mask(shape(points, sharp))
    th = np.radians(angle)
    d, n = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    P = np.column_stack([xs, ys]).astype(float)
    on, al = P @ n, P @ d
    t = np.arange(al.min() - 2, al.max() + 2, 1.0)
    r = sheet.rnd
    k = 0
    c = on.min() + course * r.uniform(0.6, 1.0)
    while c < on.max():
        pts = c * n + t[:, None] * d + n * 0.8 * np.sin(t / r.uniform(40, 90) + r.uniform(0, 6.3))[:, None]
        xi, yi = pts[:, 0].astype(int), pts[:, 1].astype(int)
        ok = (xi >= 0) & (xi < sheet.w) & (yi >= 0) & (yi < sheet.h)
        inside = np.zeros(len(t), bool)
        inside[ok] = m[yi[ok], xi[ok]]
        for a, b in runs(inside):
            pos = a
            while pos < b - 4:
                end = min(b, pos + int(r.uniform(30, 90)))
                if r.random() < 0.8:
                    sheet.pen(pts[pos:end], width=0.8, weight=weight * r.uniform(0.7, 1.1), taper=(5, 8), wobble=0.3)
                pos = end + int(r.uniform(3, 14))
            if joints:
                j = a + (block / 2 if k % 2 else 0) + r.uniform(0, block * 0.3)
                while j < b - 4:
                    p = pts[int(j)]
                    q = p - n * course * r.uniform(0.75, 0.95)
                    if m[int(np.clip(q[1], 0, sheet.h - 1)), int(np.clip(q[0], 0, sheet.w - 1))]:
                        sheet.pen([p, q], width=0.8, weight=weight * 0.9, taper=(2, 2), wobble=0.1)
                    j += block * r.uniform(0.85, 1.15)
        c += course * r.uniform(0.9, 1.1)
        k += 1


def thatch(sheet, points, course=16, angle=90, lo=0.06, hi=0.95, fringe=8, strand=1.0, shag=0, hang=0):
    """Palm thatch, as a bohío's: layers laid down the slope, each one's long strokes darkening toward its foot where the next
    overlaps it, and a ragged fringe hanging past the eave. strand lengthens and droops the blades, shag waves each layer's foot by
    up to that many pixels, hang lets the fringe fall in clumps up to (1 + hang) times as long: the guano of his photographs."""
    poly = shape(points, True)
    sheet.fill(poly)
    m = sheet.mask(poly)
    th = np.radians(angle)
    d, n = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    ys, xs = np.nonzero(m)
    P = np.column_stack([xs, ys]).astype(float)
    Y, X = np.mgrid[0:sheet.h, 0:sheet.w].astype(np.float32)
    down = X * d[0] + Y * d[1]
    top = (P @ d).min()
    side = X * n[0] + Y * n[1]
    r = sheet.rnd
    #--- Each layer's foot waves on its own, so the rows read as hanging guano, not courses.
    ph = r.uniform(0, 2 * np.pi, 3) if shag else np.zeros(3)
    def wave(s, row):
        return shag * (0.55 * np.sin(s / 23 + ph[0] + row * 1.7) + 0.3 * np.sin(s / 9.7 + ph[1] + row * 2.9) + 0.15 * np.sin(s / 4.1 + ph[2] + row * 0.6))
    if shag:
        k = ((down - top - wave(side, np.floor((down - top) / course))) % course) / course
    else:
        k = ((down - top) % course) / course
    span = np.clip((side - (P @ n).min()) / max(1, np.ptp(P @ n)), 0, 1)
    light = np.clip(0.5 + 0.5 * (n @ sheet.shadow) * (2 * span - 1), 0, 1)
    tone = np.clip(lo + (hi - lo) * (0.15 + 0.85 * k ** 2.2) * (0.6 + 0.6 * light), 0, 1) * m
    #--- The blades: short strokes down the slope from each layer's top, most of them reaching its foot.
    c = (P @ n).min()
    while c < (P @ n).max():
        for i, row in enumerate(np.arange(top, (P @ d).max(), course)):
            a = c * n + (row + r.uniform(-2, 2)) * d
            if shag:
                a = a + d * wave(c, i)
            b = a + d * course * r.uniform(0.9, 1.35) * strand + n * r.normal(0, 1.2) * strand
            mid = (a + b) / 2 + n * r.normal(0, 1.0) * strand
            if strand != 1.0:
                mid = mid + d * course * 0.08 * strand
            sheet.pen(smooth([a, mid, b], step=1.0), width=0.7, weight=0.95, taper=(1, course * 0.5 * strand), tone=tone, wobble=0.2, clip=m)
        c += r.uniform(1.6, 2.6)
    lengthwise(sheet, np.clip(tone - 0.35, 0, 1).astype(np.float32), [P.mean(0) - d * 400, P.mean(0) + d * 400], spacing=2.0, passes=2)
    #--- The fringe at the eave: the last layer's ends hanging loose; with hang, in clumps, some falling long.
    eave = (P @ d).max()
    last = int(np.ptp(P @ d) // course)
    clump = r.uniform(0, 2 * np.pi, 2) if hang else np.zeros(2)
    for c in np.arange((P @ n).min() + 1, (P @ n).max() - 1, 2.2):
        a = c * n + eave * d - d * r.uniform(2, 6)
        if shag:
            a = a + d * min(0.0, wave(c, last))
        if not m[int(np.clip(a[1], 0, sheet.h - 1)), int(np.clip(a[0], 0, sheet.w - 1))]:
            continue
        length = fringe * r.uniform(0.6, 1.4)
        if hang:
            length *= 1 + hang * max(0.0, 0.65 * np.sin(c / 15 + clump[0]) + 0.35 * np.sin(c / 5.3 + clump[1]))
        b = a + d * length + n * r.normal(0, 1.5)
        if hang:
            sheet.pen(smooth([a, a + d * length * 0.5 + n * np.sin(c * 0.7) * 1.5, b], step=1.0), width=0.7, weight=1.0, taper=(0.5, length * 0.6), wobble=0.2)
        else:
            sheet.pen([a, b], width=0.7, weight=1.0, taper=(0.5, fringe * 0.6), wobble=0.2)
    outline(sheet, poly, closed=True, width=1.4, weight=0.9, curve=False)


def wall(sheet, points, lo=0.02, hi=0.34, grain=0, rim=0.2, width=1.8, base=26):
    """A flat face of a building: paper, fine strokes laid along its courses, darkening away from the light and toward its foot,
    where the ground's shadow comes up it; its sharp outline."""
    p = shape(points, True)
    sheet.fill(p)
    m = sheet.mask(p)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    tone = form_tone(sheet, m, lo, hi, rim)
    Y = np.arange(sheet.h, dtype=np.float32)[:, None]
    tone = np.clip(tone + 0.3 * np.clip(1 - (ys.max() - Y) / base, 0, 1), 0, 1) * m
    th = np.radians(grain)
    d = np.array([np.cos(th), np.sin(th)])
    c = np.array([xs.mean(), ys.mean()])
    lengthwise(sheet, tone.astype(np.float32), [c - d * 1200, c + d * 1200], spacing=2.3, length=(10, 34))
    outline(sheet, points, closed=True, width=width, curve=False)
