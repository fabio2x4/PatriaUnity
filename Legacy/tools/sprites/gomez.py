"""Bakes Gomez's sheet (SS004GOMEZ) from his cut-out parts in art/gomez, on Marti's rig, rows and poses."""
import argparse

import marti

marti.PARTS = marti.ROOT / "art" / "gomez"
marti.SHEET = "SS004GOMEZ"
# Only the player has a HUD portrait.
marti.PORTRAIT = None
# He always carries the machete in its vaina on his far hip (Fabio, 2026-12-10).
marti.ARMED = True
# Too black and white beside the others (Fabio, 2026-12-12): a little navy in his uniform and warmth in his hands, his face warmer.
marti.TINT = dict(dark=(60, 70, 98), light=(232, 196, 168), amount=0.55)
FACE = dict(dark=(120, 84, 66), light=(238, 204, 178), amount=0.45)
# His shoes are drawn big for his legs.
FOOT = 0.8
# His arms read small beside his coat (Fabio, 2026-11-25): sleeves drawn thicker, forearm and hand longer from the elbow.
ARMS, FORE = 1.3, 1.12
# Heads alike and Gómez slimmer (Fabio, 2026-12-15, look B): his head a little smaller, torso and coat narrower.
HEAD, SLIM = 0.084, 0.85
# The smooth run Maceo got for his jumping head.
marti.poses.RUN_BOB = 1.5

# Source points are in each cut part's own pixels, before any flip; every part of his faces left on the source but the
# near arm and the open hand. The legs are cut whole and split at the knee, so thigh and shin share one frame.
marti.SPEC = {
    "torso": dict(flip=True, a=(140, 430), b=(150, 40), length=marti.TORSO, widen=0.7 * SLIM,
                  points=dict(neck=(150, 40), shoulder=(215, 105), tail=(200, 405)),
                  erase=[(262, 110, 383, 555), (232, 55, 383, 118)]),
    "coat_tail": dict(flip=True, a=(115, 245), b=(160, 540), scale_of="torso", widen=0.6 * SLIM, erase=[(0, 0, 328, 240)]),
    "head": dict(flip=True, a=(180, 305), b=(175, 10), scale=HEAD, tint=FACE,
                 erase=[(205, 320, 320, 414), (0, 370, 320, 414)]),
    "head_speaking": dict(flip=True, a=(185, 305), b=(180, 10), scale=HEAD, tint=FACE,
                          erase=[(225, 320, 325, 412), (0, 370, 325, 412)]),
    "far_thigh": dict(flip=True, a=(70, 40), b=(95, 275), length=marti.THIGH, widen=0.95),
    "near_thigh": dict(flip=True, a=(75, 20), b=(80, 215), length=marti.THIGH, widen=0.9),
    "far_shin": dict(flip=True, a=(95, 275), b=(140, 510), length=marti.SHIN, widen=0.9,
                     split=dict(at=(140, 510), normal=(0, 1)), foot=dict(toe=(30, 530), scale=FOOT)),
    "near_shin": dict(flip=True, a=(80, 215), b=(105, 400), length=marti.SHIN, widen=0.9,
                      split=dict(at=(105, 400), normal=(0, 1)), foot=dict(toe=(8, 428), scale=FOOT)),
    "far_arm": dict(flip=True, a=(65, 40), b=(145, 250), length=marti.UPPER, widen=ARMS, fore_scale=FORE,
                    elbow=(145, 250), wrist=(80, 390), knuckles=(65, 460)),
    "near_arm": dict(flip=False, a=(95, 45), b=(110, 255), length=marti.UPPER, widen=ARMS, fore_scale=FORE,
                     elbow=(110, 255), wrist=(180, 390), knuckles=(215, 430)),
    "open_hand": dict(flip=False, a=(15, 82), b=(175, 50), scale_of="near_arm"),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="write a preview over paper with cell lines instead of the sheet")
    ap.add_argument("--only", nargs="+", help="pose only these rows (as ClimbRope); every other row is kept from the sheet as it is")
    args = ap.parse_args()
    marti.bake(args.preview, args.only)
