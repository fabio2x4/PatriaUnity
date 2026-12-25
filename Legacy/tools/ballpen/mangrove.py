"""The red mangrove at the Yaque's mouth in L1 and its roots over the channel (Fabio, 2026-11-20: the roots read as "a rectangle of roots
floating"; they must come from the tree and from the ground under it).

BP873MANGROVEARCH is the whole root mass, drawn in world place from ARCH, thin since his second look: roots out of the trunk's foot and the bank beside it, into the bank and down its
face, and long arching roots west from the trunk over the channel, held high where he hangs, then dropping into the shallows, with drop
roots hanging from them into the water. BP025ROOTS, the climbable's picture, is the part of it inside the climbable's box (CLIMB), cut by
build.py's Crop, so his hands are on a root wherever he hangs and the two meet without a seam. BP024MANGROVE is the trunk and crown only.
    py tools/ballpen/mangrove.py
    py tools/ballpen/build.py BP024MANGROVE BP873MANGROVEARCH --register
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, ART

#--- The arch drawing's world box (x, y, w, h); the climbable's box in world (l1_river.py: Position 8800, FAR_TOP - 163, Size 520x150).
ARCH = (8740, 330, 700, 390)
CLIMB = (8800, 355, 520, 150)
#--- The roots down the far bank's face, out of the water to its top: the climbable's box in world (l1_river.py).
BANK_CLIMB = (9240, 512, 64, 200)
#--- The trunk's middle in world x, the far bank's top (l1_river.FAR_TOP), the water's surface and the beds the roots plunge to.
TRUNK, BANK, BED = 9350, 518, 714


def P(pts):
    """World points into the arch drawing's pixels."""
    return [[x - ARCH[0], y - ARCH[1]] for x, y in pts]


def root(pts, w0, w1, **kw):
    return dict({'Op': 'tube', 'Spine': P(pts), 'Width': [w0, w1], 'Style': 'groove', 'Ribs': 0.25}, **kw)


def arch():
    """Fabio, 2026-11-20 (second look): thinner, and out of the trunk's foot and the ground beside it, not from high up the trunk."""
    ops = []
    #--- Furthest back: thin drop roots hanging from the high arch into the channel, and short prop roots east of the trunk into the bank.
    for k, (x, y) in enumerate(((8935, 376), (9030, 372), (9110, 374), (9180, 386), (9235, 404))):
        bend = (-6, 5, -4, 7, -5)[k]
        ops.append(root([[x, y], [x + bend, y + (BED - y) * 0.45], [x + bend * 0.3, BED]], 3.5, 2, Hi=0.8))
    ops += [root([[TRUNK + 10, 492], [9384, 502], [9404, BANK + 4]], 7, 4),
            root([[TRUNK + 8, 504], [9374, 512], [9382, BANK + 4]], 6, 4)]
    #--- Out of the bank's face under the trunk, rising west and over into the water, low.
    ops += [root([[9282, 590], [9252, 520], [9196, 470], [9120, 452], [9050, 466], [9000, 520], [8980, 620], [8978, BED]], 6, 4),
            root([[9280, 640], [9240, 590], [9170, 548], [9110, 548], [9078, 600], [9070, BED]], 5, 3)]
    #--- Out of the ground on the bank's top beside the trunk: up in an arch over the channel, down into the shallows.
    ops += [root([[9302, BANK + 2], [9290, 476], [9250, 432], [9170, 404], [9060, 398], [8960, 412], [8896, 452], [8866, 540], [8860, BED]], 9, 5),
            root([[9318, BANK + 2], [9300, 490], [9270, 456], [9230, 440]], 6, 4)]
    #--- Out of the trunk's foot: the high arch his hands are on, across the whole climbable, and down at its west end.
    ops += [root([[TRUNK - 12, 486], [9310, 446], [9262, 404], [9190, 380], [9080, 370], [8960, 370], [8870, 386], [8822, 440], [8806, 560], [8800, BED]], 10, 5),
            root([[TRUNK - 10, 500], [9314, 474], [9280, 440], [9220, 418], [9150, 414], [9100, 430], [9058, 480], [9040, 580], [9036, BED]], 8, 4)]
    #--- Down the bank's face into the water, the way out of the channel hand over hand (Fabio, 2026-12-14: "tree roots there that would
    #--- help"): out of the bank top beside the trunk, over its lip and down the face, inside BANK_CLIMB.
    ops += [root([[9306, BANK + 4], [9290, BANK + 14], [9276, 560], [9270, 620], [9266, 680], [9268, BED]], 9, 6),
            root([[9318, BANK + 6], [9296, BANK + 24], [9286, 580], [9280, 650], [9282, BED]], 6, 4, Hi=0.8),
            root([[9296, BANK + 8], [9272, BANK + 30], [9256, 600], [9252, 660], [9258, BED]], 5, 3, Hi=0.8)]
    #--- Prop roots from the foot into the bank top, flaring.
    ops += [root([[TRUNK - 12, 498], [9324, 510], [9312, BANK + 4]], 7, 4),
            root([[TRUNK - 2, 500], [TRUNK - 4, BANK + 6]], 9, 6)]
    #--- The collar where they leave the trunk, the machine's band; grass at the bank top among them.
    ops.append({'Op': 'tube', 'Spine': P([[TRUNK - 20, 480], [TRUNK + 20, 480]]), 'Width': 7, 'Style': 'groove', 'Ribs': 0.6, 'Hi': 0.7})
    ops.append({'Op': 'grass', 'Line': P([[9290, BANK], [9440, BANK + 2]]), 'Spacing': [14, 30], 'Height': [6, 14]})
    return {'Size': [ARCH[2], ARCH[3]], 'Seed': 873, 'Paper': 'gris', 'Weight': 'heavy', 'Ops': ops}


def mangrove():
    """The trunk on the bank's top and the crown over the river; the roots are the arch's."""
    doc = json.load(open(os.path.join(ART, 'ballpen', 'BP024MANGROVE.json'), encoding='utf-8'))
    #--- The three stick roots it was drawn with go; the trunk (Bands) and the rest stay as they were.
    doc['Ops'] = [o for o in doc['Ops'] if not (o['Op'] == 'tube' and o['Spine'][0][1] == 300)]
    doc['Note'] = "A red mangrove on the Yaque's far bank (L1): the trunk on the cut bank's top, the crown over the river. Its roots are BP873MANGROVEARCH."
    return doc


def main():
    write('BP024MANGROVE', mangrove())
    write('BP873MANGROVEARCH', dict({'Note': "The mangrove's roots in L1, in world place (mangrove.ARCH): out of its foot into the bank and over the Yaque."}, **arch()))
    x0, y0 = CLIMB[0] - ARCH[0], CLIMB[1] - ARCH[1]
    upsert([{'Name': 'BP873MANGROVEARCH', 'Note': "The mangrove's roots over the Yaque in L1: from its trunk into the bank and arching over the channel into the shallows."},
            {'Name': 'BP025ROOTS', 'Note': "The climbable across the Yaque: BP873MANGROVEARCH inside the climbable's box.", 'From': 'BP873MANGROVEARCH',
             'Crop': [x0, y0, x0 + CLIMB[2], y0 + CLIMB[3]]},
            {'Name': 'BP1882BANKROOTS', 'Note': "The climbable up the Yaque's far bank out of the water: BP873MANGROVEARCH inside its box.", 'From': 'BP873MANGROVEARCH',
             'Crop': [BANK_CLIMB[0] - ARCH[0], BANK_CLIMB[1] - ARCH[1], BANK_CLIMB[0] - ARCH[0] + BANK_CLIMB[2], BANK_CLIMB[1] - ARCH[1] + BANK_CLIMB[3]]}])
    print('wrote BP024MANGROVE, BP873MANGROVEARCH; BP025ROOTS and BP1882BANKROOTS cut from it')


if __name__ == '__main__':
    main()
