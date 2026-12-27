# leger.py : remplace le lanceur de rayons de rendu.py par un petit trace en numpy (peu de memoire, triangles proches seulement)
import numpy as np
def trace(P, deux, K, L, H):
    """rend I (triangle), u, v, longueur du rayon"""
    K = np.asarray(K, float); o, a, r, tg = K[:3], K[3:6], K[6:9], K[9]; h = np.cross(r, a); d = P - o; z = d @ a; X = (d @ r) / np.maximum(z, 1e-9) / tg; Y = (d @ h) / np.maximum(z, 1e-9) / tg
    sx = (X * H / L + 1) / 2 * L - .5; sy = (1 - Y) / 2 * H - .5; ok = (z > .015).all(1); g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); av = (g * d[:, 0]).sum(1) < 0; ok &= av | deux
    x0, x1, y0, y1 = np.ceil(sx.min(1)), np.floor(sx.max(1)), np.ceil(sy.min(1)), np.floor(sy.max(1)); ok &= (x1 >= 0) & (x0 < L) & (y1 >= 0) & (y0 < H) & (x1 >= x0) & (y1 >= y0); id_ = np.flatnonzero(ok); x0, x1, y0, y1 = (np.clip(v[id_], 0, m).astype(int) for v, m in ((x0, L - 1), (x1, L - 1), (y0, H - 1), (y1, H - 1)))
    ZB = np.full(H * L, np.inf); IB = np.full(H * L, -1, np.int64); UB = np.zeros(H * L); VB = np.zeros(H * L); w, he = x1 - x0 + 1, y1 - y0 + 1; n = w * he; od = np.argsort(n); i = 0
    while i < len(od):
        c = np.cumsum(n[od[i:i + 60000]]); k = max(1, int(np.searchsorted(c, 1500000))); s = od[i:i + k]; i += k; t = np.repeat(s, n[s]); q = np.arange(len(t)) - np.repeat(np.cumsum(n[s]) - n[s], n[s]); px, py = x0[t] + q % w[t], y0[t] + q // w[t]; T = id_[t]
        A, B, C = ((sx[T, j], sy[T, j]) for j in range(3)); den = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1]); den = np.where(np.abs(den) < 1e-12, np.nan, den); b = ((px - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (py - A[1])) / den; e = ((B[0] - A[0]) * (py - A[1]) - (px - A[0]) * (B[1] - A[1])) / den; f = (b >= -1e-6) & (e >= -1e-6) & (b + e <= 1 + 1e-6)
        T, b, e, p = T[f], b[f], e[f], (py * L + px)[f]; iz = (1 - b - e) / z[T, 0] + b / z[T, 1] + e / z[T, 2]; Z = 1 / iz; u, v = b / z[T, 1] * Z, e / z[T, 2] * Z; m = np.argsort(-Z); T, u, v, p, Z = T[m], u[m], v[m], p[m], Z[m]; m = Z < ZB[p]; T, u, v, p, Z = T[m], u[m], v[m], p[m], Z[m]; ZB[p] = Z; IB[p] = T; UB[p] = u; VB[p] = v
        # le dernier ecrit est le plus proche (tri decroissant)
    yy, xx = np.mgrid[0:H, 0:L]; k_ = np.sqrt(1 + ((((xx + .5) / L * 2 - 1) * tg * L / H) ** 2 + ((1 - (yy + .5) / H * 2) * tg) ** 2)); ZB = np.where(IB >= 0, ZB, 0).reshape(H, L) * k_
    return IB.reshape(H, L), UB.reshape(H, L), VB.reshape(H, L), ZB
def pose(rendu, boite=None):
    def lance(self, g, K, L, H, deux=None):
        g = g.copy()
        if boite is not None: g &= self._dans
        ids = np.flatnonzero(g); f = np.array([p["deux"] for p in self.pieces], bool)[self.M[ids]] | bool(deux); I, u, v, Z = trace(self.P[ids], f, K, L, H); return np.where(I >= 0, ids[np.maximum(I, 0)], -1), u, v, Z
    rendu.Scene.lance = lance
