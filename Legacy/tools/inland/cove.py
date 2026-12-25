"""Generates L3's cove: the stony ground where the crossing's water was, from the foot of GRS07's last rock to the stone beach.

Same drawing as the inland pieces (inland.build): ground, a tread split along his line, a grass lip. Prints and writes the summary.
"""
import sys
import inland

X0 = 18960          # where the crossing's water began, under GRS07's curved face
W = 1473            # to the stone beach's first vertex at 20433

# The walk line: off the rock at about 650, down into the cove and up to the beach's 640.
COVE = [('M', 'SAND', 'The cove below the last rock: stones and sand down to the shore and up onto the beach.',
         [(0, 652), (150, 660), (350, 674), (600, 682), (850, 676), (1100, 662), (1300, 648), (1473, 640)])]

if __name__ == '__main__':
    inland.build(COVE, X0, 73, W, sys.argv[1])
