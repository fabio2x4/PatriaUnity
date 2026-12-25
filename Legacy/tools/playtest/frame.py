"""Looks at the frames themselves, in every chapter: where the ground runs out at the frame's foot (GAP), what is drawn at one depth (TIE)
and whose end shows in mid-air (LOOSE: a plant's foot, a hung one's top, or a side its card cuts, with only the backdrop past it; PULLED: a near
one the frame's edge has had to drag so far that it is thinned where he stands).

py tools/playtest/frame.py [--levels L7,L8] [--tests] [--step 400] [--only GAP|TIE|LOOSE] [--jobs 4] [--no-shots] [--exe path]

The game does the looking (Level.Faults.cs, --faults): it lays a key colour where the backdrop was and reads what is left of it along the
frame's foot, and before the world's batch is sorted it reads every picture's depth. Two kinds of run, hidden, several at once:
  - visits: he is put down every --step px along every walk line and looked at once at rest;
  - walks: he runs in and out over each end of every Reveal, for the view is wrong while it moves, not when it has arrived.
Writes playtests/frame-<stamp>/REPORT.md, results.json and, for each gap, a shot of the place.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'shots'))
import playtest  # noqa: E402
from sweep import ground, lines  # noqa: E402

#--- Position is his picture's top left; put down this far over the ground he lands within the visit.
DROP = 165
CHUNK = 90
RUN = 7.0


def visits(level, step):
    """Places on every walk line, a step apart and closer inside a reveal, west to east."""
    near = [(r['From'] - 200, r['To'] + 200) for r in level.get('Reveals') or []]
    out = set()
    for line in lines(level):
        x0, x1 = line[0][0], line[-1][0]
        x = x0 + min(60, (x1 - x0) / 2)
        while x < x1:
            y = ground([line], x)
            if y is not None:
                out.add((int(x), int(y - DROP)))
            x += step / 4 if any(a <= x <= b for a, b in near) else step
    return sorted(out)


def walks(name, level):
    """Over each end of each reveal, both ways, at a run."""
    walk = lines(level)
    out = []
    for i, r in enumerate(level.get('Reveals') or []):
        for end in ('From', 'To'):
            for way, key in ((1, 'Right'), (-1, 'Left')):
                x = r[end] - way * 500
                y = ground(walk, x)
                if y is not None:
                    out.append({'level': name, 'key': '%s reveal %d %s %s' % (name, i, end, key), 'start': (int(x), int(y - DROP)),
                                'steps': [(['LeftShift', key], 0.6, RUN - 1)], 'seconds': RUN})
    return out


def play(job, exe, out):
    """One run of the game; its findings, each with the command that opens the place."""
    faults = os.path.join(out, 'runs', job['key'].replace(' ', '_') + '.txt')
    common = ['--hidden', '--seed', str(playtest.SEED), '--faults', faults, '--level', job['level']]
    if 'visits' in job:
        listed = faults[:-4] + '.visits'
        open(listed, 'w').write('\n'.join('%d,%d' % v for v in job['visits']))
        a = common + ['--turbo', '4', '--visits', listed]
        limit = 60 + len(job['visits'])
    else:
        a = common + ['--turbo', '4', '--start', '%d,%d' % job['start'], '--seconds', str(job['seconds']), '--script', playtest.script_text(job['steps'])]
        limit = 90
    p = subprocess.Popen([exe] + a, cwd=playtest.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        code = p.wait(limit)
    except subprocess.TimeoutExpired:
        p.kill()
        code = 'timeout'
    found, seen = [], 0
    for line in open(faults, encoding='utf-8').read().splitlines() if os.path.exists(faults) else []:
        f = line.split('\t')
        if f[0] == 'SEEN':
            seen += 1
        elif f[0] == 'LEFT':
            code = 'left the chapter with %s places to go' % f[1]
        elif f[0] == 'GAP':
            found.append(dict(kind='GAP', level=job['level'], run=job['key'], moving='steps' in job, x0=int(f[1]), x1=int(f[2]), tall=int(f[3]), zoom=float(f[4]), him=(int(f[5]), int(f[6])), foot=int(f[7])))
        elif f[0] in ('LOOSE', 'PULLED'):
            found.append(dict(kind='LOOSE', what=f[0], level=job['level'], run=job['key'], id=f[1], texture=f[2], side=f[3], depth=float(f[4]), box=[int(v) for v in f[5:9]],
                              much=int(f[9]), zoom=float(f[10]), him=(int(f[11]), int(f[12]))))
        elif f[0] == 'TIE':
            found.append(dict(kind='TIE', level=job['level'], run=job['key'], depth=f[1], layer=f[2], a=f[3], b=f[4], at=(int(f[5]), int(f[6])), over=int(f[7]), him=(int(f[8]), int(f[9]))))
    return dict(key=job['key'], code=code, seen=seen, asked=len(job.get('visits', [])), found=found, job=job)


def under(walk, g):
    """The part of a gap whose own ground is on screen and stops short of the frame's foot, or None: that is the fault. Where the ground
    line itself is under the frame, or there is none, he looks out over a valley or a drop, as he should."""
    out = []
    for x in range(g['x0'], g['x1'] + 1, 10):
        if any(g['foot'] - 260 < y < g['foot'] - 3 for y in (ground([line], x) for line in walk) if y is not None):
            out.append(x)
    return dict(g, x0=out[0], x1=max(out[-1], out[0] + 1)) if out else None


def merged(gaps):
    """Gaps of one chapter that touch, as one place: its span, its tallest frame."""
    out = []
    for g in sorted(gaps, key=lambda g: (g['level'], g['moving'], g['x0'])):
        last = out[-1] if out else None
        if last and last['level'] == g['level'] and last['moving'] == g['moving'] and g['x0'] <= last['x1'] + 40 and abs(g['foot'] - last['foot']) < 200:
            last['x1'] = max(last['x1'], g['x1'])
            last['frames'] += 1
            if g['tall'] > last['tall']:
                last.update(tall=g['tall'], zoom=g['zoom'], him=g['him'], foot=g['foot'], run=g['run'])
        else:
            out.append(dict(g, frames=1))
    return sorted(out, key=lambda g: -(g['x1'] - g['x0']) * g['tall'])


def start(g):
    return ['--level', g['level'], '--start', '%d,%d' % (g['him'][0] - 27, g['him'][1] - DROP)]


def shoot(g, exe, out):
    path = os.path.join(out, 'shots', '%s_%06d.png' % (g['level'], g['him'][0]))
    p = subprocess.Popen([exe, '--hidden', '--seed', str(playtest.SEED), '--turbo', '4', '--seconds', '4', '--shot', path, '--shot-at', '2.5'] + start(g),
                         cwd=playtest.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(60)
    except subprocess.TimeoutExpired:
        p.kill()
    return path if os.path.exists(path) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--levels')
    ap.add_argument('--tests', action='store_true', help='also the test beds')
    ap.add_argument('--step', type=int, default=400)
    ap.add_argument('--only', choices=['GAP', 'TIE', 'LOOSE'])
    ap.add_argument('--jobs', type=int, default=4, help='each game holds up to 3 GB')
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--exe', default=playtest.EXE)
    a = ap.parse_args()
    a.exe = os.path.abspath(a.exe)
    if playtest.stale(a.exe):
        sys.exit('the exe is older than the code: build it first (an exe without --visits never quits)')

    began = datetime.datetime.now()
    out = os.path.join(playtest.OUT, 'frame-' + began.strftime('%Y%m%d-%H%M%S'))
    os.makedirs(os.path.join(out, 'runs'))
    os.makedirs(os.path.join(out, 'shots'))
    jobs = []
    for name in a.levels.split(',') if a.levels else playtest.chapters(a.tests):
        level = playtest.load(name)
        places = visits(level, a.step)
        jobs += [{'level': name, 'key': '%s visits %d' % (name, i // CHUNK), 'visits': places[i:i + CHUNK]} for i in range(0, len(places), CHUNK)]
        jobs += walks(name, level)
    jobs.sort(key=lambda j: -len(j.get('visits', [])))

    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        runs = list(pool.map(lambda j: play(j, a.exe, out), jobs))
        found = [f for r in runs for f in r['found'] if not a.only or f['kind'] == a.only]
        walk = {name: lines(playtest.load(name)) for name in {j['level'] for j in jobs}}
        bare = [f for f in found if f['kind'] == 'GAP']
        gaps = [u for u in (under(walk[g['level']], g) for g in bare) if u]
        views = len(bare) - len(gaps)
        gaps = merged(gaps)
        #--- A moving gap is gone once he stands still: the walk is its evidence, not a shot.
        shots = {} if a.no_shots else dict(zip(range(len(gaps)), pool.map(lambda g: None if g['moving'] else shoot(g, a.exe, out), gaps)))
    ties = {}
    for t in (f for f in found if f['kind'] == 'TIE'):
        ties.setdefault((t['layer'], t['a'], t['b']), []).append(t)
    loose = {}
    for t in (f for f in found if f['kind'] == 'LOOSE'):
        loose.setdefault((t['what'], t['level'], t['id'], t['side'], t['texture']), []).append(t)
    #--- A run cut short has seen only part of its places: said, never counted as clean.
    short = [r for r in runs if r['code'] != 0 or r['seen'] < r['asked'] or not r['seen']]

    took = (datetime.datetime.now() - began).total_seconds()
    md = ['# Frame %s' % began.strftime('%Y-%m-%d %H:%M'), '',
          '%d gaps, %d tied pairs, %d frames looked at in %d runs, %d runs cut short, %.0f s. Left out: %d looks out over a valley or a drop.' % (len(gaps), len(ties), sum(r['seen'] for r in runs), len(runs), len(short), took, views), '',
          '## Gaps: no ground at the frame\'s foot', '', '| level | world x | tall | zoom | he stands at | frame foot | when | shot |', '|---|---|---|---|---|---|---|---|']
    for i, g in enumerate(gaps):
        md.append('| %s | %d to %d | %d | %.2f | %d,%d | %d | %s | %s |' % (g['level'], g['x0'], g['x1'], g['tall'], g['zoom'], *g['him'], g['foot'],
                  'moving: ' + g['run'] if g['moving'] else 'at rest', os.path.basename(shots.get(i) or '')))
    md += ['', '## Ties: two pictures at one depth, overlapping', '', '| pass | picture | picture | depth | px | where | levels |', '|---|---|---|---|---|---|---|']
    for (layer, p, q), t in sorted(ties.items(), key=lambda kv: -len(kv[1])):
        w = max(t, key=lambda f: f['over'])
        md.append('| %s | %s | %s | %s | %d | %s %d,%d | %s |' % (layer, p, q, w['depth'], w['over'], w['level'], *w['at'], ' '.join(sorted({f['level'] for f in t}))))
    md += ['', '## Loose ends: cut in mid-air, or thinned', '', '| what | level | id | picture | side | depth | frames | at worst, box | px | zoom | he stands at |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for (what, level, who, side, tex), t in sorted(loose.items()):
        w = max(t, key=lambda f: f['much'])
        md.append('| %s | %s | %s | %s | %s | %.2f | %d | %s | %d | %.2f | %d,%d |' % (what, level, who, tex, side, w['depth'], len(t), w['box'], w['much'], w['zoom'], *w['him']))
    if short:
        md += ['', '## Runs cut short', ''] + ['- %s: %s, %d of %d places seen' % (r['key'], r['code'], r['seen'], r['asked']) for r in short]
    open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    json.dump(dict(gaps=gaps, loose=[f for ts in loose.values() for f in ts], ties=[t for ts in ties.values() for t in ts]), open(os.path.join(out, 'results.json'), 'w', encoding='utf-8'), indent=1)
    print('%d gaps, %d tied pairs, %d loose ends, %d runs cut short, %.0f s: %s' % (len(gaps), len(ties), len(loose), len(short), took, os.path.join(out, 'REPORT.md')))
    sys.exit(1 if gaps or ties or loose or short else 0)


if __name__ == '__main__':
    main()
