"""Lists the images in Content/Images that nothing in the game uses. Lists only: it never deletes or moves a file.

py tools/media/orphans.py [--names] [--csv file] [--why NAME]

An image counts as used when its name is reached from the game's roots: the C# source (comments taken out),
Chapters/Items/Credits/Scenes JSON, and every level in Content/Levels. A sidecar (X.rig.json, X.anim.json...)
and a Characters/*.json are read only once their own name is reached, so a rig nobody loads does not keep its
parts alive. Names the code builds are followed too: prefix + "SUFFIX" literals (Animal's BODY/HEAD, "Flat"),
a C# name + a counter (the poster plates), a man's name + a look (Looks.cs), and backdrop layers through each level's LevelContentLocation and
TexturesNames, its own folder first and Backdrops' shared files otherwise (Level.LayerAsset).

Sections: orphans (on disk, reached by nothing, named by no tool), tool-only (the game never loads it but a tool under
tools/ or PMNGInk names it: a level builder may measure it or a bake read it, so it stays in Images), test-only (reached
only from a level no chapter plays, L21+), not built (on disk but missing from Content.mgcb), missing (in Content.mgcb
with no file). Pictures only the tools read live in art/tool_inputs (tools/media/pictures.py); the game must never ask for
one of them, and the report says so if it does. Images/Unused, where orphans are set
aside, is left out of the scan.
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GAME = os.path.join(ROOT, 'PMGuanabo2x4')
CONTENT = os.path.join(GAME, 'Content')
IMAGES = os.path.join(CONTENT, 'Images')
LEVELS = os.path.join(CONTENT, 'Levels')
MGCB = os.path.join(CONTENT, 'Content.mgcb')
UNUSED = os.path.join(IMAGES, 'Unused')
TOOL_INPUTS = os.path.join(ROOT, 'art', 'tool_inputs')
BACKDROPS = 'Backdrops'
RIGS = os.path.join(CONTENT, 'Rigs')
IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tga', '.dds')
TOOL_EXT = ('.py', '.json', '.cs', '.ps1', '.md', '.svg')
TOKEN = re.compile(r'[A-Za-z0-9_]+')


def read(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        return f.read()


def tokens(text):
    return {t.upper() for t in TOKEN.findall(text)}


def strip_comments(cs):
    cs = re.sub(r'/\*.*?\*/', ' ', cs, flags=re.S)
    return re.sub(r'(?<![:"\\])//.*', ' ', cs)


def walk(top, exts, skip=()):
    for d, dirs, files in os.walk(top):
        dirs[:] = [x for x in dirs if x not in ('bin', 'obj', '__pycache__', '.git') and os.path.join(d, x) not in skip]
        for f in files:
            if f.lower().endswith(exts):
                yield os.path.join(d, f)


def images():
    """Every image under Images: rel path (forward slashes) -> asset name, the file name without extension."""
    out = {}
    for p in walk(IMAGES, IMAGE_EXT, skip=(UNUSED,)):
        rel = os.path.relpath(p, CONTENT).replace('\\', '/')
        out[rel] = os.path.splitext(os.path.basename(p))[0]
    return out


def sidecars():
    """JSON read only once their stem is reached: Rigs/X.*.json and Characters/X.json, keyed by X upper-cased."""
    out = {}
    for p in walk(RIGS, ('.json',)):
        out.setdefault(os.path.basename(p).split('.')[0].upper(), []).append(p)
    chars = os.path.join(CONTENT, 'Characters')
    for p in walk(chars, ('.json',)):
        out.setdefault(os.path.splitext(os.path.basename(p))[0].upper(), []).append(p)
    return out


def played_levels():
    try:
        chapters = json.loads(read(os.path.join(CONTENT, 'Chapters.json')))
    except (OSError, ValueError):
        return None
    found = set()

    def visit(node):
        if isinstance(node, dict):
            for k, v in node.items():
                if k == 'Level' and isinstance(v, str):
                    found.add(v.upper())
                visit(v)
        elif isinstance(node, list):
            for v in node:
                visit(v)
    visit(chapters)
    return found


def roots():
    """(label, text) for every root; levels labelled by their name so test-only use can be told apart."""
    out = []
    for p in walk(GAME, ('.cs',), skip=(CONTENT,)):
        out.append(('code', strip_comments(read(p))))
    for p in walk(CONTENT, ('.json',), skip=(IMAGES, LEVELS, os.path.join(CONTENT, 'Characters'))):
        out.append(('content', read(p)))
    for p in walk(LEVELS, ('.json',)):
        out.append((os.path.basename(p).split('.')[0].upper(), read(p)))
    return out


def suffixes_and_counters(code):
    suffixes = {s.upper() for s in re.findall(r'\+\s*"([A-Za-z][A-Za-z0-9_]+)"', code)}
    counters = {s.upper() for s in re.findall(r'@"Images\\([A-Za-z0-9_]*[A-Za-z_])"', code)}
    #--- The men's looks: Looks.Dress adds the look worn to a man's name.
    looks = os.path.join(GAME, 'Services', 'Sheets', 'Looks.cs')
    suffixes |= {'_' + s for s in re.findall(r'public const string \w+ = "([A-Z]+)"', read(looks))} if os.path.exists(looks) else set()
    strips = {s.upper() for s in re.findall(r'EndsWith\(\s*"([A-Za-z0-9_]+)"', code)}
    return suffixes, counters, strips


def reach(texts, names, side, suffixes, counters, strips):
    """The upper-cased names reached from the given texts, following sidecars to a fixed point."""
    seen = set()
    for t in texts:
        seen |= tokens(t)
    read_side = set()
    while True:
        grew = False
        for t in list(seen):
            for s in strips:
                if t.endswith(s) and len(t) > len(s) and t[:-len(s)] not in seen:
                    seen.add(t[:-len(s)])
                    grew = True
        for n in names:
            if n in seen:
                continue
            if any(n.endswith(s) and n[:-len(s)] in seen for s in suffixes if len(n) > len(s)):
                seen.add(n)
                grew = True
                continue
            m = re.match(r'^(.*?[A-Z_])(\d+)$', n)
            if m and m.group(1) in counters and m.group(1) in seen:
                seen.add(n)
                grew = True
        for stem in list(side):
            if stem in seen and stem not in read_side:
                read_side.add(stem)
                for p in side[stem]:
                    seen |= tokens(read(p))
                grew = True
        if not grew:
            return seen


def layer_uses(level_texts, code):
    """(location, layer name) pairs the levels and the code ask Level.LayerAsset for."""
    pairs = {}
    for label, text in level_texts:
        try:
            d = json.loads(text)
        except ValueError:
            continue
        loc = str(d.get('LevelContentLocation') or '')
        for layer in d.get('BackGroundList') or []:
            for name in layer.get('TexturesNames') or []:
                pairs.setdefault((loc, name.upper()), set()).add(label)
    for loc, name in re.findall(r'LayerAsset\(\s*"(\w+)"\s*,\s*"(\w+)"\s*\)', code):
        pairs.setdefault((loc, name.upper()), set()).add('code')
    return pairs


def backdrop_users(rel, name, pairs, present):
    """The labels that load this backdrop file: its own folder's levels, or (shared) levels whose folder lacks it."""
    parts = rel.split('/')
    up = name.upper()
    if len(parts) == 4:
        return pairs.get((parts[2], up), set())
    if len(parts) == 3:
        users = set()
        for (loc, n), labels in pairs.items():
            if n == up and (loc, n) not in present:
                users |= labels
        return users
    return set()


def mgcb_entries():
    if not os.path.exists(MGCB):
        return set()
    return {m.replace('\\', '/') for m in re.findall(r'^#begin\s+(Images/.+?)\s*$', read(MGCB), flags=re.M)}


def tool_mentions(names):
    """Upper-cased name -> tool files (repo-relative) that mention it."""
    want = set(names)
    out = {}
    tops = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'PMNGInk')]
    for top in tops:
        if not os.path.isdir(top):
            continue
        for p in walk(top, TOOL_EXT):
            hits = tokens(read(p)) & want
            rel = os.path.relpath(p, ROOT).replace('\\', '/')
            for h in hits:
                out.setdefault(h, []).append(rel)
    return out


def tracked():
    try:
        r = subprocess.run(['git', '-C', ROOT, 'ls-files', '-z', '--', 'PMGuanabo2x4/Content/Images'],
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return {p[len('PMGuanabo2x4/Content/'):] for p in r.stdout.decode('utf-8', 'replace').split('\0') if p}


def size(n):
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--names', action='store_true', help='print only the orphan paths, one a line')
    ap.add_argument('--csv', help='also write every image with its status to this CSV file')
    ap.add_argument('--why', help='show what reaches one image (asset name, any case)')
    args = ap.parse_args()

    imgs = images()
    side = sidecars()
    all_roots = roots()
    code = '\n'.join(t for label, t in all_roots if label == 'code')
    suffixes, counters, strips = suffixes_and_counters(code)
    played = played_levels()
    level_labels = {label for label, _ in all_roots if label not in ('code', 'content')}
    test_levels = level_labels - played if played is not None else set()

    flat = {rel: n for rel, n in imgs.items() if not rel.startswith(f'Images/{BACKDROPS}/')}
    names = {n.upper() for n in flat.values()}
    game_reach = reach([t for label, t in all_roots if label not in test_levels], names, side, suffixes, counters, strips)
    any_reach = reach([t for _, t in all_roots], names, side, suffixes, counters, strips)

    pairs = layer_uses([(label, t) for label, t in all_roots if label in level_labels], code)
    present = {(rel.split('/')[2], n.upper()) for rel, n in imgs.items() if rel.count('/') == 3 and rel.startswith(f'Images/{BACKDROPS}/')}

    status = {}
    for rel, n in imgs.items():
        if rel.startswith(f'Images/{BACKDROPS}/'):
            users = backdrop_users(rel, n, pairs, present)
            status[rel] = 'used' if users - test_levels else ('test-only' if users else 'orphan')
        else:
            up = n.upper()
            status[rel] = 'used' if up in game_reach else ('test-only' if up in any_reach else 'orphan')

    if args.why:
        want = args.why.upper()
        for rel, n in sorted(imgs.items()):
            if n.upper() != want:
                continue
            print(f'{rel}: {status[rel]}')
            if rel.startswith(f'Images/{BACKDROPS}/'):
                print('  loaded by:', ', '.join(sorted(backdrop_users(rel, n, pairs, present))) or 'nothing')
                continue
            for label, t in all_roots:
                if want in tokens(t):
                    print(f'  named in root: {label}')
            for stem, paths in side.items():
                for p in paths:
                    if want in tokens(read(p)) and stem != want:
                        print(f'  named in sidecar: {os.path.relpath(p, CONTENT)} (read if {stem} is reached: {stem in any_reach})')
            for s in suffixes:
                if want.endswith(s) and want[:-len(s)] in any_reach and len(want) > len(s):
                    print(f'  built as {want[:-len(s)]} + "{s}"')
        return

    built = mgcb_entries()
    git = tracked()
    #--- 2026-12-11: moving images only tools named broke the level builders (floats.py measures Chip01, l13.py BP1211SOLARFRONT).
    mentions = tool_mentions({imgs[r].upper() for r, s in status.items() if s == 'orphan'})
    for r, s in status.items():
        if s == 'orphan' and imgs[r].upper() in mentions:
            status[r] = 'tool-only'
    orphans = sorted(r for r, s in status.items() if s == 'orphan')
    if args.names:
        print('\n'.join(orphans))
        return

    bytes_of = {r: os.path.getsize(os.path.join(CONTENT, r)) for r in imgs}

    def block(title, rows, extra=None):
        total = sum(bytes_of.get(r, 0) for r in rows)
        print(f'\n== {title}: {len(rows)} ({size(total)})')
        for r in rows:
            line = f'  {r}  {size(bytes_of.get(r, 0))}'
            if git is not None and r in bytes_of and r not in git:
                line += '  [untracked]'
            if extra:
                line += extra(r)
            print(line)

    block('Orphans, reached by nothing and named by no tool', orphans)
    block('Named by a tool, never loaded by the game (mostly drawn by a recipe; a tool may read one: --why, then rerun the builders before moving)',
          sorted(r for r, s in status.items() if s == 'tool-only'), lambda r: '  <- ' + ', '.join(sorted(mentions[imgs[r].upper()])))
    block(f'Test-only, reached only from {", ".join(sorted(test_levels)) or "no level"}',
          sorted(r for r, s in status.items() if s == 'test-only'))
    block('Not built, on disk but not in Content.mgcb', sorted(r for r in imgs if r not in built and built))
    missing = sorted(r for r in built if r not in imgs and r.lower().endswith(IMAGE_EXT))
    print(f'\n== Missing, in Content.mgcb with no file: {len(missing)}')
    for r in missing:
        print(f'  {r}')
    used = sum(1 for s in status.values() if s == 'used')
    parked = sum(1 for _ in walk(UNUSED, IMAGE_EXT)) if os.path.isdir(UNUSED) else 0
    inputs = {os.path.splitext(f)[0] for f in os.listdir(TOOL_INPUTS) if f.lower().endswith(IMAGE_EXT)} if os.path.isdir(TOOL_INPUTS) else set()
    asked = sorted(n for n in inputs if n.upper() in game_reach | any_reach)
    print(f'\n== Tool inputs the game asks for (in art/tool_inputs, so the game cannot load them): {len(asked)}')
    for n in asked:
        print(f'  art/tool_inputs/{n}')
    print(f'\n{len(imgs)} images: {used} used, {len(orphans)} orphans. Nothing was changed.')
    if inputs:
        print(f'art/tool_inputs holds {len(inputs)} pictures only the tools read.')
    if parked:
        print(f'Images/Unused holds {parked} images set aside earlier; the scan leaves them out.')
    print('An orphan may still be loaded by a name this scan cannot see; check one with --why NAME before deleting.')

    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['path', 'status', 'bytes', 'in_mgcb', 'tracked', 'tools'])
            for r in sorted(imgs):
                w.writerow([r, status[r], bytes_of[r], r in built, '' if git is None else r in git,
                            ' '.join(sorted(mentions.get(imgs[r].upper(), [])))])
        print(f'CSV written to {args.csv}')


if __name__ == '__main__':
    sys.exit(main())
