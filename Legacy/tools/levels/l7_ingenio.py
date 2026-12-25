"""The ingenio at L7's east end (INGENIO_PLAN.md), laid by l7.py: the batey, the casa de calderas he climbs into by the hoist rope,
its four halls (no hole in any floor), the way out over its roofs and the drop into the flooded batey he slogs through to the chapter's
end. Going in is the church's west door (2026-11-20): the casa is drawn through the church's lens (tools/ballpen/casa.py), and once he
is through the loft opening the halls sweep in behind the gable cut through, their layers, their dark and their light with them;
ingenio.in still fires past the wall for what waits on it (the roofs). Coming out is Inside's "getting out": off the east loft out of the store's open east end, no wall
or door, the halls' layers kept under the store's roof, the casa's back range behind the roof he climbs, its dark thinning out over
the roof's foot, so he walks out of one into the other with building still behind him;
then up the next roof, along the roofs and off their end, the camera drawn back over the drop (Reveals) until he is down in the mud.
Every number comes from tools/ballpen/ingenio.py.

The halls, west to east:
- The mill hall: the engine, the trapiche under the loft; the cane wagon pushed to its buffer is the step up to the gallery, whose
  lever rolls up the first shutter; a second lever on the floor past it works the same shutter from the other side.
- The boiling house: the kettle battery on the floor; the second shutter is up only while the plate before it is weighed down, and
  a hogshead pushed onto it holds it.
- The purging house: the centrifuges and the racks of moulds; two arc lamps sweeping the floor from the back, hogsheads to hide in under
  them; found by their light, the watchman on his lookout shouts and his dog is let loose.
- The sugar store: the hoist; on its board, the brake chain lets the counterweight down and the board up to the east loft and its opening.
"""
import json
import math
import os
import sys

import kit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import ingenio as art
import casa

IN = 'ingenio.in'
PLAN = kit.plan('L5_ingenio')
PLAN_X, PLAN_W, PLAN_PIECES = art.WALL_W, 1600, 12
#--- Pixels a second the hoist's board goes up and down once freed.
HOIST_SPEED = 110
#--- The chapter's end, past the flood; the ground runs on beyond it.
ENDS_AT = art.MUD[1] + 840
G = art.GROUND
#--- The floor lever's middle, past the first partition between it and the landing ladder (L7 x 31358, Fabio's place).
FLOOR_LEVER = art.P1 + art.WALL_T + 118
#--- The way in, as the church's west door (Fabio, 2026-11-20: the same 3D approach and entrance band and sweep): once his middle is
#--- through the gable's line in the loft opening, the halls sweep in from the right behind the gable cut through (casa.py's band
#--- and face), the batey going with the sweep; back out over the sill it runs back. Its line is the gable's face on his line; he goes in
#--- only past the wall's inner face (IN_AT), since at the top of the rope a full swing carries his middle about 25px into the opening.
IN_AT = art.WALL_W + art.WALL_T + 10
DOOR = kit.Threshold('the loft opening', art.WALL_W, casa.THICK, seconds=1.4, band='BP877CASAWALLCUT', band_top=casa.BAND_TOP, face='BP878CASAWALLFACE',
                     near=casa.NEAR, anchor=casa.BAND_REST, at=IN_AT)
#--- Coming across the batey the camera draws back to look up at the casa (the church's look): it is back in before the rope.
LOOK = (19500, 20300)


def floor_y(x):
    """The ground from the west wall on: the halls' floor flat, the flood's bed dropping under the roof's foot and rising steadily east
    to the plain, a wedge, then the plain."""
    m0, m1 = art.MUD
    deep = m0 + art.MUD_DROP
    if x < m0:
        return G
    if x < deep:
        return G + (art.MUD_FLOOR - G) * (x - m0) / art.MUD_DROP
    if x < m1:
        return art.MUD_FLOOR - (art.MUD_FLOOR - G) * (x - deep) / (m1 - deep)
    return round(G + 4 * math.sin(x / 900))


def hall(x):
    return ('the mill hall' if x < art.P1 else 'the boiling house' if x < art.P2 else 'the purging house' if x < art.P3 else
            'the sugar store' if x < art.WALL_E else 'under the roofs and the flood' if x < art.MUD[1] else 'the plain past the batey')


def write_plans():
    """The ground from the west wall to past the chapter's end, one piece every 1600: the halls' floor, then the flood and the plain."""
    m = art.MUD
    pieces = []
    for k in range(PLAN_PIECES):
        x0 = PLAN_X + k * PLAN_W
        xs = sorted(set(list(range(0, PLAN_W + 1, 100)) + [x - x0 for x in (m[0], m[0] + art.MUD_DROP, m[1]) if x0 < x < x0 + PLAN_W]))
        outside = x0 >= m[1]
        #--- Deeper under the flood, where the view sinks after the long drop off the roofs and is drawn back over it.
        bottom = 1300 if x0 + PLAN_W > m[0] - 1800 and x0 < m[1] + 1800 else 1000
        pieces.append(dict(Stem=f'IG{chr(65 + k)}', Word='EARTH', Id=f'the ingenio ground {k}', Note=f'L5, the ingenio: {hall(x0 + PLAN_W / 2)}.',
                           Line=[[x, round(floor_y(x0 + x), 1)] for x in xs], Paper='umber', Tread={'Paper': 'ocre'}, Ground={'Roots': 1}, Grass=outside,
                           Bottom=bottom))
    #--- An earth floor against the halls' walls: its far edge barely plays, its near edge comes and goes (never a belt).
    plan = dict(X=PLAN_X, N=722, Width=PLAN_W, TreadFar=34, TreadNear=42, TreadOp=dict(Patch=0.28, Ruts=[], Clods=8), Edges=dict(Far=10, Near=24, Lobe=26),
                Pieces=pieces)
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')
    return [PLAN]


def still(id_, x, y, tex, **kw):
    return kit.still(id_, x, y, tex, **kw)


def on_floor(id_, x, tex, sink=6, **kw):
    """A picture standing on the halls' floor, its foot a little into it."""
    _, h = kit.size(tex)
    return still(id_, x, G + sink - round(h * kw.get('Scale', 1)), tex, Passable=True, **kw)


#--- The roof beam the lamps' chains come down from: over the top of any view in the halls.
LAMP_BEAM = -420


def lamp(id_, x, y, glow=260, strength=0.75):
    """A hall lamp on its chain from the roof, its ring at (x, y): it swings in the draught, wide when a stone or his head knocks it."""
    return kit.creature(id_, 'HungLamp', x, y, 'BP1908HALLLAMP', Glow=glow, GlowStrength=strength, HangsFrom=LAMP_BEAM, Inside=DOOR.id)


def batey(p):
    """The yard before the casa de calderas: the mill's rails along his line, a loaded wagon left on them, a heap of bagasse, the bell."""
    return [p.on_line('ingenio bagasse', 19560, 'BP718BAGAZO', sink=6, Passable=True),
            p.on_line('ingenio bell', 20330, 'BP717CAMPANA', sink=6, Passable=True),
            p.on_line('ingenio wagon left', 19900, 'BP709WAGON', sink=-10, Passable=True)]


def rails(x0, x1, idp):
    w, _ = kit.size('BP710RAILS')
    return [still(f'{idp} {k}', x, G - 12, 'BP710RAILS', Passable=True) for k, x in enumerate(range(x0, x1 - w // 2, w))]


def partition(id_, x, way, sill=G):
    """A wall the height of the building across the halls, solid but for the way through, `way` px tall standing on `sill`."""
    _, high = kit.size('BP703WALLHIGH')
    top = sill - way
    #--- Up to the top of the camera's reach (TopY -400 in l7.py) and no further.
    out = [still(f'{id_} {k}', x, top - high * (k + 1), 'BP703WALLHIGH') for k in range(2) if top - high * k > -400]
    #--- A way through up at a gallery: the wall runs on under it down to the floor.
    if sill < G:
        out.append(still(f'{id_} low', x, sill, 'BP702WALLLOW'))
    return out


def shutter(id_, x, opens, closes=None, seconds=2.0, sill=G, toggles=False):
    """A rolling shutter across the way through the partition at x, its drum over it; a Door that rises. toggles: `opens` works it
    both ways, up if down and down if up."""
    sw, sh = art.SHUTTER
    left = x + art.WALL_T // 2 - sw // 2
    door = dict(kind='door', Id=id_, Position=[left, sill - sh], TextureName='BP760SHUTTER', Scale=1, Intent='Door',
                **{'TogglesOn' if toggles else 'OpensOn': opens}, Rises=True, Seconds=seconds)
    if closes:
        door['ClosesOn'] = closes
    elif not toggles:
        door['StartsOpenIf'] = opens
    return [door, still(f'{id_} drum', left - 15, sill - sh - 40, 'BP761SHUTTERDRUM', Passable=True)]


def ends():
    """The west end wall under and over the loft's opening. The east end is the roofs' building (outside())."""
    return [still('west wall low', art.WALL_W, art.SILL, 'BP702WALLLOW'), still('west wall high', art.WALL_W, art.WIN_TOP - 540, 'BP703WALLHIGH')]


def mill_hall():
    """The loft he comes in on and the trapiche under it; the engine and its flywheel; the wagon's rails to the buffer; the gallery
    and its lever by the first partition; the first shutter."""
    out = []
    _, th = kit.size('BP708TRAPICHE')
    out.append(still('ingenio trapiche', art.WALL_W + 70, G + 6 - round(th * 0.8), 'BP708TRAPICHE', Scale=0.8, Passable=True))
    fw, _ = kit.size('BP704LOFTFLOOR')
    for k, x in enumerate((art.LOFT[0], art.LOFT[1] - fw)):
        out.append(still(f'the loft {k}', x, art.SILL, 'BP704LOFTFLOOR'))
    out.append(still('loft sacks', 21220, art.SILL - 104, 'BP705SACKS', Passable=True))
    out.append(kit.climb('the loft ladder', art.LOFT_LADDER, art.SILL - 6, G, 56, 'BP358GARITARUNG'))
    #--- The engine and its flywheel turning at the crank, lamps over the wagon's rails.
    _, eh = kit.size('BP707ENGINE')
    ex = 21600
    out.append(still('ingenio engine', ex, G + 6 - eh, 'BP707ENGINE', Passable=True))
    out.append(still('ingenio flywheel', ex + 630 - art.WHEEL // 2, G + 6 - eh + 124 - art.WHEEL // 2, 'BP706FLYWHEEL', Passable=True, Spin=36))
    out += [lamp('hall lamp', 22000, 300), lamp('wagon lamp', 22900, 300)]
    out += rails(21540, art.BUFFER_X, 'hall rails')
    #--- The gallery: railing behind, its floor, a lamp, the lever at its east end and the ladder down by it.
    cw, ch = art.CATWALK
    g0, g1 = art.GALLERY
    xs = list(range(g0, g1 - cw + 1, cw)) + [g1 - cw]
    #--- The railing stands on the deck's far edge; the deck runs into the depth at the shutter's slant, its solid where the strip was.
    for k, x in enumerate(xs):
        out.append(still(f'gallery rail {k}', x, art.GALLERY_Y - art.DECK_FAR - 300 + ch, 'BP712RAILING', Passable=True))
    out.append(still('the gallery', *art.deck_origin(art.GALLERY_DECK[0]), 'BP1883GALLERYDECK', Box=art.deck_box(art.GALLERY_DECK)))
    out.append(lamp('gallery lamp', 24000, 150, 260, 0.7))
    lw, lh = art.LEVER
    #--- Always active, opening the shutter or closing it (Fabio, 2026-12-14): the arm comes down with his hands and swings back up for the next pull.
    out.append(still('the lever', art.LEVER_X, art.GALLERY_Y + 4 - lh, 'BP762LEVER', Passable=True, Lever=lever_arm()))
    #--- The way on is at the gallery's height, by the lever, so the shutter is seen going up; a landing past it and a ladder down.
    #--- One-way like the garita deck: the ladder comes up through it and goes down through it (Fabio, 2026-12-14). Laid before the
    #--- shutter, whose foot stands on its far half.
    #--- Its railing ends where the deck's far edge does, short of the slanted east end; the partition hides its west end.
    back = round(art.SHUTTER_RUN * art.DECK_FAR)
    out.append(still('landing rail', art.P1 + art.WALL_T - back, art.GALLERY_Y - art.DECK_FAR - 300 + ch, 'BP712RAILING', Passable=True))
    out.append(still('the landing', *art.deck_origin(art.LANDING_DECK[0]), 'BP1884LANDINGDECK', Box=art.deck_box(art.LANDING_DECK), OneWay=True))
    out += partition('first partition', art.P1, art.SHUTTER[1], art.GALLERY_Y)
    out += shutter('the first shutter', art.P1, 'shutter1.pulled', seconds=2.6, sill=art.GALLERY_Y, toggles=True)
    out.append(kit.climb('the landing ladder', art.P1 + art.WALL_T + cw - 64, art.GALLERY_Y - 6, G, 56, 'BP358GARITARUNG'))
    #--- A second lever on the floor past the partition, on the same shutter (Fabio, 2026-12-14): come down the ladder with it shut and
    #--- there was no way back.
    out.append(still('the floor lever', FLOOR_LEVER - lw // 2, G + 4 - lh, 'BP762LEVER', Passable=True, Lever=lever_arm()))
    return out


def lever_arm():
    """The lever's arm on its pivot, from up under his hands to down (StillObject.Lever.cs)."""
    return dict(Arm='BP1917LEVERARM', At=list(art.LEVER_AT), ArmAt=list(art.LEVER_ARM_AT), Up=round(art.LEVER_UP, 1), Down=round(art.LEVER_DOWN, 1), DownLength=round(art.LEVER_DOWN_LENGTH, 3))


def wagon():
    """The cane wagon on the hall's rails, and the buffer that stops it short of the gallery."""
    ww, wh = art.WAGON
    tw, th = art.TOPE
    return [still('rail buffer', art.BUFFER_X, G - th + 2, 'BP721TOPE'),
            dict(kind='pushable', Id='the cane wagon', Position=[art.WAGON_X, G - wh], TextureName='BP1906WAGONBODY', Scale=1, Intent='Pushable', Weight=1.0,
                 #--- The card has 12 px of paper round it (build.py; kit moves its Position for it), so its box and hubs sit that far in.
                 Wheel='BP1907WAGONWHEEL', WheelAt=[v + 12 for hub in art.WAGON_HUBS for v in hub], Box=[12, 12, ww, wh])]


def boiling_house():
    """The kettle battery along the floor, its fires lighting the hall; the plate before the second shutter and the hogshead for it."""
    out = []
    tw, _ = kit.size('BP713TACHOS')
    for k, x in enumerate(range(art.P1 + 400, art.P2 - 900, tw)):
        fx, fy = art.TACHOS_FIRES[k % 2]
        out.append(on_floor(f'kettle bay {k}', x, 'BP713TACHOS', Glow=300, GlowStrength=0.7, GlowAt=[200, 250], GlowColor='#E0703A', Flame=26, FlameAt=[fx, fy + 10]))
    out += [lamp('boiling lamp 0', 25600, 250), lamp('boiling lamp 1', 27400, 250)]
    px, pw = art.PLATE
    out.append(still('the plate', px, G - 8, 'BP764PLATE', Passable=True))
    bw, bh = art.BOCOY
    out.append(dict(kind='pushable', Id='the hogshead', Position=[art.P2 - 800, G - bh], TextureName='BP715BOCOY', Scale=1, Intent='Pushable', Weight=1.0))
    out += partition('second partition', art.P2, art.SHUTTER[1]) + shutter('the second shutter', art.P2, 'plate.down', 'plate.up', seconds=1.4)
    return out


#--- What their light finding him sets off: the watchman shouts and his dog is let loose.
SEEN = 'seen.ingenio'
#--- The dog's bite: a hard one that throws him back, never his last life (no reset beats).
DOG_BITE = 40
#--- Bites before it gives up on him and trots back to lie at the lookout's foot.
DOG_BITES = 3


def purging_house():
    """The centrifuges and the racks of moulds; two arc lamps on masts at the back sweeping the floor, the watchman on his lookout
    between them and his dog lying at its foot; hogsheads to hide in under each sweep."""
    out = [on_floor('centrifuges 0', 28620, 'BP767CENTRIFUGA'), on_floor('centrifuges 1', 30200, 'BP767CENTRIFUGA')]
    for k, x in enumerate((29120, 30640, 31240)):
        out.append(on_floor(f'purging racks {k}', x, 'BP714HORMAS'))
    mw, _ = art.LAMP_MAST
    for k, (x, x0, x1) in enumerate(art.LAMPS):
        out.append(on_floor(f'lamp mast {k}', x - mw // 2, 'BP771LAMPMAST'))
    lw, lh = art.LOOKOUT
    out.append(on_floor('the lookout', art.LOOKOUT_X - lw // 2, 'BP773LOOKOUT'))
    ww, wh = art.WATCHMAN
    at = [art.LOOKOUT_X - ww // 2 - 30, art.LOOKOUT_Y + 4 - wh]
    out.append(still('the watchman', *at, 'BP774WATCHMAN', Passable=True, BreaksOn=SEEN, BreaksInto='Vanish'))
    out.append(still('the watchman shouting', *at, 'BP775WATCHMANSHOUT', Passable=True, HiddenUntil=SEEN))
    bw, bh = art.BOCOY
    for k, x in enumerate(art.COVERS):
        out.append(still(f'hogshead {k}', x - bw // 2, G + 4 - bh, 'BP715BOCOY', Passable=True, Hides=True))
    for k, (x, x0, x1) in enumerate(art.LAMPS):
        out.append(kit.creature(f'arc lamp {k}', 'Searchlight', x, art.LAMP_Y, 'BP772ARCLAMP', MinX=x0, MaxX=x1, Pace=230, Phase=0.5 + k * 0.8,
                                WakeSignal=SEEN))
    out.append(dict(kind='creature', Id='the watchman\'s dog', Species='FarmDog', Intent='Creature', Position=[art.LOOKOUT_X - 60, G], WakesOn=SEEN,
                    MinX=art.P2 + art.WALL_T + 30, MaxX=art.P3 - 30, Damage=DOG_BITE, Bites=DOG_BITES, Scale=1))
    out += [lamp('purging lamp 1', 31580, 260)]
    out += partition('third partition', art.P3, 260)
    return out


def sugar_store():
    """Sacks stacked high; the hoist by the east end, its board, the hogshead that counterweighs it, the brake chain; the east loft."""
    out = []
    for k, (x, name) in enumerate(((32100, 'BP778SACKHEAP'), (32900, 'BP705SACKS'), (33500, 'BP779SACKBANK'))):
        out.append(still(f'sugar sacks {k}', x, G + 4 - kit.size(name)[1], name, Passable=True))
    out += [lamp('store lamp 0', 32600, 260), lamp('store lamp 1', 33900, 220)]
    hw, hh = art.HOIST
    frame_x = art.BOARD_X + art.BOARD[0] // 2 - art.HOIST_WHEEL[0]
    out.append(still('the hoist', frame_x, G + 6 - hh, 'BP766HOIST', Passable=True))
    wheel = [frame_x + art.HOIST_WHEEL[0], G + 6 - hh + art.HOIST_WHEEL[1]]
    rise = (G - art.BOARD[1]) - art.EAST_LOFT_Y
    bw, bh = art.BOCOY
    #--- Freed, the hoist runs on, up and down, the counterweight against it: off it halfway, he waits for it to come back down.
    by, cx, cy = G - art.BOARD[1], frame_x + 40, G - 4 - bh - rise
    out.append(dict(kind='moving', Id='the hoist board', Speed=[0, -HOIST_SPEED], Position=[art.BOARD_X, by], DisplacementTo=[art.BOARD_X, by - rise],
                    ActiveForMotion=False, StartsOn='hoist.run', StartsMovingIf='hoist.run', HangsFrom=wheel, TextureName='BP765HOISTBOARD', Scale=1, Intent='Moving'))
    out.append(dict(kind='moving', Id='the counterweight', Speed=[0, HOIST_SPEED], Position=[cx, cy], DisplacementTo=[cx, cy + rise], ActiveForMotion=False,
                    StartsOn='hoist.run', StartsMovingIf='hoist.run', HangsFrom=wheel, Passable=True, TextureName='BP715BOCOY', Scale=1, Intent='Moving'))
    _, chh = art.CHAIN
    out.append(still('the brake chain', art.BOARD_X + 110, G - art.BOARD[1] - 70 - chh + 50, 'BP716CHAIN', Passable=True))
    #--- The casa's back range behind the roof he climbs out onto, and the range further back behind the long roof; before the loft,
    #--- the gable and the roofs, so all of them lie over both.
    out.append(still('the casa back range', *art.BACK_AT, 'BP776BACKRANGE', Passable=True, HiddenUntil=IN))
    out.append(still('the far range', *art.FAR_AT, 'BP777FARRANGE', Passable=True, HiddenUntil=IN))
    fw, _ = kit.size('BP704LOFTFLOOR')
    out.append(still('the east loft', art.EAST_LOFT[0], art.EAST_LOFT_Y, 'BP704LOFTFLOOR'))
    #--- The loft's wall down to the floor, so the board runs in a shaft and he is not walked off it under the loft.
    out.append(still('under the east loft', art.EAST_LOFT[0], G + 10 - kit.size('BP702WALLLOW')[1], 'BP702WALLLOW'))
    #--- Off the loft, the store's open east end out onto the next roof (Inside's "getting out"): its eave beam is the gable's (outside()).
    return out


def solid(id_, at, tex, outline):
    """A building piece he stands on and is stopped by: its picture at `at`, its closed outline given in world x, y."""
    ax, ay = at
    v = [[x - ax, y - ay] for x, y in outline]
    return dict(kind='sloped', Id=id_, Position=list(at), Surfaces=[dict(Vertices=v + [v[0]])], TextureName=tex, Scale=1, Intent='Sloped', HiddenUntil=IN)


def outside():
    """The rope off the casa's hoist beam (the casa itself is in last()); once he is in, the roofs he goes out over: the casa's
    back range behind them, its upper body down to the store's eave beam over the open end, the floor's end and the gutter, the slope
    up, the long roof and its end over the mud."""
    r, foot, split = art.ROOF_Y, art.ROOF_FOOT, art.ROOF_SPLIT
    west = [q for q in art.ROOF_LINE if q[0] < split] + [(split, art.RIDGE_Y), (split, foot), (art.WALL_E, foot)]
    east = [(split, art.RIDGE_Y)] + [q for q in art.ROOF_LINE if q[0] > split] + [(art.EDGE_X, foot), (split, foot)]
    gx, gy = art.GABLE_AT
    return [dict(kit.rope('the hoist rope', art.PIVOT, art.ROPE, 2), CatchFrom=0.3),
            solid('the casa gable', art.GABLE_AT, 'BP768ROOFGABLE', [(gx, gy), (art.GABLE_X, gy), (art.GABLE_X, r), (gx, r)]),
            solid('the roofs west', art.ROOFW_AT, 'BP769ROOFWEST', west),
            solid('the roofs east', art.ROOFE_AT, 'BP770ROOFEAST', east)]


def last():
    """Laid after the ground's treads: the rails over the batey's tread. No dark card past the west wall and no wall behind the opening
    since the threshold (2026-11-20): from inside, west of the sweep the batey shows, and he can go back out over the sill."""
    #--- The casa stands on the batey's plane, its gable's far corner on the deep yard: listed after the treads, as the church front is.
    return rails(19500, art.WALL_W - 40, 'batey rails') + [
        still('the casa de calderas', *casa.FRONT_AT, 'BP875CASA', Passable=True, Outside=DOOR.id),
        #--- The opening's near jamb and the gable on from it, from the lintel down, over him once he is past the face.
        still('the casa near', *casa.FRONT_AT, casa.NEAR_PLATE, FrontTexture=casa.NEAR_PLATE, Passable=True, Outside=DOOR.id)]


def flood(p):
    """The flooded batey, a wedge: mud to his waist at the foot of the roofs' end wall, where he drops in, thinning east to nothing; a
    tank on its legs standing in it, a fence behind, a cart sunk to its axle, a wheel."""
    m0, m1 = art.MUD
    #--- Deeper than the bed anywhere, so the mud follows the bed (Shore) and comes to a point where the bed meets its top.
    out = [dict(kind='water', Id='the flood', Position=[m0, art.MUD_Y], Size=[m1 - m0, art.MUD_FLOOR - art.MUD_Y + 40], Look='Clear', Hue='Mud', Shore=True, Mire=True,
                Shallow='#7A6440', Deep='#3A2A18', SeeDepth=8, Face=18, Foam=0.08, Reflect=0.3, TextureName='GR019', Scale=1, Intent='Water')]
    for k, x in enumerate(range(m0 + 40, m1 + 500, 420)):
        out.append(p.behind(f'flood fence {k}', x, 'BP720CERCA', 0.93))
    out += [p.on_line('flood tank', m0 + 260, 'BP719TANQUE', sink=14, Passable=True),
            p.on_line('flood wheel', m0 + 560, 'BP398RUEDA', sink=50, Passable=True),
            p.on_line('flood cart', m0 + 700, 'BP397CARRETAROTA', sink=70, Passable=True)]
    return out


def backdrop(outdoors, grass):
    """The cane's layers until he goes in; once in, the halls' and the cane's cut against each other on the screen, so coming out he
    climbs from one into the other (Inside's "getting out"): the halls fill the view west of SPLIT_X, and from there to the store's
    open end (WALL_E) only under its roof, the day over it; east of it all day, the back range standing over the seam. The near grass
    only east of it."""
    def layer(rate, name, fade, n=4, **kw):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **kw)
    far, r = 1000000, art.ROOF_Y
    halls, under = [0, art.SPLIT_X], [art.SPLIT_X, art.WALL_E, r, far]
    day, over = [art.WALL_E, ENDS_AT + 4000], [art.SPLIT_X, art.WALL_E, -far, r]
    #--- Where the halls are drawn once he is in, the cane is outside the loft opening (the engine keeps each to its side of the sweep);
    #--- over the store's roof and past its open end it is always the cane.
    before = [dict(l, Cut=cut, Outside=DOOR.id) for cut in (halls, under) for l in outdoors]
    inside = [layer(0.12, 'LayerIn0', 0.0), layer(0.45, 'LayerIn1', 0.18), layer(0.72, 'LayerIn2', 0.06)]
    inside = [dict(l, Cut=cut, Inside=DOOR.id) for cut in (halls, under) for l in inside]
    after = [dict(l, Cut=cut) for cut in (day, over) for l in outdoors]
    return before + inside + after + [dict(grass, Cut=[0, art.WALL_E], Outside=DOOR.id), dict(grass, Cut=day)]


def shafts():
    """Daylight in through the loft's opening, the store's open east end and the high windows of each hall, dust in it: Inside's halls.
    Behind the world, on the dark backdrop, so they never pale him or what they cross."""
    def shaft(x, y, w, h, rake, strength, count):
        return dict(Kind='Shaft', Position=[x, y], Size=[w, h], Rake=rake, Color='#E8E2D2', Strength=strength, Count=count, Inside=DOOR.id, Behind=True)
    out = [shaft(art.WALL_W + 70, art.WIN_TOP + 20, 150, 520, -32, 0.35, 26), shaft(art.WALL_E - 40, art.ROOF_Y + 40, 160, 300, 48, 0.3, 20)]
    #--- None over the purging house, where the arc lamps' beams are the light.
    for k, x in [(k, x) for k, x in enumerate((22400, 25100, 26700, 29800, 32800)) if x != 29800]:
        out.append(shaft(x, -60, 130, 700, -24 if k % 2 else 24, 0.22, 16))
    return out


#--- The halls' dark, piece by piece (as the church's, 2026-11-17): the backdrop deepest, the walls and machinery in shade, what he
#--- moves a little lighter so it reads; he, the dog, the watchman and the lamps keep their own colours.
LAYER_TINTS = {'LayerIn0': '#4C4E5C', 'LayerIn1': '#8A8EA4', 'LayerIn2': '#62646E'}
STRUCTURE_TINT, FLOOR_TINT, MOVED_TINT = '#8E8C98', '#7E766E', '#BEB8B4'
LIT = ('BP774WATCHMAN', 'BP775WATCHMANSHOUT', 'BP776BACKRANGE')
MOVED = ('the cane wagon', 'the hogshead', 'the counterweight', 'the hoist board', 'the first shutter', 'the second shutter', 'the lever',
         'the floor lever', 'the plate', 'the loft ladder', 'the landing ladder')
#--- The floor pieces under the halls' roofs, from the west wall to the store's open end.
FLOOR = [f'the ingenio ground {k}' for k in range(9)]


def shade(level):
    """Tints the halls' backdrop layers and pieces; called once the treads are in."""
    for l in level['BackGroundList']:
        name = l['TexturesNames'][0].split('_')[0]
        if name in LAYER_TINTS and l.get('Inside') == DOOR.id:
            l['Tint'] = LAYER_TINTS[name]
    for o in level['WorldObjects']:
        i = o.get('Id') or ''
        if i in MOVED:
            o['Tint'] = MOVED_TINT
        elif any(i == f or i.startswith(f + ' tread') for f in FLOOR):
            o['Tint'] = FLOOR_TINT
        elif o.get('kind') == 'still' and o.get('Inside') == DOOR.id and o.get('TextureName') not in LIT:
            o['Tint'] = STRUCTURE_TINT


def lay(level, p):
    """Adds the ingenio to L7: its objects, triggers, reactions, the room's dark, its lights and the chute; returns what goes after the treads."""
    #--- Nothing of the halls is drawn on the batey's side of the sweep, nor before he is in (the casa used to cover it; over its roof
    #--- the west wall's top and the partitions would show).
    halls = [dict(o, Inside=DOOR.id) if o['kind'] == 'still' else o for o in ends() + mill_hall() + wagon() + boiling_house() + purging_house() + sugar_store()]
    level['WorldObjects'] += batey(p) + halls + outside() + flood(p)
    px, pw = art.PLATE
    level['Triggers'] += [
        #--- Into the loft's opening off the rope: the halls replace the batey, with no cut.
        #--- Past the wall's thickness, where no swing of the rope can carry him: he is in only once his body is. It runs on to the
        #--- chapter's end at every height, so a start or a respawn anywhere past the wall is in too.
        dict(Position=[art.WALL_W + art.WALL_T + 32, art.TOP_Y], Size=[ENDS_AT + 2000 - (art.WALL_W + art.WALL_T + 32), 1300 - art.TOP_Y], OnEnter=IN, Once=True),
        dict(Position=[art.LEVER_X - 30, art.GALLERY_Y - 170], Size=[140, 170], OnUse='shutter1.pulled',
             #--- Hauled over toward him from its east side, not pushed: the knob, in the lever's picture.
             Exert=1.2, ExertAt='the lever', ExertGrip=[12, 8]),
        #--- The floor lever works the same shutter; either one, pulled again, shuts it, and both are always offered.
        dict(Position=[FLOOR_LEVER - art.LEVER[0] // 2 - 30, G - 170], Size=[140, 170], OnUse='shutter1.pulled',
             Exert=1.2, ExertAt='the floor lever', ExertGrip=[12, 8]),
        #--- The plate: down while he or the hogshead is on it, up again once nothing is.
        dict(Position=[px, G - 40], Size=[pw, 40], Requires='Either', OnEnter='plate.down', OnExit='plate.up'),
        #--- Only his head stood on the board reaches it, never stood on the floor beside it: the board does not go up without him.
        dict(Position=[art.BOARD_X + 10, G - art.BOARD[1] - 170], Size=[art.BOARD[0] - 20, 38], OnUse='hoist.run', Once=True),
    ]
    level['Reactions'] += [
        dict(On=IN, Remember=True),
        dict(On='shutter1.pulled', Cue='smw_thud'),
        dict(On='shutter1.pulled', Shake=0.8),
        dict(On='plate.down', Cue='smw_thud'),
        dict(On='hoist.run', Cue='smw_thud', Remember=True),
        dict(On='seen.ingenio', Cue='Growl07'),
    ]
    #--- No room over the frame (Fabio, 2026-12-10: "I dont like that global darkening thing"): the dark is in the halls' own pieces.
    level['Rooms'] = []
    #--- Off the end of the roofs the camera draws back, so he sees the mud he is going to land in before he jumps; down in it, it comes back.
    level['Reveals'] = [dict(From=LOOK[0], To=LOOK[1], Zoom=0.55, Above=1200), dict(From=art.ROOF_SPLIT, To=art.MUD[1], Zoom=0.5, Reach=900)]
    level['Thresholds'] = level.get('Thresholds', []) + [DOOR.entry]
    lights = shafts()
    #--- The kettles' glow over the boiling house floor.
    lights.append(dict(Kind='Glow', Position=[(art.P1 + art.P2) / 2 - 400, G - 160], Size=[900, 0], Color='#E0703A', Strength=0.35, Inside=DOOR.id))
    level['Lights'] = lights
    #--- No near grass over the flood: he is seen in the mud to his waist.
    level['Bare'] += [[art.MUD[0] - 200, art.MUD[1] + 200]]
    level['Checkpoints'] += [[19600, G - 175], [art.LOFT[0] + 120, art.SILL - 175], [21700, G - 175], [art.P1 + 200, G - 175], [art.P2 + 200, G - 175],
                             [art.P3 + 200, G - 175], [36150, art.RIDGE_Y - 175], [art.MUD[1] + 300, G - 175]]
    return last()
