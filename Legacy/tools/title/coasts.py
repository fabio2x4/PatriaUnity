"""Coasts and depths for the chapters map, cut from Natural Earth 1:10m (public domain) to the map's region.
Writes art/title/MN011MAP.geo.json: land rings and the depth bands' rings (200 m to 7000 m) as lon/lat, filled even-odd.

    py tools/title/coasts.py <folder with ne_10m_land.shp, ne_10m_minor_islands.shp, ne_10m_bathymetry_*.shp>

The shapefiles come from github.com/nvkelso/natural-earth-vector (10m_physical, 10m_physical/ne_10m_bathymetry_all).
"""
import json
import os
import struct
import sys

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'art', 'title', 'MN011MAP.geo.json')
#--- A little past the map's frame on every side, so no cut edge shows.
REGION = (-86.4, 16.2, -67.4, 26.8)
TOLERANCE = 0.0025
DEPTHS = ['K_200', 'J_1000', 'I_2000', 'H_3000', 'G_4000', 'F_5000', 'E_6000', 'D_7000']


def read_rings(path):
    """Every ring of every polygon record in a .shp, as numpy arrays of (lon, lat)."""
    data = open(path, 'rb').read()
    at, rings = 100, []
    while at + 8 <= len(data):
        length = struct.unpack('>i', data[at + 4:at + 8])[0] * 2
        body = data[at + 8:at + 8 + length]
        at += 8 + length
        if struct.unpack('<i', body[:4])[0] != 5:
            continue
        box = struct.unpack('<4d', body[4:36])
        if box[2] < REGION[0] or box[0] > REGION[2] or box[3] < REGION[1] or box[1] > REGION[3]:
            continue
        parts, points = struct.unpack('<2i', body[36:44])
        starts = list(struct.unpack('<%di' % parts, body[44:44 + 4 * parts])) + [points]
        xy = np.frombuffer(body[44 + 4 * parts:44 + 4 * parts + 16 * points], '<f8').reshape(-1, 2)
        rings += [xy[starts[k]:starts[k + 1]] for k in range(parts)]
    return rings


def clip(ring):
    """Sutherland-Hodgman against the region; the cut runs along its edge, which even-odd filling ignores."""
    pts = [tuple(p) for p in ring]
    for axis, bound, keep_above in ((0, REGION[0], True), (0, REGION[2], False), (1, REGION[1], True), (1, REGION[3], False)):
        if not pts:
            break
        inside = (lambda p: p[axis] >= bound) if keep_above else (lambda p: p[axis] <= bound)
        out = []
        for k, cur in enumerate(pts):
            prev = pts[k - 1]
            if inside(cur) != inside(prev):
                t = (bound - prev[axis]) / (cur[axis] - prev[axis])
                out.append((prev[0] + (cur[0] - prev[0]) * t, prev[1] + (cur[1] - prev[1]) * t))
            if inside(cur):
                out.append(cur)
        pts = out
    return pts


def simplify(pts, tol):
    """Douglas-Peucker, iterative; a closed ring is split at its farthest point from the start, or it collapses."""
    if len(pts) < 5:
        return pts
    a = np.asarray(pts)
    if np.allclose(a[0], a[-1]):
        far = int(np.argmax(np.hypot(*(a - a[0]).T)))
        return simplify(pts[:far + 1], tol)[:-1] + simplify(pts[far:], tol)
    keep = np.zeros(len(a), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(a) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        seg = a[j] - a[i]
        n = np.hypot(*seg) or 1e-12
        d = np.abs(seg[0] * (a[i + 1:j, 1] - a[i, 1]) - seg[1] * (a[i + 1:j, 0] - a[i, 0])) / n
        k = int(np.argmax(d))
        if d[k] > tol:
            m = i + 1 + k
            keep[m] = True
            stack += [(i, m), (m, j)]
    return [tuple(p) for p in a[keep]]


def layer(paths):
    out = []
    for path in paths:
        for ring in read_rings(path):
            pts = simplify(clip(ring), TOLERANCE)
            if len(pts) >= 3:
                out.append([[round(x, 4), round(y, 4)] for x, y in pts])
    return out


def main(folder):
    geo = {'Note': 'Natural Earth 1:10m, public domain (naturalearthdata.com). Cut by tools/title/coasts.py; rings fill even-odd.',
           'Region': REGION,
           'Land': layer([os.path.join(folder, 'ne_10m_land.shp'), os.path.join(folder, 'ne_10m_minor_islands.shp')]),
           'Depths': {}}
    for name in DEPTHS:
        geo['Depths'][int(name.split('_')[1])] = layer([os.path.join(folder, 'ne_10m_bathymetry_%s.shp' % name)])
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(geo, f, separators=(',', ':'))
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB;', len(geo['Land']), 'land rings;',
          ', '.join('%s m %d' % (k, len(v)) for k, v in geo['Depths'].items()))


if __name__ == '__main__':
    main(sys.argv[1])
