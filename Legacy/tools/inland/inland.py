"""Generates L3's walk inland past the stones: five ground pieces, each with a tread split along his line and a grass lip.

Writes the SVGs into art/props and prints a JSON summary (props entries, level entries) for the next step.
build() is shared: tools/inland/cove.py makes the cove where the crossing was with it.
Conventions copied from the dunes (PR050/PR054/PR055): drawn top 20 under the line, tread far edge 22 above, near edge 20 below.
"""
import json, os, random, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')) + '/'
X0 = 26429          # where the rise ends
W = 1600

# Name stem, ground word, note, the walk line as (x in piece, world y).
PIECES = [
    ('H', 'SAND', 'The coconut grove behind the beach: sand that rolls a little.',
     [(0, 512), (200, 512), (420, 522), (700, 530), (950, 516), (1200, 500), (1450, 498), (1600, 504)]),
    ('I', 'SAND', 'The far side of the grove, the sand starting up toward the hills.',
     [(0, 504), (250, 510), (500, 498), (800, 470), (1100, 448), (1350, 440), (1600, 436)]),
    ('J', 'EARTH', 'A hollow inland, where the sand gives way to earth.',
     [(0, 436), (300, 440), (600, 462), (850, 474), (1100, 462), (1400, 430), (1600, 416)]),
    ('K', 'EARTH', 'The hillside, climbing in long easy pitches.',
     [(0, 416), (300, 400), (600, 372), (800, 350), (1050, 340), (1300, 318), (1600, 300)]),
    ('L', 'EARTH', 'The ridge over the coast, where the chapter ends.',
     [(0, 300), (300, 290), (600, 286), (900, 296), (1200, 300), (1450, 296), (1600, 296)]),
]

INK = '#14110E'


def at(line, x):
    if x <= line[0][0]:
        return line[0][1]
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return line[-1][1]


def pts(seq):
    return ' '.join(f'{round(x)},{round(y)}' for x, y in seq)


def pebble(rnd, x, y, s):
    return [(x, y), (x + s * 0.4, y - s * 0.7), (x + s * 1.3, y - s * 0.5), (x + s * 1.2, y + s * 0.4), (x + s * 0.3, y + s * 0.6)]


def ground(stem, word, note, line, gy, height, rnd):
    w = W
    top = [(-10, at(line, 0) - gy + 20)] + [(x, y - gy + 20) for x, y in line] + [(w + 10, at(line, w) - gy + 20)]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" viewBox="0 0 {w} {height}">',
           f'  <!-- {note} From world y {gy}: the drawn top is 20 under the line he walks; the tread covers the band between. Sides and foot run off the canvas, so pieces join without a seam. -->',
           f'  <polygon points="{pts(top + [(w + 10, height + 10), (-10, height + 10)])}" fill="none" stroke="{INK}" stroke-width="4"/>',
           f'  <g fill="none" stroke="{INK}" stroke-width="2">']
    #--- Strata following the surface, looser as they go down.
    depth, gap = 40, 50
    while True:
        row = []
        #--- Exact at both ends, so the strata carry straight on into the next piece.
        row = [(-6, at(line, 0) - gy + 20 + depth)]
        for x in range(30, w - 20, rnd.randint(40, 70)):
            row.append((x, at(line, x) - gy + 20 + depth + rnd.uniform(-6, 6)))
        row.append((w + 6, at(line, w) - gy + 20 + depth))
        if min(y for _, y in row) > height - 14:
            break
        out.append(f'    <polyline points="{pts([(x, min(y, height - 12)) for x, y in row])}"/>')
        depth += gap
        gap += 8
    for _ in range(int(w / 30)):
        x = rnd.uniform(20, w - 30)
        y = rnd.uniform(at(line, x) - gy + 44, height - 16)
        out.append(f'    <polygon points="{pts(pebble(rnd, x, y, rnd.uniform(5, 12)))}"/>')
    out.append('  </g>')
    out.append(f'  <g stroke="{INK}" stroke-width="2">')
    for _ in range(int(w / 25)):
        x = rnd.uniform(10, w - 20)
        y = rnd.uniform(at(line, x) - gy + 44, height - 20)
        out.append(f'    <line x1="{round(x)}" y1="{round(y)}" x2="{round(x + 10)}" y2="{round(y + 10)}"/>')
    out.append('  </g>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def tread(stem, line, ty, height, rnd):
    w = W + 10
    far, near = [], []
    for x in [-10] + list(range(2, w - 1, 36)) + [w + 10]:
        far.append((x, at(line, x) - ty - 22 + rnd.uniform(-3, 3)))
    for x in sorted(set([w + 10] + [px for px, _ in line] + [-10]), reverse=True):
        near.append((x, at(line, x) - ty + 20))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" viewBox="0 0 {w} {height}">',
           f'  <!-- The top face from world y {ty}, seen a little from above: far edge 22 above the line he walks, near edge 20 below. -->',
           '  <!-- Pressed twice by the sheet, split along his line: above it behind everything on it, below it in front of what sinks. -->',
           f'  <polygon points="{pts(far + near)}" fill="none" stroke="{INK}" stroke-width="4"/>',
           '  <!-- Wind ripples, tighter as they run back. -->',
           f'  <g fill="none" stroke="{INK}" stroke-width="2">']
    for band, step, size in ((-14, 34, 6), (-6, 46, 8), (4, 60, 11), (13, 80, 15)):
        x = rnd.uniform(4, step)
        while x < w - 30:
            y = at(line, x) - ty + band
            s = size * rnd.uniform(0.7, 1.2)
            out.append(f'    <polyline points="{pts([(x, y + 1), (x + s, y), (x + 2 * s, y + 1)])}"/>')
            x += step * rnd.uniform(0.7, 1.3)
    out.append('  </g>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def lip(stem, line, ty, height, rnd):
    w = W + 10
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" viewBox="0 0 {w} {height}">',
           f'  <!-- The near lip of PR{stem}, on its canvas: grass rooted at the near edge, drawn over his feet. -->',
           f'  <g fill="none" stroke="{INK}" stroke-width="2">']
    x = rnd.uniform(20, 60)
    while x < w - 40:
        base = at(line, x) - ty + 26
        for b in range(rnd.randint(3, 5)):
            bx = x + b * 5
            tip = (bx + rnd.uniform(-10, 10), base - rnd.uniform(20, 32))
            out.append(f'    <polygon points="{pts([(bx, base), (bx + 5, base), tip])}"/>')
        x += rnd.uniform(80, 150)
    out.append('  </g>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def build(pieces, x0, n, width, out, bottom=790):
    global W
    W = width
    rnd = random.Random(1895)
    summary = []
    for stem, word, note, line in pieces:
        g, t, l = n, n + 1, n + 2
        n += 3
        ys = [y for _, y in line]
        gy = min(ys) - 12
        gh = bottom - gy
        ty = min(ys) - 30
        th = max(ys) - ty + 46
        gname, tname, lname = f'PR{g:03d}{word}{stem}', f'PR{t:03d}TREAD{stem}', f'PR{l:03d}LIP{stem}'
        open(ROOT + f'art/props/{gname}.svg', 'w', encoding='utf-8', newline='\n').write(ground(stem, word, note, line, gy, gh, rnd))
        open(ROOT + f'art/props/{tname}.svg', 'w', encoding='utf-8', newline='\n').write(tread(stem, line, ty, th, rnd))
        open(ROOT + f'art/props/{lname}.svg', 'w', encoding='utf-8', newline='\n').write(lip(tname, line, ty, th, rnd))
        cut = [[x, round(y - ty)] for x, y in line] + [[W + 10, round(line[-1][1] - ty)]]
        surface = [[2, gh - 2]] + [[min(max(x, 2), W - 2), round(y - gy)] for x, y in line] + [[W - 2, gh - 2]]
        summary.append(dict(stem=stem, word=word, note=note, x=x0, gy=gy, ty=ty, ground=gname, tread=tname, lip=lname,
                            cut=cut, surface=surface, line=[[x0 + x, y] for x, y in line]))
        x0 += W
    json.dump(summary, open(out, 'w'), indent=1)
    for s in summary:
        print(s['ground'], s['tread'], s['lip'], 'x', s['x'], 'gy', s['gy'], 'ty', s['ty'])


if __name__ == '__main__':
    build(PIECES, X0, 58, 1600, sys.argv[1])
