"""L7's backdrop, el cañaveral on the plains toward the Cauto (folder 0013; 0012 is left for L4): a high day sky, the far mountains
in two blue-grey ranges, the only high ground in sight; the flat plain of cane fields in bands with guardarrayas of royal palms, a
casa de tabaco and an ingenio's chimney far off; and the near cane. COUNTRYSIDE_PLAN.md. Drawn by backdrop.py:
    py tools/ballpen/backdrop.py L7
"""
import numpy as np

from backdrop import Layer, Wave, P, peak, crowns, scatter, sky_card
import landscape as L
from countryside import boxd, leaf, stalk

FOLDER = '0013'
FADES = {'LayerCane': 0.0, 'Layer0': 0.22, 'Layer1': 0.10, 'Layer2': 0.04}


def chimney(rnd, x, y, h):
    """An ingenio far off: its brick chimney tapering up, a band near the top, and the low long sheds of the batey at its foot."""
    w0, w1 = h * 0.09, h * 0.055
    ops = [{'Op': 'form', 'Points': [L.r1([x - w0 / 2, y + 2]), L.r1([x - w1 / 2, y - h]), L.r1([x + w1 / 2, y - h]), L.r1([x + w0 / 2, y + 2])],
            'Sharp': True, 'Fine': True, 'Lo': 0.12, 'Hi': 0.6, 'Width': 0.9},
           {'Op': 'form', 'Points': [L.r1([x - w1 * 0.7, y - h]), L.r1([x - w1 * 0.7, y - h - h * 0.04]), L.r1([x + w1 * 0.7, y - h - h * 0.04]), L.r1([x + w1 * 0.7, y - h])],
            'Sharp': True, 'Lo': 0.4, 'Hi': 0.9, 'Width': 0.8}]
    for k, (dx, sw, sh) in enumerate(((-h * 0.6, h * 0.5, h * 0.16), (h * 0.08, h * 0.7, h * 0.2))):
        ops += L.house(rnd, x + dx, y, sw, sh, 'tile')
    return ops


def plain_band(card, rnd, base, swell, hi, grain_h):
    """A band of cane on the flat: a near-level line, its crest the cane's leaves, combed in tall strokes."""
    w = Wave(rnd, base, ((2, swell), (5, swell * 0.6)), (8, 60, 1.2))
    card.ridge(w, lo=0.06, hi=hi, fall=50, slope=1.2, spacing=2.6, flat=120, crest=1.1, crest_weight=0.85, width=0.6, angle=86)
    card.grass(w, spacing=[8, 16], clump=[5, 10], height=grain_h, lean=0.35)
    return w


def sky():
    layer = Layer('Layer0', 768, 'The plains toward the Cauto: a high day sky with its clouds, the far mountains in two ranges, the flat at their foot.')
    #--- On the flat the horizon lies near his eye, low in the view; the mountains and the plain sit down to it.
    sky_card(layer, 50111, horizon=480, top=0.24, wisps=(370, 430))
    rnd = np.random.default_rng(50112)
    far = layer.card('papel', 50113)
    a = Wave(rnd, 388, ((1, 24), (2, 20), (5, 14)), (6, 70, 6.0), [peak(x, rnd.uniform(60, 110), rnd.uniform(380, 620)) for x in scatter(rnd, 4, 1100)])
    far.ridge(a, lo=0.08, hi=0.55, fall=80, spacing=3.0, crest=0.9, crest_weight=0.75, width=0.6)
    near = layer.card('gris', 50114)
    b = Wave(rnd, 440, ((1, 18), (3, 20), (7, 10)), (9, 70, 4.0), [peak(x, rnd.uniform(30, 60), rnd.uniform(240, 420)) for x in scatter(rnd, 5, 800)])
    near.ridge(b, lo=0.06, hi=0.58, fall=70, spacing=2.9, crest=1.0, crest_weight=0.85, width=0.62)
    near.canopy(b, size=5, depth=90, lo=0.06, hi=0.32, density=0.4, width=0.55)
    #--- The flat at the mountains' foot, a line of woods along it.
    flat = layer.card('turquesa', 50115)
    c = Wave(rnd, 488, ((2, 3), (6, 2)), (8, 50, 0.8), [crowns(rnd, 5, rise=0.3)])
    flat.ridge(c, lo=0.04, hi=0.45, fall=50, slope=1.0, spacing=2.9, crest=1.0, crest_weight=0.8, width=0.6)
    flat.canopy(c, size=4, depth=60, lo=0.06, hi=0.3, density=0.5, width=0.55)
    return layer


def plain():
    layer = Layer('Layer1', 960, 'The plain of cane: fields in bands, guardarrayas of royal palms, a casa de tabaco and an ingenio chimney far off.')
    rnd = np.random.default_rng(50121)
    for i, (base, hi, gh, palms, ph) in enumerate(((504, 0.4, [5, 10], 26, (50, 76)), (540, 0.46, [8, 14], 20, (76, 110)), (590, 0.5, [11, 20], 14, (104, 150)))):
        card = layer.card('turquesa', 50122 + i * 10)
        w = plain_band(card, rnd, base, 4 + i * 2, hi, gh)
        #--- A guardarraya's palms in a row, evenly, as they are planted; then a few standing alone.
        x0 = rnd.uniform(0, P)
        step = rnd.uniform(70, 110) * (1 + i * 0.4)
        for k in range(palms):
            x = (x0 + k * step) % P
            h = rnd.uniform(*ph)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(2, 8), h, rnd.uniform(-0.03, 0.03)))
        for x in scatter(rnd, 4, 600):
            h = rnd.uniform(*ph)
            card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + 4, h, rnd.uniform(-0.05, 0.05)))
        if i == 0:
            buildings = layer.card('papel', 50141)
            x = P * 0.31
            buildings.feature(x, 160, chimney(rnd, x, w.at(x) + 2, 120))
        if i == 1:
            houses = layer.card('papel', 50151)
            for x in scatter(rnd, 3, 1400):
                hw = rnd.uniform(34, 50)
                houses.feature(x, hw * 1.4, L.house(rnd, x - hw / 2, w.at(x) + 3, hw, hw * 0.9, 'thatch'))
    return layer


def near():
    layer = Layer('Layer2', 960, 'The near cane: its field edge in tall combed strokes, royal palms big over it, a bohío or two.')
    rnd = np.random.default_rng(50131)
    card = layer.card('turquesa', 50132)
    w = plain_band(card, rnd, 636, 10, 0.55, [22, 40])
    for x in scatter(rnd, 9, 420):
        h = rnd.uniform(200, 280)
        card.feature(x, h * 0.4, L.royal_palm(rnd, x, w.at(x) + rnd.uniform(6, 14), h, rnd.uniform(-0.05, 0.05)))
    houses = layer.card('papel', 50133)
    for x in scatter(rnd, 2, 2200):
        hw = rnd.uniform(60, 80)
        houses.feature(x, hw * 1.4, L.house(rnd, x - hw / 2, w.at(x) + 4, hw, hw * 0.8, 'thatch'))
    return layer


#--- Inside the ingenio (INGENIO_PLAN.md): shown once he is in, hidden once he is out. The floor of the halls is world y 690.
FADES.update({'LayerIn0': 0.0, 'LayerIn1': 0.18, 'LayerIn2': 0.06})
FLOOR = 690


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def hall_dark():
    """The dark at the back of the halls, which does not rise with him: the 'sky' of the inside."""
    layer = Layer('LayerIn0', 768, 'Inside the ingenio: the dark at the back of the halls.')
    layer.card('nightnear', 51101).op({'Op': 'sky', 'Horizon': 768, 'Top': 0.8})
    return layer


def hall_wall():
    """The far wall of the halls: tall windows in iron frames, panes broken, light coming through; iron columns, the roof trusses."""
    layer = Layer('LayerIn1', 900, 'Inside the ingenio: the far wall, its tall gridded windows, iron columns, the trusses overhead.')
    rnd = np.random.default_rng(51111)
    wall = layer.card('nightfar', 51112)
    wall.ridge(Wave(rnd, -40, ((1, 0),), (2, 3, 0.1)), lo=0.25, hi=0.6, fall=900, slope=0.5, spacing=3.0, crest=0.0, crest_weight=0.0, width=0.5, angle=88)
    glass = layer.card('papel', 51113)
    frames = layer.card('nightnear', 51114)
    step = P / 12
    for k in range(12):
        x = k * step + step / 2
        w, top, bot = 150, 180, 470
        glass.feature(x, w, [{'Op': 'fill', 'Points': boxd(x - w / 2, top, x + w / 2, bot)},
                             {'Op': 'hatch', 'Region': box(x - w / 2, top, x + w / 2, bot), 'Lo': 0.1, 'Hi': 0.35, 'Spacing': 3.4}])
        ops = []
        for gx in np.linspace(x - w / 2, x + w / 2, 6):
            ops.append({'Op': 'outline', 'Points': [L.r1([gx, top]), L.r1([gx, bot])], 'Width': 1.6})
        for gy in np.linspace(top, bot, 7):
            ops.append({'Op': 'outline', 'Points': [L.r1([x - w / 2, gy]), L.r1([x + w / 2, gy])], 'Width': 1.6})
        #--- Panes gone dark with soot, a few, never the same ones.
        for _ in range(int(rnd.integers(3, 7))):
            i, j = int(rnd.integers(0, 5)), int(rnd.integers(0, 6))
            px0, py0 = x - w / 2 + i * w / 5, top + j * (bot - top) / 6
            ops.append({'Op': 'hatch', 'Region': box(px0 + 2, py0 + 2, px0 + w / 5 - 2, py0 + (bot - top) / 6 - 2), 'Lo': 0.6, 'Hi': 0.95, 'Spacing': 2.2})
        frames.feature(x, w, ops)
        layer.glows.append((x, (top + bot) / 2, 110, (200, 210, 214), 0.1))
        #--- An iron column between each pair, on its base, up into the trusses.
        cx = x + step / 2
        frames.feature(cx, 30, [{'Op': 'tube', 'Spine': [L.r1([cx, FLOOR + 10]), L.r1([cx, 60])], 'Width': 18, 'Style': 'groove', 'Ribs': 0.35, 'Hi': 0.6},
                                {'Op': 'form', 'Points': box(cx - 18, FLOOR - 30, cx + 18, FLOOR + 10), 'Sharp': True, 'Lo': 0.3, 'Hi': 0.8}])
    #--- The trusses: a bottom chord along the top of the view, struts in a zigzag up to the dark.
    trusses = []
    for k in range(48):
        x = k * P / 48
        trusses.append({'Op': 'tube', 'Spine': [L.r1([x, 130]), L.r1([x + P / 96, 20])], 'Width': 7, 'Ribs': 0.5})
        trusses.append({'Op': 'tube', 'Spine': [L.r1([x + P / 96, 20]), L.r1([x + P / 48, 130])], 'Width': 7, 'Ribs': 0.5})
    frames.op({'Op': 'tube', 'Spine': [[-200, 132], [P + 200, 132]], 'Width': 12, 'Style': 'groove', 'Ribs': 0.3, 'Hi': 0.7})
    for t in trusses:
        frames.feature(t['Spine'][0][0], P / 48, [t])
    return layer


def hall_machines():
    """Nearer, the machines along the halls in silhouette: boilers on their brick settings, pipes up into the dark, a line shaft and
    its belts, a lamp hung over each."""
    layer = Layer('LayerIn2', 900, 'Inside the ingenio: boilers, pipes, a line shaft and its belts, in silhouette.')
    rnd = np.random.default_rng(51121)
    card = layer.card('nightnear', 51122)
    card.op({'Op': 'tube', 'Spine': [[-200, 250], [P + 200, 250]], 'Width': 14, 'Style': 'groove', 'Ribs': 0.25, 'Hi': 0.5})
    for x in scatter(rnd, 5, 900):
        w = rnd.uniform(420, 560)
        y0 = FLOOR - 230
        ops = [{'Op': 'form', 'Points': box(x - w / 2 - 20, FLOOR - 80, x + w / 2 + 20, FLOOR + 20), 'Sharp': True, 'Lo': 0.3, 'Hi': 0.8},
               {'Op': 'courses', 'Points': box(x - w / 2 - 20, FLOOR - 80, x + w / 2 + 20, FLOOR + 20), 'Course': 14, 'Block': 40, 'Weight': 0.5}]
        a = np.linspace(-np.pi / 2, np.pi / 2, 12)
        shell = [L.r1([x - w / 2 + 40 - np.cos(t) * 40, y0 + 75 + np.sin(t) * 75]) for t in a[::-1]] + \
                [L.r1([x + w / 2 - 40 + np.cos(t) * 40, y0 + 75 + np.sin(t) * 75]) for t in a]
        ops.append({'Op': 'form', 'Points': shell, 'Lo': 0.2, 'Hi': 0.85, 'Along': [[x - w / 2, y0 + 75], [x + w / 2, y0 + 75]]})
        for rx in np.linspace(x - w / 2 + 50, x + w / 2 - 50, 5):
            ops.append({'Op': 'rivets', 'Path': [L.r1([rx, y0 + 6]), L.r1([rx, y0 + 144])], 'Spacing': 12, 'R': 1.3})
        px = x + rnd.uniform(-w / 4, w / 4)
        ops.append({'Op': 'tube', 'Spine': [L.r1([px, y0 + 4]), L.r1([px, 260]), L.r1([px + 40, 200]), L.r1([px + 40, -40])], 'Width': 22, 'Style': 'groove',
                    'Bands': [0.3, 0.7], 'Hi': 0.6})
        ops.append({'Op': 'port', 'At': L.r1([x - w / 2 + 40, y0 + 75]), 'R': 22, 'Ribbed': True})
        card.feature(x, w / 2 + 60, ops)
    #--- Belts down off the line shaft to pulleys low in the halls, and lamps hung between.
    for x in scatter(rnd, 9, 400):
        card.feature(x, 60, [{'Op': 'port', 'At': L.r1([x, 250]), 'R': 26, 'Ribbed': True},
                             {'Op': 'outline', 'Points': [L.r1([x - 24, 252]), L.r1([x - 30, 560])], 'Width': 2.2},
                             {'Op': 'outline', 'Points': [L.r1([x + 24, 252]), L.r1([x + 30, 560])], 'Width': 2.2},
                             {'Op': 'ball', 'At': L.r1([x, 572]), 'R': 30}])
    for x in scatter(rnd, 8, 500):
        card.feature(x, 40, [{'Op': 'outline', 'Points': [L.r1([x, -20]), L.r1([x, 330])], 'Width': 1.2},
                             {'Op': 'form', 'Points': [L.r1([x - 30, 352]), L.r1([x - 6, 330]), L.r1([x + 6, 330]), L.r1([x + 30, 352])], 'Sharp': True, 'Lo': 0.4, 'Hi': 0.9}])
        layer.glows.append((x, 362, 120, (255, 214, 150), 0.55))
    return layer


def cane_tops():
    """The foreground (Fabio, 2026-12-23, in place of the grass every chapter shares): the tops of cane growing below the frame, in low
    clumps far apart and never alike, one stalk or six, some leaning over, a dry one among them, a guin in flower now and then; bare
    between. Four tiles that repeat, drawn on under the frame by Below as the grass was."""
    H = 190
    below = 90
    layer = Layer('LayerCane', H + below, 'The tops of the cane in front, low at the foot of the frame, in clumps far apart.', 4, below)
    foot = H + below + 10
    dry, stalks, green, plumes = layer.card('umber', 50171), layer.card('ocre', 50172), layer.card('turquesa', 50173), layer.card('papel', 50174)
    rnd = np.random.default_rng(50175)
    x, k = rnd.uniform(60, 200), 0
    while x < P - 160:
        #--- Mostly two or three; now and then one alone, or a stand of six. Low ones only show their leaves' ends.
        n = int(rnd.choice([1, 2, 3, 4, 6], p=[0.36, 0.24, 0.16, 0.12, 0.12]))
        tall = rnd.uniform(8, 100) if n < 5 else rnd.uniform(80, 125)
        for i in range(n):
            sx = x + rnd.normal(0, 10 + n * 9)
            h = below + max(12.0, tall * rnd.uniform(0.55, 1.15))
            lean = rnd.normal(0, 16) + (sx - x) * 0.3
            spine, tube = stalk(rnd, sx, foot, h, lean, width=float(rnd.uniform(8, 11)))
            stalks.feature(sx, 60, [tube])
            a, b = np.asarray(spine[0], float), np.asarray(spine[2], float)
            for j in range(int(rnd.integers(3, 9))):
                t = rnd.uniform(0.72, 1.0)
                side = 1 if (j + i) % 2 else -1
                green.feature(sx, 260, [leaf(rnd, L.r1(a + (b - a) * t), side, rnd.uniform(60, 200), rnd.uniform(6, 14), up=(-6, 66), bend=(20, 130))])
            if rnd.random() < 0.55:
                t = rnd.uniform(0.55, 0.85)
                dry.feature(sx, 160, [leaf(rnd, L.r1(a + (b - a) * t), 1 if rnd.random() < 0.5 else -1, rnd.uniform(60, 110), rnd.uniform(8, 12), dead=True)])
            if i == 0 and k % 6 == 3:
                tip = b + np.array([rnd.normal(0, 5), -52.0])
                stalks.feature(sx, 40, [{'Op': 'tube', 'Spine': [L.r1(b), L.r1(tip)], 'Width': [4, 2.5], 'Ribs': 0}])
                for q in range(12):
                    s = tip + np.array([0, q * 4.5])
                    e = s + np.array([(q - 5.5) * 3.0 + rnd.normal(0, 5), -rnd.uniform(26, 44)])
                    m = (s + e) / 2 + np.array([rnd.normal(0, 3), 0])
                    plumes.feature(sx, 60, [{'Op': 'form', 'Points': [L.r1(s), L.r1(m + [2, 0]), L.r1(e), L.r1(m - [2, 0])], 'Along': [L.r1(s), L.r1(e)], 'Lo': 0.02, 'Hi': 0.3, 'Width': 0.8}])
        #--- The gaps are uneven on purpose: some clumps nearly touch, some leave most of a screen bare.
        x += 130 + n * 30 + rnd.gamma(1.3, 330)
        k += 1
    return layer


def layers():
    return [sky(), plain(), near(), cane_tops(), hall_dark(), hall_wall(), hall_machines()]
