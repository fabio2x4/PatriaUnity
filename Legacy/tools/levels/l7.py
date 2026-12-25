"""Builds L7, Arroyo Hondo y el Jaibo, 25 April 1895, played as Gomez since 2026-12-06 (CHAPTERS_PLAN.md 2026-12-04: Arroyo Hondo and the march to the Jaibo were two
chapters on the same day, now one): the monte of Arroyo Hondo first (l7_arroyo.py, x 0 to l7_arroyo.WIDTH), then el cañaveral
(COUNTRYSIDE_PLAN.md), a long flat walk across the cane plains in daylight, the far mountains the only high ground, then the ingenio.
Writes PMGuanabo2x4/Content/Levels/L7.json whole, and the grounds' plans art/ballpen/plans/L7_arroyo.json and L5_canaveral.json.

The cañaveral and the ingenio are laid in their own x, below, as they were built, and the whole of them is moved east by
l7_arroyo.WIDTH before the monte is laid in front (shifted()). West to east, in the cañaveral's own x:
- 0-2400 the monte's edge: the last trees, the first cane behind; a patch of guao across his line at GUAO (game x), cut down with the
  machete (kit.patch).
- 2400-5600 a sitio: the double bohío, the well, a plank bohío, hens, the boxed cart, the vega's tobacco house, the plow, a white ox grazing.
- 5600-9600 the guardarraya: a rutted road between walls of standing cane, palms down it, cane swaying in front.
- 9600-13600 the cut field: a patch of marabú closing the road into it (MARABU), trash underfoot, the loaded cart with its yoked pair, the empty one, cut cane, the pump at the field's edge.
- 13600-16400 lying around: a rotting cart, a wheel, a fallen plow, a yoke, a dark ox grazing; a choza and its well; a tobacco house far off.
- 16400-19300 back into the cane, his guitar head standing in it at GUITAR (tools/drawings/guitar.py): its mouth opens and miel de purga
  falls to his line and pools there, holding his feet; then the ingenio (l7_ingenio.py, INGENIO_PLAN.md): its batey, the casa de calderas
  in by the hoist rope, its halls, up through a hatch and over its roofs, the drop into the flooded batey, and the camp past it, where Gómez sits down by Martí to end it.
Art: tools/ballpen/countryside.py (BP381-BP418, the ox rig BP402-BP404), tools/ballpen/arroyo.py (BP1360-BP1363), backdrop_l7.py (0013). Run:
    py tools/levels/l7.py
    py tools/ballpen/build.py <the BP420-BP458 and BP1364-BP1375 ground pieces> --register
    py tools/ballpen/build.py <the L7VERGE cards it prints> --register   (the verge behind the tread, tools/ballpen/verge.py)
"""
import json
import math
import os
import sys

import kit
import verge
import l7_arroyo as arroyo
import l7_ingenio as ingenio
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

AT, PIECES, W = 0, 13, 1600
END = AT + PIECES * W
#--- The cane in front is printed larger, so its feet run out of the bottom of the view past the lift of its depth.
NEAR = 1.4

#--- The spans, [from, to] in x, where the view may sink to BottomY: the flood, whose bed is under his line.
PITS = [[ingenio.art.MUD[0] - 300, ingenio.art.MUD[1] + 300]]

#--- The cane stops short of the ingenio's batey; the chapter ends past the flood (l7_ingenio.py).
CANE_END = 19300
ENDS_AT = ingenio.ENDS_AT
N = 420
PLAN = kit.plan('L5_canaveral')
FOLDER = '0013'
#--- His palms down the road and in the cut field, in turn, so no two neighbours are the same drawing.
#--- How far the wood head stands above where behind() would sink it (Fabio, 2026-11-22: "too low", its strings' foot hidden).
HEAD_RAISE = 27
PALMS = ('Palm05', 'Palm02', 'Palm04', 'Palm06', 'Palm03', 'Palm02', 'Palm05', 'Palm04', 'Palm06', 'Palm03', 'Palm02')
#--- Rows under a palm's trunk that are only grass strokes, sunk into the tread (Palm03's foot as l1.py stands it).
PALM_SINK = {'Palm03': 40}
#--- His guitar head in the cane (Fabio, 2026-11-25): where it stands, how far behind his line its foot is, the cane kept off his line
#--- round it so the pool and the pour are seen, and the view drawn back over it so the whole head shows.
GUITAR = 17200
GUITAR_DEPTH = 0.9
#--- Baked at 0.2 it stands 1160 tall: its foot sunk this far into the cane, so the view frames the head close and his hatching holds.
GUITAR_SINK = 280
GUITAR_ABOVE = 880
GUITAR_CLEAR = (16900, 17650)
#--- The big cane in front slides past faster than the world: kept off a wider span, or it hides him at the pour.
GUITAR_FRONT_CLEAR = (16300, 18000)
#--- The bee-cat: where it waits, and the stretch of road it holds.
BEECAT = (7600, 5800, 9400)

#--- The walk line: nearly flat, long easy waves, 690 give or take 8, low in the view as Trine 2 has it (Fabio, 2026-11-06).
def line_y(x):
    wave = 690 + 6 * math.sin(2 * math.pi * x / 5200) + 3 * math.sin(x / 1300 + 1)
    #--- Flat by the ingenio's batey, where the mill's rails are laid.
    t = min(max((x - 19200) / 300, 0.0), 1.0)
    return int(round(wave + (690 - wave) * t))


#--- The batey opens out deep before the casa de calderas (the plane has depth), so its west gable's far corner, drawn in the church's
#--- lens (tools/ballpen/casa.py), stands on it: from the cane's tread at 19400 to YARD over his line by 19800, on to the west wall.
YARD = 170
YARD_DEPTH = [[0, 34, 42], [200, 34, 42], [600, YARD, 42], [1600, YARD, 42]]


STRETCHES = [(0, 'The monte\'s edge'), (2400, 'A sitio'), (5600, 'The guardarraya'), (9600, 'The cut field'), (13600, 'Lying around'), (16400, 'Back into the cane')]


def stretch(x):
    return [name for x0, name in STRETCHES if x0 <= x][-1]


#--- The tread's far edge takes a share of the cane fields' colour behind it (verge.land at the far edge) and tussocks.
VERGE = dict(Land=[48, 124, 117], Blend=0.25)
#--- The verge (tools/ballpen/verge.py) behind the monte and the cane in the game's x, up to the batey; kept down to its tussocks in front of
#--- the wood head's strings and the guitar head's pour.
VERGE_SPANS = [[0, arroyo.WIDTH + 19200]]
VERGE_LOW = [[arroyo.WIDTH + 1380, arroyo.WIDTH + 1800], [arroyo.WIDTH + GUITAR_CLEAR[0], arroyo.WIDTH + GUITAR_CLEAR[1]]]


def write_plan():
    pieces = []
    for k in range(PIECES):
        x0 = AT + k * W
        mid = x0 + W / 2
        cut = 9600 <= mid < 13600
        pieces.append(dict(Stem=f'CN{chr(65 + k)}', Word='EARTH', Id=f'the canaveral {k}', Note=f'L5, el cañaveral: {stretch(mid).lower()}, the plain near flat.',
                           Line=[[x, line_y(x0 + x)] for x in range(0, W + 1, 200)], Paper='umber', Tread={'Paper': 'ocre'},
                           Ground={'Roots': 2}, **({'Grass': False} if cut or x0 >= 19200 else {}),
                           **({'TreadDepth': YARD_DEPTH} if x0 == 19200 else {})))
    #--- The road's face deep, as if seen more from above, its earth blotched, worn into two ruts, clods lying on it.
    plan = dict(X=AT, N=N, Width=W, TreadFar=34, TreadNear=42, TreadOp=dict(Patch=0.28, Ruts=[0.3, 0.68], Clods=22), Pieces=pieces, Verge=VERGE)
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write('\n')


def ox(id_, x, ground, coat='BP402OXBODY', **kw):
    """An ox standing on the ground at x, 0.75 of its drawing, which puts its withers at his chest."""
    return kit.creature(id_, 'Ox', x, ground(x), coat, Scale=kw.pop('Scale', 0.75), Passable=True, **kw)


#--- The standing field behind his line, its ends drawn (kit.cane_wall, shared with L9).
wall = kit.cane_wall


def palm(p, id_, x, tex, depth, flip):
    """One of his palms behind his line, its trunk's foot on the tread."""
    o = p.behind(id_, x, tex, depth, flip)
    o['Position'][1] += PALM_SINK.get(tex, 0)
    return o


def head(p):
    """His wood head (natural scan) as a machine breathing smoke (tools/drawings/woodhead.py), raised so its strings' foot clears the tread."""
    #--- Its picture is baked at the machine's Density (3 since 2026-11-25), so it stands at its game size, a third of the picture's.
    density = json.load(open(pictures.rig('WoodHead.machine.json'), encoding='utf-8')).get('Density', 1)
    o = p.behind('canaveral wood head', 1580, 'WoodHeadBase', 0.9, Scale=1 / density)
    return kit.creature('canaveral wood head', 'Machine', 1580, o['Position'][1] - HEAD_RAISE, 'WoodHeadBase', Depth=0.9)


def edge(p):
    """The monte's edge: the last trees, flowers on his line, the first cane behind and swaying in front."""
    g = p.ground
    out = [p.behind('canaveral ceiba', 380, 'BP090CEIBA', 0.82), p.behind('canaveral guasima', 1250, 'BP141GUASIMA', 0.86, True),
           p.behind('canaveral yagruma', 1900, 'BP091YAGRUMA', 0.8),
           head(p)]
    for k, (x, tex) in enumerate(((700, 'BP053BROMELIA'), (1100, 'BP054FLOWERS'), (1650, 'BP053BROMELIA'))):
        out.append(p.on_line(f'canaveral edge plant {k}', x, tex, Passable=True))
    out.append(kit.still('canaveral front fern', 900, g(1100) - 370, 'BP068TREEFERN', Depth=1.3, Sway=1.2))
    out.append(p.front('canaveral front cane 0', 2250, 'BP411CANA2', 1.3, 1.4, 420, NEAR))
    return out


def sitio(p):
    """The sitio: the double bohío, its well with the pulley, a plank bohío; hens; the boxed cart, its pértiga on the forked stick;
    the vega's tobacco house behind, the plow at a furrow, a white ox grazing."""
    g = p.ground
    out = wall(p, 'canaveral wall sitio', 2500, 3600, 0.72, 0.85) + [
           p.behind('canaveral tabaco', 4700, 'BP386TABACO', 0.9),
           p.on_line('canaveral bohio doble', 2600, 'BP385BOHIODOBLE', Passable=True),
           p.on_line('canaveral well', 3400, 'BP390POZO', Passable=True),
           p.on_line('canaveral bohio tabla', 3720, 'BP384BOHIOTABLA', Passable=True),
           p.on_line('canaveral cart caja', 4260, 'BP396CARRETACAJA', Passable=True),
           p.on_line('canaveral cart caja stick', 4846, 'BP394HORQUETA', Passable=True),
           p.on_line('canaveral plow', 5300, 'BP399ARADO', Passable=True)]
    for k, (x, tex) in enumerate(((3330, 'BP145GALLINA'), (3600, 'BP146GALLINAB'), (3660, 'BP145GALLINA'))):
        out.append(kit.creature(f'canaveral hen {k}', 'Perch', x, g(x + 23) - 34, tex, Frames=4, Startle=200, Pace=240))
    out.append(ox('canaveral white ox', 5080, g))
    out.append(p.front('canaveral front cane 1', 3150, 'BP410CANA1', 1.35, 1.3, 400, NEAR))
    return out


def guardarraya(p):
    """The guardarraya: the far wall of standing cane down the whole of it, palms down the road, cane on his line and swaying in front."""
    out = wall(p, 'canaveral wall road', 5600, 8000, 0.85)
    for k, x in enumerate(range(5750, 9600, 520)):
        out.append(palm(p, f'canaveral palm road {k}', x, PALMS[k], 0.93, k in (1, 2, 5, 7)))
    for k, x in enumerate(range(5900, 9500, 610)):
        tex = ('BP412CANA3', 'BP411CANA2', 'BP414CANAFLOR', 'BP413CANA4')[k % 4]
        out.append(p.on_line(f'canaveral cane road {k}', x, tex, sink=10, Passable=True))
    for k, x in enumerate(range(6100, 9500, 760)):
        out.append(p.front(f'canaveral front cane road {k}', x, ('BP412CANA3', 'BP410CANA1', 'BP413CANA4')[k % 3], 1.3 + 0.05 * (k % 3), 1.5, 420, NEAR))
    out.append(beecat())
    return out


def beecat():
    """His bee-cat (tools/drawings/beecat.py, 2026-11-22) over the guardarraya: it waits high over the road, out of view, and comes down
    at him once he is on it, swooping, resting low and climbing; kicks, punches and stones drive it off after Hits."""
    return kit.creature('canaveral beecat', 'BeeCat', BEECAT[0], line_y(BEECAT[0]) - 950, 'BeeCatBody', Scale=0.5, MinX=BEECAT[1], MaxX=BEECAT[2],
                        WakesAtX=BEECAT[1] + 300, Pace=260, Hits=4, Damage=12)


def cut_field(p):
    """The cut field: the trash along his line, the standing cane further back; the loaded cart with its yoked pair standing at the
    pértiga, the empty one waiting on its stick with the yoke in the grass, cut cane in bundles and heaps, the pump at the edge."""
    g = p.ground
    #--- The standing cane further back here, so the plain opens out and the mountains show; printed at the size seen there.
    out = wall(p, 'canaveral wall cut', 9700, 12400, 0.55, 0.6)
    for k, x in enumerate((9900, 11300, 12700)):
        out.append(palm(p, f'canaveral palm cut {k}', x, PALMS[8 + k], 0.9, k == 1))
    for k, x in enumerate(range(9600, 13600, 1600)):
        out.append(p.on_line(f'canaveral trash {k}', x, 'BP418PAJA', sink=6, Passable=True))
    #--- The loaded cart, and its pair yoked at the pértiga's end: the far ox a hair behind the near one, the yoke between their heads.
    cart_x = 10200
    #--- A hair behind his line, so the near ox stands in front of its pértiga and the far one behind it.
    out.append(p.on_line('canaveral cart loaded', cart_x, 'BP395CARRETACARGA', Passable=True, Depth=0.99))
    ox_x = cart_x + 590
    out.append(ox('canaveral yoked ox far', ox_x + 26, lambda x: g(x) - 8, 'BP403OXBODY', Yoke='canaveral yoke', Depth=0.97))
    out.append(ox('canaveral yoked ox near', ox_x, g, 'BP402OXBODY', Yoke='canaveral yoke'))
    out += [p.on_line('canaveral cart empty', 11700, 'BP394CARRETACANA', Passable=True),
            p.on_line('canaveral cart empty stick', 12370, 'BP394HORQUETA', Passable=True),
            p.on_line('canaveral yoke', 12460, 'BP401YUGO', Passable=True)]
    for k, x in enumerate((11250, 12800, 13150)):
        out.append(p.on_line(f'canaveral cut cane {k}', x, 'BP417CANACORTADA', Passable=True))
    out.append(p.on_line('canaveral pump', 13300, 'BP393BOMBACANOA', Passable=True))
    return out


def lying(p):
    """Lying around: what is left at a field's edge, a dark ox grazing among it; a choza and its poorer well; a tobacco house far off."""
    g = p.ground
    out = [p.behind('canaveral tabaco far', 14500, 'BP387TABACOLARGO', 0.7, Scale=0.6),
           *wall(p, 'canaveral wall lying', 13700, 14200, 0.78, 0.85),
           p.on_line('canaveral cart rotting', 13800, 'BP397CARRETAROTA', Passable=True),
           p.on_line('canaveral wheel', 14550, 'BP398RUEDA', sink=4, Passable=True),
           p.on_line('canaveral plow fallen', 14950, 'BP400ARADOCAIDO', sink=4, Passable=True),
           p.on_line('canaveral yoke lying', 15380, 'BP401YUGO', Passable=True),
           p.on_line('canaveral choza', 15900, 'BP383CHOZA', Passable=True),
           p.on_line('canaveral choza well', 15620, 'BP391POZOB', Passable=True)]
    out.append(ox('canaveral dark ox', 15200, g, 'BP403OXBODY', FlipX=True))
    out.append(p.front('canaveral front cane 2', 14200, 'BP411CANA2', 1.3, 1.3, 420, NEAR))
    return out


#--- What the machete cuts stands in patches (Fabio, 2026-12-23), one of guao and one of marabú, clear of the heads: x, kind, scale, blows.
#--- The marabú, in the cañaveral's x, where the road ends and the cut field opens.
MARABU = [(9660, 'marabu', 0.85, 1), (9785, 'marabu', 1.0, 2), (9915, 'marabu', 0.9, 1), (10040, 'marabu', 1.05, 2)]


def wild(p):
    """The plain's own (BEATS_PLAN.md, 2026-12-15), in the cañaveral's x: the marabú at the mouth of the cut field; in it a
    cajón by the empty cart the machete breaks open, mangoes in it, and a jabalí rooting in the cut cane past it that a thrown mango
    takes; stones by the rotting cart, and jíbaros asleep by the choza."""
    g = p.ground
    out = kit.patch('canaveral marabu', 'canaveral.marabu', MARABU, line_y)[0]
    cw, ch = kit.size('BP1938CRATEMOLASSES')
    out.append(kit.crate('canaveral cajon', 11480, round(line_y(11480 + cw // 2)) - ch + 4, 'BP1938CRATEMOLASSES', holds='canaveral cajon.open'))
    fh = kit.size('BP1522MANGOFRUIT')[1]
    for k, x in enumerate((11500, 11550)):
        out.append(kit.pickup(f'canaveral mango {k}', x, round(line_y(x)) + 4 - fh, 'BP1522MANGOFRUIT', Item='mango', HiddenUntil='canaveral cajon.open'))
    out.append(kit.jabali('canaveral jabali', 12650, round(g(12650)), 12100, 13400))
    out.append(kit.stones('canaveral stones', 14100, round(g(14150)) - 40))
    out += kit.jibaros('canaveral jibaro', (15700, 15850), g, 14700, 16400)
    return out


def guitar(p):
    """His guitar head (natural scan) as a machine just behind his line, in front of the cane walls as the wood head stands: its mouth opens on a
    slow breath and pours miel de purga that falls to his line and pools there, holding his feet; the cords from its ears swing."""
    x = GUITAR - kit.size('GuitarBase')[0] // 2
    o = p.behind('canaveral guitar head', x, 'GuitarBase', GUITAR_DEPTH)
    return kit.creature('canaveral guitar head', 'Machine', x, o['Position'][1] + GUITAR_SINK, 'GuitarBase', Depth=GUITAR_DEPTH)


def back_in(p):
    """Back into the cane: tall cane on his line on both hands, closing in, and in front, to the end; clear round the guitar head."""
    clear = lambda x: not GUITAR_CLEAR[0] <= x <= GUITAR_CLEAR[1]
    out = wall(p, 'canaveral wall east', 16500, CANE_END, 0.88) + [guitar(p)]
    for k, x in enumerate(range(16500, CANE_END - 100, 290)):
        tex = ('BP411CANA2', 'BP412CANA3', 'BP410CANA1', 'BP413CANA4', 'BP414CANAFLOR')[k % 5]
        if clear(x):
            out.append(p.on_line(f'canaveral cane east {k}', x, tex, sink=10, Passable=True))
    for k, x in [(k, x) for k, x in enumerate(range(16600, CANE_END - 400, 520)) if not GUITAR_FRONT_CLEAR[0] <= x <= GUITAR_FRONT_CLEAR[1]]:
        out.append(p.front(f'canaveral front cane east {k}', x, ('BP413CANA4', 'BP411CANA2', 'BP412CANA3')[k % 3], 1.28 + 0.06 * (k % 3), 1.6, 430, NEAR))
    return out


def backdrop():
    def layer(rate, name, fade, n=4, kind='Top'):
        return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type=kind, Scale=0, StretchToDesignWidth=False, Fade=fade)
    return ingenio.backdrop([layer(0.12, 'Layer0', 0.22), layer(0.22, 'LayerCld', 0.35), layer(0.38, 'Layer1', 0.10), layer(0.6, 'Layer2', 0.04)], kit.cane_tops())


#--- Every field that holds a world x, by where it sits: the level's, a span's ends, an object's.
X_LISTS = ('Deeps', 'Bare', 'Darks')
X_PAIRS = {'Reveals': ('From', 'To'), 'Rooms': ('From', 'To'), 'Thresholds': ('X', 'At', 'Anchor')}
X_POINTS = ('Position', 'DisplacementTo', 'HangsFrom', 'Pivot')
X_FIELDS = ('MinX', 'MaxX', 'WakesAtX')


def shifted(level, dx):
    """Moves everything in the level dx east: the cañaveral and the ingenio as they were built, to stand past the monte of Arroyo Hondo.
    A backdrop layer's cut from 0 still starts at 0, so the monte has the plain's sky."""
    level['PlayerStart'][0] += dx
    for c in level['Checkpoints']:
        c[0] += dx
    for key in X_LISTS:
        for span in level.get(key, []):
            span[0] += dx
            span[1] += dx
    for key, names in X_PAIRS.items():
        for e in level.get(key, []):
            for n in names:
                if n in e:
                    e[n] += dx
    for t in level['Triggers']:
        t['Position'][0] += dx
    for light in level.get('Lights', []):
        light['Position'][0] += dx
    for e in level.get('Emitters', []):
        e['Position'][0] += dx
    for layer in level['BackGroundList']:
        if 'Cut' in layer:
            layer['Cut'] = [layer['Cut'][0] + dx if layer['Cut'][0] else 0, layer['Cut'][1] + dx] + layer['Cut'][2:]
        if 'Shown' in layer:
            layer['Shown'] = [layer['Shown'][0] + dx, layer['Shown'][1] + dx] + layer['Shown'][2:]
    #--- A point two objects share (the hoist's wheel, which board and counterweight both hang from) is moved once.
    moved = set()
    for o in level['WorldObjects']:
        for n in X_POINTS:
            if isinstance(o.get(n), list) and id(o[n]) not in moved:
                moved.add(id(o[n]))
                o[n][0] += dx
        for n in X_FIELDS:
            if n in o:
                o[n] += dx
        for st in o.get('Stations') or []:
            for n in ('X', 'Anchor'):
                if st.get(n) is not None:
                    st[n] += dx


#--- The guao across his line where the monte gives way to the cane: x in the game's, past the monte of Arroyo Hondo.
GUAO = [(6560, 'guao', 0.95, 1), (6665, 'guao green', 1.05, 2), (6775, 'guao', 1.05, 2), (6880, 'guao green', 0.95, 1)]


#--- Played as Gómez since 2026-12-06 (Fabio: Martí, Gómez, then Martí again confused); Martí waits at the camp past the flood.
GOMEZ = 'SS004GOMEZ'
MARTI = 'SS003MARTI'
CAMP_LINE = 'Ahora hurgo el jolongo y saco de él la medicina para los heridos.'
#--- The chapter ends on Gómez sitting down by Martí under the tree (2026-12-14), the 25th's camp line over them.
TREE_LINE = 'El campamento ya duerme al pie de un árbol grande.'


def camp(level, dx):
    """The night's camp on the plain past the flood, in the chapter's final x: a ceiba behind, Martí under it turning to Gómez, his line."""
    place, end = kit.Place(level), ENDS_AT + dx
    x = end - 200
    g = round(place.ground(x))
    level['WorldObjects'] += [place.behind('camp ceiba', x - 300, 'BP090CEIBA', 0.84),
                              kit.creature('marti at the camp', 'Leader', x, g, MARTI, FlipX=True)]
    level['Triggers'] += [dict(Position=[x - 520, -2000], Size=[120, 3200], OnEnter='camp.jolongo', Once=True),
                          dict(Position=[x - 260, g - 200], Size=[200, 200], OnUse='camp.sits', Verb='sit', Once=True)]
    level['Reactions'] += [dict(On='camp.jolongo', Text=CAMP_LINE, TextSeconds=5.0, Voice='Diary'),
                           dict(On='camp.sits', Sits=True),
                           dict(On='camp.sits', Delay=1.5, Text=TREE_LINE, TextSeconds=4.5, Voice='Diary'),
                           dict(On='camp.sits', Delay=6.0, Fade=2.5, FadeHold=2.0), dict(On='camp.sits', Delay=9.0, EndsChapter=True)]


def main():
    write_plan()
    level = kit.level(
        LevelContentLocation=FOLDER, LevelName='Arroyo Hondo and the Jaibo',
        #--- Arroyo Hondo, "Jornada de guerra", and the march after it, 25 April 1895: the monte, the cane plain, the mill whistles at
        #--- dusk, the lights at the plain's end (CHAPTERS_PLAN.md: one chapter since 2026-12-04).
        Chapter=dict(Place='Arroyo Hondo y el Jaibo', Date='25 de abril de 1895', Epigraph='Jornada de guerra.',
                     Carries=['revolver', 'machete'], SignatureInk='ocre', CardSeconds=4.0, Dust=0.35, CombatEnabled=True, Next='L8', Player=GOMEZ),
        PlayerStart=[300, round(line_y(300)) - 168],
        Checkpoints=[[x, round(line_y(x)) - 175] for x in (3200, 6400, 9600, 12800, 16000)],
        TopY=ingenio.art.TOP_Y, Haze='#EFE7D6', DeathY=1470, **(dict(BottomY=1290, Deeps=PITS) if PITS else {}), CueName='Super_Metroid_Maridia_Sandy_Desert',
        Triggers=[],
        Reactions=[],
        BackGroundList=backdrop(),
        WorldObjects=[],
    )
    treads = kit.ground(level, [PLAN] + ingenio.write_plans(), 790)
    place = kit.Place(level)
    for lay in (edge, sitio, guardarraya, cut_field, lying, back_in, wild):
        level['WorldObjects'] += lay(place)
    after = ingenio.lay(level, place)
    level['WorldObjects'] += treads + after
    ingenio.shade(level)
    level.setdefault('Reveals', []).append(dict(From=GUITAR_CLEAR[0] - 200, To=GUITAR_CLEAR[1] + 100, Zoom=0.7, Above=GUITAR_ABOVE))
    shifted(level, arroyo.WIDTH)
    level['Checkpoints'] = arroyo.lay(level) + level['Checkpoints']
    level['PlayerStart'] = [300, round(arroyo.line_y(300)) - 168]
    camp(level, arroyo.WIDTH)
    plants, blows = kit.patch('the guao', 'arroyo.guao', GUAO, lambda x: line_y(x - arroyo.WIDTH))
    level['WorldObjects'] += plants
    level['Reactions'] += blows + kit.patch('', 'canaveral.marabu', MARABU, line_y)[1]
    names = verge.lay(level, 'L7', VERGE_SPANS, VERGE_LOW)
    print('  verge drawings:', ' '.join(names))
    kit.write(level, 'L7')


main()
