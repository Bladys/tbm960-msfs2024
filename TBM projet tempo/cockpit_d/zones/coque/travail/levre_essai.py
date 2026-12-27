# -*- coding: utf-8 -*-
"""levre_essai.py : une levre de porte virtuelle (epaisseur ep, a jeu po de l'arete) posee devant la bande : passe-t-elle quand la porte s'ouvre ? Ecart signe a l'habillage et aux gaches, par hauteur"""
import sys, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage")
import porte, cotes_fuselage as F
from porte import peau, sad, B_PP
from scipy.spatial import cKDTree
L = porte.Levre(); P = np.load("porte_coin.npz"); A, C, w = F.AXES["PORTE_PILOTE"]; IN = 1 / 25.4
def pts(T, pas=.08):
    o = []
    for t in T:
        l = max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])); n = min(int(l / pas) + 1, 80); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); g = i + j <= n; a, b = i[g] / n, j[g] / n; o.append(t[0] + np.outer(a, t[1] - t[0]) + np.outer(b, t[2] - t[0]))
    return np.concatenate(o)
def nuage(n): T = P[n + "|v"][P[n + "|t"]]; T = T[(T[:, :, 1].max(1) > 15) & (T[:, :, 2].min(1) > -145) & (T[:, :, 2].max(1) < -110) | (T[:, :, 1].min(1) > 15) & (T[:, :, 2].max(1) > -135)]; return pts(T)
def arete(U): X = peau(*B_PP(U, 0).T, 0); q, t = L.coque(X, porte.RANG_ARETE, porte.S_ARETE); return q, t
def loc(q):      # (s,a,d) -> e, d dans la section du contour
    k = L.place(peau(q[:, 0], q[:, 1], 0)); i = np.floor(k).astype(int) % L.n; f = (k % 1)[:, None]; j = (i + 1) % L.n; c = L.c[i] * (1 - f) + L.c[j] * f; o = L.o[i] * (1 - f) + L.o[j] * f; return i, ((q[:, :2] - c) * o).sum(1) / (o ** 2).sum(1), q[:, 2]
if __name__ == "__main__":
    U = np.linspace(.17, 1.0, 84); q, t = arete(U); i, e, d = loc(q); y = peau(*q.T)[:, 1]; H = [cKDTree(nuage(n)) for n in ("PP_HABILLAGE_CLAIR", "PP_GACHES")]; ob = [q[:, :2] * 0]
    k = np.arange(len(U)); O = L.o[i]; C0 = L.c[i]; ep, jeu = 3.5 * IN, 2.5 * IN; Q = []
    for de in np.arange(0, .62, .06):
        for z in (0, .5, 1):
            ez = e - jeu - de; Q.append(peau(*np.c_[C0 + O * ez[:, None], d + ep * z + np.maximum(0, 0)].T))
    Q = np.stack(Q, 1)      # (U, points, 3)
    N = peau(*q.T) - 0; print("  y    e_arete  d_arete | ecart mm a l'habillage a 0 .5 1 2 3 5 deg (arriere de la levre, jusqu'a 4 mm de l'arete) | gaches | recul e, montee d a 1 deg")
    for a in range(0, len(U), 4):
        r, g = [], []
        for an in (0, .5, 1, 2, 3, 5):
            M = F.matrice(A, C, an * np.sign(w)); R = F.applique(M, Q[a]); r.append(H[0].query(R)[0].min() * 25.4); g.append(H[1].query(R)[0].min() * 25.4)
            if an == 1: _, e1, d1 = loc(sad(R[:1])); de, dd = (e1[0] - e[a] + jeu) * 25.4, (d1[0] - d[a]) * 25.4
        print("%5.1f %6.2f %6.2f |" % (y[a], e[a], d[a]), " ".join("%5.1f" % v for v in r), "|", " ".join("%5.1f" % v for v in g), "| %5.1f %5.1f" % (de, dd))
