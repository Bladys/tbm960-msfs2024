"""Remplacant minimal de mathutils (numpy), pour essayer les formes sans Blender : seulement ce qu'emploient geo.py, formes.py et articulations.py."""
import math, numpy as np


class Vector(np.ndarray):
    def __new__(c, v): return np.array([float(x) for x in v]).view(c)
    def normalized(s): return s / max(np.linalg.norm(s), 1e-30)
    def dot(s, o): return float(np.dot(np.asarray(s), np.asarray(o)))
    def cross(s, o): return Vector(np.cross(np.asarray(s), np.asarray(o)))
    x, y, z = (property(lambda s, i=i: float(np.asarray(s)[i])) for i in range(3))


class Matrix:
    def __init__(s, r=None): s.a = np.eye(4) if r is None else np.array([[float(x) for x in l] for l in r])
    def __array__(s, dtype=None, copy=None): return np.array(s.a, dtype=dtype)
    def __iter__(s): return iter(s.a)
    def __getitem__(s, i): return s.a[i]
    @staticmethod
    def Translation(v): m = Matrix(); m.a[:3, 3] = [float(x) for x in v]; return m
    @staticmethod
    def Identity(n): return Matrix(np.eye(n))
    @staticmethod
    def Rotation(t, n, ax):
        if isinstance(ax, str): ax = dict(X=(1, 0, 0), Y=(0, 1, 0), Z=(0, 0, 1))[ax]
        u = np.asarray(ax, float); u = u / np.linalg.norm(u); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(n); R[:3, :3] = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return Matrix(R)
    def transposed(s): return Matrix(s.a.T)
    def inverted(s): return Matrix(np.linalg.inv(s.a))
    def copy(s): return Matrix(s.a.copy())
    def to_4x4(s): b = np.eye(4); n = len(s.a); b[:n, :n] = s.a; return Matrix(b)
    translation = property(lambda s: Vector(s.a[:3, 3]), lambda s, v: s.a.__setitem__((slice(0, 3), 3), np.asarray(v, float)))
    def __matmul__(s, o):
        if isinstance(o, Matrix): return Matrix(s.a @ o.a)
        o = np.asarray(o, float); return Vector(s.a[:3, :3] @ o + (s.a[:3, 3] if len(s.a) == 4 else 0))
