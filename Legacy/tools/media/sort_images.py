"""Sorts Content/Images into its six folders (Fabio, 2026-12-15: no more than five or six), and the JSON beside the pictures into Content/Rigs.

    py tools/media/sort_images.py            # what would move, by folder
    py tools/media/sort_images.py --move     # move them and rewrite Content.mgcb
    py tools/media/sort_images.py --resort --move   # also re-sort what is already in the folders, by the same rules

A picture goes by how the chapters use it: what a sloped piece or a tread draws is Terrain; a creature's picture, and every part of its
rig, machine or sheet, is Creatures; frame sheets are Sprites; menus, the HUD, masks and particle shapes are Interface; anything else a
level places, or nothing places yet, is Props. A stacked card (_1), a Flat, Color or FAR copy goes with its picture. The old 0001BG folder
becomes Backdrops; 0002PE, 0003MN and 0004CM go into Interface. Only loose files and the old folders move; a sorted picture stays put.
"""
import glob
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pictures as P

LEVELS = os.path.join(P.CONTENT, 'Levels')
MGCB = os.path.join(P.CONTENT, 'Content.mgcb')
OLD = {'0001BG': P.BACKDROPS, '0002PE': 'Interface', '0003MN': 'Interface', '0004CM': 'Interface'}
SIDECAR = re.compile(r'\.(anim|rig|machine|rustle|leaves|sheet|hooked)\.(json|warnings)$|\.anim\.warnings$|\.json\.warnings$', re.I)
#--- Copies that travel with their picture: stacked cards, flat albedos, coloured near-layer copies, far riders, lit reliefs.
SUFFIX = re.compile(r'(_\d+|Flat|Color|FAR|RIDEFAR|RIDE|MASK|BASE|WHEEL)$', re.I)
TERRAIN_ID = re.compile(r'\b(tread|lip|earth|ground|terrain|slope)\b', re.I)


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def uses(names):
    """Each picture's folder by the chapters' use of it, the strongest use winning: Terrain, then Creatures, then Props."""
    rank = {'Terrain': 3, 'Creatures': 2, 'Props': 1}
    got = {}

    def note(name, folder):
        if name in names and rank[folder] > rank.get(got.get(name), 0):
            got[name] = folder

    for f in glob.glob(os.path.join(LEVELS, '*.json')):
        try:
            level = json.load(open(f, encoding='utf-8'))
        except ValueError:
            continue
        for o in level.get('WorldObjects', []):
            kind = o.get('kind', '')
            terrain = kind in ('sloped', 'slopedMoving') or o.get('Tread') or TERRAIN_ID.search(o.get('Id', '') or '')
            folder = 'Terrain' if terrain else 'Creatures' if kind == 'creature' else 'Props'
            for s in strings(o):
                note(s, folder)
                #--- A creature's Rig/Sheet prefix names a family of parts.
                if folder == 'Creatures':
                    for n in names:
                        if n.startswith(s) and len(s) >= 4 and s in (o.get('Rig'), o.get('Sheet'), o.get('Prefix')):
                            note(n, 'Creatures')
    return got


def sidecar_parts(names):
    """Every picture a rig, machine or sheet JSON names, and every picture sharing its prefix: Creatures."""
    out = set()
    for f in glob.glob(os.path.join(P.GAME, '*.json')) + glob.glob(os.path.join(P.RIGS, '*.json')):
        prefix = os.path.basename(f).split('.')[0]
        if prefix.startswith('SS'):
            continue
        for n in names:
            if n.startswith(prefix):
                out.add(n)
        try:
            for s in strings(json.load(open(f, encoding='utf-8'))):
                if s in names:
                    out.add(s)
        except ValueError:
            pass
    return out


def creature_code(names):
    """Pictures the creature classes name in their code (a boa's segments, a spider's legs): Creatures, by prefix."""
    out = set()
    code = os.path.join(P.ROOT, 'PMGuanabo2x4', 'WorldObjects', 'Creatures')
    literals = set()
    for f in glob.glob(os.path.join(code, '*.cs')):
        literals.update(re.findall(r'"([A-Za-z]{2,}\d{2,}[A-Z0-9_]*)"', open(f, encoding='utf-8').read()))
    for lit in literals:
        if len(lit) >= 6:
            out.update(n for n in names if n.startswith(lit))
    return out


def plan(resort=False):
    loose = [f for f in os.listdir(P.GAME) if os.path.isfile(os.path.join(P.GAME, f))]
    #--- Where each picture is now: loose, or (re-sorting) in one of the flat folders.
    now = {f: '' for f in loose if f.lower().endswith(P.EXTENSIONS)}
    if resort:
        #--- Sprites and Interface are by name or by their old folder, and stay.
        for folder in ('Terrain', 'Props', 'Creatures'):
            d = os.path.join(P.GAME, folder)
            for f in os.listdir(d) if os.path.isdir(d) else []:
                if f.lower().endswith(P.EXTENSIONS):
                    now[f] = folder
    pics = list(now)
    names = {os.path.splitext(f)[0] for f in pics}
    used = uses(names)
    rigged = sidecar_parts(names) | creature_code(names)
    moves = []
    for f in pics:
        n = os.path.splitext(f)[0]
        base = n
        while base not in used and SUFFIX.search(base) and SUFFIX.sub('', base):
            base = SUFFIX.sub('', base)
        by_name = P.category(n)
        if by_name in ('Sprites', 'Interface'):
            folder = by_name
        elif n in rigged or base in rigged or used.get(n) == 'Creatures' or used.get(base) == 'Creatures':
            folder = 'Creatures'
        elif used.get(n) == 'Terrain' or used.get(base) == 'Terrain' or by_name == 'Terrain':
            folder = 'Terrain'
        elif n in used or base in used:
            folder = used.get(n) or used.get(base)
        else:
            folder = by_name
        if folder == now[f]:
            continue
        old_rel = 'Images/' + (now[f] + '/' if now[f] else '') + f
        moves.append((os.path.join(P.GAME, now[f], f), os.path.join(P.GAME, folder, f), old_rel, f'Images/{folder}/{f}'))
    for f in loose:
        if SIDECAR.search(f):
            moves.append((os.path.join(P.GAME, f), P.rig(f), None, None))
    #--- The old folders, whole.
    for old, new in OLD.items():
        src = os.path.join(P.GAME, old)
        if not os.path.isdir(src):
            continue
        for dirpath, _, files in os.walk(src):
            for f in files:
                inner = os.path.relpath(os.path.join(dirpath, f), src)
                dest_inner = inner if new == P.BACKDROPS else os.path.basename(inner)
                a = 'Images/' + old + '/' + inner.replace(os.sep, '/')
                b = 'Images/' + new + '/' + dest_inner.replace(os.sep, '/')
                moves.append((os.path.join(dirpath, f), os.path.join(P.GAME, new, dest_inner), a, b))
    return moves


def rewrite_mgcb(moves):
    s = open(MGCB, encoding='utf-8', newline='').read()
    table = {a.lower(): b for _, _, a, b in moves if a}
    pattern = re.compile(r'^(#begin |/build:)(Images/[^;\r\n]+)', re.M)
    count = 0

    def sub(m):
        nonlocal count
        b = table.get(m.group(2).lower())
        if b is None:
            return m.group(0)
        count += 1
        return m.group(1) + b

    s = pattern.sub(sub, s)
    open(MGCB, 'w', encoding='utf-8', newline='').write(s)
    return count


def main():
    moves = plan(resort='--resort' in sys.argv)
    tally = {}
    for _, dest, _, _ in moves:
        folder = os.path.relpath(dest, P.CONTENT).split(os.sep)
        key = folder[0] if folder[0] == 'Rigs' else folder[1]
        tally[key] = tally.get(key, 0) + 1
    print(', '.join(f'{k} {v}' for k, v in sorted(tally.items())))
    if '--list' in sys.argv:
        for src, dest, _, _ in moves:
            print(os.path.relpath(src, P.GAME), '->', os.path.relpath(dest, P.CONTENT))
    if '--move' not in sys.argv:
        return
    clashes = [d for _, d, _, _ in moves if os.path.exists(d)]
    if clashes:
        raise SystemExit('already there, nothing moved: ' + ', '.join(clashes[:5]))
    for src, dest, _, _ in moves:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(src, dest)
    for old in OLD:
        d = os.path.join(P.GAME, old)
        if os.path.isdir(d):
            for dirpath, dirs, files in sorted(os.walk(d), key=lambda w: -len(w[0])):
                if not files and not os.listdir(dirpath):
                    os.rmdir(dirpath)
    print('moved', len(moves), 'files; Content.mgcb lines rewritten:', rewrite_mgcb(moves))
    P.index(fresh=True)


if __name__ == '__main__':
    main()
