"""The hand wheel and the hung platform in L21 (Fabio, 2026-12-05, Inside's platform wheel): an iron gantry over a gap between two high
walkways, a trolley on its girder with a plank platform hung under it on chains, the girder falling SLOPE to the east so the trolley runs
back east by itself, and a hand wheel on a stand on the west walkway whose drum winds the drive chain and draws the platform up to him.

All of it faces the view flat (it runs along his way). The game turns the wheel, moves the trolley, platform and weight and draws the chains
(WinchObject.cs); the numbers it needs are written into the level by tools/levels/l21_beats.py from here.
    py tools/ballpen/winch.py
    py tools/ballpen/build.py BP1385WHEEL BP1386WINCHSTAND BP1387GANTRY BP1388CAR BP1389TROLLEY BP1391CHAIN --register
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from countryside import boxd

#--- The walkways' top (his feet), the west one's end and the east one's start; the wheel's hub over his feet as the Wheel row has it.
DECK = 282
WEST_END, EAST_START = 22320, 23040
#--- The girder falls this much a pixel east; the platform hangs a fixed chain under it, so the east walkway is lower by as much.
SLOPE = 0.06
#--- The platform's deck's west end wound in to the west walkway, and where it rests at the girder's foot; the east walkway is level with it there.
CAR_WOUND, CAR_REST = 22330, 22810
EAST_DECK = DECK + (CAR_REST - CAR_WOUND) * SLOPE
#--- Over his feet by the Wheel row's hub (marti_poses.WHEEL_HUB, his box ending 153 down the cell).
HUB = (22200, DECK - (153 - 62))
#--- The handle's circle (marti_poses.WHEEL_R) and the rim round it.
HANDLE_R, RIM_R = 20, 27
WHEEL = 64
#--- The gantry's posts and girder, the sheaves at the post tops.
POSTS = (22296, 23066)
GIRDER_Y = 34
GANTRY_AT = (22266, 10)
GANTRY_SIZE = (830, 420)


def girder_y(x):
    """The girder's middle line at world x."""
    return GIRDER_Y + (x - POSTS[0]) * SLOPE


SHEAVE = (POSTS[0], girder_y(POSTS[0]))
#--- The platform: its picture, its deck's top row in it, the chain eyes; the trolley's picture and its hook; the weight.
CAR = (220, 44)
CAR_DECK = 8
CAR_EYES = (18, 202)
TROLLEY = (76, 30)
TROLLEY_HOOKS = (10, 66)
STAND = (80, 120)
STAND_HUB = (40, 26)
CHAIN = (10, 18)


def wheel():
    c = WHEEL / 2
    ops = []
    #--- Five spokes, the rim a ring of iron, the hub a socket, the handle a knob on the rim at east.
    for k in range(5):
        a = math.radians(90 + k * 72)
        ops.append(op('tube', spine=[[c, c], r1([c + math.cos(a) * (RIM_R - 2), c - math.sin(a) * (RIM_R - 2)])], width=4, style='groove', ribs=0.0, hi=0.8))
    ring = [r1([c + math.cos(a) * RIM_R, c - math.sin(a) * RIM_R]) for a in np.linspace(0, 2 * math.pi, 33)]
    ops.append(op('outline', points=ring, closed=True, width=4.2, weight=1.0, shade=0.6))
    inner = [r1([c + math.cos(a) * (RIM_R - 3), c - math.sin(a) * (RIM_R - 3)]) for a in np.linspace(0, 2 * math.pi, 33)]
    ops.append(op('outline', points=inner, closed=True, width=0.8, weight=0.5))
    ops.append(op('port', at=[c, c], r=6, ribbed=True))
    ops.append(op('tube', spine=[[c + 6, c], [c + HANDLE_R, c]], width=3.2, style='groove', ribs=0.0))
    ops.append(op('ball', at=[c + HANDLE_R, c], r=4.5))
    return {'Note': 'L21: the hand wheel that winds the platform\'s chain; the game turns it about its middle, the handle starting due east.',
            'Size': [WHEEL, WHEEL], 'Seed': 1385, 'Paper': 'gris', 'Ops': ops}


def stand():
    w, h = STAND
    hx, hy = STAND_HUB
    ops = [op('form', points=[[8, h - 2], [w - 8, h - 2], [w - 18, h - 16], [18, h - 16]], lo=0.35, hi=0.8, sharp=True),
           op('rivets', path=[[14, h - 7], [w - 14, h - 7]], spacing=9, r=1.5),
           op('tube', spine=[[hx, h - 14], [hx - 1, (h + hy) / 2], [hx, hy + 10]], width=14, style='groove', ribs=0.35, hi=0.75, bands=[0.15, 0.8]),
           op('tube', spine=[[hx - 16, hy], [hx + 16, hy]], width=20, style='groove', ribs=0.5, hi=0.7, cap='socket', cap2='socket'),
           op('rivets', path=[[hx - 10, hy - 9], [hx + 10, hy - 9]], spacing=5, r=1.2)]
    return {'Note': 'L21: the hand wheel\'s stand and drum, the drive chain wound on it.', 'Size': [w, h], 'Seed': 1386, 'Paper': 'gris', 'Ops': ops}


def gantry():
    w, h = GANTRY_SIZE
    ox, oy = GANTRY_AT
    ops = []
    #--- Each post stands on its walkway: the west one on the west walkway's end, the east one on the lower east walkway.
    for px, foot in ((POSTS[0], DECK), (POSTS[1], EAST_DECK)):
        x = px - ox
        fy = foot - oy
        top = girder_y(px) - oy + 10
        #--- A lattice post: two angle irons, laced, on a riveted foot.
        for dx in (-9, 9):
            ops.append(op('tube', spine=[[x + dx, fy - 6], [x + dx, top]], width=4, style='groove', ribs=0.0, hi=0.8))
        y = fy - 10
        k = 0
        while y > top + 10:
            y2 = y - 22
            ops.append(op('outline', points=[[x - 9 if k % 2 else x + 9, y], [x + 9 if k % 2 else x - 9, y2]], width=1.6, weight=0.9))
            y, k = y2, k + 1
        ops.append(op('form', points=[[x - 16, fy - 1], [x + 16, fy - 1], [x + 12, fy - 9], [x - 12, fy - 9]], lo=0.4, hi=0.8, sharp=True))
    #--- The girder: an I-beam falling east, its web riveted, flanges top and bottom.
    a = (4, girder_y(ox + 4) - oy)
    b = (w - 4, girder_y(ox + w - 4) - oy)
    ops.append(op('form', points=[r1([a[0], a[1] - 10]), r1([b[0], b[1] - 10]), r1([b[0], b[1] + 10]), r1([a[0], a[1] + 10])], lo=0.25, hi=0.6, sharp=True,
                  angle=round(math.degrees(math.atan(SLOPE)), 1)))
    ops.append(op('outline', points=[r1([a[0], a[1] - 10]), r1([b[0], b[1] - 10])], width=2.4))
    ops.append(op('outline', points=[r1([a[0], a[1] + 10]), r1([b[0], b[1] + 10])], width=2.4))
    ops.append(op('rivets', path=[r1([a[0] + 10, a[1]]), r1([b[0] - 10, b[1]])], spacing=18, r=1.4))
    #--- The sheave the drive chain comes up over from the wheel's drum, and the stop at the girder's east end.
    ops.append(op('port', at=r1([SHEAVE[0] - ox, SHEAVE[1] - oy]), r=10, ribbed=True))
    ops.append(op('form', points=boxd(w - 40, b[1] + 6, w - 30, b[1] + 22), lo=0.5, hi=0.9, sharp=True))
    return {'Note': 'L21: the gantry over the gap, two lattice posts and an I-beam girder with a sheave at each end; passable.',
            'Size': [w, h], 'Seed': 1387, 'Paper': 'gris', 'Ops': ops}


def car():
    w, h = CAR
    d = CAR_DECK
    ops = [op('form', points=boxd(2, d, w - 2, d + 16), lo=0.1, hi=0.45, sharp=True, angle=90),
           op('courses', points=boxd(2, d, w - 2, d + 16), course=16, block=36, angle=90, joints=False, weight=0.5),
           op('tube', spine=[[4, d + 20], [w - 4, d + 20]], width=7, style='groove', ribs=0.0, hi=0.75),
           op('rivets', path=[[10, d + 20], [w - 10, d + 20]], spacing=20, r=1.4)]
    for ex in CAR_EYES:
        ops.append(op('outline', points=[[ex - 4, d], [ex, 1], [ex + 4, d]], width=2.0))
        ops.append(op('tube', spine=[[ex, d + 2], [ex, h - 3]], width=5, style='groove', ribs=0.0, hi=0.8))
    return {'Note': 'L21: the hung platform, planks on an iron frame, chain eyes at both ends; its deck is his floor.',
            'Size': [w, h], 'Seed': 1388, 'Paper': 'ocre', 'Ops': ops}


def trolley():
    w, h = TROLLEY
    ops = [op('form', points=boxd(4, 10, w - 4, 22), lo=0.35, hi=0.8, sharp=True, angle=0),
           op('port', at=[18, 8], r=7), op('port', at=[w - 18, 8], r=7)]
    for hx in TROLLEY_HOOKS:
        ops.append(op('outline', points=[[hx - 3, 22], [hx, h - 1], [hx + 3, 22]], width=2.0))
    return {'Note': 'L21: the trolley that runs on the girder\'s bottom flange, the platform\'s chains on its hooks.', 'Size': [w, h], 'Seed': 1389, 'Paper': 'gris', 'Ops': ops}


def chain():
    w, h = CHAIN
    ops = [op('outline', points=[[w / 2, 1], [w - 2, 4], [w - 2, 9], [w / 2, 12], [2, 9], [2, 4]], closed=True, width=1.6),
           op('outline', points=[[w / 2, 9], [w / 2, h - 1]], width=2.4)]
    return {'Note': 'L21: one link of the winch\'s chains, tiled along them by the game.', 'Size': [w, h], 'Seed': 1391, 'Paper': 'gris', 'Ops': ops}


def main():
    names = []
    for name, doc in (('BP1385WHEEL', wheel()), ('BP1386WINCHSTAND', stand()), ('BP1387GANTRY', gantry()), ('BP1388CAR', car()),
                      ('BP1389TROLLEY', trolley()), ('BP1391CHAIN', chain())):
        write(name, doc)
        names.append({'Name': name, 'Note': doc['Note']})
    upsert(names)


if __name__ == '__main__':
    main()
