"""Shoots a chapter from end to end, one frame every --step pixels, and lays the frames six to a sheet for reading.

py tools/shots/sweep.py L1 [--from x] [--to x] [--step 1000] [--out dir] [--at x,x,...] [--exe path]

He is parked over the highest ground at each x and the frame is taken once he has landed. One run at a time: every run opens a window.
Read the sheets to find what looks wrong, then open the full frame (or a crop of it) before calling it a fault.
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LEVELS = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels')


def lines(level):
    """Every standing walk line in the level, in world coordinates."""
    out = []
    for o in level['WorldObjects']:
        if o.get('kind') != 'sloped' or 'HiddenUntil' in o:
            continue
        s, (px, py) = o.get('Scale', 1), o['Position']
        for surface in o.get('Surfaces', []):
            out.append([(px + x * s, py + y * s) for x, y in surface['Vertices']])
    return out


def ground(walk, x):
    """The highest ground at x, or None over a gap."""
    best = None
    for line in walk:
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            if x0 < x1 and x0 <= x <= x1:
                y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                best = y if best is None else min(best, y)
    return best


def marked(name, x, path):
    """A copy of the frame with every cut cuts.py finds in that view drawn over it in red; each is listed beside the frame."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cuts
    im = Image.open(path).convert('RGB')
    sx, sy = im.width / cuts.VIEW_W, im.height / cuts.VIEW_H
    d = ImageDraw.Draw(im)
    #--- The game writes the view it shot beside the frame: its left, its top for depth props, its zoom.
    camera = None
    if os.path.exists(path + '.camera'):
        vx, vy, zoom = (float(v) for v in open(path + '.camera').read().split())
        camera = (vx, vy) if zoom > 0.999 else None
    found = cuts.marks(name, x, camera)
    for tex, id_, side, xs, ys in found:
        for px, py in zip(xs, ys):
            d.rectangle([px * sx - 2, py * sy - 2, px * sx + 2, py * sy + 2], outline='red')
        d.text((min(xs) * sx + 4, min(ys) * sy + 4), tex, fill='red')
    out = path[:-4] + '_m.png'
    im.save(out)
    with open(path[:-4] + '_m.txt', 'w', encoding='utf-8') as f:
        f.writelines(f'{tex} "{id_}" {side} {len(xs)} px\n' for tex, id_, side, xs, ys in found)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('level')
    ap.add_argument('--from', dest='x0', type=int)
    ap.add_argument('--to', dest='x1', type=int)
    ap.add_argument('--step', type=int, default=1000)
    ap.add_argument('--at', help='shoot only these x, comma separated')
    ap.add_argument('--out')
    ap.add_argument('--exe', default=os.path.join(ROOT, 'PMGuanabo2x4', 'bin', 'Verify', 'PMGuanabo2x4.exe'))
    ap.add_argument('--wait', type=float, default=2.5)
    ap.add_argument('--marks', action='store_true', help='draw the cuts tools/shots/cuts.py finds over each frame, in red, and list them')
    a = ap.parse_args()

    level = json.load(open(os.path.join(LEVELS, a.level + '.json'), encoding='utf-8-sig'))
    walk = lines(level)
    xs_all = [x for line in walk for x, _ in line]
    if a.at:
        xs = [int(v) for v in a.at.split(',')]
    else:
        x0 = a.x0 if a.x0 is not None else int(level['PlayerStart'][0])
        x1 = a.x1 if a.x1 is not None else int(max(xs_all)) - 700
        xs = list(range(x0, x1 + 1, a.step))
    out = a.out or os.path.join(os.environ.get('TEMP', '.'), 'sweep_' + a.level)
    os.makedirs(out, exist_ok=True)

    shots = []
    for x in xs:
        g = ground(walk, x)
        #--- Over water he is parked above its surface, not its bed: dropped into the deep he sinks out of any view a player has.
        for o in level['WorldObjects']:
            if o.get('kind') == 'water' and o['Position'][0] <= x <= o['Position'][0] + o['Size'][0] and g is not None and g > o['Position'][1]:
                g = o['Position'][1]
        if g is None:
            print('%s %d: no ground, skipped' % (a.level, x))
            continue
        path = os.path.join(out, '%s_%06d.png' % (a.level, x))
        if os.path.exists(path):
            os.remove(path)
        p = subprocess.Popen([a.exe, '--level', a.level, '--start', '%d,%d' % (x, g - 190), '--seconds', str(a.wait + 1.5),
                              '--shot', path, '--shot-at', str(a.wait)])
        try:
            p.wait(40)
        except subprocess.TimeoutExpired:
            p.kill()
        print('%s %d (ground %d): %s' % (a.level, x, g, 'ok' if os.path.exists(path) else 'NO SHOT'))
        sys.stdout.flush()
        if os.path.exists(path):
            if a.marks:
                path = marked(a.level, x, path)
            shots.append((x, path))

    #--- Six to a sheet, half size, each labelled with its x.
    for n in range(0, len(shots), 6):
        sheet = Image.new('RGB', (683 * 3, 384 * 2), 'white')
        for i, (x, path) in enumerate(shots[n:n + 6]):
            im = Image.open(path).convert('RGB').resize((683, 384), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 4), str(x), fill='red')
            sheet.paste(im, (683 * (i % 3), 384 * (i // 3)))
        name = os.path.join(out, '%s_sheet_%02d.png' % (a.level, n // 6))
        sheet.save(name)
        print(name)


if __name__ == '__main__':
    main()
