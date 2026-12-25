"""Lays the rest of L3 in the cañada's recipe (PATRIA 3.4d, milestone 6): the hillside, the ridge, the hilltops and the farm, from the
cañada alta's end to the bohío, on the cañada's walk line.

- The ground is redrawn in ballpen (art/ballpen/plans/L3_hills.json) 100 lower than it stood, the hillside easing from 544 to 528 instead
  of climbing to 428, so the view frames him as it does in the gorge; past the hillside every beat keeps its shape, 100 lower.
- Las espinas: the outcrop and the thorn scrub as before, and a liana from a guásima's limb over the scrub, a second way over it.
- The ridge: the dry-stone wall the five hide behind at the noise, the limestone stack with the page under its crate, the gate.
- The hilltops: room, with an arroyo in a fold to wade, the sierra far off.
- The farm: the dog's yard and its fence, the bohío; plátanos, a mango, hens.

Every beat's prop is laid here by its old Id, so the five's stations, the triggers and the reactions still find them. Run once; rerunning
replaces what it laid (every Id it writes starts "hills", the beats and the ground keep their own). The art is tools/ballpen/hills.py's.
    py tools/inland/hills.py [level.json]
"""
import io
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import floats
import terrain
from shift import fmt
from palmar import still, size, card
import importlib.util

#--- La cañada alta's placement helpers, by path: tools/ballpen has a canada2.py of its own.
_spec = importlib.util.spec_from_file_location('canada2_inland', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'canada2.py'))
canada2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(canada2)
sunk, water, liana, leaves, mist, on_line, GREEN = canada2.sunk, canada2.water, canada2.liana, canada2.leaves, canada2.mist, canada2.on_line, canada2.GREEN

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
LEVEL = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')
PLAN = os.path.join(ROOT, 'art', 'ballpen', 'plans', 'L3_hills.json')

X0, X1 = 53629, 60029
#--- How much lower than before everything past the hillside stands.
LIFT = 100
EVENING = '#E9CFB4'
GROUND_IDS = tuple(g + t for g in ('the hillside', 'the ridge', 'the hilltops', 'the farm', 'the farm end') for t in ('', ' tread', ' tread near'))
BEAT_IDS = ('the outcrop', 'thorns', 'stone wall', 'noise stack', 'noise stack top', 'noise vine', 'noise crate', 'noise page', 'the gate', 'the gate open',
            'farm stones', 'the yard fence', 'the yard rail', 'the farm dog', 'the bohio', 'the lit window', 'the far rocks')

#--- Where the liana hangs in BP140LIMBGUASIMA (GUASIMA_KNOT in tools/ballpen/hills.py).
GUASIMA_KNOT = (640, 250)
#--- The wheel's middle in BP378WINDMILL (HUB in tools/ballpen/windmill.py).
WINDMILL_HUB = (150, 112)
#--- The liana over the thorns, from the guásima's knot; the arroyo's banks on the hilltops.
THORNS_X = 54165
#--- High enough that he hangs clear of the scrub's tops.
THORN_PIVOT, THORN_LEN = (54262, 60), 245
ARROYO0, ARROYO1, ARROYO_SURFACE = 56829 + 1030, 56829 + 1230, 546

#--- [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: the hills as the cañada's quiet; the night's rain back at the farm.
MOODS = [[X0, 58200, 900, 1.0, 0.3, 0.15, 0.3, 0.0, 0.3], [58200, X1 + 400, 900, 1.0, 0.3, 0.2, 0.15, 0.45, 0.2]]
HAZES = [{'From': X0, 'To': 58000, 'Fall': 1000, 'Color': GREEN}, {'From': 58000, 'To': X1 + 400, 'Fall': 1000, 'Color': EVENING}]

FRONT_Y = {'BP092CANAS': -484, 'BP069MALANGA': -10, 'BP070LIANAFRONT': -655, 'BP068TREEFERN': -370, 'BP142PLATANO': -460}


def front(ground, k, x, tex, depth, sway, flip=False):
    tw, th = size(tex)
    pivot = {'SwayPivot': [tw // 2, 0]} if 'LIANA' in tex else {}
    return still(f'hills front {k}', x, ground(x + tw / 2) + FRONT_Y[tex], tex, Depth=depth, Sway=sway, FlipX=flip, **pivot)


def behind(ground, id_, x, tex, depth, flip=False, **kw):
    return still(id_, x, sunk(ground, tex, x, 0, depth), tex, Depth=depth, FlipX=flip, **kw)


def creature(id_, species, x, y, tex, **kw):
    return dict({'kind': 'creature', 'Id': id_, 'Species': species, 'Position': [int(x), int(y)], 'TextureName': tex, 'Scale': kw.pop('Scale', 1)}, **kw, Intent='Creature')


def palms(ground, rnd, x0, x1, tag):
    """Royal palms over the hills: far trunks hazed, a few nearer, one or two on his line on their feet."""
    out = []
    #--- Fewer than the palmar's: on open hills a crownless trunk close by reads as a post.
    for depth, texs, step in ((0.45, ('BP038TRUNKFARA', 'BP039TRUNKFARB'), 1000), (0.7, ('BP040TRUNKBACKA', 'BP041TRUNKBACKB'), 2400)):
        x, k = x0 + rnd.uniform(0, step), 0
        while x < x1:
            out.append(still(f'hills {tag} palm {depth:g} {k}', x, 0, texs[int(rnd.integers(0, 2))] + card(rnd), Depth=depth, Tall=True, FlipX=bool(rnd.integers(0, 2))))
            x += step * rnd.uniform(0.7, 1.4)
            k += 1
    return out


def on_feet(ground, id_, x, variant, rnd, **kw):
    """A royal palm on his line, standing on its foot."""
    c = card(rnd)
    tex, foot = ('BP043TRUNKLINEA', 'BP048FOOTLINEA') if variant == 'A' else ('BP044TRUNKLINEB', 'BP049FOOTLINEB')
    fw, fh = size(foot)
    g = max(ground(x + fw / 2 - 20), ground(x + fw / 2), ground(x + fw / 2 + 20))
    return still(id_, x, g + 14 - fh, tex + c, Tall=True, Foot=foot + c, **kw)


def windmill(ground, id_, x, depth, scale=1.0, fade=None, wheel='BP379WINDWHEEL', spin=-80):
    """A windmill behind the line: the tower on its feet in every view, the wheel a hair nearer, turning on the hub (tools/ballpen/windmill.py)."""
    tw, th = size('BP378WINDMILL')
    ww, wh = size(wheel)
    hx, hy = WINDMILL_HUB
    rise, _ = floats.worst_rise(ground, (tw, th, hx, 82), x, 0, scale, depth, False)
    y = rise + 6
    #--- A prop slides by how far its middle is from the view's, so the wheel's x makes up for its narrower sheet.
    wx = x + (scale * (hx - ww / 2) + scale * (ww - tw) / 2 * (1 - depth)) / depth
    wy = y + scale * (hy - wh / 2)
    #--- Less haze than its depth would give, so his fish read as ink.
    kw = {'Fade': fade} if fade is not None else {}
    return [still(id_, x, y, 'BP378WINDMILL', Depth=depth, Scale=scale, **kw), still(id_ + ' wheel', wx, wy, wheel, Depth=depth + 0.0001, Scale=scale, Spin=spin, **kw)]


def hillside(ground, rnd):
    """Las espinas: the outcrop, the scrub past it, and the guásima's liana over the scrub."""
    out = [on_line(ground, 'the outcrop', 53960, 'BP131OUTCROP')]
    tw, th = size('BP132THORNS')
    #--- Hard by the outcrop: on the flatter ground a running jump off its top clears the scrub's far end only from there.
    out.append(still('thorns', THORNS_X, ground(THORNS_X + tw / 2) - 2 - th, 'BP132THORNS', Passable=True, Hurts=10))
    kx, ky = GUASIMA_KNOT
    out.append(still('hills thorn limb', THORN_PIVOT[0] - kx, THORN_PIVOT[1] - ky, 'BP140LIMBGUASIMA', Passable=True))
    out.append(liana('hills thorn liana', THORN_PIVOT, THORN_LEN, 4))
    out.append(behind(ground, 'hills guasima', 53700, 'BP141GUASIMA', 0.85))
    out.append(creature('hills tocororo', 'Perch', THORN_PIVOT[0] - 262, THORN_PIVOT[1] - 136, 'BP072TOCORORO', Scale=0.8, Frames=4, Startle=280, Pace=300))

    for k, (x, tex, depth) in enumerate(((53900, 'BP091YAGRUMAGRIS', 0.65), (54700, 'BP093CANASBACK', 0.88), (55000, 'BP091YAGRUMA', 0.8))):
        out.append(behind(ground, f'hills hillside behind {k}', x, tex, depth, bool(k % 2)))
    for k, (x, tex) in enumerate(((53780, 'BP054FLOWERS'), (54560, 'BP053BROMELIA'), (54840, 'BP075FLOWERBUSH'), (55100, 'BP052FERN'))):
        out.append(on_line(ground, f'hills hillside plant {k}', x, tex, Passable=True))
    out.append(creature('hills zunzun', 'Perch', 54910, ground(54900) - 120, 'BP074ZUNZUN', Scale=0.9, Frames=2, Hovers=True, Startle=140, Pace=380))
    out.append(front(ground, 0, 53700, 'BP092CANAS', 1.3, 1.6))
    out.append(front(ground, 1, 54020, 'BP070LIANAFRONT', 1.4, 3.5))
    out.append(front(ground, 2, 54720, 'BP069MALANGA', 1.25, 2.5, True))
    out.append(mist('hills hillside mist', 53500, 440, 1900, 120, 0.6, 6, 0.3))
    out.append(leaves('hills leaves thorns', 53800, 54600, -60, 540, 0.5))
    return out


def ridge(ground, rnd):
    """The wall the five hide behind at the noise, the stack with the page under its crate, the gate."""
    ww, wh = size('BP133WALL')
    out = [still('stone wall', 55530, ground(55530 + ww / 2) + 6 - wh, 'BP133WALL', Passable=True)]
    #--- The stack's top at -6 as before, out of the view from the path; the roots up its west side, the crate on its top.
    sw, sh = size('BP134STACK')
    out.append(still('noise stack', 55950, -6, 'BP134STACK', Passable=True))
    out.append(still('noise stack top', 55950, -6, 'BP135STACKTOP', OneWay=True))
    #--- The roots drawn to the stack's height by tools/ballpen/climbs.py (WALL 104, LIP 28); the climb under them drawn with nothing.
    out.append(still('noise vine drawn', 55950 - 104, -6 - 28, 'BP494ROOTSSTACK', Passable=True))
    out.append({'kind': 'climbable', 'Id': 'noise vine', 'Position': [55896, -16], 'Size': [70, int(ground(55930)) + 16], 'TextureName': 'BP488CLIMBCLEAR', 'Scale': 1, 'Intent': 'Climbable'})
    out.append({'kind': 'crate', 'Id': 'noise crate', 'Position': [55990, -94], 'TextureName': 'BP1937CRATECOIL', 'Scale': 0.25, 'Intent': 'Pushable',
                'BreakSignal': 'noise crate.open'})
    out.append({'kind': 'pickup', 'Id': 'noise page', 'Position': [56150, int(ground(56174)) - 60], 'TextureName': 'PR091PAGE', 'Scale': 1, 'Intent': 'Pickup', 'Page': 'noise',
                'HiddenUntil': 'noise crate.open'})
    gw, gh = size('BP136GATE')
    gy = ground(56380 + gw / 2) + 4 - gh
    out.append(still('the gate', 56376, gy, 'BP136GATE', BreaksOn='gate.open', BreaksInto='Vanish'))
    out.append(still('the gate open', 56376, gy, 'BP137GATEOPEN', Passable=True, HiddenUntil='gate.open'))

    out.append(behind(ground, 'hills ridge yagruma', 55300, 'BP091YAGRUMAGRIS', 0.7))
    out.append(behind(ground, 'hills ridge canas', 56600, 'BP093CANASBACK', 0.85, True))
    out.append(on_feet(ground, 'hills ridge palm 0', 55420, 'A', rnd))
    out.append(on_feet(ground, 'hills ridge palm 1', 56760, 'B', rnd))
    for k, (x, tex) in enumerate(((55360, 'BP052FERN'), (56250, 'BP054FLOWERS'))):
        out.append(on_line(ground, f'hills ridge plant {k}', x, tex, Passable=True))
    #--- Cotorras burst out of the far palms at the growl.
    out.append(creature('hills cotorras', 'Flock', 55500, 160, 'BP071COTORRA', Scale=0.55, Depth=0.45, Count=7, Frames=2, Beats=6, Pace=340, WakesAtX=55500,
                        MinX=55000, MaxX=57800))
    out.append(front(ground, 3, 55020, 'BP092CANAS', 1.3, 1.6, True))
    out.append(front(ground, 4, 56540, 'BP068TREEFERN', 1.3, 1.2))
    out.append(mist('hills ridge mist', 55100, 430, 1800, 120, 0.55, -5, 0.3))
    out.append(leaves('hills leaves ridge', 55300, 56700, -60, 530, 0.3))
    return out


def hilltops(ground, rnd):
    """Room between the gate and the farm: a lone ceiba, the arroyo to wade with a garza in it, the sierra, a guincho."""
    out = [water('hills arroyo', ARROYO0, ARROYO1, ARROYO_SURFACE, 16, Wade=True, Current=0, Foam=0.8, Hue='Green')]
    out.append(behind(ground, 'hills ceiba', 57250, 'BP090CEIBA', 0.82))
    out.append(creature('hills garza', 'Perch', ARROYO0 + 70, ARROYO_SURFACE - 104, 'BP105GARZASTAND', Scale=0.9, Frames=4, Startle=240, Pace=260))
    for k, (x, tex, depth) in enumerate(((56950, 'BP093CANASBACK', 0.9), (57700, 'BP091YAGRUMA', 0.8), (58250, 'BP141GUASIMA', 0.85))):
        out.append(behind(ground, f'hills hilltops behind {k}', x, tex, depth, bool(k % 2)))
    for k, (x, tex) in enumerate(((ARROYO0 - 120, 'BP094MARIPOSAS'), (ARROYO1 + 20, 'BP094MARIPOSAS'), (57300, 'BP053BROMELIA'), (58200, 'BP054FLOWERS'))):
        out.append(on_line(ground, f'hills hilltops plant {k}', x, tex, Passable=True))
    out.append(creature('hills butterflies', 'Perch', ARROYO1 + 50, ground(ARROYO1 + 60) - 160, 'BP108BUTTERFLY', Frames=2, Hovers=True, Startle=120, Pace=200))
    out.append(creature('hills guincho', 'Flock', 57000, 110, 'BP109GUINCHO', Scale=0.7, Depth=0.4, Count=1, Frames=2, Beats=0.5, Pace=90, WakesAtX=56900,
                        MinX=56200, MaxX=59600))
    out.append(on_feet(ground, 'hills hilltops palm', 57520, 'A', rnd))
    #--- A cart left to rot in the grass past the gate.
    out.append(on_line(ground, 'hills hilltops old cart', 56860, 'BP397CARRETAROTA', Passable=True))
    out += windmill(ground, 'hills far windmill', 56980, 0.6, 0.65, 0.35)
    out.append(front(ground, 5, ARROYO0 - 300, 'BP068TREEFERN', 1.3, 1.2, True))
    out.append(front(ground, 6, ARROYO1 + 260, 'BP092CANAS', 1.35, 1.6))
    out.append(mist('hills arroyo mist', ARROYO0 - 500, 470, 1200, 110, 0.85, 5, 0.3))
    out.append(leaves('hills leaves arroyo', ARROYO0 - 200, ARROYO1 + 200, -60, ARROYO_SURFACE, 0.4))
    return out


def farm(ground, rnd):
    """El sitio: the stones on the west rim, the dog's yard and its fence, the bohío with the rocks behind it; the platanal, the mango, hens."""
    out = [{'kind': 'pickup', 'Id': 'farm stones', 'Position': [58450, 378 + LIFT], 'TextureName': 'BP006STONEPILE', 'Scale': 1, 'Intent': 'Pickup', 'Stone': True, 'Endless': True},
           still('the yard fence', 58864, 330 + LIFT, 'BP138FENCE', Passable=True),
           still('the yard rail', 58870, 330 + LIFT, 'BP139RAILTOP', OneWay=True),
           {'kind': 'creature', 'Id': 'the farm dog', 'Species': 'FarmDog', 'Intent': 'Creature', 'Position': [59029, 518 + LIFT], 'Chain': 170, 'Damage': 10,
            'WakeSignal': 'dog.barks', 'Scale': 1},
           behind(ground, 'hills mango', 59380, 'BP144MANGO', 0.8),
           still('the far rocks', 59782, 269 + LIFT, 'BP131OUTCROP', Scale=1.3),
           #--- The bohío in the photographs' look (COUNTRYSIDE_PLAN.md): its foot where BP021BOHIO's was, its door inside house.enter.
           still('the bohio', 59650, 530 + LIFT - 100 - size('BP381BOHIO')[1], 'BP381BOHIO', Passable=True),
           still('the lit window', 59910, 328 + LIFT, 'PR103WINDOW', Passable=True, HiddenUntil='dog.barks')]
    for k, (x, depth) in enumerate(((58500, 0.85), (58780, 0.9), (59200, 0.85), (59520, 0.9))):
        out.append(behind(ground, f'hills platanal {k}', x, 'BP143PLATANOBACK', depth, bool(k % 2)))
    for k, x in enumerate((59330, 59560)):
        out.append(on_line(ground, f'hills platano {k}', x, 'BP143PLATANOBACK', Passable=True))
    out.append(on_feet(ground, 'hills farm palm', 59270, 'B', rnd))
    #--- The farm's windmill, pumping for the yard; the platanal stands in front of its feet. 8 blades, turning slower than the far one's 14.
    out += windmill(ground, 'hills windmill', 58850, 0.7, fade=0.12, wheel='BP380WINDWHEEL8', spin=-55)
    #--- Hens between the yard and the house, scattering as he comes.
    for k, (x, tex) in enumerate(((59290, 'BP145GALLINA'), (59420, 'BP146GALLINAB'), (59480, 'BP145GALLINA'))):
        out.append(creature(f'hills hen {k}', 'Perch', x, ground(x + 23) - 34, tex, Frames=4, Startle=200, Pace=240))
    #--- The cane cart unyoked behind the yard, its pértiga on the forked stick, the yoke in the grass; the well by the house.
    out += [behind(ground, 'hills farm cart', 58990, 'BP394CARRETACANA', 0.93),
            behind(ground, 'hills farm cart stick', 58990 + 666, 'BP394HORQUETA', 0.93),
            behind(ground, 'hills farm yoke', 58990 + 520, 'BP401YUGO', 0.93),
            on_line(ground, 'hills farm well', 60150, 'BP390POZO', Passable=True)]
    out.append(front(ground, 7, 58560, 'BP142PLATANO', 1.3, 1.4))
    out.append(front(ground, 8, 59420, 'BP142PLATANO', 1.35, 1.4, True))
    out.append(mist('hills farm mist', 58300, 450, 1900, 120, 0.7, 4, 0.35))
    out.append(leaves('hills leaves farm', 59300, 59700, -60, 540, 0.25))
    return out


def lay(level):
    rnd = np.random.default_rng(1895411)
    ground = floats.Ground(level)
    out = palms(ground, rnd, X0 - 200, X1 + 200, 'far')
    #--- The sierra far off over every piece, a band behind the palms.
    #--- Side by side at one height, 4000 apart since a sheet at 0.4 slides 0.4 as far as the view: an end sinking into the ground each side.
    xs = (X0 - 1200, X0 + 2800, X0 + 6800)
    y = max(sunk(ground, 'BP148SIERRA', x, 0, 0.4) for x in xs)
    for k, (x, tex) in enumerate(zip(xs, ('BP164SIERRAEND', 'BP148SIERRA', 'BP164SIERRAEND'))):
        out.append(still(f'hills sierra {k}', x, y, tex, Depth=0.4, FlipX=k == 2))
    return out + hillside(ground, rnd) + ridge(ground, rnd) + hilltops(ground, rnd) + farm(ground, rnd)


#--- Each beat's trigger at its old place, moved down with the ground: the noise, the gate, the house.
TRIGGERS = [{'Position': [55500, 128 + LIFT], 'Size': [80, 400], 'OnEnter': 'noise.heard', 'Once': True},
            {'Position': [56280, 268 + LIFT], 'Size': [110, 160], 'OnUse': 'gate.open', 'Once': True},
            {'Position': [59690, 278 + LIFT], 'Size': [110, 150], 'OnUse': 'house.enter', 'Once': True}]


def main(path=LEVEL):
    text = io.open(path, encoding='utf-8').read()
    level = json.loads(text)
    lines = text.split('\n')

    def mine(o):
        x = (o.get('Position') or [0])[0]
        #--- The raster palms that stood here are not laid again.
        old_palm = str(o.get('Id', '')).startswith('palm ') and X0 - 100 <= x < X1 + 400
        return str(o.get('Id', '')).startswith('hills') or o.get('Id') in GROUND_IDS or o.get('Id') in BEAT_IDS or old_palm

    #--- What a previous run laid comes out first.
    def ours(line):
        s = line.strip().rstrip(',')
        if not s.startswith('{ "kind"'):
            return False
        try:
            return mine(json.loads(s))
        except ValueError:
            return False
    lines = [l for l in lines if not ours(l)]

    summary = terrain.build(json.load(open(PLAN, encoding='utf-8')))
    ground_objs = [o for s in summary for o in s['level']]
    level['WorldObjects'] = [o for o in level['WorldObjects'] if not mine(o)] + ground_objs
    objs = ground_objs + lay(level)

    #--- After la cañada alta's last line, where canada2.py's rerun leaves it.
    at = max(i for i, l in enumerate(lines) if '"Id": "upper ' in l) + 1
    lines[at:at] = ['    ' + fmt(o) + ',' for o in objs]
    #--- The stack's crate closed the list, so whatever line is left last loses its comma.
    text = re.sub(r',(\n  \])', r'\1', '\n'.join(lines))

    #--- The three triggers replaced where they stand, found by what they publish, so the order of the block never depends on which script ran last.
    block = re.search(r'("Triggers": \[\n)(.*?)(\n  \])', text, re.S)
    by_signal = {t.get('OnEnter') or t.get('OnUse'): t for t in TRIGGERS}

    def ours_now(line):
        s = line.strip().rstrip(',')
        try:
            o = json.loads(s)
        except ValueError:
            return line
        t = by_signal.get(o.get('OnEnter') or o.get('OnUse'))
        return line if t is None else '    ' + fmt(t) + (',' if line.rstrip().endswith(',') else '')
    body = [ours_now(l) for l in block.group(2).split('\n')]
    text = text[:block.start(2)] + '\n'.join(body) + text[block.end(2):]

    #--- Its spans: the hills' quiet, the haze green-grey turning to evening at the farm.
    doc = json.loads(text)
    spans = {'Moods': [m for m in doc.get('Moods', []) if not X0 - 1 < m[0] < X1] + MOODS,
             'Hazes': [h for h in doc.get('Hazes', []) if not X0 - 1 < h['From'] < X1] + HAZES}
    for key, value in spans.items():
        block = '  "%s": [ %s ],' % (key, ', '.join(fmt(v) for v in sorted(value, key=lambda v: v[0] if isinstance(v, list) else v['From'])))
        lines = text.split('\n')
        old = next(i for i, l in enumerate(lines) if l.startswith('  "%s":' % key))
        lines[old] = block
        text = '\n'.join(lines)

    #--- Checkpoints on its ground: the hillside, the ridge, past the gate, the hilltops, the farm's west rim.
    ground = floats.Ground(level)
    points = [p for p in json.loads(text)['Checkpoints'] if not X0 < p[0] < X1]
    points = sorted(points + [[x, int(ground(x) - 175)] for x in (53760, 55400, 56700, 57700, 58300)])
    block = re.search(r'"Checkpoints": \[(.*?)\n  \]', text, re.S)
    text = text[:block.start()] + '"Checkpoints": [\n' + ',\n'.join('    [ %d, %d ]' % (x, y) for x, y in points) + '\n  ]' + text[block.end():]

    json.loads(text)
    io.open(path, 'w', encoding='utf-8').write(text)
    print(len(objs), 'objects laid')


if __name__ == '__main__':
    main(*sys.argv[1:2])
