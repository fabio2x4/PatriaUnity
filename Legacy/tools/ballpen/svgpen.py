"""The silkscreen props redrawn in ballpoint: each SVG of a PMNGInk sheet, at its own size and silhouette, printed in pen.

The sheet is only read, so silkscreen is one command away: dotnet run --project PMNGInk -- props [sheet].
Its settings mean what they mean to PMNGInk: Ink is the paper inside the drawing, Flood names the borders the
outside is found from, Paper is a ground under the whole frame, Drawings are laid over it, then Crop, then Line/Keep.
Ground, tread and lip pieces get the terrain ops on their own edges; everything else is drawn from its shapes.
"""
import json
import os
import re
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw

from pen import Sheet, INKS, resample
import motifs as M

NS = '{http://www.w3.org/2000/svg}'
GROUND = re.compile(r'(SAND|EARTH)')


def numbers(raw):
    return [float(v) for v in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', raw or '')]


def shapes(path):
    """Every element as (points, closed, filled, stroked, stroke width), in output pixels, styles inherited from groups."""
    root = ET.parse(path).getroot()
    vb = numbers(root.get('viewBox'))
    w, h = (vb[2], vb[3]) if len(vb) == 4 else (numbers(root.get('width'))[0], numbers(root.get('height'))[0])
    ox, oy = (vb[0], vb[1]) if len(vb) == 4 else (0, 0)
    out = []

    def style(e, inh):
        s = dict(inh)
        for k in ('fill', 'stroke', 'stroke-width'):
            if e.get(k):
                s[k] = e.get(k)
        return s

    def walk(el, inh):
        for e in el:
            tag = e.tag.replace(NS, '')
            s = style(e, inh)
            if tag in ('g', 'svg'):
                walk(e, s)
                continue
            figs = []
            if tag == 'rect':
                x, y, rw, rh = (float(e.get(k, 0)) for k in ('x', 'y', 'width', 'height'))
                figs.append(([(x, y), (x + rw, y), (x + rw, y + rh), (x, y + rh)], True))
            elif tag == 'line':
                figs.append(([(float(e.get('x1', 0)), float(e.get('y1', 0))), (float(e.get('x2', 0)), float(e.get('y2', 0)))], False))
            elif tag in ('polygon', 'polyline'):
                n = numbers(e.get('points'))
                figs.append((list(zip(n[0::2], n[1::2])), tag == 'polygon'))
            elif tag == 'path':
                figs += path_figures(e.get('d'))
            fill = s.get('fill', '#000') != 'none'
            stroke = s.get('stroke', 'none') != 'none'
            sw = float(numbers(s.get('stroke-width', '1'))[0]) if stroke else 0
            for pts, closed in figs:
                if len(pts) >= 2:
                    p = (np.asarray(pts, float) - [ox, oy])
                    out.append((p, closed, fill, stroke, sw))
    walk(root, {})
    return int(round(w)), int(round(h)), out


def path_figures(d):
    """The straight-line subset of a path, M L H V Z, absolute or relative, as PMNGInk reads it."""
    figs, fig = [], []
    cx = cy = sx = sy = 0.0
    cmd = 'M'
    toks = re.findall(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d or '')
    i = 0
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd in 'Zz':
                if len(fig) > 1:
                    figs.append((fig, True))
                fig, cx, cy = [], sx, sy
            elif cmd not in 'MmLlHhVv':
                raise ValueError(f'path command {cmd} is a curve')
            continue
        rel = cmd.islower()
        if cmd in 'Hh':
            cx = cx + float(toks[i]) if rel else float(toks[i])
            i += 1
        elif cmd in 'Vv':
            cy = cy + float(toks[i]) if rel else float(toks[i])
            i += 1
        else:
            a, b = float(toks[i]), float(toks[i + 1])
            i += 2
            if cmd in 'Mm':
                if len(fig) > 1:
                    figs.append((fig, False))
                fig = []
                cx, cy = (cx + a, cy + b) if rel else (a, b)
                sx, sy = cx, cy
                cmd = 'l' if rel else 'L'
            else:
                cx, cy = (cx + a, cy + b) if rel else (a, b)
        fig.append((cx, cy))
    if len(fig) > 1:
        figs.append((fig, False))
    return figs


def key_mask(w, h, items, ss=2):
    """What PMNGInk's key plate inks, as a mask: filled shapes and stroked lines at their widths."""
    im = Image.new('L', (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    for p, closed, fill, stroke, sw in items:
        q = [(x * ss, y * ss) for x, y in p]
        if fill and len(q) >= 3:
            d.polygon(q, fill=255)
        if stroke:
            line = q + q[:1] if closed else q
            d.line(line, fill=255, width=max(1, int(round(sw * ss))), joint='curve')
    return np.asarray(im.resize((w, h), Image.BOX)) >= 128


def regions(free):
    """Labels of 4-connected regions of free pixels, by runs: fast enough in Python at any size a prop has."""
    h, w = free.shape
    parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    rows, prev = [], []
    for y in range(h):
        e = np.diff(np.concatenate([[0], free[y].astype(np.int8), [0]]))
        starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]
        cur = []
        j = 0
        for s, t in zip(starts, ends):
            parent.append(len(parent))
            me = len(parent) - 1
            while j < len(prev) and prev[j][1] <= s:
                j += 1
            k = j
            while k < len(prev) and prev[k][0] < t:
                a, b = find(me), find(prev[k][2])
                if a != b:
                    parent[max(a, b)] = min(a, b)
                k += 1
            cur.append((s, t, me))
        rows.append(cur)
        prev = cur
    lab = np.zeros((h, w), np.int32)
    for y, cur in enumerate(rows):
        for s, t, me in cur:
            lab[y, s:t] = find(me)
    return lab


def body_mask(key, flood):
    """Inside the drawing: every pixel the outside, flooded in from the named borders, never reaches. Ink counts as inside."""
    lab = regions(~key)
    edges = set(e.strip().lower() for e in (flood or 'all').split(','))
    if 'all' in edges:
        edges = {'left', 'right', 'top', 'bottom'}
    seeds = set()
    for e, strip in (('top', lab[0]), ('bottom', lab[-1]), ('left', lab[:, 0]), ('right', lab[:, -1])):
        if e in edges:
            seeds |= set(np.unique(strip[strip > 0]).tolist())
    return ~np.isin(lab, list(seeds)) if seeds else np.ones_like(key)


def march(m, sx, sy, reach):
    """How far each pixel of a mask is from its edge, looking along (sx, sy), up to reach."""
    h, w = m.shape
    dist = np.full((h, w), reach, np.float32)
    alive = m.copy()
    for k in range(1, reach + 1):
        dx, dy = int(round(sx * k)), int(round(sy * k))
        look = np.zeros_like(m)
        ys, ye, xs, xe = max(0, -dy), min(h, h - dy), max(0, -dx), min(w, w - dx)
        if ys < ye and xs < xe:
            look[ys:ye, xs:xe] = m[ys + dy:ye + dy, xs + dx:xe + dx]
        dist[alive & ~look] = k
        alive &= look
        if not alive.any():
            break
    return dist


def side(m, sx, sy, reach):
    """0 at the edge facing the light, 1 at the edge away from it."""
    ahead, behind = march(m, sx, sy, reach), march(m, -sx, -sy, reach)
    return behind / (ahead + behind)


def shade(sheet, m, panels, lo=0.03, hi=0.7):
    """Tone over any silhouette: the whole shape lit from the upper left, and each panel its lines close darkened on its shadow side."""
    h, w = m.shape
    sx, sy = sheet.shadow
    f = max(1, int(np.ceil(max(w, h) / 260)))
    small = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((max(1, w // f), max(1, h // f)), Image.BOX)) > 127
    u = side(small, sx, sy, 60)
    u = np.asarray(Image.fromarray(u.astype(np.float32), 'F').resize((w, h), Image.BILINEAR))
    near = march(panels, sx, sy, 14)
    rim = np.exp(-near / 5) * panels
    patch = M.blur(sheet.rnd.random((h, w)).astype(np.float32), 20)
    patch = (patch - patch.mean()) / max(1e-6, patch.std())
    return np.clip(lo + (hi - lo) * u ** 2 + 0.3 * rim + 0.06 * patch, 0, 1) * m


def ground_line(items, h):
    """A ground piece's top edge: its first polygon without the two corners below the canvas."""
    p, closed = items[0][0], items[0][1]
    top = p[p[:, 1] < h - 3]
    if not closed or len(top) < 2 or np.any(np.diff(top[:, 0]) < 0):
        return None
    return top


def tread_edges(items):
    """A tread's far edge running right and near edge running back, from its first polygon."""
    p = items[0][0]
    turn = int(np.argmax(np.diff(p[:, 0]) < 0)) + 1 if np.any(np.diff(p[:, 0]) < 0) else 0
    if turn < 2:
        return None
    far, near = p[:turn], p[turn:][::-1]
    if np.any(np.diff(near[:, 0]) < 0) or len(near) < 2:
        return None
    return far, near


def blades(sheet, items):
    """A lip's grass: each blade polygon flicked as a stroke or two from its base to its tip."""
    r = sheet.rnd
    for p, closed, fill, stroke, sw in items:
        if len(p) != 3:
            continue
        base, tip = (p[0] + p[1]) / 2, p[2]
        h = np.hypot(*(tip - base))
        for off in ((-0.8, 0.8) if r.random() < 0.6 else (0,)):
            b = base + [off * 1.5, 1]
            mid = b + (tip - b) * 0.55 + [r.normal(0, h * 0.08), 0]
            sheet.pen(M.smooth([b, mid, tip], step=1.0), width=0.9, weight=1.15, taper=(0.5, h * 0.8), wobble=0.15)


def visible(items, w):
    """Each stroked shape cut into the runs that are on the canvas: an edge laid outside it, as a tile's sides are, is never drawn."""
    out = []
    for p, closed, fill, stroke, sw in items:
        if not stroke:
            out.append((p, closed, fill, stroke, sw))
            continue
        q = np.vstack([p, p[:1]]) if closed else p
        off = [(a[0] <= 0 and b[0] <= 0) or (a[0] >= w and b[0] >= w) for a, b in zip(q, q[1:])]
        if not any(off):
            out.append((p, closed, fill, stroke, sw))
            continue
        run = []
        for (a, b), o in zip(zip(q, q[1:]), off):
            if o:
                if len(run) > 1:
                    out.append((np.array(run), False, False, True, sw))
                run = []
            else:
                run = run or [a]
                run.append(b)
        if len(run) > 1:
            out.append((np.array(run), False, False, True, sw))
        if fill:
            out.append((p, closed, True, False, 0))
    return out


def pen_width(sw):
    return float(np.clip(sw * 0.5, 0.8, 2.4))


def generic(sheet, items, body, key):
    """Any prop: paper in its silhouette, tone in hatching, every line of the SVG drawn by hand."""
    tone = shade(sheet, body, body & ~key)
    dark = np.zeros_like(body)
    for p, closed, fill, stroke, sw in items:
        if fill and len(p) >= 3:
            dark |= sheet.mask(p)
    for thr, turn, grow in M.HATCH:
        #--- Nothing below a little tone: his lit sides are bare paper, not light hatching.
        field = np.clip((tone - thr - 0.14) / (1 - thr) * 1.7, 0, 1) * ~dark
        M.parallel(sheet, field, 62 + turn, 3.0 * grow, (10, 34), 0.8, 0.9)
    #--- Solid key is a patch worked dark, as he blacks in a window or a hull's shadow.
    if dark.any():
        sheet.under = dark
        for turn in (0, 55, -35):
            M.parallel(sheet, dark.astype(np.float32), 45 + turn, 1.5, (6, 22), 0.9, 1.1, bow=0.3)
    for p, closed, fill, stroke, sw in items:
        if stroke and sw > 0:
            thin = sw <= 1.5
            M.outline(sheet, p, closed=closed, width=pen_width(sw), weight=0.85 if thin else 1.05, shade=0.15 if thin else 0.4,
                      pieces=(60, 220), retrace=0.05 if thin else 0.25, curve=False)
        elif fill and len(p) >= 3:
            M.outline(sheet, p, closed=closed, width=1.2, weight=1.0, curve=False, retrace=0)


def draw(svg, prop, wrap=False):
    w, h, items = shapes(svg)
    ink = prop.get('Ink', 'rojo')
    flood = prop.get('Flood', 'all')
    name = prop['Name']
    seed = sum(map(ord, name)) * 7 + prop.get('Seed', 7)
    big = w * h > 1_200_000
    #--- A backdrop that tiles is drawn a band wider, so its right edge can run on into its left.
    band = 80 if wrap else 0
    sheet = Sheet(w + band, h, seed=seed, ss=2 if big else 3, paper=ink)
    key = key_mask(w, h, items)
    body = body_mask(key, flood)
    kind = 'generic'
    src = prop.get('From', name)
    if GROUND.search(src) and (line := ground_line(items, h)) is not None:
        kind = 'ground'
        M.ground(sheet, line, roots=4 if 'EARTH' in src else 0)
        poly = items[0][0]
        #--- A block whose sides stand inside its canvas keeps them: drawn, and nothing printed past them.
        if poly[:, 0].min() > -1 or poly[:, 0].max() < w + 1:
            bottom = poly[poly[:, 1] >= h - 3]
            M.outline(sheet, np.vstack([line[-1:], bottom, line[:1]]), width=2.0, weight=1.1, curve=False, retrace=0.2)
            clip = sheet.mask(poly)
    elif 'TREAD' in src and 'LIP' not in src and (edges := tread_edges(items)) is not None:
        kind = 'tread'
        M.tread(sheet, *edges)
    elif 'LIP' in src:
        kind = 'lip'
        blades(sheet, items)
    else:
        items = visible(items, w)
        if wrap:
            items = items + [(p + [w, 0], c, f, s, sw) for p, c, f, s, sw in items]
            body, key = np.hstack([body, body[:, :band]]), np.hstack([key, key[:, :band]])
        sheet.body = Image.fromarray((np.repeat(np.repeat(body, sheet.ss, 0), sheet.ss, 1) * 255).astype(np.uint8))
        generic(sheet, items, body, key)
    im = sheet.print()
    if kind == 'ground' and 'clip' in locals():
        a = np.asarray(im).copy()
        a[..., 3] = np.minimum(a[..., 3], (M.grow_mask(clip, 2) * 255).astype(np.uint8))
        im = Image.fromarray(a, 'RGBA')
    if wrap:
        a = np.asarray(im, np.float32)
        t = np.linspace(0, 1, band)[None, :, None]
        a[:, :band] = a[:, w:w + band] * (1 - t) + a[:, :band] * t
        im = Image.fromarray(np.round(a[:, :w]).astype(np.uint8), 'RGBA')
    return im, kind


def press(sheet_path, only=(), report=print, out=None):
    book = json.load(open(sheet_path, encoding='utf-8'))
    root = os.path.dirname(os.path.abspath(sheet_path))
    src = os.path.join(root, book.get('Source', 'props'))
    out = out or os.path.normpath(os.path.join(root, book.get('Output', '../PMGuanabo2x4/Content/images')))
    cache, done = {}, []
    for p in book['Props']:
        name, base = p['Name'], p.get('From', p['Name'])
        if only and name not in only and base not in only:
            continue
        #--- A mark that is a shape with no line, or a prop printed in negro, stays pressed: there is no pen in it.
        if p.get('Key', 'negro') != 'negro' or p.get('Ink') == 'negro':
            report(f'{name:20s} left pressed (Key {p.get("Key", "negro")}, Ink {p.get("Ink")})')
            continue
        flood = set(e.strip().lower() for e in p.get('Flood', 'all').split(','))
        wrap = 'all' not in flood and not ({'left', 'right'} & flood) and 'TREAD' not in base and not GROUND.search(base)
        key = (base, p.get('Ink'), p.get('Flood'))
        if key not in cache:
            cache[key] = draw(os.path.join(src, base + '.svg'), dict(p, Name=base), wrap)
        im, kind = cache[key]
        im = im.copy()
        if p.get('Paper', 'none') != 'none':
            ground = Image.new('RGBA', im.size, INKS[p['Paper']] + (255,))
            ground.alpha_composite(im)
            im = ground
        for d in p.get('Drawings') or []:
            pic = Image.open(os.path.join(src, d['Image'])).convert('RGBA')
            if d.get('FlipX'):
                pic = pic.transpose(Image.FLIP_LEFT_RIGHT)
            im.alpha_composite(pic, (d['X'], d['Y'])) if d['X'] >= 0 and d['Y'] >= 0 else im.paste(pic, (d['X'], d['Y']), pic)
        if p.get('Crop'):
            x, y, cw, ch = p['Crop']
            im = im.crop((x, y, x + cw, y + ch))
        if p.get('Line'):
            im = split(im, p['Line'], p['Keep'])
        im.save(os.path.join(out, name + '.png'))
        done.append(name)
        report(f'{name:20s} {im.width}x{im.height}  {kind}')
        #--- A shape's ink cut by the card (its svg drew past its viewBox) is reported; grounds and treads run to their sides on purpose.
        if kind in ('generic', 'tread') and not p.get('Crop'):
            cut = open_sides(im, kind)
            if cut:
                report(f'  WARNING {name}: ink cut by its card on {",".join(cut)}; move the shape in from that side of its svg')
    return done


def open_sides(im, kind):
    """Sides whose ink the card cuts: a stroke reaching the edge over less than 90% of it. A tread is only checked at its top."""
    a = np.asarray(im)[..., 3]
    sides = (('T', a[0, :]),) if kind == 'tread' else (('L', a[:, 0]), ('T', a[0, :]), ('R', a[:, -1]))
    return [k for k, v in sides if (v > 96).sum() >= 4 and (v > 96).mean() < 0.9]


def split(im, line, keep):
    """As PMNGInk's Split: column by column, the line's own row going below."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    xs = np.arange(w)
    p = np.asarray(line, float)
    cut = np.round(np.interp(xs, p[:, 0], p[:, 1]))
    rows = np.arange(h)[:, None]
    gone = rows >= cut[None, :] if keep == 'above' else rows < cut[None, :]
    a[gone] = 0
    return Image.fromarray(a, 'RGBA')
