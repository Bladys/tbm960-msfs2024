# -*- coding: utf-8 -*-
"""Vraies cotes du pied de barre gauche, lues sur quatre images de la video (865, 874, 876, 877)."""
import contextlib, io, sys, os
sys.dont_write_bytecode = True
C = "H:/TBM 980/TBM 960/TBM projet tempo/compartiment"; os.chdir(C); sys.path[:0] = [C]
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
import numpy as np
from scipy.optimize import least_squares
E = {   # bords lus (pixels des agrandissements zz) : haut et bas du gros tube blanc
 "tube": {"865d": ([(1275,508),(1300,512.9),(1365.7,522.5),(1437,533),(1497.9,545.7)], [(1240,674.5),(1275,683),(1308.6,691.4)]),
          "874": ([(1626.7,135),(1700,131.7),(1800,128.3)], [(1625,240),(1700,237.7),(1783,234)]),
          "876": ([(1523.3,243.3),(1600,238.3),(1693,232.3)], [(1506.7,342.7),(1600,341),(1653,337.3)]),
          "877": ([(1455,126),(1551.4,112.5),(1651.4,98.2),(1722.9,89.3)], [(1447.9,237.5),(1544.3,233.9),(1651.4,222),(1701,213.6)])},
 "bras": {"865d": ([(1115.7,545.7),(1155,549),(1200,553.5)], [(1140,696),(1180,701),(1225,712)]),
          "874": ([(1500,223),(1530,218.5),(1566.7,213)], [(1500,309),(1540,307.5),(1583,308)]),
          "876": ([(1400,338),(1430,331),(1463,323)], [(1400,428),(1440,424),(1480,417)]),
          "877": ([(1330,255),(1365,245),(1401,232)], [])}}
def droite(P): P = np.array(P, float); c = P.mean(0); u = np.linalg.svd(P - c)[2][0]; return c, u
def silhouettes(p, im):
    """p : x0, y0 a la station 65.5, dx/ds, dy/ds, rayon -> deux droites silhouettes (points) dans l'image d'ecran"""
    s = np.array([62.0, 71.0]); A = np.c_[p[0] + p[2] * (s - 65.5), p[1] + p[3] * (s - 65.5), s]; W = M.vraie(A); q = M.Q[M.nom(im)]; o = q[3:6]; d = W[1] - W[0]; L = np.linalg.norm(d); d = d / L; r = []
    v = W[0] - o; v = v - (v @ d) * d; D = np.linalg.norm(v); v /= D; w = np.cross(d, v); a = np.arcsin(min(.99, p[4] / D))
    for sg in (1, -1):
        n = -np.sin(a) * v + sg * np.cos(a) * w                                              # normale exterieure de la generatrice de contour
        G = np.array([W[0] + p[4] * n + d * t for t in np.linspace(0, L, 25)]); r.append(M.pj(q, G, M.nom(im)))
    return r
def ecart(p, nom, detail=False):
    R = []
    for im, (h, b) in E[nom].items():
        S = silhouettes(p, im); hb = sorted(S, key=lambda g: g[:, 1].mean())
        for g, P in ((hb[0], h), (hb[1], b)):
            if not len(P): continue
            U = M.ecran(im, P); c, u = g.mean(0), None
            for q in U:
                k = np.argmin(np.linalg.norm(g - q, axis=1)); k = min(max(k, 1), len(g) - 2); t = g[k + 1] - g[k - 1]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); R.append((q - g[k]) @ n)
    return np.array(R)
sol = {}
for nom, p0 in (("tube", [20.65, 10.6, .1, 0, .65]), ("bras", [20.95, 10.2, .28, .1, .64])):
    s = least_squares(ecart, p0, args=(nom,), loss="soft_l1", f_scale=1.5, x_scale=[1, 1, .1, .1, .1]); p = s.x; r = ecart(p, nom); J = s.jac; cov = np.linalg.inv(J.T @ J) * (r @ r) / max(1, len(r) - 5); sol[nom] = p
    print(nom, "axe a s 65.5 : x %.2f y %.2f ; pente dx/ds %.3f dy/ds %.3f ; rayon %.3f (+-%.3f) -> diametre %.2f in = %.0f mm ; ecart %.2f px max %.2f" % (*p, np.sqrt(cov[4, 4]), 2 * p[4], 2 * p[4] * 25.4, np.sqrt((r ** 2).mean()), abs(r).max()))
t, b = sol["tube"], sol["bras"]
for s in (64, 65, 65.6, 66, 67, 68, 69, 70):
    a = np.array([t[0] + t[2] * (s - 65.5), t[1] + t[3] * (s - 65.5)]); c = np.array([b[0] + b[2] * (s - 65.5), b[1] + b[3] * (s - 65.5)]); print("s %.1f tube (%.2f, %.2f) bras (%.2f, %.2f) ecart d'axes %.2f ; jour %.2f" % (s, *a, *c, np.linalg.norm(a - c), np.linalg.norm(a - c) - t[4] - b[4]))
P = {"bout vert, bas": {"865d": (1317, 781), "877": (1513, 299), "874": (1686, 292), "876": (1573, 390)},
     "bout vert, sortie du tube": {"865d": (1327, 699), "877": (1512, 243), "874": (1688, 245), "876": (1575, 348)},
     "tige verte, sortie du futs": {"865d": (1179, 540), "877": (1404, 163), "874": (1583, 162), "876": (1482, 272)},
     "coude, bas (entree de bouche)": {"865d": (1229, 630), "877": (1437, 224)},
     "bouche, coin haut": {"865d": (1267, 507), "877": (1447, 127), "874": (1622, 135), "876": (1515, 245)},
     "bouche, coin bas": {"865d": (1236, 673), "877": (1441, 236), "874": (1620, 239), "876": (1504, 342)},
     "goupille, anneau": {"865d": (1213, 761), "877": (1432, 322), "874": (1620, 307), "876": (1508, 409)},
     "goupille, bout du brin": {"865d": (1389, 793), "877": (1561, 297), "874": (1730, 295), "876": (1614, 396)},
     "cordelette, sommet": {"877": (1488, 15)},
     "bras, bord avant du ruban (haut)": {"865d": (1157, 551), "877": (1402, 233), "874": (1595, 228)},}
for n, L in P.items():
    if len(L) < 2: continue
    X, e = M.point(L); print("%-34s x %.2f y %.2f s %.2f" % (n, *X), {k: round(v, 1) for k, v in e.items()})
for im, a, c, n in (("865d", (1162, 545), (1195, 541), "tige verte"), ("865d", (1302, 742), (1339, 748), "bout vert"), ("877", (1501, 271), (1526, 271), "bout vert"), ("874", (1675, 268), (1698, 268), "bout vert"), ("876", (1562, 370), (1587, 370), "bout vert")):
    X = M.point(P["tige verte, sortie du futs" if n == "tige verte" else "bout vert, bas"])[0]; print(n, im, "diametre %.3f in" % M.diametre(im, a, c, X))
np.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/bouche.npy", np.array([t, b]))
