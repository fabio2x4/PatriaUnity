"""The ground he walks as a plane with depth, drawn the way the church front is (Fabio, 2026-11-14: in Trine 2, Inside and Limbo the
ground has a top face he stands in the middle of, and whatever stands on it stands on it; the far layers stay flat, his plane does not).

A point of the plane is (x, y): x where its line into the depth crosses his walk line, y its height in the view between the plane's far
edge and its near one. Into the depth is up and to the left, RUN px left for each px up: the slant of the church front's foot (church.py,
D across for S up), so what is laid on the plane and what stands on it share one projection. Only what runs along x stays level.
Every op here is in world x and y, for a terrain piece's TreadExtra.
"""
import numpy as np

import church

RUN = church.D / church.S


def at(x, y, line):
    """The view's point of the plane's x at height y."""
    return [round(x + RUN * (y - line), 1), round(float(y), 1)]


def quad(x0, x1, y0, y1, line, rnd=None, jitter=0.0):
    """A patch of the plane from x0 to x1 and from y0 back to y1, its corners a little off true if jitter."""
    j = (lambda: float(rnd.uniform(-jitter, jitter))) if jitter else (lambda: 0.0)
    return [[a + j(), b + j()] for a, b in (at(x0, y0, line), at(x1, y0, line), at(x1, y1, line), at(x0, y1, line))]


def tuft(x, y0, y1, line, k):
    """A tuft of grass come up along a joint into the depth, shorter toward the far edge."""
    a, b = at(x, y0, line), at(x, y1, line)
    return dict(Op='grass', Line=[a, b], X0=a[0], X1=b[0], Spacing=[6, 14], Clump=[2, 4], Height=[round(3 + 5 * k, 1), round(7 + 9 * k, 1)],
                Lean=0.2, Width=0.7)


def flags(x0, x1, far, near, line, rnd, rows=4, length=(70, 120), gap=2.5, missing=0.12):
    """Stone flags laid in rows along the plane from x0 to x1: the joints along the rows level, the joints across them into the depth.
    Some are gone to the earth, a stone or a tuft in the hole; some are cracked; grass comes up along a few joints. Nearer, darker."""
    ops = []
    edges = np.linspace(far, near, rows + 1)
    for row, (ya, yb) in enumerate(zip(edges, edges[1:])):
        k = (row + 0.5) / rows
        x = x0 - rnd.uniform(0, length[0])
        while x < x1:
            a, b = max(x, x0), min(x + rnd.uniform(*length), x1)
            x = b if b < x1 else x1
            if b - a < 24:
                continue
            if rnd.random() < missing:
                for _ in range(int(rnd.integers(1, 3))):
                    ops.append(dict(Op='pebble', At=at(rnd.uniform(a + 10, b - 10), rnd.uniform(ya + 5, yb - 5), line), R=round(2 + 4 * k, 1), Flat=round(0.35 + 0.25 * k, 2)))
                ops.append(tuft((a + b) / 2, ya + 3, yb - 3, line, k))
                continue
            ops.append(dict(Op='form', Points=quad(a + gap, b - gap, ya + gap * 0.6, yb - gap * 0.6, line, rnd, 1.6), Sharp=True, Lo=0.04,
                            Hi=round(float(0.2 + 0.28 * k + rnd.uniform(-0.1, 0.1)), 2), Angle=round(float(rnd.uniform(-8, 8)), 1), Spacing=3.0, Passes=2, Rim=0.3,
                            Width=round(0.8 + 0.5 * k, 2)))
            if rnd.random() < 0.2:
                c = rnd.uniform(a + 12, b - 12)
                ops.append(dict(Op='outline', Points=[at(c, ya + 2, line), at(c + rnd.uniform(-10, 10), (ya + yb) / 2, line), at(c + rnd.uniform(-14, 14), yb - 2, line)],
                                Width=0.9, Weight=0.7))
            if rnd.random() < 0.18:
                ops.append(tuft(b, ya + 2, yb - 2, line, k))
    return ops


def border(x, far, near, line, rnd, w=14):
    """Kerb stones set along the plane's depth at x, the edge of a paving: a firm line into the depth, as the church front's foot is."""
    ops, y = [], far
    while y < near - 4:
        y1 = min(near, y + rnd.uniform(18, 30))
        k = (y - far) / (near - far)
        ops.append(dict(Op='form', Points=quad(x, x + w, y + 1, y1 - 1, line, rnd, 0.6), Sharp=True, Lo=0.06, Hi=round(0.3 + 0.25 * k, 2), Angle=0,
                        Spacing=3.0, Passes=2, Rim=0.25, Width=round(1.2 + 0.5 * k, 2)))
        y = y1
    return ops


def drain(x, far, near, line, rnd, w=22):
    """A stone-lined drain across the plane into the depth at x: dark in its bed, the west rim's shadow on it, edge stones along both rims."""
    bed = quad(x, x + w, far + 1, near - 1, line)
    ops = [dict(Op='hatch', Region=bed, Angle=0, Lo=0.45, Hi=0.8, Passes=3, Spacing=2.6),
           dict(Op='scribble', Region=quad(x, x + w * 0.5, far + 1, near - 1, line), Density=0.9),
           dict(Op='outline', Points=[at(x, far, line), at(x, near, line)], Width=1.6),
           dict(Op='outline', Points=[at(x + w, far, line), at(x + w, near, line)], Width=1.2, Weight=0.8)]
    for x0, x1 in ((x - 9, x), (x + w, x + w + 9)):
        y = far
        while y < near - 4:
            y1 = min(near, y + rnd.uniform(12, 22))
            ops.append(dict(Op='pebble', At=at((x0 + x1) / 2, (y + y1) / 2, line), R=round(3.5 + 3 * (y - far) / (near - far), 1), Flat=0.5))
            y = y1
    return ops


def cobbles(x0, x1, far, near, line, rnd, size=(18, 30), missing=0.03):
    """A street of rounded cobbles laid on the plane from x0 to x1 between heights far and near: rows along x, each row's stones offset
    from the last, smaller and flatter toward the far edge; here and there one gone, a tuft in its place (his photographs of O'Reilly
    street and the cathedral square)."""
    ops = []
    y = far + 2
    row = 0
    while y < near - 3:
        k = (y - far) / max(1.0, near - far)
        w = size[0] + (size[1] - size[0]) * k
        h = w * (0.34 + 0.16 * k)
        x = x0 - (w * 0.5 if row % 2 else 0) + rnd.uniform(0, 3)
        while x < x1:
            cx = x + w * 0.5 + rnd.uniform(-1.5, 1.5)
            if x0 <= cx <= x1:
                if rnd.random() < missing:
                    ops.append(tuft(cx, y, y + h, line, k))
                else:
                    r, cy = w * 0.47 * rnd.uniform(0.88, 1.04), y + h * 0.5
                    stone = [at(cx + r * np.cos(t), cy + h * 0.5 * np.sin(t), line) for t in np.sort(rnd.uniform(0, 2 * np.pi, 7))]
                    ops.append(dict(Op='form', Points=stone, Lo=0.0, Hi=round(float(0.08 + 0.12 * k + rnd.uniform(-0.04, 0.04)), 2), Angle=round(float(rnd.uniform(40, 80)), 1),
                                    Spacing=3.6, Passes=1, Rim=0.25, Width=round(0.7 + 0.3 * k, 2)))
            x += w * rnd.uniform(0.96, 1.06)
        y += h * 1.02
        row += 1
    return ops


def kerb(x0, x1, y, line, rnd, h=6):
    """Kerb stones along x at height y on the plane, the edge of a pavement: a row of long dressed stones, their joints into the depth."""
    ops, x = [], x0
    while x < x1:
        b = min(x1, x + rnd.uniform(60, 110))
        ops.append(dict(Op='form', Points=quad(x + 1, b - 1, y, y + h, line, rnd, 0.4), Sharp=True, Lo=0.08, Hi=0.45, Angle=0, Spacing=3.0, Passes=2, Rim=0.25, Width=1.3))
        x = b
    return ops
