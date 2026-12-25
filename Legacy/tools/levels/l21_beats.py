"""Three Inside beats at the end of L21 (Fabio, 2026-12-05), written into PMGuanabo2x4/Content/Levels/L21.json from the drawings' own numbers:

  the cistern   over the low west wall from a crate; the lever opens the sluice, the water rises (seen at a slant, Plane look) and floats him
                up to the rope off the girder; up the rope and over onto the high east wall.
  the winch     along the walkway to the hand wheel: hold A and pull Left to wind the hung platform up the sloping girder to him, let go and
                get on before it rolls back down; it carries him over the pit to the east walkway.
  the fence     down onto the ground and over the chain-link fence: Up on its mesh, Up at its rail goes over (FenceOver), Down to the ground.

Every entry it writes has an Id starting "beat " (or is a trigger, reaction or checkpoint it names below); rerunning replaces them.
    py tools/levels/l21_beats.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ballpen'))
import cistern as C
import winch as W
import fence as F
import vine as V

LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L21.json')
GROUND = 712
#--- Where the display used to end, and where it ends now: past the fence.
OLD_END_X, END_X = 18800, 25700
#--- The grass: near the start, to try it at once, and round the fence and the vine.
GRASS = [(320, 1500), (23760, 24600), (24800, 25120), (25400, 25660)]
#--- The creeper's and the mimosa's fields: fewer, taller tufts of a few stems, the mimosa in flower here and there.
CREEPER = {'Density': 6, 'Height': [34, 58], 'Blades': [2, 4]}
MIMOSA = {'Density': 7, 'Height': [26, 42], 'Blades': [3, 5], 'Seeds': 0.12}


def still(id_, at, tex, **kw):
    e = {'kind': 'still', 'Id': id_, 'Position': [int(at[0]), int(at[1])], 'TextureName': tex, 'Scale': 1, 'Intent': 'Still'}
    e.update(kw)
    return e


def objects():
    o = []
    lens = C.LENS.entry()
    #--- Beat 1, the cistern: the floor runs from the display's ground to the east wall, and nothing past it (a fall from the walkway is the pit).
    o.append(still('beat cistern floor', (18320, GROUND), 'GR001'))
    o.append({'kind': 'crate', 'Id': 'beat cistern crate', 'Position': [19360, GROUND - 90], 'TextureName': 'PR016CRATE', 'Scale': 1, 'Intent': 'Pushable', 'Needed': True})
    doc_at = (19308, 14)
    o.append(still('beat cistern', doc_at, 'BP1380CISTERN', Box=[952, 268, 60, 430]))
    o.append(still('beat cistern lever', (19770 - 75, GROUND - 97), 'BP1383LEVERUP', Passable=True, BreaksOn='cistern.opens', BreaksInto='Vanish'))
    o.append(still('beat cistern lever thrown', (19770 - 75, GROUND - 97), 'BP1384LEVERDOWN', Passable=True, HiddenUntil='cistern.opens'))
    ms, mv, mt = C.SLUICE
    o.append({'kind': 'water', 'Id': 'beat cistern water', 'Position': [C.X0, GROUND - 4], 'Size': [C.INNER, 4], 'Bed': True, 'Look': 'Plane',
              'Lens': lens, 'Across': [round(C.SF, 1), round(C.SN, 1)], 'RisesTo': 420, 'RiseSpeed': 40, 'PourFrom': [round(ms, 1), mv, mt],
              'HiddenUntil': 'cistern.opens', 'TextureName': 'GR019', 'Scale': 1, 'Intent': 'Water'})
    px, py_ = C.PIVOT
    o.append({'kind': 'rope', 'Id': 'beat cistern rope', 'TextureName': 'Rope01', 'Pivot': [round(px), round(py_)], 'Length': 168, 'Angle': 0, 'Scale': 0.3, 'Intent': 'Rope'})
    o.append(still('beat cistern west wall', (19308, 306), 'BP1381CISTERNWEST', Box=[192, 74, 60, 332], FrontTexture='BP1382CISTERNWESTNEAR'))
    #--- Beat 2, the winch: the west walkway from the east wall's top, the wheel near its end, the platform over the pit, the east walkway.
    o.append(still('beat west walkway', (20320, W.DECK), 'GR001'))
    o.append(still('beat gantry', W.GANTRY_AT, 'BP1387GANTRY', Passable=True))
    car_x = W.CAR_REST - 12
    car_y = round(W.EAST_DECK) - 20
    o.append({'kind': 'carriage', 'Id': 'beat platform', 'Position': [car_x, car_y], 'Box': [12, 20, 220, 22], 'TextureName': 'BP1388CAR',
              'Reach': W.CAR_REST - W.CAR_WOUND, 'Slope': W.SLOPE, 'Girder': [W.POSTS[0], W.GIRDER_Y], 'TrolleyTexture': 'BP1389TROLLEY',
              'ChainTexture': 'BP1391CHAIN', 'TrolleyWheels': 20, 'Hooks': [10, 66, 41], 'Eyes': [30, 214, 13], 'Link': [0, 12, 10, 18],
              'Arrives': 'platform.arrives', 'Scale': 1, 'Intent': 'Carriage'})
    o.append({'kind': 'wheel', 'Id': 'beat wheel', 'Hub': [W.HUB[0], W.HUB[1]], 'StandHub': list(W.STAND_HUB), 'TextureName': 'BP1386WINCHSTAND',
              'WheelTexture': 'BP1385WHEEL', 'Drives': 'beat platform', 'Sheave': [W.SHEAVE[0], round(W.SHEAVE[1])], 'Drum': 12, 'Scale': 1, 'Intent': 'Wheel'})
    east = round(W.EAST_DECK)
    o.append(still('beat east walkway', (W.EAST_START, east), 'GR014'))
    o.append(still('beat east walkway 2', (W.EAST_START + 499, east), 'GR014'))
    #--- Beat 3, the fence: down onto the ground, the fence across it, the ground on past the end.
    o.append(still('beat fence ground', (23700, GROUND), 'GR001'))
    o.append(still('beat fence ground 2', (25700, GROUND), 'GR001'))
    pic_x = F.FENCE_X - F.AT[0]
    pic_y = GROUND - F.TOP - F.AT[1]
    o.append({'kind': 'fence', 'Id': 'beat fence', 'Position': list(F.AT), 'Box': [pic_x - 3, pic_y, 6, F.TOP], 'TextureName': 'BP1393FENCE',
              'FrontTexture': 'BP1394FENCENEAR', 'Scale': 1, 'Intent': 'Fence'})
    #--- 2026-12-09, his ask: low grass that parts as he walks through it, and a vine he climbs as the fence (vine.py, Rustle.cs).
    for k, (x0, x1) in enumerate(GRASS):
        o.append({'kind': 'grass', 'Id': f'beat grass {k + 1}', 'TextureName': 'BP1680GRASSBLADES', 'Scale': 1, 'Intent': 'Grass',
                  'Line': [[x0, GROUND], [x1, GROUND]], 'Far': 40, 'Near': 40, 'Density': 14, 'Height': [24, 44], 'Seed': k + 1})
    #--- 2026-12-11, his ask: one tuft alone to see the object; Seed 1 with a step of 100 and no fade gives exactly one clump of 8 at x 14856.
    o.append({'kind': 'grass', 'Id': 'beat grass single', 'TextureName': 'BP1680GRASSBLADES', 'Scale': 1, 'Intent': 'Grass',
              'Line': [[14831, GROUND], [14876, GROUND]], 'Far': 20, 'Near': 20, 'Density': 1, 'Fade': 0, 'Blades': [8, 8], 'Height': [24, 44], 'Seed': 1})
    #--- 2026-12-11, his ask: two more reacting plants, a patch of each and one tuft of each beside the grass's (the same trick: 25px into its Line).
    for id_, tex, x0, x1, extra in [('creeper', 'BP1840CREEPER', 15300, 15950, CREEPER), ('mimosa', 'BP1841MIMOSA', 16100, 16750, MIMOSA)]:
        o.append({'kind': 'grass', 'Id': f'beat {id_}', 'TextureName': tex, 'Scale': 1, 'Intent': 'Grass', 'Line': [[x0, GROUND], [x1, GROUND]],
                  'Far': 40, 'Near': 40, 'Seed': 5, **extra})
    for id_, tex, x, extra in [('creeper', 'BP1840CREEPER', 14656, CREEPER), ('mimosa', 'BP1841MIMOSA', 15056, MIMOSA)]:
        o.append({'kind': 'grass', 'Id': f'beat {id_} single', 'TextureName': tex, 'Scale': 1, 'Intent': 'Grass', 'Line': [[x - 25, GROUND], [x + 20, GROUND]],
                  'Far': 20, 'Near': 20, **extra, 'Density': 1, 'Fade': 0, 'Seed': 1})
    vx = V.VINE_X - V.AT[0]
    vy = GROUND - V.TOP - V.AT[1]
    o.append({'kind': 'fence', 'Id': 'beat vine', 'Position': list(V.AT), 'Box': [vx - 3, vy, 6, V.TOP], 'TextureName': 'BP1682VINE',
              'FrontTexture': 'BP1683VINENEAR', 'Leaves': 'BP1682VINE', 'Scale': 1, 'Intent': 'Fence'})
    return o


TRIGGERS = [
    {'Position': [19720, 560], 'Size': [110, 152], 'OnUse': 'cistern.opens', 'Once': True},
]
REACTIONS = [
    {'On': 'cistern.opens', 'Cue': 'smw_thud', 'Shake': 2.0},
    {'On': 'platform.arrives', 'Cue': 'smw_thud', 'Shake': 1.0},
]
CHECKPOINTS = [[18900, 500], [20500, 120], [23900, 500]]


def line(e, indent=4):
    return ' ' * indent + json.dumps(e, ensure_ascii=False, separators=(', ', ': ')).replace('[', '[ ').replace(']', ' ]').replace('{', '{ ').replace('}', ' }') + ','


def main():
    with open(LEVEL, encoding='utf-8') as f:
        text = f.read()
    lines = text.split('\n')
    mine = {json.dumps(t, sort_keys=True) for t in TRIGGERS + REACTIONS}
    out = []
    section = None
    for ln in lines:
        stripped = ln.strip().rstrip(',')
        m = re.match(r'\s*"(\w+)": \[', ln)
        if m and ln.startswith('  "'):
            section = m.group(1)
        #--- Drop what an earlier run wrote.
        if section == 'WorldObjects' and '"Id": "beat ' in ln:
            continue
        if stripped.startswith('{') and stripped.endswith('}'):
            try:
                if json.dumps(json.loads(stripped), sort_keys=True) in mine:
                    continue
            except json.JSONDecodeError:
                pass
        out.append(ln)
    text = '\n'.join(out)
    #--- The display's end moves past the fence.
    text = text.replace('{ "Position": [ %d, -1200 ], "Size": [ 120, 2600 ], "OnEnter": "display.ends"' % OLD_END_X,
                        '{ "Position": [ %d, -1200 ], "Size": [ 120, 2600 ], "OnEnter": "display.ends"' % END_X)
    assert '"Position": [ %d, -1200 ]' % END_X in text, 'display.ends trigger not found'
    #--- New entries go in before each section's last entry's closing.
    def insert_before(anchor, entries):
        nonlocal text
        i = text.index(anchor)
        text = text[:i] + ''.join(line(e) + '\n' for e in entries) + text[i:]
    insert_before('    { "Position": [ %d, -1200 ]' % END_X, TRIGGERS)
    insert_before('    { "On": "display.ends"', REACTIONS)
    #--- World objects at the end of the list, after the last one, keeping its comma right.
    end = text.index('\n  ],\n  "LevelActors"')
    body = text[:end].rstrip()
    if not body.endswith(','):
        body += ','
    new = '\n'.join(line(e) for e in objects()).rstrip(',')
    text = body + '\n\n' + new + text[end:]
    #--- Checkpoints: the display's, then the beats'.
    cps = re.search(r'"Checkpoints": \[(.*?)\n  \]', text, re.S)
    have = [json.loads('[' + p + ']') for p in re.findall(r'\[ ?([-\d]+, [-\d]+) ?\]', cps.group(1))]
    keep = [c for c in have if c not in CHECKPOINTS]
    allc = sorted(keep + CHECKPOINTS)
    text = text[:cps.start()] + '"Checkpoints": [\n' + ',\n'.join('    [ %d, %d ]' % tuple(c) for c in allc) + '\n  ]' + text[cps.end():]
    json.loads(text)
    with open(LEVEL, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('L21: %d beat objects, end at %d, checkpoints %s' % (len(objects()), END_X, allc))


if __name__ == '__main__':
    main()
