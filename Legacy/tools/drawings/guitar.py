"""His guitar head ("Guitar ESP Cut 2", 2026-11-25) cut off its green card and brought to life as a machine in L8's cane, as the L1 mill
and the wood head were: the mouth opens on a slow breath and lets miel de purga fall to his line, the cords from the ears swing.

- Cut: the card's green is the alpha. The pen's coverage is read along the line from the card's colour to the pen's, so the outline,
  the hair's spikes and the cords keep their own soft edge; inside a closed outline (body, neck, headstock, head) the card stays, his
  natural print, as the wood head's; the card the cords loop round, and any between the spikes, is taken out.
- Jaw: the black gap between the teeth is squeezed shut at rest and stretched open, the lower teeth and the chin carried with it, the
  neck's ribbed collar taking it up (woodhead.py's way). Drive 'Jaw', set by the machine's Breath.
- Cords: each side's loops swing, pinned at the ear and at the tuners, the far loops most (Loop patches).
- Molasses: poured from the mouth by the game while it is open (Machine.Molasses.cs); its puddle on his line holds his feet.
Writes the cut to cutouts/round5/natural/guitar_esp.png, Guitar*.png and Guitar.machine.json to Content/Images, a GIF to the
cutouts' animated folder. Run: py tools/drawings/guitar.py
"""
import math
import os

import numpy as np
from PIL import Image, ImageFilter, ImageDraw

import animate

SCAN = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\previous imports\Guitar ESP Cut 2.jpg'
CUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\round5\natural\guitar_esp.png'
OUT = r'C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\cutouts\animated'
PREFIX = 'Guitar'
#--- His full size to the game's: about 1160 tall, the head some 125 wide so his hatching survives; 0.2 keeps the 50 grid on whole game pixels.
SCALE = 0.2

#--- The card and the pen, as sampled from the scan.
CARD = (143, 162, 78)
PEN = (28, 30, 22)
#--- Coverage that is card, and from which it is solid pen; the closing that seals an outline's gaps (his px).
LO, HI = 0.10, 0.55
CLOSE = 7
#--- Where a closed loop of card is taken out (the cords' loops, the gaps at the spikes' roots): his pixel boxes. Elsewhere card a
#--- closed outline holds is his print and stays.
def _box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


#--- Polygons: the cords' sides, the spikes' roots, the neck's sides, and either side of the chin outside the jaw's outline.
OPEN = [_box(540, 780, 1000, 2000), _box(1430, 780, 1860, 2000), _box(700, 0, 1560, 470), _box(1000, 1450, 1430, 2000),
        [(990, 1230), (1028, 1230), (1095, 1400), (1135, 1450), (990, 1450)], [(1400, 1230), (1440, 1230), (1440, 1450), (1285, 1450), (1318, 1400)]]
#--- Pieces of pen smaller than this (his px) standing alone are dust and the faint compass arcs round the body.
SPECK = 6000
#--- A loop of card is taken out when this little of it is pen.
OPEN_INK = 0.12
#--- Small loops centred in these boxes are his pale wood, never taken out (Fabio, 2026-11-25: white spots on the jaw): the chin's bottom
#--- and between the neck's ribs, and flecks in the scalp's hatching under the spikes; the largest such loop, his px.
KEEP = [(1100, 1300, 1360, 1700), (1040, 370, 1400, 480)]
KEEP_MAX = 3000

#--- The jaw: the black gap's top and bottom, the mouth's middle, its half widths where the jaw moves whole and not at all; how far it
#--- closes at rest and drops open; the collar that takes it up. His pixels.
GAP_TOP, GAP_BOTTOM, MOUTH_X = 1175, 1295, 1205
INNER, OUTER = 215, 270
SHUT, DROP = 85, 70
COLLAR_FROM, COLLAR_TO = 1440, 1580
#--- Wider than OUTER either side of the mouth, so nothing moves at its edge.
JAW_BOX = (900, 1050, 1500, 1600)
#--- The cords: each side's box, the edge they are pinned at (the ear and tuners side), and how far the far loops swing (dx, dy).
#--- Each box runs 100 past the far loops' swing; the swing fades out before every edge, so the box's edge meets the base exactly.
CORDS = [('CordsWest', (400, 800, 900, 2000), 900, -1), ('CordsEast', (1500, 800, 2000, 2000), 1500, 1)]
EDGE = 100
#--- A strip at the box's edges that does not move at all, wider than the shrink's reach, so not one game pixel of the edge stirs.
STILL = 25
SWING = (46, 22)
#--- Where the molasses leaves the mouth, his pixels.
POUR = (1205, 1335)


def coverage(a):
    """How much of each pixel is pen, 0..1, along the line from the card to the pen."""
    c, p = np.array(CARD, np.float32), np.array(PEN, np.float32)
    d = c - p
    t = ((c - a[..., :3]) @ d) / float(d @ d)
    return np.clip(t, 0, 1)


def flood_outside(solid):
    """True where card is reachable from the scan's edge without crossing the sealed pen."""
    h, w = solid.shape
    im = Image.fromarray(np.where(solid, 0, 255).astype(np.uint8))
    #--- A ring of card round it, so the flood starts from one corner and reaches every edge.
    ring = Image.new('L', (w + 2, h + 2), 255)
    ring.paste(im, (1, 1))
    ImageDraw.floodfill(ring, (0, 0), 128)
    return np.asarray(ring, np.uint8)[1:-1, 1:-1] == 128


def components(mask):
    """Labels of 4-connected regions of a boolean mask (row runs merged by union-find), and their count."""
    h, w = mask.shape
    labels = np.zeros((h, w), np.int32)
    parent = [0]

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    nxt = 1
    prev = None
    for y in range(h):
        row = mask[y]
        if not row.any():
            prev = None
            continue
        edges = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(np.int8), [0]])))
        runs = list(zip(edges[::2], edges[1::2]))
        cur = []
        for x0, x1 in runs:
            lab = 0
            if prev is not None:
                for px0, px1, pl in prev:
                    if px0 < x1 and x0 < px1:
                        r = find(pl)
                        if lab == 0:
                            lab = r
                        elif r != lab:
                            parent[max(r, lab)] = min(r, lab)
                            lab = min(r, lab)
            if lab == 0:
                parent.append(nxt)
                lab = nxt
                nxt += 1
            cur.append((x0, x1, lab))
        for x0, x1, lab in cur:
            labels[y, x0:x1] = lab
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))], np.int32)
    return roots[labels], nxt


def cut():
    """The scan cut off its card: RGBA at his size, written to CUT."""
    src = Image.open(SCAN).convert('RGB')
    a = np.asarray(src, np.float32)
    cov = coverage(a)
    pen = cov > 0.32
    sealed = Image.fromarray((pen * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(CLOSE)).filter(ImageFilter.MinFilter(CLOSE))
    sealed = np.asarray(sealed) > 127
    outside = flood_outside(sealed)
    #--- Card the outline holds inside the open boxes, nearly bare of pen, is a loop of card: out with it.
    held = ~sealed & ~outside
    zim = Image.new('L', (held.shape[1], held.shape[0]), 0)
    for poly in OPEN:
        ImageDraw.Draw(zim).polygon(poly, fill=255)
    zone = np.asarray(zim) > 127
    labels, n = components(held & zone)
    if n > 1:
        ink = np.bincount(labels.ravel(), weights=cov.ravel(), minlength=n)
        area = np.bincount(labels.ravel(), minlength=n)
        bare = (ink / np.maximum(area, 1)) < OPEN_INK
        ys, xs = np.indices(labels.shape)
        cx = np.bincount(labels.ravel(), weights=xs.ravel(), minlength=n) / np.maximum(area, 1)
        cy = np.bincount(labels.ravel(), weights=ys.ravel(), minlength=n) / np.maximum(area, 1)
        for x0, y0, x1, y1 in KEEP:
            bare &= ~((area < KEEP_MAX) & (cx >= x0) & (cx < x1) & (cy >= y0) & (cy < y1))
        bare[0] = False
        outside |= bare[labels]
    #--- Inside: solid, his print. Outside: the pen's own coverage, lifted, in the pen's colour so no green fringe is left.
    lift = np.clip((cov - LO) / (HI - LO), 0, 1) ** 0.85
    inside = ~outside
    labels, n = components(inside)
    area = np.bincount(labels.ravel(), minlength=n)
    big = area >= SPECK
    big[0] = False
    inside &= big[labels]
    outside = ~inside
    #--- Specks of pen out on the card, away from the drawing, are dust and the faint compass arcs: gone.
    keep = Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(61))
    near = np.asarray(keep) > 127
    alpha = np.where(inside, 1.0, lift * near)
    #--- The inside's rim softened by a pixel, so the cut is not stair-stepped where the outline is faint.
    soft = np.asarray(Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    alpha = np.maximum(alpha, np.where(outside, 0, soft))
    rgb = np.where(inside[..., None], a, np.array(PEN, np.float32))
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    ys, xs = np.nonzero(alpha > 0.02)
    box = (max(0, xs.min() - 20), max(0, ys.min() - 20), min(a.shape[1], xs.max() + 21), min(a.shape[0], ys.max() + 21))
    img = Image.fromarray(out, 'RGBA').crop(box)
    os.makedirs(os.path.dirname(CUT), exist_ok=True)
    img.save(CUT)
    print('cut', CUT, img.size, 'from', box)
    return box


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def jaw(d, o):
    """The gap squeezed by SHUT at rest (u 0) and stretched by DROP open (u 1); teeth and chin carried, the collar taking it up."""
    cx, _ = d.at((MOUTH_X - o[0], 0))
    _, top = d.at((0, GAP_TOP - o[1]))
    _, bottom = d.at((0, GAP_BOTTOM - o[1]))
    _, c0 = d.at((0, COLLAR_FROM - o[1]))
    _, c1 = d.at((0, COLLAR_TO - o[1]))
    gap = bottom - top

    def warp(u):
        D = -SHUT + (SHUT + DROP) * u

        def f(x, y):
            across = smooth((OUTER - np.abs(x - cx)) / (OUTER - INNER))
            band = top + (y - top) * gap / (gap + D)
            below = y - D * (1 - smooth((y - c0) / (c1 - c0)))
            src = np.where(y < top, y, np.where(y < bottom + D, band, below))
            return x, y + (src - y) * across
        return [f]
    box = (JAW_BOX[0] - o[0], JAW_BOX[1] - o[1], JAW_BOX[2] - o[0], JAW_BOX[3] - o[1])
    d.patch('Jaw', box, 10, warp, drive='Jaw', period=1.0)


def cords(d, o):
    """Each side's loops swung round a slow ellipse, pinned where they leave the ear and reach the tuners, the far loops most."""
    for name, (x0, y0, x1, y1), pin, side in CORDS:
        px, _ = d.at((pin - o[0], 0))
        _, ymid = d.at((0, (y0 + y1) / 2 - o[1]))
        reach = 300.0
        far, _ = d.at(((x0 if side < 0 else x1) - o[0], 0))
        #--- 0 at the pinned edge, 1 a reach away from it, 0 again at the far edge; easing to 0 at the box's top and bottom.
        w = smooth((np.abs(d.xx - px) - STILL) / reach) * smooth((np.abs(d.xx - far) - STILL) / EDGE) * smooth(1 - np.abs(d.yy - ymid) / ((y1 - y0) * 0.5 - STILL))

        def warp(u, w=w, side=side):
            a = 2 * math.pi * u
            dx, dy = SWING[0] * math.sin(a) * side, SWING[1] * math.sin(a + math.pi / 2)
            return [d.slide(dx, dy, w)]
        box = (x0 - o[0], y0 - o[1], x1 - o[0], y1 - o[1])
        d.patch(name, box, 16, warp, drive='Loop', period=2.6 if side < 0 else 3.1)


def main():
    box = cut()
    #--- The cut's top left in the scan, so the scan's coordinates above can be used on it; snapped to the grid by the patches' boxes.
    o = (box[0] - box[0] % 50, box[1] - box[1] % 50)
    pad = (box[0] - o[0], box[1] - o[1], 0, 0)
    d = animate.Drawing(CUT, SCALE, pad=pad, gutter=1)
    #--- at() adds the pad, so a scan point less the cut's corner lands on the canvas at the scan point less o, on the grid.
    corner = box[:2]
    jaw(d, corner)
    cords(d, corner)
    pour = d.game(d.at((POUR[0] - corner[0], POUR[1] - corner[1])))
    extra = {
        'Foot': round(d.size[1] * SCALE),
        #--- His drawing in its own colour, not hazed for standing a little behind his line.
        'Haze': 0.0,
        #--- Seconds shut, opening, open, closing.
        'Breath': {'Shut': 5.0, 'Opening': 1.2, 'Open': 3.4, 'Closing': 1.4},
        #--- Miel de purga let fall from the mouth while it is open: a drop every Every seconds, its puddle on his line spreading with
        #--- what it holds (MinHalf + Spread a drop, up to MaxHalf) and drying Dries drops a second; in it his pace is kept to Keep.
        'Molasses': {'At': pour, 'Every': 0.03, 'Keep': 0.3, 'Jump': 0.45, 'MinHalf': 16, 'Spread': 1.4, 'MaxHalf': 150, 'Dries': 9.0,
                     'Width': 22, 'Lip': 34},
    }
    os.makedirs(OUT, exist_ok=True)
    d.write(PREFIX, extra, preview=os.path.join(OUT, 'guitar_patches.gif'))


if __name__ == '__main__':
    main()
