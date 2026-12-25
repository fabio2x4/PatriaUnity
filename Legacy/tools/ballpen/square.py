"""The square before L2's old church (Fabio, 2026-11-20): people talking on it and pigeons on its flags, from BP860.

Both are cut-out rigs the game plays live, never loops, as the ox is (countryside.py): each part drawn about its own pivot, the pivots
written beside the images as <prefix>.rig.json for the game to read (WorldObjects/Creatures/Gathering.cs and Pigeons.cs).

- **Townspeople** of the Cap in 1895, drawn at twice the size seen (his frame is 160 tall, theirs about 165 here at 330) and printed at
  half with mipmaps, as Martí's sheet and the bust are. One figure is a spec (`PEOPLE`): what it wears, its hat or wrap, how it stands;
  `person()` draws its parts in the figure's own pixels, standing facing east, feet at FEET, and cuts them into canvases. Parts: the
  legs (or skirt) with the feet and the shadow under them, the torso, the head (neck, face in profile, hat or wrap), and one arm in two
  pieces, upper arm and forearm with the hand, drawn hanging straight; the far arm is the same pieces drawn darker. A cane is its own
  stick, drawn by the game from the ground to the hand. The machine in each, small: a ribbed collar on the cane, a socket for an earring,
  riveted bands.
- **Pigeons** (rock doves, as on every colonial square), drawn at three times the size seen and printed at a third: body with the folded
  wing and its two dark bars, the head and neck (the eye a ribbed socket), a spread wing, a leg, a shadow. Four plumages on four cards.

Writes each art/ballpen/<Name>.json, its sheet entry and the rigs, so change this and rerun it, never the JSON:
    py tools/ballpen/square.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert
from buildings import op, box

IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
#--- A figure's feet, in its own pixels (twice the size seen).
FEET = 330
#--- The keys of an op that hold points, and those that hold one point.
POINTS = ('Points', 'Spine', 'Region', 'Path', 'Along', 'Edge', 'Line')


def moved(ops, dx, dy):
    out = []
    for o in ops:
        o = dict(o)
        for k in POINTS:
            if k in o:
                o[k] = [[round(x + dx, 1), round(y + dy, 1)] for x, y in o[k]]
        if 'At' in o:
            o['At'] = [round(o['At'][0] + dx, 1), round(o['At'][1] + dy, 1)]
        out.append(o)
    return out


def mirrored(ops, w):
    """An op list turned to face the other way inside a canvas w wide."""
    out = []
    for o in ops:
        o = dict(o)
        for k in POINTS:
            if k in o:
                o[k] = [[round(w - x, 1), y] for x, y in o[k]]
        if 'At' in o:
            o['At'] = [round(w - o['At'][0], 1), o['At'][1]]
        out.append(o)
    return out


def card(W, H, seed, paper, ops):
    return dict(Size=[W, H], Seed=seed, Paper=paper, Ops=ops)


def cut(box_, seed, cards):
    """A part's cards from ops in the figure's pixels: its canvas the box (x0, y0, x1, y1), each card (paper, ops) moved into it."""
    x0, y0, x1, y1 = box_
    return [card(x1 - x0, y1 - y0, seed + k, paper, moved(ops, -x0, -y0)) for k, (paper, ops) in enumerate(cards) if ops]


def at(box_, p):
    return [round(p[0] - box_[0], 1), round(p[1] - box_[1], 1)]


def ellipse(cx, cy, rx, ry, n=16, a0=0.0):
    return [[round(cx + rx * math.cos(a0 + 2 * math.pi * k / n), 1), round(cy + ry * math.sin(a0 + 2 * math.pi * k / n), 1)] for k in range(n)]


def line(*pts, w=1.2, weight=0.8):
    return op('outline', points=[list(p) for p in pts], closed=False, width=w, weight=weight)


#--- The parts' boxes in a figure's pixels: legs, torso, head (with room for a hat or a basket over it).
LEGS_BOX = (14, 136, 112, FEET + 10)
TORSO_BOX = (22, 46, 104, 204)
HEAD_BOX = (20, -52, 112, 74)
#--- Where the parts hang on each other, in the figure's pixels.
HIP = (60, 156)
NECK = (64, 62)
SHOULDER = (64, 76)
FAR_SHOULDER = (50, 74)
#--- The arm's canvases: the upper arm hangs from its shoulder to its elbow, the forearm from the elbow to the hand.
ARM_W, ARM_H, ARM_TOP, ARM_LEN = 34, 84, 10, 62
FORE_W, FORE_H, FORE_TOP, FORE_LEN = 34, 100, 8, 58


#--- The people on the square: what each wears and how it stands. Rest is its arms at ease (radians, a negative swing forward):
#--- upper arm, forearm on it, the far arm's two, the torso's lean; Nod how freely its head moves (a basket on it, less).
PEOPLE = {
    'BP865MERCHANT': dict(
        note="A merchant of the Cap in a white linen suit and a panama, leaning on his cane: talks with his hands.",
        seed=8651, sex='man', skin='skin', coat='papel', trousers='papel', shoes='chitin', hat='panama', hat_paper='colonial', band='crimson',
        moustache=True, cane=True, rest=dict(Upper=0.06, Fore=-0.22, FarUpper=-0.2, FarFore=-0.72, Lean=0.0, ForeLen=1.0, FarForeLen=1.0), nod=1.0),
    'BP866CLERK': dict(
        note="A clerk in a dark frock coat and a bowler, moustached, his hands behind his back as he listens.",
        seed=8661, sex='man', skin='skinwarm', coat='pine', trousers='bark', shoes='chitin', hat='bowler', hat_paper='chitin', frock=True,
        moustache=True, rest=dict(Upper=0.3, Fore=0.55, FarUpper=0.26, FarFore=0.6, Lean=0.0, ForeLen=0.5, FarForeLen=0.5), nod=1.0),
    'BP867VENDOR': dict(
        note="A market woman with her basket of mangoes and plantains on her head over a madras wrap, a hand on her hip.",
        seed=8671, sex='woman', skin='skin', blouse='papel', skirt='indigo', wrap='crimson', shawl=None, basket=True,
        rest=dict(Upper=0.5, Fore=-1.3, FarUpper=0.08, FarFore=-0.3, Lean=0.0, ForeLen=0.75, FarForeLen=1.0), nod=0.4),
    'BP868WOMAN': dict(
        note="A woman in a turquoise skirt and a crimson shawl over her blouse, her hair in an ochre madras, her hands folded before her.",
        seed=8681, sex='woman', skin='skinwarm', blouse='papel', skirt='turquesa', wrap='ocre', shawl='crimson', basket=False,
        rest=dict(Upper=-0.06, Fore=-1.05, FarUpper=-0.1, FarFore=-1.0, Lean=0.0, ForeLen=0.55, FarForeLen=0.55), nod=1.0),
    'BP869OLDMAN': dict(
        note="An old man in a white shirt worn loose over his trousers and a wide straw hat, bearded, stooped, hands behind his back.",
        seed=8691, sex='man', skin='skin', coat='papel', trousers='bark', shoes='chitin', hat='straw', hat_paper='colonial', shirt=True,
        beard=True, rest=dict(Upper=0.32, Fore=0.55, FarUpper=0.28, FarFore=0.6, Lean=-0.12, ForeLen=0.5, FarForeLen=0.5), nod=0.8),
}


def shoes(paper, seed):
    """Two shoes, the far one behind and higher; the shadow under the feet on the paving."""
    return (paper, [op('form', points=[[46, 312], [64, 311], [78, 318], [82, 325], [46, 326]], lo=0.45, hi=1.0, width=1.4),
                    op('form', points=[[60, 316], [80, 315], [94, 321], [101, 328], [100, 332], [60, 333], [57, 325]], lo=0.25, hi=0.95, width=1.6),
                    line([66, 319], [86, 320], w=0.9, weight=0.5),
                    op('dot', at=[90, 324], r=1.2)])


def ground_shadow():
    return op('scribble', region=ellipse(68, 331, 44, 6, 14), density=0.55)


def trousers(paper, hem=FEET - 14):
    """The legs in trousers: the far one behind, darker; the near one a little forward and bent, its crease."""
    far = [[40, 152], [62, 154], [62, 196], [60, 240], [62, 280], [64, hem], [48, hem + 2], [46, 280], [43, 240], [40, 196]]
    near = [[56, 154], [84, 156], [85, 198], [81, 242], [83, 282], [81, hem + 4], [63, hem + 4], [63, 282], [61, 242], [57, 198]]
    return [op('form', points=far, along=[[51, 154], [55, hem]], lo=0.4, hi=0.98, width=1.4),
            op('form', points=near, along=[[70, 156], [72, hem + 4]], lo=0.08, hi=0.8, width=1.6),
            line([74, 166], [72, 240], [73, hem + 2], w=0.9, weight=0.5),
            line([63, 232], [72, 238], [81, 233], w=1.0, weight=0.6),
            line([64, 300], [72, 304], [80, 300], w=0.9, weight=0.5),
            #--- The cloth breaking over the shoe, a fold behind the knee, the far leg's crease.
            line([64, hem - 6], [70, hem - 2], [78, hem - 7], [82, hem - 2], w=0.9, weight=0.6),
            line([62, 250], [66, 262], [63, 274], w=0.8, weight=0.45), line([52, 170], [53, 240], [55, hem - 4], w=0.8, weight=0.4),
            op('hatch', region=[[57, 198], [63, 200], [63, 300], [63, hem + 4], [60, hem + 2], [61, 242]], angle=95, lo=0.3, hi=0.7),
            op('shadow', points=box(40, 152, 86, 190), edge=[[40, 154], [86, 156]], reach=22, hi=0.8)]


def skirt(paper):
    """A long skirt from the waist to the ground, its folds falling from the gathers, the hem lifting over the near shoe."""
    s = [[46, 146], [80, 146], [86, 186], [94, 246], [101, 306], [104, 324], [90, 327], [70, 325], [48, 327], [26, 324], [30, 296], [36, 238], [41, 186]]
    ops = [op('form', points=s, along=[[63, 146], [64, 326]], lo=0.1, hi=0.8, width=1.6)]
    for a, b, bend in ((52, 34, -3), (60, 52, 2), (68, 72, -2), (76, 92, 3), (82, 100, 0)):
        ops.append(line([a, 154], [(a + b) / 2 + bend, 240], [b, 322], w=1.0, weight=0.6))
    ops += [op('hatch', region=[[26, 324], [30, 296], [36, 238], [41, 186], [46, 150], [50, 186], [44, 240], [40, 322]], angle=95, lo=0.4, hi=0.9),
            line([26, 324], [40, 320], [56, 326], [72, 321], [90, 327], [104, 324], w=1.4, weight=0.9),
            op('shadow', points=box(44, 146, 84, 172), edge=[[44, 148], [84, 148]], reach=14, hi=0.7)]
    return ops


def coat(spec):
    """A man's coat from the shoulders to the thigh: a sack coat, a frock coat to the knee, or a shirt worn loose over the trousers."""
    hem = 238 if spec.get('frock') else 196 if not spec.get('shirt') else 190
    body = [[38, 76], [50, 66], [64, 63], [78, 63], [88, 70], [91, 86], [91, 108], [87, 132], [85, 158], [88, hem - 4], [76, hem], [56, hem + 2],
            [38, hem - 2], [38, 162], [37, 130], [34, 104], [35, 86]]
    lo, hi = (0.05, 0.5) if spec['coat'] == 'papel' else (0.25, 0.92)
    ops = [op('form', points=body, along=[[62, 64], [62, hem]], lo=lo, hi=hi, width=1.7),
           op('hatch', region=[[35, 86], [42, 74], [46, 120], [44, hem - 4], [38, hem - 2], [37, 130], [34, 104]], angle=100, lo=lo + 0.3, hi=1.0)]
    if spec.get('shirt'):
        #--- A loose shirt: pleats down the front, four pockets' flaps, its tail out.
        for x in (68, 76):
            ops.append(line([x, 70], [x + 1, 120], [x, hem - 6], w=0.9, weight=0.5))
        for y in (94, 160):
            ops += [line([44, y], [60, y + 1], w=1.0, weight=0.6), line([70, y], [84, y - 1], w=1.0, weight=0.6)]
        ops.append(line([38, hem - 2], [56, hem + 2], [76, hem], [88, hem - 4], w=1.3, weight=0.8))
    else:
        #--- Lapels, the front edge, buttons, a pocket's flap, a crease at the waist.
        ops += [line([67, 63], [64, 84], [71, 106], w=1.4, weight=0.9), line([80, 65], [77, 86], [72, 106], w=1.4, weight=0.9),
                line([72, 106], [75, 150], [79, hem - 2], w=1.2, weight=0.8),
                line([44, 168], [62, 170], w=1.0, weight=0.6), line([46, 140], [58, 146], [70, 142], w=0.9, weight=0.5)]
        for y in (118, 134, 150):
            ops.append(op('dot', at=[75.5, y], r=1.8))
    #--- The cloth's drape: from the shoulder blade down the back, pulling across under the arm, at the small of the back.
    ops += [line([46, 78], [44, 110], [46, 140], w=0.8, weight=0.45), line([56, 96], [64, 110], [62, 126], w=0.8, weight=0.4),
            line([40, 150], [48, 154], [56, 151], w=0.8, weight=0.45), line([84, 96], [80, 116], w=0.8, weight=0.4)]
    ops.append(op('shadow', points=[[38, 76], [50, 66], [64, 63], [64, 100], [40, 100]], edge=[[38, 76], [50, 67], [62, 64]], reach=10, hi=0.4))
    return ops


def shirt_front(spec):
    """The shirt in the coat's V, a dark tie at the collar."""
    if spec.get('shirt'):
        return [op('form', points=[[62, 60], [80, 60], [76, 72], [66, 72]], lo=0.02, hi=0.3, width=1.2), line([71, 62], [71, 72], w=0.9, weight=0.5)]
    return [op('form', points=[[66, 61], [80, 62], [74, 102], [70, 104]], lo=0.02, hi=0.3, width=1.2),
            op('scribble', region=[[67, 64], [78, 64], [76, 71], [70, 71]], density=0.9),
            line([64, 58], [72, 64], [81, 59], w=1.2, weight=0.8)]


def blouse(spec):
    """A woman's blouse: high-necked, gathered at the waist into a dark sash."""
    b = [[42, 78], [54, 66], [66, 63], [78, 64], [88, 74], [90, 94], [86, 116], [82, 150], [46, 152], [42, 120], [38, 96]]
    return [op('form', points=b, along=[[64, 64], [64, 150]], lo=0.03, hi=0.5, width=1.6),
            line([76, 92], [86, 100], [84, 112], w=1.1, weight=0.7),
            line([60, 70], [62, 100], [58, 140], w=0.9, weight=0.4),
            op('hatch', region=[[38, 96], [42, 78], [48, 74], [48, 140], [46, 150], [42, 120]], angle=100, lo=0.3, hi=0.8),
            op('form', points=[[45, 138], [83, 138], [82, 152], [46, 154]], lo=0.6, hi=1.0, width=1.4, sharp=True)]


def shawl(paper):
    """A shawl over the shoulders, knotted at the breast, its fringe."""
    s = [[38, 76], [52, 64], [68, 61], [82, 64], [92, 76], [90, 92], [80, 102], [72, 100], [62, 108], [50, 112], [40, 104], [36, 90]]
    ops = [op('form', points=s, along=[[40, 80], [86, 90]], lo=0.12, hi=0.85, width=1.6),
           line([52, 70], [60, 92], [56, 108], w=1.0, weight=0.6), line([72, 66], [78, 88], w=1.0, weight=0.6),
           op('ball', at=[76, 99], r=4.5)]
    for k in range(9):
        x = 42 + k * 5
        y = 106 + 4 * math.sin(k * 0.7)
        ops.append(line([x, y], [x - 1, y + 9], w=0.8, weight=0.7))
    return ops


def face(spec):
    """The neck, the head in profile looking east, the ear, the eye; a moustache, a beard."""
    woman = spec['sex'] == 'woman'
    head = [[45, 32], [47, 20], [54, 12], [63, 8.5], [72, 9.5], [79, 14], [82, 21], [83.5, 27], [82.6, 30.5], [86, 35], [89.5, 39.5], [86, 41.2],
            [83.4, 41.6], [85, 44.2], [83, 45.6], [84.4, 47.4], [82, 49.6], [83.4, 53], [79, 57], [70, 56.5], [63, 53], [55, 51], [48, 44]]
    if woman:
        head = [[46, 32], [48, 20], [55, 12.5], [64, 9.5], [72, 10.5], [78, 15], [81, 22], [82, 27.5], [81.6, 31], [84.5, 35.5], [87.5, 39.5],
                [84.5, 41], [82.6, 41.4], [84.6, 43.8], [82.8, 45.4], [84.4, 47.2], [81.5, 49.4], [82.4, 52.4], [78, 56], [70, 55.5], [63, 52.5],
                [55, 50.5], [49, 44]]
    ops = [op('form', points=[[55, 46], [73, 50], [77, 68], [54, 70]], lo=0.1, hi=0.6, width=1.4),
           op('form', points=head, along=[[47, 30], [87, 37]], lo=0.0, hi=0.4, width=1.6, fine=True),
           op('hatch', region=[[62, 50], [72, 54], [80, 55], [78, 57], [68, 56], [60, 53]], angle=20, lo=0.5, hi=0.85),
           op('shadow', points=[[56, 52], [80, 56], [78, 64], [56, 64]], edge=[[60, 54], [79, 57]], reach=9, hi=0.6),
           op('form', points=[[59.5, 30], [64.5, 29.5], [66, 35], [64, 40], [60, 39.5], [61.5, 35]], lo=0.0, hi=0.3, width=1.0),
           line([62.5, 32], [64, 35.5], [62.5, 38], w=0.8, weight=0.5),
           #--- The cheekbone and the nose's wing, the lips full.
           line([74, 36], [79, 39], w=0.9, weight=0.5), line([82, 38.5], [83.5, 41], w=0.9, weight=0.6),
           op('form', points=[[80, 43.5], [85, 44], [84.5, 47.5], [80, 47]], lo=0.2, hi=0.6, width=0.9),
           line([72, 26.5], [80, 25.5], w=2.0 if not woman else 1.4, weight=1.0),
           op('dot', at=[85, 40.5], r=1.0),
           line([79, 45], [84, 45.5], w=1.4, weight=0.9)]
    if woman:
        ops += [line([72, 29], [74, 28], w=0.8, weight=0.8)]
    if spec.get('moustache'):
        ops.append(op('scribble', region=[[77, 42], [86, 42.5], [85, 45], [78, 45.5]], density=1.0))
    if spec.get('beard'):
        ops.append(op('form', points=[[62, 46], [72, 50], [82, 47], [84, 52], [80, 60], [72, 64], [64, 60], [58, 52]], along=[[70, 48], [72, 64]], lo=0.0, hi=0.35,
                      width=1.1))
        for k in range(6):
            ops.append(line([64 + k * 3, 50 + k * 0.3], [66 + k * 3, 61 - abs(k - 2.5)], w=0.8, weight=0.45))
    #--- Short hair at the nape under the hat.
    if not woman:
        ops.append(op('scribble', region=[[45, 32], [48, 20], [56, 16], [55, 30], [53, 42], [47, 44]], density=0.9 if not spec.get('beard') else 0.4))
    return ops


def eye():
    """The eye's white under the brow, the iris dark, the lid's line over it."""
    return [op('form', points=[[73, 30], [78.5, 29.4], [79.5, 32.2], [74, 33]], lo=0.0, hi=0.15, width=0.8),
            op('dot', at=[77.2, 31.3], r=1.6), line([72.5, 29.6], [79, 29], w=1.1, weight=0.9)]


def hat(spec):
    """A panama with its ribbon, a bowler, or a wide straw hat, the shadow its brim casts on the face."""
    kind = spec['hat']
    if kind == 'panama':
        ops = [op('form', points=[[49, 4], [60, -2], [74, -2], [82, 4], [81, 17], [49, 18]], along=[[50, 10], [82, 10]], lo=0.05, hi=0.55, width=1.4),
               line([56, -1], [64, 3], [72, -1], w=1.0, weight=0.6),
               op('form', points=[[32, 18], [52, 14], [82, 13], [98, 16], [96, 21], [74, 23], [44, 23]], lo=0.08, hi=0.6, width=1.5)]
    elif kind == 'bowler':
        ops = [op('form', points=[[50, 18], [50, 6], [58, -2], [70, -3], [80, 3], [82, 17]], along=[[50, 10], [82, 10]], lo=0.35, hi=0.98, width=1.6),
               op('form', points=[[42, 19], [52, 15], [80, 14], [92, 15], [94, 20], [80, 21], [50, 21]], lo=0.4, hi=1.0, width=1.5)]
    else:
        ops = [op('form', points=[[50, 6], [58, 0], [74, 0], [82, 6], [82, 17], [50, 18]], along=[[50, 10], [82, 10]], lo=0.05, hi=0.55, width=1.4),
               op('form', points=[[22, 20], [44, 13], [84, 12], [108, 17], [106, 23], [76, 26], [36, 26]], lo=0.05, hi=0.6, width=1.5)]
        for k in range(8):
            x = 28 + k * 10
            ops.append(line([x, 21 - math.sin(k * 0.5) * 2], [x + 6, 16], w=0.8, weight=0.45))
    ops.append(op('shadow', points=[[56, 20], [94, 19], [94, 34], [58, 34]], edge=[[56, 21], [94, 20]], reach=11, hi=0.75))
    return ops


def hat_band(spec):
    if spec['hat'] != 'panama':
        return []
    return [op('form', points=[[49, 11], [81, 10], [81, 17], [49, 18]], lo=0.4, hi=0.9, width=1.1, sharp=True)]


def wrap(spec):
    """A madras head wrap, its plaid in darker bands, the knot's ends standing up at the front."""
    w = [[44, 24], [46, 10], [56, 1], [70, -1], [82, 5], [86, 16], [84, 24], [76, 25], [62, 22], [52, 30], [46, 32]]
    ops = [op('form', points=w, along=[[46, 20], [84, 14]], lo=0.1, hi=0.7, width=1.6),
           op('form', points=[[70, 2], [74, -12], [82, -14], [84, -8], [79, 0], [86, -4], [90, 2], [82, 8]], lo=0.15, hi=0.8, width=1.3)]
    for k in range(4):
        x = 52 + k * 9
        ops.append(op('hatch', region=[[x, 2 + k], [x + 3, 1 + k], [x + 1, 26], [x - 2, 27]], angle=80, lo=0.6, hi=0.95))
    for y in (8, 16):
        ops.append(op('hatch', region=[[46, y], [84, y - 3], [85, y + 1], [46, y + 4]], angle=10, lo=0.5, hi=0.9))
    ops.append(line([52, 30], [62, 22], [76, 25], w=1.2, weight=0.8))
    return ops


def earring():
    """A gold hoop hanging from the ear lobe."""
    return [op('outline', points=ellipse(62.5, 45, 2.2, 3.2, 10), closed=True, width=1.1, weight=0.8), op('dot', at=[62.5, 41.5], r=0.9)]


def basket():
    """A flat basket on a pad over the wrap: its weave, mangoes and plantains heaped in it."""
    ops = [op('form', points=[[28, -14], [52, -20], [86, -20], [104, -14], [100, -4], [78, 0], [52, 0], [32, -4]], along=[[30, -10], [102, -10]],
              lo=0.15, hi=0.75, width=1.6)]
    for y in (-14, -9, -4):
        ops.append(line([32, y], [66, y + 1.5], [100, y], w=0.9, weight=0.55))
    for k in range(9):
        x = 36 + k * 7.5
        ops.append(line([x, -18], [x + 1.5, -1], w=0.8, weight=0.45))
    ops.append(op('shadow', points=[[44, 0], [90, 0], [90, 10], [44, 10]], edge=[[44, 1], [90, 1]], reach=8, hi=0.8))
    return ops


def fruit():
    """Mangoes and the plantains' green fingers over the basket's rim."""
    ops = []
    for cx, cy, r in ((46, -24, 8), (60, -27, 8.5), (76, -25, 8), (88, -21, 7), (68, -34, 7.5)):
        ops.append(op('form', points=ellipse(cx, cy, r * 1.15, r, 12), along=[[cx - r, cy], [cx + r, cy]], lo=0.1, hi=0.8, width=1.2))
    return ops


def plantains():
    ops = []
    for k in range(4):
        x = 36 + k * 6
        ops.append(op('tube', spine=[[x, -18], [x + 4, -32], [x + 12, -40]], width=[6, 4], ribs=0, hi=0.85))
    return ops


def arm(paper, seed, woman=False):
    """The upper arm hanging from its shoulder (at the top) to its elbow: a coat's sleeve, or a short puffed one and the bare arm."""
    W, x = ARM_W, ARM_W / 2
    if woman:
        skin = [op('form', points=[[x - 8, 20], [x + 8, 20], [x + 7, 60], [x + 6, 78], [x - 6, 78], [x - 7, 60]], along=[[x, 20], [x, 78]], lo=0.2,
                   hi=0.85, width=1.4)]
        sleeve = [op('form', points=[[x - 13, 6], [x, 0], [x + 13, 6], [x + 12, 26], [x + 2, 32], [x - 12, 28]], along=[[x, 2], [x, 30]], lo=0.03, hi=0.5,
                     width=1.5), line([x - 10, 24], [x - 2, 30], [x + 10, 25], w=1.0, weight=0.6)]
        return [card(W, ARM_H, seed, paper[0], skin), card(W, ARM_H, seed + 1, paper[1], sleeve)]
    lo, hi = (0.08, 0.6) if paper == 'papel' else (0.3, 0.95)
    sleeve = [op('form', points=[[x - 11, 6], [x, 0], [x + 11, 6], [x + 12, 40], [x + 10, 76], [x - 9, 77], [x - 11, 40]], along=[[x, 2], [x, 76]], lo=lo,
                 hi=hi, width=1.6),
              line([x - 7, 58], [x + 1, 63], [x + 9, 58], w=1.0, weight=0.6),
              line([x - 6, 66], [x + 2, 70], [x + 8, 66], w=0.8, weight=0.45), line([x + 6, 14], [x + 7, 44], w=0.8, weight=0.4),
              op('hatch', region=[[x - 11, 10], [x - 4, 8], [x - 4, 74], [x - 9, 76]], angle=95, lo=lo + 0.3, hi=1.0)]
    return [card(W, ARM_H, seed, paper, sleeve)]


def forearm(paper, skin, seed, woman=False):
    """The forearm from its elbow (at the top) down to the hand: the sleeve, a cuff, the hand with its fingers together."""
    W, x = FORE_W, FORE_W / 2
    hand = [op('form', points=[[x - 7, 66], [x + 6, 66], [x + 9, 76], [x + 8, 88], [x + 4, 96], [x - 2, 97], [x - 6, 88], [x - 8, 76]], along=[[x, 66], [x, 96]],
               lo=0.05, hi=0.6, width=1.4),
            op('form', points=[[x + 5, 70], [x + 11, 76], [x + 9, 84], [x + 6, 80]], lo=0.1, hi=0.7, width=1.1),
            line([x - 6, 76], [x + 1, 78], [x + 7, 76], w=0.9, weight=0.6),
            line([x - 3, 81], [x - 3.5, 94], w=0.8, weight=0.55), line([x + 1, 81], [x + 1.5, 96], w=0.8, weight=0.55),
            line([x + 4.5, 80], [x + 5, 92], w=0.8, weight=0.55)]
    if woman:
        bare = [op('form', points=[[x - 7, 2], [x + 7, 2], [x + 6, 40], [x + 5, 68], [x - 6, 68], [x - 7, 40]], along=[[x, 2], [x, 68]], lo=0.2, hi=0.85,
                   width=1.4)]
        bangle = [op('tube', spine=[[x - 8, 60], [x + 8, 61]], width=5, ribs=0.3, style='groove', hi=0.7)]
        return [card(W, FORE_H, seed, skin, hand + bare), card(W, FORE_H, seed + 1, 'ocre', bangle)]
    lo, hi = (0.08, 0.6) if paper == 'papel' else (0.3, 0.95)
    sleeve = [op('form', points=[[x - 10, 4], [x, 0], [x + 10, 4], [x + 10, 32], [x + 8, 60], [x - 8, 61], [x - 9, 32]], along=[[x, 2], [x, 60]], lo=lo, hi=hi,
                 width=1.6),
              op('hatch', region=[[x - 9, 6], [x - 3, 4], [x - 3, 58], [x - 8, 60]], angle=95, lo=lo + 0.3, hi=1.0)]
    cuff = [op('form', points=[[x - 8, 58], [x + 8, 57], [x + 8, 66], [x - 7, 67]], lo=0.02, hi=0.3, width=1.1)]
    return [card(W, FORE_H, seed, skin, hand), card(W, FORE_H, seed + 1, paper, sleeve), card(W, FORE_H, seed + 2, 'papel', cuff)]


#--- The cane: drawn upright, its knob at the top; the game stretches it from the ground to the hand.
CANE = (16, 170)


def cane(seed):
    W, H = CANE
    x = W / 2
    return [card(W, H, seed, 'bark', [op('tube', spine=[[x, 14], [x, H - 4]], width=4.5, ribs=0, hi=0.9),
                                      op('tube', spine=[[x, 30], [x, 44]], width=7, ribs=0.3, style='groove', hi=0.8, bands=[0.5]),
                                      op('ball', at=[x, 9], r=6)])]


def person(name, spec):
    """A figure's parts as (name, note, cards) and its rig."""
    s, woman = spec['seed'], spec['sex'] == 'woman'
    parts = []
    #--- The legs or the skirt, the shoes, the shadow under them.
    if woman:
        legs = [(spec['skirt'], [ground_shadow()] + skirt(spec['skirt'])),
                ('chitin', [op('form', points=[[90, 322], [102, 321], [108, 328], [92, 331]], lo=0.4, hi=1.0, width=1.3)])]
    else:
        legs = [(spec['trousers'], [ground_shadow()] + trousers(spec['trousers'])), shoes(spec['shoes'], s)]
    parts.append(('LEGS', 'its legs and feet, the shadow under them', cut(LEGS_BOX, s, legs)))
    #--- The torso: a coat with the shirt in its V; or a blouse under a shawl.
    if woman:
        torso = [('papel', blouse(spec))] + ([(spec['shawl'], shawl(spec['shawl']))] if spec.get('shawl') else [])
    else:
        torso = [(spec['coat'], coat(spec)), ('papel', shirt_front(spec))]
    parts.append(('TORSO', 'its torso, turning at the waist', cut(TORSO_BOX, s + 10, torso)))
    #--- The head: the face, the hat or the wrap, a basket over it.
    head = [(spec['skin'], face(spec)), ('papel', eye())]
    if woman:
        head += [(spec['wrap'], wrap(spec)), ('ocre', earring())]
        if spec.get('basket'):
            head += [('colonial', basket()), ('verde', plantains()), ('orange', fruit())]
    else:
        head += [(spec['hat_paper'], hat(spec)), (spec.get('band', 'chitin'), hat_band(spec))]
    parts.append(('HEAD', 'its head, turning on the neck', cut(HEAD_BOX, s + 20, head)))
    sleeve = (spec['skin'], spec['blouse']) if woman else spec['coat']
    parts.append(('ARM', 'an upper arm, hanging from the shoulder', arm(sleeve, s + 30, woman)))
    parts.append(('FOREARM', 'a forearm and the hand', forearm(spec.get('coat', 'papel'), spec['skin'], s + 40, woman)))
    rig = {'Legs': {'Origin': at(LEGS_BOX, (64, FEET)), 'HipAt': at(LEGS_BOX, HIP)},
           'Torso': {'Origin': at(TORSO_BOX, HIP), 'NeckAt': at(TORSO_BOX, NECK), 'ShoulderAt': at(TORSO_BOX, SHOULDER), 'FarShoulderAt': at(TORSO_BOX, FAR_SHOULDER)},
           'Head': {'Origin': at(HEAD_BOX, NECK)},
           'Arm': {'Origin': [ARM_W / 2, ARM_TOP], 'ElbowAt': [ARM_W / 2, ARM_TOP + ARM_LEN]},
           'Forearm': {'Origin': [FORE_W / 2, FORE_TOP], 'HandAt': [FORE_W / 2, FORE_TOP + FORE_LEN + 20]}}
    extra = {'Rest': spec['rest'], 'Nod': spec['nod']}
    if spec.get('cane'):
        rig['Cane'] = {'Origin': [CANE[0] / 2, CANE[1] - 2], 'KnobAt': [CANE[0] / 2, 9]}
        extra['Cane'] = 'BP870CANE'
        #--- Where the cane's tip stands on the ground, ahead of his feet, in the figure's pixels from the ground under its middle.
        extra['CaneTip'] = [40, 0]
    return [(name + p, f'{spec["note"]} {n.capitalize()}; a part of the Gathering rig.', c) for p, n, c in parts], dict(Parts=rig, **extra)


#--- The pigeon, at three times the size seen: facing east, its legs from the hip to the ground; the plumages, each a paper for the body,
#--- head and wing, and how dark its tone is laid.
P_BODY, P_HEAD, P_WING, P_LEG = (100, 64), (48, 54), (50, 82), (14, 22)
PLUMAGES = {'BP860PALOMA': ('gris', 0.12, 'blue-barred grey'), 'BP861PALOMA': ('papel', 0.0, 'white'),
            'BP862PALOMA': ('snag', 0.12, 'mealy red-brown'), 'BP863PALOMA': ('coralshade', 0.2, 'dark chequered')}
PIGEON_RIG = {'Body': {'Origin': [54, 54], 'NeckAt': [76, 24], 'ShoulderAt': [48, 24], 'FarLegAt': [48, 52], 'LegAt': [56, 54]},
              'Head': {'Origin': [20, 48], 'BeakAt': [44, 16]},
              'Wing': {'Origin': [40, 74]},
              'Leg': {'Origin': [7, 2], 'FootAt': [7, 20]},
              'Shadow': {'Origin': [40, 8]}}


def pigeon_body(paper, dark, seed, chequer=False):
    W, H = P_BODY
    body = [[10, 30], [22, 22], [42, 16], [60, 14], [74, 18], [82, 26], [84, 36], [78, 46], [62, 54], [42, 55], [26, 50], [12, 42]]
    tail = [[0, 30], [16, 26], [22, 34], [18, 42], [2, 42]]
    wing = [[20, 24], [46, 18], [66, 22], [70, 30], [60, 38], [38, 42], [18, 40], [10, 36]]
    ops = [op('form', points=tail, along=[[18, 34], [0, 36]], lo=0.3 + dark, hi=0.95, width=1.4),
           op('hatch', region=[[0, 30], [6, 29], [7, 42], [1, 42]], angle=90, lo=0.85, hi=1.0),
           op('form', points=body, along=[[10, 36], [84, 30]], lo=0.08 + dark, hi=0.8, width=1.6),
           op('form', points=wing, along=[[68, 28], [10, 36]], lo=0.15 + dark, hi=0.85, width=1.4),
           op('hatch', region=[[10, 36], [18, 30], [24, 40], [14, 40]], angle=20, lo=0.6, hi=1.0),
           op('shadow', points=[[38, 42], [60, 38], [76, 44], [62, 54], [42, 55]], edge=[[38, 42], [60, 39], [70, 32]], reach=10, hi=0.6)]
    #--- The two dark bars across the folded wing; a chequer in rows over it.
    if paper != 'papel':
        for x in (34, 44):
            ops.append(op('form', points=[[x, 22], [x + 4, 21], [x + 1, 40], [x - 3, 40]], lo=0.85, hi=1.0, width=1.0, sharp=True))
    if chequer:
        for k in range(10):
            ops.append(op('dot', at=[24 + (k % 5) * 9, 26 + (k // 5) * 8], r=2.2))
    for k in range(3):
        ops.append(line([22 + k * 6, 37 + k], [36 + k * 8, 39 + k], w=0.8, weight=0.5))
    return [card(W, H, seed, paper, ops)]


def pigeon_head(paper, dark, seed):
    """The head and the short thick neck that swells into the breast, the sheen on it, the beak and its white cere, the eye a ribbed socket."""
    W, H = P_HEAD
    neck = [[2, 50], [3, 38], [8, 27], [12, 17], [17, 9], [25, 5], [33, 7], [37, 13], [36, 19], [32, 24], [31, 32], [34, 41], [38, 50]]
    ops = [op('form', points=neck, along=[[18, 50], [26, 8]], lo=0.08 + dark, hi=0.75, width=1.5),
           op('hatch', region=[[3, 38], [8, 27], [14, 30], [12, 46], [3, 48]], angle=70, lo=0.35, hi=0.8)]
    sheen = [op('hatch', region=[[8, 30], [14, 22], [30, 26], [33, 40], [10, 44]], angle=55, lo=0.1, hi=0.5)]
    beak = [op('form', points=[[35, 12], [44, 16.5], [35, 18]], lo=0.2, hi=0.8, width=1.0), op('form', points=ellipse(35.5, 12.5, 3.2, 2.2, 8), lo=0.0, hi=0.15, width=0.8)]
    eye = [op('port', at=[27.5, 12], r=3.4, ribbed=True)]
    return [card(W, H, seed, paper, ops), card(W, H, seed + 1, 'lichen', sheen), card(W, H, seed + 2, 'gris', beak), card(W, H, seed + 3, 'orange', eye)]


def pigeon_wing(paper, dark, seed):
    """The wing spread, standing up from the shoulder at its foot: the leading edge straight at the front, the coverts and their bars, the
    primaries fanned and parted at the tip, the secondaries' ragged trailing edge down the back."""
    W, H = P_WING
    blade = [[44, 76], [46, 56], [44, 34], [40, 14], [34, 2], [26, 1], [18, 6], [10, 14], [4, 24], [3, 36], [8, 48], [14, 60], [24, 72], [34, 78]]
    ops = [op('form', points=blade, along=[[40, 76], [28, 4]], lo=0.08 + dark, hi=0.75, width=1.5)]
    #--- The primaries' tips parted, each a feather's shaft running back from the leading edge.
    for k in range(6):
        a = [40 - k * 3, 44 - k * 2]
        b = [34 - k * 6, 3 + k * 7]
        ops.append(line(a, b, w=0.9, weight=0.6))
    for k in range(4):
        ops.append(line([30 - k * 3, 56 + k * 3], [8 + k * 4, 50 + k * 6], w=0.8, weight=0.5))
    ops.append(op('hatch', region=[[4, 24], [10, 14], [18, 6], [20, 12], [10, 30], [6, 36]], angle=40, lo=0.45, hi=0.9))
    if paper != 'papel':
        ops += [op('hatch', region=[[16, 62], [42, 56], [43, 62], [20, 68]], angle=15, lo=0.8, hi=1.0),
                op('hatch', region=[[12, 52], [40, 46], [41, 51], [14, 57]], angle=15, lo=0.75, hi=1.0)]
    return [card(W, H, seed, paper, ops)]


def pigeon_leg(seed):
    W, H = P_LEG
    x = W / 2
    return [card(W, H, seed, 'rojo', [op('tube', spine=[[x, 2], [x, 16]], width=3.2, ribs=0, hi=0.7),
                                      op('tube', spine=[[x - 5, 19], [x + 6, 19]], width=2.6, ribs=0, hi=0.7),
                                      op('tube', spine=[[x, 17], [x + 4, 21]], width=2.2, ribs=0, hi=0.7)])]


def pigeon_shadow(seed):
    return [card(80, 16, seed, 'papel', [op('scribble', region=ellipse(40, 8, 30, 5, 14), density=0.5)])]


def pigeon_entries():
    out = []
    for k, (prefix, (paper, dark, who)) in enumerate(PLUMAGES.items()):
        base = 8601 + k * 10
        out += [(prefix + 'BODY', f'A pigeon, {who}: its body and folded wing; a part of the Pigeons rig.', pigeon_body(paper, dark, base, chequer=k == 3)),
                (prefix + 'HEAD', f'A pigeon, {who}: its head and neck, the eye a ribbed socket; a part of the Pigeons rig.', pigeon_head(paper, dark, base + 1)),
                (prefix + 'WING', f'A pigeon, {who}: a wing spread, standing up from the shoulder; a part of the Pigeons rig.', pigeon_wing(paper, dark, base + 5))]
    out += [('BP864PALOMALEG', "A pigeon's leg and foot; a part of the Pigeons rig.", pigeon_leg(8641)),
            ('BP864PALOMASHADOW', "The shadow under a pigeon on the flags; a part of the Pigeons rig.", pigeon_shadow(8642))]
    return out


def write_rigs(rigs):
    for prefix, rig in rigs.items():
        with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(Note="Each part's pivot (Origin) and where the next one hangs, in that part's own pixels. Written by tools/ballpen/square.py.", **rig),
                      f, indent=1)
            f.write('\n')


def plain(o):
    if isinstance(o, dict):
        return {k: plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), 2)
    return o


def drawings():
    out, rigs = [], {}
    for name, spec in PEOPLE.items():
        parts, rig = person(name, spec)
        out += parts
        rigs[name] = rig
    out.append(('BP870CANE', "The merchant's cane, a ribbed collar under its knob; drawn by the game from the ground to his hand.", cane(8701)))
    out += pigeon_entries()
    for prefix in PLUMAGES:
        rigs[prefix] = dict(Parts=PIGEON_RIG, Leg='BP864PALOMALEG', Shadow='BP864PALOMASHADOW')
    return out, rigs


def build(only=()):
    entries = []
    out, rigs = drawings()
    write_rigs(rigs)
    for name, note, cards in out:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), Mipmaps=True))
    upsert(entries)
    print('wrote', len(entries), 'drawings:', ' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
