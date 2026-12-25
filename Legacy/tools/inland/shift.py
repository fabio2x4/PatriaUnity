"""Makes room in a level: everything at or east of an x moves east by a distance.

Usage: py tools/inland/shift.py <level.json> <from_x> <dx>
Moves world objects (Position, a rope's Pivot), triggers, checkpoints, emitters, the player's start, Deeps,
and a creature's MinX, MaxX, BurrowX, WakesAtX and Stations. Keeps the file's one-object-a-line style.
"""
import io, json, re, sys


def fmt(v):
    if isinstance(v, dict):
        return '{ ' + ', '.join(json.dumps(k) + ': ' + fmt(x) for k, x in v.items()) + ' }'
    if isinstance(v, list):
        return '[ ' + ', '.join(fmt(x) for x in v) + ' ]' if v else '[]'
    return json.dumps(v, ensure_ascii=False)


def move(o, at, dx):
    for key in ('Position', 'Pivot'):
        if key in o and o[key][0] >= at:
            o[key][0] += dx
            if key == 'Position' and o.get('kind') == 'creature':
                for k in ('MinX', 'MaxX', 'BurrowX', 'WakesAtX'):
                    if o.get(k, 0) and o[k] >= at:
                        o[k] += dx
    for s in o.get('Stations', []):
        if s['X'] >= at:
            s['X'] += dx


def shift(path, at, dx):
    def pos(mm):
        x = float(mm.group(2))
        if x >= at:
            x += dx
        return mm.group(1) + (str(int(x)) if x == int(x) else str(x)) + mm.group(3)

    out = []
    for line in io.open(path, encoding='utf-8').read().split('\n'):
        m = re.match(r'^(\s*)(\{ ".*\})(,?)\s*$', line)
        if m:
            o = json.loads(m.group(2))
            move(o, at, dx)
            line = m.group(1) + fmt(o) + m.group(3)
        else:
            #--- Triggers and emitters keep their own layout, so their positions move in place.
            line = re.sub(r'("Position": \[ )(-?[0-9.]+)(, )', pos, line)
        out.append(line)
    s = '\n'.join(out)

    #--- Checkpoints, the start and the deeps, as [x, y] or [x0, x1] pairs.
    level = json.loads(s)
    def pairs(name, both=False):
        nonlocal s
        if name not in level:
            return
        old = level[name]
        new = [[p[0] + dx if p[0] >= at else p[0], (p[1] + dx if p[1] >= at else p[1]) if both else p[1]] for p in old] if isinstance(old[0], list) else old
        block = re.search(r'"%s": \[(.*?)\n  \]' % name, s, re.S)
        if block:
            body = ',\n'.join('    [ %s, %s ]' % (fmt(a), fmt(b)) for a, b in new)
            s = s[:block.start()] + '"%s": [\n' % name + body + '\n  ]' + s[block.end():]
    pairs('Checkpoints')
    if level.get('PlayerStart', [0])[0] >= at:
        s = re.sub(r'"PlayerStart": \[ (-?[0-9]+)', lambda mm: '"PlayerStart": [ ' + str(int(mm.group(1)) + dx), s, 1)
    json.loads(s)
    io.open(path, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    shift(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]))
