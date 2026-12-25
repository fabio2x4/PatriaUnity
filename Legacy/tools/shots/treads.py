"""Finds treads split off the line he walks, and drawings sunk deep under a tread's near half (2026-12-11, Fabio, L3 7572: "terrains
connecting bad, breaking a gray rock, showing square junctions").

py tools/shots/treads.py [L1 L2 ...] [--sink 26]

  SPLIT  a tread's far half (behind him) and near half (in front of him) must part along his walk line. playita.tread() cut them along a
         line in world x on a card in its own pixels, so every L3 beach tread was split flat at its first point's height: the near half
         rose over the props behind his line in a square block, and hid ground tops that sat above the line.
  SUNK   a drawing standing on the ground (not a tread, not Tall) whose ink runs more than --sink px under the walk line where a near half
         is drawn over it: the near half cuts it along his line, a ruled edge across a rock or a bush.
Prints one line a fault: chapter, world x, what, Id, and how far. Exit status 1 when any is found. Shoot each (sweep.py --at x).
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LEVELS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels')
#--- A split this far off his line over this many columns is a fault; less is the pen's own wobble at the cut.
OFF, RUN = 10, 24

#--- Sunk on purpose, by Id, each with why (seen in shots 2026-12-11): never listed.
ALLOWED = {
    'palm on the road 1': "L1: its foot behind the road's white lip, the lip a ridge it stands back of",
    'chamber roots 0 drawn': 'L4: roots hang down the chamber wall past the floor line',
    'flood cart': 'L7: the broken cart lies in the flood channel, wheel down in the water',
}

_alpha = {}


def alpha(name):
    if name not in _alpha:
        try:
            _alpha[name] = np.asarray(Image.open(pictures.path(name)).convert('RGBA'))[..., 3] > 40
        except Exception:
            _alpha[name] = None
    return _alpha[name]


def segments(level):
    """Every walk line's segments in world terms, steep ones too."""
    out = []
    for o in level['WorldObjects']:
        if o.get('kind') != 'sloped' or 'HiddenUntil' in o:
            continue
        s, (px, py) = o.get('Scale', 1) or 1, o['Position']
        for surf in o.get('Surfaces', []):
            v = [(px + x * s, py + y * s) for x, y in surf['Vertices']]
            for (ax, ay), (bx, by) in zip(v, v[1:]):
                if abs(bx - ax) >= 1:
                    out.append((ax, ay, bx, by) if ax < bx else (bx, by, ax, ay))
    return out


def lines_at(segs, x):
    return [ay + (by - ay) * (x - ax) / (bx - ax) for ax, ay, bx, by in segs if ax <= x <= bx]


def runs(mask):
    """(start, end) of each run of True."""
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        elif not m and start is not None:
            out.append((start, i))
            start = None
    return out


def splits(level, segs):
    found = []
    objs = level['WorldObjects']
    nears = {o['TextureName']: o for o in objs if o.get('kind') == 'still' and str(o.get('TextureName', '')).endswith('NEAR')}
    for o in objs:
        tex = str(o.get('TextureName', ''))
        if not (o.get('Tread') and tex.endswith('FAR')):
            continue
        far, near = alpha(tex), alpha(tex[:-3] + 'NEAR')
        if far is None or near is None or far.shape != near.shape or o.get('Scale', 1) != 1 or o.get('FlipX'):
            continue
        x0, y0 = o['Position']
        h, w = far.shape
        off = np.zeros(w, bool)
        worst = 0.0
        for u in range(w):
            fy = np.nonzero(far[:, u])[0]
            ny = np.nonzero(near[:, u])[0]
            if not len(fy) or not len(ny):
                continue
            cut = (fy.max() + 1 + ny.min()) / 2 + y0
            ls = lines_at(segs, x0 + u)
            if not ls:
                continue
            d = min(abs(cut - y) for y in ls)
            if d > OFF:
                off[u] = True
                worst = max(worst, d)
        for a, b in runs(off):
            if b - a >= RUN:
                found.append((int(x0 + (a + b) / 2), 'SPLIT', tex, o.get('Id'), f'{b - a} px wide, up to {worst:.0f} px off his line'))
    return found


def sunk(level, segs, depth):
    """Ink of a standing drawing under the walk line where a tread's near half lies over it."""
    found = []
    objs = level['WorldObjects']
    near_halves = []
    for o in objs:
        tex = str(o.get('TextureName', ''))
        if o.get('kind') == 'still' and tex.endswith('NEAR') and o.get('Scale', 1) == 1:
            a = alpha(tex)
            if a is not None:
                near_halves.append((o['Position'][0], o['Position'][1], a))
    for o in objs:
        tex = str(o.get('TextureName', ''))
        if o.get('kind') != 'still' or o.get('Tread') or o.get('Tall') or tex.endswith(('FAR', 'NEAR')) or o.get('Depth', 1) not in (1, None):
            continue
        if o.get('Inside') or o.get('Outside') or 'Position' not in o or o.get('Id') in ALLOWED:
            continue
        a = alpha(tex)
        if a is None:
            continue
        s = float(o.get('Scale', 1) or 1)
        px, py = o['Position']
        h, w = a.shape
        deep = []
        for u in range(0, int(w * s), 2):
            col = a[:, min(w - 1, int(u / s))]
            if o.get('FlipX'):
                col = a[:, w - 1 - min(w - 1, int(u / s))]
            ys = np.nonzero(col)[0]
            if not len(ys):
                continue
            x, bottom = px + u, py + (ys.max() + 1) * s
            ls = [y for y in lines_at(segs, x) if y < bottom]
            if not ls:
                continue
            line = max(ls)
            under = bottom - line
            if under <= depth:
                continue
            #--- Only where a near half is drawn over that ink.
            covered = False
            for nx, ny, na in near_halves:
                c, r = int(x - nx), int(line + 4 - ny)
                if 0 <= c < na.shape[1] and 0 <= r < na.shape[0] and na[r:r + int(under) - 4, c].any():
                    covered = True
                    break
            if covered:
                deep.append((x, under))
        #--- A thing standing: most of it over the line. Vaults, undersides, stains and roots under the line are drawn to be there.
        if len(deep) >= 6 and max(d[1] for d in deep) < 0.45 * h * s and h * s <= 420:
            xs = [d[0] for d in deep]
            found.append((int(np.mean(xs)), 'SUNK', tex, o.get('Id'), f'{max(d[1] for d in deep):.0f} px under his line over {max(xs) - min(xs) + 2:.0f} px'))
    return found


def check(name, depth):
    level = json.load(open(os.path.join(LEVELS, name + '.json'), encoding='utf-8-sig'))
    segs = segments(level)
    return sorted(splits(level, segs) + sunk(level, segs, depth))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('levels', nargs='*')
    ap.add_argument('--sink', type=float, default=26)
    a = ap.parse_args()
    names = a.levels or [f'L{k}' for k in range(1, 17)]
    total = 0
    for name in names:
        if not os.path.exists(os.path.join(LEVELS, name + '.json')):
            continue
        found = check(name, a.sink)
        for x, what, tex, id_, how in found:
            print(f'{name} {x:6d} {what} {tex} "{id_}": {how}')
        print(f'{name}: {len(found)}', flush=True)
        total += len(found)
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
