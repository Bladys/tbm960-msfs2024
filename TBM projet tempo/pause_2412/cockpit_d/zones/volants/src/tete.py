# -*- coding: utf-8 -*-
"""Tete de corne : champ de distance sur une grille alignee sur la platine CHECK (u dehors, v haut, h pilote). Le tube cale donne le contour et le cote nez ; le dessus cote pilote suit une hauteur H(u, v)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from peau import *
from scipy.ndimage import distance_transform_edt, gaussian_filter
PAS = .8; U0, U1, V0_, V1, H0, H1 = -62., 66., -84., 40., -72., 62.
gu, gv, gh = np.arange(U0, U1, PAS), np.arange(V0_, V1, PAS), np.arange(H0, H1, PAS)
def monde(q): return c0 + q[..., 0:1] * e1 + q[..., 1:2] * e2 + q[..., 2:3] * n0
def occupation():
    """vrai si le point est dans une section du tube (t de 8 a 15)"""
    tt = np.r_[np.arange(7.6, 14, .02), 15 - np.cos(np.linspace(0, np.pi / 2, 70))]; e = 1e-3; Ce = FV.surf(C, R, ex, tt, np.array([0., np.pi / 2, np.pi, 1.5 * np.pi])); ax = (Ce[:, 0] + Ce[:, 2]) / 2; E1 = Ce[:, 0] - Ce[:, 2]; E1 /= np.linalg.norm(E1, axis=1)[:, None]; N_ = Ce[:, 1] - Ce[:, 3]; N_ -= (N_ * E1).sum(1)[:, None] * E1; N_ /= np.linalg.norm(N_, axis=1)[:, None]; D = np.cross(E1, N_)
    from scipy.interpolate import CubicSpline
    ti = np.minimum(tt, TF); Cx = np.c_[CubicSpline(FV.T0, C[:, 0], bc_type=((2, 0.), (2, 0.)))(ti), FV.interp(C[:, 1:])(ti)]; r = np.exp(FV.interp(np.log(R))(ti)); n = CubicSpline(FV.T0, ex)(ti); f = np.where(tt > TF - 1, np.sqrt(np.clip(1 - (tt - TF + 1) ** 2, 0, 1)), 1.)
    O = np.zeros((len(gu), len(gv), len(gh)), bool); Mx = np.stack([e1, e2, n0], 1)          # monde -> uvh : (P - c0) @ Mx
    for i in range(len(tt) - 1):
        ce = (Cx[i] - c0) @ Mx; a, b, d = E1[i] @ Mx, N_[i] @ Mx, D[i] @ Mx; dt = np.linalg.norm(Cx[min(i + 1, len(tt) - 1)] - Cx[i]) if tt[i] < 14 else .35; w = max(dt, .3) * .5 + PAS * .75; rm = r[i].max() * f[i] * 1.25 + 2
        lo = [np.searchsorted(g, c - rm) for g, c in zip((gu, gv, gh), ce)]; hi = [np.searchsorted(g, c + rm) for g, c in zip((gu, gv, gh), ce)]; X, Y, Z_ = np.meshgrid(gu[lo[0]:hi[0]] - ce[0], gv[lo[1]:hi[1]] - ce[1], gh[lo[2]:hi[2]] - ce[2], indexing="ij")
        p = X * d[0] + Y * d[1] + Z_ * d[2]; s = np.abs(p) < w; x, y = X[s] * a[0] + Y[s] * a[1] + Z_[s] * a[2], X[s] * b[0] + Y[s] * b[1] + Z_[s] * b[2]; rx = np.where(x >= 0, r[i, 0], r[i, 1]) * f[i]; ry = np.where(y >= 0, r[i, 2], r[i, 3]) * f[i]; ins = (np.abs(x) / rx) ** n[i] + (np.abs(y) / ry) ** n[i] < 1; sub = O[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]; k = np.zeros(s.shape, bool); k[s] = ins; sub |= k
    return O
if __name__ == "__main__":
    import time; t0 = time.time(); O = occupation(); print("occupation %.1f s, volume %.0f cm3" % (time.time() - t0, O.sum() * PAS ** 3 / 1000)); np.savez_compressed(V + "travail/occ.npz", O=np.packbits(O), forme=O.shape)
    c = O.any(2); print("contour u %.1f..%.1f v %.1f..%.1f" % (gu[c.any(1)][0], gu[c.any(1)][-1], gv[c.any(0)][0], gv[c.any(0)][-1]))
