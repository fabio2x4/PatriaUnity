"""What L1 and L2 agree on. Until 2026-11-11 the road out of Montecristi ran on into Cabo Haitiano and L1's END was L2's x 0; now L1
goes on past END to its wharf and the schooner (l1_harbor.py), and the sea is between the two (Content/Scenes/Sailing.json).

L1 is one walk from Gómez's yard to the wharf, L2 from the edge of Cabo Haitiano to the Nordstrand's helm. Both stand
in front of backdrops of their own (FOLDERS), and the night that comes over the loma in L1 is the town's. The night is in the sky
(Fabio, 2026-11-05): no dark laid over the world, only in the Nordstrand's hold; L1's night sky fades in over its day sky from the loma.
"""
import kit

END = 26400
#--- A span across the seam runs on this far past it, so its fall is never seen in either.
RUN_ON = 3000

#--- The town at night: [fall, saturation, mist, vignette, glow, rain kept, motes], colour taken down a little, no shaft of light.
NIGHT = '#AEB4C6'
NIGHT_MOOD = [900, 0.8, 0.3, 0.3, 0.0, 1.0, 0.12]
#--- How far it takes L1's night sky to come on.
NIGHT_FALL = 1800

#--- Each chapter's own far layers, four tiles each (tools/ballpen/backdrop.py draws them into images/0001BG/<folder>); the clouds and
#--- the grass in front are everyone's.
FOLDERS = {'L1': '0009', 'L2': '0010'}


def layer(rate, name, fade, n=4, kind='Top', **span):
    return dict(ScrollRate=rate, TexturesNames=[f'{name}_{k}' for k in range(n)], Type=kind, Scale=0, StretchToDesignWidth=False, Fade=fade, **span)


def backdrop(night_from=None, night_to=END + RUN_ON):
    """The layers back to front. L2 is all night, its far layer the night sky and no day clouds; L1's night sky comes on from night_from
    and runs to night_to."""
    if night_from is None:
        far = [layer(0.12, 'Layer0', 0.08)]
    else:
        span = [night_from, night_to, NIGHT_FALL]
        far = [layer(0.12, 'Layer0', 0.22), layer(0.12, 'LayerNight', 0.08, Shown=span), layer(0.22, 'LayerCld', 0.35, Hidden=span)]
    return far + [layer(0.38, 'Layer1', 0.10), layer(0.6, 'Layer2', 0.04), kit.far_grass(), kit.grass()]


#--- What both levels share besides: the sky's haze, the music, how high and low the view goes.
SETTINGS = dict(TopY=-400, Haze='#EFE7D6', DeathY=1470, BottomY=1290, CueName='Super_Metroid_Maridia_Sandy_Desert')


def mood(a, b):
    return [a, b] + NIGHT_MOOD


def haze(a, b):
    return {'From': a, 'To': b, 'Fall': 900, 'Color': NIGHT}
