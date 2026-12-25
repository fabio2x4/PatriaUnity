"""Reads a test's --trace and says what went wrong: the faults any object can show, then what its own test expected."""
import re

from makers import FEET, MID_X

#--- The player writes where he is every 20 frames.
SAMPLE_SECONDS = 20 / 60.0
AT = re.compile(r'^\s*player at (-?\d+),(-?\d+) (.*?), vx (-?\d+)')
LETS_GO = re.compile(r'player lets go of (.*?) at (-?\d+),(-?\d+)')
DIES = re.compile(r'player dies at (-?\d+),(-?\d+)')


def samples(lines):
    out = []
    for line in lines:
        m = AT.match(line)
        if m:
            out.append({'t': len(out) * SAMPLE_SECONDS, 'x': int(m.group(1)), 'y': int(m.group(2)), 'state': m.group(3), 'vx': int(m.group(4))})
    return out


def finding(level, text):
    return {'level': level, 'text': text}


def alternating(xs):
    """Two x values taking turns for the whole stretch: a body pushed back by what it stands on."""
    if len(xs) < 6 or len(set(xs)) != 2:
        return False
    return all(xs[i] != xs[i + 1] for i in range(len(xs) - 1))


def judge(test, lines, code, crashed):
    out = []
    if crashed:
        out.append(finding('FAIL', 'crashed: ' + crashed.strip().splitlines()[1 if len(crashed.strip().splitlines()) > 1 else 0][:300]))
    elif code == 'timeout':
        out.append(finding('FAIL', 'never quit; killed after the time limit'))
    elif code not in (0, None):
        out.append(finding('FAIL', 'exit code %s' % code))
    s = samples(lines)
    if not s:
        out.append(finding('FAIL', 'the trace has no player at all: the chapter did not load or he never moved'))
        return out

    for line in lines:
        if 'UNPLANNED FALL' in line:
            out.append(finding('FAIL', line.strip()))
        m = DIES.search(line)
        if m:
            out.append(finding('WARN', 'died at %s,%s' % m.groups()))

    tail = s[-9:]
    death = test.get('deathY')
    last = s[-1]
    if death is not None and last['y'] > death:
        out.append(finding('FAIL', 'ended below the death line (y %d > %d)' % (last['y'], death)))
    if all(p['state'] == 'in air' for p in tail[-4:]):
        ys = [p['y'] for p in tail[-4:]]
        if ys == sorted(ys) and ys[-1] > ys[0]:
            out.append(finding('FAIL', 'still falling at the end, y %d to %d over the last second' % (ys[0], ys[-1])))
        elif len(set(ys)) == 1:
            out.append(finding('FAIL', 'hanging in the air at %d,%d: no ground and not falling' % (last['x'], last['y'])))
    grounded = [p['x'] for p in tail if p['state'] == 'on ground']
    if len(grounded) == len(tail) and alternating(grounded):
        out.append(finding('FAIL', 'pushed back and forth for ever between x %d and %d' % tuple(sorted(set(grounded)))))

    caught = [p for p in s if p['state'].startswith('on rope')]
    if test['kind'] == 'rope' and not caught:
        out.append(finding('FAIL', 'never caught the rope from %d,%d' % tuple(test['start'])))
    if test.get('expect') == 'land' and caught and not any(LETS_GO.search(l) for l in lines):
        out.append(finding('WARN', 'Space at %.2f s did not let go of the rope' % test['let_go']))

    if test['kind'] == 'water':
        swam = any(p['state'] == 'swimming' for p in s)
        out.append(finding('INFO', 'swam' if swam else 'never swam (shallow or wading)'))
        if test.get('side'):
            x0, x1 = test['span']
            outside = [p for p in s if p['state'] == 'on ground' and ((p['x'] + MID_X < x0 - 5) if test['side'] == 'west' else (p['x'] + MID_X > x1 + 5))]
            test_out = 'out %s: %s' % (test['side'], 'yes at %d,%d' % (outside[0]['x'], outside[0]['y']) if outside else 'no')
            out.append(finding('INFO', test_out))
    if test.get('expect') == 'breaks':
        if not any('broke ' + (test['body'] or '') in l for l in lines):
            out.append(finding('FAIL', 'kicks did not break it'))
        elif test['needed'] and not any('another ' + (test['body'] or 'crate') in l for l in lines):
            out.append(finding('FAIL', 'he needs it and no other came'))
    if test['kind'] == 'climbable':
        out += climbed(test, lines, s)
    if test['kind'] == 'ledge' and test.get('expect') == 'drop':
        dropped = any('dropped through a ledge' in l for l in lines)
        landed = next((p for p in s if p['state'] == 'on ground'), None)
        on_it = landed and abs(landed['y'] + FEET - test['box'][1]) < 40
        if dropped:
            out.append(finding('INFO', 'dropped through'))
        elif on_it:
            out.append(finding('WARN', 'stood on it at %d,%d but Down and Space did not drop through' % (landed['x'], landed['y'])))
        else:
            out.append(finding('INFO', 'never stood on it (first ground %s): the test could not try the drop' % ('%d,%d' % (landed['x'], landed['y']) if landed else 'none')))
    if test['kind'] == 'hole' and test.get('hole'):
        import holes
        died = any(DIES.search(l) for l in lines)
        #--- Dying in a pit is what a pit is for.
        if died and test['hole']['pit']:
            out = [f for f in out if not f['text'].startswith('died at')]
        out += [finding(*f) for f in holes.judged(test, s, died)]
    if test.get('body'):
        out += body(test, lines)
    out.append(finding('INFO', 'ended %s at %d,%d' % (last['state'], last['x'], last['y'])))
    return out


def climbed(test, lines, s):
    out = []
    name = test['name']
    took = any(('player took %s at' % name) in l for l in lines)
    if not took:
        return [finding('WARN', 'never took it from %d,%d' % tuple(test['start']))]
    out.append(finding('INFO', 'took it'))
    top = test['box'][1]
    feet = [p['y'] + FEET for p in s if p['state'] == 'climbing']
    first = next((i for i, p in enumerate(s) if p['state'] == 'climbing'), None)
    if test.get('expect') == 'top' and first is not None:
        feet = [p['y'] + FEET for p in s[first:]]
    #--- Knocked off by a beat (the spider's bite on the web): the climb ended as the level meant it to.
    thrown = next((l.strip() for l in lines if ('player is thrown off %s at' % name) in l), None)
    if thrown and test.get('expect') in ('top', 'down'):
        out.append(finding('INFO', '%s, at feet y %d: a beat, not a fault' % (thrown, min(feet)) if feet else thrown))
        return out
    if test.get('expect') == 'top':
        reached = feet and min(feet) <= top + 12
        out.append(finding('INFO' if reached else 'WARN', 'reached the top' if reached else 'climbed no higher than y %d, its top is %d' % (min(feet), top) if feet else 'took it but never climbed'))
    if test.get('expect') == 'down':
        low = max(feet) if feet else None
        bottom = top + test['box'][3]
        ok = low is not None and low >= top + test['box'][3] / 2
        out.append(finding('INFO' if ok else 'WARN', 'climbed down to y %s of %d' % (low, bottom)))
    return out


#--- Room between his drawing and a body's drawn face he stands beside: more than this reads as a gap, less than -this as walking into it.
GAP_MOST = 8


def contact(test, lines):
    """How close he stands to the body after walking into it, from the game's 'contact gap' lines (UserControlledSprite.Contact.cs)."""
    if test.get('floats'):
        return [finding('INFO', 'floats off after a shove, so its gap is not judged')]
    gap = re.compile(r'^\s+' + re.escape(test['body']) + r' contact gap (-?\d+) in (\w+)')
    seen = [(int(m.group(1)), m.group(2)) for m in (gap.match(l) for l in lines) if m]
    still = [g for g, state in seen if state not in ('Walk', 'Run')][-4:]
    if not still:
        return [finding('INFO', 'never stood beside it, so its gap was not measured')]
    g = sorted(still)[len(still) // 2]
    if g > GAP_MOST:
        return [finding('WARN', 'stands %d px short of its drawing (contact gap)' % g)]
    if g < -GAP_MOST:
        return [finding('WARN', 'stands %d px inside its drawing (contact gap)' % -g)]
    return [finding('INFO', 'contact gap %d px' % g)]


def body(test, lines):
    """What the pushed body did: where it went, whether it fell out of the world or never came to rest."""
    out = []
    name = test['body']
    if test.get('test', '').startswith('rest'):
        out += contact(test, lines)
    at = re.compile(r'^\s+' + re.escape(name) + r' is at (-?\d+),(-?\d+)')
    places, sample = [], 0
    for line in lines:
        if AT.match(line):
            sample += 1
        m = at.match(line)
        if m:
            places.append((sample * SAMPLE_SECONDS, int(m.group(1)), int(m.group(2))))
        if (name + ' fell out of the world') in line:
            out.append(finding('FAIL', line.strip()))
    #--- The first line is where it settled as the chapter loaded; moves are measured from there.
    if len(places) < 2:
        out.append(finding('INFO', 'the body never moved'))
        return out
    moved = places[-1][1] - places[0][1]
    out.append(finding('INFO', 'the body moved %+d px in x, last at %d,%d' % (moved, places[-1][1], places[-1][2])))
    quiet = max(b for _, _, b in test['steps']) + 3.0
    late = [p for p in places if p[0] > quiet]
    if late and not test.get('floats') and not test.get('needed'):
        out.append(finding('WARN', 'the body still moves %.0f s after the last key, at %d,%d' % (late[-1][0] - quiet + 3.0, late[-1][1], late[-1][2])))
    xs = [p[1] for p in places[-8:]]
    if alternating(xs):
        out.append(finding('FAIL', 'the body shakes between x %d and %d' % tuple(sorted(set(xs)))))
    return out


def summaries(results):
    """One line per pool: which ways out work. Neither way out is flagged, since a rope or ladder may be the way."""
    pools = {}
    for r in results:
        if r['kind'] == 'water' and r.get('side'):
            got = any(f['text'].startswith('out %s: yes' % r['side']) for f in r['findings'])
            pools.setdefault((r['level'], r['name']), {})[r['side']] = got
    out = []
    for (level, name), sides in sorted(pools.items()):
        ways = [s for s in ('west', 'east') if sides.get(s)]
        flag = '' if ways else '  **no way out by swimming: a soft-lock unless a rope, ladder or beat is the way**'
        out.append('- %s %s: out %s%s' % (level, name, ' and '.join(ways) if ways else 'neither way', flag))
    return out
