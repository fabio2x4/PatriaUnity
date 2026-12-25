"""The garita, the road on past the loma at night to L1's end (PATRIA 3.4d, milestone 11), from AT, W long, after l1_loma.py.

- The road at night (AT to GARITA): room to walk after the loma.
- The garita, the border post up on its stilts, empty, its farol lit, its ladder up to the deck; the dead guásima past it, its limb
  out west over the road.
- On (TREE to AT + W): the road on.
The map beat that was here is gone (Fabio, 2026-11-21): it stood in for the Manifesto, and he carries the map from the start.
The art is tools/ballpen/guardhouse.py's; the ground is art/ballpen/plans/L1_border.json.
"""
import kit
from kit import still, creature, leaves, mist, size, climb
import guardhouse as art
import l1_loma as loma

PLAN = kit.plan('L1_border')

AT, W = loma.AT + loma.W, 3000
#--- The garita's west edge; the guásima's trunk, the limb's broken tip 280 west of it; a checkpoint before the garita.
GARITA = 24100
TREE_X = 24900
CHECK = 23900


def road_on(p):
    """The road at night after the loma: cana palms and a bayahonda behind, cardones, a tuna on his line, a maguey in front, bats."""
    out = [p.behind('border cana 0', 23560, 'BP246CANA', 0.86),
           p.behind('border bayahonda', 23780, 'BP247BAYAHONDA', 0.92, True),
           p.behind('border cardon 0', 23460, 'BP241CARDON', 0.95, True),
           p.on_line('border tuna 0', 23700, 'BP244TUNA', Passable=True),
           p.behind('border cardon 1', 25300, 'BP242CARDONB', 0.95),
           p.behind('border cana 1', 25560, 'BP246CANA', 0.84, True),
           p.behind('border bayahonda 1', 25780, 'BP247BAYAHONDA', 0.9),
           p.behind('border tuna 1', 26050, 'BP244TUNA', 0.97, True),
           p.front('border maguey', 23620, 'BP245MAGUEY', 1.3, 0.8, 760),
           p.front('border maguey 1', 25700, 'BP245MAGUEY', 1.3, 0.8, 760)]
    out.append(creature('border bats', 'Flock', 24600, 150, 'BP178MURCIELAGO', Scale=0.7, Depth=0.85, Count=5, Frames=2, Beats=8, Pace=170, WakesAtX=24200,
                        MinX=24600, MaxX=23200))
    out.append(mist('border mist', 23500, 560, 2600, 100, 0.9, 3, 0.14))
    return out


def garita(p):
    """The garita on its stilts, its deck and ladder."""
    gw, gh = art.GARITA
    gy = int(p.ground(GARITA + gw / 2)) + 8 - art.GARITA_GROUND
    deck_top = gy + art.GARITA_DECK
    dx0 = GARITA + art.DECK_X[0]
    out = [still('the garita', GARITA, gy, 'BP356GARITA', Passable=True, Glow=200, GlowStrength=0.85, GlowAt=list(art.FAROL)),
           still('the garita deck', dx0, deck_top, 'BP357GARITADECK', OneWay=True),
           climb('the garita ladder', dx0 - art.RUNG[0] + 6, deck_top + 10, int(p.ground(dx0 - 20)), art.RUNG[0], 'BP358GARITARUNG')]
    return out


def guasima(p):
    """The dead guásima, its limb out west over the road."""
    tree_x = TREE_X - art.TREE_TRUNK
    tree_y = int(p.ground(TREE_X)) + 6 - art.TREE_GROUND
    limb_top = tree_y + art.TREE_LIMB[1]
    lw, lh = art.LIMB
    out = [still('the guasima', tree_x, tree_y, 'BP360GUASIMA', Passable=True),
           still('the guasima limb', TREE_X - lw + 20, limb_top, 'BP361GUASIMALIMB', OneWay=True)]
    out.append(leaves('border leaves', 24200, 25000, -80, 640, 0.1))
    return out


def lay(level):
    """Lays the road at night, the garita and the guásima."""
    treads = kit.ground(level, [PLAN], 1200)
    p = kit.Place(level)
    objs = road_on(p) + garita(p) + guasima(p)
    level['WorldObjects'] = level['WorldObjects'] + objs + treads
    level['Checkpoints'] = sorted(level['Checkpoints'] + [[CHECK, int(p.ground(CHECK)) - 168], [25300, int(p.ground(25300)) - 168]])
    print(len(objs), 'border objects')
