"""The church's camera (church.py, 2026-11-20) for any beat: one point, no tilt, standing CAM_T west of a reference x and looking into the
depth, its eye solved so a foot on the ground runs at the plane's slant (D across for S up). A point is (s, v, t): s into the depth from
his line (far negative, near positive), v up from the ground he walks, t east of the reference. At s = 0 a pixel is a pixel.

The game projects with the same numbers (Lens in a level entry: [x0, ground, camT, f, eye]; Lens.cs), so a picture drawn here and the water
the game draws over it meet.
"""
import math

F, CAM_T = 1600.0, -1230.0
D, S = 575, 275


def solve_eye(f=F, cam_t=CAM_T):
    """The eye's height over the ground that runs a foot at the plane's slant by the reference, as church._eye() finds it."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        a, b = project(-100, 0, 0, mid, f, cam_t), project(100, 0, 0, mid, f, cam_t)
        lo, hi = (mid, hi) if (b[1] - a[1]) / (b[0] - a[0]) < S / D else (lo, mid)
    return (lo + hi) / 2


def project(s, v, t, eye, f=F, cam_t=CAM_T):
    """Off the reference's foot: (dx, dy) in world pixels, y down."""
    z = f - s
    return cam_t + f * (t - cam_t) / z, -eye + f * (eye - v) / z


EYE = solve_eye()


class Lens:
    def __init__(self, x0, ground, cam_t=CAM_T, f=F):
        self.x0, self.ground, self.cam_t, self.f = x0, ground, cam_t, f
        self.eye = solve_eye(f, cam_t)

    def world(self, s, v, t=0.0):
        """A point in the world."""
        z = self.f - s
        return (self.x0 + self.cam_t + self.f * (t - self.cam_t) / z, self.ground - self.eye + self.f * (self.eye - v) / z)

    def depth_at(self, y, v):
        """The s where a level face at height v is seen at world y."""
        return self.f - self.f * (self.eye - v) / (y - self.ground + self.eye)

    def entry(self):
        """The level's Lens field."""
        return [round(self.x0, 2), round(self.ground, 2), round(self.cam_t, 2), round(self.f, 2), round(self.eye, 3)]

    def far_near(self, far=70, near=64):
        """The s of the plane's far and near edges at the ground: where its top face is seen far px over his line and near under."""
        return self.depth_at(self.ground - far, 0.0), self.depth_at(self.ground + near, 0.0)
