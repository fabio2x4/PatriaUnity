"""Finds every picture a chapter shows cut by its card: ink running into a card edge that is on screen with nothing over it.

py tools/shots/cuts.py [L1 L2 ...] [--step 100] [--all]

Each placement is slid through the views of the level as the engine draws it (floats.py: a depth prop slides against the ground, the view
stands over his feet at the ground under it), and every edge of its card that ink touches is looked at in each view: the edge is cut when
some of that ink is in the frame and the pixel just outside it is bare, no picture at the same depth or nearer drawn there. A run of
treads or ground joined to its neighbour is covered by it; the foot of a prop behind the line is covered by the ground in front.
Prints one line a cut: chapter, the view's centre x where most of it shows, the texture, Id and side. Exit status 1 when any is found.
Rigs, frame sheets, water, ropes and backdrops are not checked. Judge each in a shot (sweep.py --at x) before calling it a fault.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'inland'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import floats
import pictures

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LEVELS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels')
VIEW_W, VIEW_H = 1366, 768
INK = 96
#--- Kinds whose picture is a sheet of frames, a rig's parts or a tiled strip: what is on screen is not the card as laid.
SKIP_KINDS = {'creature', 'rope', 'climbable', 'water', 'grass', 'leaves', 'mist', 'emitter', 'trough', 'fence', 'thicket'}
#--- Fewer ink pixels than this shown on a cut edge in its worst view is a stray hair of ink, not a cut.
LEAST = 12

#--- Cut on purpose, by texture or Id and side, each with why: never listed.
ALLOWED = {
    ('BP791WEBCORNER', 'L'): 'a web in a corner is tied to the wall',
    ('BP791WEBCORNER', 'T'): 'and to the beam over it',
    ('BP1842WEBBEAM', 'T'): 'a web hung under a beam is tied to it',
    ('BP793GREATWEB', 'T'): 'the great web is tied into the arch over the view',
    ('BP789CHURCHWALLLOW', 'L'): "the church's east wall: its face, the nave's end",
    ('BP809CHURCHWALLHIGH', 'L'): "the church's east wall over the tower door: its face",
    #--- Seen in the 2026-12-11 sweep: the ink at these edges is the drawing's own contour, whole on screen.
    ('BP760SHUTTER', 'L'): "the shutter's frame is its card",
    ('BP760SHUTTER', 'R'): "the shutter's frame is its card",
    ('BP715BOCOY', 'B'): "the hogshead's outline touches its foot",
    ('BP139RAILTOP', 'B'): 'a rail is its card',
    ('BP460CLIFF', 'R'): "the bank cliff's face, outlined down to the water",
    ('BP803AZOTEA', 'R'): "the sacristy's east corner is drawn on its edge",
    ('BP803AZOTEA', 'T'): "the sacristy's flat roof, its moulding the card's top",
}

#--- A drawing's Bleed in art/ballpen.json names the sides it runs off on purpose (build.py keeps them): never listed either.
BLEED = {e['Name']: e['Bleed'] for e in json.load(open(os.path.join(ROOT, 'art', 'ballpen.json'), encoding='utf-8'))['Drawings'] if e.get('Bleed')}

alphas = {}


def alpha(name):
    if name not in alphas:
        try:
            a = np.asarray(Image.open(pictures.path(name)).convert('RGBA'))[..., 3]
        except Exception:
            a = None
        alphas[name] = a
    return alphas[name]


class Placed:
    def __init__(self, o):
        self.o = o
        self.id = o.get('Id') or o.get('TextureName')
        self.tex = o['TextureName']
        self.a = alpha(self.tex)
        self.s = float(o.get('Scale', 1) or 1)
        self.flip = bool(o.get('FlipX'))
        d = o.get('Depth')
        self.depth = float(d) if d not in (None, 0) else 1.0
        self.x, self.y = (float(v) for v in o['Position'])
        h, w = self.a.shape
        self.w, self.h = w * self.s, h * self.s

    def screen(self, vx, vy):
        """The card's top left on screen in the view whose top left is (vx, vy): seen square on when the view is centred on it."""
        c = vx + VIEW_W / 2
        return self.x + (c - (self.x + self.w / 2)) * (1 - self.depth) - vx, self.y - self.depth * vy

    def ink_at(self, sx, sy, vx, vy):
        """True where its ink is at screen points (arrays)."""
        ox, oy = self.screen(vx, vy)
        u = ((sx - ox) / self.s).astype(int)
        v = ((sy - oy) / self.s).astype(int)
        h, w = self.a.shape
        inside = (u >= 0) & (u < w) & (v >= 0) & (v < h)
        out = np.zeros(sx.shape, bool)
        if inside.any():
            uu = u[inside]
            if self.flip:
                uu = w - 1 - uu
            out[inside] = self.a[v[inside], uu] > 40
        return out

    def edges(self):
        """Each side whose ink the card cuts: (side, the inked points along it in card pixels, the outward step)."""
        a = self.a
        h, w = a.shape
        cols = {'L': a[:, 0], 'R': a[:, -1]}
        if self.flip:
            cols = {'L': a[:, -1], 'R': a[:, 0]}
        out = []
        for side, v in cols.items():
            ys = np.nonzero(v > INK)[0]
            if len(ys) >= 2:
                x = 0 if side == 'L' else w - 1
                out.append((side, np.full(len(ys), x), ys, (-1, 0) if side == 'L' else (1, 0)))
        for side, row, y in (('T', a[0, :], 0), ('B', a[-1, :], h - 1)):
            xs = np.nonzero(row > INK)[0]
            if len(xs) >= 2:
                if self.flip:
                    xs = w - 1 - xs
                out.append((side, xs, np.full(len(xs), y), (0, -1) if side == 'T' else (0, 1)))
        return out


class Sheet(Placed):
    """A body of water as a solid card over its rectangle, on the line he walks."""

    def __init__(self, o):
        self.o, self.id, self.tex = o, o.get('Id'), None
        self.x, self.y = (float(v) for v in o['Position'])
        self.w, self.h = (float(v) for v in o['Size'])
        self.s, self.flip, self.depth = 1.0, False, 1.0
        self.a = np.full((max(1, int(self.h)), max(1, int(self.w))), 255, np.uint8)


def views(level, ground, step):
    """The view centres along the walk, from where the view first stops to where it last does."""
    xs = []
    for o in level['WorldObjects']:
        if o.get('kind') == 'sloped':
            s = o.get('Scale', 1) or 1
            xs += [o['Position'][0] + x * s for surf in o.get('Surfaces', []) for x, _ in surf['Vertices']]
    lo, hi = min(xs) + VIEW_W / 2, max(xs) - VIEW_W / 2
    return [float(c) for c in np.arange(lo, hi + 1, step)]


def load(name):
    level = json.load(open(os.path.join(LEVELS, name + '.json'), encoding='utf-8-sig'))
    placed = []
    for o in level['WorldObjects']:
        if not o.get('TextureName') or o.get('kind') in SKIP_KINDS or o.get('Frames') or 'Position' not in o:
            continue
        if alpha(o['TextureName']) is not None:
            placed.append(Placed(o))
    #--- Water covers what goes down into it, as a picture on the line would.
    for o in level['WorldObjects']:
        if o.get('kind') == 'water' and 'Size' in o:
            placed.append(Sheet(o))
    return level, floats.Ground(level), placed


def checked(p):
    """A Tall prop repeats its card up the view, a tread is cut along its line on purpose, a building's front is drawn only from one side of
    its door: none of them is looked at, though each covers what is behind it."""
    return not (p.o.get('Tall') or p.o.get('Tread') or p.o.get('Outside') or p.o.get('Inside') or p.tex.endswith(('FAR', 'NEAR')))


def view(ground, c):
    """The view's left and top when it is centred on c, his feet at the ground there (a shot's .camera says exactly)."""
    return c - VIEW_W / 2, floats.view_y(ground, c, floats.FEET)


def skipped(p, side):
    return (p.tex, side) in ALLOWED or (p.id, side) in ALLOWED or side in BLEED.get(p.tex, '')


def bare(p, edge, placed, vx, vy):
    """The screen points of an edge's ink, in the view whose top left is (vx, vy), with nothing drawn just outside them."""
    side, us, vs, (dx, dy) = edge
    ox, oy = p.screen(vx, vy)
    if ox > VIEW_W or ox + p.w < 0 or oy > VIEW_H or oy + p.h < 0:
        return None
    sx = ox + (us + 0.5) * p.s
    sy = oy + (vs + 0.5) * p.s
    on = (sx >= 0) & (sx < VIEW_W) & (sy >= 0) & (sy < VIEW_H)
    if on.sum() < LEAST:
        return None
    sx, sy = sx[on], sy[on]
    qx, qy = sx + dx * 3, sy + dy * 3
    covered = np.zeros(qx.shape, bool)
    for q in placed:
        if q is p or q.depth < p.depth - 0.005:
            continue
        qox, qoy = q.screen(vx, vy)
        if qox > qx.max() or qox + q.w < qx.min() or qoy > qy.max() or qoy + q.h < qy.min():
            continue
        covered |= q.ink_at(qx, qy, vx, vy)
        if covered.all():
            return None
    if (~covered).sum() < LEAST:
        return None
    return sx[~covered], sy[~covered]


def check(name, step):
    level, ground, placed = load(name)
    found = []
    centres = views(level, ground, step)
    for p in placed:
        if isinstance(p, Sheet) or not checked(p):
            continue
        for edge in p.edges():
            if skipped(p, edge[0]):
                continue
            worst, at = 0, None
            #--- A depth prop is on screen over a wider stretch of views than its card, sliding against them.
            for c in centres:
                b = bare(p, edge, placed, *view(ground, c))
                if b is not None and len(b[0]) > worst:
                    worst, at = len(b[0]), c
            if worst:
                found.append((name, int(at), p.tex, p.id, edge[0], worst, p.o.get('kind')))
    return found


def marks(name, c, camera=None):
    """Every cut in the view centred on c, or with its top left at camera (vx, vy): (texture, Id, side, xs, ys), for drawing over a shot."""
    level, ground, placed = load(name)
    vx, vy = camera or view(ground, c)
    out = []
    for p in placed:
        if not isinstance(p, Sheet) and checked(p):
            for edge in p.edges():
                if skipped(p, edge[0]):
                    continue
                b = bare(p, edge, placed, vx, vy)
                if b is not None:
                    out.append((p.tex, p.id, edge[0]) + b)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('levels', nargs='*')
    ap.add_argument('--step', type=int, default=100)
    a = ap.parse_args()
    names = a.levels or [f'L{k}' for k in range(1, 15)]
    total = 0
    for name in names:
        found = check(name, a.step)
        for lv, at, tex, id_, side, n, kind in sorted(found, key=lambda f: f[1]):
            print(f'{lv} {at:6d} {tex} "{id_}" {side} ({n} px, {kind})')
        print(f'{name}: {len(found)} cut', flush=True)
        total += len(found)
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
