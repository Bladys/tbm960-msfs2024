"""fente.py : profil de la fente de volet vue de dessous (volets rentres) : rayons verticaux montants"""
from rendu import *
S = Scene(["AILE_GAUCHE"], {}, livree="RAYSTUDIO_N530VX", q=512); P = S.P; no = [(p["noeud"], p["mat"].replace("TBM960_", "")) for p in S.pieces]; ok = S.C == 0
B = P[..., [0, 2]]; mi, ma = B.min(1), B.max(1)
def bas(x, z):
    g = np.flatnonzero(ok & (mi[:, 0] <= x) & (ma[:, 0] >= x) & (mi[:, 1] <= z) & (ma[:, 1] >= z)); a, b, c = P[g, 0], P[g, 1], P[g, 2]
    d = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2]); d = np.where(np.abs(d) < 1e-15, 1e-15, d); u = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (z - a[:, 2])) / d; v = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (x - a[:, 0]) * (b[:, 2] - a[:, 2])) / d; k = (u >= 0) & (v >= 0) & (u + v <= 1)
    if not k.any(): return None
    y = a[k, 1] + u[k] * (b[k, 1] - a[k, 1]) + v[k] * (c[k, 1] - a[k, 1]); i = y.argmin(); return y[i], g[k][i]
for x in (1.0, 1.5, 2.0, 2.6, 3.3, 4.0, 4.8):
    arm = lambda z: 1.0986 - z; li = 5.6047 - .0550 * x if x < 2.85 else 5.5930 - .0505 * x; lf = 5.6864 - .0596 * x if x < 2.85 else 5.6638 - .0570 * x; prev = None; print("x %.2f  reel : levre %.3f, volet %.3f, fente %.0f mm" % (x, li, lf, 1000 * (lf - li)))
    for a in np.arange(li - .06, lf + .06, .004):
        r = bas(x, 1.0986 - a); k = (None if r is None else no[S.M[r[1]]]); y = None if r is None else round(r[0], 3)
        if prev is None or k != prev[0] or (y is not None and prev[1] is not None and abs(y - prev[1]) > .006): print("     bras %.3f  y %s  %s" % (a, y, k))
        prev = (k, y)
