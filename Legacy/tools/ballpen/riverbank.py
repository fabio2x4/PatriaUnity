"""L4's vera del río on the 13th (PUZZLES_PLAN.md L4-4): Abraham Leyva with his rosary and the Niña's hen, Silvestre crouched at the
fire turning the boniatos, the boniatos in the embers and spilling from his jaba, the pork on a spit, the cañas he carried; from BP581.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/riverbank.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from countryside import card, plain

#--- Both men face west, his way in, composed on a grid of these sizes and drawn at MAN of it, so they stand as tall as he does.
LEYVA = (100, 180)
SILVESTRE = (120, 120)
#--- Silvestre's canvas widened west for the stick he reaches into the embers with.
REACH = 66
MAN = 0.8
#--- The boniatos lie in the fogón's front (BP571 is 150 wide); the spit's stakes stand either side of it.
EMBERS = (150, 36)
ROAST = (200, 200)


def shrink(cards, f, dx=0):
    """A drawing composed on a larger grid, drawn at f of it and widened dx to the west: its points, widths and bead spacing
    scaled, its pen left alone."""
    def pts(v):
        return [[round((x + dx) * f, 1), round(y * f, 1)] for x, y in v]
    out = []
    for c in cards:
        ops = []
        for o in c['Ops']:
            o = dict(o)
            for k in ('Points', 'Spine', 'Path', 'Region', 'Along', 'Edge'):
                if k in o:
                    o[k] = pts(o[k])
            if 'At' in o:
                o['At'] = [round((o['At'][0] + dx) * f, 1), round(o['At'][1] * f, 1)]
            for k in ('R', 'Reach', 'Spacing'):
                if k in o and o['Op'] in ('rivets', 'dot', 'shadow', 'ball', 'port'):
                    o[k] = round(o[k] * f, 2)
            if 'Width' in o and o['Op'] == 'tube':
                o['Width'] = [round(w * f, 1) for w in o['Width']] if isinstance(o['Width'], list) else round(o['Width'] * f, 1)
            ops.append(o)
        out.append(dict(c, Size=[round((c['Size'][0] + dx) * f), round(c['Size'][1] * f)], Ops=ops))
    return out


def limb(spine, _, w):
    """An arm or a leg: a plain round tube, no ribs."""
    return op('tube', spine=spine, width=w, ribs=0)


def tuber(rnd, a, b, w):
    """A boniato: a spindle swelling off its middle, its ends drawn out to roots, a scorch on one end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    n = np.array([-t[1], t[0]]) / max(1e-6, np.hypot(*t))
    side = []
    for s in np.linspace(0, 1, 9):
        half = w / 2 * np.sin(np.pi * s) ** 0.8 * (1 + rnd.uniform(-0.12, 0.12)) + 0.6
        side.append((s, half))
    top = [r1(a + t * s + n * h) for s, h in side]
    bot = [r1(a + t * s - n * h * 0.9) for s, h in reversed(side)]
    ops = [op('form', points=top + bot, along=[r1(a), r1(b)], lo=0.08, hi=0.75, width=1.2)]
    end = a + t * 0.15
    ops.append(op('scribble', region=[r1(end + n * w * 0.25), r1(end + t * 0.12 + n * w * 0.3), r1(end + t * 0.12 - n * w * 0.25), r1(end - n * w * 0.2)], density=0.6))
    return ops


def leyva(seed):
    """Abraham Leyva standing, facing west: sombrero de yarey, the shirt hanging out, a rosary at his neck ("rosario al cuello"), the
    trousers rolled at the shin, barefoot, a machete in its vaina at his hip; the hen the Niña sent hangs from his hand by its feet."""
    W, H = LEYVA
    skin = [
        #--- The vaina behind him, riveted down its seam: the one piece of machine in him.
        op('tube', spine=[[62, 100], [71, 116], [78, 130]], width=[7, 4], ribs=0, cap2='ball'),
        op('rivets', path=[[64, 104], [71, 117], [77, 127]], spacing=7, r=1.2),
        limb([[66, 74], [67, 88], [66, 98]], None, [9, 7]),
        op('form', points=[[62, 96], [70, 96], [71, 104], [66, 108], [62, 104]], lo=0.1, hi=0.7),
        limb([[60, 158], [60, 171]], None, 8),
        op('form', points=[[64, 168], [63, 177], [46, 177], [48, 171], [56, 168]], lo=0.08, hi=0.7),
        limb([[40, 158], [40, 171]], None, 8),
        op('form', points=[[44, 168], [43, 177], [26, 177], [29, 171], [36, 168]], lo=0.08, hi=0.7),
        limb([[53, 38], [53, 50]], None, 10),
        op('form', points=[[60, 21], [61, 35], [55, 42], [46, 43], [41, 39], [40, 35], [37, 33], [41, 28], [42, 22], [47, 17], [55, 16]], lo=0.03, hi=0.4),
        op('scribble', region=[[56, 19], [61, 22], [61, 31], [57, 29]], density=0.8),
        op('dot', at=[45, 27], r=1.3),
        op('outline', points=[[39, 36], [42, 37], [45, 36]], closed=False, width=1.4),
        op('outline', points=[[55, 28], [57, 31], [55, 34]], closed=False, width=0.9)]
    legs = [limb([[56, 102], [58, 132], [60, 160]], None, [18, 12]),
            op('shadow', points=[[48, 102], [66, 102], [66, 118], [48, 118]], edge=[[48, 103], [66, 103]], reach=12, hi=0.7),
            limb([[46, 102], [43, 132], [40, 160]], None, [18, 12]),
            op('outline', points=[[34, 156], [46, 158]], closed=False, width=1.6),
            op('outline', points=[[54, 156], [66, 158]], closed=False, width=1.6)]
    shirt = [limb([[62, 52], [66, 76]], None, [14, 11]),
             op('form', points=[[37, 52], [47, 46], [59, 46], [67, 51], [69, 72], [67, 96], [65, 108], [39, 108], [37, 96], [35, 72]],
                along=[[52, 46], [52, 108]], lo=0.05, hi=0.6),
             op('outline', points=[[48, 46], [52, 58], [56, 46]], closed=False, width=1.2),
             op('rivets', path=[[52, 62], [52, 104]], spacing=10, r=1.0),
             #--- The rosary: beads round his neck and down his chest, a drop of three and the cross.
             op('rivets', path=[[46, 48], [45, 56], [48, 64], [52, 67], [56, 64], [59, 56], [58, 48]], spacing=3.4, r=1.3),
             op('rivets', path=[[52, 69], [52, 75]], spacing=3, r=1.2),
             op('outline', points=[[52, 76], [52, 84]], closed=False, width=1.5),
             op('outline', points=[[49, 79], [55, 79]], closed=False, width=1.5),
             op('shadow', points=[[38, 56], [46, 56], [44, 90], [38, 90]], edge=[[44, 56], [42, 90]], reach=8, hi=0.6),
             limb([[42, 54], [36, 78]], None, [14, 11])]
    hat = [op('form', points=[[40, 20], [42, 9], [51, 4], [61, 8], [63, 20]], along=[[51, 4], [51, 20]], lo=0.05, hi=0.55),
           op('form', points=[[23, 24], [36, 19], [51, 18], [67, 18], [79, 22], [67, 24], [51, 23], [36, 25]], lo=0.05, hi=0.5, width=1.2),
           op('outline', points=[[41, 17], [62, 16]], closed=False, width=1.8),
           op('shadow', points=[[38, 24], [62, 23], [62, 30], [38, 30]], edge=[[38, 24], [62, 23]], reach=6, hi=0.7)]
    hand = [limb([[36, 76], [34, 88], [32, 100]], None, [9, 7]),
            op('form', points=[[27, 98], [36, 97], [38, 104], [33, 108], [27, 105]], lo=0.1, hi=0.7)]
    hen = [op('outline', points=[[31, 106], [30, 116]], closed=False, width=1.2),
           op('outline', points=[[34, 106], [35, 116]], closed=False, width=1.2),
           op('form', points=[[23, 116], [39, 114], [44, 124], [41, 136], [33, 141], [25, 136], [21, 126]], along=[[32, 114], [32, 141]], lo=0.08, hi=0.75),
           op('form', points=[[39, 118], [47, 127], [47, 141], [41, 135]], along=[[40, 118], [46, 141]], lo=0.1, hi=0.8),
           limb([[32, 140], [30, 150]], None, [7, 5]),
           op('form', points=[[25, 150], [32, 148], [34, 154], [30, 158], [26, 156]], lo=0.1, hi=0.7),
           op('form', points=[[27, 157], [29, 162], [31, 157]], lo=0.2, hi=0.8, passes=1),
           op('dot', at=[29, 153], r=1.0)]
    return [card(W, H, seed, 'brown', skin), card(W, H, seed + 1, 'umber', legs), card(W, H, seed + 2, 'papel', shirt),
            card(W, H, seed + 3, 'ocre', hat), card(W, H, seed + 4, 'brown', hand), card(W, H, seed + 5, 'rojo', hen)]


def silvestre(seed):
    """Silvestre on his heels at the fire, facing west, leaning in under his hat to turn the boniatos with a stick; his machete
    in its riveted vaina behind him, his forearm on his knee."""
    W, H = SILVESTRE
    feet = [op('tube', spine=[[78, 96], [98, 106], [116, 113]], width=[7, 4], ribs=0, cap2='ball'),
            op('rivets', path=[[82, 99], [98, 106], [112, 111]], spacing=7, r=1.2),
            limb([[74, 93], [66, 89]], None, 5),
            op('form', points=[[60, 111], [62, 118], [45, 118], [47, 113], [54, 110]], lo=0.08, hi=0.7),
            op('form', points=[[48, 111], [50, 118], [31, 118], [34, 113], [42, 110]], lo=0.08, hi=0.7)]
    back = [limb([[58, 52], [50, 70]], None, [13, 11]),
            op('form', points=[[84, 94], [86, 72], [80, 54], [70, 44], [57, 42], [48, 48], [50, 64], [58, 82], [66, 94]],
               along=[[60, 44], [82, 94]], lo=0.06, hi=0.65)]
    legs = [limb([[56, 112], [52, 94], [46, 78]], None, [13, 16]),
            limb([[46, 78], [62, 88], [78, 96]], None, [17, 19]),
            op('form', points=[[66, 86], [84, 89], [88, 102], [76, 108], [62, 101]], lo=0.1, hi=0.75),
            limb([[44, 112], [40, 94], [36, 76]], None, [13, 16]),
            limb([[36, 76], [54, 88], [72, 98]], None, [18, 20]),
            op('shadow', points=[[44, 80], [70, 92], [68, 104], [44, 96]], edge=[[44, 80], [70, 92]], reach=10, hi=0.7)]
    sleeve = [limb([[55, 50], [40, 68]], None, [13, 10])]
    skin = [limb([[50, 70], [44, 82], [42, 90]], None, [8, 6]),
            op('form', points=[[38, 88], [46, 88], [46, 96], [40, 98]], lo=0.1, hi=0.7),
            limb([[58, 40], [55, 48]], None, 10),
            op('form', points=[[58, 29], [57, 40], [48, 47], [40, 45], [37, 41], [37, 37], [34, 35], [38, 30], [41, 26], [47, 22], [54, 22]], lo=0.03, hi=0.4),
            op('scribble', region=[[54, 26], [59, 28], [58, 37], [55, 34]], density=0.8),
            op('dot', at=[42, 31], r=1.3),
            op('outline', points=[[36, 40], [39, 41], [42, 40]], closed=False, width=1.3),
            limb([[40, 68], [30, 72], [20, 74]], None, [8, 7]),
            op('form', points=[[13, 71], [22, 70], [24, 77], [18, 80], [13, 77]], lo=0.1, hi=0.7),
            #--- The stick into the embers, its end charred.
            op('tube', spine=[[20, 72], [-20, 92], [-62, 112]], width=[3, 2], ribs=0),
            op('scribble', region=[[-64, 106], [-58, 106], [-59, 114], [-65, 114]], density=1.0)]
    hat = [op('form', points=[[38, 24], [40, 12], [50, 7], [60, 11], [62, 22]], along=[[50, 7], [50, 24]], lo=0.05, hi=0.55),
           op('form', points=[[21, 31], [33, 25], [49, 21], [64, 21], [73, 24], [63, 27], [48, 27], [34, 30]], lo=0.05, hi=0.5, width=1.2),
           op('outline', points=[[39, 21], [61, 19]], closed=False, width=1.8),
           op('shadow', points=[[34, 30], [60, 27], [60, 34], [34, 36]], edge=[[34, 30], [60, 27]], reach=6, hi=0.7)]
    return [card(W, H, seed, 'brown', feet), card(W, H, seed + 1, 'gris', back), card(W, H, seed + 2, 'umber', legs),
            card(W, H, seed + 3, 'gris', sleeve), card(W, H, seed + 4, 'brown', skin), card(W, H, seed + 5, 'ocre', hat)]


def embers(seed):
    """The boniatos roasting in the fogón's front, half buried in the ash between the stones."""
    rnd = np.random.default_rng(seed)
    W, H = EMBERS
    ash = [op('form', points=[[22, H - 2], [34, H - 12], [60, H - 15], [96, H - 14], [124, H - 10], [132, H - 2]], lo=0.04, hi=0.4, passes=2),
           op('scribble', region=[[40, H - 4], [60, H - 9], [100, H - 8], [116, H - 3]], density=0.4)]
    tubers = []
    for a, b, w in (([34, H - 10], [70, H - 16], 13), ([62, H - 6], [102, H - 12], 15), ([96, H - 14], [126, H - 8], 11)):
        tubers += tuber(rnd, a, b, w)
    return [card(W, H, seed, 'gris', ash), card(W, H, seed + 1, 'crimson', tubers)]


def basket(seed):
    """Silvestre's jaba of yarey laid on its side, its mouth to the fire, boniatos spilling out of it."""
    rnd = np.random.default_rng(seed)
    W, H = 110, 56
    G = H - 2
    bag = [[60, G], [56, 30], [64, 12], [84, 6], [104, 12], [108, 32], [102, G]]
    weave = [op('form', points=bag, lo=0.05, hi=0.5, passes=1),
             op('hatch', region=bag, angle=45, spacing=4, lo=0.1, hi=0.4, passes=1),
             op('hatch', region=bag, angle=-45, spacing=4, lo=0.1, hi=0.4, passes=1),
             op('outline', points=[[66, 14], [74, 0], [92, 0], [100, 10]], closed=False, width=1.4),
             op('shadow', points=[[56, 30], [62, 30], [62, G], [56, G]], edge=[[60, 30], [60, G]], reach=8, hi=0.8)]
    tubers = []
    for a, b, w in (([10, G - 6], [44, G - 10], 14), ([36, G - 16], [64, G - 24], 13), ([30, G - 2], [58, G - 4], 10)):
        tubers += tuber(rnd, a, b, w)
    return [card(W, H, seed, 'ocre', weave), card(W, H, seed + 1, 'crimson', tubers)]


def roast(seed):
    """The pork Silvestre carried, a pernil hung from a spit across the fogón between two forked stakes driven into the bank;
    the spit's ends capped with balls where it turns in the forks."""
    rnd = np.random.default_rng(seed)
    W, H = ROAST
    G = H - 2
    sticks = []
    for x in (14, W - 14):
        sticks.append(op('tube', spine=[[x + rnd.uniform(-2, 2), G], [x, 52], [x, 40]], width=[7, 5], ribs=0))
        sticks.append(op('tube', spine=[[x, 44], [x - 9, 28]], width=[4, 3], ribs=0, cap2='fray'))
        sticks.append(op('tube', spine=[[x, 44], [x + 9, 30]], width=[4, 3], ribs=0, cap2='fray'))
    sticks.append(op('tube', spine=[[6, 40], [W / 2, 41], [W - 6, 39]], width=4, ribs=0, cap='ball', cap2='ball'))
    #--- A pernil hung from the spit by a cord, the rind crisp down its back, the bone out of the hock.
    sticks.append(op('outline', points=[[100, 41], [99, 48], [101, 54]], closed=False, width=1.4))
    leg = [[84, 56], [100, 50], [118, 54], [126, 66], [122, 80], [112, 92], [104, 100], [97, 100], [90, 90], [80, 76], [78, 64]]
    meat = [op('form', points=leg, along=[[100, 50], [100, 100]], lo=0.06, hi=0.65, passes=2),
            op('outline', points=[[118, 55], [125, 66], [121, 80], [111, 92]], closed=False, width=2.0),
            op('shadow', points=[[104, 60], [124, 66], [118, 86], [104, 96]], edge=[[110, 58], [104, 96]], reach=10, hi=0.6),
            op('outline', points=[[86, 62], [94, 68]], closed=False, width=1.0, weight=0.7),
            op('outline', points=[[88, 74], [97, 80]], closed=False, width=1.0, weight=0.7)]
    bone = [op('tube', spine=[[100, 96], [101, 106], [102, 112]], width=[6, 5], ribs=0, cap2='ball')]
    return [card(W, H, seed, 'brown', sticks), card(W, H, seed + 1, 'orange', meat), card(W, H, seed + 2, 'papel', bone)]


def canas(seed):
    """The cañas Silvestre carried, four stalks in a bundle tied with a leaf, laid on the bank: each a grooved pipe banded at its nodes."""
    rnd = np.random.default_rng(seed)
    W, H = 150, 30
    ops = []
    for k in range(4):
        y = H - 5 - k * 6 + rnd.uniform(-1, 1)
        x0, x1 = rnd.uniform(2, 10), rnd.uniform(W - 12, W - 3)
        nodes = sorted(rnd.uniform(0.12, 0.92, 4))
        ops.append(op('tube', spine=[[x0, y], [(x0 + x1) / 2, y - rnd.uniform(0, 2)], [x1, y - rnd.uniform(-1, 1)]], width=5, ribs=0,
                      bands=[round(float(n), 2) for n in nodes], hi=0.55))
    ops.append(op('form', points=[[70, 4], [78, 3], [80, 28], [72, 29]], lo=0.1, hi=0.7))
    ops.append(op('form', points=[[W - 8, 10], [W - 2, 2], [W - 18, 4]], lo=0.05, hi=0.5, passes=1))
    return [card(W, H, seed, 'olive', ops)]


DRAWINGS = [
    ('BP581LEYVA', 'L4: Abraham Leyva at the vera, facing west: yarey hat, the rosary at his neck, the Niña\'s hen hanging from his hand.', lambda: shrink(leyva(5811), MAN)),
    ('BP582SILVESTRE', 'L4: Silvestre crouched at the vera\'s fogón, facing west, turning the boniatos with a stick.', lambda: shrink(silvestre(5821), MAN, REACH)),
    ('BP583BONIATOS', 'L4: boniatos roasting in the ash at the front of the vera\'s fogón (BP571), as wide as it.', lambda: embers(5831)),
    ('BP584BASKET', 'L4: Silvestre\'s jaba of yarey on its side by the fire, boniatos spilling from it.', lambda: basket(5841),
     {'Pad': [0, 4, 4, 0]}),  # its handle and its far side ran off the card; l4.py sets it 4 higher
    ('BP585ROAST', 'L4: the pork on a spit across the vera\'s fogón between two forked stakes.', lambda: roast(5851)),
    ('BP586CANAS', 'L4: the cañas Silvestre carried, a bundle of four tied with a leaf, laid on the bank.', lambda: canas(5861)),
]


def build(only=()):
    entries = []
    for name, note, make, *extra in DRAWINGS:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(make()):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), **(extra[0] if extra else {})))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
