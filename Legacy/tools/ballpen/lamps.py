"""The tin the game's small 3D lamps are skinned with (PMGuanabo2x4/WorldObjects/Creatures/LampModel.cs): L12's linterna sorda and
L7's arc lamps. One card wrapped round each drum, across it the way round (x, joined at its ends), along it the drum's length (y):
hatched sheet tin, a seam down it, rivet rows near both ends. The lamp's model tints it, so one card serves both.
    py tools/ballpen/lamps.py
    py tools/ballpen/build.py BP1751TINSKIN --register
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert
from ingenio import op, box

TIN_SKIN = (128, 64)


def tin_skin(seed):
    """Sheet tin round a drum: hatched along its way round, darker toward both rims, a lapped seam, two rows of rivets."""
    W, H = TIN_SKIN
    ops = [op('form', points=box(-4, -4, W + 4, H + 4), sharp=True, lo=0.42, hi=0.52, along=[[0, H / 2], [W, H / 2]]),
           op('form', points=box(-4, -4, W + 4, 7), sharp=True, lo=0.3, hi=0.38, along=[[0, 3], [W, 3]]),
           op('form', points=box(-4, H - 7, W + 4, H + 4), sharp=True, lo=0.3, hi=0.38, along=[[0, H - 3], [W, H - 3]]),
           op('outline', points=[[W * 0.62, -2], [W * 0.62, H + 2]], width=1.0),
           op('outline', points=[[W * 0.62 + 3, -2], [W * 0.62 + 3, H + 2]], width=0.6),
           op('rivets', path=[[4, 11], [W - 4, 11]], spacing=10, r=1.1),
           op('rivets', path=[[4, H - 11], [W - 4, H - 11]], spacing=10, r=1.1)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'gris', 'Bleed': 'LTR', 'Joins': 'xy', 'Ops': ops}


DRAWINGS = [
    ('BP1751TINSKIN', "The sheet tin wrapped round the 3D lamps' drums (L12 linterna sorda, L7 arc lamps); x the way round, y along.",
     lambda: tin_skin(17511), {}),
]


if __name__ == '__main__':
    entries = []
    for name, note, make, extra in DRAWINGS:
        write(name, dict({'Note': note}, **make()))
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))
