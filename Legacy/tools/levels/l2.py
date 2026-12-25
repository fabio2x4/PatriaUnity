import os
import sys
"""Builds L2, Cabo Haitiano: from the edge of the town, through its streets at night and over the plaza, along the waterfront to the
Nordstrand at the quay, and aboard to her helm. It opens on the schooner under sail (Content/Scenes/Sailing.json), since L1 ends aboard
her. Writes PMGuanabo2x4/Content/Levels/L2.json whole.

Every x and y here is the game's. West to east:
- The edge of the town (0-1600), the first watcher's street (4000-5600), the second's (5600-7200) and Mercier's house on the quay (22400-24000):
  laid here, on the walk lines they were first built on, with the cart in the second street and the page on Mercier's roof. Their
  ground is in pen since 2026-11-15 (plans L2_edge, L2_first, L2_quay; the second street's is l2_church.py's).
- The plane he walks is deep all through the town (plane.py, l2_town.PLANE): what stands behind it stands back from its far edge,
  and the backdrop's land layers are drawn higher by as much.
- The square (7200-8800 and on to the front at 9475), where the second street opens out before the church: its ground l2_church.py's,
  its houses, people and pigeons l2_square.py's. Everything from the church front east moved 1600 east for it on 2026-11-20.
- The church (8800-20000), the old colonial church across the square, boarded up: l2_church.py. Everything east of it moved 8000 east
  for it on 2026-11-14.
- The plaza (1600-4000) and the waterfront (20000-22400), and the dressing of the whole town: l2_town.py.
- The landing stage, the derrick and the Nordstrand (from 23100): l2_ship.py.
Run tools/levels/props.py first if a stand-in prop changed.
"""
import json

from PIL import Image

import kit
import seam
import plane
import l2_town as town
import l2_ship as ship
import l2_church as church
import l2_square as square
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

#--- The town's streets as first laid: x0, name stem, ground word, note, walk line, bottom. The second's (CC) is l2_church.py's.
WALK = kit.Walk([
    (0, 'CA', 'EARTH', 'Cabo Haitiano at night: the edge of the town.', [(0, 660), (800, 656), (1600, 660)], 1100),
    (4000, 'CB', 'EARTH', "Cabo Haitiano: the first watcher's street.", [(0, 660), (1600, 660)], 1100),
    (5600, 'CC', 'EARTH', "Cabo Haitiano: the second watcher's street.", [(0, 660), (800, 664), (1600, 660)], 1100),
    # Deep enough for the landing stage, where the view sinks.
    (22400, 'CD', 'EARTH', "Cabo Haitiano: Mercier's house, the quay and its steps down to the landing stage at the Nordstrand's bow.",
     [(0, 660), (740, 658), (1020, 940), (1600, 940)], 1320),
])
#--- The streets' ground in pen on the plane: row stem, plan, first BP number, Id, ruts along it.
PEN = [('CA', 'L2_edge', 828, 'the edge of town ground', True), ('CB', 'L2_first', 831, 'the first street ground', True),
       ('CD', 'L2_quay', 834, "mercier's quay ground", False)]
#--- The tall palm and the tree: x, scale; the trunk's foot in the picture, px from its left (the tree's taken from the right, flipped).
PALM, PALM_FOOT = (460, 0.8), 112
TREE, TREE_FOOT = (21950, 0.75), 368
#--- Where he stands on the edge of the town's ground.
START = [100, 492]
#--- The boarded gate (tools/ballpen/gate.py, BP692-BP695) was taken out on 2026-11-13, to come back once it is fixed.


def behind():
    """His last palm on the road, a tall one between the chapel and the galerie (Fabio, 2026-11-19), listed first so the ground covers its roots."""
    w, h = Image.open(pictures.place('Palm02.png')).size
    return [kit.still('palm on the road 6', PALM[0], round(WALK(PALM[0] + PALM_FOOT * PALM[1])) - h * PALM[1] + 12, 'Palm02', Scale=PALM[1], Passable=True)]


def waterfront_tree(level):
    """His round 6 tree on the waterfront west of Mercier's house (Fabio, 2026-11-19), first in the list so the house and the quay cover it."""
    w, h = Image.open(pictures.place('Tree01.png')).size
    x, s = TREE
    foot = x + (w - TREE_FOOT) * s
    level['WorldObjects'].insert(0, kit.still('cabo waterfront tree', x, round(kit.Place(level).ground(foot)) - h * s + 8, 'Tree01', Scale=s, Passable=True, FlipX=True))


def streets():
    """The town's streets as first built: a chapel at the edge of the town, then the Cap's French houses, no two alike side by side
    (Fabio, 2026-10-29: identical churches next to each other), the doorways, the cart and the watchers, then Mercier's house on the quay."""
    still, pickup, ground = kit.still, kit.pickup, WALK
    out = []
    for x, tex in [(100, 'BP016CHAPEL'), (700, 'BP198GALERIE'), (1300, 'BP201CASE'), (4250, 'BP199BALCON'), (4700, 'BP200MAGASIN'),
                   (5280, 'BP202MAISON'), (5800, 'BP198GALERIEB'), (6400, 'BP201CASEB')]:
        w, h = kit.size(tex)
        out.append(still('house at %d' % x, x, round(ground(x + w / 2)) - h + 2, tex, Passable=True))
    # The first street is crossed doorway to doorway; the second has two, apart, and a sugar cart on wheels to push between them as
    # cover. A short push at a walk (Fabio, 2026-10-29: pushing it was too long): 1160px at 60px/s became about 560 at 96.
    for x in [4200, 4630, 4910, 5370, 5760, 6440]:
        out.append(still('doorway at %d' % x, x, round(ground(x + 48)) - 174, 'BP018DOORWAY', Passable=True, Hides=True))
    out.append(dict(kind='pushable', Id='the sugar cart', Position=[5880, round(ground(5960)) - 180], TextureName='PR190CART', Scale=1, Intent='Pushable', Weight=1.0, Hides=True,
                    Wheel='BP1918CARTWHEEL', WheelAt=[52, 156, 112, 156]))
    # Loose stones at the edge of the town, out of the first watcher's light: one thrown past him turns him to look.
    out.append(pickup('stones at the edge of town', 1350, round(ground(1405)) - 46, 'BP006STONEPILE', Stone=True, Endless=True))
    out.append(dict(kind='creature', Id='first watcher', Species='Watcher', Intent='Creature', Position=[4700, 660], MinX=4250, MaxX=5450, WakeSignal='seen.first', Damage=10,
                    TextureName='SS002KL', Scale=1.3))
    out.append(dict(kind='creature', Id='second watcher', Species='Watcher', Intent='Creature', Position=[6200, 660], MinX=5750, MaxX=6580, WakeSignal='seen.second', Damage=10,
                    TextureName='SS002KL', Scale=1.3))
    # Mercier's house: the jolongo at the door, Lola on the balcony, a page on the roof.
    out += [still("mercier's house", 22500, 180, 'BP017HOUSEMERCIER', Passable=True),
            still("mercier's door open", 22683, 487, 'BP1922MERCIEROPEN', Passable=True, HiddenUntil='mercier.opens', Arrives=dict(Stretch=[0.05, 1], About=[82, 172], Seconds=0.45)),
            still("mercier's balcony", 22520, 380, 'PR138BALCONYTOP', OneWay=True),
            still("mercier's roof", 22500, 186, 'PR139ROOFTOP', OneWay=True),
            still('lola', 22660, 232, 'PR137LOLA', Passable=True),
            kit.climb('the trellis', 22460, 370, 660, 60, 'PR025VINE'),
            kit.climb('the drainpipe', 22540, 176, 382, 40, 'BP022DRAINPIPE'),
            # Mercier opens to his knock (Fabio, 2026-11-03: nothing asks for the Manifesto now). Lola brings the jolongo, the farol inside it.
            pickup('the jolongo', 22580, 594, 'PR084JOLONGO', Item='backpack', HiddenUntil='mercier.opens'),
            # The only lit door on the waterfront (Fabio, 2026-10-31: impossible to figure out): a farol on the wall between his two doors.
            still('the farol by the door', 22622, 482, 'PR087LANTERN', Passable=True, Glow=220, GlowStrength=0.9, GlowAt=[32, 36]),
            # The roof's crate, pushed off, breaks on the quay with the page in it.
            kit.crate('roof crate', 22780, 186 - 88, 'BP1932CRATEFACE', holds='roof crate.open'),
            pickup('roof page', 23040, 600, 'PR091PAGE', Page='departure', HiddenUntil='roof crate.open'),
            # Barrels at the head of the steps down to the landing stage.
            still('barrels on the quay', 22990, round(ground(23055)) - 114, 'PR136BARRELS', Passable=True, Hides=True)]
    return out


def pen_ground():
    """The edge of the town, the first street and Mercier's quay in pen on the plane, each on its row's walk line; returns the plans."""
    rows = {r[1]: r for r in WALK.rows}
    out = []
    for stem, name, n, id_, ruts in PEN:
        x0, _, word, note, line, bottom = rows[stem]
        line = town.PLANE.walk_line(x0, [list(v) for v in line])
        p = dict(Stem=stem, Word=word, Id=id_, Note='L2, ' + note, Line=line, Paper='ocre', Tread={'Paper': 'ocre'}, Bottom=bottom,
                 TreadDepth=town.PLANE.depth_in(x0, 1600, line), TreadOp={'Ruts': [0.3, 0.66], 'Clods': 6} if ruts else {'Clods': 8})
        path = kit.plan(name)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(X=x0, N=n, Width=1600, Pieces=[p]), f, ensure_ascii=False, indent=2)
            f.write('\n')
        out.append(path)
    return out


def main():
    level = kit.level(
        **seam.SETTINGS, LevelContentLocation=seam.FOLDERS['L2'], LevelName='Cabo Haitiano',
        Chapter=dict(Place='Cabo Haitiano', Date='6 de abril de 1895', SignatureInk='ocre', CardSeconds=4.0, CombatEnabled=True, Opening='Sailing',
                     Carries=['map', 'oar', 'rope'], Next='L3'),
        PlayerStart=START,
        Checkpoints=[[x, WALK.stand(x)] for x in (400, 5500, 7100)],
        Triggers=[
            dict(Position=[22530, 500], Size=[260, 160], OnUse='mercier.opens', Verb='knock', Once=True),
            # Lola calls down from the balcony as he comes along the quay, so he knows which door to knock at.
            dict(Position=[22400, 500], Size=[100, 160], OnEnter='lola.calls', Until='mercier.opens', Once=True),
        ],
        Reactions=[
            dict(On='crane.run', Cue='smw_thud'),
            dict(On='lever.lacking', Text='Hace falta una palanca.', TextSeconds=3.0),
            dict(On='lola.calls', Text='Lola, desde el balcón: «Mercier lo espera. Toque a la puerta del farol.»', TextSeconds=4.5),
            dict(On='mercier.opens', Cue='smw_thud', Text='Mercier abre la puerta.', TextSeconds=2.5, Voice='Narration'),
            dict(On='taken.the jolongo', Delay=2.0, GrantItem='lantern'),
            dict(On='crane.run', Delay=6.0, Publish='ladder.down', Remember=True),
            dict(On='aboard', Text='Nos embarcamos.', TextSeconds=4.5, Voice='Diary'),
            dict(On='seen.first', Cue='Growl07'),
            dict(On='seen.second', Cue='Growl07'),
            #--- The diary's 10 April: "Salimos del Cabo." The boat is lowered in the crossing's film, not here (Fabio, 2026-11-11).
            dict(On='nordstrand.sails', Fade=2.0, FadeHold=3.0, Text='Salimos del Cabo.', TextSeconds=5.0, Voice='Diary'),
            dict(On='nordstrand.sails', Delay=3.5, EndsChapter=True),
        ],
        BackGroundList=seam.backdrop(),
        WorldObjects=streets(),
    )
    treads = kit.ground(level, pen_ground(), 1110)
    level['WorldObjects'] = behind() + level['WorldObjects'] + treads
    town.lay(level)
    church.lay(level)
    square.lay(level)
    ship.lay(level)
    waterfront_tree(level)
    #--- Behind the plane, a house, a lamp or the procession stands back from its far edge; the land layers behind drawn higher by as much.
    #--- The harbour's water runs on behind the ship, whose decks are not on the plane yet: it stays whole.
    town.PLANE.stand_back([o for o in level['WorldObjects'] if not o['Id'].startswith('cabo harbour')], 0, ship.STEM - 400)
    level['BackGroundList'] = plane.lifted(level['BackGroundList'])
    kit.write(level, 'L2')


main()
