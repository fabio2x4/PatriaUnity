"""The plane he walks has depth (Fabio, 2026-11-14 and 15: "I don't want the player walking on a thin 2D line ever"; Trine 2, Inside,
Limbo). The ground's top face runs well behind his line and in front of it, what lies on it is drawn in its projection
(tools/ballpen/oblique.py), and what stands behind it stands back from its far edge. Collision never moves: his line is where it was.

A chapter's plane is a list of (world x, far, near): how far the top face runs over his line and under it, eased between. Every piece of
ground a level script draws takes its TreadDepth from it (depth_in), with its walk line broken where the depth turns (walk_line).
"""
import numpy as np

import kit
from terrain import at as line_at

#--- The plane: deep enough for a building's foot drawn at the church front's slant (230 across for 110 up) from its far corner to its near.
FAR, NEAR = 70, 64
#--- The strip every tread was before: what the pictures behind were stood back from, and the depth across a slip of water.
STRIP = (22, 20)
#--- How much higher the backdrop's land layers are drawn, so the plane's far edge covers as much of their foot as the strip did.
LIFT = FAR - STRIP[0]


class Plane:
    def __init__(self, spans):
        self.spans = sorted(spans)
        self.xs = [s[0] for s in self.spans]

    def far(self, x):
        return float(np.interp(x, self.xs, [s[1] for s in self.spans]))

    def near(self, x):
        return float(np.interp(x, self.xs, [s[2] for s in self.spans]))

    def turns(self, x0, width):
        return [x for x in self.xs if x0 < x < x0 + width]

    def depth_in(self, x0, width=1600, line=None):
        """A piece's TreadDepth from x0: at its ends, wherever the plane's depth turns, and at the points of its line."""
        xs = sorted(set([x0, x0 + width] + self.turns(x0, width) + [x0 + x for x, _ in (line or [])]))
        return [[x - x0, round(self.far(x), 1), round(self.near(x), 1)] for x in xs]

    def walk_line(self, x0, line, width=1600):
        """A piece's walk line with a point wherever the plane's depth turns, so its TreadDepth turns there too."""
        xs = sorted(set([x for x, _ in line] + [x - x0 for x in self.turns(x0, width)]))
        return [[x, round(line_at(line, x), 2)] for x in xs]

    def deepen(self, plan):
        """Gives every piece of a ballpen plan the plane's depth, in place; returns the plan."""
        x, w = plan['X'], plan.get('Width', 1600)
        for p in plan['Pieces']:
            p['Line'] = self.walk_line(x, [list(v) for v in p['Line']], w)
            p['TreadDepth'] = self.depth_in(x, w, p['Line'])
            x += w
        return plan

    def stand_back(self, objects, x0, x1):
        """Whatever stands behind the plane between x0 and x1 (a house, a lamp, a procession) stands back from its far edge as it stood
        back from the strip's."""
        for o in objects:
            if o['kind'] not in ('still', 'creature') or not 0 < o.get('Depth', 1) < 1 or o.get('Species') in ('Flock',) and not o.get('Walks'):
                continue
            w = kit.size(o['TextureName'])[0] * o.get('Scale', 1) if o['kind'] == 'still' else 0
            mid = o['Position'][0] + w / 2
            if x0 <= mid <= x1:
                o['Position'][1] -= round(self.far(mid) - STRIP[0])


def lifted(layers, lift=LIFT, sky=0.12):
    """The backdrop's land layers drawn higher by lift; the sky and the grass at the bottom of the frame stay."""
    return [dict(l, Lift=lift) if l['Type'] == 'Top' and l['ScrollRate'] > sky else l for l in layers]
