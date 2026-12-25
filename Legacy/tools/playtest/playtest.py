"""Plays every rope, pool, climbable, drop-through ledge and pushable in the chapters, hidden and fast, and reports what broke; walks into
every hole in the ground the game reports, from both sides, and back out (holes.py: never through the world, never kept down in it).
With --sweeps it also finds, for every hole in the ground the game reports, the take-off frames that carry a running jump across.

py tools/playtest/playtest.py [--levels L1,L3] [--kinds rope,water,climbable,ledge,pushable,crate,hole] [--sweeps] (--kinds none --sweeps: sweeps alone) [--tests] [--jobs 3] [--turbo 8] [--only text] [--exe path] [--list]

Tests are made from the level files each run, so a moved, added or removed object is followed without editing anything here.
Each test opens the chapter beside its object (--start), presses keys on a script, and reads the game's --trace afterwards.
Writes playtests/<stamp>/REPORT.md (failures first, each with a command that opens the same moment in a window), results.json and, with --sweeps, sweeps.json (the next run says what each window was before).
"""
import argparse
import concurrent.futures
import datetime
import glob
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CONTENT = os.path.join(ROOT, 'PMGuanabo2x4', 'Content')
LEVELS = os.path.join(CONTENT, 'Levels')
SOURCE = os.path.join(ROOT, 'PMGuanabo2x4')
EXE = os.path.join(SOURCE, 'bin', 'Verify', 'PMGuanabo2x4.exe')
OUT = os.path.join(ROOT, 'playtests')
SEED = 1895

sys.path.insert(0, HERE)
import checks  # noqa: E402
import holes  # noqa: E402
import makers  # noqa: E402
import sweeps  # noqa: E402


def chapters(tests):
    """The levels the chapters play, in order, and the test beds when asked."""
    data = json.load(open(os.path.join(CONTENT, 'Chapters.json'), encoding='utf-8-sig'))
    names = [c['Level'] for c in data['Chapters'] if c.get('Level')]
    if tests:
        names += sorted({os.path.basename(p)[:-5] for p in glob.glob(os.path.join(LEVELS, 'L2?.json'))} - set(names))
    return names


def load(name):
    return json.load(open(os.path.join(LEVELS, name + '.json'), encoding='utf-8-sig'))


def stale(exe):
    """True when a .cs file is newer than the exe."""
    newest = max(os.path.getmtime(p) for p in glob.glob(os.path.join(SOURCE, '**', '*.cs'), recursive=True) if '\\bin\\' not in p and '\\obj\\' not in p)
    return os.path.getmtime(exe) < newest


def script_text(steps):
    """[(keys, from, to)] as the game's --script string."""
    return ';'.join('%s@%.3f-%.3f' % (','.join(k), a, b) for k, a, b in steps)


def args_for(test, trace=None, fast=None):
    """The command line: hidden and fast for the runner, a plain window for a person to watch."""
    a = ['--level', test['level'], '--start', '%d,%d' % tuple(test['start']), '--seconds', '%.2f' % test['seconds'], '--seed', str(SEED)]
    if test.get('remember'):
        a += ['--remember', ','.join(test['remember'])]
    if test['steps']:
        a += ['--script', script_text(test['steps'])]
    if fast:
        a += ['--hidden', '--turbo', str(fast)]
    if trace:
        a += ['--trace', trace]
    return a


def shown(exe, a):
    return '& "%s" %s' % (exe, ' '.join('"%s"' % v if (' ' in v or ';' in v or '\\' in v) else v for v in a))


def run(test, exe, out, turbo):
    trace = os.path.join(out, 'traces', test['key'] + '.txt')
    crash = os.path.join(out, 'traces', test['key'] + '.crash.txt')
    a = args_for(test, trace, turbo) + ['--crash-log', crash]
    p = subprocess.Popen([exe] + a, cwd=ROOT)
    try:
        code = p.wait(60 + test['seconds'] * 2)
    except subprocess.TimeoutExpired:
        p.kill()
        code = 'timeout'
    lines = open(trace, encoding='utf-8', errors='replace').read().splitlines() if os.path.exists(trace) else []
    crashed = open(crash, encoding='utf-8', errors='replace').read() if os.path.exists(crash) else None
    findings = checks.judge(test, lines, code, crashed)
    return dict(test, trace=trace, exit=code, findings=findings, play=shown(exe, args_for(test)))


def report(results, out, exe, started, extra=()):
    fails = [r for r in results if any(f['level'] == 'FAIL' for f in r['findings'])]
    warns = [r for r in results if r not in fails and any(f['level'] == 'WARN' for f in r['findings'])]
    took = (datetime.datetime.now() - started).total_seconds()
    md = ['# Playtest %s' % started.strftime('%Y-%m-%d %H:%M'), '',
          '%d tests, %d failed, %d warned, %d passed in %.0f s. Exe `%s`%s.' % (
              len(results), len(fails), len(warns), len(results) - len(fails) - len(warns), took, exe, ' (STALE: older than the code)' if stale(exe) else ''), '',
          'Each `play` command opens that test in a normal window at normal speed with the same keys, to watch it by hand.', '']
    for title, group in (('Failed', fails), ('Warnings', warns)):
        if not group:
            continue
        md += ['## %s' % title, '']
        for r in group:
            md += ['### %s %s: %s' % (r['level'], r['what'], r['name']), '']
            md += ['- %s: %s' % (f['level'], f['text']) for f in r['findings'] if f['level'] != 'INFO']
            md += ['- trace: `%s`' % os.path.relpath(r['trace'], ROOT), '- play: `%s`' % r['play'], '']
    summaries = checks.summaries(results)
    if summaries:
        md += ['## Per object', ''] + summaries + ['']
    md += list(extra)
    open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(md))
    json.dump(results, open(os.path.join(out, 'results.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return len(fails), len(warns)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--levels', help='comma list; default every chapter')
    ap.add_argument('--kinds', default='rope,water,climbable,ledge,pushable,crate,hole')
    ap.add_argument('--tests', action='store_true', help='also the test beds L21-L25')
    ap.add_argument('--only', help='run only tests whose key contains this text')
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--turbo', type=int, default=8)
    ap.add_argument('--exe', default=EXE)
    ap.add_argument('--list', action='store_true', help='print the tests and their play commands, run nothing')
    ap.add_argument('--sweeps', action='store_true', help='also sweep the take-off frame at every gap between pieces of ground (slow)')
    a = ap.parse_args()

    names = a.levels.split(',') if a.levels else chapters(a.tests)
    kinds = a.kinds.split(',')
    tests = []
    for name in names:
        level = load(name)
        for o in level.get('WorldObjects', []):
            tests += makers.make(name, level, o, kinds)
        if 'hole' in kinds and os.path.exists(a.exe):
            tests += holes.tests(name, level, holes.probe_runner(a.exe, args_for))
    if a.only:
        tests = [t for t in tests if a.only.lower() in t['key'].lower()]
    if a.list:
        for t in tests:
            print('%s  %s' % (t['key'], shown(a.exe, args_for(t))))
        print('%d tests' % len(tests))
        return
    if not os.path.exists(a.exe):
        sys.exit('no exe at %s: dotnet build PMGuanabo2x4 -p:OutputPath=bin\\Verify\\' % a.exe)
    if stale(a.exe):
        print('WARNING: the exe is older than the code; build it first or the tests play old behaviour')

    started = datetime.datetime.now()
    out = os.path.join(OUT, started.strftime('%Y%m%d-%H%M%S'))
    os.makedirs(os.path.join(out, 'traces'))
    results = []
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        for r in pool.map(lambda t: run(t, a.exe, out, a.turbo), tests):
            mark = 'FAIL' if any(f['level'] == 'FAIL' for f in r['findings']) else 'warn' if any(f['level'] == 'WARN' for f in r['findings']) else 'ok'
            print('%-4s %s' % (mark, r['key']), flush=True)
            results.append(r)
    extra = []
    if a.sweeps:
        def swept(t):
            r = run(t, a.exe, out, a.turbo)
            #--- A failed jump falls by design; only a crash or a hang in a sweep is a finding.
            if any(f['level'] == 'FAIL' and (f['text'].startswith('crashed') or f['text'].startswith('never quit')) for f in r['findings']):
                results.append(r)
            return r
        extra = sweeps.run_all(names, load, swept, out, OUT, a.jobs, lambda t: shown(a.exe, args_for(t)))
    fails, warns = report(results, out, a.exe, started, extra)
    print('%d tests, %d failed, %d warned: %s' % (len(results), fails, warns, os.path.join(out, 'REPORT.md')))


if __name__ == '__main__':
    main()
