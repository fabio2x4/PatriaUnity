"""The stand-in props L1 and L2 still use, as straight-segment SVG for PMNGInk: Montecristi, Cabo Haitiano and the Nordstrand.

Writes art/props/PR122..PR145, PR124 and PR190..PR194 and puts their sheet entries in art/props.json. Run it when one changes.
Each is a shape, not a drawing; Fabio's drawings replace them under the same names.
"""
import io, math, random

import kit

ROOT = kit.ROOT + '/'
K = '#14110E'
r = random.Random(1895)
SHEET = []


def svg(name, w, h, note, ink, body):
    io.open(ROOT + 'art/props/%s.svg' % name, 'w', encoding='utf-8', newline='\n').write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n  <!-- %s -->\n%s</svg>\n' % (w, h, w, h, note, body))
    SHEET.append(dict(Name=name, Note=note, Ink=ink))


def P(pts, sw=4):
    return '  <polygon points="%s" fill="none" stroke="%s" stroke-width="%d"/>\n' % (' '.join('%d,%d' % (round(x), round(y)) for x, y in pts), K, sw)


def L(x1, y1, x2, y2, sw=2):
    return '  <line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="%d"/>\n' % (x1, y1, x2, y2, K, sw)


def ring(cx, cy, rx, ry, n=16):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def boards(x0, y0, x1, y1, step, sw=1):
    return ''.join(L(x, y0, x, y1, sw) for x in range(x0 + step, x1, step))


# Montecristi
svg('PR122HOUSEMC', 420, 300, 'A wooden house in Montecristi with a porch: where the six set out from.', 'ocre',
    P([(10, 120), (210, 8), (410, 120)]) + P([(30, 118), (390, 118), (390, 296), (30, 296)]) + boards(30, 120, 390, 294, 20) +
    P([(180, 170), (240, 170), (240, 296), (180, 296)], 3) + P([(280, 160), (340, 160), (340, 214), (280, 214)], 3) +
    P([(70, 160), (130, 160), (130, 214), (70, 214)], 3))
svg('PR123TABLE', 130, 76, 'A table on the porch, with papers on it.', 'ocre',
    P([(4, 12), (126, 12), (126, 22), (4, 22)]) + P([(12, 22), (20, 22), (20, 74), (12, 74)], 3) + P([(110, 22), (118, 22), (118, 74), (110, 74)], 3) +
    P([(30, 4), (70, 2), (72, 12), (32, 12)], 2))
# Inagua
svg('PR128HUT', 260, 200, "A salt-raker's hut with a lean-to roof.", 'ocre',
    P([(6, 60), (254, 30), (254, 46), (14, 76)]) + P([(20, 72), (240, 46), (240, 196), (20, 196)]) + boards(20, 70, 240, 196, 22) +
    P([(100, 110), (150, 110), (150, 196), (100, 196)], 3))
svg('PR129CRANE', 300, 430, "The wharf's wooden derrick and its winch; it hangs no rope until he brings one.", 'ocre',
    P([(40, 428), (60, 20), (80, 20), (70, 428)]) + L(70, 30, 290, 60, 6) + L(70, 200, 220, 40, 3) + P([(20, 380), (100, 380), (100, 428), (20, 428)]) +
    P(ring(60, 400, 18, 18, 10), 3) + L(280, 56, 284, 70, 3))
svg('PR130PLATFORM', 170, 26, "The derrick's cargo board, lifted by the rope.", 'ocre',
    P([(2, 4), (168, 4), (168, 24), (2, 24)]) + boards(2, 4, 168, 24, 28))
# Cabo Haitiano
def house(name, w, h, note, ink, balcony):
    body = P([(6, 40), (w - 6, 40), (w - 6, h - 2), (6, h - 2)]) + P([(0, 40), (20, 10), (w - 20, 10), (w, 40)], 3)
    for x in range(40, w - 60, 110):
        body += P([(x, 80), (x + 50, 80), (x + 50, 170), (x, 170)], 3) + L(x + 25, 80, x + 25, 170, 1)
        body += P([(x, h - 150), (x + 56, h - 150), (x + 56, h - 2), (x, h - 2)], 3)
    if balcony:
        body += P([(20, 200), (w - 20, 200), (w - 20, 214), (20, 214)]) + ''.join(L(x, 170, x, 200, 2) for x in range(26, w - 20, 16)) + L(20, 170, w - 20, 170, 3)
    svg(name, w, h, note, ink, body)


house('PR133HOUSECH', 460, 480, 'A house in Cabo Haitiano: two floors, shutters, a long balcony.', 'turquesa', True)
house('PR134HOUSECH2', 360, 430, 'Another house on the same street, plainer.', 'papel', False)
svg('PR135DOORWAY', 96, 176, 'A deep doorway on the street: cover from a watcher\'s lantern.', 'papel',
    P([(4, 174), (4, 40), (20, 14), (48, 4), (76, 14), (92, 40), (92, 174)]) + ''.join(L(14, y, 82, y + 18, 2) for y in range(40, 170, 14)))
svg('PR136BARRELS', 130, 116, 'Barrels stacked on the quay: cover.', 'ocre',
    P(ring(36, 84, 30, 30, 12)) + P(ring(94, 84, 30, 30, 12)) + P(ring(65, 34, 30, 30, 12)) + L(10, 84, 62, 84, 1) + L(68, 84, 120, 84, 1))
svg('PR137LOLA', 70, 150, 'Lola on the balcony, weeping: "Lola, jolongo, llorando en el balcón". A silhouette until Fabio draws her.', 'negro',
    P([(30, 4), (42, 6), (46, 18), (42, 30), (48, 36), (56, 60), (52, 70), (60, 148), (8, 148), (18, 70), (14, 56), (24, 36), (28, 30), (24, 18)]))
svg('PR138BALCONYTOP', 420, 16, 'The balcony\'s floor alone: a one-way ledge laid over PR133.', 'turquesa',
    P([(2, 2), (418, 2), (418, 14), (2, 14)]))
svg('PR139ROOFTOP', 460, 16, 'The roof\'s ridge alone: a one-way ledge laid over PR133.', 'turquesa',
    P([(2, 2), (458, 2), (458, 14), (2, 14)]))

# The Nordstrand
svg('PR140HOLDWALL', 2300, 540, 'Inside the Nordstrand\'s hold: frames and planking, far and dark.', 'ocre',
    P([(4, 4), (2296, 4), (2296, 536), (4, 536)]) + boards(4, 4, 2296, 536, 60, 3) + ''.join(L(4, y, 2296, y, 1) for y in range(40, 536, 44)))
svg('PR141BRIDGE', 330, 300, 'The freighter\'s bridge house: windows forward, a ladder up its side.', 'papel',
    P([(10, 40), (320, 40), (320, 298), (10, 298)]) + P([(0, 40), (330, 40), (330, 26), (0, 26)], 3) +
    ''.join(P([(x, 70), (x + 50, 70), (x + 50, 120), (x, 120)], 3) for x in range(30, 300, 70)) + P([(130, 180), (190, 180), (190, 298), (130, 298)], 3))
svg('PR142BRIDGETOP', 330, 16, 'The bridge house\'s roof alone, a one-way ledge.', 'papel', P([(2, 2), (328, 2), (328, 14), (2, 14)]))
svg('PR143FUNNEL', 150, 330, 'The freighter\'s funnel, and a little smoke.', 'rojo',
    P([(20, 328), (24, 40), (126, 40), (130, 328)]) + L(22, 90, 128, 90, 6) + L(22, 110, 128, 110, 6) + P([(30, 40), (60, 4), (110, 10), (120, 40)], 2))
svg('PR144DAVIT', 240, 300, 'The stern davits, the boat hanging in them: "Bajan el bote".', 'ocre',
    P([(20, 298), (26, 40), (60, 8), (90, 14), (60, 40), (44, 298)]) + P([(196, 298), (190, 40), (160, 8), (130, 14), (160, 40), (176, 298)]) +
    L(84, 16, 84, 140, 2) + L(136, 16, 136, 140, 2))
svg('PR145HATCH', 230, 30, 'A hatch coaming round the opening down to the hold.', 'ocre',
    P([(2, 4), (228, 4), (228, 28), (2, 28)]) + boards(2, 4, 228, 28, 23))
svg('PR190CART', 160, 180, 'A handcart piled with sugar sacks, pushed along the street: taller than a man, so it hides him from a lantern.', 'ocre',
    P([(6, 132), (154, 132), (154, 148), (6, 148)]) + P(ring(52, 156, 22, 22, 12)) + P(ring(112, 156, 22, 22, 12)) + L(154, 136, 159, 110, 3) +
    P([(10, 132), (14, 92), (78, 90), (80, 132)], 3) + P([(80, 132), (82, 90), (150, 92), (152, 132)], 3) +
    P([(20, 92), (26, 50), (88, 46), (92, 90)], 3) + P([(90, 90), (94, 48), (144, 52), (146, 92)], 3) +
    P([(40, 48), (50, 6), (110, 4), (120, 48)], 3) + L(44, 70, 74, 68) + L(104, 70, 132, 72) + L(60, 26, 100, 24))
svg('PR191TUB', 130, 40, "The derrick's ballast tub, full of stones: it hangs against the cargo board, heavier than the board and lighter than a man on it.", 'ocre',
    P([(2, 6), (128, 6), (120, 38), (10, 38)]) +
    ''.join(P(ring(x, 14, 9, 6, 7), 2) for x in (22, 46, 72, 98)))
svg('PR192CEIBA', 520, 520, 'A ceiba on the bank of the arroyo, one bough out over it and a liana hanging from the bough.', 'ocre',
    P([(36, 518), (60, 380), (70, 200), (64, 120), (150, 112), (300, 118), (420, 110), (512, 96), (514, 122), (420, 142), (300, 150), (160, 156), (136, 200), (140, 380), (170, 518)]) +
    P([(20, 120), (40, 40), (120, 6), (240, 20), (300, 70), (250, 112), (150, 108), (64, 116)], 3) +
    L(90, 470, 110, 260, 2) + L(120, 480, 124, 300, 2) + L(200, 132, 400, 128, 1))
svg('PR194LADDER', 44, 40, "One rung of a ship's ladder, repeated down its length: a short ladder ends at a rung, never mid-picture.", 'ocre',
    L(6, 0, 6, 40, 4) + L(38, 0, 38, 40, 4) + P([(6, 16), (38, 16), (38, 24), (6, 24)], 3))
svg('PR124SCHOONER', 460, 360, 'The Brothers, the white schooner that waits off Montecristi: sails set, too far out to reach.', 'papel',
    P([(10, 300), (450, 300), (410, 350), (40, 350)]) + L(150, 300, 150, 20, 4) + L(300, 300, 300, 40, 4) + L(300, 40, 420, 296, 2) +
    P([(156, 30), (156, 280), (286, 280)], 3) + P([(306, 50), (306, 280), (410, 280)], 3) + P([(144, 40), (20, 290), (144, 290)], 3))


def arroyo_back(name, w, h, note):
    """The arroyo's far bank, seen across it: a face of earth and stones behind the gap, so the open cut is not a window on the sky."""
    body = ['  <polygon points="2,2 %d,2 %d,%d 2,%d" fill="none" stroke="%s" stroke-width="4"/>\n' % (w - 2, w - 2, h - 2, h - 2, K),
            '  <g fill="none" stroke="%s" stroke-width="2">\n' % K]
    # In shadow, so hatched close: the cut reads as a cut and not as more road.
    for c in range(-h, w, 11):
        x0, y0, x1, y1 = c, 4, c + h - 8, h - 4
        if x0 < 4:
            x0, y0 = 4, y0 + 4 - x0
        if x1 > w - 4:
            x1, y1 = w - 4, y1 - (x1 - w + 4)
        if y0 < y1:
            body.append('    <line x1="%d" y1="%d" x2="%d" y2="%d"/>\n' % (x0, y0, x1, y1))
    for x, y in [(60, 80), (180, 150), (300, 60), (110, 250), (250, 290), (350, 200)]:
        body.append('    <polygon points="%d,%d %d,%d %d,%d %d,%d"/>\n' % (x, y, x + 9, y - 7, x + 18, y, x + 9, y + 6))
    body.append('  </g>\n')
    io.open(ROOT + 'art/props/%s.svg' % name, 'w', encoding='utf-8', newline='\n').write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n  <!-- %s -->\n%s</svg>\n' % (w, h, w, h, note, ''.join(body)))
    SHEET.append(dict(Name=name, Note="The arroyo's far bank seen across the gap: scenery just behind the world.", Ink='ocre'))


arroyo_back('PR193ARROYOBACK', 420, 370, "The arroyo's far bank, behind the cut in the road.")

if __name__ == '__main__':
    kit.register(SHEET)
    print(len(SHEET), 'props')
