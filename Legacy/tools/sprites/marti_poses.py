"""Marti's pose for every frame of every row, in sheet pixels; cells, feet and hands keep where the code expects them."""
import math

GROUND = 156
# Set from the rig by row(): his hip standing, and kneeling on the far knee.
HIP_Y = 82
KNEEL = 117
# Body length, head excluded, over the 2026-11-19 man's: marti.py grows every bone by it and the hips set by hand below
# follow it, from the ground he stands on or the hands he hangs by. 1.0 is the old man; the head never grows.
TALL = 1.20


def up(y, ground=GROUND):
    """A hip set by hand for a man standing on the ground, raised for his longer legs."""
    return ground - (ground - y) * TALL


def below(anchor, y):
    """A hip set by hand for a man hanging by his hands at anchor, lowered for his longer arms and body."""
    return anchor + (y - anchor) * TALL


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def ankle_y(rig, side, ground=GROUND):
    return ground - rig.sole[side + "_shin"]


def foot(rig, side, x, ground=GROUND, lift=0.0, tilt=0.0):
    return ("ik", x, ankle_y(rig, side, ground) - lift, tilt)


def base(rig, hip, lean=0.0, near=None, far=None, **kw):
    pose = dict(hip=hip, lean=lean)
    pose["near_leg"] = near or foot(rig, "near", hip[0] + 3)
    pose["far_leg"] = far or foot(rig, "far", hip[0] - 3)
    pose["near_arm"] = ("ang", -4, 18)
    pose["far_arm"] = ("ang", 4, 22)
    pose.update(kw)
    return pose


# Carrying, his arms from the shoulder as ("ang", upper arm off straight down, forearm off the upper arm), forward positive.
# High: one fist out ahead of his face with the torch upright in it, the far arm swinging as it does empty-handed.
# Arms: both forearms level under the armful, against his chest; the near arm is drawn over it, so he hugs it.
CARRY_ARMS = {"High": dict(near=(28, 78), hold="fist"), "Arms": dict(near=(10, 84), far=(16, 80))}
# Where the armful's own Grip sits: along the near forearm from the elbow, and above it, so the forearm cradles its belly.
CRADLE_ALONG, CRADLE_UP = 0.42, 3.0


def shoulder_of(rig, pose):
    """His near shoulder in the cell, as render places it."""
    r = math.radians(pose.get("lean", 0.0))
    return rig.pieces["torso"].to_sheet(rig.points["torso"]["shoulder"], pose["hip"], (math.sin(r), -math.cos(r)))


def with_carry(rig, pose, carry):
    arms = CARRY_ARMS[carry]
    pose["near_arm"] = ("ang",) + arms["near"]
    if "far" in arms:
        pose["far_arm"] = ("ang",) + arms["far"]
    if "hold" in arms:
        pose["hold"] = arms["hold"]
    if carry == "Arms":
        a, b = arms["near"]
        s = shoulder_of(rig, pose)
        elbow = (s[0] + math.sin(math.radians(a)) * rig.upper, s[1] + math.cos(math.radians(a)) * rig.upper)
        fore = math.radians(a + b)
        reach = rig.hand_reach["near_arm"] * CRADLE_ALONG
        pose["hold"] = (elbow[0] + math.sin(fore) * reach, elbow[1] + math.cos(fore) * reach - CRADLE_UP)
    return pose


# His hip in the 90-wide Walk cell; the code places the cell by it (the table's HipX).
WALK_HIP = 44
# Planted foot from heel strike to toe-off: +WALK_FRONT to -WALK_BACK off the hip over WALK_STANCE of the cycle.
# The heel lands close under him and the push-off reaches back, so the straight leg dips his hip ~1.7 px, not 6.
# The code's WalkStride (ground per frame) is (WALK_FRONT + WALK_BACK) / (WALK_STANCE * frames), so the planted foot holds.
WALK_FRONT = 20
WALK_BACK = 32
WALK_STANCE = 0.6
# The heel peels up from this much of the stance, rolling onto the toe by WALK_TOE degrees at toe-off.
WALK_PEEL = 0.55
WALK_TOE = 45


def walk_foot(rig, side, q):
    """Ankle x off the hip, lift and toe tilt at phase q of this foot's cycle, 0 its heel strike."""
    fl = rig.foot_len[side + "_shin"]
    off = fl * math.sin(math.radians(WALK_TOE)) * 0.85
    if q < WALK_STANCE:
        t = q / WALK_STANCE
        x = lerp(WALK_FRONT, -WALK_BACK, t)
        # Heel strikes toe-up and rolls flat; late in the stance the heel peels up for the toe-off.
        if t < 0.18:
            return x, lerp(1.2, 0, t / 0.18), lerp(-14, 0, t / 0.18)
        if t < WALK_PEEL:
            return x, 0.0, 0.0
        k = (t - WALK_PEEL) / (1 - WALK_PEEL)
        tilt = WALK_TOE * k
        return x, fl * math.sin(math.radians(tilt)) * 0.85, tilt
    # Swing: the heel leaves high behind him, the foot passes low under his hip and reaches out toe-up.
    t = (q - WALK_STANCE) / (1 - WALK_STANCE)
    x = lerp(-WALK_BACK, WALK_FRONT, ease(min(1.0, t * 1.1)))
    tilt = lerp(WALK_TOE, -14, ease(min(1.0, t * 1.4)))
    up = lerp(off, 1.2, t) + math.sin(math.pi * t) * 3
    return x, max(up, fl * math.sin(math.radians(max(0.0, tilt))) * 0.85 + 0.5), tilt


def walk(rig, f, n, cx=WALK_HIP):
    """Carried a little forward from the ankles. His hip rides one smooth dip per step, as low as the leading leg held
    straight needs at heel strike; the trailing leg bends under it as it pushes off. Both steps ride on the near leg's
    height (the far foot's sole is taller, which lifted every other step), so the far knee gives a little, as in Stand."""
    p = f / n
    legs, rides = {}, []
    reach = (rig.thigh + rig.shin) * 0.9995
    for side, phase in (("near", 0.0), ("far", 0.5)):
        q = (p + phase) % 1.0
        x, up, tilt = walk_foot(rig, side, q)
        ay = ankle_y(rig, side) - up
        legs[side] = ("ik", cx + x, ay, tilt)
        if q < WALK_STANCE:
            rides.append(ay - math.sqrt(max(1.0, reach ** 2 - x * x)))
    top = ankle_y(rig, "near") - reach
    dip = ankle_y(rig, "near") - 1.2 - math.sqrt(reach ** 2 - WALK_FRONT ** 2) - top
    hip_y = max(top + dip * (0.5 + 0.5 * math.cos(4 * math.pi * p)), max(rides))
    a = math.sin(2 * math.pi * p) * 20
    lean = 4 + 0.8 * math.cos(4 * math.pi * p)
    return base(rig, (cx, hip_y), lean, legs["near"], legs["far"],
                near_arm=("ang", -a, 10 + max(0, -a) * 0.6), far_arm=("ang", 2 + a, 14 + max(0, a) * 0.6),
                head=-5 - lean * 0.5, tail=-abs(a) * 0.15)


# Sub-Zero's MK3 run (game refs/MK/subzero run.jpg) read joint by joint: eight keys a cycle, one leg's and one arm's
# angles off straight down (+ forward); the other side is the same half a cycle on. Near leg key 0 is mid-stance under him.
RUN_LEG = [(14, -7), (9, -8), (-8, -15), (-15, -22), (-15, -94), (-25, -124), (13, -98), (56, -38)]
# Ankle angle on the ground keys: flat, flat, heel lifting, toe-off; off the ground the foot hangs square to the shin.
RUN_PLANT = [0, 0, 12, 30]
# Far arm key 0 is swung forward, the fist at his chin, while the far leg trails.
RUN_ARM = [(60, 150), (30, 128), (-5, 80), (-25, 20), (-31, -10), (-15, 30), (0, 90), (30, 138)]
RUN_LEAN_KEYS = [10, 7, 10, 10]
# His hip in the 100-wide cell; the code places the cell by it (RunHipX).
RUN_HIP = 58
# Pixels a smooth run bob rises and falls; None keeps the hip set by the planted leg, which snaps back down at each landing.
RUN_BOB = None
#--- The Spit row ends the near arm in the open hand part; a sheet whose open hand is only a cuff and a palm says False (Maceo).
OPEN_HAND = True


def periodic(keys, t):
    """Catmull-Rom through a looping list of keys at fractional index t."""
    n = len(keys)
    i = math.floor(t)
    u = t - i
    p0, p1, p2, p3 = (keys[(i + k) % n] for k in (-1, 0, 1, 2))
    return 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def run_leg(rig, side, t):
    """A leg at key t of its own cycle: angles, and the toe direction as a tilt of the foot's rest line."""
    th = periodic([k[0] for k in RUN_LEG], t)
    shin = periodic([k[1] for k in RUN_LEG], t)
    s = math.radians(shin)
    shin_dir = (math.sin(s), math.cos(s))
    # On the ground the sole lies flat and then peels up; off it the foot hangs square to the shin, toe down a little.
    drop = rig.thigh * math.cos(math.radians(th)) + rig.shin * math.cos(s)
    tt = t % len(RUN_LEG)
    if tt <= len(RUN_PLANT) - 1:
        plant = periodic(RUN_PLANT + [60, 30, 0, 0], tt)
        return ("ang", th, th - shin, plant), drop + rig.foot_len[side + "_shin"] * math.sin(math.radians(plant))
    a = math.radians(-90 + 20)
    toe_dir = (shin_dir[0] * math.cos(a) - shin_dir[1] * math.sin(a), shin_dir[0] * math.sin(a) + shin_dir[1] * math.cos(a))
    fd = rig.foot_dir[side + "_shin"]
    tilt = math.degrees(math.atan2(toe_dir[1], toe_dir[0]) - math.atan2(fd[1], fd[0]))
    return ("ang", th, th - shin, tilt), drop


def planted(rig, side, leg, cx, t):
    """A leg on its ground keys as a reach for where its ankle is from that hip, so a new hip height keeps the foot down."""
    if t % len(RUN_LEG) > len(RUN_PLANT) - 1:
        return leg
    _, th, knee, tilt = leg
    x = cx + rig.thigh * math.sin(math.radians(th)) + rig.shin * math.sin(math.radians(th - knee))
    lift = rig.foot_len[side + "_shin"] * math.sin(math.radians(tilt))
    return ("ik", x, ankle_y(rig, side) - lift, tilt)


def run(rig, f, n, cx=RUN_HIP):
    """Sub-Zero's eight keys with an in-between after each; at each key the leg on the ground sets his hip height."""
    t = f * len(RUN_LEG) / n
    half = len(RUN_LEG) // 2
    near, _ = run_leg(rig, "near", t)
    far, _ = run_leg(rig, "far", t + half)
    heights = [ankle_y(rig, side) - run_leg(rig, side, k)[1] for side in ("near", "far") for k in range(half)]
    hip_y = periodic(heights, t)
    if RUN_BOB is not None:
        near, far = (planted(rig, side, leg, cx, k) for side, leg, k in (("near", near, t), ("far", far, t + half)))
        # Low just after each landing, high in the stride; the planted foot is reached for, so it stays on the ground.
        hip_y = max(heights) - RUN_BOB * (1.0 - math.cos(2 * math.pi * (t - 0.5) / half))
    arm = lambda k: (periodic([a[0] for a in RUN_ARM], k), periodic([a[1] - a[0] for a in RUN_ARM], k))
    fu, fe = arm(t)
    nu, ne = arm(t + len(RUN_ARM) / 2)
    lean = periodic(RUN_LEAN_KEYS * 2, t)
    return base(rig, (cx, hip_y), lean, near, far, near_arm=("ang", nu, ne), far_arm=("ang", fu, fe), tail=-lean * 0.4 - 6)


#--- Standing (Fabio, 2026-12-23: "too slow, too unreal"): one breath a row, in quicker than out, his chest rising with it (breath) and
#--- both soles still on the ground in every frame. Four stances to choose from (tools/sprites/stand_options.py draws them side by side);
#--- frame 0 is at rest, which Embrace, Machete and the fidgets start from.
STAND_STYLE = "A"
STAND_CHEST = 0.04


def breathing(f, n):
    """0 with his chest down to 1 at the top of the breath: in over two fifths of the row, out over the rest."""
    t = (f / n) % 1.0
    return ease(t / 0.4) if t < 0.4 else ease((1.0 - t) / 0.6)


def stand_hip(rig, cx, x, drop=0.0):
    """The hip over x with both feet down: as high as the shorter reaching leg lets it, less drop."""
    reach = (rig.thigh + rig.shin) * 0.9995
    return x, max(ankle_y(rig, "near") - math.sqrt(reach ** 2 - (cx + 1 - x) ** 2), ankle_y(rig, "far") - math.sqrt(reach ** 2 - (cx - 5 - x) ** 2)) + drop


def stand(rig, f, n, cx=33):
    return STANDS[STAND_STYLE](rig, f, n, cx)


def stand_upright(rig, f, n, cx):
    """A, upright: legs straight under him, the breath lifting his chest and head, the weight and the loose arms following it."""
    b, w = breathing(f, n), math.sin(2 * math.pi * f / n)
    lean = 4 - b * 1.6
    return base(rig, stand_hip(rig, cx, cx - w * 0.9), lean, foot(rig, "near", cx + 1), foot(rig, "far", cx - 5), breath=STAND_CHEST * b,
                near_arm=("ang", -b * 1.5 - w * 2.2, 10 + b * 5), far_arm=("ang", 2 + b * 1.5 + w * 1.6, 14 + b * 4),
                head=-7 - b * 2.4 + w * 0.8, tail=-w * 3)


def stand_easy(rig, f, n, cx):
    """B, at ease: his weight back on the far leg, the near knee loose and that foot a step ahead; he settles on each breath out."""
    b, w = breathing(f, n), math.sin(2 * math.pi * f / n)
    lean = 1.5 - b * 1.8
    reach = (rig.thigh + rig.shin) * 0.9995
    hx = cx - 4 - w * 1.1
    hip = (hx, ankle_y(rig, "far") - math.sqrt(reach ** 2 - (cx - 6 - hx) ** 2) + 0.8 * (1 - b))
    return base(rig, hip, lean, foot(rig, "near", cx + 9), foot(rig, "far", cx - 6), breath=STAND_CHEST * b,
                near_arm=("ang", 2 - b * 2 - w * 2.6, 16 + b * 6), far_arm=("ang", 6 + b * 2 + w * 2, 20 + b * 4),
                head=-4 - b * 2.6 + w * 1.6, tail=-w * 3)


def stand_ready(rig, f, n, cx):
    """C, ready: knees bent and feet apart, fists up before his waist, the whole of him giving at the knees with the breath."""
    b, w = breathing(f, n), math.sin(2 * math.pi * f / n)
    lean = 9 - b * 2.5
    x, y = stand_hip(rig, cx, cx - 1 + w * 0.6, 4.6 - b * 2.8)
    return base(rig, (x, y), lean, foot(rig, "near", cx + 9), foot(rig, "far", cx - 9), breath=STAND_CHEST * b,
                near_arm=("ang", -24 + b * 3, 66 + b * 7), far_arm=("ang", 2 + b * 3, 60 - b * 6), head=-8 - b * 2, tail=-3 - w * 3)


def stand_hand(rig, f, n, cx):
    """D, a hand at his coat: as A, the near hand resting at his lapel and rising with the breath, the far arm hanging."""
    pose = stand_upright(rig, f, n, cx)
    b = breathing(f, n)
    s = shoulder_of(rig, pose)
    pose["near_arm"] = ("ik", s[0] + 15 * TALL, s[1] + (24 - b * 1.6) * TALL, -1)
    pose["near_shoulder"] = (1.0, 0.0)
    return pose


STANDS = {"A": stand_upright, "B": stand_easy, "C": stand_ready, "D": stand_hand}


def jump(rig, f, n, cx=40):
    """Airborne and looping: legs tuck towards the top of the row and stretch out again."""
    feet = [153, 150, 123, 124, 117, 117, 123, 123, 150, 154]
    bottom = feet[f % len(feet)]
    tuck = (153 - bottom) / 36.0
    hip_y = HIP_Y - 2 - tuck * 4
    #--- The feet turn down with the shins as they tuck: held level, the far shoe stood off its cuff as if falling (Fabio, 2026-12-21).
    near = ("ang", lerp(8, 75, tuck), lerp(15, 115, tuck), lerp(15, 25, tuck))
    far = ("ang", lerp(-10, 45, tuck), lerp(20, 110, tuck), lerp(20, 45, tuck))
    return base(rig, (cx - 2, hip_y), 6 + tuck * 6, near, far,
                near_arm=("ang", lerp(30, 45, tuck), 50), far_arm=("ang", lerp(-30, 30, tuck), 60), tail=-10 - tuck * 20)


def kick(rig, f, n):
    """Middle at 52; the foot is out to 108 on frame 4 and 94 on frame 5."""
    cx = 52
    plan = [
        (0, 0, 0, 4), (35, 70, 6, 0), (70, 100, 4, -6), (85, 40, -6, -10),
        (95, 0, -14, -14), (88, 10, -12, -12), (60, 90, -4, -6), (10, 20, 0, 2),
    ]
    th, kb, lean, _ = plan[f]
    pose = base(rig, (cx, HIP_Y), lean, ("ang", th, kb, -th * 0.4), foot(rig, "far", cx - 4),
                near_arm=("ang", 40, 90), far_arm=("ang", -30, 70), tail=-lean)
    if f in (4, 5):
        reach = 111 if f == 4 else 97
        ankle = (reach - 10, HIP_Y - (8 if f == 4 else 2))
        pose["near_leg"] = ("ik", ankle[0], ankle[1], -80)
    return pose


def punch(rig, f, n):
    """Middle at 37; the fist is out to 103 on frames 2 and 3."""
    cx = 37
    reach = [0, 0.4, 1, 1, 0.4, 0][f]
    pose = base(rig, (cx + reach * 8, HIP_Y + reach * 2), 4 + reach * 12,
                foot(rig, "near", cx + 12 + reach * 10), foot(rig, "far", cx - 10),
                near_arm=("ang", 60, 100), far_arm=("ang", 20, 90))
    if reach > 0.5:
        pose["near_arm"] = ("ik", 104, 52, -1)
    elif reach > 0:
        pose["near_arm"] = ("ang", 70, 30)
    return pose


#--- Hauling on a lever (Fabio, 2026-12-14: the gallery lever had no animation; not the push): its knob up at EXERT_KNOB ahead of
#--- his middle at EXERT_MIDDLE (the code's ExertMiddleX/ExertKnobX), it turns about EXERT_PIVOT and comes down toward him to
#--- EXERT_PULLED. Frames: 0 reaching, 1 hands closed on the knob, 2-3 sat back on straight arms straining (rocked by the code until
#--- it gives), 4-6 down with it along its arc, 7 letting go. L7's lever (BP762, laid mirrored) stands 118 over his floor.
EXERT_MIDDLE = 40
EXERT_KNOB = (102, 38)
EXERT_PIVOT = (74, 130)
EXERT_PULLED = (42, 96)


def exert_knob(t):
    """The knob a share t of the way down its arc: the angle and the radius both eased between up and pulled."""
    u = (EXERT_KNOB[0] - EXERT_PIVOT[0], EXERT_KNOB[1] - EXERT_PIVOT[1])
    v = (EXERT_PULLED[0] - EXERT_PIVOT[0], EXERT_PULLED[1] - EXERT_PIVOT[1])
    a = lerp(math.atan2(u[1], u[0]), math.atan2(v[1], v[0]), t)
    r = lerp(math.hypot(*u), math.hypot(*v), t)
    return EXERT_PIVOT[0] + r * math.cos(a), EXERT_PIVOT[1] + r * math.sin(a)


EXERT = [  # hip x, hip drop, lean, near foot x, far foot x, far tilt, head, share of the arc (None: reaching or letting go)
    (40, 1, 8, 46, 32, 0, -8, None), (44, 2, 14, 54, 30, -6, -10, 0.0), (37, 9, 10, 58, 22, -14, 4, 0.0), (35, 11, 7, 58, 21, -16, 6, 0.0),
    (34, 12, 5, 58, 22, -14, 6, 0.33), (35, 12, 9, 58, 23, -12, 10, 0.7), (37, 9, 18, 57, 24, -8, 16, 1.0), (38, 3, 6, 50, 28, 0, 0, None),
]


def exert_force(rig, f, n):
    hx, drop, lean, nf, ff, tilt, head, t = EXERT[f]
    pose = base(rig, (hx, HIP_Y + drop), lean, foot(rig, "near", nf), foot(rig, "far", ff, lift=toe_lift(rig, "far", -tilt), tilt=-tilt),
                head=head - lean * 0.5, tail=-lean * 0.4)
    if t is None:
        s = shoulder_of(rig, pose)
        if f == 0:
            k = 0.55
            to = (lerp(s[0] + 6, EXERT_KNOB[0], k), lerp(s[1] + 40, EXERT_KNOB[1], k))
            pose["near_arm"] = ("ik", to[0], to[1], -1)
            pose["far_arm"] = ("ik", to[0] - 4, to[1] + 4, -1)
        else:
            pose["near_arm"] = ("ang", 20, 40)
            pose["far_arm"] = ("ang", 10, 30)
        return pose
    k = exert_knob(t)
    pose["near_arm"] = ("ik", k[0], k[1], -1)
    pose["far_arm"] = ("ik", k[0] - 3, k[1] + 3, -1)
    return pose


#--- Up and down a ladder facing it, his back to the view (Fabio, 2026-12-14: a ladder is not climbed in profile): the back of his
#--- head and coat (back_parts.py), his arms up to the rungs either side of LADDER_X (the code's LadderX), the feet on the rungs
#--- below. Hand and foot on opposite sides go together, each holding while the climb carries it down the cell by CLIMB_STRIDE a
#--- frame and then reaching up again, as on the rope. RUNG_DEPTH is how far into the view the rungs are from his hips and
#--- shoulders: the bent knee and elbow go toward them, so a raised thigh shows shortened, not bent sideways.
LADDER_X = 40
HAND_SPREAD, FOOT_SPREAD = 15.0, 7.0
RUNG_DEPTH = 12.0
#--- A foot rises a rung while its hand reaches two: the share of the hand's travel the foot takes.
FOOT_TRAVEL = 0.62
#--- None hangs him from HAND_TOP as on the rope. A number keeps him at his standing height on the rungs, the low foot on the ground of
#--- his stand, and his top hand reaching that share of his arm over the shoulder (Maceo, 2026-12-22: grabbing the ladder he sank 36 px).
LADDER_REACH = None
#--- Frames each hand holds a rung with LADDER_REACH: one fewer than on the rope, so the low hand lets go at his face, not his shoulder.
LADDER_HOLD = 4


def climb_back(rig, f, n):
    top, hold = HAND_TOP, HOLD
    if LADDER_REACH is not None:
        hold = LADDER_HOLD
        hip_y = HIP_Y - 0.75 + 0.75 * math.cos(2 * math.pi * f / n)
        arm = rig.upper + rig.back["fore"] + rig.back["hand"] * 0.6
        top = HIP_Y + rig.back["shoulder_up"] - LADDER_REACH * arm
        lowest = ankle_y(rig, "near")
    else:
        hip_y = below(HAND_TOP, 82) - 10 + 1.5 * math.cos(2 * math.pi * f / n)
        leg = math.sqrt(max(1.0, ((rig.thigh + rig.shin) * 0.975) ** 2 - RUNG_DEPTH ** 2))
        lowest = hip_y + leg
    right = climb_hand(f, n, top, hold)
    left = climb_hand((f + n // 2) % n, n, top, hold)
    #--- Feet: the foot opposite a hand climbs with it, lower by the length of him.
    foot_y = lambda h: lowest - FOOT_TRAVEL * (top + CLIMB_STRIDE * (hold - 1) - h[0])
    return dict(back=True, hip=(LADDER_X, hip_y), lean=0.0, holds=(left, right),
                hands=[(LADDER_X - HAND_SPREAD - left[1] * 0.5, left[0]), (LADDER_X + HAND_SPREAD + right[1] * 0.5, right[0])],
                feet=[(LADDER_X - FOOT_SPREAD, foot_y(right)), (LADDER_X + FOOT_SPREAD, foot_y(left))])


#--- A vine climbed facing it, as the ladder (Fabio, 2026-12-22): both hands on its one stem, the feet pressed either side of it.
VINE_HANDS, VINE_FEET = 4.0, 6.0


def climb_vine(rig, f, n):
    pose = climb_back(rig, f, n)
    left, right = pose.pop("holds")
    pose["hands"] = [(LADDER_X - VINE_HANDS - left[1] * 0.3, left[0]), (LADDER_X + VINE_HANDS + right[1] * 0.3, right[0])]
    pose["feet"] = [(LADDER_X - VINE_FEET, pose["feet"][0][1]), (LADDER_X + VINE_FEET, pose["feet"][1][1])]
    return pose


#--- Turning round through the front view (Fabio, 2026-12-22), drawn from facing right to facing left: three-quarter, front, the
#--- other three-quarter, about the stand row's middle so it begins on his stand and ends on its mirror. The code plays it backwards
#--- to come round the other way.
TURN_AXIS = 35


def turn(rig, f, n):
    view = lerp(0.5, 1.5, f / max(1, n - 1))
    st = stand(rig, 0, 24)
    x = st["hip"][0]
    return dict(turn=view, axis=TURN_AXIS, stand=st, lean=st["lean"] * 0.5,
                hip=(lerp(x, 2 * TURN_AXIS - x, min(1.0, view - 0.5)), st["hip"][1]))


def speak(rig, f, n):
    """Spit row (Z): he speaks, the open hand out, the arm reaching down and forward from a shoulder brought a little ahead, so the
    sleeve runs from shoulder to cuff (Fabio, 2026-12-10: the arm "comes from his ear, or from his back, looks too short")."""
    t = [0, 0.5, 1, 1, 0.5, 0][f]
    pose = base(rig, (32, HIP_Y), lerp(1, -3, t), foot(rig, "near", 38), foot(rig, "far", 26),
                near_arm=("ang", lerp(-4, 55, t), lerp(18, 22, t)), far_arm=("ang", 4, 20),
                speak=t > 0.3, open_hand=OPEN_HAND and t > 0.3, head=-t * 6, near_shoulder=(t * 4, t * 4))
    return pose


def take_hit(rig, f, n):
    t = [0.6, 1, 0.9, 0.6, 0.3, 0][f]
    cx = 43
    return base(rig, (cx - t * 3, HIP_Y + t * 4), -t * 18, foot(rig, "near", cx + 6), foot(rig, "far", cx - 6),
                near_arm=("ang", -t * 30, 30 + t * 30), far_arm=("ang", -t * 40, 40), head=-t * 15, tail=t * 15)


def out_of_blood(rig, f, n):
    """He staggers, his knees go, and he sits slumped over them."""
    cx = 50
    if f == 0:
        return base(rig, (cx, HIP_Y), -6, foot(rig, "near", cx + 5), foot(rig, "far", cx - 5),
                    near_arm=("ang", -20, 20), far_arm=("ang", -30, 25), head=-10)
    if f == 1:
        return base(rig, (cx, KNEEL), 10, foot(rig, "near", cx + 18), ("ang", -10, 110, 60),
                    near_arm=("ang", 10, 10), far_arm=("ang", 5, 10), head=20)
    t = min(1.0, (f - 2) / 2.0)
    hip = (cx - 6, GROUND - 16)
    return base(rig, hip, lerp(-20, 28, t), foot(rig, "near", hip[0] + lerp(50, 40, t), tilt=-20),
                foot(rig, "far", hip[0] + lerp(44, 32, t), tilt=-20),
                near_arm=("ang", lerp(-30, 70, t), 10), far_arm=("ang", lerp(-40, 60, t), 10), head=lerp(10, 45, t),
                no_tail=True)


def win(rig, f, n):
    """Arms up and speaking."""
    t = [0, 0.5, 1, 1, 1, 0.5, 0][f]
    return base(rig, (44, HIP_Y), lerp(2, -6, t), foot(rig, "near", 50), foot(rig, "far", 38),
                near_arm=("ang", lerp(-4, 145, t), lerp(18, 20, t)), far_arm=("ang", lerp(4, 135, t), 15),
                speak=t > 0.6, head=-t * 8)


#--- Pushing (Fabio, 2026-12-12: the legs went too fast, short shuffling steps skating on the ground): long slow steps, the
#--- planted foot from PUSH_FRONT ahead of the hip to PUSH_BACK behind it over PUSH_STANCE of the cycle, the heel peeling from
#--- PUSH_PEEL of the stance onto the toe for the drive. The code's PushStride (ground per frame) is
#--- (PUSH_FRONT + PUSH_BACK) / (PUSH_STANCE x frames), so the planted foot holds the ground.
PUSH_FRONT, PUSH_BACK, PUSH_STANCE, PUSH_PEEL, PUSH_TOE, PUSH_LIFT = 16, 46, 0.62, 0.55, 40.0, 6.0


def push_step(rig, f, n, hip_x, low, lean, head=None):
    """One frame of the push's stride: the hip as high as both planted legs reach, and never above `low` under his standing hip."""
    p = f / n
    legs, rides = {}, []
    reach = (rig.thigh + rig.shin) * 0.995
    for side, phase in (("near", 0.0), ("far", 0.5)):
        q = (p + phase) % 1.0
        if q < PUSH_STANCE:
            t = q / PUSH_STANCE
            x = lerp(PUSH_FRONT, -PUSH_BACK, t)
            tilt = PUSH_TOE * ease((t - PUSH_PEEL) / (1 - PUSH_PEEL)) if t > PUSH_PEEL else 0.0
            lift = toe_lift(rig, side, tilt)
        else:
            t = (q - PUSH_STANCE) / (1 - PUSH_STANCE)
            x = lerp(-PUSH_BACK, PUSH_FRONT, ease(t))
            tilt = lerp(PUSH_TOE, -8, ease(t))
            lift = max(toe_lift(rig, side, tilt), lerp(toe_lift(rig, side, PUSH_TOE), 0.0, ease(t)) + math.sin(math.pi * t) * PUSH_LIFT)
        ay = ankle_y(rig, side) - lift
        legs[side] = ("ik", hip_x + x, ay, tilt)
        if q < PUSH_STANCE:
            rides.append(ay - math.sqrt(max(1.0, reach ** 2 - x * x)))
    hip_y = max(HIP_Y + low, max(rides))
    pose = base(rig, (hip_x, hip_y), lean, legs["near"], legs["far"], tail=-lean * 0.4)
    if head is not None:
        pose["head"] = head
    return pose


def push(rig, f, n):
    """Leaning into it, hands flat to 108, the hip at 53."""
    p = push_step(rig, f, n, 53, 4, 28)
    p["near_arm"] = ("ik", 111, 60, -1)
    p["far_arm"] = ("ik", 109, 66, -1)
    return p


def push_low(rig, f, n):
    """Bent over something low (a crate, a log), knees in, hands flat to 108 about 54 off the ground."""
    p = push_step(rig, f, n, 52, 10, 50, head=-18)
    p["near_arm"] = ("ik", 111, 100, -1)
    p["far_arm"] = ("ik", 109, 106, -1)
    return p


def push_high(rig, f, n):
    """Upright against something taller than him, arms raised, hands flat to 108 about 120 off the ground."""
    p = push_step(rig, f, n, 59, 2, 16, head=6)
    p["near_arm"] = ("ik", 111, 34, -1)
    p["far_arm"] = ("ik", 109, 40, -1)
    return p


def strain(rig, f, n):
    """Planted against what will not move, shaking with it; the hands flat on it where Push has them (the code pins both at PushHandsX)."""
    s = math.sin(2 * math.pi * f / n * 2) * 0.8
    p = base(rig, (56 + s, HIP_Y + 6), 32, foot(rig, "near", 70), foot(rig, "far", 26, tilt=-15),
             near_arm=("ik", 111, 66, -1), far_arm=("ik", 109, 72, -1), tail=-12)
    return p


LEDGE_TOP = [7, 10, 67, 157, 156, 158, 158]


def climb_ledge(rig, f, n):
    """The ledge corner at x 60, its top at LEDGE_TOP; hands on it, up and over, standing at the end."""
    top = LEDGE_TOP[f]
    if f == 0:
        return base(rig, (47, up(93, 159)), 6, foot(rig, "near", 52, ground=159), foot(rig, "far", 42, ground=159, tilt=10),
                    near_arm=("ik", 59, top + 1, -1), far_arm=("ik", 56, top + 2, -1), head=-15)
    if f == 1:
        return base(rig, (46, below(top, 78)), 8, ("ang", 60, 80, 10), ("ang", 10, 30, 20),
                    near_arm=("ik", 60, top + 1, -1), far_arm=("ik", 57, top + 2, -1), head=-10)
    if f == 2:
        return base(rig, (44, below(top, 98)), 18, ("ang", 25, 75, 20), ("ang", 5, 55, 30),
                    near_arm=("ik", 66, top - 1, +1), far_arm=("ik", 62, top, +1), head=-5)
    if f == 3:
        hip = (64, top - 30 * TALL)
        return base(rig, hip, 70, ("ik", 74, top - 8, 0), ("ang", -70, 10, -80),
                    near_arm=("ik", 102, top - 1, -1), far_arm=("ik", 98, top - 1, -1), head=-40)
    if f == 4:
        hip = (80, top - 40 * TALL)
        return base(rig, hip, 50, foot(rig, "near", 90, ground=top), foot(rig, "far", 72, ground=top),
                    near_arm=("ik", 106, top - 1, -1), far_arm=("ik", 102, top - 1, -1), head=-30)
    if f == 5:
        hip = (86, top - (GROUND - HIP_Y) + 10)
        return base(rig, hip, 25, foot(rig, "near", 98, ground=top), foot(rig, "far", 84, ground=top),
                    near_arm=("ang", 30, 30), far_arm=("ang", 20, 30), head=-10)
    return base(rig, (94, top - (GROUND - HIP_Y) + 1), 2, foot(rig, "near", 99, ground=top), foot(rig, "far", 89, ground=top))


#--- The climb, hand over hand (Fabio, 2026-12-01: the old four frames flicked between hanging and a crouch). The code moves him up
#--- CLIMB_STRIDE px a frame (UserControlledSprite's ClimbStride), so a hand or foot on the rope slides down the cell by as much
#--- each frame and stays put on the rope; the other hand reaches up meanwhile, and once a cycle the knees draw up and the feet clamp.
CLIMB_STRIDE = 12
ROPE_X = 44
#--- A hand holds for HOLD frames of the cycle, from HAND_TOP down; then it reaches back up over the rest.
HAND_TOP, HOLD = 2, 5
#--- The feet clamp from FEET_TOP (knees drawn up) down for FEET_HOLD frames, then draw up again.
FEET_TOP, FEET_HOLD = 134, 4
#--- His body behind the rope, so his face is not on it and the hands close in front of it.
BACK = 17


def climb_hand(f, n, top=HAND_TOP, hold=HOLD):
    """A hand's height and how far off the rope it is at frame f of n: down the rope while holding, then up in an arc."""
    if f < hold:
        return top + CLIMB_STRIDE * f, 0.0
    low = top + CLIMB_STRIDE * (hold - 1)
    t = (f - hold + 1) / (n - hold + 1)
    return lerp(low, top - CLIMB_STRIDE, ease(t)), math.sin(math.pi * t) * 4


def climb_rope(rig, f, n):
    """The rope at ROPE_X in front of his chest, hand over hand, the feet clamped on it below; one hand holds while the other reaches."""
    x = ROPE_X
    near_y, near_off = climb_hand(f, n)
    far_y, far_off = climb_hand((f + n // 2) % n, n)
    #--- The feet: clamped and sliding down while the legs push, then drawn up under him.
    if f < FEET_HOLD:
        feet = FEET_TOP + CLIMB_STRIDE * f
    else:
        t = (f - FEET_HOLD + 1) / (n - FEET_HOLD + 1)
        feet = lerp(FEET_TOP + CLIMB_STRIDE * (FEET_HOLD - 1), FEET_TOP, ease(t))
    tuck = 1 - (feet - FEET_TOP) / (CLIMB_STRIDE * (FEET_HOLD - 1))
    #--- He rises a little as the legs straighten, so the pull and the push both show.
    hip = (x - BACK + tuck * 2, below(HAND_TOP, 82) + 3 * math.cos(2 * math.pi * f / n))
    near = ("ik", x - 1 - tuck * 2, feet, -30 + tuck * 10)
    far = ("ik", x - 5 - tuck * 2, feet + 7, -20 + tuck * 10)
    return base(rig, hip, 4, near, far,
                near_arm=("ik", x + 1 + near_off, near_y, -1), far_arm=("ik", x - 1 + far_off, far_y, -1),
                head=-14, tail=-4 - 8 * tuck)


SWING = [0, 8, 12, 8, 0, -8, -12, -8]


def swing_rope(rig, f, n):
    """Hands at (58, 4), body hanging under them; the legs trail the swing."""
    d = SWING[f % len(SWING)]
    return base(rig, (57, below(4, 85)), 0, ("ang", 14 - d * 0.6, 50 + abs(d), 20), ("ang", 2 - d * 0.6, 55, 20),
                near_arm=("ik", 59, 4, -1), far_arm=("ik", 56, 5, -1), head=-12, tail=d)


def swim(rig, f, n):
    """Face down along the water, arms stroking, legs kicking."""
    p = f / n
    a = 360 * p
    pose = base(rig, (72, 92), 0, ("ang", math.sin(2 * math.pi * p) * 15, 10, -60),
                ("ang", -math.sin(2 * math.pi * p) * 15, 10, -60),
                near_arm=("ang", 180 - a, 20), far_arm=("ang", 0 - a, 20), head=-30)
    pose["spin"] = (80, 72, 92)
    pose["shift"] = (0, -2)
    return pose


#--- Treading water when he steers nowhere (Fabio, 2026-12-05): upright, head and shoulders out, hands sculling just under the
#--- surface and the legs in an eggbeater; the body bobs twice a cycle, once on each kick. TREAD_WATER_Y is the surface in
#--- the cell (the code's TreadWaterY), a little under his shoulders.
TREAD_HIP = (44, 98)
TREAD_WATER_Y = 66


#--- The hands scull (Fabio, 2026-12-14: the old arms looked like juggling): each sweeping a short flat loop ahead and back, the two
#--- in step and opposite in depth, never up to the surface. Reached well out before his chest, the arms clear of the body, and the
#--- body leaned a little forward, as in game refs "water treading images" (Fabio, 2026-12-14: hands too low and too close).
TREAD_HANDS = (40, 7)
TREAD_SWEEP = (7.0, 2.5)
TREAD_LEAN = 14.0


def tread(rig, f, n):
    p = 2 * math.pi * f / n
    s, c = math.sin(p), math.cos(p)
    hip = (TREAD_HIP[0], TREAD_HIP[1] - 2.0 * math.cos(2 * p))
    near = ("ang", 38 + 16 * s, 80 + 16 * c, 35)
    far = ("ang", 38 - 16 * s, 80 - 16 * c, 35)
    #--- The head turned back up against the lean, so his face stays out of the water looking ahead.
    pose = base(rig, hip, TREAD_LEAN + 1.2 * s, near, far, head=-8 - 0.7 * TREAD_LEAN + 1.0 * c, tail=-28 + 6 * s)
    sh = shoulder_of(rig, pose)
    dx, dy = TREAD_SWEEP
    y = TREAD_WATER_Y + TREAD_HANDS[1]
    pose["near_arm"] = ("ik", sh[0] + TREAD_HANDS[0] + dx * c, y + dy * s, -1)
    pose["far_arm"] = ("ik", sh[0] + TREAD_HANDS[0] - 8 + dx * c, y + 3 - dy * s, -1)
    return pose


CROUCH = [  # hip, lean, hands; frames 1 and 2 are the pry, his hands at 91 and 94.
    ((48, None), 2, None), ((52, "kneel"), 16, (91, 92)), ((54, "kneel"), 18, (94, 96)),
]
#--- The squat he crouches and crouch-walks in (Fabio, 2026-12-05: on all fours he looked like a dog; game refs crouch1/2):
# front foot flat and its knee up, the back knee low, back straight and leaned, head up, near fist on the front knee and
# the far arm hanging loose (two fists held together ahead of him read as begging).
SQUAT_HIP = (38, 116)
SQUAT_LEAN = 54
# Ground a planted foot covers going back under him, over SQUAT_STANCE of the 8-frame cycle: the code's CrawlStride is
# SQUAT_TRAVEL / (8 x SQUAT_STANCE), 8.75, so the planted foot holds on the ground.
SQUAT_TRAVEL, SQUAT_STANCE = 42.0, 0.6
# The back knee comes down to this height at the end of the stance, the foot up on its toes by SQUAT_TOE degrees, the heel
# peeling from SQUAT_PEEL off the hip.
SQUAT_KNEE, SQUAT_TOE, SQUAT_PEEL = GROUND - 7, 50.0, 8.0
# The held crouch's place in the cycle: the far foot about to leave the ground, as far behind as it goes.
SQUAT_HELD = 0.08
# His near fist when crouched, off the middle (CrouchMiddleX) and above the ground: the code's HandsAhead and HandsUp.
SQUAT_FIST = (36, 50)
# Degrees his head is bowed from upright, whatever his lean: looking ahead and down, halfway to the ground (2026-12-05).
SQUAT_HEAD = 22
# Coat left on the torso under the hip; the rest of the skirt is the coat tail, hanging.
SQUAT_HEM = 3


def poses_ik(root, target, l1, l2):
    """Where a leg's knee goes, bent forward, as marti.ik puts it."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.01))
    off = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    a1 = math.atan2(dy, dx) - off
    return (root[0] + l1 * math.cos(a1), root[1] + l1 * math.sin(a1))


def toe_lift(rig, side, tilt):
    return rig.foot_len[side + "_shin"] * math.sin(math.radians(max(0.0, tilt))) * 0.85


def squat_back(rig, side, hip):
    """Off the hip, the ankle of the back foot up on its toes with its knee down at SQUAT_KNEE."""
    lo, hi = -rig.shin, 0.0
    ay = ankle_y(rig, side) - toe_lift(rig, side, SQUAT_TOE)
    for _ in range(40):
        mid = (lo + hi) / 2
        if poses_ik(hip, (hip[0] + mid, ay), rig.thigh, rig.shin)[1] > SQUAT_KNEE:
            lo = mid
        else:
            hi = mid
    return lo


def squat(rig, p, cx=48, hip=None, lean=None, fist=None):
    """The crouch at phase p of its walk: a planted foot goes back under him from the front, its heel peeling until it is up
    on its toes behind with the knee down; then it swings through to the front again."""
    hx, hy = hip or (cx - 48 + SQUAT_HIP[0], SQUAT_HIP[1])
    hy += 1.2 * (0.5 - 0.5 * math.cos(4 * math.pi * p))
    legs = {}
    for side, phase in (("near", 0.0), ("far", 0.5)):
        back = squat_back(rig, side, (hx, hy))
        front = back + SQUAT_TRAVEL
        q = (p + phase) % 1.0
        if q < SQUAT_STANCE:
            x = lerp(front, back, q / SQUAT_STANCE)
            tilt = SQUAT_TOE * ease((SQUAT_PEEL - x) / (SQUAT_PEEL - back))
            lift = toe_lift(rig, side, tilt)
        else:
            t = (q - SQUAT_STANCE) / (1.0 - SQUAT_STANCE)
            x = lerp(back, front, ease(t))
            tilt = lerp(SQUAT_TOE, -8, ease(t))
            lift = lerp(toe_lift(rig, side, SQUAT_TOE), 0.0, ease(t)) + math.sin(math.pi * t) * 6
        legs[side] = ("ik", hx + x, ankle_y(rig, side) - lift, tilt)
    lean = SQUAT_LEAN if lean is None else lean
    sway = math.sin(2 * math.pi * p)
    fx, fy = fist or (cx + SQUAT_FIST[0] + sway * 1.5, GROUND - SQUAT_FIST[1])
    return base(rig, (hx, hy), lean, legs["near"], legs["far"],
                near_arm=("ik", fx, fy, -1), far_arm=("ang", 6 - sway * 8, 18 + sway * 6),
                head=SQUAT_HEAD - lean * 0.5, tail=-6 + 4 - lean * 0.7, hem=SQUAT_HEM, floor=GROUND + 1)


def crouch(rig, f, n):
    """Middle at 48: down on one knee reaching out (the pry), then into the squat; frame 5 has his hand on the ground (the
    stone he stoops for), 6 is the crouch held."""
    cx = 48
    if f >= 3:
        hx, hy = cx - 48 + SQUAT_HIP[0], SQUAT_HIP[1]
        if f == 3:
            return squat(rig, SQUAT_HELD, hip=(lerp(54, hx, 0.5), lerp(KNEEL, hy, 0.5)), lean=36, fist=(84, 118))
        if f == 4:
            return squat(rig, SQUAT_HELD, lean=48, fist=(82, 140))
        if f == 5:
            return squat(rig, SQUAT_HELD, hip=(hx + 4, hy - 3), lean=68, fist=(81, GROUND - 4))
        return squat(rig, SQUAT_HELD)
    (hx, hy), lean, hands = CROUCH[f]
    hy = HIP_Y if hy is None else KNEEL
    if f >= 1:
        near, far = foot(rig, "near", cx + 18), ("ang", -10, 110, 60)
    else:
        near, far = foot(rig, "near", cx + 5), foot(rig, "far", cx - 5)
    pose = base(rig, (hx, hy), lean, near, far, head=-lean * 0.6, tail=-lean * 0.3)
    if hands:
        pose["near_arm"] = ("ik", hands[0], hands[1], -1)
        pose["far_arm"] = ("ik", hands[0] - 4, hands[1], -1)
    return pose


def crawl(rig, f, n):
    """Walking crouched, the squat of Crouch's last frame stepping on: middle at 48 like Crouch, a planted foot holding."""
    return squat(rig, SQUAT_HELD + f / n)


def lie_down(rig, f, n):
    """Hip at LIE_HIP: down on a knee, sitting, back on his hands, onto his elbows, and asleep flat on his back, head resting on the
    ground in line with him, legs out long and loose, hands on his belly (Fabio, 2026-12-12: the head stood upright, the knees up)."""
    hx = LIE_HIP
    if f <= 1:
        k = 0.6 + 0.4 * f
        return base(rig, (hx, lerp(HIP_Y, KNEEL, k)), 6, foot(rig, "near", hx + 18), ("ang", -10, 110, 60),
                    near_arm=("ang", 20, 30), far_arm=("ang", 15, 30))
    if f == 2:
        return base(rig, (hx, GROUND - 18), -20, foot(rig, "near", hx + 24), foot(rig, "far", hx + 30),
                    near_arm=("ik", hx - 18, GROUND - 9, +1), far_arm=("ik", hx - 22, GROUND - 9, +1))
    if f == 3:
        return base(rig, (hx, GROUND - 19), -45, foot(rig, "near", hx + 22), foot(rig, "far", hx + 36),
                    near_arm=("ik", hx - 26, GROUND - 9, +1), far_arm=("ik", hx - 30, GROUND - 9, +1), head=10)
    # 4 down on his elbows, the legs sliding out; 5 on his back, the head going down; 6 asleep.
    t = (f - 4) / 2.0
    lean = -66 if f == 4 else lerp(-82, LIE_LEAN, t * 2 - 1)
    r = math.radians(lean)
    # His back on the ground: the hip as high over it as the torso reaches below the hip.
    hip = (hx, GROUND + 1 - rig.low("torso", (hx, 0.0), (math.sin(r), -math.cos(r))))
    if f == 4:
        near = ("ik", hx + 66, ankle_y(rig, "near") - 2, -80)
        far = ("ik", hx + 72, ankle_y(rig, "far") - 1, -80)
        arms = dict(near_arm=("ik", hx - 30, GROUND - 6, +1), far_arm=("ik", hx - 34, GROUND - 5, +1))
    else:
        # Heels on the ground, the legs long and a little loose at the knee.
        reach = rig.thigh + rig.shin
        near = ("ik", hx + reach * LIE_NEAR_REACH, GROUND - LIE_HEEL, -98)
        far = ("ik", hx + reach * LIE_FAR_REACH, GROUND - LIE_HEEL + 1, -90)
        arms = dict(near_arm=("ik", hx - LIE_HANDS[0], hip[1] - LIE_HANDS[1], +1),
                    far_arm=("ik", hx - LIE_HANDS[0] - 5, hip[1] - LIE_HANDS[1] + 2, +1))
    # The head's own turn, on the torso's line, lifted a little off the ground as if on his jolongo; nodding back as he goes down.
    head = lerp(LIE_HEAD + 16, LIE_HEAD, ease(t)) + lean * 0.5
    return base(rig, hip, lean, near, far, head=head, no_tail=True, **arms)


# The row is 135 wide and the code holds his hip at 62 (LieHipX); asleep he spans about hip - 80 to hip + 90 (Pad and Body).
LIE_HIP = 62
# Lying: the torso's lean (his back along the ground), each heel's reach off the hip in leg lengths and its ankle over the ground,
# the head's turn off the torso's line, and his hands on his belly from the hip.
LIE_LEAN = -88
LIE_NEAR_REACH, LIE_FAR_REACH, LIE_HEEL = 0.985, 0.95, 7
LIE_HEAD = 6
LIE_HANDS = (2, 11)


THROW_HAND = [(63, 75), (88, 38), (82, 4), (93, 33), (107, 31)]


def throw(rig, f, n):
    """Feet about 41; the stone hand at THROW_HAND until it leaves, then the follow-through."""
    cx = 41
    if f < len(THROW_HAND):
        hand = THROW_HAND[f]
        lean = [0, -6, -14, 8, 24][f]
        step = [0, -2, -4, 4, 10][f]
        pose = base(rig, (cx + step, HIP_Y + (2 if f >= 3 else 0)), lean, foot(rig, "near", cx + 12 + max(0, step)), foot(rig, "far", cx - 10),
                    near_arm=("ik", hand[0], hand[1], -1), far_arm=("ang", 40, 50))
        return pose
    k = [1.0, 0.8, 0.2][f - len(THROW_HAND)]
    return base(rig, (cx + 2, HIP_Y + k * 8), lerp(4, 30, k), foot(rig, "near", cx + 14), foot(rig, "far", cx - 10),
                near_arm=("ang", lerp(20, 10, k), lerp(20, 10, k)), far_arm=("ang", lerp(10, -20, k), 30), tail=-k * 10)


def slide(rig, f, n):
    """Sat back on the slope, legs out ahead, a hand behind."""
    s = math.sin(2 * math.pi * f / n)
    hip = (44, 126)
    return base(rig, hip, -38 + s * 3, ("ang", 80 + s * 4, 10, -70), ("ang", 86 - s * 3, 25, -70),
                near_arm=("ik", 24, 147, +1), far_arm=("ang", 40, 60), head=10, tail=20)


#--- The hand wheel (Fabio, 2026-12-05, Inside's platform wheel): the wheel faces the view, its hub at WHEEL_HUB ahead of his
#--- chest, and both hands on its handle go round on a WHEEL_R circle, a twelfth of a turn a frame, the body swaying with
#--- the pull. Frame 0 has the handle due east of the hub; frames go round counterclockwise on the screen. The code draws the
#--- row with this hub on the wheel's (UserControlledSprite.Wheel.cs WheelHubX/Y) and picks the frame by the wheel's angle.
WHEEL_HUB = (84, 62)
WHEEL_R = 20


def wheel_handle(f, n):
    a = 2 * math.pi * f / n
    return WHEEL_HUB[0] + WHEEL_R * math.cos(a), WHEEL_HUB[1] - WHEEL_R * math.sin(a)


def wheel(rig, f, n):
    """Feet set apart, both fists on the handle; he leans into it as it goes away from him and sits back as it comes in."""
    hx, hy = wheel_handle(f, n)
    reach = (hx - WHEEL_HUB[0]) / WHEEL_R
    lift = (WHEEL_HUB[1] - hy) / WHEEL_R
    cx = 38 + reach * 5
    hip = (cx, HIP_Y + 3 - lift * 1.0)
    lean = 16 + reach * 9 - lift * 2
    return base(rig, hip, lean, foot(rig, "near", 52), foot(rig, "far", 20, tilt=-8),
                near_arm=("ik", hx, hy + 1, -1), far_arm=("ik", hx - 3, hy + 3, -1), head=-6 - lift * 6, tail=-lean * 0.5)


#--- Over the top of a fence (Fabio, 2026-12-05, Inside's chain-link): the fence's plane at FENCE_X in the cell and its top rail
#--- at FENCE_TOP. Frame 0 is the climb's first frame put on the fence with his hands at its top; he pulls up, hooks the near
#--- leg over, sits astride, brings the far leg over and turns, and lets himself down the other face. The second half is the
#--- first played back mirrored about the fence: he comes down facing the way he came. UserControlledSprite.Fence.cs places
#--- the row by FENCE_X/FENCE_TOP and mirrors it whole when he crosses westward.
FENCE_X, FENCE_TOP = 70, 52
FENCE_UP = [0, 1, 2, 3, 4]


def fence_side(rig, k):
    """The first half: on the west face, facing east, from hanging (0) to sitting on the top with both legs east (4)."""
    x, top = FENCE_X, FENCE_TOP
    if k == 0:
        pose = climb_rope(rig, 0, 8)
        pose["shift"] = (x - ROPE_X, top - HAND_TOP)
        return pose
    if k == 1:
        return base(rig, (x - 18, top + 40), 16, ("ik", x - 6, top + 58, -50), ("ik", x - 10, top + 104, -30),
                    near_arm=("ik", x + 2, top + 1, +1), far_arm=("ik", x - 1, top + 2, +1), head=-6, tail=-10)
    if k == 2:
        return base(rig, (x - 4, top - 4), 62, ("ik", x + 22, top + 18, -20), ("ik", x - 34, top + 26, 30),
                    near_arm=("ik", x + 8, top + 1, +1), far_arm=("ik", x + 4, top + 2, +1), head=-40, tail=-30)
    if k == 3:
        return base(rig, (x, top - 6), 6, ("ik", x + 18, top + 68, -10), ("ik", x - 16, top + 64, -20),
                    near_arm=("ik", x + 9, top + 1, -1), far_arm=("ik", x - 8, top + 1, -1), head=-6, tail=-6)
    return base(rig, (x + 3, top - 7), -8, ("ik", x + 30, top + 60, -10), ("ik", x + 24, top + 58, -16),
                near_arm=("ik", x - 5, top + 1, -1), far_arm=("ik", x - 1, top + 1, -1), head=-2, tail=10)


FENCE_FRAMES = [(0, False), (1, False), (2, False), (3, False), (4, False), (2, True), (1, True), (0, True)]


def fence_over(rig, f, n):
    k, mirrored = FENCE_FRAMES[f]
    pose = fence_side(rig, k)
    if mirrored:
        pose["mirror"] = FENCE_X
    return pose


EMBRACE_HIP = 44
#--- The other man's back and shoulder, ahead of the hip, where the hands go round him.
EMBRACE_BACK = (56, 50)
EMBRACE_SHOULDER = (50, 34)


def embrace(rig, f, n):
    """Two men's embrace (L5, 15 April, "Lo abrazo. Me abrazan todos."): a step in, both arms round the other, the near hand across
    his back and the far one over his shoulder; then two pats on the back, and held. The code plays it back to let go."""
    cx = EMBRACE_HIP
    t = ease(min(f / 4.0, 1.0))
    pat = [0, 0, 0, 0, 0, -4, 0, 0][f]
    stand_pose = stand(rig, 0, 16, cx)
    hip = (cx + 3 * t, stand_pose["hip"][1] + 1.5 * t)
    lean = lerp(4, 14, t)
    near_to = (cx + EMBRACE_BACK[0] + pat * 0.5, EMBRACE_BACK[1] + pat)
    far_to = (cx + EMBRACE_SHOULDER[0], EMBRACE_SHOULDER[1])
    near = ("ang", -4, 18) if t < 0.25 else ("ik", lerp(cx + 14, near_to[0], t), lerp(84, near_to[1], t), -1)
    far = ("ang", 4, 22) if t < 0.25 else ("ik", lerp(cx + 10, far_to[0], t), lerp(80, far_to[1], t), -1)
    return base(rig, hip, lean, foot(rig, "near", cx + 1 + 9 * t), foot(rig, "far", cx - 5),
                near_arm=near, far_arm=far, head=-5 - lean * 0.5 + 6 * t)


#--- The machete's vaina, hung from his belt on the near hip over the coat (Maceo and Gomez always; anyone in the Machete row): its mouth BELT_UP along
#--- the torso over the hip and BELT_FWD ahead of it, hanging VAINA_BACK degrees back off the torso's line down.
BELT_UP, BELT_FWD, VAINA_BACK = 5.0, 3.0, 36.0
#--- Sheet pixels from the vaina's mouth back along the hilt to where the hand closes on it (machete.py: mouth 60, grip 32, at 51/204).
HILT_GRIP = 7.0
MACHETE_HIP = 44
#--- The hand in each Machete frame from his near shoulder (grown by TALL), and the blade's angle on screen, 0 ahead and positive down;
#--- None where the frame works out its own. 0 reaches for the hilt, 1 takes it, 2 draws it along the vaina, 3 is the guard he holds;
#--- 4 winds up over his head, 5 comes down, 6 is the blow, 7 follows through, 8 comes back to the guard. Put away is 3, 2, 1, 0.
MACHETE_HAND = [None, None, None, (24, 32), (-15, -10), (34, 2), (44, 30), (30, 50), (27, 40)]
MACHETE_BLADE = [None, None, None, -58, 158, -28, 24, 68, -36]
MACHETE_LEAN = [5, 7, 8, 6, -4, 6, 16, 20, 9]
MACHETE_STEP = [0, 0, 1, 3, 2, 6, 12, 12, 6]
MACHETE_FAR = [(4, 22), (6, 22), (8, 26), (14, 34), (34, 50), (10, 40), (-28, 46), (-34, 40), (-6, 30)]


def belt(rig, pose):
    """The vaina's mouth in the cell and the way it hangs from it, for a pose as render places the torso."""
    r = math.radians(pose.get("lean", 0.0))
    up_, fwd = (math.sin(r), -math.cos(r)), (math.cos(r), math.sin(r))
    hip = pose["hip"]
    mouth = (hip[0] + up_[0] * BELT_UP + fwd[0] * BELT_FWD, hip[1] + up_[1] * BELT_UP + fwd[1] * BELT_FWD)
    a = math.radians(VAINA_BACK)
    hang = (-up_[0] * math.cos(a) - fwd[0] * math.sin(a), -up_[1] * math.cos(a) - fwd[1] * math.sin(a))
    return mouth, hang


def machete(rig, f, n):
    """Draws the machete from the vaina on his far hip across his belly, holds it on guard, chops down and forward in front of him and
    comes back to the guard (Fabio, 2026-12-10: Maceo and Gomez always carry it; never an action with nothing he does)."""
    cx = MACHETE_HIP
    pose = stand(rig, 0, 16, cx)
    step = MACHETE_STEP[f]
    pose["hip"] = (cx + step * 0.4, pose["hip"][1] + (1.5 if step > 6 else 0.0))
    pose["lean"] = MACHETE_LEAN[f]
    pose["near_leg"] = foot(rig, "near", cx + 1 + step)
    pose["far_leg"] = foot(rig, "far", cx - 5 - step * 0.3)
    pose["far_arm"] = ("ang",) + MACHETE_FAR[f]
    pose["head"] = -5 - pose["lean"] * 0.5 + (8 if f < 3 else 0)
    pose["tail"] = -pose["lean"] * 0.4
    mouth, hang = belt(rig, pose)
    grip = (mouth[0] - hang[0] * HILT_GRIP, mouth[1] - hang[1] * HILT_GRIP)
    pose["hold"] = "fist"
    if f < 2:
        # Reaching across his belly for the hilt, then closing on it; the machete still in its vaina.
        t = 0.65 if f == 0 else 1.0
        rest = stand(rig, 0, 16, cx)
        s = shoulder_of(rig, rest)
        hand = (lerp(s[0] + 6, grip[0] + 2, t), lerp(s[1] + 52, grip[1] + 1, t))
        pose["near_arm"] = ("ik", hand[0], hand[1], -1)
        pose["vaina"] = "full"
        return pose
    pose["vaina"] = "empty"
    if f == 2:
        # Drawn along the vaina's line, the blade half out of its mouth.
        pull = 22.0
        hand = (grip[0] - hang[0] * pull, grip[1] - hang[1] * pull)
        pose["near_arm"] = ("ik", hand[0], hand[1], -1)
        pose["blade"] = math.degrees(math.atan2(hang[1], hang[0]))
        return pose
    s = shoulder_of(rig, pose)
    dx, dy = MACHETE_HAND[f]
    pose["near_arm"] = ("ik", s[0] + dx * TALL, s[1] + dy * TALL, -1)
    pose["blade"] = MACHETE_BLADE[f]
    return pose


#--- Bored (Fabio, 2026-12-12): after a while standing he does something of his own and goes back to standing. Each row starts
#--- and ends on Stand's frame 0, so the code goes in and out of it at that frame. Played once at the code's FidgetFrameSeconds.
def neck_of(rig, pose):
    r = math.radians(pose.get("lean", 0.0))
    return rig.pieces["torso"].to_sheet(rig.points["torso"]["neck"], pose["hip"], (math.sin(r), -math.cos(r)))


def bout(f, n, into, out):
    """How far into the gesture frame f is: easing in over `into` frames, held, easing out over the last `out`."""
    if f < into:
        return ease(f / into)
    if f >= n - out:
        return ease((n - 1 - f) / out)
    return 1.0


def idle_base(rig):
    return stand(rig, 0, 24)


def scratch(rig, f, n):
    """The far hand up behind his head, its elbow raised before his face, a few scratches with the head bowed into it, and down."""
    t = bout(f, n, 4, 4)
    pose = idle_base(rig)
    pose["head"] += 9 * t
    pose["lean"] += 1.5 * t
    neck = neck_of(rig, pose)
    wob = math.sin(f * 2 * math.pi / 3) * 2.2 if 4 <= f < n - 4 else 0.0
    target = (neck[0] - 6 + wob, neck[1] - 19 - abs(wob) * 0.5)
    rest = (neck[0] + 1, pose["hip"][1] + 28)
    # Up past his chest, not out behind him: the hand goes by a point before his collar.
    mid = (neck[0] + 9, neck[1] + 6)
    at = (lerp(rest[0], mid[0], t * 2), lerp(rest[1], mid[1], t * 2)) if t < 0.5 else (lerp(mid[0], target[0], t * 2 - 1), lerp(mid[1], target[1], t * 2 - 1))
    pose["far_arm"] = ("ik", at[0], at[1], -1)
    pose["far_shoulder"] = (-2.0 + 3.0 * t, 1.0 - 3.0 * t)
    return pose


YAWN_ARM = (30, 150)


def yawn(rig, f, n):
    """Shoulders up and the head back, the mouth open wide behind the near hand, and a sigh back down."""
    t = bout(f, n, 6, 6)
    pose = idle_base(rig)
    pose["lean"] -= 5 * t
    pose["hip"] = (pose["hip"][0] - 1 * t, pose["hip"][1] - 1 * t)
    pose["head"] -= 16 * t
    pose["speak"] = t > 0.6
    hand = bout(f, n, 8, 8)
    # Upper arm down and forward, the forearm folded up to his mouth: the elbow kept under the hand, not jutting out ahead.
    pose["near_arm"] = ("ang", lerp(-4, YAWN_ARM[0], hand), lerp(10, YAWN_ARM[1], hand))
    pose["hand_over_head"] = hand > 0.5
    pose["far_arm"] = ("ang", 2 - 10 * t, 14 + 30 * t)
    pose["near_shoulder"] = (3.0 * hand, -2.0 * t + 4.0 * hand)
    pose["far_shoulder"] = (-2.0, 1.0 - 2.0 * t)
    return pose


def stretch(rig, f, n):
    """Both arms up over his head and back, up on his toes leaning back, held a moment, and down again."""
    t = bout(f, n, 7, 6)
    pose = idle_base(rig)
    cx = 33
    pose["lean"] -= 9 * t
    toe = 28 * t
    pose["near_leg"] = foot(rig, "near", cx + 1, lift=toe_lift(rig, "near", toe), tilt=toe)
    pose["far_leg"] = foot(rig, "far", cx - 5, lift=toe_lift(rig, "far", toe), tilt=toe)
    pose["hip"] = (pose["hip"][0] - 2 * t, pose["hip"][1] - toe_lift(rig, "near", toe) * 0.95)
    pose["near_arm"] = ("ang", lerp(-4, 168, t), lerp(10, 12, t))
    pose["far_arm"] = ("ang", lerp(2, 160, t), lerp(14, 18, t))
    pose["head"] -= 12 * t
    pose["speak"] = 0.8 < t
    return pose


def scuff(rig, f, n):
    """Looking down, the near foot scrapes the ground ahead and back twice, then sets down again."""
    t = bout(f, n, 3, 3)
    pose = idle_base(rig)
    cx = 33
    k = (f - 3) / max(1, n - 6)
    sweep = math.sin(2 * math.pi * 2 * k) * 9 * t if 3 <= f < n - 3 else 0.0
    pose["near_leg"] = foot(rig, "near", cx + 1 + 6 * t + sweep, lift=2.5 * t, tilt=-6 * t + sweep * 0.8)
    pose["hip"] = (pose["hip"][0] - 1.5 * t, pose["hip"][1] + 0.8 * t)
    pose["head"] += 20 * t
    pose["lean"] += 2 * t
    pose["near_arm"] = ("ang", -8 * t, 10 + 8 * t)
    pose["far_arm"] = ("ang", 2 - 14 * t, 14 + 40 * t)
    return pose


GENERATORS = {
    "Walk": walk, "Stand": stand, "Run": run, "Jump": jump, "ExertForce": exert_force, "Kick": kick,
    "ClimbBack": climb_back, "Morph": punch, "Spit": speak, "TakeHit": take_hit, "OutOfBlood": out_of_blood,
    "Win": win, "Push": push, "ClimbLedge": climb_ledge, "ClimbRope": climb_rope,
    "SwingRope": swing_rope, "Strain": strain, "Swim": swim, "Crouch": crouch, "LieDown": lie_down,
    "Crawl": crawl, "Throw": throw, "Slide": slide, "PushLow": push_low, "PushHigh": push_high,
    "Wheel": wheel, "FenceOver": fence_over, "Tread": tread, "Embrace": embrace, "Machete": machete,
    "Scratch": scratch, "Yawn": yawn, "Stretch": stretch, "Scuff": scuff, "ClimbVine": climb_vine, "Turn": turn,
}

# Rows the code places by the hip rather than the cell's middle.
HIPS = {"Run": RUN_HIP, "Walk": WALK_HIP, "Embrace": EMBRACE_HIP, "Machete": MACHETE_HIP}


def row(state, carry, width, length, rig):
    global HIP_Y, KNEEL
    HIP_Y = ankle_y(rig, "near") - (rig.thigh + rig.shin) * 0.985
    KNEEL = GROUND - 4 - rig.thigh * 0.985
    gen = GENERATORS[state]
    frames = []
    for f in range(length):
        pose = gen(rig, f, length)
        if carry in CARRY_ARMS:
            pose = with_carry(rig, pose, carry)
        frames.append(pose)
    return frames
