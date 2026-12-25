"""Builds SS002KL, the watcher's sheet, from Kung Lao's frames in the SNES MK3 rip (sources/SNESMK3KungLao.png).

Each frame is cut unchanged, at the rip's own scale, keyed out of its green, and laid in a 160px row with his feet 10px
over the cell's bottom and his middle at the cell's centre, as SheetFigure draws them. Rows Watcher does not play yet
(Kick, Block, Dizzy, Dead, KnockBack) are cut now so the character can grow without going back to the rip.
Writes PMGuanabo2x4/Content/Images/SS002KL.png and SS002KL.anim.json; --preview PATH also draws every row on a ground line.
"""
import json, sys
from PIL import Image, ImageDraw

ROOT = 'C:/Users/Fabio/source/repos/pmguanabo2x4/'
SOURCE = ROOT + 'tools/sprites/sources/SNESMK3KungLao.png'
OUT = ROOT + 'PMGuanabo2x4/Content/Images/Sprites/SS002KL'
RIG = ROOT + 'PMGuanabo2x4/Content/Rigs/SS002KL'
GREEN = (41, 87, 62)
CELL = 160
FOOT = 10

# Each frame's box in the rip, by its place there.
BOX = {
    0: (24, 43, 62, 138), 1: (75, 41, 111, 138), 2: (122, 42, 158, 138), 3: (169, 42, 205, 138), 4: (214, 43, 250, 138),
    5: (259, 44, 295, 138), 6: (304, 44, 341, 138),
    12: (19, 160, 62, 259), 13: (72, 159, 112, 258), 14: (122, 159, 158, 258), 15: (167, 160, 203, 258), 16: (215, 159, 251, 258),
    17: (259, 159, 295, 258), 18: (306, 161, 345, 258),
    19: (368, 158, 406, 264), 20: (411, 159, 461, 260), 21: (474, 159, 509, 260), 22: (520, 159, 565, 262), 23: (570, 159, 622, 260),
    24: (631, 159, 662, 260),
    54: (19, 539, 69, 638), 55: (72, 536, 123, 638), 56: (127, 537, 185, 638),
    73: (20, 795, 57, 895), 74: (70, 795, 107, 894), 75: (118, 795, 153, 893), 76: (168, 808, 233, 893), 77: (245, 800, 315, 893),
    78: (326, 796, 369, 893), 79: (374, 801, 448, 893),
    117: (18, 1305, 55, 1401), 118: (63, 1301, 103, 1401),
    121: (247, 1302, 288, 1401), 122: (298, 1303, 340, 1401), 123: (366, 1306, 406, 1401), 124: (410, 1308, 456, 1401),
    206: (13, 2475, 51, 2579), 207: (58, 2476, 96, 2579), 208: (106, 2477, 139, 2579), 209: (151, 2479, 184, 2579),
    210: (197, 2479, 230, 2579), 211: (245, 2478, 278, 2579), 212: (291, 2475, 324, 2579),
    142: (13, 1713, 33, 1817), 143: (39, 1715, 71, 1817), 144: (75, 1719, 119, 1817), 145: (123, 1731, 184, 1817),
    146: (190, 1756, 266, 1817), 147: (278, 1792, 357, 1818),
    148: (13, 1860, 75, 1938), 149: (86, 1857, 148, 1914), 150: (159, 1859, 214, 1924), 151: (223, 1860, 268, 1933),
    152: (285, 1872, 330, 1953), 153: (346, 1936, 425, 1962),
    154: (439, 1904, 480, 1960), 155: (491, 1900, 552, 1960), 156: (562, 1913, 613, 1960), 157: (623, 1896, 658, 1960),
    158: (671, 1866, 707, 1958),
    213: (345, 2476, 379, 2579), 214: (390, 2496, 445, 2579), 215: (450, 2498, 510, 2579), 216: (518, 2523, 592, 2579),
    217: (603, 2557, 686, 2584),
}

# (state, frames, how each is placed, loops, ground y in the rip). 'hips' centres his hips; 'stance' his standing foot;
# 'feet' keeps the front of his feet where they stood, for a fall about them; 'base' the middle of what touches the ground.
ROWS = [
    ('Stand', [0, 1, 2, 3, 4, 5, 6], 'hips', True, 138),
    ('Walk', [12, 13, 14, 15, 16, 17, 18], 'hips', True, 259),
    ('Run', [19, 20, 21, 22, 23, 24], 'hips', True, 262),
    ('Punch', [54, 55, 56, 56, 55, 54], 'stance', False, 638),
    ('Kick', [73, 74, 75, 76, 77, 78, 79], 'stance', False, 895),
    ('Block', [117, 118], 'hips', False, 1401),
    ('TakeHit', [121, 122, 123, 124], 'hips', False, 1401),
    ('Dizzy', [206, 207, 208, 209, 210, 211, 212], 'hips', True, 2579),
    ('Fall', [142, 143, 144, 145, 146, 147], 'feet', False, 1818),
    ('GetUp', [154, 155, 156, 157, 158], 'base', False, 1960),
    ('Dead', [213, 214, 215, 216, 217], 'feet', False, 2584),
    ('KnockBack', [148, 149, 150, 151, 152, 153], 'base', False, 1962),
]

# Hand-set nudges, in rip pixels (more is further back), so he rises where he lay rather than a stride ahead of it.
NUDGE = {154: 30, 155: 24, 156: 14, 157: 6}


def cut(rip, i):
    x0, y0, x1, y1 = BOX[i]
    frame = rip.crop((x0, y0, x1, y1))
    px = frame.load()
    for y in range(frame.size[1]):
        for x in range(frame.size[0]):
            if px[x, y][:3] == GREEN:
                px[x, y] = (0, 0, 0, 0)
    return frame


def columns(frame, top, bottom):
    px = frame.load()
    w, h = frame.size
    return [x for y in range(int(h * top), max(int(h * top) + 1, int(h * bottom))) for x in range(w) if px[x, y][3]]


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else 0


def anchor(frame, rule):
    """Where in the frame his middle is, by the row's rule."""
    if rule == 'hips':
        return median(columns(frame, 0.5, 0.7))
    if rule == 'stance':
        return median(columns(frame, 0.92, 1.0))
    if rule == 'feet':
        return max(columns(frame, 0.85, 1.0))
    return median(columns(frame, 0.8, 1.0))


def build(preview=None):
    rip = Image.open(SOURCE).convert('RGBA')
    placed = []
    for state, ids, rule, loop, ground in ROWS:
        frames = [cut(rip, i) for i in ids]
        xs = [anchor(f, rule) + NUDGE.get(i, 0) for f, i in zip(frames, ids)]
        if rule in ('feet', 'base'):
            # The standing end of the row sets where his middle is, so it meets the Stand row.
            end = 0 if rule == 'feet' else len(ids) - 1
            shift = anchor(frames[end], 'hips') - anchor(frames[end], rule)
            xs = [x + shift for x in xs]
        reach = max(max(x, f.size[0] - x) for f, x in zip(frames, xs))
        width = 2 * reach + 4
        width += width % 2
        drops = [ground - BOX[i][3] for i in ids]
        placed.append((state, ids, frames, xs, width, drops, loop))

    sheet = Image.new('RGBA', (max(p[4] * len(p[1]) for p in placed), CELL * len(placed)), (0, 0, 0, 0))
    table = []
    for row, (state, ids, frames, xs, width, drops, loop) in enumerate(placed):
        for k, (f, x, drop) in enumerate(zip(frames, xs, drops)):
            sheet.alpha_composite(f, (k * width + width // 2 - x, row * CELL + CELL - FOOT - drop - f.size[1]))
        table.append(dict(State=state, FrameWidth=width, FrameLength=len(ids), Loop=loop))

    sheet.save(OUT + '.png')
    with open(RIG + '.anim.json', 'w', newline='\n') as f:
        f.write('{\n  "Sheet": "SS002KL",\n  "FrameHeight": %d,\n  "Rows": [\n' % CELL)
        f.write(',\n'.join('    ' + json.dumps(r).replace('{', '{ ').replace('}', ' }').replace('": ', '": ') for r in table))
        f.write('\n  ]\n}\n')
    print('wrote %s.png %dx%d, %d rows' % (OUT, sheet.size[0], sheet.size[1], len(table)))

    if preview:
        rows = []
        for row, (state, ids, frames, xs, width, drops, loop) in enumerate(placed):
            strip = Image.new('RGBA', (width * len(ids), CELL), (200, 200, 200, 255))
            strip.alpha_composite(sheet.crop((0, row * CELL, width * len(ids), row * CELL + CELL)))
            d = ImageDraw.Draw(strip)
            d.line((0, CELL - FOOT, strip.size[0], CELL - FOOT), fill=(120, 0, 0))
            for k in range(len(ids)):
                d.line((k * width + width // 2, 0, k * width + width // 2, CELL), fill=(0, 0, 160))
            d.text((2, 2), state, fill=(0, 0, 0))
            rows.append(strip)
        out = Image.new('RGBA', (max(r.size[0] for r in rows), CELL * len(rows)), (255, 255, 255, 255))
        for k, r in enumerate(rows):
            out.paste(r, (0, k * CELL))
        out.save(preview)


if __name__ == '__main__':
    build(sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None)
