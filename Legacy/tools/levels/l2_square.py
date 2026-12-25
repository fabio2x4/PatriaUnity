"""The square before L2's old church (Fabio, 2026-11-20): "Most churches are located at a somewhat large square ... let's make that a
bit longer ... and add to the newly enlarged square pigeons, people conversing."

The street opens out into it over 7250-7750 and it runs deep (l2_town.COURT) the 1600 on to the church front, which moved 1600 east
for it with everything past it. Its ground and flags are l2_church.py's (plan L2_square, and the church's first piece). Laid here:
- houses round it behind the plane, a palm at its back, lamps;
- two groups of townspeople talking (the Gathering creature: cut-out rigs from tools/ballpen/square.py, each moving on its own clocks);
- a flock of pigeons on the flags (the Pigeons creature), kept west of 8750 so none shows from inside the church's west door.
"""
from PIL import Image

import kit
from kit import still
import l2_town as town

G = 660
#--- The houses round the square, behind the plane: x, drawing, flipped.
HOUSES = [(7380, 'BP200MAGASIN', False), (7975, 'BP199BALCON', True), (8410, 'BP198GALERIE', True)]
#--- A royal palm at the square's back, its trunk's foot on the plane's far edge.
PALM = (7600, 0.8)
PALM_TEX = 'Palm05'
#--- Its lamps: by each group, the light on them.
LAMPS = (7700, 8620)
#--- The people: where each group's middle stands, and each one's rig, place from it (x, how far back on the plane) and facing. Printed at
#--- SCALE, so they stand as tall as he does (his body about 137 seen, theirs drawn 330).
SCALE = 0.42
GROUPS = [
    ('square talk merchants', 7860, [('BP865MERCHANT', -38, -60, False), ('BP866CLERK', 38, -66, True)]),
    ('square talk market', 8460, [('BP867VENDOR', -58, -44, False), ('BP868WOMAN', 10, -50, True), ('BP869OLDMAN', 66, -92, True)]),
]
#--- The pigeons: the ground they keep to [x, y, w, h], each bird's plumage and place from (8150, his line).
PIGEON_AREA = [7650, 500, 1100, 205]
PIGEON_SCALE = 0.34
PIGEONS = [('BP860PALOMA', -130, -70), ('BP862PALOMA', -95, -28), ('BP860PALOMA', -50, -110), ('BP863PALOMA', -10, -55), ('BP861PALOMA', 35, -8),
           ('BP860PALOMA', 70, -85), ('BP862PALOMA', 115, -40), ('BP863PALOMA', 160, 15), ('BP860PALOMA', 205, -65)]


def lay(level):
    t = town.Town(level)
    out = [t.behind(f'square house {k}', x, tex, 0.8, flip) for k, (x, tex, flip) in enumerate(HOUSES)]
    for k, x in enumerate(LAMPS):
        lamp = t.lamp(k, x)
        lamp['Id'] = f'square lamp {k}'
        out.append(lamp)
    #--- The palm stands on the plane at its back, listed before the people so they are drawn over it nowhere: none stands near it.
    x, s = PALM
    fx, fy = kit.palm_foot(PALM_TEX)
    foot = round(G - town.PLANE.far(x + fx * s)) + 14
    #--- The trunk's foot where Palm02's was, the picture's 12 px of grass strokes under it.
    palm = still('square palm', x, foot - round((fy + 12) * s), PALM_TEX, Scale=s, Passable=True)
    for id_, x, figures in GROUPS:
        out.append(kit.creature(id_, 'Gathering', x, G, figures[0][0] + 'LEGS', Scale=SCALE,
                                Figures=[dict(Rig=r, At=[dx, dy], FlipX=flip) for r, dx, dy, flip in figures]))
    out.append(kit.creature('square pigeons', 'Pigeons', 8150, G, 'BP860PALOMABODY', Scale=PIGEON_SCALE, Area=PIGEON_AREA,
                            Figures=[dict(Rig=r, At=[dx, dy], FlipX=bool(k % 3 == 1)) for k, (r, dx, dy) in enumerate(PIGEONS)]))
    level['WorldObjects'] = [palm] + level['WorldObjects'] + out
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[7800, G - 168]])
    print(len(out) + 1, 'square objects')
