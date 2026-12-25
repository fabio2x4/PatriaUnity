"""Two more stretches of L3 inland, so the landing night's beats have ground between them (Fabio, 2026-10-25:
"everything happens too fast a second after the other"). Run after shift.py has made the room.

Q, between the hollow and the hillside; P, between the ridge and the farm. Same drawing as inland.build.
"""
import sys
import inland

PIECES_AT = [
    (31229, ('Q', 'EARTH', 'Past the cenagal: dry ground again, rising and falling before the hillside.',
             [(0, 416), (300, 420), (600, 410), (900, 396), (1200, 404), (1450, 414), (1600, 416)]), 114),
    (36029, ('P', 'EARTH', 'Past the gate: the night walk to the farm, along the top of the hills.',
             [(0, 296), (300, 300), (600, 290), (900, 280), (1200, 288), (1450, 296), (1600, 296)]), 117),
]

if __name__ == '__main__':
    for x0, piece, n in PIECES_AT:
        inland.build([piece], x0, n, 1600, sys.argv[1] + '.' + piece[0] + '.json')
