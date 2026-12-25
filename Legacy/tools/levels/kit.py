"""What every level script uses, whichever chapter it builds: the paths, the object makers, ground laid from a plan, drawings placed on or
behind the ground, and the level file and its art sheet written out.

A level script (l1.py, l2.py) builds its level whole, in the x and y the game uses, and writes it with write(); nothing here belongs to one chapter.
"""
import io
import json
import os
import re
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '../..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
PLANS = os.path.join(ROOT, 'art', 'ballpen', 'plans')
sys.path.insert(0, os.path.join(HERE, '..', 'inland'))
sys.path.insert(0, os.path.join(HERE, '..', 'media'))
import pictures
import shifts
import floats
import inland
sys.path.insert(0, os.path.join(HERE, '..', 'ballpen'))
import terrain
import crates


def plan(name):
    return os.path.join(PLANS, name + '.json')


def at(*key):
    """A random stream for one place in the world (its world x, and a word for what it chooses there): the same whichever piece asks,
    so two neighbouring pieces that both draw that place, a paper stop past their join, agree on it and meet without a seam
    (2026-12-09, L12's treads changed colour at every join, each piece drawing its stops from its own stream)."""
    return np.random.default_rng([abs(int(round(k))) if isinstance(k, (int, float)) else sum(map(ord, k)) for k in key])


def size(name):
    """A card's size as the level code knows it: without paper build.py added round ink that ran off (tools/media/shifts.py)."""
    w, h = shifts.unpadded(name, Image.open(pictures.path(name)).size)
    return (w // crates.K, h // crates.K) if name in crates.PRINTED else (w, h)


def scaled(tex, scale=1):
    """The Scale a level writes for a picture: a crate skin is printed crates.K times its size."""
    return scale / crates.K if tex in crates.PRINTED else scale


#--- His round 6 palms, to rotate through so no two near each other repeat (Fabio, 2026-12-11); Palm01 is its own drawing, not in it.
PALMS = ('Palm02', 'Palm03', 'Palm04', 'Palm05', 'Palm06')
#--- Each palm's trunk: its middle and the row its solid foot ends on, in picture pixels; a ...Color palm has its source's.
PALM_FEET = {'Palm02': (112, 768), 'Palm03': (247, 372), 'Palm04': (144, 535), 'Palm05': (236, 668), 'Palm06': (280, 805)}


def palm_foot(tex, flip=False):
    """(x, y) of the palm's trunk foot in its picture, mirrored when it is drawn flipped."""
    x, y = PALM_FEET[tex.replace('Color', '')]
    return (size(tex)[0] - x if flip else x), y


#--- The two camp cajones, taken in turn round a fire.
CAJONES = ('BP1943CAJONHANDLE', 'BP1944CAJONEYE')


def still(id_, x, y, tex, **kw):
    return dict({'kind': 'still', 'Id': id_, 'Position': [int(round(x)), int(round(y))], 'TextureName': tex, 'Scale': scaled(tex, kw.pop('Scale', 1))}, Intent='Still', **kw)


def pickup(id_, x, y, tex, **kw):
    return dict(kind='pickup', Id=id_, Position=[x, y], TextureName=tex, Scale=kw.pop('Scale', 1), Intent='Pickup', **kw)


def crate(id_, x, y, tex, holds=None, **kw):
    """The one wooden crate, in any picture: pushed, pulled and broken the same everywhere (CrateObjectModel). holds: the signal its breaking
    sends, for what is HiddenUntil it; Needed=True for one he cannot get on without, which comes back."""
    return dict(kind='crate', Id=id_, Position=[int(round(x)), int(round(y))], TextureName=tex, Scale=scaled(tex, kw.pop('Scale', 1)), Intent='Pushable',
                **({'BreakSignal': holds} if holds else {}), **kw)


def creature(id_, species, x, y, tex, **kw):
    return dict({'kind': 'creature', 'Id': id_, 'Species': species, 'Position': [int(x), int(y)], 'TextureName': tex, 'Scale': kw.pop('Scale', 1)}, **kw, Intent='Creature')


def rope(id_, pivot, length, sway):
    return {'kind': 'rope', 'Id': id_, 'Pivot': [int(pivot[0]), int(pivot[1])], 'Length': length, 'Angle': 0, 'Sway': sway, 'TextureName': 'BP128LIANACORD', 'Scale': 1, 'Intent': 'Rope'}


def climb(id_, x, top, bottom, w, tex, **kw):
    return dict({'kind': 'climbable', 'Id': id_, 'Position': [x, top], 'Size': [w, bottom - top], 'TextureName': tex, 'Scale': 1, 'Intent': 'Climbable'}, **kw)


def leaves(id_, x0, x1, top, floor, rate):
    return {'kind': 'leaves', 'Id': id_, 'Position': [x0, top], 'Size': [x1 - x0, floor - top], 'Rate': rate,
            'Textures': ['BP078LEAFA', 'BP079LEAFB', 'BP080LEAFC'], 'Intent': 'Leaves'}


def mist(id_, x, y, w, h, depth, drift, op):
    return {'kind': 'mist', 'Id': id_, 'Position': [x, y], 'Size': [w, h], 'Depth': depth, 'Drift': drift, 'Opacity': op, 'Intent': 'Mist'}


class Threshold:
    """A wall the view goes through into a building, as Inside's (Fabio, 2026-11-18 to -20, game refs/bugs/inside entering). Once his
    body's middle crosses `x` going in, the line between what is drawn outside and inside sweeps from the inside edge of the view to the
    wall's cut over `seconds`, the wall cut through riding on it; no black over either side. The wall (`thickness` east of x) is cut at
    depth `near` (1.3), so as he walks on the cut slides out of the view faster than the world and the wall's face shows beside it.
    `band` names a drawing of the cut, its layers upright, `thickness` x `near` wide, its top at world y `band_top`; `face` the wall's
    face, stretched; without them they are the ink. `anchor` is the world x the band rests at as he crosses (against a drawn wall), going to
    its true place over his next `settle` px (240), so it meets him inside the wall. `at` is where his middle goes in when that is not x
(further in than a swing outside reaches). Coming out it runs back. With `after`, nothing happens until that signal has fired (a
    door's planks off).

    Put `entry` in the level's Thresholds, and tag pictures and layers with Outside=<id> or Inside=<id>. The engine keeps an outside
    thing to the outside of the sweeping line, and an inside thing to its inside, gone while he is out."""

    def __init__(self, id_, x, thickness, into='Right', ink=None, after=None, seconds=None, band=None, band_top=0, face=None, near=None, anchor=None, settle=None,
                 at=None):
        self.id = id_
        self.entry = dict(Id=id_, X=x, Into=into, Thickness=thickness, **({'Ink': ink} if ink else {}), **({'After': after} if after else {}),
                          **({'Seconds': seconds} if seconds else {}), **({'Band': band, 'BandTop': band_top} if band else {}),
                          **({'Face': face} if face else {}), **({'Near': near} if near else {}),
                          **({'Anchor': anchor} if anchor is not None else {}), **({'Settle': settle} if settle else {}),
                          **({'At': at} if at is not None else {}))


def ground(level, plans, bottom, extra=None):
    """Lays ballpen plans' ground pieces at the head of the level, so everything after covers their tops; returns their treads, for the end."""
    objs, treads = [], []
    for path in plans:
        for p in terrain.build(json.load(open(path, encoding='utf-8')), bottom=bottom):
            g, far, near = p['level']
            objs.append(g)
            treads += [far, near]
            if extra:
                extra(p)
    level['WorldObjects'] = objs + level['WorldObjects']
    return treads


class Walk:
    """The stand-in ground pieces tools/inland draws, one a row of (x0, stem, word, note, walk line in the piece, bottom): the line's y at
    any x, and where a body stands."""

    def __init__(self, rows, width=1600):
        self.rows, self.width = rows, width

    def __call__(self, x):
        for x0, _, _, _, line, _ in self.rows:
            if x0 <= x <= x0 + self.width:
                return terrain.at(line, x - x0)
        return self.rows[-1][4][-1][1]

    def stand(self, x):
        """Where a body 70 wide stands at x: under the highest ground along its feet, a little clear of it."""
        return round(min(self(x + i) for i in range(0, 80, 5))) - 168

    def lay(self, n):
        """Draws the pieces from PR number n, three numbers a piece; returns the grounds, the treads for the front, and their sheet entries."""
        objects, front, sheet = [], [], []
        with tempfile.TemporaryDirectory() as tmp:
            for x0, stem, word, note, line, bottom in self.rows:
                out = os.path.join(tmp, stem + '.json')
                inland.build([(stem, word, note, line)], x0, n, self.width, out, bottom=bottom)
                d = json.load(open(out))[0]
                cut = d['cut']
                sheet += [dict(Name=d['ground'], Note=note, Flood='top', OffsetX=0, Ink='ocre'),
                          dict(Name=d['tread'] + 'FAR', Note="Far half of the tread over %s, above the line he walks: a Tread." % d['ground'], From=d['tread'], Line=cut,
                               Keep='above', Flood='top,bottom', OffsetX=0, Ink='papel'),
                          dict(Name=d['tread'] + 'NEAR', Note='Near half of the same face, below his line.', From=d['tread'], Line=cut, Keep='below', Flood='top,bottom',
                               OffsetX=0, Ink='papel'),
                          dict(Name=d['lip'], Note="Grass along %s's near edge, on its canvas." % d['tread'], Ink='turquesa')]
                objects.append(dict(kind='sloped', Id='ground ' + stem.lower(), Position=[x0, d['gy']], Surfaces=[dict(Vertices=d['surface'])], TextureName=d['ground'],
                                    Scale=1, Intent='Sloped'))
                front.append(dict(kind='still', Id='tread ' + stem.lower(), Position=[x0, d['ty']], TextureName=d['tread'] + 'FAR', FrontTexture=d['lip'], Scale=1,
                                  Intent='Still', Tread=True))
                front.append(dict(kind='still', Id='tread ' + stem.lower() + ' near', Position=[x0, d['ty']], TextureName=d['tread'] + 'NEAR', Scale=1, Intent='Still',
                                  Passable=True))
                n += 3
        return objects, front, sheet


def crown_under(tex, frac):
    """The underside of a tree's crown in its picture at frac of its width: the lowest inked row of that column, where a nest hangs."""
    a = np.array(Image.open(pictures.path(tex)).convert('RGBA'))[:, :, 3]
    x = int(frac * a.shape[1])
    ys = np.nonzero(a[:, x] > 128)[0]
    return x, int(ys.max())


#--- The wild things of BEATS_PLAN.md: perros jíbaros (FarmDog Wild), the jabalí (Pig Wild), the avispero (Nest).
#--- Each of a pack its own coat over the drawing: tan, a dusty grey, a red brown (Fabio, 2026-12-23).
JIBARO_TINTS = ('#D6C6B0', '#A9A39C', '#C08E70')


def jibaros(id_, xs, y_of, lo, hi, damage=10):
    """A pack of wild dogs lying at xs, waking as he comes near, holding lo to hi, each its own way off him. Never struck (2026-12-15):
    a stone's knock draws them, wasps drive them off, and left behind they lie down again."""
    return [creature(f'{id_} {k}', 'FarmDog', x, round(y_of(x)), 'BP1772DOGBODY', Wild=True, MinX=lo, MaxX=hi, Damage=damage,
                     Lead=60 * k, FlipX=k % 2 == 1, Tint=JIBARO_TINTS[k % 3]) for k, x in enumerate(xs)]


def jabali(id_, x, y, lo, hi, damage=15):
    """A wild boar rooting between lo and hi: it charges, overruns and stumbles, and the stumble is the way by; food takes it, wasps rout it."""
    return creature(id_, 'Pig', x, y, 'BP1916JABALIBODY', Wild=True, MinX=lo, MaxX=hi, Damage=damage)


def nest(id_, tree, frac, damage=5, **kw):
    """An avispero hung under a tree already placed on his line (a still dict), at frac of its width; returns the creature."""
    hx, hy = crown_under(tree['TextureName'], frac)
    tx, ty = tree['Position']
    return creature(id_, 'Nest', tx + hx, ty + hy - 4, 'BP1896NEST', Damage=damage, BreakSignal=id_ + '.down', **kw)


def stones(id_, x, y):
    """A heap of stones to stoop for, as many as he likes."""
    return pickup(id_, x, y, 'BP006STONEPILE', Stone=True, Endless=True)


class Place:
    """Drawings placed against the ground the level already has: on his line, behind it at a depth, or swaying in front."""

    def __init__(self, level):
        self.level = level
        self.ground = floats.Ground(level)
        self.rnd = np.random.default_rng(1895401)

    def on(self, id_, dx, dy):
        """A point on a drawing the level already stands somewhere, by its Id: its position plus picture pixels."""
        o = next(o for o in self.level['WorldObjects'] if o.get('Id') == id_)
        return o['Position'][0] + dx, o['Position'][1] + dy

    def on_line(self, id_, x, tex, sink=8, **kw):
        w, h = size(tex)
        return still(id_, x, self.ground(x + w / 2) + sink - h, tex, **kw)

    def behind(self, id_, x, tex, depth, flip=False, **kw):
        """A drawing behind his line whose foot stays under the tread in every view it is seen in."""
        w, h = size(tex)
        rise, _ = floats.worst_rise(self.ground, (w, h, w / 2, w * 0.3), x, 0, kw.get('Scale', 1.0), depth, flip)
        return still(id_, x, rise + 6, tex, Depth=depth, FlipX=flip, **kw)

    def card(self):
        """The suffix of a trunk's card: rojo, brown or crimson, so no stretch is one red."""
        return ('', 'BROWN', 'CRIMSON')[int(self.rnd.choice(3, p=(0.35, 0.3, 0.35)))]

    def front(self, id_, x, tex, depth, sway, top, scale=1):
        """Something swaying in front, its top `top` above the ground under it: a maguey out of the bottom of the view, fans from above."""
        w, h = size(tex)
        hung = 'PENCA' in tex or 'LAUNDRY' in tex
        #--- Hung things are printed only half to the key ink, so the washing and the fans keep their colour.
        kw = {'SwayPivot': [w // 2, 0], 'Darkness': 0.45} if hung else {}
        return still(id_, x, self.ground(x + w * scale / 2) - top, tex, Scale=scale, Depth=depth, Sway=sway, **kw)


#--- The order a level file's fields have always come in.
FIELDS = ('LevelContentLocation', 'LevelName', 'Chapter', 'PlayerStart', 'Checkpoints', 'DeathY', 'BottomY', 'Deeps', 'TopY', 'Framing', 'Haze', 'Darks', 'Triggers',
          'Reactions', 'CueName', 'BackGroundList', 'WorldSprites', 'WorldObjects', 'Moods', 'Bare', 'Hazes', 'Emitters')


def _grass(name, rate):
    src = os.path.join(ROOT, 'art', 'ballpen', 'backdrops', f'{name}_0.json')
    below = json.load(open(src, encoding='utf-8'))['Below']
    return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(3)], Type='Bottom', Scale=0, StretchToDesignWidth=False, Fade=0.0, Below=below)


def cane_tops():
    """L7's foreground in place of the grass (tools/ballpen/backdrop_l7.py's LayerCane): low tops of cane far apart, sliding a little faster than the ground."""
    src = os.path.join(ROOT, 'art', 'ballpen', 'backdrops', '0013', 'LayerCane_0.json')
    below = json.load(open(src, encoding='utf-8'))['Below']
    return dict(ScrollRate=1.12, TexturesNames=[f'LayerCane_{k}' for k in range(4)], Type='Bottom', Scale=0, StretchToDesignWidth=False, Fade=0.0, Below=below)


#--- The plants the machete cuts (the Thicket creature, tools/ballpen/plants.py): the picture the level names and the rig.
THICKETS = {'marabu': ('BP1763MARABUA', 'BP1763MARABU'), 'guao': ('BP1768GUAOSTEM', 'BP1768GUAO'), 'guao green': ('BP1899GUAOGREEN', 'BP1899GUAOGREEN')}


def patch(name, signal, plants, y, **kw):
    """Plants that come up at him, together as they grow and never strung out one every two screens (Fabio, 2026-12-23): plants are
    (x, kind, scale, blows). Each has its own signals, <signal>.<k>.hurt and .cut. Returns the creatures and the reactions to their blows."""
    creatures, reactions = [], []
    for k, (x, kind, scale, hits) in enumerate(plants, 1):
        tex, rig = THICKETS[kind]
        hurt, cut = f'{signal}.{k}.hurt', f'{signal}.{k}.cut'
        fields = dict(Rig=rig, Scale=scale, Hits=hits, HurtSignal=hurt, CutSignal=cut)
        creatures.append(creature(f'{name} {k}', 'Thicket', x, round(y(x)) + 4, tex, **dict(fields, **kw)))
        reactions += [dict(On=hurt, Cue='smw_thud', Shake=0.12), dict(On=cut, Cue='smw_thud', Shake=0.3, Remember=True)]
    return creatures, reactions


def far_grass():
    """The grass a step behind every chapter shares (tools/ballpen/backdrop_grass.py), with the room its drawing runs on under the frame."""
    return _grass('Layer4', 0.96)


def grass():
    """The near grass every chapter shares (tools/ballpen/backdrop_grass.py), with the room its drawing runs on under the frame."""
    return _grass('Layer5', 0.99)


def level(**fields):
    """A level's fields in the file's order; the span lists start empty for the scenes to add to."""
    fields = dict(dict(Deeps=[], Darks=[], Triggers=[], Reactions=[], WorldSprites=[], Moods=[], Bare=[], Hazes=[], Emitters=[]), **fields)
    return {k: fields[k] for k in FIELDS if k in fields} | {k: v for k, v in fields.items() if k not in FIELDS}


def fmt(v):
    if isinstance(v, dict):
        return '{ ' + ', '.join(json.dumps(k) + ': ' + fmt(x) for k, x in v.items()) + ' }'
    if isinstance(v, list):
        return '[ ' + ', '.join(fmt(x) for x in v) + ' ]' if v else '[]'
    return json.dumps(v, ensure_ascii=False)


def write(level, name):
    """Writes Content/Levels/<name>.json, one object a line; a span list left empty is left out."""
    level = {k: v for k, v in level.items() if v or k not in ('Moods', 'Bare', 'Hazes', 'Emitters')}
    #--- Laid out in the old framing, his feet mid-screen; carried here to the game's, his feet low (floats.reframe).
    floats.reframe(level)
    #--- Where build.py grew a card, the placement it moved to keep the drawing still (tools/media/shifts.py).
    shifts.apply(level)
    level = {k: level[k] for k in FIELDS if k in level} | {k: v for k, v in level.items() if k not in FIELDS}
    lines = ['{']
    keys = list(level.keys())
    for k in keys:
        v = level[k]
        comma = ',' if k != keys[-1] else ''
        if k in ('WorldObjects', 'Triggers', 'Reactions', 'BackGroundList', 'Checkpoints', 'Darks', 'Moods', 'Hazes', 'Emitters'):
            lines.append('  %s: [' % json.dumps(k))
            lines.append(',\n'.join('    ' + fmt(o) for o in v))
            lines.append('  ]' + comma)
        else:
            lines.append('  %s: %s%s' % (json.dumps(k), fmt(v), comma))
    lines.append('}')
    text = '\n'.join(lines) + '\n'
    json.loads(text)
    io.open(os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Levels', name + '.json'), 'w', encoding='utf-8').write(text)
    print(name, len(level['WorldObjects']), 'objects')
    untranslated(level)
    cut_pictures(name)


def cut_pictures(name):
    """Names every picture the level shows cut by its card, in some view, with nothing over the cut (tools/shots/cuts.py; Fabio, 2026-12-11)."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'shots'))
    import cuts
    found = cuts.check(name, 100) if name in [f'L{k}' for k in range(1, 15)] else []
    for _, at, tex, id_, side, n, _ in sorted(found, key=lambda f: f[1]):
        print(f'  CUT {tex} "{id_}" {side} edge, {n} px seen from x {at}')
    if found:
        print(f'  {len(found)} cut pictures in {name}: fix each (sweep.py {name} --at x --marks), or say why in cuts.py ALLOWED')


def untranslated(level):
    """Names every line the player reads that English.json lacks: an English player would read it in Spanish (Fabio, 2026-11-13)."""
    english = json.load(io.open(os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'English.json'), encoding='utf-8-sig'))['Lines']
    said = [r.get('Text') for r in level.get('Reactions', [])] + [level.get('Chapter', {}).get(k) for k in ('Place', 'Date', 'Epigraph')]
    for line in dict.fromkeys(t for t in said if t and t not in english):
        print('  NO ENGLISH in English.json:', line)


def register(sheet):
    """Puts the entries in art/props.json, an entry already there replaced in place so a changed cut line is never stale, and adds any
    image the content build lacks to Content.mgcb."""
    p = os.path.join(ROOT, 'art', 'props.json')
    s = io.open(p, encoding='utf-8', newline='').read()

    def block(e):
        return '    {\n' + ',\n'.join('      %s: %s' % (json.dumps(k), fmt(v)) for k, v in e.items()) + '\n    }'

    for e in sheet:
        found = re.search(r'\n    \{\n      "Name": "%s",.*?\n    \}' % re.escape(e['Name']), s, re.S)
        if found:
            s = s[:found.start()] + '\n' + block(e) + s[found.end():]
        else:
            tail = s.rstrip().rfind('}\n  ]')
            s = s[:tail + 1] + ',\n' + block(e) + s[tail + 1:]
    json.loads(s)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    m = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Content.mgcb')
    s = io.open(m, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for e in sheet:
        name = e['Name']
        if '/build:' + pictures.rel(name) in s:
            continue
        s = s.rstrip(nl) + nl + nl.join(['', '#begin ' + pictures.rel(name), '/importer:TextureImporter', '/processor:TextureProcessor',
              '/processorParam:ColorKeyColor=255,0,255,255', '/processorParam:ColorKeyEnabled=True', '/processorParam:GenerateMipmaps=False',
              '/processorParam:PremultiplyAlpha=True', '/processorParam:ResizeToPowerOfTwo=False', '/processorParam:MakeSquare=False',
              '/processorParam:TextureFormat=Color', '/processorParam:Version=3.8.5.1', '/build:' + pictures.rel(name)]) + nl
    io.open(m, 'w', encoding='utf-8', newline='').write(s)


#--- An end's first (at the west, last) 320px redraw the wall's own edge, laid over it (countryside.WALL_OVERLAP).
WALL_OVERLAP = 320


def cane_wall(p, id_, x0, x1, depth, scale=1.0):
    """A run of the standing field behind his line from x0 to about x1: its west end, the repeating sheet, its east end.
    A depth prop slides by its depth and is not shrunk by it, so sheets printed at scale meet on screen W x scale / depth apart. A
    prop of another width is centred elsewhere and slides differently, so each end is placed by its own width to lie its overlap
    over the wall's edge in every view; a hair nearer, so it draws over the wall."""
    W, (we, _) = 1600, size('BP416CANAWALLEND')
    step = W * scale / depth
    sheets, x = [], x0
    while x < x1:
        sheets.append(p.behind(f'{id_} {len(sheets)}', x, 'BP415CANAWALL', depth, Scale=scale))
        x += step
    first, last = sheets[0]['Position'], sheets[-1]['Position']
    west = first[0] - scale * ((we - WALL_OVERLAP) + (1 - depth) * (W - we) / 2) / depth
    east = last[0] + scale * ((W - WALL_OVERLAP) + (1 - depth) * (we - W) / 2) / depth
    ends = [still(f'{id_} west end', west, first[1], 'BP419CANAWALLWEST', Scale=scale, Depth=round(depth + 0.0005, 4), FlipX=False),
            still(f'{id_} east end', east, last[1], 'BP416CANAWALLEND', Scale=scale, Depth=round(depth + 0.0005, 4), FlipX=False)]
    return sheets + ends
