"""Builds placeholder chapters in the diary's order (CHAPTERS_PLAN.md, 2026-11-22). Since 2026-12-10 there are none: every chapter
is authored in its own script (l1.py to l14.py), and CHAPTERS is empty. It stays for a chapter to come. Each placeholder is a
short stretch of ground already drawn for an earlier chapter, laid from x 0, with its card, a backdrop, and a trigger at its end that hands
on to the next. They are stand-ins to author over; nothing here is the chapter's own art.

Run:
    py tools/levels/chapters.py          all of them
    py tools/levels/chapters.py L6       some
"""
import copy
import json
import os
import sys

import kit

LEVELS = os.path.join(kit.ROOT, 'PMGuanabo2x4', 'Content', 'Levels')
#--- What every chapter on Martí's road has by now (the cave's list); Gómez carries less of it.
CARRIES = ['backpack', 'revolver', 'rope', 'lantern', 'compass']
MACEO = 'SS005MACEO'
GOMEZ = 'SS004GOMEZ'
#--- A still is copied only when every key it has is one of these: signals, rooms and thresholds belong to the chapter it came from.
STILL_KEYS = {'kind', 'Id', 'Position', 'TextureName', 'Scale', 'Intent', 'Passable', 'Depth', 'FlipX', 'FrontTexture', 'Tread', 'Sway', 'SwayPivot',
              'Darkness', 'Fade', 'Tall', 'Foot', 'Glow', 'GlowStrength', 'GlowAt', 'GlowColor', 'Flame', 'FlameAt', 'Spin', 'HazeColor', 'Hides', 'OneWay'}
#--- Weather in the air: mists and falling leaves come with the drawings.
AIR = ('mist', 'leaves')
SLOPED_KEYS = {'kind', 'Id', 'Position', 'Surfaces', 'TextureName', 'Scale', 'Intent', 'FlipX', 'Depth'}
#--- The keys a backdrop layer keeps; Cut, Outside and Inside tie a layer to its own chapter's rooms.
LAYER_KEYS = ('ScrollRate', 'TexturesNames', 'Type', 'Scale', 'StretchToDesignWidth', 'Fade', 'Below', 'Lift', 'Tint')


class Chapter:
    """One placeholder: its card, the ground it borrows (`source` level, [x0, x1) of it), the backdrop it borrows, and what it hands on to.
    `props` copies the source's drawings with the ground; `sky` keeps a night or dusk layer of the backdrop, shown from `sky_from` on."""

    def __init__(self, name, level_name, signal, card, source, span, backdrop, nxt, props=True, sky=None, sky_from=0, rain=0.0, ending=None,
                 player=None, carries=CARRIES, top_y=-600, combat=True):
        self.name, self.level_name, self.signal, self.card = name, level_name, signal, card
        self.source, self.span, self.backdrop, self.nxt = source, span, backdrop, nxt
        self.props, self.sky, self.sky_from, self.rain, self.ending = props, sky, sky_from, rain, ending
        self.player, self.carries, self.top_y, self.combat = player, carries, top_y, combat


CHAPTERS = [
    #--- L6, la loma de Pavano, is authored since 2026-12-06: tools/levels/l6.py.
    #--- Arroyo Hondo (25 April) is the first stretch of L7 since 2026-12-04: l7.py.
    #--- L9, La Mejorana, is authored since 2026-12-06: tools/levels/l9.py.
    #--- L10, Baraguá y el Cauto, is authored since 2026-12-08: tools/levels/l10.py.
    #--- L11, Dos Ríos, is authored since 2026-12-10: tools/levels/l11.py.
    #--- L12, la Trocha, played by Maceo, is authored since 2026-12-08: tools/levels/l12.py.
    #--- L13, La Habana, and L14, the Quinta de los Molinos, are authored: tools/levels/l13.py and l14.py.
]


def load(name):
    return json.load(open(os.path.join(LEVELS, name + '.json'), encoding='utf-8-sig'))


def borrowed(src, span, props):
    """The source's ground (and drawings, with props) whose x is in span, moved to start at 0. A depth prop sits where it is drawn when the
    view centres on it, so moving it and the view together keeps it against the ground."""
    x0, x1 = span
    out, dropped = [], []
    for o in src['WorldObjects']:
        x = o.get('Position', [None])[0]
        if x is None or not x0 <= x < x1:
            continue
        kind = o['kind']
        if kind == 'sloped' and set(o) <= SLOPED_KEYS and not o.get('TextureName', '').endswith('CLEAR'):
            pass
        elif kind == 'still' and set(o) <= STILL_KEYS and o.get('Hides') in (None, True) and (props or o.get('Tread') or o['Id'].startswith('tread ')):
            pass
        elif kind in AIR and props:
            pass
        else:
            dropped.append(o['Id'])
            continue
        o = copy.deepcopy(o)
        o['Position'] = [o['Position'][0] - x0, o['Position'][1]]
        out.append(o)
    return out, dropped


def backdrop(src, sky, sky_from):
    """The source's layers outside any room, each once; a night or dusk layer only when the chapter asks for that sky."""
    out, seen = [], set()
    for layer in src['BackGroundList']:
        if layer.get('Inside'):
            continue
        name = layer['TexturesNames'][0].rsplit('_', 1)[0]
        if 'Shown' in layer and name != sky:
            continue
        key = (name, layer['ScrollRate'])
        if key in seen:
            continue
        seen.add(key)
        kept = {k: layer[k] for k in LAYER_KEYS if k in layer}
        if 'Shown' in layer:
            kept['Shown'] = [sky_from, 1000000, layer['Shown'][2]]
        out.append(kept)
    return out


def build(c):
    src, sky_src = load(c.source), load(c.backdrop)
    objects, dropped = borrowed(src, c.span, c.props)
    width = c.span[1] - c.span[0]
    #--- Far enough short of the borrowed ground's end that a held run is still on it when the fade closes (about 500px a second).
    ends = width - (2600 if c.ending else 1500)
    chapter = dict(c.card, Carries=c.carries, CardSeconds=4.0, CombatEnabled=c.combat, Next=c.nxt)
    if c.rain:
        chapter['Rain'] = c.rain
    if c.player:
        chapter['Player'] = c.player
    reactions = [dict(On=c.signal, Fade=2.0, FadeHold=2.0), dict(On=c.signal, Delay=2.5, EndsChapter=True)]
    if c.ending:
        #--- The diary's line over the last of the walk, then the fade.
        reactions = [dict(On=c.signal, Text=c.ending, TextSeconds=4.0, Voice='Diary'), dict(On=c.signal, Delay=2.5, Fade=2.0, FadeHold=2.0),
                     dict(On=c.signal, Delay=4.5, EndsChapter=True)]
    level = kit.level(
        LevelContentLocation=sky_src['LevelContentLocation'], LevelName=c.level_name, Chapter=chapter,
        PlayerStart=[300, 0], Checkpoints=[], DeathY=1470, TopY=c.top_y, Framing=640, Haze='#EFE7D6', CueName=src.get('CueName', 'Super_Metroid_Maridia_Sandy_Desert'),
        Triggers=[dict(Position=[ends, -1200], Size=[120, 2600], OnEnter=c.signal, Once=True)],
        Reactions=reactions, BackGroundList=backdrop(sky_src, c.sky, c.sky_from), WorldObjects=objects)
    g = kit.floats.Ground(level)
    level['PlayerStart'] = [300, round(g(300)) - 168]
    level['Checkpoints'] = [[x, round(g(x)) - 175] for x in range(1600, ends - 400, 1600)]
    kit.write(level, c.name)
    if dropped:
        print('  left behind:', ', '.join(sorted(set(dropped)))[:600])


def main():
    asked = set(sys.argv[1:])
    for c in CHAPTERS:
        if not asked or c.name in asked:
            build(c)


main()
