"""The marks beside a line on screen (Fabio, 2026-11-13: Martí's diary and the game's hints "should be presented differently"):
the diary's open notebook and the hint's bulb, drawn small at the size shown. First pass, to be redrawn; the caption takes whatever
these names hold. From BP696.

Writes each art/ballpen/<Name>.json and its sheet entry, so change this and rerun it, never the JSON:
    py tools/ballpen/icons.py [Name ...]
    py tools/ballpen/build.py <Name ...> --register
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palmar import write, upsert, r1
from buildings import op
from countryside import card, plain

SIZE = 52


def book(seed):
    """His notebook open: two pages bowed up from the spine, lines of his hand on them, the cover's edge under."""
    rnd = np.random.default_rng(seed)
    S = SIZE
    cover = [[3, 16], [26, 22], [49, 16], [49, 44], [26, 50], [3, 44]]
    left = [[6, 12], [16, 9], [26, 16], [26, 46], [16, 40], [6, 41]]
    right = [[46, 12], [36, 9], [26, 16], [26, 46], [36, 40], [46, 41]]
    ops = [op('form', points=cover, sharp=True, lo=0.4, hi=0.9, width=1.6),
           op('form', points=left, lo=0.02, hi=0.18, width=1.4),
           op('form', points=right, lo=0.02, hi=0.3, width=1.4)]
    #--- The lines of his hand, bowing with the page.
    for k in range(5):
        y = 17 + k * 5
        for x0, x1, sag in ((9, 23, 1.5), (29, 43, 1.5)):
            x1 -= rnd.uniform(0, 5) if k == 4 else 0
            ops.append(op('outline', points=[r1([x0, y + (2 if x0 < 26 else -0)]), r1([(x0 + x1) / 2, y + sag]), r1([x1, y + (0 if x0 < 26 else 2)])],
                          closed=False, width=0.6, weight=0.5))
    ops.append(op('outline', points=[[26, 15], [26, 47]], closed=False, width=1.6, weight=1.0))
    return [card(S, S, seed, 'papel', ops)]


def bulb(seed):
    """A bulb: the glass shaded round, its filament, the grooved screw at its foot."""
    S = SIZE
    cx = S / 2
    glass = [r1([cx + 15 * np.cos(t), 20 + 15 * np.sin(t)]) for t in np.linspace(np.pi * 0.8, np.pi * 2.2, 14)]
    glass += [[cx + 7, 38], [cx - 7, 38]]
    ops = [op('form', points=glass, lo=0.0, hi=0.4, width=1.6, along=[[cx, 4], [cx, 38]]),
           op('outline', points=[[cx - 5, 36], [cx - 4, 24], [cx - 2, 20], [cx, 24], [cx + 2, 20], [cx + 4, 24], [cx + 5, 36]], closed=False, width=1.0, weight=0.9),
           op('tube', spine=[[cx, 38], [cx, 48]], width=13, style='groove', ribs=0.35, hi=0.8),
           op('dot', at=[cx, 50], r=2.0),
           #--- The light off it, a few strokes out.
           op('outline', points=[[cx - 21, 8], [cx - 17, 11]], closed=False, width=1.1, weight=0.9),
           op('outline', points=[[cx + 21, 8], [cx + 17, 11]], closed=False, width=1.1, weight=0.9),
           op('outline', points=[[cx, 0.5], [cx, 3]], closed=False, width=1.1, weight=0.9)]
    return [card(S, S, seed, 'papel', ops)]


DRAWINGS = [
    ('BP696DIARYMARK', "Beside a line of Martí's diary on screen (Caption, Voice Diary): his notebook open.", lambda: book(6961), {}),
    ('BP697HINTMARK', 'Beside a hint on screen (Caption, Voice Hint): a bulb.', lambda: bulb(6971), {}),
]


def build(only=()):
    entries = []
    for name, note, make, extra in DRAWINGS:
        if only and name not in only:
            continue
        write(name, dict({'Note': note}, **plain(make()[0])))
        entries.append(dict({'Name': name, 'Note': note}, **extra))
    upsert(entries)
    print('wrote', ', '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
