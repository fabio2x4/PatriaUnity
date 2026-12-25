"""Stands Fabio's small palms on the skylines of the La Playita backdrop tiles, writing each tile's Drawings into art/backdrops.json.

Each palm is placed by where its trunk meets the ground, a few pixels into the sand, and kept inside the tile so the repeat never cuts one.
Run after ink_cutouts.py --backdrop, then: py tools/ballpen/build.py --props Layer1_0 Layer1_1 Layer2_0 Layer2_1
"""
import json, os, re
from PIL import Image

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/')
SHEET = ART + 'backdrops.json'

# Tile, then (picture, where the trunk meets the ground in x, flipped).
PLAN = {
    'Layer2_0': [('Palm06_260', 300, False), ('Palm04_200', 1000, True), ('Palm02_150', 1200, False)],
    'Layer2_1': [('Palm05_240', 250, False), ('Palm03_150', 720, True), ('Palm02_230', 1120, True)],
    'Layer1_0': [('Palm05_160', 540, False), ('Palm03_110', 640, True)],
    'Layer1_1': [('Palm04_140', 160, True), ('Palm06_180', 1000, False)],
}


def skyline(tile):
    """The top edge of the tile's first outline, as (x, y) in canvas pixels."""
    svg = open(ART + f'backdrops/{tile}.svg', encoding='utf-8').read()
    pts = re.search(r'<polygon[^>]*points="([^"]+)"', svg, re.S).group(1).split()
    line = []
    for p in pts:
        x, y = (float(v) for v in p.split(','))
        if line and x < line[-1][0]:
            break
        line.append((x, y))
    return line


def at(line, x):
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / max(1, bx - ax)
    return line[-1][1]


def foot(picture):
    """Where the trunk meets the ground: the middle of the inked columns in its lowest rows, and its lowest inked row."""
    a = Image.open(ART + f'backdrops/drawn/{picture}.png').getchannel('A')
    w, h = a.size
    box = a.getbbox()
    band = a.crop((0, int(h * 0.94), w, h)).point(lambda v: 255 if v > 100 else 0)
    cols = [x for x in range(w) if band.crop((x, 0, x + 1, band.height)).getbbox()]
    return (min(cols) + max(cols)) / 2, box[3], w


def main():
    text = open(SHEET, encoding='utf-8').read()
    for tile, palms in PLAN.items():
        line = skyline(tile)
        items = []
        for picture, x, flip in palms:
            fx, bottom, w = foot(picture)
            fx = (w - fx) if flip else fx
            left = round(x - fx)
            top = round(at(line, x) + 8 - bottom)
            assert 4 <= left and left + w <= 1362, f'{tile} {picture} crosses the tile edge'
            items.append(f'        {{ "Image": "drawn/{picture}.png", "X": {left}, "Y": {top}' + (', "FlipX": true' if flip else '') + ' }')
        block = ',\n      "Drawings": [\n' + ',\n'.join(items) + '\n      ]'
        i = text.index(f'"Name": "{tile}"')
        j = text.index('\n    }', i)
        k = text.find('"Drawings"', i, j)
        if k >= 0:
            text = text[:text.rindex(',', i, k)] + text[j:]
            j = text.index('\n    }', i)
        text = text[:j] + block + text[j:]
        print(tile, len(items), 'palms')
    open(SHEET, 'w', encoding='utf-8', newline='').write(text)
    json.loads(text)


main()
