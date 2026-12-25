"""Bakes Maceo's sheet (SS005MACEO) from his cut-out parts in art/maceo, on Marti's rig, rows and poses."""
import argparse

import marti_poses

# Maceo a bit bigger than Marti and Gomez, the head the same (Fabio, 2026-11-24): every bone longer, so his breadth grows with it.
# Taller again, almost C's 1.3 (Fabio, 2026-12-15).
# landmarks.py sets its own TALL to compare two, and is left to it.
TALL = 1.28
if not getattr(marti_poses, "LANDMARKS", False):
    marti_poses.TALL = TALL

import marti

marti.PARTS = marti.ROOT / "art" / "maceo"
marti.SHEET = "SS005MACEO"
# Only the player has a HUD portrait.
marti.PORTRAIT = None
# He always carries the machete in its vaina on his far hip (Fabio, 2026-12-10).
marti.ARMED = True
# The last colour bit is noise in the engraving and costs about a sixth of the pages' bytes in the repo.
marti.ROUND_BITS = 1
# Taller, his hands over his head in Win and Stretch reach past the cell further than the 40 the others need.
marti.MARGIN = 70
# A vine climbed facing it and his turn round through the front view, from his rig sheet's back and front (maceo_views.py, 2026-12-22).
marti.ROWS = marti.ROWS + [("ClimbVine", None, 80, 8, True), ("Turn", None, 70, 3, False)]
marti.STOWED = marti.STOWED | {"ClimbVine", "Turn"}
# On a ladder he stays his standing height, his top hand reaching high; from behind his trousers are a leg's breadth and his shoes
# show their heels (Fabio, 2026-12-22: he sank grabbing it, reached low, his shoes stood out as peaks).
marti.poses.LADDER_REACH = 0.9
marti.BACK_LEGS = 0.75
# A broad man (2026-11-24): torso, coat, arms and legs drawn thicker than his cut parts; the head keeps HEAD.
BULK, LIMBS = 1.5, 1.25
# Strong and athletic (2026-11-25): chest and coat broader than his cut parts.
CHEST = 1.15
# His chin was drawn raised; turned clockwise on the neck to bring it level (degrees).
marti.HEAD_TURN = 10
# His head jumped in the run as each landing snapped the hip down; a smooth 3 px bob instead.
marti.poses.RUN_BOB = 1.5
# His open hand part is a cuff and a palm with no forearm, its thumb the wrong way for the near arm: in the Spit row (Z) his arm
# keeps its own forearm and hand, the back of it seen (Fabio, 2026-12-10: "the arm closer to the screen is inverted").
marti.poses.OPEN_HAND = False
# In the light Martí and Gómez share (Fabio, 2026-12-15, look 2): a little khaki in his grey cloth, his face warmer.
marti.TINT = dict(dark=(84, 76, 62), light=(232, 204, 172), amount=0.5)
FACE = dict(dark=(110, 76, 58), light=(236, 200, 172), amount=0.4)
marti.BACK_FACE = True
FOOT = 0.85
# His head smaller to match the others, then 2 px back on it (Fabio, 2026-12-15): 25 px chin to crown in look B, 27 now.
HEAD = 0.078
TORSO_WIDEN = 0.6 * BULK * CHEST

# Source points are in each cut part's own pixels, before any flip, on MaceoParts03 (2026-12-22, the torso near profile). Both
# legs are his far leg (maceo_parts.NEAR_FROM_FAR), split at the knee, sharing one frame; the coat tail is the torso's back panel.
# The torso's far sleeve, drawn down its back, is erased along the line of his back and the cut inked.
BACK = [(200, 0), (250, 60), (275, 120), (282, 200), (268, 300), (240, 370), (232, 430), (230, 520), (228, 622), (336, 622), (336, 0)]
marti.SPEC = {
    "torso": dict(flip=True, a=(135, 440), b=(125, 40), length=marti.TORSO, widen=TORSO_WIDEN,
                  points=dict(neck=(110, 25), shoulder=(200, 140), tail=(195, 425)), erase=[BACK], cut_line=6),
    "coat_tail": dict(flip=True, a=(45, 15), b=(60, 200), scale_of="torso", widen=TORSO_WIDEN),
    "head": dict(flip=True, a=(205, 322), b=(205, 8), scale=HEAD, tint=FACE,
                 erase=[[(0, 362), (92, 356), (275, 292), (339, 286), (339, 441), (0, 441)]]),
    "head_speaking": dict(flip=True, a=(205, 322), b=(205, 8), scale=HEAD, tint=FACE,
                          erase=[[(0, 366), (92, 361), (275, 296), (346, 290), (346, 439), (0, 439)]]),
    "far_thigh": dict(flip=True, a=(62, 25), b=(100, 258), length=marti.THIGH, widen=0.95 * LIMBS),
    "near_thigh": dict(flip=True, a=(62, 25), b=(100, 258), length=marti.THIGH, widen=0.9 * LIMBS),
    "far_shin": dict(flip=True, a=(100, 258), b=(155, 488), length=marti.SHIN, widen=0.9 * LIMBS,
                     split=dict(at=(155, 488), normal=(0, 1)), foot=dict(toe=(35, 535), scale=FOOT)),
    "near_shin": dict(flip=True, a=(100, 258), b=(155, 488), length=marti.SHIN, widen=0.9 * LIMBS,
                      split=dict(at=(155, 488), normal=(0, 1)), foot=dict(toe=(35, 535), scale=FOOT)),
    # The near hand is his fist (it holds what he carries); the far one hangs open.
    "far_arm": dict(flip=True, a=(85, 50), b=(160, 230), length=marti.UPPER, widen=LIMBS,
                    elbow=(160, 230), wrist=(95, 380), knuckles=(60, 440)),
    "near_arm": dict(flip=True, a=(100, 55), b=(165, 235), length=marti.UPPER, widen=LIMBS,
                     elbow=(165, 235), wrist=(75, 412), knuckles=(35, 470)),
    "open_hand": dict(flip=False, a=(15, 75), b=(170, 45), scale_of="near_arm"),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="write a preview over paper with cell lines instead of the sheet")
    ap.add_argument("--only", nargs="+", help="pose only these rows (as ClimbRope); every other row is kept from the sheet as it is")
    args = ap.parse_args()
    marti.bake(args.preview, args.only)
