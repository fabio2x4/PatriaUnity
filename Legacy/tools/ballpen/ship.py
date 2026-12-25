"""The Nordstrand at Cabo Haitiano's quay (Fabio, 2026-10-29: the old stand-in decks were "all high flat ground... too high, too
boring"): a German fruit steamer that also carried sail, drawn in pen and laid by tools/levels/l2_ship.py.

The hull in pieces he walks on (the forecastle, the fore well deck, the waist, the thin deck over the hold, the poop with its
taffrail), the hold's floor, the deckhouse with the bridge and funnel, two masts with their stays and furled sails, the near rail in
front of him, and the deck's things: ventilators, the steam winch, the windlass, the davits with the boat, the helm, the ensign, a
rope ladder up the mast and its crosstrees, a sailor with a lantern, tackle hanging into the view, the mooring hawser.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/ship.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
import canada
from buildings import op, box, under, curve

#--- Where the deck lies in each hull piece's picture (the top PAD rows are clear, as the old decks were), and the world's
#--- waterline, which the pieces draw at their own height.
PAD = 6
WATER = 1000
#--- Each piece's world top, so the waterline lands at one height in all of them.
TOPS = {'BP203HULLBOW': 554, 'BP204HULLFORE': 614, 'BP205HULLMID': 614, 'BP207HULLPOOP': 334}
#--- The bottom every hull piece reaches, under the deepest the view sinks (the hold).
BOTTOM = 1310
#--- The poop's deck in its picture: under the taffrail, which stands at the top.
POOP_DECK = 226
#--- Lights, in picture pixels: the wheelhouse window, a masthead lantern, the sailor's lantern.
WHEELHOUSE_LIGHT = (700, 262)
MASTHEAD_LIGHT = {'fore': (1100, 120), 'main': (500, 120)}
SAILOR_LIGHT = (38, 74)
#--- The deckhouse: its roof (the bridge deck he climbs to) and the funnel's mouth, in picture pixels.
HOUSE_ROOF = 330
FUNNEL_TOP = (370, 14)


def hull(W, top, deck=PAD, bow=False, stern=False):
    """A piece of the hull seen from the quay side: the deck's edge, riveted plates darkening down to the waterline, a row of
    portholes, scuppers; under the water, the plates dark and the ripples paper."""
    H = BOTTOM - top
    water = WATER - top
    ops = []
    x0 = 0
    if stern:
        #--- The taffrail: the stern raised over the poop deck, the stop at the ship's end.
        ops += [op('wall', points=box(W - 70, 2, W, deck)),
                op('courses', points=box(W - 70, 2, W, deck), course=12, angle=90, joints=False, weight=0.6),
                op('form', points=box(W - 76, 0, W, 10), sharp=True, fine=True, lo=0.1, hi=0.5)]
    ops += [op('wall', points=box(x0, deck + 14, W, H), lo=0.38, hi=0.78),
            #--- The freighter's black: a second pass of tone over the plates, the seams and rivets drawn on it.
            op('hatch', region=box(x0, deck + 14, W, water), lo=0.18, hi=0.36),
            op('courses', points=box(x0, deck + 14, W, water), course=44, block=168, weight=0.6),
            op('form', points=box(x0, deck, W, deck + 14), sharp=True, fine=True, lo=0.04, hi=0.35),
            op('tube', spine=[[x0, deck + 16], [W, deck + 16]], width=9, style='groove', ribs=0.5, hi=0.8),
            under(x0, W, deck + 20, 22)]
    for y in range(deck + 14 + 44, water, 44):
        ops.append(op('rivets', path=[[x0 + 6, y - 4], [W - 6, y - 4]], spacing=12, r=1.2))
    for x in range(x0 + 60, W - 30, 90):
        ops.append(op('dot', at=[x, deck + 26], r=2.4))
    for x in range(x0 + 110, W - 60, 170):
        if bow and x < 150:
            continue
        ops.append(op('port', at=[x, deck + 74], r=9, ribbed=True))
    #--- Under the waterline: the plates darker, the water's ripples left in paper across them.
    ops.append(op('hatch', region=box(x0, water, W, H), lo=0.5, hi=0.9))
    rnd = np.random.default_rng(W + top)
    for y in range(water, H, 9):
        for x in rnd.uniform(0, W, max(2, W // 160)):
            ops.append(op('fill', points=r1v([[x, y], [x + rnd.uniform(40, 120), y], [x + 60, y + 2]])))
    ops.append(op('outline', points=[[x0, water], [W, water]], width=1.4))
    if bow:
        #--- The plumb stem, the hawsepipe and the anchor hung in it.
        ops += [op('tube', spine=[[6, deck], [6, H]], width=14, style='groove', ribs=0.4, hi=0.8),
                op('port', at=[60, deck + 44], r=14, ribbed=True),
                op('tube', spine=[[60, deck + 56], [62, deck + 170]], width=10, style='groove', ribs=0.5, hi=0.8),
                op('tube', spine=[[34, deck + 70], [88, deck + 70]], width=6, style='groove', ribs=0.6, cap='ball', cap2='ball'),
                op('tube', spine=[[24, deck + 140], [36, deck + 172], [62, deck + 180], [88, deck + 172], [100, deck + 140]], width=8, style='groove', ribs=0.5),
                op('form', points=[[18, deck + 128], [30, deck + 140], [20, deck + 146]], lo=0.2, hi=0.8),
                op('form', points=[[106, deck + 128], [94, deck + 140], [104, deck + 146]], lo=0.2, hi=0.8)]
    if stern:
        ops.append(op('tube', spine=[[W - 6, 2], [W - 6, H]], width=12, style='groove', ribs=0.4, hi=0.8))
    return dict(Size=[W, H], Seed=W + top, Paper='gris', Ops=ops)


def r1v(points):
    return [r1(p) for p in points]


def deck_aft(W):
    """The deck over the hold, planks only, so the hold shows under it when the view sinks: its edge seen end on, the beams' ends."""
    ops = [op('form', points=box(0, PAD, W, 40), sharp=True, fine=True, lo=0.06, hi=0.45),
           op('tube', spine=[[0, PAD + 4], [W, PAD + 4]], width=7, style='groove', ribs=0.5, hi=0.8)]
    for x in range(30, W - 20, 60):
        ops.append(op('outline', points=[[x, PAD + 9], [x, 38]], width=0.8, weight=0.7))
    for x in range(80, W - 40, 160):
        ops.append(op('port', at=[x, 26], r=5, ribbed=True))
    return dict(Size=[W, 40], Seed=W, Paper='brown', Ops=ops)


def hold_floor(W):
    """The floor of the hold among the stowed fruit: planks over the bilge, the hull's ribs going down into it."""
    H = BOTTOM - 1114
    ops = [op('wall', points=box(0, 20, W, H), lo=0.3, hi=0.75)]
    for x in range(40, W, 120):
        ops.append(op('tube', spine=[[x, 20], [x + 6, H]], width=20, style='groove', ribs=0.4, hi=0.75))
    ops += [op('form', points=box(0, PAD, W, 20), sharp=True, fine=True, lo=0.06, hi=0.45),
            op('courses', points=box(0, PAD, W, 20), course=14, block=120, weight=0.55),
            under(0, W, 20, 24)]
    return dict(Size=[W, H], Seed=W, Paper='brown', Ops=ops)


def hold(seed):
    """The inside of the hold seen through the cut-away, far and dark: the hull's ribs curving down to the floor, stringers along them,
    bunches of green bananas and crates of fruit stowed against the far side."""
    rnd = np.random.default_rng(seed)
    W, H = 2300, 540
    ops = [op('wall', points=box(0, 0, W, H), lo=0.45, hi=0.8)]
    for y in (120, 300):
        ops.append(op('tube', spine=[[0, y], [W, y]], width=14, style='groove', ribs=0.3, hi=0.7))
    for x in range(60, W, 110):
        ops.append(op('tube', spine=r1v([[x, 0], [x + 4, H * 0.6], [x + 22, H]]), width=[22, 16], style='groove', ribs=0.35, hi=0.7))
        ops.append(op('rivets', path=[[x - 6, 20], [x - 6, H - 30]], spacing=18, r=1.2))
    #--- The stowed fruit along the far side: bunches like lumps, crates between.
    x = 30
    while x < W - 120:
        if rnd.random() < 0.35:
            w = rnd.uniform(80, 110)
            ops.append(op('form', points=box(x, H - 90, x + w, H - 4), sharp=True, lo=0.3, hi=0.75))
            ops.append(op('outline', points=[[x + 4, H - 86], [x + w - 4, H - 8]], width=1.0))
        else:
            w = rnd.uniform(50, 80)
            pts = [[x, H - 4], [x - 4, H - 50], [x + w * 0.2, H - 110], [x + w * 0.6, H - 130], [x + w, H - 100], [x + w + 4, H - 4]]
            ops.append(op('form', points=r1v(pts), lo=0.35, hi=0.8))
            for k in range(3):
                ops.append(op('outline', points=r1v([[x + w * (0.2 + 0.3 * k), H - 110], [x + w * (0.25 + 0.3 * k), H - 10]]), width=0.8))
        x += w + rnd.uniform(10, 60)
    ops.append(op('port', at=[1150, 200], r=16, ribbed=True))
    return dict(Size=[W, H], Seed=seed, Paper='brown', Ops=ops)


def deckhouse():
    """The deckhouse amidships: planked walls with doors and portholes, a lifeboat on its roof, the wheelhouse lit, the funnel
    raked aft behind them with its steam pipe, a rail round the bridge deck he can climb to."""
    W, H = 1000, 510
    fx, fy = FUNNEL_TOP
    roof = HOUSE_ROOF
    ops = [
        #--- The funnel first, so the house covers its foot.
        op('form', points=[[fx - 56, roof], [fx + 44, roof], [fx + 60, fy], [fx - 40, fy]], sharp=True, lo=0.25, hi=0.7),
        op('hatch', region=[[fx - 40, fy + 2], [fx + 60, fy + 2], [fx + 57, fy + 46], [fx - 43, fy + 46]], lo=0.8, hi=0.95),
        op('outline', points=[[fx - 43, fy + 46], [fx + 57, fy + 46]], width=1.6),
        op('tube', spine=[[fx - 48, fy + 120], [fx + 52, fy + 120]], width=12, style='groove', ribs=0.5, hi=0.8),
        op('tube', spine=[[fx + 70, roof], [fx + 80, fy + 40]], width=8, style='groove', ribs=0.5, bands=[0.5], cap2='socket'),
        op('wall', points=box(40, roof, 960, H), grain=90),
        op('courses', points=box(40, roof, 960, H), course=12, angle=90, joints=False, weight=0.55),
        op('wall', points=box(560, 226, 860, roof)),
        op('form', points=box(548, 212, 872, 228), sharp=True, fine=True, lo=0.12, hi=0.55),
        under(560, 860, 228, 18),
    ]
    for x in (586, 668, 750):
        ops.append(op('opening', at=[x, 244], size=[60, 48], depth=8))
    #--- The lifeboat on its chocks on the roof, west of the funnel.
    ops += [op('form', points=[[90, 290], [270, 290], [250, 318], [110, 318]], along=[[90, 300], [270, 300]], lo=0.06, hi=0.6),
            op('tube', spine=[[90, 290], [270, 290]], width=6, style='groove', ribs=0.5),
            op('form', points=box(120, 318, 140, roof), sharp=True, lo=0.1, hi=0.6),
            op('form', points=box(220, 318, 240, roof), sharp=True, lo=0.1, hi=0.6)]
    #--- The roof's edge and the rail round the bridge deck.
    ops += [op('form', points=box(30, roof - 2, 970, roof + 12), sharp=True, fine=True, lo=0.1, hi=0.5),
            under(40, 960, roof + 12, 26)]
    for x in range(40, 961, 40):
        ops.append(op('tube', spine=[[x, roof - 34], [x, roof - 2]], width=4, style='groove', ribs=0.7, hi=0.7, contour=0.9))
    ops.append(op('tube', spine=[[34, roof - 34], [966, roof - 34]], width=6, style='groove', ribs=0.5, hi=0.7))
    for x in (130, 500):
        ops.append(op('opening', at=[x, 372], size=[64, 138], depth=10, door=True, plank=8))
    for x in (290, 380, 640, 730, 820, 900):
        ops.append(op('port', at=[x, 420], r=11, ribbed=True))
    #--- The cowl ventilators beside the funnel.
    for x in (470, 520):
        ops += [op('tube', spine=[[x, roof], [x, roof - 70]], width=16, style='groove', ribs=0.5, hi=0.8),
                op('form', points=[[x - 10, roof - 66], [x - 12, roof - 92], [x + 4, roof - 104], [x + 26, roof - 98], [x + 22, roof - 70]], lo=0.1, hi=0.7)]
    return dict(Size=[W, H], Seed=2080, Paper='papel', Ops=ops)


def hatch_cover():
    """The hatch's boards battened down under the tarred cloth, wedged at both ends: only a lever lifts them."""
    W, H = 170, 24
    ops = [op('form', points=box(0, 0, W, H), sharp=True, fine=True, lo=0.12, hi=0.55),
           op('hatch', region=box(4, 4, W - 4, H - 3), lo=0.22, hi=0.42)]
    for x in range(26, W - 16, 26):
        ops.append(op('outline', points=[[x, 9], [x, H - 3]], width=0.8, weight=0.7))
    ops.append(op('tube', spine=[[2, 6], [W - 2, 6]], width=6, style='groove', ribs=0.5, hi=0.8))
    for x0 in (3, W - 15):
        ops.append(op('form', points=[[x0, 10], [x0 + 12, 10], [x0 + 6, H - 2]], sharp=True, lo=0.2, hi=0.7, width=1.2))
    return dict(Size=[W, H], Seed=2770, Paper='brown', Ops=ops)


def scuttle(open_=False):
    """The scuttle over the hold's ladder, shut flush with the deck, or swung up on its hinge: it opens only from below."""
    W, H = (16, 104) if open_ else (110, 14)
    ops = [op('form', points=box(0, 0, W, H), sharp=True, fine=True, lo=0.12, hi=0.55)]
    for k in range(1, 4):
        if open_:
            ops.append(op('outline', points=[[3, k * H // 4], [W - 3, k * H // 4]], width=0.8, weight=0.7))
        else:
            ops.append(op('outline', points=[[k * W // 4, 3], [k * W // 4, H - 3]], width=0.8, weight=0.7))
    return dict(Size=[W, H], Seed=2780 + open_, Paper='brown', Ops=ops)


def bridge_deck():
    """The deckhouse's roof edge alone, the one-way bridge deck."""
    return dict(Size=[940, 14], Seed=2090, Paper='brown', Ops=[
        op('form', points=box(0, 1, 940, 13), sharp=True, fine=True, lo=0.1, hi=0.5)])


def mast(W, mx, seed):
    """A mast with its rigging: crosstrees, the gaff with its sail furled, the boom, shrouds, a stay forward to x 0 and one aft to W,
    the masthead lantern. The deck is the drawing's foot."""
    H = 780
    ops = [op('tube', spine=[[mx, H], [mx, 10]], width=[30, 16], style='groove', ribs=0.35, hi=0.8, bands=[0.25, 0.7], cap2='ball'),
           op('tube', spine=[[mx - 70, 180], [mx + 70, 180]], width=10, style='groove', ribs=0.5, hi=0.8)]
    for a, b in (([mx, 30], [2, H - 20]), ([mx, 30], [W - 2, H - 20])):
        ops.append(op('outline', points=[a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 12], b], width=1.4))
    for s in (-1, 1):
        ops.append(op('outline', points=[[mx + s * 68, 182], [mx + s * 120, H - 4]], width=1.2))
        ops.append(op('outline', points=[[mx + s * 40, 182], [mx + s * 76, H - 4]], width=1.0))
    #--- The gaff and the sail furled along the boom, both aft.
    ops += [op('tube', spine=[[mx + 10, 300], [mx + 300, 230]], width=8, style='groove', ribs=0.5),
            op('outline', points=[[mx + 300, 232], [mx + 340, 560]], width=1.0),
            op('tube', spine=[[mx + 10, 600], [mx + 360, 620]], width=9, style='groove', ribs=0.5),
            op('form', points=r1v([[mx + 20, 590], [mx + 120, 578], [mx + 220, 584], [mx + 340, 600], [mx + 344, 616], [mx + 220, 610], [mx + 100, 606], [mx + 20, 610]]),
               along=[[mx + 20, 600], [mx + 340, 610]], lo=0.04, hi=0.5)]
    for x in range(mx + 50, mx + 340, 50):
        ops.append(op('outline', points=[[x, 582], [x + 4, 612]], width=1.0))
    lx, ly = MASTHEAD_LIGHT['fore' if mx > W / 2 else 'main']
    ops += [op('outline', points=[[mx, 110], [lx, ly - 10]], width=0.8),
            op('form', points=[[lx - 7, ly - 10], [lx + 7, ly - 10], [lx + 5, ly + 10], [lx - 5, ly + 10]], sharp=True, lo=0.0, hi=0.1, passes=1)]
    return dict(Size=[W, H], Seed=seed, Paper='brown', Ops=ops)


def rail():
    """The near rail along the deck, in front of him: stanchions, two rails, riveted feet. Repeats along the ship."""
    W, H = 800, 64
    ops = []
    for x in range(20, W, 80):
        ops += [op('tube', spine=[[x, H], [x, 6]], width=6, style='groove', ribs=0.6, hi=0.75),
                op('dot', at=[x - 5, H - 4], r=1.4), op('dot', at=[x + 5, H - 4], r=1.4)]
    ops += [op('tube', spine=[[0, 6], [W, 6]], width=7, style='groove', ribs=0.5, hi=0.8),
            op('tube', spine=[[0, 34], [W, 34]], width=4, ribs=0)]
    return dict(Size=[W, H], Seed=2120, Paper='brown', Ops=ops)


def vent(seed):
    """A cowl ventilator: a grooved pipe up out of the deck, its bell mouth turned to the wind, dark inside."""
    return dict(Size=[90, 160], Seed=seed, Paper='papel', Ops=[
        op('tube', spine=[[34, 160], [34, 60]], width=22, style='groove', ribs=0.45, hi=0.8, bands=[0.15]),
        op('form', points=[[18, 64], [14, 30], [30, 8], [62, 6], [84, 22], [80, 62], [52, 66]], lo=0.06, hi=0.6),
        op('form', points=[[56, 18], [76, 24], [74, 54], [56, 56]], lo=0.6, hi=0.95),
        op('port', at=[34, 120], r=6, ribbed=True)])


def winch():
    """The steam winch on the after deck: a drum wound with rope, a gear wheel, its cylinder and a steam pipe."""
    return dict(Size=[180, 110], Seed=2140, Paper='gris', Ops=[
        op('form', points=box(6, 92, 174, 110), sharp=True, lo=0.1, hi=0.6),
        op('tube', spine=[[20, 64], [110, 64]], width=40, style='groove', ribs=0.2, hi=0.8),
        op('port', at=[132, 60], r=26, ribbed=True),
        op('tube', spine=[[150, 92], [168, 40]], width=18, style='groove', ribs=0.5, hi=0.8, bands=[0.5]),
        op('tube', spine=[[166, 40], [168, 4]], width=6, style='groove', ribs=0.6, cap2='socket'),
        op('form', points=[[14, 92], [24, 70], [44, 70], [40, 92]], sharp=True, lo=0.1, hi=0.6),
        op('form', points=[[90, 92], [100, 70], [120, 70], [116, 92]], sharp=True, lo=0.1, hi=0.6)])


def windlass():
    """The anchor windlass on the forecastle: its barrel, the chain led forward to the hawse, a gypsy wheel."""
    return dict(Size=[210, 80], Seed=2150, Paper='gris', Ops=[
        op('track', path=[[0, 70], [60, 58], [100, 50]], width=12, rung=6),
        op('form', points=box(70, 66, 200, 80), sharp=True, lo=0.1, hi=0.6),
        op('tube', spine=[[90, 46], [190, 46]], width=30, style='groove', ribs=0.25, hi=0.8),
        op('port', at=[140, 46], r=20, ribbed=True),
        op('tube', spine=[[96, 66], [104, 30]], width=10, style='groove', ribs=0.5),
        op('tube', spine=[[184, 66], [176, 30]], width=10, style='groove', ribs=0.5)])


def davits():
    """The davits at the stern and the boat hung in them: two arms curving out over the side, the falls down to the boat."""
    return dict(Size=[340, 320], Seed=2160, Paper='brown', Ops=[
        op('tube', spine=[[50, 320], [50, 60], [70, 24], [110, 16]], width=[16, 10], style='groove', ribs=0.4, hi=0.8, cap2='ball'),
        op('tube', spine=[[290, 320], [290, 60], [270, 24], [230, 16]], width=[16, 10], style='groove', ribs=0.4, hi=0.8, cap2='ball'),
        op('outline', points=[[108, 22], [104, 150]], width=1.2),
        op('outline', points=[[232, 22], [236, 150]], width=1.2),
        op('form', points=[[60, 150], [280, 150], [262, 196], [220, 210], [120, 210], [78, 196]], along=[[60, 172], [280, 172]], lo=0.06, hi=0.7),
        op('tube', spine=[[60, 150], [280, 150]], width=7, style='groove', ribs=0.5),
        op('rivets', path=[[90, 176], [250, 176]], spacing=16, r=1.4),
        op('port', at=[104, 152], r=5, ribbed=True),
        op('port', at=[236, 152], r=5, ribbed=True)])


def helm():
    """The helm at the stern: a spoked wheel on its pedestal, the hub a socket."""
    ops = [op('form', points=[[34, 140], [66, 140], [60, 70], [40, 70]], sharp=True, lo=0.08, hi=0.6)]
    for a in np.linspace(0, np.pi, 4, endpoint=False):
        dx, dy = np.cos(a) * 44, np.sin(a) * 44
        ops.append(op('outline', points=r1v([[50 - dx, 50 - dy], [50 + dx, 50 + dy]]), width=2.2))
    ops += [op('tube', spine=r1v([[50 + 34 * np.cos(t), 50 + 34 * np.sin(t)] for t in np.linspace(0, 2 * np.pi, 25)]), width=7, style='groove', ribs=0.5, hi=0.8),
            op('port', at=[50, 50], r=9, ribbed=True)]
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        ops.append(op('ball', at=r1([50 + 46 * np.cos(a), 50 + 46 * np.sin(a)]), r=3.5))
    return dict(Size=[100, 140], Seed=2170, Paper='brown', Ops=ops)


def ensign():
    """The ensign at the taffrail, Germany's of 1895, black, white and red in bands, lifting a little in the night air."""
    wave = lambda y: [[14, y], [50, y + 6], [90, y - 2], [134, y + 6]]
    return dict(Size=[140, 300], Seed=2180, Paper='papel', Ops=[
        op('tube', spine=[[10, 300], [10, 6]], width=6, style='groove', ribs=0.6, cap2='ball'),
        op('form', points=r1v(wave(16) + wave(110)[::-1]), lo=0.02, hi=0.25),
        op('hatch', region=r1v(wave(18) + wave(46)[::-1]), lo=0.8, hi=0.95),
        op('hatch', region=r1v(wave(80) + wave(108)[::-1]), lo=0.3, hi=0.6)])


def ratline():
    """One rung of the rope ladder up the mast, repeated down its length."""
    return dict(Size=[70, 26], Seed=2190, Paper='brown', Ops=[
        op('tube', spine=[[8, 0], [8, 26]], width=3.4, ribs=0),
        op('tube', spine=[[62, 0], [62, 26]], width=3.4, ribs=0),
        op('tube', spine=[[8, 13], [35, 15], [62, 13]], width=3.4, ribs=0),
        op('dot', at=[8, 13], r=2.2), op('dot', at=[62, 13], r=2.2)])


def crosstrees():
    """The crosstrees, the one-way perch at the top of the rope ladder."""
    return dict(Size=[160, 14], Seed=2200, Paper='brown', Ops=[
        op('form', points=box(0, 1, 160, 13), sharp=True, fine=True, lo=0.1, hi=0.5),
        op('rivets', path=[[10, 7], [150, 7]], spacing=20, r=1.4)])


def sailor(o, k):
    """A sailor walking right, a cap, a jacket, a lantern held low at SAILOR_LIGHT; two steps. A silhouette for a Flock that Walks."""
    P = lambda pts: [[x + o, y] for x, y in pts]
    lx, ly = SAILOR_LIGHT
    legs = [[10, 110], [16, 76], [24, 76], [30, 110], [24, 110], [20, 86], [16, 110]] if k == 0 else [[4, 110], [14, 76], [26, 76], [36, 110], [28, 110], [20, 88], [12, 110]]
    return [{'Op': 'form', 'Points': P(legs), 'Lo': 0.1, 'Hi': 0.8},
            {'Op': 'form', 'Points': P([[10, 78], [8, 40], [14, 26], [26, 24], [32, 38], [30, 78]]), 'Lo': 0.1, 'Hi': 0.8},
            {'Op': 'form', 'Points': P([[14, 26], [14, 12], [20, 8], [28, 12], [28, 24]]), 'Lo': 0.1, 'Hi': 0.8},
            {'Op': 'form', 'Points': P([[12, 12], [16, 4], [28, 4], [32, 10]]), 'Lo': 0.2, 'Hi': 0.9},
            {'Op': 'tube', 'Spine': P([[28, 36], [36, 52], [lx, ly - 10]]), 'Width': 5, 'Ribs': 0},
            {'Op': 'form', 'Points': P([[lx - 5, ly - 8], [lx + 5, ly - 8], [lx + 4, ly + 6], [lx - 4, ly + 6]]), 'Sharp': True, 'Lo': 0.0, 'Hi': 0.1, 'Passes': 1}]


def tackle(seed):
    """Tackle hanging into the view in front from the rigging overhead: the fall, a double block, the hook."""
    return dict(Size=[80, 480], Seed=seed, Paper='brown', Ops=[
        op('tube', spine=[[34, 0], [36, 200], [36, 390]], width=4, ribs=0),
        op('tube', spine=[[48, 0], [50, 180], [46, 390]], width=3, ribs=0),
        op('form', points=[[22, 386], [58, 386], [62, 410], [58, 438], [22, 438], [18, 410]], along=[[40, 386], [40, 438]], lo=0.08, hi=0.7),
        op('port', at=[40, 404], r=7, ribbed=True),
        op('tube', spine=[[40, 438], [40, 452], [34, 466], [44, 474], [52, 464]], width=6, style='groove', ribs=0.5)])


def mooring():
    """A bollard on the landing stage and the hawser from it up to the bow, sagging."""
    return dict(Size=[460, 340], Seed=2220, Paper='gris', Ops=[
        op('outline', points=[[30, 302], [160, 230], [300, 130], [400, 50], [452, 10]], width=3.2),
        op('outline', points=[[30, 306], [160, 234], [300, 134], [400, 54], [452, 14]], width=1.2),
        op('form', points=[[14, 340], [16, 310], [8, 302], [10, 292], [50, 292], [52, 302], [44, 310], [46, 340]], sharp=True, lo=0.1, hi=0.7),
        op('ball', at=[30, 290], r=8)])


DRAWINGS = [
    ('BP203HULLBOW', "The Nordstrand's bow: the forecastle he is lifted onto, the plumb stem, the anchor in its hawse, plates to below the water.",
     lambda: hull(700, TOPS['BP203HULLBOW'], bow=True), {}),
    ('BP204HULLFORE', "The Nordstrand's hull under the fore well deck: riveted plates, portholes, scuppers, the waterline.", lambda: hull(1400, TOPS['BP204HULLFORE']), {}),
    ('BP205HULLMID', "The Nordstrand's hull under the waist and the deckhouse; its east end is the hold's west wall.", lambda: hull(1100, TOPS['BP205HULLMID']), {}),
    ('BP206DECKAFT', "The deck over the hold, planks only, so the hold shows under it when the view sinks.", lambda: deck_aft(1440), {}),
    ('BP207HULLPOOP', "The Nordstrand's poop: the deck where the boat hangs, the taffrail raised at the stern, the ship's end.",
     lambda: hull(1600, TOPS['BP207HULLPOOP'], deck=POOP_DECK, stern=True), {}),
    ('BP208DECKHOUSE', 'The deckhouse amidships: doors and portholes, a lifeboat on the roof, the wheelhouse lit, the funnel raked aft.', lambda: deckhouse(), {}),
    ('BP209BRIDGEDECK', "The deckhouse roof's edge alone, the one-way bridge deck.", lambda: bridge_deck(), {}),
    ('BP210FOREMAST', 'The foremast and its rigging, the stay forward to the stem, the gaff and furled sail, the masthead lantern.', lambda: mast(1600, 1100, 2101), {}),
    ('BP211MAINMAST', 'The mainmast and its rigging, the stays to the deckhouse and the taffrail, the gaff and furled sail.', lambda: mast(1600, 500, 2111), {}),
    ('BP212RAIL', 'The near rail along the deck, drawn in front of him; repeats.', lambda: rail(), {}),
    ('BP213VENT', 'A cowl ventilator on deck, its bell mouth turned to the wind.', lambda: vent(2131), {}),
    ('BP214WINCH', 'The steam winch on the after deck.', lambda: winch(), {}),
    ('BP215WINDLASS', 'The anchor windlass on the forecastle, its chain led to the hawse.', lambda: windlass(), {}),
    ('BP216DAVITS', 'The davits at the stern with the boat hung in them: "Bajan el bote".', lambda: davits(), {}),
    ('BP217HELM', 'The helm on the poop.', lambda: helm(), {}),
    ('BP218ENSIGN', 'The German ensign of 1895 at the taffrail, black, white and red.', lambda: ensign(), {}),
    ('BP219RATLINE', 'One rung of the rope ladder up the foremast, repeated down the climbable.', lambda: ratline(), {}),
    ('BP220CROSSTREES', 'The foremast\'s crosstrees, the one-way perch at the top of its rope ladder.', lambda: crosstrees(), {}),
    ('BP221SAILOR', 'A sailor with a lantern, two steps; a Flock that Walks, going aft.', lambda: canada.frames(48, 112, 2, sailor, 'papel', 2211), {}),
    ('BP222TACKLE', 'Tackle hanging in front (1.3) from the rigging overhead: the fall, a double block, the hook; it sways.', lambda: tackle(2221), {}),
    ('BP223MOORING', 'A bollard on the landing stage and the hawser from it up to the bow.', lambda: mooring(), {}),
    ('BP225HOLD', "Inside the Nordstrand's hold, through the cut-away under the deck: ribs, stringers, the fruit stowed; far and dark.", lambda: hold(2251), {}),
    ('BP224HOLDFLOOR', "The floor of the Nordstrand's hold, planks over the bilge and the hull's ribs.", lambda: hold_floor(1900), {}),
    ('BP277HATCHCOVER', "The hold's hatch battened shut, boards wedged under a tarred cloth: the oar pries it open.", lambda: hatch_cover(), {}),
    ('BP278SCUTTLE', "The scuttle over the hold's ladder, shut flush with the deck: it opens only from below.", lambda: scuttle(), {}),
    ('BP279SCUTTLEOPEN', 'The same scuttle swung up on its hinge, once he climbs out under it.', lambda: scuttle(True), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **make()))
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
