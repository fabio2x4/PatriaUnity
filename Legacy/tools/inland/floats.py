"""Finds L3's drawings (or another level's, named as the argument) whose foot shows above the ground: each is slid through every view it is on screen in, as the engine draws it.

Behind and in front, a depth prop slides against the ground as the view moves (DepthProp.Apparent), and the view
kept the ground mid-screen above y 384 when these levels were laid out (AUTHORED; see reframe), so a foot hidden when centred can come out over a dip.
Prints the worst rise per drawing. Imported by plant.py to place them so it never happens.
"""
import json
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')) + '/'
LEVEL = ROOT + 'PMGuanabo2x4/Content/Levels/L3.json'
IMAGES = ROOT + 'PMGuanabo2x4/Content/Images/'
DRAWINGS = ('Palm02', 'Palm03', 'Palm04', 'Palm05', 'Palm06', 'Tree01', 'Stump01', 'Chip01', 'Dorado01', 'BP050BOULDERPA', 'BP051BOULDERPB',
            'BP047FOOTMIDA', 'BP047FOOTMIDABROWN', 'BP047FOOTMIDACRIMSON', 'BP048FOOTLINEA', 'BP048FOOTLINEABROWN', 'BP048FOOTLINEACRIMSON',
            'BP049FOOTLINEB', 'BP049FOOTLINEBBROWN', 'BP049FOOTLINEBCRIMSON', 'BP090CEIBA', 'BP091YAGRUMA', 'BP091YAGRUMAGRIS', 'BP093CANASBACK',
            'BP141GUASIMA', 'BP143PLATANOBACK', 'BP144MANGO', 'BP148SIERRA', 'BP164SIERRAEND', 'BP235ALMACIGO', 'BP240GUAYACAN', 'BP241CARDON',
            'BP242CARDONB', 'BP244TUNA', 'BP246CANA', 'BP247BAYAHONDA', 'BP248UVA', 'BP259STAKES')
HALF_VIEW = 683
TREAD = 10      # the far half of a tread stands this far above the line, and covers what is behind it
AUTHORED = 384  # where his feet sat in the view these levels were laid out for: every placement here is worked out in that framing
FEET = 640      # where they sit now (Level.FeetLine); reframe() carries a level from the one to the other as it is written


def sizes():
    out = {}
    for name in DRAWINGS:
        a = Image.open(pictures.path(name)).getchannel('A')
        w, h = a.size
        band = a.crop((0, int(h * 0.94), w, h)).point(lambda v: 255 if v > 100 else 0)
        cols = [x for x in range(w) if band.crop((x, 0, x + 1, band.height)).getbbox()]
        foot = (min(cols) + max(cols)) / 2 if cols and name[:4] in ('Palm', 'Tree') else w / 2
        spread = (max(cols) - min(cols)) / 2 if cols else w / 4
        out[name] = (w, h, foot, min(spread, w * 0.2))
    return out


class Ground:
    """The top of the ground at any x: traced lines, else the bottom of the view over water (nothing stands in the sea), else the nearest ground."""

    def __init__(self, level):
        self.segs = []
        self.water = []
        for o in level['WorldObjects']:
            if o['kind'] == 'water':
                x, y = o['Position']
                self.water.append((x, x + o['Size'][0], y))
            #--- A surface drawn by nothing (a ...CLEAR picture, the church's sill) is not ground any foot is seen against.
            if o['kind'] != 'sloped' or o.get('TextureName', '').endswith('CLEAR'):
                continue
            s = o.get('Scale', 1) or 1
            px, py = o['Position']
            for surf in o['Surfaces']:
                v = [(px + x * s, py + y * s) for x, y in surf['Vertices']]
                for (ax, ay), (bx, by) in zip(v, v[1:]):
                    if abs(bx - ax) < 1 or abs(by - ay) / abs(bx - ax) > 1.2:
                        continue
                    if ax > bx:
                        ax, ay, bx, by = bx, by, ax, ay
                    self.segs.append((ax, ay, bx, by, o.get('Id')))
        self.cache = {}

    def exact(self, x):
        best = None
        for ax, ay, bx, by, owner in self.segs:
            if ax <= x <= bx:
                y = ay + (by - ay) * (x - ax) / (bx - ax)
                if best is None or y < best[0]:
                    best = (y, owner)
        return best

    def __call__(self, x):
        x = int(round(x / 10.0)) * 10
        if x not in self.cache:
            g = self.exact(x)
            if g is None:
                for a, b, y in self.water:
                    if a <= x <= b:
                        g = (900.0, None)
            if g is None:
                for step in range(10, 1200, 20):
                    g = self.exact(x - step) or self.exact(x + step)
                    if g:
                        break
            self.cache[x] = g[0] if g else 640.0
        return self.cache[x]


def view_y(ground, centre, feet=AUTHORED):
    return min(0.0, ground(centre) - feet)


def worst_rise(ground, size, x, y, scale, depth, flip, feet=AUTHORED):
    """How far the foot shows above the ground in the worst view it is seen in, and that view's centre."""
    w, h, foot, spread = size
    foot = (w - foot) if flip else foot
    base = y + h * scale
    worst, at = -9999.0, None
    centre = x + w * scale / 2
    reach = (HALF_VIEW + w * scale) / max(0.05, abs(1 - depth)) if depth != 1 else 0
    for k in range(-60, 61):
        c_x = centre + reach * k / 60.0 if depth != 1 else centre
        fx = x + foot * scale + (c_x - centre) * (1 - depth)
        if abs(fx - c_x) > HALF_VIEW:
            continue
        cy = view_y(ground, c_x, feet)
        under = max(ground(fx - spread * scale), ground(fx), ground(fx + spread * scale))
        if depth > 1:
            rise = 768 - (base - depth * cy)
        else:
            rise = (under - TREAD - cy) - (base - depth * cy)
        if rise > worst:
            worst, at = rise, c_x
        if depth == 1:
            break
    return worst, at


def lift(g):
    """How much higher the view stands over ground at g now than it did when the level was laid out: 0 on low ground, 256 on high."""
    return min(0.0, g - AUTHORED) - min(0.0, g - FEET)


_SIZES = {}


def _size(name):
    if name not in _SIZES:
        try:
            _SIZES[name] = Image.open(pictures.path(name)).size
        except OSError:
            _SIZES[name] = None
    return _SIZES[name]


_FEET = None


def _feet():
    """The measured feet of the drawings this file knows, read once."""
    global _FEET
    if _FEET is None:
        _FEET = sizes()
    return _FEET


def reframe(level):
    """Carries a level laid out for feet at AUTHORED to feet at FEET (Fabio, 2026-11-12: the view over him, not under), once: its
    Framing says it is done. Everything at a depth slides against the ground by where the view stands, so each is moved to keep
    what it had: a thing behind or standing in front keeps its place against his line, and a foot that never showed still does not;
    a thing hung into the top of the frame keeps its place against the frame. Returns how many it moved."""
    if level.get('Framing') == FEET:
        return 0
    ground, moved = Ground(level), 0
    for o in level['WorldObjects']:
        d = o.get('Depth') or 1.0
        if o.get('kind') == 'creature':
            for st in o.get('Stations') or []:
                sd = st.get('Depth') or 0
                if sd and sd != 1 and st.get('Y') is not None:
                    st['Y'] = round(st['Y'] + (1 - sd) * lift(ground(st.get('Anchor') or st['X'])))
                    moved += 1
            if d != 1:
                dy = (1 - d) * lift(ground(o['Position'][0]))
                o['Position'] = [o['Position'][0], int(round(o['Position'][1] + dy))]
                moved += dy != 0
            continue
        if o.get('kind') not in ('still', 'falls', 'mist') or d == 1 or o.get('Tread') or (o.get('Tall') and not o.get('Foot')):
            continue
        x, y = o['Position']
        s = o.get('Scale', 1) or 1
        size = _size(o.get('Foot') or o.get('TextureName') or '') if o.get('kind') == 'still' else tuple(o.get('Size') or (0, 0))
        w, h = size or (0, 0)
        centre = x + w * s / 2
        up = lift(ground(centre))
        if d > 1:
            #--- Hung from the frame's top it keeps its place in the frame; standing in front, its place against his line.
            #--- (A palm in front runs from over the frame to under it: that one stands.)
            at = y - d * view_y(ground, centre)
            hung = at < 40 and at + h * s < 748 and not o.get('Tall')
            dy = -d * up if hung else (1 - d) * up
        else:
            hung = False
            dy = (1 - d) * up
        if size and o.get('kind') == 'still' and not hung:
            #--- And no more of its foot shows from any view than did.
            name = o.get('Foot') if o.get('Tall') else o.get('TextureName')
            shape = _feet().get(name) or (w, h, w / 2, w * 0.2)
            was, _ = worst_rise(ground, shape, x, y, s, d, o.get('FlipX', False))
            now, _ = worst_rise(ground, shape, x, y + dy, s, d, o.get('FlipX', False), FEET)
            dy += max(0.0, now - max(0.0, was))
        if dy:
            o['Position'] = [x, int(round(y + dy))]
            moved += 1
    level['Framing'] = FEET
    return moved


def main(path=LEVEL):
    level = json.load(open(path, encoding='utf-8'))
    ground, sz = Ground(level), sizes()
    feet = FEET if level.get('Framing') == FEET else AUTHORED
    bad = 0
    for o in level['WorldObjects']:
        #--- A tall trunk runs past both edges of the view; only the foot it stands on can show.
        name = o.get('Foot') if o.get('Tall') else o.get('TextureName')
        if name not in DRAWINGS:
            continue
        d = o.get('Depth') or 1.0
        rise, at = worst_rise(ground, sz[name], o['Position'][0], o['Position'][1], o.get('Scale', 1), d, o.get('FlipX', False), feet)
        if rise > 2:
            bad += 1
            print(f"{o['Id']:18s} {name:9s} depth {d:<5g} foot shows {rise:5.0f}px, worst with him at {at:6.0f}")
    print(bad, 'drawings show their foot')


if __name__ == '__main__':
    import sys
    main(*sys.argv[1:2])
