"""Redraws every drawing in art/ballpen.json into Content/images, in Fabio's ballpoint.

Each drawing is art/ballpen/<Name>.json: Size, Seed, Light, Paper (PaperTo/PaperAcross turn it into another across x, PaperRise with height between two lines), Weight ("heavy" leans
on the pen), Manner ("biomech": ballpen 2, biomech.py, the pen harder and nuts, conduits, brackets), Print (the size it is printed at, for a level that scales it) and a list of Ops (see the ballpen skill).
An entry with From, Line and Keep is cut from another drawing along a line, as a tread is split in props.json; TileY n fades its last n
rows into its first and cuts them off, so it repeats up and down (a palm trunk); Stack [names] lays drawings of the same size over it;
TopFrom [name, n] fades the first n rows of that built column into its top, for a foot under a repeating trunk.
No drawing is written with ink cut by its card's left, top or right edge (whole()): the card grows (Pad, its placements in the level
files moved to match) or the ink is drawn in from the side (Inset, when the game takes a box from the card), and the entry keeps it.
Bleed "LTR" names sides a drawing runs off on purpose. The bottom is checked only where a level shows it cut (tools/shots/cuts.py): things
stand on it, their feet in the ground.
Joins "x" (or "y", "xy") on a drawing says it goes on in another picture across those sides (a tile, its repeat): a shape cut by such a
side is never shaded toward it, so the light at both sides of a join is the same. seams.py measures the joins a level makes.
Run: py tools/ballpen/build.py [Name ...] [--preview DIR] [--register]
     --preview writes each one over a sky ground into DIR as well, for looking at before it goes in a level.
     --register adds any drawing missing from Content.mgcb.
     Each drawing built is judged: PLAIN (a prop left as flat paper) and BELT (a tread whose edges run as even bands along his line).
     py tools/ballpen/build.py --plain | --belts lists every drawing that is so now.
     py tools/ballpen/build.py --props [Name ...]
     redraws the silkscreen sheets (art/props.json, backdrops.json, title.json) in pen, under their own names.
     The sheets are only read; dotnet run --project PMNGInk -- props <sheet> presses them back.
"""
import json
import os
import re
import sys
import time
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pen import Sheet, smooth
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
import shifts
import motifs as M
import architecture as A
import svgpen
import relief
import biomech
import passage

SILKSCREEN = ('props.json', 'backdrops.json', 'title.json')
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
SHEET = os.path.join(ROOT, 'art', 'ballpen.json')
MGCB = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Content.mgcb')
SKY = (126, 160, 168, 255)


def area(sheet, points):
    return sheet.mask(smooth(points, closed=True))


OPS = {
    'ground': M.ground,
    'tread': M.tread,
    'grass': M.grass,
    'form': M.form,
    'outline': M.outline,
    'hatch': M.hatch,
    'tube': M.tube,
    'track': M.track,
    'ball': M.ball,
    'port': M.port,
    'rivets': M.rivets,
    'pebble': M.pebble,
    'root': M.root,
    'shadow': M.shadow,
    'ribs': lambda sheet, **kw: (M.ribs(sheet, **kw), None)[1],
    'plates': lambda sheet, **kw: (M.plates(sheet, **kw), None)[1],
    'wall': A.wall,
    'opening': A.opening,
    'tiles': A.tiles,
    'courses': A.courses,
    'thatch': A.thatch,
    'fill': lambda sheet, points, clear=False, cut=False: sheet.fill(smooth(points, closed=True), clear, cut=cut),
    'scribble': lambda sheet, region, density=1.0: M.scribble(sheet, area(sheet, region), density=density),
    'dot': lambda sheet, at, r: sheet.dot(at[0], at[1], r),
    **relief.OPS,
    **biomech.OPS,
    **passage.OPS,
}


#--- "Weight": "heavy" on a drawing: the pen leant on, as for Limbo's log. Tone starts dark and runs to solid, more passes laid
#--- closer, contours thicker; the paper only shows in thin lit stripes. Any op that names one of these keeps its own.
HEAVY = {
    'form': {'lo': 0.42, 'hi': 1.0, 'passes': 5, 'spacing': 2.2, 'width': 2.6, 'rim': 0.12},
    'hatch': {'lo': 0.42, 'hi': 1.0, 'passes': 5, 'spacing': 2.2, 'width': 1.0, 'weight': 1.0},
    'outline': {'width': 2.6, 'weight': 1.0},
    'tube': {'weight': 1.0, 'contour': 2.4, 'hi': 1.0},
    'shadow': {'hi': 1.0, 'spacing': 1.4},
}


def snake(k):
    return re.sub(r'(?<!^)(?=[A-Z][a-z])', '_', k).lower()


#--- The keys of an op that hold points on the card; everything else is a size, a weight or a fraction (terrain.py's shifted()).
POINTS = ('Points', 'Spine', 'Region', 'Path', 'Along', 'Edge', 'Line')
POINT = ('At', 'Start', 'End', 'Corner')


def padded(doc, pad):
    """The card with [left, top, right, bottom] more paper round it and every op moved in by left, top: for a drawing whose strokes ran off
    its card and were cut flat in the game (a post's outer line, a fish's tail). The level puts it left, top further out to keep it in place."""
    l, t, r, b = pad
    w, h = doc['Size']
    out = dict(doc, Size=[w + l + r, h + t + b])
    if 'Print' in doc:
        pw, ph = doc['Print']
        sx, sy = (w + l + r) * pw / w, (h + t + b) * ph / h
        if sx != int(sx) or sy != int(sy):
            raise SystemExit(f'Pad {pad} does not print to whole pixels at {pw}x{ph}')
        out['Print'] = [int(sx), int(sy)]
    ops = []
    for op in doc['Ops']:
        moved = {}
        for k, v in op.items():
            if k in POINTS:
                moved[k] = [[x + l, y + t] for x, y in v]
            elif k in POINT:
                moved[k] = [v[0] + l, v[1] + t]
            else:
                moved[k] = v
        ops.append(moved)
    out['Ops'] = ops
    if 'PaperRise' in doc:
        out['PaperRise'] = dict(doc['PaperRise'], **{k: [[x + l, y + t] for x, y in doc['PaperRise'][k]] for k in ('Top', 'Bottom')})
    return out


def inset(doc, margins):
    """The ops drawn [left, top, right, bottom] in from the card's sides, the card kept: for a drawing whose strokes ran off a card the
    game takes a box from (a hedge that hurts, a crate), so the card cannot grow. Points are squeezed toward the far sides."""
    l, t, r, b = margins
    w, h = doc['Size']
    sx, sy = (w - l - r) / w, (h - t - b) / h
    ops = []
    for op in doc['Ops']:
        moved = {}
        for k, v in op.items():
            if k in POINTS:
                moved[k] = [[round(l + x * sx, 2), round(t + y * sy, 2)] for x, y in v]
            elif k in POINT:
                moved[k] = [round(l + v[0] * sx, 2), round(t + v[1] * sy, 2)]
            else:
                moved[k] = v
        ops.append(moved)
    return dict(doc, Ops=ops)


def draw(name, source_dir, pad=None, margins=None):
    doc = json.load(open(os.path.join(source_dir, name + '.json'), encoding='utf-8'))
    if margins and any(margins):
        doc = inset(doc, margins)
    if pad:
        doc = padded(doc, pad)
    w, h = doc['Size']
    sheet = Sheet(w, h, seed=doc.get('Seed', 1895), ss=doc.get('Supersample', 3), light=doc.get('Light', (-0.6, -0.8)), paper=doc.get('Paper', 'papel'),
                  paper_to=doc.get('PaperTo'), paper_across=doc.get('PaperAcross'), out=doc.get('Print'),
                  paper_stops=doc.get('PaperStops'), sheer=doc.get('Sheer', 1.0), joins=doc.get('Joins', ''), paper_rise=doc.get('PaperRise'),
                  paper_field=doc.get('PaperField'))
    heavy = doc.get('Weight') == 'heavy'
    manner = biomech.MANNER if doc.get('Manner') == 'biomech' else {}
    for op in doc['Ops']:
        args = {snake(k): v for k, v in op.items() if k not in ('Op', 'Note') and k[0] != '_'}
        if heavy:
            args = dict(HEAVY.get(op['Op'], {}), **args)
        elif manner:
            args = dict(manner.get(op['Op'], {}), **args)
        if op['Op'] not in OPS:
            raise SystemExit(f'{name}: no op called {op["Op"]}')
        OPS[op['Op']](sheet, **args)
    return sheet.print()


#--- Ink this strong on a card's edge is a stroke the edge cut off. The bottom only where a chapter shows it cut: things stand on it.
EDGE_INK = 96
#--- A side inked over this share of its length is meant to run on (a ground, a strip that joins the next one).
EDGE_FULL = 0.9
PAD_STEP, PAD_MOST = 12, 120
#--- Ink drawn in further than this from a solid's card would part it from its box: past it the cut is reported, not chased.
INSET_MOST = 40
LEVELS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels')
#--- Ops that lay ground on purpose to the card's edges: a drawing with one, or of grass alone (a lip), is a piece of a run, never padded.
RUNS = {'ground', 'tread', 'track', 'bank', 'hang'}


def open_edges(im, bleed='', bottom=False):
    """The sides ('L', 'T', 'R', and 'B' when asked) whose ink is cut by the card's edge, less those the entry's Bleed says run off on purpose."""
    a = np.asarray(im)[..., 3]
    out = []
    for side, v in (('L', a[:, 0]), ('T', a[0, :]), ('R', a[:, -1])) + ((('B', a[-1, :]),) if bottom else ()):
        on = v > EDGE_INK
        if side not in bleed and on.sum() >= 2 and on.mean() < EDGE_FULL:
            out.append(side)
    return out


seen = None


def seen_cut(name):
    """The sides of a drawing some chapter shows cut, with nothing over the cut (tools/shots/cuts.py), read once a run."""
    global seen
    if seen is None:
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'shots'))
        import cuts
        seen = {}
        for level in [f'L{k}' for k in range(1, 15)]:
            for _, _, tex, _, side, _, _ in cuts.check(level, 100):
                seen.setdefault(tex, set()).add(side)
    return seen.get(name, set())


#--- Fabio, 2026-12-09, on L12's stump and felled trunk: no picture is ever drawn that simple; every one needs shadows and details as
#--- made with a ballpen. A prop is plain when more than this share of its body is paper left flat, with no stroke over it.
PLAIN_FLAT = 0.2


def bare(e, im):
    """The share of a prop's body (its inside, clear of the contour) that is lit paper with no stroke on it, when over PLAIN_FLAT;
    None for a run of ground (RUNS, relief), a cut half, or an entry that says why it is plain on purpose ("Plain")."""
    if 'From' in e or e.get('Plain') or set(e.get('_ops', ())) & (RUNS | set(relief.OPS)):
        return None
    body = np.asarray(im.getchannel('A').filter(ImageFilter.MinFilter(9))) > 200
    if body.sum() < 400:
        return None
    grey = im.convert('L')
    v = np.asarray(grey).astype(np.float32)
    mean = np.asarray(grey.filter(ImageFilter.BoxBlur(3))).astype(np.float32)
    sq = np.asarray(Image.fromarray(np.clip(v * v / 255, 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(3))).astype(np.float32) * 255
    flat = (np.sqrt(np.maximum(0, sq - mean * mean)) < 6) & (v > 70)
    share = float(flat[body].mean())
    return share if share > PLAIN_FLAT else None


#--- Fabio, 2026-12-14, on L3's dunes ("like a belt with some waves"): a terrain's top face never has borders that run as even bands
#--- along his line. A tread is a belt when its depth (near edge less far edge) barely wanders off its own slow course: under this many
#--- pixels, at periods under BELT_SPAN. Give the edges play (relief.edges: crests behind, lobes in front) or say why ("Ruled").
BELT_ROUGH, BELT_SPAN, BELT_MIN = 2.5, 240, 500


def belted(e, source):
    """The roughness in px of a tread's depth when it runs as an even band (a belt), else None; judged once per drawing (on its far half
    when cut), never for a "Ruled" entry."""
    f = os.path.join(source, e.get('From', e['Name']) + '.json')
    if e.get('Keep') == 'below' or e.get('Ruled') or not os.path.exists(f):
        return None
    worst = None
    for o in json.load(open(f, encoding='utf-8'))['Ops']:
        if o.get('Op') != 'tread' or 'Far' not in o or 'Near' not in o:
            continue
        far, near = np.asarray(o['Far'], float), np.asarray(o['Near'], float)
        x0, x1 = max(far[0, 0], near[0, 0]), min(far[-1, 0], near[-1, 0])
        if x1 - x0 < BELT_MIN:
            continue
        xs = np.arange(x0, x1, 4.0)
        depth = np.interp(xs, near[:, 0], near[:, 1]) - np.interp(xs, far[:, 0], far[:, 1])
        k = int(BELT_SPAN / 4) | 1
        slow = np.convolve(np.pad(depth, k // 2, mode='edge'), np.ones(k) / k, mode='valid')
        rough = float(np.sqrt(np.mean((depth - slow)[k:-k] ** 2))) if len(xs) > 3 * k else None
        if rough is not None and rough < BELT_ROUGH:
            worst = rough if worst is None else min(worst, rough)
    return worst


def ops_of(name, source):
    f = os.path.join(source, name + '.json')
    return [o['Op'] for o in json.load(open(f, encoding='utf-8'))['Ops']] if os.path.exists(f) else []


def uses(name):
    """Every placement of a texture in the level files: (path, object)."""
    found = []
    for f in sorted(os.listdir(LEVELS)):
        if f.endswith('.json'):
            doc = json.load(open(os.path.join(LEVELS, f), encoding='utf-8-sig'))
            found += [(f, o) for o in doc.get('WorldObjects', []) if o.get('TextureName') == name]
    return found


def plain(placements):
    """True when every placement is a picture only, so a bigger card moves nothing but the picture: no collision box, no hurt, no frames."""
    return all(o.get('kind', 'still') == 'still' and o.get('Intent', 'Still') == 'Still' and not o.get('Hurts') and
               (o.get('Passable') or o.get('Depth') is not None) for _, o in placements)


def shift_levels(name, dl, dt):
    """Every placement of name moved left dl and up dt (times its Scale), so a card grown on those sides leaves the drawing where it was.
    The level files are edited as text, number for number, so nothing else in them changes."""
    for f in sorted(os.listdir(LEVELS)):
        if not f.endswith('.json'):
            continue
        path = os.path.join(LEVELS, f)
        text = open(path, encoding='utf-8-sig', newline='').read()
        doc = json.loads(text)
        moved = 0
        for o in doc.get('WorldObjects', []):
            if o.get('TextureName') != name or 'Position' not in o:
                continue
            s = o.get('Scale', 1) or 1
            x, y = o['Position']
            nx, ny = int(round(x - dl * s)), int(round(y - dt * s))
            pat = re.compile(r'("Id"\s*:\s*' + re.escape(json.dumps(o['Id'], ensure_ascii=False)) + r'[^{}]*?"Position"\s*:\s*)\[\s*' + str(x) + r'\s*,\s*' + str(y) + r'\s*\]')
            text, n = pat.subn(lambda m: m.group(1) + f'[{nx}, {ny}]', text, count=1)
            moved += n
        if moved:
            open(path, 'w', encoding='utf-8', newline='').write(text)
            print(f'  {f}: {moved} placement(s) of {name} moved by {-dl}, {-dt}')


def stacked(im, overs, source, pad, margins):
    """A drawing with the drawings its Stack lays over it, each drawn on the same card."""
    for over in overs:
        im = im.copy()
        im.alpha_composite(draw(over, source, pad, margins))
    return im


def whole(e, source):
    """The drawing with no ink cut by its card. Each side that cuts some gets more room and it is drawn again, up to PAD_MOST:
    as more paper (Pad) when every placement is a picture only, the placements moved so the drawing stays put; as ink drawn in from
    the side (Inset) when the game takes a box from the card. Returns (image, key, value): key 'Pad' or 'Inset', None when unchanged."""
    name = e.get('From', e['Name'])
    pad, margins = list(e.get('Pad', [0, 0, 0, 0])), list(e.get('Inset', [0, 0, 0, 0]))
    im = draw(name, source, pad if any(pad) else None, margins)
    if any(k in e for k in ('Line', 'Crop', 'TileY', 'From')):
        return im, None, None
    #--- A stacked drawing is judged as it is shown, its overs laid on; the base alone is returned, main lays them.
    seen_im = lambda base, p, m: stacked(base, e.get('Stack', []), source, p, m)
    doc = json.load(open(os.path.join(source, name + '.json'), encoding='utf-8'))
    ops = {o.get('Op') for o in doc.get('Ops', [])}
    if ops & RUNS or ops == {'grass'}:
        return im, None, None
    #--- The foot is whole wherever a chapter shows it cut: a log, a hung thing, a plank seen from below (Fabio, 2026-12-11).
    bottom = 'B' in seen_cut(e['Name'])
    bad = open_edges(seen_im(im, pad if any(pad) else None, margins), e.get('Bleed', ''), bottom)
    if not bad:
        return im, None, None
    placements = uses(e['Name'])
    key = 'Pad' if plain(placements) else 'Inset'
    start = pad if key == 'Pad' else margins
    step = PAD_STEP if key == 'Pad' else max(2, PAD_STEP // 3)
    grown = list(start)
    tries = 0
    while bad and tries * step < (PAD_MOST if key == 'Pad' else INSET_MOST):
        tries += 1
        for side in bad:
            grown[{'L': 0, 'T': 1, 'R': 2, 'B': 3}[side]] += step
        try:
            p, m = grown if key == 'Pad' else (pad if any(pad) else None), grown if key == 'Inset' else margins
            im = draw(name, source, p, m)
            bad = open_edges(seen_im(im, p, m), e.get('Bleed', ''), bottom)
        except (SystemExit, ValueError):
            #--- A printed drawing must pad to whole pixels at its print size, and an inset can shrink a stroke to nothing: try the next step.
            continue
    if bad:
        #--- Ink that runs off however far the card grows is drawn to run off (a wall that goes on): the card is kept, and the side named.
        print(f'  WARNING {e["Name"]}: still cut on {",".join(bad)} after {tries} steps, card kept; check its ops, or Bleed "{"".join(bad)}" if meant.')
        return draw(name, source, pad if any(pad) else None, margins), None, None
    print(f'  {e["Name"]}: ink ran off its card, {key} {start} -> {grown}')
    if key == 'Pad':
        shift_levels(e['Name'], grown[0] - start[0], grown[1] - start[1])
        shifts.grow(e['Name'], [g - s for g, s in zip(grown, start)])
    return im, key, grown


def save_key(name, key, value):
    """A grown Pad or Inset written into art/ballpen.json, the entry's own text edited in place."""
    text = open(SHEET, encoding='utf-8', newline='').read()
    m = re.search(r'\{[^{}]*"Name"\s*:\s*' + re.escape(json.dumps(name)) + r'[^{}]*\}', text)
    if not m:
        return
    entry = m.group(0)
    if f'"{key}"' in entry:
        new = re.sub(r'"' + key + r'"\s*:\s*\[[^\]]*\]', f'"{key}": ' + json.dumps(value), entry)
    else:
        body = entry[:-1].rstrip()
        indent = re.search(r'\n([ \t]*)"Name"', entry)
        nl = '\r\n' if '\r\n' in entry else '\n'
        new = body + (',' + nl + indent.group(1) if indent else ', ') + f'"{key}": ' + json.dumps(value) + entry[len(body):]
    open(SHEET, 'w', encoding='utf-8', newline='').write(text[:m.start()] + new + text[m.end():])


def cut(im, line, keep):
    """The part of a drawing above or below a line, as PMNGInk's Keep does."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    p = np.asarray(line, float)
    edge = np.interp(np.arange(w), p[:, 0], p[:, 1])
    rows = np.arange(h)[:, None]
    gone = rows >= edge[None, :] if keep == 'above' else rows < edge[None, :]
    a[gone] = 0
    return Image.fromarray(a, 'RGBA')


def tile_y(im, overlap):
    """Repeats seamlessly up and down: the last overlap rows are faded into the first ones and cut off, for a column taller than the view."""
    a = np.asarray(im, np.float32)
    h = a.shape[0] - overlap
    out = a[:h].copy()
    t = (np.arange(overlap, dtype=np.float32) / overlap)[:, None, None]
    out[:overlap] = a[h:] * (1 - t) + a[:overlap] * t
    return Image.fromarray(np.round(out).astype(np.uint8), 'RGBA')


def top_from(im, column, rows):
    """A foot under a repeating trunk: its top rows are the trunk's first ones, fading into its own, so the join does not show."""
    a = np.asarray(im, np.float32).copy()
    t = np.asarray(Image.open(column).convert('RGBA'), np.float32)[:rows]
    s = (np.arange(rows, dtype=np.float32) / rows)[:, None, None]
    w = min(a.shape[1], t.shape[1])
    #--- Mixed premultiplied, so the clear pixels either side carry no colour into the join.
    top, low = t[:, :w], a[:rows, :w]
    alpha = top[..., 3:] * (1 - s) + low[..., 3:] * s
    rgb = top[..., :3] * top[..., 3:] * (1 - s) + low[..., :3] * low[..., 3:] * s
    a[:rows, :w, :3] = np.where(alpha > 0, rgb / np.maximum(alpha, 1e-3), 0)
    a[:rows, :w, 3:] = alpha
    return Image.fromarray(np.round(np.clip(a, 0, 255)).astype(np.uint8), 'RGBA')


def place(out, name):
    """Its file in the output folder, or in art/tool_inputs when it is one only the tools read (tools/media/pictures.py)."""
    return pictures.path(name) if os.path.normcase(out) == os.path.normcase(os.path.normpath(pictures.GAME)) else os.path.join(out, name + '.png')


def register(names, mipmaps):
    text = open(MGCB, encoding='utf-8').read()
    added = []
    for n in names:
        if pictures.tool_only(n) or f'/build:{pictures.rel(n)}' in text:
            continue
        text = text.rstrip('\n') + '\n\n' + '\n'.join([
            f'#begin {pictures.rel(n)}', '/importer:TextureImporter', '/processor:TextureProcessor',
            '/processorParam:ColorKeyColor=255,0,255,255', '/processorParam:ColorKeyEnabled=True',
            f'/processorParam:GenerateMipmaps={"True" if mipmaps.get(n) else "False"}', '/processorParam:PremultiplyAlpha=True',
            '/processorParam:ResizeToPowerOfTwo=False', '/processorParam:MakeSquare=False', '/processorParam:TextureFormat=Color',
            '/processorParam:Version=3.8.5.1', f'/build:{pictures.rel(n)}']) + '\n'
        added.append(n)
    if added:
        open(MGCB, 'w', encoding='utf-8', newline='\n').write(text)
    print('registered', ', '.join(added) if added else 'nothing new')


def main():
    args = sys.argv[1:]
    if '--props' in args:
        only = set(a for a in args if not a.startswith('--'))
        for sheet in SILKSCREEN:
            t = time.time()
            done = svgpen.press(os.path.join(ROOT, 'art', sheet), only)
            print(f'{sheet}: {len(done)} in {time.time() - t:.0f}s')
        return
    if '--plain' in args:
        book = json.load(open(SHEET, encoding='utf-8'))
        source = os.path.join(ROOT, 'art', book['Source'])
        out = os.path.normpath(os.path.join(ROOT, 'art', book['Output']))
        found = []
        for e in book['Drawings']:
            f = place(out, e['Name'])
            share = bare(dict(e, _ops=ops_of(e['Name'], source)), Image.open(f).convert('RGBA')) if os.path.exists(f) else None
            if share:
                found.append((share, e['Name']))
        for share, name in sorted(found, reverse=True):
            print(f'PLAIN {name:22s} {share:.0%} flat paper')
        print(f'{len(found)} plain of {len(book["Drawings"])}')
        return
    if '--belts' in args:
        book = json.load(open(SHEET, encoding='utf-8'))
        source = os.path.join(ROOT, 'art', book['Source'])
        found = [(belted(e, source), e['Name']) for e in book['Drawings']]
        found = [(r, n) for r, n in found if r is not None]
        for r, name in sorted(found):
            print(f'BELT {name:22s} {r:.1f}px of play')
        print(f'{len(found)} belts')
        return
    preview = args[args.index('--preview') + 1] if '--preview' in args else None
    only = set(a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--preview'))
    book = json.load(open(SHEET, encoding='utf-8'))
    source = os.path.join(ROOT, 'art', book['Source'])
    out = os.path.normpath(os.path.join(ROOT, 'art', book['Output']))
    if preview:
        os.makedirs(preview, exist_ok=True)
    drawn, built, mipmaps = {}, [], {}
    for e in book['Drawings']:
        name, src = e['Name'], e.get('From', e['Name'])
        mipmaps[name] = e.get('Mipmaps', False)
        if only and name not in only and src not in only:
            continue
        t = time.time()
        if src not in drawn:
            #--- Pad [l, t, r, b] gives the card more paper round it, the drawing moved in by l, t (see padded()); Inset draws it in from
            #--- the sides on the same card (see inset()). whole() grows either one until no ink is cut by the card's edge.
            pad, margins = e.get('Pad'), e.get('Inset')
            drawn[src], key, value = whole(e, source)
            if key:
                save_key(name, key, value)
                pad, margins = (value, margins) if key == 'Pad' else (pad, value)
            #--- Stack lays other drawings of the same size over it in order: a second card on part of one (a red belly on a blue bird).
            drawn[src] = stacked(drawn[src], e.get('Stack', []), source, pad, margins)
        im = cut(drawn[src], e['Line'], e['Keep']) if 'Line' in e else drawn[src]
        #--- Crop [x0, y0, x1, y1] keeps that box of its From: a climbable's picture cut from the drawing it sits in, so they meet without a seam.
        im = im.crop(tuple(e['Crop'])) if 'Crop' in e else im
        im = tile_y(im, e['TileY']) if 'TileY' in e else im
        im = top_from(im, place(out, e['TopFrom'][0]), e['TopFrom'][1]) if 'TopFrom' in e else im
        im.save(place(out, name))
        built.append(name)
        if preview:
            bg = Image.new('RGBA', im.size, SKY)
            bg.alpha_composite(im)
            bg.convert('RGB').save(os.path.join(preview, name + '.png'))
        share = bare(dict(e, _ops=ops_of(src, source)), im)
        belt = belted(e, source)
        print(f'{name:22s} {im.width}x{im.height}  {time.time() - t:.1f}s' + (f'  PLAIN: {share:.0%} flat paper; draw it in full (shadow, tone, detail)' if share else '')
              + (f'  BELT: its edges run as even bands ({belt:.1f}px of play); ragged them (relief.edges)' if belt is not None else ''))
    if '--register' in args:
        register(built, mipmaps)


if __name__ == '__main__':
    main()
