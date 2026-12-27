import math
import numpy as np
class Vector(tuple):
    def __new__(cls, v): return tuple.__new__(cls, [float(x) for x in v])
class Matrix:
    @staticmethod
    def Rotation(a, n, axe):
        c, s = math.cos(a), math.sin(a); M = np.eye(4)
        if isinstance(axe, str):
            i = "XYZ".index(axe); j, k = (i + 1) % 3, (i + 2) % 3; M[j, j] = M[k, k] = c; M[j, k] = -s; M[k, j] = s; return M
        x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); M[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K; return M
    @staticmethod
    def Translation(v): M = np.eye(4); M[:3, 3] = v; return M
    @staticmethod
    def Diagonal(v): return np.diag(v)
