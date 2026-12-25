"""Lowers a level from an x on: everything at or east of it moves down by a distance, so the ground there sits nearer the bottom.

Usage: py tools/inland/lower.py <level.json> <from_x> <dy>
Moves world objects (Position, a rope's Pivot, a pulley's Wheel, a platform's DisplacementTo), triggers, emitters,
checkpoints, the player's start and reactions' PutBack. Keeps the file's one-object-a-line style, as shift.py does.
"""
import io, json, re, sys
from shift import fmt


def lower(path, at, dy):
    before = json.load(open(path, encoding='utf-8'))

    def down(o):
        if 'Position' not in o or o['Position'][0] < at:
            return
        for key in ('Position', 'Pivot', 'Wheel', 'DisplacementTo'):
            if key in o:
                o[key][1] += dy

    def pos(mm):
        return mm.group(1) + mm.group(2) + mm.group(3) + str(int(mm.group(4)) + dy) if float(mm.group(2)) >= at else mm.group(0)

    out = []
    for line in io.open(path, encoding='utf-8').read().split('\n'):
        m = re.match(r'^(\s*)(\{ ".*\})(,?)\s*$', line)
        if m:
            o = json.loads(m.group(2))
            down(o)
            if 'PutBack' in o and o['PutBack'][0] >= at:
                o['PutBack'][1] += dy
            line = m.group(1) + fmt(o) + m.group(3)
        else:
            #--- Triggers and emitters keep their own layout, so their positions move in place.
            line = re.sub(r'("Position": \[ )(-?[0-9.]+)(, )(-?[0-9]+)', pos, line)
        out.append(line)
    s = '\n'.join(out)

    level = json.loads(s)
    block = re.search(r'"Checkpoints": \[(.*?)\n  \]', s, re.S)
    if block:
        body = ',\n'.join('    [ %s, %s ]' % (fmt(x), fmt(y + dy if x >= at else y)) for x, y in level['Checkpoints'])
        s = s[:block.start()] + '"Checkpoints": [\n' + body + '\n  ]' + s[block.end():]
    if level.get('PlayerStart', [0])[0] >= at:
        s = re.sub(r'"PlayerStart": \[ (-?[0-9]+), (-?[0-9]+)', lambda mm: '"PlayerStart": [ %s, %d' % (mm.group(1), int(mm.group(2)) + dy), s, 1)

    #--- Anything laid out over several lines that the passes above could not reach is reported, not guessed at.
    after = json.loads(s)
    for a, b in zip(before['WorldObjects'], after['WorldObjects']):
        if 'Position' in a and a['Position'][0] >= at and b['Position'][1] != a['Position'][1] + dy:
            print('not moved:', a.get('Id') or a.get('TextureName'), a['Position'])
    io.open(path, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    lower(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]))
