"""Jump timing sweeps: for each gap between two pieces of ground, the take-off frames that carry him across, running, both ways."""
import concurrent.futures
import glob
import json
import os
import re

import checks
from makers import FEET, MID_X

#--- Narrower is a seam he walks over; wider than a running jump carries is a crossing some other way.
NARROWEST, WIDEST = 24, 420
#--- How much higher the far side may be: the ledge catch takes tops up to about his head.
HIGHEST_RISE = 250
#--- From this far before the edge to a little after it, the coyote time: in frames.
EARLY, LATE, COARSE = 42, 30, 3
SPRINT = ['Right', 'LeftShift']


HOLE = re.compile(r'^\s+hole (\d+)-(\d+), ground west (\w+), east (\w+)(, pit)?')


def gaps(name, level, run):
    """Every hole in the ground a running jump might be meant for, as the game itself finds them (--trace names each hole):
    not a seam, not water, ground on both sides, the far side within reach of the ledge catch."""
    probe = {'key': '%s_holes' % name, 'level': name, 'kind': 'gap', 'name': 'holes', 'test': 'holes', 'what': 'list the holes',
             'deathY': level.get('DeathY'), 'remember': [], 'start': list(level.get('PlayerStart') or [300, 400]), 'seconds': 0.3, 'steps': []}
    trace = run(probe)['trace']
    waters = [(o['Position'][0], o['Position'][0] + o['Size'][0]) for o in level['WorldObjects'] if o.get('kind') == 'water']
    out = []
    for line in open(trace, encoding='utf-8', errors='replace') if os.path.exists(trace) else []:
        m = HOLE.match(line)
        if not m or m.group(3) == 'none' or m.group(4) == 'none':
            continue
        xa, xb, ya, yb = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        mid = (xa + xb) / 2
        if not NARROWEST <= xb - xa <= WIDEST or abs(ya - yb) > HIGHEST_RISE or any(w0 <= mid <= w1 for w0, w1 in waters):
            continue
        out.append({'level': name, 'xa': xa, 'ya': ya, 'xb': xb, 'yb': yb, 'pit': bool(m.group(5)), 'deathY': level.get('DeathY')})
    return out


def runway(g, side):
    """Where he starts his run, and the edge he jumps from: 360 px back, dropped from over the ground at the edge so a slope still lands him."""
    if side == 'east':
        edge, x, y = g['xa'], g['xa'] - 360, g['ya']
    else:
        edge, x, y = g['xb'], g['xb'] + 360, g['yb']
    return [int(x - MID_X), int(y - FEET - 120)], edge


def test(g, side, key, steps, seconds):
    start, _ = runway(g, side)
    return {'key': '%s_gap_%d_%s_%s' % (g['level'], int(g['xa']), side, key), 'level': g['level'], 'kind': 'gap', 'name': 'gap %d-%d' % (g['xa'], g['xb']),
            'test': key, 'what': 'run %s and jump' % side, 'deathY': g['deathY'], 'remember': [], 'start': start, 'seconds': seconds, 'steps': steps}


def keys(side):
    return [('Left' if side == 'west' and k == 'Right' else k) for k in SPRINT]


def crossing(trace, side, edge):
    """The time his middle passes the edge, between two samples, at the speed between them."""
    s = checks.samples(open(trace, encoding='utf-8', errors='replace').read().splitlines()) if os.path.exists(trace) else []
    for p, q in zip(s, s[1:]):
        a, b = p['x'] + MID_X, q['x'] + MID_X
        if (side == 'east' and a < edge <= b) or (side == 'west' and a > edge >= b):
            return p['t'] + checks.SAMPLE_SECONDS * (edge - a) / (b - a)
    return None


def landed(trace, g, side):
    """Standing past the far edge at the end, without having died or been put back on the way."""
    text = open(trace, encoding='utf-8', errors='replace').read().splitlines() if os.path.exists(trace) else []
    s = checks.samples(text)
    if any('player dies' in l or 'UNPLANNED FALL' in l for l in text):
        return False
    if not s or s[-1]['state'] != 'on ground':
        return False
    #--- Nobody stands over a hole, so standing past its middle is standing on the far side.
    x, mid = s[-1]['x'] + MID_X, (g['xa'] + g['xb']) / 2
    return x > mid if side == 'east' else x < mid


def sweep(g, side, run, pool):
    """The take-off window in frames before the edge (positive) or after it (negative), from a coarse pass and single frames at its ends."""
    approach = test(g, side, 'approach', [(keys(side), 0.5, 4.5)], 5.0)
    r = run(approach)
    t_edge = crossing(r['trace'], side, runway(g, side)[1])
    if t_edge is None:
        return {'gap': approach['name'], 'level': g['level'], 'side': side, 'window': None, 'note': 'never reached the edge running'}

    tried = {}

    def jump(k):
        take = t_edge - k / 60.0
        t = test(g, side, 'k%+d' % k, [(keys(side), 0.5, take + 0.9), (['Space'], take, take + 0.35)], take + 3.5)
        return k, landed(run(t)['trace'], g, side)

    for k, ok in pool.map(jump, range(-LATE, EARLY + 1, COARSE)):
        tried[k] = ok
    #--- Single frames wherever two coarse neighbours disagree.
    ks = sorted(tried)
    fill = [k for a, b in zip(ks, ks[1:]) if tried[a] != tried[b] for k in range(a + 1, b)]
    for k, ok in pool.map(jump, fill):
        tried[k] = ok
    good = sorted(k for k, ok in tried.items() if ok)
    out = {'gap': approach['name'], 'level': g['level'], 'side': side, 'window': len(good), 'pit': g['pit']}
    if good:
        out.update(first=good[-1], last=good[0], open_early=good[-1] >= EARLY, open_late=good[0] <= -LATE)
        best = good[len(good) // 2]
        take = t_edge - best / 60.0
        out['example'] = test(g, side, 'best', [(keys(side), 0.5, take + 0.9), (['Space'], take, take + 0.35)], take + 3.5)
    return out


def previous(out_root, current):
    """The last earlier run's sweep results, by gap and side."""
    for d in sorted(glob.glob(os.path.join(out_root, '*')), reverse=True):
        f = os.path.join(d, 'sweeps.json')
        if os.path.abspath(d) != os.path.abspath(current) and os.path.exists(f):
            return {(s['level'], s['gap'], s['side']): s for s in json.load(open(f, encoding='utf-8'))}
    return {}


def run_all(levels, load, run, out, out_root, jobs, shown):
    results = []
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for name in levels:
            for g in gaps(name, load(name), run):
                for side in ('east', 'west'):
                    r = sweep(g, side, run, pool)
                    print('sweep %s %s %s: %s frames' % (name, r['gap'], side, r['window']), flush=True)
                    results.append(r)
    before = previous(out_root, out)
    md = ['## Jump windows', '', 'Take-off frames that carry him across, running (Shift) both ways; counted before the edge, negative after it.', '']
    for r in results:
        was = before.get((r['level'], r['gap'], r['side']))
        then = '' if not was or was.get('window') == r['window'] else ' (was %s)' % was.get('window')
        if r['window'] is None:
            md.append('- %s %s going %s: %s' % (r['level'], r['gap'], r['side'], r['note']))
            continue
        flag = ''
        if r['window'] == 0:
            flag = '  **no take-off clears it: a jump cannot cross here**'
        elif r['window'] <= 2:
            flag = '  **tight: %d frames is hard for a hand**' % r['window']
        span = ' (%+d to %+d)' % (r['first'], r['last']) if r['window'] else ''
        wide = ', wider than the sweep' if r.get('open_early') or r.get('open_late') else ''
        md.append('- %s %s%s going %s: %d frames%s%s%s%s' % (r['level'], r['gap'], ' (pit)' if r.get('pit') else '', r['side'], r['window'], span, wide, then, flag))
        if r.get('example'):
            md.append('  - play the middle of it: `%s`' % shown(r['example']))
    json.dump([{k: v for k, v in r.items() if k != 'example'} for r in results], open(os.path.join(out, 'sweeps.json'), 'w', encoding='utf-8'), indent=1)
    return md
