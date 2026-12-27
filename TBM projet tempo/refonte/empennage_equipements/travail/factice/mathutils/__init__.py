import numpy as np


class Vector(np.ndarray):
    def __new__(cls, v=(0, 0, 0)): return np.asarray(v, float).view(cls)
    x = property(lambda s: float(s[0])); y = property(lambda s: float(s[1])); z = property(lambda s: float(s[2])); length = property(lambda s: float(np.linalg.norm(s)))
    def normalized(s): return Vector(np.asarray(s) / max(np.linalg.norm(s), 1e-30))


class Matrix(np.ndarray):
    def __new__(cls, v): return np.asarray(v, float).view(cls)

    @staticmethod
    def Translation(v): m = np.eye(4); m[:3, 3] = [float(c) for c in v]; return Matrix(m)

    @staticmethod
    def Rotation(a, n=4, axe="Z"):
        c, s = np.cos(a), np.sin(a); m = np.eye(4)
        if isinstance(axe, str): i, j = dict(X=(1, 2), Y=(2, 0), Z=(0, 1))[axe]; m[i, i] = m[j, j] = c; m[i, j], m[j, i] = -s, s
        else: u = np.asarray(axe, float); u = u / np.linalg.norm(u); k = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); m[:3, :3] = np.eye(3) + s * k + (1 - c) * k @ k
        return Matrix(m[:n, :n])
