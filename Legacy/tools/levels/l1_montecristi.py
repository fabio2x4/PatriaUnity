"""Montecristi in the cañada's recipe (PATRIA 3.4d, milestone 8): Gómez's yard, the batey and the corral, the town and the shore, in L1.

Fabio, 2026-10-30: "let's improve and extend the initial section with the bohios ... the foreground and the tall trees ... moving parts
in the back, puzzles, the ballpen and colors ... Gumbo limbo trees and other trees from the area". In the Línea Noroeste's dry forest:
- Gómez's yard (0-1600): the guayacán in flower over the table, a living fence of almácigo stakes, hens.
- El batey (BATEY0-BATEY1): the bohío with its portal, the cocina smoking, the ox cart, and the corral. Its hedge of tuna and
  sprouted stakes (Hurts) stands across the path, too wide to jump. Over it: the liana from the corral almácigo's high limb, caught
  running, swung onto the aljibe's flat top; or the cart pushed under the low limb, which he walks east over the hedge. Through it,
  blows. Back west, the aljibe's top reaches the low limb.
- The town and the shore (BATEY1-8000): bohíos and Gómez's neighbours, uva de playa, El Morro over the bay, the Brothers rocking.
- Everywhere: almácigos crossing the view in front at 1.25 and 1.5, almácigos, guayacanes, cana palms, bayahondas and cardones behind,
  maguey and cana fans swaying in front; goats that run off, goats grazing in the corral, a man leading his donkey along the far track,
  frigatebirds over the bay, smoke from the cocina, dust in the light.
The art is tools/ballpen/montecristi.py's; the ground is art/ballpen/plans/L1_batey.json.
"""
import kit
from kit import still, creature, rope, leaves, mist, size
import montecristi as art

PLAN = kit.plan('L1_batey')

BATEY0, BATEY_W = 1600, 3200
BATEY1 = BATEY0 + BATEY_W
#--- The river's near bank, where Montecristi's dressing stops.
SHORE_END = 7900

#--- The corral: the hedge across the path, the almácigo's trunk (its foot), the low limb's top, the aljibe, the cart.
HEDGE0, HEDGE1 = 3420, 3760
#--- The thorned hedge a tenth over its drawing (Fabio, 2026-12-15: a bit small), grown about its middle.
HEDGE_SCALE = 1.1
TREE_X = 4010
LIMB_X, LIMB_TOP = 3340, 300
ALJIBE_X = 3790
CART_X = 2920
#--- The liana, from the knot of the high limb: its end hangs where a running jump's middle passes, and he hangs clear of the hedge.
LIANA_LEN = 230
COCINA_X = 2560

#--- Where El Morro's foot stands, under the far edge of the tread.
FAR_FOOT = 636
DUST = '#E6D6B8'
#--- [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: Montecristi in the dry season's light, dust in it, no rain.
MOOD = [-400, SHORE_END - 200, 900, 1.0, 0.22, 0.12, 0.35, 0.0, 0.3]
HAZE = {'From': -400, 'To': SHORE_END, 'Fall': 900, 'Color': DUST}


def goats(id_, xs, depth, startle, roam, coats=('BP871GOATBODY', 'BP872GOATBBODY')):
    """Goats on the ground at their depth, the Animal rig (tools/ballpen/animals.py): grazing, ambling, looking up, and off at a run when he
    comes within startle, settling again further on inside roam (startle below zero: they only look up at him, the corral's)."""
    out = []
    for k, x in enumerate(xs):
        out.append(creature(f'{id_} {k}', 'Animal', x, 0, coats[k % 2], Depth=depth, Startle=startle + (k * 40 if startle > 0 else 0),
                            MinX=roam[0], MaxX=roam[1], FlipX=bool(k % 2)))
    return out


def ground_goats(p, objs):
    """Each goat's feet at the far edge of the tread under it (22 over his line): set on his line, behind it, the tread hid their legs."""
    for o in objs:
        o['Position'][1] = int(p.ground(o['Position'][0]) - 20)
    return objs


def fronts(p):
    """Almácigos crossing the whole view in front, about one a screen at each depth, kept off the cart's push and the corral."""
    out = []
    #--- The first at the frame's west edge, clear of Gómez's door where he starts (2026-12-15).
    for depth, tex, xs in ((1.25, 'BP232ALMACIGOFRONTA', (30, 2250, 4500, 5950, 7450)), (1.5, 'BP233ALMACIGOFRONTB', (1450, 2550, 5200, 6700))):
        for k, x in enumerate(xs):
            out.append(still(f'monte front almacigo {depth:g} {k}', x, 0, tex + p.card(), Depth=depth, Tall=True, FlipX=bool(k % 2)))
    #--- And behind, their crowns over the view: a few almácigo trunks at 0.75 and 0.85.
    for depth, xs in ((0.75, (1100, 3000, 5500, 7000)), (0.85, (300, 2700, 4700, 6300))):
        for k, x in enumerate(xs):
            out.append(still(f'monte back almacigo {depth:g} {k}', x, 0, 'BP234ALMACIGOBACK' + p.card(), Depth=depth, Tall=True, FlipX=bool(k % 2)))
    return out


def far(p):
    """Frigatebirds over El Morro (drawn in the backdrop, backdrop_l1.py), a man and his donkey on the track."""
    out = []
    out.append(creature('monte tijeretas', 'Flock', 5200, 130, 'BP253TIJERETA', Scale=0.8, Depth=0.45, Count=3, Frames=2, Beats=0.4, Pace=60, WakesAtX=4600,
                        MinX=4600, MaxX=8400))
    out.append(creature('monte arriero', 'Flock', BATEY0, 0, 'BP252ARRIERO', Scale=0.8, Depth=0.85, Count=1, Frames=2, Beats=1.0, Pace=28, WakesAtX=900,
                        MinX=BATEY0 - 400, MaxX=BATEY1 + 1400, Walks=True))
    out[-1]['Position'][1] = int(p.ground(BATEY0) - 4)
    return out


def yard(p):
    """Gómez's yard: the guayacán over the table, a cana palm, a cardón, the stake fence, hens, a goat on the path."""
    out = [p.behind('monte yard guayacan', 420, 'BP240GUAYACAN', 0.88),
           p.behind('monte yard cana', 1150, 'BP246CANA', 0.86, True),
           p.behind('monte yard almacigo', -120, 'BP235ALMACIGO', 0.9),
           p.behind('monte yard cardon', 980, 'BP241CARDON', 0.95),
           p.behind('monte yard stakes', 1050, 'BP259STAKES', 0.96)]
    out += [p.on_line('monte yard tuna', 1320, 'BP244TUNA', Passable=True)]
    for k, (x, tex) in enumerate(((760, 'BP145GALLINA'), (830, 'BP146GALLINAB'), (1240, 'BP145GALLINA'))):
        out.append(creature(f'monte yard hen {k}', 'Perch', x, p.ground(x) + 2, tex, Frames=4, Startle=200, Pace=240, Runs=True))
    out += ground_goats(p, goats('monte yard goat', (1450,), 0.98, 260, (1250, 2250)))
    out.append(p.front('monte yard penca', 360, 'BP260PENCA', 1.35, 1.4, 820))
    out.append(p.front('monte yard maguey', 1180, 'BP245MAGUEY', 1.3, 0.8, 760))
    out.append(leaves('monte yard leaves', 300, 900, -80, 640, 0.25))
    #--- No Manifesto on the table (Fabio, 2026-11-20): it was not found by the road, so the beat is gone.
    return out


def batey(p):
    """The bohío with its portal, the cocina smoking, the washing, goats on the path, the cart."""
    out = [p.behind('monte batey cana', 1640, 'BP246CANA', 0.88),
           p.on_line('monte bohio', 1720, 'BP257BOHIO', Passable=True),
           p.behind('monte batey almacigo', 2230, 'BP235ALMACIGO', 0.85, True),
           p.behind('monte batey bayahonda', 2420, 'BP247BAYAHONDA', 0.93),
           p.on_line('monte cocina', COCINA_X, 'BP258COCINA', Passable=True),
           p.behind('monte batey cardon', 3080, 'BP242CARDONB', 0.97, True),
           p.behind('monte batey tuna', 3300, 'BP244TUNA', 0.98)]
    for k, (x, tex) in enumerate(((2280, 'BP146GALLINAB'), (2350, 'BP145GALLINA'), (2880, 'BP145GALLINA'))):
        out.append(creature(f'monte batey hen {k}', 'Perch', x, p.ground(x) + 2, tex, Frames=4, Startle=200, Pace=240, Runs=True))
    out += ground_goats(p, goats('monte batey goat', (2440, 2500), 0.98, 300, (2250, 3350)))
    #--- The cart, unyoked by the cocina: about 450px of push to the low limb's end. Its Box starts at the bed, not the shaft's tip.
    cw, ch = size('BP254CARRETA')
    out.append({'kind': 'pushable', 'Id': 'the ox cart', 'Position': [CART_X, int(p.ground(CART_X + cw / 2)) - ch], 'TextureName': 'BP254CARRETA', 'Scale': 1,
                'Intent': 'Pushable', 'Weight': 1.0, 'Wheel': 'BP254CARRETAWHEEL', 'WheelAt': list(art.CART_WHEEL[:2]),
                'Box': [15, 2, 283, 129]})
    out.append(p.front('monte batey washing', 2050, 'BP176LAUNDRY', 1.3, 1.0, 610))
    out.append(mist('monte batey dust', 1500, 520, 2000, 120, 0.85, 4, 0.18))
    out.append(leaves('monte batey leaves', 2100, 2600, -80, 640, 0.25))
    return out


def corral(p):
    """The crossing: the hedge, the almácigo with its two limbs and its liana, the aljibe; goats grazing behind the stakes."""
    tw, th = art.CORRAL_TREE
    tree_x, tree_y = TREE_X - art.CORRAL_TRUNK, int(p.ground(TREE_X)) + 8 - th
    knot = (tree_x + art.CORRAL_KNOT[0], tree_y + art.CORRAL_KNOT[1])
    hw, hh = size('BP1886THORNHEDGE')
    aw, ah = art.ALJIBE
    ay = int(p.ground(ALJIBE_X + aw / 2)) + 6 - ah
    out = [p.behind('monte corral stakes 0', 3780, 'BP259STAKES', 0.95),
           p.behind('monte corral stakes 1', 4360, 'BP259STAKES', 0.95, True)]
    out += ground_goats(p, goats('monte corral goat', (3960, 4120, 4290, 4520), 0.93, -1, (3880, 4600)))
    out += [still('the corral almacigo', tree_x, tree_y, 'BP237ALMACIGOCORRAL', Passable=True),
            still('the low limb', LIMB_X, LIMB_TOP, 'BP238LOWLIMB', OneWay=True),
            rope('the corral liana', knot, LIANA_LEN, 3),
            still('the hedge', HEDGE0 - round(hw * (HEDGE_SCALE - 1) / 2), int(p.ground(HEDGE0 + hw / 2)) + 4 - round(hh * HEDGE_SCALE), 'BP1886THORNHEDGE',
                  Scale=HEDGE_SCALE, Passable=True, Hurts=10),
            still('the aljibe', ALJIBE_X, ay, 'BP255ALJIBE', Passable=True),
            still('the aljibe top', ALJIBE_X, ay, 'BP256ALJIBETOP', OneWay=True)]
    out.append(p.behind('monte corral guayacan', 4520, 'BP240GUAYACAN', 0.88, True))
    out.append(p.behind('monte corral cardon', 4700, 'BP241CARDON', 0.92, True))
    out.append(creature('monte corral cotorras', 'Flock', 4600, 150, 'BP071COTORRA', Scale=0.55, Depth=0.5, Count=6, Frames=2, Beats=6, Pace=320, WakesAtX=3400,
                        MinX=4600, MaxX=1200))
    out.append(creature('monte corral butterflies', 'Perch', 4080, p.ground(4080) - 150, 'BP108BUTTERFLY', Frames=2, Hovers=True, Startle=120, Pace=200))
    out.append(leaves('monte corral leaves', 3300, 4200, -80, 640, 0.35))
    out.append(mist('monte corral dust', 3400, 540, 1600, 110, 0.9, -3, 0.16))
    return out


def town(p):
    """Montecristi's edge and its shore: almácigos and cana palms behind, uva de playa, a cardón; the Brothers rocking; pelicans."""
    out = [p.behind('monte town cardon', 5000, 'BP241CARDON', 0.95, True),
           p.behind('monte town almacigo', 5560, 'BP235ALMACIGO', 0.88),
           p.behind('monte town cana 0', 6150, 'BP246CANA', 0.86),
           p.behind('monte town cana 1', 7600, 'BP246CANA', 0.84, True),
           p.behind('monte town bayahonda', 6450, 'BP247BAYAHONDA', 0.92, True),
           p.behind('monte shore uva 0', 6950, 'BP248UVA', 0.96),
           p.on_line('monte shore uva 1', 7850, 'BP248UVA', Passable=True),
           p.on_line('monte town tuna', 5420, 'BP244TUNA', Passable=True)]
    out += ground_goats(p, goats('monte town goat', (5300,), 0.98, 280, (5100, 6300)))
    #--- On the boulder's crown.
    boulder = next(o for o in p.level['WorldObjects'] if o.get('Id') == 'the shore boulder')
    out.append(creature('monte shore pelican', 'Perch', boulder['Position'][0] + 130, boulder['Position'][1] + 36, 'BP179ALCATRAZ', Frames=4, Startle=240, Pace=240))
    out.append(p.front('monte town penca', 5300, 'BP260PENCA', 1.35, 1.4, 820))
    out.append(p.front('monte town maguey', 6100, 'BP245MAGUEY', 1.3, 0.8, 760))
    out.append(mist('monte shore haze', 6200, 520, 1800, 120, 0.8, 5, 0.2))
    return out


def smoke():
    """The cocina's fogón: thin smoke out of the gap under its ridge, the breeze taking it east."""
    w, h = size('BP258COCINA')
    sx, sy = art.COCINA_SMOKE
    return {'Name': 'the cocina', 'Position': [COCINA_X + sx, 640 + 8 - h + sy], 'Shape': 'Smoke', 'DurationMs': 4200, 'Interval': [200, 340],
            'VelocityX': [0.08, 0.22], 'VelocityY': [-0.45, -0.25], 'RotationSpeed': [-0.005, 0.005], 'Acceleration': [0.003, 0], 'FadeIn': True, 'FadeOut': True,
            'ScaleFrom': 0.3, 'ScaleTo': 1.4, 'ScaleStartMs': 300, 'Opacity': 150, 'Always': True}


def lay(level):
    """Lays the batey's ground, then the dressing and the corral."""
    treads = kit.ground(level, [PLAN], 980)
    p = kit.Place(level)
    objs = far(p) + fronts(p) + yard(p) + batey(p) + corral(p) + town(p)
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    level['Moods'] = [MOOD] + level.get('Moods', [])
    level['Hazes'] = [HAZE] + level.get('Hazes', [])
    level['Emitters'] = [smoke()] + level.get('Emitters', [])
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[2700, int(p.ground(2700)) - 168], [4300, int(p.ground(4300)) - 168]])
    print(len(objs), 'montecristi objects')
