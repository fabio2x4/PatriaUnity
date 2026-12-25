"""The art phase of the playtest: the ground he walks on in every chapter, judged as drawn, then shot in the game.

For every piece of terrain that holds a collision line (Surfaces) it reads the walk line, and for the pictures over it (a tread's FAR and
NEAR halves, or the ground's own picture where no tread covers it) the border behind his line and the border in front, column by column:

  BELT        both borders run as even bands along his line (the L5 and L9 stripes): they need play, crests behind, lobes in front.
  EVEN FAR / EVEN NEAR   one border does.
  RULED       a border drawn as one firm ink line its whole length, so the face reads cut out rather than lying in the land.
  SEAM        two pieces meet with a step in a border or a jump in colour.
  NO FACE     a ground picture whose top is the walk line itself: a thin strip with no top face in depth.
  GRASS       a green face with no reactive grass (kind grass) laid on it.

A drawing marked "Ruled": true in art/ballpen.json (a kerb, a paved floor, with its reason) is never called BELT, EVEN or RULED.

py tools/playtest/art.py [--levels L5,L9] [--tests] [--no-shots] [--shoot BELT,SEAM] [--jobs 4] [--exe path] [--only BELT,GRASS]

Writes playtests/art-<stamp>/REPORT.md, findings.json and, unless --no-shots, one game frame per finding of the --shoot kinds (default
BELT, NO FACE, SEAM, GRASS; the span marked in red) and contact sheets. Run it after a batch of new terrain, not every time; it changes no source file.
"""
import argparse
import colorsys
import concurrent.futures
import datetime
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'media'))
import pictures  # noqa: E402
from playtest import EXE, OUT, SEED, chapters, load, stale  # noqa: E402

STEP = 4                      # px between sampled columns
WINDOW, STRIDE = 480, 240     # a judged stretch, and how far the next one starts on
SLOW = 240                    # the period under which a border's wandering counts as play (build.py's BELT_SPAN)
EVEN = 2.5                    # px of play under which a border is an even band (build.py's BELT_ROUGH)
SOLID = 40                    # alpha that counts as drawn
RULED = 0.85                  # share of a border's columns that start on dark ink for it to read as one ruled line
SEAM_STEP, SEAM_COLOUR = 10, 48
GREEN, GRASSED = 0.32, 0.25   # share of a face that is green for it to want grass, and share of the stretch grass must cover
VIEW_W, VIEW_H = 1366, 768

_pictures = {}


def picture(name):
    """RGBA array of a picture by its bare name, or None."""
    if name not in _pictures:
        folder = pictures.index().get((name + '.png').lower())
        path = os.path.join(pictures.GAME, folder, name + '.png') if folder is not None else None
        _pictures[name] = np.asarray(Image.open(path).convert('RGBA')) if path and os.path.exists(path) else None
    return _pictures[name]


def placed(o):
    """The object's picture as placed: scaled, flipped; with its world left and top."""
    a = picture(o.get('TextureName') or '')
    if a is None:
        return None
    s = float(o.get('Scale') or 1)
    if o.get('FlipX') or o.get('Flip'):
        a = a[:, ::-1]
    if abs(s - 1) > 1e-3:
        h, w = a.shape[:2]
        a = np.asarray(Image.fromarray(a).resize((max(1, round(w * s)), max(1, round(h * s))), Image.BILINEAR))
    return a, float(o['Position'][0]), float(o['Position'][1])


def tops(o, xs):
    """The walk line of a ground over world xs: the top of its Surfaces, nan where it has none."""
    s = float(o.get('Scale') or 1)
    px, py = o['Position']
    y = np.full(len(xs), np.nan)
    for surface in o.get('Surfaces', []):
        v = np.asarray(surface['Vertices'], float) * s + (px, py)
        for (x0, y0), (x1, y1) in zip(v, np.roll(v, -1, axis=0)):
            if abs(x1 - x0) < 1:
                continue
            lo, hi = min(x0, x1), max(x0, x1)
            m = (xs >= lo) & (xs <= hi)
            yy = y0 + (xs[m] - x0) * (y1 - y0) / (x1 - x0)
            y[m] = np.fmin(y[m], yy)
    return y


def borders(a):
    """Per column of a picture: its first and last drawn row, -1 where the column is empty; and whether each starts and ends on ink."""
    solid = a[:, :, 3] > SOLID
    has = solid.any(axis=0)
    top = np.where(has, solid.argmax(axis=0), -1)
    bottom = np.where(has, a.shape[0] - 1 - solid[::-1].argmax(axis=0), -1)
    luma = a[:, :, :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    dark = (luma < 80) & (a[:, :, 3] > 180)
    cols = np.arange(a.shape[1])
    ink_top = np.zeros(a.shape[1], bool)
    ink_bottom = np.zeros(a.shape[1], bool)
    for k in range(3):
        ink_top |= has & dark[np.clip(top + k, 0, a.shape[0] - 1), cols]
        ink_bottom |= has & dark[np.clip(bottom - k, 0, a.shape[0] - 1), cols]
    return top, bottom, ink_top, ink_bottom


def green_share(a, rows0, rows1):
    """Share of the drawn pixels between two rows per column that are green, over sampled columns; and their mean colour."""
    h = a.shape[0]
    picked = []
    for c in range(0, a.shape[1], STEP * 2):
        r0, r1 = int(max(0, rows0[c])), int(min(h, rows1[c]))
        if r1 > r0:
            picked.append(a[r0:r1:3, c])
    if not picked:
        return 0.0, None
    p = np.concatenate(picked)
    p = p[p[:, 3] > 180][:, :3].astype(np.float32) / 255
    if len(p) == 0:
        return 0.0, None
    mx, mn = p.max(axis=1), p.min(axis=1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hue = np.array([colorsys.rgb_to_hsv(*q)[0] for q in p[::max(1, len(p) // 4000)]]) * 360
    sat_s = sat[::max(1, len(p) // 4000)]
    val_s = mx[::max(1, len(p) // 4000)]
    green = (hue > 65) & (hue < 170) & (sat_s > 0.22) & (val_s > 0.2)
    return float(green.mean()), p.mean(axis=0) * 255


def wander(r):
    """A border's play: what is left of it once its own slow course is taken away, at every sample (nan kept)."""
    k = max(3, int(SLOW / STEP) | 1)
    good = ~np.isnan(r)
    filled = np.interp(np.arange(len(r)), np.flatnonzero(good), r[good]) if good.any() else r
    slow = np.convolve(np.pad(filled, k // 2, mode='edge'), np.ones(k) / k, mode='valid')
    out = filled - slow
    out[~good] = np.nan
    return out


def judge_piece(level, name, xs, walk, far, near, ink_far, ink_near, face, grass):
    """Findings for one piece over its columns: xs world, walk line, far and near borders in world y (nan where none)."""
    found = []
    r_far, r_near = walk - far, None if near is None else near - walk
    p_far = wander(r_far)
    p_near = None if r_near is None else wander(r_near)
    n = int(WINDOW / STEP)
    starts = list(range(0, max(1, len(xs) - n + 1), int(STRIDE / STEP)))
    if len(xs) > n and starts[-1] != len(xs) - n:
        starts.append(len(xs) - n)
    for i in starts:
        sl = slice(i, i + n)
        if np.mean(~np.isnan(r_far[sl])) < 0.8:
            continue
        even_far = np.sqrt(np.nanmean(p_far[sl] ** 2)) < EVEN
        even_near = p_near is not None and np.mean(~np.isnan(r_near[sl])) >= 0.8 and np.sqrt(np.nanmean(p_near[sl] ** 2)) < EVEN
        x0, x1 = xs[sl][0], xs[sl][-1] + STEP
        play = 'far %.1fpx, near %s' % (np.sqrt(np.nanmean(p_far[sl] ** 2)), '-' if p_near is None else '%.1fpx' % np.sqrt(np.nanmean(p_near[sl] ** 2)))
        if even_far and even_near:
            found.append(dict(kind='BELT', x0=x0, x1=x1, text='both borders run even along his line (%s of play)' % play))
        elif even_far:
            found.append(dict(kind='EVEN FAR', x0=x0, x1=x1, text='the border behind his line runs even (%s)' % play))
        elif even_near:
            found.append(dict(kind='EVEN NEAR', x0=x0, x1=x1, text='the border in front runs even (%s)' % play))
        ruled = [side for side, ink in (('far', ink_far), ('near', ink_near)) if ink is not None and np.mean(ink[sl]) > RULED]
        if ruled:
            found.append(dict(kind='RULED', x0=x0, x1=x1, text='%s border drawn as one firm ink line' % ' and '.join(ruled)))
        if face is not None:
            share = face(i, i + n)
            covered = grass(x0, x1)
            if share >= GREEN and covered < GRASSED:
                found.append(dict(kind='GRASS', x0=x0, x1=x1, text='%.0f%% of its face is green, %.0f%% has reactive grass' % (share * 100, covered * 100)))
    for f in found:
        f.update(level=level, picture=name)
        mid = int((((f['x0'] + f['x1']) / 2) - xs[0]) / STEP)
        f['walk'] = float(walk[min(len(walk) - 1, max(0, mid))])
    return merge(found)


def merge(found):
    """Overlapping windows of one kind on one picture as one span."""
    out = []
    for f in sorted(found, key=lambda f: (f['picture'], f['kind'], f['x0'])):
        last = out[-1] if out else None
        if last and last['picture'] == f['picture'] and last['kind'] == f['kind'] and f['x0'] <= last['x1']:
            last['x1'] = max(last['x1'], f['x1'])
            last['windows'] = last.get('windows', 1) + 1
        else:
            out.append(dict(f))
    return out


def grass_cover(level):
    """The share of a stretch x0-x1 under reactive grass."""
    spans = []
    for o in level.get('WorldObjects', []):
        if o.get('kind') == 'grass' and o.get('Line'):
            xs = [p[0] for p in o['Line']]
            spans.append((min(xs), max(xs)))

    def cover(x0, x1):
        if not spans:
            return 0.0
        xs = np.arange(x0, x1, STEP)
        hit = np.zeros(len(xs), bool)
        for a, b in spans:
            hit |= (xs >= a) & (xs <= b)
        return float(hit.mean())
    return cover


def nearest(walks, xs, near_y):
    """Per column the walk line nearest near_y, within 48px; nan where none is."""
    best = np.full(len(xs), np.nan)
    gap = np.full(len(xs), np.inf)
    for w in walks:
        y = w(xs)
        d = np.abs(y - near_y)
        take = (d < gap) & (d < 48)
        best[take], gap[take] = y[take], d[take]
    return best


_ruled = None


def ruled_by_choice(name):
    """True for a picture art/ballpen.json marks "Ruled" (a kerb, a paved floor): its even, inked borders are meant."""
    global _ruled
    if _ruled is None:
        book = json.load(open(os.path.join(ROOT, 'art', 'ballpen.json'), encoding='utf-8'))
        marked = {e.get('From', e['Name']) for e in book['Drawings'] if e.get('Ruled')}
        _ruled = {e['Name'] for e in book['Drawings'] if e.get('Ruled') or e.get('From', e['Name']) in marked}
    return name in _ruled


def judge_level(name):
    level = load(name)
    objs = level.get('WorldObjects', [])
    grounds = [o for o in objs if o.get('Surfaces') and o.get('kind') in ('sloped', 'still') and not o.get('Passable')]
    walks = [lambda xs, o=o: tops(o, xs) for o in grounds]
    by_name = {o.get('TextureName'): o for o in objs if o.get('TextureName')}
    cover = grass_cover(level)
    found, pieces, treaded = [], [], []

    for o in objs:
        if not o.get('Tread'):
            continue
        p = placed(o)
        if p is None:
            continue
        a, px, py = p
        near_o = by_name.get(re.sub('FAR$', 'NEAR', o['TextureName'])) if o['TextureName'].endswith('FAR') else None
        q = placed(near_o) if near_o is not None and near_o['Position'] == o['Position'] else None
        cols = np.arange(0, a.shape[1], STEP)
        xs = px + cols
        top, bottom, ink_top, _ = borders(a)
        far = np.where(top[cols] >= 0, py + top[cols], np.nan)
        walk = nearest(walks, xs, np.where(bottom[cols] >= 0, py + bottom[cols], np.nan))
        near = ink_near = None
        rows1 = bottom
        if q is not None and q[0].shape[1] >= a.shape[1] - 2:
            qa = q[0][:, :a.shape[1]]
            qt, qb, _, qink = borders(qa)
            qcols = np.clip(cols, 0, qa.shape[1] - 1)
            near = np.where(qb[qcols] >= 0, py + qb[qcols], np.nan)
            ink_near = qink[qcols]
        if np.mean(~np.isnan(walk)) < 0.5:
            continue
        treaded.append((xs[0], xs[-1]))

        def face(i0, i1, a=a, q=q, top=top, bottom=bottom, cols=cols):
            c0, c1 = cols[i0], cols[min(i1, len(cols)) - 1] + 1
            share, _ = green_share(a[:, c0:c1], top[c0:c1], bottom[c0:c1] + 1)
            if q is not None:
                qa = q[0][:, c0:c1]
                qt, qb, _, _ = borders(qa)
                s2, _ = green_share(qa, qt, qb + 1)
                share = max(share, s2)
            return share
        found += judge_piece(name, o['TextureName'], xs, walk, far, near, ink_top[cols], ink_near, face, cover)
        _, colour_head = green_share(a[:, :24], top[:24], bottom[:24] + 1)
        _, colour_tail = green_share(a[:, -24:], top[-24:], bottom[-24:] + 1)
        pieces.append(dict(name=o['TextureName'], x0=xs[0], x1=xs[-1] + STEP, r_far=walk - far, r_near=None if near is None else near - walk,
                           walk=walk, head=colour_head, tail=colour_tail))

    #--- Grounds no tread covers: their own picture is the face.
    for o in grounds:
        p = placed(o)
        if p is None:
            continue
        a, px, py = p
        cols = np.arange(0, a.shape[1], STEP)
        xs = px + cols
        covered = np.zeros(len(xs), bool)
        for t0, t1 in treaded:
            covered |= (xs >= t0) & (xs <= t1)
        if covered.mean() > 0.5 or len(xs) * STEP < WINDOW:
            continue
        walk = tops(o, xs)
        top, bottom, ink_top, _ = borders(a)
        far = np.where(top[cols] >= 0, py + top[cols], np.nan)
        depth = np.nanmedian(walk - far) if np.any(~np.isnan(walk - far)) else np.nan
        if not np.isnan(depth) and abs(depth) < 6:
            found.append(dict(kind='NO FACE', level=name, picture=o['TextureName'], x0=xs[0], x1=xs[-1] + STEP, walk=float(np.nanmedian(walk)),
                              text='its picture starts on the walk line (%.0fpx above it): no top face in depth' % depth))

        def face(i0, i1, a=a, top=top, cols=cols):
            c0, c1 = cols[i0], cols[min(i1, len(cols)) - 1] + 1
            return green_share(a[:, c0:c1], top[c0:c1], top[c0:c1] + 60)[0]
        found += [f for f in judge_piece(name, o['TextureName'], xs, walk, far, None, ink_top[cols], None, face, cover) if f['kind'] != 'EVEN FAR' or np.isnan(depth) or abs(depth) >= 6]

    #--- Where one tread hands on to the next.
    pieces.sort(key=lambda p: p['x0'])
    for a, b in zip(pieces, pieces[1:]):
        if b['x0'] > a['x1'] + 8 or b['x0'] < a['x0']:
            continue
        ia = min(len(a['walk']) - 1, int((b['x0'] - a['x0']) / STEP))
        if np.isnan(a['walk'][ia]) or np.isnan(b['walk'][0]) or abs(a['walk'][ia] - b['walk'][0]) > 12:
            continue
        steps = []
        for side in ('r_far', 'r_near'):
            if a[side] is not None and b[side] is not None and not np.isnan(a[side][ia]) and not np.isnan(b[side][0]):
                d = abs(a[side][ia] - b[side][0])
                if d > SEAM_STEP:
                    steps.append('%s border steps %.0fpx' % ('far' if side == 'r_far' else 'near', d))
        if a['tail'] is not None and b['head'] is not None:
            d = float(np.linalg.norm(a['tail'] - b['head']))
            if d > SEAM_COLOUR:
                steps.append('colour jumps %.0f' % d)
        if steps:
            found.append(dict(kind='SEAM', level=name, picture=a['name'] + ' | ' + b['name'], x0=b['x0'] - 120, x1=b['x0'] + 120,
                              walk=float(b['walk'][0]), text=', '.join(steps)))
    return [f for f in found if f['kind'] not in ('BELT', 'EVEN FAR', 'EVEN NEAR', 'RULED') or not ruled_by_choice(f['picture'])]


def shoot(f, exe, out):
    """One frame of the game standing at the span, the span marked under the line in red."""
    x = int(min(max((f['x0'] + f['x1']) / 2, f['x0'] + 200), f['x1'] - 200)) if f['x1'] - f['x0'] > 400 else int((f['x0'] + f['x1']) / 2)
    start = (x, int(f['walk']) - 190)
    png = os.path.join(out, 'shots', f['key'] + '.png')
    #--- Late enough that the chapter's card (3.6 s) has gone; --turbo does not shoot.
    args = ['--level', f['level'], '--start', '%d,%d' % start, '--seconds', '5', '--seed', str(SEED), '--hidden', '--shot', png, '--shot-at', '4.6']
    f['play'] = '& "%s" --level %s --start %d,%d' % (exe, f['level'], start[0], start[1])
    try:
        subprocess.run([exe] + args, cwd=ROOT, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        f['shot'] = None
        return f
    cam = png + '.camera'
    if not os.path.exists(png) or not os.path.exists(cam):
        f['shot'] = None
        return f
    vx, vy, zoom = (float(v) for v in open(cam).read().split())
    im = Image.open(png).convert('RGB')
    sx, sy = im.width / VIEW_W, im.height / VIEW_H
    c = (VIEW_W / 2, VIEW_H / 2)
    z = lambda px, py: ((c[0] + (px - c[0]) * zoom) * sx, (c[1] + (py - c[1]) * zoom) * sy)
    #--- A box round the face: from over the border behind his line to under the one in front, kept inside the frame.
    a = z(f['x0'] - vx, f['walk'] - 95 - vy)
    b = z(f['x1'] - vx, f['walk'] + 75 - vy)
    box = [max(2, a[0]), max(2, a[1]), min(im.width - 3, b[0]), min(im.height - 3, b[1])]
    dr = ImageDraw.Draw(im)
    if box[2] > box[0] and box[3] > box[1]:
        dr.rectangle(box, outline='red', width=3)
    try:
        font = ImageFont.load_default(size=int(22 * sy))
    except TypeError:
        font = ImageFont.load_default()
    label = '%s %s %s' % (f['key'], f['kind'], f['picture'])
    dr.rectangle([4, 140 * sy, 12 + dr.textlength(label, font=font), 140 * sy + 30 * sy], fill='white')
    dr.text((8, 142 * sy), label, fill='red', font=font)
    im.save(png[:-4] + '_marked.jpg', quality=85)
    os.remove(png)
    os.remove(cam)
    f['shot'] = os.path.relpath(png[:-4] + '_marked.jpg', ROOT)
    return f


def sheets(found, out):
    shots = [f for f in found if f.get('shot')]
    names = []
    for k in range(0, len(shots), 6):
        page = Image.new('RGB', (2 * 683, 3 * 384), 'white')
        for j, f in enumerate(shots[k:k + 6]):
            page.paste(Image.open(os.path.join(ROOT, f['shot'])).resize((683, 384)), ((j % 2) * 683, (j // 2) * 384))
        name = os.path.join(out, 'sheet_%02d.jpg' % (k // 6))
        page.save(name, quality=85)
        names.append(name)
    return names


_makers = None


def makers():
    """Every picture a ground plan (art/ballpen/plans) draws, to (plan, builder): the tools/levels or tools/ballpen script that writes
    the plan and lays its pieces, so a finding ends in the command that redraws it."""
    global _makers
    if _makers is None:
        _makers = {}
        plans = os.path.join(ROOT, 'art', 'ballpen', 'plans')
        scripts = [os.path.join(d, f) for d in (os.path.join(ROOT, 'tools', 'levels'), os.path.join(ROOT, 'tools', 'ballpen'), os.path.join(ROOT, 'tools', 'inland'))
                   if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.py')]
        text = {f: open(f, encoding='utf-8').read() for f in scripts}
        for f in sorted(os.listdir(plans)) if os.path.isdir(plans) else []:
            if not f.endswith('.json'):
                continue
            stem = f[:-5]
            plan = json.load(open(os.path.join(plans, f), encoding='utf-8'))
            who = [os.path.relpath(s, ROOT).replace('\\', '/') for s, t in text.items() if "plan('%s')" % stem in t or stem + '.json' in t]
            builder = who[0] if who else None
            n = plan.get('N', 0)
            for k, piece in enumerate(plan.get('Pieces', [])):
                m = n + 3 * k
                for name in ('BP%03d%s%s' % (m, piece.get('Word', 'EARTH'), piece['Stem']), 'BP%03dTREAD%s' % (m + 1, piece['Stem']),
                             'BP%03dLIP%s' % (m + 2, piece['Stem'])):
                    for suffix in ('', 'FAR', 'NEAR'):
                        _makers[name + suffix] = (stem, builder, 'Relief' in plan)
    return _makers


def fixes(found):
    """The BELT pictures grouped by the builder that draws them: its plain plans draw relief.edges since 2026-12-21, so rerunning it
    redraws them; a Relief plan wants more play in its Relief; the rest are drawn by hand in a tools/ballpen script."""
    belts = [f for f in found if f['kind'] == 'BELT']
    if not belts:
        return []
    by, loose, relief = {}, {}, {}
    for f in belts:
        made = makers().get(f['picture'])
        if made and made[1] and made[2]:
            relief.setdefault(made[1], set()).add(f['picture'])
        elif made and made[1]:
            by.setdefault(made[1], set()).add(f['picture'].replace('FAR', '').replace('NEAR', ''))
        else:
            loose.setdefault(f['level'], set()).add(f['picture'])
    md = ['## The fix, by builder', '',
          'Belts come from where a tread is generated, so they are fixed there, never one picture at a time. A builder below lays its'
          ' ground from a plan through tools/ballpen/terrain.py, whose plain plans draw relief.edges (never a belt since 2026-12-21):'
          ' check it is in step with its level JSON (run it on a clean tree, `git diff` the level: empty), then run it and build its'
          ' pictures. A plan marked `"Ruled": true` keeps even edges on purpose.', '']
    for builder, names in sorted(by.items()):
        md += ['- `py %s` then `py tools/ballpen/build.py %s --register` (%d treads)' % (builder, ' '.join(sorted(
            n + 'FAR' if 'TREAD' in n else n for n in names)), len(names))]
    if relief:
        md += ['', 'From a `Relief` plan, whose edges already play: raise its `Far`/`Near`/`Lobe` in the builder, or calm fewer stretches.', '']
        md += ['- `%s`: %s' % (builder, ', '.join(sorted(names))) for builder, names in sorted(relief.items())]
    if loose:
        md += ['', 'Drawn by hand in a tools/ballpen script (find it with `grep -rn <name> tools/ballpen`): redraw its edges with'
               ' relief.edges, as dunes.py does.', '']
        md += ['- %s: %s' % (level, ', '.join(sorted(names))) for level, names in sorted(loose.items())]
    return md + ['']


def report(found, out, started, levels, exe, shots):
    order = ['BELT', 'NO FACE', 'SEAM', 'GRASS', 'EVEN FAR', 'EVEN NEAR', 'RULED']
    found.sort(key=lambda f: (order.index(f['kind']), f['level'], f['x0']))
    counts = {k: sum(1 for f in found if f['kind'] == k) for k in order}
    md = ['# Art playtest %s' % started.strftime('%Y-%m-%d %H:%M'), '',
          '%s; %s. Levels %s.' % (', '.join('%d %s' % (v, k) for k, v in counts.items() if v) or 'nothing found', 'shots by `%s`%s' % (
              exe, ' (STALE: older than the code)' if os.path.exists(exe) and stale(exe) else '') if shots else 'no shots', ', '.join(levels)), '',
          'Spans are world x. A BELT, NO FACE or SEAM is a drawing to redraw (ballpen: relief.edges for the borders, the plane has depth);'
          ' GRASS asks for `kind: grass` on that stretch in the chapter builder; EVEN and RULED are softer. Fix in tools/ballpen and'
          ' tools/levels, never the level JSON. Judge every shot at full size before calling one a fault.', '']
    for kind in order:
        group = [f for f in found if f['kind'] == kind]
        if not group:
            continue
        md += ['## %s (%d)' % (kind, len(group)), '', '| key | level | x | picture | what | shot |', '|---|---|---|---|---|---|']
        for f in group:
            md.append('| %s | %s | %d-%d | %s | %s | %s |' % (f['key'], f['level'], f['x0'], f['x1'], f['picture'], f['text'],
                                                          '`%s`' % f['shot'] if f.get('shot') else ''))
        md.append('')
    md += fixes(found)
    plays = [f for f in found if f.get('play')]
    if plays:
        md += ['## Open a place by hand', ''] + ['- %s: `%s`' % (f['key'], f['play']) for f in plays] + ['']
    open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(md))
    json.dump(found, open(os.path.join(out, 'findings.json'), 'w', encoding='utf-8'), indent=1, default=float)
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--levels', help='comma list; default every chapter')
    ap.add_argument('--tests', action='store_true', help='also the test beds L21-L25')
    ap.add_argument('--only', help='comma list of kinds to keep: BELT,NO FACE,SEAM,GRASS,EVEN FAR,EVEN NEAR,RULED')
    ap.add_argument('--no-shots', action='store_true', help='judge the drawings only; run no game')
    ap.add_argument('--shoot', default='BELT,NO FACE,SEAM,GRASS', help='the kinds shot in the game; ALL for every finding')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--exe', default=EXE)
    a = ap.parse_args()

    names = a.levels.split(',') if a.levels else chapters(a.tests)
    started = datetime.datetime.now()
    out = os.path.join(OUT, 'art-' + started.strftime('%Y%m%d-%H%M%S'))
    os.makedirs(os.path.join(out, 'shots'))
    found = []
    for name in names:
        got = judge_level(name)
        if a.only:
            keep = {k.strip().upper() for k in a.only.split(',')}
            got = [f for f in got if f['kind'] in keep]
        for i, f in enumerate(sorted(got, key=lambda f: f['x0'])):
            f['key'] = '%s-%02d' % (name, i)
        print('%-4s %s' % (name, ', '.join('%d %s' % (sum(1 for f in got if f['kind'] == k), k) for k in sorted({f['kind'] for f in got})) or 'clean'), flush=True)
        found += got
    wanted = {k.strip().upper() for k in a.shoot.split(',')}
    to_shoot = [f for f in found if 'ALL' in wanted or f['kind'] in wanted]
    shots = not a.no_shots and bool(to_shoot)
    if shots:
        if not os.path.exists(a.exe):
            sys.exit('no exe at %s: dotnet build PMGuanabo2x4 -p:OutputPath=bin\\Verify\\' % a.exe)
        print('shooting %d places...' % len(to_shoot), flush=True)
        with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
            list(pool.map(lambda f: shoot(f, a.exe, out), to_shoot))
        sheets(found, out)
    counts = report(found, out, started, names, a.exe, shots)
    print('%s: %s' % (os.path.join(out, 'REPORT.md'), ', '.join('%d %s' % (v, k) for k, v in counts.items() if v) or 'nothing found'))


if __name__ == '__main__':
    main()
