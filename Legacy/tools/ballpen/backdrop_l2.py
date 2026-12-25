"""L2's backdrop, Cabo Haitiano (folder 0010): the Massif du Nord far off, steep green mornes behind the town with cases in their
folds, and the town's own slope: houses stepping up it among mangoes and coconut palms. The chapter is at night, so the far layer is
the night sky (Fabio, 2026-11-05: the night in the sky, not a dark filter), the Citadelle on a peak of the Massif. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L2
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, crowns, scatter, night_card
import landscape as L

FOLDER = '0010'
FADES = {'Layer0': 0.08, 'Layer1': 0.10, 'Layer2': 0.04}


CITADEL = 1050


def sky():
    layer = Layer('Layer0', 768, 'Cabo Haitiano far off at night: stars, the moon, moonlit clouds, the Massif du Nord in three ranges, the Citadelle on its peak.')
    night_card(layer, 20111, moon=(520, 92, 20))
    rnd = np.random.default_rng(20112)
    far = layer.card('nightfar', 20113)
    a = Wave(rnd, 230, ((1, 30), (3, 30), (7, 18)), (8, 80, 7.0), [peak(x, rnd.uniform(60, 100), rnd.uniform(180, 320)) for x in scatter(rnd, 5, 800)])
    far.ridge(a, lo=0.08, hi=0.55, fall=80, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    b = Wave(rnd, 290, ((2, 26), (4, 24), (9, 14)), (10, 80, 6.0), [peak(x, rnd.uniform(40, 70), rnd.uniform(150, 260)) for x in scatter(rnd, 6, 700)])
    #--- The Citadelle's peak, over the plaza (the view there sees panorama x 190 to 1730).
    b.bumps.append(peak(CITADEL, 70, 120))
    far.ridge(b, lo=0.1, hi=0.62, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    far.feature(CITADEL, 60, L.citadel(rnd, CITADEL - 36, b.at(CITADEL) + 7, 76))
    near = layer.card('nightnear', 20114)
    c = Wave(rnd, 355, ((3, 22), (6, 16), (11, 9)), (12, 80, 4.0), [crowns(rnd, 15, rise=0.32)])
    near.ridge(c, lo=0.04, hi=0.55, fall=80, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(c, size=7, depth=110, lo=0.06, hi=0.35, density=0.6, width=0.55)
    return layer


def mornes():
    layer = Layer('Layer1', 960, 'The mornes behind the town: steep rounded hills under forest one behind the other, palms over the woods, cases in the folds of the first.')
    rnd = np.random.default_rng(20121)
    rows = []
    for base, swell, size, hi, fall, palms in ((290, 60, 24, 0.44, 70, 18), (420, 48, 30, 0.48, 80, 14), (550, 36, 36, 0.52, 90, 10)):
        rows.append((Wave(rnd, base, ((2, swell), (4, swell * 0.6), (7, swell * 0.35)), (8, 50, 6.0), [crowns(rnd, size, rise=0.38)]), size, hi, fall, palms, base))
    for i, (w, size, hi, fall, palms, base) in enumerate(rows):
        card = layer.card('turquesa', 20122 + i * 10)
        card.ridge(w, lo=0.0, hi=hi, fall=fall, spacing=3.1, crest=1.0, crest_weight=0.75, width=0.62)
        card.canopy(w, size=size * 0.4, depth=fall * 3, lo=0.08, hi=0.42, density=0.8, width=0.6)
        for x in scatter(rnd, palms, 80):
            h = rnd.uniform(60, 110) * (base / 300)
            card.feature(x, h * 0.5, L.coco_palm(rnd, x, w.at(x) + rnd.uniform(8, 30), h, rnd.choice([-1, 1]) * rnd.uniform(0.05, 0.18)))
        if i == 0:
            #--- Cases in the folds of the first morne, white walls on their own paper, kept clear of the morne in front.
            cases = layer.card('papel', 20123)
            for x in scatter(rnd, 22, 160):
                hw = rnd.uniform(26, 42)
                y = w.at(x) + rnd.uniform(28, 90)
                if y < rows[1][0].at(x) - 8 and y < rows[1][0].at(x + hw) - 8:
                    cases.feature(x, hw * 1.2, L.house(rnd, x - hw / 2, y, hw, hw * 0.55, 'thatch' if rnd.random() < 0.5 else 'tile'))
    return layer


def town():
    layer = Layer('Layer2', 960, "The town's slope: ocre streets and yards, houses stepping up it in rows among mangoes and palms, a church tower or two, the woods in front.")
    rnd = np.random.default_rng(20131)
    slope = Wave(rnd, 380, ((2, 40), (5, 22), (9, 10)), (10, 40, 3.0), [crowns(rnd, 46, rise=0.3)])
    back = layer.card('ocre', 20132)
    back.ridge(slope, lo=0.04, hi=0.5, fall=110, slope=0.8, spacing=3.0, flat=200, crest=1.0, crest_weight=0.8, width=0.62)
    trees = layer.card('turquesa', 20135)
    for x in scatter(rnd, 18, 220):
        h = rnd.uniform(90, 150)
        trees.feature(x, h * 0.7, L.tree(rnd, x, slope.at(x) + rnd.uniform(40, 200), h, h * rnd.uniform(0.9, 1.3)))
    houses = layer.card('papel', 20133)
    #--- Rows of houses climbing the slope, the higher rows smaller; two towers.
    for row, (dy, n, size) in enumerate(((70, 26, 52), (140, 30, 64), (220, 34, 78))):
        for x in scatter(rnd, n, size * 1.4):
            hw = size * rnd.uniform(0.8, 1.25)
            houses.feature(x, hw * 1.2, L.house(rnd, x - hw / 2, slope.at(x) + dy + rnd.uniform(-10, 10), hw, hw * rnd.uniform(0.5, 0.7), 'flat' if rnd.random() < 0.35 else 'tile'))
    for x in scatter(rnd, 2, 2000):
        houses.feature(x, 60, L.tower(rnd, x - 22, slope.at(x) + 110, 44, 170))
    front = layer.card('turquesa', 20134)
    near = Wave(rnd, 620, ((3, 26), (7, 14)), (10, 40, 3.0), [crowns(rnd, 60, rise=0.42)])
    front.ridge(near, lo=0.0, hi=0.55, fall=90, spacing=3.0, crest=1.1, crest_weight=0.85, width=0.62)
    front.canopy(near, size=20, depth=220, lo=0.08, hi=0.45, density=0.7, width=0.62)
    for x in scatter(rnd, 9, 300):
        h = rnd.uniform(150, 210)
        front.feature(x, h, L.tree(rnd, x, near.at(x) + 20, h, h * rnd.uniform(1.4, 1.8)))
    for x in scatter(rnd, 10, 200):
        h = rnd.uniform(200, 300)
        front.feature(x, h * 0.5, L.coco_palm(rnd, x, near.at(x) + rnd.uniform(10, 30), h, rnd.choice([-1, 1]) * rnd.uniform(0.05, 0.2)))
    return layer


#--- Inside the old church (CHURCH_PLAN.md): shown once he is in, cut at its east wall once he is out. The floor is world y 660.
FADES.update({'LayerIn0': 0.0, 'LayerIn1': 0.16, 'LayerIn2': 0.06})
FLOOR = 660


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def arch(x0, x1, spring, foot, n=16):
    """A round arch's opening from x0 to x1 springing at y spring, down to foot."""
    r = (x1 - x0) / 2
    top = [L.r1([x0 + r - np.cos(t) * r, spring - np.sin(t) * r]) for t in np.linspace(0, np.pi, n)]
    return [[x0, foot]] + top + [[x1, foot]]


def church_dark():
    """The dark at the back of the nave, which does not rise with him: the 'sky' of the inside."""
    layer = Layer('LayerIn0', 768, 'Inside the church: the dark at the back of the nave.')
    layer.card('nightnear', 20201).op({'Op': 'sky', 'Horizon': 768, 'Top': 0.85})
    return layer


def church_wall():
    """The nave's far wall: the arcade into the dark side aisle, high windows over it with moonlight in their broken shutters, the
    lime gone to stone in patches, and the wooden ceiling's tie-beams across the top, some fallen."""
    layer = Layer('LayerIn1', 900, "Inside the church: the far wall, its arcade, high windows in moonlight, the ceiling's tie-beams.")
    rnd = np.random.default_rng(20211)
    wall = layer.card('nightfar', 20212)
    wall.op({'Op': 'hatch', 'Region': box(-200, -10, P + 200, 910), 'Lo': 0.25, 'Hi': 0.55, 'Spacing': 3.2, 'Angle': 88})
    glass = layer.card('moonlit', 20213)
    ink = layer.card('nightnear', 20214)
    step = P / 12
    for k in range(12):
        x = k * step
        #--- The arcade: a pier, the arch into the aisle, the dark beyond it.
        ink.feature(x + step / 2, step / 2, [{'Op': 'form', 'Points': arch(x + 70, x + step - 70, 430, FLOOR + 20), 'Sharp': True, 'Lo': 0.75, 'Hi': 1.0, 'Passes': 4},
                                             {'Op': 'scribble', 'Region': box(x + 90, 470, x + step - 90, FLOOR + 10), 'Density': 0.7}])
        ink.feature(x, 80, [{'Op': 'form', 'Points': box(x - 60, 300, x + 60, FLOOR + 20), 'Sharp': True, 'Lo': 0.2, 'Hi': 0.6, 'Angle': 90},
                            {'Op': 'form', 'Points': box(x - 70, 286, x + 70, 306), 'Sharp': True, 'Lo': 0.25, 'Hi': 0.7}])
        #--- A high window over each arch, moonlit, its shutters hanging or gone.
        cx, w, top, bot = x + step / 2, 110, 110, 260
        glass.feature(cx, w, [{'Op': 'fill', 'Points': arch(cx - w / 2, cx + w / 2, top + w / 2, bot)},
                              {'Op': 'hatch', 'Region': arch(cx - w / 2, cx + w / 2, top + w / 2, bot), 'Lo': 0.05, 'Hi': 0.25, 'Spacing': 3.4}])
        ops = [{'Op': 'outline', 'Points': arch(cx - w / 2, cx + w / 2, top + w / 2, bot), 'Width': 1.8, 'Closed': True}]
        for bx in np.linspace(cx - w / 2 + 18, cx + w / 2 - 18, 4):
            ops.append({'Op': 'tube', 'Spine': [L.r1([bx, top + 24]), L.r1([bx, bot])], 'Width': 6, 'Style': 'groove', 'Ribs': 0.5, 'Hi': 0.6})
        if rnd.random() < 0.6:
            sx = cx + w / 2 + 4
            ops.append({'Op': 'form', 'Points': [[sx, top + 40], [sx + 40, top + 56], [sx + 36, bot + 30], [sx, bot]], 'Sharp': True, 'Lo': 0.3, 'Hi': 0.8, 'Angle': 80})
        ink.feature(cx, w, ops)
        layer.glows.append((cx, (top + bot) / 2, 120, (196, 206, 230), 0.22))
    #--- Patches where the lime has fallen to the rubble stone.
    for x in scatter(rnd, 14, 260):
        y = rnd.uniform(330, 600)
        rim = [L.r1([x + np.cos(t) * rnd.uniform(40, 70), y + np.sin(t) * rnd.uniform(24, 40)]) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
        ink.feature(x, 80, [{'Op': 'courses', 'Points': rim, 'Course': 10, 'Block': 26, 'Weight': 0.45}])
    #--- The ceiling: a wall-plate along the top, tie-beams in pairs across, a few fallen and hanging.
    ink.op({'Op': 'tube', 'Spine': [[-200, 96], [P + 200, 96]], 'Width': 16, 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.7})
    for k in range(40):
        x = k * P / 40
        if rnd.random() < 0.15:
            continue
        ink.feature(x, 60, [{'Op': 'tube', 'Spine': [L.r1([x - 10, 92]), L.r1([x - 10, -20])], 'Width': 10, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.6},
                            {'Op': 'tube', 'Spine': [L.r1([x + 10, 92]), L.r1([x + 10, -20])], 'Width': 10, 'Style': 'groove', 'Ribs': 0.4, 'Hi': 0.6}])
    for x in scatter(rnd, 3, 1200):
        ink.feature(x, 200, [{'Op': 'tube', 'Spine': [L.r1([x - 160, 40]), L.r1([x + 160, 260])], 'Width': 14, 'Style': 'groove', 'Ribs': 0.35, 'Cap2': 'fray', 'Hi': 0.6}])
    return layer


def church_near():
    """Nearer, in silhouette: the near arcade's piers, webs hung from them, beams fallen against them, benches along the floor,
    old ropes hanging out of the dark."""
    layer = Layer('LayerIn2', 900, 'Inside the church: piers, webs hung between them, fallen beams, benches, in silhouette.')
    rnd = np.random.default_rng(20221)
    card = layer.card('nightnear', 20222)
    silk = layer.card('moonlit', 20223)
    for x in scatter(rnd, 7, 640):
        card.feature(x, 90, [{'Op': 'form', 'Points': box(x - 46, -40, x + 46, FLOOR + 40), 'Sharp': True, 'Lo': 0.4, 'Hi': 0.85, 'Angle': 90},
                             {'Op': 'form', 'Points': box(x - 56, FLOOR - 40, x + 56, FLOOR + 40), 'Sharp': True, 'Lo': 0.4, 'Hi': 0.9}])
        #--- A web from this pier's side, threads in a fan and rings across them.
        side = 1 if rnd.random() < 0.5 else -1
        ax, ay = x + side * 46, rnd.uniform(120, 300)
        ops = []
        for t in np.linspace(0.2, 1.3, 7):
            ex, ey = ax + side * np.cos(t) * 220, ay + np.sin(t) * 220
            ops.append({'Op': 'fill', 'Points': [L.r1([ax, ay - 1]), L.r1([ex, ey - 1]), L.r1([ex, ey + 1]), L.r1([ax, ay + 1])]})
        for r in (60, 100, 140, 180):
            pts = [[ax + side * np.cos(t) * r, ay + np.sin(t) * r] for t in np.linspace(0.2, 1.3, 7)]
            for a, b in zip(pts, pts[1:]):
                ops.append({'Op': 'fill', 'Points': [L.r1([a[0], a[1] - 0.8]), L.r1([b[0], b[1] - 0.8]), L.r1([b[0], b[1] + 0.8]), L.r1([a[0], a[1] + 0.8])]})
        silk.feature(ax + side * 110, 240, ops)
    for x in scatter(rnd, 10, 300):
        w = rnd.uniform(200, 320)
        y = FLOOR - rnd.uniform(40, 70)
        card.feature(x, w, [{'Op': 'form', 'Points': box(x - w / 2, y, x + w / 2, y + 12), 'Sharp': True, 'Lo': 0.4, 'Hi': 0.9},
                            {'Op': 'form', 'Points': box(x - w / 2 + 14, y + 12, x - w / 2 + 24, FLOOR + 30), 'Sharp': True, 'Lo': 0.4, 'Hi': 0.9},
                            {'Op': 'form', 'Points': box(x + w / 2 - 24, y + 12, x + w / 2 - 14, FLOOR + 30), 'Sharp': True, 'Lo': 0.4, 'Hi': 0.9}])
    for x in scatter(rnd, 3, 1400):
        card.feature(x, 260, [{'Op': 'tube', 'Spine': [L.r1([x - 240, FLOOR + 20]), L.r1([x + 60, 120])], 'Width': 26, 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.6}])
    for x in scatter(rnd, 4, 1000):
        card.feature(x, 20, [{'Op': 'outline', 'Points': [L.r1([x, -40]), L.r1([x + rnd.uniform(-8, 8), rnd.uniform(380, 520)])], 'Width': 2.0}])
    return layer


def layers():
    return [sky(), mornes(), town(), church_dark(), church_wall(), church_near()]
