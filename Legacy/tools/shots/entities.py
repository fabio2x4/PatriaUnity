"""Finds every placement of an entity across the chapters, shoots each from a game start command, and writes a report another agent reads.

py tools/shots/entities.py --kind water [--texture RE] [--id RE] [--match RE] [--has KEY] [--section NAME]
                           [--levels L1,L3] [--tests] [--name pools] [--list] [--wait 5.5] [--exe path]
py tools/shots/entities.py --again inspections/pools-20261211-2130 [--only L3-01,L7-02] [--faults]

Writes inspections/<name>-<stamp>/: one shot per place (wide ones get several), a copy with the entity boxed in red, contact sheets,
manifest.json (every instance: level, Id, world box, JSON line, the builder lines that place it, the start commands, the shots) and
REPORT.md. --again reshoots a run's instances where the level files put them now and lays each before beside after.
One run at a time: every shot opens a game window.
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'media'))
import pictures
from sweep import lines

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CONTENT = os.path.join(ROOT, 'PMGuanabo2x4', 'Content')
LEVELS = os.path.join(CONTENT, 'Levels')
OUT = os.path.join(ROOT, 'inspections')
EXE = os.path.join(ROOT, 'PMGuanabo2x4', 'bin', 'Verify', 'PMGuanabo2x4.exe')
VIEW_W, VIEW_H = 1366, 768
#--- Wider than this, an entity is shot every SPAN pixels along it rather than once.
WIDE, SPAN = 1100, 1000


def chapters(tests):
    """The levels the chapters play, in order, and the test beds when asked."""
    data = json.load(open(os.path.join(CONTENT, 'Chapters.json'), encoding='utf-8-sig'))
    names = [c['Level'] for c in data['Chapters'] if c.get('Level')]
    if tests:
        names += sorted({os.path.basename(p)[:-5] for p in glob.glob(os.path.join(LEVELS, 'L2?.json'))} - set(names))
    return names


def load(name):
    return json.load(open(os.path.join(LEVELS, name + '.json'), encoding='utf-8-sig'))


sizes = {}


def picture_size(name):
    if name not in sizes:
        try:
            sizes[name] = Image.open(pictures.path(name)).size
        except Exception:
            sizes[name] = None
    return sizes[name]


def box(o):
    """The entity's world box (x, y, w, h) and how it was found."""
    s = float(o.get('Scale', 1) or 1)
    if 'Position' in o and 'Size' in o:
        return [*o['Position'], *o['Size']], 'size'
    if o.get('Surfaces'):
        px, py = o['Position']
        pts = [(px + x * s, py + y * s) for surf in o['Surfaces'] for x, y in surf['Vertices']]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)], 'surfaces'
    if o.get('Area'):
        return list(o['Area']), 'area'
    if 'Position' in o and o.get('TextureName') and picture_size(o['TextureName']):
        w, h = picture_size(o['TextureName'])
        frames = o.get('Frames') if isinstance(o.get('Frames'), int) else 1
        return [*o['Position'], w / frames * s, h * s], 'picture'
    if 'Position' in o:
        return [o['Position'][0] - 20, o['Position'][1] - 20, 40, 40], 'point'
    return None, None


def section_items(level, section):
    """A top-level section as (index, entity) pairs: dicts as they are, [x, y] as a point, [x0, x1, ...] as a span across the view."""
    out = []
    for i, item in enumerate(level.get(section) or []):
        if isinstance(item, dict) and 'Positions' in item:
            for j, p in enumerate(item['Positions']):
                out.append(('%d.%d' % (i, j), dict(item, Position=p, Positions=None)))
        elif isinstance(item, dict):
            out.append((str(i), item))
        elif isinstance(item, list) and len(item) >= 2 and section in ('Checkpoints', 'PlayerStart'):
            out.append((str(i), {'Position': item[:2]}))
        elif isinstance(item, list) and len(item) >= 2:
            out.append((str(i), {'Position': [item[0], 0], 'Size': [item[1] - item[0], VIEW_H], 'Span': item}))
    return out


def matches(o, a):
    if a.kind and o.get('kind') not in a.kind.split(','):
        return False
    if a.texture and not any(re.search(a.texture, str(o.get(k) or ''), re.I) for k in ('TextureName', 'FrontTexture', 'Textures')):
        return False
    if a.id and not any(re.search(a.id, str(o.get(k) or ''), re.I) for k in ('Id', 'Name')):
        return False
    if a.has and not all(k in o for k in a.has.split(',')):
        return False
    if a.match and not re.search(a.match, json.dumps(o, ensure_ascii=False), re.I):
        return False
    return True


tool_texts = None


def builders(name):
    """The level's builder scripts: tools/levels/l3.py and its parts l3_*.py."""
    lo = name.lower()
    found = [os.path.join(ROOT, 'tools', 'levels', lo + '.py')] + sorted(glob.glob(os.path.join(ROOT, 'tools', 'levels', lo + '_*.py')))
    return [os.path.relpath(p, ROOT).replace('\\', '/') for p in found if os.path.exists(p)]


def source_hits(needle, first=(), limit=6):
    """Lines under tools/ that name the entity: the level builders write the JSON, so a fix goes there, not in the level file."""
    global tool_texts
    if tool_texts is None:
        tool_texts = []
        for p in glob.glob(os.path.join(ROOT, 'tools', '**', '*.py'), recursive=True):
            try:
                tool_texts.append((os.path.relpath(p, ROOT).replace('\\', '/'), open(p, encoding='utf-8').read().splitlines()))
            except UnicodeDecodeError:
                pass
    hits = []
    for rel, text in sorted(tool_texts, key=lambda t: t[0] not in first):
        for n, line in enumerate(text, 1):
            if needle in line:
                hits.append('%s:%d' % (rel, n))
                if len(hits) >= limit:
                    return hits
    return hits


def json_line(name, o):
    """The line of the level file where the entity's Id (or texture and position) is written."""
    text = open(os.path.join(LEVELS, name + '.json'), encoding='utf-8-sig').read().splitlines()
    keys = []
    if o.get('Id'):
        keys.append('"Id": ' + json.dumps(o['Id'], ensure_ascii=False))
    if o.get('Name'):
        keys.append('"Name": ' + json.dumps(o['Name'], ensure_ascii=False))
    for key in keys:
        found = [n for n, line in enumerate(text, 1) if key in line]
        if len(found) == 1:
            return found[0]
    return None


def find(a, names):
    """Every instance the query names, in level order."""
    out = []
    for name in names:
        level = load(name)
        made_by = builders(name)
        pairs = section_items(level, a.section) if a.section else [(str(i), o) for i, o in enumerate(level['WorldObjects'])]
        n = 0
        for index, o in pairs:
            if not matches(o, a):
                continue
            b, how = box(o)
            if b is None:
                continue
            n += 1
            needle = o.get('Id') or o.get('Name') or o.get('TextureName')
            out.append({
                'key': '%s-%02d' % (name, n), 'level': name, 'source': a.section or 'WorldObjects', 'index': index,
                'kind': o.get('kind'), 'Id': o.get('Id') or o.get('Name'), 'TextureName': o.get('TextureName'),
                'Position': o.get('Position'), 'Size': o.get('Size'), 'Depth': o.get('Depth'), 'HiddenUntil': o.get('HiddenUntil'),
                'box': [round(v, 1) for v in b], 'box_from': how,
                'json': 'PMGuanabo2x4/Content/Levels/%s.json:%s' % (name, json_line(name, o) or '?'),
                'builder': made_by,
                'source_hits': source_hits(needle, made_by) if needle else [],
                'verdict': None, 'note': '',
            })
    return out


def grounds(walk, x):
    """Every walk line's y at x, top first."""
    ys = []
    for line in walk:
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            if x0 < x1 and x0 <= x <= x1:
                ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return sorted(ys)


def park(walk, inst, x):
    """Where to drop him so the view shows most of the entity: the ground nearest x whose view (feet at 640 of 768) covers most of it."""
    bx, by, bw, bh = inst['box']
    mid = int(bx + bw / 2)
    best, score = None, -1.0
    for k, cx in enumerate([x, mid] + [c + d for d in (100, -100, 250, -250, 500, -500) for c in (x, mid)]):
        for g in grounds(walk, cx):
            #--- In water he is parked at the surface: dropped onto the bed he sinks out of any view a player has.
            if inst['kind'] == 'water' and bx <= cx <= bx + bw and g > by:
                g = by
            top, bottom = g - 600, g + 110
            seen = max(0.0, min(by + bh, bottom) - max(by, top)) / max(1.0, bh)
            seen -= k * 0.001
            if seen > score:
                best, score = (cx, g), seen
    return best or (x, by + bh)


def stations(inst):
    """The x of each shot: one for a narrow entity, a little west of its middle so he does not stand over it; every SPAN along a wide one."""
    bx, by, bw, bh = inst['box']
    if bw <= WIDE:
        return [int(bx + bw / 2 - (250 if bw < 600 else 0))]
    n = int(bw // SPAN) + 1
    return [int(bx + VIEW_W / 2 - 200 + i * (bw - VIEW_W + 400) / max(1, n - 1)) for i in range(n)]


def commands(exe, inst, x, y, wait, png):
    remember = ['--remember', inst['HiddenUntil']] if inst.get('HiddenUntil') else []
    base = ['--level', inst['level'], '--start', '%d,%d' % (x, y - 190)] + remember
    shot = base + ['--seconds', str(wait + 1.5), '--shot', png, '--shot-at', str(wait)]
    show = lambda args: '& "%s" %s' % (exe, ' '.join('"%s"' % v if ' ' in v or '\\' in v else v for v in args))
    return base, shot, show(base), show(shot)


def boxed(inst, png):
    """A copy of the shot with the entity's box in red, from the view the game wrote beside it; None when the box is off the frame."""
    cam = png + '.camera'
    if not os.path.exists(cam):
        return None, 'no camera file'
    vx, vy, zoom = (float(v) for v in open(cam).read().split())
    im = Image.open(png).convert('RGB')
    sx, sy = im.width / VIEW_W, im.height / VIEW_H
    x, y, w, h = inst['box']
    d = float(inst.get('Depth') or 1)
    #--- A depth prop slides against the view as cuts.py's Placed.screen does: square on when the view is centred on it.
    left = x + (vx + VIEW_W / 2 - (x + w / 2)) * (1 - d) - vx
    top = y - d * vy
    if zoom < 0.999 or zoom > 1.001:
        c = (VIEW_W / 2, VIEW_H / 2)
        left, top, w, h = c[0] + (left - c[0]) * zoom, c[1] + (top - c[1]) * zoom, w * zoom, h * zoom
    on = left < VIEW_W and left + w > 0 and top < VIEW_H and top + h > 0
    dr = ImageDraw.Draw(im)
    dr.rectangle([left * sx, top * sy, (left + w) * sx, (top + h) * sy], outline='red', width=3)
    dr.text((max(4, left * sx + 4), max(4, top * sy - 14)), inst['key'], fill='red')
    out = png[:-4] + '_box.png'
    im.save(out)
    return out, ('on frame' if on else 'OFF FRAME: the start command does not show it') + ('' if abs(zoom - 1) < 0.001 else ', zoomed %.3f' % zoom)


def stale(exe):
    """True when a .cs file is newer than the exe: build it first."""
    newest = max(os.path.getmtime(p) for p in glob.glob(os.path.join(ROOT, 'PMGuanabo2x4', '**', '*.cs'), recursive=True) if '\\bin\\' not in p and '\\obj\\' not in p)
    return os.path.getmtime(exe) < newest


def shoot(insts, out, exe, wait, listing):
    walks = {}
    for inst in insts:
        if inst['level'] not in walks:
            walks[inst['level']] = lines(load(inst['level']))
        inst['shots'] = []
        for k, sx in enumerate(stations(inst)):
            x, y = park(walks[inst['level']], inst, sx)
            png = os.path.join(out, '%s%s.png' % (inst['key'], '' if k == 0 else '_%d' % k))
            base, args, play, cmd = commands(exe, inst, x, y, wait, png)
            shot = {'start': [int(x), int(y - 190)], 'play': play, 'command': cmd, 'png': png}
            inst['shots'].append(shot)
            if listing:
                print('%s  %s' % (inst['key'], play))
                continue
            for f in (png, png + '.camera'):
                if os.path.exists(f):
                    os.remove(f)
            p = subprocess.Popen([exe] + args)
            try:
                p.wait(40)
            except subprocess.TimeoutExpired:
                p.kill()
            if os.path.exists(png):
                shot['boxed'], shot['framing'] = boxed(inst, png)
            else:
                shot['png'], shot['framing'] = None, 'NO SHOT: the run saved nothing'
            print('%s %s at %d,%d: %s' % (inst['key'], inst['Id'] or inst['TextureName'], x, y - 190, shot['framing']), flush=True)


def sheets(insts, out, prefix='sheet', pick=lambda s: s.get('boxed') or s.get('png')):
    """Six frames to a sheet, half size, each labelled with its key."""
    frames = [(i['key'] + ('' if k == 0 else '_%d' % k), pick(s)) for i in insts for k, s in enumerate(i.get('shots', [])) if pick(s)]
    made = []
    for n in range(0, len(frames), 6):
        sheet = Image.new('RGB', (683 * 3, 384 * 2), 'white')
        for j, (key, path) in enumerate(frames[n:n + 6]):
            im = Image.open(path).convert('RGB').resize((683, 384), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 4), key, fill='red')
            sheet.paste(im, (683 * (j % 3), 384 * (j // 3)))
        name = os.path.join(out, '%s_%02d.png' % (prefix, n // 6))
        sheet.save(name)
        made.append(name)
    return made


def git(*args):
    try:
        return subprocess.run(['git'] + list(args), cwd=ROOT, capture_output=True, text=True).stdout.rstrip()
    except Exception:
        return ''


def report(m, out, title, run=None):
    """REPORT.md: what was looked for, then each instance with where it is written, how to see it and its shots."""
    L = ['# %s' % title, '',
         'Query: `%s`  ' % m['query'], 'Taken: %s on %s (%s)  ' % (m['taken'], m['git']['head'], 'dirty: ' + ', '.join(m['git']['dirty']) if m['git']['dirty'] else 'clean'),
         'Exe: `%s`%s  ' % (m['exe'], ' (STALE: older than the code)' if m.get('stale') else ''),
         'Folder: `%s`' % out, '',
         'Each instance: the level file line, the builder lines under tools/ that place it (fix there, then rebuild the level), and the',
         'start commands. `play` opens the game there to look by hand; `shot` is the run that took the picture. `_box.png` is the shot',
         'with the entity boxed in red. Record a verdict ("fault" / "ok") and a note per instance in manifest.json; then',
         '`py tools/shots/entities.py --again "%s" --faults` reshoots the faults after the fix, before beside after.' % (run or out), '']
    if m.get('sheets'):
        L += ['Contact sheets:', ''] + ['- `%s`' % s for s in m['sheets']] + ['']
    L += ['| key | level | kind | Id | texture | world box x,y,w,h | framing |', '|---|---|---|---|---|---|---|']
    for i in m['instances']:
        L.append('| %s | %s | %s | %s | %s | %s | %s |' % (i['key'], i['level'], i['kind'] or i['source'], i['Id'] or '', i['TextureName'] or '',
                                                         ','.join('%g' % v for v in i['box']), '; '.join(s.get('framing', '') for s in i.get('shots', []))))
    for i in m['instances']:
        L += ['', '## %s  %s' % (i['key'], i['Id'] or i['TextureName'] or ''), '',
              '- kind `%s`, texture `%s`, box from %s `%s`%s' % (i['kind'], i['TextureName'], i['box_from'], i['box'], ', depth %s' % i['Depth'] if i['Depth'] else ''),
              '- level file: `%s` (%s[%s])' % (i['json'], i['source'], i['index']),
              '- builder: %s' % (', '.join('`%s`' % b for b in i['builder']) if i['builder'] else 'none (hand-authored level)'),
              '- named in: %s' % (', '.join('`%s`' % h for h in i['source_hits']) or 'no tool line (built from parts; search the builder)')]
        if i.get('HiddenUntil'):
            L.append('- hidden until `%s`: the commands pass `--remember %s` to show it' % (i['HiddenUntil'], i['HiddenUntil']))
        if i.get('status'):
            L.append('- recheck: %s' % i['status'])
        if i.get('verdict') or i.get('note'):
            L.append('- verdict: %s %s' % (i.get('verdict') or '', i.get('note') or ''))
        for s in i.get('shots', []):
            L += ['- shot `%s`, boxed `%s` (%s)' % (s.get('png'), s.get('boxed'), s.get('framing', 'not shot')),
                  '  - play: `%s`' % s['play'], '  - shot: `%s`' % s['command']]
            if s.get('before'):
                L.append('  - before | after: `%s`' % s['compare'])
    open(os.path.join(out, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def header(query, exe):
    dirty = [l[3:] for l in git('status', '--porcelain').splitlines() if l.strip()]
    return {'query': query, 'taken': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'exe': exe, 'stale': stale(exe),
            'git': {'head': git('rev-parse', '--short', 'HEAD').strip(), 'dirty': dirty}}


def relocate(before, now):
    """The same entity in the level as it is now: by Id when that is unique, else by texture nearest its old place."""
    same = [i for i in now if i['level'] == before['level'] and i['source'] == before['source']]
    if before['Id']:
        by_id = [i for i in same if i['Id'] == before['Id']]
        if len(by_id) == 1:
            return by_id[0]
    cands = [i for i in same if i['TextureName'] == before['TextureName'] and i['kind'] == before['kind']]
    if not cands:
        return None
    return min(cands, key=lambda i: abs(i['box'][0] - before['box'][0]) + abs(i['box'][1] - before['box'][1]))


def again(a):
    run = os.path.abspath(a.again)
    old = json.load(open(os.path.join(run, 'manifest.json'), encoding='utf-8'))
    q = argparse.Namespace(**old['args'])
    names = sorted({i['level'] for i in old['instances']}, key=lambda n: int(n[1:]))
    now = find(q, names)
    keep = old['instances']
    if a.only:
        keep = [i for i in keep if i['key'] in a.only.split(',')]
    if a.faults:
        keep = [i for i in keep if i.get('verdict') == 'fault']
    out = os.path.join(run, 'again-' + datetime.datetime.now().strftime('%Y%m%d-%H%M'))
    os.makedirs(out, exist_ok=True)
    exe = a.exe or old['exe']
    m = header(old['query'] + ' (again)', exe)
    m['args'], m['instances'] = old['args'], []
    used = {id(relocate(b, now)) for b in old['instances']}
    for b in keep:
        n = relocate(b, now)
        if n is None:
            m['instances'].append(dict(b, shots=[], status='GONE: no longer in the level'))
            continue
        n.update(key=b['key'], verdict=b.get('verdict'), note=b.get('note'))
        moved = n['box'] != b['box']
        n['status'] = 'moved from %s to %s' % (b['box'], n['box']) if moved else 'same box'
        m['instances'].append(n)
    shoot([i for i in m['instances'] if i.get('status') != 'GONE: no longer in the level'], out, exe, a.wait or old.get('wait', 5.5), False)
    #--- Before beside after, one row a shot.
    for i, b in zip(m['instances'], keep):
        for k, s in enumerate(i.get('shots', [])):
            olds = b.get('shots', [])
            if k < len(olds) and (olds[k].get('boxed') or olds[k].get('png')) and (s.get('boxed') or s.get('png')):
                l = Image.open(olds[k].get('boxed') or olds[k]['png']).convert('RGB')
                r = Image.open(s.get('boxed') or s['png']).convert('RGB').resize(l.size)
                pair = Image.new('RGB', (l.width * 2 + 8, l.height), 'white')
                pair.paste(l, (0, 0))
                pair.paste(r, (l.width + 8, 0))
                ImageDraw.Draw(pair).text((8, 8), 'BEFORE', fill='red')
                ImageDraw.Draw(pair).text((l.width + 16, 8), 'AFTER', fill='red')
                s['before'] = olds[k].get('boxed') or olds[k]['png']
                s['compare'] = os.path.join(out, '%s%s_compare.png' % (i['key'], '' if k == 0 else '_%d' % k))
                pair.save(s['compare'])
    fresh = [i for i in now if id(i) not in used]
    if fresh and not (a.only or a.faults):
        m['new'] = [{'level': i['level'], 'Id': i['Id'], 'TextureName': i['TextureName'], 'box': i['box']} for i in fresh]
    m['sheets'] = sheets(m['instances'], out, 'compare', lambda s: s.get('compare'))
    json.dump(m, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    report(m, out, 'Recheck of ' + os.path.basename(run), run)
    if m.get('new'):
        with open(os.path.join(out, 'REPORT.md'), 'a', encoding='utf-8') as f:
            f.write('\n## New since the first run\n\n' + ''.join('- %s `%s` %s %s\n' % (i['level'], i['Id'], i['TextureName'], i['box']) for i in m['new']))
    old.setdefault('rechecks', []).append(out)
    json.dump(old, open(os.path.join(run, 'manifest.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(os.path.join(out, 'REPORT.md'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--kind', help='WorldObjects kind(s), comma separated: water, still, creature ...')
    ap.add_argument('--texture', help='regex on TextureName / FrontTexture / Textures')
    ap.add_argument('--id', help='regex on Id (or Name in a section)')
    ap.add_argument('--match', help='regex on the whole entity as JSON')
    ap.add_argument('--has', help='keys the entity must carry, comma separated (Foam, Bank, HiddenUntil ...)')
    ap.add_argument('--section', help='a top-level section instead of WorldObjects: Triggers, Emitters, Deeps, Checkpoints, WorldSprites ...')
    ap.add_argument('--levels', help='comma separated; default every chapter in Chapters.json')
    ap.add_argument('--tests', action='store_true', help='add the test beds L21-L25')
    ap.add_argument('--name', help='folder name; default from the query')
    ap.add_argument('--out', help='parent folder; default inspections/ in the repo root (gitignored)')
    ap.add_argument('--list', action='store_true', help='list the instances and their play commands, shoot nothing')
    ap.add_argument('--wait', type=float, help='seconds before the shot (5.5 clears the chapter card)')
    ap.add_argument('--exe', help='default PMGuanabo2x4/bin/Verify/PMGuanabo2x4.exe')
    ap.add_argument('--again', help='a run folder to reshoot as the levels are now')
    ap.add_argument('--only', help='with --again: these keys only')
    ap.add_argument('--faults', action='store_true', help="with --again: only instances whose verdict is 'fault'")
    a = ap.parse_args()

    if a.again:
        return again(a)
    if not (a.kind or a.texture or a.id or a.match or a.has or a.section):
        ap.error('name what to find: --kind, --texture, --id, --match, --has or --section')

    exe = os.path.abspath(a.exe or EXE)
    wait = a.wait or 5.5
    names = a.levels.split(',') if a.levels else chapters(a.tests)
    insts = find(a, names)
    query = ' '.join('--%s %s' % (k, v) for k, v in (('section', a.section), ('kind', a.kind), ('texture', a.texture), ('id', a.id),
                                                     ('match', a.match), ('has', a.has), ('levels', a.levels)) if v) + (' --tests' if a.tests else '')
    print('%d instances in %s' % (len(insts), ', '.join(sorted({i['level'] for i in insts}, key=lambda n: int(n[1:])))))
    if a.list:
        shoot(insts, os.path.join(OUT, 'list'), exe, wait, True)
        return
    if not os.path.exists(exe):
        sys.exit('no exe at %s: dotnet build PMGuanabo2x4 -p:OutputPath=bin\\Verify\\' % exe)
    m = header(query, exe)
    if m['stale']:
        print('WARNING: %s is older than the code; build it first or the shots show old behaviour' % exe)
    slug = a.name or re.sub(r'[^a-z0-9]+', '-', (a.kind or a.section or a.texture or a.id or a.match or a.has).lower()).strip('-')
    out = os.path.join(os.path.abspath(a.out or OUT), '%s-%s' % (slug, datetime.datetime.now().strftime('%Y%m%d-%H%M')))
    os.makedirs(out, exist_ok=True)
    m['args'] = {k: getattr(a, k) for k in ('kind', 'texture', 'id', 'match', 'has', 'section', 'levels', 'tests')}
    m['wait'], m['instances'] = wait, insts
    shoot(insts, out, exe, wait, False)
    m['sheets'] = sheets(insts, out)
    json.dump(m, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    report(m, out, 'Inspection: ' + slug)
    print(os.path.join(out, 'REPORT.md'))


if __name__ == '__main__':
    main()
