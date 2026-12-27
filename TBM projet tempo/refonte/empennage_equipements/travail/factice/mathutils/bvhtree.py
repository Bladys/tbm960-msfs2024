# -*- coding: utf-8 -*-
"""rayons et point le plus proche par force brute, avec un tri grossier par cases."""
import numpy as np


class BVHTree:
    @classmethod
    def FromPolygons(cls, V, F, all_triangles=False, epsilon=0.0):
        s = cls(); V = np.array([[float(c) for c in v] for v in V]) if not isinstance(V, np.ndarray) else np.asarray(V, float); T, I = [], []
        for i, f in enumerate(F):
            f = list(f)
            for k in range(1, len(f) - 1): T.append((f[0], f[k], f[k + 1])); I.append(i)
        s.t = V[np.array(T, int)]; s.i = np.array(I); s.e1, s.e2 = s.t[:, 1] - s.t[:, 0], s.t[:, 2] - s.t[:, 0]; n = np.cross(s.e1, s.e2); s.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-30); s.lo, s.hi = s.t.min(1), s.t.max(1); return s

    def ray_cast(s, o, d, dist=1e30):
        o, d = np.asarray(o, float), np.asarray(d, float); d = d / np.linalg.norm(d); L = min(dist, 1e4); a, b = np.minimum(o, o + d * L) - 1e-6, np.maximum(o, o + d * L) + 1e-6; g = np.flatnonzero(((s.lo <= b) & (s.hi >= a)).all(1))
        if not len(g): return None, None, None, None
        e1, e2, p0 = s.e1[g], s.e2[g], s.t[g, 0]; h = np.cross(d, e2); q = (e1 * h).sum(1); ok = np.abs(q) > 1e-14; f = np.where(ok, 1 / np.where(ok, q, 1), 0); r = o - p0; u = f * (r * h).sum(1); w = np.cross(r, e1); v = f * (w * d).sum(1); t = f * (e2 * w).sum(1); ok &= (u > -1e-9) & (v > -1e-9) & (u + v < 1 + 1e-9) & (t > 0) & (t <= dist)
        if not ok.any(): return None, None, None, None
        k = np.flatnonzero(ok)[t[ok].argmin()]; from mathutils import Vector; return Vector(o + t[k] * d), Vector(s.n[g[k]]), int(s.i[g[k]]), float(t[k])

    def find_nearest(s, p, dist=1e30):
        p = np.asarray(p, float); c = np.clip(p, s.lo, s.hi); d0 = np.linalg.norm(p - c, axis=1); o = np.argsort(d0); best = (1e30, None, None)
        for k0 in range(0, len(o), 64):
            g = o[k0:k0 + 64]
            if d0[g[0]] > best[0]: break
            for k in g:
                a, ab, ac = s.t[k, 0], s.e1[k], s.e2[k]; ap = p - a; d1, d2 = ab @ ap, ac @ ap; bp = ap - ab; d3, d4 = ab @ bp, ac @ bp; cp = ap - ac; d5, d6 = ab @ cp, ac @ cp; vc, vb, va = d1 * d4 - d3 * d2, d5 * d2 - d1 * d6, d3 * d6 - d5 * d4
                if d1 <= 0 and d2 <= 0: q = a
                elif d3 >= 0 and d4 <= d3: q = a + ab
                elif d6 >= 0 and d5 <= d6: q = a + ac
                elif vc <= 0 and d1 >= 0 and d3 <= 0: q = a + ab * d1 / (d1 - d3)
                elif vb <= 0 and d2 >= 0 and d6 <= 0: q = a + ac * d2 / (d2 - d6)
                elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0: q = a + ab + (ac - ab) * (d4 - d3) / ((d4 - d3) + (d5 - d6))
                else: w = 1 / (va + vb + vc); q = a + ab * vb * w + ac * vc * w
                r = float(np.linalg.norm(p - q))
                if r < best[0]: best = (r, q, k)
        from mathutils import Vector
        if best[1] is None or best[0] > dist: return None, None, None, None
        return Vector(best[1]), Vector(s.n[best[2]]), int(s.i[best[2]]), best[0]
