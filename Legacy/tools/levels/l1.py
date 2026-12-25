"""Builds L1, Montecristi: from Gómez's yard down to the shore, over the Yaque's mouth, along the coast road and through the forest,
over the loma and past the garita down to the wharf, where the schooner waits and the chapter ends. Writes PMGuanabo2x4/Content/Levels/L1.json whole.

Every x and y here is the game's. West to east:
- Gómez's yard (0-1600), then the batey and the corral (1600-4800) and the town and shore (4800-8000): l1_montecristi.py.
- The Yaque's mouth (8000-10400): l1_river.py.
- The coast road (10400-15200): laid here, on the stand-in ground pieces it was first built on, with the boulder the oar pries over, the
  the arroyo (the liana or the crate) and the fisherman's hut with the oar and the rope.
- The woods, the deadfall and the forest (15200-20400): l1_forest.py. La loma (20400-23400): l1_loma.py. The garita (23400-26400): l1_garita.py.
- No gates on the road (Fabio, 2026-11-21): nothing puts him back for anything, and the map is carried from the start. The oar and the rope are asked for
  only at the schooner (l1_harbor.py).
- The Spider Grinding Machine (26400-28800): l1_mill.py, his orange head as a machine that takes in spiders and lets out balls.
- The wharf and the Brothers (28800-32400): l1_harbor.py. E at her side ends the chapter.
Its puzzles are physical, each with more than one way through (Fabio, 2026-10-25: "think more like Trine 2").
Run tools/levels/props.py first if a stand-in prop changed.
"""
import kit
import seam
import l1_river as river
import l1_montecristi as montecristi
import l1_forest as forest
import l1_loma as loma
import l1_garita as garita
import l1_mill as mill
import l1_harbor as harbor
import gomez_house as house

#--- The stand-in pieces from the shore to the forest: x0, name stem, ground word, note, walk line, bottom; Montecristi's are under its own ground.
WALK = kit.Walk([
    (0, 'MA', 'SAND', "Montecristi: Gómez's house and the street down from it.", [(0, 640), (400, 644), (800, 636), (1200, 640), (1600, 642)], 1100),
    (4800, 'MB', 'SAND', 'Montecristi: the town.', [(0, 642), (500, 630), (1000, 620), (1600, 626)], 1100),
    (6400, 'MC', 'SAND', 'Montecristi: down to the shore.', [(0, 626), (600, 640), (1100, 650), (1600, 648)], 1100),
    (10400, 'RA', 'SAND', 'The coast road west from Montecristi, along the shore.', [(0, 648), (500, 660), (1000, 666), (1600, 660)], 1100),
    (12000, 'RB', 'EARTH', 'The road inland a while, across a dry arroyo.', [(0, 660), (400, 640), (560, 631), (566, 960), (966, 960), (972, 626), (1300, 630), (1600, 640)], 1100),
    (13600, 'RC', 'EARTH', 'The road on to Cabo Haitiano, as the light goes.', [(0, 640), (600, 650), (1100, 660), (1600, 660)], 1100),
])
#--- His palms on the road, west to east, each a different one (Fabio, 2026-12-11); none taller than L2's road palm.
ROAD_PALMS = [(5900, 'Palm03'), (7700, 'Palm05'), (11750, 'Palm02'), (12950, 'Palm06'), (14300, 'Palm04')]
PALM_TALL = 624
#--- The night runs on past the wharf as far past END as it did before the mill was put in before it.
NIGHT_TO = seam.END + seam.RUN_ON + mill.W
#--- Where he starts: at the foot of the steps, before the door.
START = round(house.LENS.world(-16, 0, (house.DOOR[0] + house.DOOR[1]) / 2)[0]) - 20


def behind():
    """Listed before the ground so it covers their roots: his palms on the road, the Brothers off the shore, the arroyo's far bank, its ceiba."""
    still, ground = kit.still, WALK
    objects = []
    #--- Stood by the trunk's own foot (kit.palm_foot), a little into the tread, so the grass strokes under it lie on the road.
    for i, (x, tex) in enumerate(ROAD_PALMS):
        kw = dict(FlipX=True) if i % 2 else {}
        s = min(0.88, round(PALM_TALL / kit.size(tex)[1], 2))
        fx, fy = kit.palm_foot(tex, i % 2 == 1)
        objects.append(still('palm on the road %d' % (i + 1), x, round(ground(x + fx * s)) + 6 - round(fy * s), tex, Scale=s, Passable=True, **kw))
    # The Brothers stood here, sails behind the road (PR124SCHOONER at 7250, 438, Scale 0.62, Depth 0.8): out since the 2026-11-11 sweep, since
    # the backdrop is dry land all the way and her sails read as tents on it. She comes back when there is sea to stand her on.
    objects.append(still('the far bank', 12558, 686, 'BP601ARROYOBACK', Depth=0.995, Fade=0.45))
    # The ceiba over the arroyo, ahead of the ground so the bank covers its roots.
    objects.append(still('the ceiba', 12340, round(ground(12400)) + 12 - 520, 'BP600ARROYOCEIBA', Passable=True))
    return objects


def town():
    """The stones in the street below Gómez's house; two houses on the way down to the shore."""
    pickup, ground = kit.pickup, WALK
    return [
        # Loose stones in the street below, so a stone is in his hand from the first minute.
        pickup('stones in the street', 1000, round(ground(1055)) - 46, 'BP006STONEPILE', Stone=True, Endless=True),
        kit.still('a house', 5200, round(ground(5430)) - 300, 'BP257BOHIOB', Passable=True),
        kit.still('another house', 6700, round(ground(6910)) - 300, 'BP019HOUSEMC', Passable=True, FlipX=True)]


def gomez_house():
    """Gómez's house through the church's lens (Fabio, 2026-12-15), listed after the treads so its plinth and steps stand on the path.
    Martí comes out of it alone: Gómez and the family stay inside by the lamp, two horses wait saddled at its east end."""
    still, ground = kit.still, WALK
    return [
        still("gomez's house", house.AT[0], house.AT[1], house.NAME, Passable=True),
        kit.creature('the bay waiting', 'Animal', 1000, round(ground(1000)) - 20, 'BP942HORSEBODY', Back=20, Saddled=True,
                     Startle=-1, MinX=980, MaxX=1030, FlipX=True),
        kit.creature('the black waiting', 'Animal', 1190, round(ground(1190)) - 20, 'BP943HORSEBBODY', Back=20, Saddled=True,
                     Startle=-1, MinX=1170, MaxX=1220, FlipX=True)]


def shore():
    """The boulder on the beach the oar pries over, the page under it; the arroyo; the fisherman's hut."""
    still, pickup, ground = kit.still, kit.pickup, WALK
    objects = []
    # Too heavy by hand: the oar, found leaning on the fisherman's hut further on, pries it over, so the page under it is a walk back west.
    objects.append(dict(kind='sloped', Id='the shore boulder', Position=[7500, round(ground(7620)) - 172], Surfaces=[dict(Vertices=[[16, 178], [24, 110], [60, 60], [110, 36], [150, 34], [196, 58], [220, 110], [226, 178]])],
                        TextureName='BP007BOULDER', Scale=1, Intent='Sloped', BreaksOn='boulder.pried', BreaksInto='Vanish'))
    # It rolls away from him, east or west by the side he pries from, so it never comes down where he stands.
    rolled = [[14, 148], [22, 98], [56, 58], [112, 40], [176, 44], [230, 74], [254, 112], [256, 148]]
    for i, x, signal in [('east', 7620, 'boulder.rolls.east'), ('west', 7300, 'boulder.rolls.west')]:
        objects.append(dict(kind='sloped', Id='the shore boulder rolled ' + i, Position=[x, round(ground(x + 135)) - 142], Surfaces=[dict(Vertices=rolled)],
                            TextureName='BP008BOULDERROLLED', Scale=1, Intent='Sloped', HiddenUntil=signal,
                            Arrives=dict(From=[-135, 0] if i == 'east' else [185, 0], Degrees=-77 if i == 'east' else 100, Seconds=0.8, Was='BP007BOULDER', Grounded=True, Dust=True)))
    objects.append(pickup('the sea page', 7560, round(ground(7584)) - 56, 'PR091PAGE', Page='sea-sang', HiddenUntil='boulder.pried'))
    # The bees that hung over 10650-11150 are out (Fabio, 2026-11-20: too near the flies over the river); Swarm keeps them for later.
    # The arroyo: swing over on the liana, or go down and push the crate to a bank to climb out either side.
    objects.append(dict(kind='rope', Id='the liana', Pivot=[12800, 266], Length=200, Angle=0, TextureName='BP310CEIBALIANA', Scale=0.5, Intent='Rope'))
    objects.append(kit.crate('crate in the arroyo', 12720, 960 - 90, 'BP1930CRATEHOSES', Needed=True))
    objects.append(still("a fisherman's hut", 13200, round(ground(13330)) - 198, 'BP020HUT', Passable=True))
    objects.append(pickup('the rope', 13480, round(ground(13512)) - 62, 'PR086ROPE', Item='rope'))
    objects.append(pickup('the oar', 13230, round(ground(13250)) - 176, 'BP014OAR', Item='oar'))
    return objects


def night_moods():
    """The night's mood from the loma on, lifted off the Spider Grinding Machine: its grey eases out as the view comes to the head and
    back in past it, while a span of the night's own vignette and motes at whole colour runs across the gap, so only the grey changes."""
    a, b = mill.VIVID
    fall = seam.NIGHT_MOOD[0]
    whole = [a - 2 * fall, b + 2 * fall, fall, 1.0] + seam.NIGHT_MOOD[2:]
    return [seam.mood(loma.MOON_FROM, a), whole, seam.mood(b, NIGHT_TO)]


def clear(level):
    """No haze in this chapter (Fabio, 2026-11-06): no layer or prop washed toward the paper, no mist bands, no night haze span, and
    no shared cloud layer, whose soft clouds the haze used to sink into the pen sky."""
    level['BackGroundList'] = [l for l in level['BackGroundList'] if not l['TexturesNames'][0].startswith('LayerCld')]
    for layer in level['BackGroundList']:
        layer['Fade'] = 0.0
    level['WorldObjects'] = [o for o in level['WorldObjects'] if o['kind'] != 'mist']
    for o in level['WorldObjects']:
        if o['kind'] == 'still' and ('Depth' in o or 'Fade' in o):
            o['Fade'] = 0.0
    level['Hazes'] = []


def main():
    assert garita.AT + garita.W == seam.END
    pieces, treads, sheet = WALK.lay(150)
    level = kit.level(
        **seam.SETTINGS, LevelContentLocation=seam.FOLDERS['L1'], LevelName='Montecristi',
        Chapter=dict(Place='Montecristi', Date='1 de abril de 1895', SignatureInk='ocre', CardSeconds=4.0, CombatEnabled=True, Next='L2',
                     # The map is his from the start, to look at any time (Fabio, 2026-11-21); nothing in the chapter hands it to him.
                     Carries=['map']),
        # Its plants bend in the wind (Content/Breeze.json; Fabio, 2026-12-15).
        Breeze=True,
        # Out of the door and down the steps (gomez_house.py's door): he leaves on his own.
        PlayerStart=[START, WALK.stand(START)],
        Checkpoints=[[x, WALK.stand(x)] for x in (5800, 10600, 13200)],
        Deeps=[[12500, 13050]],
        # The town's night over the loma (seam.py); the night sky itself comes on in the backdrop.
        Moods=night_moods(),
        Hazes=[seam.haze(loma.MOON_FROM, NIGHT_TO)],
        Triggers=[
            dict(Position=[7380, 450], Size=[140, 200], OnUse='boulder.rolls.east', Heave=0.7, HeaveAt='the shore boulder', RequiresItem='oar', Until='boulder.pried', Once=True, OnLacking='lever.lacking'),
            dict(Position=[7720, 450], Size=[140, 200], OnUse='boulder.rolls.west', Heave=0.7, HeaveAt='the shore boulder', RequiresItem='oar', Until='boulder.pried', Once=True, OnLacking='lever.lacking'),
        ],
        Reactions=[
            dict(On='boulder.rolls.east', Publish='boulder.pried'),
            dict(On='boulder.rolls.west', Publish='boulder.pried'),
            dict(On='boulder.pried', Cue='smw_thud', Shake=4.0),
            dict(On='lever.lacking', Text='Hace falta una palanca.', TextSeconds=3.0),
        ],
        BackGroundList=seam.backdrop(loma.NIGHT, NIGHT_TO),
        WorldObjects=behind() + pieces + town() + shore() + treads + gomez_house(),
    )
    river.lay(level)
    montecristi.lay(level)
    forest.lay(level)
    loma.lay(level)
    garita.lay(level)
    mill.lay(level)
    harbor.lay(level)
    #--- His mechanical flower (Succulent01, round 4, 600 high) at its full size, once by the coast road (a second before the woods was
    #--- too near it, Fabio 2026-11-20).
    place = kit.Place(level)
    level['WorldObjects'] += [place.behind('succulent on the road', 11300, 'Succulent01', 0.95, True)]
    clear(level)
    kit.write(level, 'L1')
    kit.register(sheet)


main()
