"""Builds L13, La Habana (Fabio, 2026-12-01): played as Gómez, 24 February 1899, the fourth anniversary of the rising, the day he rode into
Havana by the Calzada del Cerro to crowds; the war Martí started, won without him. No combat. L14, the Quinta de los Molinos, follows it (2026-12-04).
Writes PMGuanabo2x4/Content/Levels/L13.json whole and the ground's plans art/ballpen/plans/L15_havana.json and L15_havana_end.json.

West to east, in the game's x:
- 0-2400 the Calzada del Cerro: quintas behind their columns among palms and mangos, the earth road, the first of the crowd.
- 2400-6000 a street of Old Havana as O'Reilly is: houses of two and three storeys with iron balconies, shops and their awnings.
  A volanta has a wheel down a broken drain across the street (3200), its calesero down heaving at it: a plank lies on a stone under
  the wheel, and his weight on its raised end levers it out; the volanta drives on. Past the solar the crowd is too thick to pass
  (5000-5800): up the solar's ladders past the washing to the roof, along the roofs over the crush, down the workers' ladder into the
  side street.
- 6000-8800 the portales: arcades over the pavement, the market's stalls; a bookshop under them, its tall case of books, and on top
  of the case the page: Martí's letter of 1884 to Gómez, "Un pueblo no se funda, General, como se manda un campamento".
- 8800-11400 the cathedral's square, its old front over the cobbles, coches waiting for fares. At its east end workers hoist a banner
  across the way on a gallows and a counterweight: a crate pushed under the basket, his weight on it brings the banner up.
- 11400-15000 the Prado: laurels, iron benches, lamps, an old soldier barefoot who salutes him; the horse tram waits at its stop, the
  crowd packed past it (13700); the moment he jumps onto its rear platform the cochero starts the horse, and the crowd parts for it: he
  rides on or jumps off and walks in its wake.
- 15000-19200 the end (2026-12-02): the Palace of the Captains General over its square, the crowd thickest, Martí's portraits carried,
  the American flag of 1899 over it, the Fuerza and the bay past it with the wreck of the Maine. He goes in by the door under the balcony
  (a threshold, as the church: no fade), across the patio past Columbus to the grand stair, up it and back along the upper gallery, and
  out onto the balcony, where he stands: the crowd hails him, Martí's words, the end.
The near layer, in front of his plane and pale (his ask: "not too dark, but light colored"), is tools/ballpen/havana_end.py's, with his
palms in the Cerro. His people are all of it (WorldObjects/Creatures/Street.cs): passers-by dressed from tools/ballpen/havana_people.py,
the volantas, coches, carretas and the tram of havana_vehicles.py and havana_ways.py; the houses are tools/ballpen/havana.py's; the end's
and the ways' tools/ballpen/havana_end.py's and havana_ways.py's; the backdrop tools/ballpen/backdrop_l13.py (0016). Run:
    py tools/levels/l13.py
    py tools/ballpen/build.py <the ground pieces changed> --register
"""
import json
import os
import sys

import numpy as np

import kit
import plane

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import oblique
import havana as art
import havana_people as folk
import havana_end as end_art
import havana_ways as ways
import havana_greet as greet

AT, PIECES, W = 0, 10, 1600
N = 1117
PLAN = kit.plan('L15_havana')
#--- The ground past the old end, its own plan so its numbers keep clear of BP1150-BP1172.
MORE, MORE_N = 2, 1180
MORE_PLAN = kit.plan('L15_havana_end')
END = AT + (PIECES + MORE) * W
FOLDER = '0016'
G = 690
GOMEZ = 'SS004GOMEZ'
#--- The plane: deep, a street across it (Fabio, 2026-11-15: never a thin line). Behind his line the far pavement under the houses,
#--- the road, the near kerb; his line on the near pavement, and its front edge.
FAR, NEAR = 210, 64
PAVEMENT = (148, FAR)
ROAD = (34, 142)
KERB_FAR, KERB_NEAR = 142, 28
#--- Where the street begins to be paved: the Cerro's earth road west of it.
PAVED = 2400
STRETCHES = [(0, 'the Calzada del Cerro'), (2400, "a street as O'Reilly is"), (6000, 'the portales'), (8800, "the cathedral's square"),
             (11400, 'the Prado'), (15000, "the palace's square")]
PLAZA = (8800, 11400)
#--- The portales and the market kept in the first palette, ocre, lime-yellow and turquoise, the flags in hands (Fabio, 2026-12-01: "I want to
#--- see that too"); the rest in grey, beige, firebrick, brown, black and green.
FIRST = (6000, 8800)
PRADO = 11400
PRADO_END = 15000

#--- The bands the street's people keep, px behind his line (below zero, in front of him).
BANDS = dict(Pavement=[156, 202], Road=[42, 134], Near=[-52, -16])
#--- The bread man and the old soldier are placed by hand; everyone else may come up in the crowd.
WARDROBE = [n for n in folk.MEN if n not in ('BP1084BREAD', 'BP1223VETERAN')] + list(folk.WOMEN)
VETERAN = 'BP1223VETERAN'
#--- What they carry up (Fabio, 2026-12-02: more pictures of Martí, more diverse): the flag twice, the parasol, his three portraits.
HOLDS = [folk.FLAG, folk.PARASOL, folk.FLAG, end_art.PORTRAIT, ways.OVAL, ways.PRINT]
PORTRAITS = [end_art.PORTRAIT, folk.PARASOL, ways.OVAL, ways.PRINT]
HORSES = ['BP942HORSE', 'BP943HORSEB', 'BP944HORSEW', 'BP945HORSEG']
CLEAR = 'BP488CLIMBCLEAR'
#--- Gómez astride (tools/sprites/gomez_rider.py), and where he gets down.
RIDER = 'SS004GOMEZRIDE'
DISMOUNT = 2150

#--- The ways, west to east ----------------------------------------------------------------------------------------------------------
#--- The volanta down the drain: its wheel's x, the lever's pin.
STUCK = 3200
DRAIN = STUCK - 12
#--- A lever's pin three quarters along the beam: the long arm his, the short one under the wheel.
LEVER_PIN = (STUCK - 50, G - 36)
#--- The house over the street on its arch, the volanta in its opening.
ARCH_X = STUCK - 190
#--- The solar takes the place of the fifth house in the row; its gate is the threshold; the crowd too thick to pass past it.
SOLAR_IN_ROW = 5
JAM = (4960, 5800)
#--- The bookshop under the portales.
SHOP_X = 7720
#--- The banner hoist at the cathedral square's east end: the banner on its frame across the way, the basket hung west of it.
BANNER_X = 11100
BASKET_X = 10930
SHEAVE = (11050, 160)
BASKET_DROP = 190
CRATE_X = 10560
#--- The tram on the Prado: its stop, where its run ends, the depot siding's points (drawn in the paving), the crowd packed past it.
TRAM_STOP, TRAM_END = 12600, 14500
TRAM_SPEED = 130
SWITCH_X = 12420
RAILS = (12200, 15150)
PRADO_JAM = (13700, 14360)
TRAM_K = 0.5 / ways.TRAM_DENSITY
#--- Its rear platform's left and its deck's top, from the tram's drawing (havana_ways.py TRAM_STEP): the clear solid lies on the drawn deck.
TRAM_OFFSET = (ways.TRAM_AXLE[0] - ways.TRAM_STEP[0]) * TRAM_K
TRAM_FLOOR = G - round((ways.TRAM_R + (ways.TRAM_AXLE[1] - ways.TRAM_STEP[2])) * TRAM_K)


def stretch(x):
    return [name for x0, name in STRETCHES if x0 <= x][-1]


PLANE = plane.Plane([(0, FAR, NEAR), (END, FAR, NEAR)])


def rails(a, b):
    """The tram's rails set in the paving either side of his line, and the depot's siding leaving them at the points."""
    ops = []
    a, b = max(a, RAILS[0]), min(b, RAILS[1])
    if a < b:
        for back in (18, -18):
            y = G - back
            ops.append(dict(Op='tube', Spine=[oblique.at(a, y, G), oblique.at(b, y, G)], Width=4, Style='groove', Ribs=0.5, Hi=0.8))
    if a <= SWITCH_X <= b + 400:
        for back in (18, -18):
            pts = [oblique.at(SWITCH_X + 40 - k * 40, G - back - k * k * 4.5, G) for k in range(6)]
            ops.append(dict(Op='tube', Spine=pts, Width=3.5, Style='groove', Ribs=0.5, Hi=0.75))
    return ops


def paving(x0):
    """The street laid on a piece's top face: flags on both pavements with their kerbs, cobbles in the road; the Cerro's earth bare. The
    palace's floor is flags across, inside and out; the Prado has the tram's rails; O'Reilly a drain across."""
    rnd = np.random.default_rng(15000 + x0)
    a, b = max(x0, PAVED), x0 + W
    if a >= b:
        return []
    #--- What is laid far back is drawn west of its x by the plane's slant: lay from further east, so the piece's east end is covered.
    b += round(oblique.RUN * FAR) + 40
    far, near = G - FAR, G + NEAR
    if x0 >= 16000:
        return oblique.flags(a, b, far + 2, near - 2, G, rnd, rows=5, length=(80, 130), missing=0.03)
    ops = oblique.flags(a, b, far + 2, G - PAVEMENT[0], G, rnd, rows=2, length=(60, 100), missing=0.05)
    ops += oblique.kerb(a, b, G - KERB_FAR - 6, G, rnd)
    ops += oblique.cobbles(a, b, G - ROAD[1], G - ROAD[0], G, rnd)
    ops += oblique.kerb(a, b, G - KERB_NEAR - 6, G, rnd)
    ops += oblique.flags(a, b, G - KERB_NEAR + 2, near - 2, G, rnd, rows=3, length=(70, 120), missing=0.04)
    ops += rails(x0, x0 + W)
    if x0 <= DRAIN < x0 + W:
        ops += oblique.drain(DRAIN, far, near, G, rnd)
    return ops


def write_plan(path, first, count, n):
    pieces = []
    for k in range(first, first + count):
        x0 = AT + k * W
        line = [[x, G] for x in range(0, W + 1, 100)]
        paved = x0 + W > PAVED
        #--- Havana's palette (Fabio, 2026-12-01): no ocre; the street's stone grey, the Cerro's earth road beige, brown under it.
        tread = {'Paper': 'stonelight'} if x0 >= PAVED else {'Paper': 'beige'} if x0 + W <= PAVED else {'Paper': 'beige', 'PaperTo': 'stonelight', 'PaperAcross': [PAVED - x0 - 120, PAVED - x0 + 60]}
        earth = 'brown'
        a, b = FIRST
        if x0 < b and x0 + W > a:
            #--- The first palette's ocre across the portales, turning to the stone either side.
            earth = 'ocre' if a <= x0 and x0 + W <= b else 'brown'
            if x0 < a:
                tread = {'Paper': 'stonelight', 'PaperTo': 'ocre', 'PaperAcross': [a - x0 - 100, a - x0 + 100]}
            elif x0 + W > b:
                tread = {'Paper': 'ocre', 'PaperTo': 'stonelight', 'PaperAcross': [b - x0 - 100, b - x0 + 100]}
            else:
                tread = {'Paper': 'ocre'}
        p = dict(Stem=f'HV{chr(65 + k)}', Word='EARTH', Id=f'the havana ground {k}', Note=f'L15, La Habana: {stretch(x0 + W / 2)}.',
                 Line=PLANE.walk_line(x0, line), Paper=earth, Tread=tread, Ground={'Roots': 0 if paved else 1, 'Hints': ['conduit', 'seam']},
                 Grass=not paved, TreadOp={'Clods': 4} if paved else {'Ruts': [0.3, 0.62], 'Clods': 8}, TreadExtra=paving(x0), Bottom=830)
        if paved and x0 < PAVED:
            p['GrassRuns'] = [[0, PAVED - x0]]
            p['Grass'] = True
        p['TreadDepth'] = PLANE.depth_in(x0, W, p['Line'])
        pieces.append(p)
    plan = dict(X=AT + first * W, N=n, Width=W, TreadFar=FAR, TreadNear=NEAR, TreadOp=dict(Patch=0.2, Clods=6), Pieces=pieces)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')


#--- The houses -----------------------------------------------------------------------------------------------------------------------
#--- Each stands on the far edge of the plane, a hair back from it so the people on the pavement are always drawn before it.
HOUSE_DEPTH = 0.995
#--- What hangs on a front, a hair nearer than it.
ON_FRONT = 0.9955


def standing(id_, x, tex, depth=HOUSE_DEPTH, back=FAR, sink=4, flip=False, scale=1.0, **kw):
    """A picture standing on the plane `back` behind his line, its foot sunk a little."""
    w, h = kit.size(tex)
    return kit.still(id_, x, G - back - round(h * scale) + sink, tex, Depth=depth, Passable=True, Scale=scale, **({'FlipX': True} if flip else {}), **kw)


def house_top(tex, back=FAR, sink=4):
    return G - back - kit.size(tex)[1] + sink


#--- The rows of house fronts, west to east, each (picture, flipped); a side street's gap where None. The solar is the fifth.
ROW = [('BP1102CASA', False), ('BP1105CASAD', False), ('BP1103CASAB', False), None, ('BP1104CASAC', False), ('BP1211SOLARFRONT', False),
       ('BP1111CASAG', False), ('BP1106CASAE', False), None, ('BP1105CASAD', True), ('BP1102CASA', True)]
PORTALES = [('BP1150PORTALFIRST', False), ('BP1151PORTALCFIRST', False), ('BP1152PORTALBFIRST', True), ('BP1150PORTALFIRST', True)]


def row_places():
    """Each house of the row and the portales with its x, the side streets' gaps as (x, None)."""
    out, x = [], PAVED - 40
    for item in ROW:
        if item is None:
            out.append((x, None, False))
            x += 220
            continue
        out.append((x,) + item)
        x += kit.size(item[0])[0] - 30
    x = max(x, 6000)
    for item in PORTALES:
        out.append((x,) + item)
        x += kit.size(item[0])[0] - 30
    return out


PLACES = row_places()
SOLAR_X = PLACES[SOLAR_IN_ROW][0]
SOLAR_GATE = SOLAR_X + ways.SOLAR_W // 2 - 40
SOLAR_TO = SOLAR_X + ways.SOLAR_W + 20
#--- The solar's courtyard stands on the far edge, its upper gallery and roof where it draws them; the neighbours' roofs as theirs.
COURT_TOP = G - FAR + 4 - ways.COURT_H
COURT_GALLERY = COURT_TOP + ways.COURT_H - ways.SOLAR_UP
ROOFS = house_top('BP1111CASAG') + 34


def houses():
    out = []
    #--- The Cerro: two quintas back from the road among their trees.
    for k, (x, tex) in enumerate(((420, 'BP1100QUINTA'), (1440, 'BP1101QUINTAB'))):
        out.append(standing(f'cerro quinta {k}', x, tex, depth=0.93, back=FAR))
    for k, (x, tex, depth, flip) in enumerate(((150, 'Palm05', 0.9, False), (1180, 'Palm02', 0.92, True), (2150, 'Palm06', 0.91, True),
                                                (900, 'BP144MANGO', 0.88, False), (2000, 'BP144MANGO', 0.86, True))):
        out.append(standing(f'cerro tree {k}', x, tex, depth=depth, back=FAR - 26, sink=10, flip=flip))
    for k, (x, tex, flip) in enumerate(PLACES):
        if tex is None:
            continue
        #--- The solar shows its court to the street, no front and no threshold (Fabio, 2026-12-02: ladders seen as he comes, no black bar).
        if tex == 'BP1211SOLARFRONT':
            continue
        out.append(standing(f'street house {k}', x, tex, flip=flip))
    #--- The cathedral over its square, houses either side of it.
    cw, _ = kit.size('BP1113CATHEDRAL')
    cx = (PLAZA[0] + PLAZA[1]) // 2 - cw // 2
    out += [standing('the cathedral', cx, 'BP1113CATHEDRAL', back=FAR + 4), standing('plaza house west', cx - 560, 'BP1111CASAG', flip=True),
            standing('plaza house east', cx + cw + 10, 'BP1108PORTALB')]
    #--- The Prado: across the paseo a palace's portales and its neighbours.
    x = PRADO + 120
    for k, (tex, flip) in enumerate((('BP1112PALACIO', False), ('BP1106CASAE', True), ('BP1112PALACIO', True), ('BP1109PORTALC', False))):
        out.append(standing(f'prado house {k}', x, tex, depth=0.97, flip=flip))
        x += kit.size(tex)[0] - 20
    return out + palace() + marti_on_walls()


def bay_center(x, k):
    return x + art.SIDE + k * art.BAY + art.BAY // 2


#--- Martí on the walls (Fabio, 2026-12-02: "a few more pictures of Marti, and more diverse, in the buildings"): a cloth hung from a
#--- balcony's rail, a medallion between the upper windows, a print pasted by a door; (house index in PLACES or a world x, bay, kind).
HUNG = [(1, 0, 'banner'), (2, 2, 'medallion'), (0, 1, 'poster'), (4, 1, 'medallion'), (6, 1, 'banner'), (7, 3, 'poster'), (9, 0, 'banner'),
        (11, 2, 'banner'), (12, 4, 'medallion'), (13, 1, 'banner'), (14, 2, 'poster')]


def marti_on_walls():
    out = []
    for n, (i, bay, kind) in enumerate(HUNG):
        x, tex, flip = PLACES[i]
        if tex is None:
            continue
        top = house_top(tex)
        h = kit.size(tex)[1]
        cx = bay_center(x, bay)
        ground_floor = top + h - art.FLOORS[0]
        if kind == 'banner':
            bw, _ = kit.size(ways.BANNER)
            out.append(kit.still(f'marti banner {n}', cx - bw // 2, ground_floor - 60, ways.BANNER, Depth=ON_FRONT, Passable=True, Sway=1.2, SwayPivot=[bw // 2, 0]))
        elif kind == 'medallion':
            mw, mh = kit.size(ways.MEDALLION)
            out.append(kit.still(f'marti medallion {n}', cx + art.BAY // 2 - mw // 2, ground_floor - art.FLOORS[1] + 10, ways.MEDALLION, Depth=ON_FRONT, Passable=True))
        else:
            pw, ph = kit.size(ways.POSTER)
            out.append(kit.still(f'marti poster {n}', cx + art.BAY // 2 - pw // 2, ground_floor + 40, ways.POSTER, Depth=ON_FRONT, Passable=True))
    #--- On the Prado's palaces, and either side of the balcony on the palace of the Captains General.
    for n, x in enumerate((bay_center(PRADO + 120, 2), bay_center(PRADO + 120, 6))):
        bw, _ = kit.size(ways.BANNER)
        out.append(kit.still(f'prado marti banner {n}', x - bw // 2, house_top('BP1112PALACIO') + 140, ways.BANNER, Depth=0.9705, Passable=True, Sway=1.0, SwayPivot=[bw // 2, 0]))
    mw, mh = kit.size(ways.MEDALLION)
    for n, bay in enumerate((1, 7)):
        out.append(kit.still(f'palace medallion {n}', bay_center(PALACE_X, bay) - mw // 2, palace_top() + 120, ways.MEDALLION, Depth=ON_FRONT, Passable=True,
                             Outside=PALACE_DOOR.id))
    return out


def street_things():
    """What stands on the pavements: lamps, the market's stalls, benches."""
    out = []
    for k, x in enumerate(range(PAVED + 300, END, 620)):
        kw = {'Outside': PALACE_DOOR.id} if x > DOOR - 40 else {}
        out.append(standing(f'lamp {k}', x, 'BP174LAMP', depth=0.996, back=PAVEMENT[0] + 6, sink=2, **kw))
    for k, x in enumerate(range(6300, 8600, 380)):
        if abs(x - SHOP_X - 200) < 380:
            continue
        out.append(standing(f'market stall {k}', x, ('BP1154STALLFIRST', 'BP1155STALLBFIRST')[k % 2], depth=0.997, back=PAVEMENT[0] + 14, sink=2, flip=k % 3 == 1))
    for k, x in enumerate(range(PRADO + 200, PRADO_END - 400, 1150)):
        out.append(standing(f'prado laurel {k}', x, 'BP171LAUREL', depth=0.985, back=FAR - 6, sink=14, scale=0.5, flip=k % 2 == 1))
    for k, x in enumerate(range(PRADO + 560, PRADO_END, 760)):
        out.append(standing(f'prado bench {k}', x, 'BP1116BENCH', depth=0.996, back=PAVEMENT[0] + 10, sink=2))
    return out


#--- The near layer: in front of his plane, pale (Fabio, 2026-12-02: "not too dark, but light colored"); each stands up out of the bottom of
#--- the frame, its foot under it in every view (DepthProp pins it there while the camera is drawn back), or hangs into its top. Washed
#--- toward the haze's papel by `Fade`; his palms coloured by tools/drawings/inkcolor.py (2026-12-06), only a touch washed.
NEAR_DEPTH, NEAR_DARK, NEAR_FADE, PALM_FADE = 1.3, 0.0, 0.25, 0.1
NEARBY = [(700, 'Palm02Color', False), (1950, 'Palm04Color', True), (2750, 'BP1162FRONTBOLLARD', False), (3500, 'BP1161FRONTLAMP', False),
          (2900, 'BP1164FRONTBALCONY', False), (5300, 'BP1162FRONTBOLLARD', False), (9300, 'BP1164FRONTBALCONY', True),
          (6500, 'BP1160FRONTCOLUMN', False), (7500, 'BP1160FRONTCOLUMN', True), (8500, 'BP1160FRONTCOLUMN', False),
          (9600, 'BP1161FRONTLAMP', False), (10700, 'BP1162FRONTBOLLARD', False), (12300, 'BP1161FRONTLAMP', False),
          (13900, 'BP1161FRONTLAMP', False), (15100, 'BP1162FRONTBOLLARD', False)]


def front_things():
    out = []
    for k, (x, tex, flip) in enumerate(NEARBY):
        w, h = kit.size(tex)
        kw = dict(Depth=NEAR_DEPTH, Darkness=NEAR_DARK, Fade=PALM_FADE if tex.startswith('Palm') else NEAR_FADE, Passable=True, **({'FlipX': True} if flip else {}))
        if 'BALCONY' in tex:
            #--- Hung from above: its pivot at its top, so it is pinned over the frame's top edge.
            out.append(kit.still(f'near {k}', x, G - 900, tex, SwayPivot=[w // 2, 0], **kw))
        else:
            out.append(kit.still(f'near {k}', x, G + 150 - h, tex, **kw))
    return out


#--- The end: the Palace of the Captains General ----------------------------------------------------------------------------------------
PALACE_X = 15400
#--- Where the Prado's last house ends, west of the palace: the gap the square looks out of to the harbour.
SQUARE_GAP = 15016
FLAG_SCALE = 0.7
#--- Its door: under the balcony, in the middle of the portales. In through it is a threshold (Fabio, 2026-12-02: "Why a fade out?").
DOOR = PALACE_X + art.SIDE + 4 * art.BAY + art.BAY // 2
PALACE_DOOR = kit.Threshold('the palace door', DOOR, 60, seconds=1.2)
#--- Inside, west to east: the zaguán, the patio, the stair rising west from the patio's east end to the upper gallery, the east wall.
ZAGUAN = DOOR + 6
PATIO = (ZAGUAN + ways.ZAGUAN_W, ZAGUAN + ways.ZAGUAN_W + ways.PATIO_W)
STAIR = (PATIO[1] - 40, PATIO[1] - 40 + ways.STAIR_RUN)
EAST_WALL = END - ways.WALL_W
UPPER = G - ways.FLOOR_UP


def palace_top():
    return G - FAR - kit.size(end_art.PALACE)[1] + 4


def palace():
    """The palace on its pavement, the flag of 1899 on its parapet; past it the Fuerza and the bay with the Maine's wreck in it."""
    top = palace_top()
    w, _ = kit.size(end_art.PALACE)
    out = [standing('the palace', PALACE_X, end_art.PALACE, Outside=PALACE_DOOR.id),
           #--- On a short staff, its cloth just over the parapet, so the view from the balcony takes it in; the staff's foot is hidden behind the front.
           kit.still('the palace flag', PALACE_X + w // 2 - 230 - round(end_art.FLAG_FOOT[0] * FLAG_SCALE), top + end_art.ROOF - 14 - round(170 * FLAG_SCALE), 'BP1170USFLAG',
                     Depth=HOUSE_DEPTH - 0.001, Passable=True, Scale=FLAG_SCALE, Outside=PALACE_DOOR.id)]
    x = PALACE_X + w - 10
    #--- The Plaza de Armas opens on the harbour east of the palace (Fabio, 2026-12-02: the Maine, "Add some visual for this").
    out += [standing('the fuerza', x + 80, 'BP1201FUERZA', depth=0.9, back=FAR + 40, Outside=PALACE_DOOR.id),
            standing('the bay', x - 300, 'BP1199BAY', depth=0.78, back=FAR + 90, Outside=PALACE_DOOR.id)]
    #--- From the square the harbour shows past its corner, between the Prado's last house and the palace, the Maine's wreck in it (Fabio,
    #--- 2026-12-03: "put the Maine in the palace square view too"): the same picture, its wreck (660-1000 in it) in that gap.
    out.append(standing('the square bay', SQUARE_GAP - 730, 'BP1199BAY', depth=0.78, back=FAR, Outside=PALACE_DOOR.id))
    return out


def balcony():
    """The balcony he comes out on: the slab he stands on, the pilaster at its west end, the rail drawn over his legs. East it opens onto
    the upper gallery he comes along from inside."""
    floor = palace_top() + end_art.FLOOR
    x0, x1 = PALACE_X + end_art.BALCONY[0], PALACE_X + end_art.BALCONY[1]
    pw, ph = end_art.PIER
    return [kit.still('balcony slab', x0 - pw, floor, 'BP1169PALACESLAB', Outside=PALACE_DOOR.id),
            kit.still('balcony pier west', x0 - pw, floor - ph, 'BP1168PALACEPIER', Outside=PALACE_DOOR.id),
            kit.still('balcony rail', x0, floor - end_art.RAIL_H + 2, 'BP1167PALACERAIL', FrontTexture='BP1167PALACERAIL', Passable=True, Outside=PALACE_DOOR.id)]


def inside():
    """The palace from inside (Fabio, 2026-12-02, from the ideas: "walk the palace from the portales into its courtyard ... and up the grand
    stair to the balcony"): the zaguán, the patio's far side, Columbus, the arcade under the upper gallery, the stair, the
    gallery and its rail over his legs, the east wall that ends the chapter."""
    ins = dict(Inside=PALACE_DOOR.id)
    #--- The far side behind everything else in the patio, Columbus standing before it, his head under the arcade's crowns: at full height it
    #--- rose behind the gallery rail as a white ghost (Fabio, 2026-12-03). The palms were taken out the same day: their crowns sat on the gallery.
    out = [standing('the zaguan', ZAGUAN, 'BP1192PALACEZAGUAN', depth=0.993, **ins),
           standing('the patio', PATIO[0], 'BP1191PALACEPATIO', depth=0.993, **ins),
           standing('the patio east wing', PATIO[1] - 10, 'BP1224PALACEEAST', depth=0.993, **ins),
           standing('columbus', (PATIO[0] + PATIO[1]) // 2 - 38, 'BP1193COLUMBUS', depth=0.998, back=120, scale=0.5, **ins)]
    for k, x in enumerate(range(PATIO[0], STAIR[0] - 100, ways.ARCADE_W)):
        out.append(kit.still(f'patio arcade {k}', x, UPPER, 'BP1194PALACEARCADE', Passable=True, **ins))
    #--- The upper gallery: a ledge he stands on from above, its slab drawn, its rail over his legs; from the door's line to the stair's head.
    gw, gh = kit.size('BP1196PALACEGALLERY')
    for k, x in enumerate(range(DOOR, STAIR[0], gw)):
        out.append(kit.still(f'upper gallery {k}', min(x, STAIR[0] - gw + 20), UPPER - ways.RAIL_H, 'BP1196PALACEGALLERY', FrontTexture='BP1197PALACEGALLERYRAIL',
                             Passable=True, **ins))
    out.append(kit.still('upper gallery floor', DOOR - 20, UPPER, CLEAR, Box=[0, 0, STAIR[0] + 20 - DOOR, ways.SLAB_H], OneWay=True))
    sw, sh = kit.size('BP1195PALACESTAIR')
    out.append(dict(kind='sloped', Id='the grand stair', Position=[STAIR[0], G - sh], TextureName='BP1195PALACESTAIR', Scale=1, Intent='Sloped', Inside=PALACE_DOOR.id,
                    Surfaces=[dict(Vertices=[[-20, sh - ways.FLOOR_UP], [0, sh - ways.FLOOR_UP], [sw, sh], [sw + 30, sh]])]))
    ww, wh = kit.size('BP1198PALACEWALL')
    out.append(kit.still('the palace east wall', EAST_WALL, G + 140 - wh, 'BP1198PALACEWALL', **ins))
    return out


#--- The ways -------------------------------------------------------------------------------------------------------------------------

def volanta():
    """The volanta stuck in the drain (Fabio, 2026-12-02, from the ideas): one lever in plain sight, a plank on its stone under the wheel,
    the calesero down heaving at the wheel (Street.Vehicles.cs); his weight on the plank's raised end levers the wheel out and the
    calesero drives on. Until then the carriage fills the way."""
    pw, ph = kit.size('BP1209PLANK')
    sw, sh = kit.size('BP1210LEVERSTONE')
    ax0, ax1 = ways.ARCH_OPEN
    ah = ways.ARCH_OPEN_H - 10
    opening = (ARCH_X + ax0, ARCH_X + ax1)
    #--- The house on its arch spans the street: its near face on his line, its opening cut clear (havana_ways.py), the carriage seen through it.
    return [kit.still('the arch', ARCH_X, G + 10 - ways.ARCH_SIZE[1], 'BP1225ARCH', Passable=True),
            #--- Over the opening the house is masonry to the sky: no way over the carriage stuck under it.
            kit.still('the arch over the way', opening[0], G - 1400, CLEAR, Box=[0, 0, opening[1] - opening[0], 1400 - ah]),
            kit.still('the stuck volanta', opening[0], G - ah, CLEAR, Box=[0, 0, opening[1] - opening[0], ah], BreaksOn='volanta.free', BreaksInto='Vanish'),
            {'kind': 'trough', 'Id': 'the plank lever', 'Pivot': list(LEVER_PIN), 'Pin': [pw * 3 // 4, ph // 2], 'Rim': 2, 'FarRim': 2, 'Bed': 6, 'Belly': ph - 2,
             'Ends': [2, pw - 2], 'Angle': 10, 'MaxTilt': 10, 'Lean': 60, 'Mass': 40, 'TextureName': 'BP1209PLANK', 'StandTexture': 'BP1210LEVERSTONE',
             'StandPin': [sw // 2, 4], 'KnockSignal': 'volanta.lever', 'Scale': 1, 'Intent': 'Trough'}]


def solar():
    """The solar (Fabio, 2026-12-02, from the ideas: "the crowd as a soft wall: go up through a tenement courtyard's stairs and along the
    rooftops, under the washing lines, then drop down past the crush"): seen open from the street, up its ladders past the washing to the roof, along
    the roofs over the crowd, down the workers' ladder into the side street. The crowd past it does not let him by on the street."""
    lw, lh = kit.size('BP1215SOLARLADDER')
    ladder1, ladder2 = SOLAR_X + 230, SOLAR_X + ways.SOLAR_W - 90
    #--- A hair behind the houses either side, so their fronts cover its ends.
    out = [standing('the solar court', SOLAR_X - 70, 'BP1212SOLARCOURT', depth=HOUSE_DEPTH - 0.0002)]
    for k, y in enumerate((COURT_GALLERY - 12, COURT_GALLERY - 12 + lh - 14)):
        if y < G:
            out.append(kit.still(f'solar ladder up {k}', ladder1, y, 'BP1215SOLARLADDER', Passable=True))
    out.append(kit.climb('solar ladder up', ladder1 + 6, COURT_GALLERY - 30, G, lw - 12, CLEAR))
    out.append(kit.still('solar gallery', SOLAR_GATE - 10, COURT_GALLERY - 54, 'BP1214SOLARGALLERY', Passable=True))
    out.append(kit.still('solar gallery floor', SOLAR_GATE - 10, COURT_GALLERY, CLEAR, Box=[0, 0, SOLAR_TO - SOLAR_GATE, 12], OneWay=True))
    out.append(kit.still('solar ladder roof', ladder2, ROOFS - 12, 'BP1215SOLARLADDER', Passable=True))
    out.append(kit.climb('solar ladder roof', ladder2 + 6, ROOFS - 40, COURT_GALLERY + 4, lw - 12, CLEAR))
    out += [kit.still('solar washing sheets', SOLAR_GATE + 20, COURT_GALLERY + 30, 'BP1217WASHING', Depth=0.998, Passable=True, Sway=2.0, SwayPivot=[150, 0]),
            kit.still('solar washing shirts', SOLAR_GATE - 30, ROOFS + 70, 'BP1218WASHINGB', Depth=0.998, Passable=True, Sway=2.5, SwayPivot=[150, 0]),
            kit.still('solar roof', SOLAR_X, ROOFS - 30, 'BP1216SOLARROOF', Passable=True)]
    #--- The roofs: the solar's and its neighbours', level, to the side street's gap east of the crowd.
    gap = next(x for x, tex, _ in PLACES if tex is None and x > JAM[0])
    out.append(kit.still('the roofs', SOLAR_X + 120, ROOFS, CLEAR, Box=[0, 0, gap + 10 - SOLAR_X - 120, 20], OneWay=True))
    #--- The workers' ladder against the last house down into the side street.
    for k in range(3):
        y = ROOFS - 20 + k * (lh - 14)
        if y < G:
            out.append(kit.still(f'roof ladder down {k}', gap - 46, y, 'BP1215SOLARLADDER', Passable=True))
    out.append(kit.climb('roof ladder down', gap - 40, ROOFS - 40, G, lw - 12, CLEAR))
    #--- The crowd too thick to pass, a wall of backs.
    out.append(kit.still('the o reilly crush', JAM[0], G - 720, 'BP1240JAMCLEAR'))
    return out, gap


def bookshop():
    """The bookshop under the portales: up its ladder to the top of the tall case, the page lying there (Fabio, 2026-12-02: "Go for it")."""
    sw, sh = kit.size('BP1219BOOKSHOP')
    lw, lh = kit.size('BP1215SOLARLADDER')
    y0 = G + 10 - sh
    case_top = y0 + sh - ways.CASE_TOP - 10
    return [kit.still('the bookshop', SHOP_X, y0, 'BP1219BOOKSHOP', Passable=True),
            kit.still('the book case top', SHOP_X + 20, case_top, CLEAR, Box=[0, 0, 220, 12], OneWay=True),
            kit.still('book ladder low', SHOP_X + 236, G - lh + 8, 'BP1215SOLARLADDER', Passable=True),
            kit.still('book ladder high', SHOP_X + 236, case_top - 20, 'BP1215SOLARLADDER', Passable=True),
            kit.climb('book ladder', SHOP_X + 242, case_top - 40, G, lw - 12, CLEAR),
            kit.pickup('the letter page', SHOP_X + 90, case_top - 56, 'PR091PAGE', Page='campamento')]


def hoist():
    """The banner (Fabio, 2026-12-02, from the ideas: "workers hoisting a banner ... on ropes and a counterweight; helping them opens the
    way"): banner and basket on one rope over the gallows' sheave, as heavy as each other, so each holds where it is left. A crate pushed
    under the basket is the step up; his weight on the basket takes it down and the banner up over the way."""
    bw, bh = kit.size('BP1205BANNERFRAME')
    kw, kh = kit.size('BP1206BASKET')
    gw, gh = kit.size('BP1207GALLOWS')
    cw, ch = kit.size('BP1942CRATEMARKET')
    basket_bottom = G - BASKET_DROP - 10
    return [standing('the gallows', SHEAVE[0] - 20, 'BP1207GALLOWS', depth=0.999, back=4, flip=True),
            {'kind': 'pulley', 'Id': 'the banner', 'Position': [BANNER_X, G - bh], 'Ropes': 'the basket', 'Wheel': list(SHEAVE), 'Rise': BASKET_DROP, 'Drop': 0,
             'Speed': 110, 'Deadband': 0.1, 'Ballast': 0.5, 'TextureName': 'BP1205BANNERFRAME', 'Scale': 1, 'Intent': 'Pulley'},
            {'kind': 'pulley', 'Id': 'the basket', 'Position': [BASKET_X, basket_bottom - kh], 'Wheel': list(SHEAVE), 'Rise': 0, 'Drop': BASKET_DROP,
             'Ballast': 0.5, 'TextureName': 'BP1206BASKET', 'Scale': 1, 'Intent': 'Pulley'},
            kit.crate('the market crate', CRATE_X, G - ch, 'BP1942CRATEMARKET', Needed=True)]


def tram():
    """The horse tram on the Prado: it waits at its stop, the crowd packed past it; the moment he jumps onto its rear platform the cochero
    starts the horse (Fabio, 2026-12-02: "no lever"), it goes east once to the end of its run, and the crowd parts for it. He rides on or
    jumps off. The platform is a clear moving ledge on the deck the tram's body draws; its body, its horse and its people are the Street's."""
    def mover(id_, dx, y, tex, **kw):
        return dict({'kind': 'moving', 'Id': id_, 'Position': [TRAM_STOP + dx, y], 'Speed': [TRAM_SPEED, 0], 'DisplacementTo': [TRAM_END + dx, y],
                     'ActiveForMotion': False, 'StartsOn': 'tram.go', 'Once': True, 'TextureName': tex, 'Scale': 1, 'Intent': 'Moving'}, **kw)
    roof_y = TRAM_FLOOR - kit.size('BP1243TRAMWALLCLEAR')[1]
    #--- The deck and the roof, one-way ledges that go together; nothing else of the car is solid, so he walks past it to the crowd and finds
    #--- he cannot pass before he thinks of the tram (Fabio, 2026-12-04: the car stopped him short and the crowd was never felt).
    return [mover('the tram platform', 0, TRAM_FLOOR, 'BP1241TRAMSTEPCLEAR', OneWay=True, BoardedSignal='tram.boarded'),
            mover('the tram roof', round((ways.TRAM_ROOF[0] - ways.TRAM_STEP[0]) * TRAM_K), roof_y, 'BP1242TRAMROOFCLEAR', OneWay=True, BoardedSignal='tram.boarded'),
            {'kind': 'door', 'Id': 'the prado crush', 'Position': [PRADO_JAM[0], G - 720], 'TextureName': 'BP1240JAMCLEAR', 'Scale': 1, 'Intent': 'Door',
             'OpensOn': 'prado.parts', 'StartsOpenIf': 'prado.parts', 'Seconds': 0.3}]


def petals():
    """Petals thrown from the balconies as he passes, over O'Reilly, the Prado and the palace's square (from the ideas)."""
    def fall(id_, x0, x1, rate):
        return dict(kit.leaves(id_, x0, x1, G - 520, G - 4, rate), Textures=['BP1220PETALRED', 'BP1221PETALWHITE', 'BP1222PETALPINK'])
    return [fall("o reilly petals", 2500, 4100, 0.7), fall('prado petals', 11700, 15000, 1.4), fall('square petals', 15000, DOOR - 30, 3.0)]


#--- How Havana greeted him (Fabio, 2026-12-04, from the accounts he brought: bands, his hand shaken at every stop, flowers, declamations,
#--- the mayor and the council travelling with him, mambises in his escort; CHAPTERS_PLAN.md) ---------------------------------------------
#--- His escort rides behind him into the Cerro, the flag with them; the mayor and the council wait where he gets down.
ESCORT = [(-700, 70, 0, 'BP1078MAMBI', 170, None), (-860, 112, 2, 'BP1079MAMBIB', 250, 'flag'), (-1020, 36, 3, 'BP1157MAMBIC', 330, None),
          (-1180, 130, 1, 'BP1078MAMBI', 410, None)]
COUNCIL = (DISMOUNT + 20, JAM[0] - 90)
#--- A row of hands held out along the near kerb of O'Reilly.
HANDS = range(2660, 2980, 54)
#--- The balconies of O'Reilly's two-storey houses: their slab's world y (havana.casa: the upper storey's balcony 284 under a parapeted
#--- house's top), and the depth their people are sorted at (just in front of the house).
BALCONY_BACK = FAR - 6
BALCONY_FLOOR = G - FAR - 256
TWO_STOREYS = ('BP1102CASA', 'BP1105CASAD', 'BP1103CASAB', 'BP1106CASAE')
#--- The flowers he may keep: thrown from the green house's long balcony to land on his line.
CATCH_HOUSE, CATCH_BAY = 2, 1
#--- The band in the cathedral's square; the young man reciting on the Prado.
BAND = [(10020, 182, 'BP1252BAND', greet.CORNET), (10078, 170, 'BP1253BANDB', greet.BOMBARDINO), (10136, 186, 'BP1252BAND', greet.DRUM),
        (10194, 176, 'BP1253BANDB', greet.GUIRO)]
RECITER = 12000


def catch_x():
    x, tex, flip = PLACES[CATCH_HOUSE]
    return bay_center(x, CATCH_BAY) + 70


def balconies():
    """The women on O'Reilly's balconies, flowers in their hands for him; one throws hers to land where he can take them."""
    women = ['BP1086LADY', 'BP1089GIRL', 'BP1091MULATA', 'BP1087MADRAS']
    out, n = [], 0
    for i, (x, tex, flip) in enumerate(PLACES):
        if tex not in TWO_STOREYS or x > JAM[0]:
            continue
        bays = (len(PLACES) and (kit.size(tex)[0] - 2 * art.SIDE) // art.BAY)
        for b in range(bays):
            if (i + b) % 2 == 1 and not (i == CATCH_HOUSE and b == CATCH_BAY):
                continue
            p = dict(Rig=women[n % len(women)], X=bay_center(x, b), Back=BALCONY_BACK, Stays=True, FlipX=True, Throws=greet.BOUQUET)
            if i == CATCH_HOUSE and b == CATCH_BAY:
                p.update(ThrowsAt=catch_x(), Signal='flowers.thrown')
            out.append(p)
            n += 1
    return street("o reilly balconies", PAVED, JAM[0], 0, [], out, flags=0.0, wardrobe=WARDROBE, Floor=BALCONY_FLOOR + BALCONY_BACK,
                  bands=dict(Pavement=[BALCONY_BACK - 4, BALCONY_BACK + 4], Road=[BALCONY_BACK - 4, BALCONY_BACK + 4], Near=[BALCONY_BACK - 4, BALCONY_BACK + 4]))


def greetings():
    """What stands for the greetings: the reciter's chair, the flowers to keep where they land, the square after the 1899 photograph."""
    out = [standing('the reciter chair', RECITER - greet.CHAIR_SIZE[0] // 2, greet.CHAIR, depth=0.9962, back=150, sink=2),
           kit.pickup('the thrown flowers', catch_x() - 16, G - 22, greet.BOUQUET, Scale=0.5, Item='flowers', HiddenUntil='flowers.thrown')]
    return out + square_after_photo()


def square_after_photo():
    """The palace square as the photograph of his entrance shows it: royal palms and a garden fenced in iron before the palace, the white
    statue among them, the clock and bell over the palace's middle; the palace's other balconies full (palace_balconies())."""
    w, _ = kit.size(end_art.PALACE)
    tw, th = greet.TURRET_SIZE
    #--- The turret's foot behind the parapet, its clock over the cornice line, a hair behind the front.
    out = [kit.still('the palace turret', PALACE_X + w // 2 - tw // 2, palace_top() + end_art.ROOF + 70 - th, greet.TURRET, Depth=HOUSE_DEPTH - 0.0005, Passable=True,
                     Outside=PALACE_DOOR.id)]
    gw, gh = greet.GARDEN_SIZE
    out.append(standing('the square garden', PALACE_X + 60, greet.GARDEN, depth=0.9968, back=118, sink=2, scale=0.6, Outside=PALACE_DOOR.id))
    out.append(standing('the square statue', PALACE_X + 170, greet.STATUE, depth=0.9966, back=128, sink=2, scale=1.0, Outside=PALACE_DOOR.id))
    for k, (x, tex, flip) in enumerate(((PALACE_X + 40, 'Palm05', False), (PALACE_X + 520, 'Palm02', True))):
        out.append(standing(f'square palm {k}', x, tex, depth=0.9964, back=112, sink=10, flip=flip, Outside=PALACE_DOOR.id))
    #--- The rails of the palace's other balconies, cut from its picture, drawn over the people on them.
    for name, (b0, b1) in greet.RAILS.items():
        x0 = PALACE_X + art.SIDE + b0 * art.BAY
        out.append(kit.still(name, x0, palace_top() + greet.RAIL_TOP, name, FrontTexture=name, Passable=True, Outside=PALACE_DOOR.id))
    return out


def palace_balconies():
    """The palace's other balconies full, as in the photograph: two or three at each rail, hailing him again when he comes out."""
    floor = palace_top() + end_art.FLOOR
    rnd = np.random.default_rng(15999)
    people = []
    for b in (0, 1, 2, 6, 7, 8):
        cx = bay_center(PALACE_X, b)
        for dx in (-24, 6, 30)[:2 + b % 2]:
            people.append(dict(Rig=str(rnd.choice(PALACE_WARDROBE)), X=cx + dx, Back=BALCONY_BACK, Stays=True, FlipX=bool(cx > DOOR)))
    return street('the palace balconies', PALACE_X, PALACE_X + kit.size(end_art.PALACE)[0], 0, [], people, flags=0.1, holds=PORTRAITS, wardrobe=PALACE_WARDROBE,
                  Floor=floor + BALCONY_BACK, bands=dict(Pavement=[BALCONY_BACK - 4, BALCONY_BACK + 4], Road=[BALCONY_BACK - 4, BALCONY_BACK + 4],
                                                         Near=[BALCONY_BACK - 4, BALCONY_BACK + 4]), WakesOn='havana.balcony', Outside=PALACE_DOOR.id)


#--- The people -------------------------------------------------------------------------------------------------------------------------

def street(id_, x0, x1, count, vehicles, people=(), flags=0.03, holds=HOLDS, wardrobe=WARDROBE, bands=BANDS, **kw):
    return kit.creature(id_, 'Street', x0, G, 'BP1076LINENTORSO', Scale=0.5, MinX=x0, MaxX=x1, Count=count, Wardrobe=wardrobe, Holds=holds,
                        **bands, Vehicles=list(vehicles), People=list(people), Flags=flags, **kw)


def car(kind, x, back, way=1, horse=0, parked=False, **kw):
    return dict(Kind=kind, Horse=HORSES[horse % 4], X=x, Back=back, Way=way, **({'Parked': True} if parked else {}), **kw)


VOLANTA, COCHE, CARRETA = 'BP1096VOLANTA', 'BP1097COCHE', 'BP1098CARRETA'


def packed(x0, x1, n, seed, **kw):
    """A crowd packed across the street, waiting for the procession, every band full."""
    rnd = np.random.default_rng(seed)
    return [dict(X=round(float(x0 + (x1 - x0) * (k + rnd.uniform(0.1, 0.9)) / n)), Back=round(float(rnd.choice([-46, -30, 0, 12, 60, 96, 130, 170, 196]) + rnd.uniform(-6, 6))),
                 Stays=True, FlipX=bool(rnd.random() < 0.3), **({'Holds': 'flag'} if rnd.random() < 0.25 else {}), **kw) for k in range(n)]


def crowds(gap):
    """The streets, each a crowd that knows the others in it: thinner in the Cerro, thickest at the palace."""
    escort = [car(greet.RIDER, x, back, 1, horse, Rig=rig, Escorts=gap, **({'Holds': h} if h else {})) for x, back, horse, rig, gap, h in ESCORT]
    cerro = street('the cerro road', -400, 2800, 22, [car(VOLANTA, 600, 96, 1, 2), car(CARRETA, 1900, 70, -1, 1)] + escort,
                   [dict(X=1000, Back=180, Stays=True), dict(X=1060, Back=176, Stays=True)])
    council = street('the council', COUNCIL[0], COUNCIL[1], 0, [],
                     [dict(Rig='BP1250MAYOR', X=DISMOUNT + 180, Back=40, Stays=True, FlipX=True, Escorts=120),
                      dict(Rig='BP1251COUNCIL', X=DISMOUNT + 240, Back=96, Stays=True, FlipX=True, Escorts=190),
                      dict(Rig='BP1077FROCK', X=DISMOUNT + 300, Back=22, Stays=True, FlipX=True, Escorts=260)],
                     flags=0.0, wardrobe=['BP1250MAYOR', 'BP1251COUNCIL', 'BP1077FROCK'])
    #--- He rides in by the Calzada (Fabio, 2026-12-02, from the ideas: "Gómez on horseback for the Cerro stretch"), to get down where the
    #--- paving and the crowd begin; his horse stands there after (Mount.cs, Horseback.cs).
    horse = kit.creature('the cerro horse', 'Mount', -400, G, HORSES[1] + 'BODY', Mount=HORSES[1], Rider=RIDER, MountTo=DISMOUNT)
    town = street('the town streets', 2200, 6100, 42,
                  [car(COCHE, 2600, 110, -1, 0), car(VOLANTA, STUCK, 4, 1, 2, StuckUntil='volanta.free'), car(CARRETA, 3600, 66, 1, 3), car(VOLANTA, 4600, 104, -1, 2),
                   car(COCHE, 5600, 70, 1, 1)],
                  [dict(Rig='BP1084BREAD', X=3150, Back=-34, Stays=True, Calls=True)] + packed(JAM[0] + 20, gap - 20, 26, 5000)
                  + [dict(X=x, Back=-36 + (k % 2) * 10, Stays=True, Offers=True, FlipX=True) for k, x in enumerate(HANDS)],
                  flags=0.05)
    portales = street('the portales', 5900, 8900, 34,
                      [car(CARRETA, 7200, 108, -1, 0), car(CARRETA, 6500, 120, 1, 1, parked=True), car(VOLANTA, 8000, 72, 1, 3)],
                      [dict(Rig='BP1088VENDOR', X=6400, Back=170, Stays=True, Calls=True), dict(Rig='BP1088VENDOR', X=7400, Back=166, Stays=True, Calls=True, FlipX=True)],
                      flags=0.06)
    plaza = street('the cathedral square', 8700, 11500, 34,
                   [car(COCHE, 9300, 118, 1, 0, parked=True), car(COCHE, 9700, 122, -1, 2, parked=True), car(VOLANTA, 10500, 112, 1, 3, parked=True),
                    car(COCHE, 10000, 62, 1, 1)],
                   [dict(X=9900, Back=-40), dict(X=10200, Back=190, Stays=True), dict(X=BANNER_X + 340, Back=20, Stays=True, FlipX=True),
                    dict(X=BASKET_X - 60, Back=60, Stays=True)]
                   + [dict(Rig=rig, X=x, Back=back, Stays=True, FlipX=True, Plays=what) for x, back, rig, what in BAND])
    tram_car = car(ways.TRAM, TRAM_STOP + TRAM_OFFSET, 0, 1, 3, Follows='the tram platform', Offset=TRAM_OFFSET, Packed=True)
    prado = street('the prado', 11300, PRADO_END, 70,
                   [car(COCHE, 12000, 120, -1, 2), car(VOLANTA, 12900, 104, 1, 0), car(COCHE, 13800, 120, 1, 3), car(COCHE, 14600, 120, -1, 1, parked=True), tram_car],
                   [dict(Rig=VETERAN, X=11760, Back=-36, Stays=True, Salutes=True), dict(X=13800, Back=190, Holds='flag', Stays=True),
                    dict(Rig='BP1254POET', X=RECITER, Back=150, Stays=True, Declaims=greet.CHAIR_SEAT)]
                   + [dict(X=RECITER + dx, Back=back, Stays=True, FlipX=dx > 0) for dx, back in ((-80, 172), (-58, 128), (64, 166), (92, 118), (-120, 140))]
                   + packed(PRADO_JAM[0] + 40, PRADO_JAM[1], 24, 13700), flags=0.08)
    #--- Before the palace the crowd is thickest; the patriotic clubs carry Martí's portraits in it. Gone from inside the palace.
    square = street("the palace's square", PRADO_END - 200, PATIO[0] + 700, 90, [car(COCHE, 16900, 120, -1, 2, parked=True)],
                    [dict(X=15500, Back=96, Holds='flag'), dict(X=15900, Back=60, Holds='flag'), dict(X=16300, Back=110, Holds='flag'),
                     dict(X=16000, Back=184, Stays=True), dict(X=15700, Back=-40, Stays=True), dict(Rig=VETERAN, X=15560, Back=30, Stays=True, Salutes=True)],
                    flags=0.16, holds=PORTRAITS, WakesOn='havana.balcony', Outside=PALACE_DOOR.id)
    return [cerro, horse, council, town, balconies(), portales, plaza, prado, square, palace_balconies()] + palace_people()


#--- Who is in the palace: the American governor's officers and clerks, the Liberation Army's officers come with him, the city's notables and
#--- their wives; a sentry in the zaguán.
PALACE_WARDROBE = ['BP1082YANKEE', 'BP1080CLERK', 'BP1078MAMBI', 'BP1157MAMBIC', 'BP1083DANDY', 'BP1085MERCHANT', 'BP1077FROCK', 'BP1086LADY', 'BP1090WIDOW',
                   'BP1091MULATA']
#--- Inside, every band behind his line: the arcade on his line is the patio's near side, no one stands in front of it.
PATIO_BANDS = dict(Pavement=[150, 196], Road=[44, 128], Near=[20, 36])


def palace_people():
    """The palace not empty (Fabio, 2026-12-02: "Add a few people to inside the final building with the stairs"): people about the patio,
    groups talking by Columbus and at the stair's foot, a sentry in the zaguán; up on the gallery a few at the rail looking down, standing
    where he passes on his way to the balcony."""
    ins = dict(Inside=PALACE_DOOR.id)
    patio = street('the palace patio', PATIO[0] + 40, STAIR[0] - 60, 12, [],
                   [dict(Rig='BP1082YANKEE', X=ZAGUAN + 120, Back=150, Stays=True), dict(Rig='BP1082YANKEE', X=STAIR[0] - 120, Back=60, Stays=True, FlipX=True),
                    dict(Rig='BP1080CLERK', X=STAIR[0] - 170, Back=74, Stays=True), dict(Rig='BP1078MAMBI', X=(PATIO[0] + PATIO[1]) // 2 + 120, Back=96, Stays=True, FlipX=True),
                    dict(Rig='BP1157MAMBIC', X=(PATIO[0] + PATIO[1]) // 2 + 170, Back=104, Stays=True), dict(Rig='BP1086LADY', X=PATIO[0] + 300, Back=170, Stays=True),
                    dict(Rig='BP1083DANDY', X=PATIO[0] + 350, Back=166, Stays=True, FlipX=True)],
                   flags=0.04, holds=[folk.FLAG, folk.PARASOL, end_art.PORTRAIT], wardrobe=PALACE_WARDROBE, bands=PATIO_BANDS, **ins)
    gallery = street('the palace gallery', DOOR + 80, STAIR[0] - 120, 0, [],
                     #--- Over the patio, not the zaguán: there nothing is drawn behind the rail and they hung in the dark (Fabio, 2026-12-03).
                     [dict(Rig='BP1085MERCHANT', X=PATIO[0] + 220, Back=10, Stays=True), dict(Rig='BP1090WIDOW', X=PATIO[0] + 262, Back=12, Stays=True, FlipX=True),
                      dict(Rig='BP1157MAMBIC', X=DOOR + 700, Back=8, Stays=True, FlipX=True), dict(Rig='BP1077FROCK', X=STAIR[0] - 420, Back=10, Stays=True),
                      dict(Rig='BP1091MULATA', X=STAIR[0] - 380, Back=12, Stays=True, FlipX=True)],
                     flags=0.0, holds=[folk.FLAG, folk.PARASOL], wardrobe=PALACE_WARDROBE, bands=dict(Pavement=[8, 14], Road=[8, 14], Near=[8, 14]),
                     Floor=UPPER, **ins)
    return [patio, gallery]


#--- The chapter's last words: Martí's, of the Cuba he meant (Tampa, 26 November 1891).
ENDING = 'Con todos, y para el bien de todos.'


def signals():
    """The ways' signals and hints; out on the balcony he raises his arms to the square, the crowd hails him, Martí's words, the end."""
    floor = palace_top() + end_art.FLOOR
    triggers = [dict(Position=[STUCK - 180, G - 200], Size=[150, 200], OnEnter='volanta.seen', Once=True, Until='volanta.free'),
                dict(Position=[JAM[0] - 180, G - 200], Size=[160, 200], OnEnter='crush.seen', Once=True),
                dict(Position=[TRAM_STOP - 300, G - 200], Size=[160, 200], OnEnter='tram.seen', Once=True, Until='tram.boarded'),
                dict(Position=[BASKET_X - 360, G - 200], Size=[160, 200], OnEnter='banner.seen', Once=True),
                dict(Position=[PALACE_X + end_art.BALCONY[0], floor - 200], Size=[DOOR - 70 - PALACE_X - end_art.BALCONY[0], 200], OnUse='havana.balcony', Verb='salute',
                     Once=True)]
    reactions = [dict(On='volanta.lever', Publish='volanta.free', Once=True),
                 dict(On='volanta.free', Cue='smw_thud', Shake=1.0, Once=True),
                 dict(On='volanta.seen', Text='Una volanta con la rueda metida en la cloaca.', TextSeconds=3.5),
                 dict(On='crush.seen', Text='Tanta gente que no se pasa.', TextSeconds=3.0),
                 dict(On='tram.seen', Text='El cochero del tranvía espera pasaje.', TextSeconds=3.5),
                 dict(On='tram.boarded', Delay=0.6, Publish='tram.go'),
                 dict(On='tram.go', Delay=3.2, Publish='prado.parts'),
                 dict(On='banner.seen', Text='Les falta peso para izar la bandera.', TextSeconds=3.5),
                 #--- At the rail he raises his arms to the square (2026-12-14: a press, not walking out), and the crowd hails him.
                 dict(On='havana.balcony', Hails=True),
                 dict(On='havana.balcony', Delay=7.0, Text=ENDING, TextSeconds=6.0, Voice='Diary'),
                 dict(On='havana.balcony', Delay=14.0, Fade=3.0, FadeHold=3.0), dict(On='havana.balcony', Delay=17.5, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    def layer(rate, name, fade, n=4, **kw):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **kw)
    return plane.lifted([layer(0.12, 'Layer0', 0.2), layer(0.38, 'Layer1', 0.1), layer(0.6, 'Layer2', 0.04)], lift=FAR - plane.STRIP[0])


def main():
    write_plan(PLAN, 0, PIECES, N)
    write_plan(MORE_PLAN, PIECES, MORE, MORE_N)
    triggers, reactions = signals()
    balcony_x = PALACE_X + (end_art.BALCONY[0] + end_art.BALCONY[1]) // 2
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='La Habana',
        Chapter=dict(Place='La Habana', Date='24 de febrero de 1899', SignatureInk='rojo', Carries=['revolver'], CardSeconds=4.4, CombatEnabled=False,
                     Player=GOMEZ),
        PlayerStart=[300, G - 168],
        Checkpoints=[[x, G - 175] for x in (2400, 4000, 6000, 7200, 9600, 12000, 14000)],
        TopY=-1400, Framing=640, Haze='#EFE7D6', DeathY=1470, CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Reveals=[dict(From=200, To=SOLAR_GATE - 100, Zoom=0.7, Above=820),
                 dict(From=SOLAR_GATE - 90, To=JAM[1] + 400, Zoom=0.62, Above=1300),
                 dict(From=JAM[1] + 410, To=PLAZA[0] - 200, Zoom=0.7, Above=820),
                 dict(From=PLAZA[0] + 100, To=PLAZA[1] - 100, Zoom=0.55, Above=1240),
                 dict(From=PLAZA[1] + 200, To=balcony_x - 260, Zoom=0.7, Above=820),
                 dict(From=balcony_x - 250, To=DOOR - 8, Zoom=0.55, Reach=700),
                 dict(From=DOOR - 6, To=END, Zoom=0.62, Above=1000)],
        Thresholds=[PALACE_DOOR.entry],
    )
    treads = kit.ground(level, [PLAN, MORE_PLAN], 790)
    ways_, gap = solar()
    level['WorldObjects'] += houses() + street_things() + greetings() + crowds(gap) + balcony() + inside() + volanta() + ways_ + bookshop() + hoist() + tram() + petals()
    level['WorldObjects'] += front_things()
    level['WorldObjects'] += treads
    kit.write(level, 'L13')


main()
