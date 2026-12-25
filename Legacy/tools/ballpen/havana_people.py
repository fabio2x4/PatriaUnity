"""The people of Havana on 24 February 1899 (Fabio, 2026-12-01: "make carriages and people abundant, unique"), from BP1076.

Each figure is drawn as square.py draws the people of L2's square (twice the size seen, laid at about half, facing east), but walks: its
legs are a THIGH from the hip to the knee and a SHIN from the knee to the sole with the shoe, drawn hanging straight, which the game swings
for both legs, the far one darker; a woman's skirt hangs from the waist over a FOOT. Every man is drawn to the same pivots and every woman
to the same, so the game dresses each passer-by from several figures' parts (one's head, another's coat, a third's trousers) and no two
in the street are alike. Things carried are their own parts held in the hand: the Cuban flag, a parasol.

Writes each art/ballpen/<Name>.json, its sheet entry and Content/Images/<prefix>.rig.json; change this and rerun it, never the JSON:
    py tools/ballpen/havana_people.py [Name ...]
    py tools/ballpen/build.py <the names it prints> --register
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import square as sq
from square import card, ellipse, line, FEET, HIP, NECK, SHOULDER, FAR_SHOULDER, TORSO_BOX, HEAD_BOX, LEGS_BOX, POINTS
from square import ARM_W, ARM_TOP, ARM_LEN, FORE_W, FORE_TOP, FORE_LEN
from palmar import write, upsert
from buildings import op
import havana_turns as turns
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures

IMAGES = sq.IMAGES

#--- The legs' joints in the figure's pixels: the hip is square.py's, the knee half way down, the sole under the ankle.
KNEE = (64, 240)
SOLE = (64, 330)
THIGH_BOX = (34, 140, 94, 256)
SHIN_BOX = (30, 226, 112, 342)
SKIRT_BOX = (14, 136, 112, 340)
WAIST = (63, 150)
FOOT_BOX = (40, 300, 112, 338)


#--- His pen (Fabio, 2026-12-01: "follow my beecat style and guitar head style a bit more"): every part drawn half as large again as
#--- square.py's figures, so the same pen is finer on it; the tone laid in more passes, closer, and crossed in the shadows as the bee's
#--- body is; contours thinner. The game prints them at 1/Density.
K = 1.5


def scaled(o, k=K):
    o = dict(o)
    for key in POINTS:
        if key in o:
            o[key] = [[round(x * k, 1), round(y * k, 1)] for x, y in o[key]]
    if 'At' in o:
        o['At'] = [round(o['At'][0] * k, 1), round(o['At'][1] * k, 1)]
    for key in ('R', 'Reach'):
        if key in o:
            o[key] = round(o[key] * k, 2)
    if o['Op'] == 'tube' and 'Width' in o:
        o['Width'] = [round(w * k, 2) for w in o['Width']] if isinstance(o['Width'], list) else round(o['Width'] * k, 2)
    return o


def penned(o):
    """One op as his pen lays it: tone in four close passes, contours fine, hatching crossed."""
    kind = o['Op']
    if kind == 'form':
        o = dict(o, Width=round(o.get('Width', 1.6) * 0.75, 2), Passes=4, Spacing=2.3, Rim=0.22, Hi=round(min(1.0, o.get('Hi', 0.85) + 0.08), 2))
        if 'Along' not in o and not o.get('Sharp'):
            o['Fine'] = True
        return [o]
    if kind == 'outline':
        return [dict(o, Width=round(o.get('Width', 1.6) * 0.8, 2))]
    if kind == 'hatch':
        if o.pop('Plain', False):
            return [dict(o, Width=0.55)]
        o = dict(o, Passes=3, Spacing=2.6, Width=0.6, Hi=round(min(o.get('Hi', 0.85), 0.9), 2))
        cross = dict(o, Angle=o.get('Angle', 62) + 68, Lo=round(min(1.0, o.get('Lo', 0.08) + 0.3), 2), Hi=round(min(o.get('Hi', 0.85), 0.75), 2), Passes=1, Spacing=3.2)
        return [o, cross]
    if kind == 'tube':
        return [dict(o, Contour=1.0)]
    if kind == 'shadow':
        return [dict(o, Spacing=1.3)]
    return [o]


def inked(cards):
    out = []
    for c in cards:
        ops = []
        for o in c['Ops']:
            ops += penned(scaled(o))
        out.append(dict(c, Size=[round(c['Size'][0] * K), round(c['Size'][1] * K)], Ops=ops))
    return out


def cut(box_, seed, cards):
    return inked(sq.cut(box_, seed, cards))


def at(box_, p):
    return [round(v * K, 1) for v in sq.at(box_, p)]


#--- The face as his guitar's head is drawn: the eye deep under a heavy brow, a ringed socket staring out of it, the cheek hollowed in
#--- crossed hatching, lines from the nose to the mouth, the ear's rim ribbed; the neck a ribbed column, as the guitar's is.
def face(spec):
    woman = spec['sex'] == 'woman'
    ops = sq.face(spec)[1:]
    neck = [op('tube', spine=[[64, 46], [65, 58], [66, 70]], width=[17, 18, 20], ribs=0.24, style='rib', hi=0.85)]
    ops = neck + ops
    ops += [op('hatch', region=[[67, 38], [75, 40], [77, 46], [70, 47]], angle=58, lo=0.05, hi=0.3, plain=True),
            line([79, 41], [76, 46], [78, 51], w=0.8, weight=0.55),
            line([71, 50], [77, 55], w=0.7, weight=0.4),
            op('outline', points=ellipse(61.5, 35.5, 2.8, 4.2, 12), closed=True, width=0.6, weight=0.4)]
    if not woman:
        ops += [op('hatch', region=[[71, 25], [80, 24.5], [80.5, 27.5], [72, 28.5]], angle=30, lo=0.2, hi=0.6, plain=True),
                line([69, 22], [74, 19.5], [80, 21], w=0.7, weight=0.45), line([68, 33], [70, 37], w=0.7, weight=0.4)]
    return ops


def eye():
    """The eye wide, its white under the brow, the iris a ribbed socket with its pupil (the flower sheet's eye, the guitar's stare)."""
    return [op('form', points=[[72.5, 29.4], [76, 28], [79.8, 29.4], [80.4, 32.6], [76.5, 34], [73, 33]], lo=0.0, hi=0.12, width=0.8),
            op('port', at=[77.0, 31.2], r=2.3, ribbed=True),
            line([72, 29.2], [76, 27.6], [80.2, 28.8], w=1.2, weight=1.0), line([73.5, 34.2], [77, 35.2], [80, 34], w=0.6, weight=0.4)]


def mouth(spec):
    """The mouth open in a shout: the dark of it, the lips drawn back; on another card the teeth (the guitar head's grin)."""
    woman = spec['sex'] == 'woman'
    dy = -0.4 if woman else 0.0
    dark = [op('form', points=[[78.5, 43.8 + dy], [86.6, 42.8 + dy], [87.4, 46 + dy], [85.6, 51.2 + dy], [80, 50.4 + dy], [77.4, 47.2 + dy]], lo=0.75, hi=1.0,
               width=1.0, sharp=True),
            line([77, 47], [74.5, 49.5], w=0.7, weight=0.5)]
    teeth = [op('form', points=[[79.4, 44.4 + dy], [86, 43.6 + dy], [86.2, 45.4 + dy], [79.6, 46 + dy]], lo=0.0, hi=0.2, width=0.6, sharp=True),
             op('form', points=[[80.4, 49.0 + dy], [85.4, 49.4 + dy], [85.2, 50.6 + dy], [80.6, 50.4 + dy]], lo=0.0, hi=0.2, width=0.6, sharp=True)]
    for x in (81.4, 83.0, 84.6):
        teeth.append(line([x, 44.2 + dy], [x, 45.8 + dy], w=0.5, weight=0.5))
    return dark, teeth


def leggings(kind):
    """Leggings over the shin's trouser, in bands like a bee's leg: the mambí's leather polainas strapped and riveted, the soldier's
    canvas ones laced."""
    ops = [op('form', points=[[53, 262], [76, 262], [77, 300], [76, 312], [55, 312], [53, 300]], along=[[64, 262], [65, 312]], lo=0.05, hi=0.55, width=1.2)]
    if kind == 'leather':
        for y in (272, 290, 306):
            ops += [op('tube', spine=[[53, y], [76, y + 1]], width=3.4, ribs=0.5, style='groove', hi=0.7), op('dot', at=[72, y + 1], r=1.0)]
    else:
        for y in range(258, 308, 7):
            ops.append(line([71, y], [77, y + 4], w=0.7, weight=0.6))
        ops.append(line([74, 256], [74, 310], w=0.8, weight=0.6))
    return ops


def machete(paper='bark'):
    """The machete at the mambí's hip in its leather sheath, the hilt's guard ribbed."""
    return [op('form', points=[[40, 146], [48, 148], [42, 200], [34, 202], [33, 196]], along=[[44, 148], [37, 200]], lo=0.3, hi=0.95, width=1.3),
            op('tube', spine=[[45, 146], [48, 132], [52, 124]], width=6, ribs=0.6, style='rib', hi=0.9), op('ball', at=[52, 123], r=3.4)]


def thigh(paper):
    """A trouser leg from the hip to the knee, hanging straight: its crease, the cloth pulling at the knee."""
    lo, hi = (0.06, 0.6) if paper in ('papel', 'beige', 'khaki', 'gris', 'stonelight') else (0.3, 0.95)
    leg = [[46, 148], [78, 150], [82, 170], [80, 205], [76, 248], [52, 248], [48, 205], [45, 170]]
    return [op('form', points=leg, along=[[62, 150], [64, 248]], lo=lo, hi=hi, width=1.6),
            line([66, 160], [66, 240], w=0.9, weight=0.5),
            line([54, 232], [64, 238], [76, 233], w=0.9, weight=0.55),
            op('hatch', region=[[45, 170], [52, 168], [54, 246], [52, 248], [48, 205]], angle=95, lo=lo + 0.25, hi=1.0)]


def shin(paper):
    """A trouser leg from the knee to the shoe, hanging straight, the cloth breaking over the shoe."""
    lo, hi = (0.06, 0.6) if paper in ('papel', 'beige', 'khaki', 'gris', 'stonelight') else (0.3, 0.95)
    leg = [[52, 230], [76, 230], [77, 262], [75, 300], [76, 318], [54, 318], [54, 300], [52, 262]]
    return [op('form', points=leg, along=[[64, 230], [65, 318]], lo=lo, hi=hi, width=1.6),
            line([65, 240], [65, 310], w=0.9, weight=0.45),
            line([55, 306], [62, 311], [70, 306], [76, 311], w=0.9, weight=0.6),
            op('hatch', region=[[52, 262], [57, 262], [58, 316], [54, 318], [54, 300]], angle=95, lo=lo + 0.25, hi=1.0)]


def shin_bare(paper):
    """A trouser leg rolled to the calf and torn there, the bare shin under it: an old soldier come barefoot from the war."""
    lo, hi = (0.06, 0.6) if paper in ('papel', 'beige', 'khaki', 'gris', 'stonelight') else (0.3, 0.95)
    leg = [[52, 230], [76, 230], [77, 262], [76, 284], [70, 290], [64, 284], [58, 291], [53, 284]]
    return [op('form', points=leg, along=[[64, 230], [65, 288]], lo=lo, hi=hi, width=1.6),
            line([55, 280], [76, 278], w=1.0, weight=0.6),
            op('hatch', region=[[52, 262], [57, 262], [58, 284], [53, 284]], angle=95, lo=lo + 0.25, hi=1.0)]


def bare_foot(skin):
    """The bare ankle and foot under the rolled trouser, the toes spread, the sole hard."""
    return (skin, [op('form', points=[[56, 282], [72, 282], [73, 312], [86, 318], [99, 324], [99, 331], [56, 331], [55, 312]], along=[[64, 284], [66, 328]], lo=0.1, hi=0.7, width=1.4),
                   line([86, 324], [86, 330], w=0.7, weight=0.5), line([92, 324], [92, 330], w=0.7, weight=0.5), line([60, 330], [96, 330], w=0.9, weight=0.6)])


def shoe(paper):
    """The shoe at the foot of the shin, its toe east, the welt and the lace."""
    return (paper, [op('form', points=[[54, 312], [72, 310], [86, 316], [98, 323], [99, 330], [54, 331], [52, 322]], lo=0.25, hi=0.95, width=1.6),
                    line([62, 318], [82, 319], w=0.9, weight=0.5), line([54, 327], [98, 327], w=0.8, weight=0.45), op('dot', at=[78, 318], r=1.2)])


def foot(paper):
    """A woman's shoe, small, showing at the hem as she steps."""
    return (paper, [op('form', points=[[56, 320], [74, 318], [88, 323], [92, 330], [56, 332]], lo=0.35, hi=1.0, width=1.3), line([60, 326], [88, 327], w=0.8, weight=0.5)])


#--- The hats square.py does not draw.
def hat(spec):
    kind = spec['hat']
    if kind in ('panama', 'bowler', 'straw'):
        return sq.hat(spec)
    if kind == 'boater':
        ops = [op('form', points=[[50, 3], [82, 3], [82, 16], [50, 16]], lo=0.05, hi=0.5, width=1.4, sharp=True),
               op('form', points=[[36, 16], [96, 16], [96, 21], [36, 21]], lo=0.08, hi=0.55, width=1.5, sharp=True)]
        for k in range(7):
            ops.append(line([52 + k * 4.5, 4], [52 + k * 4.5, 15], w=0.7, weight=0.35))
    elif kind == 'top':
        #--- A silk top hat, tall and straight, the brim curled: the city's council in 1899.
        ops = [op('form', points=[[52, 17], [51, -24], [53, -30], [79, -30], [81, -24], [80, 17]], along=[[51, -8], [81, -8]], lo=0.45, hi=1.0, width=1.5, sharp=True),
               op('form', points=[[40, 19], [44, 14], [52, 15], [80, 14], [90, 12], [95, 16], [92, 21], [78, 22], [50, 22]], lo=0.45, hi=1.0, width=1.5),
               line([54, -22], [56, 10], w=0.8, weight=0.3)]
    elif kind == 'kepi':
        #--- A bandsman's kepi, its crown leaning forward, the peak black.
        ops = [op('form', points=[[52, 18], [50, 2], [54, -6], [80, -2], [82, 18]], along=[[50, 8], [82, 8]], lo=0.25, hi=0.8, width=1.5, sharp=True),
               op('form', points=[[78, 14], [96, 17], [95, 21], [80, 21]], lo=0.6, hi=1.0, width=1.3)]
    elif kind == 'hair':
        #--- No hat: his own dark hair, worn long over the collar, swept back.
        return [op('form', points=[[44, 40], [44, 22], [48, 12], [56, 5], [68, 3], [78, 6], [82, 14], [76, 15], [66, 13], [58, 18], [54, 30], [52, 44], [46, 46]],
                   along=[[48, 40], [78, 8]], lo=0.55, hi=1.0, width=1.4)]
    elif kind == 'campaign':
        #--- The American campaign hat: the crown pinched into four dents, the brim wide and stiff.
        ops = [op('form', points=[[50, 17], [52, 4], [60, -6], [66, -1], [72, -6], [80, 4], [82, 17]], along=[[50, 10], [82, 10]], lo=0.25, hi=0.85, width=1.5),
               line([66, -1], [66, 14], w=1.0, weight=0.6),
               op('form', points=[[28, 18], [52, 14], [82, 13], [104, 17], [102, 22], [76, 23], [34, 23]], lo=0.25, hi=0.85, width=1.6)]
    else:
        #--- The mambí's straw hat, its brim turned up in front, a cockade on it.
        ops = [op('form', points=[[50, 6], [58, -1], [74, -1], [82, 6], [82, 17], [50, 18]], along=[[50, 10], [82, 10]], lo=0.05, hi=0.55, width=1.4),
               op('form', points=[[24, 20], [46, 14], [82, 12], [96, 4], [104, 6], [100, 18], [76, 25], [34, 26]], lo=0.05, hi=0.6, width=1.5)]
        for k in range(7):
            ops.append(line([30 + k * 10, 22 - math.sin(k * 0.5) * 2], [36 + k * 10, 16], w=0.8, weight=0.45))
    ops.append(op('shadow', points=[[56, 20], [94, 19], [94, 34], [58, 34]], edge=[[56, 21], [94, 20]], reach=11, hi=0.75))
    return ops


def band(spec):
    kind = spec['hat']
    if kind == 'panama':
        return sq.hat_band(spec)
    if kind == 'boater':
        return [op('form', points=[[50, 9], [82, 9], [82, 15], [50, 15]], lo=0.4, hi=0.9, width=1.1, sharp=True)]
    if kind == 'mambi':
        return [op('form', points=ellipse(88, 9, 6, 6, 10), lo=0.2, hi=0.7, width=1.1), op('dot', at=[88, 9], r=2.0)]
    if kind == 'kepi':
        #--- The band's lyre badge and the braid round the crown.
        return [op('form', points=[[51, 10], [81, 12], [81, 16], [51, 15]], lo=0.2, hi=0.6, width=1.0, sharp=True), op('port', at=[74, 3], r=3.4)]
    return []


def mantilla():
    """A black lace mantilla over a low comb, falling over the back of the head to the shoulders: the lace in open rings, its scalloped edge."""
    m = [[44, 30], [46, 16], [54, 6], [64, 1], [72, 2], [78, 8], [76, 14], [66, 14], [58, 22], [56, 40], [54, 58], [50, 70], [40, 72], [36, 58], [40, 44]]
    ops = [op('form', points=m, along=[[64, 2], [44, 70]], lo=0.4, hi=0.95, width=1.3),
           op('form', points=[[60, 2], [64, -6], [72, -7], [76, -2], [74, 4], [66, 4]], lo=0.3, hi=0.8, width=1.1)]
    for k in range(5):
        ops.append(op('outline', points=ellipse(46 + k * 1.5, 34 + k * 7, 2.6, 2.2, 8), closed=True, width=0.8, weight=0.6))
    ops.append(line([36, 66], [40, 72], [44, 67], [48, 73], [52, 68], w=1.0, weight=0.8))
    return ops


def bun():
    """Dark hair drawn back into a bun at the nape, a flower in it."""
    return [op('form', points=[[46, 32], [47, 18], [55, 10], [66, 8], [76, 11], [80, 18], [74, 20], [64, 18], [56, 24], [52, 36], [48, 40]], along=[[50, 30], [76, 12]],
               lo=0.55, hi=1.0, width=1.4),
            op('form', points=ellipse(44, 30, 9, 8, 12), lo=0.6, hi=1.0, width=1.3)]


def flower():
    return [op('form', points=ellipse(48, 18, 6, 5, 10), lo=0.1, hi=0.6, width=1.0), op('dot', at=[48, 18], r=1.5)]


def bread():
    """The bread man's great basket on his head, the long loaves standing up in it (his photograph of the bread man, Havana)."""
    ops = [op('form', points=[[18, -6], [40, -14], [92, -14], [114, -6], [108, 10], [86, 16], [46, 16], [24, 10]], along=[[20, 0], [112, 0]], lo=0.15, hi=0.75, width=1.6)]
    for y in (-8, -1, 6, 12):
        ops.append(line([24, y], [66, y + 2], [108, y], w=0.9, weight=0.55))
    for k in range(13):
        x = 26 + k * 6.5
        ops.append(line([x, -12], [x + 1.5, 14], w=0.8, weight=0.4))
    ops.append(op('shadow', points=[[44, 16], [92, 16], [92, 26], [44, 26]], edge=[[44, 17], [92, 17]], reach=8, hi=0.8))
    return ops


def loaves():
    ops = []
    for k in range(9):
        x = 32 + k * 8.5
        top = -40 - 8 * math.sin(k * 0.9) - (6 if k in (3, 4, 5) else 0)
        ops.append(op('form', points=[[x - 4, -8], [x - 4.5, top + 6], [x, top], [x + 4.5, top + 6], [x + 4, -8]], along=[[x, -8], [x, top]], lo=0.1, hi=0.7, width=1.2))
        ops.append(line([x - 2, top + 10], [x + 2, top + 16], w=0.8, weight=0.5))
    return ops


def bandolier():
    """The mambí's cartridge belt across the chest, riveted, and the strap of the machete over the other shoulder."""
    belt = [[46, 70], [56, 66], [90, 148], [82, 154]]
    ops = [op('form', points=belt, lo=0.3, hi=0.85, width=1.3, sharp=True)]
    for k in range(7):
        t = (k + 0.5) / 7
        ops.append(op('dot', at=[round(52 + 34 * t, 1), round(70 + 80 * t, 1)], r=1.6))
    return ops


def buttons():
    """A uniform blouse's front: four pockets and the buttons down it."""
    ops = []
    for y in (100, 124, 148, 172):
        ops.append(op('dot', at=[74, y], r=2.0))
    for y in (92, 158):
        ops += [line([44, y], [60, y + 1], w=1.0, weight=0.6), line([76, y], [88, y - 1], w=1.0, weight=0.6)]
    return ops


#--- The wardrobe: each figure as square.py's specs, with the walk's legs. A man's coat 'papel' reads as white linen.
MEN = {
    'BP1076LINEN': dict(note="A gentleman in white linen and a panama with a crimson band, moustached.", seed=10761, skin='skinpale', coat='papel',
                        trousers='papel', shoes='chitin', hat='panama', hat_paper='beige', band='crimson', moustache=True),
    'BP1077FROCK': dict(note="An old gentleman of the Spanish years in a black frock coat and a bowler, his white beard.", seed=10771, skin='skinpale', coat='chitin',
                        trousers='bark', shoes='chitin', hat='bowler', hat_paper='chitin', frock=True, beard=True),
    'BP1078MAMBI': dict(note="A mambí of the Liberation Army come into the city: white shirt out, a cartridge belt, the straw hat turned up with a cockade.",
                        seed=10781, skin='skin', coat='papel', trousers='papel', shoes='bark', hat='mambi', hat_paper='beige', band='rojo', shirt=True,
                        moustache=True, belt=True, whole=True, leggings='leather', leggings_paper='brown', machete=True),
    'BP1079MAMBIB': dict(note="A second mambí, older, bearded, his shirt grey with the road, the brim turned up.", seed=10791, skin='skinwarm', coat='gris',
                         trousers='bark', shoes='chitin', hat='mambi', hat_paper='brown', band='rojo', shirt=True, beard=True, belt=True, whole=True, leggings='leather', leggings_paper='brown'),
    'BP1080CLERK': dict(note="A clerk in a grey sack coat and a boater, moustached.", seed=10801, skin='skinwarm', coat='gris', trousers='indigo', shoes='chitin',
                        hat='boater', hat_paper='beige', band='chitin', moustache=True),
    'BP1081WORKER': dict(note="A stevedore in shirt sleeves, his trousers indigo, a wide straw hat.", seed=10811, skin='skin', coat='papel', trousers='indigo',
                         shoes='bark', hat='straw', hat_paper='beige', shirt=True),
    'BP1082YANKEE': dict(note="An American soldier of the occupation in khaki and a campaign hat (1899: the war won under another flag).", seed=10821,
                         skin='skinpale', coat='khaki', trousers='khaki', shoes='bark', hat='campaign', hat_paper='khaki', uniform=True, moustache=True, whole=True, leggings='canvas', leggings_paper='khaki'),
    'BP1083DANDY': dict(note="A young man in a brown sack coat and a boater with a black band.", seed=10831, skin='skinpale', coat='snag', trousers='papel',
                        shoes='chitin', hat='boater', hat_paper='beige', band='chitin'),
    'BP1084BREAD': dict(note="The bread man, his great basket of long loaves on his head (the photograph of the bread man, Havana).", seed=10841, skin='skin',
                        coat='papel', trousers='bark', shoes='bark', hat='none', shirt=True, moustache=True, bread=True, whole=True),
    'BP1085MERCHANT': dict(note="A merchant in a dark suit and a panama with a black band.", seed=10851, skin='skinwarm', coat='bark', trousers='bark', shoes='chitin',
                           hat='panama', hat_paper='beige', band='chitin', moustache=True),
    'BP1156SAILOR': dict(note="A sailor off a ship in the harbour, his shirt in blue bands, a straw hat pushed back.", seed=11561, skin='skinwarm', coat='papel',
                         trousers='indigo', shoes='chitin', hat='straw', hat_paper='beige', shirt=True, stripes=True),
    'BP1157MAMBIC': dict(note="A young mambí, barefoot from the hills but for his polainas, the machete at his hip, the brim turned up.", seed=11571, skin='skin',
                         coat='beige', trousers='beige', shoes='bark', hat='mambi', hat_paper='beige', band='rojo', shirt=True, machete=True, leggings='leather', leggings_paper='brown',
                         whole=True),
    'BP1250MAYOR': dict(note="The mayor of Havana in 1899, Federico Mora, as the newspaper has him beside Gómez on the way from Güines: a black frock coat, a silk top hat, white moustache.",
                        seed=12501, skin='skinpale', coat='chitin', trousers='bark', shoes='chitin', hat='top', hat_paper='chitin', frock=True, moustache=True, whole=True),
    'BP1251COUNCIL': dict(note="A councillor of Havana walking with Gómez in 1899: a grey frock coat and a top hat, bearded.", seed=12511, skin='skinwarm', coat='stonedark',
                          trousers='chitin', shoes='chitin', hat='top', hat_paper='chitin', frock=True, beard=True, whole=True),
    'BP1252BAND': dict(note="A bandsman playing for Gómez in 1899 (the bands of the patriotic clubs): a white drill tunic buttoned to the neck, blue trousers, a kepi.",
                       seed=12521, skin='skinwarm', coat='papel', trousers='flagblue', shoes='chitin', hat='kepi', hat_paper='flagblue', band='ocre', uniform=True, moustache=True,
                       whole=True),
    'BP1253BANDB': dict(note="A second bandsman, older, the same tunic and kepi.", seed=12531, skin='skin', coat='papel', trousers='flagblue', shoes='chitin', hat='kepi',
                        hat_paper='flagblue', band='ocre', uniform=True, beard=True, whole=True),
    'BP1254POET': dict(note="A young man reciting verses to Gómez from a chair (the 'declamaciones' of 24 February 1899): a black coat, a white bow, his own long hair.",
                       seed=12541, skin='skinpale', coat='chitin', trousers='chitin', shoes='chitin', hat='hair', hat_paper='chitin', moustache=True, whole=True),
    'BP1223VETERAN': dict(note="An old soldier of the war, barefoot, his trousers rolled and torn, white-bearded under his turned-up straw: he stands to attention for his general (2026-12-02).",
                          seed=12231, skin='skin', coat='gris', trousers='beige', shoes='bark', hat='mambi', hat_paper='brown', band='rojo', shirt=True, beard=True,
                          machete=True, barefoot=True, whole=True),
}

WOMEN = {
    'BP1086LADY': dict(note="A lady in a green skirt and a white blouse under a black lace mantilla.", seed=10861, sex='woman', skin='skinpale', blouse='papel',
                       skirt='havgreen', hair='mantilla'),
    'BP1087MADRAS': dict(note="A woman in an indigo skirt and a crimson shawl, her madras wrap firebrick.", seed=10871, sex='woman', skin='skin', blouse='papel',
                         skirt='indigo', wrap='firebrick', shawl='crimson'),
    'BP1088VENDOR': dict(note="A market woman with a basket of mangoes and plantains on her head over a crimson madras.", seed=10881, sex='woman', skin='skin',
                         blouse='papel', skirt='rojo', wrap='crimson', basket=True),
    'BP1089GIRL': dict(note="A young woman in white, her hair in a bun with a flower.", seed=10891, sex='woman', skin='skinwarm', blouse='papel', skirt='papel',
                       hair='bun'),
    'BP1090WIDOW': dict(note="A widow in black, her mantilla over her face's side.", seed=10901, sex='woman', skin='skinpale', blouse='chitin', skirt='chitin',
                        hair='mantilla'),
    'BP1091MULATA': dict(note="A woman in a brown skirt, a green wrap and shawl.", seed=10911, sex='woman', skin='skinwarm', blouse='papel', skirt='brown',
                         wrap='havgreen', shawl='havgreen'),
    'BP1158SISTER': dict(note="A Sister of Charity in her grey habit and white cornette, the cross at her breast.", seed=11581, sex='woman', skin='skinpale',
                         blouse='gris', skirt='gris', hair='cornette', cross=True, whole=True),
}

#--- Things carried, each drawn upright with its grip at the pivot: the Cuban flag on its pole, a parasol open.
FLAG = 'BP1092FLAG'
FLAG_SIZE = (140, 250)
FLAG_GRIP = (12, 200)
PARASOL = 'BP1093PARASOL'
PARASOL_SIZE = (120, 170)
PARASOL_GRIP = (60, 160)


def flag(seed):
    """The flag of Cuba on a pole: five stripes, three blue, the red triangle at the pole and its white star; the cloth a little furled."""
    W, H = FLAG_SIZE
    x0, y0, w, h = 16, 8, 116, 74

    def wave(x, y):
        return [round(x, 1), round(y + 5 * math.sin((x - x0) / w * math.pi * 1.6), 1)]

    def band(ya, yb):
        pts = [wave(x0 + w * t / 8, ya) for t in range(9)] + [wave(x0 + w * t / 8, yb) for t in range(8, -1, -1)]
        return pts
    stripes = [op('form', points=band(y0 + h * k / 5, y0 + h * (k + 1) / 5), lo=0.1, hi=0.55, width=1.0) for k in (0, 2, 4)]
    white = [op('form', points=band(y0, y0 + h), lo=0.0, hi=0.3, width=1.4)]
    tri = [op('form', points=[wave(x0, y0), wave(x0 + h * 0.86, y0 + h / 2), wave(x0, y0 + h)], lo=0.1, hi=0.6, width=1.3, sharp=True)]
    cx, cy = x0 + h * 0.3, y0 + h / 2 + 3
    star = [op('form', points=[[round(cx + (9 if k % 2 == 0 else 3.6) * math.sin(k * math.pi / 5), 1), round(cy - (9 if k % 2 == 0 else 3.6) * math.cos(k * math.pi / 5), 1)]
                               for k in range(10)], lo=0.0, hi=0.2, width=0.9, sharp=True)]
    pole = [op('tube', spine=[[12, 4], [12, H - 4]], width=5, ribs=0, hi=0.9), op('ball', at=[12, 5], r=4)]
    return inked([card(W, H, seed, 'bark', pole), card(W, H, seed + 1, 'papel', white), card(W, H, seed + 2, 'flagblue', stripes), card(W, H, seed + 3, 'rojo', tri),
                  card(W, H, seed + 4, 'papel', star)])


def parasol(seed):
    """A lady's parasol open over her: the canopy in panels, its ribs, the fringe, the stick down to her hand."""
    W, H = PARASOL_SIZE
    c = [[8, 50], [20, 28], [40, 14], [60, 10], [80, 14], [100, 28], [112, 50], [96, 46], [78, 52], [60, 48], [42, 52], [24, 46]]
    ops = [op('form', points=c, along=[[60, 10], [60, 50]], lo=0.05, hi=0.6, width=1.5)]
    for x in (24, 42, 78, 96):
        ops.append(line([60, 11], [x, 48], w=0.9, weight=0.6))
    stick = [op('tube', spine=[[60, 4], [60, H - 6]], width=3.2, ribs=0, hi=0.9), op('ball', at=[60, 5], r=3), op('ball', at=[60, H - 6], r=4)]
    return inked([card(W, H, seed, 'bark', stick), card(W, H, seed + 1, 'papel', ops)])


def heads(spec, extra):
    """The head at rest and the head shouting, the same but for the open mouth."""
    dark, teeth = mouth(spec)
    rest = [(spec['skin'], face(spec)), ('papel', eye())] + extra
    shout = [(spec['skin'], face(spec)), ('chitin', dark), ('papel', teeth), ('papel', eye())] + extra
    return rest, shout


def man(name, spec):
    s = spec['seed']
    if spec.get('barefoot'):
        shin_cards = [(spec['trousers'], shin_bare(spec['trousers'])), bare_foot(spec['skin'])]
    else:
        shin_cards = [(spec['trousers'], shin(spec['trousers'])), shoe(spec['shoes'])]
    if spec.get('leggings'):
        shin_cards.append((spec.get('leggings_paper', 'bark'), leggings(spec['leggings'])))
    parts = [('THIGH', 'a thigh, hip to knee, hanging straight', cut(THIGH_BOX, s, [(spec['trousers'], thigh(spec['trousers']))])),
             ('SHIN', 'a shin and the shoe, knee to sole', cut(SHIN_BOX, s + 5, shin_cards))]
    torso = [(spec['coat'], sq.coat(spec)), ('papel', sq.shirt_front(spec))]
    if spec.get('stripes'):
        torso.append(('flagblue', stripes()))
    if spec.get('belt'):
        torso.append(('bark', bandolier()))
    if spec.get('uniform'):
        torso.append(('bark', buttons()))
    if spec.get('machete'):
        torso.append(('bark', machete()))
    parts.append(('TORSO', 'its torso, turning at the waist', cut(TORSO_BOX, s + 10, torso)))
    extra = []
    if spec.get('bread'):
        extra = [('beige', bread()), ('snag', loaves())]
    elif spec['hat'] != 'none':
        extra = [(spec['hat_paper'], hat(spec)), (spec.get('band', 'chitin'), band(spec))]
    rest, shout = heads(spec, extra)
    parts.append(('HEAD', 'its head, turning on the neck', cut(HEAD_BOX, s + 20, rest)))
    parts.append(('HEADSHOUT', 'its head shouting, the mouth open', cut(HEAD_BOX, s + 20, shout)))
    parts.append(('ARM', 'an upper arm, hanging from the shoulder', inked(sq.arm(spec['coat'], s + 30))))
    parts.append(('FOREARM', 'a forearm and the hand', inked(sq.forearm(spec['coat'], spec['skin'], s + 40))))
    return parts + turned(spec, s, turns.man_torsos(spec))


def woman(name, spec):
    s = spec['seed']
    parts = [('SKIRT', 'its skirt, hanging from the waist', cut(SKIRT_BOX, s, [(spec['skirt'], sq.skirt(spec['skirt']))])),
             ('FOOT', 'a shoe showing under the hem', cut(FOOT_BOX, s + 5, [foot('chitin')]))]
    torso = [('papel' if spec['blouse'] == 'papel' else spec['blouse'], sq.blouse(spec))] + ([(spec['shawl'], sq.shawl(spec['shawl']))] if spec.get('shawl') else [])
    if spec.get('cross'):
        torso.append(('chitin', pectoral()))
    parts.append(('TORSO', 'its torso, turning at the waist', cut(TORSO_BOX, s + 10, torso)))
    hair = spec.get('hair')
    if hair == 'mantilla':
        extra = [('chitin', mantilla())]
    elif hair == 'bun':
        extra = [('chitin', bun()), ('rojo', flower()), ('stonelight', sq.earring())]
    elif hair == 'cornette':
        extra = [('papel', cornette())]
    else:
        extra = [(spec['wrap'], sq.wrap(spec)), ('stonelight', sq.earring())]
        if spec.get('basket'):
            extra += [('beige', sq.basket()), ('havgreen', sq.plantains()), ('orange', sq.fruit())]
    rest, shout = heads(spec, extra)
    parts.append(('HEAD', 'its head, turning on the neck', cut(HEAD_BOX, s + 20, rest)))
    parts.append(('HEADSHOUT', 'its head shouting, the mouth open', cut(HEAD_BOX, s + 20, shout)))
    parts.append(('ARM', 'an upper arm, hanging from the shoulder', inked(sq.arm((spec['skin'], spec['blouse']), s + 30, True))))
    parts.append(('FOREARM', 'a forearm and the hand', inked(sq.forearm('papel', spec['skin'], s + 40, True))))
    return parts + turned(spec, s, turns.woman_torsos(spec))


def turned(spec, s, torsos):
    """The torso and head seen from the front and from the back (havana_turns.py), on the profile parts' pivots: the Street turns through them."""
    front, back = torsos
    head_front, head_shout, head_back = turns.heads(spec)
    return [('TORSOFRONT', 'its torso seen from the front', cut(TORSO_BOX, s + 11, front)), ('TORSOBACK', 'its torso seen from the back', cut(TORSO_BOX, s + 12, back)),
            ('HEADFRONT', 'its head seen from the front', cut(HEAD_BOX, s + 21, head_front)),
            ('HEADSHOUTFRONT', 'its head from the front, shouting', cut(HEAD_BOX, s + 21, head_shout)),
            ('HEADBACK', 'its head seen from the back', cut(HEAD_BOX, s + 22, head_back))]


def stripes():
    """A sailor's shirt in blue bands across the chest and back."""
    ops = []
    for y in range(80, 186, 12):
        ops.append(op('hatch', region=[[43, y], [85, y - 1], [85, y + 5], [43, y + 6]], angle=8, lo=0.55, hi=0.95))
    return ops


def cornette():
    """A Sister of Charity's white cornette, its wings starched out behind and before, the band over the brow."""
    return [op('form', points=[[44, 34], [44, 14], [54, 4], [70, 2], [80, 8], [82, 18], [72, 20], [58, 22], [54, 40], [48, 46]], along=[[50, 30], [78, 10]],
               lo=0.02, hi=0.4, width=1.4),
            op('form', points=[[50, 4], [30, -10], [12, -12], [4, -2], [8, 16], [22, 30], [44, 32]], along=[[44, 10], [8, 4]], lo=0.0, hi=0.3, width=1.2),
            op('form', points=[[74, 2], [92, -12], [112, -14], [122, -4], [116, 14], [100, 26], [82, 22]], along=[[80, 8], [118, 0]], lo=0.0, hi=0.3, width=1.2),
            line([46, 14], [26, 4], [10, 2], w=0.6, weight=0.35), line([46, 22], [24, 16], w=0.6, weight=0.35),
            line([82, 10], [100, 0], [116, -4], w=0.6, weight=0.35), line([84, 18], [104, 12], w=0.6, weight=0.35)]


def pectoral():
    """A cross on a cord at the breast, its arms ribbed."""
    return [line([58, 66], [66, 96], [76, 66], w=0.8, weight=0.7), op('tube', spine=[[66, 96], [66, 116]], width=4, ribs=0.5, hi=0.9),
            op('tube', spine=[[59, 103], [73, 103]], width=4, ribs=0.5, hi=0.9)]


def rig(woman_, whole=False):
    """The pivots every man (or every woman) shares, so the game can dress one from another's parts."""
    k = lambda p: [round(v * K, 1) for v in p]
    parts = {'Torso': {'Origin': at(TORSO_BOX, HIP), 'NeckAt': at(TORSO_BOX, NECK), 'ShoulderAt': at(TORSO_BOX, SHOULDER), 'FarShoulderAt': at(TORSO_BOX, FAR_SHOULDER)},
             'Head': {'Origin': at(HEAD_BOX, NECK)},
             'Arm': {'Origin': k([ARM_W / 2, ARM_TOP]), 'ElbowAt': k([ARM_W / 2, ARM_TOP + ARM_LEN])},
             'Forearm': {'Origin': k([FORE_W / 2, FORE_TOP]), 'HandAt': k([FORE_W / 2, FORE_TOP + FORE_LEN + 20])}}
    if woman_:
        parts['Skirt'] = {'Origin': at(SKIRT_BOX, WAIST), 'HemAt': at(SKIRT_BOX, (64, 324))}
        parts['Foot'] = {'Origin': at(FOOT_BOX, SOLE)}
    else:
        parts['Thigh'] = {'Origin': at(THIGH_BOX, HIP), 'KneeAt': at(THIGH_BOX, KNEE)}
        parts['Shin'] = {'Origin': at(SHIN_BOX, KNEE), 'SoleAt': at(SHIN_BOX, SOLE)}
    return dict(Parts=parts, Kind='woman' if woman_ else 'man', HipHeight=round((SOLE[1] - HIP[1]) * K, 1), Density=K, **({'Whole': 1} if whole else {}))


def drawings():
    out, rigs = [], {}
    for book, maker, w in ((MEN, man, False), (WOMEN, woman, True)):
        for name, spec in book.items():
            spec = dict(spec, sex='woman' if w else 'man')
            for suffix, what, cards in maker(name, spec):
                out.append((name + suffix, f'{spec["note"]} {what.capitalize()}; a part of the Street rig (havana_people.py).', cards))
            rigs[name] = rig(w, spec.get('whole', False))
    out.append((FLAG, "The flag of Cuba on its pole, carried in the crowd; its grip at the pivot; a part of the Street rig.", flag(10921)))
    out.append((PARASOL, "A lady's parasol, open; its grip at the pivot; a part of the Street rig.", parasol(10931)))
    rigs[FLAG] = dict(Parts={'Flag': {'Origin': [v * K for v in FLAG_GRIP], 'TopAt': [12 * K, 6 * K]}}, Density=K)
    rigs[PARASOL] = dict(Parts={'Parasol': {'Origin': [v * K for v in PARASOL_GRIP]}}, Density=K)
    return out, rigs


def write_rigs(rigs):
    for prefix, r in rigs.items():
        with open(pictures.rig(prefix + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(Note="Each part's pivot (Origin) and where the next one hangs, in that part's own pixels. Written by tools/ballpen/havana_people.py.", **r),
                      f, indent=1)
            f.write('\n')


def build(only=()):
    entries = []
    out, rigs = drawings()
    write_rigs(rigs)
    for name, note, cards in out:
        if only and name not in only:
            continue
        stack = []
        for i, doc in enumerate(cards):
            part = name if i == 0 else f'{name}_{i}'
            write(part, dict({'Note': note if i == 0 else f'Card {i} of {name}, stacked over it.'}, **sq.plain(doc)))
            if i:
                stack.append(part)
        entries.append(dict({'Name': name, 'Note': note}, **({'Stack': stack} if stack else {}), Mipmaps=True, Bleed='LTR'))
    upsert(entries)
    print(' '.join(e['Name'] for e in entries))


if __name__ == '__main__':
    build(set(sys.argv[1:]))
