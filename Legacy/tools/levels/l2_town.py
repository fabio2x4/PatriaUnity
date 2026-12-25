"""Cabo Haitiano in the cañada's recipe (PATRIA 3.4d, milestone 7), in L2.

Two scenes, and the town's streets l2.py lays dressed:
- La plaza (PLAZA0-PLAZA1), between the edge of the town and the first watcher's street: a third watcher walks it under the
  cathedral. Over him: up the laurel's roots, along its great limb, a swing on its aerial root (or a running jump) to a house's flat
  roof, down past his beat. Through: the roots and the fountain are cover. Or a stone thrown past him. The bell has struck; bats leave
  the belfries, and the Holy Week procession goes by behind with its candles.
- El muelle (SHORE0-SHORE1), between the second street and Mercier's house: a slip of harbour water cuts the waterfront, its west side a
  slipway onto a wadeable shelf as the Yaque's bank is. The cayuco moored afloat there, shoved out, rides the current to the wharf's wall
  and is the step up; or a rope from a guásima's limb, caught from the cayuco or the shelf, swings him onto the wharf. Fallen in, he
  drifts back to the shelf and wades out.
- Everywhere: the mornes of the backdrop (0010), houses behind, lamps lit, bougainvillea and washing swaying in front, cats,
  pelicans, mist, the harbour behind the quay.
The art is tools/ballpen/town.py's; the ground is art/ballpen/plans/L2_plaza.json and L2_shore.json.
"""
import json

import kit
from kit import still, creature, rope, leaves, mist, size
import town as art
import seam
import plane
import l2_ship as ship

PLANS = [kit.plan('L2_plaza'), kit.plan('L2_shore')]

STREET = 660
PLAZA0, PLAZA1 = 1600, 4000
SHORE0, SHORE1 = 20000, 22400

#--- The laurel: the tree's place, the limb he walks, the aerial root he swings on (from the knot drawn in BP171LAUREL).
LAUREL_X = 1950
LAUREL_Y = STREET + 12 - 820
LIMB_TOP = 380
ROOT_PIVOT = (LAUREL_X + art.LAUREL_KNOT[0], LAUREL_Y + art.LAUREL_KNOT[1])
ROOT_LEN = 235
#--- The house whose flat roof the root swings him to, and the third watcher's beat under the limb.
ROOF_X, ROOF_SCALE = 3190, 0.8
WATCH_MIN, WATCH_MAX = 2320, 3150

#--- The slip, as the Yaque's bank is (the log slides in the same way): the slipway down from the west quay, the shallows on its shelf, the deep to the east wharf, raised out of reach of a
#--- swimmer; the water's surface and bed; the guásima's rope over it.
SLIP0, RAMP_FOOT, SLIP1, SURFACE, BED, WHARF = 20800, 21040, 21440, 672, 880, 560
SHALLOWS0 = 20817
#--- Where the rope hangs in BP140LIMBGUASIMA.
GUASIMA_KNOT = (640, 250)
SLIP_PIVOT, SLIP_LEN = (21240, 260), 300

#--- The harbour's water just over the quay.
HARBOUR_Y = 450

#--- The plane he walks, deep from the edge of the town to the ship's bow (plane.py); only across the slip, where the water cuts it,
#--- is it the old strip.
PLANE_END = 24000
#--- Deeper before the church, a forecourt its broad front's far corner stands back on (church.py, Fabio 2026-11-17), from past the last
#--- house behind the street to where the front hides it. Since 2026-11-20 a square (his ask: most churches stand on a large one): the
#--- street opens out over 500px into it, and it runs deep the 1600 on to the front.
COURT = (7250, 7750, 9200, 9340, 165)
PLANE = plane.Plane([(0, plane.FAR, plane.NEAR), (COURT[0], plane.FAR, plane.NEAR), (COURT[1], COURT[4], plane.NEAR), (COURT[2], COURT[4], plane.NEAR),
                     (COURT[3], plane.FAR, plane.NEAR), (SLIP0, plane.FAR, plane.NEAR), (SLIP0 + 60, *plane.STRIP), (SLIP1, *plane.STRIP),
                     (SLIP1 + 60, plane.FAR, plane.NEAR), (PLANE_END, plane.FAR, plane.NEAR)])

#--- The town at night (seam.py), from before L2 begins to past the ship.
MOOD = seam.mood(-seam.RUN_ON, ship.SHIP_END + 900)
HAZE = seam.haze(-seam.RUN_ON, ship.SHIP_END + 900)


class Town(kit.Place):
    def lamp(self, k, x):
        """A street lamp just behind his line, lit."""
        return self.behind(f'cabo lamp {k}', x, 'BP174LAMP', 0.99, Glow=190, GlowStrength=0.75, GlowAt=list(art.LAMP_LIGHT))

    def front(self, k, x, tex, depth, sway, top):
        """Something hanging into the top of the view in front, swaying about its top: bougainvillea, washing. Printed only half to the
        key ink, so the bracts and the washing keep their colour."""
        w, h = size(tex)
        return still(f'cabo front {k}', x, self.ground(x + w / 2) - top, tex, Depth=depth, Sway=sway, SwayPivot=[w // 2, 0], Darkness=0.45)


def pigeons(id_, x, y, startle):
    """A couple of pigeons on a roof, a little apart, up and away together when he comes (Fabio, 2026-10-29: not a cat that flies)."""
    return [creature(f'{id_} pigeon {k}', 'Perch', x + k * 38, y, 'BP197PALOMA', Frames=4, Startle=startle + k * 30, Pace=230 + k * 20) for k in range(2)]


def plaza(t):
    """La plaza: the laurel, its limb and root, the house with the flat roof, the fountain, the third watcher, the cathedral behind."""
    out = [t.behind('cabo cathedral', 2420, 'BP168CATHEDRAL', 0.9, Glow=240, GlowStrength=0.55, GlowAt=[380, 610])]
    for k, (x, tex, flip) in enumerate(((1600, 'BP169HOUSEPLAZAB', False), (3520, 'BP169HOUSEPLAZAB', True), (1250, 'BP019HOUSEMC', True))):
        out.append(t.behind(f'cabo plaza behind {k}', x, tex, 0.8, flip))
    #--- The Cap's coffee on its way to the quay, and hens loose (2026-11-19, for two palms that floated over the houses behind).
    cw, ch = size('BP341CARTSACKS')
    out.append(still('cabo plaza coffee cart', 3650, t.ground(3650 + cw / 2) + 6 - ch, 'BP341CARTSACKS', Passable=True, FlipX=True))
    for k, (x, tex) in enumerate(((1640, 'BP145GALLINA'), (1700, 'BP146GALLINAB'), (3580, 'BP145GALLINA'))):
        out.append(creature(f'cabo plaza hen {k}', 'Perch', x, t.ground(x) + 2, tex, Frames=4, Startle=200, Pace=240, Runs=True))

    #--- The laurel on his line, its roots a curtain round the trunk (cover) and a way up it; the limb he walks east over the plaza.
    out.append(still('cabo laurel', LAUREL_X, LAUREL_Y, 'BP171LAUREL', Passable=True))
    out.append(still('cabo laurel limb', LAUREL_X + art.LAUREL_TRUNK, LIMB_TOP, 'BP172LAURELLIMB', OneWay=True))
    out.append({'kind': 'climbable', 'Id': 'cabo laurel roots', 'Position': [LAUREL_X + art.LAUREL_TRUNK - 40, LIMB_TOP - 10], 'Size': [80, STREET - LIMB_TOP + 10],
                'TextureName': 'BP488CLIMBCLEAR', 'Scale': 1, 'Intent': 'Climbable'})
    out.append(t.on_line('cabo laurel curtain', LAUREL_X + art.LAUREL_TRUNK - 100, 'BP173ROOTCURTAIN', Passable=True, Hides=True))
    out.append(rope('cabo laurel root', ROOT_PIVOT, ROOT_LEN, 3))
    #--- The house he lands on: its parapet the ledge.
    hw, hh = (v * ROOF_SCALE for v in size('BP169HOUSEPLAZA'))
    hy = t.ground(ROOF_X + hw / 2) + 8 - hh
    out.append(still('cabo plaza house', ROOF_X, hy, 'BP169HOUSEPLAZA', Passable=True, Scale=ROOF_SCALE))
    out.append(still('cabo plaza roof', ROOF_X, hy, 'BP170AZOTEA', OneWay=True, Scale=ROOF_SCALE))
    out.append(t.on_line('cabo fountain', 2560, 'BP184FOUNTAIN', sink=6, Passable=True, Hides=True))
    out.append({'kind': 'pickup', 'Id': 'cabo plaza stones', 'Position': [1760, int(t.ground(1815)) - 46], 'TextureName': 'BP006STONEPILE', 'Scale': 1, 'Intent': 'Pickup',
                'Stone': True, 'Endless': True})
    out.append({'kind': 'creature', 'Id': 'third watcher', 'Species': 'Watcher', 'Intent': 'Creature', 'Position': [2900, STREET], 'MinX': WATCH_MIN, 'MaxX': WATCH_MAX,
                'WakeSignal': 'seen.third', 'Damage': 10, 'TextureName': 'SS002KL', 'Scale': 1.3})
    out += [t.lamp(k, x) for k, x in enumerate((1990, 2960, 3960))]

    #--- The bell has struck: bats out of the belfries, the procession behind the plaza, a cat on the roof he is making for.
    out.append(creature('cabo bats', 'Flock', 2560, 180, 'BP178MURCIELAGO', Scale=0.8, Depth=0.88, Count=14, Frames=2, Beats=8, Pace=170, WakesAtX=1900,
                        MinX=2560, MaxX=400))
    out.append(creature('cabo procession', 'Flock', 4300, 560, 'BP180PENITENT', Scale=1.15, Depth=0.8, Count=16, Frames=2, Beats=1.1, Pace=30, WakesAtX=1700,
                        MinX=4300, MaxX=1000, Walks=True, Glow=70, GlowAt=list(art.CANDLE)))
    out += pigeons('cabo plaza', ROOF_X + 300, hy + 2, 300)
    out.append(t.front(0, 2280, 'BP175BUGANVILLA', 1.3, 1.6, 900))
    out.append(t.front(1, 3700, 'BP175BUGANVILLA', 1.35, 1.6, 920))
    out.append(mist('cabo plaza mist', 1500, STREET - 120, 2600, 120, 0.85, 5, 0.25))
    out.append(leaves('cabo laurel leaves', LAUREL_X, LAUREL_X + 1200, -100, STREET, 0.4))
    return out


def streets(t):
    """The edge of the town and the two watchers' streets: houses behind, lamps, washing and bougainvillea in front, cats."""
    out = []
    for k, (x, tex, flip) in enumerate(((350, 'BP169HOUSEPLAZAB', False), (4480, 'BP019HOUSEMC', False), (5150, 'BP169HOUSEPLAZAB', True),
                                        (6350, 'BP019HOUSEMC', True), (6800, 'BP169HOUSEPLAZAB', False))):
        out.append(t.behind(f'cabo street behind {k}', x, tex, 0.8, flip))
    for k, x in enumerate((250, 900)):
        out.append(t.behind(f'cabo edge platano {k}', x, 'BP143PLATANOBACK', 0.88, bool(k)))
    out += [t.lamp(k, x) for k, x in enumerate((950, 4480, 5260, 6020, 6780), 3)]
    #--- On the ridges of the little house at the edge of the town and of the galerie in the second street.
    out += pigeons('cabo edge', *t.on('house at 1300', 150, 26), 260)
    out += pigeons('cabo street', *t.on('house at 5800', 300, 14), 260)
    out.append(t.front(2, 4500, 'BP176LAUNDRY', 1.3, 1.0, 610))
    out.append(t.front(3, 6300, 'BP176LAUNDRY', 1.35, 1.0, 620))
    out.append(t.front(4, 600, 'BP175BUGANVILLA', 1.3, 1.6, 910))
    out.append(t.front(5, 5700, 'BP175BUGANVILLA', 1.3, 1.6, 910))
    out.append(mist('cabo street mist', 3900, STREET - 110, 3400, 110, 0.85, -4, 0.2))
    return out


def shore(t):
    """El muelle: the slip, the cayuco, the guásima's rope, the ladder out; the harbour, sloops, pelicans, fish."""
    #--- The shallows over the slipway's foot he wades; the deep, which carries him back to them, and the cayuco east to the wharf.
    out = [{'kind': 'water', 'Id': 'cabo slip shallows', 'Position': [SHALLOWS0, SURFACE], 'Size': [RAMP_FOOT - SHALLOWS0, 40], 'Look': 'Clear', 'Hue': 'Blue', 'Shore': True, 'Wade': True,
            'Face': 18, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'},
           {'kind': 'water', 'Id': 'cabo slip', 'Position': [RAMP_FOOT, SURFACE], 'Size': [SLIP1 - RAMP_FOOT, BED - SURFACE], 'Bed': True, 'Look': 'Clear', 'Hue': 'Blue', 'Shore': True, 'Current': 24,
            'DriftTo': RAMP_FOOT - 30, 'Buoyancy': 4700, 'Face': 30, 'Reflect': 0.8, 'Foam': 0.35,
            'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}]
    cw, ch = size('BP181CAYUCO')
    #--- Moored afloat over the shelf, its bow over the deep: waded to and shoved out, the current takes it to the wharf.
    out.append({'kind': 'pushable', 'Id': 'cabo cayuco', 'Position': [RAMP_FOOT - 170, SURFACE - ch + 16], 'TextureName': 'BP181CAYUCO', 'Scale': 1, 'Intent': 'Pushable',
                'Floats': True, 'Weight': 1.0, 'Steers': False, 'Grip': 0.5})
    kx, ky = GUASIMA_KNOT
    out.append(still('cabo slip limb', SLIP_PIVOT[0] - kx, SLIP_PIVOT[1] - ky, 'BP140LIMBGUASIMA', Passable=True))
    out.append(rope('cabo slip rope', SLIP_PIVOT, SLIP_LEN, 3))
    out.append(creature('cabo slip fish', 'Leap', RAMP_FOOT + 40, SURFACE, 'BP077BIAJACA', Count=2, MinX=RAMP_FOOT + 40, MaxX=SLIP1 - 60))
    out.append(creature('cabo pelican quay', 'Perch', SLIP1 + 60, WHARF + 4, 'BP179ALCATRAZ', Frames=4, Startle=240, Pace=240))
    out.append(creature('cabo pelican barrels', 'Perch', 23050, STREET - 112, 'BP179ALCATRAZ', Frames=4, Startle=220, Pace=240))
    out += [t.lamp(k, x) for k, x in enumerate((20220, 21680, 23000), 8)]
    out.append(t.front(6, 21950, 'BP175BUGANVILLA', 1.3, 1.6, 910))
    out.append(mist('cabo slip mist', SLIP0 - 300, SURFACE - 70, 1000, 90, 1.0, 6, 0.3))
    return out


def harbour(t):
    """The harbour behind the waterfront and the quay, sloops moored in it, lanterns lit."""
    out = []
    xs = tuple(SHORE0 - 300 + k * 2667 for k in range(6))
    y = HARBOUR_Y
    for k, x in enumerate(xs):
        out.append(still(f'cabo harbour {k}', x, y, 'BP182HARBOUR', Depth=0.6))
    for k, (x, flip) in enumerate(((21500, False), (22950, True))):
        out.append(t.behind(f'cabo sloop {k}', x, 'BP183SLOOP', 0.85, flip, Glow=150, GlowStrength=0.7, GlowAt=list(art.SLOOP_LIGHT)))
    return out


def lay(level):
    """Lays the two scenes' ground, then everything else, the treads last."""
    #--- The plans take the plane's depth each build, written back so the drawings and the plan agree.
    for path in PLANS:
        doc = PLANE.deepen(json.load(open(path, encoding='utf-8')))
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write('\n')
    treads = kit.ground(level, PLANS, 1110)
    t = Town(level)
    objs = harbour(t) + plaza(t) + streets(t) + shore(t)
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    level['Moods'].append(MOOD)
    level['Hazes'] = [HAZE]
    level['Deeps'].append([SLIP0 - 50, SLIP1 + 50])
    level['Reactions'].append(dict(On='seen.third', Cue='Growl07'))
    #--- Checkpoints in the plaza and on either side of the slip.
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[1700, STREET - 168], [20100, STREET - 168], [21560, WHARF - 168]])
    print(len(objs), 'town objects')
