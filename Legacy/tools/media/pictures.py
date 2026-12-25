"""Where one of the game's pictures lives: a folder of Content/Images when the game loads it, art/tool_inputs when only a tool reads it.

A picture with a file in art/tool_inputs is read from there and redrawn there (Fabio, 2026-12-11: what only the tools use lives apart from
the game's). The game's are sorted into six folders (Fabio, 2026-12-15): Backdrops, Terrain, Props, Creatures (people and animals), Sprites
(frame sheets) and Interface (menus, HUD, particles); the game finds a picture by its bare name in any of them. A new picture goes where
category() says, and tools/media/sort_images.py sorts anything left loose in Images. The JSON beside pictures (rigs, sheets, machines) is in
Content/Rigs.
"""
import os
import re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CONTENT = os.path.join(ROOT, 'PMGuanabo2x4', 'Content')
GAME = os.path.join(CONTENT, 'Images')
RIGS = os.path.join(CONTENT, 'Rigs')
TOOL_INPUTS = os.path.join(ROOT, 'art', 'tool_inputs')

#--- Backdrops keep their own folder per backdrop; the five others are flat.
BACKDROPS = 'Backdrops'
FOLDERS = ('Terrain', 'Props', 'Creatures', 'Sprites', 'Interface')
PARKED = 'Unused'
EXTENSIONS = ('.png', '.jpg', '.bmp')

_index = None
#--- Suffixes of a picture's copies.
COPY = re.compile(r'(_\d+|Flat|Color|FAR|CLEAR)$', re.I)


def index(fresh=False):
    """Bare file name (with extension, lower case) to its folder under Images, for the five flat folders, Unused and anything loose."""
    global _index
    if _index is None or fresh:
        _index = {}
        for folder in ('',) + FOLDERS + (PARKED,):
            d = os.path.join(GAME, folder)
            if not os.path.isdir(d):
                continue
            for f in os.listdir(d):
                if os.path.isfile(os.path.join(d, f)):
                    _index.setdefault(f.lower(), folder)
    return _index


def remember(filename, folder):
    """Notes a file just written, so later lookups in this run find it."""
    index()[filename.lower()] = folder


def category(name):
    """The folder a picture belongs in by its name alone, for one no level places yet; sort_images.py also sorts by use."""
    n = name.upper()
    if re.match(r'^(SS|ESP|SM|SP)\d', n):
        return 'Sprites'
    if re.match(r'^(MN|MSK)\d', n) or 'BOTTLE' in n or 'POSTER' in n:
        return 'Interface'
    if re.match(r'^(GR|GRS|TERRAIN)\d', n) or re.search(r'EARTH|TREAD|LIP|BANK|GROUND|VERGE|CLIFF|SLOPE|FLOOR|LEDGE|SHELF', n):
        return 'Terrain'
    return 'Props'


def find(filename):
    """The full path of a file under Images by its bare name (with extension), or None."""
    folder = index().get(filename.lower())
    return None if folder is None else os.path.join(GAME, folder, filename)


def place(filename, folder=None):
    """Where to read or write a picture file: where it is, else in its category's folder."""
    found = find(filename)
    if found:
        return found
    stem, ext = os.path.splitext(filename)
    #--- A copy of a picture (its stacked card, Flat, Color or FAR version) goes beside it.
    base = COPY.sub('', stem)
    while not folder and base and base != stem:
        near = index().get((base + ext).lower()) or index().get((base + '.png').lower())
        if near is not None:
            folder = near
        stem, base = base, COPY.sub('', base)
    folder = folder or category(os.path.splitext(filename)[0])
    os.makedirs(os.path.join(GAME, folder), exist_ok=True)
    remember(filename, folder)
    return os.path.join(GAME, folder, filename)


def tool_only(name):
    """True when the picture is one only the tools read (its file is in art/tool_inputs)."""
    return os.path.exists(os.path.join(TOOL_INPUTS, name + '.png'))


def path(name, ext='.png'):
    """The file to read or write for a picture name without extension."""
    return os.path.join(TOOL_INPUTS, name + ext) if tool_only(name) else place(name + ext)


def rel(name, ext='.png'):
    """The picture's path as Content.mgcb names it, Images/<folder>/<name>.png."""
    full = path(name, ext)
    return os.path.relpath(full, CONTENT).replace(os.sep, '/')


def rig(filename):
    """A picture's JSON beside it (<prefix>.rig.json, .anim.json, .machine.json...): in Content/Rigs."""
    os.makedirs(RIGS, exist_ok=True)
    return os.path.join(RIGS, filename)
