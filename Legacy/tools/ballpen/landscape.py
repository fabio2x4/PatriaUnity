"""The chapter backdrops' marks (Fabio, 2026-11-04): land in ridges one behind the other, each dark at its crest and fading into the
mist below it; the sky in long strokes, darker overhead, the clouds left as paper cut out of it; forest as rows of crowns; and the
small things far off, palms, cacti, bushes, houses, drawn at the size seen.

The ops (ridge, sky, canopy) join build.OPS through backdrop.py; the rest return op lists in sheet pixels.
"""
import numpy as np

from pen import resample, blur
import motifs as M


def r1(v):
    return [round(float(a), 1) for a in v]


def _patches(sheet, sigma=36):
    """A slow field about 1, so the tone of a big band shifts in patches as a hand's does."""
    f = blur(sheet.rnd.random((sheet.h, sheet.w)).astype(np.float32), sigma)
    return (f - f.mean()) / max(1e-6, f.std())


def _along(sheet, field, curve_y, floor, length, width, weight, step=1.0):
    """Strokes along one curve y(x), broken where the tone is under floor, each as heavy as the tone under it."""
    r = sheet.rnd
    xs = np.arange(0, sheet.w, step, dtype=np.float32)
    ys = curve_y[xs.astype(int)]
    xi, yi = xs.astype(int), ys.astype(int)
    ok = (yi >= 0) & (yi < sheet.h)
    on = np.zeros(len(xs), bool)
    on[ok] = field[yi[ok], xi[ok]] > floor
    for a, b in M.runs(on):
        pos = a + int(r.uniform(0, 8))
        while pos < b - 3:
            end = min(b, pos + int(r.uniform(*length)))
            seg = np.column_stack([xs[pos:end], ys[pos:end] + r.normal(0, 0.35)])
            sheet.pen(seg, width=width, weight=weight * r.uniform(0.8, 1.1), taper=(4, 8), tone=field, wobble=0.25)
            pos = end + int(r.uniform(2, 9))


def ridge(sheet, line, lo=0.0, hi=0.45, fall=80.0, slope=0.6, spacing=3.2, width=0.65, weight=0.8, crest=1.1, crest_weight=0.8,
          flat=140.0, cross=0.62, angle=72, length=(18, 64), floor=0.07, noise=0.25, mist=1.0):
    """A band of land from its skyline to the foot of the sheet, standing in front of what is drawn already.
    Its tone is darkest at the crest and fades over fall below it, as a ridge does into the haze of the valley in front; the slopes
    facing away from the light are darker by slope. Strokes run along the land, each one the skyline flattened a little more with
    depth (flat), a second pass between them in the darker parts, and short strokes down the fall of the slope (angle) in the darkest."""
    r = sheet.rnd
    p = resample(np.asarray(line, float), 2.0)
    W, H = sheet.w, sheet.h
    poly = np.vstack([p, [[p[-1, 0], H + 30], [p[0, 0], H + 30]]])
    sheet.fill(poly)
    m = sheet.mask(poly)
    xs = np.arange(W, dtype=np.float32)
    sky = np.interp(xs, p[:, 0], p[:, 1]).astype(np.float32)
    k = np.ones(41) / 41
    soft = np.convolve(np.pad(sky, 20, mode='edge'), k, 'valid').astype(np.float32)
    face = np.clip(np.gradient(soft) * 2.2, -1, 1)
    Y = np.arange(H, dtype=np.float32)[:, None]
    d = np.maximum(Y - sky[None, :], 0)
    crest_t = np.exp(-d / fall) * mist + (1 - mist)
    side = np.clip(0.5 + 0.5 * face, 0, 1)[None, :] * np.exp(-d / (fall * 2.5))
    t = lo + (hi - lo) * (0.62 * crest_t + slope * side)
    t = np.clip(t * (1 + noise * _patches(sheet)), 0, 1) * m
    mean = float(sky.mean())
    #--- The first pass: one stroke per contour, the skyline flattening as it goes down.
    deepest = H - float(sky.min())
    d0 = r.uniform(1.0, spacing)
    while d0 < deepest:
        e = np.exp(-d0 / flat)
        cy = (mean + (sky - mean) * e + d0).astype(np.float32)
        _along(sheet, t, cy, floor, length, width, weight)
        if d0 > spacing:
            second = np.clip((t - 0.4) / 0.6 * 1.3, 0, 1)
            _along(sheet, second, cy + spacing * 0.5, floor, length, width * 0.9, weight)
        d0 += spacing * r.uniform(0.85, 1.2) * (1 + d0 / (deepest * 3))
    third = np.clip((t - cross) / (1 - cross) * 1.4, 0, 1)
    if third.max() > floor:
        M.parallel(sheet, third, angle, spacing * 1.3, (6, 16), width, weight)
    if crest:
        M.outline(sheet, p, width=crest, weight=crest_weight, shade=0.5)


def sky(sheet, horizon=420, top=0.3, bottom=0.0, spacing=3.6, length=(60, 190), width=0.55, weight=0.8, noise=0.3, wave=1.6):
    """The sky: the whole sheet papel, and long strokes nearly level over it, close and dark overhead, thinning to bare paper toward
    the horizon, each row swelling gently as a hand's does. Clouds filled afterwards take the strokes back and stand out as paper."""
    W, H = sheet.w, sheet.h
    r = sheet.rnd
    sheet.fill([[-4, -4], [W + 4, -4], [W + 4, H + 4], [-4, H + 4]], front=False)
    Y = np.arange(H, dtype=np.float32)[:, None]
    u = np.clip(1 - Y / horizon, 0, 1) ** 1.5
    t = (bottom + (top - bottom) * u) * np.ones((1, W), np.float32)
    t = np.clip(t * (1 + noise * _patches(sheet, 70)), 0, 1)
    xs = np.arange(W, dtype=np.float32)
    for k, (thr, shift) in enumerate(((0.0, 0.0), (0.55, 0.5))):
        field = t if k == 0 else np.clip((t - top * thr) / max(1e-3, top * (1 - thr)), 0, 1) * t
        y = r.uniform(0, spacing) + shift * spacing
        while y < horizon:
            lam, ph = r.uniform(300, 800), r.uniform(0, 6.3)
            cy = (y + wave * np.sin(2 * np.pi * xs / lam + ph) + 0.004 * (xs - W / 2) * r.normal(0, 1)).astype(np.float32)
            _along(sheet, field, cy, 0.03, length, width, weight)
            y += spacing * r.uniform(0.8, 1.25)


def canopy(sheet, line, size=10.0, depth=220.0, lo=0.15, hi=0.75, density=1.0, width=0.7):
    """A forest seen from far off: rows of crowns under a skyline, each the upper arc of a crown with its shade worked under it on the
    side away from the light, smaller and fainter the deeper they lie under the mist."""
    r = sheet.rnd
    p = resample(np.asarray(line, float), 2.0)
    W, H = sheet.w, sheet.h
    xs = np.arange(W, dtype=np.float32)
    sky = np.interp(xs, p[:, 0], p[:, 1]).astype(np.float32)
    m = (np.arange(H)[:, None] > sky[None, :] + 2).astype(np.float32)
    d = size * r.uniform(0.6, 1.0)
    while d < depth:
        fade = np.exp(-d / (depth * 0.55))
        x = r.uniform(-size, size)
        while x < W + size:
            s = size * r.uniform(0.7, 1.3) * (1 + 0.25 * d / depth)
            if r.random() < density:
                cx = x + r.normal(0, s * 0.2)
                cy = float(np.interp(cx, xs, sky)) + d + r.normal(0, s * 0.3)
                a = np.linspace(np.pi + r.uniform(0.1, 0.5), 2 * np.pi - r.uniform(0.0, 0.4), 12)
                arc = np.column_stack([cx + s * np.cos(a), cy + s * 0.75 * np.sin(a)])
                w = lo + (hi - lo) * fade
                sheet.pen(arc, width=width, weight=w, taper=(2, 4), clip=m, wobble=0.25)
                #--- The shade under it, a few short strokes low on its right.
                for j in range(int(r.integers(2, 5))):
                    q = np.array([cx + s * r.uniform(-0.1, 0.8), cy + s * r.uniform(0.0, 0.5)])
                    sheet.pen([q, q + [s * 0.5, s * 0.25]], width=width * 0.9, weight=w * 0.8, taper=(1, 2), clip=m, wobble=0.1)
            x += s * r.uniform(1.4, 2.0)
        d += size * r.uniform(0.7, 1.0) * (1 + d / depth)


# ---------------------------------------------------------------------------------------------------------------------------------
# Generators: op lists in sheet pixels.

def cloud(rnd, x, base, w, h, flat=0.0, belly=0.3):
    """A cumulus far off as a pen draws one against a hatched sky: sky.py's heap of lobes, left as paper so the sky's strokes stop at
    its edge, each lobe shaded low on its right, the belly shadowed, and no closed contour: a light line only under its base and up
    its shadow side. flat in 0..1 squashes it toward the horizon."""
    from sky import cumulus
    h = max(14.0, h * (1 - 0.5 * flat))
    doc = cumulus(int(rnd.integers(1 << 30)), int(w), int(h), rnd.uniform(0.3, 0.7), rnd.uniform(0.85, 1.0) - 0.2 * flat,
                  (0.28, 0.55) if flat < 0.5 else (0.45, 0.8))
    dx, dy = x - w / 2, base - (h - 5)
    ops = []
    for op in doc['Ops']:
        if op['Op'] == 'outline' and op.get('Closed'):
            sil = np.asarray(op['Points'], float)
            b = sil[:, 1].max()
            low = sil[sil[:, 1] >= b - 0.5]
            if len(low) > 2:
                x0, x1 = low[:, 0].min(), low[:, 0].max()
                ops.append(move({'Op': 'outline', 'Points': [r1([a, b + 0.04 * h * np.sin(np.pi * (a - x0) / (x1 - x0))]) for a in np.linspace(x0 + 4, x1 - 2, 8)],
                            'Width': 0.85, 'Weight': 0.65, 'Retrace': 0}, dx, dy))
            east = sil[(sil[:, 0] > sil[:, 0].min() + 0.6 * np.ptp(sil[:, 0])) & (sil[:, 1] < b - 1)]
            if len(east) > 3:
                east = east[np.argsort(east[:, 0])]
                ops.append(move({'Op': 'outline', 'Points': [r1(q) for q in east[::2]], 'Width': 0.85, 'Weight': 0.55, 'Retrace': 0}, dx, dy))
            continue
        op = dict(op)
        if op['Op'] == 'outline':
            #--- Only some of the lobes' inner curves, and faint, or the heap reads as lace.
            if rnd.random() < 0.55:
                continue
            op.update(Width=0.7, Weight=0.3, Retrace=0)
        elif op['Op'] == 'hatch':
            op.update(Hi=belly)
        elif op['Op'] == 'shadow':
            op.update(Hi=belly * 1.1)
        ops.append(move(op, dx, dy))
    return ops


def move(op, dx, dy):
    """The same op moved by dx, dy."""
    out = dict(op)
    for key in POINT_KEYS:
        if key in out:
            out[key] = np.round(np.asarray(out[key], float) + np.array([dx, dy]), 1).tolist()
    return out


def wisp(rnd, x, y, w, h):
    """A thin bank low over the horizon: a long flat paper streak, a line or two under it."""
    xs = np.linspace(x - w / 2, x + w / 2, 14)
    up = y - h * np.sin(np.pi * np.linspace(0, 1, 14)) ** 0.7 * rnd.uniform(0.7, 1.2, 14)
    dn = y + h * 0.25 * np.sin(np.pi * np.linspace(0, 1, 14))
    sil = [r1([a, b]) for a, b in zip(xs, up)] + [r1([a, b]) for a, b in zip(xs[::-1], dn[::-1])]
    ops = [{'Op': 'fill', 'Points': sil}]
    ops.append({'Op': 'outline', 'Points': [r1([a, b]) for a, b in zip(xs[2:-2], dn[2:-2])], 'Width': 0.7, 'Weight': 0.4, 'Retrace': 0})
    return ops


def royal_palm(rnd, x, y, h, lean=0.0):
    """A palma real: the tall grey column swelling a little low and narrowing, the green crownshaft, the plume of fronds arching out
    and down."""
    top = np.array([x + lean * h, y - h * 0.8])
    w = max(1.6, h * 0.032)
    ops = [{'Op': 'tube', 'Spine': [r1([x, y + 2]), r1([x + lean * h * 0.4, y - h * 0.35]), r1(top)], 'Width': [w * 1.25, w * 0.9], 'Ribs': 0, 'Contour': 0.9}]
    shaft = top + [lean * h * 0.06, -h * 0.12]
    c = shaft + [0, -h * 0.02]
    #--- The shaft runs on into the fronds, so no sky shows under the plume.
    ops.append({'Op': 'tube', 'Spine': [r1(top), r1(shaft), r1(c + [0, -h * 0.006])], 'Width': [w * 1.0, w * 0.9], 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.8, 'Contour': 0.9})
    for ang in np.linspace(-175, -5, int(rnd.integers(8, 11))):
        a = np.radians(ang + rnd.uniform(-8, 8))
        L = h * rnd.uniform(0.24, 0.32)
        droop = 0.55 if abs(ang + 90) > 40 else 0.25
        pts = [c + L * t * np.array([np.cos(a), np.sin(a)]) + [0, L * droop * t ** 2.2] for t in np.linspace(0, 1, 6)]
        ops.append({'Op': 'tube', 'Spine': [r1(q) for q in pts], 'Width': [max(1.0, h * 0.012), 0.4], 'Ribs': 0, 'Contour': 0.8})
        for t in (0.35, 0.55, 0.75, 0.92):
            q = pts[int(t * 5)]
            ops.append({'Op': 'outline', 'Points': [r1(q), r1(q + [rnd.uniform(-1.5, 1.5), h * 0.045])], 'Width': 0.6, 'Weight': 0.6, 'Retrace': 0})
    return ops


def coco_palm(rnd, x, y, h, lean=0.25):
    """A coconut palm by the sea: a slim ringed trunk bowing out and up, a ragged crown of fronds spreading and tipping over at their
    ends, leaflets hanging from them, nuts under it."""
    tip = np.array([x + lean * h, y - h * 0.88])
    mid = np.array([x + lean * h * 0.35, y - h * 0.48])
    w = max(1.6, h * 0.028)
    ops = [{'Op': 'tube', 'Spine': [r1([x, y + 2]), r1(mid), r1(tip)], 'Width': [w * 1.35, w * 0.85], 'Style': 'groove', 'Ribs': 0.9, 'Hi': 0.7, 'Contour': 0.8}]
    for ang in np.linspace(-165, -15, int(rnd.integers(8, 11))):
        a = np.radians(ang + rnd.uniform(-9, 9))
        L = h * rnd.uniform(0.24, 0.34)
        droop = 0.45 if abs(ang + 90) > 45 else 0.15
        k = max(7, int(L / 5))
        pts = [tip + L * t * np.array([np.cos(a), np.sin(a)]) + [0, L * droop * t ** 2.4] for t in np.linspace(0, 1, k)]
        ops.append({'Op': 'tube', 'Spine': [r1(q) for q in pts], 'Width': [max(0.9, h * 0.009), 0.35], 'Ribs': 0, 'Contour': 0.7})
        for i in range(2, k):
            q = pts[i]
            ops.append({'Op': 'outline', 'Points': [r1(q), r1(q + [rnd.uniform(-1.5, 1.5), h * 0.04 * rnd.uniform(0.6, 1.1)])], 'Width': 0.55, 'Weight': 0.6, 'Retrace': 0})
    for k in range(3):
        ops.append({'Op': 'dot', 'At': r1(tip + [rnd.uniform(-h * 0.025, h * 0.025), h * 0.025]), 'R': round(max(0.9, h * 0.014), 1)})
    return ops


def uva(rnd, x, y, w, h, lo=0.04, hi=0.55):
    """Uva caleta far off: one low mound whose edge is scalloped by its round stiff leaves, shaded as a whole, the curves of some of
    its leaves drawn inside it, a few red-veined, the tangle dark under it."""
    leaves = []
    for k in range(int(np.clip(w * h / 160, 10, 60))):
        u = rnd.uniform(-1, 1)
        r = h * rnd.uniform(0.13, 0.21)
        top = y - (h - r) * np.sqrt(max(0.0, 1 - u * u)) * rnd.uniform(0.75, 1.0)
        leaves.append((x + u * (w / 2 - r), rnd.uniform(top, max(top, y - r * 0.8)), r))
    xs = np.arange(x - w / 2, x + w / 2 + 1, 2.0)
    edge = np.full(len(xs), np.inf)
    for cx, cy, r in leaves:
        inside = np.abs(xs - cx) < r
        edge[inside] = np.minimum(edge[inside], cy - r * 0.85 * np.sqrt(1 - ((xs[inside] - cx) / r) ** 2))
    keep = edge < y
    if keep.sum() < 4:
        return []
    xs, edge = xs[keep], edge[keep]
    mound = [r1([a, b]) for a, b in zip(xs, edge)] + [r1([xs[-1], y + 2]), r1([xs[0], y + 2])]
    ops = [{'Op': 'scribble', 'Region': [r1([x - w * 0.45, y - h * 0.2]), r1([x + w * 0.45, y - h * 0.2]), r1([x + w * 0.5, y + 2]), r1([x - w * 0.5, y + 2])], 'Density': 0.6},
           {'Op': 'form', 'Points': mound, 'Sharp': True, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Width': 0.9, 'Fine': True}]
    for cx, cy, r in sorted(leaves, key=lambda l: l[1]):
        if rnd.random() < 0.55:
            a = np.linspace(np.pi + rnd.uniform(0.1, 0.4), 2 * np.pi - rnd.uniform(0.1, 0.5), 8)
            ops.append({'Op': 'outline', 'Points': [r1([cx + r * np.cos(t), cy + r * 0.85 * np.sin(t)]) for t in a], 'Width': 0.65, 'Weight': 0.55, 'Retrace': 0})
        if rnd.random() < 0.2:
            ops.append({'Op': 'outline', 'Points': [r1([cx - r * 0.1, cy + r * 0.6]), r1([cx, cy]), r1([cx + r * 0.4, cy - r * 0.4])], 'Width': 0.55, 'Weight': 0.5, 'Retrace': 0})
    return ops


def cayuco(rnd, x, y, h, stems, w, band=False, areoles=True, contour=0.9, hi=0.72):
    """A cardón as it grows on the Línea Noroeste (the cayuco, Stenocereus): a short trunk splitting low into a tight clump of slim
    columns, each bending out a little and then straight up beside the others, of uneven heights, blunt-tipped; ribs run down
    them, the areoles in rows on the ribs. x, y the trunk's foot, h the tallest column, w a column's width. band collars one column,
    the machine in it."""
    trunk = h * rnd.uniform(0.06, 0.14)
    split = y - trunk
    ops = [{'Op': 'scribble', 'Region': [r1([x - w * 1.6, y - h * 0.03]), r1([x + w * 1.6, y - h * 0.03]), r1([x + w * 2.0, y + 2]), r1([x - w * 2.0, y + 2])], 'Density': 0.8},
           #--- The trunk behind the columns, up into their feet, so they grow out of it without a seam.
           {'Op': 'tube', 'Spine': [r1([x, y + 2]), r1([x, split - w * 0.8])], 'Width': [w * 1.5, w * 1.3], 'Style': 'groove', 'Ribs': 0, 'Hi': hi, 'Contour': contour}]
    cols = []
    for k in range(stems):
        u = (k - (stems - 1) / 2)
        foot = x + u * w * 0.35
        top_x = x + u * w * rnd.uniform(1.15, 1.35)
        rise = h * (1.0 - 0.45 * abs(u) / max(1, (stems - 1) / 2)) * rnd.uniform(0.72, 1.0)
        bend = split - w * rnd.uniform(0.6, 1.4)
        spine = [r1([foot, split + w * 0.2]), r1([(foot + top_x) / 2, bend]), r1([top_x, bend - w * 1.2]), r1([top_x + rnd.uniform(-0.6, 0.6), y - rise])]
        cols.append((abs(u) + rnd.uniform(0, 0.4), spine))
    #--- The outer columns behind, the middle ones in front; each its blunt tip, its ribs and areoles.
    for i, (_, spine) in enumerate(sorted(cols, key=lambda c: -c[0])):
        cw = w * rnd.uniform(0.85, 1.05)
        op = {'Op': 'tube', 'Spine': spine, 'Width': [cw * 1.05, cw], 'Style': 'groove', 'Ribs': 0, 'Hi': hi, 'Contour': contour}
        if band and i == stems - 1:
            op['Bands'] = [0.45]
        ops.append(op)
        tx, ty = spine[-1]
        ops.append({'Op': 'tube', 'Spine': [r1([tx, ty + 1]), r1([tx, ty - cw * 0.45])], 'Width': [cw, cw * 0.5], 'Style': 'groove', 'Ribs': 0, 'Hi': hi, 'Contour': contour})
        bx, by = spine[2]
        for f in ((-0.27, 0.6), (0.02, 0.75), (0.3, 0.6)):
            line = [r1([bx + f[0] * cw, by]), r1([tx + f[0] * cw, ty - cw * 0.1])]
            ops.append({'Op': 'outline', 'Points': line, 'Width': max(0.5, cw * 0.05), 'Weight': f[1], 'Retrace': 0})
            if areoles:
                for t in np.arange(rnd.uniform(0.02, 0.06), 0.97, max(0.02, cw * 0.55 / max(1.0, by - ty))):
                    ax, ay = line[0][0] + (line[1][0] - line[0][0]) * t, line[0][1] + (line[1][1] - line[0][1]) * t
                    ops.append({'Op': 'dot', 'At': r1([ax + rnd.uniform(-0.4, 0.4), ay]), 'R': round(max(0.6, cw * 0.045), 2)})
    return ops


def cardon(rnd, x, y, h, arms=2, band=False):
    """A cardón far off: the cayuco's clump at the size seen, arms + 3 columns, no areoles."""
    return cayuco(rnd, x, y, h, arms + 3, max(2.6, h * 0.075), band, areoles=False)


def bush(rnd, x, y, w, h, lo=0.12, hi=0.7):
    """A clump of scrub: small irregular lumps heaped into a mound, each shaded on its own, the tangle dark at the foot."""
    ops = [{'Op': 'scribble', 'Region': [r1([x - w * 0.45, y - h * 0.25]), r1([x + w * 0.45, y - h * 0.25]), r1([x + w * 0.5, y + 2]), r1([x - w * 0.5, y + 2])], 'Density': 0.7}]
    lumps = []
    for i in range(int(rnd.integers(5, 9))):
        u = rnd.uniform(-1, 1)
        rx, ry = w * rnd.uniform(0.12, 0.2), h * rnd.uniform(0.25, 0.38)
        lumps.append((x + u * (w / 2 - rx), y - ry * 0.6 - h * 0.55 * np.sqrt(1 - u * u) * rnd.uniform(0.4, 1.0), rx, ry))
    lumps.sort(key=lambda l: l[1])
    for cx, cy, rx, ry in lumps:
        pts = [r1([cx + rx * np.cos(a) * rnd.uniform(0.7, 1.2), min(y + 1, cy + ry * np.sin(a) * rnd.uniform(0.7, 1.2))]) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Width': 0.9, 'Fine': True})
    return ops


def tree(rnd, x, y, h, w=None, lo=0.1, hi=0.75):
    """A broad-leaved tree far off, a mango or a guásima: a short trunk, a crown of lumps dark at the foot of each."""
    w = w or h * rnd.uniform(0.9, 1.3)
    ops = [{'Op': 'tube', 'Spine': [r1([x, y + 2]), r1([x + rnd.uniform(-2, 2), y - h * 0.45])], 'Width': [max(2.0, h * 0.08), max(1.5, h * 0.06)], 'Ribs': 0, 'Contour': 0.9}]
    lumps = []
    for i in range(int(rnd.integers(9, 14))):
        u = rnd.uniform(-1, 1)
        cx = x + u * w * 0.4
        cy = y - h * (0.5 + 0.38 * np.sqrt(1 - u * u) * rnd.uniform(0.6, 1.0))
        lumps.append((cx, cy, w * rnd.uniform(0.12, 0.19), h * rnd.uniform(0.1, 0.15)))
    #--- The trunk goes on up into the lump over it and a limb out to each side, behind the leaves: no sky between crown and trunk.
    fork, w1 = ops[0]['Spine'][1], ops[0]['Width'][1]
    near = min(lumps, key=lambda l: abs(l[0] - fork[0]))
    for (cx, cy, _, _), t in ((near, w1), (min(lumps), w1 * 0.6), (max(lumps), w1 * 0.6)):
        ops.append({'Op': 'tube', 'Spine': [fork, r1([(fork[0] + cx) / 2, (fork[1] + cy) / 2 + h * 0.03]), r1([cx, cy])], 'Width': [round(t, 2), round(max(1.0, t * 0.7), 2)], 'Ribs': 0, 'Contour': 0.9})
    lumps.sort(key=lambda l: l[1])
    for cx, cy, rx, ry in lumps:
        pts = [r1([cx + rx * np.cos(a) * rnd.uniform(0.8, 1.15), cy + ry * np.sin(a) * rnd.uniform(0.8, 1.15)]) for a in np.linspace(0, 2 * np.pi, 14)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': lo, 'Hi': hi, 'Passes': 2, 'Width': 0.8, 'Fine': True})
    return ops


def maguey(rnd, x, y, h, lo=0.05, hi=0.6):
    """A maguey far off: a rosette of stiff pointed leaves fanning up and out from the ground, the inner ones upright."""
    ops = [{'Op': 'scribble', 'Region': [r1([x - h * 0.5, y - h * 0.12]), r1([x + h * 0.5, y - h * 0.12]), r1([x + h * 0.55, y + 2]), r1([x - h * 0.55, y + 2])], 'Density': 0.7}]
    for ang in sorted(np.linspace(-165, -15, int(rnd.integers(7, 11))), key=lambda a: -abs(a + 90)):
        a = np.radians(ang + rnd.uniform(-6, 6))
        L = h * (1.0 - 0.45 * abs(ang + 90) / 75) * rnd.uniform(0.85, 1.05)
        d = np.array([np.cos(a), np.sin(a)])
        n = np.array([-d[1], d[0]])
        b = np.array([x, y])
        tip = b + d * L + [0, L * 0.08]
        wid = h * 0.07
        ops.append({'Op': 'form', 'Points': [r1(b + n * wid), r1(b + d * L * 0.5 + n * wid * 0.8), r1(tip), r1(b + d * L * 0.5 - n * wid * 0.8), r1(b - n * wid)],
                    'Along': [r1(b), r1(tip)], 'Lo': lo, 'Hi': hi, 'Passes': 1, 'Width': 0.8, 'Sharp': True})
    return ops


def bayahonda(rnd, x, y, h, w=None):
    """A bayahonda far off: a crooked trunk forking low, limbs spreading out and up, a thin broken crown of feathery leaves in many
    small tufts, the sky showing between them."""
    w = w or h * rnd.uniform(1.3, 1.7)
    fork = np.array([x + rnd.uniform(-4, 4), y - h * 0.32])
    ops = [{'Op': 'tube', 'Spine': [r1([x, y + 2]), r1([x - h * 0.06, y - h * 0.16]), r1(fork)], 'Width': [max(2.0, h * 0.06), max(1.5, h * 0.045)], 'Ribs': 0.5, 'Style': 'groove', 'Hi': 0.75, 'Contour': 0.9}]
    tufts = []
    for e in np.linspace(-0.5, 0.5, int(rnd.integers(3, 6))):
        end = np.array([x + e * w * 0.8, y - h * rnd.uniform(0.6, 0.8)])
        bend = (fork + end) / 2 + [rnd.uniform(-h * 0.06, h * 0.06), -h * 0.04]
        ops.append({'Op': 'tube', 'Spine': [r1(fork), r1(bend), r1(end)], 'Width': [max(1.4, h * 0.03), 0.7], 'Ribs': 0, 'Contour': 0.8})
        for k in range(int(rnd.integers(2, 4))):
            tufts.append((end[0] + rnd.uniform(-w * 0.12, w * 0.12), end[1] - h * rnd.uniform(0.0, 0.1), w * rnd.uniform(0.07, 0.12), h * rnd.uniform(0.05, 0.08)))
    tufts.sort(key=lambda l: l[1])
    for cx, cy, rx, ry in tufts:
        pts = [r1([cx + rx * np.cos(a) * rnd.uniform(0.75, 1.15), cy + ry * np.sin(a) * rnd.uniform(0.7, 1.2)]) for a in np.linspace(0, 2 * np.pi, 14)[:-1]]
        ops.append({'Op': 'form', 'Points': pts, 'Lo': 0.1, 'Hi': 0.7, 'Passes': 2, 'Width': 0.7, 'Fine': True})
    return ops


def house(rnd, x, y, w, h, roof='tile', lo=0.02, hi=0.3):
    """A small house far off: a lime-washed wall, a door and a window or two dark in it, a roof of tiles or thatch with its eave's shade."""
    rh = h * rnd.uniform(0.5, 0.7)
    wall = [r1([x, y + 2]), r1([x, y - h]), r1([x + w, y - h]), r1([x + w, y + 2])]
    ops = [{'Op': 'form', 'Points': wall, 'Sharp': True, 'Fine': True, 'Lo': lo, 'Hi': hi, 'Width': 0.9, 'Passes': 2}]
    over = w * 0.08
    if roof == 'flat':
        ops.append({'Op': 'form', 'Points': [r1([x - over, y - h]), r1([x - over, y - h - h * 0.14]), r1([x + w + over, y - h - h * 0.14]), r1([x + w + over, y - h])], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.7, 'Width': 0.9, 'Passes': 2})
    else:
        ridge_y = y - h - rh
        pts = [r1([x - over, y - h + 1]), r1([x + w * 0.2, ridge_y]), r1([x + w * 0.8, ridge_y]), r1([x + w + over, y - h + 1])]
        ops.append({'Op': 'form', 'Points': pts, 'Sharp': True, 'Lo': 0.25 if roof == 'tile' else 0.35, 'Hi': 0.8, 'Width': 0.9, 'Passes': 3, 'Angle': 90 if roof == 'tile' else 75})
    ops.append({'Op': 'shadow', 'Points': [r1([x, y - h]), r1([x + w, y - h]), r1([x + w, y - h + h * 0.25]), r1([x, y - h + h * 0.25])], 'Edge': [r1([x, y - h]), r1([x + w, y - h])], 'Reach': round(h * 0.25, 1), 'Hi': 0.6})
    dw = max(2.0, w * 0.14)
    dx = x + w * rnd.uniform(0.3, 0.6)
    ops.append({'Op': 'form', 'Points': [r1([dx, y + 1]), r1([dx, y - h * 0.6]), r1([dx + dw, y - h * 0.6]), r1([dx + dw, y + 1])], 'Sharp': True, 'Lo': 0.75, 'Hi': 1.0, 'Width': 0.7, 'Passes': 3})
    for wx in (x + w * 0.12, x + w * 0.75):
        if w > 26 and abs(wx - dx) > dw * 1.5:
            ww = max(2.0, w * 0.1)
            ops.append({'Op': 'form', 'Points': [r1([wx, y - h * 0.35]), r1([wx, y - h * 0.65]), r1([wx + ww, y - h * 0.65]), r1([wx + ww, y - h * 0.35])], 'Sharp': True, 'Lo': 0.7, 'Hi': 1.0, 'Width': 0.6, 'Passes': 3})
    return ops


def tower(rnd, x, y, w, h):
    """A church tower far off: two stages, the belfry's arches dark, a cupola or a short spire, a cross."""
    ops = [{'Op': 'form', 'Points': [r1([x, y + 2]), r1([x, y - h * 0.62]), r1([x + w, y - h * 0.62]), r1([x + w, y + 2])], 'Sharp': True, 'Fine': True, 'Lo': 0.02, 'Hi': 0.32, 'Width': 0.9}]
    w2 = w * 0.8
    x2 = x + (w - w2) / 2
    ops.append({'Op': 'form', 'Points': [r1([x2, y - h * 0.62]), r1([x2, y - h * 0.86]), r1([x2 + w2, y - h * 0.86]), r1([x2 + w2, y - h * 0.62])], 'Sharp': True, 'Fine': True, 'Lo': 0.02, 'Hi': 0.36, 'Width': 0.9})
    aw = w2 * 0.3
    for ax in (x2 + w2 * 0.12, x2 + w2 * 0.58):
        ops.append({'Op': 'form', 'Points': [r1([ax, y - h * 0.65]), r1([ax, y - h * 0.79]), r1([ax + aw / 2, y - h * 0.83]), r1([ax + aw, y - h * 0.79]), r1([ax + aw, y - h * 0.65])], 'Lo': 0.75, 'Hi': 1.0, 'Width': 0.6})
    cx = x + w / 2
    ops.append({'Op': 'form', 'Points': [r1([x2 - 1, y - h * 0.86]), r1([cx - w2 * 0.3, y - h * 0.94]), r1([cx, y - h * 0.98]), r1([cx + w2 * 0.3, y - h * 0.94]), r1([x2 + w2 + 1, y - h * 0.86])], 'Lo': 0.1, 'Hi': 0.7, 'Width': 0.9})
    ops.append({'Op': 'outline', 'Points': [r1([cx, y - h * 0.98]), r1([cx, y - h * 1.08])], 'Width': 0.9, 'Retrace': 0})
    ops.append({'Op': 'outline', 'Points': [r1([cx - w * 0.08, y - h * 1.05]), r1([cx + w * 0.08, y - h * 1.05])], 'Width': 0.8, 'Retrace': 0})
    return ops


def citadel(rnd, x, y, w):
    """The Citadelle far off on its peak, as town.py's BP167 draws it but small: the walls, the prow west, the battery's flank, its
    tiers; x, y the prow's foot."""
    s = w / 168.0
    p = lambda a, b: r1([x + (a - 150) * s, y + (b - 108) * s])
    ops = [{'Op': 'form', 'Points': [p(150, 108), p(168, 70), p(190, 50), p(300, 46), p(318, 60), p(318, 108)], 'Sharp': True, 'Fine': True,
            'Lo': 0.1, 'Hi': 0.6, 'Width': 0.8, 'Passes': 2},
           {'Op': 'shadow', 'Points': [p(190, 50), p(300, 46), p(300, 62), p(190, 66)], 'Edge': [p(190, 50), p(300, 46)], 'Reach': round(10 * s, 1)}]
    for b in (66, 84):
        ops.append({'Op': 'outline', 'Points': [p(176, b), p(310, b - 2)], 'Width': 0.6, 'Weight': 0.5, 'Retrace': 0})
    return ops


POINT_KEYS = ('At', 'Points', 'Region', 'Spine', 'Path', 'Line', 'Edge', 'Along')


def shift(op, dx):
    """The same op dx to the right."""
    out = dict(op)
    for key in POINT_KEYS:
        if key in out:
            a = np.asarray(out[key], float)
            if a.ndim == 1:
                a = a + [dx, 0]
            else:
                a = a + np.array([dx, 0])
            out[key] = np.round(a, 1).tolist()
    return out


def blade(rnd, x, y, h, w, lean=0.0, fold=False):
    """A near grass blade from its foot: broad at the root and narrowing to a point, bowing out as it rises; folded, its tip broken
    over and hanging. Strokes along it, shaded round, a midrib down a broad one."""
    th, turn = lean, (rnd.uniform(1.6, 2.4) if fold else rnd.uniform(0.05, 0.5)) * (1 if lean >= 0 else -1)
    p, spine = np.array([x, y], float), []
    for t in np.linspace(0, 1, 16):
        spine.append(p.copy())
        a = th + turn * (np.clip((t - 0.55) / 0.45, 0, 1) ** 1.2 if fold else t ** 1.6)
        p = p + np.array([np.sin(a), -np.cos(a)]) * h / 15
    spine = np.array(spine)
    d = np.gradient(spine, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(1e-6, np.hypot(d[:, 0], d[:, 1]))[:, None]
    t = np.linspace(0, 1, len(spine))
    half = (w * (1 - t) ** 0.85 + 0.5) / 2
    pts = np.vstack([spine + n * half[:, None], (spine - n * half[:, None])[::-1]])
    ops = [{'Op': 'form', 'Points': [r1(q) for q in pts], 'Along': [r1(q) for q in spine], 'Lo': 0.1, 'Hi': 0.85, 'Spacing': 2.6, 'Width': 1.1}]
    if w > 13:
        ops.append({'Op': 'outline', 'Points': [r1(q) for q in spine[1:12]], 'Width': 0.6, 'Weight': 0.5, 'Retrace': 0})
    return ops
