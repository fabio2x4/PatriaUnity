"""Brings one of his drawings to life for the game's Machine creature (Fabio, 2026-11-21: "save all of this for future animations coming
from one of my drawings"). Nothing is drawn: every frame is his own pen and paper, moved.

Two ways a part of a drawing moves:
- **A patch** is a rectangle of the drawing baked as frames. In each frame the whole drawing is bent by smooth warps (a turn about a
  pivot, a slide, a squeeze along an axis, a sway that grows toward the tips), each weighted by a soft mask, so nothing tears and the
  patch's edges, where no warp reaches, meet the still drawing exactly. The base is the drawing with every patch's rectangle cleared.
  A `Loop` patch runs through its frames on a clock; a `Drive` patch is set by the machine (a jaw opened from 0 to 1).
- **A cut part** is lifted out of the drawing whole (a creature, its legs, a ball) and moved by the game as a rig.

Work at his full size in his pixels (FR); everything is written at the game's size, `scale` of his. Rectangles are on a grid of `snap` FR
whose game size is a whole number, so cropping the shrunk drawing never resamples an edge twice.

    import animate
    d = animate.Drawing(path, scale=0.38, snap=50)
    d.patch('Jaw', (850, 1000, 1450, 1700), frames=10, warp=lambda u: [d.turn(...)], drive='Jaw')
    d.write(prefix, extra)   # <prefix>Base.png, <prefix><Patch>.png, <prefix>.machine.json in Content/Images
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures


def register(names, mipmaps=True):
    """Adds any picture the content build lacks to Content.mgcb, mipmapped as his drawings are (the view zooms out over some)."""
    m = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Content.mgcb')
    s = open(m, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for name in names:
        if '/build:' + pictures.rel(name) in s:
            continue
        s = s.rstrip(nl) + nl + nl.join(['', '#begin ' + pictures.rel(name), '/importer:TextureImporter', '/processor:TextureProcessor',
              '/processorParam:ColorKeyColor=255,0,255,255', '/processorParam:ColorKeyEnabled=True', '/processorParam:GenerateMipmaps=%s' % mipmaps,
              '/processorParam:PremultiplyAlpha=True', '/processorParam:ResizeToPowerOfTwo=False', '/processorParam:MakeSquare=False',
              '/processorParam:TextureFormat=Color', '/processorParam:Version=3.8.5.1', '/build:' + pictures.rel(name)]) + nl
        print('registered', name)
    open(m, 'w', encoding='utf-8', newline='').write(s)


def soft(size, polys, feather, circles=()):
    """A weight 0..1 over the drawing: the polygons (and circles (x, y, r)) filled, their edge blurred over `feather` FR."""
    m = Image.new('L', size, 0)
    dr = ImageDraw.Draw(m)
    for p in polys:
        dr.polygon([tuple(v) for v in p], fill=255)
    for x, y, r in circles:
        dr.ellipse([x - r, y - r, x + r, y + r], fill=255)
    if feather > 0:
        m = m.filter(ImageFilter.GaussianBlur(feather / 2.0))
    return np.asarray(m, dtype=np.float32) / 255.0


def here(v, x, y):
    """A weight or angle given over the whole canvas, read at the points being moved; a plain number as it is."""
    if np.isscalar(v):
        return v
    h, w = v.shape
    return v[np.clip(np.rint(y).astype(np.int32), 0, h - 1), np.clip(np.rint(x).astype(np.int32), 0, w - 1)]


def sample(img, sx, sy):
    """Bilinear sample of a premultiplied float image at the source points; outside is clear."""
    h, w = img.shape[:2]
    x0 = np.floor(sx).astype(np.int32)
    y0 = np.floor(sy).astype(np.int32)
    fx = (sx - x0)[..., None]
    fy = (sy - y0)[..., None]
    out = np.zeros(sx.shape + (img.shape[2],), np.float32)
    for dy, wy in ((0, 1 - fy), (1, fy)):
        for dx, wx in ((0, 1 - fx), (1, fx)):
            xi, yi = x0 + dx, y0 + dy
            ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
            v = img[np.clip(yi, 0, h - 1), np.clip(xi, 0, w - 1)]
            out += np.where(ok[..., None], v, 0) * wx * wy
    return out


class Drawing:
    def __init__(self, path, scale, snap=50, pad=(0, 0, 0, 0), gutter=0, density=1, inset=True, covered=False):
        """His cut-out at `path`; `pad` (left, top, right, bottom) FR of clear paper added round it so moved parts have room; `gutter`
        snaps of the drawing round each patch cell in its sheet, so a zoomed-out view never reads the next frame at a cell's edge;
        `density` texture pixels per game pixel for the base and the patches (the game draws them at 1/density), parts as before;
        `covered`: the base keeps the drawing under a patch wherever every frame of it is solid, so no seam shows where its edges move."""
        src = Image.open(path).convert('RGBA')
        l, t, r, b = pad
        w = src.size[0] + l + r
        h = src.size[1] + t + b
        #--- The canvas a whole number of snaps, so the game's size of it is whole.
        w, h = -(-w // snap) * snap, -(-h // snap) * snap
        canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        canvas.paste(src, (l, t))
        self.offset = (l, t)
        self.scale, self.snap = scale, snap
        self.gutter = gutter * snap
        self.density = density
        self.covered = covered
        #--- With a gutter the base keeps 3 game px of the still drawing inside each patch's edge, so no paper shows at the seam when zoomed.
        self.inset = round(3 / scale) if gutter and inset else 0
        a = np.asarray(canvas, dtype=np.float32) / 255.0
        a[..., :3] *= a[..., 3:4]
        self.img = a
        self.size = (w, h)
        self.patches = []
        self.parts = {}
        self.cleared = []
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.xx, self.yy = xx, yy

    #--- Points in his drawing's own pixels (before the pad) are moved into the canvas by at().
    def at(self, p):
        return (p[0] + self.offset[0], p[1] + self.offset[1])

    def game(self, p):
        """A canvas point as game pixels from the base's top left."""
        return [round(p[0] * self.scale, 1), round(p[1] * self.scale, 1)]

    def clear(self, polys, feather=0):
        """Takes what is inside the polygons out of the drawing for good: a part lifted out, paper round it that the cut kept."""
        m = soft(self.size, [[self.at(v) for v in p] for p in polys], feather)
        self.img *= (1.0 - m)[..., None]

    #--- Warps. Each returns a function from destination points to the source points they show; a list of them is applied in turn.

    def turn(self, pivot, angle, weight):
        cx, cy = self.at(pivot)

        def f(x, y):
            a = -here(angle, x, y) * here(weight, x, y)
            c, s = np.cos(a), np.sin(a)
            dx, dy = x - cx, y - cy
            return cx + dx * c - dy * s, cy + dx * s + dy * c
        return f

    def slide(self, dx, dy, weight):
        def f(x, y):
            k = here(weight, x, y)
            return x - dx * k, y - dy * k
        return f

    def squeeze(self, anchor, axis, length, amount, weight):
        """Shortens the stretch from anchor `length` FR along axis by `amount` FR (negative stretches); past it, all moves by amount."""
        ax, ay = self.at(anchor)
        ux, uy = axis[0] / math.hypot(*axis), axis[1] / math.hypot(*axis)

        def f(x, y):
            t = (x - ax) * ux + (y - ay) * uy
            k = length / max(1e-3, length - amount)
            src_t = np.where(t < length - amount, t * k, t + amount)
            src_t = np.where(t < 0, t, src_t)
            d = (src_t - t) * here(weight, x, y)
            return x + d * ux, y + d * uy
        return f

    def swell(self, centre, amount, weight):
        """Grows (or shrinks) about a centre by a factor 1 + amount."""
        cx, cy = self.at(centre)

        def f(x, y):
            k = 1.0 / (1.0 + amount * here(weight, x, y))
            return cx + (x - cx) * k, cy + (y - cy) * k
        return f

    def mask(self, polys, feather, circles=()):
        return soft(self.size, [[self.at(v) for v in p] for p in polys], feather, [(*self.at((x, y)), r) for x, y, r in circles])

    def radial(self, pivot, near, far, power=1.0):
        """A weight 0 within `near` FR of the pivot, 1 at `far`, for a sway that leaves the root still and moves the tips."""
        cx, cy = self.at(pivot)
        d = np.hypot(self.xx - cx, self.yy - cy)
        return np.clip((d - near) / (far - near), 0, 1) ** power

    def warped(self, warps, box):
        """The drawing bent by the warps, inside the canvas box (x0, y0, x1, y1) only."""
        x0, y0, x1, y1 = box
        x, y = self.xx[y0:y1, x0:x1], self.yy[y0:y1, x0:x1]
        for w in warps:
            x, y = w(x, y)
        return sample(self.img, x, y)

    def patch(self, name, box, frames, warp, drive='Loop', period=2.0, busy=1.0, shade=None):
        """A rectangle of his drawing (his pixels, on the snap grid) baked as `frames` frames; warp(u) gives the warps at u in 0..1
        (a loop's phase, or a drive's setting with frame 0 at rest and the last at full). shade(u), if given, is (weight 0..1 over the
        canvas box, rgb 0..1) pulling the bent drawing toward that colour: the dark inside an opened mouth."""
        box = tuple(int(v) for v in (*self.at(box[:2]), *self.at(box[2:])))
        assert all(v % self.snap == 0 for v in box), (name, box)
        self.patches.append(dict(name=name, box=box, frames=frames, warp=warp, drive=drive, period=period, busy=busy, shade=shade))

    def part(self, name, alpha, box, origin, points=None, colour=None, scale=None):
        """A piece lifted out whole: `alpha` 0..1 over the canvas says what of the drawing it takes (pen colour forced to `colour` where
        given, for strokes cut off paper), box its extent in his pixels, origin and points in his pixels too."""
        x0, y0 = self.at(box[:2])
        x1, y1 = self.at(box[2:])
        rgba = self.img[y0:y1, x0:x1].copy()
        a = rgba[..., 3] * alpha[y0:y1, x0:x1]
        if colour is not None:
            c = np.array(colour, np.float32) / 255.0
            keep = alpha[y0:y1, x0:x1] >= 0.999
            rgb = np.where(keep[..., None], rgba[..., :3] / np.maximum(rgba[..., 3:4], 1e-4), c)
        else:
            rgb = rgba[..., :3] / np.maximum(rgba[..., 3:4], 1e-4)
        out = np.dstack([rgb * a[..., None], a])
        self.parts[name] = dict(img=out, box=(x0, y0, x1, y1), origin=self.at(origin), points={k: self.at(v) for k, v in (points or {}).items()},
                                scale=scale or self.scale)

    #--- Writing.

    def shrink(self, premul, scale=None):
        """A premultiplied float image at the game's size, as an RGBA picture."""
        s = scale or self.scale
        h, w = premul.shape[:2]
        img = Image.fromarray(np.clip(premul * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBa')
        img = img.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
        return img.convert('RGBA')

    def write(self, prefix, extra=None, preview=None):
        """Writes <prefix>Base.png, a sheet per patch, a picture per part, and <prefix>.machine.json, all in game pixels."""
        s = self.scale
        base = self.img.copy()
        doc = {'Note': 'Written by tools/drawings/animate.py; game pixels from the base\'s top left.', 'Base': prefix + 'Base',
               'Size': [round(self.size[0] * s), round(self.size[1] * s)], 'Patches': [], 'Parts': {}}
        D = self.density
        if D > 1:
            doc['Density'] = D
        sheets = {}
        H, W = self.img.shape[:2]
        for p in self.patches:
            x0, y0, x1, y1 = p['box']
            i = self.inset
            if not self.covered:
                base[y0 + i:y1 - i, x0 + i:x1 - i] = 0
            solid = np.ones((y1 - y0, x1 - x0), np.float32)
            cw, ch = round((x1 - x0) * s), round((y1 - y0) * s)
            #--- The gutter: the drawing round the cell, bent as the cell is, so its edge samples what is really next to it.
            G = self.gutter
            g = round(G * s)
            gx0, gy0, gx1, gy1 = max(0, x0 - G), max(0, y0 - G), min(W, x1 + G), min(H, y1 + G)
            n = p['frames']
            cols = max(1, min(n, 4096 // ((cw + 2 * g) * D)))
            rows = -(-n // cols)
            sheet = Image.new('RGBA', (cols * (cw + 2 * g) * D, rows * (ch + 2 * g) * D), (0, 0, 0, 0))
            cells = []
            for k in range(n):
                u = k / n if p['drive'] == 'Loop' else k / max(1, n - 1)
                full = np.zeros_like(self.img)
                full[gy0:gy1, gx0:gx1] = self.warped(p['warp'](u), (gx0, gy0, gx1, gy1))
                solid = np.minimum(solid, full[y0:y1, x0:x1, 3])
                if p['shade']:
                    m, c = p['shade'](u)
                    part = full[y0:y1, x0:x1]
                    part[..., :3] = part[..., :3] * (1 - m[..., None]) + np.array(c, np.float32) * part[..., 3:4] * m[..., None]
                #--- Shrunk whole and then cut, so its edges come out as the base's do.
                small = self.shrink(full, s * D)
                cx, cy = round(x0 * s) * D, round(y0 * s) * D
                cell = small.crop((cx, cy, cx + cw * D, cy + ch * D))
                sheet.paste(small.crop((cx - g * D, cy - g * D, cx + (cw + g) * D, cy + (ch + g) * D)), ((k % cols) * (cw + 2 * g) * D, (k // cols) * (ch + 2 * g) * D))
                cells.append(cell)
            sheets[p['name']] = cells
            if self.covered:
                #--- Kept only well inside what every frame covers, so the base's own soft edge is always under the patch.
                k = 2 * round(1.5 / s) + 1
                keep = Image.fromarray(((solid >= 0.995) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(k))
                base[y0:y1, x0:x1] *= (np.asarray(keep, np.float32) / 255.0)[..., None]
            sheet.save(pictures.place(prefix + p['name'] + '.png'))
            doc['Patches'].append(dict({'Name': p['name'], 'Texture': prefix + p['name'], 'At': [round(x0 * s), round(y0 * s)], 'Cell': [cw, ch],
                                   'Columns': cols, 'Frames': n, 'Drive': p['drive'], 'Period': p['period'], 'Busy': p['busy']}, **({'Gutter': g} if g else {})))
            print(prefix + p['name'], n, 'frames', cw, 'x', ch)
        b = self.shrink(base, s * D)
        b.save(pictures.place(prefix + 'Base.png'))
        print(prefix + 'Base', b.size)
        for name, part in self.parts.items():
            #--- A part may be printed at its own size (a creature smaller than the machine it walks into); its points are in its own pixels.
            ps = part['scale']
            pic = self.shrink(part['img'], ps)
            pic.save(pictures.place(prefix + name + '.png'))
            x0, y0 = part['box'][:2]
            local = lambda q: [round((q[0] - x0) * ps, 1), round((q[1] - y0) * ps, 1)]
            doc['Parts'][name] = dict({'Texture': prefix + name, 'Origin': local(part['origin'])}, **{k: local(v) for k, v in part['points'].items()})
            print(prefix + name, pic.size)
        doc.update(extra or {})
        with open(pictures.rig(prefix + '.machine.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(doc, f, indent=1)
            f.write('\n')
        register([prefix + 'Base'] + [prefix + p['name'] for p in self.patches] + [prefix + n for n in self.parts] + list(extra.get('Pictures', []) if extra else []))
        if preview:
            self.preview(b, sheets, preview)
        return doc

    def preview(self, base, sheets, path, seconds=4.8, fps=15):
        """A GIF of the patches running over the base on paper: loops at their idle period, drives swung open and shut."""
        frames = []
        for i in range(int(seconds * fps)):
            t = i / fps
            f = Image.new('RGBA', base.size, (239, 231, 214, 255))
            f.alpha_composite(base)
            for p in self.patches:
                cells = sheets[p['name']]
                n = len(cells)
                u = (t / p['period']) % 1.0 if p['drive'] == 'Loop' else 0.5 - 0.5 * math.cos(2 * math.pi * t / seconds)
                k = int(u * n) % n if p['drive'] == 'Loop' else min(n - 1, int(round(u * (n - 1))))
                f.alpha_composite(cells[k], (round(p['box'][0] * self.scale) * self.density, round(p['box'][1] * self.scale) * self.density))
            frames.append(f.convert('RGB'))
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)
        print('preview', path)


def grid(src, box, step, out, zoom=1.0, dark=False):
    """A crop of his drawing on white with his pixel coordinates ruled every `step`, to name parts by; `dark` shows the pen's darkness
    (the red channel against the card) instead, which separates strokes from coloured card."""
    im = Image.open(src).convert('RGBA')
    x0, y0, x1, y1 = box
    if dark:
        a = np.asarray(im, dtype=np.float32)
        d = np.clip((235 - a[..., 0]) / 175, 0, 1) * (a[..., 3] / 255)
        c = Image.fromarray((255 - d[y0:y1, x0:x1] * 255).astype(np.uint8)).convert('RGB')
    else:
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        c = bg.crop(box).convert('RGB')
    c = c.resize((int((x1 - x0) * zoom), int((y1 - y0) * zoom)), Image.NEAREST if dark else Image.LANCZOS)
    dr = ImageDraw.Draw(c)
    for x in range((x0 // step + 1) * step, x1, step):
        X = (x - x0) * zoom
        dr.line([(X, 0), (X, c.size[1])], fill=(0, 160, 255))
        dr.text((X + 2, 2), str(x), fill=(0, 0, 255))
    for y in range((y0 // step + 1) * step, y1, step):
        Y = (y - y0) * zoom
        dr.line([(0, Y), (c.size[0], Y)], fill=(0, 160, 255))
        dr.text((2, Y + 2), str(y), fill=(0, 0, 255))
    c.save(out)


if __name__ == '__main__':
    import sys
    #--- py tools/drawings/animate.py grid <drawing> x0 y0 x1 y1 step out.png [zoom] [dark]
    if len(sys.argv) >= 9 and sys.argv[1] == 'grid':
        grid(sys.argv[2], tuple(int(v) for v in sys.argv[3:7]), int(sys.argv[7]), sys.argv[8], float(sys.argv[9]) if len(sys.argv) > 9 else 1.0,
             len(sys.argv) > 10 and sys.argv[10] == 'dark')
    else:
        print(__doc__)
