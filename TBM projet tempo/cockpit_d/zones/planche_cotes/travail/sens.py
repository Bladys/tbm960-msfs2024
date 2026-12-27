# -*- coding: utf-8 -*-
"""sens.py : sur l'apercu logiciel, aretes de sens contraire, faces fines et faces nulles, apres fusion des sommets (comme dans Blender)."""
import sys, collections
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"); quoi = sys.argv[1:] or ["PLC_", "PLQ_", "CEN_03"]; sys.argv = ["apercu.py"]
import apercu as Q, construit as K, geo, gtc, numpy as np
K.objet = Q.objet; K.tourne = Q.tourne; gtc.mot = lambda *a, **k: geo.Piece(); K.monte()
for n, ou, V, T, F in Q.SCENE:
    if ou != "BAS" or not n.startswith(tuple(quoi)): continue
    P = np.round(V * 25.4, 3); u, inv = np.unique(P, axis=0, return_inverse=True); t = inv.reshape(-1)[T]; N = np.linalg.norm(np.cross(u[t[:, 1]] - u[t[:, 0]], u[t[:, 2]] - u[t[:, 0]]), axis=1) / 2; bon = N > 1e-5; X = collections.defaultdict(list); L = np.stack([np.linalg.norm(u[t[:, k]] - u[t[:, (k + 1) % 3]], axis=1) for k in range(3)], 1).max(1); fin = bon & (L * L / np.maximum(N * 2, 1e-9) > 40)
    for i in np.nonzero(bon)[0]:
        a, b, c = t[i]
        for e in ((a, b), (b, c), (c, a)): X[e].append(i)
    d = [(e, l) for e, l in X.items() if len(l) > 1]; print("%-16s %5d triangles, nuls %d, fins %d, aretes de meme sens %d" % (n, bon.sum(), (~bon).sum(), fin.sum(), len(d)))
    for e, l in d[:6]: print("     ", np.round(u[e[0]], 2), np.round(u[e[1]], 2))
    if "detail" in quoi:
        for i in np.nonzero(fin)[0][:40]: print("      fine", F[i], [np.round(u[k], 1).tolist() for k in t[i]], "aire", round(float(N[i]), 3), "l/w", round(float(L[i] ** 2 / N[i] / 2)))
