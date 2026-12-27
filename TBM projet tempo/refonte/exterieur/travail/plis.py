"""plis.py : pour les grandes peaux, angle entre facettes voisines (facettes visibles sur la silhouette) et taille des facettes, faces vues du dehors seulement"""
import pickle, numpy as np
from rendu import *
from compo import composantes
F = pickle.load(open(W + "fuite_ferme.pkl", "rb")); k = F["k"].sum(1); C = F["C"]; M = F["M"]; P = F["P"]; G = F["G"]; A = F["A"]; pc = F["pieces"]
def etude(module, noeud, mat, amin=.05):
    i = [j for j, p in enumerate(pc) if p[0] == module and p[1] == noeud and p[2] == "TBM960_" + mat]
    if not i: return
    g = np.flatnonzero(M == i[0]); X = P[g].astype(float); cc, t, n = composantes(X)[:3]; vu = k[g] > 0; ar = np.bincount(cc, A[g]); out = []
    for c in np.argsort(-ar)[:9]:
        if ar[c] < amin: continue
        q = np.flatnonzero((cc == c)); v = q[vu[q]]
        if len(v) < 20: continue
        Y = X[v]; key = np.round(Y.reshape(-1, 3) * 1e5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); T_ = inv.reshape(-1, 3); e = np.sort(np.concatenate([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]), 1); f = np.tile(np.arange(len(v)), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, f = e[o], f[o]; m = (e[1:] == e[:-1]).all(1); a, b = f[:-1][m], f[1:][m]; ga, gb = G[g[v[a]]], G[g[v[b]]]; an = np.degrees(np.arccos(np.clip((ga * gb).sum(1), -1, 1))); L_ = np.linalg.norm(Y.reshape(-1, 3)[np.unique(inv, return_index=True)[1]][e[:-1][m][:, 0]] - Y.reshape(-1, 3)[np.unique(inv, return_index=True)[1]][e[:-1][m][:, 1]], axis=1); w = L_ > .03; d = an[w & (an < 30)]; s = d[d > .3]
        lo, hi = Y.reshape(-1, 3).min(0), Y.reshape(-1, 3).max(0)
        if len(s): print("%-10s %-14s %6d t vus %6d t caches  %6.2f m2 vus | plis entre facettes (aretes > 3 cm) : median %.1f, 90 %% %.1f, max %.1f deg ; %4d aretes > 5 deg | x %.2f %.2f y %.2f %.2f z %.2f %.2f" % (module[:10], mat, len(v), len(q) - len(v), A[g[v]].sum(), np.median(s), np.percentile(s, 90), s.max(), (s > 5).sum(), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
for a in (("FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AV"), ("FUSELAGE", "FUSELAGE_MESH", "FUSELAGE_AR"), ("FUSELAGE", "FUSELAGE_MESH", "EMPENNAGE"), ("FUSELAGE", "QUEUE_DIRECTION_MESH", "EMPENNAGE"), ("FUSELAGE", "QUEUE_PROFONDEUR_G_MESH", "EMPENNAGE"), ("CAPOT", "CAPOT_FIXE", "CAPOT"), ("CAPOT", "PORTE_G_MESH", "CAPOT"), ("AILE_GAUCHE", "AILES_G_MESH", "AILE"), ("AILE_GAUCHE", "AILES_G_MESH", "VOILURE"), ("AILE_GAUCHE", "VOLET_G_MESH", "VOILURE"), ("AILE_GAUCHE", "AILERON_G_MESH", "VOILURE")): etude(*a)
