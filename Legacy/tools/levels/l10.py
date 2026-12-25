"""Builds L10, Baraguá y el Cauto (CHAPTERS_PLAN.md "L10, Baraguá y el Cauto"; DIARIO.md, 7 to 9 May 1895), played as Martí, in hard
rain. Writes PMGuanabo2x4/Content/Levels/L10.json whole and the ground's plans art/ballpen/plans/L10_sabana.json, L10_cauto.json and
L10_baragua.json.
Was a placeholder of L3's ground in chapters.py; authored 2026-12-08 around the mud hole (Fabio: "add terrain before and after the
cistern ... Mangoes of Baraguá ... in the back, in the player plane too ... pick up some mangoes at some point to make a furious pig
distracted").

West to east, in the game's x:
- 0-4800 the Sabana de Bio, "concha verde, con el monte en torno, y palmeras en él", the telegraph poles marching across it (four
  drawings, the wire strung pin to pin, cut at the hole), oxen at the column's tail.
- 4800-6400 the mud hole, the cistern beat (tools/levels/rain_holes.py, art tools/ballpen/rainholes.py): he drops in, the rain fills it,
  afloat he takes the broken telegraph wire and climbs out east. Untouched, moved here whole (rainholes.MUD_DX).
- 6400-8000 the sabana on, the line of poles going on east.
- 8000-11200 the loma de la Risueña, "de suelo rojo y pedregal, combada como un huevo": up its red hump, and down its slick east side
  sitting, the mud taking him (a Chute).
- 11200-12800 the plain at the loma's foot, the rest of the 7 May walk.
- 12800-17600 Hato del Medio, Quintín Bandera's camp: two fogones with the men seated on cajones round them, hides on frames, the
  rancho with the hammock and the drum at its head (captioned), the rifles stacked, horses; past it Guillermo Moncada's hidden grave under a ceiba. Bandera himself waits for his own sheet.
- 17600-24000 the road of 9 May, a day's march from the camp: the hato's potrero, oxen, a long rise and its fall; from the crest the
  mangoes far ahead, in the backdrop's LayerMangoes and small far behind his line, nearer as he comes.
- 24000-28800 Baraguá: mangoes behind and on his line, fallen fruit under them to take up; los mangos, two trunks with one crown, walked
  under; then a sitio where a black boar tied to a stake under a mango charges anyone inside its rope's reach. A mango thrown in its
  reach takes it off him (Pig.cs): it trots to it and eats, and he walks by. Or he jumps it as it comes, or takes the butt and tries again.
- 28800-33600 the sudden drop to the Cauto: Gómez at the edge says the epigraph, he goes down the torn barranca and wades into the
  turbid river, lies down on the yaguas at its foot, and the chapter ends on "Dormimos, apiñados, entre cortinas de lluvia." The crossing, the forest of the great
  list and La Jatía (10 to 12 May) are not built.
Art: tools/ballpen/baragua.py (BP1519-BP1526, poles and Risueña stones BP1575-BP1582, wires from BP1583), the ground from BP1530 (from
BP1590 past 25600, plan L10_baragua), the backdrop 0020 by tools/ballpen/backdrop_l10.py. Run:
    py tools/levels/l10.py
    py tools/ballpen/build.py <the ground pieces it prints> --register
"""
import json
import os
import random
import sys

import numpy as np

import kit
import plane
import rain_holes

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import baragua as art
import rainholes as R

W = 1600
HOLE = (4800, 6400)
END = 33600
#--- The ground west of the hole and east of it, each its own plan; the hole is its own picture between them. The east plan stops at
#--- 25600, where it stopped before the road to Baraguá was added; the ground past it is a third plan, numbered after the wires.
WEST, EAST, FAR_EAST = (0, 3), (HOLE[1], 12), (25600, (END - 25600) // W)
N_WEST, N_EAST, N_FAR_EAST = 1530, 1539, 1590
PLAN_WEST, PLAN_EAST, PLAN_FAR_EAST = kit.plan('L10_sabana'), kit.plan('L10_cauto'), kit.plan('L10_baragua')
FOLDER = '0020'
CARRIES = ['backpack', 'revolver', 'rope', 'lantern', 'compass']
GOMEZ = 'SS004GOMEZ'
BAY, BLACK, WHITE = 'BP942HORSE', 'BP943HORSEB', 'BP944HORSEW'

#--- The stretches.
SABANA = (0, HOLE[0])
RISUENA = (8000, 11200)
CHUTE = (9900, 10900)
#--- The diary puts the Risueña and Hato del Medio on 7 May, the camp's day on the 8th, Baraguá and the Cauto on the 9th: a walk from the
#--- loma's foot to the camp, and a day's road from the camp to the mangoes (Fabio, 2026-12-08: the three were two screens apart).
FOOT = (11200, 12800)
CAMP = (12800, 17600)
RANCHO_X = 14600
GRAVE_X = 16800
ROAD = (17600, 24000)
BARAGUA = (24000, 28800)
MANGOS_X = 25200
#--- The sitio: the boar's stake and the rope's length, the fallen mangoes west of it.
STAKE_X, ROPE = 27500, 280
FALLEN = (25950, 26120, 26560, 26740)
#--- The Cauto: the edge, Gómez at it, the yaguas at the barranca's foot where he lies down and the chapter ends (2026-12-14), the river.
EDGE_X = 30400
GOMEZ_X = 30250
YAGUAS_X = 31700
RIVER = (32100, END)
RIVER_Y = 900

#--- The walk line through these points (x, y), eased by a monotone cubic. It meets the hole's own line (y 544) at both its ends.
CONTROL = [(0, 560), (900, 548), (1800, 568), (2700, 542), (3600, 556), (4400, 546), (HOLE[0], 544),
           (HOLE[1], 544), (6800, 547), (7400, 556), (8000, 540), (8500, 510), (9000, 420), (9600, 332), (9900, 340), (10200, 400),
           (10500, 486), (10800, 548), (11200, 556), (12000, 552), (12800, 548), (14400, 548), (16000, 560), (17600, 550),
           (18600, 556), (19600, 532), (20600, 494), (21400, 480), (22200, 498), (23100, 536), (24000, 550),
           (25600, 540), (27200, 552), (28800, 544), (29600, 540), (EDGE_X, 536), (30700, 604), (31000, 716), (31300, 818), (31600, 878),
           (32100, 890), (32700, 960), (END, 990)]

STRETCHES = [(0, 'the Sabana de Bio'), (HOLE[1], 'the sabana past the mud hole'), (RISUENA[0], 'the loma de la Risueña'),
             (FOOT[0], 'the plain at the loma\'s foot'), (CAMP[0], 'Hato del Medio, Quintín Bandera\'s camp'),
             (ROAD[0], 'the road to Baraguá, 9 May'), (BARAGUA[0], 'the mangoes of Baraguá and the sitio'),
             (BARAGUA[1], 'the sudden drop to the Cauto')]


def _pchip():
    xs = np.array([p[0] for p in CONTROL], float)
    ys = np.array([p[1] for p in CONTROL], float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = d[0], d[-1]
    return xs, ys, h, m


XS, YS, H, M = _pchip()


def line_y(x):
    i = int(np.clip(np.searchsorted(XS, x, side='right') - 1, 0, len(XS) - 2))
    t = (x - XS[i]) / H[i]
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return float(h00 * YS[i] + h10 * H[i] * M[i] + h01 * YS[i + 1] + h11 * H[i] * M[i + 1])


def stretch(x):
    return [name for x0, name in STRETCHES if x0 <= x][-1]


PLANE = plane.Plane([(0, plane.FAR, plane.NEAR), (END, plane.FAR, plane.NEAR)])


def ramp(x, a, b, c, d):
    """0 before a, rising to 1 by b, 1 to c, falling to 0 by d; eased."""
    def ease(t):
        t = min(1.0, max(0.0, t))
        return t * t * (3 - 2 * t)
    return ease((x - a) / (b - a)) * (1.0 - ease((x - c) / (d - c)))


#--- How each stretch's tread colours give way to the next's, in world x (Fabio, 2026-12-08: no abrupt change of texture in his plane).
RED_TREAD = (RISUENA[0] - 200, RISUENA[0] + 500, RISUENA[1] - 500, RISUENA[1] + 200)
CAMP_TREAD = (CAMP[0] - 700, CAMP[0] + 300, CAMP[1] - 1000, CAMP[1] - 200)
BANK_TREAD = (EDGE_X - 600, EDGE_X + 200, END + 1000, END + 2000)


def tread_paper(x0):
    """The sabana's wet greens; the Risueña's red mud; the camp's earth trodden bare; the barranca's torn red-brown earth; each worked
    into the next over several hundred px. Each stop is drawn for its place in the world (kit.at), so two pieces agree past their join."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'tread')
        red, bare, bank = ramp(wx, *RED_TREAD), ramp(wx, *CAMP_TREAD), ramp(wx, *BANK_TREAD)
        green = max(0.0, 1.0 - red - bare - bank)
        mix = {}
        for weight, part in ((red, [['brickcut', 1.0], [('coral', 'umber')[int(rnd.integers(2))], float(rnd.uniform(0.3, 0.9))]]),
                             (bare, [['umber', 1.0], ['brown', float(rnd.uniform(0.3, 0.9))]]),
                             (bank, [['brickcut', 1.0], ['brown', float(rnd.uniform(0.5, 1.2))]]),
                             (green, [['verde', 1.0], [('leaf', 'moss', 'olive')[int(rnd.integers(3))], float(rnd.uniform(0.4, 1.2))]])):
            for ink, w in part:
                mix[ink] = mix.get(ink, 0.0) + weight * w
        mix = [[i, w] for i, w in mix.items() if w > 0.01]
        #--- Toward the mud hole the grass is trodden into the wet mud its own top face is on (rainholes.plane_mud, since 2026-12-10: the pale
        #--- papel it turned to before met the green in a hard line), all of it mud over the hole, so the ground runs into it without a seam.
        near = 0.0 if HOLE[0] <= wx <= HOLE[1] else min(abs(wx - HOLE[0]), abs(wx - HOLE[1]))
        if near < 600:
            t = 1.0 - near / 600.0
            t = t * t * (3 - 2 * t)
            mud = rain_holes.R.plane_mud(wx)
            total, sink = sum(w for _, w in mix), sum(w for _, w in mud)
            mix = [[i, w * (1.0 - t) / total] for i, w in mix] + [[i, w * t / sink] for i, w in mud]
            merged = {}
            for i, w in mix:
                merged[i] = merged.get(i, 0.0) + w
            mix = [[i, w] for i, w in merged.items() if w > 0.005]
        stops.append([x, [[i, round(w, 2)] for i, w in mix]])
    return stops


def path_paper(x0):
    """The trodden path's wet mud, darker than the face it runs through: brown in the grass, red-brown on the loma, at the camp and the
    barranca; drawn for its place, as tread_paper's."""
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'path')
        red, bare, bank = ramp(wx, *RED_TREAD), ramp(wx, *CAMP_TREAD), ramp(wx, *BANK_TREAD)
        green = max(0.0, 1.0 - red - bare - bank)
        mix = {}
        for weight, part in ((red, [['brickcut', 1.0], ['brown', float(rnd.uniform(0.6, 1.0))]]), (bare, [['brown', 1.0], ['umber', float(rnd.uniform(0.2, 0.5))]]),
                             (bank, [['brown', 1.0], ['brickcut', float(rnd.uniform(0.3, 0.6))]]),
                             (green, [['brown', 1.0], ['olive', float(rnd.uniform(0.7, 1.1))], ['nave', float(rnd.uniform(0.2, 0.5))]])):
            for ink, w in part:
                mix[ink] = mix.get(ink, 0.0) + weight * w
        stops.append([x, [[i, round(w, 2)] for i, w in mix.items() if w > 0.01]])
    return stops


#--- The plane in relief (tools/ballpen/relief.py; Fabio, 2026-12-08: "make it look like a 3d thing ... with a super irregular shape, like
#--- they do it in Trine 2"): its edges calm at the mud hole, whose own picture meets the plain plane, and at the camp, where the hides,
#--- the men and the horses stand at the far edge.
RELIEF = dict(Seed=1895, Far=56, Near=48, Lobe=90, Path=[16, 12], Tufts=60, TuftHeight=44, RimHeight=46, Stones=3, Puddles=2.2, Roots=6, BankStones=3, Prints=40,
              Calm=[dict(From=HOLE[0], To=HOLE[1], Edges=0.0, Path=0.0), dict(From=13300, To=17100, Edges=0.15)])


def earth(mid):
    """The card a piece of earth is printed on, by its middle: the loma's and the barranca's red, the rest umber."""
    return 'brickcut' if RISUENA[0] <= mid <= RISUENA[1] or mid >= EDGE_X else 'umber'


def write_plan(path, x_at, count, n, stems):
    pieces = []
    for k in range(count):
        x0 = x_at + k * W
        mid = x0 + W / 2
        red = earth(mid) == 'brickcut'
        bare = red or CAMP[0] + 800 <= mid <= CAMP[1] - 800
        piece = dict(Stem=f'{stems}{chr(65 + k)}', Word='EARTH', Id=f'the cauto ground {x0}', Note=f'L10, Baraguá y el Cauto: {stretch(mid)}.',
                     Line=[[x, round(line_y(x0 + x))] for x in range(0, W + 1, 100)], Paper=earth(mid),
                     Tread={'Paper': 'verde', 'PaperStops': tread_paper(x0)}, Ground={'Roots': 2, 'Hints': ['conduit', 'seam', 'port', 'track']},
                     Path={'Paper': 'brown', 'PaperStops': path_paper(x0)}, **({'Grass': False} if bare else {}))
        #--- The earth turns to the next piece's over this one's last 600 px, so no seam shows where the loma's red starts or ends.
        after = earth(mid + W)
        if after != piece['Paper'] and x0 + W < END:
            piece.update(PaperTo=after, PaperAcross=[W - 600, W])
        #--- Where the view sinks (into the mud hole either side of it, over the barranca and the river) the earth reaches further down.
        if x0 + W >= EDGE_X or HOLE[0] - 2 * W <= x0 < HOLE[1] + 2 * W:
            piece['Bottom'] = 1500
        pieces.append(piece)
    plan = PLANE.deepen(dict(X=x_at, N=n, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=10), Relief=RELIEF, Pieces=pieces))
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')


def write_plans():
    write_plan(PLAN_WEST, WEST[0], WEST[1], N_WEST, 'SB')
    write_plan(PLAN_EAST, EAST[0], EAST[1], N_EAST, 'CT')
    write_plan(PLAN_FAR_EAST, FAR_EAST[0], FAR_EAST[1], N_FAR_EAST, 'BG')
    steep = max(abs(line_y(x + 20) - line_y(x)) / 20 for x in range(0, END - 20, 20) if not HOLE[0] <= x < HOLE[1])
    print(f'  steepest pitch {steep:.2f}')


#--- Horses, as L8 and L9 lay them: each its own distance back on the plane.
BACKS = random.Random(10).sample(range(8, plane.FAR - 5), plane.FAR - 13)


def horses(id_, spec, startle, roam):
    out = []
    for k, (x, coat) in enumerate(spec):
        back = BACKS.pop()
        out.append(kit.creature(f'{id_} {k}', 'Animal', x, round(line_y(x) - back), coat + 'BODY', Back=back,
                                Startle=startle + (k * 50 if startle > 0 else 0), MinX=roam[0], MaxX=roam[1], FlipX=bool(k % 2)))
    return out


def trees(p, id_, spec):
    return [p.behind(f'{id_} {k}', x, tex, depth, flip) for k, (x, tex, depth, flip) in enumerate(spec)]


#--- The telegraph line: no two poles alike in a row (Fabio, 2026-12-08), the wires strung pole to pole; cut either side of the mud hole,
#--- where they lie in the grass. Each span is its own drawing, numbered from WIRES on.
LINE_DEPTH = 0.93
POLE_ORDER = ['BP1575POLEA', 'BP1577POLEC', 'BP1576POLEB', 'BP1578POLED', 'BP1577POLEC', 'BP1575POLEA', 'BP1578POLED', 'BP1576POLEB']
WIRES = 1583
SPANS = []


def pad(name):
    """The room build.py added round a drawing whose ink ran off its card: [left, top, right, bottom]."""
    book = json.load(open(os.path.join(kit.ROOT, 'art', 'ballpen.json'), encoding='utf-8'))
    return next((e.get('Pad', [0, 0, 0, 0]) for e in book['Drawings'] if e['Name'] == name), [0, 0, 0, 0])


def pins(o):
    """A pole's two wire pins where they are seen, in the frame's x less what every prop at this depth shares, and world y."""
    name, d = o['TextureName'], o['Depth']
    w, _ = kit.size(name)
    l, t, _, _ = pad(name)
    return [(d * o['Position'][0] - (1 - d) * w / 2 + px + l, o['Position'][1] + py + t) for px, py in art.POLES[name]['pins']]


def wire_still(id_, seed, left, top, size, d, doc):
    """A wire drawing laid at depth d with its left edge seen at `left` (as pins() measures), top at world y `top`."""
    name = f'BP{WIRES + len(SPANS)}WIRE'
    SPANS.append((name, doc))
    return kit.still(id_, (left + (1 - d) * size[0] / 2) / d, top, name, Depth=d)


def poles(p, id_, xs, cut_west=False, cut_east=False):
    """The telegraph line across the plain behind his line, pole after pole, the wires between; cut_* the wires fallen at either end."""
    d = LINE_DEPTH
    out = [p.behind(f'{id_} {k}', x, POLE_ORDER[(k + len(SPANS) * 3) % len(POLE_ORDER)], d) for k, x in enumerate(xs)]
    rnd = np.random.default_rng(int(xs[0]))
    M = 14
    for k in range(len(out) - 1):
        a, b = pins(out[k]), pins(out[k + 1])
        sag = [float(rnd.uniform(16, 26)) for _ in a]
        left, right = min(q[0] for q in a) - M, max(q[0] for q in b) + M
        top = min(q[1] for q in a + b) - M
        size = (int(np.ceil(right - left)), int(np.ceil(max(q[1] for q in a + b) + max(sag) + M - top)))
        wires = [((qa[0] - left, qa[1] - top), (qb[0] - left, qb[1] - top)) for qa, qb in zip(a, b)]
        out.append(wire_still(f'{id_} wire {k}', 0, left, top, size, d, art.wire_span(WIRES + len(SPANS), size, wires, sag)))
    for end, east in ((cut_east, True), (cut_west, False)):
        if not end:
            continue
        o = out[len(xs) - 1] if east else out[0]
        q = pins(o)
        _, h = kit.size(o['TextureName'])
        #--- Where the grass is seen at the pole's foot: a little over its hidden foot, under the tread's far edge.
        ground = o['Position'][1] + h - 40
        W2 = 300
        left = (min(x for x, _ in q) - 10) if east else (max(x for x, _ in q) + 10 - W2)
        top = min(y for _, y in q) - 10
        size = (W2, int(ground - top + 10))
        local = [(x - left, y - top) for x, y in q]
        out.append(wire_still(f'{id_} cut wire', 0, left, top, size, d, art.wire_down(WIRES + len(SPANS), size, local, ground - top, east)))
    return out


def write_wires():
    """The spans' drawings and their sheet entries, for build.py."""
    from palmar import write, upsert
    from countryside import plain
    for name, doc in SPANS:
        write(name, dict({'Note': 'L10: the telegraph wires between two poles of the line across the sabana.'}, **plain(doc)))
    upsert([{'Name': name, 'Note': 'L10: the telegraph wires between two poles of the line across the sabana.'} for name, _ in SPANS])
    print('  wires', ' '.join(name for name, _ in SPANS))


def ox(id_, x, coat, **kw):
    """An ox standing at x, 0.75 of its drawing, as L7 stands them."""
    return kit.creature(id_, 'Ox', x, round(line_y(x)), coat, Scale=0.75, Passable=True, **kw)


#--- The stretches ------------------------------------------------------------------------------------------------------------------------

def sabana(p):
    """The green bowl in the rain: palms, the flowering grass, the poles marching east, the oxen of the column's tail."""
    out = trees(p, 'sabana palm', ((300, 'Palm05', 0.92, False), (1100, 'Palm02', 0.88, True), (1700, 'Palm06', 0.94, False), (2500, 'Palm03', 0.9, True),
                                   (3200, 'Palm04', 0.92, False), (3900, 'Palm02', 0.9, False), (4500, 'Palm06', 0.95, True)))
    out += poles(p, 'sabana pole', (700, 1500, 2300, 3100, 3900), cut_east=True)
    for k, x in enumerate((620, 1320, 2050, 2880, 3460)):
        out.append(p.on_line(f'sabana flowers {k}', x, ('BP075FLOWERBUSH', 'BP054FLOWERS')[k % 2], Passable=True))
    out += [ox('sabana ox 0', 1900, 'BP402OXBODY', FlipX=False), ox('sabana ox 1', 2180, 'BP403OXBODY', FlipX=True)]
    return out


def mud_hole():
    """The cistern beat as rain_holes.py lays it, moved here whole: under, the pit and its front, the water, the wire, the east wall, the
    pole and the stones at its west join."""
    h = R.mud_hole()
    below, mine = rain_holes.objects(h, 'mudhole.floods', rain_holes.MUD_WATER, 'BP1409WIRECORD')
    return h, below, mine + [rain_holes.mud_pole(h), rain_holes.mud_heap()]


def past_hole(p):
    out = trees(p, 'past palm', ((6700, 'Palm04', 0.9, True), (7300, 'Palm05', 0.93, False), (7900, 'BP141GUASIMA', 0.85, False)))
    out += poles(p, 'past pole', (7000, 7800), cut_west=True)
    out.append(p.on_line('past flowers', 7150, 'BP075FLOWERBUSH', Passable=True))
    return out


def risuena(p):
    """The red hump: its own ironstone in the mud (each lot drawn once, art.STONES), a guásima on the shoulder, palms below."""
    out = trees(p, 'risuena tree', ((8300, 'Palm03', 0.9, False), (9300, 'BP141GUASIMA', 0.86, True), (10700, 'Palm05', 0.92, True)))
    for k, (x, tex) in enumerate(((8700, 'BP1579REDSTONESA'), (9450, 'BP1581REDSTONESC'), (10050, 'BP1582REDSTONESD'), (10600, 'BP1580REDSTONESB'))):
        out.append(p.on_line(f'risuena stones {k}', x, tex, sink=14, Passable=True))
    return out


def foot(p):
    """The plain at the loma's foot, the rest of the 7 May walk to the camp: palms and a guásima in the wet grass."""
    out = trees(p, 'foot tree', ((11500, 'Palm06', 0.9, False), (12050, 'BP360GUASIMA', 0.85, True), (12600, 'Palm03', 0.93, True)))
    for k, x in enumerate((11800, 12350)):
        out.append(p.on_line(f'foot flowers {k}', x, ('BP054FLOWERS', 'BP075FLOWERBUSH')[k], Passable=True))
    return out


#--- Mangoes far behind his line, small for their distance: a few first on the road's crest, more and nearer as Baraguá comes, then the
#--- grove's own depth behind the near trees (Fabio, 2026-12-08: more mangoes in the background near where they appear). (x, depth, scale)
FAR_MANGOES = [(22200, 0.68, 0.36), (22900, 0.7, 0.4), (23500, 0.69, 0.37), (24200, 0.72, 0.42), (25000, 0.68, 0.38), (26300, 0.7, 0.4),
               (27700, 0.72, 0.42)]


def far_mangoes(p, spans):
    out = []
    for k, (x, depth, scale) in enumerate(FAR_MANGOES):
        if any(a <= x < b for a, b in spans):
            out.append(p.behind(f'far mango {k}', x, ('BP1520MANGO', 'BP1521MANGOB')[k % 2], depth, k % 3 == 1, Scale=scale))
    return out


def road(p):
    """9 May, a day's march from Hato del Medio to Baraguá: the hato's open potrero, oxen grazing, a long rise and down its far side,
    palms and lone trees standing apart; from the crest the first mangoes far ahead."""
    out = trees(p, 'road tree', ((17900, 'Palm04', 0.92, True), (18500, 'BP888MAJAGUA', 0.86, False), (19300, 'Palm02', 0.9, False),
                                 (19900, 'Palm05', 0.94, True), (20700, 'BP091YAGRUMA', 0.84, False), (21500, 'Palm06', 0.92, False),
                                 (22100, 'BP141GUASIMA', 0.88, True), (22900, 'Palm03', 0.93, False), (23600, 'Palm04', 0.9, True)))
    out += [ox('road ox 0', 18900, 'BP403OXBODY', FlipX=True), ox('road ox 1', 19250, 'BP402OXBODY', FlipX=False)]
    for k, x in enumerate((18200, 20300, 22500)):
        out.append(p.on_line(f'road flowers {k}', x, ('BP075FLOWERBUSH', 'BP054FLOWERS')[k % 2], Passable=True))
    return out + far_mangoes(p, [(ROAD[0], ROAD[1])])


def street(id_, x0, x1, count, people):
    """The men of the camp at the fires (the Street rigs of L13 and L14, mambises only), seated and standing; the few about walk behind
    his line, never across it."""
    far = plane.FAR
    return kit.creature(id_, 'Street', x0, round(line_y(x0)), 'BP1076LINENTORSO', Scale=0.5, MinX=x0, MaxX=x1, Count=count,
                        Wardrobe=['BP1078MAMBI', 'BP1079MAMBIB', 'BP1157MAMBIC', 'BP1223VETERAN'], Holds=[], Pavement=[far - 24, far - 4], Road=[30, far - 30],
                        Near=[far - 24, far - 4], Vehicles=[], People=list(people), Flags=0.0)


def standing(id_, x, tex, depth, back, sink=6, flip=False, **kw):
    """A thing standing on the plane `back` px behind his line, as L14's camp stands them, so its foot is seen on the ground."""
    w, h = kit.size(tex)
    return kit.still(id_, x, round(line_y(x + w / 2)) - back - h + sink, tex, Depth=depth, Passable=True, **({'FlipX': True} if flip else {}), **kw)


#--- Hato del Medio, west to east (Fabio, 2026-12-08: "The whole Quintín Bandera beat is confusing"): the hides drying, the first fire and
#--- the men round it on cajones, Bandera's rancho with his hammock and the drum at its head, the rifles stacked, the second fire, the
#--- horses; past the camp the ceiba and the grave. Fires (x, back), each with its seats (x, back); the drum stands at the hammock's head.
FIRES = [((14200, 50), [(14070, 66), (14390, 60), (14250, 88)]), ((15480, 52), [(15360, 70), (15650, 62), (15530, 90)])]
DRUM_X = RANCHO_X + 286
RIFLES_X = 15160


def camp(p):
    """Hato del Medio: the hides drying, the fogones and the men at them, the rancho with the hammock and the drum at its head, the
    rifles, the horses; Guillermo Moncada's grave under the ceiba past the camp."""
    far = plane.FAR
    out = trees(p, 'camp tree', ((13100, 'Palm02', 0.92, False), (13900, 'BP144MANGO', 0.84, True), (16000, 'Palm06', 0.94, True),
                                 (17500, 'Palm05', 0.92, False)))
    out += [standing('camp hide 0', 13400, 'BP1526HIDEFRAME', 0.995, far - 6), standing('camp hide 1', 13680, 'BP1526HIDEFRAME', 0.9952, far - 14, flip=True),
            standing('camp hide 2', 16020, 'BP1526HIDEFRAME', 0.995, far - 8)]
    seated = []
    for k, ((fx, fback), seats) in enumerate(FIRES):
        fw, fh = kit.size('BP1302FOGON')
        out.append(standing(f'camp fogon {k}', fx, 'BP1302FOGON', 0.998, fback, sink=2, Flame=26, FlameAt=[60, 74], Glow=120, GlowAt=[60, 74], GlowColor='#FFB060'))
        for j, (x, back) in enumerate(seats):
            out.append(standing(f'camp cajon {k} {j}', x - 28, kit.CAJONES[(k + j) % 2], 0.9985, back, sink=0))
            #--- Each faces the fire.
            seated.append(dict(X=x, Back=back + 2, Sits=40, Stays=True, FlipX=x > fx + fw / 2))
    out.append(street('the camp', 13900, 15900, 2, seated + [dict(Rig='BP1223VETERAN', X=RANCHO_X - 60, Back=40, Stays=True)]))
    #--- Bandera's rancho: the hammock under it, the drum at its head, stood on the plane where it is seen whole.
    out.append(standing("the general's rancho", RANCHO_X, 'BP339RANCHO', 0.996, far - 12))
    out.append(standing('the drum at the hammock', DRUM_X, 'BP1257DRUM', 0.9975, far - 24, sink=4))
    out.append(standing('camp rifles', RIFLES_X, 'BP1301RIFLES', 0.997, 60, sink=2))
    out += horses('camp horses', [(16300, BAY), (16450, BLACK), (16650, WHITE)], 220, (16100, 17000))
    #--- The grave under the ceiba: a flat stone in the grass on his line.
    out.append(p.behind('the moncada ceiba', GRAVE_X - 380, 'BP090CEIBA', 0.9))
    out.append(p.on_line("guillermo moncada's grave", GRAVE_X, 'BP1525GRAVE', sink=12, Passable=True))
    return out


def wild(p):
    """The sabana's own (BEATS_PLAN.md, 2026-12-15), round the chapter's mangoes: jíbaros on the plain at the loma's foot, stones on the
    loma before them; on the road a carreta's spilled load, a cajón the stick breaks open with mangoes in it, a nest low over the road,
    and a jabalí loose in the potrero that a thrown mango takes, before the tied boar at Baraguá asks the same of him."""
    g = p.ground
    #--- On the crest, before the chute: on it he only slides past them.
    out = [kit.stones('risuena stones', 9700, round(line_y(9750)) - 40)]
    out += kit.jibaros('foot jibaro', (11500, 11650), g, 10900, 12650)
    cw, ch = kit.size('BP1940CRATETHORAX')
    for k, (x, skin, holds) in enumerate(((18250, 'BP1940CRATETHORAX', True), (18400, 'BP1941CRATEABDOMEN', False))):
        out.append(kit.crate(f'road cajon {k}', x, round(line_y(x + cw // 2)) - ch + 4, skin, holds='road cajon.open' if holds else None))
    fw, fh = art.FRUIT
    for k, x in enumerate((18270, 18320)):
        out.append(kit.pickup(f'road mango {k}', x, round(line_y(x)) + 4 - fh, 'BP1522MANGOFRUIT', Item='mango', HiddenUntil='road cajon.open'))
    tree = p.on_line('road guayacan', 19500, 'BP240GUAYACAN', sink=10, Passable=True)
    out += [tree, kit.nest('road nest', tree, 0.45)]
    out.append(kit.jabali('road jabali', 21300, round(line_y(21300)), 20700, 22000))
    return out


def baragua(p):
    """The mangoes: a grove behind his line at three depths, more on his line; los mangos walked under; the fallen fruit; the sitio, its
    bohío and the boar tied under a mango."""
    behind = ((24100, 'BP1520MANGO', 0.82, False), (24500, 'BP1521MANGOB', 0.9, True), (24900, 'BP1520MANGO', 0.94, True), (25900, 'BP1521MANGOB', 0.86, False),
              (26300, 'BP1520MANGO', 0.93, False), (26900, 'BP1521MANGOB', 0.84, True), (27900, 'BP1520MANGO', 0.9, True), (28400, 'BP1521MANGOB', 0.94, False))
    out = trees(p, 'grove mango', behind) + far_mangoes(p, [BARAGUA])
    #--- On his line: the fallen fruit lies under these.
    for k, (x, tex, flip) in enumerate(((24300, 'BP1521MANGOB', False), (25700, 'BP1520MANGO', True), (26400, 'BP1521MANGOB', False), (28100, 'BP1520MANGO', False))):
        out.append(p.on_line(f'mango on the line {k}', x, tex, sink=6, Passable=True, FlipX=flip))
    #--- Los mangos de Baraguá: his line runs between the two trunks.
    bw, _ = art.BARAGUA
    out.append(p.on_line('los mangos de baragua', MANGOS_X - (art.BARAGUA_FEET[0] + art.BARAGUA_FEET[1]) // 2, 'BP1519BARAGUA', sink=6, Passable=True))
    for k, x in enumerate(FALLEN):
        fw, fh = art.FRUIT
        out.append(kit.pickup(f'fallen mango {k}', x, round(line_y(x)) + 4 - fh, 'BP1522MANGOFRUIT', Item='mango', Renews=True))
    #--- The sitio: the bohío behind, the boar's mango over its stake.
    out.append(p.behind('the sitio bohio', STAKE_X + 120, 'BP382BOHIOPORTALB', 0.95))
    out.append(p.on_line('the boar\'s mango', STAKE_X - 300, 'BP1521MANGOB', sink=6, Passable=True, FlipX=True))
    out.append(kit.creature('the boar', 'Pig', STAKE_X, round(line_y(STAKE_X)), 'BP1916JABALIBODY', Chain=ROPE, Damage=15, Back=4))
    return out


def cauto(p):
    """The edge over the Cauto: Gómez stands at it; the torn bank down; the turbid river."""
    out = trees(p, 'cauto tree', ((29000, 'Palm05', 0.92, False), (29700, 'BP141GUASIMA', 0.86, True), (30600, 'Palm02', 0.82, True), (31400, 'Palm06', 0.8, False)))
    out.append(kit.creature('gomez at the cauto', 'Leader', GOMEZ_X, round(line_y(GOMEZ_X)), GOMEZ, FlipX=True))
    #--- Turbid with the first rains; he wades in to the knees before the night falls (the chapter's end is in it).
    out.append(dict(kind='water', Id='the cauto', Position=[RIVER[0], RIVER_Y], Size=[RIVER[1] - RIVER[0], 200], Look='Clear', Hue='Mud', Shore=True, Wade=True,
                    Current=30, Shallow='#7A5A3A', Deep='#3A2A1E', SeeDepth=40, Face=30, Reflect=0.5, Foam=0.4, TextureName='GR019', Scale=1, Intent='Water'))
    #--- "Lo primero fue coger yaguas, tenderlas por el suelo": spread at the barranca's foot for the night.
    out.append(p.on_line('cauto yaguas', YAGUAS_X, 'BP465YAGUAS', sink=4, Passable=True))
    return out


#--- What is said, where (DIARIO.md, 7 to 9 May; the diary's words in its voice, the rest told).
CAPTIONS = [
    (420, 'bio.rain', 'Lluvia recia.', 'Diary'),
    (1500, 'bio.sabana', 'Concha verde, con el monte en torno, y palmeras en él.', 'Diary'),
    (3700, 'bio.wire', 'El alambre del telégrafo se revuelca en la tierra.', 'Diary'),
    (RISUENA[0] + 300, 'risuena', 'La loma de la Risueña, de suelo rojo y pedregal, combada como un huevo.', 'Diary'),
    (CAMP[0] + 400, 'camp', 'Hato del Medio: el campamento de Quintín Bandera.', 'Narration'),
    (RANCHO_X + 80, 'camp.drum', 'La hamaca de Quintín Bandera, y a su cabecera, el tambor.', 'Narration'),
    (GRAVE_X + 40, 'camp.grave', 'Narciso Moncada nos enseña la tumba escondida de Guillermo Moncada.', 'Narration'),
    (ROAD[0] + 400, 'road', '9 de mayo. De Hato del Medio, hacia el Cauto.', 'Narration'),
    (MANGOS_X, 'baragua.mangos', 'Son los mangos, aquellos dos troncos con una sola copa, donde Martínez Campos conferenció con Maceo.', 'Diary'),
    (STAKE_X - ROPE - 420, 'baragua.boar', 'El verraco del sitio, amarrado a su estaca, embiste a quien se le acerque.', None),
    (30900, 'cauto.banks', 'Las barrancas feraces y elevadas penden, desgarradas a trechos, hacia el cauce.', 'Diary'),
]


def signals():
    triggers, reactions = [], []
    for x, signal, line, voice in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=4.5, **({'Voice': voice} if voice else {})))
    #--- The sudden drop: Gómez at the edge says the epigraph.
    triggers.append(dict(Position=[GOMEZ_X - 260, -2000], Size=[120, 3200], OnEnter='cauto.drop', Once=True))
    reactions += [dict(On='cauto.drop', Text='La súbita bajada.', TextSeconds=2.5, Voice='Diary'),
                  dict(On='cauto.drop', Delay=2.7, Text='¡Ah, Cauto! ¡cuánto tiempo hacía que no te veía!', TextSeconds=4.5, Voice='Diary')]
    #--- At the river: he lies down on the yaguas in the rain, the night, the chapter's end.
    w = kit.size('BP465YAGUAS')[0]
    triggers.append(dict(Position=[YAGUAS_X, round(line_y(YAGUAS_X + w / 2)) - 200], Size=[w, 200], OnUse='cauto.ends', Verb='sleep', Once=True))
    reactions += [dict(On='cauto.ends', LieDown=True),
                  dict(On='cauto.ends', Delay=1.0, Text='Dormimos, apiñados, entre cortinas de lluvia.', TextSeconds=4.0, Voice='Diary'),
                  dict(On='cauto.ends', Delay=4.5, Fade=2.0, FadeHold=2.0), dict(On='cauto.ends', Delay=7.0, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    """The Sabana de Bio (0020, backdrop_l10.py): the sierra in the rain with its crest of pines, the green bowl and its palms, the monte."""
    def layer(rate, name, fade, n=4, **span):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade, **span)
    #--- Baraguá's groves far off over the monte, coming up from the road's crest and gone over the barranca.
    mangoes = layer(0.5, 'LayerMangoes', 0.07, Shown=[ROAD[0] + 3000, EDGE_X + 800, 2000])
    return plane.lifted([layer(0.12, 'Layer0', 0.22), layer(0.38, 'Layer1', 0.10), mangoes, layer(0.6, 'Layer2', 0.04), kit.far_grass()])


def main():
    write_plans()
    h, below, hole = mud_hole()
    triggers, reactions = signals()
    triggers.insert(0, rain_holes.trigger(h, 'mudhole.floods'))
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Baragua y el Cauto',
        Chapter=dict(Place='Baraguá y el Cauto', Date='7 al 12 de mayo de 1895', Epigraph='¡Ah, Cauto! ¡cuánto tiempo hacía que no te veía!',
                     SignatureInk='turquesa', Carries=CARRIES, CardSeconds=4.0, CombatEnabled=True, Next='L11', Rain=0.85, Lightning=12.0),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (2400, HOLE[1] + 200, 8200, 11400, 13000, 15600, 18400, 21400, 24400, 26900, 28200, 29800)],
        DeathY=1470, BottomY=1220, Deeps=[rain_holes.deep(h), [EDGE_X - 100, END]], TopY=-800, Framing=640, Haze='#E4E4D8',
        CueName='Super_Metroid_Maridia_Sandy_Desert', Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Chutes=[dict(From=CHUTE[0], To=CHUTE[1], Side=1, Speed=420, Starts='risuena.slides', Ends='risuena.down')],
    )
    #--- In the list: the earth under the hole, the ground west, the hole, the ground east; every later ground would draw over him in it.
    treads = kit.ground(level, [PLAN_EAST, PLAN_FAR_EAST], 790)
    level['WorldObjects'] = hole + level['WorldObjects']
    treads = kit.ground(level, [PLAN_WEST], 790) + treads
    level['WorldObjects'] = [below] + level['WorldObjects']
    p = kit.Place(level)
    level['WorldObjects'] += sabana(p) + past_hole(p) + risuena(p) + foot(p) + camp(p) + road(p) + baragua(p) + cauto(p) + wild(p)
    level['WorldObjects'] += treads
    write_wires()
    kit.write(level, 'L10')


main()
