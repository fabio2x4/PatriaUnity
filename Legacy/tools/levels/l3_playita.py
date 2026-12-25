"""Lays L3's opening in pen into L3.json (Fabio, 2026-11-30; the art and its reasons are tools/ballpen/playita.py's).

Takes out the crown rock, the fallen log, the chips and the old strip treads 01-12; gives TERRAIN01 and TERRAIN02's pieces their new
pictures (their walk lines stand, the dome over the dip excepted); lays the new beach, the log's flat, the deep treads, the beach's
props, and (since 2026-12-12, in the pulley's place) the wreck's crates and casks. Rerunning replaces what it laid: every Id it writes starts
"playita".

2026-12-06 (Fabio): L3 from 1580 east moved 5000 east (playita.EAST) for the beach before the terrace, its dunes, mangroves, palms and
sandpipers; the moon is gone and the lift beat is set here: the crate on the deck, the plate under it, the steam at the fissure.
    py tools/ballpen/playita.py        (writes the drawings; build them with tools/ballpen/build.py)
    py tools/levels/l3_playita.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'ballpen'))
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
import playita as A
from shift import fmt
from kit import size

LEVEL = os.path.join(HERE, '..', '..', 'PMGuanabo2x4', 'Content', 'Levels', 'L3.json')

#--- The bone and the second crate went with the gully (Fabio, 2026-11-30): the peaks are a jump apart now.
#--- The log's flat and Gómez by the boat went 2026-12-11 (Fabio: "too many things. The boat, Gomez, the trunk. Too crammed").
#--- The pulley went 2026-12-12 (Fabio: it "doesn't look too good. I think I want a couple of standing barrels and crates there").
GONE = {'the crown rock', 'the fallen log', 'chip middle 01', 'chip middle 02', 'chip behind 01', 'the crate', 'ledge 1', 'the moon', 'gomez at the boat',
        'pulley wheel', 'near car', 'far car', 'the rock shelf'} \
    | {f'tread {k:02d}{s}' for k in range(1, 13) for s in ('', ' near')}
PICTURES = {'terrain one': 'BP1045TERRACE', 'terrain two': 'BP1047CLIFF', 'the wedge': 'BP1936CRATESEA', 'the lift': 'BP1426LIFTDECK'}
e = A.e
X1 = e(8558)
#--- The lift (2026-12-06): its slab at rest, its width, and the crate standing on it. Since 2026-12-11 every picture of the beat is printed
#--- at twice its size for Scale 0.5; the crate is the ship's crate (playita.CRATE), the slab rises on its ram out of the fissure, cut at RAM_FOOT
#--- behind the lip's collar (BP1429LIFTLIP, padded 12 on top by build.py).
#--- 35 west of where it stood (2026-12-11): pushed off its east end, the crate left him under the terrace's overhang, which turned the
#--- slab back at 405 every time; now his head clears it and the lip is a step across at the top.
LIFT = (e(3565), 686)
LIFT_W = 314
CRATE_AT = [LIFT[0] + 150, LIFT[1] - A.CRATE[1]]
LIP_Y, LIP_PAD = LIFT[1] + 20, 12
RAM_FOOT = LIP_Y + 8


def lines():
    """Every walkable line of the stretch with its plane, in world x and y."""
    return [(A.BEACH, A.BEACH_PLANE), ([A.W(A.T1, i) for i in range(18)], A.FLOOR_PLANE), ([A.W(A.T1, i) for i in range(22, A.PEAK + 1)], A.HEAD_PLANE),
            ([A.W(A.T2, i) for i in range(0, 6)], A.PEAK_PLANE), ([A.W(A.T2, i) for i in range(6, 23)], A.VALLEY_PLANE)]


def ground(x):
    """The highest walkable line at x, and the plane's far depth there."""
    best = None
    for line, plane in lines():
        if line[0][0] <= x <= line[-1][0]:
            y = A.at(line, x)
            if best is None or y < best[0]:
                best = (y, plane.far(x))
    return best


def stand(id_, x, tex, k=0.45, **kw):
    """A drawing standing on the plane's far half, k of the way back from his line, behind him."""
    w, h = size(tex)
    s = kw.get('Scale', 1)
    y, far = ground(x + w * s / 2)
    return dict({'kind': 'still', 'Id': id_, 'Position': [int(round(x)), int(round(y - far * k - h * s + 6))], 'TextureName': tex, 'Scale': s}, Intent='Still', Passable=True,
                **{k2: v for k2, v in kw.items() if k2 != 'Scale'})


def props():
    return [
        stand('playita stones west', -30, 'BP1067SEBORUCOB', 0.35),
        stand('playita grape west', 150, 'BP1060UVACALETA', 0.55),
        stand('playita driftwood', 430, 'BP1065DRIFTWOOD', 0.3),
        stand('playita grape by the log', 1440, 'BP1062UVACALETAB', 0.5),
        #--- Up on the terrace's foot: over the hollow at e(2580) it stood on nothing, the sky under its west pads (2026-12-11).
        stand('playita tuna beach', e(2700), 'BP1064TUNA', 0.55),
        stand('playita grape under the terrace', e(3240), 'BP1062UVACALETAB', 0.6),
        stand('playita tuna terrace', e(4420), 'BP1064TUNA', 0.6),
        stand('playita tuna cliff', e(6040), 'BP1064TUNA', 0.6, Scale=0.85),
        stand('playita grape cliff', e(6500), 'BP1060UVACALETA', 0.6, Scale=0.8),
        stand('playita grape valley', e(8180), 'BP1062UVACALETAB', 0.55),
    ] + beach_props()


def beach_props():
    """The beach of 2026-12-06, 1580 to the terrace: coconut palms (his drawings), uva caletas thick on the dunes, the mangrove in the
    hollow between them, driftwood and rocks on the wet sand; behind the plane, palms further off."""
    return [
        stand('playita grape new beach', 1700, 'BP1062UVACALETAB', 0.55),
        stand('playita palm new beach', 1860, 'Palm02', 0.6, Scale=0.8, FlipX=True),
        stand('playita grape dune one west', 2160, 'BP1060UVACALETA', 0.5, Scale=0.9),
        stand('playita grape dune one', 2470, 'BP1062UVACALETAB', 0.6),
        stand('playita palm dune one', 2560, 'Palm05', 0.6, Scale=0.75),
        stand('playita grape dune one east', 2700, 'BP1060UVACALETA', 0.45, Scale=0.8),
        stand('playita mangrove', 2880, 'BP1422MANGROVE', 0.75),
        stand('playita mangrove small', 3170, 'BP1424MANGROVEB', 0.55),
        stand('playita grape dune two west', 3330, 'BP1062UVACALETAB', 0.5),
        stand('playita grape dune two', 3560, 'BP1060UVACALETA', 0.6),
        stand('playita tuna dune two', 3800, 'BP1064TUNA', 0.5, Scale=0.8),
        stand('playita palm wet sand', 4060, 'Palm06', 0.65, Scale=0.7, FlipX=True),
        stand('playita driftwood wet sand', 4420, 'BP1065DRIFTWOOD', 0.25),
        stand('playita grape by the hole', 4640, 'BP1062UVACALETAB', 0.6, Scale=0.8),
        stand('playita palm over the hole', 6300, 'Palm05', 0.6, Scale=0.7, FlipX=True),
        stand('playita grape last rise', 6720, 'BP1060UVACALETA', 0.55),
        stand('playita palm last rise', 7020, 'Palm02', 0.6, Scale=0.75),
        stand('playita grape last rise east', 7250, 'BP1062UVACALETAB', 0.5),
        #--- On the last rise, in front of the grape, whole behind his line: in the hollow at the terrace's foot (2470 before the beach
        #--- moved east) the foot's rising near half cut it along his line (Fabio, 2026-12-11).
        stand('playita stones east', 7140, 'BP1066SEBORUCO', 0.4),
    ]


def behind():
    """Palms back from the plane, depth props as the beach's others are: their y from palm behind 02's, by the ground. Each place and drawing
    is one tools/inland/floats.py finds no foot showing in any view, the hole's sunk ones too; none within the view's reach of the hole."""
    out = []
    for i, (x, tex, s, d, flip) in enumerate([(1980, 'Palm06', 0.43, 0.78, False), (2950, 'Palm02', 0.48, 0.77, True), (3420, 'Palm06', 0.42, 0.7, False),
                                              (4500, 'Palm02', 0.46, 0.77, True), (6900, 'Palm06', 0.44, 0.72, False)]):
        g = A.at(A.BEACH, x + 200)
        top = {'Palm06': 424, 'Palm02': 330, 'Palm05': 283, 'Palm03': 398}[tex]
        out.append(dict({'kind': 'still', 'Id': f'playita palm behind {i + 1:02d}', 'Position': [x, int(round(top + g - 690))], 'TextureName': tex, 'Scale': s,
                         'Intent': 'Still', 'Depth': d, 'Fade': round((1 - d) * 0.3, 3)}, **({'FlipX': True} if flip else {})))
    return out


def sandpipers():
    """Two little flocks feeding on the far half of the plane: on the flat past the boat's, and on the wet sand before the hole."""
    flocks = []
    for name, x0, w, n in (('a', 1600, 520, 4), ('b', 3990, 640, 7)):
        y = 660
        figs = [{'Rig': 'BP1430SANDPIPER' if k % 3 else 'BP1431SANDPIPER', 'At': [int(round((k + 0.5) * w / n - w / 2 + (k % 2) * 18)), -6 - (k * 11) % 24],
                 'FlipX': k % 2 == 1} for k in range(n)]
        flocks.append({'kind': 'creature', 'Id': f'playita sandpipers {name}', 'Species': 'Pigeons', 'Position': [x0 + w // 2, y], 'TextureName': 'BP1430SANDPIPERBODY',
                       'Scale': 0.26, 'Area': [x0, 632, w, 50], 'Figures': figs, 'Intent': 'Creature'})
    return flocks


def lift_beat(rows, obj):
    """The crate on the deck, the plate under it, the steam at the fissure, the fissure under the deck (2026-12-06)."""
    for i, row in enumerate(rows):
        o = obj(row)
        if o is not None and o.get('Id') == 'the wedge':
            o.update(kind='crate', Position=list(CRATE_AT), Scale=0.25)
            o.pop('Weight', None)
            rows[i] = '    ' + fmt(o) + ','
        if o is not None and o.get('Id') == 'the lift':
            o.update(Position=list(LIFT), DisplacementTo=[LIFT[0], o['DisplacementTo'][1]], Scale=0.5, Ram='BP1428LIFTRAM', RamFoot=RAM_FOOT)
            rows[i] = '    ' + fmt(o) + ','
            rows.insert(i + 1, '    ' + fmt(lip()) + ',')
    #--- The plate: the deck's own top at rest, so the crate on the deck holds it, and off it the lift runs.
    for i, row in enumerate(rows):
        if '"OnEnter": "lift.stop"' in row:
            a = max(k for k in range(i) if rows[k].strip() == '{')
            b = min(k for k in range(i, len(rows)) if rows[k].strip() in ('},', '}'))
            rows[a + 1:b] = ['      "Position": [ %d, %d ],' % (LIFT[0], LIFT[1] - 126), '      "Size": [ %d, 126 ],' % LIFT_W, '      "Requires": "Pushable",',
                             '      "OnEnter": "lift.stop",', '      "OnExit": "lift.run"']
            break
    #--- Steam, not smoke (Fabio, 2026-12-11: "there is too much smoke there"): white wisps that rise quick, slow and are gone; a thin leak at
    #--- each end of the slab while it rests, and a gust out of the fissure as it opens; a bit more of both since his "a bit more of steam" (2026-12-11).
    leak = lambda name, x: {'Name': name, 'Position': [x, LIFT[1] - 2], 'Shape': 'Steam', 'DurationMs': 1900, 'Interval': [150, 300], 'VelocityX': [-0.15, 0.15],
                            'VelocityY': [-1.0, -0.6], 'RotationSpeed': [-0.01, 0.01], 'Acceleration': [0.004, 0], 'Drag': 0.985, 'FadeIn': True, 'FadeOut': True,
                            'ScaleFrom': 0.14, 'ScaleTo': 0.5, 'Opacity': 140, 'Always': True}
    gust = lambda name, x: {'Name': name, 'Position': [x, LIFT[1] + 4], 'Shape': 'Steam', 'DurationMs': 3400, 'Interval': [45, 90], 'VelocityX': [-0.4, 0.4],
                            'VelocityY': [-2.4, -1.4], 'RotationSpeed': [-0.015, 0.015], 'Acceleration': [0.004, 0], 'Drag': 0.975, 'FadeIn': True, 'FadeOut': True,
                            'ScaleFrom': 0.16, 'ScaleTo': 0.85, 'Opacity': 170, 'BurstsOn': 'lift.run'}
    emitters = [leak('lift leak west', LIFT[0] + 14), leak('lift leak east', LIFT[0] + LIFT_W - 14),
                gust('lift steam west', LIFT[0] + LIFT_W // 4), gust('lift steam middle', LIFT[0] + LIFT_W // 2), gust('lift steam east', LIFT[0] + 3 * LIFT_W // 4)]
    a = next(i for i, r in enumerate(rows) if r.startswith('  "Emitters": ['))
    b = next(i for i in range(a + 1, len(rows)) if rows[i].startswith('  ]'))
    body = []
    for k, em in enumerate(emitters):
        body += ['    {'] + ['      %s: %s%s' % (json.dumps(key), fmt(v), ',' if j < len(em) - 1 else '') for j, (key, v) in enumerate(em.items())] \
            + ['    }' + (',' if k < len(emitters) - 1 else '')]
    rows[a + 1:b] = body


#--- The barrel and the mast (Fabio, 2026-12-11): the barrel lies where the rock lay, its box's middle where the rock's was, since 2026-12-12
#--- on the crates' lids (playita.cargo) at the pulley shelf's old height; the hatch board is the plate, its near edge on his line; the mast
#--- stands where the stump stood, falls east and lies there.
BARREL_MID, SHELF_TOP = 12700, A.CARGO_TOP
PLATE = (14236, 638)
MAST_AT = (14390, 680)


def cargo():
    """The heap's picture, a clear solid for each part of it, the net down its east side, the casks behind his line, and the loose barrel."""
    ox, oy = A.CARGO_AT
    out = [{'kind': 'still', 'Id': 'playita cargo', 'Position': [ox - A.shifts_left('BP1867CARGO'), oy - A.shifts_pad('BP1867CARGO')], 'TextureName': 'BP1867CARGO',
            'Scale': 1, 'Intent': 'Still', 'Passable': True}]
    for k, (x0, top, x1) in enumerate(A.CARGO_SOLIDS):
        out.append({'kind': 'still', 'Id': f'playita cargo solid {k + 1}', 'Position': [x0, top], 'TextureName': 'BP488CLIMBCLEAR', 'Scale': 1, 'Intent': 'Still',
                    'Box': [0, 0, x1 - x0, A.FLOOR_Y - top]})
    nx, nw = A.NET
    out.append({'kind': 'climbable', 'Id': 'playita cargo net', 'Position': [nx, A.CARGO_TOP], 'Size': [nw, round(A.floor_y(nx + nw / 2)) - A.CARGO_TOP],
                'TextureName': 'BP488CLIMBCLEAR', 'Scale': 1, 'Intent': 'Climbable'})
    for x0, d, hb, n, stem in A.CASKS:
        _, ty, fy, _ = A.cask_size(d, hb)
        out.append({'kind': 'still', 'Id': 'playita ' + stem.lower(), 'Position': [x0 - A.CASK_M, A.FLOOR_Y - A.CASK_BACK - fy], 'TextureName': f'BP{n:04d}{stem}',
                    'Scale': 1, 'Intent': 'Still', 'Passable': True})
    out.append(loose_barrel())
    return out


def loose_barrel():
    """The second barrel, lying loose on the sand west of the heap: the first one's body, lighter (empty: the hatch takes 1.8), its own head."""
    pad = A.shifts_pad('BP1843BARREL')
    bx, by, bw, bh = A.B_BOX
    by += pad
    (nx, ny), (fx, fy) = A.B_NEAR, A.B_FAR
    return {'kind': 'pushable', 'Id': 'playita loose barrel', 'Position': [A.LOOSE_MID - bx - bw // 2, A.FLOOR_Y - 2 - by - bh], 'TextureName': 'BP1843BARREL',
            'Scale': 1, 'Intent': 'Pushable', 'Round': True, 'Weight': 1.2, 'Box': [bx, by, bw, bh], 'Wheel': 'BP1870BARRELHEAD', 'WheelAt': [nx, ny + pad],
            'Skin': 'BP1845BARRELSKIN', 'SkinAxis': [nx, ny + pad, A.B_R, fx, fy + pad, A.B_RF, A.B_BELLY]}


def rock_beat(rows, obj):
    """The barrel for the rock, the hatch board for the plate's art, the mast for the stump; idempotent on a rerun."""
    pad = A.shifts_pad('BP1843BARREL')
    bx, by, bw, bh = A.B_BOX
    by += pad
    (nx, ny), (fx, fy) = A.B_NEAR, A.B_FAR
    barrel = {'kind': 'pushable', 'Id': 'the barrel', 'Position': [BARREL_MID - bx - bw // 2, SHELF_TOP - 2 - by - bh], 'TextureName': 'BP1843BARREL',
              'Scale': 1, 'Intent': 'Pushable', 'Round': True, 'Weight': 2.0, 'Box': [bx, by, bw, bh], 'Wheel': 'BP1844BARRELHEAD', 'WheelAt': [nx, ny + pad],
              'Skin': 'BP1845BARRELSKIN', 'SkinAxis': [nx, ny + pad, A.B_R, fx, fy + pad, A.B_RF, A.B_BELLY]}
    w, h = A.MAST
    mast = {'kind': 'still', 'Id': 'the mast', 'Position': [MAST_AT[0], MAST_AT[1] - h], 'TextureName': 'BP1847MAST', 'Scale': 1, 'Intent': 'Still',
            'Topples': [{'On': 'mast.falls', 'Degrees': 90, 'Seconds': 1.6, 'Lands': 'mast.lands'}]}
    sw, sh = A.MAST_STONES
    stones = {'kind': 'still', 'Id': 'playita mast stones', 'Position': [MAST_AT[0] + w // 2 - sw // 2, MAST_AT[1] + 4 - sh], 'TextureName': 'BP1848MASTSTONES',
              'Scale': 1, 'Intent': 'Still', 'Passable': True}
    rows[:] = [r for r in rows if (obj(r) or {}).get('Id') not in ('the rock', 'the barrel', 'the stump', 'the mast', 'playita mast stones')]
    #--- The crates and casks after the valley's near tread, which would cover their feet; the mast after the ground's near lip, so lying it
    #--- is drawn over the sand it lies on, not behind it; the barrel after both, over the lids it lies on and the sand it rolls to.
    i = next(k for k, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'playita vl tread near')
    rows[i + 1:i + 1] = ['    ' + fmt(o) + ',' for o in cargo()]
    i = next(k for k, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'tread 13 near')
    rows[i + 1:i + 1] = ['    ' + fmt(mast) + ',', '    ' + fmt(stones) + ',', '    ' + fmt(barrel) + ',']
    #--- The plate, its art the hatch board at the trigger's size; and what the mast's fall sounds like.
    for i, row in enumerate(rows):
        if row.strip() in ('"OnEnter": "stump.breaks",', '"OnEnter": "mast.falls",'):
            a = max(k for k in range(i) if rows[k].strip() == '{')
            b = min(k for k in range(i, len(rows)) if rows[k].strip() in ('},', '}'))
            w2, h2 = A.HATCH
            rows[a + 1:b] = ['      "Position": [ %d, %d ],' % PLATE, '      "Size": [ %d, %d ],' % (w2, h2), '      "Requires": "Pushable",', '      "MinWeight": 1.8,',
                             '      "OnEnter": "mast.falls",', '      "Once": true,', '      "TextureName": "BP1846HATCH"']
            break
    #--- The landing's thud is written with the fall's below: any from an earlier run goes first, or each rerun adds another.
    while any(r.strip() == '"On": "mast.lands",' for r in rows):
        i = next(k for k, r in enumerate(rows) if r.strip() == '"On": "mast.lands",')
        a = max(k for k in range(i) if rows[k].strip() == '{')
        b = min(k for k in range(i, len(rows)) if rows[k].strip() in ('},', '}'))
        del rows[a:b + 1]
    for i, row in enumerate(rows):
        if row.strip() in ('"On": "stump.breaks",', '"On": "mast.falls",'):
            a = max(k for k in range(i) if rows[k].strip() == '{')
            b = min(k for k in range(i, len(rows)) if rows[k].strip() in ('},', '}'))
            rows[a:b + 1] = ['    {', '      "On": "mast.falls",', '      "Cue": "smw_break_block",', '      "Shake": 2.0', '    },',
                             '    {', '      "On": "mast.lands",', '      "Cue": "smw_thud",', '      "Shake": 8.0', '    },']
            break


def vent():
    w, h = A.VENT
    return {'kind': 'still', 'Id': 'playita lift vent', 'Position': [LIFT[0] + LIFT_W // 2 - w // 2, LIFT[1] - 33], 'TextureName': 'BP1427LIFTVENT', 'Scale': 0.5,
            'Intent': 'Still', 'Passable': True}


def lip():
    """The fissure's near lip, after the slab in the file so it lies over the slab's foot and hides where the ram goes down."""
    w, h = A.LIP
    return {'kind': 'still', 'Id': 'playita lift lip', 'Position': [LIFT[0] + LIFT_W // 2 - w // 2, LIP_Y - LIP_PAD], 'TextureName': 'BP1429LIFTLIP', 'Scale': 0.5,
            'Intent': 'Still', 'Passable': True}


def main(path=LEVEL):
    out = A.build()
    text = io.open(path, encoding='utf-8').read()
    rows = text.split('\n')

    def obj(row):
        s = row.strip().rstrip(',')
        if not s.startswith('{ "kind"'):
            return None
        try:
            return json.loads(s)
        except ValueError:
            return None

    #--- The props behind are stood back once, on the run that takes the old pieces out.
    first = any((obj(r) or {}).get('Id') == 'the fallen log' for r in rows)
    keep = []
    for row in rows:
        o = obj(row)
        if o is not None and (o.get('Id') in GONE or str(o.get('Id', '')).startswith('playita')):
            continue
        if o is not None and o.get('Id') in PICTURES:
            o['TextureName'] = PICTURES[o['Id']]
            if o['Id'] == 'terrain two':
                o['Surfaces'] = o['Surfaces'][:1]
            if o['Id'] == 'terrain one':
                o['Surfaces'] = [{'Vertices': [list(v) for v in A.T1['lines'][0]]}]
            row = '    ' + fmt(o) + ','
        keep.append(row)
    rows = keep

    #--- The bone's plate goes with the bone.
    for i, row in enumerate(rows):
        if '"OnEnter": "bone.rise"' in row:
            a = max(k for k in range(i) if rows[k].strip() == '{')
            b = min(k for k in range(i, len(rows)) if rows[k].strip() in ('},', '}'))
            del rows[a:b + 1]
            break

    #--- What stands behind the plane stands back from its deeper far edge, as it stood back from the strip's.
    for i, row in enumerate(rows):
        o = obj(row)
        if not first or o is None or o.get('kind') != 'still' or not 0 < o.get('Depth', 1) < 1 or o.get('Tread') or str(o.get('Id', '')).startswith('playita'):
            continue
        w = size(o['TextureName'])[0] * o.get('Scale', 1)
        mid = o['Position'][0] + w / 2
        if -400 <= mid <= X1:
            g = ground(min(max(mid, A.BEACH_X0), X1))
            lift = round(g[1] - A.STRIP[0]) if g else 0
            if lift:
                o['Position'][1] -= lift
                rows[i] = '    ' + fmt(o) + ','
                print('  stood back', o['Id'], lift)

    def put(before_id, objs):
        at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == before_id)
        rows[at:at] = ['    ' + fmt(o) + ',' for o in objs]

    #--- The beach first of all, so everything covers it; the props behind the trees.
    start = next(i for i, r in enumerate(rows) if obj(r) is not None)
    rows[start:start] = ['    ' + fmt(o) + ',' for o in out['beach']]
    put('the wedge', props() + behind() + sandpipers())
    put('tread 13', out['treads'])
    #--- The fissure over the floor's top face, the lift over the fissure: both after the treads, as later in the file is nearer.
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'the lift')
    lift = rows.pop(at)
    put('tread 13', [vent()])
    at = next(i for i, r in enumerate(rows) if (obj(r) or {}).get('Id') == 'tread 13')
    rows[at:at] = [lift]
    lift_beat(rows, obj)
    rock_beat(rows, obj)
    text = '\n'.join(rows)
    json.loads(text)
    io.open(path, 'w', encoding='utf-8').write(text)
    print('laid', len(out['beach']) + 1 + len(props()) + 1 + len(out['treads']), 'objects')


if __name__ == '__main__':
    main(*sys.argv[1:2])
