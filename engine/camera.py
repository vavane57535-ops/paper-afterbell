"""Camera: world (x right, y up, sprite px) -> screen (edge coords)."""
import math
import numpy as np
from .gfx import W, H


class Cam:
    __slots__ = ('cx', 'cy', 'z', 'roll', 'hc', 'shx', 'shy', 'M')

    def __init__(self, cx=0.0, cy=30.0, z=5.0, roll=0.0, hc=38.0, shx=0.0, shy=0.0):
        self.cx, self.cy, self.z, self.roll, self.hc, self.shx, self.shy = cx, cy, z, roll, hc, shx, shy
        c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])
        self.M = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[z, 0, -cx * z], [0, -z, cy * z], [0, 0, 1.0]])

    def w2s(self, x, y):
        M = self.M
        return M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2]

    def as_dict(self):
        return dict(cx=self.cx, cy=self.cy, z=self.z, roll=self.roll, hc=self.hc, shx=self.shx, shy=self.shy)

    def depth(self, x, y, Zd, Z0C=300.0):
        """screen position + scale of a point at world (x, y) but depth Zd behind (+) / in front (-) of the gameplay plane.
        Uses the same pinhole model as the floor."""
        k = Z0C / (Z0C + Zd)                     # relative scale
        s = self.z * k
        # un-rolled screen offsets from centre
        yh = (self.cy - self.hc) * self.z        # horizon offset below centre (unrolled, +down)
        dx = (x - self.cx) * s
        dy = yh + (self.hc - y) * s
        c, sn = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
        return W / 2 + self.shx + c * dx + sn * dy, H / 2 + self.shy - sn * dx + c * dy, s
