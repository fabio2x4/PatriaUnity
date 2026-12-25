"""The two rain holes (Fabio, 2026-12-05): L21's cistern beat in the chapters that are under rain. He falls into a hole too deep to climb, the
rain fills it, and afloat he reaches a hanging line and climbs out over the east rim, as in L21 (tools/levels/l21_beats.py).

  L3, the sand hole   on the landing beach between the turned boat and the terrace ("Llueve grueso al arrancar... Más chubasco", 10 April);
                      a liana off the uva caleta on the east rim.
  L10, the mud hole   on the Sabana de Bio ("Lluvia recia... El alambre del telégrafo se revuelca en la tierra", 7 May); the broken
                      telegraph wire hanging from the pole on the east rim.

Each hole is drawn through the church's camera (lens.py), grounded at the rims so the beach's deep plane (70 over his line, 64 under)
meets the opening; the game draws the rising water through the same lens. The numbers below L21's are kept, measured from the east rim:
floor 430 under it, full water 138 under it, the line's end 48 under it, its pivot 32 inside the east wall.

Since 2026-12-06 (Fabio: the west side "looks like cut view of a 3D cube") the west side is a ramp, the plane running down it into the
hole as it runs down any slope, so nothing is cut open on that side; the east wall is as it was. The water stops at the ramp as it rises
(its Bank). The sand hole moved 3880 east, into the new beach (playita.py). Later that day (Fabio: the far wall's and east wall's tops
"natural, not a straight line") the sand hole's lips are crumbled, rain gullies bitten into the far one (Hole rough, ragged()); the mud
hole's too since 2026-12-07.

Pictures (art/ballpen/<Name>.json and sheet entries; change this and rerun it):
    <stem>          the pit: back wall, floor, east wall's inner face; the rims' top face stacked over it with the opening cut (<stem>RIMS)
    <stem>FRONT     the earth's near face, cut open where the pit is: drawn over him
    <stem>UNDER     the earth under the pieces each side, for the view sunk into the hole
    BP1408TELEGRAPHPOLE, BP1409WIRECORD   L10's pole and the wire as a rope draws it
    <stem>BEDn, MARKS, STONES, RIMMUD, RIMROCKS   the mud hole's further cards, stacked (2026-12-07); BP1516MUDHOLEHEAP the stones at its west join
    py tools/ballpen/rainholes.py
    py tools/ballpen/build.py BP1400SANDHOLE BP1402SANDHOLEFRONT BP1403SANDHOLEUNDER BP1404MUDHOLE BP1406MUDHOLEFRONT BP1407MUDHOLEUNDER BP1408TELEGRAPHPOLE BP1409WIRECORD BP1516MUDHOLEHEAP --register
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'levels'))
import plane as PL
from palmar import write, upsert, r1
from buildings import op
from lens import Lens

#--- L21's cistern, measured from the east wall's top: what was traced there holds here.
DEPTH, FULL_UNDER, END_UNDER, PIVOT_IN = 430, 138, 78, 60
INNER = 560
BOT = 1290
#--- The ramp eases in and out over this share of its length at each end; steepest in the middle at DEPTH / (ramp * (1 - EASE)).
EASE = 0.15


def ragged(rnd, n, gullies, swell=5.0, crumbs=1.4):
    """A crumbled lip's height over n points of its length, 0 at both ends: a slow swell, rain gullies bitten into it, crumbs."""
    u = np.linspace(0, 1, n)
    k = rnd.uniform(0, math.tau, 3)
    out = swell * (0.5 * np.sin(u * 7.3 + k[0]) + 0.3 * np.sin(u * 17.0 + k[1]) + 0.2 * np.sin(u * 31.0 + k[2])) + 1.2 * np.sin(u * 53.0 + k[1])
    for at, deep, wide in gullies:
        out -= deep * np.exp(-(((u - at) / wide) ** 2) * 2.0) * (1 + 0.25 * np.sin(u * 90 + at * 7))
    out += rnd.uniform(-crumbs, crumbs, n)
    taper = np.clip(np.minimum(u, 1 - u) / 0.12, 0, 1)
    return out * (taper * taper * (3 - 2 * taper))


class Hole:
    def __init__(self, stem, n, x0, x1, inner_x, rim, line, plane, pit_paper, seed, pivot_over=120, ramp=760, top_paper='ocre', rough=False,
                 breach=None, strata=None, ground=None):
        self.stem, self.n, self.x0, self.x1, self.X0, self.rim = stem, n, x0, x1, inner_x, rim
        self.line, self.plane, self.pit_paper, self.seed = line, plane, pit_paper, seed
        #--- ground: the plan of the plane in relief either side (plan_ground()), whose earth, top face and grass the hole's own go on in.
        self.ground = ground
        self.R, self.top_paper, self.rough = ramp, top_paper, rough
        #--- breach: the t of a broken notch in the far lip the rain comes in by, as a stream (PourPath); strata: coloured beds in the walls.
        self.breach, self.strata = breach, strata
        self.floor = rim + DEPTH
        self.full = rim + FULL_UNDER
        self.lens = Lens(inner_x, rim)
        self.SF, self.SN = self.lens.far_near(PL.FAR, PL.NEAR)
        self.VF = -DEPTH
        self.top = int(min(self.y(x) - self.plane.far(x) for x in range(x0, x1, 10))) - 30
        self.size = (x1 - x0, BOT - self.top)
        self.pivot = (inner_x + INNER - PIVOT_IN, rim - pivot_over)
        self.rope_length = pivot_over + END_UNDER
        #--- The far lip along his way (t) and the east lip into the depth (s), as heights over the rim; flat unless rough.
        self.far_ts = np.linspace(self.t_at(-3), INNER, 160)
        self.east_ss = np.linspace(self.SF, self.SN, 60)
        rnd = np.random.default_rng(seed + 7)
        if rough:
            pour = [] if breach is not None else [((self.pour_from()[2] - self.far_ts[0]) / (INNER - self.far_ts[0]), 30, 0.035)]
            self.far_v = ragged(rnd, len(self.far_ts), pour + [(0.22, 18, 0.05), (0.48, 24, 0.03), (0.86, 14, 0.06)], swell=9.0)
            self.east_v = ragged(rnd, len(self.east_ss), [(0.3, 22, 0.08), (0.7, 13, 0.06)], swell=5.0)
        else:
            self.far_v, self.east_v = np.zeros(len(self.far_ts)), np.zeros(len(self.east_ss))

    def lip_far(self, t):
        return float(np.interp(t, self.far_ts, self.far_v)) - (BREACH_DEEP * notch(t - self.breach) if self.breach is not None else 0.0)

    def lip_east(self, s):
        return float(np.interp(s, self.east_ss, self.east_v))

    def lip_ts(self):
        """The far lip's samples, close through the breach."""
        if self.breach is None:
            return list(self.far_ts)
        return sorted(set(float(t) for t in self.far_ts) | set(float(t) for t in np.arange(self.breach - BREACH_W[0] - 6, self.breach + BREACH_W[1] + 6, 3.0)))

    def far_lip(self, t0, t1, lift=0.0):
        """The far lip on the canvas, from t0 to t1."""
        return [self.P(self.SF, self.lip_far(t) + lift, t) for t in [t0] + [t for t in self.lip_ts() if t0 < t < t1] + [t1]]

    def east_lip(self, lift=0.0):
        """The east lip on the canvas, far to near."""
        return [self.P(s, self.lip_east(s) + lift, INNER) for s in self.east_ss]

    def y(self, x):
        return float(np.interp(x, [p[0] for p in self.line], [p[1] for p in self.line]))

    def v(self, t):
        """The ground's height over the rim at t: the ramp from -R to 0, the floor past it, the rim before it."""
        if t <= -self.R:
            return 0.0
        if t >= 0:
            return float(self.VF)
        u, e = (t + self.R) / self.R, EASE
        k = u * u / (2 * e * (1 - e)) if u < e else (u - e / 2) / (1 - e) if u <= 1 - e else 1 - (1 - u) ** 2 / (2 * e * (1 - e))
        return -DEPTH * k

    def ramp_ts(self, step=20):
        return list(np.arange(-self.R, 0, step)) + [0.0]

    def bank(self):
        """The ramp in world points, top to bed, for the water's Bank."""
        return [[round(self.X0 + t), round(self.rim - self.v(t), 1)] for t in self.ramp_ts(40)]

    def t_at(self, v):
        """Where on the ramp the ground stands at height v."""
        ts = np.linspace(-self.R, 0, 400)
        return float(np.interp(-v, [-self.v(t) for t in ts], ts))

    def P(self, s, v, t):
        x, y = self.lens.world(s, v, t)
        return r1([x - self.x0, y - self.top])

    def C(self, x, y):
        """A world point on the canvas."""
        return r1([x - self.x0, y - self.top])

    def quad_t(self, t, s0, s1, v0, v1, n=10):
        """A face across his way (t fixed), running into the depth."""
        return [self.P(s, v0, t) for s in np.linspace(s0, s1, n)] + [self.P(s1, v, t) for v in np.linspace(v0, v1, n)][1:] \
            + [self.P(s, v1, t) for s in np.linspace(s1, s0, n)][1:] + [self.P(s0, v, t) for v in np.linspace(v1, v0, n)][1:-1]

    def quad_s(self, s, t0, t1, v0, v1, n=10):
        """A face along his way (s fixed), flat to the view."""
        return [self.P(s, v0, t) for t in np.linspace(t0, t1, n)] + [self.P(s, v, t1) for v in np.linspace(v0, v1, n)][1:] \
            + [self.P(s, v1, t) for t in np.linspace(t1, t0, n)][1:] + [self.P(s, v, t0) for v in np.linspace(v1, v0, n)][1:-1]

    def quad_v(self, v, t0, t1, s0, s1, n=10):
        """A level face (the floor)."""
        return [self.P(s0, v, t) for t in np.linspace(t0, t1, n)] + [self.P(s, v, t1) for s in np.linspace(s0, s1, n)][1:] \
            + [self.P(s1, v, t) for t in np.linspace(t1, t0, n)][1:] + [self.P(s, v, t0) for s in np.linspace(s1, s0, n)][1:-1]

    def slant(self, s0, s1, v, t):
        a, b = self.P(s0, v, t), self.P(s1, v, t)
        return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1)

    def edges(self):
        """The plane's far and near edges across the canvas, on the canvas."""
        xs = np.arange(self.x0 - 12, self.x1 + 13, 8.0)
        far = [self.C(x, self.y(x) - self.plane.far(x)) for x in xs]
        near = [self.C(x, self.y(x) + self.plane.near(x)) for x in xs]
        return far, near

    def name(self, part=''):
        return f'BP{self.n + {"": 0, "RIMS": 1, "FRONT": 2, "UNDER": 3}[part]:04d}{self.stem}{part}'

    #--- In world terms, for the level script.
    def pour_from(self):
        if self.breach is not None:
            return self.stream()[0]
        return [round(self.SF + 24, 1), -2, round(INNER * 0.3)]

    def stream(self):
        """The rain's course in from the breach: along its floor out of the bank, over the lip, down the wall wavering, pushed east by a
        stone it meets (STONE_UNDER under the lip), on to the floor; lens points [s, v, t], falling all the way."""
        at, v0 = self.breach + 3, self.lip_far(self.breach) + 1.5
        pts = [[s, v0, at] for s in np.linspace(self.SF - 46, self.SF + 5, 6)]
        for v in list(np.arange(v0 - 8, self.VF, -8.0)) + [self.VF]:
            d = v0 - v
            u = np.clip((d - STONE_UNDER) / 30.0, 0, 1)
            pts.append([self.SF + 5, v, at + 20 * u * u * (3 - 2 * u) + 3 * math.sin(d * 0.05 + 0.4) + 1.4 * math.sin(d * 0.14 + 1.1)])
        return [[round(float(a), 1) for a in p] for p in pts]

    def surface(self):
        """The sloped piece's solid: the walk line to the ramp's top, down the ramp, across the floor, up the east wall, on to the end."""
        a, b = self.x0 + 2, self.x1 - 2
        top = self.X0 - self.R
        west = [(a, self.y(a))] + [p for p in self.line if a < p[0] < top] + [(self.X0 + t, self.rim - self.v(t)) for t in self.ramp_ts()]
        east = [(self.X0 + INNER, self.rim)] + [p for p in self.line if self.X0 + INNER < p[0] < b] + [(b, self.y(b))]
        pts = [(a, BOT - 2)] + west + [(self.X0 + INNER, self.floor)] + east + [(b, BOT - 2)]
        return [[int(round(x - self.x0)), int(math.floor(y - self.top))] for x, y in pts]


#--- The breach in the mud hole's far lip: how far down it is broken, and where under the lip the stream meets a stone.
BREACH_DEEP, STONE_UNDER, BREACH_W = 84, 100, (58, 74)


def notch(d):
    """The breach's depth as a share of BREACH_DEEP, d along the lip from its middle: a flat floor, its sides falling in, a block broken
    off its east side halfway down."""
    hw = BREACH_W[0] if d < 0 else BREACH_W[1]
    a, core = abs(d), 0.55 * hw
    if a <= core:
        return 1.0
    if a >= hw:
        return 0.0
    u = (a - core) / (hw - core)
    p = 1 - u * u * (3 - 2 * u)
    return max(p, 0.6) if d > 0 and 0.25 < u < 0.6 else p


def sharp(points, step=3.0):
    """A polygon as points close along its sides, so the ops that smooth their outline (fill) keep its corners square."""
    pts = np.asarray(points, float)
    out = []
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        n = max(1, int(np.hypot(*(b - a)) / step))
        out += [r1(a + (b - a) * k / n) for k in range(n)]
    return out


def wall_marks(h, rnd, s, t0, t1, v0, v1, strata, sand):
    """Beds in the back wall: broken level lines across it, stones bedded in them, and rain run down it in streaks; only over the ground."""
    ops = []
    for v in strata:
        t = max(t0, h.t_at(v) + 12) + rnd.uniform(0, 40)
        while t < t1:
            run = rnd.uniform(60, 180)
            wob = rnd.uniform(-3, 3)
            ops.append(op('outline', points=[h.P(s, v + wob, t), h.P(s, v, t + run * 0.5), h.P(s, v - wob, min(t1, t + run))], width=0.8, weight=0.55))
            t += run + rnd.uniform(20, 70)
    for _ in range(int((t1 - t0) / 60)):
        t, v = rnd.uniform(t0 + 20, t1 - 20), rnd.uniform(v0 + 30, v1 - 30)
        if v < h.v(t) + 14 or v > v1 + h.lip_far(t) - 12:
            continue
        ops.append(op('pebble', at=h.P(s, v, t), r=round(rnd.uniform(3, 9 if sand else 6), 1), flat=0.6))
    for _ in range(int((t1 - t0) / 110)):
        t = rnd.uniform(t0 + 10, t1 - 10)
        if h.v(t) > -150:
            continue
        top = v1 + h.lip_far(t)
        a, b = h.P(s, top - rnd.uniform(4, 30), t), h.P(s, max(h.v(t) + 10, top - rnd.uniform(140, 380)), t)
        w = rnd.uniform(3, 8)
        ops.append(op('hatch', region=[r1([a[0], a[1]]), r1([a[0] + w, a[1]]), r1([b[0] + w * 0.6, b[1]]), r1([b[0] + 1, b[1]])], lo=0.3, hi=0.75, angle=90, spacing=2.2))
    return ops


def lip_marks(h, rnd):
    """Under a crumbled lip: its shade on the wall, and sand washed down out of the gullies in streaks below them."""
    SF = h.SF
    lip = h.far_lip(h.far_ts[0], INNER)
    ops = [op('shadow', points=lip + h.far_lip(h.far_ts[0], INNER, -16)[::-1], edge=lip, reach=12, hi=0.55)]
    lip_e = h.east_lip()
    ops.append(op('shadow', points=lip_e + h.east_lip(-14)[::-1], edge=lip_e, reach=10, hi=0.4))
    for i in range(2, len(h.far_ts) - 2):
        t, v = h.far_ts[i], h.far_v[i]
        if v < -10 and v <= h.far_v[i - 2] and v <= h.far_v[i + 2] and h.v(t) < v - 80:
            a, b = h.P(SF, v - 3, t), h.P(SF, v - rnd.uniform(50, 110), t + rnd.uniform(-6, 6))
            w = rnd.uniform(4, 7)
            ops.append(op('hatch', region=[[a[0] - w, a[1]], [a[0] + w, a[1]], [b[0] + 2, b[1]], [b[0] - 2, b[1]]], lo=0.25, hi=0.6, angle=90, spacing=2.0))
    for _ in range(12):
        t = rnd.uniform(h.far_ts[0] + 40, INNER - 20)
        ops.append(op('pebble', at=h.P(SF, h.lip_far(t) - rnd.uniform(3, 10), t), r=round(rnd.uniform(1.5, 3.5), 1), flat=0.6))
    return ops


def pit(h, roots=6, hint='conduit'):
    """The hole behind him: its back wall, its floor and the east wall's inner face, in the lens."""
    rnd = np.random.default_rng(h.seed)
    SF, SN, VF = h.SF, h.SN, h.VF
    ops = []
    #--- The back wall, from the ramp's top to past the east wall, its foot on the ramp and the floor, dark toward it where it is wet.
    ts = [t for t in h.ramp_ts(16) if h.v(t) < -3] + list(np.linspace(0, INNER + 40, 12))[1:]
    back = [h.P(SF, h.lip_far(t) + (1 if h.rough else 2), t) for t in ts] + [h.P(SF, h.v(t) - 4, t) for t in ts[::-1]]
    ops.append(op('wall', points=back, grain=0, lo=0.3, hi=0.7, base=120))
    ops += wall_marks(h, rnd, SF, ts[0], INNER + 40, VF, 0, [-60, -130, -175, -260, -330, -390], h.stem.startswith('SAND'))
    if h.rough:
        ops += lip_marks(h, rnd)
    #--- The roots of what grows on the rim, hanging out of the wall's top.
    for _ in range(roots):
        t = rnd.uniform(-h.R * 0.3, INNER - 30)
        ops.append(op('root', start=h.P(SF, h.lip_far(t) - 6, t), angle=round(rnd.uniform(80, 100)), length=round(rnd.uniform(50, 140)), width=1.4, depth=2))
    #--- Rain run in over the far rim, darkening a fan down the wall where the game pours it; by a breach, its scour (breach_marks, below).
    if h.breach is None:
        ps, pv, pt = h.pour_from()
        a, b = h.P(SF, h.lip_far(pt), pt), h.P(SF, VF, pt)
        ops.append(op('hatch', region=[[a[0] - 4, a[1]], [a[0] + 4, a[1]], [b[0] + 10, b[1]], [b[0] - 10, b[1]]], lo=0.3, hi=0.6, angle=90, spacing=2.4))
    #--- The floor: wet, darker toward the back, puddles standing in it.
    floor = h.quad_v(VF, -2, INNER + 2, SF, SN)
    ops.append(op('form', points=floor, lo=0.2, hi=0.6, angle=h.slant(SF, SN, VF, 300), sharp=True, rim=0.1))
    ops.append(op('shadow', points=h.quad_v(VF, 0, INNER, SF, SF + 120), edge=[h.P(SF, VF, 0), h.P(SF, VF, INNER)], reach=40))
    for _ in range(5):
        t, s = rnd.uniform(60, INNER - 60), rnd.uniform(SF + 60, SN - 50)
        rt, rs = rnd.uniform(24, 60), rnd.uniform(12, 26)
        ring = [h.P(s + rs * math.sin(k / 10 * math.tau), VF, t + rt * math.cos(k / 10 * math.tau)) for k in range(10)]
        ops.append(op('form', points=ring, lo=0.55, hi=0.95, angle=0, rim=0.6))
    for _ in range(14):
        ops.append(op('pebble', at=h.P(rnd.uniform(SF + 20, SN - 10), VF, rnd.uniform(10, INNER - 10)), r=round(rnd.uniform(2, 5), 1), flat=0.5))
    #--- The east wall's inner face, toward the light, its beds following its slant.
    east = [h.P(s, VF - 4, INNER) for s in h.east_ss] + h.east_lip(1)[::-1] if h.rough else h.quad_t(INNER, SF, SN, VF - 4, 2)
    g = h.slant(SF, SN, -200, INNER)
    ops.append(op('wall', points=east, grain=g, lo=0.1, hi=0.45, base=90))
    for v in (-70, -150, -240, -320, -395):
        ops.append(op('outline', points=[h.P(SF + 6, v, INNER), h.P((SF + SN) / 2, v + rnd.uniform(-3, 3), INNER), h.P(SN - 6, v, INNER)], width=0.7, weight=0.5))
    #--- One piece of the machine, as everywhere: a grooved conduit out of the east face and back into it, a socket in the back wall.
    if hint == 'conduit':
        c0, c1, c2 = h.P(SF + 60, -250, INNER), h.P((SF + SN) / 2 - 20, -228, INNER), h.P(SN - 90, -262, INNER)
        ops.append(op('tube', spine=[c0, c1, c2], width=[15, 11], style='groove', bands=[0.4], hi=0.85))
    ops.append(op('port', at=h.P(SF, -205, INNER * 0.72), r=9, ribbed=True))
    #--- The rain's way in (the sand hole since 2026-12-11, as the mud hole's): the breach, the scour under it, the stone that turns the stream.
    if h.breach is not None:
        ops += breach_marks(h, np.random.default_rng(h.seed + 55))
        ops += stone(np.random.default_rng(h.seed + 56), h.P(SF, h.lip_far(h.breach) - STONE_UNDER - 6, h.breach - 3), 13, 0.7)
    return {'Note': f'{h.stem}: the pit behind him, back wall, floor and east face through lens.py; the rims stacked over it.',
            'Size': list(h.size), 'Seed': h.seed, 'Paper': h.pit_paper, 'Ops': ops}


def plan_ground(name):
    """The plane in relief a hole sits in, from its terrain plan (art/ballpen/plans/<name>.json): its Relief, its top face's TreadOp, the
    earth's card at its east end; so the hole's own top face, earth and grass go on from the pieces either side with no line between."""
    import json
    plan = json.load(open(os.path.join(HERE, '..', '..', 'art', 'ballpen', 'plans', name + '.json'), encoding='utf-8'))
    return dict(Relief=plan.get('Relief', {}), TreadOp=plan.get('TreadOp', {}), Earth=plan['Pieces'][-1].get('Paper', 'umber'))


def plane_mud(wx):
    """The trodden wet mud round a hole in a plane in relief, for one place in the world: umber worked with olive and brown as the plane's
    churned path is; the same whichever picture asks (a tread's stop past its join, the hole's own), so they meet with no line."""
    rnd = np.random.default_rng([abs(int(round(wx))), sum(map(ord, 'holemud'))])
    return [['umber', 1.0], ['olive', round(float(rnd.uniform(0.5, 0.9)), 2)], ['brown', round(float(rnd.uniform(0.3, 0.6)), 2)]]


def mud_stops(h):
    """The hole's top face's paper as plane_mud stops on the world's 160 px grid the treads' stops stand on."""
    return [[wx - h.x0, plane_mud(wx)] for wx in range((h.x0 - 160) // 160 * 160, h.x1 + 171, 160)]


def on_ground(h, doc):
    """A top face in a plane in relief: on its mud stops, not one paper (since 2026-12-10, his "hard-lined textures": a papel ramp and rim
    met the sabana's green in a straight line)."""
    if h.ground:
        doc.update(Paper='umber', PaperStops=mud_stops(h))
    return doc


def opening(h):
    """The hole's opening on the canvas: down past the near edge's line from where the ramp starts to fall to the east lip, the near
    side following the ramp down, so a cut by it never shows over the earth in front."""
    SF, SN = h.SF, h.SN
    t0 = h.t_at(-3)
    rts = [t for t in h.ramp_ts(16) if t >= t0]
    nb = h.P(SN, 0, INNER)
    return sharp([h.P(SF - 10, 0, t0), h.P(SF - 10, 0, INNER)] + (h.east_lip() if h.rough else [nb]) + [[nb[0], nb[1] + 14]] + [h.P(SN + 30, h.v(t), t) for t in rts[::-1]])


def tread_look(h):
    """A top face's tread as the plane either side draws its own (its TreadOp, the far edge light), or the hole's own look out of one."""
    g = h.ground
    return {'far_line': 0.55, **{k.lower(): v for k, v in g['TreadOp'].items()}} if g else {'patch': 0.14, 'clods': 10}


def rims(h, extra=None):
    """The beach's top face over the whole piece, the hole's opening cut out of it, its lips drawn. In a plane in relief (h.ground) the face
    is drawn as the pieces either side draw theirs (their TreadOp, the far edge as light), and joins them, so no line shows at the joins."""
    far, near = h.edges()
    SF, SN = h.SF, h.SN
    ops = [op('tread', far=far, near=near, **tread_look(h))]
    if extra:
        ops += extra(np.asarray(far), np.asarray(near), 0, h.size[0])
    ops.append(op('fill', points=opening(h), cut=True))
    #--- Where the top face breaks off into the hole: the east lip over the face in view, the far one along the back wall's top.
    if h.rough:
        ops.append(op('outline', points=h.east_lip(), width=1.4, weight=0.9))
        ops.append(op('outline', points=h.far_lip(h.t_at(-40), INNER), width=1.2, weight=0.8))
    else:
        ops.append(op('outline', points=[h.P(SF, 0, INNER), h.P(0, 1, INNER), h.P(SN, 0, INNER)], width=1.4, weight=0.9))
        ops.append(op('outline', points=[h.P(SF, 0, h.t_at(-40)), h.P(SF, 1, INNER * 0.4), h.P(SF, 0, INNER)], width=1.2, weight=0.8))
    return on_ground(h, {'Note': f'{h.stem}: the top face round the hole, its opening cut out.', 'Size': list(h.size), 'Seed': h.seed + 1, 'Paper': h.top_paper,
                         'Ops': ops, **({'Joins': 'x'} if h.ground else {})})


def rim_grass(h):
    """In a plane in relief: the tussocks the pieces either side stand across their top face and crowd along its far edge, on to the
    hole's own lips, so the grass does not stop at the joins; none in the opening."""
    far, near = h.edges()
    spec = h.ground['Relief']
    walk = [h.C(x, h.y(x)) for x in np.arange(h.x0 - 12, h.x1 + 13, 8.0)]
    ops = [op('grasses', far=far, near=near, line=walk, count=spec.get('Tufts', 24), height=spec.get('TuftHeight', 28)),
           op('fill', points=opening(h), cut=True)]
    return {'Note': f'{h.stem}: the grass on the top face round the hole, as on the plane either side.', 'Size': list(h.size), 'Seed': h.seed + 5,
            'Paper': spec.get('GrassPaper', 'leaf'), 'Joins': 'x', 'Ops': ops}


def ramp(h):
    """The top face running on down into the hole, as on any slope, on the top face's paper, the back wall's foot shading it. A tread runs the
    card's width, so all of it past the ramp's foot and before its top is cut away (before it, on a thin plane as L10's, it stood as a slab);
    the top face over it covers the rest."""
    SF, SN, VF = h.SF, h.SN, h.VF
    rts = h.ramp_ts(16)
    far = [h.P(SF, h.v(t), t) for t in rts]
    near = [h.P(SN, h.v(t), t) for t in rts]
    W, H = h.size
    a, b = h.P(SF, VF, 0), h.P(SN, VF, 0)
    ops = [op('tread', far=far, near=near, **tread_look(h)),
           op('shadow', points=far + [h.P(SF + 60, h.v(t), t) for t in rts[::-1]], edge=far, reach=26, hi=0.6),
           op('fill', points=sharp([[a[0], a[1] - 40], [W + 20, a[1] - 40], [W + 20, H + 20], [b[0], H + 20], b, a]), cut=True)]
    a0, b0 = h.P(SF, 0, -h.R), h.P(SN, 0, -h.R)
    ops.append(op('fill', points=sharp([[-20, -20], [a0[0], -20], a0, b0, [b0[0], H + 20], [-20, H + 20]]), cut=True))
    return on_ground(h, {'Note': f'{h.stem}: the ramp down into the hole, stacked between the pit and the top face.', 'Size': list(h.size),
                         'Seed': h.seed + 4, 'Paper': h.top_paper, 'Ops': ops})


def front(h):
    """The earth's near face under the plane, its top the near edge all the way: along the beach, down the ramp, across the floor, and up
    at the east wall's near end; drawn over him, always under his feet."""
    _, near = h.edges()
    SN, VF = h.SN, h.VF
    top = h.P(SN, 0, -h.R)[0]
    xb = h.P(SN, 0, INNER)[0]
    line = [q for q in near if q[0] < top] + [h.P(SN, h.v(t), t) for t in h.ramp_ts(12)] + [h.P(SN, VF, t) for t in np.linspace(0, INNER, 8)[1:]] \
        + [[xb, h.P(SN, VF, INNER)[1] - 60], [xb, h.P(SN, 0, INNER)[1]]] + [q for q in near if q[0] > xb + 4]
    yt, yf = h.P(SN, 0, INNER)[1], h.P(SN, VF, INNER)[1]
    ops = [op('ground', line=line, depth=260, lo=0.05, hi=0.55, pebbles=2.6, hints=[]),
           op('outline', points=[[xb, yt + 6], [xb + 1, (yt + yf) / 2], [xb, yf]], width=1.6, weight=1.0)]
    doc = {'Note': f'{h.stem}: the earth in front of his line, cut open over the pit; drawn over him.', 'Size': list(h.size), 'Seed': h.seed + 2, 'Paper': 'ocre', 'Ops': ops}
    if h.ground:
        #--- In a plane in relief: the earth on the pieces' card, its face dark under the rim as theirs is (relief.bank), joining them.
        spec = h.ground['Relief']
        face = [q for q in line if not (abs(q[0] - xb) < 1 and q[1] < yf - 1)]
        ops.insert(1, op('bank', line=face, roots=spec.get('Roots', 6), stones=spec.get('BankStones', 3)))
        doc.update(Paper=h.ground['Earth'], Joins='x')
    return doc


def front_grass(h):
    """In a plane in relief: the grass the pieces either side carry over their near rim (terrain.py's lip card), on along the hole's own
    rim either side of the opening, hanging over it and standing on it; none over the cut."""
    _, near = h.edges()
    SN = h.SN
    spec = h.ground['Relief']
    top, xb = h.P(SN, 0, -h.R)[0], h.P(SN, 0, INNER)[0]
    rim = [[x, y + 6] for x, y in near]
    ops = []
    for a, b in ((-12, top - 30), (xb + 20, h.size[0] + 12)):
        ops += [op('grass', line=rim, x0=a, x1=b), op('hang', line=[[x, y + 1] for x, y in near], x0=a, x1=b)]
    ops.append(op('grasses', far=near, near=near, line=near, height=spec.get('RimHeight', 34), rim=True))
    W, H = h.size
    ops.append(op('fill', points=sharp([[top - 30, -20], [xb + 20, -20], [xb + 20, H + 20], [top - 30, H + 20]]), cut=True))
    return {'Note': f'{h.stem}: the grass over the near rim either side of the opening, as on the plane either side.', 'Size': list(h.size), 'Seed': h.seed + 6,
            'Paper': spec.get('GrassPaper', 'leaf'), 'Joins': 'x', 'Ops': ops}


def under(h, x0, x1, top):
    """Plain earth under the pieces beside the hole, where the sunk view looks under their foot; on their own card in a plane in relief."""
    w, ht = x1 - x0, BOT - top
    line = [[x, 6] for x in range(-12, w + 13, 40)]
    return {'Note': f'{h.stem}: earth under the ground pieces beside the hole, for the view sunk into it.', 'Size': [w, ht], 'Seed': h.seed + 3,
            'Paper': h.ground['Earth'] if h.ground else 'ocre', **({'Joins': 'x'} if h.ground else {}),
            'Ops': [op('ground', line=line, depth=300, lo=0.5, hi=0.72, pebbles=1.4, hints=[])]}


#--- The layered pit (the mud hole since 2026-12-07, Fabio: the borders "too homogenic, we need change of color, some rocks"): the pit's
#--- faces plain, then a card per bed of earth, then the marks over them, then the stones, each stacked in turn.
def back_ts(h):
    return [t for t in h.ramp_ts(16) if h.v(t) < -3] + list(np.arange(0, INNER + 41, 4.0))[1:]


def pit_plain(h):
    """The pit's faces and floor with nothing on them but their tone: the beds and the marks are stacked over it."""
    rnd = np.random.default_rng(h.seed)
    SF, SN, VF = h.SF, h.SN, h.VF
    ts = back_ts(h)
    back = [h.P(SF, h.lip_far(t) + 1, t) for t in ts] + [h.P(SF, h.v(t) - 4, t) for t in ts[::-1]]
    ops = [op('wall', points=back, grain=0, lo=0.3, hi=0.7, base=120)]
    floor = h.quad_v(VF, -2, INNER + 2, SF, SN)
    ops.append(op('form', points=floor, lo=0.2, hi=0.6, angle=h.slant(SF, SN, VF, 300), sharp=True, rim=0.1))
    ops.append(op('shadow', points=h.quad_v(VF, 0, INNER, SF, SF + 120), edge=[h.P(SF, VF, 0), h.P(SF, VF, INNER)], reach=40))
    for _ in range(5):
        t, s = rnd.uniform(60, INNER - 60), rnd.uniform(SF + 60, SN - 50)
        rt, rs = rnd.uniform(24, 60), rnd.uniform(12, 26)
        ring = [h.P(s + rs * math.sin(k / 10 * math.tau), VF, t + rt * math.cos(k / 10 * math.tau)) for k in range(10)]
        ops.append(op('form', points=ring, lo=0.55, hi=0.95, angle=0, rim=0.6))
    east = [h.P(s, VF - 4, INNER) for s in h.east_ss] + h.east_lip(1)[::-1]
    ops.append(op('wall', points=east, grain=h.slant(SF, SN, -200, INNER), lo=0.1, hi=0.45, base=90))
    return {'Note': f'{h.stem}: the pit behind him, its faces and floor plain; the beds, marks and stones stacked over it.',
            'Size': list(h.size), 'Seed': h.seed, 'Paper': h.pit_paper, 'Ops': ops}


def bed(rnd, c, th, pinch):
    """A bed of earth along the walls (u along the back wall, then on round the east face): its middle wandering and dipping a little
    east, its thickness swelling and, by pinch, thinning out to nothing so it lies in lenses rather than stripes."""
    k = rnd.uniform(0, math.tau, 5)
    f1, f2 = rnd.uniform(0.006, 0.011), rnd.uniform(0.016, 0.028)

    def at(u):
        mid = c + 6 * math.sin(u * 0.011 + k[0]) + 3 * math.sin(u * 0.031 + k[1]) - u * 0.012
        swell = 1 + 0.45 * math.sin(u * f1 + k[2]) + 0.25 * math.sin(u * f2 + k[3])
        half = 0.5 * th * max(0.0, swell - pinch * (0.6 + 0.4 * math.sin(u * 0.004 + k[4])))
        return mid - half, mid + half
    return at


def runs(rows):
    """Consecutive rows (top, bottom, a point fn) where the bed shows, as polygons."""
    out, cur = [], []
    for row in rows + [None]:
        if row is not None and row[0] - row[1] > 1.5:
            cur.append(row)
            continue
        if len(cur) >= 3:
            out.append([r[2](r[0]) for r in cur] + [r[2](r[1]) for r in cur[::-1]])
        cur = []
    return out


def strata(h):
    """A card per bed: its lenses on the back wall and round on the east face, the same beds meeting at the corner."""
    SF, SN, VF = h.SF, h.SN, h.VF
    cards = []
    for i, (paper, c, th, pinch) in enumerate(h.strata):
        rnd = np.random.default_rng(h.seed + 40 + i)
        b = bed(rnd, c, th, pinch)
        back = []
        for t in np.arange(-h.R, INNER + 0.1, 4.0):
            lo, hi = b(t)
            back.append((min(hi, h.lip_far(t) + 1), max(lo, h.v(t) - 4), lambda v, t=t: h.P(SF, v, t)))
        east = []
        for s in np.linspace(SF, SN, 60):
            lo, hi = b(INNER + (s - SF))
            east.append((min(hi, h.lip_east(s) + 1), max(lo, VF - 4), lambda v, s=s: h.P(s, v, INNER)))
        g = h.slant(SF, SN, -200, INNER)
        ops = [op('wall', points=poly, grain=0, lo=0.28, hi=0.66, base=18, width=1.2) for poly in runs(back)]
        ops += [op('wall', points=poly, grain=g, lo=0.1, hi=0.42, base=18, width=1.2) for poly in runs(east)]
        cards.append({'Note': f'{h.stem}: a bed of earth in the walls, on its own card.', 'Size': list(h.size), 'Seed': h.seed + 40 + i,
                      'Paper': paper, 'Ops': ops})
    return cards


def breach_marks(h, rnd):
    """The breach: its floor running back into the bank and its sloped sides, the wall under it scoured wet where the stream runs, and the
    earth it brought down heaped on the floor below."""
    SF, VF, at = h.SF, h.VF, h.breach
    back = SF - 50
    vb = h.lip_far(at)
    ops = []
    #--- The east side, facing the view, from the lip back into the bank (the west one faces away); then the floor, wet, clods on it.
    w0, w1 = BREACH_W[0] * 0.55, BREACH_W[1] * 0.55
    for t0, t1 in ((at + BREACH_W[1], at + w1),):
        tt = np.linspace(t0, t1, 14)
        #--- Run back into the bank as far as the breach is deep, so the sides meet the lip where it is whole.
        ops.append(op('wall', points=[h.P(SF, h.lip_far(t), t) for t in tt] + [h.P(SF - 50 * notch(t - at), h.lip_far(t), t) for t in tt[::-1]], grain=0, lo=0.25,
                      hi=0.6, base=20, width=1.2))
    floor = h.quad_v(vb, at - w0, at + w1, back, SF, n=6)
    ops += [op('fill', points=floor), op('hatch', region=floor, lo=0.4, hi=0.8, angle=0, spacing=2.2)]
    for _ in range(5):
        ops.append(op('pebble', at=h.P(rnd.uniform(back + 10, SF - 4), vb, rnd.uniform(at - w0 + 4, at + w1 - 4)), r=round(rnd.uniform(2, 4.5), 1), flat=0.6))
    #--- The scour down the wall along the stream, wider and paler at its edges.
    path = [h.P(s, v, t) for s, v, t in h.stream()[5:]]
    for w, lo, hi in ((24, 0.05, 0.22), (12, 0.2, 0.45)):
        left = [[x - w * (1.25 - 0.5 * k / len(path)), y] for k, (x, y) in enumerate(path)]
        right = [[x + w * (1.25 - 0.5 * k / len(path)), y] for k, (x, y) in enumerate(path)]
        ops.append(op('hatch', region=left + right[::-1], lo=lo, hi=hi, angle=90, spacing=2.2))
    #--- What came down with it: a heap on the floor, clods in it.
    tl = h.stream()[-1][2]
    heap = [h.P(SF + 8 + 56 * (0.5 - 0.5 * math.cos(a)), VF + 10 * math.sin(a) ** 2, tl + 50 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
    ops.append(op('form', points=heap, lo=0.25, hi=0.75, angle=40, rim=0.3))
    for _ in range(7):
        ops.append(op('pebble', at=h.P(SF + rnd.uniform(14, 60), VF + rnd.uniform(2, 8), tl + rnd.uniform(-40, 40)), r=round(rnd.uniform(3, 7), 1), flat=0.6))
    return ops


def marks(h):
    """Over the beds: the wall's stones and rain streaks, the lip's shade and gullies, the roots, the breach, the east face's piece of machine."""
    rnd = np.random.default_rng(h.seed + 50)
    SF, SN = h.SF, h.SN
    ts = back_ts(h)
    ops = wall_marks(h, rnd, SF, ts[0], INNER, h.VF, 0, [], False) + lip_marks(h, rnd)
    for _ in range(6):
        t = rnd.uniform(-h.R * 0.3, INNER - 30)
        if abs(t - h.breach) < 60:
            continue
        ops.append(op('root', start=h.P(SF, h.lip_far(t) - 6, t), angle=round(rnd.uniform(80, 100)), length=round(rnd.uniform(50, 140)), width=1.4, depth=2))
    ops += breach_marks(h, rnd)
    c0, c1, c2 = h.P(SF + 60, -250, INNER), h.P((SF + SN) / 2 - 20, -228, INNER), h.P(SN - 90, -262, INNER)
    ops.append(op('tube', spine=[c0, c1, c2], width=[15, 11], style='groove', bands=[0.4], hi=0.85))
    ops.append(op('port', at=h.P(SF, -205, INNER * 0.72), r=9, ribbed=True))
    return {'Note': f'{h.stem}: marks over the walls\' beds: streaks, roots, the breach and its scour.', 'Size': list(h.size), 'Seed': h.seed + 50,
            'Paper': h.pit_paper, 'Ops': ops}


def rock(rnd, c, r, flat=0.75):
    """A stone's outline round c: a few facets, wider than tall."""
    n = int(rnd.integers(7, 10))
    a = np.sort(rnd.uniform(0, math.tau, n))
    rad = r * rnd.uniform(0.78, 1.12, n)
    return [r1([c[0] + math.cos(q) * d, c[1] + math.sin(q) * d * flat]) for q, d in zip(a, rad)]


def stone(rnd, c, r, flat=0.75, cast=(0.5, 0.6)):
    """A stone with the shadow it casts down and right, on a wall (cast down it) or the ground (cast across it)."""
    pts = rock(rnd, c, r, flat)
    low = sorted(pts, key=lambda p: p[0])
    under = [p for p in low if p[1] >= c[1] - r * 0.2]
    ops = []
    if len(under) >= 2:
        dx, dy = r * cast[0], r * cast[1]
        ops.append(op('shadow', points=under + [[p[0] + dx, p[1] + dy] for p in under[::-1]], edge=under, reach=max(6, r * 0.7), hi=0.75))
    ops.append(op('form', points=pts, lo=0.08, hi=0.8, angle=round(rnd.uniform(40, 80)), rim=0.4))
    return ops


def stones(h):
    """Stones bedded in the walls, thickest in the grey clay low down, one where the stream breaks over it, a few by the east face's top."""
    rnd = np.random.default_rng(h.seed + 60)
    SF, SN, VF = h.SF, h.SN, h.VF
    ops = []
    for _ in range(18):
        t = rnd.uniform(-h.R * 0.45, INNER - 16)
        v = rnd.uniform(VF + 14, -24) if rnd.random() < 0.45 else rnd.uniform(VF + 14, -250)
        r = rnd.uniform(8, 17) if v > -250 else rnd.uniform(10, 26)
        if v < h.v(t) + r + 6 or v > h.lip_far(t) - r - 4 or abs(t - h.breach - 10) < 40:
            continue
        ops += stone(rnd, h.P(SF, v, t), r)
    at, v0 = h.breach, h.lip_far(h.breach)
    ops += stone(rnd, h.P(SF, v0 - STONE_UNDER - 6, at - 3), 13, 0.7)
    for _ in range(9):
        s, v = rnd.uniform(SF + 16, SN - 30), rnd.uniform(VF + 14, -20)
        r = rnd.uniform(7, 16)
        if v > h.lip_east(s) - r - 4:
            continue
        ops += stone(rnd, h.P(s, v, INNER), r, 0.7, (-0.2, 0.6))
    return {'Note': f'{h.stem}: stones in the walls.', 'Size': list(h.size), 'Seed': h.seed + 60, 'Paper': 'coral', 'Ops': ops}


def rim_mud(h):
    """The east rim's top face broken up near the lip: ochre earth showing through its papel in clusters of small blots, darker where it
    lies wet, thinning away from the lip and gone well before the card's end, so the face meets its neighbour as the plain plane does."""
    rnd = np.random.default_rng(h.seed + 70)
    SF, SN = h.SF, h.SN
    ops = []
    #--- Since 2026-12-10 (Fabio: "rectangles of texture change"): one long ring squashed by the lens read as a slab, and one clamped
    #--- against the lip or the card's end as a bar with a ruled end; small blots in clusters, each whole inside the rim, read as mud.
    t_end = h.x1 - 70 - h.X0
    for _ in range(6):
        t0, s0 = rnd.uniform(INNER + 40, t_end - 30), rnd.uniform(SF + 30, SN - 30)
        for _ in range(int(rnd.integers(3, 6))):
            rt, rs = rnd.uniform(8, 24), rnd.uniform(10, 22)
            t = min(t_end - rt, max(INNER + 14 + rt, t0 + rnd.normal(0, 22)))
            s = min(SN - 4 - rs, max(SF + 4 + rs, s0 + rnd.normal(0, 18)))
            ring = []
            for q in np.linspace(0, math.tau, 14, endpoint=False):
                d = rnd.uniform(0.7, 1.15)
                ring.append(h.P(s + rs * d * math.sin(q), 0, t + rt * d * math.cos(q)))
            ops.append(op('fill', points=ring))
            ops.append(op('hatch', region=ring, lo=0.15, hi=0.55, angle=h.slant(SF, SN, 0, t), spacing=2.4))
    return {'Note': f'{h.stem}: earth showing through the east rim.', 'Size': list(h.size), 'Seed': h.seed + 70, 'Paper': 'umber', 'Ops': ops}


def rim_rocks(h):
    """Boulders breaking the far lip, two blocks off the breach, stones on the east rim."""
    rnd = np.random.default_rng(h.seed + 80)
    SF, SN = h.SF, h.SN
    ops = []
    for t in (-h.R * 0.15, 90, 330, 470):
        if abs(t - h.breach) < 70:
            continue
        r = rnd.uniform(11, 20)
        ops += stone(rnd, h.P(SF, h.lip_far(t) - r * 0.3, t), r, 0.72, (0.4, 0.45))
    ops += stone(rnd, h.P(SF, h.lip_far(h.breach - BREACH_W[0] - 4) - 4, h.breach - BREACH_W[0] - 10), 13, 0.7, (0.4, 0.4))
    ops += stone(rnd, h.P(SF, h.lip_far(h.breach + BREACH_W[1]) - 6, h.breach + BREACH_W[1] + 8), 17, 0.65, (0.4, 0.4))
    for _ in range(6):
        t, s = rnd.uniform(INNER + 18, INNER + 150), rnd.uniform(SF + 8, SN - 16)
        r = rnd.uniform(6, 14)
        ops += stone(rnd, h.P(s, r * 0.35, t), r, 0.62, (0.7, 0.2))
    return {'Note': f'{h.stem}: stones on the rims and at the junction.', 'Size': list(h.size), 'Seed': h.seed + 80, 'Paper': 'gris', 'Ops': ops}


#--- The heap over the join of the hollow's strip and the hole's deep plane (Fabio, 2026-12-07: "an unfinished terrain junction"): seen
#--- through the lens, the back wall's top starts 37px into the hole's card, so the strip climbs 48px there (world 1600-1637, y 522-470).
#--- L10's hole stands MUD_DX east of where it was first laid (Fabio, 2026-12-08: ground before and after it, tools/levels/l10.py).
MUD_DX = 3200
HEAP_AT = (1596 + MUD_DX, 450)


def heap():
    """L10: stones heaped with grass where the hole's back wall rises out of the hollow's strip, standing on the far half."""
    rnd = np.random.default_rng(1516)
    ops = [op('grass', line=[[40, 30], [70, 18], [104, 30]], spacing=[8, 16], clump=[4, 8], height=[10, 20], lean=0.15)]
    for c, r, flat in (((72, 25), 16, 0.8), ((52, 49), 30, 0.78), ((24, 71), 13, 0.72), ((97, 66), 12, 0.7), ((114, 75), 7, 0.7)):
        ops += stone(rnd, c, r, flat, (0.6, 0.25))
    ops.append(op('grass', line=[[4, 82], [40, 80], [84, 80], [122, 82]], spacing=[14, 30], clump=[3, 6], height=[6, 14], lean=0.2))
    return {'Note': "L10: stones and grass over the join of the hollow's strip and the mud hole's deep plane.", 'Size': [124, 88], 'Seed': 1516,
            'Paper': 'gris', 'Ops': ops}


def layered(h):
    """The pit's cards in drawing order: name and drawing, the first the sheet's entry, the rest stacked over it."""
    stem = h.name()
    cards = [(stem, pit_plain(h))] + [(f'{stem}BED{i}', d) for i, d in enumerate(strata(h))]
    cards += [(stem + 'MARKS', marks(h)), (stem + 'STONES', stones(h)), (stem + 'RAMP', ramp(h)), (h.name('RIMS'), rims(h)),
              (stem + 'RIMMUD', rim_mud(h))] + ([(stem + 'RIMGRASS', rim_grass(h))] if h.ground else []) + [(stem + 'RIMROCKS', rim_rocks(h))]
    return cards


#--- The two holes.
def sand_hole():
    import playita as A
    #--- In the new beach (2026-12-06), between the wet sand where the birds feed and the last dune; the rims level at 690.
    x0, x1 = A.HOLE
    #--- Its far and east lips crumbled, not cut straight (Fabio, 2026-12-06).
    #--- Since 2026-12-11 (Fabio: "a more natural way of getting the water, like ... the other cistern") the rain comes in as the mud hole's does,
    #--- by a breach in the far lip, a stream down the wall: before, a straight fall off a whole lip.
    return Hole('SANDHOLE', 1400, x0, x1, A.HOLE_FLOOR, 690, A.BEACH, PL.Plane([(x0 - 100, PL.FAR, PL.NEAR), (x1 + 100, PL.FAR, PL.NEAR)]), 'ocre', 1400, rough=True,
                breach=round(INNER * 0.3))


def mud_hole():
    #--- L10's ground as it lies, its middle the rims at 540 (first laid in the borrowed L3 piece at 1600; MUD_DX east since 2026-12-08).
    #--- The plane is deep before the ramp starts, and the floor moved east to leave the ramp its length.
    d = MUD_DX
    line = [(1600 + d, 544), (1700 + d, 540), (3060 + d, 540), (3120 + d, 538), (3200 + d, 544)]
    #--- Deep to both ends since 2026-12-08: L10's own ground either side is the deep plane, no strip to ease into.
    flat = PL.Plane([(1600 + d, PL.FAR, PL.NEAR), (3200 + d, PL.FAR, PL.NEAR)])
    #--- Its top face on papel, as the hollow's and the gorge rim's either side of it are; its lips crumbled as the sand hole's (Fabio, 2026-12-07).
    #--- The same day: beds of earth in other colours and stones in the walls, and the rain in by a breach in the far lip as a stream.
    #--- Since 2026-12-10 (Fabio: "hard-lined textures and rectangles of texture change" either side) its top face, earth and grass go on
    #--- from L10's plane in relief either side (plan_ground()).
    return Hole('MUDHOLE', 1404, 1600 + d, 3200 + d, 2400 + d, 540, line, flat, 'brown', 1404, pivot_over=520, ramp=700, top_paper='papel', rough=True,
                breach=round(INNER * 0.3), strata=MUD_BEDS, ground=plan_ground('L10_sabana'))


#--- The mud hole's beds (card, middle under the rim, thickness, pinch).
MUD_BEDS = [('chitin', -12, 26, 0.15), ('brickcut', -98, 26, 0.7), ('umber', -178, 44, 0.55), ('coral', -284, 22, 0.8), ('coralshade', -396, 76, 0.1)]


def telegraph_pole():
    """L10: a telegraph pole on the east rim, its crossarm out over the hole, glass on its pins; the wire off the west pin is the rope,
    the only wire drawn, so nothing still looks like something to catch. The west pin's foot is at WIRE_AT in the picture."""
    rnd = np.random.default_rng(1408)
    W, H = 220, 520
    foot, top = (150, H - 6), (146, 22)
    ops = []
    #--- The pole, a little out of true, grain down it, a riveted band where it was spliced.
    a, b = np.array(foot, float), np.array(top, float)
    d = (b - a) / np.hypot(*(b - a))
    nrm = np.array([-d[1], d[0]])
    ops.append(op('form', points=[r1(a + nrm * 9), r1(b + nrm * 6.5), r1(b - nrm * 6.5), r1(a - nrm * 9)], along=[r1(a), r1(b)], lo=0.2, hi=0.95, sharp=True))
    for k in range(5):
        off = rnd.uniform(-0.6, 0.6)
        s0, s1 = rnd.uniform(0.05, 0.5), rnd.uniform(0.55, 0.98)
        ops.append(op('outline', points=[r1(a + (b - a) * s0 + nrm * 7 * off), r1(a + (b - a) * s1 + nrm * 6 * off)], width=0.8, weight=0.7))
    band = a + (b - a) * 0.36
    ops.append(op('tube', spine=[r1(band - nrm * 11), r1(band + nrm * 11)], width=10, style='groove', ribs=0.3, hi=0.8))
    ops.append(op('rivets', path=[r1(band - nrm * 8), r1(band + nrm * 8)], spacing=5, r=1.3))
    #--- The crossarm, its brace, and the pins with their glass.
    arm_y = 44
    ops.append(op('form', points=[[14, arm_y - 5], [206, arm_y - 6], [206, arm_y + 5], [14, arm_y + 6]], lo=0.25, hi=0.9, sharp=True, angle=0))
    ops.append(op('tube', spine=[[146, 110], [116, arm_y + 6]], width=5, style='groove', ribs=0.0, hi=0.85))
    ops.append(op('tube', spine=[[146, 110], [176, arm_y + 6]], width=5, style='groove', ribs=0.0, hi=0.85))
    for x in (WIRE_AT[0], 196):
        ops.append(op('tube', spine=[[x, arm_y - 5], [x, arm_y - 16]], width=3, style='groove', ribs=0.0))
        ops.append(op('port', at=[x, arm_y - 20], r=6, ribbed=True))
    return {'Note': 'L10: a telegraph pole on the mud hole\'s east rim; the broken wire off its west pin is the rope.', 'Size': [W, H], 'Seed': 1408, 'Paper': 'gris', 'Ops': ops}


WIRE_AT = (24, 24)


def wire_cord():
    """The telegraph wire as a rope draws it: a section of iron wire, a slight wave to it, as canada2.cord() draws the liana."""
    W, H = 12, 32
    pts = [[W / 2 + 1.0 * math.sin(math.pi * t), t * H] for t in np.linspace(0, 1, 5)]
    return {'Note': 'L10: the telegraph wire, as a rope draws it.', 'Size': [W, H], 'Seed': 1409, 'Paper': 'gris',
            'Ops': [op('tube', spine=[r1(p) for p in pts], width=2.4, style='groove', ribs=0.0, hi=0.5)]}


#--- The earth under each hole's neighbours: (x0, x1, top).
UNDERS = {'SANDHOLE': (4300, 6900, 760), 'MUDHOLE': (1440 + MUD_DX, 3560 + MUD_DX, 880)}


def build():
    entries = []
    import playita as A
    for h, extra in ((sand_hole(), lambda f, n, a, b: A.shells_and_wrack(np.random.default_rng(1401), f, n, a, b)), (mud_hole(), None)):
        if h.strata:
            cards = layered(h)
        else:
            cards = [(h.name(), pit(h)), (h.name() + 'RAMP', ramp(h)), (h.name('RIMS'), rims(h, extra))]
        for name, d in cards:
            write(name, d)
        entries.append({'Name': h.name(), 'Note': cards[0][1]['Note'], 'Stack': [name for name, _ in cards[1:]]})
        fr = front(h)
        write(h.name('FRONT'), fr)
        stack = []
        if h.ground:
            write(h.name('FRONT') + 'GRASS', front_grass(h))
            stack = [h.name('FRONT') + 'GRASS']
        entries.append({'Name': h.name('FRONT'), 'Note': fr['Note'], **({'Stack': stack} if stack else {})})
        un = under(h, *UNDERS[h.stem])
        write(h.name('UNDER'), un)
        entries.append({'Name': h.name('UNDER'), 'Note': un['Note']})
        print(h.stem, 'canvas', h.x0, h.top, h.size, 'floor', h.floor, 'full', h.full, 'pivot', h.pivot, 'SF SN', round(h.SF, 1), round(h.SN, 1),
              'opening near', h.P(h.SN, 0, 0)[0] + h.x0, h.P(h.SN, 0, INNER)[0] + h.x0)
    for name, d in (('BP1408TELEGRAPHPOLE', telegraph_pole()), ('BP1409WIRECORD', wire_cord()), ('BP1516MUDHOLEHEAP', heap())):
        write(name, d)
        entries.append({'Name': name, 'Note': d['Note']})
    upsert(entries)


if __name__ == '__main__':
    build()
