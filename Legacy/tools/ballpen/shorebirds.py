"""Sandpipers on L3's wet sand (Fabio, 2026-12-06: "birds eating small crustaceos"): the zarapicos of every Cuban beach, running at the
water's edge and probing the sand for the small crabs and sand fleas in it.

Played by the Pigeons creature (WorldObjects/Creatures/Pigeons.cs) on its own rig, as square.py's pigeons are: the parts drawn at three
times the size seen and printed at a third, each about its own pivot, the pivots written as <prefix>.rig.json. The rig's numbers tell the
creature it is not a pigeon: no head bob (Bob 0), never a display (Display 0), quick little runs (Pace, Steps).

- Body: plump, a short tail, the back grey-brown and scaled in rows, white under; the folded wing's dark edge.
- Head: round, a dark stripe through the eye, the bill long, straight and fine, so a peck reaches into the sand; the eye a ribbed socket.
- Wing: pointed, the white bar along it that shows when they flush.
- Leg: long and thin, dark olive.

    py tools/ballpen/shorebirds.py
    py tools/ballpen/build.py BP1430SANDPIPERBODY BP1430SANDPIPERHEAD BP1430SANDPIPERWING BP1431SANDPIPERBODY BP1431SANDPIPERHEAD
        BP1431SANDPIPERWING BP1432SANDPIPERLEG BP1432SANDPIPERSHADOW --register
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buildings import op
from palmar import write, upsert
import json

from square import IMAGES, card, ellipse, line, plain
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

B_BODY, B_HEAD, B_WING, B_LEG = (100, 64), (84, 54), (50, 82), (14, 34)
#--- Two plumages: the grey-brown of winter and a warmer, darker one, on their cards; how dark each is laid.
PLUMAGES = {'BP1430SANDPIPER': ('gris', 0.08, 'grey-brown'), 'BP1431SANDPIPER': ('snag', 0.16, 'warm brown')}
RIG = {'Body': {'Origin': [54, 50], 'NeckAt': [76, 30], 'ShoulderAt': [50, 26], 'FarLegAt': [50, 48], 'LegAt': [58, 50]},
       'Head': {'Origin': [18, 44], 'BeakAt': [80, 30]},
       'Wing': {'Origin': [40, 74]},
       'Leg': {'Origin': [7, 2], 'FootAt': [7, 32]},
       'Shadow': {'Origin': [40, 8]}}
NUMBERS = {'Bob': 0, 'Display': 0, 'Pace': 2.4, 'Steps': 9.0}


def body(paper, dark, seed):
    W, H = B_BODY
    whole = [[14, 30], [26, 22], [46, 17], [64, 17], [78, 24], [84, 34], [80, 44], [66, 52], [46, 54], [30, 50], [16, 40]]
    tail = [[2, 30], [16, 26], [20, 34], [16, 38], [4, 36]]
    back = [[16, 30], [28, 22], [48, 17], [66, 18], [78, 26], [72, 34], [52, 36], [30, 36], [18, 36]]
    ops = [op('form', points=tail, along=[[18, 32], [2, 33]], lo=0.35 + dark, hi=0.95, width=1.3),
           op('form', points=whole, along=[[14, 36], [84, 30]], lo=0.0, hi=0.4, width=1.6),
           op('form', points=back, along=[[72, 28], [16, 34]], lo=0.2 + dark, hi=0.85, width=1.3),
           op('shadow', points=[[34, 44], [62, 42], [76, 44], [64, 52], [44, 54]], edge=[[34, 44], [60, 43], [74, 40]], reach=8, hi=0.5)]
    #--- The scaled back: small arcs in rows, each feather's pale edge.
    for row, y in enumerate((22, 27, 32)):
        for k in range(5):
            x = 26 + k * 10 + (row % 2) * 5
            ops.append(line([x - 4, y], [x, y + 2.5], [x + 4, y], w=0.8, weight=0.6))
    ops.append(line([18, 37], [40, 38], [62, 36], w=1.1, weight=0.9))
    return [card(W, H, seed, paper, ops)]


def head(paper, dark, seed):
    """The round head on a short neck, the bill long and fine, a dark line through the eye."""
    W, H = B_HEAD
    skull = [[4, 46], [6, 34], [10, 24], [18, 18], [28, 16], [36, 20], [40, 28], [36, 36], [30, 42], [26, 50]]
    ops = [op('form', points=skull, along=[[16, 46], [26, 18]], lo=0.0 + dark, hi=0.6, width=1.4),
           op('hatch', region=[[10, 24], [18, 18], [28, 16], [34, 20], [24, 24], [12, 30]], angle=10, lo=0.3, hi=0.8),
           op('outline', points=[[14, 28], [24, 27], [38, 28]], width=1.6, weight=1.0)]
    bill = [op('form', points=[[37, 27], [80, 30], [37, 32]], lo=0.6, hi=1.0, width=0.9), line([38, 29.5], [79, 30.2], w=0.6, weight=0.5)]
    eye = [op('port', at=[28, 26], r=3.0, ribbed=True)]
    return [card(W, H, seed, paper, ops), card(W, H, seed + 1, 'gris', bill), card(W, H, seed + 2, 'orange', eye)]


def wing(paper, dark, seed):
    """The wing up from the shoulder, pointed, the white bar along its middle."""
    W, H = B_WING
    blade = [[44, 76], [45, 56], [42, 34], [36, 14], [28, 2], [22, 4], [16, 14], [10, 28], [8, 44], [12, 58], [22, 70], [34, 78]]
    ops = [op('form', points=blade, along=[[40, 76], [26, 4]], lo=0.15 + dark, hi=0.85, width=1.4),
           op('form', points=[[36, 70], [38, 40], [30, 14], [26, 16], [32, 40], [30, 70]], lo=0.0, hi=0.05, width=0.8)]
    for k in range(5):
        ops.append(line([40 - k * 3, 46 - k * 3], [30 - k * 5, 6 + k * 8], w=0.8, weight=0.6))
    return [card(W, H, seed, paper, ops)]


def leg(seed):
    W, H = B_LEG
    x = W / 2
    return [card(W, H, seed, 'lichen', [op('tube', spine=[[x, 2], [x, 30]], width=2.4, ribs=0, hi=0.8),
                                        op('tube', spine=[[x - 5, 31], [x + 6, 31]], width=2.0, ribs=0, hi=0.8),
                                        op('tube', spine=[[x, 30], [x - 3, 33]], width=1.6, ribs=0, hi=0.8)])]


def shadow(seed):
    return [card(80, 16, seed, 'papel', [op('scribble', region=ellipse(40, 8, 26, 4, 14), density=0.5)])]


def drawings():
    out = []
    for k, (prefix, (paper, dark, who)) in enumerate(PLUMAGES.items()):
        base = 14301 + k * 10
        out += [(prefix + 'BODY', f'A sandpiper, {who}: its body and folded wing; a part of the Pigeons rig.', body(paper, dark, base)),
                (prefix + 'HEAD', f'A sandpiper, {who}: its head and long bill, the eye a ribbed socket; a part of the Pigeons rig.', head(paper, dark, base + 1)),
                (prefix + 'WING', f'A sandpiper, {who}: a wing spread, its white bar; a part of the Pigeons rig.', wing(paper, dark, base + 5))]
    out += [('BP1432SANDPIPERLEG', "A sandpiper's long leg and foot; a part of the Pigeons rig.", leg(14321)),
            ('BP1432SANDPIPERSHADOW', "The shadow under a sandpiper on the wet sand; a part of the Pigeons rig.", shadow(14322))]
    return out


def write_rigs():
    for prefix in PLUMAGES:
        rig = dict(Note="Each part's pivot (Origin) and where the next one hangs, in that part's own pixels. Written by tools/ballpen/shorebirds.py.",
                   Parts=RIG, Leg='BP1432SANDPIPERLEG', Shadow='BP1432SANDPIPERSHADOW', **NUMBERS)
        with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(rig, f, indent=1)
            f.write('\n')


def build():
    write_rigs()
    entries = []
    for name, note, cards in drawings():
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
    build()
