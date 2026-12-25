"""Lays la cañada alta into L3 (PATRIA 3.4d, milestone 5): the stream followed up its gorge, three crossings between the cañada's east
ground and the hillside.

- La poza larga: a raft of cañas on a rim over a long pool with a rock in it. Two lianas from a ceiba's limbs carry him rope to rope
  onto the rock, or the raft does, pushed off the rim and ridden on the current. From the rock a running jump takes the far bank.
- La cascada: a step 380 high. The batea at its foot rides up against a basket of stones once its rope is freed (E on it), or a
  liana swings him to the roots hanging down the step's face.
- El barranco: a ravine on the upper ground. E at the stake cuts loose a dead trunk hung in the lianas, which drops into the rims'
  notches as a bridge; or a liana; or down the roots, through the stream and up the other side.

Fallen in the pool's west deep he drifts back to the shallows; in its east deep, to the shelf at the rock's foot.

Run once after tools/inland/shift.py L3.json 44029 9600 opened the room; rerunning replaces what it laid (every Id it writes starts
"upper", the ground keeps its own). The art is tools/ballpen/canada2.py's; the ground is art/ballpen/plans/L3_canada2.json.
    py tools/inland/canada2.py [level.json]
"""
import io
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import floats
import terrain
from shift import fmt
from palmar import still, size, card
from palmar import sunk as sunk_foot

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')
PLAN = os.path.join(ROOT, 'art', 'ballpen', 'plans', 'L3_canada2.json')

E0, W = 44029, 9600
E1 = E0 + W
ROSE, GREEN = '#EEC6BD', '#C9D8C6'
GROUND_IDS = tuple(g + t for g in ('the long pool rim', 'the long pool rock', 'the cascade step', 'the upper gorge', 'the ravine', 'the way down')
                   for t in ('', ' tread', ' tread near'))


#--- How much deeper than its foot band a drawing is buried: the ceiba's buttresses spread wider than sunk measures.
BURY = {'BP090CEIBA': 64}


def sunk(ground, tex, x, y, depth, **kw):
    return sunk_foot(ground, tex, x, y, depth, sink=4 + BURY.get(tex, 0), **kw)


def X(local):
    return E0 + local


#--- La poza larga: the rim's lip, the shallows' end, the rock, the shelf at its east foot, the far bank; the water's surface.
LIP, SHALLOWS, ROCK0, ROCK1, SHELF, BANK, SURFACE = X(1400), X(1500), X(2062), X(2260), X(2320), X(2442), 620
#--- The two lianas over the west deep, unalike: the first short from a low limb, the second longer from a high one, both ending at one height.
LIANA1, LIANA2, LIANA, LIANA2_LEN = (X(1708), 250), (X(1923), 170), 220, 300

#--- La cascada: the step's face and the floor at its foot, the shelf jutting from it, the batea's pit, the wheel; the long liana before it all.
FACE, FLOOR, TOP, RISE = X(4560), 940, 560, 380
SHELF_TOP = 630
BATEA_X = FACE - 251
WHEEL = (BATEA_X + 10, 420)
LIANA3, LIANA3_LEN = (X(4050), 260), 440

#--- El barranco: its walls, the notches' outer walls, the bed and the stream.
R0, R1, NOTCH0, NOTCH1, BED = X(7100), X(7440), X(7038), X(7504), 940

#--- [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: the cañada's quiet, more light up top.
MOOD = [E0, E1, 900, 1.0, 0.35, 0.15, 0.3, 0.0, 0.35]
HAZES = [{'From': E0, 'To': X(4300), 'Fall': 1000, 'Color': ROSE}, {'From': X(4300), 'To': E1 - 400, 'Fall': 1000, 'Color': GREEN}]


#--- Where a liana hangs in each limb's drawing.
FORKS = {'BP067BRANCH': (40, 400), 'BP104BRANCHB': (720, 400), 'BP129LIMBHIGH': (40, 260)}


def branch_for(id_, pivot, tex):
    """A limb whose fork is at a liana's pivot."""
    fx, fy = FORKS[tex]
    return still(id_, pivot[0] - fx, pivot[1] - fy, tex, Passable=True)


def liana(id_, pivot, length, sway):
    return {'kind': 'rope', 'Id': id_, 'Pivot': [pivot[0], pivot[1]], 'Length': length, 'Angle': 0, 'Sway': sway, 'TextureName': 'BP128LIANACORD', 'Scale': 1, 'Intent': 'Rope'}


def water(id_, x0, x1, surface, depth, **kw):
    base = {'kind': 'water', 'Id': id_, 'Position': [x0, surface], 'Size': [x1 - x0, depth], 'Look': 'Clear', 'Hue': 'Blue', 'Shore': True,
            'Face': 18, 'Foam': 0.6, 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}
    base.update(kw)
    return base


def on_line(ground, id_, x, tex, **kw):
    """A drawing standing on his line, its foot a little into the tread."""
    w, h = size(tex)
    return still(id_, x, ground(x + w / 2) + 8 - h, tex, **kw)


def leaves(id_, x0, x1, top, floor, rate):
    return {'kind': 'leaves', 'Id': id_, 'Position': [x0, top], 'Size': [x1 - x0, floor - top], 'Rate': rate,
            'Textures': ['BP078LEAFA', 'BP079LEAFB', 'BP080LEAFC'], 'Intent': 'Leaves'}


def mist(id_, x, y, w, h, depth, drift, op):
    return {'kind': 'mist', 'Id': id_, 'Position': [x, y], 'Size': [w, h], 'Depth': depth, 'Drift': drift, 'Opacity': op, 'Intent': 'Mist'}


#--- Where each front drawing's top stands against the ground under it: cañas and ferns rise out of the bottom of the view, lianas hang into it.
FRONT_Y = {'BP092CANAS': -484, 'BP069MALANGA': -10, 'BP070LIANAFRONT': -655, 'BP068TREEFERN': -370}


def front(ground, k, x, tex, depth, sway, flip):
    tw, th = size(tex)
    pivot = {'SwayPivot': [tw // 2, 0]} if 'LIANA' in tex else {}
    return still(f'upper front {k}', x, ground(x + tw / 2) + FRONT_Y[tex], tex, Depth=depth, Sway=sway, FlipX=flip, **pivot)


def pool(ground, rnd):
    """La poza larga."""
    out = [water('upper shallows', LIP, SHALLOWS, SURFACE, 42, Wade=True, Foam=0.7),
           water('upper west deep', SHALLOWS, ROCK0, SURFACE, 220, Bed=True, Current=26, DriftTo=LIP + 48, Buoyancy=4700,
                 Face=30, Reflect=0.75, Foam=0.55),
           water('upper shelf', ROCK1, SHELF, SURFACE, 42, Wade=True, Foam=0.7),
           water('upper east deep', SHELF, BANK, SURFACE, 220, Bed=True, DriftTo=ROCK1 + 30, Buoyancy=4700,
                 Face=30, Reflect=0.75, Foam=0.55)]

    #--- The raft on the rim, room left at the lip to stand on after a ledge catch from the shallows, and the two lianas from the ceiba's limbs, the first from the west, the second from the east.
    rw, rh = size('BP095RAFT')
    out.append({'kind': 'pushable', 'Id': 'upper raft', 'Position': [LIP - 90 - rw, 500 - rh], 'TextureName': 'BP095RAFT', 'Scale': 1, 'Intent': 'Pushable',
                'Floats': True, 'Weight': 1.0, 'Steers': False, 'Grip': 0.4})
    out.append(liana('upper liana west', LIANA1, LIANA, 5))
    out.append(liana('upper liana east', LIANA2, LIANA2_LEN, 3))
    out.append(branch_for('upper limb west', LIANA1, 'BP104BRANCHB'))
    out.append(branch_for('upper limb east', LIANA2, 'BP129LIMBHIGH'))

    #--- Behind: the far wall at 0.5 with its fall, the ceiba whose limbs those are at 0.8, yagrumas and cañas between.
    wall_x = X(900)
    wall_y = sunk(ground, 'BP103CLIFFB', wall_x, 120, 0.5)
    out.append(still('upper far wall', wall_x, wall_y, 'BP103CLIFFB', Depth=0.5))
    out.append({'kind': 'falls', 'Id': 'upper main fall', 'Position': [wall_x + 495, int(wall_y) + 108], 'Size': [110, 520], 'Depth': 0.5, 'Flow': 700, 'Intent': 'Falls'})
    cx = X(1560)
    out.append(still('upper ceiba', cx, sunk(ground, 'BP090CEIBA', cx, 0, 0.8), 'BP090CEIBA', Depth=0.8))
    for k, (x, tex, depth) in enumerate(((X(300), 'BP091YAGRUMAGRIS', 0.65), (X(700), 'BP093CANASBACK', 0.85), (X(2650), 'BP091YAGRUMA', 0.8),
                                         (X(2950), 'BP093CANASBACK', 0.9), (X(3300), 'BP091YAGRUMAGRIS', 0.7))):
        out.append(still(f'upper behind {k}', x, sunk(ground, tex, x, 200, depth), tex, Depth=depth, FlipX=bool(k % 2)))
    for k, x in enumerate((X(-100), X(1150), X(2400), X(3500))):
        out.append(still(f'upper trunk {k}', x, 0, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB')[k % 2] + card(rnd), Depth=(0.6, 0.75)[k % 2], Tall=True))

    #--- His line: ferns on the approach, mariposas on the far bank with their butterflies, the garza in the shallows.
    for k, (x, tex) in enumerate(((X(150), 'BP052FERN'), (X(820), 'BP053BROMELIA'), (X(2540), 'BP094MARIPOSAS'), (X(2700), 'BP094MARIPOSAS'), (X(3050), 'BP052FERN'))):
        out.append(on_line(ground, f'upper plant {k}', x, tex, Passable=True, FlipX=bool(k % 2)))
    out.append({'kind': 'creature', 'Id': 'upper butterflies', 'Species': 'Perch', 'Position': [X(2580), int(ground(X(2600)) - 160)], 'TextureName': 'BP108BUTTERFLY',
                'Scale': 1, 'Count': 1, 'Frames': 2, 'Hovers': True, 'Startle': 120, 'Pace': 200, 'Intent': 'Creature'})
    out.append({'kind': 'creature', 'Id': 'upper garza', 'Species': 'Perch', 'Position': [LIP + 6, 662 - 108], 'TextureName': 'BP105GARZASTAND', 'Scale': 0.9,
                'Frames': 4, 'Startle': 240, 'Pace': 260, 'Intent': 'Creature'})
    out.append({'kind': 'creature', 'Id': 'upper biajacas', 'Species': 'Leap', 'Position': [SHALLOWS, SURFACE + 30], 'TextureName': 'BP077BIAJACA', 'Scale': 1,
                'Count': 3, 'MinX': SHALLOWS + 40, 'MaxX': ROCK0 - 40, 'Intent': 'Creature'})

    #--- In front: none over the pool while the view is on it.
    for k, (x, tex, depth, sway) in enumerate(((X(80), 'BP092CANAS', 1.3, 1.6), (X(520), 'BP069MALANGA', 1.25, 2.5), (X(760), 'BP070LIANAFRONT', 1.4, 3.5),
                                               (X(2900), 'BP092CANAS', 1.35, 1.6), (X(3250), 'BP068TREEFERN', 1.3, 1.2), (X(3700), 'BP069MALANGA', 1.25, 2.5))):
        out.append(front(ground, k, x, tex, depth, sway, bool(k % 2)))

    for k, (depth, y, h, drift, op) in enumerate(((0.55, 480, 160, 7, 0.45), (0.7, 520, 130, -6, 0.4), (0.9, 560, 100, 9, 0.3))):
        out.append(mist(f'upper pool mist {k}', X(700), y, 2400, h, depth, drift, op))
    out.append(leaves('upper leaves pool', X(1100), ROCK1, -260, 700, 0.6))
    out.append(leaves('upper leaves bank', BANK + 60, X(3600), -260, 540, 0.4))
    return out


def cascade(ground, rnd):
    """La cascada."""
    out = []
    #--- The batea in its pit short of the step, and the basket of stones hung up level with the top: freed, the stones bring him up, and
    #--- he steps down from it onto the shelf and up off that to the top.
    bw, bh = size('BP096BATEA')
    sw, sh = size('BP097STONES')
    out.append({'kind': 'pulley', 'Id': 'upper batea', 'Position': [BATEA_X, FLOOR], 'Ropes': 'upper stones', 'Wheel': [WHEEL[0], WHEEL[1]], 'Rise': RISE, 'Drop': 0,
                'Speed': 200, 'RunsOn': 'batea.run', 'TextureName': 'BP096BATEA', 'Scale': 1, 'Intent': 'Pulley'})
    out.append({'kind': 'pulley', 'Id': 'upper stones', 'Position': [BATEA_X - 40 - sw, TOP - sh], 'Wheel': [WHEEL[0], WHEEL[1]], 'Rise': 0, 'Drop': RISE,
                'Ballast': 1.6, 'TextureName': 'BP097STONES', 'Scale': 1, 'Intent': 'Pulley'})
    out.append(still('upper wheel limb', WHEEL[0] - 84, WHEEL[1] - 250, 'BP098WHEELBRANCH', Passable=True))

    #--- The shelf jutting from the face, too high to reach from the floor, a jump below the top; the long liana swings him onto it.
    shw, _ = size('BP130SHELF')
    out.append(still('upper step shelf', FACE - shw, SHELF_TOP, 'BP130SHELF'))
    out.append(liana('upper liana step', LIANA3, LIANA3_LEN, 4))
    out.append(branch_for('upper limb step', LIANA3, 'BP104BRANCHB'))

    #--- Behind: the cascade the stream comes down, its falls; a second far wall; a ceiba and cañas.
    cas_x = FACE - 380
    cas_y = sunk(ground, 'BP065CASCADE', cas_x, 260, 0.9)
    out.append(still('upper cascade', cas_x, cas_y, 'BP065CASCADE', Depth=0.9, FlipX=True))
    out.append({'kind': 'falls', 'Id': 'upper cascade fall upper', 'Position': [cas_x + 460 - 128 - 70, int(cas_y) + 30], 'Size': [70, 110], 'Depth': 0.9, 'Flow': 420, 'Intent': 'Falls'})
    out.append({'kind': 'falls', 'Id': 'upper cascade fall lower', 'Position': [cas_x + 460 - 268 - 66, int(cas_y) + 112], 'Size': [66, 260], 'Depth': 0.9, 'Flow': 480, 'Intent': 'Falls'})
    wall_x = X(3900)
    wall_y = sunk(ground, 'BP064CLIFF', wall_x, -120, 0.5)
    out.append(still('upper far wall step', wall_x, wall_y, 'BP064CLIFF', Depth=0.5, FlipX=True))
    out.append({'kind': 'falls', 'Id': 'upper far fall', 'Position': [wall_x + 1100 - 495 - 110, int(wall_y) + 108], 'Size': [110, 520], 'Depth': 0.5, 'Flow': 700, 'Intent': 'Falls'})
    out.append(still('upper ceiba step', X(3600), sunk(ground, 'BP090CEIBA', X(3600), 40, 0.85), 'BP090CEIBA', Depth=0.85, FlipX=True))
    for k, (x, tex, depth) in enumerate(((X(4000), 'BP093CANASBACK', 0.9), (X(4700), 'BP091YAGRUMA', 0.8), (X(5100), 'BP093CANASBACK', 0.85))):
        out.append(still(f'upper step behind {k}', x, sunk(ground, tex, x, 0, depth), tex, Depth=depth, FlipX=bool(k % 2)))

    out.append(front(ground, 10, X(3500), 'BP092CANAS', 1.3, 1.6, False))
    out.append(front(ground, 11, X(4980), 'BP092CANAS', 1.3, 1.6, True))
    out.append(front(ground, 12, X(5400), 'BP070LIANAFRONT', 1.4, 3.5, False))
    out.append(mist('upper step mist', X(3700), 840, 1300, 140, 0.88, 6, 0.4))
    out.append(leaves('upper leaves step', X(3700), FACE, 100, FLOOR, 0.5))
    return out


def clearing(ground, rnd):
    """The upper ground between the step and the ravine: light, yagrumas, a cartacuba, mariposas and butterflies."""
    out = []
    for k, (x, tex, depth) in enumerate(((X(5000), 'BP091YAGRUMAGRIS', 0.6), (X(5350), 'BP090CEIBA', 0.8), (X(5800), 'BP091YAGRUMA', 0.75),
                                         (X(6100), 'BP093CANASBACK', 0.9), (X(6300), 'BP091YAGRUMAGRIS', 0.65))):
        out.append(still(f'upper clearing behind {k}', x, sunk(ground, tex, x, -200, depth), tex, Depth=depth, FlipX=bool(k % 2)))
    for k, x in enumerate((X(4900), X(5700), X(6500))):
        out.append(still(f'upper clearing trunk {k}', x, 0, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB')[k % 2] + card(rnd), Depth=(0.6, 0.75)[k % 2], Tall=True))
    for k, (x, tex) in enumerate(((X(5150), 'BP052FERN'), (X(5520), 'BP094MARIPOSAS'), (X(5980), 'BP075FLOWERBUSH'), (X(6260), 'BP053BROMELIA'))):
        out.append(on_line(ground, f'upper clearing plant {k}', x, tex, Passable=True, FlipX=bool(k % 2)))
    out.append({'kind': 'creature', 'Id': 'upper clearing butterflies', 'Species': 'Perch', 'Position': [X(5550), int(ground(X(5560)) - 150)], 'TextureName': 'BP108BUTTERFLY',
                'Scale': 1, 'Frames': 2, 'Hovers': True, 'Startle': 120, 'Pace': 200, 'Intent': 'Creature'})
    out.append({'kind': 'creature', 'Id': 'upper zunzun', 'Species': 'Perch', 'Position': [X(6050), int(ground(X(6040)) - 120)], 'TextureName': 'BP074ZUNZUN',
                'Scale': 0.9, 'Frames': 2, 'Hovers': True, 'Startle': 140, 'Pace': 380, 'Intent': 'Creature'})
    out.append({'kind': 'creature', 'Id': 'upper guincho', 'Species': 'Flock', 'Position': [X(4600), 120], 'TextureName': 'BP109GUINCHO', 'Scale': 0.7,
                'Depth': 0.4, 'Count': 1, 'Frames': 2, 'Beats': 0.5, 'Pace': 90, 'WakesAtX': X(4700), 'MinX': X(4000), 'MaxX': X(8600), 'Intent': 'Creature'})
    out.append(front(ground, 20, X(5650), 'BP068TREEFERN', 1.3, 1.2, False))
    out.append(front(ground, 21, X(6150), 'BP069MALANGA', 1.25, 2.5, True))
    out.append(mist('upper clearing mist', X(4800), 440, 1800, 120, 0.7, -5, 0.3))
    out.append(leaves('upper leaves clearing', X(4700), X(6600), -40, TOP, 0.4))
    return out


def ravine(ground, rnd):
    """El barranco."""
    out = [water('upper ravine stream', R0 + 2, R1 - 2, BED - 30, 30, Wade=True, Foam=0.8, Current=0)]
    #--- The dead trunk hung in the lianas, the stake its liana is tied off to, E there to cut it loose.
    tw, th = size('BP099DEADTRUNK')
    tx = NOTCH0 + (NOTCH1 - NOTCH0 - tw) // 2
    ty = 230
    out.append({'kind': 'pushable', 'Id': 'upper dead trunk', 'Position': [tx, ty], 'TextureName': 'BP099DEADTRUNK', 'Scale': 1, 'Intent': 'Pushable',
                'Hangs': True, 'FallsOn': 'trunk.cut', 'ImpactSignal': 'trunk.lands', 'Weight': 3.0})
    sw, sh = size('BP100SNARE')
    out.append(still('upper snare', tx, ty + th // 2 - (sh - 4), 'BP100SNARE', Passable=True))
    stake = on_line(ground, 'upper stake', X(6820), 'BP102STAKE', Passable=True)
    out.append(stake)
    #--- The liana from the stake to the trunk, drawn by the game where the stake's picture lets it go (Fabio, 2026-12-12: "cannot be seen").
    out[-3].update(Tie=[stake['Position'][0] + 56, stake['Position'][1] + 3], TieAt=[36, 46])

    #--- Roots down both walls, from the bed to under each notch; a liana from a limb over the ravine.
    #--- Each drawn to its wall's height by tools/ballpen/climbs.py (lip 600, WALL 104 of 150, LIP 28); the climbs under them drawn with nothing.
    out.append(still('upper ravine roots west drawn', R0 - 46, 600 - 28, 'BP492ROOTSRVW', Passable=True))
    out.append({'kind': 'climbable', 'Id': 'upper ravine roots west', 'Position': [R0 + 2, 612], 'Size': [70, BED - 612], 'TextureName': 'BP488CLIMBCLEAR', 'Scale': 1, 'Intent': 'Climbable'})
    out.append(still('upper ravine roots east drawn', R1 - 104, 600 - 28, 'BP493ROOTSRVE', Passable=True))
    out.append({'kind': 'climbable', 'Id': 'upper ravine roots east', 'Position': [R1 - 72, 612], 'Size': [70, BED - 612], 'TextureName': 'BP488CLIMBCLEAR', 'Scale': 1, 'Intent': 'Climbable'})
    pivot = (R0 + 150, 210)
    out.append(liana('upper liana ravine', pivot, 330, 4))
    out.append(branch_for('upper limb ravine', pivot, 'BP067BRANCH'))

    for k, (x, tex, depth) in enumerate(((X(6700), 'BP091YAGRUMA', 0.8), (X(7250), 'BP064CLIFF', 0.55), (X(7600), 'BP093CANASBACK', 0.88), (X(7900), 'BP090CEIBA', 0.8))):
        out.append(still(f'upper ravine behind {k}', x, sunk(ground, tex, x, -100, depth), tex, Depth=depth, FlipX=bool(k % 2)))
    #--- West of the stake, not in front of it: he is seen untying the trunk (Fabio, 2026-12-12).
    out.append(front(ground, 30, X(6400), 'BP092CANAS', 1.3, 1.6, False))
    out.append(front(ground, 31, X(7800), 'BP069MALANGA', 1.25, 2.5, False))
    out.append(front(ground, 32, X(8100), 'BP070LIANAFRONT', 1.4, 3.5, True))
    out.append({'kind': 'creature', 'Id': 'upper cartacuba', 'Species': 'Perch', 'Position': [X(6840), int(ground(X(6840)) - 150)], 'TextureName': 'BP106CARTACUBA',
                'Scale': 1, 'Frames': 4, 'Startle': 200, 'Pace': 280, 'Intent': 'Creature'})
    out.append(mist('upper ravine mist', R0 - 200, 760, 800, 160, 0.92, 5, 0.35))
    out.append(leaves('upper leaves ravine', X(6600), X(7900), -40, BED, 0.5))
    return out


def way_down(ground, rnd):
    """Down to the hillside."""
    out = []
    for k, (x, tex, depth) in enumerate(((X(8300), 'BP091YAGRUMAGRIS', 0.7), (X(8800), 'BP093CANASBACK', 0.85), (X(9200), 'BP091YAGRUMA', 0.8))):
        out.append(still(f'upper down behind {k}', x, sunk(ground, tex, x, 100, depth), tex, Depth=depth, FlipX=bool(k % 2)))
    for k, x in enumerate((X(8600), X(9400))):
        out.append(still(f'upper down trunk {k}', x, 0, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB')[k % 2] + card(rnd), Depth=(0.6, 0.75)[k % 2], Tall=True))
    for k, (x, tex) in enumerate(((X(8450), 'BP052FERN'), (X(9050), 'BP054FLOWERS'))):
        out.append(on_line(ground, f'upper down plant {k}', x, tex, Passable=True))
    out.append(front(ground, 40, X(8700), 'BP068TREEFERN', 1.3, 1.2, True))
    out.append(front(ground, 41, X(9300), 'BP069MALANGA', 1.25, 2.5, False))
    return out


def lay(level):
    rnd = np.random.default_rng(1897)
    ground = floats.Ground(level)
    return pool(ground, rnd) + cascade(ground, rnd) + clearing(ground, rnd) + ravine(ground, rnd) + way_down(ground, rnd)


TRIGGERS = [{'Position': [BATEA_X + 10, FLOOR - 100], 'Size': [110, 100], 'OnUse': 'batea.run', 'Once': True},
            {'Position': [X(6790), TOP - 110], 'Size': [120, 110], 'OnUse': 'trunk.cut', 'Once': True, 'Verb': 'untie', 'Heave': 1.4, 'HeaveAt': 'upper stake'}]
REACTIONS = [{'On': 'batea.run', 'Cue': 'smw_thud'}, {'On': 'trunk.lands', 'Cue': 'smw_thud'}, {'On': 'trunk.lands', 'Shake': 0.4}]


def main(path=LEVEL):
    text = io.open(path, encoding='utf-8').read()
    level = json.loads(text)
    lines = text.split('\n')

    def mine(o):
        return str(o.get('Id', '')).startswith('upper') or o.get('Id') in GROUND_IDS

    #--- What a previous run laid comes out first.
    def ours(line):
        s = line.strip().rstrip(',')
        if not s.startswith('{ "kind"'):
            return False
        try:
            return mine(json.loads(s))
        except ValueError:
            return False
    lines = [l for l in lines if not ours(l)]

    summary = terrain.build(json.load(open(PLAN, encoding='utf-8')), bottom=1100)
    ground_objs = [o for s in summary for o in s['level']]
    level['WorldObjects'] = [o for o in level['WorldObjects'] if not mine(o)] + ground_objs
    objs = ground_objs + lay(level)

    #--- After the cañada's last line, where canada.py's rerun leaves it, in the file's one-object-a-line style.
    at = max(i for i, l in enumerate(lines) if '"Id": "gorge' in l or '"Id": "the gorge' in l) + 1
    lines[at:at] = ['    ' + fmt(o) + ',' for o in objs]
    text = '\n'.join(lines)

    #--- Its triggers and reactions, one to a line at the end of each block; a previous run's come out by what they publish or answer.
    for key, items, field, signals in (('Triggers', TRIGGERS, 'OnUse', ('batea.run', 'trunk.cut')), ('Reactions', REACTIONS, 'On', ('batea.run', 'trunk.lands'))):
        block = re.search(r'("%s": \[\n)(.*?)(\n  \])' % key, text, re.S)

        def theirs(line):
            s = line.strip().rstrip(',')
            try:
                return not (s.startswith('{') and json.loads(s).get(field) in signals)
            except ValueError:
                return True
        body = [l for l in block.group(2).split('\n') if theirs(l)]
        body[-1] = body[-1].rstrip(',') + ','
        body += ['    ' + fmt(t) + ',' for t in items]
        body[-1] = body[-1].rstrip(',')
        text = text[:block.start(2)] + '\n'.join(body) + text[block.end(2):]

    #--- Its spans: the mood, the haze turning from rose to green-grey, the view sinking over the pool and the gorge's bottom, and the ravine.
    doc = json.loads(text)
    spans = {'Moods': [m for m in doc.get('Moods', []) if not E0 - 1 < m[0] < E1] + [MOOD],
             'Hazes': [h for h in doc.get('Hazes', []) if not E0 - 1 < h['From'] < E1] + HAZES,
             'Deeps': [d for d in doc.get('Deeps', []) if not E0 < d[0] < E1] + [[LIP - 60, FACE + 60], [NOTCH0 - 40, NOTCH1 + 40]]}
    for key, value in spans.items():
        block = '  "%s": [ %s ],' % (key, ', '.join(fmt(v) for v in sorted(value, key=lambda v: v[0] if isinstance(v, list) else v['From'])))
        lines = text.split('\n')
        old = next((i for i, l in enumerate(lines) if l.startswith('  "%s":' % key)), None)
        lines = [l for l in lines if not l.startswith('  "%s":' % key)]
        anchor = old if old is not None else next(i for i, l in enumerate(lines) if l.startswith('  "BottomY":')) + 1
        lines.insert(anchor, block)
        text = '\n'.join(lines)

    #--- Checkpoints on its ground: before the rim, on the far bank, at the step's top, before the ravine and after it.
    ground = floats.Ground(level)
    points = [p for p in json.loads(text)['Checkpoints'] if not E0 < p[0] < E1]
    points = sorted(points + [[x, int(ground(x) - 175)] for x in (X(600), X(2750), X(4800), X(6450), X(7800))])
    block = re.search(r'"Checkpoints": \[(.*?)\n  \]', text, re.S)
    text = text[:block.start()] + '"Checkpoints": [\n' + ',\n'.join('    [ %d, %d ]' % (x, y) for x, y in points) + '\n  ]' + text[block.end():]

    json.loads(text)
    #--- Written as shift.py writes it, in the platform's line endings.
    io.open(path, 'w', encoding='utf-8').write(text)
    print(len(objs), 'objects laid')


if __name__ == '__main__':
    main(*sys.argv[1:2])
