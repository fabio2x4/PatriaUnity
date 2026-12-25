"""The Yaque's mouth in L1 (PATRIA 3.4c, milestone 2), Limbo's log (Fabio, 2026-10-29), between Montecristi's shore and the coast road.

The banks in pen (art/ballpen/plans/L1_river.json), the shallows he wades and the channel too deep to wade and too wide to jump, which carries
him back to the shallows; the log on the near bank, the mangrove and its roots over the channel.
"""
import json

import kit

PLAN = kit.plan('L1_river')
#--- The water's surface, the shallows, the channel and its bed, the cut bank's top.
SURFACE = 668
SHALLOWS = (8620, 8860)
CHANNEL = (8860, 9284)
CHANNEL_BED = 880
FAR_TOP = 518
#--- The near bank where the log lies.
BANK = 656


def lay(level):
    pieces = kit.terrain.build(json.load(open(PLAN, encoding='utf-8')), bottom=1100)
    objects, front = [], []
    # The mangrove first, so the far bank covers its foot.
    objects.append(dict(kind='still', Id='the mangrove', Position=[9136, FAR_TOP - 470], TextureName='BP024MANGROVE', Scale=1, Intent='Still', Passable=True))
    # Its roots, out of its foot into the bank and arching west over the channel into the shallows (tools/ballpen/mangrove.py); the
    # climbable's picture is the part of them in its box, so what he hangs from grows out of the tree.
    objects.append(dict(kind='still', Id='the mangrove roots arching', Position=[8740, 330], TextureName='BP873MANGROVEARCH', Scale=1, Intent='Still', Passable=True))
    for p in pieces:
        ground, far, near = p['level']
        objects.append(ground)
        front += [far, near]
    objects.append(dict(kind='water', Id='the shallows of the yaque', Position=[SHALLOWS[0], SURFACE], Size=[SHALLOWS[1] - SHALLOWS[0], 40], Look='Clear', Hue='Blue', Shore=True, Wade=True,
                        Face=18, TextureName='GR019', Scale=1, Intent='Water'))
    objects.append(dict(kind='water', Id='the yaque', Position=[CHANNEL[0], SURFACE], Size=[CHANNEL[1] - CHANNEL[0], CHANNEL_BED - SURFACE], Bed=True, Look='Clear', Hue='Blue', Shore=True,
                        Current=22, DriftTo=SHALLOWS[1] - 50, Buoyancy=4700, Face=30, Reflect=0.75, Foam=0.35,
                        TextureName='GR019', Scale=1, Intent='Water'))
    # Pushed in, the log floats, the current lays it against the cut bank, and it is a bridge; jumped on as it goes, it is ridden. Wet bark: his feet hold less on it.
    objects.append(dict(kind='pushable', Id='the log', Position=[8300, BANK - 92], TextureName='BP023LOG', Scale=1, Intent='Pushable',
                        Floats=True, Weight=1.5, Steers=False, Grip=0.4))
    # The harder way: the mangrove's roots over the channel, hand over hand, taken by a jump from the bank's lip.
    objects.append(dict(kind='climbable', Id='the mangrove roots', Position=[8800, FAR_TOP - 163], Size=[520, 150], Wide=True, TextureName='BP025ROOTS', Scale=1, Intent='Climbable'))
    # Out of the channel: the roots down the far bank's face, hand over hand from the water to its top (tools/ballpen/mangrove.py BANK_CLIMB).
    objects.append(dict(kind='climbable', Id='the bank roots', Position=[9240, 512], Size=[64, 200], TextureName='BP1882BANKROOTS', Scale=1, Intent='Climbable'))
    # Flies over the still water: they hang about him and never bite.
    objects.append(dict(kind='creature', Id='flies over the river', Species='Swarm', Intent='Creature', Position=[8900, SURFACE - 40], MinX=8500, MaxX=9300, Harmless=True))
    level['WorldObjects'] = objects + level['WorldObjects'] + front
    level['Checkpoints'].append([8100, BANK - 168])
    # The view may sink over the river, so wading in it or carried back by it the water is seen and not only the grass.
    level['Deeps'].append([SHALLOWS[0] - 40, CHANNEL[1] + 20])
