"""Beasts of the yard as cut-out rigs for the game's Animal creature (WorldObjects/Creatures/Animal.cs): body, neck, head, ear, tail, a
foreleg and a hindleg, each drawn facing east about its own pivot, and <prefix>.rig.json beside the images with the pivots and where each
part hangs, in that part's own pixels. The game grazes, walks and runs them; the far legs and ear are the near ones darkened.
Fabio, 2026-11-20: L1's goats were GIF frames "with silly animations"; one class for animals, any coat, basic movements.

Writes each art/ballpen/<Name>.json, its sheet entry and the rig, so change this and rerun it, never the JSON:
    py tools/ballpen/animals.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert
from buildings import op

IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

#--- The goat, drawn at the size seen beside him (his body ~137 tall): about 56 at the withers, 84 long.
#--- Body's Origin is the ground under its middle with the legs straight; NeckAt the shoulder, the legs' tops at their hips.
GOAT_RIG = {
    'Body': {'Origin': [44, 63], 'NeckAt': [70, 16], 'TailAt': [8, 10], 'HindAt': [17, 33], 'ForeAt': [68, 33], 'FarHindAt': [23, 31], 'FarForeAt': [62, 31]},
    'Neck': {'Origin': [7, 27], 'HeadAt': [29, 8]},
    'Head': {'Origin': [18, 18], 'EarAt': [22, 22], 'FarEarAt': [25, 20]},
    'Ear': {'Origin': [19, 4]},
    'Tail': {'Origin': [4, 2]},
    'Foreleg': {'Origin': [6, 3], 'FootAt': [6, 33]},
    'Hindleg': {'Origin': [8, 3], 'FootAt': [7, 33]},
}
#--- Walk and run in px a second, how far a fright carries it, the neck and head turned down to graze.
GOAT_GAIT = {'Walk': 34, 'Run': 230, 'Flee': 420, 'Graze': 1.2, 'GrazeHead': -0.2}


def coat(dark):
    """The white goat on papel shaded lightly; the brown one on brown worked closer."""
    return dict(lo=0.2, hi=0.9) if dark else dict(lo=0.04, hi=0.62)


def card(W, H, seed, paper, ops):
    return dict(Size=[W, H], Seed=seed, Paper=paper, Ops=ops)


def goat_body(seed, dark):
    """The barrel, rump and chest, a little sway in the back, the ribs and the hip bone showing."""
    t = coat(dark)
    body = [[6, 14], [14, 6], [34, 5], [52, 7], [66, 6], [76, 12], [82, 22], [80, 32], [72, 40], [54, 41], [34, 41], [18, 39], [8, 31], [4, 22]]
    ops = [op('form', points=body, along=[[6, 22], [44, 24], [80, 22]], width=1.6, **t),
           op('shadow', points=[[14, 34], [76, 34], [76, 42], [14, 42]], edge=[[14, 34], [76, 34]], reach=8, hi=0.6),
           op('outline', points=[[18, 12], [24, 22], [20, 34]], width=1.0, weight=0.6),
           op('outline', points=[[64, 12], [62, 24], [66, 36]], width=0.9, weight=0.5)]
    for x in (40, 46, 52):
        ops.append(op('outline', points=[[x - 3, 18], [x + 1, 26], [x, 34]], width=0.8, weight=0.35))
    return card(86, 44, seed, 'brown' if dark else 'papel', ops)


def goat_neck(seed, dark):
    """The neck from the shoulder up to the poll, a dark collar band of the machine round it."""
    t = coat(dark)
    return card(36, 34, seed, 'brown' if dark else 'papel', [
        op('form', points=[[2, 28], [4, 18], [16, 8], [26, 2], [33, 6], [32, 14], [22, 24], [14, 33], [4, 33]], along=[[6, 28], [29, 8]], width=1.4, **t),
        op('tube', spine=[[12, 30], [7, 21]], width=4, style='groove', ribs=0.5, hi=0.7)])


def goat_head(seed, dark):
    """The long face hanging forward, a dark eye, the nostril, the beard, horns sweeping back off the poll as grooved pipes."""
    t = coat(dark)
    m = lambda pts: [[x + 4, y + 6] for x, y in pts]
    head = m([[8, 12], [18, 8], [28, 14], [38, 24], [44, 32], [42, 38], [34, 37], [24, 30], [14, 24], [8, 18]])
    return card(52, 54, seed, 'brown' if dark else 'papel', [
        op('tube', spine=[[18, 15], [12, 5], [4, 2], [1, 6]], width=[5, 1.4], style='groove', ribs=0.8, hi=0.75),
        op('form', points=head, along=m([[10, 14], [26, 22], [42, 34]]), width=1.4, **t),
        op('form', points=m([[22, 17], [26, 15], [29, 18], [25, 20]]), lo=0.85, hi=1.0, width=1.0),
        op('dot', at=[44, 39], r=1.2),
        op('tube', spine=m([[34, 37], [33, 42], [31, 46]]), width=[4, 1], ribs=0, hi=0.9),
        op('tube', spine=[[22, 15], [17, 4], [9, 1], [5, 5]], width=[5.5, 1.4], style='groove', ribs=0.8, hi=0.55)])


def goat_small(seed, dark, part):
    """An ear hanging back, the short tail, a foreleg, a hindleg with its hock; hooves dark."""
    t = coat(dark)
    paper = 'brown' if dark else 'papel'
    if part == 'Ear':
        return card(22, 10, seed, paper, [op('form', points=[[20, 2], [10, 1], [2, 5], [10, 9], [20, 7]], along=[[20, 4], [2, 5]], width=1.0, **t)])
    if part == 'Tail':
        return card(14, 14, seed, paper, [op('form', points=[[2, 1], [8, 0], [12, 6], [10, 13], [5, 9]], along=[[4, 1], [11, 12]], width=1.0, **t)])
    if part == 'Foreleg':
        pts = [[2, 0], [10, 0], [9, 14], [8, 18], [8, 30], [9, 35], [3, 35], [4, 30], [4, 18], [3, 14]]
        return card(12, 36, seed, paper, [op('form', points=pts, along=[[6, 0], [6, 35]], width=1.2, **t),
                                          op('scribble', region=[[3, 30], [9, 30], [9, 35], [3, 35]], density=1.0)])
    if part == 'Hindleg':
        pts = [[1, 0], [14, 0], [13, 10], [9, 18], [9, 30], [10, 35], [4, 35], [5, 30], [5, 20], [2, 12]]
        return card(15, 36, seed, paper, [op('form', points=pts, along=[[8, 0], [10, 14], [7, 35]], width=1.2, **t),
                                          op('scribble', region=[[4, 30], [10, 30], [10, 35], [4, 35]], density=1.0)])


#--- The horse (Fabio, 2026-11-24: horses alone and in groups, "advanced", like the goats): a criollo horse at the size seen beside a man
#--- 160 tall, about 134 at the withers and 150 long, its legs jointed (Animal.cs ForeLow/HindLow) so each folds at the knee and the
#--- hock as it swings forward. Body's Origin is the ground under its middle with the legs straight.
HORSE_RIG = {
    'Body': {'Origin': [84, 140], 'NeckAt': [136, 40], 'TailAt': [12, 16], 'HindAt': [30, 50], 'ForeAt': [140, 58], 'FarHindAt': [38, 48], 'FarForeAt': [132, 56]},
    'Neck': {'Origin': [18, 76], 'HeadAt': [60, 12]},
    'Head': {'Origin': [10, 10], 'EarAt': [12, 5], 'FarEarAt': [16, 4]},
    'Ear': {'Origin': [6, 20]},
    'Tail': {'Origin': [22, 4]},
    'Foreleg': {'Origin': [13, 4], 'KneeAt': [12, 44]},
    'ForeLow': {'Origin': [9, 3], 'FootAt': [10, 45]},
    'Hindleg': {'Origin': [20, 4], 'KneeAt': [10, 48]},
    'HindLow': {'Origin': [8, 3], 'FootAt': [11, 49]},
}
#--- The saddle every ridden horse wears (Fabio, 2026-12-07: "the horses that are ridden by men should have a saddle"), drawn apart and
#--- laid on the body at SaddleAt; BarAt is where the stirrup leather comes out under its flap; the stirrup hangs from its Origin.
SADDLE, STIRRUP = 'BP1517SADDLE', 'BP1518STIRRUP'
#--- The saddle's card over the body's pixels from SADDLE_AT: the card's pixel (x, y) lies on the body's (x + SX, y + SY).
SX, SY = 56, -26
HORSE_RIG['Body']['SaddleAt'] = [90, 13]
HORSE_RIG['Saddle'] = {'Origin': [90 - SX, 13 - SY], 'BarAt': [100 - SX, 42 - SY], 'HangAt': [100 - SX, 64 - SY]}
HORSE_RIG['Stirrup'] = {'Origin': [14, 7], 'TreadAt': [14, 22]}
#--- Scale: printed a little larger (Fabio, 2026-12-07: "a bit too small compared to the player ... bigger but not much").
#--- Saddle: where a rider's hip sits, from the hooves' line under the body's pivot: his seat on the saddle's, behind the withers. -124
#--- put it on the bare back, so with his seat 17 under his hip he sat in the barrel (Fabio, 2026-12-07: "too deep into the horse").
HORSE_GAIT = {'Walk': 62, 'Run': 380, 'Flee': 560, 'Graze': 1.75, 'GrazeHead': 0.0, 'ForeFold': 1.0, 'HindFold': 0.7, 'Scale': 1.1,
              'Saddle': [6, -150], 'SaddlePicture': SADDLE, 'StirrupPicture': STIRRUP}

#--- The coats: prefix, who, card, the coat's tone, the points' tone (mane, tail, lower legs), saddled (wears it standing, as Animal).
HORSES = (('BP942HORSE', 'the bay', 'brown', dict(lo=0.18, hi=0.85), dict(lo=0.6, hi=1.0), False),
          ('BP943HORSEB', 'the black', 'gris', dict(lo=0.5, hi=1.0), dict(lo=0.7, hi=1.0), False),
          ('BP944HORSEW', 'the white', 'papel', dict(lo=0.03, hi=0.5), dict(lo=0.1, hi=0.6), False),
          ('BP945HORSEG', "Maceo's golden horse", 'ocre', dict(lo=0.04, hi=0.55), dict(lo=0.05, hi=0.5), True))


def strands(rnd, root, tip, n, spread, width=0.9, weight=0.8, curl=6.0):
    """Hair from a root line out to a tip line, each strand a little curved: a mane, a tail, a forelock."""
    ops = []
    for k in range(n):
        f = k / max(1, n - 1)
        a = [root[0][0] + (root[1][0] - root[0][0]) * f, root[0][1] + (root[1][1] - root[0][1]) * f]
        b = [tip[0][0] + (tip[1][0] - tip[0][0]) * f + rnd.uniform(-spread, spread), tip[0][1] + (tip[1][1] - tip[0][1]) * f + rnd.uniform(-spread, spread)]
        m = [(a[0] + b[0]) / 2 + rnd.uniform(-curl, curl), (a[1] + b[1]) / 2 + rnd.uniform(-curl * 0.5, curl * 0.5)]
        ops.append(op('outline', points=[[round(v, 1) for v in a], [round(v, 1) for v in m], [round(v, 1) for v in b]], closed=False, width=width,
                      weight=weight))
    return ops


def horse_body(seed, paper, tone, points, saddled):
    """The barrel, the croup and the deep chest, lit from the upper left: the shoulder and the hip worked round, the ribs under the
    coat, the belly in shade; a riveted plate grown into the croup and a ribbed socket at the stifle, the machine in the beast."""
    body = [[20, 10], [36, 5], [54, 9], [74, 15], [98, 12], [118, 4], [132, 8], [146, 20], [156, 34], [160, 48], [154, 62], [136, 72], [110, 76],
            [80, 78], [54, 74], [36, 66], [22, 58], [10, 48], [5, 34], [10, 20]]
    ops = [op('form', points=body, along=[[10, 34], [84, 40], [156, 40]], width=1.8, **tone),
           op('shadow', points=[[30, 60], [150, 60], [150, 78], [30, 78]], edge=[[30, 60], [150, 60]], reach=14, hi=0.7),
           op('outline', points=[[118, 10], [126, 30], [132, 52], [142, 62]], width=1.1, weight=0.6),
           op('outline', points=[[22, 22], [34, 18], [44, 26], [40, 44], [30, 56]], width=1.0, weight=0.55),
           op('outline', points=[[54, 46], [52, 60], [56, 70]], width=0.9, weight=0.45)]
    for x in (78, 88, 98, 108):
        ops.append(op('outline', points=[[x - 2, 30], [x + 3, 48], [x + 1, 66]], width=0.8, weight=0.3))
    ops += [op('rivets', path=[[30, 14], [50, 13], [64, 18]], spacing=7, r=1.2), op('port', at=[34, 46], r=6, ribbed=True)]
    #--- The side view's saddle is its own picture since 2026-12-07 (saddle_cards), laid on by the game.
    return card(166, 82, seed, paper, ops)


def S(pts):
    """Points on the horse body's pixels to the saddle card's."""
    return [[x - SX, y - SY] for x, y in pts]


def saddle_cards():
    """A criollo saddle in side view, as the leaders rode in 1895: a red woven blanket under it, the leather flap with its riveted edge,
    the seat dipped between a high cantle and the pommel, the horn a ball-tipped pin, the girth under the belly a grooved strap.
    Two cards: the blanket on rojo, the leather stacked over it on brown."""
    W, H = 76, 108
    blanket = S([[60, 12], [74, 15], [98, 12], [118, 5], [125, 6], [127, 30], [126, 46], [62, 49], [58, 36], [58, 20]])
    red = [op('form', points=blanket, sharp=True, lo=0.12, hi=0.6, angle=0, width=1.3, fine=True),
           op('outline', points=S([[61, 42], [125, 40]]), closed=False, width=1.0, weight=0.7),
           op('outline', points=S([[61, 45], [125, 43]]), closed=False, width=1.0, weight=0.7)]
    flap = S([[70, 10], [110, 6], [115, 16], [113, 32], [106, 42], [95, 46], [80, 45], [72, 39], [68, 22]])
    seat = S([[63, 12], [64, 2], [67, -8], [72, -11], [76, -4], [82, 2], [94, 4], [104, 1], [109, -5], [113, -9], [118, -4], [119, 6],
              [112, 13], [92, 15], [70, 15]])
    brown = [op('tube', spine=S([[103, 40], [104, 58], [106, 78]]), width=7, style='groove', ribs=0.45, hi=0.7),
             op('form', points=flap, along=S([[90, 8], [91, 44]]), lo=0.18, hi=0.75, width=1.5),
             op('rivets', path=S([[75, 37], [86, 41], [100, 41], [108, 34], [110, 22]]), spacing=6, r=1.1),
             op('outline', points=S([[74, 14], [76, 30], [80, 40]]), closed=False, width=0.9, weight=0.5),
             op('form', points=seat, along=S([[64, 4], [90, 9], [117, 0]]), lo=0.25, hi=0.9, width=1.6),
             op('shadow', points=S([[66, 14], [118, 8], [118, 18], [66, 22]]), edge=S([[66, 14], [118, 8]]), reach=5, hi=0.7),
             op('tube', spine=S([[111, -6], [113, -13], [114, -19]]), width=[5, 3], style='groove', ribs=0.5, hi=0.6, cap2='ball')]
    return [card(W, H, 15170, 'rojo', red), card(W, H, 15171, 'brown', brown)]


def stirrup_card():
    """The stirrup iron hung from its leather's buckle: a loop round the boot, its tread a grooved pin with ball ends."""
    m = lambda pts: [[x + 6, y + 5] for x, y in pts]
    return card(29, 32, 15180, 'gris', [
        op('outline', points=m([[8, 2], [3, 8], [2, 17]]), closed=False, width=1.6),
        op('outline', points=m([[8, 2], [13, 8], [14, 17]]), closed=False, width=1.6),
        op('form', points=m([[6, 0], [10, 0], [10, 4], [6, 4]]), sharp=True, lo=0.4, hi=0.9, width=1.0),
        op('tube', spine=m([[2, 17], [14, 17]]), width=4, style='groove', ribs=0.6, hi=0.6, cap='ball', cap2='ball')])


def horse_neck(seed, paper, tone, points, saddled):
    """The neck arched up from the withers to the poll, the mane falling over its crest in dark strands, a grooved collar band round it."""
    rnd = np.random.default_rng(seed)
    neck = [[0, 48], [10, 32], [26, 16], [44, 4], [58, 2], [66, 6], [70, 16], [60, 30], [50, 48], [44, 66], [42, 84], [20, 86], [4, 74]]
    ops = [op('form', points=neck, along=[[18, 80], [36, 40], [62, 8]], width=1.6, **tone),
           op('outline', points=[[60, 30], [50, 50], [44, 72]], width=0.9, weight=0.45),
           op('tube', spine=[[14, 46], [30, 58], [46, 60]], width=6, style='groove', ribs=0.45, hi=0.7),
           op('form', points=[[0, 50], [12, 30], [28, 14], [46, 3], [58, 2], [52, 10], [34, 22], [18, 38], [6, 58]], width=1.0, **points)]
    ops += strands(rnd, [[2, 50], [56, 2]], [[-4, 64], [44, 20]], 26, 3, width=1.1, weight=0.95, curl=4)
    if saddled:
        ops.append(op('outline', points=[[68, 18], [52, 36], [34, 56], [20, 64]], closed=False, width=1.5))
    return card(72, 88, seed, paper, ops)


def horse_head(seed, paper, tone, points, saddled):
    """The long head down and forward from the poll: the flat of the cheek, the eye under its bony ridge, the nostril, the lip; the
    forelock; on the golden horse a bridle, its bit a ball-tipped pin."""
    rnd = np.random.default_rng(seed)
    head = [[4, 6], [14, 2], [26, 8], [42, 18], [56, 28], [64, 36], [60, 44], [48, 44], [36, 38], [22, 34], [10, 28], [2, 16]]
    ops = [op('form', points=head, along=[[6, 12], [34, 24], [62, 38]], width=1.5, **tone),
           op('outline', points=[[10, 24], [20, 30], [30, 26]], width=1.0, weight=0.55),
           op('form', points=[[20, 13], [25, 11], [28, 15], [23, 17]], lo=0.85, hi=1.0, width=1.0),
           op('outline', points=[[18, 10], [24, 8], [30, 12]], width=0.9, weight=0.7),
           op('form', points=[[56, 34], [60, 33], [61, 37], [57, 38]], lo=0.8, hi=1.0, width=0.8),
           op('outline', points=[[52, 42], [58, 43], [63, 41]], width=0.9, weight=0.8)]
    ops += strands(rnd, [[8, 3], [16, 2]], [[14, 18], [24, 16]], 7, 2, width=1.0, weight=0.9, curl=3)
    if saddled:
        ops += [op('outline', points=[[14, 4], [16, 24], [26, 34]], closed=False, width=1.4),
                op('outline', points=[[38, 24], [50, 34], [54, 40]], closed=False, width=1.4),
                op('tube', spine=[[48, 40], [56, 41]], width=3, ribs=0, cap='ball', cap2='ball', hi=0.5)]
    return card(66, 48, seed, paper, ops)


def horse_small(seed, paper, tone, points, saddled, part):
    """An ear up, the tail out of a grooved dock fraying into hair, the forearm and the gaskin, the cannons and hooves dark."""
    rnd = np.random.default_rng(seed)
    if part == 'Ear':
        return card(12, 22, seed, paper, [op('form', points=[[2, 20], [3, 10], [6, 1], [9, 10], [10, 20]], along=[[6, 20], [6, 2]], width=1.0, **tone)])
    if part == 'Tail':
        ops = [op('form', points=[[16, 0], [28, 2], [26, 30], [18, 62], [8, 78], [2, 70], [6, 40], [14, 18]], width=1.0, **points)]
        ops += strands(rnd, [[18, 6], [26, 8]], [[2, 74], [16, 78]], 18, 4, width=1.0, weight=0.85, curl=5)
        ops.append(op('tube', spine=[[22, 2], [20, 14], [17, 24]], width=[8, 5], style='groove', ribs=0.4, hi=0.7, cap2='fray'))
        return card(30, 80, seed, paper, ops)
    if part == 'Foreleg':
        #--- No contour across the top, where it comes out of the body: the coat runs on.
        back, front = [[3, 0], [4, 16], [7, 30], [7, 46]], [[24, 0], [22, 16], [18, 30], [17, 46]]
        pts = back + front[::-1]
        return card(26, 48, seed, paper, [op('fill', points=pts), op('hatch', region=pts, along=[[13, 0], [12, 46]], **tone),
                                          op('outline', points=back, closed=False, width=1.3), op('outline', points=front, closed=False, width=1.5),
                                          op('outline', points=[[7, 44], [12, 46], [17, 44]], closed=False, width=1.2),
                                          op('outline', points=[[9, 30], [12, 38]], closed=False, width=0.8, weight=0.5)])
    if part == 'Hindleg':
        back, front = [[4, 0], [5, 12], [6, 26], [4, 38], [5, 50]], [[32, 0], [30, 14], [22, 30], [16, 50]]
        pts = back + front[::-1]
        return card(34, 52, seed, paper, [op('fill', points=pts), op('hatch', region=pts, along=[[18, 0], [16, 26], [10, 50]], **tone),
                                          op('outline', points=back, closed=False, width=1.5), op('outline', points=front, closed=False, width=1.3),
                                          op('outline', points=[[5, 48], [10, 51], [16, 48]], closed=False, width=1.2),
                                          op('port', at=[10, 44], r=4, ribbed=True)])
    x = 9 if part == 'ForeLow' else 8
    h = 45 if part == 'ForeLow' else 49
    pts = [[x - 4, 0], [x + 4, 0], [x + 3, h - 14], [x + 6, h - 8], [x + 9, h - 1], [x - 5, h - 1], [x - 4, h - 9], [x - 4, h - 14]]
    return card(20, h + 2, seed, paper, [op('form', points=pts, along=[[x, 0], [x + 1, h - 10], [x + 2, h - 1]], width=1.2, **points),
                                         op('tube', spine=[[x - 3, h - 15], [x + 4, h - 15]], width=3, style='groove', ribs=0.6, hi=0.6),
                                         op('scribble', region=[[x - 5, h - 7], [x + 8, h - 7], [x + 9, h - 1], [x - 5, h - 1]], density=1.0)])


#--- The horse facing the view and facing away (Fabio, 2026-12-07: free horses turn as Havana's people do, through quick front and back
#--- pictures): one picture each, the hooves' line at the card's foot, its middle at TURN_CX; heights as the side rig stands them.
TURN_W, TURN_H, TURN_CX = 84, 204, 42
TURN_GROUND = TURN_H - 4


def up(h):
    return TURN_GROUND - h


def column(cx, top, bottom, w_top, w_bottom):
    """A leg seen square on, from its top down to the hoof."""
    return [[cx - w_top, up(top)], [cx + w_top, up(top)], [cx + w_bottom, up(bottom)], [cx - w_bottom, up(bottom)]]


def straight_leg(cx, top, tone, points, shade=0.0):
    """A leg seen from in front or behind: the forearm or gaskin, the knee, the dark cannon and the hoof."""
    t = dict(lo=min(1.0, tone['lo'] + shade), hi=min(1.0, tone['hi'] + shade))
    p = dict(lo=min(1.0, points['lo'] + shade), hi=min(1.0, points['hi'] + shade))
    upper = column(cx, top, 46, 7, 5)
    lower = column(cx, 48, 8, 4.5, 4.5)
    hoof = [[cx - 6, up(9)], [cx + 6, up(9)], [cx + 7, up(0)], [cx - 7, up(0)]]
    return [op('form', points=upper, along=[[cx, up(top)], [cx, up(46)]], width=1.3, **t),
            op('form', points=lower, along=[[cx, up(48)], [cx, up(8)]], width=1.2, **p),
            op('tube', spine=[[cx - 4, up(47)], [cx + 4, up(47)]], width=3, style='groove', ribs=0.6, hi=0.6),
            op('form', points=hoof, width=1.2, lo=0.8, hi=1.0)]


def horse_front(seed, paper, tone, points, saddled):
    """Head on: the long head down the middle, the ears up, the forelock; the neck behind it into the deep chest, the forelegs straight
    down from it, the hind legs dark between them, the barrel's swell either side; the grooved collar band, the machine in it."""
    rnd = np.random.default_rng(seed)
    c = TURN_CX
    dark = dict(lo=min(1.0, tone['lo'] + 0.35), hi=1.0)
    ops = []
    for x in (c - 15, c + 15):
        ops += straight_leg(x, 64, tone, points, shade=0.3)
    barrel = [[c - 30, up(96)], [c - 28, up(124)], [c - 16, up(134)], [c + 16, up(134)], [c + 28, up(124)], [c + 30, up(96)], [c + 24, up(66)],
              [c - 24, up(66)]]
    ops += [op('form', points=barrel, along=[[c - 30, up(100)], [c + 30, up(100)]], width=1.4, **dark)]
    if saddled:
        #--- The saddle's skirts either side of the withers and a stirrup hung on each.
        for k in (-1, 1):
            ops += [op('form', points=[[c + k * 18, up(138)], [c + k * 33, up(132)], [c + k * 34, up(108)], [c + k * 22, up(110)]], sharp=True, lo=0.35, hi=0.8, width=1.3),
                    op('outline', points=[[c + k * 31, up(108)], [c + k * 32, up(86)]], closed=False, width=1.3),
                    op('tube', spine=[[c + k * 28, up(84)], [c + k * 36, up(84)]], width=4, style='groove', ribs=0.6, hi=0.6, cap='ball', cap2='ball')]
    chest = [[c - 24, up(110)], [c - 20, up(124)], [c - 10, up(130)], [c + 10, up(130)], [c + 20, up(124)], [c + 24, up(110)], [c + 22, up(84)],
             [c + 14, up(72)], [c - 14, up(72)], [c - 22, up(84)]]
    ops += [op('form', points=chest, along=[[c, up(130)], [c, up(72)]], width=1.7, **tone),
            op('outline', points=[[c, up(120)], [c + 1, up(100)], [c, up(78)]], closed=False, width=1.0, weight=0.55),
            op('shadow', points=[[c - 22, up(86)], [c + 22, up(86)], [c + 14, up(72)], [c - 14, up(72)]], edge=[[c - 22, up(86)], [c + 22, up(86)]], reach=8, hi=0.6)]
    for x in (c - 11, c + 11):
        ops += straight_leg(x, 84, tone, points)
    neck = [[c - 17, up(122)], [c - 15, up(150)], [c - 10, up(168)], [c + 10, up(168)], [c + 15, up(150)], [c + 17, up(122)]]
    ops += [op('form', points=neck, along=[[c, up(122)], [c, up(168)]], width=1.5, **tone),
            op('tube', spine=[[c - 16, up(134)], [c, up(138)], [c + 16, up(134)]], width=5, style='groove', ribs=0.45, hi=0.7)]
    #--- The mane falls to the near side over the neck's edge.
    ops += strands(rnd, [[c - 12, up(168)], [c - 16, up(128)]], [[c - 20, up(150)], [c - 22, up(118)]], 12, 2, width=1.0, weight=0.9, curl=3)
    for k in (-1, 1):
        ear = [[c + k * 5, up(176)], [c + k * 10, up(200)], [c + k * 13, up(194)], [c + k * 12, up(176)]]
        ops.append(op('form', points=ear, along=[[c + k * 8, up(176)], [c + k * 11, up(198)]], width=1.0, **tone))
    head = [[c - 13, up(180)], [c - 14, up(166)], [c - 11, up(148)], [c - 9, up(130)], [c - 10, up(118)], [c - 4, up(112)], [c + 4, up(112)],
            [c + 10, up(118)], [c + 9, up(130)], [c + 11, up(148)], [c + 14, up(166)], [c + 13, up(180)], [c, up(184)]]
    ops += [op('form', points=head, along=[[c, up(184)], [c, up(112)]], width=1.5, **tone),
            op('outline', points=[[c - 6, up(160)], [c - 4, up(138)], [c - 6, up(122)]], closed=False, width=0.8, weight=0.4),
            op('outline', points=[[c + 6, up(160)], [c + 4, up(138)], [c + 6, up(122)]], closed=False, width=0.8, weight=0.4)]
    for k in (-1, 1):
        ops += [op('form', points=[[c + k * 13, up(165)], [c + k * 16, up(162)], [c + k * 15, up(158)], [c + k * 12, up(160)]], lo=0.85, hi=1.0, width=0.9),
                op('form', points=[[c + k * 3, up(120)], [c + k * 7, up(121)], [c + k * 7, up(116)], [c + k * 4, up(116)]], lo=0.8, hi=1.0, width=0.8)]
    ops += strands(rnd, [[c - 5, up(182)], [c + 5, up(182)]], [[c - 4, up(162)], [c + 4, up(160)]], 7, 2, width=1.0, weight=0.9, curl=2)
    if saddled:
        ops += [op('outline', points=[[c - 13, up(150)], [c, up(146)], [c + 13, up(150)]], closed=False, width=1.4),
                op('outline', points=[[c - 13, up(176)], [c - 11, up(150)], [c - 10, up(122)]], closed=False, width=1.3),
                op('outline', points=[[c + 13, up(176)], [c + 11, up(150)], [c + 10, up(122)]], closed=False, width=1.3),
                op('tube', spine=[[c - 12, up(120)], [c + 12, up(120)]], width=3, ribs=0, cap='ball', cap2='ball', hi=0.5)]
    return card(TURN_W, TURN_H, seed, paper, ops)


def horse_back(seed, paper, tone, points, saddled):
    """From behind: the two round haunches either side of the tail, the hind legs down from them, the forelegs dark between; the neck,
    mane and ears seen over the back; a riveted plate on the croup and a ribbed port at each stifle."""
    rnd = np.random.default_rng(seed)
    c = TURN_CX
    dark = dict(lo=min(1.0, tone['lo'] + 0.35), hi=1.0)
    ops = []
    for x in (c - 10, c + 10):
        ops += straight_leg(x, 64, tone, points, shade=0.3)
    #--- Over the back: the neck, its mane and the ears, the far end of him.
    neck = [[c - 13, up(130)], [c - 11, up(158)], [c - 8, up(172)], [c + 8, up(172)], [c + 11, up(158)], [c + 13, up(130)]]
    ops += [op('form', points=neck, along=[[c, up(130)], [c, up(172)]], width=1.4, **dark)]
    ops += strands(rnd, [[c - 6, up(172)], [c - 10, up(138)]], [[c - 14, up(160)], [c - 17, up(132)]], 10, 2, width=1.0, weight=0.9, curl=3)
    for k in (-1, 1):
        ear = [[c + k * 3, up(170)], [c + k * 8, up(192)], [c + k * 11, up(186)], [c + k * 10, up(168)]]
        ops.append(op('form', points=ear, along=[[c + k * 6, up(170)], [c + k * 9, up(190)]], width=1.0, **dark))
    if saddled:
        ops += [op('form', points=[[c - 20, up(132)], [c - 16, up(146)], [c + 16, up(146)], [c + 20, up(132)]], lo=0.3, hi=0.9, width=1.5)]
        for k in (-1, 1):
            ops += [op('outline', points=[[c + k * 31, up(112)], [c + k * 32, up(86)]], closed=False, width=1.3),
                    op('tube', spine=[[c + k * 28, up(84)], [c + k * 36, up(84)]], width=4, style='groove', ribs=0.6, hi=0.6, cap='ball', cap2='ball')]
    for k in (-1, 1):
        x = c + k * 15
        gaskin = [[x - 11, up(100)], [x + 11, up(100)], [x + 7, up(56)], [x - 7, up(56)]]
        ops += [op('form', points=gaskin, along=[[x, up(100)], [x, up(56)]], width=1.4, **tone)]
        ops += straight_leg(x - k * 2, 58, tone, points)[1:]
        ops.append(op('port', at=[x, up(52)], r=4, ribbed=True))
    rump = [[c, up(132)], [c - 10, up(140)], [c - 24, up(136)], [c - 31, up(120)], [c - 30, up(96)], [c - 22, up(78)], [c - 8, up(74)], [c, up(80)],
            [c + 8, up(74)], [c + 22, up(78)], [c + 30, up(96)], [c + 31, up(120)], [c + 24, up(136)], [c + 10, up(140)]]
    ops += [op('form', points=rump, along=[[c - 31, up(120)], [c + 31, up(100)]], width=1.8, **tone),
            op('outline', points=[[c - 22, up(126)], [c - 26, up(104)], [c - 18, up(84)]], closed=False, width=0.9, weight=0.5),
            op('outline', points=[[c + 22, up(126)], [c + 26, up(104)], [c + 18, up(84)]], closed=False, width=0.9, weight=0.5),
            op('rivets', path=[[c - 22, up(132)], [c - 10, up(137)]], spacing=6, r=1.1),
            op('rivets', path=[[c + 10, up(137)], [c + 22, up(132)]], spacing=6, r=1.1)]
    tail = [[c - 5, up(136)], [c + 5, up(136)], [c + 8, up(110)], [c + 10, up(78)], [c + 6, up(60)], [c - 6, up(60)], [c - 10, up(78)], [c - 8, up(110)]]
    ops += [op('form', points=tail, width=1.0, **points)]
    ops += strands(rnd, [[c - 3, up(130)], [c + 3, up(130)]], [[c - 9, up(62)], [c + 9, up(62)]], 14, 3, width=1.0, weight=0.85, curl=4)
    ops.append(op('tube', spine=[[c, up(140)], [c, up(126)], [c, up(116)]], width=[8, 5], style='groove', ribs=0.4, hi=0.7, cap2='fray'))
    return card(TURN_W, TURN_H, seed, paper, ops)


def horse_entries():
    out = []
    for prefix, who, paper, tone, points, saddled in HORSES:
        base = int(prefix[2:5]) * 10
        args = (paper, tone, points, saddled)
        out.append((prefix + 'BODY', f'A horse, {who}: the body; a part of the Animal rig.', lambda b=base, a=args: horse_body(b, *a)))
        out.append((prefix + 'NECK', f'A horse, {who}: the neck and mane; a part of the Animal rig.', lambda b=base, a=args: horse_neck(b + 1, *a)))
        out.append((prefix + 'HEAD', f'A horse, {who}: the head; a part of the Animal rig.', lambda b=base, a=args: horse_head(b + 2, *a)))
        for k, part in enumerate(('Ear', 'Tail', 'Foreleg', 'ForeLow', 'Hindleg', 'HindLow')):
            out.append((prefix + part.upper(), f'A horse, {who}: its {part.lower()}; a part of the Animal rig.',
                        lambda b=base, a=args, p=part, k=k: horse_small(b + 3 + k, *a, p)))
        out.append((prefix + 'FRONT', f'A horse, {who}: seen from in front, for its turn; a part of the Animal rig.',
                    lambda b=base, a=args: horse_front(90000 + b, *a)))
        out.append((prefix + 'BACK', f'A horse, {who}: seen from behind, for its turn; a part of the Animal rig.',
                    lambda b=base, a=args: horse_back(90001 + b, *a)))
    return out


def write_rig(prefix, rig, gait, note):
    with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(Note=note, Parts=rig, **gait), f, indent=1)
        f.write('\n')


def goat_entries():
    out = []
    for prefix, dark, base, who in (('BP871GOAT', False, 8711, 'the white goat, on papel'), ('BP872GOATB', True, 8721, 'the brown goat, on brown')):
        out.append((prefix + 'BODY', f'A goat, {who}: the body; a part of the Animal rig.', lambda d=dark, b=base: goat_body(b, d)))
        out.append((prefix + 'NECK', f'A goat, {who}: the neck, its collar band; a part of the Animal rig.', lambda d=dark, b=base: goat_neck(b + 1, d)))
        out.append((prefix + 'HEAD', f'A goat, {who}: the head, horns and beard; a part of the Animal rig.', lambda d=dark, b=base: goat_head(b + 2, d)))
        for k, part in enumerate(('Ear', 'Tail', 'Foreleg', 'Hindleg')):
            out.append((prefix + part.upper(), f'A goat, {who}: its {part.lower()}; a part of the Animal rig.',
                        lambda d=dark, b=base, p=part, k=k: goat_small(b + 3 + k, d, p)))
    return out


def build(only=()):
    for prefix in ('BP871GOAT', 'BP872GOATB'):
        write_rig(prefix, GOAT_RIG, GOAT_GAIT, "The goat rig: each part's pivot (Origin) and where the next one hangs, in that part's own pixels; "
                                               'the gait in px a second. Written by tools/ballpen/animals.py.')
    for prefix, *_, saddled in HORSES:
        write_rig(prefix, HORSE_RIG, dict(HORSE_GAIT, Saddled=1 if saddled else 0),
                  "The horse rig: each part's pivot (Origin) and where the next one hangs, in that part's own pixels; the legs jointed at KneeAt; "
                  'the gait in px a second; Saddled, it wears the saddle standing too. Written by tools/ballpen/animals.py.')
    entries = []
    for name, note, make in goat_entries() + horse_entries():
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append({'Name': name, 'Note': note})
    if not only or SADDLE in only:
        red, leather = saddle_cards()
        note = 'The saddle a ridden horse wears (a part of the horse rig, laid on its body at SaddleAt): blanket, flap, seat, horn, girth.'
        write(SADDLE, dict({'Note': note}, **red))
        write(SADDLE + '_1', dict({'Note': f'Card 1 of {SADDLE}, stacked over it.'}, **leather))
        entries.append({'Name': SADDLE, 'Note': note, 'Stack': [SADDLE + '_1']})
    if not only or STIRRUP in only:
        note = "The stirrup iron, hung on its leather from the saddle's bar or under a rider's boot; a part of the horse rig."
        write(STIRRUP, dict({'Note': note}, **stirrup_card()))
        entries.append({'Name': STIRRUP, 'Note': note})
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
