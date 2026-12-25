"""The tests each kind of object gets, built from its entry in the level file."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots'))
from sweep import lines  # noqa: E402

#--- Where to drop him so his middle meets a rope's end: measured on L1's liana, 2026-12-12.
CATCH_DX, CATCH_DY = -60, -100

#--- His middle sits this far right of his position, and his feet this far under it standing.
MID_X = 28
FEET = 153

walks = {}


def floor_under(level_name, level, x, y):
    """The highest walk line at x at or below y, or None."""
    if level_name not in walks:
        walks[level_name] = lines(level)
    ys = []
    for line in walks[level_name]:
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            if x0 < x1 and x0 <= x <= x1:
                g = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                if g >= y - 40:
                    ys.append(g)
    return min(ys) if ys else None


MASH = ['F', 'S', 'D', 'X', 'Z', 'Down', 'Up', 'Left', 'Right', 'A']


def taps(key, a, b, every, down=0.1):
    """A key pressed for `down` seconds every `every` seconds from a to b."""
    out, t = [], a
    while t < b:
        out.append(([key], t, min(b, t + down)))
        t += every
    return out


def mash(a, b, skip=()):
    """Every action key tapped in turn, each on its own phase, from a to b."""
    out = []
    for i, k in enumerate(k for k in MASH if k not in skip):
        out += taps(k, a + i * 0.07, b, 0.63)
    return out


def kind_of(o):
    """A still that only holds from above is a ledge; anything else is its own kind."""
    return 'ledge' if o.get('kind') == 'still' and o.get('OneWay') else o.get('kind')


def key(level, o, test):
    return ('%s_%s_%s' % (level, kind_of(o), o.get('Id') or 'unnamed') + '_' + test).replace(' ', '-')


def base(level_name, level, o, test, what):
    t = {'key': key(level_name, o, test), 'level': level_name, 'kind': kind_of(o), 'name': o.get('Id') or '?', 'test': test, 'what': what,
         'deathY': level.get('DeathY'), 'remember': [o['HiddenUntil']] if o.get('HiddenUntil') else []}
    return t


def rope(level_name, level, o):
    px, py = o['Pivot']
    length = o.get('Length', 200)
    angle = math.radians(o.get('Angle', 0))
    ex, ey = px + length * math.sin(angle), py + length * math.cos(angle)
    start = [int(ex + CATCH_DX), int(ey + CATCH_DY)]
    #--- A rope whose end lies on or in the ground is caught standing beside it, never from inside the ground.
    g = floor_under(level_name, level, start[0] + MID_X, py)
    if g is not None and start[1] + FEET > g - 20:
        start[1] = int(g - FEET - 20)
    half = math.pi * math.sqrt(length / 1500.0)
    tests = []

    t = base(level_name, level, o, 'climb', 'catch it from its end, climb up, climb down')
    t.update(start=start, seconds=8.0, expect='hold', hold_until=7.0,
             steps=[(['A'], 0, 7.0), (['Up'], 1.5, 3.5), (['Down'], 4.0, 6.0)])
    tests.append(t)

    #--- Pumped three periods, then let go at four points of the swing, so both ends and both middles are tried.
    for k in range(4):
        pump, t0 = [], 1.0
        for i in range(6):
            pump.append((['Right' if i % 2 == 0 else 'Left'], t0 + i * half, t0 + (i + 1) * half))
        let_go = t0 + 6 * half + k * half / 2
        t = base(level_name, level, o, 'release%d' % k, 'swing three periods, let go at quarter %d of the next' % k)
        t.update(start=start, seconds=let_go + 7.0, expect='land', let_go=let_go,
                 steps=[(['A'], 0, let_go)] + pump + [(['Space'], let_go, let_go + 0.15)])
        tests.append(t)

    t = base(level_name, level, o, 'mash', 'every action key mashed while hanging')
    t.update(start=start, seconds=9.0, expect='settle', steps=[(['A'], 0, 1.5)] + mash(1.5, 6.5, skip=('A',)))
    tests.append(t)
    return tests


def water(level_name, level, o):
    x, y = o['Position']
    w, h = o['Size']
    mid = x + w / 2
    start = [int(mid - MID_X), int(y - 260)]
    span = (x, x + w)
    swim = 2.0 + min(40.0, (w / 2 + 300) / 80.0)
    tests = []
    for side, k in (('west', 'Left'), ('east', 'Right')):
        t = base(level_name, level, o, 'out' + side, 'drop in the middle, swim %s pressing jump at the face, try to get out' % side)
        t.update(start=start, seconds=swim + 4.0, expect='settle', side=side, span=span,
                 steps=[([k], 1.5, swim)] + taps('Space', 1.6, swim, 0.5, 0.2))
        tests.append(t)
    t = base(level_name, level, o, 'mash', 'drop in the middle, mash every action key')
    t.update(start=start, seconds=10.0, expect='settle', span=span, steps=mash(1.5, 7.0))
    tests.append(t)
    return tests


def body_box(o):
    """A body's world box: its Box when it has one, else its picture."""
    s = float(o.get('Scale', 1) or 1)
    px, py = o['Position']
    if o.get('Box'):
        bx, by, bw, bh = o['Box']
        return [px + bx * s, py + by * s, bw * s, bh * s]
    import entities
    b, _ = entities.box(o)
    return b


def climbable(level_name, level, o):
    if 'Size' in o:
        x, y = o['Position']
        w, h = o['Size']
    else:
        x, y, w, h = body_box(o)
    mid = x + w / 2
    climb = h / 180.0 + 1.5
    tests = []
    #--- Up held from the start takes it in the air, and on a fresh press from the ground.
    low = [int(mid - MID_X), int(y + h - FEET - 10)]
    if o.get('Wide'):
        for side, k in (('west', 'Left'), ('east', 'Right')):
            t = base(level_name, level, o, 'across' + side, 'take it from below, hang and work %s along it, let go' % side)
            t.update(start=low, seconds=climb + w / 120.0 + 6, expect='settle', box=[x, y, w, h],
                     steps=[(['Up'], 0.3, climb), ([k], climb, climb + w / 120.0), (['Down'], climb + w / 120.0, climb + w / 120.0 + 2)])
            tests.append(t)
    else:
        for side, k in (('west', 'Left'), ('east', 'Right')):
            t = base(level_name, level, o, 'up' + side, 'take it from below, climb to the top, step off %s' % side)
            t.update(start=low, seconds=climb + 5, expect='top', box=[x, y, w, h],
                     steps=[(['Up'], 0.3, climb), ([k], climb, climb + 0.6)])
            tests.append(t)
        #--- From its head: only when something to stand on is there.
        g = floor_under(level_name, level, mid, y - 120)
        if g is not None and abs(g - y) < 40:
            t = base(level_name, level, o, 'down', 'stand at its head, Down takes it, climb to the bottom')
            t.update(start=[int(mid - MID_X), int(g - FEET - 20)], seconds=climb + 5, expect='down', box=[x, y, w, h],
                     steps=[(['Down'], 1.0, climb + 1.0)])
            tests.append(t)
    t = base(level_name, level, o, 'leap', 'climb halfway, leap off west with Space')
    t.update(start=low, seconds=h / 360.0 + 6, expect='settle', box=[x, y, w, h],
             steps=[(['Up'], 0.3, 0.3 + h / 360.0), (['Left'], 0.3 + h / 360.0, 0.6 + h / 360.0), (['Space'], 0.4 + h / 360.0, 0.55 + h / 360.0)])
    tests.append(t)
    t = base(level_name, level, o, 'mash', 'every action key mashed while climbing')
    t.update(start=low, seconds=9.0, expect='settle', box=[x, y, w, h], steps=[(['Up'], 0.3, 1.5)] + mash(1.5, 6.5))
    tests.append(t)
    #--- A ladder that is pushed over before it can be climbed is tried where it comes to rest.
    if o.get('Rests'):
        for t in tests:
            t['remember'] = t['remember'] + [o['Rests']]
    return tests


def ledge(level_name, level, o):
    b = body_box(o)
    if not b:
        return []
    x, y, w, h = b
    above = [int(x + w / 2 - MID_X), int(y - FEET - 60)]
    tests = []
    t = base(level_name, level, o, 'drop', 'land on it, Down and Space drop through')
    t.update(start=above, seconds=7.0, expect='drop', box=b, steps=[(['Down'], 1.8, 2.4), (['Space'], 2.0, 2.15)])
    tests.append(t)
    t = base(level_name, level, o, 'mash', 'land on it, mash every action key')
    t.update(start=above, seconds=9.0, expect='settle', box=b, steps=mash(1.5, 6.5))
    tests.append(t)
    return tests


def pushable(level_name, level, o):
    if o.get('Hangs') or o.get('Rope'):
        return []
    b = body_box(o)
    if not b:
        return []
    x, y, w, h = b
    feet = int(y + h - FEET - 20)
    west = [int(x - 70 - MID_X), feet]
    east = [int(x + w + 70 - MID_X), feet]
    common = dict(box=b, body=o.get('Id'), floats=bool(o.get('Floats')))
    tests = []
    for name, start, steps, what in (
            ('pusheast', west, [(['Right'], 1.0, 6.0)], 'walk into it from the west and push east for five seconds'),
            ('pushwest', east, [(['Left'], 1.0, 6.0)], 'walk into it from the east and push west for five seconds'),
            ('pull', west, [(['Right'], 1.0, 2.0), (['A'], 1.6, 6.0), (['Left'], 2.2, 6.0)], 'walk up from the west, grip it with A, pull west'),
            ('top', [int(x + w / 2 - MID_X), int(y - FEET - 60)], [(['Right'], 2.0, 4.0)], 'drop onto its top, then walk off east'),
            ('mash', west, [(['Right'], 1.0, 1.8)] + mash(1.8, 7.0), 'walk up to it from the west, mash every action key'),
            ('resteast', west, [(['Right'], 1.0, 2.4)], 'walk into it from the west, let go and stand beside it: the gap between him and it'),
            ('restwest', east, [(['Left'], 1.0, 2.4)], 'walk into it from the east, let go and stand beside it: the gap between him and it')):
        t = base(level_name, level, o, name, what)
        t.update(start=start, seconds=steps[-1][2] + 5.0, expect='settle', steps=steps, **common)
        tests.append(t)
    return tests


def crate(level_name, level, o):
    """A crate is pushed and pulled as any pushable, and two kicks break it; a Needed one is found again after."""
    tests = pushable(level_name, level, o)
    if not tests:
        return []
    #--- Afloat it is boarded, not kicked from the bank.
    if o.get('Floats'):
        return tests
    x, y, w, h = tests[0]['box']
    t = base(level_name, level, o, 'break', 'walk up to it from the west and kick it until it breaks')
    steps = [(['Right'], 1.0, 1.5)] + taps('S', 2.0, 4.2, 0.7) + ([(['Left'], 4.6, 5.6)] if o.get('Needed') else [])
    t.update(start=tests[0]['start'], seconds=14.0 if o.get('Needed') else 6.0, expect='breaks', needed=bool(o.get('Needed')), steps=steps, box=tests[0]['box'],
             body=o.get('Id'))
    return tests + [t]


MAKERS = {'crate': crate, 'rope': rope, 'water': water, 'climbable': climbable, 'ledge': ledge, 'pushable': pushable}


def make(level_name, level, o, kinds):
    k = kind_of(o)
    m = MAKERS.get(k) if k in kinds else None
    return m(level_name, level, o) if m else []
