"""Builds L4, la Cueva de Juan Ramírez (L4_PLAN.md; the diary for 12 April in DIARIO.md): from the house at three in the morning up
"por repechos, muy cargados", across the monte claro where they waited from nine to two, down into the Tacre and up its stony bed,
to the cave "bajo un farallón a la derecha del río", and into it; a night there, the river risen by morning, and on to its bank.
The way in has Mesón's lazo and tumba and the hollow jagüey (PUZZLES_PLAN.md L4-1, L4-2); the cave, the night and the way out are
L4-3 and L4-4. Writes
PMGuanabo2x4/Content/Levels/L4.json whole, and the ground's plan art/ballpen/plans/L4_cave.json.

West to east, in the game's x, his feet's y in brackets (up is less):
- 0-2400 the house, night (690): Adela Leyva's bohío and its portal, the naranja agria, plátanos, the talanquera open.
- 2400-7000 los repechos, dawn (600 to -900): steep rises and rock steps on dry scrub, grietas with thorns at their foot, roots up a tall face.
- 7000-11200 el monte claro, day (-900, a knoll to -1050): open woods, the yaguas where they waited.
- 11200-14400 la bajada (to 640): drops, a grieta, a tall face with roots, down to the Tacre's bank.
- 14400-20200 el cauce del Tacre, afternoon (660 to -200): cobbles, pozas, dry falls to climb, potholes with water.
- 20200-23400 la cuesta, late afternoon (-170 up to -900, down to -670): out of the ravine up the next mountain's flank, a grieta,
  roots up a tall face, over its shoulder and down into the saddle under the farallón.
- 23400-26600 el brazo del Tacre, dusk (-670, down to -310, up to -770): an arm of the river under the farallón, dry at dusk, a rock
  pillar in its bed with a page on top; at dawn (tacre.risen) running high to -660. The cleft at the farallón's foot.
- 26600-29900 la cueva (-770, -690): the old camp, the fire pit, the bed (the first night), the back gallery and its machete.
- 30155-45640 the chamber and the inner galleries (-890 to +80): past the cleft after the night. A ledge, a pool to wade, roots up;
  then (2026-11-12) a flooded sima under hanging roots, a trunk the flood jammed at a second sima's lip, the river inside the
  rock and the sheer wall over it; then (2026-11-12, deeper()) a chute he slides down on his seat, a low gallery, an old ladder
  pushed over onto the high ground; tiers down to the mouth. The boarded way that stood in the low gallery went to L2's edge of
  town as the boarded gate (Fabio, 2026-11-13).
- 46100-47800 la vera del río (-550): out of the mouth, the camp; roasting at its fire ends the chapter.
Art: tools/ballpen/cave.py (BP460-BP472), traps.py (BP473-BP487, BP495-BP497), climbs.py (BP488-BP494), night.py (BP570-BP578),
deeper.py (BP680), backdrop_l4.py (0012). Run:
    py tools/levels/l4.py
    py tools/ballpen/build.py <the BP500- ground pieces> --register
"""
import json
import math

import numpy as np

import kit
import cave as cave_art
import traps as traps_art
import climbs as climbs_art
import night as night_art
import riverbank as riverbank_art
import deeper as deeper_art

W, PIECES = 1600, 31
END = W * PIECES
N = 500
PLAN = kit.plan('L4_cave')
#--- The ground from piece FIRST_B on is a second plan numbered from N_B, the numbers after the first plan's being taken.
PLAN_B, N_B, FIRST_B = kit.plan('L4_cave_b'), 650, 23
FOLDER = '0012'
#--- Where the cuesta, the farallón and the cave begin.
SLOPE, CLIFF, CAVE = 20200, 23400, 26600
#--- The chapter's end before the vera was added: the tread's wander past it draws from a stream of its own, so the pieces before
#--- it are as they were.
OLD_END = 27200
#--- And before the deeper galleries (2026-11-12): past it the tread's depths draw from a third stream, so the paper's mixes before
#--- it, which draw after the depths from the second, are as they were.
END_B = 41600
#--- Where the vera del río begins, past the cave's back wall and the rock over it (PUZZLES_PLAN.md L4-4).
BANK_X = 46100
#--- The inner galleries (Fabio, 2026-11-12), between the chamber's root climb and its mouth: their length; the flooded sima's
#--- width, its depth and how far under its rims the water stands; the jammed trunk's sima, as wide as leaves the trunk a
#--- hold on the far rim and as deep as puts the vault at the trunk's head; the river's depth and its far wall over the water,
#--- which a jump off the trunk's back takes.
INNER = 5000
SIMA_WIDE, SIMA_DEEP, SIMA_SURFACE = 650, 260, 150
JAM_GAP, JAM_DEEP = 340, 270
STREAM_DEEP, STREAM_WALL = 200, 250
#--- The deeper galleries (Fabio, 2026-11-12: "a couple of beats... leave the mechanisms established for multiple usages"), laid past
#--- the river inside: their length, five of the vault's 1400 so its sheets keep their rhythm to the mouth; the chute's run and fall,
#--- under 33 degrees at its steepest so the ground stays a floor; the high ground the ladder reaches, out of any jump's reach;
#--- how far west of that face the ladder's foot stands, so his body climbs it clear of the rock; how it leans and where it rests.
DEEPER = 7000
CHUTE_LONG, CHUTE_DROP = 2000, 820
HIGH = 560
LADDER_BACK, LADDER_LEAN, LADDER_REST = 88, -4, 6
#--- In the cave (PUZZLES_PLAN.md L4-3): the bed under the old shelter, the fire pit, the torches, the leaves the wind piled at the
#--- back, the dead vine across the back gallery and the forked post with the machete at it.
BED_X, FIRE_X, TORCHES_X, LEAF_PILE_X, VINE_X, POST_X = CAVE + 1580, CAVE + 1940, CAVE + 2110, CAVE + 2270, CAVE + 2560, CAVE + 2900
#--- Gómez asleep on his own leaves west of the bed, on the plane behind Martí's line (Fabio, 2026-12-06): he was there, and he shows
#--- Martí what the cave is for. GENERAL_BACK px behind the line, laid at GENERAL_TILT degrees into the plane, shortened by the slant.
GENERAL_X, GENERAL_BACK, GENERAL_TILT, GENERAL_SQUASH = CAVE + 1110, 30, 7, 0.82
#--- How far his body lies over the foot of his bed of leaves.
GENERAL_ON_BED = 14
#--- The cleft at the farallón's foot, and the water the night brings into the arm: its surface, 10 under the west bank.
CLEFT_X, RISEN = CAVE - 170, -660
#--- The vera from its west end: his bed under the rock, where he lands, the fire.
BANK_BED, BANK_LAND, BANK_FIRE = 20, 330, 570
#--- The sky's day: night at the house until NIGHT_END, the dusk coming on from DUSK_FROM.
NIGHT_END, DUSK_FROM = 3000, 17400
TOP_Y = -1700


class Profile:
    """The walk line built a feature at a time from the west: flats, slopes, rock faces, grietas and pozas.
    Records each face, pit and pool, and each flat (x0, x1, y), for the dressing to find."""

    def __init__(self, x, y):
        self.rnd = np.random.default_rng(1895412)
        self.pts = [(x, y)]
        self.faces, self.pits, self.pools, self.flats, self.scours = [], [], [], [], []
        self.owed = 0.0

    @property
    def x(self):
        return self.pts[-1][0]

    @property
    def y(self):
        return self.pts[-1][1]

    def flat(self, dx, amp=None, period=None, owed=True):
        """Near level, as rock and earth are: a few pixels of wander, each flat its own, so no shelf is ruled flat. Pays back what the
        last face's foot and shoulder took, so the features after it stay where they were laid."""
        amp = self.rnd.uniform(2, 9) if amp is None else amp
        period = self.rnd.uniform(140, 460) if period is None else period
        if owed:
            dx, self.owed = max(40.0, dx - self.owed), 0.0
        x0, y0 = self.x, self.y
        n = max(1, int(dx // 100))
        for k in range(1, n + 1):
            t = k / n
            self.pts.append((x0 + dx * t, y0 + amp * math.sin(math.pi * t) * math.sin(2 * math.pi * (x0 + dx * t) / period)))
        self.pts[-1] = (x0 + dx, y0)
        self.flats.append((x0, x0 + dx, y0))
        return self

    def slope(self, dx, dy):
        """A rise or fall in the ground, some bellied out and some hollowed, by where the midpoint lies."""
        x0, y0 = self.x, self.y
        mid = self.rnd.uniform(0.3, 0.7)
        self.pts += [(x0 + dx * 0.5, y0 + dy * mid), (x0 + dx, y0 + dy)]
        return self

    #--- The tallest face a plain jump gets over (his feet rise about 135): a taller rise is broken into tiers.
    TIER = 105

    def step(self, dy, kind='rock'):
        """A rock rise. One taller than a jump, going up, is broken into tiers, as such rock weathers: between two tiers a shelf short
        or long, level or tilted, or a ramp of rubble, or a block fallen on it. No two rises climb alike (Fabio, 2026-11-10: "these
        steps look terrible", the tiers stacked like stairs)."""
        h = abs(dy)
        if kind == 'fall' and dy < 0:
            return self.falls(h)
        if dy > 0 or kind in ('roots', 'cave') or h <= self.TIER:
            return self.face(dy, kind)
        #--- Tiers of very uneven height; a ramp takes some of the rise, so the faces above it are lower.
        n, tries = math.ceil(h / self.TIER), 0
        while True:
            shelves = self.rnd.choice(['tilt', 'ramp', 'block'], n - 1, p=[0.3, 0.45, 0.25])
            tilts = np.where(shelves == 'ramp', self.rnd.uniform(22, 60, n - 1), self.rnd.uniform(0, 14, n - 1))
            parts = self.rnd.uniform(0.35, 1.65, n)
            parts = parts / parts.sum() * (h - tilts.sum())
            if parts.max() <= self.TIER and parts.min() >= 20:
                break
            tries += 1
            n += tries % 30 == 0
        for k, part in enumerate(parts):
            if k:
                shelf = shelves[k - 1]
                if shelf == 'ramp':
                    self.slope(self.rnd.uniform(55, 140), -tilts[k - 1])
                elif shelf == 'block':
                    self.slope(self.rnd.uniform(20, 70), -tilts[k - 1])
                    self.hump(self.rnd.uniform(26, 58), self.rnd.uniform(8, 19))
                    self.slope(self.rnd.uniform(8, 30), self.rnd.uniform(-2, 2))
                else:
                    self.slope(self.rnd.uniform(24, 160), -tilts[k - 1])
                #--- A shelf longer than the old ones' mean is paid back out of the next flat, as a face's width is.
                self.owed += max(0.0, self.x - x_shelf - 77)
            self.face(-part, kind)
            x_shelf = self.x
        return self

    #--- A worn fall's tallest tier: lower than a dry face's, since its scour hollow adds to it.
    FALL_TIER = 95

    def falls(self, h):
        """A dry fall of the Tacre: uneven tiers of water-worn rock, the slabs between them long or short and tilted, each with its scour
        hollow at the foot."""
        n, tries = math.ceil(h / self.FALL_TIER), 0
        while True:
            tilts = self.rnd.uniform(6, 24, n - 1)
            parts = self.rnd.uniform(0.7, 1.3, n)
            parts = parts / parts.sum() * (h - tilts.sum())
            if parts.max() <= self.FALL_TIER + 2:
                break
            tries += 1
            n += tries % 30 == 0
        for k, part in enumerate(parts):
            if k:
                self.slope(self.rnd.uniform(40, 130), -tilts[k - 1])
            self.worn(-part, scour=k == 0)
        return self

    def worn(self, dy, scour=True):
        """One water-worn face: a scour hollow scooped at its foot (or, without one, the floor rounding up into it), the rock rising smooth
        and rolling over like a whale's back into a polished slab. Going down, the same turned round and with no hollow."""
        x0, y0 = self.x, self.y
        h = abs(dy)
        rnd = self.rnd
        scour = scour and dy < 0
        S, Ls = (rnd.uniform(10, 18), rnd.uniform(70, 110)) if scour else (0.0, rnd.uniform(14, 24))
        if scour:
            shape = [(Ls * f, -S * d) for f, d in ((0.2, 0.45), (0.4, 0.9), (0.6, 1.0), (0.8, 0.75))]
            base = -0.3 * S
        else:
            #--- No hollow: the floor rounds up into the face, as in a bowl.
            fr = min(30.0, 0.25 * h)
            Ls = max(Ls, fr + 4)
            shape = [(Ls - fr + fr * math.sin(a), fr - fr * math.cos(a)) for a in (0.5, 0.9, 1.25)]
            base = fr
        shape.append((Ls, base))
        #--- The whale's back: a quarter ellipse, upright at its foot and level at its crown, leaning back a little.
        R, lean, e = rnd.uniform(25, 80), rnd.uniform(0, 25), rnd.uniform(3, 7)
        for t in np.linspace(0, 1, 9)[1:]:
            a = t * math.pi / 2
            shape.append((Ls + lean * t + R * (1 - math.cos(a)), base + (h - e - base) * math.sin(a)))
        u0 = shape[-1][0]
        L2 = rnd.uniform(30, 60)
        for f in (0.5, 1.0):
            shape.append((u0 + L2 * f, h - e + e * (f * (2 - f))))
        shape[-1] = (shape[-1][0], h)
        U = shape[-1][0]
        seam = W * math.ceil((x0 - 20) / W)
        if seam <= x0 + U + 20:
            self.flat(seam + 25 - x0, owed=False)
            x0 = self.x
        if dy < 0:
            self.pts += [(x0 + u, y0 - v) for u, v in shape]
            wall = x0 + Ls + R * 0.3
            if scour:
                self.scours.append(dict(x0=x0, x1=x0 + Ls, rim=y0, floor=y0 + S))
        else:
            self.pts += [(x0 + U - u, y0 + h - v) for u, v in reversed(shape[:-1])] + [(x0 + U, y0 + h)]
            wall = x0 + U - Ls - R * 0.3
        self.owed += max(0.0, U - 50)
        self.faces.append(dict(x=x0, x1=x0 + U, wall=wall, top=min(y0, y0 + dy), foot=max(y0, y0 + dy), up=dy < 0, kind='fall'))
        return self

    def face(self, dy, kind):
        """One rock face, in one of four shapes so no two climbs read the same: weathered, a dome, a crag, a leaning slab."""
        x0, y0 = self.x, self.y
        h = abs(dy)
        steep = kind in ('roots', 'cave')
        style = 'weathered' if steep else str(self.rnd.choice(['weathered', 'dome', 'crag', 'slab', 'broken'], p=[0.22, 0.12, 0.16, 0.2, 0.3]))
        shape, wall_u = getattr(self, style)(h, steep)
        #--- Forward and upward only, and exactly h at the end, whatever the jitter left.
        for k in range(1, len(shape)):
            shape[k] = (max(shape[k][0], shape[k - 1][0] + 1.0), max(shape[k][1], shape[k - 1][1]))
        shape[-1] = (shape[-1][0], h)
        U = shape[-1][0]
        #--- Never across the seam between two ground pieces: a little more level ground first.
        seam = W * math.ceil((x0 - 20) / W)
        if seam <= x0 + U + 20:
            self.flat(seam + 25 - x0, owed=False)
            x0 = self.x
        if dy < 0:
            self.pts += [(x0 + u, y0 - v) for u, v in shape]
            wall = x0 + wall_u
        else:
            self.pts += [(x0 + U - u, y0 + h - v) for u, v in reversed(shape[:-1])] + [(x0 + U, y0 + h)]
            wall = x0 + U - wall_u
        self.owed += max(0.0, U - 50)
        self.faces.append(dict(x=x0, x1=x0 + U, wall=wall, top=min(y0, y0 + dy), foot=max(y0, y0 + dy), up=dy < 0, kind=kind, style=style))
        return self

    def weathered(self, h, steep):
        """A scree apron at its foot, the face leaning back with a bulge or a hollow in it, the lip rolling over into a sloping shoulder."""
        rnd = self.rnd
        #--- The scree: concave, a run of 30-55 rising a little.
        T, t = rnd.uniform(30, 55), min(16.0, 0.12 * h)
        shape = [(T * s, t * s * s) for s in (0.35, 0.7, 1.0)]
        #--- The shoulder: the lip's arc stops at about 27 degrees and eases off to level over L.
        r = min(30.0, max(14.0, 0.25 * h))
        L = rnd.uniform(40, 80) * (0.6 if steep else 1.0)
        a_end = 1.1
        v_top = h - 0.25 * L - r * math.sin(a_end)
        lean = h * (rnd.uniform(0.04, 0.1) if steep else rnd.uniform(0.1, 0.25))
        bulge = h * rnd.uniform(-0.06, 0.1)
        m = max(3, int(h // 30))
        for k in range(1, m + 1):
            s = k / m
            u = T + lean * s - bulge * math.sin(math.pi * s) + rnd.uniform(-2.5, 2.5)
            v = t + (v_top - t) * s + rnd.uniform(-3, 3) * (k < m)
            shape.append((max(shape[-1][0] + 1.0, u), max(shape[-1][1] + 2.0, v)))
        cx, cy = shape[-1][0] + r, shape[-1][1]
        for a in (0.3, 0.6, 0.85, a_end):
            shape.append((cx - r * math.cos(a), cy + r * math.sin(a)))
        u0, v0 = shape[-1]
        for s in (0.25, 0.5, 0.75, 1.0):
            shape.append((u0 + L * s, v0 + 0.5 * L * (s - s * s / 2)))
        return shape, T + lean / 2

    def dome(self, h, steep):
        """A rounded boss of rock: upright out of a small hollow at its foot, swelling and rolling over in one wide curve."""
        rnd = self.rnd
        T = rnd.uniform(6, 22)
        shape = [(T * 0.5, 1.0), (T, 3.0)]
        Ru, e = h * rnd.uniform(0.35, 0.8), rnd.uniform(2, 6)
        for a in np.linspace(0, math.pi / 2, 10)[1:]:
            shape.append((T + Ru * (1 - math.cos(a)), 3.0 + (h - e - 3.0) * math.sin(a)))
        shape.append((shape[-1][0] + rnd.uniform(20, 60), h))
        return shape, T + Ru * 0.15

    def crag(self, h, steep):
        """Sharp rock: a near-upright face in straight facets that kink where the beds break, perhaps a narrow ledge in it, a square lip."""
        rnd = self.rnd
        T = rnd.uniform(3, 18)
        shape = [(T * 0.6, 1.0), (T, min(6.0, 0.05 * h))]
        cap = rnd.uniform(0, 7)
        notch = h > 70 and rnd.random() < 0.45
        n = int(rnd.integers(2, 4))
        cuts = np.sort(rnd.uniform(0.2, 0.8, n - 1))
        u, v0 = shape[-1]
        rise = h - cap - v0
        lean = h * rnd.uniform(0.0, 0.14)
        for k, c in enumerate(list(cuts) + [1.0]):
            u += lean / n + rnd.uniform(-3, 5)
            shape.append((u, v0 + rise * c))
            if notch and k == 0:
                u += rnd.uniform(10, 22)
                shape.append((u, v0 + rise * c + rnd.uniform(1, 4)))
        #--- The lip square, or broken back a few pixels.
        u += cap * rnd.uniform(0.3, 1.2)
        shape.append((u, h - rnd.uniform(0, 2)))
        shape.append((u + rnd.uniform(14, 50), h))
        return shape, T + lean / 2

    def broken(self, h, steep):
        """Rock in beds: two or three risers, each near upright and chipped, with a narrow ledge between, as strata break back."""
        rnd = self.rnd
        T = rnd.uniform(4, 16)
        shape = [(T * 0.5, 1.0), (T, 3.0)]
        m = int(rnd.integers(2, 4)) if h > 50 else 2
        levels = list(np.sort(rnd.uniform(0.18, 0.82, m - 1))) + [1.0]
        u, v = shape[-1]
        for c in levels:
            top = 3.0 + (h - 3.0) * c
            for f in (0.35, 0.7):
                shape.append((u + rnd.uniform(0.5, 4.0), v + (top - v) * f + rnd.uniform(-2, 2)))
                u = shape[-1][0]
            u += rnd.uniform(1, 7)
            shape.append((u, top))
            if c < 1.0:
                ledge = rnd.uniform(6, 24)
                shape.append((u + ledge * 0.5, top + rnd.uniform(0, 2)))
                u += ledge
                shape.append((u, top + rnd.uniform(0, 3)))
            v = shape[-1][1]
        shape.append((u + rnd.uniform(16, 50), h))
        return shape, T + 3

    def slab(self, h, steep):
        """A bed of rock tilted up: one straight face leaning well back, its top edge crisp, the slab's back running on level."""
        rnd = self.rnd
        T, t = rnd.uniform(10, 30), rnd.uniform(2, 6)
        lean = h * rnd.uniform(0.24, 0.4)
        c = rnd.uniform(2, 6)
        shape = [(T * 0.5, t * 0.3), (T, t), (T + lean * 0.5 + rnd.uniform(-2, 2), t + (h - c - t) * 0.5),
                 (T + lean, h - c), (T + lean + c * 1.5, h - c * 0.3), (T + lean + c * 1.5 + rnd.uniform(20, 60), h)]
        return shape, T + lean / 2

    def wall(self, dy):
        """A sheer face a few pixels wide, a little broken, as the notch's: the ledge catch finds its lip from below, and water
        stands against it."""
        rnd = self.rnd
        h = abs(dy)
        shape = [(2, 6), (4 + rnd.uniform(-1, 1), h * 0.3 + rnd.uniform(-6, 6)), (5.5 + rnd.uniform(-1, 1), h * 0.62 + rnd.uniform(-6, 6)), (7.5, h - 6), (10, h)]
        x0, y0 = self.x, self.y
        seam = W * math.ceil((x0 - 20) / W)
        if seam <= x0 + 30:
            self.flat(seam + 25 - x0, owed=False)
            x0 = self.x
        if dy < 0:
            self.pts += [(x0 + u, y0 - v) for u, v in shape]
        else:
            self.pts += [(x0 + 10 - u, y0 + h - v) for u, v in reversed(shape[:-1])] + [(x0 + 10, y0 + h)]
        self.faces.append(dict(x=x0, x1=x0 + 10, wall=x0 + 5, top=min(y0, y0 + dy), foot=max(y0, y0 + dy), up=dy < 0, kind='wall', style='crag'))
        return self

    def pit(self, w, d, kind='thorns'):
        """A grieta, or in the bed a pothole (kind 'water') worn smooth, which is climbed out of by its falls."""
        x0 = self.x
        if kind == 'water':
            self.worn(d, scour=False)
        else:
            self.step(d, 'pit')
        self.flat(max(110, w - 2 * (self.x - x0)), owed=False)
        self.owed = 0.0
        floor_x0 = self.flats[-1][0]
        n0 = len(self.faces)
        self.step(-d, 'fall' if kind == 'water' else 'pit')
        #--- The floor runs to where the way out starts, past any level ground a seam put before it.
        floor_x1 = self.faces[n0]['x']
        self.pits.append(dict(x0=floor_x0, x1=floor_x1, rim=self.y, floor=self.y + d, kind=kind))
        return self

    def poza(self, w, d):
        x0, rim = self.x, self.y
        self.slope(70, d).flat(w - 140, owed=False).slope(70, -d)
        self.pools.append(dict(x0=x0, x1=x0 + w, rim=rim, floor=rim + d))
        return self

    def hump(self, w, h):
        return self.slope(w / 2, -h).slope(w / 2, h)

    def to(self, x):
        assert x - self.x >= 60, f'the line is at {self.x:.0f}, past {x}'
        self.owed = 0.0
        return self.flat(x - self.x, owed=False)

    def at(self, x):
        xs, ys = zip(*self.pts)
        return float(np.interp(x, xs, ys))

    def on_flat(self, x, w):
        """The flat under a drawing w wide put at x, or None."""
        for x0, x1, y in self.flats:
            if x0 <= x and x + w <= x1:
                return y
        return None

    def spend(self, feature):
        """Draws what a feature would have drawn and lays nothing, so one laid in its place from its own seed leaves the shapes of
        everything after it as they were."""
        q = Profile(self.x, self.y)
        q.rnd = self.rnd
        feature(q)
        return self

    def clear_of_seams(self, span):
        seam = W * math.ceil((self.x - 20) / W)
        assert seam > self.x + span + 20, f'a feature {span:.0f} wide at {self.x:.0f} would cross the seam at {seam}'

    def notch(self, d, floor):
        """The tumba's grieta (PUZZLES_PLAN.md L4-1): sheer both sides and narrow, so the trunk stood at its near lip spans it as it
        falls east; its far face one climb by the ledge. Recorded as `tumba`: the lip, the rim and the far rim."""
        rnd = np.random.default_rng(1895414)
        x0, y0 = self.x, self.y
        self.clear_of_seams(24 + floor + 10)
        #--- The near face broken, as rock breaks: bulges and shelves of a few pixels down it.
        self.pts += [(x0 + 3, y0 + 7)] + [(x0 + u + rnd.uniform(-1, 1), y0 + d * f + rnd.uniform(-5, 5))
                                         for u, f in ((6, 0.18), (8, 0.36), (12, 0.5), (14, 0.68), (17, 0.84))] + [(x0 + 20, y0 + d - 4), (x0 + 24, y0 + d)]
        self.faces.append(dict(x=x0, x1=x0 + 24, wall=x0 + 10, top=y0, foot=y0 + d, up=False, kind='pit', style='crag'))
        fx0 = self.x
        self.pts += [(fx0 + floor * 0.5, y0 + d + rnd.uniform(-3, 3)), (fx0 + floor, y0 + d)]
        self.flats.append((fx0, fx0 + floor, y0 + d))
        x1 = self.x
        #--- Sheer, so the ledge catch, which feels for the top just past his hands, finds its lip from the floor.
        self.pts += [(x1 + 2, y0 + d - 6), (x1 + 4, y0 + d * 0.5 + rnd.uniform(-6, 6)), (x1 + 6, y0 + 5), (x1 + 10, y0)]
        self.faces.append(dict(x=x1, x1=x1 + 10, wall=x1 + 4, top=y0, foot=y0 + d, up=True, kind='pit', style='crag'))
        self.pits.append(dict(x0=fx0, x1=x1, rim=y0, floor=y0 + d, kind='thorns'))
        self.deadfall = dict(lip=x0, rim=y0, far=x1 + 10)
        return self

    def drop(self, h):
        """The knoll's east end cut sheer, the bank the hollow jagüey's roots hold (L4-2). Recorded as `knoll`: its lip, its top, where
        the cut's foot ends and the ground there."""
        x0, y0 = self.x, self.y
        self.clear_of_seams(22)
        self.pts += [(x0 + 3, y0 + 10), (x0 + 8, y0 + h * 0.35), (x0 + 12, y0 + h * 0.7), (x0 + 16, y0 + h - 4), (x0 + 22, y0 + h)]
        self.faces.append(dict(x=x0, x1=x0 + 22, wall=x0 + 8, top=y0, foot=y0 + h, up=False, kind='rock', style='crag'))
        self.knoll = dict(lip=x0, top=y0, foot=x0 + 22, ground=y0 + h)
        return self


def round_corner(pts, x, y, r):
    """The corner of the line nearest x, y worn round: the line from r before it to r after it becomes one curve through both,
    bowed toward the corner. A hollow that holds water gets its floor's corners so, since water in a square hollow is a box
    (Fabio, 2026-11-11: "water with square corners")."""
    i = min(range(len(pts)), key=lambda k: (pts[k][0] - x) ** 2 + (pts[k][1] - y) ** 2)
    if math.hypot(pts[i][0] - x, pts[i][1] - y) > 12:
        raise SystemExit(f'no corner of the line near {x:.0f},{y:.0f}')

    def along(step):
        """The point r along the line from the corner, and the last vertex passed on the way."""
        left, k, at = r, i, pts[i]
        while 0 < k + step < len(pts) - 1:
            nxt = pts[k + step]
            seg = math.hypot(nxt[0] - at[0], nxt[1] - at[1])
            if seg >= left:
                f = left / seg
                return (at[0] + (nxt[0] - at[0]) * f, at[1] + (nxt[1] - at[1]) * f), k
            left, k, at = left - seg, k + step, nxt
        return at, k

    (a, ka), (b, kb) = along(-1), along(1)
    c = pts[i]
    curve = [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in np.linspace(0, 1, 9)]
    #--- Never doubling back in x, which a walk line cannot.
    for k in range(1, len(curve)):
        curve[k] = (max(curve[k][0], curve[k - 1][0] + 0.5), curve[k][1])
    pts[ka:kb + 1] = curve


def profile():
    p = Profile(0, 690)
    #--- The house (0-2400), at night.
    p.flat(1700, 6, 900).slope(500, -80).flat(200)
    #--- Los repechos (2400-7000): up 1500, at dawn. A step he gets up by the ledge is 200 at most; a taller face has roots.
    p.slope(250, -110).flat(150).step(-170).flat(200).slope(260, -110).flat(120)
    p.pit(170, 200).flat(200).step(-200).flat(170).slope(260, -140).flat(180)
    #--- The lazo waits on the shelf at the roots' top; the tumba stands at the lip of the narrow grieta after the long shelf.
    p.step(-360, 'roots').flat(240).slope(200, 50).flat(120).step(-190).flat(420)
    p.spend(lambda q: q.pit(180, 220)).notch(200, 150).flat(180).step(-210).flat(160).slope(300, -60).to(7600)
    #--- El monte claro (7000-11200): the high shoulder, a knoll cut sheer at its east end where the hollow jagüey stands.
    p.flat(1000, 14, 900).slope(440, -270).flat(380, 8).spend(lambda q: q.slope(320, 150)).drop(270).to(11260)
    #--- La bajada (11200-14400): down to the Tacre.
    p.step(200).flat(250).slope(300, 150).flat(200).step(220).flat(160)
    p.pit(170, 200).flat(220).step(420, 'roots').flat(160).slope(320, 200).flat(160).step(180).flat(120).slope(360, 170).to(14400)
    #--- El cauce del Tacre (14400-20200): up the stony bed, its pozas and dry falls.
    p.flat(220).poza(380, 40).flat(120).step(-180, 'fall').flat(150)
    p.pit(160, 180, 'water').flat(180).step(-190, 'fall').flat(150).slope(200, -60).flat(200).step(-190, 'fall').flat(150)
    p.poza(420, 40).flat(120).pit(170, 180, 'water').flat(180).step(-160, 'fall').flat(200).slope(200, -40)
    p.hump(180, 20).to(SLOPE)
    #--- La cuesta (20200-23400): the second mountain, up its flank by tiers, a grieta and roots, over the shoulder into the saddle.
    p.flat(150).slope(240, -60).flat(100).step(-130).flat(120).slope(260, -80).flat(100)
    p.pit(170, 190).flat(130).step(-160).flat(110).slope(220, -50).flat(110).step(-250, 'roots').flat(40)
    p.slope(170, 120).flat(40).step(110).to(CLIFF)
    #--- El brazo del Tacre (23400-25600): the west bank, down by tiers into the arm's dry bed, the rock pillar standing in it, up by
    #--- tiers to the farallón's ledge, the cleft at its foot and the mouth (PUZZLES_PLAN.md L4-4).
    p.flat(200)
    for _ in range(3):
        p.step(120).flat(70, owed=False)
    p.flat(380, owed=False)
    #--- The bed runs on under a ledge of the farallón (`pillar`), out of reach from it, 60 over the water once it has risen.
    x0 = p.x
    p.flat(740, amp=4, period=310, owed=False)
    p.pillar = dict(x0=x0 + 260, x1=x0 + 410, top=-720.0, x=x0 + 260)
    p.step(-460)
    p.east_top = p.x
    p.to(CAVE)
    #--- La cueva: the mouth, a step down inside, the camp, the back gallery past it, the back wall.
    p.flat(1360).step(80, 'cave').flat(1680, owed=False)
    p.cave_end = p.x
    p.step(-600, 'cave').flat(150, owed=False)
    #--- The chamber past the cleft (Fabio, 2026-11-10: "he moving to another place in the cave, not sleeping again"): behind the
    #--- back wall's rock, the ledge the cleft lets him out on, tiers down to the water the night brought in, a root climb, tiers
    #--- down to its mouth on the vera. Its pool is kept apart from the Tacre's, so the cauce's water and heron stay there.
    p.step(600, 'cave')
    p.chamber = p.x
    p.flat(380, owed=False).step(80).flat(120, owed=False).step(80).flat(100, owed=False)
    p.poza(520, 70)
    p.chamber_pool = p.pools.pop()
    p.flat(160, owed=False).step(-110).flat(90, owed=False).step(-250, 'roots').flat(300, owed=False)
    inner(p)
    deeper(p)
    p.step(120).flat(100, owed=False).step(120).flat(100, owed=False).step(100).flat(700, owed=False)
    p.chamber_mouth = p.x
    #--- La vera del río (BANK_X): out of the chamber's mouth onto the bank, the river's edge, the rock again.
    p.to(BANK_X).flat(900, owed=False)
    p.bank = p.x - 900
    p.slope(120, 60).flat(450, owed=False).slope(120, -60)
    p.river = (p.x - 690, p.x)
    p.flat(150, owed=False).step(-700, 'cave').to(END + 1600)
    #--- Every hollow that holds water has its floor's corners worn round, so its water is not a box.
    for q in [x for x in p.pits if x['kind'] == 'water']:
        round_corner(p.pts, q['x0'], q['floor'], 55)
        round_corner(p.pts, q['x1'], q['floor'], 40)
    for q in p.pools + [p.chamber_pool]:
        round_corner(p.pts, q['x0'] + 70, q['floor'], 42)
        round_corner(p.pts, q['x1'] - 70, q['floor'], 42)
    for a, b, bed in ((p.sima['west']['x1'], p.sima['east']['x'], p.sima['bed']), (p.jam['west']['x1'], p.jam['east']['x'], p.jam['bed']),
                      (p.stream['drop']['x1'], p.stream['east']['x'], p.stream['bed'])):
        #--- The flooded sima's less, since roots stand at the foot of its walls.
        r = 36 if a == p.sima['west']['x1'] else 58
        round_corner(p.pts, a, bed, r)
        round_corner(p.pts, b, bed, r)
    #--- Worked rough everywhere but where a puzzle or the cave is measured: the lazo's flat, the tumba's notch, the jagüey's cut,
    #--- the root climbs, the ledge over the arm, and the cave and the vera.
    keep = [(SNARE_X - 120, SNARE_X + 220), (p.deadfall['lip'] - 40, p.deadfall['far'] + 40), (p.knoll['lip'] - 40, p.knoll['foot'] + 60),
            (p.pillar['x0'] - 60, p.pillar['x1'] + 60), (CAVE - 260, END + 1600)]
    keep += [(f['x'] - 30, f['x1'] + 30) for f in p.faces if f['kind'] == 'roots']
    p.pts = rough(p, keep)
    return p


def inner(p):
    """The inner galleries (Fabio, 2026-11-12: "add 5000 pixels of cave with some water and puzzles before he sees the light of
    day"), laid between the chamber's root climb and the tiers down to its mouth, from a stream of their own so those tiers are
    as they were. West to east: a gallery going down; a sima with the night's water in it, crossed by the roots hanging over
    it (`sima`); a second sima with a trunk the flood jammed upright at its lip (`jam`); the way down to the river inside the
    rock, its shallows, its deep and the sheer wall the water stands against (`stream`). INNER long, ending as high as it began."""
    was, p.rnd = p.rnd, np.random.default_rng(1895431)
    x0, y0 = p.x, p.y
    p.flat(100, owed=False).slope(420, 60).flat(240, owed=False)
    #--- The flooded sima: sheer both sides, roots down each wall for whoever falls in.
    rim = p.y
    p.wall(SIMA_DEEP).flat(SIMA_WIDE - 20, 3, 260, owed=False).wall(-SIMA_DEEP)
    west, east = p.faces[-2], p.faces[-1]
    p.sima = dict(lip=west['x'], far=east['x1'], rim=rim, bed=rim + SIMA_DEEP, west=west, east=east)
    p.flat(260, owed=False).slope(240, -10).flat(380, owed=False)
    #--- The jammed trunk's sima: the trunk stands on its lip, and cut loose lies from the lip onto the far rim.
    rim = p.y
    p.wall(JAM_DEEP).flat(JAM_GAP - 20, 3, 190, owed=False).wall(-JAM_DEEP)
    west, east = p.faces[-2], p.faces[-1]
    p.jam = dict(lip=west['x'], far=east['x1'], rim=rim, bed=rim + JAM_DEEP, west=west, east=east)
    #--- Down to the river: a drop, a slope, the shelf the stranded trunk lies off.
    p.flat(260, owed=False).step(100).flat(180, owed=False).slope(300, 88).flat(260, owed=False)
    shelf = p.x
    #--- The bank 12 over the water, the shallows 40 under it, the deep, the wall STREAM_WALL over the water.
    surface = p.y + 12
    p.slope(90, 52).flat(400, 2, 170, owed=False).wall(STREAM_DEEP - 40)
    drop = p.faces[-1]
    p.flat(560, 3, 230, owed=False).wall(-(STREAM_DEEP + STREAM_WALL))
    east = p.faces[-1]
    p.stream = dict(shelf=shelf, surface=surface, drop=drop, east=east, bed=surface + STREAM_DEEP, rim=p.y)
    assert abs(p.y - y0) < 1, (p.y, y0)
    p.rnd = was
    p.to(x0 + INNER)


def deeper(p):
    """The deeper galleries (PUZZLES_PLAN.md L4-6; Fabio, 2026-11-12), past the river inside, from a stream of their own so what
    comes after is as it was. West to east: a gallery; the chute, a smooth fall of wet rock he goes down on his seat (`chute`); the
    low gallery at its foot (`boards`, where the boarded way stood before it went to L2); a sheer face HIGH tall with the old ladder at its foot
    (`ladder`); the high ground, and tiers back up to where the stretch began. DEEPER long, ending as high as it began."""
    was, p.rnd = p.rnd, np.random.default_rng(1895450)
    x0, y0 = p.x, p.y
    p.flat(600, 3, 260, owed=False)
    #--- A smoothstep: level at the lip, steepest halfway, level at the foot, so he sits down as it steepens and stands as it ends.
    top = p.x
    p.pts += [(top + CHUTE_LONG * t, y0 + CHUTE_DROP * t * t * (3 - 2 * t)) for t in np.linspace(0, 1, 51)[1:]]
    p.chute = dict(x0=top, x1=top + CHUTE_LONG, top=y0, foot=y0 + CHUTE_DROP)
    low = p.y
    p.flat(1600, 3, 300, owed=False)
    p.boards = dict(x=p.chute['x1'] + 760, floor=low)
    p.wall(-HIGH)
    face = p.faces[-1]
    p.ladder = dict(foot=face['x'] - LADDER_BACK, floor=low, face=face['x'], top=p.y)
    p.flat(1200, 4, 320, owed=False)
    p.high = (p.flats[-1][0], p.flats[-1][1], p.y)
    p.step(-(CHUTE_DROP - HIGH))
    #--- The tiers come out a pixel or two off; a short slope takes up the rest.
    p.flat(160, owed=False).slope(80, y0 - p.y)
    assert abs(p.y - y0) < 0.01, (p.y, y0)
    p.rnd = was
    p.to(x0 + DEEPER)


def rough(p, keep):
    """The line worked as rock and earth are, at every scale, from a stream of its own: a long swell, a mid wander and a fine grain
    on every segment, more on the faces than on the flats, and the lips of the rises chipped back in two facets. Nothing changes
    inside `keep` (the spans the puzzles and the cave are measured on), and every vertex the profile laid stays where it was, so
    a face is as tall as it was laid (Fabio, 2026-11-10: "either smooth curve or sharp edge, too homogeneous")."""
    rnd = np.random.default_rng(1895420)

    def wave(n, lo, hi):
        ks = [(2 * math.pi / rnd.uniform(lo, hi), rnd.uniform(0, 2 * math.pi)) for _ in range(n)]
        return lambda s: sum(math.sin(k * s + ph) for k, ph in ks) / math.sqrt(n)
    swell, wander, grain = wave(3, 140, 320), wave(3, 34, 70), wave(3, 13, 22)

    def kept(x):
        return any(a <= x <= b for a, b in keep)

    #--- The lips chipped: where a rise of 30 or more meets the level over it, the corner broken back in two facets.
    pts = list(p.pts)
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        ux, uy, vx, vy = b[0] - a[0], b[1] - a[1], c[0] - b[0], c[1] - b[1]
        La, Lc = math.hypot(ux, uy), math.hypot(vx, vy)
        up_lip = uy < -30 and abs(uy) > 2.5 * ux and abs(vy) < 0.6 * vx
        down_lip = vy > 30 and vy > 2.5 * vx and abs(uy) < 0.6 * ux
        if (up_lip or down_lip) and not kept(b[0]) and min(La, Lc) > 20 and rnd.random() < 0.85:
            c1, c2 = rnd.uniform(8, max(9, min(24, La * 0.4))), rnd.uniform(8, max(9, min(28, Lc * 0.4)))
            if up_lip:
                p1 = (b[0] - ux / La * c1, b[1] - uy / La * c1)
                p3 = (b[0] + vx / Lc * c2, b[1] + vy / Lc * c2)
                p2 = (b[0] + c2 * rnd.uniform(0.25, 0.5), b[1] + c1 * rnd.uniform(0.3, 0.55))
            else:
                p1 = (b[0] - ux / La * c2, b[1] - uy / La * c2)
                p3 = (b[0] + vx / Lc * c1, b[1] + vy / Lc * c1)
                p2 = (b[0] - c2 * rnd.uniform(0.25, 0.5), b[1] + c1 * rnd.uniform(0.3, 0.55))
            out += [p1, p2, p3]
        else:
            out.append(b)
    out.append(pts[-1])
    #--- The wander and the grain along every segment, tapering to nothing at its ends.
    res, s = [out[0]], 0.0
    for a, b in zip(out, out[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        if L >= 24 and not kept(a[0]) and not kept(b[0]):
            k = abs(dy) / max(abs(dx), 1e-6)
            amp = (3.0, 1.2, 0.5) if k < 0.35 else (4.0, 2.5, 1.0) if k < 1.6 else (3.0, 6.0, 3.0)
            nx, ny = -dy / L, dx / L
            n = int(L // 12)
            for i in range(1, n):
                t = i / n
                q = s + t * L
                off = (amp[0] * swell(q) + amp[1] * wander(q) + amp[2] * grain(q)) * math.sin(math.pi * t) ** 0.5
                res.append((a[0] + dx * t + nx * off, a[1] + dy * t + ny * off))
        res.append(b)
        s += L
    #--- x only goes forward.
    clean = [res[0]]
    for x, y in res[1:]:
        clean.append((max(x, clean[-1][0] + 0.5), y))
    return clean


def dense(pts):
    """The line with a point 3px each side of every corner, so the pen's curve through it keeps the corners square."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        turn = abs(math.atan2(b[1] - a[1], b[0] - a[0]) - math.atan2(c[1] - b[1], c[0] - b[0]))
        if turn > 0.5:
            for q in (a, c):
                L = math.hypot(q[0] - b[0], q[1] - b[1])
                if L > 8 and q is a:
                    out.append((b[0] + (a[0] - b[0]) * 3 / L, b[1] + (a[1] - b[1]) * 3 / L))
            out.append(b)
            L = math.hypot(c[0] - b[0], c[1] - b[1])
            if L > 8:
                out.append((b[0] + (c[0] - b[0]) * 3 / L, b[1] + (c[1] - b[1]) * 3 / L))
        else:
            out.append(b)
    out.append(pts[-1])
    #--- x only ever goes forward.
    clean = []
    for x, y in out:
        if clean and x - clean[-1][0] < 0.5:
            continue
        clean.append((x, y))
    return clean


#--- Each stretch's paper and tread, and whether grass grows on it.
STRETCHES = [(0, 'The house', 'umber', 'ocre', True), (2400, 'Los repechos', 'umber', 'ocre', True), (7000, 'El monte claro', 'ocre', 'ocre', True),
             (11200, 'La bajada', 'umber', 'ocre', True), (13800, 'El cauce del Tacre', 'gris', 'gris', False), (SLOPE, 'La cuesta', 'umber', 'ocre', True),
             (CLIFF, 'El farallón', 'gris', 'gris', False), (CAVE, 'La cueva', 'gris', 'gris', False), (BANK_X, 'La vera del río', 'umber', 'ocre', True)]


def stretch(x):
    return [s for s in STRETCHES if s[0] <= x][-1]


def rock_ops(p, rnd, x0, x1):
    """The faces inside a piece drawn as the conglomerate: cobbles set in the step's cut and its beds, a shadow under its lip."""
    ops = []
    for f in p.faces:
        if not x0 + 6 <= f['x'] <= x1 - 10 or f['kind'] == 'cave':
            continue
        #--- The mass is on the high side: east of a step up, west of a step down.
        side = 1 if f['up'] else -1
        xa, xb = (f['wall'] + 4, f['wall'] + 130) if side > 0 else (f['wall'] - 126, f['wall'])
        for _ in range(int((f['foot'] - f['top']) / 6)):
            x, y = rnd.uniform(xa, xb), rnd.uniform(f['top'] + 14, f['foot'] + 40)
            if y > p.at(x) + 12:
                ops.append({'Op': 'pebble', 'At': [round(x, 1), round(y, 1)], 'R': round(float(rnd.uniform(3, 9)), 1), 'Flat': round(float(rnd.uniform(0.55, 0.85)), 2)})
        #--- A worn fall's face is polished, a dome is one boss: no beds ruled across either.
        y = f['top'] + rnd.uniform(26, 44) if f['kind'] != 'fall' and f.get('style') != 'dome' else f['foot']
        while y < f['foot'] - 10:
            a = xa + rnd.uniform(0, 20) if side > 0 else xa + rnd.uniform(20, 50)
            b = a + rnd.uniform(50, 90)
            if all(p.at(q) + 10 < y for q in (a, b)):
                ops.append({'Op': 'outline', 'Points': [[round(a, 1), round(y, 1)], [round((a + b) / 2, 1), round(y + 2, 1)], [round(b, 1), round(y + 3, 1)]], 'Width': 1.2, 'Weight': 0.8})
            y += rnd.uniform(34, 60)
    return ops


def flat_runs(p, x0, x1):
    """Where grass grows in a piece, in its own x: along the line wherever it runs nearly level."""
    runs, cur = [], None
    xs = np.arange(x0, x1 + 1, 8.0)
    ys = [p.at(x) for x in xs]
    for x, a, b in zip(xs, ys, ys[1:]):
        ok = abs(b - a) / 8.0 < 0.9
        if ok and cur is None:
            cur = x
        if not ok and cur is not None:
            if x - cur > 30:
                runs.append([round(cur - x0 + 6), round(x - x0 - 10)])
            cur = None
    if cur is not None:
        runs.append([round(cur - x0 + 6), x1 - x0])
    return runs


def soft(p, x, half=200):
    return float(np.mean([p.at(q) for q in np.arange(x - half, x + half + 1, 20)]))


def bottom_for(p, x0, x1):
    """How far down a piece must be drawn: to the lowest the view goes anywhere it can be seen from, the world's foot at most."""
    lowest = max(p.at(x) for x in np.arange(x0 - 1100, x1 + 1101, 20))
    if lowest + 384 + 170 >= 790:
        return 790
    return int(lowest + 384 + 170)


#--- The mixes a tread's paper wanders through: its own ink, darker, dusty, warmer.
TREAD_MIXES = {'ocre': [[['ocre', 1]], [['ocre', 0.5], ['papel', 0.5]], [['umber', 0.6], ['brown', 0.4]], [['ocre', 0.65], ['brown', 0.35]], [['umber', 1]],
                        [['ocre', 0.7], ['papel', 0.3]]],
               'gris': [[['gris', 1]], [['gris', 0.72], ['papel', 0.28]], [['gris', 0.65], ['umber', 0.35]], [['gris', 0.8], ['negro', 0.2]], [['gris', 0.6], ['ocre', 0.4]],
                        [['gris', 0.86], ['papel', 0.14]]]}


def turn_span(s0):
    """The world x across which the paper turns where the stretch starting at s0 begins: the farallón's grey reaches the saddle."""
    return {SLOPE: (SLOPE - 300, SLOPE + 700), CLIFF: (CLIFF - 450, CLIFF + 50)}.get(s0, (s0 - 600, s0 + 600))


def turns(i):
    """Where the ground's paper (i=2) or the tread's (i=3) turns from one stretch's to the next's: (x0, x1, from, to)."""
    return [turn_span(b[0]) + (a[i], b[i]) for a, b in zip(STRETCHES, STRETCHES[1:]) if a[i] != b[i]]


def ink_at(x, i):
    """The paper or the tread's ink at x, as (from, to, how far turned)."""
    for x0, x1, a, b in turns(i):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            return a, b, t * t * (3 - 2 * t)
    ink = stretch(max(x, 0))[i]
    return ink, ink, 1.0


def tread_wander():
    """Along the whole level, how deep the tread runs behind and in front of his line ([x, far, near]) and the mix its paper is in
    ([x, mix]); where a stretch's tread changes, the mixes of both are blended across that piece."""
    rnd, ext, ext_b = np.random.default_rng(1895413), np.random.default_rng(1895416), np.random.default_rng(1895417)
    depth, x = [], -900.0
    while x < END + 900:
        r = rnd if x < OLD_END + 900 else ext if x < END_B + 900 else ext_b
        depth.append([round(x), round(float(r.uniform(6, 46)), 1), round(float(r.uniform(18, 22)), 1)])
        x += r.uniform(110, 300)
    stops, x, last = [], -900.0, -1
    while x < END + 900:
        was, now, t = ink_at(x, 3)
        #--- Never the same mix twice running.
        r = rnd if x < OLD_END + 900 else ext
        pick = int(r.integers(6))
        while pick == last:
            pick = int(r.integers(6))
        last = pick
        mix = {}
        for ink, part in ((was, 1 - t), (now, t)):
            for name, w in TREAD_MIXES[ink][pick % len(TREAD_MIXES[ink])]:
                mix[name] = mix.get(name, 0) + w * part
        stops.append([round(x), [[n, round(w, 3)] for n, w in mix.items() if w > 0]])
        x += r.uniform(120, 380)
    return depth, stops


def faced(line, depth, x0, x1):
    """The tread's depths [x in piece, far, near] with the band thinned to a few pixels wherever the line climbs or drops steeply,
    so a rock face shows its rock and only a shelf shows a top; its band ran up every riser like a stair's nosing (Fabio,
    2026-11-10: "these steps look terrible")."""
    xs, ys = np.array([q[0] for q in line]), np.array([q[1] for q in line])
    dx, fd, nd = [q[0] for q in depth], [q[1] for q in depth], [q[2] for q in depth]
    out = []
    for x in np.arange(x0 - 12, x1 + 13, 4.0):
        s = abs(float(np.interp(x + 4, xs, ys)) - float(np.interp(x - 4, xs, ys))) / 8.0
        k = float(np.clip((s - 1.2) / 1.8, 0, 1))
        f, n = float(np.interp(x, dx, fd)), float(np.interp(x, dx, nd))
        out.append([round(float(x) - x0), round(f * (1 - 0.85 * k), 1), round(n * (1 - 0.75 * k), 1)])
    return out


def write_plan(p):
    #--- Each piece's cobbles from a seed of its own, so a change to one piece's faces leaves the others' as they were.
    depth, stops = tread_wander()
    line = dense(p.pts)
    xs, ys = zip(*line)
    pieces = []
    for k in range(PIECES):
        x0, x1 = k * W, (k + 1) * W
        inner = [(x - x0, y) for x, y in line if x0 < x < x1]
        pts = [(0, float(np.interp(x0, xs, ys)))] + inner + [(W, float(np.interp(x1, xs, ys)))]
        mid = x0 + W / 2
        _, name, paper, tread, grass = stretch(mid)
        #--- The cave's inner pieces are worked darker; the mouths' pieces are not, so no seam of hatching shows at the farallón's foot
        #--- or where the chamber opens on the vera.
        cave = CAVE <= x0 < BANK_X - 2000
        #--- Bleed: the hatching runs in from past both sides, so no pale fringe shows where two pieces meet.
#--- One buried thing in two pieces of three, the kinds taking turns so no neighbours match: the bee's ribs and bands (his Bee
        #--- sheet) and the older hints between them, the ribs never drawn alike (Fabio, 2026-11-11: every piece was "too much and too
        #--- repetitive", one in three "removed too much"; his pick, halfway).
        hints = [('ribs', 'conduit', 'plates', 'port', 'ribs', 'track', 'plates', 'seam')[(k - k // 3 - 1) % 8]] if k % 3 else []
        ground = {'Hints': hints, 'Pebbles': 2.2 if paper == 'gris' else 1.4, 'Bleed': 40}
        if cave:
            ground.update(Lo=0.3, Hi=0.85)
        elif CAVE <= x0 + W < BANK_X - 2000 or CAVE <= x0 - W < BANK_X - 2000:
            #--- The piece each side of the cave's is worked halfway, so the dark does not begin at a ruled seam (2026-11-11 sweep).
            ground.update(Lo=0.17, Hi=0.72)
        #--- Past Z the stems go on CWA, CWB...
        stem = f'CV{chr(65 + k)}' if k < 26 else f'CW{chr(65 + k - 26)}'
        piece = dict(Stem=stem, Word='ROCK' if paper == 'gris' else 'EARTH', Id=f'the cave ground {k}',
                     Note=f'L4, la cueva de Juan Ramírez: {name.lower()}.', Line=[[round(x, 1), round(y)] for x, y in pts], Paper=paper,
                     Tread={'Paper': tread}, Ground=ground, Bottom=bottom_for(p, x0, x1),
                     Extra=rock_ops(p, np.random.default_rng((1895412, k)), x0, x1))
        #--- Where the stretch's paper changes, it turns across a span about the change instead of at a seam.
        for a, b, was, now in turns(2):
            if a < x1 and x0 < b:
                piece.update(Paper=was, PaperTo=now, PaperAcross=[a - x0, b - x0])
        piece['Tread']['PaperStops'] = [[x - x0, mix] for x, mix in stops if x0 - 500 <= x <= x1 + 500]
        piece['TreadDepth'] = faced(line, [q for q in depth if x0 - 400 <= q[0] <= x1 + 400], x0, x1)
        #--- The earth's depth measured from the line smoothed over 400px, so it runs on under the steps.
        piece['ToneLine'] = [[x - x0, round(soft(p, x))] for x in range(x0, x1 + 1, 40)]
        if paper == 'gris':
            piece['TreadOp'] = dict(Clods=46 if not cave else 18, Patch=0.18)
        else:
            piece['TreadOp'] = dict(Clods=8, Patch=0.16)
        if grass:
            piece['GrassRuns'] = flat_runs(p, x0, x1)
        else:
            piece['Grass'] = False
        pieces.append(piece)
    for path, x, n, part in ((PLAN, 0, N, pieces[:FIRST_B]), (PLAN_B, FIRST_B * W, N_B, pieces[FIRST_B:])):
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(X=x, N=n, Width=W, Pieces=part), f, ensure_ascii=False, indent=1)
            f.write('\n')
    for f in p.faces:
        for k in range(1, PIECES):
            assert not (f['x'] - 20 <= k * W <= f['x1'] + 20), f'face at {f["x"]} on the seam at {k * W}'


class Dress:
    """Drawings placed on the profile's flats, behind at a depth, and in front by where the view is there."""

    def __init__(self, level, p):
        self.place, self.p, self.out, self.level = kit.Place(level), p, [], level

    def g(self, x):
        return self.place.ground(x)

    def cam(self, x):
        return min(0.0, self.g(x) - 384)

    def on(self, id_, x, tex, sink=8, anywhere=False, **kw):
        """Stood on a flat; or, anywhere, on the line where it is, its foot sunk on the high side so it never floats."""
        w, h = kit.size(tex)
        w *= kw.get('Scale', 1)
        y = self.p.on_flat(x, w)
        if y is None and anywhere:
            x, y = self.level_spot(x, w)
        elif y is None:
            #--- Moved to the nearest flat it fits on, never into a grieta.
            fits = [f for f in self.p.flats if f[1] - f[0] >= w + 16 and not any(q['x0'] - 10 <= f[0] <= q['x1'] for q in self.p.pits)]
            nx, y = min(((min(max(x, f[0] + 8), f[1] - w - 8), f[2]) for f in fits), key=lambda c: abs(c[0] - x))
            if abs(nx - x) > 300:
                print(f'  {id_}: {tex} moved {nx - x:+.0f} to a flat')
            x = nx
        #--- On the lowest of the ground under it, and sunk no deeper than the near tread hides at its highest.
        ys = [self.p.at(x + w * f) for f in np.linspace(0.1, 0.9, 9)]
        y, sink = max(ys), min(sink, 18 - (max(ys) - min(ys)))
        o = kit.still(id_, x, y + sink - h * kw.get('Scale', 1), tex, **kw)
        self.out.append(o)
        return o

    def level_spot(self, x, w):
        """The nearest x where the ground under a drawing w wide rises or falls 10 at most, out of any grieta: stood there, its foot
        neither floats nor shows below the tread."""
        #--- The rough line wanders a few pixels even on a shelf: a wide drawing takes a little more where nothing nearer is level.
        for tol in (10, 16):
            for dx in sorted(range(-500, 501, 10), key=abs):
                ys = [self.p.at(x + dx + w * f) for f in np.linspace(0.1, 0.9, 9)]
                if max(ys) - min(ys) <= tol and not any(q['x0'] - 60 <= x + dx + w and x + dx <= q['x1'] + 60 for q in self.p.pits):
                    if abs(dx) > 300:
                        print(f'  moved {dx:+d} from {x:.0f} to level ground')
                    return x + dx, max(ys)
        raise SystemExit(f'no level ground for a drawing {w:.0f} wide near {x:.0f}')

    def behind(self, id_, x, tex, depth, flip=False, **kw):
        o = self.place.behind(id_, x, tex, depth, flip, **kw)
        self.out.append(o)
        return o

    def front(self, id_, x, tex, depth, sway, top, scale=1.0):
        """Standing up out of the foot of the frame, `top` of it showing, wherever the view is here."""
        w, h = kit.size(tex)
        y = 768 - top + depth * self.cam(x + w * scale / 2)
        o = kit.still(id_, x, y, tex, Scale=scale, Depth=depth, Sway=sway)
        self.out.append(o)
        return o

    def hung(self, id_, x, tex, depth, sway, low):
        """Hanging into the top of the frame, its foot `low` down from the top, wherever the view is here."""
        w, h = kit.size(tex)
        y = low - h + depth * self.cam(x + w / 2)
        o = kit.still(id_, x, y, tex, Depth=depth, Sway=sway, SwayPivot=[w // 2, 0])
        self.out.append(o)
        return o

    def add(self, *objs):
        self.out += objs


def house(d):
    """Adela Leyva's house at three in the morning: the bohío with its portal, the naranja agria, plátanos, the mango, the poorer well,
    the talanquera left open on the way out."""
    d.behind('house mango', 160, 'BP144MANGO', 0.8)
    d.behind('house platano back 0', 520, 'BP143PLATANOBACK', 0.86)
    d.on('house hut', 700, 'BP382BOHIOPORTAL', Passable=True)
    d.on('house orange tree', 1380, 'BP469ORANGETREE', sink=10, Passable=True)
    d.on('house well', 1800, 'BP391POZOB', Passable=True)
    d.behind('house platano back 1', 1960, 'BP143PLATANOBACK', 0.9, True)
    d.on('house gate', 2156, 'BP137GATEOPEN', Passable=True)  # 4 left: its card was padded 4 (hills.py)
    d.front('house front platano', 1150, 'BP142PLATANO', 1.3, 1.2, 330)
    d.add(kit.creature('house bats', 'Flock', 1200, 200, 'BP178MURCIELAGO', Scale=0.7, Depth=0.85, Count=5, Frames=2, Beats=8, Pace=170,
                       WakesAtX=600, MinX=1200, MaxX=3400))


def roots_up(d, id_, f, tex, high):
    """Roots down a tall face (tools/ballpen/climbs.py), drawn to its height: the climb itself is drawn with nothing, under them."""
    C = climbs_art
    assert round(f['foot'] - f['top']) == high, (id_, f['foot'] - f['top'], high)
    x = f['wall'] - C.WALL if f['up'] else f['wall'] - (C.W - C.WALL)
    d.add(kit.still(id_ + ' drawn', round(x), round(f['top'] - C.LIP), tex, Passable=True))
    d.add(kit.climb(id_, round(f['wall'] - 52 if f['up'] else f['wall'] - 6), round(f['top'] - 18), round(f['foot']), 70, 'BP488CLIMBCLEAR'))


#--- The dry hillsides' scrub (Fabio, 2026-11-10: "a lot of aroma and marabú in Cuba, and cardón"): scenery only, on his line and
#--- behind it, picked from these by a stream of its own so the rest of the level is as it was. Later the same day, seven shrubs, the
#--- marabú in flower (red catkins) the rarest ("too many of those bushes with red fruit, and they look identical").
SHRUBS = ['BP495MARABU', 'BP496MARABUB', 'BP587MARABUC', 'BP588MARABUD', 'BP497AROMA', 'BP589AROMAB', 'BP590AROMAC']
NEAR = SHRUBS + ['BP241CARDON', 'BP242CARDONB']
NEAR_P = [0.07, 0.13, 0.13, 0.04, 0.11, 0.13, 0.13, 0.13, 0.13]
FAR_P = [0.08, 0.16, 0.16, 0.04, 0.16, 0.2, 0.2]


def scrub(d, name, near, far, seed):
    rnd = np.random.default_rng(seed)
    put, last = [], None
    for k, x in enumerate(near):
        tex = last
        while tex == last:
            tex = NEAR[int(rnd.choice(len(NEAR), p=NEAR_P))]
        last = tex
        #--- Nowhere level enough near: none there.
        try:
            o = d.on(f'{name} scrub {k}', x, tex, anywhere=True, Passable=True)
        except SystemExit:
            continue
        #--- Moved to level ground onto another's place: one there is enough.
        if any(abs(o['Position'][0] - q) < 120 for q in put):
            d.out.remove(o)
        else:
            put.append(o['Position'][0])
    for k, x in enumerate(far):
        tex = last
        while tex == last:
            tex = SHRUBS[int(rnd.choice(len(SHRUBS), p=FAR_P))]
        last = tex
        d.behind(f'{name} scrub behind {k}', x, tex, float(rnd.uniform(0.86, 0.94)), bool(rnd.random() < 0.5),
                 Scale=round(float(rnd.uniform(0.8, 1.1)), 2))


def rises(d):
    """Los repechos at dawn: dry scrub on the rises, cardones and tuna, guano palms behind, outcrops; thorns at the foot of each grieta;
    the roots down the tall face; a guincho over it all."""
    p = d.p
    for k, pit in enumerate(x for x in p.pits if x['x0'] < 7000):
        cx = (pit['x0'] + pit['x1']) / 2
        d.add(kit.still(f'crack thorns {k}', cx - 78, pit['floor'] + 6 - 72 * 0.7, 'BP132THORNS', Scale=0.7, Passable=True, Hurts=8))
    for k, f in enumerate(f for f in p.faces if f['kind'] == 'roots' and f['x'] < 7000):
        roots_up(d, f'cave roots {k}', f, 'BP489ROOTSCVA', 360)
    for k, (x, tex) in enumerate(((2420, 'BP244TUNA'), (3130, 'BP241CARDON'), (3420, 'BP051BOULDERPB'), (2720, 'BP242CARDONB'),
                                  (5110, 'BP241CARDON'), (5470, 'BP244TUNA'), (6250, 'BP051BOULDERPB'), (7200, 'BP242CARDONB'), (7480, 'BP241CARDON'))):
        d.on(f'rises {k}', x, tex, anywhere=True, Passable=True)
    for k, (x, depth, flip) in enumerate(((2900, 0.86, False), (3800, 0.9, True), (4600, 0.88, False), (5800, 0.9, True), (6600, 0.86, False))):
        d.behind(f'guano {k}', x, 'BP246CANA', depth - 0.04, flip, Scale=0.75)
    scrub(d, 'rises', (2600, 3000, 3700, 4250, 5320, 5650, 6880), (2550, 3250, 3900, 4450, 5200, 5900, 6400, 6950), 18951)
    d.behind('rises guasima', 5300, 'BP141GUASIMA', 0.9, True)
    d.behind('rises cupey', 6700, 'BP467CUPEY', 0.92)
    #--- Behind his line, whole: in front on these steep rises only the black tip of the flower stalk showed, floating (2026-11-11 sweep).
    for k, (x, depth) in enumerate(((3300, 0.95), (5000, 0.93), (6500, 0.96))):
        d.behind(f'rises maguey {k}', x, 'BP245MAGUEY', depth, bool(k % 2), Scale=0.7)
    d.add(kit.creature('guincho', 'Flock', 4200, -500, 'BP109GUINCHO', Scale=0.8, Depth=0.5, Count=1, Frames=2, Beats=0.5, Pace=50, WakesAtX=3400,
                       MinX=4200, MaxX=7600))


#--- The wait in the monte claro and the trigger past it; the depth of the bank behind his line.
WAIT_X, LEAVES_X = 7960, 10900
WOODS_BANK_DEPTH = 0.9

#--- The west end of the lazo's noose, on the flat at the foot of the first roots: he comes up the slope to it and has to cross it.
SNARE_X = 4800


def snare(d):
    """El lazo (PUZZLES_PLAN.md L4-1), met first, on the shelf he tops out onto: the bowed yaya is its only sign. Walked into, it takes
    him by the foot until he works free; a stone thrown in from down the slope springs it. Sprung either way, it lies sprung. Stones
    heap back at the first grieta's rim."""
    g = round(max(d.p.at(SNARE_X + k) for k in (0, 42, 84)))
    root = SNARE_X + 102
    gr = round(d.p.at(root))
    d.add(kit.still('snare bent', root - 132, gr + 3 - 116, 'BP473SNAREBENT', Passable=True, BreaksOn='snare.sprung', BreaksInto='Vanish'),
          kit.still('snare sprung', root - 76, gr + 3 - 236, 'BP474SNAREUP', Passable=True, HiddenUntil='snare.sprung',
                    Arrives=dict(Degrees=-38, About=[75, 226], Foot=14, Seconds=0.9, Way='Springs')),
          kit.still('snare', SNARE_X, g + 3 - 22, 'BP475SNARE', ShutTexture='BP476SNARESHUT', Passable=True, HoldsFor=2.2, SnapSignal='snare.sprung',
                    DisarmsOn='snare.sprung'))
    d.add(kit.pickup('rises stones', 4046, round(d.p.at(4100)) - 42, 'BP006STONEPILE', Stone=True, Endless=True))
    d.level['Triggers'].append(dict(Position=[SNARE_X - 6, g - 46], Size=[96, 50], OnEnter='snare.sprung', Requires='Stone', Once=True))
    d.level['Reactions'].append(dict(On='snare.sprung', Shake=2.0))


def deadfall(d):
    """La tumba (L4-1) at the narrow grieta's lip: a dead trunk on a prop over the path. Trodden, it falls west on him and lies on the
    shelf, and he goes down through the thorns and up the far face. Struck high by a stone from back along the shelf, it falls east
    across the grieta and lies as a bridge. Stones heap below the shelf."""
    t = d.p.deadfall
    lip, rim = round(t['lip']), round(t['rim'])
    W, H = traps_art.TRUNK_W, traps_art.TRUNK_H
    d.add(kit.still('deadfall', lip - W, rim + 2 - H, 'BP477DEADFALL', Passable=True,
                    Topples=[dict(On='deadfall.struck', Degrees=90, Seconds=1.1, Lands='deadfall.lands'),
                             dict(On='deadfall.trodden', Degrees=-90, Seconds=0.8, Hurts=15, Lands='deadfall.lands')]),
          kit.still('deadfall prop', lip - W - 92, rim + 4 - 140, 'BP478DEADFALLPROP', Passable=True, BreaksOn='deadfall.falls', BreaksInto='Pieces'))
    d.add(kit.pickup('deadfall stones', 5446, round(d.p.at(5500)) - 42, 'BP006STONEPILE', Stone=True, Endless=True))
    d.level['Triggers'] += [dict(Position=[lip - W - 110, rim - 170], Size=[110, 170], OnEnter='deadfall.trodden', Once=True, Until='deadfall.falls'),
                            dict(Position=[lip - W - 8, rim - 290], Size=[W + 16, 160], OnEnter='deadfall.struck', Requires='Stone', Once=True,
                                 Until='deadfall.falls')]
    d.level['Reactions'] += [dict(On='deadfall.trodden', Publish='deadfall.falls'), dict(On='deadfall.struck', Publish='deadfall.falls'),
                             dict(On='deadfall.lands', Shake=8.0, Cue='smw_thud')]


def jaguey(d):
    """El jagüey hueco (L4-2) against the knoll's cut bank: from the ground a wall of roots; along the top a knot he walks, with a mat
    of dead leaves over the hole the host left, which gives under a jump onto it, or Down and jump drops him through. Inside on the host's stump, a page; roots up
    to the hole, and roots up the outside for whoever comes back from the east."""
    k = d.p.knoll
    X, T, G = round(k['lip']), round(k['top']), round(k['ground'])
    A = traps_art
    assert G - T == A.JAGUEY_H, (G - T, A.JAGUEY_H)
    d.add(kit.still('jaguey tree', X - 125, T + 12 - 860, 'BP066JAGUEY', Passable=True),
          kit.still('jaguey', X - A.JX, T - A.JY, 'BP479JAGUEYHOLLOW', Passable=True, FrontTexture='BP480JAGUEYFRONT'),
          kit.still('jaguey knot', X, T, 'BP481JAGUEYKNOT'),
          kit.still('jaguey duff', X + A.DUFF[0], T, 'BP483JAGUEYDUFF', OneWay=True, BreaksUnder=60, BreaksInto='Splinters', BreakSignal='fig.mat'),
          kit.still('jaguey knot east', X + A.DUFF[1], T, 'BP482JAGUEYKNOTB'),
          kit.still('jaguey curtain', X + A.JAGUEY_W - A.CURTAIN, T + A.KNOT, 'BP484JAGUEYCURTAIN'),
          kit.climb('jaguey inner roots', X + A.DUFF[0] + 18, T - 18, G, 60, 'BP481JAGUEYKNOT'),
          kit.climb('jaguey outer roots', X + A.JAGUEY_W - 20, T - 18, G, 56, 'BP481JAGUEYKNOT'),
          kit.pickup('waited page', X + 58, G - 60 - 56, 'PR091PAGE', Page='waited'))


def woods(d):
    """El monte claro: open woods of guásima, yagruma, cupey and ceiba; flowers and ferns on his line, a zunzún at the bush; the yaguas
    laid under the guásima where they waited from nine to two; cotorras crossing, leaves coming down."""
    d.behind('woods ceiba', 7200, 'BP090CEIBA', 0.82)
    d.behind('woods yagruma 0', 7900, 'BP091YAGRUMA', 0.8)
    d.behind('woods guasima', 8500, 'BP141GUASIMA', 0.88)
    d.behind('woods cupey 0', 9300, 'BP467CUPEY', 0.9, True)
    d.behind('woods jaguey', 10050, 'BP066JAGUEY', 0.86)
    d.behind('woods yagruma 1', 10800, 'BP091YAGRUMA', 0.84, True)
    d.on('woods guasima near', 7640, 'BP141GUASIMA', sink=10, Passable=True)
    #--- The yaguas where they waited, "desde las 9, hasta las 2" (L4-2); no shadow men on them (Fabio, 2026-11-25).
    bank = d.behind('woods bank', WAIT_X - 520, 'BP591WOODSBANK', WOODS_BANK_DEPTH)
    bx, by = bank['Position']
    top = traps_art.bank_line(5911)
    tx, ty = [q[0] for q in top], [q[1] for q in top]

    def crown(u):
        return by + float(np.interp(u, tx, ty))
    d.add(kit.still('woods waited yaguas', round(bx + 300), round(crown(460) + 10 - 58 * WOODS_BANK_DEPTH), 'BP465YAGUAS', Scale=WOODS_BANK_DEPTH, Depth=WOODS_BANK_DEPTH,
                    Passable=True))
    for k, (x, tex) in enumerate(((8450, 'BP053BROMELIA'), (8100, 'BP052FERN'), (8350, 'BP054FLOWERS'), (9900, 'BP075FLOWERBUSH'), (10400, 'BP052FERN'),
                                  (10650, 'BP054FLOWERS'), (11000, 'BP053BROMELIA'))):
        d.on(f'woods plant {k}', x, tex, Passable=True)
    d.add(kit.creature('woods zunzun', 'Perch', 9960, round(d.g(9960) - 120), 'BP074ZUNZUN', Scale=0.9, Frames=2, Hovers=True, Startle=140, Pace=380))
    d.add(kit.creature('woods butterflies', 'Perch', 8380, round(d.g(8380) - 140), 'BP108BUTTERFLY', Frames=2, Hovers=True, Startle=120, Pace=200))
    d.add(kit.creature('woods cotorras', 'Flock', 9000, -1300, 'BP071COTORRA', Scale=0.55, Depth=0.5, Count=6, Frames=2, Beats=6, Pace=320,
                       WakesAtX=8200, MinX=9000, MaxX=6400))
    d.add(kit.leaves('woods leaves', 7200, 11000, -1500, -880, 0.3))
    for k, x in enumerate((7700, 9500, 10900)):
        d.hung(f'woods liana {k}', x, 'BP070LIANAFRONT', 1.35, 1.0, 300)
    #--- On the level shoulder: on the knoll's slope it stood in mid-frame wherever the view was not exactly over it.
    d.front('woods malanga', 8150, 'BP069MALANGA', 1.25, 1.0, 180)


def descent(d):
    """La bajada: rock and thorn scrub again on the way down, a grieta, roots up the tall face for whoever goes back; the first bagás and
    caña brava at the bank."""
    p = d.p
    for k, pit in enumerate(x for x in p.pits if 11200 < x['x0'] < 14400):
        cx = (pit['x0'] + pit['x1']) / 2
        d.add(kit.still(f'descent thorns {k}', cx - 78, pit['floor'] + 6 - 72 * 0.7, 'BP132THORNS', Scale=0.7, Passable=True, Hurts=8))
    for k, f in enumerate(f for f in p.faces if f['kind'] == 'roots' and 11200 < f['x'] < 14400):
        roots_up(d, f'descent roots {k}', f, 'BP490ROOTSCVB', 420)
    for k, (x, tex) in enumerate(((11480, 'BP051BOULDERPB'), (11700, 'BP244TUNA'), (11900, 'BP242CARDONB'), (13180, 'BP051BOULDERPB'))):
        d.on(f'descent {k}', x, tex, anywhere=True, Passable=True)
    scrub(d, 'descent', (11320, 12100, 12420, 12780, 13520, 13760), (11400, 11850, 12300, 12900, 13400), 18952)
    d.behind('descent guano', 11600, 'BP246CANA', 0.84, Scale=0.75)
    d.behind('descent guasima', 12600, 'BP141GUASIMA', 0.9, True)
    d.behind('descent baga', 13700, 'BP468BAGA', 0.9)
    d.behind('descent canas', 14000, 'BP093CANASBACK', 0.86)
    d.front('front canas 0', 14150, 'BP092CANAS', 1.3, 1.2, 300)


def basin(p, x0, x1, surface, margin=10, reach=400):
    """A pool fitted to the hollow it lies in: from the deepest point between x0 and x1 out each way to where the ground comes up
    through the water, its surface lowered until ground closes both ends and it stands `margin` under the lower rim. A pool laid as
    a box wider than its hollow lay over its banks and ended square (Fabio, 2026-11-11: "water with square corners"). The rims are
    looked for `reach` past the span, since a pothole's east side is the next fall's foot. Returns x0, x1, surface, depth; y grows
    downward."""
    xs = np.arange(x0 - reach, x1 + reach + 1, 2.0)
    ys = np.array([p.at(x) for x in xs])
    inside = (xs >= x0) & (xs <= x1)
    k = int(np.argmax(np.where(inside, ys, -1e9)))
    rim = max(float(ys[:k + 1].min()), float(ys[k:].min()))
    surface = max(surface, rim + margin)
    a = k
    while a > 0 and ys[a - 1] > surface:
        a -= 1
    b = k
    while b < len(xs) - 1 and ys[b + 1] > surface:
        b += 1
    #--- A few pixels into each bank, so no gap shows between the water's end and the ground's line.
    return float(xs[a]) - 6, float(xs[b]) + 6, surface, float(ys[k]) - surface


def pond(p, id_, x0, x1, surface, **look):
    """A wading pool with Shore, fitted to its basin; nothing where the hollow holds less than a hand of water."""
    a, b, top, depth = basin(p, x0, x1, surface)
    if depth < 5 or b - a < 30:
        return []
    return [dict({'kind': 'water', 'Id': id_, 'Position': [round(a), round(top)], 'Size': [round(b - a), round(depth) + 20], 'Look': 'Clear', 'Hue': 'Blue', 'Wade': True, 'Shore': True,
                  'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}, **look)]


def riverbed(d):
    """El cauce del Tacre in the afternoon: cobbles along the bed, boulders, water lying in the pozas and potholes after the rise, the
    dry falls; bagás high on the banks, caña brava, yagrumas; a garza in a poza."""
    p = d.p
    #--- Each fitted to its own hollow (basin): Shore draws it down to the drawn bed, so it meets its banks and never lies over them.
    for k, q in enumerate(p.pools):
        d.add(*pond(p, f'riverbed pool {k}', q['x0'] - 40, q['x1'] + 40, q['rim'] + 8, Face=18, Foam=0.5))
    for k, q in enumerate(x for x in p.pits if x['kind'] == 'water'):
        d.add(*pond(p, f'riverbed pothole {k}', q['x0'] - 60, q['x1'] + 60, q['floor'] - 70, Face=18, Foam=0.4))
    #--- Water left by the rise in the scour at the foot of each fall.
    under = [(o['Position'][0], o['Position'][0] + o['Size'][0]) for o in d.out if o.get('kind') == 'water' and 'pothole' in o['Id']]
    for k, sc in enumerate(c for c in p.scours if not any(a < c['x1'] and c['x0'] < b for a, b in under)):
        d.add(*pond(p, f'riverbed scour {k}', sc['x0'] - 20, sc['x1'] + 20, sc['rim'] + 3, Face=10, Foam=0.5))
    #--- Cobbles along every flat long enough, the long strip where it fits, the short one elsewhere.
    depth, _ = tread_wander()
    dx, far = [q[0] for q in depth], [q[1] for q in depth]
    for k, (x0, x1, y) in enumerate(f for f in p.flats if 13900 <= f[0] and f[1] <= SLOPE + 300 and f[1] - f[0] >= 216):
        tex = 'BP470COBBLES' if x1 - x0 >= 1616 else 'BP471COBBLESB' if x1 - x0 >= 416 else 'BP472COBBLESC'
        #--- Lying on the tread's back edge, behind his feet, never above it where the tread runs shallow.
        w = kit.size(tex)[0]
        back = min(float(np.interp(x, dx, far)) for x in np.arange(x0, x0 + w + 1, 20))
        d.on(f'riverbed cobbles {k}', x0, tex, sink=round(6 - back), Passable=True)
    for k, (x, tex) in enumerate(((14430, 'BP051BOULDERPB'), (14700, 'BP050BOULDERPA'), (17860, 'BP050BOULDERPA'), (19020, 'BP051BOULDERPB'),
                                  (20210, 'BP050BOULDERPA'))):
        d.on(f'riverbed boulder {k}', x, tex, sink=14, anywhere=True, Passable=True)
    for k, (x, tex, depth, flip) in enumerate(((14700, 'BP468BAGA', 0.92, False), (15900, 'BP091YAGRUMA', 0.86, True), (16800, 'BP468BAGA', 0.9, True),
                                               (17700, 'BP066JAGUEY', 0.84, False), (18700, 'BP468BAGA', 0.92, False), (19500, 'BP091YAGRUMA', 0.86, False))):
        d.behind(f'riverbed bank {k}', x, tex, depth, flip)
    for k, (x, depth) in enumerate(((15200, 0.88), (17300, 0.86), (19000, 0.9))):
        d.behind(f'riverbed canas back {k}', x, 'BP093CANASBACK', depth)
    for k, x in enumerate((15000, 16900, 18900)):
        d.front(f'front canas {k + 1}', x, 'BP092CANAS', 1.3 + 0.05 * k, 1.2, 300)
    if p.pools:
        pool = p.pools[-1]
        d.add(kit.creature('riverbed heron', 'Perch', round((pool['x0'] + pool['x1']) / 2), round(pool['rim'] - 96), 'BP105GARZASTAND', Frames=4, Startle=260, Pace=240))
    d.add(kit.creature('river butterflies', 'Perch', 15700, round(d.g(15700) - 130), 'BP108BUTTERFLY', Frames=2, Hovers=True, Startle=120, Pace=200))
    d.on('riverbed butterfly swarm', 17130, 'BP094MARIPOSAS', Passable=True)


def slope(d):
    """La cuesta: rock and scrub again on the next mountain's flank, thorns in its grieta, roots up the tall face; cardones and tuna, a
    yagruma and guano palms behind, a guincho over the shoulder."""
    p = d.p
    for k, pit in enumerate(x for x in p.pits if SLOPE < x['x0'] < CLIFF):
        cx = (pit['x0'] + pit['x1']) / 2
        d.add(kit.still(f'slope thorns {k}', cx - 78, pit['floor'] + 6 - 72 * 0.7, 'BP132THORNS', Scale=0.7, Passable=True, Hurts=8))
    for k, f in enumerate(f for f in p.faces if f['kind'] == 'roots' and SLOPE < f['x'] < CLIFF):
        roots_up(d, f'slope roots {k}', f, 'BP491ROOTSCVC', 250)
    for k, (x, tex) in enumerate(((20560, 'BP244TUNA'), (21000, 'BP241CARDON'), (21480, 'BP051BOULDERPB'), (22150, 'BP242CARDONB'),
                                  (22700, 'BP244TUNA'), (23000, 'BP050BOULDERPA'))):
        d.on(f'slope {k}', x, tex, anywhere=True, Passable=True, sink=6)
    #--- The dead cardón (L4-3): its low dry arm breaks off for a torch, so one is in the bag before the cave.
    dead = d.on('dead cardon', 22420, 'BP485DEADCARDON', anywhere=True, Passable=True, sink=6)
    dx, dy = dead['Position']
    d.add(kit.pickup('cactus torch', dx + 84, dy + 234, 'BP486TORCH', Item='torch'))
    for k, (x, depth, flip) in enumerate(((20700, 0.86, True), (21900, 0.88, False), (22900, 0.86, True))):
        d.behind(f'slope guano {k}', x, 'BP246CANA', depth, flip, Scale=0.75)
    scrub(d, 'slope', (20360, 20780, 21240, 21700, 21960, 22950, 23250), (20450, 20950, 21550, 21800, 22250, 22800, 23150), 18953)
    d.behind('slope yagruma', 21300, 'BP091YAGRUMA', 0.9)
    d.behind('slope guasima', 22500, 'BP141GUASIMA', 0.9, True)
    for k, (x, depth) in enumerate(((20900, 0.94), (22300, 0.96))):
        d.behind(f'slope maguey {k}', x, 'BP245MAGUEY', depth, bool(k % 2), Scale=0.7)
    d.add(kit.creature('slope guincho', 'Flock', 21800, round(d.g(21800)) - 900, 'BP109GUINCHO', Scale=0.8, Depth=0.5, Count=1, Frames=2, Beats=0.5,
                       Pace=50, WakesAtX=21000, MinX=21800, MaxX=23600))


def cliff(d):
    """El farallón at dusk, its face behind the bed and the ledges to the mouth; lianas off it in front; the bats coming out of the cave."""
    d.hung('cliff liana 0', CLIFF + 300, 'BP070LIANAFRONT', 1.35, 1.0, 320)
    d.hung('cliff liana 1', CAVE - 70, 'BP070LIANAFRONT', 1.3, 0.9, 380)
    d.behind('cliff baga', CLIFF - 500, 'BP468BAGA', 0.93)
    d.add(kit.creature('cliff bats out', 'Flock', CAVE + 100, round(d.p.at(CAVE + 100)) - 340, 'BP178MURCIELAGO', Scale=0.7, Depth=0.9, Count=10, Frames=2, Beats=8,
                       Pace=170, WakesAtX=CLIFF + 300, Until='river.risen', MinX=CAVE + 100, MaxX=CLIFF - 2700))


def river_arm(d):
    """El brazo del Tacre (L4-4): at dusk a dry stony bed between tiered banks under a ledge of the farallón, a page on it out of
    reach; at dawn (tacre.risen) the same arm running high and brown with trunks on it, which floats him up to the ledge. The cleft
    at the farallón's foot on the east bank, a green vine over it: a machete cuts it, and after the night it leads to the bank."""
    p = d.p
    pl = p.pillar
    N = night_art
    d.add(kit.still('arm ledge', round(pl['x0']) - N.LEDGE_PAD, round(pl['top']), 'BP580LEDGE'))
    d.add(kit.pickup('pillar page', round((pl['x0'] + pl['x1']) / 2) - 20, round(pl['top']) - 60, 'PR091PAGE', Page='alarm'))
    for k, x in enumerate((24300, 24480, 25060, 25240)):
        d.on(f'arm boulder {k}', x, ('BP050BOULDERPA', 'BP051BOULDERPB')[k % 2], anywhere=True, Passable=True, sink=10)
    d.add({'kind': 'water', 'Id': 'arm risen water', 'Position': [CLIFF + 200, RISEN], 'Size': [round(p.east_top) - CLIFF - 200, round(-310 - RISEN) + 6],
           'Look': 'Clear', 'Hue': 'Mud', 'Shore': True, 'Shallow': '#8A6A3A', 'Deep': '#3A2A18', 'SeeDepth': 60, 'Face': 18, 'Foam': 0.7,
           'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water', 'HiddenUntil': 'river.risen'})
    for k, x in enumerate((23900, 25100)):
        d.add({'kind': 'pushable', 'Id': f'arm trunk {k}', 'Position': [x, RISEN - 22], 'TextureName': 'BP023LOG', 'Scale': 1, 'Intent': 'Pushable',
               'Floats': True, 'Weight': 1.5, 'Steers': False, 'Grip': 0.4, 'HiddenUntil': 'river.risen'})
    #--- The cleft and its curtain on the east bank; one trigger cuts, one goes through, after the night only.
    y = round(p.at(CLEFT_X))
    d.add(kit.still('arm cleft', CLEFT_X - 90, y + 6 - 280, 'BP577CLEFT', Passable=True),
          kit.still('arm curtain', CLEFT_X - N.CURTAIN_W // 2, y + 4 - N.CURTAIN_H, 'BP578GREENVINE', Passable=True, BreaksOn='curtain.cut',
                    BreaksInto='Leaves'))


def cave(d):
    """La cueva, the campamento antiguo (L4-3): the old yaguas, the lean-to of the Guerra Grande with the bed of dry
    leaves under it, the fire pit with its ember, the stack of torches, the leaves the wind piled at the back, the dead vine across the
    back gallery and, past it, an older shelter's forked post. The machete leans at that post only after he has slept (Fabio,
    2026-11-11: the sleep is not optional; his pick of three, "yours, machete after sleep")."""
    N = night_art
    d.on('cave old yaguas', CAVE + 700, 'BP465YAGUAS', Passable=True)
    d.on('cave old shelter', CAVE + 1500, 'BP463OLDSHELTER', Passable=True)
    d.on('cave bed', BED_X, 'BP466LEAFBED', Passable=True)
    general(d)
    fx, fy = cave_art.EMBER_GLOW
    d.on('cave ember', FIRE_X, 'BP464FIREPIT', Passable=True, Glow=240, GlowStrength=0.85, GlowAt=[fx, fy], GlowColor='#E0703A', BreaksOn='ember.out',
         BreaksInto='Vanish')
    lx, ly = N.FLAME_GLOW
    d.on('cave fire', FIRE_X, 'BP571FIREPITLIT', Passable=True, Glow=420, GlowStrength=1.0, GlowAt=[lx, ly], GlowColor='#FFA854', Flame=78, FlameAt=list(N.FIRE_FOOT),
         HiddenUntil='fire.lit', BreaksOn='river.risen', BreaksInto='Vanish')
    #--- Burnt down in the night, swapped under the fade: the ember again, lower.
    d.on('cave fire morning', FIRE_X, 'BP464FIREPIT', Passable=True, Glow=300, GlowStrength=0.4, GlowAt=[fx, fy], GlowColor='#E0703A', HiddenUntil='river.risen')
    #--- The fire takes and the bats pour out past him to the mouth.
    d.add(kit.creature('cave bats fire', 'Flock', FIRE_X - 80, round(d.g(FIRE_X)) - 230, 'BP178MURCIELAGO', Scale=1.1, Depth=1, Count=14, Frames=2,
                       Beats=9, Pace=300, WakesOn='fire.lit', MinX=FIRE_X - 80, MaxX=CAVE - 500))
    d.on('cave torches', TORCHES_X, 'BP572TORCHES', Passable=True)
    d.add(kit.pickup('cave torch', TORCHES_X + 30, round(d.g(TORCHES_X + 60)) - 30, 'BP486TORCH', Item='torch', Renews=True))
    d.on('cave leaf pile', LEAF_PILE_X, 'BP570LEAFPILE', Passable=True)
    g = round(d.g(VINE_X))
    d.add(kit.still('cave dead vine', VINE_X, g + 4 - N.VINE_H, 'BP573DEADVINE', BreaksOn='vine.burned', BreaksInto='Pieces'))
    hz = d.on('cave forked post', POST_X, 'BP575FORKEDPOST', Passable=True)
    #--- Leaning against the post's foot, where walking into it takes it; there only once the night is over.
    d.add(kit.pickup('cave machete', hz['Position'][0] + 50, round(d.g(POST_X + 70)) - 102, 'BP574MACHETE', Item='machete', HiddenUntil='river.risen'))


def general(d):
    """Gómez asleep in the leaves (12 April: "Dormimos: hojas secas"), from his own sheet, breathing; up when the river has risen."""
    #--- His bed drawn by the creature under him: a still would draw over him.
    x = GENERAL_X + 120
    d.add(kit.creature('cave general asleep', 'Leader', x, round(d.g(x)) - GENERAL_BACK - GENERAL_ON_BED, 'SS004GOMEZ', Back=GENERAL_BACK, Tilt=GENERAL_TILT,
                       Squash=GENERAL_SQUASH, FlipX=True, Pose='Asleep', WakesOn='river.risen', Bed='BP466LEAFBED', BedSink=GENERAL_ON_BED + 6))


def chamber(d):
    """The chamber past the cleft: the night's water in its hollow, roots down the face he climbs toward the light; its vault and
    mouth stand in back(), behind the ground."""
    p = d.p
    q = p.chamber_pool
    d.add(*pond(p, 'chamber pool', q['x0'] - 40, q['x1'] + 40, q['rim'] + 8, Face=18, Foam=0.4))
    for k, f in enumerate(f for f in p.faces if f['kind'] == 'roots' and p.chamber < f['x'] < p.chamber_mouth):
        roots_up(d, f'chamber roots {k}', f, 'BP491ROOTSCVC', 250)


def galleries(d):
    """The inner galleries (PUZZLES_PLAN.md L4-5; Fabio, 2026-11-12), three crossings with room between them, each a physical thing:
    - the flooded sima: two lianas off knots of roots through the vault carry him rope to rope to the far rim; fallen in, he wades
      its water and climbs the roots down either wall;
    - the jammed trunk: the flood stood a trunk at the next sima's lip, under the vault, stayed by a green vine. It shuts the way
      until the machete cuts the vine; then it falls east and lies as the bridge;
    - the river inside: shallows, a deep too wide to jump and a wall too high to haul out on. The trunk stranded in the shallows,
      shoved off, is carried to the wall by the current; from its back a jump takes the rim.
    Stalagmites on his line, columns behind, stalactites in front, cocuyos and bats; no daylight until the mouth."""
    p, C, T = d.p, cave_art, traps_art
    s, j, r = p.sima, p.jam, p.stream
    look = dict(Look='Clear', Hue='Blue', Shore=True, TextureName='GR019', Scale=1, Intent='Water')
    #--- The flooded sima.
    lip, far, rim = round(s['lip']), round(s['far']), round(s['rim'])
    d.add(dict(kind='water', Id='sima water', Position=[lip + 4, rim + SIMA_SURFACE], Size=[far - lip - 8, SIMA_DEEP - SIMA_SURFACE + 6], Wade=True,
               Face=18, Foam=0.4, **look))
    roots_up(d, 'sima roots west', s['west'], 'BP643ROOTSSIMAW', SIMA_DEEP)
    roots_up(d, 'sima roots east', s['east'], 'BP644ROOTSSIMAE', SIMA_DEEP)
    #--- Unalike, as the cañada's: the first shorter off a long knot, the second longer off a short one, both ending 30 over the rims.
    for id_, x, tex, sway in (('sima liana west', lip + 300, 'BP639ROOTKNOT', 4), ('sima liana east', lip + 515, 'BP640ROOTKNOTB', 3)):
        fx, fy = C.KNOT_FORKS[tex]
        top = round(vault_y(p, x)) - C.KNOT_HEAD
        d.add(kit.still(id_ + ' knot', x - fx, top, tex, Passable=True), kit.rope(id_, (x, top + fy + 10), rim - 30 - (top + fy + 10), sway))
    d.add(kit.creature('gallery bats', 'Flock', lip + 200, rim - 300, 'BP178MURCIELAGO', Scale=0.8, Depth=1, Count=9, Frames=2, Beats=9, Pace=260,
                       WakesAtX=lip - 420, MinX=lip + 200, MaxX=lip + 2800))
    #--- The jammed trunk, the vine that stays it, the still water under it.
    lip, far, rim = round(j['lip']), round(j['far']), round(j['rim'])
    d.add(kit.still('jam trunk', lip - T.JAM_W, rim + 2 - T.JAM_H, 'BP641JAMTRUNK', Topples=[dict(On='trunk.cut', Degrees=90, Seconds=1.3, Lands='trunk.lands')]),
          kit.still('jam stay', lip - T.JAM_W - T.STAY_W + T.STAY_LAP, rim + 4 - T.STAY_H, 'BP642STAYVINE', Passable=True, BreaksOn='trunk.cut',
                    BreaksInto='Leaves'))
    d.add(*pond(p, 'jam water', lip + 30, far - 30, round(j['bed']) - 70, Face=14, Foam=0.3))
    #--- The river inside: the shallows he wades, the deep with its current east, the trunk aground at the deep's edge, a running
    #--- jump off its end falling well short of the wall (at 340 off it took the rim).
    S, shelf, deep, wall = round(r['surface']), round(r['shelf']), round(r['drop']['x']), round(r['east']['x'])
    d.add(dict(kind='water', Id='stream shallows', Position=[shelf, S], Size=[deep - shelf + 6, 46], Wade=True,
               Face=18, Foam=0.5, **look),
          dict(kind='water', Id='stream deep', Position=[deep + 6, S], Size=[wall + 8 - deep - 6, STREAM_DEEP + 6], Current=45, Buoyancy=4700,
               Face=30, Foam=0.45, **look))
    #--- Flowstone down the far wall, solid from the rim into the water: a swimmer hauling out against the bare rock was put
    #--- inside its face, and fell through the ground.
    d.add(kit.still('stream flowstone', wall + 8 - C.FLOW_W, round(r['rim']), 'BP646FLOWSTONE'))
    lw, lh = kit.size('BP023LOG')
    d.add({'kind': 'pushable', 'Id': 'stream trunk', 'Position': [deep - 4 - lw, S + 40 - lh], 'TextureName': 'BP023LOG', 'Scale': 1, 'Intent': 'Pushable',
           'Floats': True, 'Weight': 1.5, 'Steers': False, 'Grip': 0.4})
    #--- The dressing, on the level ground between the crossings.
    x0, s1, j1 = round(s['lip']) - 860, round(s['far']), round(j['far'])
    for k, (x, tex) in enumerate(((x0 + 250, 'BP635STALAGMITEB'), (x0 + 640, 'BP636STALAGMITEC'), (s1 + 70, 'BP634STALAGMITE'), (s1 + 560, 'BP636STALAGMITEC'),
                                  (j1 + 150, 'BP634STALAGMITE'), (j1 + 760, 'BP635STALAGMITEB'), (wall + 60, 'BP636STALAGMITEC'))):
        d.on(f'gallery stalagmite {k}', x, tex, anywhere=True, Passable=True, sink=6)
    #--- Each column drawn from the floor to the vault over it, its head in the rock.
    cw, ch = kit.size('BP637COLUMN')
    for k, (x, flip) in enumerate(((x0 + 430, False), (s1 + 330, True), (j1 + 420, False), (shelf - 190, True))):
        top, foot = vault_y(p, x + cw / 2) - 14, max(p.at(x + cw * f) for f in (0.2, 0.5, 0.8)) + 10
        scale = round((foot - top) / ch, 3)
        d.add(kit.still(f'gallery column {k}', x + cw * (1 - scale) / 2, top, 'BP637COLUMN', Scale=scale, FlipX=flip, Passable=True))
    for k, (x, tex, low) in enumerate(((x0 + 60, 'BP638STALACTITES', 250), (s1 + 180, 'BP645STALACTITESB', 200), (j1 + 520, 'BP638STALACTITES', 230))):
        d.hung(f'gallery stalactites {k}', x, tex, 1.3, 0.0, low)


def deeps(d):
    """The deeper galleries (PUZZLES_PLAN.md L4-6), each beat a mechanism made to be used again:
    - the chute (the level's Chutes): steep ground in its span sits him down and takes him to its foot, feet first;
    - the boarded way (kind "boards") stood in the low gallery until 2026-11-13, when Fabio moved it to L2's edge of town;
    - the ladder (a climbable with Lean): standing almost upright, leaning a little west; leant into from the west it goes over
      onto the high ground's lip and is climbed. Nothing else gets up the face.
    Stalagmites, stalactites in front, cocuyos in the low gallery, daylight down a crack over the high ground."""
    p, A, C = d.p, deeper_art, cave_art
    c, b, l = p.chute, p.boards, p.ladder
    bx = round(b['x'])
    #--- The ladder, its foot a little in the floor: Position is where it would stand upright.
    fx, fl = l['foot'], p.at(l['foot'])
    d.add(dict(kind='climbable', Id='gallery ladder', Position=[round(fx - A.LADDER_W / 2), round(fl + 6 - A.LADDER_H)], TextureName='BP680LADDER', Scale=1,
               Intent='Climbable', Lean=LADDER_LEAN, LeansTo=LADDER_REST, Pushed='ladder.pushed', Rests='ladder.rests'))
    #--- The dressing, on level ground clear of the beats.
    for k, (x, tex) in enumerate(((c['x0'] - 420, 'BP636STALAGMITEC'), (c['x1'] + 260, 'BP634STALAGMITE'), (bx + 330, 'BP635STALAGMITEB'),
                                  (round(l['face']) + 420, 'BP636STALAGMITEC'), (round(p.high[1]) - 260, 'BP634STALAGMITE'))):
        d.on(f'deep stalagmite {k}', x, tex, anywhere=True, Passable=True, sink=6)
    cw, ch = kit.size('BP637COLUMN')
    for k, (x, flip) in enumerate(((c['x0'] - 220, False), (bx - 380, True))):
        top_, foot = vault_y(p, x + cw / 2) - 14, max(p.at(x + cw * f) for f in (0.2, 0.5, 0.8)) + 10
        scale = round(min(1.6, (foot - top_) / ch), 3)
        d.add(kit.still(f'deep column {k}', x + cw * (1 - scale) / 2, foot - ch * scale, 'BP637COLUMN', Scale=scale, FlipX=flip, Passable=True))
    for k, (x, tex, low) in enumerate(((c['x0'] + 200, 'BP645STALACTITESB', 200), (c['x1'] - 300, 'BP638STALACTITES', 240), (bx + 260, 'BP645STALACTITESB', 220))):
        d.hung(f'deep stalactites {k}', x, tex, 1.3, 0.0, low)


def riverbank(d):
    """La vera del río (L4-4), where the camp moved in the morning: his bed of dry leaves under the rock, the yaguas,
    Silvestre's jaba, the fire with the pernil on its spit and boniatos in its embers, Silvestre crouched at it, the cañas he carried,
    Abraham Leyva with his rosary and the Niña's hen, the river's edge running past, bagás on the bank."""
    p = d.p
    v = p.bank
    d.on('bank yaguas', v + 220, 'BP465YAGUAS', Passable=True)
    d.on('bank basket', v + 470, 'BP584BASKET', Passable=True)
    #--- The fire under the pernil on its spit, the boniatos in its embers; Silvestre at it with his stick, Abraham by the bank.
    fx = v + BANK_FIRE
    d.on('bank spit', fx - 25, 'BP585ROAST', Passable=True)
    lx, ly = night_art.FLAME_GLOW
    d.on('bank fire', fx, 'BP571FIREPITLIT', Passable=True, Glow=360, GlowStrength=0.8, GlowAt=[lx, ly], GlowColor='#FFA854', Flame=70, FlameAt=list(night_art.FIRE_FOOT))
    d.on('bank sweet potatoes', fx, 'BP583BONIATOS', Passable=True)
    d.on('bank cane', v + 755, 'BP586CANAS', Passable=True)
    d.on('bank silvestre', fx + 165 - round(riverbank_art.REACH * riverbank_art.MAN), 'BP582SILVESTRE', Passable=True)
    d.on('bank leyva', v + 812, 'BP581LEYVA', Passable=True)
    r0, r1 = p.river
    #--- Fitted to its dip (basin): laid as a box it floated over its bed with the sky under it (2026-11-11 sweep).
    d.add(*pond(p, 'bank river', r0 + 40, r1 - 40, -584, Hue='Mud', Shallow='#7E6A3E', Deep='#3A2E1C', SeeDepth=60, Face=18, Foam=0.6))
    d.behind('bank baga', v + 300, 'BP468BAGA', 0.9)
    d.behind('bank baga b', r1 + 60, 'BP468BAGA', 0.88, True)
    d.behind('bank canas', r0 - 100, 'BP093CANASBACK', 0.86)
    #--- Turned, so its dark end is toward the chamber's mouth and its sloping shoulder ends it; unturned it ended in a ruled edge.
    d.behind('bank cliff', v - 400, 'BP460CLIFF', 0.8, True)


def back(p):
    """What stands behind everything, ahead of the ground so the ground covers its foot: the farallón's face, the cave in section."""
    mouth_y = p.at(CAVE + 100)
    inner_y = p.at(CAVE + 1600)
    t = p.deadfall
    W, H = traps_art.CRACK
    return [kit.still('deadfall crack', round(t['lip'] + (t['far'] - t['lip']) / 2 - W / 2), round(t['rim'] + 4), 'BP487CRACK', Passable=True),
            kit.still('cliff', CLIFF - 250, -250 - 1320, 'BP579CLIFFLONG', Passable=True),
            kit.still('cave mouth', CAVE - 120, round(mouth_y + 30 - 700), 'BP461CAVEMOUTH', Passable=True),
            kit.still('cave vault', CAVE + 1250, round(inner_y + 30 - 700), 'BP462CAVE', Passable=True),
            kit.still('cave gallery', round(p.cave_end) + 150 - 900, round(inner_y + 30 - 700), 'BP576GALLERY', Passable=True)] + chamber_back(p)


#--- The vault of the chamber and of the inner galleries, west to east: tall sections 1500 wide, laid 1400 apart.
VAULTS = (('chamber vault', 'BP594CHAMBER'), ('chamber vault east', 'BP596CHAMBERB'), ('gallery vault 0', 'BP630INNERA'), ('gallery vault 1', 'BP631INNERB'),
          ('gallery vault 2', 'BP632INNERC'), ('deep vault 0', 'BP686DEEPA'), ('deep vault 1', 'BP687DEEPB'), ('deep vault 2', 'BP688DEEPC'),
          ('deep vault 3', 'BP689DEEPD'), ('deep vault 4', 'BP690DEEPE'), ('gallery vault 3', 'BP633INNERD'))


def vaults(p):
    """Each vault sheet's Id, drawing and place: its back wall reaches down to the lowest floor under it, so none shows a gap above
    the line. The tall sheets are 1000 high, the deeper galleries' as high as their floor falls (cave.DEEP)."""
    a = round(p.chamber) - 60
    return [(id_, tex, a + 1400 * k, round(max(p.at(x) for x in range(a + 1400 * k, a + 1400 * k + 1500, 20)) + 30 - cave_art.sheet_height(tex)))
            for k, (id_, tex) in enumerate(VAULTS)]


def vault_y(p, x):
    """The vault's underside over x in the world, under the last sheet laid there, which covers the one before it."""
    _, tex, x0, y0 = [v for v in vaults(p) if v[2] <= x < v[2] + 1500][-1]
    return y0 + cave_art.vault_at(tex, x - x0)


def chamber_back(p):
    """The chamber's and the galleries' vault, and the mouth turned east."""
    m = round(p.chamber_mouth) + 120 - 900
    #--- Rock over each sheet, behind it, for where the view goes higher than the sheet does.
    caps = [kit.still(id_ + ' cap', x, y + 80 - 700, 'BP691VAULTCAP', Passable=True) for id_, tex, x, y in vaults(p)]
    return caps + [kit.still(id_, x, y, tex, Passable=True) for id_, tex, x, y in vaults(p)] + [
        kit.still('chamber mouth', m, round(p.at(p.chamber_mouth - 100) + 30 - 1000), 'BP595CHAMBERMOUTH', Passable=True)]


def layer(rate, name, fade, n=4, **span):
    return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **span)


def backdrop():
    #--- The dusk goes with the night (tacre.risen): he wakes to the morning sky.
    return [layer(0.12, 'Layer0', 0.22), layer(0.12, 'LayerNight', 0.08, Shown=[-6000, NIGHT_END, 1800]),
            layer(0.12, 'LayerDusk', 0.1, Shown=[DUSK_FROM, 60000, 2400], HiddenAfter='river.risen'),
            layer(0.38, 'Layer1', 0.10), layer(0.6, 'Layer2', 0.04), kit.far_grass()]


def lights(p):
    """Light with no object of its own (Level.Fire.cs): the morning down a crack in the gallery's roof onto the machete, the
    chamber's mouth letting the morning in, cocuyos over the chamber's pool and a cool glow off its water, shafts through the
    monte claro's crowns."""
    at = p.at
    pool = p.chamber_pool
    px, pw = round(pool['x0']), round(pool['x1'] - pool['x0'])
    #--- The morning comes in by a crack in the roof and falls on the machete, so it is seen from this side of the vine.
    out = [dict(Kind='Shaft', Position=[POST_X + 110, round(at(POST_X)) - 400], Size=[150, 430], Rake=6, Color='#E6ECFF', Strength=0.7, Count=14,
                ShownAfter='river.risen'),
           dict(Kind='Shaft', Position=[round(p.chamber_mouth) - 40, round(at(p.chamber_mouth - 300)) - 640], Size=[300, 720], Rake=26, Color='#FFF1CF', Strength=0.5,
                Count=20),
           dict(Kind='Fireflies', Position=[px - 120, round(pool['rim']) - 330], Size=[pw + 240, 300], Color='#B8FF7A', Strength=1.0, Count=11),
           dict(Kind='Glow', Position=[px + pw // 2, round(pool['rim']) + 10], Size=[340, 340], Color='#58C8B8', Strength=0.45)]
    #--- The inner galleries have no daylight: cocuyos over the far rim of the sima and over the river's wall, where the way goes on,
    #--- a few at the vine's foot, a cool glow off each water.
    s, j, r = p.sima, p.jam, p.stream
    out += [dict(Kind='Fireflies', Position=[round(s['far']) - 60, round(s['rim']) - 260], Size=[360, 240], Color='#B8FF7A', Strength=1.0, Count=9),
            dict(Kind='Glow', Position=[round((s['lip'] + s['far']) / 2), round(s['rim']) + SIMA_SURFACE + 10], Size=[420, 300], Color='#58C8B8', Strength=0.4),
            #--- And about the foot of each liana, which is a dark cord in the dark.
            dict(Kind='Fireflies', Position=[round(s['lip']) + 240, round(s['rim']) - 130], Size=[120, 130], Color='#B8FF7A', Strength=1.0, Count=5),
            dict(Kind='Fireflies', Position=[round(s['lip']) + 455, round(s['rim']) - 140], Size=[120, 140], Color='#B8FF7A', Strength=1.0, Count=5),
            dict(Kind='Fireflies', Position=[round(j['lip']) - 330, round(j['rim']) - 150], Size=[220, 140], Color='#B8FF7A', Strength=0.9, Count=5),
            dict(Kind='Fireflies', Position=[round(r['east']['x']) - 80, round(r['rim']) - 250], Size=[320, 240], Color='#B8FF7A', Strength=1.0, Count=10),
            dict(Kind='Glow', Position=[round((r['drop']['x'] + r['east']['x']) / 2), round(r['surface']) + 10], Size=[460, 320], Color='#58C8B8', Strength=0.4)]
    #--- The deeper galleries: cocuyos in the low gallery, a glow at the chute's foot, and daylight down a crack over the high ground.
    c, b, l = p.chute, p.boards, p.ladder
    out += [dict(Kind='Fireflies', Position=[round(b['x']) - 160, round(b['floor']) - 280], Size=[420, 240], Color='#B8FF7A', Strength=1.0, Count=9),
            dict(Kind='Glow', Position=[round(c['x1']) + 120, round(c['foot']) - 60], Size=[420, 300], Color='#58C8B8', Strength=0.3),
            dict(Kind='Shaft', Position=[round(l['face']) + 380, round(l['top']) - 700], Size=[260, 720], Rake=10, Color='#FFF1CF', Strength=0.45, Count=16),
            dict(Kind='Fireflies', Position=[round(l['foot']) - 200, round(l['floor']) - 420], Size=[300, 360], Color='#B8FF7A', Strength=0.9, Count=6)]
    for k, (x, rake) in enumerate(((7650, 14), (8420, 10), (9080, 16), (10250, 12))):
        out.append(dict(Kind='Shaft', Position=[x, round(at(x)) - 640], Size=[230 + 40 * (k % 2), 640], Rake=rake, Color='#FFF4D0', Strength=0.22, Count=10))
    return out


def checkpoints(p):
    out = []
    #--- Never on the lazo's shelf or the tumba's, where he would wake in the trap, nor in the arm's bed, which floods.
    traps = [(SNARE_X - 60, SNARE_X + 160), (p.deadfall['lip'] - 420, p.deadfall['far']), (CLIFF + 200, p.east_top)]
    #--- Nor in a sima or the river inside, nor under the jammed trunk where it stands.
    traps += [(p.sima['lip'] - 20, p.sima['far'] - 1), (p.jam['lip'] - 80, p.jam['far'] - 1), (p.stream['shelf'], p.stream['east']['x1'] - 1)]
    for target in (3000, 6000, 9000, 12000, 15000, 18000, 21000, 23300, CAVE + 700, p.sima['far'] + 150, p.jam['far'] + 170, p.stream['east']['x1'] + 90,
                   p.bank + BANK_LAND):
        clear = [f for f in p.flats if f[1] - f[0] >= 140 and not any(q['x0'] - 10 <= f[0] <= q['x1'] for q in p.pits)
                 and not any(a < f[1] and f[0] < b for a, b in traps)]
        best = min(clear, key=lambda f: abs((f[0] + f[1]) / 2 - target))
        out.append([round((best[0] + best[1]) / 2), round(best[2]) - 175])
    #--- The deeper galleries' at their own places, the low gallery being one long flat: at the chute's foot, along the low gallery, and
    #--- on the high ground.
    for x in (p.chute['x1'] + 300, p.boards['x'] + 420, (p.high[0] + p.high[1]) / 2):
        out.append([round(x), round(p.at(x)) - 175])
    out = sorted({tuple(c) for c in out})
    return [list(c) for c in out]


def box(x, w, ground, h=200):
    return dict(Position=[round(x), round(ground) - h], Size=[round(w), h + 10])


def triggers(p):
    at = p.at
    return [dict(OnEnter='woods.leaves', Once=True, Position=[LEAVES_X, round(at(LEAVES_X)) - 600], Size=[60, 640]),
            #--- An armful of the wind's leaves, as often as he likes; on the fire pit they catch.
            dict(OnUse='leaves.taken', **box(LEAF_PILE_X + 30, 200, at(LEAF_PILE_X + 130))),
            dict(OnEnter='fire.lit', Holding='leaves', TakesHeld=True, Once=True, **box(FIRE_X, 150, at(FIRE_X + 75))),
            #--- A torch lit at the fire: one spent from the jolongo, fire in his hand.
            dict(OnUse='torch.lit', Spends='torch', OnLacking='torch.lacking', After='fire.lit', **box(FIRE_X, 150, at(FIRE_X + 75))),
            #--- So the fire can never be out of reach (the stack's torch grows back only once he is 900 off): E at the stack puts
            #--- one in his hand, and carried into the fire it lights.
            dict(OnUse='torch.taken', **box(TORCHES_X + 20, 110, at(TORCHES_X + 60))),
            dict(OnEnter='torch.lit', Holding='torch', TakesHeld=True, After='fire.lit', **box(FIRE_X, 150, at(FIRE_X + 75))),
            #--- Fire held to the dead vine takes it.
            dict(OnEnter='vine.burned', Holding='fire', Once=True, **box(VINE_X - 40, 60, at(VINE_X), 300)),
            #--- Martí says what each step wants as he comes to it (Fabio, 2026-11-10: the beat was not clear): the dying fire, the vine.
            dict(OnEnter='fire.seen', Once=True, Until='fire.lit', **box(FIRE_X - 60, 270, at(FIRE_X + 75))),
            dict(OnEnter='vine.seen', Once=True, Until='vine.burned', **box(VINE_X - 80, 60, at(VINE_X - 50))),
            #--- Past the vine before the night there is only the old post; in the morning, coming back to it, the machete.
            dict(OnEnter='gallery.empty', Once=True, Until='river.risen', **box(POST_X - 60, 120, at(POST_X))),
            dict(OnEnter='machete.seen', Once=True, After='river.risen', Until='taken.cave machete', **box(VINE_X - 240, 120, at(VINE_X - 180))),
            #--- Coming past Gómez asleep, Martí reads what the cave is for.
            dict(OnEnter='general.asleep', Once=True, Until='cave.sleeps', **box(GENERAL_X - 160, 80, at(GENERAL_X - 120))),
            #--- The bed: the first night.
            dict(OnUse='cave.sleeps', Once=True, **box(BED_X, 240, at(BED_X + 120))),
            #--- The cleft: the machete cuts its curtain; after the night, through it to the vera.
            dict(OnUse='curtain.cut', RequiresItem='machete', OnLacking='curtain.lacking', Once=True, **box(CLEFT_X - 80, 160, at(CLEFT_X))),
            dict(OnUse='cleft.go', RequiresItem='machete', After='river.risen', Once=True, **box(CLEFT_X - 80, 160, at(CLEFT_X))),
            #--- Walked into without the machete, the curtain says what it wants, E or not (Fabio, 2026-11-10: a clearer way out).
            dict(RequiresItem='machete', OnLacking='curtain.lacking', Until='curtain.cut', **box(CLEFT_X - 50, 100, at(CLEFT_X))),
            #--- E at the cleft before the night says why it does not go yet; in the morning, coming to it says where it leads.
            dict(OnUse='cleft.night', RequiresItem='machete', Until='river.risen', **box(CLEFT_X - 80, 160, at(CLEFT_X))),
            dict(OnEnter='cleft.morning', After='river.risen', Until='cleft.go', Once=True, **box(CLEFT_X - 80, 160, at(CLEFT_X))),
            #--- The inner galleries: the machete cuts the vine that stays the jammed trunk, anywhere along it; coming to it, and
            #--- to the river, he says what he sees.
            dict(OnUse='trunk.cut', RequiresItem='machete', OnLacking='curtain.lacking', Once=True,
                 **box(p.jam['lip'] - traps_art.JAM_W - traps_art.STAY_W, traps_art.STAY_W + 10, p.jam['rim'])),
            dict(OnEnter='trunk.seen', Once=True, Until='trunk.cut', **box(p.jam['lip'] - traps_art.JAM_W - traps_art.STAY_W - 80, 120, p.jam['rim'])),
            dict(OnEnter='stream.seen', Once=True, **box(p.stream['shelf'] - 220, 80, at(p.stream['shelf'] - 180))),
            #--- The deeper galleries: he says what he sees at the chute's lip and at the ladder.
            dict(OnEnter='chute.seen', Once=True, **box(p.chute['x0'] - 300, 80, at(p.chute['x0'] - 260))),
            dict(OnEnter='ladder.seen', Once=True, Until='ladder.rests', **box(p.ladder['foot'] - 420, 80, at(p.ladder['foot'] - 380))),
            #--- At the camp at the vera he kneels at the embers and the boniatos, which ends the chapter awake (Fabio, 2026-11-10: no second sleep).
            dict(OnUse='camp.roasts', Verb='roast', Once=True, Heave=1.6, HeaveAt='bank sweet potatoes', **box(p.bank + BANK_FIRE - 90, 180, at(p.bank + BANK_FIRE)))]


def reactions(p):
    return [dict(On='fig.mat', Cue='smw_thud'),
            dict(On='leaves.taken', Hands='leaves'),
            dict(On='fire.lit', Shake=2.0),
            #--- The dusk ember goes when the fire takes, or when the night burns it down unlit.
            dict(On='fire.lit', Publish='ember.out'), dict(On='river.risen', Publish='ember.out'),
            dict(On='torch.taken', Hands='torch'),
            dict(On='torch.lit', Hands='fire'),
            dict(On='vine.burned', Shake=3.0, Cue='smw_thud'),
            dict(On='curtain.lacking', Text='Hace falta un machete.', TextSeconds=3.0),
            dict(On='cleft.night', Text='La grieta sigue por dentro de la piedra. De noche no: a dormir en la cueva.', TextSeconds=4.5),
            dict(On='cleft.morning', Text='La grieta sigue por dentro de la piedra.', TextSeconds=3.5),
            dict(On='fire.seen', Text='El fogón, casi apagado. Al fondo, el viento juntó hojas secas.', TextSeconds=4.5),
            dict(On='leaves.taken', Once=True, Text='Hojas secas, para avivar el fogón.', TextSeconds=3.0),
            dict(On='fire.lit', Delay=1.5, Text='Prendió. Aquí se enciende una antorcha.', TextSeconds=3.5),
            dict(On='torch.lacking', Text='Hace falta una antorcha. Hay en el montón.', TextSeconds=3.0),
            dict(On='vine.seen', Text='Bejuco seco. Con fuego, arde.', TextSeconds=3.0),
            dict(On='gallery.empty', Text='Una horqueta vieja, de otro rancho. Nada más.', TextSeconds=3.5),
            dict(On='general.asleep', Text='El General duerme ya, sobre hojas secas. Esta noche aquí se duerme.', TextSeconds=4.5),
            dict(On='machete.seen', Text='Al fondo, contra la horqueta, brilla algo: un machete viejo.', TextSeconds=4.5),
            #--- The first night: he lies down, the dark, the river rising in it, the morning, a checkpoint where he stands.
            dict(On='cave.sleeps', LieDown=True),
            dict(On='cave.sleeps', Text='Dormimos: hojas secas.', TextSeconds=3.0, Voice='Diary'),
            dict(On='cave.sleeps', Delay=2.0, Fade=2.0, FadeHold=3.0),
            dict(On='cave.sleeps', Delay=4.2, Text='Crecido en la noche, con estruendo de piedras que parecía de tiros.', TextSeconds=3.0, Voice='Diary'),
            dict(On='cave.sleeps', Delay=4.4, Shake=5.0), dict(On='cave.sleeps', Delay=5.1, Shake=7.0), dict(On='cave.sleeps', Delay=5.9, Shake=4.0),
            dict(On='cave.sleeps', Delay=5.0, Publish='river.risen'),
            dict(On='cave.sleeps', Delay=7.4, GetsUp=True),
            dict(On='cave.sleeps', Delay=8.4, Checkpoint=True),
            #--- Where the others went, so he knows where the morning leads (13 April).
            dict(On='cave.sleeps', Delay=8.6, Text='De mañana nos habíamos mudado a la vera del río.', TextSeconds=4.5, Voice='Diary'),
            #--- Through the cleft, out on the river's bank.
            dict(On='cleft.go', Fade=1.0, FadeHold=0.6),
            dict(On='cleft.go', Delay=1.0, PutBack=[round(p.chamber + 150), round(p.at(p.chamber + 150)) - 175]),
            dict(On='cleft.go', Delay=2.6, Text='Otra cueva, por dentro de la piedra. Se oye el río.', TextSeconds=4.0),
            dict(On='cleft.go', Delay=2.4, Checkpoint=True),
            #--- The inner galleries.
            dict(On='trunk.seen', Text='Un tronco que metió la crecida, trabado contra la bóveda. Lo aguanta un bejuco verde.', TextSeconds=4.5),
            dict(On='trunk.lands', Shake=8.0, Cue='smw_thud'),
            dict(On='stream.seen', Text='El río, por dentro de la piedra. La crecida dejó un tronco en el bajo.', TextSeconds=4.5),
            #--- The deeper galleries.
            dict(On='chute.seen', Text='La piedra baja de golpe, lisa y mojada.', TextSeconds=3.5),
            dict(On='ladder.seen', Text='Una escalera vieja de palo, casi derecha. Arriba se ve claro.', TextSeconds=4.5),
            dict(On='ladder.rests', Shake=4.0, Cue='smw_thud'),
            #--- The second night, which ends the chapter.
            dict(On='camp.roasts', Sits=True), dict(On='camp.roasts', Delay=0.6, Text='Asamos boniatos.', TextSeconds=3.5, Voice='Diary'),
            dict(On='camp.roasts', Delay=4.0, Fade=2.0, FadeHold=2.5), dict(On='camp.roasts', Delay=6.5, EndsChapter=True)]


def main():
    p = profile()
    write_plan(p)
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='La cueva de Juan Ramírez',
        Chapter=dict(Place='Cueva de Juan Ramírez', Date='12 de abril de 1895', Epigraph='Por repechos, muy cargados.',
                     Carries=['backpack', 'revolver', 'rope', 'lantern', 'compass'], SignatureInk='ocre', CardSeconds=4.4, Dust=0.3, CombatEnabled=True, Next='L5'),
        PlayerStart=[450, round(p.at(450)) - 168],
        Checkpoints=checkpoints(p),
        Chutes=[dict(From=round(p.chute['x0']), To=round(p.chute['x1']) + 60, Side=1, Speed=540, Starts='chute.go', Ends='chute.out')],
        TopY=TOP_Y, Haze='#EFE7D6', DeathY=1470, Darks=[[CAVE - 20, round(p.chamber_mouth) - 200, 0.6, 500]], Bare=[[13600, END + 1600]],
        CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers(p),
        Reactions=reactions(p),
        Lights=lights(p),
        BackGroundList=backdrop(),
        WorldObjects=[],
    )
    treads = kit.ground(level, [PLAN, PLAN_B], 790)
    level['WorldObjects'] = back(p) + level['WorldObjects']
    d = Dress(level, p)
    for lay in (house, rises, snare, deadfall, woods, jaguey, descent, riverbed, slope, cliff, river_arm, cave, chamber, galleries, deeps, riverbank):
        lay(d)
    level['WorldObjects'] += d.out + treads
    kit.write(level, 'L4')


if __name__ == '__main__':
    main()
