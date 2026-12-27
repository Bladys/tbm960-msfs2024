# -*- coding: utf-8 -*-
"""Le peu de mathutils dont les sources ont besoin : rotations, translations, triangulation d'un contour a trous."""
import math, numpy as np
class Matrix:
    @staticmethod
    def Rotation(a, n, axe):
        c, s = math.cos(a), math.sin(a); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
    @staticmethod
    def Translation(v): M = np.eye(4); M[:3, 3] = v; return M
class Vector(tuple):
    def __new__(cls, v): return tuple.__new__(cls, [float(x) for x in v])
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
def _aire(P, I): Q = P[I]; x, y = Q[:, 0], Q[:, 1]; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def tessellate_polygon(boucles):
    P = np.array([(v[0], v[1]) for b in boucles for v in b], float); L = []; n = 0
    for b in boucles: L.append(list(range(n, n + len(b)))); n += len(b)
    ext = max(range(len(L)), key=lambda k: abs(_aire(P, L[k]))); O = L[ext]; O = O if _aire(P, O) > 0 else O[::-1]; T = [l if _aire(P, l) < 0 else l[::-1] for k, l in enumerate(L) if k != ext]
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    def coupe(a, b, c, d): return cr(a, b, c) * cr(a, b, d) < -1e-18 and cr(c, d, a) * cr(c, d, b) < -1e-18
    for t in sorted(T, key=lambda l: -max(P[i][0] for i in l)):                              # chaque trou est relie au contour par le plus court pont qui ne coupe rien
        A = np.array([(np.hypot(*(P[i] - P[j])), a, b) for a, i in enumerate(O) for b, j in enumerate(t)]); A = A[np.argsort(A[:, 0])]; bords = [(O[k], O[(k + 1) % len(O)]) for k in range(len(O))] + [(q[k], q[(k + 1) % len(q)]) for q in T for k in range(len(q))]; a, b = int(A[0, 1]), int(A[0, 2])
        for _, u, v in A[:400]:
            i, j = O[int(u)], t[int(v)]
            if not any(coupe(P[i], P[j], P[x], P[y]) for x, y in bords if len({i, j, x, y}) == 4): a, b = int(u), int(v); break
        O = O[:a + 1] + t[b:] + t[:b + 1] + O[a:]
    R, I, garde = [], list(O), 0
    while len(I) > 3 and garde < 200000:
        m = len(I); mieux = None
        for k in range(m):
            garde += 1; a, b, c = P[I[k - 1]], P[I[k]], P[I[(k + 1) % m]]; s = cr(a, b, c)
            if s <= 1e-14: continue
            Q = P[[i for i in I if i not in (I[k - 1], I[k], I[(k + 1) % m])]]
            if len(Q):
                d = lambda u, v: (v[0] - u[0]) * (Q[:, 1] - u[1]) - (v[1] - u[1]) * (Q[:, 0] - u[0]); w = (d(a, b) >= -1e-12) & (d(b, c) >= -1e-12) & (d(c, a) >= -1e-12); w &= (np.abs(Q - a).sum(1) > 1e-9) & (np.abs(Q - b).sum(1) > 1e-9) & (np.abs(Q - c).sum(1) > 1e-9)
                if w.any(): continue
            q = s / (1e-12 + np.sum((a - c) ** 2)); mieux = (q, k) if mieux is None or q > mieux[0] else mieux
            if mieux[0] > .6: break
        k = mieux[1] if mieux else min(range(m), key=lambda k: abs(cr(P[I[k - 1]], P[I[k]], P[I[(k + 1) % m]]))); R.append((I[k - 1], I[k], I[(k + 1) % m])); I.pop(k)
    R.append(tuple(I)); return R
