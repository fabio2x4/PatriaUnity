"""Parts the game moves by themselves, drawn apart from what they belong to: the sugar cart's wheel and the millstone's face (turned by the ground
they cover), the farm gate's posts and one of its poles (drawn out and leant by Arrives), Mercier's door opened from inside.

Run: py tools/ballpen/moving.py [Name ...]
     py tools/ballpen/build.py <Name ...> --register
"""
import sys

import numpy as np

from hills import pole, post, r1, upsert, write


def op(kind, **k):
    return dict({'Op': kind}, **{a.capitalize(): v for a, v in k.items()})


def ring(c, r, a0=0.0, a1=2 * np.pi, m=30):
    return [r1([c + np.cos(t) * r, c + np.sin(t) * r]) for t in np.linspace(a0, a1, m, endpoint=False)]


def cart_wheel(seed, n=52):
    """A handcart's solid wheel: three planks held by two battens, an iron tyre, the hub; lit evenly, for it turns."""
    c = n / 2
    ops = [op('form', points=ring(c, 23), lo=0.0, hi=0.22, rim=0.1, width=2.2), op('outline', points=ring(c, 18.5) + ring(c, 18.5)[:1], width=1.1)]
    for x in (-6.5, 6.5):
        h = (18 ** 2 - x ** 2) ** 0.5
        ops.append(op('outline', points=[r1([c + x, c - h]), r1([c + x + 0.6, c + h])], width=1.3))
    ops.append(op('form', points=[r1([c - 17, c - 3.5]), r1([c + 17, c - 3.5]), r1([c + 17, c + 3.5]), r1([c - 17, c + 3.5])], sharp=True, lo=0.45, hi=0.8, rim=0.1, width=1.2))
    ops.append(op('dot', at=[c, c], r=3.6))
    return {'Size': [n, n], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


def millstone_face(seed, n=112):
    """The old millstone's disc alone, square on its eye: dressed furrows slanting off it, a chip out of the rim, lit evenly, for it turns."""
    c = n / 2
    ops = [op('form', points=ring(c, 50, m=36), lo=0.35, hi=0.7, rim=0.2, width=2.0), op('form', points=ring(c, 44, m=36), lo=0.4, hi=0.75, width=0.9)]
    for k in range(8):
        a = k * np.pi / 4
        for r0, turn in ((15, 0.3), (27, 0.62)):
            ops.append(op('outline', points=[r1([c + r0 * np.cos(a + turn - 0.3), c + r0 * np.sin(a + turn - 0.3)]), r1([c + 43 * np.cos(a + turn), c + 43 * np.sin(a + turn)])], width=1.1))
    ops.append(op('form', points=[r1([c + 50 * np.cos(t), c + 50 * np.sin(t)]) for t in (0.5, 0.62, 0.74)] + [r1([c + 40 * np.cos(0.62), c + 40 * np.sin(0.62)])], sharp=True, lo=0.0, hi=0.25))
    ops.append(op('port', at=[c, c], r=12, ribbed=True))
    return {'Size': [n, n], 'Seed': seed, 'Paper': 'gris', 'Ops': ops}


def gate_posts(seed, W=150, H=162):
    """The talanquera's two posts alone, as BP136GATE's."""
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': post(0, 22, 4, H) + post(W - 22, W, 4, H)}


def gate_pole(seed, W=146, H=20):
    """One pole of the talanquera, level, as it lies through the posts."""
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'brown', 'Ops': [pole([5, H / 2], [W - 5, H / 2 + 1], 12)]}


def mercier_open(seed, W=70, H=160):
    """Mercier's arched door opened inward: the lamplit passage, its floor and far wall, the leaf seen on edge against the west jamb."""
    arch = [[1, H], [1, 36], [4, 22], [12, 9], [24, 2], [36, 1], [48, 3], [59, 10], [66, 22], [69, 36], [69, H]]
    leaf = [[2, H], [2, 34], [6, 21], [13, 11], [17, 16], [17, H - 6]]
    ops = [op('form', points=arch, sharp=True, lo=0.0, hi=0.25, rim=0.2, width=2.0),
           op('hatch', region=[[17, 14], [26, 4], [48, 4], [66, 24], [66, 44], [17, 44]], angle=70, lo=0.35, hi=0.8),
           op('outline', points=[[30, 46], [30, H - 26]], width=1.1), op('outline', points=[[58, 46], [58, H - 26]], width=1.1),
           op('outline', points=[[30, 46], [58, 46]], width=1.1), op('outline', points=[[17, H - 6], [30, H - 26]], width=1.1), op('outline', points=[[30, H - 26], [58, H - 26]], width=1.1),
           op('outline', points=[[58, H - 26], [68, H - 6]], width=1.1),
           op('hatch', region=[[58, 46], [68, 36], [68, H - 6], [58, H - 26]], angle=90, lo=0.3, hi=0.7),
           op('form', points=leaf, sharp=True, lo=0.55, hi=1.0, width=1.6)]
    return {'Size': [W, H], 'Seed': seed, 'Paper': 'ocre', 'Ops': ops}


DRAWINGS = [
    ('BP1918CARTWHEEL', "The sugar cart's wheel, turned by the ground it covers (PR190CART).", lambda: cart_wheel(19181), {}),
    ('BP1919MILLSTONEFACE', "The old millstone's disc, turned as he rolls it (BP1310MILLSTONE).", lambda: millstone_face(19191), {}),
    ('BP1920GATEPOSTS', "The farm gate's two posts; its poles are BP1921GATEPOLE.", lambda: gate_posts(19201), {'Pad': [4, 0, 4, 0]}),
    ('BP1921GATEPOLE', 'One pole of the farm gate, drawn out and leant by the game.', lambda: gate_pole(19211), {}),
    ('BP1922MERCIEROPEN', "Mercier's door opened inward on the lamplit passage, over BP017HOUSEMERCIER's.", lambda: mercier_open(19221), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if not only or name in only:
            write(name, dict({'Note': note}, **make()))
            entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
