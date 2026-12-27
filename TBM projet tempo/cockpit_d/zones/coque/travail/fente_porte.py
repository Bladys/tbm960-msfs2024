# -*- coding: utf-8 -*-
"""fente_porte.py : largeur de la fente entre la garniture de porte fermee et ce qui lui fait face, le long du montant avant ; saillie des gaches ; mesures de la plaque et de la fente de l'aerateur"""
import numpy as np, sys; sys.dont_write_bytecode = True
from scipy.spatial import cKDTree
P = np.load("porte_coin.npz"); tri = lambda n: P[n + "|v"][P[n + "|t"]]
def pts(T, pas=.12):
    o = [T.reshape(-1, 3)]
    for t in T:
        l = max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])); n = min(int(l / pas) + 1, 60)
        if n > 1: i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); g = i + j <= n; a, b = i[g] / n, j[g] / n; o.append(t[0] + np.outer(a, t[1] - t[0]) + np.outer(b, t[2] - t[0]))
    return np.concatenate(o)
G = pts(tri("PP_GARNITURE_HAUT")); H = pts(tri("PP_HABILLAGE_CLAIR")); C = cKDTree(G)
g = (H[:, 2] > -136) & (H[:, 1] > 10); H = H[g]; d, i = C.query(H)
for y in np.arange(11, 29, 1.):
    m = np.abs(H[:, 1] - y) < .35; m &= H[:, 2] > -136
    if m.any(): k = np.flatnonzero(m)[d[m].argmin()]; print("y %.0f : fente garniture / habillage %.1f mm  en (%.2f %.2f %.2f)" % (y, d[k] * 25.4, *H[k]))
A = pts(tri("PP_GACHES"), .05); t = cKDTree(G); da, _ = t.query(A); print("gaches : boite", A.min(0).round(2), A.max(0).round(2), "distance mini a la garniture %.1f mm" % (da.min() * 25.4))
from noyau import sad
S = sad(A); hs = sad(H); ks = cKDTree(hs[:, :2] * [1, 1])
for nom, m in (("basse", A[:, 1] < 21), ("haute", A[:, 1] >= 21)):
    if m.any(): print(nom, "bout vers la cabine : profondeur sous la peau %.2f po, en" % -S[m, 2].min(), A[m][S[m, 2].argmin()].round(2), "; crete de l'habillage voisin %.2f po" % -hs[ks.query_ball_point(S[m][S[m, 2].argmin(), :2], 1.5), 2].min())
for n in ("PP_BORDS_EMBRASURE", "PP_VOYANTS", "PP_PENE_AV", "PP_PENE_HAUT", "PP_JOINT_GLACE", "PP_PLACARD"): v = P[n + "|v"]; print(n, v.min(0).round(2), v.max(0).round(2))
