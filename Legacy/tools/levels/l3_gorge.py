"""L3's gorges, Fabio's asks of 2026-12-11: fewer falls, each from a mountain behind it, and the jam in place of the raft.

- The falls: of eight, two are kept, the gorge's main fall and the long pool's; the near fall that poured out of the top of the frame,
  the two cascade pictures and their four falls, and the far fall at the climb are gone. Each kept fall leaves its cliff's notch at the
  notch's floor (it hung 106 and 67 px over it, in the air), fed by a stream down the ravine of a mountain drawn behind the cliff at the
  cliff's own depth (tools/ballpen/sources.py), so mountain, stream and fall never slide apart.
- The jam (his pick over a bowing caña and sinking stones): the raft is gone. Driftwood fills the long pool's outlet, the shallows at the
  rim's face, and holds the pool up. A branch sticks out of it: A there pulls it (jam.breaks), the heap goes over into the pool
  (jam.gives) and the shallows and the west deep run off to a trickle over their beds. A stone that lay deep at la piedra's foot is then
  a step to it (a ledge catch onto the rock). La piedra holds the east basin, which stays full and is swum to the far bank as before, so
  the dry bed is never a pit with no way out. The two lianas stay the other way across. The heron moves from the shallows to the shelf.
Rerunning replaces what it laid: every Id it writes starts "jam" or "source".
    py tools/ballpen/sources.py        (the drawings; build them with tools/ballpen/build.py)
    py tools/levels/l3_gorge.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'ballpen'))
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
import sources as S
from shift import fmt

LEVEL = os.path.join(HERE, '..', '..', 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')
SHEET = os.path.join(HERE, '..', '..', 'art', 'ballpen.json')


def pad(name):
    """The margin build.py added round a drawing whose ink ran off its card (left, top): the picture's origin moved by it."""
    sheet = json.load(io.open(SHEET, encoding='utf-8'))
    entry = next(e for e in sheet['Drawings'] if e.get('Name') == name)
    left, top = (entry.get('Pad') or [0, 0])[:2]
    return left, top

GONE = {'gorge near fall', 'gorge cascade', 'gorge cascade fall upper', 'gorge cascade fall lower', 'upper cascade', 'upper cascade fall upper',
        'upper cascade fall lower', 'upper far fall', 'upper raft'}

#--- Each kept fall: its cliff, where the fall sits across the notch, the notch's floor in the cliff's pixels, the foot it keeps, the mountain.
NOTCH_FLOOR = 106
FALLS = {'gorge main fall': dict(cliff='gorge far wall', dx=495, foot=702, mountain='BP1849SOURCEGORGE'),
         'upper main fall': dict(cliff='upper far wall', dx=507, foot=702, mountain='BP1850SOURCEPOOL')}
FALL_W = 110

#--- The jam. The rim's face stands at 50428, the shallows' bed at 662.
FACE, SHALLOW_BED, DEEP_BED = 50424, 662, 840
KEY_BUTT = (4, 40)
SIGNAL, GIVES, LANDS = 'jam.breaks', 'jam.gives', 'jam.lands'
#--- Each pool west of la piedra and its surface once run off: a trickle over its bed.
DRAINS = {'upper shallows': (SHALLOW_BED - 2, 50470), 'upper west deep': (DEEP_BED - 22, 50560)}
#--- La piedra's west face is at 51089, 840 to 560: the stone at its foot, 52 high, makes the climb a step and a ledge catch.
PIEDRA = 51089
STONE = ('BP050BOULDERPA', 0.35, (244, 150))
GARZA_TO = 51318


def obj(row):
    s = row.strip().rstrip(',')
    if not s.startswith('{'):
        return None
    try:
        return json.loads(s)
    except ValueError:
        return None


def jam_objects():
    heap_pad, key_pad = pad('BP1851JAMHEAP'), pad('BP1852JAMKEY')
    hx, hy = FACE - heap_pad[0], SHALLOW_BED + 6 - S.HEAP[1] - heap_pad[1]
    heap = {'kind': 'still', 'Id': 'jam heap', 'Position': [hx, hy], 'TextureName': 'BP1851JAMHEAP', 'Scale': 1, 'Intent': 'Still', 'Passable': True,
            'Topples': [{'On': GIVES, 'Degrees': 28, 'Seconds': 1.2, 'Solid': False, 'Lands': LANDS}]}
    bx, by = FACE + S.KEY_AT[0], hy + heap_pad[1] + S.KEY_AT[1]
    key = {'kind': 'still', 'Id': 'jam key', 'Position': [bx - key_pad[0] - KEY_BUTT[0], by - key_pad[1] - KEY_BUTT[1]], 'TextureName': 'BP1852JAMKEY', 'Scale': 1,
           'Intent': 'Still', 'Passable': True, 'Topples': [{'On': SIGNAL, 'Degrees': -50, 'Seconds': 0.5, 'Solid': False}]}
    sw, sh = round(STONE[2][0] * STONE[1]), round(STONE[2][1] * STONE[1])
    stone = {'kind': 'still', 'Id': 'jam bed stone', 'Position': [PIEDRA - sw - 2, DEEP_BED - sh + 4], 'TextureName': STONE[0], 'Scale': STONE[1], 'Intent': 'Still'}
    return [heap, key], stone


def trigger():
    """A on the rim's edge or wading in the shallows, by the key."""
    return {'Position': [FACE - 90, 430], 'Size': [230, 250], 'OnUse': SIGNAL, 'Verb': 'pull', 'Once': True}


def reactions():
    return [{'On': SIGNAL, 'Cue': 'smw_break_block', 'Shake': 2.0},
            {'On': SIGNAL, 'Delay': 0.5, 'Publish': GIVES},
            {'On': GIVES, 'Cue': 'smw_thud', 'Shake': 5.0},
            {'On': LANDS, 'Cue': 'smw_thud', 'Shake': 3.0}]


def main(path=LEVEL):
    text = io.open(path, encoding='utf-8', newline='').read()
    crlf = '\r\n' in text
    rows = text.replace('\r\n', '\n').split('\n')

    def mine(o):
        i = str((o or {}).get('Id', ''))
        return i in GONE or i.startswith('jam ') or i.startswith('source ')

    rows = [r for r in rows if not mine(obj(r))]
    rows = [r for r in rows if not ((obj(r) or {}).get('OnUse') == SIGNAL or (obj(r) or {}).get('On') in (SIGNAL, GIVES, LANDS))]
    by_id = {(obj(r) or {}).get('Id'): i for i, r in enumerate(rows) if obj(r) and obj(r).get('Id')}
    cliffs = {}
    for name, f in FALLS.items():
        cliffs[f['cliff']] = obj(rows[by_id[f['cliff']]])

    #--- The kept falls from their notches, each with its course; the mountains behind the cliffs, before them in the file.
    for name, f in FALLS.items():
        cliff = cliffs[f['cliff']]
        o = obj(rows[by_id[name]])
        lip = cliff['Position'][1] + NOTCH_FLOOR
        o['Position'] = [cliff['Position'][0] + f['dx'], lip]
        o['Size'] = [FALL_W, f['foot'] - lip]
        mx, my = o['Position'][0] + FALL_W // 2 - S.MOUTH[0], lip - S.MOUTH[1]
        o['Course'] = [[mx + x, my + y] for x, y in S.course(f['mountain'])]
        rows[by_id[name]] = '    ' + fmt(o) + ','
        px, py = pad(f['mountain'])
        f['source'] = {'kind': 'still', 'Id': 'source ' + name.replace(' main fall', ''), 'Position': [mx - px, my - py], 'TextureName': f['mountain'], 'Scale': 1,
                       'Intent': 'Still', 'Depth': cliff['Depth']}
    for name, f in FALLS.items():
        at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == f['cliff'])
        rows[at:at] = ['    ' + fmt(f['source']) + ',']

    #--- The pools run off when the jam gives.
    for i, r in enumerate(rows):
        o = obj(r)
        if o and o.get('Id') in DRAINS:
            to, outlet = DRAINS[o['Id']]
            o.update({'DrainsOn': GIVES, 'DrainsTo': to, 'OutletX': outlet})
            rows[i] = '    ' + fmt(o) + ','
        elif o and o.get('Id') == 'upper garza':
            o['Position'] = [GARZA_TO, o['Position'][1]]
            rows[i] = '    ' + fmt(o) + ','

    #--- The jam over the shallows' water in the file, the stone with the long pool's rock.
    pieces, stone = jam_objects()
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'upper shallows')
    rows[at:at] = ['    ' + fmt(o) + ',' for o in pieces]
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'the long pool rock') + 1
    rows[at:at] = ['    ' + fmt(stone) + ',']
    at = next(i for i, r in enumerate(rows) if r.strip() == '"Triggers": [') + 1
    rows[at:at] = ['    ' + fmt(trigger()) + ',']
    at = next(i for i, r in enumerate(rows) if r.strip() == '"Reactions": [') + 1
    rows[at:at] = ['    ' + fmt(o) + ',' for o in reactions()]

    rows = [r.rstrip(',') if obj(r) and i + 1 < len(rows) and rows[i + 1].strip().startswith(']') else r for i, r in enumerate(rows)]
    text = '\n'.join(rows)
    level = json.loads(text)
    ids = {o.get('Id') for o in level['WorldObjects']}
    assert not ids & GONE and {'jam heap', 'jam key', 'jam bed stone', 'source gorge', 'source upper'} <= ids
    io.open(path, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n') if crlf else text)
    for name, f in FALLS.items():
        print(name, 'lip', f['source']['Position'][1] + pad(f['mountain'])[1] + S.MOUTH[1], 'mountain at', f['source']['Position'])
    print('jam', [p['Position'] for p in pieces], 'stone', stone['Position'])


if __name__ == '__main__':
    main(*sys.argv[1:2])
