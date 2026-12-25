import os
import sys
"""The Spider Grinding Machine, also the head mill (Fabio, 2026-11-21), from AT, W long: past the chapter's gates and before the road comes down to the wharf, a stretch that
makes the short chapter longer, with his orange head of 2021 in it as a machine.

- The head sits on its own cut foot on the far half of the plane, behind him and never in his way (the `Machine` creature; the art
  and its file are tools/drawings/headmill.py's).
- Spiders come up out of a hole in the ground by it, climb the bust's cut side, go up the bust
  and in along the neck's rod;
  each one the head takes in it chews on, the cheek's mechanism running faster, and lets out of its mouth as a ball.
- The balls are pushables, round: they drop by the chin and roll off east, knocking on any ball in their way, and he can push them
  about, a row of them together, or kick one to pieces (two kicks). One that rolls on to the wharf goes down the beach beside its deck
  into the sea, bobs there, sinks slowly out of sight and is gone (Fabio, 2026-11-21). Four in all: spiders on the way and balls on land are
  never more than four between them, so a spider comes up only for a ball he broke or sent into the sea, and that ball is made again in
  the head. A ball dropping from the lips lands with a light shake and a little dust (Thuds).
The ground is in pen on a deep plane (plane.py), easing out of and back into the strip the road and the wharf still walk.
"""
import json

import kit
import plane
from kit import size
import l1_garita as garita
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

AT, W = garita.AT + garita.W, 2400
PLAN = 'L1_mill'
#--- The beat's name, as Fabio calls it; the machine's Id, and its balls' "<Id> ball n".
BEAT = 'Spider Grinding Machine'
ID = 'the spider grinding machine'
#--- The road: level from the gates, the head on it, then falling a little east of it, gently enough that a ball rests where it stops.
LINE = [(0, 660), (300, 660), (700, 658), (1380, 658), (1600, 664), (1900, 672), (2150, 666), (2400, 660)]
#--- Deep in the middle, the strip at each end where it meets the road before and the wharf after.
PLANE = plane.Plane([(AT, *plane.STRIP), (AT + 300, plane.FAR, plane.NEAR), (AT + W - 300, plane.FAR, plane.NEAR), (AT + W, *plane.STRIP)])
#--- The head's base, its left edge in the world; its foot stands this far back on the plane from his line.
MILL_X = AT + 800
BACK = 40
#--- Where the view's middle keeps the drawing's whole colour: the night's grey (seam.NIGHT_MOOD) lifts off it here, so his orange card
#--- shows as he drew it (Fabio, 2026-11-21: "it is just where rendered in the game that it looks pale").
VIVID = (MILL_X - 300, MILL_X + 900)
#--- The machine's file: its foot, and the end of the mouth's road, where a ball comes out (game pixels from the base's top left).
MILL = json.load(open(pictures.rig('HeadMill.machine.json'), encoding='utf-8'))
BALLS = 4
#--- Down the road to the shore by the wharf, past its deck and into the sea: afloat this many seconds, then slowly down and gone, and made anew.
SINKS = 2.5


def ground_plan():
    """The stretch's ground in pen, two pieces on the plane; writes art/ballpen/plans/L1_mill.json and returns its path."""
    pieces = []
    for k, (stem, note) in enumerate([('MLA', 'Past the gates the road runs on at night; the head mill stands by it.'),
                                      ('MLB', 'East of the head the road falls a little, the balls rolling out on it, and on to the wharf.')]):
        x0 = AT + 1200 * k
        line = [[x - 1200 * k, y] for x, y in LINE if 1200 * k <= x <= 1200 * (k + 1)]
        if line[0][0] > 0:
            line.insert(0, [0, round(float(_at(1200 * k)), 1)])
        if line[-1][0] < 1200:
            line.append([1200, round(float(_at(1200 * (k + 1))), 1)])
        line = PLANE.walk_line(x0, line, 1200)
        #--- The top face ocre on the plane, papel at each end where it meets the strip of the road before and the wharf after.
        tread = {'Paper': 'papel', 'PaperTo': 'ocre', 'PaperAcross': [0, 300]} if k == 0 else {'Paper': 'ocre', 'PaperTo': 'papel', 'PaperAcross': [900, 1200]}
        pieces.append(dict(Stem=stem, Word='EARTH', Id='the mill road %d' % (k + 1), Note='L1, ' + note, Line=line, Paper='ocre', Tread=tread,
                           TreadDepth=PLANE.depth_in(x0, 1200, line), TreadOp={'Clods': 6}, Ground={'Hints': ['conduit'] if k == 0 else [], 'Pebbles': 1.0}))
    path = kit.plan(PLAN)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(X=AT, N=880, Width=1200, Pieces=pieces), f, ensure_ascii=False, indent=2)
        f.write('\n')
    return path


def _at(x):
    xs, ys = zip(*LINE)
    import numpy as np
    return np.interp(x, xs, ys)


def mill(p):
    """The head on the ground, and its balls, stowed in it until it lets them out."""
    foot = round(float(_at(MILL_X - AT + 140))) - BACK
    y = foot - MILL['Foot']
    out = [kit.creature(ID, 'Machine', MILL_X, y, 'HeadMillBase', Count=BALLS)]
    mx, my = MILL['Mouth']['Road'][-1]
    bw, bh = size('HeadMillBall')
    for k in range(BALLS):
        out.append({'kind': 'pushable', 'Id': '%s ball %d' % (ID, k + 1), 'Position': [round(MILL_X + mx - bw / 2), round(y + my - bh / 2)],
                    'TextureName': 'HeadMillBall', 'Scale': 1, 'Intent': 'Pushable', 'Round': True, 'Weight': 0.8, 'Hangs': True,
                    'Toughness': 60, 'BreaksInto': 'Shards', 'Cracked': 'HeadMillBallCracked', 'PassesLedges': True, 'Sinks': SINKS, 'Thuds': True})
    return out


def road(p):
    """The road on at night: cana palms and a cardón behind, a maguey in front."""
    return [p.behind('mill cana 0', AT + 260, 'BP246CANA', 0.86),
            p.behind('mill cardon 0', AT + 1650, 'BP242CARDONB', 0.95, True),
            p.behind('mill cana 1', AT + 2150, 'BP246CANA', 0.84, True),
            p.front('mill maguey', AT + 2240, 'BP245MAGUEY', 1.3, 0.8, 760)]


def lay(level):
    """Lays the stretch's ground, the Spider Grinding Machine and its balls."""
    treads = kit.ground(level, [ground_plan()], 1200)
    p = kit.Place(level)
    behind = road(p)
    PLANE.stand_back(behind, AT, AT + W)
    objs = behind + mill(p)
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[AT + 300, int(p.ground(AT + 300)) - 168]])
    print(len(objs), 'mill objects')
