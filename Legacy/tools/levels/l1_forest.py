"""The coast road's woods, the deadfall and the forest in L1 (PATRIA 3.4e, milestone 9), from AT, W long, after the coast road.

Fabio, 2026-11-01: "postpone the night a bit, and add around 2000px more of similar stuff ... a pressure plate that releases a log hanging
from lianas that then falls and could hit the player if he is in the wrong spot, but it is also needed to pass a pit, then ... an area of
tall trees using the species from the area, but following exactly this dark forest in The Nightmare Before Christmas".
- The woods road (AT to FOREST): the dry woods as Montecristi's, then the deadfall. The pit is too wide to jump; he drops in, its west
  wall is low enough to climb back out, its east wall too high. A ceiba on the west lip holds a log out over the pit's deep end on two
  lianas, and a trip board on the pit's floor, its east end under the log, lets it go: trodden as he drops in, the log falls on him if he
  walks on, else beside him, and lying on the floor it is the step up the east wall, the only way over. It falls into the pit, never
  across it: a log across the lips sealed in whoever was below (Fabio, 2026-11-01: "if he falls down under the hung log, game gets stuck").
- The forest (FOREST to AT + W): straight trunks at every depth, washed toward a dark brown behind so they stand dark on the glow, which
  is the haze span and the mood's mist; the floor combed and swirled with the trunks' shadows long across it (forest.floor).
The art is tools/ballpen/forest.py's; the ground is art/ballpen/plans/L1_woods.json and L1_forest.json.
"""
import kit
from kit import still, creature, leaves, mist, size
import forest as art

WOODS = kit.plan('L1_woods')
FOREST_PLAN = kit.plan('L1_forest')

AT, W = 15200, 5200
FOREST = 17200
#--- The deadfall: the pit's lips, the ceiba's trunk, the log's west end over the deep end, and the trip board across the floor's flat
#--- part: dropped onto from the lip with care he lands west of the log; leapt onto running, under it.
PIT = (16500, 17100)
CEIBA_X = 16300
LOG_X = 16660
BOARD_X = 16540

#--- The forest's glow: [from, to, fall, saturation, mist, vignette, glow, rain kept, motes], and its haze.
GLOW = '#D7893A'
#--- l1_loma.py runs both on to the carboneros' camp.
MOOD = [FOREST - 200, AT + W - 50, 900, 0.95, 0.95, 0.4, 0.45, 1.0, 0.35]
HAZE = {'From': FOREST - 200, 'To': AT + W - 50, 'Fall': 900, 'Color': GLOW}
#--- The far trees go toward this instead of the glow, so they read as silhouettes; the back ones less far.
FAR_INK, BACK_INK = '#2B1A10', '#4A3020'

#--- The forest's trunks on his line and just behind it (0.9), in world x, each its own drawing on its foot (Fabio, 2026-11-03: "most of
#--- the trees look very similar"): uneven, a pair close here, a gap there, no two of a kind side by side. Thinned by about half on
#--- 2026-11-20 (Fabio: "too crowded, looks un-natural"), and only the species drawings now, none of the first flat trunks.
LINE_TRUNKS = [(17330, 'BP311FTCEIBA'), (17660, 'BP315FTALMACIGO'), (18040, 'BP317FTJAGUEY'), (18300, 'BP319FTLIANA'), (18860, 'BP321FTRIBBED'),
               (19260, 'BP313FTCAOBA'), (19640, 'BP311FTCEIBA'), (20060, 'BP317FTJAGUEY')]
MID_TRUNKS = [(17880, 'BP323FTCAOBAMID'), (18640, 'BP325FTCEIBAMID'), (19060, 'BP327FTJAGUEYMID'), (19480, 'BP323FTCAOBAMID'), (19900, 'BP325FTCEIBAMID')]
#--- A ceiba dead on its feet, on his line in a gap.
SNAG_X = 18530
#--- The far rows' trunks and the back rows', by turn: the ribbed, leaning and netted ones.
FAR_TRUNKS = ('BP330FTBACKLEAN', 'BP329FTBACKRIB', 'BP331FTBACKJAGUEY')
BACK_TRUNKS = ('BP329FTBACKRIB', 'BP331FTBACKJAGUEY', 'BP330FTBACKLEAN', 'BP331FTBACKJAGUEY', 'BP329FTBACKRIB')


def floor(piece):
    """The forest floor's combing, swirls and shadows, round the trunks standing on this piece, on its face and its top."""
    x0, gy, ty = piece['x'], piece['gy'], piece['ty']
    trunks = [(x + size(foot(tex))[0] / 2, size(foot(tex))[0] - 2 * art.FPAD) for x, tex in LINE_TRUNKS + MID_TRUNKS]
    trunks = [(x - x0, w) for x, w in trunks if x0 - 100 <= x < x0 + 1700]
    art.floor(piece['ground'], [[x - x0, y - gy + 20] for x, y in piece['line']], trunks, 1895 + x0)
    art.tread_floor(piece['tread'], [[x - x0, y - ty] for x, y in piece['line']], trunks, 1896 + x0)


def foot(tex):
    """The foot a forest trunk stands on: the new ones by name, the first ones by their card."""
    for old, new in (('BP284FTRUNKLINE', 'BP285FTFOOTLINE'), ('BP282FTRUNKMID', 'BP283FTFOOTMID')):
        if tex.startswith(old):
            return new + tex[len(old):]
    return tex + 'FOOT'


def woods(p):
    """The dry woods past the arroyo: almácigos in front and behind, a guayacán, a bayahonda, a cardón, a cana palm; parrots going over."""
    out = [p.behind('woods almacigo', 15300, 'BP235ALMACIGO', 0.88),
           p.behind('woods bayahonda', 15620, 'BP247BAYAHONDA', 0.93, True),
           p.behind('woods guayacan', 15880, 'BP240GUAYACAN', 0.9),
           p.behind('woods cardon', 16150, 'BP242CARDONB', 0.96),
           p.behind('woods cana', 17060, 'BP246CANA', 0.86, True),
           p.on_line('woods tuna', 15760, 'BP244TUNA', Passable=True)]
    for depth, tex, xs in ((1.25, 'BP232ALMACIGOFRONTA', (15450, 17120)), (1.5, 'BP233ALMACIGOFRONTB', (15980,))):
        for k, x in enumerate(xs):
            out.append(still(f'woods front almacigo {depth:g} {k}', x, 0, tex + p.card(), Depth=depth, Tall=True, FlipX=bool(k % 2)))
    for depth, xs in ((0.75, (15700, 16650)), (0.85, (15400, 16900))):
        for k, x in enumerate(xs):
            out.append(still(f'woods back almacigo {depth:g} {k}', x, 0, 'BP234ALMACIGOBACK' + p.card(), Depth=depth, Tall=True, FlipX=bool(k % 2)))
    out.append(p.front('woods maguey', 15560, 'BP245MAGUEY', 1.3, 0.8, 760))
    out.append(creature('woods cotorras', 'Flock', 16200, 150, 'BP071COTORRA', Scale=0.55, Depth=0.5, Count=6, Frames=2, Beats=6, Pace=320, WakesAtX=15400,
                        MinX=16200, MaxX=13800))
    out.append(leaves('woods leaves', 15300, 16300, -80, 640, 0.3))
    out.append(mist('woods dust', 15300, 540, 1800, 110, 0.9, 3, 0.16))
    return out


def deadfall(p, level):
    """The carboneros' deadfall over the pit: the ceiba, the log on its lianas, the trip board, the pit's far side behind the gap."""
    tw, th = art.DEADFALL_TREE
    tree_y = int(p.ground(CEIBA_X)) + 8 - th
    lw, lh = art.LOG
    out = [still('the deadfall ceiba', CEIBA_X - art.DEADFALL_TRUNK, tree_y, 'BP290DEADFALLCEIBA', Passable=True),
           #--- Hung: still until the board is trodden, then it falls, and it hurts while it falls.
           {'kind': 'pushable', 'Id': 'the deadfall log', 'Position': [LOG_X, art.LOG_BOTTOM - lh], 'TextureName': 'BP291DEADFALLLOG', 'Scale': 1, 'Intent': 'Pushable',
            'Hangs': True, 'FallsOn': 'deadfall.trips', 'ImpactSignal': 'deadfall.lands', 'Weight': 3.0, 'Hurts': 30},
           still('the deadfall lianas', LOG_X, art.LOG_BOTTOM - lh + 4 - art.LIANAS[1], 'BP292DEADFALLLIANAS', Passable=True, BreaksOn='deadfall.trips', BreaksInto='Vanish'),
           still('the deadfall liana ends', LOG_X, tree_y + art.LIMB_Y + 12, 'BP293DEADFALLENDS', Passable=True, HiddenUntil='deadfall.trips'),
           #--- The pit's far side, seen across the gap, so the cut is not a window on the sky.
           still('the pit far side', PIT[0] - 8, int(p.ground(PIT[0] - 20)) + 4, 'BP602PITBACK', Depth=0.995, Fade=0.45),
           creature('woods butterflies', 'Perch', CEIBA_X - 80, p.ground(CEIBA_X - 80) - 150, 'BP108BUTTERFLY', Frames=2, Hovers=True, Startle=120, Pace=200)]
    bw, bh = art.BOARD
    level['Triggers'].append(dict(Position=[BOARD_X, int(p.ground(BOARD_X + bw / 2)) + 4 - bh], Size=[bw, bh], OnEnter='deadfall.trips', Once=True,
                                  TextureName='BP294TRIPBOARD'))
    level['Reactions'] += [dict(On='deadfall.trips', Cue='smw_thud'),
                           dict(On='deadfall.lands', Cue='smw_thud', Shake=6.0)]
    level['Deeps'].append([PIT[0] - 80, PIT[1] + 80])
    return out


def trees(p):
    """The forest at every depth: far rows of bare crowns, far and back trunks washed dark, trunks behind and on his line on their
    buttresses, and wide dark ones crossing the view in front."""
    out = []
    #--- One of each far row, placed so neither is in view yet over the deadfall.
    out.append(p.behind('forest far row', 19100, 'BP288FARWOOD', 0.42, HazeColor=FAR_INK, Fade=0.85, Scale=0.8))
    out.append(p.behind('forest far row b', 17933, 'BP289FARWOODB', 0.55, True, HazeColor=FAR_INK, Fade=0.8))
    out.append(p.behind('forest far row b 1', 18700, 'BP289FARWOODB', 0.55, HazeColor=FAR_INK, Fade=0.8, Scale=0.95))
    out.append(p.behind('forest far row b 2', 19300, 'BP289FARWOODB', 0.55, HazeColor=FAR_INK, Fade=0.8, Scale=0.9))
    #--- The far trunks, uneven, a glimpse of the glow between them (they stood every 70 here until 2026-11-20); drawn trunks, since with
    #--- no haze in this chapter (l1.clear) the flat BP280 ones stood as pale posts.
    for k, x in enumerate(range(17240, AT + W - 100, 230)):
        out.append(still(f'forest far trunk {k}', x + (k * 61) % 110 - 40, 0, FAR_TRUNKS[k % len(FAR_TRUNKS)], Depth=0.62, Tall=True,
                         HazeColor=FAR_INK, Fade=0.78, FlipX=bool(k % 2)))
    for k, x in enumerate(range(17380, AT + W - 140, 360)):
        out.append(still(f'forest back trunk {k}', x + (k * 83) % 140 - 50, 0, BACK_TRUNKS[k % len(BACK_TRUNKS)], Depth=0.78 - 0.04 * (k % 3), Tall=True,
                         HazeColor=BACK_INK, Fade=0.55, FlipX=bool(k % 2)))
    for k, (x, tex) in enumerate(MID_TRUNKS):
        o = p.behind(f'forest trunk 0.9 {k}', x, foot(tex), 0.9, bool(k % 2), Fade=0.12)
        o.update(TextureName=tex, Tall=True, Foot=foot(tex))
        out.append(o)
    #--- On his line: ceibas grey and thorned, caobas brown in plates, almácigos crimson and leaning, jagüeyes netted, one grown ribbed.
    for k, (x, tex) in enumerate(LINE_TRUNKS):
        fw, fh = size(foot(tex))
        out.append(still(f'forest trunk {k}', x, int(p.ground(x + fw / 2)) + 14 - fh, tex, Tall=True, Foot=foot(tex)))
    sw, sh = size('BP334FTSNAG')
    out.append(still('forest snag', SNAG_X, int(p.ground(SNAG_X + sw / 2)) + 12 - sh, 'BP334FTSNAG', Passable=True))
    #--- In front, dark but not black, so the pen still shows in them, as the film's near trunks keep their bark; the ribbed ones lighter
    #--- again, so their ribbing reads.
    for depth, x, tex, dark in ((1.25, 18350, 'BP332FTFRONTJAGUEY', 0.4), (1.5, 18950, 'BP333FTFRONTRIB', 0.5), (1.25, 19750, 'BP332FTFRONTJAGUEY', 0.45)):
        out.append(still(f'forest front trunk {depth:g} {x}', x, 0, tex, Depth=depth, Tall=True, Darkness=dark))
    #--- Low glowing mist between the rows, dust in the light, parrots going home over the crowns, the first bats.
    out.append(mist('forest mist far', 17300, 520, 3000, 130, 0.62, 2, 0.22))
    out.append(mist('forest mist near', 17400, 560, 3000, 110, 0.85, -3, 0.22))
    out.append(leaves('forest leaves', 17400, 20200, -80, 640, 0.15))
    #--- On over the loma and the garita.
    out.append(creature('forest cotorras', 'Flock', 18200, 110, 'BP071COTORRA', Scale=0.5, Depth=0.45, Count=7, Frames=2, Beats=6, Pace=300, WakesAtX=17600,
                        MinX=18200, MaxX=27000))
    out.append(creature('forest bats', 'Flock', 19500, 200, 'BP178MURCIELAGO', Scale=0.7, Depth=0.85, Count=8, Frames=2, Beats=8, Pace=170, WakesAtX=19000,
                        MinX=19500, MaxX=17800))
    return out


def lay(level):
    """Lays the woods road and the forest."""
    treads = kit.ground(level, [WOODS], 1200) + kit.ground(level, [FOREST_PLAN], 1200, floor)
    p = kit.Place(level)
    objs = woods(p) + deadfall(p, level) + trees(p)
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    #--- No grass on the forest floor: it is bare earth, combed.
    level['Bare'].append([FOREST + 100, AT + W - 100])
    level['Moods'].append(MOOD)
    level['Hazes'].append(HAZE)
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[16000, int(p.ground(16000)) - 168], [17800, int(p.ground(17800)) - 168]])
    print(len(objs), 'road objects')
