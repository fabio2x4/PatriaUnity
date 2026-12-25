"""The Nordstrand at Cabo Haitiano's quay, the end of L2, laid after l2_town.py.

Fabio, 2026-10-29, of the old stand-in decks: "all high flat ground, one ocre with a hidden basement, and then the red one... too
high, too boring." So the ship is drawn as a ship (tools/ballpen/ship.py) and its decks lie on the town's walking line, the forecastle
and the poop a step above the well decks. Climbs go down first (the camera lesson): the quay steps down to a landing stage at the
water, where the view sinks, and the derrick lifts him from there to the bow, higher than any ledge catch reaches.
- The derrick: the board braked until the rope rigs it (crane.run), the tub of stones against it, the rope ladder let down after.
- The fore well deck: the windlass, a ventilator, the foremast with a rope ladder up to its crosstrees.
- The waist: the deckhouse behind, its ladder up to the bridge deck ("Yo en el puente."); the funnel smoking.
- The open hatch down to the hold (the compass, found only by the farol's light, two fruit crates, the ladder that stops short), a third crate on deck that can be
  shoved down it; the thin deck over the hold, the mainmast, the steam winch, two sailors going aft with a lantern.
- The poop: the davits and the boat hung in them, the helm, the ensign, the taffrail that ends the ship. E at the helm with the compass
  ends the chapter (Fabio, 2026-11-11: no boat lowered here and no companions; that is the crossing's).
"""
import kit
from kit import still, climb, size
import ship as art

#--- The landing stage at the foot of the quay's steps, the forecastle and poop, the well decks, the hold's floor.
STAGE, FORE, WELL, HOLD = 940, 560, 620, 1120
#--- The derrick's board, sunk flush in the stage against the bow, and the ship's stem.
BOARD, STEM = 23770, 24000
#--- The hull pieces: x, drawing, walk line. The open hatch over the hold is between the waist and the deck over it; the hold's
#--- ladder comes up between that deck and the poop.
PIECES = [(STEM, 'BP203HULLBOW', FORE), (24700, 'BP204HULLFORE', WELL), (26100, 'BP205HULLMID', WELL), (27360, 'BP206DECKAFT', WELL),
          (28900, 'BP207HULLPOOP', FORE)]
HATCH, HOLD_LADDER = (27200, 27360), 28830
HOLD_SPAN = (27100, 29000)
HOUSE_X, FOREMAST, MAINMAST, DAVITS, HELM = 26150, 25400, 28100, 29660, 30180
SHIP_END = 30500


def on_deck(id_, x, deck, tex, depth=0.995, sink=4, **kw):
    """A thing standing on a deck, just behind his line, its foot a little into the planks."""
    w, h = size(tex)
    return still(id_, x, deck + sink - h, tex, Depth=depth, **kw)


def hull():
    """The pieces he walks on, the hold's floor, the hold's far wall and the open hatch's coaming."""
    out = []
    for x, tex, walk in PIECES:
        w, h = size(tex)
        if tex == 'BP207HULLPOOP':
            top = walk - art.POOP_DECK
            surface = [[2, h - 2], [2, art.POOP_DECK], [w - 70, art.POOP_DECK], [w - 70, art.PAD], [w - 2, art.PAD], [w - 2, h - 2]]
        else:
            top = walk - art.PAD
            surface = [[2, h - 2], [2, art.PAD], [w - 2, art.PAD], [w - 2, h - 2]]
        out.append({'kind': 'sloped', 'Id': 'nordstrand ' + tex[5:].lower(), 'Position': [x, top], 'Surfaces': [{'Vertices': surface}], 'TextureName': tex, 'Scale': 1,
                    'Intent': 'Sloped'})
    w, h = size('BP224HOLDFLOOR')
    out.append({'kind': 'sloped', 'Id': 'hold floor', 'Position': [HOLD_SPAN[0], HOLD - art.PAD], 'Surfaces': [{'Vertices': [[2, h - 2], [2, art.PAD], [w - 2, art.PAD], [w - 2, h - 2]]}],
                'TextureName': 'BP224HOLDFLOOR', 'Scale': 1, 'Intent': 'Sloped'})
    return out


def behind():
    """The masts, the deckhouse and the deck's things, just behind his line so the hull covers their feet; listed before the hull."""
    fx, fy = art.MASTHEAD_LIGHT['fore']
    mx, my = art.MASTHEAD_LIGHT['main']
    out = [still('the hold', 26950, WELL, 'BP225HOLD', Depth=0.995, Passable=True),
           still('the foremast', FOREMAST - 1100, WELL - 780, 'BP210FOREMAST', Depth=0.995, Glow=160, GlowStrength=0.6, GlowAt=[fx, fy]),
           still('the mainmast', MAINMAST - 500, WELL - 780, 'BP211MAINMAST', Depth=0.995, Glow=160, GlowStrength=0.6, GlowAt=[mx, my]),
           still('the deckhouse', HOUSE_X, WELL - 510, 'BP208DECKHOUSE', Depth=0.995, Glow=200, GlowStrength=0.6, GlowAt=list(art.WHEELHOUSE_LIGHT)),
           on_deck('the windlass', 24180, FORE, 'BP215WINDLASS'),
           on_deck('a ventilator forward', 24820, WELL, 'BP213VENT'),
           on_deck('a ventilator at the deckhouse', 26000, WELL, 'BP213VENT'),
           on_deck('the steam winch', 27760, WELL, 'BP214WINCH'),
           on_deck('a ventilator aft', 28620, WELL, 'BP213VENT'),
           on_deck('the davits', DAVITS, FORE, 'BP216DAVITS'),
           on_deck('the helm', HELM, FORE, 'BP217HELM'),
           still('the ensign', SHIP_END - 60, 336 - 300 + 20, 'BP218ENSIGN', Depth=0.995),
           #--- The mooring hawser from its bollard on the stage up to the hawse.
           still('the mooring', 23590, STAGE - 340, 'BP223MOORING', Depth=0.995)]
    return out


def derrick():
    """The landing stage's derrick, its board against a tub of stones, the rope ladder the sailor lets down."""
    rise = (STAGE - 2) - FORE
    return [still('the derrick', BOARD - 210, STAGE - 428, 'PR129CRANE', Passable=True),
            {'kind': 'pulley', 'Id': 'the cargo board', 'Position': [BOARD, STAGE - 2], 'Ropes': 'the ballast tub', 'Wheel': [BOARD + 80, STAGE - 368], 'Rise': rise, 'Drop': 0,
             'Speed': 200, 'RunsOn': 'crane.run', 'TextureName': 'PR130PLATFORM', 'Scale': 1, 'Intent': 'Pulley'},
            {'kind': 'pulley', 'Id': 'the ballast tub', 'Position': [BOARD - 330, STAGE - 40 - rise], 'Rise': 0, 'Drop': rise, 'Ballast': 1.6, 'TextureName': 'PR191TUB',
             'Scale': 1, 'Intent': 'Pulley'},
            climb('the rope ladder', STEM - 40, FORE - 10, STAGE, 40, 'PR194LADDER', HiddenUntil='ladder.down')]


def aboard():
    """What he does on board: the ladders, the bridge deck, the hatch, the hold and its crates, the deck crate."""
    out = [still('the bridge deck', HOUSE_X + 40, WELL - 180, 'BP209BRIDGEDECK', OneWay=True),
           climb('the bridge ladder', HOUSE_X - 4, WELL - 190, WELL, 44, 'PR194LADDER'),
           #--- Up the foremast by its rope ladder to the crosstrees, over the harbour.
           climb('the foremast ladder', FOREMAST + 22, 30, WELL - 10, 70, 'BP219RATLINE'),
           still('the crosstrees', FOREMAST - 80, 20, 'BP220CROSSTREES', OneWay=True),
           still('the hatch', HATCH[0] - 35, WELL - 26, 'PR145HATCH', Passable=True),
           #--- Battened shut: the oar pries the boards up and they go down into the hold. The scuttle aft opens only from below.
           still('the hatch cover', HATCH[0] - 5, WELL, 'BP277HATCHCOVER', BreaksOn='hatch.pried', BreaksInto='Planks'),
           still('the scuttle', HOLD_SPAN[1] - 200, WELL, 'BP278SCUTTLE', BreaksOn='scuttle.opens', BreaksInto='Vanish'),
           still('the scuttle open', HOLD_SPAN[1] - 200, WELL - 100, 'BP279SCUTTLEOPEN', Passable=True, HiddenUntil='scuttle.opens',
                 Arrives=dict(Degrees=90, About=[8, 102], Seconds=0.35)),
           #--- Only the farol finds it in the dark of the hold.
           {'kind': 'pickup', 'Id': 'the compass', 'Position': [28100, HOLD - 64], 'TextureName': 'PR088COMPASS', 'Scale': 1, 'Intent': 'Pickup', 'Item': 'compass',
            'HiddenUntil': 'hold.lit'},
           climb('the ladder', HOLD_LADDER, WELL - 10, HOLD - 360, 44, 'PR194LADDER')]
    #--- The hold's ladder stops short of the floor: a fruit crate pushed under it is the way up. Two below, which come back if broken, and a
    #--- third on deck by the hatch, which breaks if it is shoved down it.
    for i, (x, y, skin) in enumerate([(27500, HOLD, 'BP1933CRATEFRUIT'), (28400, HOLD, 'BP1934CRATEWING'), (27000, WELL, 'BP1935CRATEFRUITGREEN')]):
        out.append(kit.crate('fruit crate %d' % (i + 1), x, y - 90, skin, **({'Needed': True} if y == HOLD else {})))
    return out


def life():
    """Two sailors going aft with a lantern, pelicans on the bollard and the forecastle rail, tackle swaying in front."""
    out = [{'kind': 'creature', 'Id': 'sailors going aft', 'Species': 'Flock', 'Position': [25100, WELL - 4], 'TextureName': 'BP221SAILOR', 'Scale': 1, 'Depth': 0.97,
            'Count': 2, 'Frames': 2, 'Beats': 1.1, 'Pace': 32, 'WakesAtX': 24300, 'MinX': 25100, 'MaxX': 29400, 'Walks': True, 'Glow': 80,
            'GlowAt': list(art.SAILOR_LIGHT), 'Intent': 'Creature'},
           {'kind': 'creature', 'Id': 'pelican on the bollard', 'Species': 'Perch', 'Position': [23620, STAGE - 50], 'TextureName': 'BP179ALCATRAZ', 'Scale': 1, 'Frames': 4,
            'Startle': 200, 'Pace': 240, 'Intent': 'Creature'},
           {'kind': 'creature', 'Id': 'pelican on the rail', 'Species': 'Perch', 'Position': [24560, FORE - 58], 'TextureName': 'BP179ALCATRAZ', 'Scale': 1, 'Frames': 4,
            'Startle': 240, 'Pace': 240, 'Intent': 'Creature'}]
    w, h = size('BP222TACKLE')
    for k, x in enumerate((25050, 27850)):
        out.append(still(f'tackle in front {k}', x, WELL - 160 - h, 'BP222TACKLE', Depth=1.3, Sway=2.0, SwayPivot=[w // 2, 0], Darkness=0.45))
    return out


def rails():
    """The near rail along every deck, in front of him: on the forecastle, the well decks over the hatches too, the poop."""
    w, h = size('BP212RAIL')
    out = []
    for x0, x1, deck in ((STEM, 24700, FORE), (24700, 28900, WELL), (28900, SHIP_END - 70, FORE)):
        #--- Whole lengths, the last laid back from the end so none hangs past its deck.
        for x in list(range(x0, x1 - w, w)) + [x1 - w]:
            out.append(still(f'rail at {x}', x, deck + 6 - h, 'BP212RAIL', FrontTexture='BP212RAIL', Passable=True))
    return out


def smoke():
    """The funnel smoking, the night air taking it aft."""
    fx, fy = art.FUNNEL_TOP
    return {'Name': 'the funnel', 'Position': [HOUSE_X + fx, WELL - 510 + fy], 'Shape': 'Smoke', 'DurationMs': 5200, 'Interval': [180, 320],
            'VelocityX': [0.15, 0.4], 'VelocityY': [-0.7, -0.4], 'RotationSpeed': [-0.006, 0.006], 'Acceleration': [0.004, 0], 'FadeIn': True, 'FadeOut': True,
            'ScaleFrom': 0.4, 'ScaleTo': 1.6, 'ScaleStartMs': 300, 'Opacity': 170, 'Always': True}


def lay(level):
    """Lays the ship, the stage's derrick and the boarding, with their triggers, checkpoints, deeps and the hold's dark."""
    objs = behind() + hull() + derrick() + aboard() + life()
    level['WorldObjects'] = level['WorldObjects'] + objs + rails()
    level['Triggers'] += [dict(Position=[BOARD + 45, STAGE - 182], Size=[80, 180], OnUse='crane.run', RequiresItem='rope', Once=True, OnLacking='crane.lacking'),
                          dict(Position=[STEM + 60, FORE - 200], Size=[160, 200], OnEnter='aboard', Once=True),
                          dict(Position=[HOUSE_X + 300, WELL - 180 - 160], Size=[200, 160], OnEnter='bridge.reached', Once=True),
                          dict(Position=[HATCH[0] - 70, WELL - 180], Size=[300, 180], OnUse='hatch.pried', RequiresItem='oar', Once=True, OnLacking='lever.lacking'),
                          dict(Position=[HOLD_LADDER - 30, WELL + 20], Size=[104, 160], OnEnter='scuttle.opens', Once=True),
                          dict(Position=[HOLD_SPAN[0], HOLD - 220], Size=[HOLD_SPAN[1] - HOLD_SPAN[0], 220], OnEnter='hold.lit', RequiresItem='lantern', Once=True,
                               OnLacking='hold.dark'),
                          dict(Position=[HELM - 60, FORE - 160], Size=[220, 160], OnUse='nordstrand.sails', RequiresItem='compass', Once=True, OnLacking='helm.lacking')]
    level['Reactions'] += [dict(On='crane.lacking', Text='El tablón no sube sin soga.', TextSeconds=3.0),
                           dict(On='hatch.pried', Cue='smw_break_block', Shake=3.0),
                           dict(On='scuttle.opens', Cue='smw_thud'),
                           dict(On='bridge.reached', Text='Yo en el puente.', TextSeconds=3.5, Voice='Diary'),
                           dict(On='hold.dark', Text='Oscuro. Sin luz no se encuentra nada.', TextSeconds=3.5),
                           dict(On='helm.lacking', Text='Sin brújula no hay rumbo.', TextSeconds=3.5)]
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[23600, STAGE - 168], [STEM + 100, FORE - 168], [27800, HOLD - 168], [29200, FORE - 168]])
    level['Deeps'] += [[23100, STEM + 60], list(HOLD_SPAN)]
    level['Darks'].append([HATCH[0] + 20, HOLD_LADDER + 50, 0.8, 240, WELL + 40])
    level['Emitters'].append(smoke())
    #--- No grass in front of the ship: the near grass layers fade out as the view comes over the bow.
    level['Bare'] += [[STEM - 200, SHIP_END + 200]]
    print(len(objs), 'ship objects')
