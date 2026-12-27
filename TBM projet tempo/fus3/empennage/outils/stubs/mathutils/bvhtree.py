import numpy as np
from mathutils import Vector
class BVHTree:
    @classmethod
    def FromPolygons(c, v, f, **k):
        o = c(); V = np.array([np.asarray(p, float) for p in v]); T = [(g[0], g[i], g[i + 1]) for g in f for i in range(1, len(g) - 1)]; T = np.array(T); o.A = V[T[:, 0]]; o.E1 = V[T[:, 1]] - o.A; o.E2 = V[T[:, 2]] - o.A; o.N = np.cross(o.E1, o.E2); o.N /= np.maximum(np.linalg.norm(o.N, axis=1), 1e-15)[:, None]; return o
    def ray_cast(s, o, d, dist=1e9):
        o = np.asarray(o, float); d = np.asarray(d, float); d = d / np.linalg.norm(d); p = np.cross(d, s.E2); det = (s.E1 * p).sum(1); ok = np.abs(det) > 1e-14; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); t = o - s.A; u = (t * p).sum(1) * inv; q = np.cross(t, s.E1); v = (q @ d) * inv; w = (s.E2 * q).sum(1) * inv; m = ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (w > 1e-9)
        if not m.any(): return None, None, None, None
        i = np.nonzero(m)[0][np.argmin(w[m])]; return Vector(o + d * w[i]), Vector(s.N[i]), int(i), float(w[i])
