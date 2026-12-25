"""Martí or Maceo astride, as gomez_rider.py seats Gómez: one picture from his own sheet's parts and rig, his far leg apart, for the
three riders of La Mejorana on the closing poster (tools/title/poster.py, 2026-12-04) and any chapter that puts him on a horse.
Writes <sheet>RIDE_<LOOK>.png, <sheet>RIDEFAR_<LOOK>.png and <sheet>RIDE_<LOOK>.rig.json (the hip, the hand, the density).
    py tools/sprites/rider.py marti
    py tools/sprites/rider.py maceo
"""
import importlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
#--- gomez_rider.py's seat, copied: importing that script would import gomez, which dresses marti as Gómez.
HIP = (60, 80)
POSE = dict(lean=2, near_leg=('ang', 52, 64, -6), far_leg=('ang', 46, 58, -6), near_arm=('ang', 34, 62), far_arm=('ang', 26, 70), head=-4, tail=-30)


def main(who):
    #--- Importing his module sets marti's parts, sheet and spec to his; Martí's own are marti's.
    if who != 'marti':
        importlib.import_module(who)
    import marti
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ballpen'))
    import build
    name, far_name = marti.SHEET + 'RIDE_' + marti.LOOK, marti.SHEET + 'RIDEFAR_' + marti.LOOK
    rig = marti.Rig()
    marti.poses.row('Stand', None, 70, 1, rig)

    def pose(**only):
        return dict(marti.poses.base(rig, HIP, POSE['lean'], POSE['near_leg'], POSE['far_leg'], near_arm=POSE['near_arm'], far_arm=POSE['far_arm'],
                                     head=POSE['head'], tail=POSE['tail']), **only)
    canvas, hand = marti.render(rig, pose(no_far_leg=True), 140)
    far, _ = marti.render(rig, pose(far_leg_only=True), 140)
    d = marti.DENSITY
    a = np.maximum(np.asarray(canvas)[..., 3], np.asarray(far)[..., 3])
    ys, xs = np.nonzero(a > 8)
    x0, y0, x1, y1 = int(xs.min()) - 2, int(ys.min()) - 2, int(xs.max()) + 3, int(ys.max()) + 3
    canvas.crop((x0, y0, x1, y1)).save(pictures.place(name + '.png'))
    far.crop((x0, y0, x1, y1)).save(pictures.place(far_name + '.png'))
    hip = [(marti.MARGIN + HIP[0]) * d - x0, (marti.MARGIN + HIP[1]) * d - y0]
    fist = [round((marti.MARGIN + hand[0]) * d - x0, 1), round((marti.MARGIN + hand[1]) * d - y0, 1)]
    #--- The ball of his near foot, the sole's lowest rows a little toward the toe: where the game hangs the stirrup's tread.
    ys, xs = np.nonzero(np.asarray(canvas.crop((x0, y0, x1, y1)))[..., 3] > 8)
    low = xs[ys >= ys.max() - 6]
    foot = [round(float(low.min() + (0.6 * (low.max() - low.min()))), 1), int(ys.max())]
    with open(pictures.rig(name + '.rig.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(Note=f"{who.capitalize()} astride: his hip in the picture's pixels, drawn Density times the size seen, as his sheet is; Far is his far leg, "
                            "drawn behind the horse; Hand where the reins are held; Foot the ball of his near foot, in the stirrup. Written by tools/sprites/rider.py.",
                       Hip=hip, Hand=fist, Foot=foot, Density=d, Tall=marti.poses.TALL, Far=far_name), f, indent=1)
        f.write('\n')
    build.register([name, far_name], {name: True, far_name: True})
    print(name, canvas.size, (x0, y0, x1, y1), 'hip', hip)


if __name__ == '__main__':
    main(sys.argv[1])
