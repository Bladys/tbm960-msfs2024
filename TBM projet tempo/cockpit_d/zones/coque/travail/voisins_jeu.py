# -*- coding: utf-8 -*-
"""voisins_jeu.py : les autres zones telles que le jeu les recoit (dernier export d'integration ou du socle), sans Blender -> voisins.npz"""
import sys, os, numpy as np; sys.path.insert(0, "../../../socle"); import lu
P = lu.charge(); o = {}; zo = np.array([P.zone(i) for i in range(len(P.noeuds))]); print(P.dossier)
for z in sorted(set(zo[np.unique(P.noeud)])):
    if z == "coque": continue
    T = P.T[zo[P.noeud] == z]; n = np.array(P.noeuds)[P.noeud[zo[P.noeud] == z]]; k, r = np.unique(np.round(P.V[T.ravel()] / 1e-6).astype(np.int64), axis=0, return_inverse=True); z = "g3000" if z == "?" else z; o[z + "|v"] = k * 1e-6 / lu.K; o[z + "|t"] = r.reshape(-1, 3).astype(np.int32); o[z + "|n"] = n; print(z, len(T), len(set(n)))
np.savez_compressed("voisins.neuf.npz", **o); os.replace("voisins.neuf.npz", "voisins.npz")
