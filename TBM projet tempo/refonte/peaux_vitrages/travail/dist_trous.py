import sys, os, numpy as np
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
import cotes_fuselage as F, surface_fuselage as S, surface_lisse as SL, tolerie as T, importlib, math
k = T.Carte(35); st = np.linspace(0, math.radians(74), 160); P = k.de_theta(np.stack([st, S.a_couture(st)], 1)); q, c = F.trou("pare_brise_g"); c = k.de_theta(np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1)); d = T.distance(P, c); print("couture - trou du pare-brise : min %.2f in a theta %.1f ; " % (d.min(), np.degrees(st[d.argmin()])), " ".join("%d:%.2f" % (np.degrees(st[i]), d[i]) for i in range(0, 160, 12))); print("points du trou", len(c), "pas median %.2f max %.2f" % (np.median(np.linalg.norm(np.diff(c, axis=0), axis=1)), np.linalg.norm(np.diff(c, axis=0), axis=1).max()))
H = {}
for n in F.NOMS:
    if n in ("F3", "R2", "vitre_pilote"): continue
    q, c = F.trou(n); H[n] = np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1); print("%-14s %3d points" % (n, len(c)), end=" ")
print()
for f in sorted(os.listdir(SF)):
    if f.startswith("trous_fus_") and f.endswith(".py"):
        try:
            for d_ in importlib.import_module(f[:-3]).TROUS: kk = T.Carte(d_["theta0"]); C = np.asarray(d_["contour"], float); t = T.tour(kk.theta(C[:, 0], C[:, 1])); H[d_["nom"]] = np.stack([t, C[:, 1]], 1); print("%-26s %3d points theta %6.1f..%6.1f a %7.1f..%7.1f  taille %.2f x %.2f  (%s)" % (d_["nom"], len(C), np.degrees(t.min()), np.degrees(t.max()), C[:, 1].min(), C[:, 1].max(), np.ptp(C[:, 0]), np.ptp(C[:, 1]), f))
        except Exception as x: print(f, repr(x))
N = list(H); print("distances entre ouvertures sous 4 in :")
for i, a in enumerate(N):
    for b in N[i + 1:]:
        A, B = H[a], H[b]
        if np.sign(A[:, 0].mean()) != np.sign(B[:, 0].mean()) and abs(A[:, 0]).min() > .5 and abs(A[:, 0]).max() < 2.7: continue
        kk = T.Carte(float(np.degrees(A[:, 0].mean()))); p, q_ = kk.de_theta(A), kk.de_theta(B)
        if q_[:, 1].min() > p[:, 1].max() + 4 or q_[:, 1].max() < p[:, 1].min() - 4: continue
        d = T.distance(q_, p).min()
        if d < 4: print("  %-24s %-24s %.2f" % (a, b, d))
