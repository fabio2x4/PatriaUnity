"""Generates L3's farm past the ridge: one piece with the dog's yard sunk between two rims, the bohío on the flat beyond.

Same drawing as the inland pieces (inland.build). Prints and writes the summary.
"""
import sys
import inland

X0 = 34429          # where the ridge ends
W = 1600

FARM = [('N', 'EARTH', 'The farm they skirted: its yard sunk between two rims, the house on the flat beyond.',
         [(0, 296), (220, 296), (300, 312), (420, 388), (780, 390), (900, 314), (980, 296), (1600, 296)])]

if __name__ == '__main__':
    inland.build(FARM, X0, 110, W, sys.argv[1])
