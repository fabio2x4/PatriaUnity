"""Hole walks (Fabio, 2026-12-14, after L3's hole at 19915 still dropped him): every hole in the ground the game reports, walked into
from each side without a jump, then out again with a few jumps. A hole must hold him (a dip he climbs out of), kill him in a pit, or be
walked over; never let him through the world (UNPLANNED FALL) or keep him down in it. The game's list misses a crack it counts as
ground (L3's at 19980 had a thin filler in it, and he still dropped 180 px into it), so notches in the walk lines are walked too.
Dropping into a hole he gets out of is the ground's shape, not a fault (Fabio, 2026-12-14, on L3's notch by the rock block, L4's cave
floor and L12's hollow): only a crack narrower than him that drops him (a trap that reads as ground) warns, unless an OnFallIn
trigger says the dip is meant."""
import os
import re
import tempfile

from makers import FEET, MID_X, walks as walk_lines
from sweep import lines, ground

HOLE = re.compile(r'^\s+hole (\d+)-(\d+), ground west (\w+), east (\w+)(, pit)?')
#--- Narrower than this his feet never meet it: two pieces' rounding, not a hole.
NARROWEST = 8
#--- How far back from the edge he starts, and when the jumps out come: the walk reaches the edge in about 1.5 s. Then he turns back and
#--- jumps for the side he came in by: a hollow he can leave either way is no trap (L4's at 6134 has a west wall he cannot climb).
BACK = 240
JUMPS = (3.0, 4.0, 5.0, 6.0)
TURN, TURN_JUMPS = 6.6, (7.5, 8.5, 9.5)
SECONDS = 10.5
#--- A notch: the ground this far under the highest ground within REACH on both sides, sampled every STEP px.
NOTCH_DEPTH, REACH, STEP = 60, 160, 4
#--- Walking, his feet may go this far under the lower lip before it counts as a drop into the hole.
DROP = 60
#--- A hole narrower than him is a crack: he should walk over it, so a drop into one warns. Wider ones are hollows he climbs out of.
CRACK = 2 * MID_X + 4
BOTTOMLESS = 5000


def listed(name, level, run):
    """Every hole the game itself finds (--trace names each one): ground on both sides, not water."""
    probe = {'key': '%s_holes' % name, 'level': name, 'kind': 'hole', 'name': 'holes', 'test': 'holes', 'what': 'list the holes',
             'deathY': level.get('DeathY'), 'remember': [], 'start': list(level.get('PlayerStart') or [300, 400]), 'seconds': 0.3, 'steps': []}
    trace = run(probe)['trace']
    waters = [(o['Position'][0], o['Position'][0] + o['Size'][0]) for o in level['WorldObjects'] if o.get('kind') == 'water']
    out = []
    for line in open(trace, encoding='utf-8', errors='replace') if os.path.exists(trace) else []:
        m = HOLE.match(line)
        if not m or m.group(3) == 'none' or m.group(4) == 'none':
            continue
        xa, xb, ya, yb = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        if xb - xa < NARROWEST or any(w0 - 40 <= xa and xb <= w1 + 40 for w0, w1 in waters):
            continue
        out.append({'xa': xa, 'ya': ya, 'xb': xb, 'yb': yb, 'pit': bool(m.group(5))})
    for n in notches(name, level):
        if not any(h['xa'] <= n['xb'] and n['xa'] <= h['xb'] for h in out) and not any(w0 - 40 <= n['xa'] and n['xb'] <= w1 + 40 for w0, w1 in waters):
            out.append(n)
    return sorted(out, key=lambda h: h['xa'])


def notches(name, level):
    """Narrow dips in the highest ground: deeper than NOTCH_DEPTH under the ground within REACH on both sides."""
    if name not in walk_lines:
        walk_lines[name] = lines(level)
    walk = walk_lines[name]
    if not walk:
        return []
    x0, x1 = int(min(p[0] for l in walk for p in l)), int(max(p[0] for l in walk for p in l))
    xs = list(range(x0, x1 + 1, STEP))
    #--- No walk line at all is as deep as it gets: the game counts a still's box there as ground, the walk lines do not.
    ys = [ground(walk, x) for x in xs]
    ys = [BOTTOMLESS if y is None and x0 < x < x1 else y for x, y in zip(xs, ys)]
    k = REACH // STEP
    out, run = [], None
    for i, y in enumerate(ys):
        left = [v for v in ys[max(0, i - k):i] if v is not None]
        right = [v for v in ys[i + 1:i + 1 + k] if v is not None]
        deep = y is not None and bool(left and right) and y - max(min(left), min(right)) > NOTCH_DEPTH
        if deep and run is None:
            run = i
        if not deep and run is not None:
            a, b = run, i - 1
            lo = max(range(a, b + 1), key=lambda j: ys[j])
            la = min(v for v in ys[max(0, a - k):a] if v is not None)
            lb = min(v for v in ys[b + 1:b + 1 + k] if v is not None)
            if la < BOTTOMLESS and lb < BOTTOMLESS:
                depth = int(min(ys[lo], 900) - max(la, lb))
                #--- Its width halfway down, which tells a crack (L3's old one: 40) from a hollow whose banks slope (L12's: 61 deep).
                slot = STEP * sum(1 for j in range(max(0, a - k), min(len(ys), b + k + 1)) if ys[j] is not None and ys[j] > max(la, lb) + depth / 2)
                #--- Its width at its lips: out from the deep part while the ground is still under the lower lip.
                under = lambda j: ys[j] is not None and ys[j] > max(la, lb) + 10
                while a > 0 and under(a - 1):
                    a -= 1
                while b + 1 < len(ys) and under(b + 1):
                    b += 1
                out.append({'xa': xs[a], 'ya': int(la), 'xb': xs[b], 'yb': int(lb), 'pit': False, 'notch': depth, 'slot': slot})
            run = None
    return out


def footing(name, level, x, y, toward):
    """Where he starts, BACK from the edge or nearer: on the walk line nearest the lip's height at that x, never over a void."""
    if name not in walk_lines:
        walk_lines[name] = lines(level)
    for back in range(BACK, 39, -20):
        at = x - toward * back
        ys = [y0 + (y1 - y0) * (at - x0) / (x1 - x0) for line in walk_lines[name] for (x0, y0), (x1, y1) in zip(line, line[1:]) if x0 < x1 and x0 <= at <= x1]
        near = min(ys, key=lambda v: abs(v - y), default=None)
        if near is not None and abs(near - y) < 120:
            return at, near
    return x - toward * BACK, y


def walks(name, level, h):
    """Into it walking from the west and from the east; on past it, jumping where the far side is a step up."""
    out = []
    for side, key, (x, y) in (('east', 'Right', footing(name, level, h['xa'], h['ya'], 1)), ('west', 'Left', footing(name, level, h['xb'], h['yb'], -1))):
        back = 'Left' if key == 'Right' else 'Right'
        steps = [([key], 0.5, TURN - 0.4)] + [(['Space'], t, t + 0.3) for t in JUMPS] + [([back], TURN, SECONDS - 0.3)] + \
                [(['Space'], t, t + 0.3) for t in TURN_JUMPS]
        kind = ' (pit)' if h['pit'] else ' (notch %d deep)' % h['notch'] if h.get('notch') else ''
        out.append({'key': '%s_hole_%d_%s' % (name, h['xa'], side), 'level': name, 'kind': 'hole', 'name': 'hole %d-%d%s' % (h['xa'], h['xb'], kind),
                    'test': 'walk ' + side, 'what': 'walk %s into' % side, 'deathY': level.get('DeathY'), 'remember': [],
                    'start': [int(x - MID_X), int(y - FEET - 120)], 'seconds': SECONDS, 'steps': steps, 'hole': h, 'side': side,
                    'meant': meant(level, h)})
    return out


def meant(level, h):
    """True when an OnFallIn trigger covers the hole: a dip he is meant to fall into (L3's, Caramba)."""
    for t in level.get('Triggers', []):
        if t.get('OnFallIn'):
            x, w = t['Position'][0], t['Size'][0]
            if x < h['xb'] and h['xa'] < x + w:
                return True
    return False


def tests(name, level, run_probe):
    return [t for h in listed(name, level, run_probe) for t in walks(name, level, h)]


def probe_runner(exe, args_for):
    """Runs the hole list probe into a scratch trace, for --list and before the run's own folder exists."""
    import subprocess
    d = tempfile.mkdtemp(prefix='holes')

    def run(t):
        trace = os.path.join(d, t['key'] + '.txt')
        subprocess.run([exe] + args_for(t, trace, 8), timeout=120)
        return {'trace': trace}
    return run


def judged(test, s, died):
    """Where a hole walk ended, past the hole or still down in it, and how far it dropped him on the way."""
    h, last = test['hole'], s[-1]
    lip = max(h['ya'], h['yb'])
    down = lambda p: h['xa'] <= p['x'] + MID_X <= h['xb'] and p['y'] + FEET > lip + 30
    past = lambda p: p['x'] + MID_X > h['xb'] if test['side'] == 'east' else p['x'] + MID_X < h['xa']
    #--- Where he was when he turned back: past it then, the turn-back that may take him in again is not judged.
    turned = ([p for p in s if p['t'] <= TURN] or s)[-1]
    out = []
    if died:
        out.append(('INFO', 'died in the pit') if h['pit'] else ('WARN', 'died in a hole that is no pit'))
    elif past(turned):
        out.append(('INFO', 'out past it'))
    elif down(last):
        out.append(('WARN', 'still down in the hole at %d,%d after %.1f s: no way out ahead or back' % (last['x'], last['y'], test['seconds'])))
    else:
        out.append(('INFO', 'back out the way he came' if not down(turned) else 'no way out ahead; back out the way he came'))
    inside = [p['y'] + FEET for p in s if p['t'] <= TURN and h['xa'] - MID_X <= p['x'] + MID_X <= h['xb'] + MID_X]
    drop = int(max(inside) - lip) if inside else 0
    #--- Hanging from its far lip after walking in is a drop too, however little he sank (L3's old crack: slid in, caught the lip).
    caught = any(p['t'] <= TURN and p['state'] in ('on a ledge', 'pulling up') and h['xa'] - 80 <= p['x'] + MID_X <= h['xb'] + 80 for p in s)
    if (drop > DROP or caught) and not h['pit']:
        how = 'dropped %d px into it' % drop if drop > DROP else 'slid into it and caught its lip'
        wide = h.get('slot', h['xb'] - h['xa'])
        if test.get('meant'):
            out.append(('INFO', '%s, a dip he is meant to fall in' % how))
        elif wide >= CRACK:
            out.append(('INFO', '%s, %d wide halfway down: a hollow he gets out of' % (how, wide)))
        else:
            out.append(('WARN', 'walking %s he %s, a crack %d wide, narrower than him: fill it, or make it a dip (OnFallIn) he climbs out of'
                        % (test['side'], how, wide)))
    return out
