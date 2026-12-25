"""Finds every join a level makes between two pictures and measures it, so no texture meets another in a hard line (2026-12-09, Fabio,
L12's railway land: "a hard line of shadow versus no shadow ... No texture should connect to other like that").

Two stills join where they stand at the same depth and scale, one's picture ending where the other's begins on screen (or overlapping it a
little), their rows overlapping. A join is read as the eye reads it: each side's band beside the line over a mid grey, blurred to its tone,
compared row by row where both sides are there. A seam is a join that steps more than its pictures do inside themselves; textures that
differ but share a tone read as one.

    py tools/ballpen/seams.py L12                 every join in a level
    py tools/ballpen/seams.py L12 --all           every join, the clean ones too
    py tools/ballpen/seams.py --pair A B [o]      A's picture and B's at o px along A (A's width when left out)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pen import blur

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
LEVELS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels')
#--- Each side's band beside the line is blurred on its own to its tone (the strokes are texture, the eye reads their density), then its
#--- column at the line compared with the other's, row by row, smoothed down the line. A picture split inside itself gives its own floor:
#--- a join steps no more than the picture does from one column to the next.
BAND, BLUR, ROWS = 24, 8, 25
#--- A join may overlap this share of a picture and still be a join; past it, one picture is laid over the other. Two pictures are one
#--- strip only where they share most of their rows at the line; a ground and the next piece's tread are two layers, not a join.
OVERLAP, SHARED = 0.12, 0.5

_cache, _floor = {}, {}


def picture(name):
    """Luminance over a mid grey and alpha, as floats."""
    if name not in _cache:
        path = pictures.place(name + '.png')
        if not os.path.exists(path):
            _cache[name] = None
        else:
            a = np.asarray(Image.open(path).convert('RGBA'), np.float32)
            al = a[..., 3] / 255
            lum = (a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)) * al + 128 * (1 - al)
            _cache[name] = (lum, al)
    return _cache[name]


def smooth(v, n):
    k = np.ones(n, np.float32) / n
    return np.convolve(np.pad(v, n // 2, mode='edge'), k, mode='valid')[:len(v)]


def step(L, R):
    """The tone step from the left picture's last column to the right one's first, row by row, where both are there: (steps, rows
    where either is)."""
    (ll, la), (rl, ra) = L, R
    lb, lw = blur((ll * la)[:, -BAND:], BLUR), blur(la[:, -BAND:], BLUR)
    rb, rw = blur((rl * ra)[:, :BAND], BLUR), blur(ra[:, :BAND], BLUR)
    lw, rw = lw[:, -4:].mean(1), rw[:, :4].mean(1)
    lt, rt = lb[:, -4:].mean(1) / np.maximum(lw, 1e-3), rb[:, :4].mean(1) / np.maximum(rw, 1e-3)
    both = (lw > 0.5) & (rw > 0.5)
    return np.abs(smooth(lt, ROWS) - smooth(rt, ROWS))[both], int(((lw > 0.5) | (rw > 0.5)).sum())


def floor(name):
    """How far the picture's own tone steps from one column to the next: the 90th percentile of its splits' mean steps."""
    if name not in _floor:
        lum, al = picture(name)
        means = []
        for c in range(BAND * 3, lum.shape[1] - BAND * 3, 53):
            d, _ = step((lum[:, :c], al[:, :c]), (lum[:, c:], al[:, c:]))
            if len(d) > 20:
                means.append(d.mean())
        _floor[name] = float(np.percentile(means, 90)) if means else 4.0
    return _floor[name]


def measure(left, right, at, dy=0):
    """The join of left's column `at` (its picture px) against right's column 0, right's rows dy below left's: (mean step, worst step,
    floor, rows compared), or None when they are not one strip there."""
    L, R = picture(left), picture(right)
    if L is None or R is None:
        return None
    (ll, la), (rl, ra) = L, R
    at = int(round(at))
    if at < BAND or rl.shape[1] < BAND:
        return None
    y0, y1 = max(0, dy), min(ll.shape[0], dy + rl.shape[0])
    if y1 - y0 < ROWS:
        return None
    d, either = step((ll[y0:y1, :at], la[y0:y1, :at]), (rl[y0 - dy:y1 - dy], ra[y0 - dy:y1 - dy]))
    if len(d) < ROWS or len(d) < SHARED * either:
        return None
    return float(d.mean()), float(d.max()), max(floor(left), floor(right)), len(d)


def joins(level):
    """Each join the level's stills make: (left Id, left texture, right Id, right texture, column of left, rows right is below left)."""
    doc = json.load(open(os.path.join(LEVELS, level + '.json'), encoding='utf-8-sig'))
    items = []
    for o in doc.get('WorldObjects', []):
        tex, pos = o.get('TextureName'), o.get('Position')
        if not tex or not pos or o.get('kind') in ('creature', 'pickup'):
            continue
        p = picture(tex)
        if p is None:
            continue
        items.append((o.get('Id', tex), tex, float(pos[0]), float(pos[1]), float(o.get('Depth') or 1.0), float(o.get('Scale') or 1.0), p[0].shape))
    out = []
    for a in items:
        for b in items:
            if a is b or a[4] != b[4] or a[5] != b[5] or a[5] != 1.0:
                continue
            wa = a[6][1]
            #--- On screen a depth prop slides `depth` as far as the view, so its pictures stand W / depth apart to meet.
            o = (b[2] - a[2]) * a[4]
            if not (wa * (1 - OVERLAP) <= o <= wa + 2):
                continue
            dy = int(round(b[3] - a[3]))
            if dy >= a[6][0] or -dy >= b[6][0]:
                continue
            out.append((a[0], a[1], b[0], b[1], min(o, wa), dy))
    return out


def report(level, every=False):
    bad = 0
    for la, ta, lb, tb, at, dy in joins(level):
        m = measure(ta, tb, at, dy)
        if m is None:
            continue
        mean, most, fl, n = m
        seam = mean > 1.25 * fl + 1.0
        bad += seam
        if seam or every:
            print(f'{"SEAM" if seam else "ok  "}  {la} ({ta}) | {lb} ({tb}) at {at:.0f}: steps {mean:.1f} (its pictures inside {fl:.1f}), '
                  f'{most:.1f} at worst, over {n} rows')
    print(f'{level}: {bad} seams')
    return bad


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--pair':
        a, b = args[1], args[2]
        at = float(args[3]) if len(args) > 3 else picture(a)[0].shape[1]
        print(measure(a, b, at))
    else:
        for lv in [x for x in args if not x.startswith('--')]:
            report(lv, '--all' in args)
