"""Ecart entre la surface du fuselage et, d'une part la section arriere du capot (a = -73,15), d'autre part la peau du ventre autour du puits du train avant (peau_ventre.py). Ecrit raccord.npz."""
import os, sys; from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"]
import numpy as np, surface_fuselage as S, peau_ventre as V, pieces_capot as C
lis = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
T = np.radians(np.arange(0, 181.0)); A = np.arange(-122.0, -72.99, .5)
def polaire(P):
    """R(theta) d'une demi-section donnee par ses points (x >= 0)."""
    t = np.arctan2(np.abs(P[:, 0]), P[:, 1] - S.Y0); r = np.hypot(P[:, 0], P[:, 1] - S.Y0); o = np.argsort(t); return np.interp(T, t[o], r[o])
P = np.array(C.section(-3.85 + 73.15, 1600)); P = P[P[:, 0] >= -1e-6]; R0 = polaire(P); D0 = R0 - S.rayon(T, np.full(len(T), -73.15), True)
D = np.zeros((len(T), len(A))); X = np.linspace(0, 24, 700)
for j, a in enumerate(A):
    ref = S.rayon(T, np.full(len(T), a), True); Q = np.c_[X, [V.y_peau(x, max(a, -119.0)) for x in X]]; t = np.arctan2(Q[:, 0], Q[:, 1] - S.Y0); r = np.hypot(Q[:, 0], Q[:, 1] - S.Y0); o = np.argsort(t); bas = np.interp(T, t[o], r[o]) - ref
    x = ref * np.sin(T); b = np.where(T > np.radians(100), 1 - lis(x, 13.8, 20.0), 0.0); w1 = 1 - lis(-a, 92.6, 119.0); w0 = 1 - lis(-a, 73.15, 97.0); D[:, j] = b * bas * w1 + (1 - b) * D0 * w0
k = np.arange(-24, 25) * .5; g = np.exp(-.5 * (k / 4.0) ** 2); g /= g.sum(); L = np.stack([np.convolve(np.r_[np.full(24, d[0]), d, np.full(24, d[-1])], g, "valid") for d in D]); f = lis(-A, 91.9, 96.0); D = D * (1 - f) + L * f      # derriere le puits : profil adouci
np.savez(os.path.join(ICI, "raccord.npz"), th=T, a=A, D=D); S._C = None
print("ecart au capot : avant max %.3f po, apres max %.4f po" % (np.abs(D0).max(), np.abs(R0 - S.rayon(T, np.full(len(T), -73.15))).max()))
for a in (-75.0, -80, -87.3, -91.8, -96, -105, -118):
    print("%7.1f" % a, " ".join("%+.3f" % (S.ventre(x, a)[1] - V.y_peau(x, a)) for x in (0, 4, 7, 10, 13, 16, 20)))
