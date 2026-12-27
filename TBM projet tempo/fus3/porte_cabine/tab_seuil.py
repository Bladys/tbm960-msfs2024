import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np, cotes_fuselage as F, surface_fuselage as S, tolerie as T
np.set_printoptions(precision=2, suppress=True)
K, C = F.contour("cabine"); C = T.au_long(C, np.linspace(0, T.longueur(C)[-1], 2400)[:-1]); W = T._dehors(C); W /= np.linalg.norm(W, axis=1)[:, None]; P = K.point(C); m = (W[:, 0] < -.99) & (P[:, 1] < -17); C, W, P = C[m], W[m], P[m]; o = np.argsort(P[:, 2]); C, W, P = C[o], W[o], P[o]
i, j = np.argmin(abs(P[:, 2] + 233)), np.argmin(abs(P[:, 2] + 203)); u = (C[j] - C[i]) / (C[j, 1] - C[i, 1]); w = W[(i + j) // 2]; print("ligne", C[i], u, w)
bas = lambda a, e, d: K.point(C[i] + (np.atleast_1d(a) - C[i, 1])[:, None] * u + e * w, np.full(len(np.atleast_1d(a)), float(d)))
A = np.array([-239.5, -236.4, -232.8, -227, -221.7, -218.6, -215, -211, -207.7, -205, -201, -199, -196.5])
bo = bas(A, 0, 0); ex = bas(A, -.68, -1.5); L0 = bas(A, -.20, -.72); xi = F.X_PLANCHER(A) + .04; yi = np.interp(A, [-236.4, -229, -221.8, -215.7, -208.5, -200, -196.5], [-16.80, -16.65, -16.45, -16.15, -15.90, -15.72, -15.70])
print("A =", A.tolist()); print("bord x", bo[:, 0].round(2).tolist()); print("bord y", bo[:, 1].round(2).tolist()); print("ext x", ex[:, 0].round(2).tolist()); print("ext y", ex[:, 1].round(2).tolist()); print("int x", xi.round(2).tolist()); print("int y", yi.round(2).tolist())
l = np.hypot(ex[:, 0] - xi, ex[:, 1] - yi); print("largeur", l.round(2)); print("pente", np.degrees(np.arctan2(yi - ex[:, 1], ex[:, 0] - xi)).round(0)); print("L0", L0[:, :2].round(2).tolist())
# galets : pivots, bras, hauteur au-dessus de la tole
PV0, PV1 = np.array([21.82, -16.58, -207.7]), np.array([18.48, -16.62, -232.8])
for a in (-207.7, -221.7, -232.8):
    for dy in (0, -.35):
        p = (PV0 + (a - PV0[2]) / (PV1[2] - PV0[2]) * (PV1 - PV0))[:2] + (0, dy); E = np.array([np.interp(a, A, ex[:, k]) for k in (0, 1)]); I = np.array([np.interp(a, A, xi), np.interp(a, A, yi)]); t = (I - E) / np.linalg.norm(I - E); n = np.array([t[1], -t[0]]) if t[0] < 0 else 0; n = n if n[1] > 0 else -n
        for R_, h in ((2.045, .55), (2.216, .60)):
            q = E + h * n - p; b = q @ t; c = q @ q - R_ ** 2; s = -b + np.sqrt(b * b - c); g = E + h * n + s * t; print(a, "dy", dy, "bras", R_, "h", h, "-> galet", g.round(2), "a", s.round(2), "du bord ext sur", np.linalg.norm(I - E).round(2), "angle", np.degrees(np.arctan2(g[1] - p[1], p[0] - g[0])).round(0))
