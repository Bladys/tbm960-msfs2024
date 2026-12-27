# -*- coding: utf-8 -*-
"""sans_blender.py : faux modules bpy, bmesh et mathutils, juste assez pour calculer les pieces (geo.Piece) dans le Python de l'atelier, sans attendre une place Blender. A importer en premier."""
import sys, types, math
import numpy as np


class Matrix(np.ndarray):
    def __new__(c, x): return np.asarray(x, float).view(c)

    @staticmethod
    def Rotation(a, n, axe):
        e = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}.get(axe, axe) if isinstance(axe, str) else axe; e = np.array([float(x) for x in e]); e = e / np.linalg.norm(e); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; return Matrix(M[:n, :n])

    @staticmethod
    def Translation(t): M = np.eye(4); M[:3, 3] = [float(x) for x in t]; return Matrix(M)


class Vector(tuple):
    def __new__(c, x): return tuple.__new__(c, [float(i) for i in x])
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])


def _aire(P): return .5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[i][1] * P[(i + 1) % len(P)][0] for i in range(len(P)))


def tessellate_polygon(boucles):
    """Polygone exterieur et trous -> triangles (indices dans la suite des boucles). Trous relies par des ponts puis oreilles."""
    B, k = [], 0
    for b in boucles: B.append([(p[0], p[1], k + i) for i, p in enumerate(b)]); k += len(b)
    ext = B[0] if _aire(B[0]) > 0 else B[0][::-1]; trous = [b if _aire(b) < 0 else b[::-1] for b in B[1:]]
    def coupe(a, b, c, d):
        o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return o(a, b, c) * o(a, b, d) < -1e-12 and o(c, d, a) * o(c, d, b) < -1e-12
    for t in sorted(trous, key=lambda t: -max(p[0] for p in t)):
        S = [(ext[i], ext[(i + 1) % len(ext)]) for i in range(len(ext))] + [(u[i], u[(i + 1) % len(u)]) for u in trous for i in range(len(u))]; best = None
        for i, p in enumerate(ext):
            for j, q in enumerate(t):
                d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
                if best is not None and d >= best[0]: continue
                if any(coupe(p, q, a, b) for a, b in S): continue
                best = (d, i, j)
        _, i, j = best; ext = ext[:i + 1] + t[j:] + t[:j + 1] + ext[i:]
    P = np.array([(p[0], p[1]) for p in ext]); I = list(range(len(P))); T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(I) > 3:
        best = None
        for k in range(len(I)):
            i, j, l = I[k - 1], I[k], I[(k + 1) % len(I)]; a, b, c = P[i], P[j], P[l]; s = cr(a, b, c)
            if s <= 1e-12: continue
            R = [m for m in I if m not in (i, j, l) and np.abs(P[m] - a).max() > 1e-9 and np.abs(P[m] - b).max() > 1e-9 and np.abs(P[m] - c).max() > 1e-9]
            if R:
                Q = P[R]; w = (cr(a, b, Q.T) >= -1e-12) & (cr(b, c, Q.T) >= -1e-12) & (cr(c, a, Q.T) >= -1e-12)
                if w.any(): continue
            q = s / max(((a - b) ** 2).sum(), ((b - c) ** 2).sum(), ((c - a) ** 2).sum())
            if best is None or q > best[0]: best = (q, k, (i, j, l))
        if best is None: I.pop(int(np.argmin([abs(cr(P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]])) for k in range(len(I))]))); continue
        T.append(best[2]); I.pop(best[1])
    if len(I) == 3: T.append(tuple(I))
    return [tuple(ext[i][2] for i in t) for t in T]


class _Rien:
    def __getattr__(s, n): return _Rien()
    def __call__(s, *a, **k): return _Rien()


if "bpy" not in sys.modules:
    for n in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
        m = types.ModuleType(n); m.__getattr__ = lambda k: _Rien(); sys.modules[n] = m
    sys.modules["mathutils"].Matrix = Matrix; sys.modules["mathutils"].Vector = Vector; sys.modules["mathutils.geometry"].tessellate_polygon = tessellate_polygon; sys.modules["mathutils"].geometry = sys.modules["mathutils.geometry"]
