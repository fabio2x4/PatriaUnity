"""The chapters' parallax backdrops in pen (Fabio, 2026-11-04): each chapter its own folder under images/0001BG, each layer four
tiles cut from one panorama, so the repeat is four screens long and every seam, the last back into the first, joins.

A chapter's backdrop is composed in backdrop_l1.py, backdrop_l2.py, backdrop_l3.py: per layer, cards back to front (one paper each),
and on each card ridges, sky and features in panorama pixels. This writes every tile's drawing to
art/ballpen/backdrops/<folder>/<Layer>_<k>.json, draws it a margin wider each side, and blends the last BLEND columns of each tile
into the next one's drawing of the same place. The clouds and the grass in front stay shared in Images/Backdrops.

    py tools/ballpen/backdrop.py L3                    # compose and draw every layer of L3
    py tools/ballpen/backdrop.py L3 Layer1             # one layer
    py tools/ballpen/backdrop.py L3 --preview DIR      # also the layers composed with the chapter's haze, to look at
    py tools/ballpen/backdrop.py L1 L2 L3 --register   # and add the tiles to Content.mgcb
"""
import importlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pen import Sheet
import build
import landscape as L
import woods

W, TILES = 1366, 4
P = W * TILES
MARGIN, BLEND = 170, 130
ROOT = build.ROOT
SOURCE = os.path.join(ROOT, 'art', 'ballpen', 'backdrops')
OUT = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images', 'Backdrops')
HAZE = (239, 231, 214)
LEVELS = {'L1': 'backdrop_l1', 'L2': 'backdrop_l2', 'L3': 'backdrop_l3', 'L4': 'backdrop_l4', 'L5': 'backdrop_l5', 'L6': 'backdrop_l6', 'L7': 'backdrop_l7', 'L8': 'backdrop_l8', 'L9': 'backdrop_l9', 'L10': 'backdrop_l10', 'L11': 'backdrop_l11', 'L12': 'backdrop_l12', 'L13': 'backdrop_l13', 'L14': 'backdrop_l14', 'Grass': 'backdrop_grass',
          '0001': 'backdrop_0001', '0002': 'backdrop_0002'}

build.OPS.update({'ridge': L.ridge, 'sky': L.sky, 'canopy': L.canopy, 'firs': woods.firs})


class Wave:
    """A skyline over the whole panorama that comes back to itself at P: a base, a few broad swells in whole cycles, and finer
    harmonics for its grain, each falling off as it gets finer. Shapes (a mesa, a peak) add to it through bumps."""

    def __init__(self, rnd, base, swells=((1, 30), (3, 18)), grain=(6, 40, 10.0), bumps=(), period=P):
        self.base, self.period = base, period
        self.terms = [(c, a, rnd.uniform(0, 2 * np.pi)) for c, a in swells]
        c0, c1, amp = grain
        for c in range(c0, c1 + 1):
            self.terms.append((c, amp * (c0 / c) ** 1.1 * rnd.uniform(0.3, 1.0), rnd.uniform(0, 2 * np.pi)))
        self.bumps = list(bumps)

    def __call__(self, x):
        x = np.asarray(x, float)
        y = np.full(x.shape, float(self.base))
        Q = self.period
        for c, a, ph in self.terms:
            y += a * np.sin(2 * np.pi * c * x / Q + ph)
        m = np.mod(x, Q)
        for bump in self.bumps:
            #--- A shape near either end carries on round the wrap.
            y += bump(m) + bump(m + Q) + bump(m - Q)
        return y

    def at(self, x):
        """The skyline's height at one x."""
        return float(self(np.array([x]))[0])


def plateau(x0, x1, height, wall=60.0, edge=3.0):
    """A mesa's profile: rising height over wall on each side of [x0, x1], its top level."""
    def f(x):
        u = np.minimum(np.clip((x - (x0 - wall)) / wall, 0, 1), np.clip(((x1 + wall) - x) / wall, 0, 1))
        return -height * u ** (1 / edge) * (1 - (1 - u) ** 3)
    return f


def peak(x0, height, width):
    """A single summit standing out of the range."""
    def f(x):
        d = np.abs(x - x0)
        return -height * np.exp(-(d / width) ** 2 * 2.2)
    return f


def crowns(rnd, size, var=0.45, rise=0.42, period=P):
    """Tree crowns along a whole skyline, periodic: widths scaled to fill the period exactly, so the last meets the first."""
    ws = []
    while sum(ws) < period:
        ws.append(size * rnd.uniform(1 - var, 1 + var))
    ws = np.asarray(ws) * period / sum(ws)
    starts = np.concatenate([[0], np.cumsum(ws)[:-1]])
    hs = ws * rise * rnd.uniform(0.6, 1.1, len(ws))

    def f(x):
        i = np.clip(np.searchsorted(starts, x, side='right') - 1, 0, len(ws) - 1)
        u = np.clip((x - starts[i]) / ws[i], 0, 1)
        return -hs[i] * np.sin(np.pi * u) ** 0.55
    return f


class Card:
    """One paper of a layer: what is drawn on it, back to front."""

    def __init__(self, paper, seed, period=P):
        self.paper, self.seed, self.items, self.period = paper, seed, [], period

    def ridge(self, wave, **params):
        self.items.append(('ridge', wave, params))
        return self

    def canopy(self, wave, **params):
        self.items.append(('canopy', wave, params))
        return self

    def grass(self, wave, **params):
        self.items.append(('grass', wave, params))
        return self

    def firs(self, wave, **params):
        self.items.append(('firs', wave, params))
        return self

    def op(self, op):
        self.items.append(('op', op, None))
        return self

    def feature(self, x, reach, ops):
        """Ops drawn about panorama x, reaching reach either side; drawn in every tile they fall in, and again a panorama off."""
        if ops:
            self.items.append(('feature', (x % self.period, reach), ops))
        return self

    def ops_for(self, x0, x1):
        out = []
        for kind, a, b in self.items:
            if kind in ('ridge', 'canopy', 'grass', 'firs'):
                xs = np.arange(x0 - 24, x1 + 25, 4.0)
                line = [[round(x - x0, 1), round(float(y), 1)] for x, y in zip(xs, a(xs))]
                out.append(dict({'Op': kind, 'Line': line}, **pascal(b)))
            elif kind == 'op':
                out.append(a)
            else:
                x, reach = a
                for s in (-self.period, 0, self.period):
                    if x + s + reach > x0 and x + s - reach < x1:
                        out += [L.shift(o, s - x0) for o in b]
        return out


def pascal(params):
    return {''.join(w.capitalize() for w in k.split('_')): v for k, v in params.items()}


class Layer:
    """One parallax layer: its name, the size of a tile, its cards; a layer of other than four tiles wraps at its own width. A bottom
    layer drawn on under the frame names how far (below), its room to rise as the view sinks; the level reads it from the tile's file."""

    def __init__(self, name, h, note, tiles=TILES, below=0, w=W, ext='png'):
        self.name, self.h, self.note, self.cards, self.tiles, self.below = name, h, note, [], tiles, below
        #--- A tile's width and file type, when a folder's tiles are not the chapters' 1366 png (the old photographed folders).
        self.w, self.ext = w, ext
        #--- Soft lights laid over the finished tiles: (x, y, radius, rgb, strength), a lit window far off.
        self.glows = []

    def card(self, paper, seed):
        c = Card(paper, seed, self.w * self.tiles)
        self.cards.append(c)
        return c


def scatter(rnd, n, gap, lo=0.0, hi=None, period=P):
    """n x positions over the panorama, no two nearer than gap (measured round the wrap)."""
    hi = period if hi is None else hi
    xs = []
    for _ in range(n * 40):
        x = rnd.uniform(lo, hi)
        if all(min(abs(x - q), period - abs(x - q)) >= gap for q in xs):
            xs.append(x)
        if len(xs) == n:
            break
    return sorted(xs)


def sky_card(layer, seed, horizon=330, top=0.3, rows=None, wisps=(252, 278)):
    """The papel sky: long strokes darker overhead, and clouds in rows, big and high, smaller and flatter toward the horizon, wisps
    low over it. rows: (count, base y range, width range, height range, flatness)."""
    rnd = np.random.default_rng(seed)
    card = layer.card('papel', seed)
    card.op({'Op': 'sky', 'Horizon': horizon, 'Top': top})
    rows = rows or [(7, (120, 170), (320, 540), (120, 180), 0.0), (11, (180, 215), (190, 340), (70, 100), 0.3),
                    (15, (222, 250), (90, 200), (34, 52), 0.6)]
    for n, ys, ws, hs, flat in rows:
        for x in scatter(rnd, n, ws[0] * 0.9):
            w = rnd.uniform(*ws)
            card.feature(x, w, L.cloud(rnd, x, rnd.uniform(*ys), w, rnd.uniform(*hs), flat, 0.42))
    for x in scatter(rnd, 9, 400):
        w = rnd.uniform(220, 560)
        card.feature(x, w, L.wisp(rnd, x, rnd.uniform(*wisps), w, rnd.uniform(5, 10)))
    return card


def night_card(layer, seed, horizon=330, top=0.55, moon=None, stars=160):
    """The night sky: the sky's strokes on night paper, heavier overhead; stars and the moon cut out of it in papel, a few clouds lit
    by the moon on their own card, wisps low over the horizon. moon: (x, y, r)."""
    rnd = np.random.default_rng(seed)
    layer.card('night', seed).op({'Op': 'sky', 'Horizon': horizon, 'Top': top})
    lights = layer.card('papel', seed + 1)
    for _ in range(stars):
        x, y, s = rnd.uniform(0, P), horizon * rnd.beta(1.1, 2.6), rnd.uniform(0.8, 1.7)
        lights.feature(x, 4, [{'Op': 'fill', 'Points': [L.r1([x - s, y]), L.r1([x, y - s]), L.r1([x + s, y]), L.r1([x, y + s])]}])
    if moon:
        mx, my, mr = moon
        a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
        lights.feature(mx, mr + 4, [{'Op': 'fill', 'Points': [L.r1([mx + mr * np.cos(t), my + mr * np.sin(t)]) for t in a]},
                                    {'Op': 'outline', 'Points': [L.r1([mx + mr * np.cos(t), my + mr * np.sin(t)]) for t in np.linspace(-0.6, 1.9, 12)],
                                     'Width': 0.7, 'Weight': 0.35, 'Retrace': 0}])
        layer.glows.append((mx, my, mr * 5, (150, 158, 182), 0.35))
    clouds = layer.card('moonlit', seed + 2)
    for n, ys, ws, hs, flat in ((4, (130, 175), (300, 480), (90, 130), 0.2), (7, (195, 235), (150, 280), (40, 64), 0.5)):
        for x in scatter(rnd, n, ws[0] * 1.4):
            w = rnd.uniform(*ws)
            clouds.feature(x, w, L.cloud(rnd, x, rnd.uniform(*ys), w, rnd.uniform(*hs), flat, 0.5))
    for x in scatter(rnd, 6, 600):
        w = rnd.uniform(220, 520)
        clouds.feature(x, w, L.wisp(rnd, x, rnd.uniform(255, 285), w, rnd.uniform(4, 8)))
    return clouds


def glow(tiles, glows, w=W):
    """The layer's lights laid over its tiles, each a soft round warmth with no edge, carried round the wrap."""
    out, p = [], w * len(tiles)
    for k, im in enumerate(tiles):
        a = np.asarray(im, np.float32).copy()
        for x, y, r, rgb, s in glows:
            for off in (-p, 0, p):
                gx = x + off - k * w
                if gx + r < 0 or gx - r > w:
                    continue
                x0, x1, y0, y1 = max(0, int(gx - r)), min(w, int(gx + r) + 1), max(0, int(y - r)), min(a.shape[0], int(y + r) + 1)
                yy, xx = np.mgrid[y0:y1, x0:x1]
                d = np.hypot(xx + 0.5 - gx, yy + 0.5 - y) / r
                t = (np.clip(1 - d * d, 0, 1) ** 2 * s * (a[y0:y1, x0:x1, 3] / 255))[..., None]
                a[y0:y1, x0:x1, :3] += (np.asarray(rgb, np.float32) - a[y0:y1, x0:x1, :3]) * t
        out.append(Image.fromarray(np.round(np.clip(a, 0, 255)).astype(np.uint8), 'RGBA'))
    return out


def write_tile(folder, layer, k):
    x0 = k * layer.w - MARGIN
    cards = [{'Paper': c.paper, 'Seed': c.seed * 10 + k, 'Ops': c.ops_for(x0, x0 + layer.w + 2 * MARGIN)} for c in layer.cards]
    #--- A card with nothing in this tile prints clear, so it is left out: the trees of the old folders are a card each.
    doc = {'Note': layer.note, 'Size': [layer.w + 2 * MARGIN, layer.h], 'Tile': k, 'Margin': MARGIN, 'Below': layer.below,
           'Cards': [c for c in cards if c['Ops']]}
    os.makedirs(os.path.join(SOURCE, folder), exist_ok=True)
    path = os.path.join(SOURCE, folder, f'{layer.name}_{k}.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n')
        for key in ('Note', 'Size', 'Tile', 'Margin', 'Below'):
            f.write(f' {json.dumps(key)}: {json.dumps(doc[key], ensure_ascii=False)},\n')
        f.write(' "Cards": [\n')
        cards = []
        for c in doc['Cards']:
            body = ',\n'.join('    ' + json.dumps(op, ensure_ascii=False) for op in c['Ops'])
            cards.append(f'  {{"Paper": {json.dumps(c["Paper"])}, "Seed": {c["Seed"]}, "Ops": [\n{body}\n  ]}}')
        f.write(',\n'.join(cards))
        f.write('\n ]\n}\n')
    return path


def draw_tile(path):
    """One tile's drawing, margins and all: every card drawn on its own paper and laid over the ones before."""
    t = time.time()
    doc = json.load(open(path, encoding='utf-8'))
    w, h = doc['Size']
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for c in doc['Cards']:
        sheet = Sheet(w, h, seed=c['Seed'], ss=doc.get('Supersample', 3), paper=c['Paper'])
        for op in c['Ops']:
            args = {build.snake(k): v for k, v in op.items() if k not in ('Op', 'Note')}
            build.OPS[op['Op']](sheet, **args)
        out.alpha_composite(sheet.print())
    print(f'  {os.path.basename(path):14s} {time.time() - t:.0f}s', flush=True)
    return path, np.asarray(out, np.float32)


def blend(tiles, W=W):
    """Each tile cut out of its margins, its last BLEND columns faded into the next tile's drawing of the same place (premultiplied,
    so clear sky carries no colour), the last tile into the first."""
    out = []
    for k, a in enumerate(tiles):
        nxt = tiles[(k + 1) % len(tiles)]
        mine = a[:, MARGIN:MARGIN + W].copy()
        theirs = nxt[:, MARGIN - BLEND:MARGIN]
        own = mine[:, W - BLEND:]
        t = ((np.arange(BLEND, dtype=np.float32) + 1) / BLEND)[None, :, None]
        t = t * t * (3 - 2 * t)
        alpha = own[..., 3:] * (1 - t) + theirs[..., 3:] * t
        rgb = own[..., :3] * own[..., 3:] * (1 - t) + theirs[..., :3] * theirs[..., 3:] * t
        mine[:, W - BLEND:, :3] = np.where(alpha > 0, rgb / np.maximum(alpha, 1e-3), 0)
        mine[:, W - BLEND:, 3:] = alpha
        out.append(Image.fromarray(np.round(np.clip(mine, 0, 255)).astype(np.uint8), 'RGBA'))
    return out


def preview(folder, layers, fades, path, scale=0.35):
    """The layers laid over each other as the game lays them, each washed by its Fade in the haze, the four tiles side by side."""
    strip = None
    Q = max(l.w * l.tiles for l in layers)
    for layer in layers:
        row = Image.new('RGBA', (Q, 768), (0, 0, 0, 0))
        files = [os.path.join(OUT, folder, f'{layer.name}_{k}.{layer.ext}') for k in range(layer.tiles)]
        files = [f for f in files if os.path.exists(f)]
        #--- Tiles laid one after another, round again, until the strip is full.
        for k in range(-(-Q // layer.w) if files else 0):
            im = Image.open(files[k % len(files)]).convert('RGBA')
            #--- A strip shorter than the view is a bottom layer, laid at the foot of the frame as the game lays it.
            row.alpha_composite(im.crop((0, 0, layer.w, min(768, im.height))), (k * layer.w, max(0, 768 - im.height)))
        if strip is None:
            strip = Image.new('RGBA', (Q, 768), HAZE + (255,))
        strip.alpha_composite(row)
        f = fades.get(layer.name, 0.0)
        strip = Image.blend(strip, Image.new('RGBA', strip.size, HAZE + (255,)), f)
    strip.convert('RGB').resize((int(Q * scale), int(768 * scale)), Image.LANCZOS).save(path)


def register(names):
    text = open(build.MGCB, encoding='utf-8').read()
    added = []
    for n in names:
        if f'#begin Images/{n}' in text:
            continue
        text = text.rstrip('\n') + '\n\n' + '\n'.join([
            f'#begin Images/{n}', '/importer:TextureImporter', '/processor:TextureProcessor',
            '/processorParam:ColorKeyColor=255,0,255,255', '/processorParam:ColorKeyEnabled=True',
            '/processorParam:GenerateMipmaps=False', '/processorParam:PremultiplyAlpha=True',
            '/processorParam:ResizeToPowerOfTwo=False', '/processorParam:MakeSquare=False', '/processorParam:TextureFormat=Color',
            '/processorParam:Version=3.8.5.1', f'/build:Images/{n}']) + '\n'
        added.append(n)
    if added:
        open(build.MGCB, 'w', encoding='utf-8', newline='\n').write(text)
    print('registered', len(added), 'tiles' if added else '(nothing new)')


def main():
    args = sys.argv[1:]
    prev = args[args.index('--preview') + 1] if '--preview' in args else None
    jobs = int(args[args.index('--jobs') + 1]) if '--jobs' in args else 4
    words = [a for i, a in enumerate(args) if not a.startswith('--') and args[i - 1] not in ('--preview', '--jobs')]
    levels = [a for a in words if a in LEVELS] or list(LEVELS)
    only = {a for a in words if a not in LEVELS}
    names = []
    for lv in levels:
        mod = importlib.import_module(LEVELS[lv])
        folder = mod.FOLDER
        layers = mod.layers()
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        for layer in layers:
            names += ['/'.join(filter(None, ('Backdrops', folder, f'{layer.name}_{k}.{layer.ext}'))) for k in range(layer.tiles)]
            if only and layer.name not in only:
                continue
            t = time.time()
            print(f'{lv} {folder}/{layer.name}', flush=True)
            paths = [write_tile(folder, layer, k) for k in range(layer.tiles)]
            with ProcessPoolExecutor(min(jobs, layer.tiles)) as pool:
                drawn = dict(pool.map(draw_tile, paths))
            for k, im in enumerate(glow(blend([drawn[p] for p in paths], layer.w), layer.glows, layer.w)):
                if layer.ext == 'jpg':
                    im.convert('RGB').save(os.path.join(OUT, folder, f'{layer.name}_{k}.jpg'), quality=92)
                else:
                    im.save(os.path.join(OUT, folder, f'{layer.name}_{k}.png'))
            print(f'  {layer.name} done in {time.time() - t:.0f}s', flush=True)
        if prev:
            os.makedirs(prev, exist_ok=True)
            preview(folder, layers, mod.FADES, os.path.join(prev, f'{lv}_{folder}.png'))
    if '--register' in args:
        register(names)


if __name__ == '__main__':
    main()
