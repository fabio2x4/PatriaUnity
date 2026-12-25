"""Does every thing he acts on, or that acts on him, move as it would? Acts on each one hidden, shoots it before, during and after, and measures
what changed in its own picture, apart from where it went and apart from him.

py tools/playtest/moves.py --levels L7 [--kinds pushable,crate,creature,trigger,climbable,rope,water,grass,pickup] [--only text] [--jobs 5] [--list]

The tests are made from the level files each run. Each opens the chapter beside its object, does the plain thing to it (pushes it, cuts it, walks at it,
pulls the lever, climbs, wades) and takes 26 shots 0.12 s apart, the game writing every body's place beside each shot (.bodies).
Writes playtests/moves-<stamp>/: REPORT.md (a table: STILL, RIGID, MISSED, then what moved), sheets/<key>.jpg (the strip the eye judges by), results.json.

    STILL   acted on, and nothing in its picture changed and it went nowhere
    RIGID   it went somewhere as one stiff picture: right for a box or a standing barrel dragged, wrong for anything with wheels, legs, or that should roll or sway
    MISSED  it was never on screen or he never got to it: the test says nothing, look at why
    MOVES   its own picture changed. By how much is not whether it is right: the sheet says that
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import makers  # noqa: E402
import playtest  # noqa: E402  (puts tools/shots on the path through makers)
import entities  # noqa: E402

VIEW_W, VIEW_H = 1366, 768
#--- The chapter's card is off by 4.6 s; the first shots are of the thing at rest.
#--- The shots and the script run on one clock, the world's steps; each shot's .bodies says it (clock).
ACT, FIRST, STEP, SHOTS, TURBO = 5.2, 4.7, 0.12, 26, 4
SECONDS = FIRST + STEP * SHOTS + 0.8
#--- A pixel has changed when it is this far off in any channel, after a blur that swallows a half pixel's slide.
CHANGED = 38
#--- What only breathes, often in the dark, by less.
LIVES = 20
KINDS = 'pushable,crate,creature,trigger,climbable,rope,water,grass,pickup'
SIGNALS = ('OpensOn', 'ClosesOn', 'TogglesOn', 'StartsOn', 'StopsOn', 'BreaksOn', 'WakesOn', 'RunsOn', 'FallsOn', 'MovesOn', 'TurnsOn', 'RollsOn', 'FlipsOn', 'DrainsOn', 'HiddenUntil')
SPAN = 900


def test(level_name, o, name, what, start, steps, watch, seconds=SECONDS, **more):
    label = o.get('Id') or name
    remember = [o['HiddenUntil']] if o.get('HiddenUntil') else []
    return dict(key=('%s_%s_%s' % (level_name, label, name)).replace(' ', '-').replace("'", ''), level=level_name, name=label, what=what, start=[int(v) for v in start], steps=steps,
                watch=watch, seconds=seconds, remember=remember, **more)


def stand(level_name, level, x, y):
    """Where he starts so his middle is at x, his feet a little over the highest ground under y."""
    g = makers.floor_under(level_name, level, x, y)
    return [int(x - makers.MID_X), int((g if g is not None else y) - makers.FEET - 24)]


def beside(level_name, level, x, y, *offs):
    """The first of these distances west of x with ground to stand on; the last if none has."""
    for off in offs:
        if makers.floor_under(level_name, level, x - off, y) is not None:
            break
    return stand(level_name, level, x - off, y)


def cut_before(level, x):
    """The thickets a little behind x are down already, or he would start inside one."""
    return [p['CutSignal'] for p in level['WorldObjects'] if p.get('Species') == 'Thicket' and p.get('CutSignal') and 0 < x - p['Position'][0] < 700]


def held(key, a=ACT, b=ACT + 2.6):
    return [([key], a, b)]


def pushable(name, level, o):
    b = makers.body_box(o)
    if not b or o.get('Hangs') or o.get('Rope'):
        return []
    x, y, w, h = b
    feet = y + h - makers.FEET - 20
    watch = [dict(id=o.get('Id'), box=b, picture=o)]
    out = [test(name, o, 'push', 'walks into it from the west and pushes', [x - 60 - makers.MID_X, feet], held('Right'), watch),
           test(name, o, 'pull', 'takes hold from the west and pulls', [x - 60 - makers.MID_X, feet], [(['Right'], ACT - 0.4, ACT), (['A'], ACT, ACT + 2.8), (['Left'], ACT + 0.3, ACT + 2.6)], watch)]
    return out


def creature(name, level, o):
    x, y = o['Position']
    far = o.get('Depth', 1)
    me = [dict(id=o['Id'], box=None, depth=far if far else 1)]
    species = o.get('Species')
    if o.get('Depth', 1) not in (0, 1):
        return [test(name, o, 'near', 'stands in view of it', stand(name, level, x, y - 60), [], [dict(me[0], lives=True)], step=0.3)]
    if species == 'Thicket':
        before = cut_before(level, x)
        cuts = [(['X'], ACT + 0.5 * k, ACT + 0.5 * k + 0.1) for k in range(5)]
        return [test(name, o, 'cut', 'cuts it with the machete', stand(name, level, x - 130, y - 60), [(['Right'], ACT - 0.7, ACT - 0.1)] + cuts, me, remember_more=before),
                test(name, o, 'touch', 'walks into it', stand(name, level, x - 260, y - 60), held('Right'), me, remember_more=before)]
    if o.get('Damage') and not o.get('Hits'):
        out = [test(name, o, 'meets', 'comes within its reach and stands: it threatens, strikes, and he is hurt', stand(name, level, x - 330, y - 60), held('Right', ACT, ACT + 0.4),
                    me + [dict(id='him', box=None)], remember_more=[o['WakesOn']] if o.get('WakesOn') else [], seconds=SECONDS + 1.6, step=0.18)]
        return out
    if species == 'HungLamp':
        return [test(name, o, 'under', 'stands under it: it hangs and stirs', stand(name, level, x, 500), [], [dict(me[0], sways=True)])]
    if o.get('Startle', 0) > 0:
        #--- As near as it does not yet mind him: a wall between would stop a longer run.
        off = o['Startle'] + 90
        return [test(name, o, 'startle', 'runs at it', beside(name, level, x, y - 60, off, off + 150, off - 60), held('Right'), me, remember_more=cut_before(level, x))]
    if o.get('People'):
        #--- A street is as wide as its walk: stood by its first man who has a place.
        x = o['People'][0].get('X', x)
        return [test(name, o, 'near', 'stands beside its first man', beside(name, level, x, y - 60, 200, 120, 300), [], [dict(id=o['Id'], box=[x - 70, y - 90, 140, 190], lives=True, fixed=True)], step=0.3)]
    return [test(name, o, 'near', 'stands beside it', beside(name, level, x, y - 60, 200, 120, 300, 420), [], [dict(me[0], lives=True)], step=0.3),
            test(name, o, 'touch', 'walks past it', stand(name, level, x - 260, y - 60), held('Right'), me)]


def trigger(name, level, t, k):
    """A lever, a plate, a thing used: watched itself, with everything that listens for its signals."""
    tx, ty = t['Position']
    tw, th = t['Size']
    signals = {t.get(s) for s in ('OnUse', 'OnEnter', 'OnExit')} - {None}
    objects = level.get('WorldObjects', [])
    moved = any(o.get('Arrives') and (o['Arrives'].get('On') or o.get('HiddenUntil')) in signals for o in objects)
    if th > 1000 or not (t.get('OnUse') or t.get('Requires') or moved):
        return []
    watch = []
    for o in objects:
        near = 'Position' in o and abs(o['Position'][0] - tx) < SPAN
        if near and (o.get('Id') == t.get('ExertAt') or any(o.get(s) in signals for s in SIGNALS) or (o.get('Arrives') or {}).get('On') in signals):
            watch.append(dict(id=o.get('Id'), box=makers.body_box(o) if o.get('kind') != 'creature' else None))
    watch.sort(key=lambda w: w['id'] != t.get('ExertAt'))
    watch.append(dict(id='him', box=None))
    o = dict(Id=t.get('ExertAt') or sorted(signals)[0])
    after = [t['After']] if t.get('After') else []
    #--- In the box itself: what stands under it may be a deck, which is no walk line.
    x = tx + tw / 2
    start = [int(x - makers.MID_X), int(min(ty + th - 60, max(ty + 20, ty + th / 2)) - makers.FEET * (1 if th >= 100 else 0.5))]
    if t.get('OnUse'):
        return [test(name, o, 'use%d' % k, 'uses it (A): %s' % ', '.join(sorted(signals)), start, [(['A'], ACT, ACT + 0.2 + t.get('Heave', 0) + t.get('Exert', 0))], watch, carry=t.get('RequiresItem'), remember_more=after)]
    return [test(name, o, 'step%d' % k, 'walks on and off it: %s' % ', '.join(sorted(signals)), stand(name, level, x - tw / 2 - 90, ty), held('Right'), watch, remember_more=after)]


def still_box(o):
    if 'Size' in o:
        return [*o['Position'], *o['Size']]
    return makers.body_box(o)


def climbable(name, level, o):
    b = still_box(o)
    x, y, w, h = b
    return [test(name, o, 'climb', 'climbs it', [x + w / 2 - makers.MID_X, y + h - makers.FEET - 10], held('Up'), [dict(id='him', box=None)] + [dict(id=o.get('Id'), box=b)] * bool(o.get('Leaves')))]


def rope(name, level, o):
    t = makers.rope(name, level, o)[0]
    px, py = o['Pivot']
    n = o.get('Length', 200)
    steps = [(['A'], 0, ACT + 2.8), (['Right'], ACT, ACT + 0.6), (['Left'], ACT + 0.7, ACT + 1.4), (['Right'], ACT + 1.5, ACT + 2.2)]
    return [test(name, o, 'swing', 'catches it and swings', t['start'], steps, [dict(id=o.get('Id'), box=[px - n * 0.7, py, n * 1.4, n + 60])])]


def water(name, level, o):
    x, y = o['Position']
    w, h = o['Size']
    mid = x + min(w / 2, 600)
    return [test(name, o, 'enter', 'drops in and moves about in it', [mid - makers.MID_X, y - 330], held('Right'), [dict(id=o.get('Id'), box=[mid - 200, y - 14, 420, 28], fixed=True)], fall=True)]


def grass(name, level, o):
    if o.get('Line'):
        #--- Laid along the ground: watched over the stretch he wades.
        line = o['Line']
        k = min(2, len(line) - 1)
        (x, y), end = line[k], line[-1][0]
        near = [q[1] for q in line if x <= q[0] <= x + 500]
        return [test(name, o, 'wade', 'walks through it', stand(name, level, x, y - 80), held('Right'), [dict(id=o.get('Id'), box=[x, min(near) - 60, max(80, min(500, end - x)), max(near) - min(near) + 70])])]
    b = still_box(o)
    if not b:
        return []
    x, y, w, h = b
    return [test(name, o, 'wade', 'walks through it', stand(name, level, x + min(w / 3, 200), y - 80), held('Right'), [dict(id=o.get('Id'), box=[x, y, min(w, 700), h])])]


def pickup(name, level, o):
    b = makers.body_box(o)
    if not b:
        return []
    x, y, w, h = b
    if o.get('Stone'):
        #--- A pile stays: what moves is him, stooping for one.
        return [test(name, o, 'stoop', 'stands at the pile and takes a stone (A)', stand(name, level, x + w / 2, y), [(['A'], ACT, ACT + 0.3)], [dict(id='him', box=None)])]
    return [test(name, o, 'take', 'walks onto it and takes it', stand(name, level, x - 170, y), held('Right', ACT - 0.3, ACT + 1), [dict(id=o.get('Id'), box=[x - 30, y - 110, w + 60, h + 110])])]


MAKERS = dict(pushable=pushable, crate=pushable, creature=creature, climbable=climbable, rope=rope, water=water, grass=grass, pickup=pickup)


def make(name, kinds):
    level = playtest.load(name)
    out = []
    for o in level.get('WorldObjects', []):
        if o.get('kind') in kinds and o['kind'] in MAKERS and (o.get('Id') or o['kind'] != 'creature'):
            out += MAKERS[o['kind']](name, level, o)
    if 'trigger' in kinds:
        for k, t in enumerate(level.get('Triggers', [])):
            out += trigger(name, level, t, k)
    inside = [t for t in level.get('Triggers', []) if t.get('OnEnter') and t['Size'][1] > 1000]
    for t in out:
        #--- Started past a threshold, he is remembered to have come through it.
        x = t['start'][0]
        t['remember'] += t.get('remember_more', []) + [g['OnEnter'] for g in inside if g['Position'][0] <= x <= g['Position'][0] + g['Size'][0]]
    return out


def picture(raw):
    return Image.fromarray(np.fromfile(raw, np.uint8).reshape(VIEW_H, VIEW_W, 4)[..., :3])


def read(png):
    cam = [float(v) for v in open(png + '.camera').read().split()]
    bodies = {}
    for line in open(png + '.bodies', encoding='utf-8').read().splitlines():
        id_, r = line.rsplit('\t', 1)
        bodies.setdefault(id_, [float(v) for v in r.split()])
    return cam, bodies


def screen(box, cam, k):
    """A world box in a shot's pixels."""
    vx, vy, zoom = cam
    x, y, w, h = box[0] - vx, box[1] - vy, box[2], box[3]
    cx, cy = VIEW_W / 2, VIEW_H / 2
    x, y = cx + (x - cx) * zoom, cy + (y - cy) * zoom
    return [x * k, y * k, w * zoom * k, h * zoom * k]


def crop(im, box, dx=0, dy=0):
    x, y, w, h = (int(round(v)) for v in box)
    out = np.zeros((h, w, 3), np.int16)
    seen = np.zeros((h, w), bool)
    x, y = x + dx, y + dy
    x0, y0, x1, y1 = max(0, x), max(0, y), min(im.shape[1], x + w), min(im.shape[0], y + h)
    if x1 > x0 and y1 > y0:
        out[y0 - y:y1 - y, x0 - x:x1 - x] = im[y0:y1, x0:x1]
        seen[y0 - y:y1 - y, x0 - x:x1 - x] = True
    return out, seen


def solid_of(o, box, size):
    """Where a body's own picture is solid inside its box, at a size in pixels: so the land seen through it is not counted as its own."""
    if not o or not o.get('TextureName'):
        return None
    try:
        im = Image.open(entities.pictures.path(o['TextureName'])).convert('RGBA')
    except Exception:
        return None
    s = float(o.get('Scale', 1) or 1)
    px, py = o['Position']
    x, y, w, h = ((box[0] - px) / s, (box[1] - py) / s, box[2] / s, box[3] / s)
    if o.get('FlipX'):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    at, wheel = o.get('WheelAt'), entities.picture_size(o['Wheel']) if isinstance(o.get('Wheel'), str) else None
    if at and wheel:
        #--- Its wheels are drawn over it by the game: theirs is the picture that should turn.
        disc = Image.new('L', im.size)
        for wx, wy in zip(at[::2], at[1::2]):
            ImageDraw.Draw(disc).ellipse([wx - wheel[0] / 2, wy - wheel[1] / 2, wx + wheel[0] / 2, wy + wheel[1] / 2], fill=255)
        im = Image.merge('RGBA', (*im.split()[:3], disc))
    return np.asarray(im.crop((int(x), int(y), int(x + w), int(y + h))).resize(size).split()[3]) > 200


def measure(t, watch, shots):
    """How a watched body fared: px gone, and the most its own picture changed from one shot to the next, at rest and acted on."""
    rest, act, went, seen_in = [], [], 0.0, 0
    first = None
    for i in range(len(shots) - 1):
        #--- What only lives is held against how it first stood: a breath is too slow to show from one shot to the next.
        (a, ca, ba), (b, cb, bb) = shots[0 if watch.get('lives') else i], shots[i + 1]
        k = a.shape[1] / VIEW_W
        pa = watch['box'] if watch.get('fixed') else ba.get(watch['id']) or watch['box']
        pb = watch['box'] if watch.get('fixed') else bb.get(watch['id']) or watch['box']
        if not pa or not pb:
            continue
        if watch.get('depth', 1) != 1:
            #--- Drawn slid toward the view's middle for its depth, as the game does it.
            pa, pb = ([q[0] * watch['depth'] + (c[0] + VIEW_W / 2) * (1 - watch['depth'])] + q[1:] for q, c in ((pa, ca), (pb, cb)))
        first = first or pa
        went = max(went, abs(pb[0] - first[0]) + abs(pb[1] - first[1]))
        #--- A creature's body is less than its picture: looked at a little wider.
        grow = 0.25 if watch.get('picture') is None and watch['id'] in ba else 0.0
        wide = lambda r: [r[0] - r[2] * grow, r[1] - r[3] * grow * 2, r[2] * (1 + 2 * grow), r[3] * (1 + 2 * grow)]
        sa, sb = screen(wide(pa), ca, k), screen(wide(pb), cb, k)
        sb[2:] = sa[2:]
        ia, ma = crop(a, sa)
        best = None
        keep = ma.copy()
        if watch['id'] != 'him':
            for boxes, cam, at in ((ba, ca, sa), (bb, cb, sb)):
                if 'him' in boxes:
                    hx, hy, hw, hh = screen(boxes['him'], cam, k)
                    x0, x1 = int(hx - at[0] - 34 * k), int(hx - at[0] + hw + 34 * k)
                    keep[:, max(0, x0):max(0, x1)] = False
        solid = solid_of(watch.get('picture'), pa, (ia.shape[1], ia.shape[0]))
        if solid is not None:
            keep &= solid
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-1, 0, 1):
                ib, mb = crop(b, sb, dx, dy)
                m = keep & mb
                n = int(m.sum())
                if n < 200:
                    continue
                share = float((np.abs(ia - ib).max(2) > (LIVES if watch.get('lives') else CHANGED))[m].mean())
                best = share if best is None else min(best, share)
        if best is None:
            continue
        seen_in += 1
        (rest if bb['clock'][0] < ACT else act).append(best)
    if len(act) < 3:
        return dict(id=watch['id'], verdict='MISSED', went=went, rest=0, act=0, shots=seen_in)
    top, still = float(np.mean(sorted(act)[-4:])), float(np.mean(rest)) if rest else 0.0
    #--- Thin things (a rope, a lever's arm) change little of their box: then it is against rest. A beast at rest that breathes and flicks is alive.
    #--- What hangs says it by where it goes; what is pushed, only by its own picture.
    verdict = 'MOVES' if top > 0.02 or (top > 0.006 and top > 4 * still) or (watch.get('lives') and still > 0.008) or (went > 4 and watch.get('sways')) else 'RIGID' if went > 12 else 'STILL'
    return dict(id=watch['id'], verdict=verdict, went=round(went), rest=round(float(np.mean(rest)) * 100, 1) if rest else 0, act=round(top * 100, 1), shots=seen_in)


def sheet(t, files, shots, out):
    """Twelve of the shots, each cut round the watched bodies and him as they stood at the first act, his strip read left to right."""
    k = shots[0][0].shape[1] / VIEW_W
    W, H, cells = 700, 430, []
    for i in np.linspace(2, len(files) - 1, 12).astype(int):
        im = picture(files[i])
        _, cam, bodies = shots[i]
        him = screen(bodies.get('him', [0, 0, 0, 0]), cam, k)
        cx, cy = him[0] + him[2] / 2, him[1] + him[3] / 2
        near = t['watch'][0]
        box = bodies.get(near['id']) or near['box']
        #--- Both in the frame when they are near enough; else him.
        if box and abs(box[0] + box[2] / 2 - bodies['him'][0]) < 560:
            s = screen(box, cam, k)
            cx, cy = (cx + s[0] + s[2] / 2) / 2, (cy + s[1] + s[3] / 2) / 2
        x = min(max(0, cx - W * k / 2), im.width - W * k)
        y = min(max(0, cy - H * k * 0.6), im.height - H * k)
        cell = im.crop((int(x), int(y), int(x + W * k), int(y + H * k))).resize((560, 344))
        ImageDraw.Draw(cell).text((6, 4), '%.2f s' % (bodies['clock'][0] - ACT), fill='red')
        cells.append(cell)
    page = Image.new('RGB', (560 * 4, 344 * 3))
    for i, c in enumerate(cells):
        page.paste(c, (i % 4 * 560, i // 4 * 344))
    page.save(out, quality=85)


def run(t, exe, out):
    folder = os.path.join(out, 'frames', t['key'])
    os.makedirs(folder)
    png = os.path.join(folder, 's.raw')
    trace = os.path.join(folder, 'trace.txt')
    step = t.get('step', STEP)
    base = ['--level', t['level'], '--start', '%d,%d' % tuple(t['start']), '--seconds', '%.2f' % max(t['seconds'], FIRST + step * SHOTS + 0.8), '--seed', str(playtest.SEED), '--life', '100']
    if t['remember']:
        base += ['--remember', ','.join(dict.fromkeys(t['remember']))]
    if t.get('carry'):
        base += ['--carry', t['carry']]
    if t['steps']:
        base += ['--script', playtest.script_text(t['steps'])]
    args = base + ['--hidden', '--turbo', str(TURBO), '--trace', trace, '--shot', png, '--shot-at', str(FIRST), '--shots', str(SHOTS), '--shot-step', str(step)]
    p = subprocess.Popen([exe] + args, cwd=playtest.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(90)
    except subprocess.TimeoutExpired:
        p.kill()
    files = sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.raw'))
    shots = []
    for f in files:
        im = picture(f)
        shots.append((np.asarray(im.filter(ImageFilter.GaussianBlur(1.2 * im.width / VIEW_W))).astype(np.int16), *read(f)))
    lines = open(trace, encoding='utf-8', errors='replace').read().splitlines() if os.path.exists(trace) else []
    notes = [l.strip() for l in lines if 'UNPLANNED FALL' in l or 'player dies' in l]
    results = [measure(t, w, shots) for w in t['watch']] if len(shots) > 4 else [dict(id=w['id'], verdict='MISSED', went=0, rest=0, act=0, shots=0) for w in t['watch']]
    if len(shots) > 4 and t['watch']:
        sheet(t, files, shots, os.path.join(out, 'sheets', t['key'] + '.jpg'))
    for f in files:
        for g in (f, f + '.camera', f + '.bodies'):
            os.remove(g)
    return dict(t, results=results, notes=notes, play=playtest.shown(exe, base))


def report(results, out, started, exe):
    order = ['STILL', 'RIGID', 'MISSED', 'MOVES']
    rows = [(order.index(r['verdict']), t, r) for t in results for r in t['results']]
    rows.sort(key=lambda r: (r[0], r[1]['key']))
    count = {v: sum(1 for r in rows if r[2]['verdict'] == v) for v in order}
    md = ['# Moves %s' % started.strftime('%Y-%m-%d %H:%M'), '',
          '%d tests, %d watched: %s, in %.0f s.%s' % (len(results), len(rows), ', '.join('%d %s' % (count[v], v) for v in order), (datetime.datetime.now() - started).total_seconds(),
                                                    ' **STALE: the exe is older than the code.**' if playtest.stale(exe) else ''), '',
          'Change is the share of its own picture that differs from one shot to the next: at rest, then acted on.', '',
          '| verdict | sheet | what he does | watched | went px | rest % | act % | |', '|---|---|---|---|---|---|---|---|']
    for _, t, r in rows:
        md.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (r['verdict'], t['key'], t['what'], r['id'], round(r['went']), r['rest'], r['act'], '; '.join(t['notes'])[:90]))
    empty = [t for t in results if not t['watch']]
    if empty:
        md += ['', '## Nothing listens near', ''] + ['- %s: %s' % (t['key'], t['what']) for t in empty]
    md += ['', '## Play', ''] + ['- %s: `%s`' % (t['key'], t['play']) for t in results]
    open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    json.dump(results, open(os.path.join(out, 'results.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(md[2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--levels', required=True)
    ap.add_argument('--kinds', default=KINDS)
    ap.add_argument('--only', help='only tests whose key contains this text; several by comma')
    ap.add_argument('--jobs', type=int, default=5)
    ap.add_argument('--exe', default=playtest.EXE)
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    tests = [t for name in a.levels.split(',') for t in make(name, a.kinds.split(','))]
    if a.only:
        tests = [t for t in tests if any(s in t['key'] for s in a.only.split(','))]
    if a.list:
        for t in tests:
            print(t['key'], '|', t['what'], '|', [w['id'] for w in t['watch']])
        return
    started = datetime.datetime.now()
    out = os.path.join(playtest.OUT, 'moves-' + started.strftime('%Y%m%d-%H%M%S'))
    os.makedirs(os.path.join(out, 'sheets'))
    #--- Each game holds about 3 GB: more than six at once and the machine chokes.
    with concurrent.futures.ProcessPoolExecutor(min(a.jobs, 6)) as pool:
        results = list(pool.map(run, tests, [a.exe] * len(tests), [out] * len(tests)))
    report(results, out, started, a.exe)
    print(os.path.join(out, 'REPORT.md'))


if __name__ == '__main__':
    main()
