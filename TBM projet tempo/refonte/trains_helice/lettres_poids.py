# -*- coding: utf-8 -*-
"""poids des lettres en relief des pneus et des jantes (morceaux separes, colles sur la roue), niveau 0"""
import sys, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src"); from gltf_np import Modele
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
P = T + "cockpit_d/integration/projet/"
for mod, noeud in (("TRAIN", "ROUE_DETAIL"), ("TRAIN_GAUCHE", "ROUE_G_MESH")):
    d = Modele(P + "model/TBM960_%s_LOD0.gltf" % mod)
    for no in d.N:
        if no.get("name") != noeud or "mesh" not in no: continue
        for p in d.j["meshes"][no["mesh"]]["primitives"]:
            I = np.asarray(d.lit(p["indices"])).astype(int).reshape(-1, 3); X = np.asarray(d.lit(p["attributes"]["POSITION"])).astype(float); _, w = np.unique(np.round(X * 1e5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); J = w[I]; n = w.max() + 1
            e = np.r_[J[:, :2], J[:, 1:]]; k, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False); q = c[J[:, 0]]; B = X[I].reshape(-1, 9)
            nb = np.bincount(q, minlength=k); mn = np.full((k, 3), 1e9); mx = -mn; np.minimum.at(mn, q, X[I].min(1)); np.maximum.at(mx, q, X[I].max(1)); ce = .5 * (mn + mx); t = (mx - mn).max(1); axe = int(np.argmin([np.ptp(X[:, a]) for a in range(3)])); o = [a for a in range(3) if a != axe]; r = np.linalg.norm(ce[:, o], axis=1); R = np.linalg.norm(X[:, o], axis=1).max()
            print("== %s %s : %d triangles, %d morceaux, rayon exterieur %.3f m, axe %d" % (mod, noeud, len(I), k, R, axe)); 
            for nom, g in (("petits morceaux (< 60 mm) sur le flanc du pneu", (t < .06) & (r > .58 * R)), ("petits morceaux (< 60 mm) sur la jante", (t < .06) & (r <= .58 * R)), ("grands morceaux", t >= .06)): print("   %-48s %4d morceaux %6d triangles" % (nom, g.sum(), nb[g].sum()))
            for a, b in ((0, .006), (.006, .012), (.012, .02), (.02, .06)):
                for nom, z in (("jante", r <= .58 * R), ("pneu", r > .58 * R)): g = z & (t >= a) & (t < b); print("      %-6s taille %2d a %2d mm : %4d morceaux, %5d triangles, %.0f en moyenne" % (nom, a * 1e3, b * 1e3, g.sum(), nb[g].sum(), nb[g].mean() if g.any() else 0))
