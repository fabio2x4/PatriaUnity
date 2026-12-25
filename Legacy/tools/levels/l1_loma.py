"""La loma, L1's coast road past the forest (PATRIA 3.4d, milestone 10), from AT, W long, after l1_forest.py.

Fabio, 2026-11-03: "go with the proposal, let's add all of that after the forest": the forest thinning at dusk, a rise with the first sight
of Cabo Haitiano's lights, one physical puzzle with more than one way through and nothing that strands him, a hidden page, the night
falling just before the town:
- The forest's edge (AT to CAMP): the last trunks, the carboneros' stumps and their stacked wood.
- The carboneros' camp (CAMP to FACE): the kiln smoking behind, the lean-to, sacks, and a cut stump, pushable.
- The loma's face at FACE, 340 high: out of a jump's reach. The stump pushed against it is a step to its lip; or the jagüey's aerial root,
  hanging from its west limb over the camp, caught with a jump and swung, lets him go onto the top. Either way back down is a drop.
- The lookout (FACE to DOWN): night coming on. The jagüey's roots climb to its high limb, where
  the carboneros' box sits above the view; pushed off its east end it breaks on the slope and the page is in it.
- The far side (DOWN to AT + W): down to the road on to the garita.
The art is tools/ballpen/carbonera.py's and forest.py's; the ground is art/ballpen/plans/L1_loma.json.
"""
import kit
from kit import still, creature, rope, leaves, mist, size, climb
import carbonera as art
import l1_forest as forest
import passage

PLAN = kit.plan('L1_loma')

AT, W = forest.AT + forest.W, 3000
CAMP, FACE, DOWN = 20900, 21560, 22060
TOP = 300
#--- The stump he pushes, about 360 short of the face, past the carboneros' cut stumps, and its scale (his Stump01, 190 high, at 0.7:
#--- a standing jump lands on it); the jagüey's trunk on the top; the root's length from its west knot.
STUMP_X, STUMP_SCALE = 21100, 0.7
JAGUEY_X = 21660
ROOT_LEN = 230
#--- The box on the high limb, short of its east end, and where it lands broken off the end: the page is there, short of the gates.
BOX_X = 22030
PAGE_X = 22250
#--- The night sky comes on from the forest's edge and is full on the far slope; the forest's glow goes at the camp; the town's night
#--- (seam.py) starts on the loma. l1.py lays the night from here.
NIGHT = 20500
GLOW_TO = CAMP
MOON_FROM = 21400


def edge(p):
    """The forest thinning out: two last trunks on his line and one behind, the carboneros' stumps and their wood, cotorras going home."""
    out = []
    for k, (x, tex) in enumerate(((20470, 'BP313FTCAOBA'), (20760, 'BP311FTCEIBA'))):
        fw, fh = size(tex + 'FOOT')
        out.append(still(f'loma edge trunk {k}', x, int(p.ground(x + fw / 2)) + 14 - fh, tex, Tall=True, Foot=tex + 'FOOT'))
    o = p.behind('loma edge trunk 0.9', 20620, 'BP327FTJAGUEYMIDFOOT', 0.9, Fade=0.15)
    o.update(TextureName='BP327FTJAGUEYMID', Tall=True, Foot='BP327FTJAGUEYMIDFOOT')
    out.append(o)
    for k, x in enumerate((20520, 20660, 20860)):
        out.append(still(f'loma edge back trunk {k}', x, 0, ('BP330FTBACKLEAN', 'BP281FTRUNKBACKBROWN', 'BP329FTBACKRIB')[k], Depth=0.78, Tall=True,
                         HazeColor=forest.BACK_INK, Fade=0.5))
    #--- The chopped stumps of L12 (trocha.py stump()), their roots sunk into the earth (2026-12-10, Fabio: the old BP335/BP336 were too plain).
    out += [p.on_line('loma stump 0', 20600, 'BP1623STUMP', sink=12, Passable=True),
            p.on_line('loma stump 1', 20900, 'BP1624STUMPB', sink=12, Passable=True),
            p.behind('loma woodpile', 20700, 'BP337LENA', 0.95),
            p.behind('loma stump behind', 21000, 'BP1623STUMP', 0.92, True)]
    out.append(creature('loma cotorras', 'Flock', 20900, 120, 'BP071COTORRA', Scale=0.5, Depth=0.5, Count=5, Frames=2, Beats=6, Pace=300, WakesAtX=20500,
                        MinX=20900, MaxX=23000))
    out.append(leaves('loma leaves', 20400, 21000, -80, 640, 0.12))
    return out


#--- The coast's limestone coming up through the forest's earth between the trunks, where the floor turns from ocre to the camp's pale ground
#--- (tools/ballpen/passage.py; Fabio, 2026-12-24): (x, texture, depth), 1 on his line; its foot browner to the west. No depth twice.
OUTCROPS = [(19975, 'BP1924KARSTB', 0.955), (20222, 'BP1924KARSTB', 1), (20290, 'BP1923KARSTA', 0.945), (20600, 'BP1925KARSTC', 0.935), (20985, 'BP1926KARSTD', 1),
            (21240, 'BP1925KARSTC', 0.965)]


def outcrops(p):
    return [p.on_line(f'loma outcrop {k}', x, tex, Passable=True) if d == 1 else p.behind(f'loma outcrop {k}', x, tex, d, Fade=0.0) for k, (x, tex, d) in enumerate(OUTCROPS)]


def camp(p, level):
    """The carboneros' camp under the loma: the kiln smoking, the lean-to, sacks, and the stump he can push to the face."""
    kw, kh = art.KILN
    kx = 21140
    kiln = p.behind('loma kiln', kx, 'BP338KILN', 0.96)
    out = [kiln,
           p.behind('loma rancho', 20980, 'BP339RANCHO', 0.9),
           p.on_line('loma sacks', 21300, 'BP340SACKS', Passable=True),
           p.behind('loma sacks behind', 21420, 'BP340SACKS', 0.95, True)]
    #--- The charcoal cart (BP341CARTSACKS) stood here until 2026-11-20: Fabio wanted one cart in the chapter, the batey's.
    #--- Heavy and uneven to push (Fabio, 2026-11-20): it catches and lurches. Its Box leaves out the root flare, so his hands meet the trunk.
    sw, sh = (round(v * STUMP_SCALE) for v in size('Stump01'))
    out.append({'kind': 'pushable', 'Id': 'the stump', 'Position': [STUMP_X, int(p.ground(STUMP_X + sw / 2)) - sh], 'TextureName': 'Stump01',
                'Scale': STUMP_SCALE, 'Intent': 'Pushable', 'Weight': 2.0, 'Drags': 0.85,
                'Box': [30, 3, 115, 187]})
    out.append(mist('loma smoke low', 20900, 520, 900, 110, 0.9, 2, 0.2))
    #--- The kiln's smoke, from its chimney and a vent: at its depth it stands where the picture is drawn while he is in front of it.
    level['Emitters'] = level.get('Emitters', []) + [
        {'Name': f'the kiln {k}', 'Position': [kx + sx, kiln['Position'][1] + sy], 'Shape': 'Smoke', 'DurationMs': 5200, 'Interval': [160, 280],
         'VelocityX': [0.05, 0.2], 'VelocityY': [-0.4, -0.2], 'RotationSpeed': [-0.005, 0.005], 'Acceleration': [0.003, 0], 'FadeIn': True, 'FadeOut': True,
         'ScaleFrom': 0.3, 'ScaleTo': 1.3 - 0.5 * k, 'ScaleStartMs': 300, 'Opacity': 90 - 40 * k, 'Always': True}
        for k, (sx, sy) in enumerate(art.KILN_SMOKE)]
    return out


def lookout(p, level):
    """The loma's top: the jagüey with its root over the camp and its high limb, the box on the limb, the page it holds."""
    tw, th = art.TREE
    tree_x = JAGUEY_X - art.TREE_TRUNK
    tree_y = int(p.ground(JAGUEY_X)) + 6 - art.TREE_GROUND
    knot = (tree_x + art.TREE_KNOT[0], tree_y + art.TREE_KNOT[1])
    limb = (tree_x + art.TREE_LIMB[0], tree_y + art.TREE_LIMB[1])
    lw, lh = art.LIMB
    rw, rh = art.ROOTS
    out = [still('the jaguey', tree_x, tree_y, 'BP342JAGUEY', Passable=True),
           rope('the jaguey root', knot, ROOT_LEN, 3),
           still('the jaguey limb', limb[0], limb[1], 'BP343JAGUEYLIMB', OneWay=True),
           climb('the jaguey roots', limb[0] + 6, limb[1] + 4, int(p.ground(limb[0] + 30)), rw, 'BP344JAGUEYROOTS'),
           #--- Up out of the view from the top; broken where it stands, or pushed off either end of the limb it falls far enough to break.
           kit.crate('the carboneros box', BOX_X, limb[1] - 90, 'BP1931CRATESPINE', holds='loma box.open'),
           {'kind': 'pickup', 'Id': 'the loma page', 'Position': [PAGE_X, 0], 'TextureName': 'PR091PAGE', 'Scale': 1, 'Intent': 'Pickup',
            'Page': 'trees', 'HiddenUntil': 'loma box.open'}]
    out[-1]['Position'] = [PAGE_X, int(p.ground(PAGE_X + 24)) - 62]
    #--- The bats out over the slope.
    out.append(p.behind('loma cana', 22420, 'BP246CANA', 0.88, True))
    out.append(p.behind('loma tuna', 22700, 'BP244TUNA', 0.96))
    out.append(creature('loma bats', 'Flock', 22200, 160, 'BP178MURCIELAGO', Scale=0.7, Depth=0.85, Count=6, Frames=2, Beats=8, Pace=170, WakesAtX=21800,
                        MinX=22200, MaxX=20600))
    level['Reactions'] += [dict(On='loma box.open', Cue='smw_thud')]
    return out


def lay(level):
    """Lays the forest's edge, the camp, the loma and its far side, and ends the forest's glow at the camp."""
    treads = kit.ground(level, [PLAN], 1200)
    p = kit.Place(level)
    objs = outcrops(p) + edge(p) + camp(p, level) + lookout(p, level)
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    #--- The forest's floor gives way to the camp's by the rock under it, over 1500, never in a line.
    passage.lay(passage.pieces_of(level, passage.L1_PIECES), passage.L1)
    for m in level['Moods']:
        if m[0] == forest.FOREST - 200:
            m[1] = GLOW_TO
    for h in level['Hazes']:
        if h['From'] == forest.FOREST - 200:
            h['To'] = GLOW_TO
    #--- The forest's bare floor runs on to the camp.
    for b in level['Bare']:
        if b[0] == forest.FOREST + 100:
            b[1] = CAMP - 100
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[20700, int(p.ground(20700)) - 168], [21920, int(p.ground(21920)) - 168]])
    print(len(objs), 'loma objects')
