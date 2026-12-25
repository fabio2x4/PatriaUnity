"""The biomech manner, ballpen 2 (Fabio, 2026-12-15: "drawn following my drawing style more aggressively, use the shadows and different
patterns or ribbed pipes and nuts, and connecting biomechanic components").

A drawing asks for it with "Manner": "biomech": the pen leans harder (MANNER in build.py) and these ops join the vocabulary. Every piece is
shaded from the upper left and casts its shadow on what is under it, as the flower sheet's parts do. The older ops are untouched.

    nut        a hex nut on its washer: lit facet, dark facets, the bolt's end, a crescent of shadow
    bolts      nuts along a path
    flange     a collar plate across a pipe, its nuts
    conduit    a grooved hose hanging between two points, its shadow under it, a socket or flange at each end: what connects the parts
    bracket    an iron corner plate, worked dark, riveted and bolted
    strap      an iron band along a path, riveted
    vertebrae  a spine of plates and beads along a path, each shaded round, dark between
"""
import numpy as np
from pen import smooth, normals
import motifs as M


def _circle(at, r, n=32):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.asarray(at, float) + np.column_stack([np.cos(t), np.sin(t)]) * r


def _light(sheet):
    return np.asarray(sheet.shadow, float)


def _facet_strokes(sheet, quad, dark, spacing=1.0):
    """A small flat face worked in strokes along its long side, as dark as asked."""
    if dark <= 0.05:
        return
    m = sheet.mask(np.vstack([quad, quad[:1]]))
    tone = m.astype(np.float32) * float(np.clip(dark, 0, 1))
    a, b = quad[1], quad[2]
    M.lengthwise(sheet, tone, [a, b], spacing=spacing, length=(4, 12), width=0.55, weight=1.0, passes=2)


def nut(sheet, at, r=4.0, angle=None, washer=True):
    """A hex nut seen from the front on its washer: the facets toward the light left paper, those away worked dark, the bolt's end, and
    a crescent of shadow on the side away from the light."""
    at = np.asarray(at, float)
    s = _light(sheet)
    angle = sheet.rnd.uniform(0, np.pi / 3) if angle is None else np.radians(angle)
    toward = np.arctan2(s[1], s[0])
    #--- Its shadow first, so the washer and nut sit over it.
    a = toward + np.linspace(-1.1, 1.1, 18)
    for k in (1.25, 1.4, 1.55):
        sheet.pen(at + s * r * 0.25 + np.column_stack([np.cos(a), np.sin(a)]) * r * k, width=0.8, weight=1.0 - (k - 1.25), taper=(3, 3), wobble=0.05)
    if washer:
        ring = _circle(at, r * 1.32)
        sheet.fill(ring)
        M.outline(sheet, ring, closed=True, width=0.9, retrace=0, curve=False)
    t = angle + np.arange(6) * np.pi / 3
    hx = at + np.column_stack([np.cos(t), np.sin(t)]) * r
    sheet.fill(hx)
    for k in range(6):
        p, q = hx[k], hx[(k + 1) % 6]
        mid = (p + q) / 2 - at
        face = (mid / max(1e-6, np.hypot(*mid))) @ s
        inner_p, inner_q = at + (p - at) * 0.55, at + (q - at) * 0.55
        _facet_strokes(sheet, np.array([inner_p, p, q, inner_q]), 0.25 + 0.75 * max(0.0, face))
    M.outline(sheet, np.vstack([hx, hx[:1]]), width=1.2, weight=1.0, shade=0.6, retrace=0.2, curve=False)
    inner = at + (hx - at) * 0.55
    M.outline(sheet, np.vstack([inner, inner[:1]]), width=0.7, weight=0.7, retrace=0, curve=False)
    sheet.dot(*(at + s * r * 0.08), r * 0.26, weight=1.5)


def bolts(sheet, path, spacing=16, r=3.2, washer=True):
    """Nuts along a path, each turned its own way."""
    p = smooth(path, step=1.0)
    k = int(sheet.rnd.uniform(0, spacing / 3))
    while k < len(p):
        nut(sheet, p[k], r * sheet.rnd.uniform(0.9, 1.1), washer=washer)
        k += max(int(r * 3), int(spacing))


def flange(sheet, at, toward, width=10, nuts=2):
    """A collar plate across a pipe at a point, the pipe running toward a direction: a plate wider than the pipe, its shadow, its nuts."""
    at, d = np.asarray(at, float), np.asarray(toward, float)
    d = d / max(1e-6, np.hypot(*d))
    n = np.array([-d[1], d[0]])
    half, thick = width * 0.85, max(2.5, width * 0.22)
    plate = np.array([at + n * half - d * thick, at + n * half + d * thick, at - n * half + d * thick, at - n * half - d * thick])
    sheet.fill(plate)
    M.hatch(sheet, m=sheet.mask(np.vstack([plate, plate[:1]])), spacing=1.6, length=(4, 10), passes=3, lo=0.2, hi=1.0, rim=0.3)
    M.outline(sheet, plate, closed=True, width=1.3, curve=False)
    for f in np.linspace(-0.6, 0.6, nuts) if nuts > 1 else [0.0]:
        nut(sheet, at + n * half * f, max(2.0, width * 0.2), washer=False)


def conduit(sheet, start, end, width=7, sag=0.25, ends=('socket', 'flange'), ribs=0.22, reach=9):
    """A grooved hose hung between two points, sagging, its shadow cast under it, a socket or a flange where it meets each part."""
    a, b = np.asarray(start, float), np.asarray(end, float)
    span = np.hypot(*(b - a))
    mid = (a + b) / 2 + np.array([0.0, 1.0]) * span * sag
    spine = smooth([a, (a + mid) / 2 + np.array([0, span * sag * 0.25]), mid, (mid + b) / 2 + np.array([0, span * sag * 0.25]), b], step=1.0)
    s = _light(sheet)
    #--- The shadow it casts falls toward the lower right on what is already drawn.
    off = s * (width * 0.6)
    band = np.vstack([spine + off, (spine + off + s * reach)[::-1]])
    M.shadow(sheet, band, spine + off, reach=reach, hi=0.9, sharp=False, spacing=1.5)
    sp, w = M.tube(sheet, spine, width=width, ribs=ribs, style='groove', contour=1.5)
    for k, (p, q) in enumerate(((sp[0], sp[min(4, len(sp) - 1)]), (sp[-1], sp[max(0, len(sp) - 5)]))):
        kind = ends[k] if k < len(ends) else None
        if kind == 'flange':
            flange(sheet, p, q - p, width=width * 1.4)
        elif kind == 'socket':
            M.port(sheet, p, width * 0.85, ribbed=True)
    return sp


def bracket(sheet, corner, size=18, arm=6, quadrant='tl', nuts=True):
    """An iron corner plate in the shape of an L over a box's corner, worked dark with its lit edge left, riveted, a nut on each arm."""
    x, y = corner
    sx = 1 if quadrant[1] == 'l' else -1
    sy = 1 if quadrant[0] == 't' else -1
    pts = np.array([[x, y], [x + sx * size, y], [x + sx * size, y + sy * arm], [x + sx * arm, y + sy * arm],
                    [x + sx * arm, y + sy * size], [x, y + sy * size]], float)
    s = _light(sheet)
    #--- Its shadow on the wood, toward the lower right.
    sh = pts + s * 3.0
    M.shadow(sheet, np.vstack([sh, pts[::-1]]), pts, reach=4, hi=0.85, sharp=True, spacing=1.2)
    sheet.fill(pts)
    M.hatch(sheet, m=sheet.mask(np.vstack([pts, pts[:1]])), spacing=2.0, length=(4, 12), passes=3, lo=0.12, hi=0.9, rim=0.4)
    M.outline(sheet, pts, closed=True, width=1.5, shade=0.7, curve=False)
    if nuts:
        nut(sheet, [x + sx * (size - arm * 0.55), y + sy * arm * 0.5], arm * 0.42, washer=False)
        nut(sheet, [x + sx * arm * 0.5, y + sy * (size - arm * 0.55)], arm * 0.42, washer=False)
    sheet.dot(x + sx * arm * 0.5, y + sy * arm * 0.5, arm * 0.16, weight=1.4)


def strap(sheet, path, width=6, spacing=12):
    """An iron band along a path: dark, its lit edge paper, rivets down it."""
    sp = smooth(path, step=1.0)
    n, _ = normals(sp)
    body = np.vstack([sp + n * width / 2, (sp - n * width / 2)[::-1]])
    s = _light(sheet)
    M.shadow(sheet, np.vstack([sp - n * width / 2 + s * 3, (sp - n * width / 2)[::-1]]), sp - n * width / 2, reach=4, hi=0.8, sharp=False, spacing=1.2)
    sheet.fill(body)
    M.hatch(sheet, m=sheet.mask(body), spacing=1.5, length=(6, 18), passes=3, lo=0.25, hi=1.0, rim=0.3)
    M.outline(sheet, sp + n * width / 2, width=1.2, curve=False)
    M.outline(sheet, sp - n * width / 2, width=1.4, curve=False)
    M.rivets(sheet, sp, spacing=spacing, r=width * 0.18)


def vertebrae(sheet, path, width=10, gap=1.25):
    """A spine of plates along a path, each shaded round with a bead in its middle, dark between: the machine's backbone grown in."""
    sp = smooth(path, step=1.0)
    n, d = normals(sp)
    step = max(3, int(width * gap * 0.7))
    s = _light(sheet)
    for k in range(step // 2, len(sp) - step // 2, step):
        c, nn, dd = sp[k], n[k], d[k]
        t = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        seg = c + nn * (np.cos(t) * width / 2)[:, None] + dd * (np.sin(t) * step * 0.42)[:, None]
        sheet.fill(seg)
        m = sheet.mask(seg)
        M.lengthwise(sheet, M.round_tone(M.across(sheet, [c - dd * step, c + dd * step], m), 0.15, 1.0) * m, [c - nn * width, c + nn * width],
                     spacing=1.2, length=(3, 9), width=0.55, passes=2)
        M.outline(sheet, seg, closed=True, width=1.1, retrace=0)
        sheet.dot(*(c + s * 0.6), max(0.8, width * 0.12), weight=1.3)


OPS = {
    'nut': nut,
    'bolts': bolts,
    'flange': flange,
    'conduit': conduit,
    'bracket': bracket,
    'strap': strap,
    'vertebrae': vertebrae,
}

#--- "Manner": "biomech" on a drawing: the pen leant on harder than the everyday manner, not as far as "heavy"'s near-solid: more passes,
#--- laid closer and finer, deeper rims and shadows that reach further, pipes always grooved. Any op that names one of these keeps its own.
MANNER = {
    'form': {'lo': 0.1, 'hi': 0.95, 'passes': 3, 'spacing': 2.6, 'width': 2.0, 'rim': 0.45, 'fine': True},
    'hatch': {'lo': 0.1, 'hi': 0.95, 'passes': 3, 'spacing': 2.4, 'rim': 0.45},
    'outline': {'width': 2.0, 'weight': 1.0, 'shade': 0.7},
    'tube': {'style': 'groove', 'contour': 1.8, 'hi': 0.95},
    'shadow': {'hi': 0.95, 'reach': 22, 'spacing': 1.6},
}
