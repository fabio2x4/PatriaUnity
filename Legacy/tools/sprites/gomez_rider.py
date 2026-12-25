"""Gómez astride, one picture from his own sheet's parts and rig (gomez.py), for L15's Cerro (Fabio, 2026-12-02, from the ideas: "Gómez on
horseback for the Cerro stretch, on the horse rig the carriages already use"). The Street creature seats it on a horse at his place and
hides his walking sprite while he rides. Writes Content/Images/SS004GOMEZRIDE_INK.png and its .rig.json (the hip, the hand, the density).
    py tools/sprites/gomez_rider.py
    py tools/ballpen/build.py --register   (or build.register below, run by this script)
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gomez  # noqa: F401  (sets marti's parts, sheet and spec to his)
import marti
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
import build

NAME = 'SS004GOMEZRIDE_INK'
FAR = 'SS004GOMEZRIDEFAR_INK'
IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
#--- Seated: the thighs forward and down over the horse's barrel, the shins back along its flank, the heels down; upright, the reins
#--- in both hands before him, the far arm a little behind the near.
HIP = (60, 80)
POSE = dict(lean=2, near_leg=('ang', 52, 64, -6), far_leg=('ang', 46, 58, -6), near_arm=('ang', 34, 62), far_arm=('ang', 26, 70), head=-4, tail=-30)


def main():
    rig = marti.Rig()
    marti.poses.row('Stand', None, 70, 1, rig)

    def pose(**only):
        return dict(marti.poses.base(rig, HIP, POSE['lean'], POSE['near_leg'], POSE['far_leg'], near_arm=POSE['near_arm'], far_arm=POSE['far_arm'],
                                     head=POSE['head'], tail=POSE['tail']), **only)
    #--- The far leg on the horse's other side (Fabio, 2026-12-02: "the opposite leg should feel like on the other side of the horse"): a
    #--- picture of its own, cut to the same box, that the game draws behind the horse's barrel; the rest of him in front of it.
    canvas, hand = marti.render(rig, pose(no_far_leg=True), 140)
    far, _ = marti.render(rig, pose(far_leg_only=True), 140)
    d = marti.DENSITY
    a = np.maximum(np.asarray(canvas)[..., 3], np.asarray(far)[..., 3])
    ys, xs = np.nonzero(a > 8)
    x0, y0, x1, y1 = int(xs.min()) - 2, int(ys.min()) - 2, int(xs.max()) + 3, int(ys.max()) + 3
    canvas.crop((x0, y0, x1, y1)).save(pictures.place(NAME + '.png'))
    far.crop((x0, y0, x1, y1)).save(pictures.place(FAR + '.png'))
    hip = [(marti.MARGIN + HIP[0]) * d - x0, (marti.MARGIN + HIP[1]) * d - y0]
    #--- Where his near hand closes on the reins, for the reins the game draws to the horse's mouth.
    fist = [round((marti.MARGIN + hand[0]) * d - x0, 1), round((marti.MARGIN + hand[1]) * d - y0, 1)]
    #--- The ball of his near foot, the sole's lowest rows a little toward the toe: where the game hangs the stirrup's tread.
    ys, xs = np.nonzero(np.asarray(canvas.crop((x0, y0, x1, y1)))[..., 3] > 8)
    low = xs[ys >= ys.max() - 6]
    foot = [round(float(low.min() + (0.6 * (low.max() - low.min()))), 1), int(ys.max())]
    with open(pictures.rig(NAME + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(Note="Gómez astride: his hip in the picture's pixels, drawn Density times the size seen, as his sheet is; Far is his far leg, "
                            "drawn behind the horse; Hand where the reins are held; Foot the ball of his near foot, in the stirrup. Written by tools/sprites/gomez_rider.py.",
                       Hip=hip, Hand=fist, Foot=foot, Density=d, Tall=marti.poses.TALL, Far=FAR), f, indent=1)
        f.write('\n')
    build.register([NAME, FAR], {NAME: True, FAR: True})
    print(NAME, canvas.size, (x0, y0, x1, y1), 'hip', hip)

if __name__ == '__main__':
    main()
