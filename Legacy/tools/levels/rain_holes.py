"""The rain holes (Fabio, 2026-12-05): L21's cistern beat laid into the two chapters under rain, the art and its reasons in
tools/ballpen/rainholes.py. He falls in, the bottom fires `<hole>.floods`, the rain fills the hole (a Plane water, as L21's), and afloat
he reaches the hanging line and climbs out over the east rim.

  L3   the sand hole, its ramp from 4900, its floor 5660-6220, on the new beach (2026-12-06); run after tools/levels/l3_playita.py, which
       lays the beach either side of it.
  L10  the mud hole, its ramp from 4900, its floor 5600-6160, in the Sabana de Bio (rainholes.MUD_DX, 2026-12-08); tools/levels/l10.py
       lays it with objects(), trigger(), deep(), mud_pole() and mud_heap() between its own ground either side.

Since 2026-12-06 the west side is a ramp (rainholes.py): no west wall, and the water's Bank is the ramp, so it meets it as it rises.

Rerunning replaces what it laid: every Id it writes starts "hole ".
    py tools/levels/l3_playita.py && py tools/levels/rain_holes.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'ballpen'))
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
import rainholes as R
from shift import fmt

LEVELS = os.path.join(HERE, '..', '..', 'PMGuanabo2x4', 'Content', 'Levels')
#--- Rain water in sand, and the Sabana's mud: "turbias y revueltas".
SAND_WATER = ('#6A6A58', '#2E2E24')
MUD_WATER = ('#6E5236', '#33241A')
RISE = 36


def objects(h, signal, water, line):
    """The hole's piece, its front, its water and its line out; the earth under its neighbours goes first, behind everything."""
    under = R.UNDERS[h.stem]
    piece = {'kind': 'sloped', 'Id': f'hole {h.stem.lower()}', 'Position': [h.x0, h.top], 'Surfaces': [{'Vertices': h.surface()}], 'TextureName': h.name(),
             'Scale': 1, 'Intent': 'Sloped'}
    front = {'kind': 'still', 'Id': f'hole {h.stem.lower()} front', 'Position': [h.x0, h.top], 'TextureName': h.name('FRONT'), 'FrontTexture': h.name('FRONT'),
             'Scale': 1, 'Intent': 'Still', 'Passable': True}
    #--- From where the full water meets the ramp, a little west of it, to the east wall.
    west = int(h.X0 + h.t_at(-R.FULL_UNDER)) - 20
    pool = {'kind': 'water', 'Id': f'hole {h.stem.lower()} water', 'Position': [west, h.floor - 4], 'Size': [h.X0 + R.INNER - west, 4], 'Bed': True, 'Look': 'Plane',
            'Lens': h.lens.entry(), 'Across': [round(h.SF, 1), round(h.SN, 1)], 'RisesTo': h.full, 'RiseSpeed': RISE, 'PourFrom': h.pour_from(),
            'HiddenUntil': signal, 'Shallow': water[0], 'Deep': water[1], 'Bank': h.bank(), 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'}
    #--- In by the breach as a stream down the wall, where the hole has one (the mud hole, 2026-12-07); a straight fall otherwise.
    if h.breach is not None:
        pool['PourPath'] = h.stream()
    rope = {'kind': 'rope', 'Id': f'hole {h.stem.lower()} line', 'Pivot': [round(h.pivot[0]), round(h.pivot[1])], 'Length': h.rope_length, 'Angle': 0, 'Sway': 3,
            'TextureName': line, 'Scale': 1, 'Intent': 'Rope'}
    below = {'kind': 'still', 'Id': f'hole {h.stem.lower()} under', 'Position': [under[0], under[2]], 'TextureName': h.name('UNDER'), 'Scale': 1, 'Intent': 'Still',
             'Passable': True}
    #--- Its east wall as a box too: a traced ground's solid is read from its line, so a body swung into the earth under the rim would not
    #--- be stopped. The west side is a ramp, stood on like any slope.
    walls = [{'kind': 'still', 'Id': f'hole {h.stem.lower()} east wall', 'Position': [h.X0 + R.INNER, h.rim], 'TextureName': 'BP1326CLEARWALL', 'Box': [0, 0, 40, R.DEPTH],
              'Scale': 1, 'Intent': 'Still'}]
    return below, [piece, front, pool, rope] + walls


def trigger(h, signal):
    return {'Position': [h.X0 + 20, h.floor - 170], 'Size': [R.INNER - 40, 170], 'OnEnter': signal, 'Once': True}


def deep(h):
    """The view may sink from the ramp's top to past the east wall: off a deep it stops at y 768, which the ramp passes early."""
    return [int(h.X0 - h.R), h.X0 + R.INNER + 60]


def sand_tree(h):
    """The uva caleta on the east rim, standing on the far half; the liana hangs from its crown over the water."""
    return {'kind': 'still', 'Id': 'hole sandhole grape', 'Position': [h.X0 + R.INNER - 120, h.rim - 30 - 214], 'TextureName': 'BP1060UVACALETA', 'Scale': 1,
            'Intent': 'Still', 'Passable': True}


def mud_pole(h):
    """The telegraph pole on the east rim's far half, its west pin over the line's pivot."""
    return {'kind': 'still', 'Id': 'hole mudhole pole', 'Position': [round(h.pivot[0]) - R.WIRE_AT[0], round(h.pivot[1]) - R.WIRE_AT[1]], 'TextureName': 'BP1408TELEGRAPHPOLE',
            'Scale': 1, 'Intent': 'Still', 'Passable': True}


def mud_heap():
    """The stones over the join west of the mud hole (rainholes.heap())."""
    return {'kind': 'still', 'Id': 'hole mudhole heap', 'Position': list(R.HEAP_AT), 'TextureName': 'BP1516MUDHOLEHEAP', 'Scale': 1, 'Intent': 'Still',
            'Passable': True}


def l3(path=os.path.join(LEVELS, 'L3.json')):
    h = R.sand_hole()
    signal = 'sandhole.floods'
    text = io.open(path, encoding='utf-8').read()
    rows = text.split('\n')

    def obj(row):
        s = row.strip().rstrip(',')
        if not s.startswith('{'):
            return None
        try:
            return json.loads(s)
        except ValueError:
            return None

    rows = [r for r in rows if not str((obj(r) or {}).get('Id', '')).startswith('hole ') and (obj(r) or {}).get('OnEnter') != signal]
    #--- The view sank where the hole was before it moved east (2026-12-06): that deep goes with it.
    OLD = ([1720, 2400], [6720, 7400], [5280, 6280])
    below, mine = objects(h, signal, SAND_WATER, 'BP128LIANACORD')
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('kind'))
    rows[at:at] = ['    ' + fmt(below) + ',']
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'playita beach b') + 1
    rows[at:at] = ['    ' + fmt(o) + ',' for o in mine + [sand_tree(h)]]
    at = next(i for i, r in enumerate(rows) if r.strip() == '"Triggers": [') + 1
    rows[at:at] = ['    ' + fmt(trigger(h, signal)) + ',']
    #--- A checkpoint on the beach past the east rim, the chapter's first after the start, so a fall further on never asks for the hole again.
    mark = '    [ %d, %d ],' % (h.X0 + R.INNER + 200, h.rim - 170)
    rows = [r for r in rows if r != mark]
    at = next(i for i, r in enumerate(rows) if r.strip() == '"Checkpoints": [') + 1
    rows[at:at] = [mark]
    #--- The view sinks into the hole, and only there; deep enough to show its floor with his feet low in the frame.
    level = json.loads('\n'.join(rows))
    deeps = sorted([d for d in level['Deeps'] if d != deep(h) and d not in OLD] + [deep(h)])
    for i, r in enumerate(rows):
        if r.startswith('  "Deeps": '):
            rows[i] = '  "Deeps": ' + fmt(deeps) + ','
        if r.startswith('  "BottomY": '):
            rows[i] = '  "BottomY": %d,' % (h.floor + 160)
    text = '\n'.join(rows)
    level = json.loads(text)
    assert deep(h) in level['Deeps'] and level['BottomY'] == h.floor + 160, 'Deeps or BottomY not written'
    io.open(path, 'w', encoding='utf-8').write(text)
    print('L3: sand hole', h.X0, h.X0 + R.INNER, 'floor', h.floor, 'full', h.full, 'line', h.pivot, h.rope_length)


if __name__ == '__main__':
    l3()
