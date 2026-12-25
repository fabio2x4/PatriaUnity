"""The chapters map, drawn (Fabio, 2026-11-25: "more colorful and advanced, greens for Cuba"; then "only one Cuba", no inset;
2026-12-01: the whole of Hispaniola, the frame and colours of his Google satellite reference, shallow banks and sandy shoals).
Writes PMGuanabo2x4/Content/Images/Interface/MN011MAP.png at DENSITY times the design size.

Coasts and depth bands are art/title/MN011MAP.geo.json (Natural Earth 1:10m, public domain; cut by tools/title/coasts.py).
The whole region fits the screen, Key West to Punta Cana: the deep sea indigo with its trenches in relief, the banks under
200 m turquoise going to pale sand at the cays and coasts, Cuba green with its sierras hatched, the other lands drier olive.
The Tropic dashed; a compass. ChapterMap.cs carries the projection: change one, change both.

    py tools/title/map.py [--preview out.png]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
GEO = os.path.join(ROOT, 'art', 'title', 'MN011MAP.geo.json')
OUT = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images', 'Interface', 'MN011MAP.png')
W, H = 1366, 768
#--- The PNG is this many times the design size, for the native frame; masks are drawn SS times finer again.
DENSITY = 2
SS = 2

#--- ChapterMap.cs's projection: 85.9W to 68.0W across the view, lat drawn 92.3/85.05 times lon (the old svg's aspect).
WEST, NORTH, PX_LON = -85.9, 26.0, 76.3
PX_LAT = PX_LON * 92.3 / 85.05
TROPIC = 23.44
#--- The compass, out in the Atlantic past the Bahamas.
COMPASS = (1262, 150, 40)

INK = (20, 17, 14)
PAPEL = (239, 231, 214)
#--- The sea, from the reference: the deep indigo going to near black in the trenches, lighter blue over the slopes.
ABYSS = (10, 14, 40)
DEEP = (30, 44, 96)
SEA = (44, 62, 122)
SLOPE = (62, 92, 146)
#--- The banks: a bright cyan rim at the drop, turquoise and teal inside, pale sand at the shoals and the beaches.
RIM = (30, 136, 176)
BANK = (32, 142, 160)
BANK_TEAL = (24, 100, 104)
SHOAL = (96, 196, 196)
SAND = (196, 232, 220)
BEACH = (226, 220, 184)
#--- The lands: Cuba's greens, the others drier.
LOW = (88, 112, 62)
COAST_GREEN = (126, 146, 80)
HILL = (62, 84, 50)
PEAK = (42, 58, 38)
OTHER = (118, 120, 84)
OTHER_SHADE = (92, 98, 66)

#--- The sierras: (lon, lat, half length, half width in degrees, turn in degrees from east, height).
SIERRAS = [(-83.45, 22.62, 0.75, 0.1, 22, 0.8),     # Órganos and Rosario
           (-80.05, 21.93, 0.32, 0.16, 10, 0.9),    # Escambray
           (-77.85, 21.62, 0.28, 0.05, 20, 0.35),   # Cubitas
           (-76.75, 20.03, 1.0, 0.11, 4, 1.0),      # the Maestra
           (-75.62, 20.03, 0.3, 0.07, 0, 0.75),     # Gran Piedra
           (-75.45, 20.52, 0.4, 0.12, 15, 0.7),     # Nipe and Cristal
           (-74.85, 20.42, 0.55, 0.16, 10, 0.95),   # Sagua-Baracoa, the Toa
           (-74.55, 20.24, 0.3, 0.1, 30, 0.6),      # the Purial, where the road began
           (-70.85, 19.0, 0.9, 0.22, 20, 1.0),      # Cordillera Central
           (-70.75, 19.62, 0.75, 0.08, 15, 0.55),   # Cordillera Septentrional
           (-71.55, 18.3, 0.5, 0.1, 5, 0.7),        # Sierra de Bahoruco
           (-72.25, 18.35, 0.6, 0.09, 0, 0.75),     # Massif de la Selle
           (-73.95, 18.35, 0.55, 0.1, 10, 0.7),     # Massif de la Hotte
           (-72.55, 19.55, 0.5, 0.18, 30, 0.6),     # Massif du Nord
           (-76.6, 18.07, 0.3, 0.06, 15, 0.8),      # Blue Mountains
           (-77.4, 18.2, 0.6, 0.12, 0, 0.4)]        # Jamaica's limestone hills


def is_cuba(ring):
    lon = sum(p[0] for p in ring) / len(ring)
    lat = sum(p[1] for p in ring) / len(ring)
    #--- Cuba, the Isla, the keys of both coasts; not the Caymans to the south nor the Bahamas' Ragged Island chain.
    return -85.0 < lon < -74.0 and 19.7 < lat < 23.25 and not (lat < 20.0 and lon < -79.0) and not (lat > 22.0 and lon > -76.6)


def to_px(lon, lat, scale):
    return (lon - WEST) * PX_LON * scale, (NORTH - lat) * PX_LAT * scale


def even_odd(rings, scale):
    """A bool mask of the rings filled even-odd (holes and nested bands right), at W*scale by H*scale."""
    w, h = int(W * scale), int(H * scale)
    out = np.zeros((h, w), bool)
    for ring in rings:
        pts = [to_px(lon, lat, scale) for lon, lat in ring]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1)
        x1, y1 = min(w, int(max(xs)) + 2), min(h, int(max(ys)) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        im = Image.new('1', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in pts], fill=1)
        out[y0:y1, x0:x1] ^= np.asarray(im, bool)
    return out


def coverage(mask):
    """A fine bool mask down to the PNG's size as 0-1 coverage."""
    h, w = mask.shape
    return mask.reshape(h // SS, SS, w // SS, SS).mean(axis=(1, 3)).astype(np.float32)


def lonlat_grid(scale):
    xs = np.arange(int(W * scale)) / (PX_LON * scale) + WEST
    ys = NORTH - np.arange(int(H * scale)) / (PX_LAT * scale)
    return np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))


def relief(scale):
    lon, lat = lonlat_grid(scale)
    m = np.zeros_like(lon)
    for clon, clat, a, b, turn, height in SIERRAS:
        t = math.radians(turn)
        u = (lon - clon) * math.cos(t) + (lat - clat) * math.sin(t)
        v = -(lon - clon) * math.sin(t) + (lat - clat) * math.cos(t)
        m = np.maximum(m, height * np.exp(-((u / a) ** 2 + (v / b) ** 2) * 1.6))
    return m


def noise(shape, seed, scale):
    rnd = np.random.default_rng(seed)
    small = rnd.random((max(2, shape[0] // scale), max(2, shape[1] // scale)))
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC), np.float32) / 255.0


def blur(field, r):
    """A 0-1 field blurred by r pixels."""
    im = Image.fromarray((np.clip(field, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0


def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def strokes(d, rnd, region, count, length, angle, width, ink, jitter=12, step=1):
    """Short pen strokes laid where region (a 0-1 field at 1/step of the canvas) says, densest where it is highest."""
    h, w = region.shape
    for _ in range(count):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        if rnd.random() > region[int(y), int(x)]:
            continue
        a = math.radians(angle + rnd.uniform(-jitter, jitter))
        l = length * rnd.uniform(0.6, 1.2)
        d.line([(x * step, y * step), (x * step + math.cos(a) * l, y * step - math.sin(a) * l)], fill=ink, width=width)


def paint(geo, seed):
    """The map: sea by depth, banks, lands, sierras; returns (RGB at DENSITY, land rings)."""
    fine = DENSITY * SS
    land_rings = geo['Land']
    land = coverage(even_odd(land_rings, fine))
    cuba = coverage(even_odd([r for r in land_rings if is_cuba(r)], fine))
    #--- How deep, in steps: 0 on the banks, 1 past 200 m, 2 past 1000 m ... 8 past 7000 m.
    bands = sorted(geo['Depths'].items(), key=lambda kv: int(kv[0]))
    deeper = [coverage(even_odd(rings, fine)) for _, rings in bands]
    step = np.sum(deeper, axis=0)
    shape = land.shape
    px = DENSITY * PX_LON / 76.3
    sea_m = np.clip(1 - land, 0, 1)
    bank = np.clip(1 - deeper[0], 0, 1) * sea_m

    #--- The deep: a smooth depth from the steps, lit from the north west so the trenches and ridges stand in relief.
    depth = np.asarray(Image.fromarray((step / 8 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * px)), np.float32) / 255.0
    gy, gx = np.gradient(np.asarray(Image.fromarray((step / 8 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2 * px)), np.float32) / 255.0)
    shade = np.clip((gx + gy) * 18 * px, -1, 1)
    sea = mix(SLOPE, SEA, np.clip(depth * 8 - 0.4, 0, 1))
    sea = mix(sea, DEEP, np.clip(depth * 3 - 1.0, 0, 1))
    sea = mix(sea, ABYSS, np.clip(depth * 2.2 - 1.15, 0, 1))
    sea = sea * (1 - shade * 0.35)[..., None]
    sea = sea * (1 + (noise(shape, seed, 60) - 0.5) * 0.10)[..., None]
    #--- The drop-off: dark just past the bank's edge, as the reference shows the slope falling away.
    edge_out = blur(bank, 3 * px) * (1 - bank)
    sea = mix(sea, ABYSS, np.clip(edge_out * 1.4, 0, 1) * 0.55)

    #--- The banks: bright at the rim, turquoise and teal patches inside, shoals and sand toward the cays and coasts.
    inside = blur(bank, 9 * px)
    near_land = blur(land, 3.5 * px)
    shoreward = blur(land, 10 * px)
    patches = noise(shape, seed + 3, int(70 * px)) * 0.65 + noise(shape, seed + 5, int(24 * px)) * 0.35
    #--- Sand drifts: soft swirls laid along the banks, wider than tall.
    drift = noise((shape[0], shape[1] // 3), seed + 4, int(10 * px))
    drift = np.asarray(Image.fromarray((drift * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC), np.float32) / 255.0
    drift = np.clip((drift - 0.55) * 3, 0, 1) * np.clip(patches * 2 - 0.6, 0, 1)
    b = mix(RIM, BANK, np.clip(inside * 2.2 - 0.6, 0, 1))
    b = mix(b, BANK_TEAL, np.clip(patches * 3.0 - 1.3, 0, 1) * np.clip(inside * 2 - 0.5, 0, 1) * 0.85)
    b = mix(b, SHOAL, np.clip(shoreward * 2.0 - 0.2 + drift * 0.6, 0, 1) * 0.75)
    b = mix(b, SAND, np.clip(near_land * 2.4 - 0.4, 0, 1) * 0.9)
    #--- The rim: a line of pale sand where the bank breaks, broken by the drifts.
    rim = np.clip((1 - blur(bank, 2.2 * px)) * 2.2, 0, 1) * bank
    b = mix(b, SHOAL, rim * 0.75)
    b = mix(b, SAND, rim * drift * 0.8)
    b = mix(b, SAND, np.clip(drift * 1.4 - 0.3, 0, 1) * np.clip(inside * 1.6 - 0.4, 0, 1) * 0.45)
    sea = mix(sea, b, blur(bank, 0.8 * px))

    #--- The lands: green Cuba from the coast inward, the sierras dark; the others drier; a beach of sand at every coast.
    hills = relief(DENSITY)
    inland = 1 - blur(1 - cuba, 6 * px)
    green = mix(COAST_GREEN, LOW, np.clip(inland * 1.6, 0, 1))
    green = green * (1 + (noise(shape, seed + 1, 18) - 0.5) * 0.18)[..., None]
    other_in = 1 - blur(1 - np.clip(land - cuba, 0, 1), 8 * px)
    dry = mix(OTHER, OTHER_SHADE, np.clip(other_in, 0, 1) * 0.8)
    dry = dry * (1 + (noise(shape, seed + 2, 18) - 0.5) * 0.18)[..., None]
    ground = mix(dry, green, cuba / np.maximum(land, 1e-3))
    ground = mix(ground, HILL, np.clip(hills * 1.3, 0, 1))
    ground = mix(ground, PEAK, np.clip(hills * 1.6 - 0.9, 0, 1))
    shore = land * (1 - (1 - blur(1 - land, 1.2 * px)) ** 1)
    ground = mix(ground, BEACH, np.clip(shore * 2.4, 0, 1) * 0.75)
    img = mix(sea, ground, land)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB'), land, cuba, hills, deeper


def dashes(d, a, b, on, off, width, ink):
    (x0, y0), (x1, y1) = a, b
    length = math.hypot(x1 - x0, y1 - y0)
    t = 0.0
    while t < length:
        u0, u1 = t / length, min(t + on, length) / length
        d.line([(x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0), (x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1)], fill=ink, width=width)
        t += on + off


def compass(d, cx, cy, r, s):
    """A plain rose: four long points and four short, the north half inked, an N over it."""
    for k in range(8):
        a = math.radians(90 - k * 45)
        long_ = k % 2 == 0
        tip = (cx + math.cos(a) * r * (1 if long_ else 0.55), cy - math.sin(a) * r * (1 if long_ else 0.55))
        side = r * (0.16 if long_ else 0.1)
        for sign, fill in ((1, INK if k in (0, 2, 4, 6) else PAPEL), (-1, PAPEL if long_ else INK)):
            b = a + sign * math.pi / 2
            d.polygon([(cx, cy), tip, (cx + math.cos(b) * side, cy - math.sin(b) * side)], fill=fill, outline=INK)
    d.ellipse([cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12], fill=PAPEL, outline=INK, width=s)
    nx, ny, nh = cx - r * 0.12, cy - r * 1.42, r * 0.3
    d.line([(nx, ny + nh), (nx, ny), (nx + nh * 0.8, ny + nh), (nx + nh * 0.8, ny)], fill=PAPEL, width=s * 2, joint='curve')


def build():
    geo = json.load(open(GEO, encoding='utf-8'))
    base, land, cuba, hills, deeper = paint(geo, 1895)
    #--- The pen goes on at twice the PNG's size and comes back down, so its lines are smooth in the native frame.
    s = DENSITY * 2
    img = base.resize((W * s, H * s), Image.BICUBIC)
    d = ImageDraw.Draw(img)
    rnd = np.random.default_rng(1895)
    n = int(W * H * 0.08)
    #--- The sea's pen: long low strokes out in the open, few.
    open_sea = np.clip(deeper[1] - blur(land, 20), 0, 1) * 0.10
    strokes(d, rnd, open_sea, n // 3, 14 * s, 0, max(1, s // 2), tuple(int(c * 0.8) for c in SEA), jitter=3, step=2)
    #--- The sierras hatched down their fall, the plains barely.
    strokes(d, rnd, np.clip(hills * land, 0, 1) * 0.9, n * 2, 6 * s, 70, max(1, s // 2), PEAK, step=2)
    strokes(d, rnd, np.clip(hills * land * 1.4 - 0.7, 0, 1), n, 4 * s, 110, max(1, s // 2), INK, step=2)
    strokes(d, rnd, cuba * 0.04, n, 5 * s, 75, max(1, s // 3), tuple(int(c * 0.78) for c in LOW), step=2)
    strokes(d, rnd, np.clip(land - cuba, 0, 1) * 0.04, n, 6 * s, 72, max(1, s // 3), tuple(int(c * 0.75) for c in OTHER_SHADE), step=2)
    #--- Every coast in ink, thin enough that the cays stay islands and not blots.
    for ring in geo['Land']:
        pts = [to_px(lon, lat, s) for lon, lat in ring]
        d.line(pts + [pts[0]], fill=INK, width=max(2, int(1.3 * s)), joint='curve')
    #--- The graticule, faint: every two degrees.
    for lon in range(-84, -66, 2):
        x, _ = to_px(lon, 0, s)
        dashes(d, (x, 0), (x, H * s), 3 * s, 7 * s, max(1, s // 2), (200, 214, 230))
    for lat in range(18, 27, 2):
        _, y = to_px(0, lat, s)
        dashes(d, (0, y), (W * s, y), 3 * s, 7 * s, max(1, s // 2), (200, 214, 230))
    #--- The Tropic of Cancer.
    _, ty = to_px(0, TROPIC, s)
    dashes(d, (0, ty), (W * s, ty), 14 * s, 10 * s, int(1.5 * s), INK)
    cx, cy, r = COMPASS
    compass(d, cx * s, cy * s, r * s, s)
    return img.resize((W * DENSITY, H * DENSITY), Image.LANCZOS)


if __name__ == '__main__':
    im = build()
    if '--preview' in sys.argv:
        im.save(sys.argv[sys.argv.index('--preview') + 1])
    else:
        im.save(OUT, optimize=True)
    print('wrote', OUT, im.size, 'west', WEST, 'north', NORTH, 'px/lon', PX_LON, 'px/lat', round(PX_LAT, 3))
