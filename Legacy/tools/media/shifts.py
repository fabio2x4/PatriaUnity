"""The paper build.py added round a drawing when its ink ran off the card (Pad), kept so the level code never sees it.

art/pad_shifts.json: {texture: [left, top, right, bottom]}, the paper added since the levels placing it were written. kit.size gives the
card without it, and kit.write moves every placement of it left and up by its left and top (times its Scale), so the drawing stays
where the level code put it, as build.py's shift of the level files does at once.
"""
import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LEDGER = os.path.join(ROOT, 'art', 'pad_shifts.json')


def load():
    return json.load(open(LEDGER, encoding='utf-8')) if os.path.exists(LEDGER) else {}


def grow(texture, added):
    """More paper [l, t, r, b] round a drawing, added to what it already had."""
    book = load()
    old = book.get(texture, [0, 0, 0, 0])
    book[texture] = [a + b for a, b in zip(old, added)]
    text = json.dumps(book, ensure_ascii=False, sort_keys=True, indent=0)
    open(LEDGER, 'w', encoding='utf-8', newline='\n').write(text + '\n')


def unpadded(texture, size):
    """A card's size as the level code knew it, before the paper added."""
    l, t, r, b = load().get(texture, [0, 0, 0, 0])
    return size[0] - l - r, size[1] - t - b


def apply(doc):
    """Moves every placement of a padded drawing by its added left and top, so the drawing stays where the level code put it."""
    book = load()
    moved = 0
    for o in doc.get('WorldObjects', []):
        pad = book.get(o.get('TextureName'))
        if pad and 'Position' in o and (pad[0] or pad[1]):
            s = o.get('Scale', 1) or 1
            x, y = o['Position']
            o['Position'] = [int(round(x - pad[0] * s)), int(round(y - pad[1] * s))]
            moved += 1
    return moved
