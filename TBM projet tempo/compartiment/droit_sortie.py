"""Bord de sortie du tube droit : coupe de la vue officielle projetee sur les images."""
from droit_fit import *
p = np.load("droit_fit.npy"); A = anneaux(axe(p, 36), *sect(p), pas=.4)
def bord(A, coupe):
    out = []; K_ = np.array(coupe)
    for j in range(A.shape[1]):
        q = A[:, j]; s = A_S - q[:, 2]; d = np.abs(q[:, 0]) - np.interp(s, K_[:, 1], K_[:, 0]); k = next((i for i in range(1, len(q)) if d[i] > 0 and d[i - 1] <= 0 and s[i] > 17), None)
        if k is None: continue
        t = d[k - 1] / (d[k - 1] - d[k]); out.append(q[k - 1] + (q[k] - q[k - 1]) * t)
    return np.array(out)
def coupe(ds=0.0, dx=0.0):
    C = dep(SOR_D, (U[0] + dx, U[1] + ds)); return [(C[0, 0] + 1.6, C[0, 1] - .7)] + [tuple(v) for v in C] + [(C[-1, 0] - .4, C[-1, 1] + .2), (C[-1, 0] - 1.5, C[-1, 1] + .4), (20.5, C[-1, 1] + .5)]
OB = dict(d2=[(1775.6, 1343), (1721.4, 1447.4), (1775.6, 1535.3)], d4=[(322.3, 1420.3), (255.6, 1527.8), (322.3, 1624.2)], d1=[(2126.6, 1254.6), (2068.5, 1355.1), (2126.6, 1440.6)])
for ds, dx in ((0, 0), (-.5, 0), (-1, 0), (.5, 0), (0, .4), (0, -.4)):
    B = bord(A, coupe(ds, dx)) * [-1, 1, 1]; r = []
    for im in IM:
        P = cam(np.array(Q[im]), B)[0]; k = np.argmin(P[:, 0]); r.append("%s bord gauche modele (%.0f, %.0f) lu %s ; coins %s" % (im, *P[k], OB[im][1], (pres(np.array(OB[im]), np.vstack([P, P[:1]])) / 31).round(2)))
    print(ds, dx, len(B), "\n   " + "\n   ".join(r))
print([tuple(np.round(v, 2).tolist()) for v in coupe()])
