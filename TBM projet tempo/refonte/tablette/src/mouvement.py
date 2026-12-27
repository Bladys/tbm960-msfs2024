# -*- coding: utf-8 -*-
"""Controle du mouvement : la tablette ne traverse ni le support quand elle le quitte, ni la planche, la casquette et le fourreau quand elle se range.
Points semes sur la tablette ; distance signee : un point est DEDANS si un rayon parti de lui touche d'abord l'envers d'une face proche. python mouvement.py"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
import geo as G
SOR = os.path.join(G.ICI, "..", "sortie", "model"); FUS = os.path.join(G.TRAV, "copie", "avion", "projet", "model"); m = G.Modele(os.path.join(SOR, "TBM960_TABLETTE_LOD0.gltf")); rng = np.random.default_rng(0)
def pieces(p):
    t = p / 30.; D = {}
    for nom, cle, mat, X, I in m.morceaux({"TAB_CORPS": t, "TAB_GRIFFES": t, "TAB_PORTE": 0.}): D[m.N[cle[0]]["name"]] = X[I]
    return D
def seme(T, n):
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); k = rng.choice(len(T), n, p=a / a.sum()); u = rng.random((n, 2)); s = u.sum(1) > 1; u[s] = 1 - u[s]; return T[k, 0] + u[:, :1] * (T[k, 1] - T[k, 0]) + u[:, 1:] * (T[k, 2] - T[k, 0]), k
def segments(E, T):
    """aretes E (n,2,3) qui traversent les triangles T (m,3,3) : points de croisement"""
    R = []; q = ((T.min(1) <= E.max((0, 1))) & (T.max(1) >= E.min((0, 1)))).all(1); T = T[q]
    if not len(T): return np.zeros((0, 3))
    q = ((E.min(1) <= T.max((0, 1))) & (E.max(1) >= T.min((0, 1)))).all(1); E = E[q]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; lo, hi = T.min(1), T.max(1)
    for a, b in E:
        q = ((np.minimum(a, b) <= hi) & (np.maximum(a, b) >= lo)).all(1)
        if not q.any(): continue
        d = b - a; h = np.cross(d, e2[q]); det = (e1[q] * h).sum(1); f = 1 / np.where(np.abs(det) < 1e-16, np.inf, det); s = a - T[q, 0]; u = f * (s * h).sum(1); c = np.cross(s, e1[q]); v = f * (c @ d); t = f * (e2[q] * c).sum(1); k = (u > 0) & (v > 0) & (u + v < 1) & (t > 0) & (t < 1) & (np.abs(det) > 1e-16)
        R += [a + d * x for x in t[k]]
    return np.array(R).reshape(-1, 3)
def aretes(T): e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); k = np.unique(np.round(np.sort(e.reshape(len(e), 6), axis=1), 6), axis=0, return_index=True)[1]; return e[k]
np.set_printoptions(precision=3, suppress=True)
R0 = pieces(100); TAB0 = np.concatenate([R0["TAB_CORPS"]]); base = None
print("sur la glace, puis la tablette quitte le support")
for p in () if "planche" in sys.argv else (100, 94, 88, 86, 84, 82, 80, 78, 76, 74, 72, 70, 66, 62, 56, 50.1):
    D = pieces(p); S = np.concatenate([D["TAB_SUPPORT"], D["TAB_GRIFFES"]]); T = D["TAB_CORPS"]; x = segments(aretes(T), S); y = segments(aretes(S), T); z = np.r_[x, y]; d = cKDTree(seme(S, 60000)[0]).query(seme(T, 30000)[0])[0].min() * 1000
    print("  TAB_POS %5.1f : %4d croisements d'aretes%s ; distance la plus courte %.1f mm" % (p, len(z), (" vers %s" % z.mean(0)) if len(z) else "", d))
f = G.Modele(os.path.join(FUS, "TBM960_FUSELAGE_LOD0.gltf")); W = [X[I] for nom, cle, mat, X, I in f.morceaux(None) if "PORTE_PILOTE" not in f.ancetres(cle[0]) and "INVIS" not in mat.get("name", "").upper()]; q = G.Modele(os.path.join(G.MOD, "TBM960_POSTE_LOD0.gltf")); W += [X[I] for nom, cle, mat, X, I in q.morceaux(None) if "PANEL_COLLISION" not in q.ancetres(cle[0]) and not any("MASQUE" in a for a in q.ancetres(cle[0]))]
W = np.concatenate(W); lo, hi = np.array([-.45, .40, -3.12]), np.array([-.10, .56, -2.60]); W = W[((W.min(1) < hi) & (W.max(1) > lo)).all(1)]; LOG = R0["TAB_LOGEMENT"]; print("planche, casquette et cabine autour du logement : %d triangles ; fourreau %d" % (len(W), len(LOG)))
x = np.r_[segments(aretes(LOG), W), segments(aretes(W), LOG)]; print("fourreau contre la planche et la casquette : %d croisements%s" % (len(x), "" if not len(x) else ", bornes %s %s" % (x.min(0), x.max(0))))
for p in (46.9, 35, 25, 15, 8, 3, 0):
    T = pieces(p)["TAB_CORPS"]; E = aretes(T); a = np.r_[segments(E, W), segments(aretes(W), T)]; b = np.r_[segments(E, LOG), segments(aretes(LOG), T)]; X = T.reshape(-1, 3)
    print("  TAB_POS %5.1f : planche %d croisements, fourreau %d%s ; tablette de z %.3f a %.3f, y %.3f a %.3f, x %.3f a %.3f" % (p, len(a), len(b), (" vers %s" % np.r_[a, b].mean(0)) if len(a) + len(b) else "", X[:, 2].min(), X[:, 2].max(), X[:, 1].min(), X[:, 1].max(), X[:, 0].min(), X[:, 0].max()))
