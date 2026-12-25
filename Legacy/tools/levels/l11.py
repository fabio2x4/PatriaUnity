"""Builds L11, Dos Ríos (CHAPTERS_PLAN.md "L11, Dos Ríos"; DIARIO.md, 13 to 18 May 1895), played as Martí: the gentlest chapter, no
danger, the days passing in light and rain without a fade. Writes PMGuanabo2x4/Content/Levels/L11.json whole and the ground's plan
art/ballpen/plans/L11_dosrios.json. Was a placeholder of L1's river road in chapters.py (with a pit at its start); drawn from scratch
2026-12-10. Martí's death is not in it: it ends on the letter to Manuel Mercado left unfinished, then Maceo's card (accepted 2026-12-06).

West to east, in the game's x:
- 0-3400 13 May, the potreros: oxen in the grass, royal palms; up a rise, and from its crest the Boca de Dos Ríos far below (a depth
  prop and a Reveal), "se encuentran los dos ríos: el Contramaestre entra allí al Cauto".
- 3400-6600 Bellito's old camp, "arboleda oscura, y una gran ceiba": a dark grove, and on his line the ceiba with a hollow up its trunk;
  the dead limb rolled to its foot against a root is the step up, and the page is in the hollow.
- 6600-8800 14 May, in the rain: "¿Hasta qué punto será útil a mi país mi desistimiento?"
- 8800-11200 the balseros at the Contramaestre: their timber stacked on the bank, their raft they cannot float; pushed down into the
  river it floats, the current lays it against the far cut bank, and it is ridden or walked across (L1's Yaque, the same water).
- 11200-14400 15 May, the sun: the bath, a pool of the Contramaestre swum across, "la seda del agua".
- 14400-20600 16 and 17 May, Rosalío Pacheco's house: the pilón, the ranchos and their hammocks, the men at the fire; Gómez in the
  saddle rides out after the Bayamo convoy; Rosalío with the mud to his knees, Rosa Moreno.
- 20600-22600 the 17th's last line at his rancho, Valentín with the jarro; the 18th: at the low table he sits and writes to Mercado,
  the letter stops, the fade, and L12's card ("noviembre de 1895", Maceo).
- 22600-24000 the Contramaestre again, turbid and risen, too deep to wade: it carries him back to its shallows.
Art: tools/ballpen/dosrios.py (BP1780-BP1786), the ground from BP1790, the backdrop 0022 by tools/ballpen/backdrop_l11.py. Run:
    py tools/levels/l11.py
    py tools/ballpen/build.py <the ground pieces it prints> --register
"""
import json
import os
import random
import sys

import numpy as np

import kit
import plane

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import dosrios as art
import l1_forest as forest

W = 1600
PIECES = 15
END = W * PIECES
N = 1790
PLAN = kit.plan('L11_dosrios')
FOLDER = '0022'
CARRIES = ['backpack', 'revolver', 'rope', 'lantern', 'compass']
BAY, BLACK, WHITE = 'BP942HORSE', 'BP943HORSEB', 'BP944HORSEW'
CLEAR = 'BP488CLIMBCLEAR'

#--- The stretches.
CREST_X = 2700
GROVE = (3400, 6600)
RAIN = (6600, 11200)
#--- The ceiba: its picture's left edge; the trunk's foot, the root that stops the limb, the hollow's lip over the ground.
CEIBA_X = 5000
TRUNK_X = CEIBA_X + art.CEIBA_FOOT
ROOT = (TRUNK_X - 74, TRUNK_X - 36, 40)
TOCON_X = 4300
#--- The balseros' crossing: L1's Yaque moved 800 east and 106 up (tools/levels/l1_river.py), so the same water and the same raft.
DX, DY = 800, -106
SURFACE = 668 + DY
SHALLOWS = (8620 + DX, 8860 + DX)
CHANNEL = (8860 + DX, 9284 + DX)
CHANNEL_BED = 880 + DY
FAR_TOP = 518 + DY
BALSA_X = 8300 + DX
BALSEROS = (8500, 9300)
#--- The bath: a pool of the Contramaestre, swum across.
POOL = (12230, 13290)
#--- Rosalío Pacheco's house and the camp; Gómez waiting in the saddle; Rosalío and Rosa Moreno on the 17th.
CAMP = (14400, 20600)
HOUSE_X = 15000
FIRE_X = 17000
GOMEZ_X = 18500
ROSALIO_X = 19300
ROSA_X = 19900
#--- The 18th: his rancho, Valentín, the table he writes at.
RANCHO_X = 21000
TABLE_X = 21700
#--- The Contramaestre again at the chapter's east end, risen and turbid: shallows, then a channel that carries him back.
END_SHALLOWS = (22660, 22920)
END_BED = 780

#--- The walk line through these points (x, y). The crossing is L1's, point for point.
CONTROL = [(0, 556), (800, 550), (1600, 548), (2000, 530), (2400, 494), (CREST_X, 476), (3000, 486), (3400, 520), (3800, 548), (4600, 552), (5400, 548),
           (6200, 556), (7000, 550), (7800, 546), (8400, 548),
           (8000 + DX, 648 + DY), (8200 + DX, 652 + DY), (8420 + DX, 654 + DY), (8600 + DX, 656 + DY), (8680 + DX, 708 + DY), (8860 + DX, 708 + DY),
           (8868 + DX, 760 + DY), (8872 + DX, 824 + DY), (8880 + DX, 852 + DY), (8896 + DX, 870 + DY), (8924 + DX, 878 + DY), (8960 + DX, 880 + DY),
           (9200 + DX, 880 + DY), (9234 + DX, 876 + DY), (9258 + DX, 864 + DY), (9272 + DX, 846 + DY), (9279 + DX, 818 + DY),
           (9284 + DX, 518 + DY), (9500 + DX, 524 + DY), (9800 + DX, 550 + DY), (10100 + DX, 590 + DY), (10400 + DX, 648 + DY),
           (11600, 550), (12000, 552), (12200, 552), (12350, 600), (12480, 700), (12600, 742), (12900, 744), (13050, 700), (13180, 600), (13320, 556),
           (13600, 552), (14400, 548), (15200, 550), (16000, 548), (16800, 552), (17600, 550), (18400, 546), (19200, 552), (20000, 550), (20800, 548),
           (21600, 550), (22200, 552), (22500, 556), (22660, 604), (22900, 604), (22910, 660), (22960, 760), (23100, END_BED), (END, END_BED)]
#--- Where the line is a river's: drawn straight between its points, as L1's plan has it, not eased.
STRAIGHT = [(8000 + DX - 1, 10400 + DX + 1), (22500, END)]

STRETCHES = [(0, '13 May, the potreros and the crest over the confluence'), (GROVE[0], "Bellito's old camp, the dark grove and the great ceiba"),
             (RAIN[0], '14 May, in the rain'), (8000 + DX, 'the balseros at the Contramaestre'), (11200, '15 May, the bath'),
             (CAMP[0], "16 and 17 May, Rosalío Pacheco's house"), (20600, 'the 18th, his rancho and the letter'), (22500, 'the Contramaestre risen')]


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
    if any(a <= x <= b for a, b in STRAIGHT):
        return float(YS[i] + (YS[i + 1] - YS[i]) * (x - XS[i]) / H[i])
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


#--- How the tread's colour runs along x: the potreros' greens, the grove's dark leaf litter, the rivers' banks of sand and stones, the
#--- camp's trodden earth; each worked into the next over several hundred px (no seam, his rule).
GROVE_TREAD = (GROVE[0] - 400, GROVE[0] + 400, GROVE[1] - 600, GROVE[1])
BANKS = [(8000 + DX - 500, 8000 + DX, 10400 + DX, 10400 + DX + 500), (POOL[0] - 700, POOL[0] - 100, POOL[1] + 100, POOL[1] + 700),
         (22500 - 900, 22500 - 200, END + 1000, END + 2000)]
CAMP_TREAD = (CAMP[0] - 400, CAMP[0] + 600, CAMP[1] - 400, CAMP[1] + 1400)


def tread_paper(x0):
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'tread')
        grove = ramp(wx, *GROVE_TREAD)
        bank = max(ramp(wx, *b) for b in BANKS)
        bare = ramp(wx, *CAMP_TREAD) * (1 - bank)
        green = max(0.0, 1.0 - grove - bank - bare)
        mix = {}
        for weight, part in ((grove, [['olive', 1.0], [('moss', 'brown')[int(rnd.integers(2))], float(rnd.uniform(0.4, 1.0))]]),
                             (bank, [['beige', 1.0], [('ocre', 'snag')[int(rnd.integers(2))], float(rnd.uniform(0.4, 1.0))]]),
                             (bare, [['umber', 1.0], ['brown', float(rnd.uniform(0.3, 0.8))]]),
                             (green, [['verde', 1.0], [('leaf', 'moss', 'olive')[int(rnd.integers(3))], float(rnd.uniform(0.4, 1.2))]])):
            for ink, w in part:
                mix[ink] = mix.get(ink, 0.0) + weight * w
        stops.append([x, [[i, round(w, 2)] for i, w in mix.items() if w > 0.01]])
    return stops


def path_paper(x0):
    stops = []
    for x in range(-160, W + 171, 160):
        wx = x0 + x
        rnd = kit.at(wx, 'path')
        bank = max(ramp(wx, *b) for b in BANKS)
        mix = {'brown': 1.0, 'olive': (1 - bank) * float(rnd.uniform(0.6, 1.0)), 'snag': bank * float(rnd.uniform(0.6, 1.0))}
        stops.append([x, [[i, round(w, 2)] for i, w in mix.items() if w > 0.01]])
    return stops


#--- The plane in relief (as L10's): its edges calm where the water meets the banks, whose own lines must read. Earthworks draw the
#--- river's cut banks as earth (no carton box); their collision stays sheer, so the raft still lies against the far one.
WATERS = [(8000 + DX + 400, 10400 + DX - 900), (POOL[0] - 100, POOL[1] + 100), (22500, END)]
RELIEF = dict(Seed=1305, Far=50, Near=44, Lobe=80, Path=[14, 10], Tufts=54, TuftHeight=40, RimHeight=42, Stones=3, Puddles=1.2, Roots=5, BankStones=3, Prints=24,
              Calm=[dict(From=a, To=b, Edges=0.0, Path=0.0) for a, b in WATERS] + [dict(From=HOUSE_X - 300, To=RANCHO_X + 900, Edges=0.2)])


def earth(mid):
    return 'umber'


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = k * W
        mid = x0 + W / 2
        xs = sorted(set(list(range(0, W + 1, 100)) + [round(x - x0) for x, _ in CONTROL if x0 < x < x0 + W]))
        line = [[x, round(line_y(x0 + x), 1)] for x in xs]
        piece = dict(Stem=f'DR{chr(65 + k)}', Word='EARTH', Id=f'the dos rios ground {x0}', Note=f'L11, Dos Ríos: {stretch(mid)}.', Line=line, Paper=earth(mid),
                     Tread={'Paper': 'verde', 'PaperStops': tread_paper(x0)}, Ground={'Roots': 2, 'Hints': ['conduit', 'seam', 'port']},
                     Path={'Paper': 'brown', 'PaperStops': path_paper(x0)})
        #--- Where the view sinks (the rivers and the pool) the earth reaches further down.
        if any(a - W <= x0 <= b for a, b in WATERS):
            piece['Bottom'] = 1500
        pieces.append(piece)
    plan = PLANE.deepen(dict(X=0, N=N, Width=W, TreadFar=plane.FAR, TreadNear=plane.NEAR, TreadOp=dict(Patch=0.2, Clods=6), Relief=RELIEF, Pieces=pieces))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')


#--- Animals, as L10 lays them: each its own distance back on the plane.
BACKS = random.Random(11).sample(range(8, plane.FAR - 5), plane.FAR - 13)


def horses(id_, spec, startle, roam):
    out = []
    for k, (x, coat) in enumerate(spec):
        back = BACKS.pop()
        out.append(kit.creature(f'{id_} {k}', 'Animal', x, round(line_y(x) - back), coat + 'BODY', Back=back,
                                Startle=startle + (k * 50 if startle > 0 else 0), MinX=roam[0], MaxX=roam[1], FlipX=bool(k % 2)))
    return out


def ox(id_, x, coat, **kw):
    return kit.creature(id_, 'Ox', x, round(line_y(x)), coat, Scale=0.75, Passable=True, **kw)


def trees(p, id_, spec):
    return [p.behind(f'{id_} {k}', x, tex, depth, flip) for k, (x, tex, depth, flip) in enumerate(spec)]


def standing(id_, x, tex, depth, back, sink=6, flip=False, **kw):
    """A thing standing on the plane `back` px behind his line, so its foot is seen on the ground."""
    w, h = kit.size(tex)
    return kit.still(id_, x, round(line_y(x + w / 2)) - back - h + sink, tex, Depth=depth, Passable=True, **({'FlipX': True} if flip else {}), **kw)


def street(id_, x0, x1, count, people, wardrobe=('BP1078MAMBI', 'BP1079MAMBIB', 'BP1157MAMBIC', 'BP1223VETERAN')):
    """People of the camp (the Street rigs of L10, L13 and L14), standing and seated; the few about walk behind his line."""
    far = plane.FAR
    return kit.creature(id_, 'Street', x0, round(line_y(x0)), 'BP1076LINENTORSO', Scale=0.5, MinX=x0, MaxX=x1, Count=count, Wardrobe=list(wardrobe), Holds=[],
                        Pavement=[far - 24, far - 4], Road=[30, far - 30], Near=[far - 24, far - 4], Vehicles=[], People=list(people), Flags=0.0)


#--- The stretches ------------------------------------------------------------------------------------------------------------------------

def potreros(p):
    """13 May: the potreros "aún ricos en reses", palms standing in the grass, oxen grazing; the crest, and far below it the two rivers."""
    out = trees(p, 'potrero palm', ((260, 'Palm05', 0.92, False), (900, 'Palm02', 0.88, True), (1500, 'Palm06', 0.94, False), (2050, 'BP141GUASIMA', 0.86, False),
                                    (3300, 'Palm03', 0.9, True)))
    #--- The Boca de Dos Ríos, far down behind the crest: seen as he comes up, the camera drawn back over it.
    out.append(p.behind('the confluence', 1900, 'BP1786CONFLUENCE', 0.74))
    out += [ox('potrero ox 0', 1100, 'BP402OXBODY', FlipX=False), ox('potrero ox 1', 1380, 'BP403OXBODY', FlipX=True)]
    for k, x in enumerate((620, 1750, 3150)):
        out.append(p.on_line(f'potrero flowers {k}', x, ('BP075FLOWERBUSH', 'BP054FLOWERS')[k % 2], Passable=True))
    return out


def grove(p):
    """Bellito's old camp: forest trunks dark behind his line, an old ceiba deep in them, the great ceiba on his line with its hollow; the
    dead limb lying west of it, and the root at its foot it stops against."""
    #--- L1's forest recipe (l1_forest.trees): far rows of woods and far trunks washed dark, back trunks, trunks on their feet at 0.9,
    #--- dark ones crossing in front, leaves falling; clear of the great ceiba so it stands alone in its gap.
    def clear(x, room=420):
        return abs(x - TRUNK_X) > room
    out = [p.behind('grove far row', 4300, 'BP289FARWOODB', 0.55, HazeColor=forest.FAR_INK, Fade=0.8),
           p.behind('grove far row 1', 5600, 'BP289FARWOODB', 0.55, True, HazeColor=forest.FAR_INK, Fade=0.8, Scale=0.92)]
    for k, x in enumerate(range(3560, GROVE[1] - 200, 240)):
        out.append(kit.still(f'grove far trunk {k}', x + (k * 61) % 110 - 40, 0, forest.FAR_TRUNKS[k % 3], Depth=0.62, Tall=True, HazeColor=forest.FAR_INK,
                             Fade=0.78, FlipX=bool(k % 2)))
    for k, x in enumerate(range(3640, GROVE[1] - 200, 380)):
        out.append(kit.still(f'grove back trunk {k}', x + (k * 83) % 140 - 50, 0, forest.BACK_TRUNKS[k % 5], Depth=0.78 - 0.04 * (k % 3), Tall=True,
                             HazeColor=forest.BACK_INK, Fade=0.55, FlipX=bool(k % 2)))
    for k, (x, tex) in enumerate(((3820, 'BP325FTCEIBAMID'), (4560, 'BP323FTCAOBAMID'), (6050, 'BP327FTJAGUEYMID'))):
        o = p.behind(f'grove trunk 0.9 {k}', x, forest.foot(tex), 0.9, bool(k % 2), Fade=0.12)
        o.update(TextureName=tex, Tall=True, Foot=forest.foot(tex))
        out.append(o)
    for k, (x, tex) in enumerate(((3640, 'BP313FTCAOBA'), (6350, 'BP317FTJAGUEY'))):
        fw, fh = kit.size(forest.foot(tex))
        out.append(kit.still(f'grove trunk {k}', x, round(line_y(x + fw / 2)) + 14 - fh, tex, Tall=True, Foot=forest.foot(tex), Passable=True))
    for depth, x, tex, dark in ((1.25, 4050, 'BP332FTFRONTJAGUEY', 0.4), (1.5, 6200, 'BP333FTFRONTRIB', 0.5)):
        out.append(kit.still(f'grove front trunk {depth:g} {x}', x, 0, tex, Depth=depth, Tall=True, Darkness=dark))
    out.append(kit.mist('grove mist', GROVE[0] + 100, 520, GROVE[1] - GROVE[0] - 200, 120, 0.7, 2, 0.18))
    out.append(kit.leaves('grove leaves', GROVE[0] + 100, GROVE[1] - 100, -80, 640, 0.12))
    out += trees(p, 'grove bush', ((4000, 'BP468BAGA', 0.9, False), (6100, 'BP468BAGA', 0.92, True)))
    out.append(p.on_line('the great ceiba', CEIBA_X, 'BP1780CEIBAHUECA', sink=8, Passable=True))
    g = round(line_y(TRUNK_X))
    #--- The root at its foot: low enough to step over with a hop, the thing the rolled limb stops against.
    out.append(kit.still('the ceiba root', ROOT[0], g - ROOT[2], CLEAR, Box=[0, 0, ROOT[1] - ROOT[0], ROOT[2]]))
    #--- The hollow's lip, stood on; out of a jump's reach from the ground and the root, an easy one from the limb.
    lip = g - art.HOLLOW_UP
    out.append(kit.still('the hollow lip', TRUNK_X - art.HOLLOW_HALF, lip, CLEAR, Box=[0, 0, 2 * art.HOLLOW_HALF, 12], OneWay=True))
    out.append(kit.pickup('the page in the hollow', TRUNK_X - 24, lip - 60 + 4, 'PR091PAGE', Page='carino'))
    tw, th = kit.size('BP1781TOCON')
    out.append({'kind': 'pushable', 'Id': 'the dead limb', 'Position': [TOCON_X, round(line_y(TOCON_X + tw / 2)) - th + 4], 'TextureName': 'BP1781TOCON', 'Scale': 1,
                'Intent': 'Pushable', 'Weight': 1.4, 'Drags': 0.3})
    return out


def rain_walk(p):
    """14 May: the walk on in the rain to the river, palms and a guásima, flowers in the wet grass."""
    out = trees(p, 'rain tree', ((6900, 'Palm04', 0.9, False), (7500, 'BP360GUASIMA', 0.86, True), (8100, 'Palm06', 0.93, True), (8500, 'Palm02', 0.9, False)))
    out.append(p.on_line('rain flowers', 7300, 'BP054FLOWERS', Passable=True))
    return out


def crossing(p):
    """The balseros' bank: their timber stacked, the men by it; their raft on the bank, pushed down into the Contramaestre it floats, the
    current lays it against the far cut bank, and it is ridden or walked over. The shallows he wades, the channel that carries him back."""
    out = [standing('the balseros timber', BALSEROS[0] - 120, 'BP1783MADERA', 0.99, plane.FAR - 18)]
    out += trees(p, 'river tree', ((9150, 'BP468BAGA', 0.9, True), (10200, 'Palm05', 0.86, False), (10700, 'BP141GUASIMA', 0.88, True), (11000, 'Palm03', 0.92, False)))
    out.append(street('the balseros', BALSEROS[0], BALSEROS[1], 0, [dict(Rig='BP1081WORKER', X=BALSEROS[0] + 260, Back=40, Stays=True, FlipX=True),
                                                                   dict(Rig='BP1079MAMBIB', X=BALSEROS[0] + 520, Back=56, Stays=True),
                                                                   dict(Rig='BP1081WORKER', X=BALSEROS[0] + 640, Back=30, Stays=True, FlipX=True)],
                      wardrobe=('BP1081WORKER', 'BP1079MAMBIB')))
    out.append(dict(kind='water', Id='the shallows of the contramaestre', Position=[SHALLOWS[0], SURFACE], Size=[SHALLOWS[1] - SHALLOWS[0], 40], Look='Clear', Hue='Green',
                    Shore=True, Wade=True, Face=18, TextureName='GR019', Scale=1, Intent='Water'))
    out.append(dict(kind='water', Id='the contramaestre', Position=[CHANNEL[0], SURFACE], Size=[CHANNEL[1] - CHANNEL[0], CHANNEL_BED - SURFACE], Bed=True, Look='Clear', Hue='Green',
                    Shore=True, Current=22, DriftTo=SHALLOWS[1] - 50, Buoyancy=4700, Face=30, Reflect=0.75,
                    Foam=0.35, TextureName='GR019', Scale=1, Intent='Water'))
    #--- Pushed in, the raft floats; wet bark, his feet hold less on it.
    out.append(dict(kind='pushable', Id='the balseros raft', Position=[BALSA_X, 656 + DY - 92], TextureName='BP1782BALSA', Scale=1, Intent='Pushable',
                    Floats=True, Weight=1.5, Steers=False, Grip=0.4))
    out.append(dict(kind='creature', Id='flies over the contramaestre', Species='Swarm', Intent='Creature', Position=[9700, SURFACE - 40], MinX=9300, MaxX=10100,
                    Harmless=True))
    return out


def bath(p):
    """15 May: the pool of the Contramaestre, clear and slow, swum across; bagás and palms on its banks."""
    out = trees(p, 'pool tree', ((11500, 'Palm02', 0.9, True), (12000, 'BP468BAGA', 0.88, False), (13500, 'BP468BAGA', 0.9, True), (14000, 'Palm05', 0.92, False)))
    out.append(dict(kind='water', Id='the pool of the contramaestre', Position=[POOL[0], SURFACE], Size=[POOL[1] - POOL[0], 760 - SURFACE], Bed=True, Look='Clear', Hue='Green',
                    Shore=True, Current=10, Buoyancy=4700, Face=26, Reflect=0.8, Foam=0.15,
                    TextureName='GR019', Scale=1, Intent='Water'))
    return out


#--- The camp's fire and the men round it on cajones, (x, back).
SEATS = [(FIRE_X - 130, 66), (FIRE_X + 190, 60), (FIRE_X + 40, 88)]


def camp(p):
    """Rosalío Pacheco's house by the Contramaestre: the house of boards with its portal, the pilón by it, two ranchos with their
    hammocks, the fire and the men at it, horses; Gómez in the saddle on the 17th, Rosalío back from the potrero, Rosa Moreno and her son."""
    far = plane.FAR
    out = trees(p, 'camp tree', ((14500, 'Palm06', 0.92, False), (16300, 'BP144MANGO', 0.86, True), (18000, 'Palm04', 0.9, False), (19600, 'Palm02', 0.93, True)))
    out.append(standing("rosalio pacheco's house", HOUSE_X, 'BP382BOHIOPORTALB', 0.996, far - 10))
    out.append(standing('the pilon', HOUSE_X + 640, 'BP1784PILON', 0.9975, far - 30, sink=4))
    out.append(standing('the camp rancho', 15900, 'BP339RANCHO', 0.996, far - 12))
    out.append(standing('the second rancho', 16450, 'BP339RANCHO', 0.9962, far - 16, flip=True))
    fw, fh = kit.size('BP1302FOGON')
    out.append(standing('the camp fogon', FIRE_X, 'BP1302FOGON', 0.998, 50, sink=2, Flame=26, FlameAt=[60, 74], Glow=120, GlowAt=[60, 74], GlowColor='#FFB060'))
    seated = []
    for j, (x, back) in enumerate(SEATS):
        out.append(standing(f'camp cajon {j}', x - 28, kit.CAJONES[j % 2], 0.9985, back, sink=0))
        seated.append(dict(X=x, Back=back + 2, Sits=40, Stays=True, FlipX=x > FIRE_X + fw / 2))
    out.append(street('the camp', 15600, 18000, 2, seated))
    out += horses('camp horses', [(17700, BAY), (17880, WHITE)], 220, (17500, 18100))
    #--- The 17th: Gómez in the saddle waits; as Martí comes up the line shows, and he walks the horse on, gathers and rides out east
    #--- after the Bayamo convoy (the diary's last entry; Fabio 2026-12-06, "riding out"). Gone once out of sight.
    out.append(kit.creature('gomez rides out', 'Rider', GOMEZ_X, round(line_y(GOMEZ_X)), 'BP943HORSEBBODY', Back=18, Mount='BP943HORSEB', Rider='SS004GOMEZRIDE',
                            WakesOn='gomez.rides', Pace=300, MaxX=21800))
    out.append(street('the seventeenth', ROSALIO_X - 200, ROSA_X + 300, 0, [dict(Rig='BP1081WORKER', X=ROSALIO_X, Back=24, Stays=True, FlipX=True),
                                                                          dict(Rig='BP1090WIDOW', X=ROSA_X, Back=40, Stays=True, FlipX=True),
                                                                          dict(Rig='BP1157MAMBIC', X=ROSA_X + 90, Back=50, Stays=True, FlipX=True)],
                      wardrobe=('BP1081WORKER', 'BP1090WIDOW', 'BP1157MAMBIC')))
    return out


def letter(p):
    """The 18th: his rancho, Valentín by it, the low table on his line with the letter half written."""
    far = plane.FAR
    out = trees(p, 'rancho tree', ((20700, 'Palm05', 0.9, False), (22300, 'BP141GUASIMA', 0.86, True), (23300, 'Palm03', 0.88, True)))
    out.append(standing("marti's rancho", RANCHO_X, 'BP339RANCHO', 0.996, far - 10))
    out.append(street('valentin', RANCHO_X - 200, TABLE_X + 300, 0, [dict(Rig='BP1157MAMBIC', X=RANCHO_X + 420, Back=36, Stays=True, FlipX=True)]))
    out.append(p.on_line('the low table', TABLE_X, 'BP1785MESITA', sink=6, Passable=True))
    out.append(p.on_line('the cajon at the table', TABLE_X - 90, 'BP1943CAJONHANDLE', sink=4, Passable=True))
    return out


def end_river(p):
    """The Contramaestre at the end, risen and turbid: its shallows waded, its channel too deep, which carries him back."""
    out = [dict(kind='water', Id='the shallows of the risen river', Position=[END_SHALLOWS[0], SURFACE], Size=[END_SHALLOWS[1] - END_SHALLOWS[0], 44], Look='Clear', Hue='Mud',
                Shore=True, Wade=True, Shallow='#8A7050', Deep='#4A3A28', SeeDepth=40, Face=18, TextureName='GR019', Scale=1, Intent='Water'),
           dict(kind='water', Id='the risen river', Position=[END_SHALLOWS[1], SURFACE], Size=[END - END_SHALLOWS[1], END_BED - SURFACE], Bed=True, Look='Clear', Hue='Mud',
                Shore=True, Current=26, DriftTo=END_SHALLOWS[1] - 50, Buoyancy=4700, Shallow='#7A5A3A', Deep='#3A2A1E', SeeDepth=40, Face=30, Reflect=0.5,
                Foam=0.4, TextureName='GR019', Scale=1, Intent='Water')]
    return out


#--- What is said, where (DIARIO.md, 13 to 17 May): the diary in its voice, written into the world; the days to the log (Narration);
#--- a thought with no voice. *Verify* the composed lines against the CEM 2014 text before the release.
CAPTIONS = [
    (400, 'day.13', '13 de mayo. Por los potreros, hacia el Contramaestre.', 'Narration'),
    (CREST_X - 200, 'dosrios.confluence', 'Se encuentran los dos ríos: el Contramaestre entra allí al Cauto.', 'Diary'),
    (GROVE[0] + 400, 'bellito.grove', 'Arboleda oscura, y una gran ceiba.', 'Diary'),
    (RAIN[0] + 200, 'day.14', '14 de mayo. Llueve.', 'Narration'),
    (RAIN[0] + 700, 'desistimiento', '¿Hasta qué punto será útil a mi país mi desistimiento?', 'Diary'),
    (BALSEROS[0] + 200, 'balseros', 'Los balseros no pueden echar a andar su madera.', None),
    (11400, 'day.15', '15 de mayo.', 'Narration'),
    (POOL[0] + 160, 'bath', 'El baño en el Contramaestre: la caricia del agua que corre: la seda del agua.', 'Diary'),
    (CAMP[0] + 300, 'day.16', '16 de mayo. En casa de Rosalío Pacheco. Marcos, el dominicano: "¡Hasta sus huellas!"', 'Narration'),
    (GOMEZ_X - 900, 'day.17', '17 de mayo.', 'Narration'),
    (ROSALIO_X - 150, 'rosalio', 'Rosalío, con el fango a la rodilla: "por Ud. doy mi vida".', 'Diary'),
    (ROSA_X - 150, 'rosa.moreno', 'Rosa Moreno, a su hijo: "allí murió tu padre: ya yo no puedo ir: tú ve".', 'Diary'),
    (RANCHO_X + 200, 'valentin', 'Está muy turbia el agua crecida del Contramaestre, y me trae Valentín un jarro hervido en dulce, con hojas de higo.', 'Diary'),
    (TABLE_X - 500, 'day.18', '18 de mayo.', 'Narration'),
]

#--- The letter to Manuel Mercado (Wikisource, "Campamento de Dos Ríos, 18 de mayo de 1895"), written into the world line by line as he
#--- sits at the table, and left where the transcription leaves it, with no stop. (seconds after he sits, line, seconds shown)
LETTER = [(1.5, 'Campamento de Dos Ríos, 18 de mayo de 1895.', 4.0), (6.0, 'Mi hermano queridísimo:', 3.5),
          (10.0, 'ya estoy todos los días en peligro de dar mi vida por mi país, y por mi deber', 7.0), (18.0, 'Hay efectos de tan delicada honestidad', 5.0)]


def signals():
    triggers, reactions = [], []
    for x, signal, line, voice in CAPTIONS:
        triggers.append(dict(Position=[x, -2000], Size=[120, 3200], OnEnter=signal, Once=True))
        reactions.append(dict(On=signal, Text=line, TextSeconds=5.0 if len(line) > 60 else 4.0, **({'Voice': voice} if voice else {})))
    #--- Gómez rides out as Martí comes up to him.
    triggers.append(dict(Position=[GOMEZ_X - 280, -2000], Size=[80, 3200], OnEnter='gomez.leaving', Once=True))
    reactions += [dict(On='gomez.leaving', Text='El General sale con cuarenta caballos, tras el convoy de Bayamo. Yo me quedo a escribir.', TextSeconds=5.0, Voice='Narration'),
                  dict(On='gomez.leaving', Delay=2.2, Publish='gomez.rides')]
    #--- The page in the hollow is told as he takes it (Items.json); the limb stops him at the root.
    g = round(line_y(TRUNK_X))
    #--- The table: he sits, the letter is written, it stops; the fade, and the next card.
    triggers.append(dict(OnUse='letter.write', Verb='write', Once=True, Position=[TABLE_X - 120, g - 200], Size=[220, 200]))
    reactions.append(dict(On='letter.write', Sits=True))
    for t, line, secs in LETTER:
        reactions.append(dict(On='letter.write', Delay=t, Text=line, TextSeconds=secs, Voice='Diary'))
    last = LETTER[-1][0] + LETTER[-1][2]
    reactions += [dict(On='letter.write', Delay=last, Fade=3.0, FadeHold=2.5), dict(On='letter.write', Delay=last + 3.5, EndsChapter=True)]
    return triggers, reactions


def backdrop():
    """The potreros of the two rivers (0022, backdrop_l11.py): the Sierra Maestra far off, the potreros and palms, the monte nearer."""
    def layer(rate, name, fade, n=4):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type='Top', Scale=0, StretchToDesignWidth=False, Fade=fade)
    return plane.lifted([layer(0.12, 'Layer0', 0.22), layer(0.38, 'Layer1', 0.10), layer(0.6, 'Layer2', 0.04), kit.far_grass()])


#--- The days, by mood span [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: the 13th dry, the grove dark, the 14th
#--- in the rain (the chapter's), the 15th in the sun, the 16th and 17th in the rain again, the 18th quiet and grey.
MOODS = [[0, RAIN[0], 600, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
         [GROVE[0] + 200, GROVE[1] - 200, 500, 0.78, 0.12, 0.3, 0.0, 0.0, 0.25],
         [RAIN[1], CAMP[0] + 200, 600, 1.0, 0.0, 0.0, 0.25, 0.0, 0.3],
         [CAMP[1], END, 600, 0.88, 0.06, 0.15, 0.0, 0.25, 0.0]]


def main():
    write_plan()
    triggers, reactions = signals()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Dos Rios',
        Chapter=dict(Place='Dos Ríos', Date='13 al 18 de mayo de 1895', Epigraph='La seda del agua.', SignatureInk='rojo', Carries=CARRIES, CardSeconds=4.0,
                     CombatEnabled=True, Next='L12', Rain=0.6),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (2400, 4000, 6800, 8600, 11400, 13800, 16000, 18200, 20400)],
        DeathY=1470, BottomY=1220, Deeps=[[SHALLOWS[0] - 40, CHANNEL[1] + 20], [POOL[0] - 40, POOL[1] + 40], [END_SHALLOWS[0] - 40, END]], TopY=-800, Framing=640,
        Haze='#E6E8DA', CueName='Super_Metroid_Maridia_Sandy_Desert', Triggers=triggers, Reactions=reactions, BackGroundList=backdrop(), WorldObjects=[],
        Moods=MOODS,
        Reveals=[dict(From=CREST_X - 700, To=CREST_X + 500, Zoom=0.75, Above=860), dict(From=SHALLOWS[0] - 200, To=CHANNEL[1] + 200, Zoom=0.85, Above=780)],
    )
    treads = kit.ground(level, [PLAN], 790)
    p = kit.Place(level)
    level['WorldObjects'] += potreros(p) + grove(p) + rain_walk(p) + crossing(p) + bath(p) + camp(p) + letter(p) + end_river(p)
    level['WorldObjects'] += treads
    kit.write(level, 'L11')


main()
