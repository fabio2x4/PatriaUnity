"""The old church across the square at the end of Cabo Haitiano's second street (CHURCH_PLAN.md), laid by l2.py: the square 7200-9475
(its ground here, its life in l2_square.py), the church 8800-20000. Everything east of it was moved 8000 east for it (2026-11-14), and
everything from the front on 1600 more for the square (2026-11-20). Fabio's ask: a building he goes into the way he went into L5's ingenio, where everything
changes, backgrounds and foregrounds; a closed-down colonial church he opens by prying the planks off its door with strain; big webs
and an abandoned church's things inside, no crosses and nothing of the rite; a big spider puzzle on the way out after Trine 2's
(game refs/trine 2); out into the town again as smoothly as out of the ingenio; and not short inside.

West to east:
- The square at the end of the second street: the church's west front stands across it, its portal planked over (kind "boards", four
  planks, each pulled off with strain). Through the portal the view goes in with him: the front east of the wall fades, the frame is
  cut at the wall as Inside's halls are, the street west of it, the wall's thickness, the dark nave east of it (2026-11-18).
- Under the choir loft, benches piled, bats leaving.
- The nave under webs: columns passing close in front, torn webs hanging, the bell fallen from the espadaña; the ceiling has come down
  across it, its coffers a sheer face out of reach: the iron-bound chest pushed to it is the step up; down the rubble on its east side.
- The crossing: the tribune on the west pier, the board on the chandelier's chain beside it; the great web in the east arch, the spider
  at its hub, the tower door high in the east wall behind the web's edge. Whatever touches the web, the spider runs at and bites off
  it. Whatever moves the chandelier hung in the web's west edge draws it there: on the board his weight takes the board down and the
  chandelier up; off it, the chandelier sinks back; the spider goes to it and wraps it, and while it does he climbs the web's anchor
  lines to the door. A stone thrown into the web draws it too, for less.
- Out through the tower door onto the sacristy's flat roof, no door leaf and no edge: the nave's layers kept west of the east wall
  and the town's east of it, the tower and the apse behind him, the dark thinning out over the roof; down the lean-to to the street.
Every number comes from tools/ballpen/church.py.
"""
import json
import os
import sys

import numpy as np

import kit
from kit import still, size
import seam

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import church as art
import town as art_town
import oblique
import plane
from l2_town import PLANE, COURT

IN, OUT = 'church.in', 'church.out'
OPEN = 'church.open'
G = art.GROUND
PLAN = kit.plan('L2_church')
STREET_PLAN = kit.plan('L2_street')
#--- The nave's second length, 11400-14600 (Fabio, 2026-11-18: the inside longer), moved the crossing and everything east 3200 east; the
#--- floor's two last pieces are their own plan, the numbers past the first's taken.
PLAN2 = kit.plan('L2_church2')
PIECES = 7
#--- The square before the church (Fabio, 2026-11-20: most churches stand on a large square, ours widened and the church came at once):
#--- 1600 more ground between the street and the front, everything from the front on moved 1600 east. Its ground is its own plan.
SQUARE_PLAN = kit.plan('L2_square')
SQUARE_X = 7200
#--- The plane he walks (plane.py, l2_town.PLANE); deeper before the church (COURT) so the front's far corner stands on it, its near one
#--- under the frame; the same depth in the street, under the choir and down the nave.
PLANE_FAR, PLANE_NEAR = plane.FAR, plane.NEAR
#--- The square: kerb stones into the depth at its west edge where the street opens into it, flags from there to the front's foot (his
#--- line meets it at FOOT_X); a drain across the street before it.
FOOT_X = art.DOOR_X
COURT_X, DRAIN_X = 7350, 7040
RUTS = [0.3, 0.66]
#--- Where the camera draws back to look up at the front.
LOOK = (8300, 9240)
WALL_CUT = art.SECTION_X
#--- The way in, as Inside's (Fabio, 2026-11-18, game refs/bugs 1-5; kit.Threshold): only once the planks are off, and by his middle
#--- (the view leads him: by the view's middle it went black while he was still prying, 'bug before entering.jpg'). As he steps into
#--- the portal the nave sweeps in from the right behind the wall's thickness, as if the view went through the front (2026-11-20: no
#--- black over either side, his 'half screen black').
#--- The wall's thickness as the band shows it: BAND_W at NEAR.
DOOR = kit.Threshold('the church west door', WALL_CUT, round(art.BAND_W / art.NEAR, 2), after=OPEN, seconds=1.4, band='BP856CHURCHWALLCUT', band_top=art.SECTION_TOP,
                      face='BP857CHURCHWALLFACE', near=art.NEAR, anchor=art.BAND_REST)
#--- The bust in the wall's shade inside, darker than the stone lit in the street.
BUST_SHADE = '#8A827C'
#--- No near grass before the church (Fabio, 2026-11-18): the town's clutter close in front instead, out of the bottom of the view, over
#--- STREET_FRONT; the grass fades out from BARE_X (Level.BareFall before it) to the nave's own bare span.
STREET_FRONT = (6420, 9240)
BARE_X = 6600
#--- The clutter in front: drawing, how much of it shows over the frame's foot, scale, glow at (picture pixels).
CLUTTER = [('BP852CANNONBOLLARD', 190, 1, None), ('BP854CRATES', 220, 1, None), ('BP853HITCHINGPOST', 200, 1, None),
           ('BP855RAILING', 190, 1, None), ('BP174LAMP', 400, 1.4, art_town.LAMP_LIGHT)]
#--- Where no clutter stands: in front of the gargoyle.
CLEAR = (art.GARGOYLE_X - 60, art.GARGOYLE_X + round(art.GARGOYLE[0] * art.GARGOYLE_SCALE) + 60)
#--- Where a front's foot is hidden: under the frame's foot at ground G in every view of the street.
FRAME_FOOT = 800
#--- A column close in front stands from under the frame (laid in the old framing, his feet mid-screen: the frame's foot is G + 384).
COLUMN_FOOT = G + 300


def write_street():
    """The second watcher's street, 5600-7200, in pen where its stand-in was (the same walk line), on the plane: cart ruts along it, a
    drain across it."""
    x0 = 5600
    line = PLANE.walk_line(x0, [[0, 660], [800, 664], [1600, 660]])
    rnd = np.random.default_rng(5600)
    p = dict(Stem='CC', Word='EARTH', Id='the second street ground', Line=line, Paper='ocre', Tread={'Paper': 'ocre'}, TreadDepth=PLANE.depth_in(x0, 1600, line),
             TreadOp={'Ruts': RUTS, 'Clods': 6}, TreadExtra=oblique.drain(DRAIN_X, G - PLANE_FAR, G + PLANE_NEAR, G, rnd),
             Note="L2, Cabo Haitiano: the second watcher's street, opening out before the old church.")
    plan = dict(X=x0, N=825, Width=1600, Pieces=[p])
    with open(STREET_PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    return STREET_PLAN


def on_face(o):
    """True if every point of an op lies on the plane's top face, behind its far edge nowhere."""
    pts = list(o.get('Points', [])) + list(o.get('Line', [])) + ([o['At']] if 'At' in o else [])
    return all(y >= G - PLANE.far(x) + 1 for x, y in pts)


def forecourt():
    """The square on the plane: the kerb at its west edge, the flags to the church front's foot, and further flags back where the plane
    deepens, the whole square across."""
    rnd = np.random.default_rng(7350)
    far, near = G - PLANE_FAR, G + PLANE_NEAR
    deep = [o for o in oblique.flags(COURT_X + 16, FOOT_X + 12, G - COURT[4], far, G, rnd, rows=3) if on_face(o)]
    return oblique.border(COURT_X, far, near, G, rnd) + oblique.flags(COURT_X + 16, FOOT_X + 12, far, near, G, rnd) + deep
#--- Where the nave's layers end and the town's begin once he is in: the middle of the east wall.
CUT_X = art.WALL_E + art.WALL_T // 2
#--- The chapter's far end, for the spans that run on to it at every height.
FAR = 40000
#--- The nave's dark is in its backdrop only (Fabio, 2026-11-17: no filter over the scene, it reads as fog): each inside layer is drawn
#--- multiplied by its tint, the far dark deepest; he, the floor and everything in the world keep their own colours.
TINTS = {'LayerIn0': '#26252C', 'LayerIn1': '#47454F', 'LayerIn2': '#38363F'}


def write_square():
    """The square before the church, 7200-8800 (L2_square, BP837-BP839): the street's ruts and grass run on to its kerb, its flags from
    there on into the church's first piece."""
    x0 = SQUARE_X
    line = [[x, G] for x in range(0, 1601, 100)]
    ruts_to = [round(oblique.at(COURT_X, G - PLANE_FAR + (PLANE_FAR + PLANE_NEAR) * r, G)[0] - x0) for r in RUTS]
    p = dict(Stem='SQ', Word='EARTH', Id='the square ground', Line=PLANE.walk_line(x0, line), Paper='ocre', Tread={'Paper': 'ocre'}, Grass=True,
             GrassRuns=[[0, COURT_X - x0]], TreadOp={'Ruts': RUTS, 'RutsTo': ruts_to, 'Clods': 6}, TreadExtra=forecourt(),
             Note="L2, Cabo Haitiano: the square before the old church, where the second street opens out.")
    p['TreadDepth'] = PLANE.depth_in(x0, 1600, p['Line'])
    with open(SQUARE_PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(X=x0, N=837, Width=1600, Pieces=[p]), f, ensure_ascii=False, indent=2)
        f.write('\n')
    return SQUARE_PLAN


def write_plan():
    """The square's end and the church's floor, one piece every 1600 from 8800: the square's flags to the front, stone flags inside,
    earth again past the lean-to. The first five in L2_church (BP810-BP824), the two past them in L2_church2 (BP840-BP845)."""
    pieces = []
    for k in range(PIECES):
        x0 = art.C0 + k * 1600
        #--- Level all along, as the streets either side meet it: a few pixels' step at a seam is a wall to him.
        line = [[x, G] for x in range(0, 1601, 100)]
        #--- Earth all along: the church's flags are under the dirt blown in, and the street's tread would show grey from outside.
        p = dict(Stem=f'CH{chr(65 + k)}', Word='EARTH', Id=f'the church ground {k}', Line=line, Paper='ocre', Tread={'Paper': 'ocre'}, Grass=False,
                 Note=f'L2, the old church: {("the square and the way in", "under the choir and the nave", "the nave and the fallen ceiling", "the nave past the fallen ceiling",
                                            "the nave under the broken roof", "the crossing", "the crossing, the sacristy and the street")[k]}.')
        #--- Darker inside (Fabio, 2026-11-18): the street's earth lit from the door going to the nave's past the wall, the nave's
        #--- all the way, back to the street's earth past the lean-to.
        if k == 0:
            #--- The square's flags on to the front's foot (its kerb, ruts and grass are in L2_square).
            lit = [art.SECTION_X + art.SECTION_T - 40 - x0, art.SECTION_X + art.SECTION_T + 260 - x0]
            p.update(PaperTo='nave', PaperAcross=lit, Tread={'Paper': 'ocre', 'PaperTo': 'nave', 'PaperAcross': lit}, TreadOp={'Clods': 6},
                     TreadExtra=forecourt())
        elif k == PIECES - 1:
            a = art.LEANTO[1] - x0
            p.update(Paper='nave', PaperTo='ocre', PaperAcross=[a - 200, a], Tread={'Paper': 'nave', 'PaperTo': 'ocre', 'PaperAcross': [a - 200, a]}, Grass=True,
                     GrassRuns=[[a + 60, 1600]])
        else:
            p.update(Paper='nave', Tread={'Paper': 'nave'})
        p['Line'] = PLANE.walk_line(x0, line)
        p['TreadDepth'] = PLANE.depth_in(x0, 1600, p['Line'])
        pieces.append(p)
    for path, plan in ((PLAN, dict(X=art.C0, N=810, Width=1600, Pieces=pieces[:5])), (PLAN2, dict(X=art.C0 + 5 * 1600, N=840, Width=1600, Pieces=pieces[5:]))):
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
            f.write('\n')
    return [PLAN, PLAN2]


def on_floor(id_, x, tex, sink=6, **kw):
    """A picture standing on the church's floor, its foot a little into it."""
    _, h = size(tex)
    return still(id_, x, G + sink - round(h * kw.get('Scale', 1)), tex, Passable=True, **kw)


def solid(id_, at, tex, outline, **kw):
    """A piece he stands on and is stopped by: its picture at `at`, its closed outline given in world x, y."""
    ax, ay = at
    v = [[x - ax, y - ay] for x, y in outline]
    return dict(dict(kind='sloped', Id=id_, Position=list(at), Surfaces=[dict(Vertices=v + [v[0]])], TextureName=tex, Scale=1, Intent='Sloped'), **kw)


def hung(id_, x, tex, depth, sway, top=900, **kw):
    """A torn web hanging into the top of the view in front, swaying about its top (laid in the old framing, as l2_town's fronts are)."""
    w, h = size(tex)
    return still(id_, x, G - top, tex, Depth=depth, Sway=sway, SwayPivot=[w // 2, 0], Darkness=0.2, **kw)


def front():
    """The west front across the street in perspective, running out of
    the frame east: west of the wall always (the street seen from inside), east of it until the view goes in; the planks over the portal."""
    fx, fy = art.FRONT_AT
    #--- The front and its planks are outside the door, kept to the street once the view is in; the bust inside it (the wall itself is the threshold's band).
    gw, gh = art.GARGOYLE
    #--- The gargoyle on the forecourt's far half west of the front, where the plane deepens (Fabio, 2026-11-18, statue.jpg): drawn at
    #--- twice its size, printed at half.
    return [still('the gargoyle', art.GARGOYLE_X, G - 78 - round(gh * art.GARGOYLE_SCALE), 'BP851GARGOYLE', Scale=art.GARGOYLE_SCALE, Passable=True,
                  Outside=DOOR.id),
            still('the church front', fx, fy, 'BP780CHURCHFRONT', Passable=True, Outside=DOOR.id),
            #--- Its leaf, near jamb and the wall on from it, over him once he is past the face (church.py NEAR_PLATE); the door open.
            still('the church front near', fx, fy, art.NEAR_PLATE, FrontTexture=art.NEAR_PLATE, Passable=True, Outside=DOOR.id, HiddenUntil=OPEN),
            dict(kind='boards', Id='the church door', Position=[fx, round(fy)], TextureName='BP781CHURCHBOARDS', Scale=1, Intent='Boards',
                 Stages=['BP782CHURCHBOARDSA', 'BP783CHURCHBOARDSB'], Gap=art.GAP, Body=art.BODY, PullSeconds=1.3, Pulls=art.PULLS,
                 Torn='church.plank', Opens=OPEN, Outside=DOOR.id),
            #--- Up onto the plinth and into the portal's dark, down again inside (church.py RAMP), drawn by nothing.
            dict(kind='sloped', Id='the church sill', Position=list(art.RAMP_AT),
                 Surfaces=[dict(Vertices=[[x - art.RAMP_AT[0], y - art.RAMP_AT[1]] for x, y in art.RAMP])], TextureName='BP858CHURCHSILLCLEAR',
                 Scale=1, Intent='Sloped'),
            still('the bust in the corner', *art.BUST_AT, 'BP850CHURCHBUST', Scale=art.BUST_SCALE, Passable=True, Inside=DOOR.id, Tint=BUST_SHADE)]


def clutter():
    """The street's things close in front before the church, where the near grass was: a cannon bollard, crates, a hitching post, a
    railing, a lamp, in an order and at gaps drawn by a fixed seed, each coming up out of the bottom of the view."""
    rnd = np.random.default_rng(1895)
    #--- Each thing once before any comes again.
    out, x, pool = [], STREET_FRONT[0], []
    while True:
        pool = pool or list(rnd.permutation(len(CLUTTER)))
        fits = [i for i in pool if x + size(CLUTTER[i][0])[0] * CLUTTER[i][2] <= STREET_FRONT[1]]
        if not fits:
            return out
        tex, shows, scale, light = CLUTTER[fits[0]]
        w, h = size(tex)
        #--- Never across the gargoyle (they are nearly level in depth, so one would hide it in every view).
        if x < CLEAR[1] and x + w * scale > CLEAR[0]:
            x = CLEAR[1]
            continue
        pool.remove(fits[0])
        glow = dict(Glow=190, GlowStrength=0.75, GlowAt=list(light)) if light else {}
        out.append(still(f'church street front {len(out)}', round(x), FRAME_FOOT - shows, tex, Scale=scale, Depth=round(rnd.uniform(1.1, 1.16), 2),
                         FlipX=bool(rnd.random() < 0.5), Passable=True, Outside=DOOR.id, **glow))
        x += w * scale + rnd.uniform(120, 240)


#--- No two webs down the nave alike nor evenly spaced (Fabio, 2026-12-23): the beam web, a hammock slung to one side, a torn orb web.
SLUNG_AT, ORB_AT = (13180, 30), (art.JAM_X - 330, 30)


def nave():
    """Under the choir loft and down the nave: benches, webs, the fallen bell, the fallen ceiling and the chest to climb it."""
    out = [still('the choir loft', *art.CHOIR_AT, 'BP790CHOIR', Passable=True),
           on_floor('benches piled', 9780, 'BP801PEWS'),
           on_floor('benches piled further', 10780, 'BP801PEWS', FlipX=True),
           still('web in the corner', art.WALL_W + 2, -40, 'BP791WEBCORNER', Passable=True),
           still('web over the nave', 11020, 30, 'BP1842WEBBEAM', Passable=True),
           on_floor('the fallen bell', 10634, 'BP800FALLENBELL', sink=10),  # 6 left: its card was padded 6 (church.py)
           on_floor('rubble in the nave', 11480, 'BP802RUBBLE', sink=8),
           on_floor('rubble past the ceiling', art.HEAP_END + 160, 'BP802RUBBLE', sink=8),
           solid('the fallen ceiling', art.HEAP_AT, 'BP795FALLENCEILING',
                 [(art.HEAP_X, G + 20), (art.HEAP_X, art.HEAP_TOP), (art.HEAP_FLAT, art.HEAP_TOP + 4), (art.HEAP_END, G - 2), (art.HEAP_END + 10, G + 20)]),
           dict(kind='pushable', Id='the chest', Position=[art.CHEST_X, G - art.CHEST[1]], TextureName='BP796CHEST', Scale=1, Intent='Pushable', Weight=1.0)]
    #--- The nave's second length: the roof come down to the floor, the way on under its fallen tie-beam on hands and knees.
    #--- A traced face that reaches only his upper half is a lid to the engine, not a wall, so the solid is a still's box: clear, the
    #--- column from the vault to the beam's underside. The drawing round it is passable.
    out += [still('the fallen roof', art.JAM_X - art.JAM_OVER, art.JAM_TOP, 'BP847FALLENROOF', Passable=True),
            still('the fallen roof solid', art.JAM_X, art.JAM_TOP, 'BP848JAMSOLID'),
            on_floor('benches broken under the roof', 15300, 'BP801PEWS', FlipX=True),
            on_floor('rubble under the broken roof', 15700, 'BP802RUBBLE', sink=8),
            still('web on the fallen roof', *ORB_AT, 'BP1911WEBORB', Passable=True),
            still('web over the second nave', *SLUNG_AT, 'BP1912WEBSLUNG', Passable=True)]
    #--- Nothing of the inside is there until he is, and none of it on the street's side of the door.
    return [dict(o, HiddenUntil=IN, Inside=DOOR.id) if o['kind'] == 'still' else o for o in out]


#--- The great spider's size, and the small ones on the nave's webs before it (Fabio, 2026-12-11; the great one smaller, 2026-12-14).
SPIDER = 0.45
#--- Each: its scale, its hub, the box it keeps to.
SMALL_SPIDERS = ((0.13, (art.WALL_W + 62, 15), [art.WALL_W + 2, -40, 170, 130]), (0.16, (11180, 80), [11080, 35, 200, 130]),
                 (0.12, (SLUNG_AT[0] + 210, SLUNG_AT[1] + 105), [SLUNG_AT[0] + 60, SLUNG_AT[1] + 10, 330, 140]),
                 (0.15, (ORB_AT[0] + 150, ORB_AT[1] + 128), [ORB_AT[0] + 40, ORB_AT[1] + 15, 200, 230]))


def small_spiders():
    """A small spider at the heart of each web down the nave, the great one's kind: it feels, goes about its web, and climbs back.
    Its hub is where that web's silk is thickest."""
    out = []
    for k, (scale, hub, area) in enumerate(SMALL_SPIDERS):
        out.append(kit.creature(f'small spider {k}', 'Spider', *hub, 'BP806SPIDERBODY', Scale=scale, Area=area, Roams=True, HiddenUntil=IN))
    return out


def crossing():
    """The tribune, the board and the chandelier on one chain over the sheave, the great web, its climb, the spider, the east wall."""
    bw, bh = art.BOARD
    sw, sh = art.SHEAVE
    out = [solid('the tribune', art.TRIBUNE_AT, 'BP797TRIBUNE',
                 [(art.TRIBUNE[0], G + 20), (art.TRIBUNE[0], art.TRIBUNE_Y), (art.TRIBUNE[1], art.TRIBUNE_Y), (art.TRIBUNE[1], G + 20)]),
           still('the great web', *art.WEB_AT, 'BP793GREATWEB', Passable=True, HiddenUntil=IN),
           still('the sheave', art.WHEEL[0] - sw // 2, art.WHEEL[1] - 80, 'BP799SHEAVE', Passable=True, HiddenUntil=IN),
           #--- One chain: the board beside the tribune, the chandelier in the web. Heavier than the board, the chandelier hangs low and holds the
           #--- board up level with the tribune; his weight on the board outweighs it, and the board goes down and the chandelier up.
           {'kind': 'pulley', 'Id': 'the chandelier board', 'Position': [art.BOARD_X, art.TRIBUNE_Y], 'Ropes': 'the chandelier', 'Wheel': list(art.WHEEL),
            'Rise': 0, 'Drop': art.BOARD_DROP, 'Speed': 200, 'Deadband': 0.1, 'Ballast': 0.2, 'TextureName': 'BP765HOISTBOARD', 'Scale': 1, 'Intent': 'Pulley'},
           {'kind': 'pulley', 'Id': 'the chandelier', 'Position': list(art.CHANDELIER_AT), 'Wheel': list(art.WHEEL), 'Rise': art.BOARD_DROP, 'Drop': 0,
            'Ballast': 0.8, 'Passable': True, 'TextureName': 'BP798CHANDELIER', 'Scale': 1, 'Intent': 'Pulley'},
           kit.climb('the web anchor lines', art.CLIMB[0], art.SILL, G, art.CLIMB[1] - art.CLIMB[0], 'BP488CLIMBCLEAR'),
           kit.creature('the spider', 'Spider', art.HUB[0], art.HUB[1], 'BP806SPIDERBODY', Scale=SPIDER, Area=[art.WEB_AT[0], art.WEB_AT[1], art.WEB[0], art.WEB[1]],
                        Lure='the chandelier', WakeSignal='spider.rears'),
           {'kind': 'pickup', 'Id': 'stones in the crossing', 'Position': [16760, G - 46], 'TextureName': 'BP006STONEPILE', 'Scale': 1, 'Intent': 'Pickup',
            'Stone': True, 'Endless': True},
           still('east wall low', art.WALL_E, art.SILL, 'BP789CHURCHWALLLOW'),
           still('east wall high', art.WALL_E, art.LINTEL - size('BP809CHURCHWALLHIGH')[1], 'BP809CHURCHWALLHIGH')]
    return out


def outside():
    """The tower and the apse behind the sacristy's roof he comes out on, the roof, the lean-to down to the street."""
    x0, x1, y0, y1 = art.LEANTO
    lw, lh = size('BP804LEANTO')
    return [still('the church tower', *art.TOWER_AT, 'BP805CHURCHTOWER', Passable=True, HiddenUntil=IN),
            solid('the sacristy', (art.AZOTEA[0], art.SILL), 'BP803AZOTEA',
                  [(art.AZOTEA[0], G + 20), (art.AZOTEA[0], art.SILL), (art.AZOTEA[1], art.SILL), (art.AZOTEA[1], G + 20)]),
            solid('the lean-to', (x0, y0), 'BP804LEANTO', [(x0, G + 20), (x0, y0), (x1, y1), (x1, y1 + 14), (x0 + lw - 30, y1 + 14), (x0 + lw - 30, G + 20)])]


NEAR_WEBS = ((10080, 'BP1913WEBRAGWEST', 1.25, 0.6, 900, False), (11730, 'BP1914WEBRAGTHIN', 1.32, 0.9, 930, False), (12960, 'BP792WEBVEIL', 1.27, 0.5, 960, False),
             (14330, 'BP1915WEBRAGWIDE', 1.3, 0.35, 905, True), (15980, 'BP1914WEBRAGTHIN', 1.2, 0.8, 890, True), (16420, 'BP792WEBVEIL', 1.24, 0.5, 1010, True),
             (17960, 'BP1913WEBRAGWEST', 1.3, 0.6, 1040, True))


def life():
    """Bats out from under the choir as he comes in, pigeons on the fallen ceiling, columns and torn webs passing close in front."""
    out = [kit.creature('church bats', 'Flock', 10000, 260, 'BP178MURCIELAGO', Scale=0.8, Depth=0.95, Count=10, Frames=2, Beats=8, Pace=190, WakesAtX=art.WALL_W + 60,
                        MinX=10000, MaxX=16600),
           kit.creature('church pigeon 0', 'Perch', art.HEAP_X + 60, art.HEAP_TOP + 2, 'BP197PALOMA', Frames=4, Startle=260, Pace=230),
           kit.creature('church pigeon 1', 'Perch', art.HEAP_X + 110, art.HEAP_TOP + 2, 'BP197PALOMA', Frames=4, Startle=290, Pace=250)]
    #--- Their feet under the frame's foot, so no view shows the base hanging in mid-floor (Fabio, 2026-11-18).
    for k, x in enumerate((10500, 12500, 13700, 15500, 17000)):
        out.append(still(f'church column {k}', x, COLUMN_FOOT - size('BP794COLUMN')[1], 'BP794COLUMN', Depth=1.18))
    #--- The near webs, each its own picture or the same one far off and turned round, at uneven places and lengths into the view.
    for k, (x, tex, depth, sway, top, flip) in enumerate(NEAR_WEBS):
        out.append(hung(f'church web {k}', x, tex, depth, sway, top, **({'FlipX': True} if flip else {})))
    return out


def backdrop(outdoors, grass):
    """Cut at the walls as Inside's halls are: the town's layers west of the west wall and east of the east one; between them the town's
    until the view goes in through the portal, the nave's from then, so he walks out of one into the other again through the tower door.
    The near grass the same, with nothing inside."""
    def layer(rate, name, fade, n=4, **kw):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **kw)
    #--- West of the east wall the town is outside the west door and the nave inside it (the engine keeps each to its side); east of it the town.
    town, day = [0, CUT_X], [CUT_X, FAR]
    west = [dict(l, Cut=town, Outside=DOOR.id) for l in outdoors]
    inside = [dict(l, Cut=town, Inside=DOOR.id, Tint=TINTS[n]) for n, l in
              (('LayerIn0', layer(0.12, 'LayerIn0', 0.0)), ('LayerIn1', layer(0.45, 'LayerIn1', 0.0)), ('LayerIn2', layer(0.72, 'LayerIn2', 0.0)))]
    east = [dict(l, Cut=day) for l in outdoors]
    return west + inside + east + [dict(grass, Cut=town, Outside=DOOR.id), dict(grass, Cut=day)]


def lights():
    """Moonlight in shafts through the high windows of the nave and the crossing, and out of the tower door: behind the world, on the
    dark backdrop, so they never pale him or what they cross."""
    def shaft(x, y, w, h, rake, strength, count):
        return dict(Kind='Shaft', Position=[x, y], Size=[w, h], Rake=rake, Color='#C8D2EA', Strength=strength, Count=count, ShownAfter=IN, Behind=True)
    out = [shaft(x, -80, 130, 760, -22 if k % 2 else 22, 0.24, 16) for k, x in enumerate((10360, 11240, 12220, 16280, 17180))]
    #--- Under the broken roof past the fallen one, the moon comes in broad.
    out += [shaft(x, -120, w, 800, rake, 0.3, 22) for x, w, rake in ((14850, 220, 18), (15380, 260, -14), (15850, 200, 20))]
    out.append(shaft(art.WALL_E - 140, art.LINTEL + 10, 150, 260, -40, 0.26, 18))
    return out


def lay(level):
    """Adds the church to L2: its ground, the front and its planks, the nave, the crossing, the way out, its signals, the dark and
    the light; the backdrop swapped for the one that changes as he goes in and out."""
    treads = kit.ground(level, [write_street(), write_square()] + write_plan(), 1110)
    #--- The front, its planks and the flank stand on the plane, their near corners on its near half: listed after the treads.
    level['WorldObjects'] = level['WorldObjects'] + nave() + small_spiders() + crossing() + life() + outside() + treads + front() + clutter()
    level['Triggers'] += [
        #--- In the portal he is in, at every height and on to the chapter's end, so a start or a respawn anywhere past it is in too;
        #--- early, so what is inside is there before the front fades off it. On the sacristy's roof he is out.
        dict(Position=[art.SECTION_X + 8, -1400], Size=[FAR - art.SECTION_X, 2800], OnEnter=IN, Once=True),
        dict(Position=[art.AZOTEA[0] + 60, -1400], Size=[FAR - art.AZOTEA[0], 2800], OnEnter=OUT, Once=True),
        #--- At the planks the first time: what they are.
        dict(Position=[round(FOOT_X) - 255, G - 200], Size=[220, 200], OnEnter='church.door.seen', Once=True, Until=OPEN),
        #--- At the fallen roof the first time: the way is under it.
        dict(Position=[art.JAM_X - 260, G - 200], Size=[200, 200], OnEnter='church.roof.seen', Once=True),
    ]
    level['Reactions'] += [
        dict(On=IN, Remember=True),
        dict(On=OUT, Remember=True),
        dict(On=OPEN, Remember=True),
        dict(On='church.plank', Cue='smw_break_block'),
        dict(On=OPEN, Cue='smw_thud', Shake=1.0),
        dict(On='church.door.seen', Text='La iglesia vieja, clavada con tablas.', TextSeconds=3.5),
        dict(On='church.roof.seen', Text='El techo se vino abajo. Por debajo, a gatas.', TextSeconds=3.5),
    ]
    #--- Coming up the street to it the camera draws back to look up at the front, as his photographs do (Fabio, 2026-11-18): the tower
    #--- and the espadaña come into the frame; it comes back in before the planks.
    level['Reveals'] = level.get('Reveals', []) + [dict(From=LOOK[0], To=LOOK[1], Zoom=0.6, Above=1060)]
    level['Thresholds'] = level.get('Thresholds', []) + [DOOR.entry]
    #--- No room: the dark is the inside layers' tint (backdrop()), nothing laid over the scene.
    level['Lights'] = level.get('Lights', []) + lights()
    level['Bare'] += [[BARE_X, CUT_X]]
    #--- The one just past the west wall stands on the sill's ramp.
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[9100, G - 168], [art.WALL_W + 160, round(np.interp(art.WALL_W + 160, *zip(*art.RAMP))) - 168], [11100, G - 168], [art.HEAP_END + 300, G - 168],
                                                          [13900, G - 168], [14900, G - 168], [16700, G - 168], [art.AZOTEA[0] + 200, art.SILL - 168], [19800, G - 168]])
    outdoors = [l for l in level['BackGroundList'] if l['TexturesNames'][0] != 'Layer5_0']
    grass = next(l for l in level['BackGroundList'] if l['TexturesNames'][0] == 'Layer5_0')
    level['BackGroundList'] = backdrop(outdoors, grass)
    print('church laid')
