"""Montecristi's wharf, L1's end (2026-11-11), from AT, W long, after l1_mill.py (2026-11-21; after l1_garita.py before it).

Fabio, 2026-11-11: the six left Montecristi on the schooner, so "he should end in the schooner by pressing E when near to it", and the
way on is the schooner sailing; the Nordstrand and the boat belong to L2 and the crossing. Past the chapter's gates (l1.py):
- The road comes down to the shore at night, a lamp lit on it.
- The wharf on its piles out over the sea, barrels at its head, a pelican on a bollard. Its deck is a ledge, so the sea lies under it;
  dropped through, he is carried back to the beach.
- The bay behind (0.6), so she lies on the sea and not against the dry hills.
- The Brothers moored at its end, solid: nothing is past her. A at her side boards her and ends the chapter, with the oar and the rope
  in the jolongo; without them a line says which is missing and where it was left (Fabio, 2026-11-21). L2 opens on her under sail
  (Content/Scenes/Sailing.json).
The art is tools/ballpen/harbor.py's; the ground is art/ballpen/plans/L1_harbor.json.
"""
import json

import kit
from kit import still, creature, size
import harbor as art
import town
import l1_mill as mill

PLAN = kit.plan('L1_harbor')

AT, W = mill.AT + mill.W, 3600
#--- The wharf's west end and its deck; the sea's surface under it; where the schooner's picture begins.
WHARF_X, DECK = AT + 1240, 662
SURFACE = 678
SCHOONER_X = WHARF_X + art.WHARF[0] + 10
#--- Where the sea meets the beach, a little into the sand, and the bed it lies on.
SEA_X, BED = AT + 1656, 900
#--- The bay's horizon in the world, and its west end: at 0.6 it comes into view as the wharf does.
HORIZON, BAY_X = 548, AT + 1200


def shore(p):
    """The road down to the shore: a lamp, canas and a cardón behind, a maguey in front."""
    return [p.behind('wharf lamp', AT + 700, 'BP174LAMP', 0.99, Glow=190, GlowStrength=0.75, GlowAt=list(town.LAMP_LIGHT)),
            p.behind('wharf cana 0', AT + 220, 'BP246CANA', 0.86, True),
            p.behind('wharf cardon', AT + 520, 'BP241CARDON', 0.95),
            p.behind('wharf cana 1', AT + 980, 'BP246CANA', 0.84),
            p.front('wharf maguey', AT + 380, 'BP245MAGUEY', 1.3, 0.8, 760)]


def wharf():
    """The wharf, the things on it, the schooner at its end and the sea under both."""
    ww, wh = art.WHARF
    bw, bh = size('PR136BARRELS')
    lw, lh = size('BP174LAMP')
    return [still('the bay', BAY_X, HORIZON - art.BAY_HORIZON, 'BP618BAY', Depth=0.6),
            still('the wharf', WHARF_X, DECK - art.WHARF_DECK, 'BP606WHARF', Passable=True),
            still('the wharf deck', WHARF_X, DECK, 'BP617WHARFTOP', OneWay=True),
            still('barrels on the wharf', WHARF_X + 90, DECK + 4 - bh, 'PR136BARRELS', Passable=True),
            still('lamp on the wharf', WHARF_X + 420, DECK + 4 - lh, 'BP174LAMP', Passable=True, Glow=190, GlowStrength=0.75, GlowAt=list(town.LAMP_LIGHT)),
            creature('pelican on the wharf', 'Perch', WHARF_X + ww - 320, DECK - 38 - 50, 'BP179ALCATRAZ', Frames=4, Startle=220, Pace=240),
            #--- Solid, sails and all: the wharf ends against her and nothing is past her.
            still('the brothers', SCHOONER_X, SURFACE - art.WATERLINE, 'BP607BROTHERS', Glow=150, GlowStrength=0.7, GlowAt=list(art.SCHOONER_LIGHT)),
            {'kind': 'water', 'Id': 'the sea at the wharf', 'Position': [SEA_X, SURFACE], 'Size': [AT + W + 600 - SEA_X, BED - SURFACE + 20], 'Look': 'Clear', 'Hue': 'Blue', 'Shore': True, 'Bed': True,
             'Current': 24, 'DriftTo': SEA_X + 30, 'Buoyancy': 4700, 'Swell': 4, 'Face': 30, 'Reflect': 0.8, 'Foam': 0.35, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}]


def lay(level):
    """Lays the shore's ground, the wharf and the schooner, and the chapter's end at her side."""
    #--- The plan's pieces lie from its X, which follows the stretch before it.
    plan = json.load(open(PLAN, encoding='utf-8'))
    assert plan['X'] == AT, 'L1_harbor.json starts at %d, the wharf at %d' % (plan['X'], AT)
    treads = kit.ground(level, [PLAN], 1200)
    p = kit.Place(level)
    objs = shore(p) + wharf()
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    level['Triggers'] += [dict(Position=[WHARF_X + 40, DECK - 200], Size=[120, 200], OnEnter='wharf.reached', Once=True),
                          dict(Position=[SCHOONER_X - 240, DECK - 200], Size=[240, 200], OnUse='brothers.boarded', Once=True, RequiresItem='oar,rope',
                               OnLacking='brothers.lacks')]
    level['Reactions'] += [dict(On='wharf.reached', Text='La goleta Brothers espera en el muelle.', TextSeconds=3.5, Voice='Narration'),
                           dict(On='brothers.boarded', Fade=2.0, FadeHold=2.0, Text='Nos hacemos a la mar.', TextSeconds=4.0, Voice='Diary'),
                           dict(On='brothers.boarded', Delay=2.5, EndsChapter=True)]
    #--- Without the oar or the rope she does not sail: a line says what is missing, both left at the fisherman's hut.
    for lacks, line in (('oar', 'Falta el remo: quedó en la choza del pescador.'), ('rope', 'Falta la soga: quedó en la choza del pescador.'),
                        ('oar.rope', 'Faltan el remo y la soga: quedaron en la choza del pescador.')):
        level['Reactions'].append(dict(On='brothers.lacks.' + lacks, Text=line, TextSeconds=3.5))
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[AT + 600, int(p.ground(AT + 600)) - 168]])
    #--- The view may sink over the sea, for a man dropped through the deck.
    level['Deeps'].append([SEA_X - 40, SCHOONER_X])
    #--- No grass in front of the wharf and the sea.
    level['Bare'].append([WHARF_X + 200, AT + W + 600])
    print(len(objs), 'harbor objects')
