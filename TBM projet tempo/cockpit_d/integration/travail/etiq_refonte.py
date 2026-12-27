"""Inscriptions tournees vers l'interieur dans les quatre modeles coupes et dans la 0.7.0 : morceaux regroupes par lieu (pouces H)."""
import sys, os
import numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle", "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/outils"]
import gltf_ecrit, morceaux as MO, cabine as CA
B = "H:/TBM 980/TBM 960/TBM projet tempo/"
for ou, mod, noeud in ((B + "refonte/avion/projet/model/", "TBM960_PORTES", "PORTES_MESH"), (B + "refonte/avion/projet/model/", "TBM960_FUSELAGE", "FUSELAGE_MESH"), (B + "refonte/avion/projet/model/", "TBM960_CABINE", "CABINE_MESH"), (B + "avion/projet/model/", "TBM960_FUSELAGE", "FUSELAGE_MESH")):
    X, T = MO.piece(ou + mod + "_LOD0.gltf", noeud, "TBM960_ETIQUETTES"); g = CA.dedans(X, T); T = T[g]; print("==", ou.split("/")[-4], mod, noeud, "inscriptions vues du dedans devant la jonction :", len(T))
    if not len(T): continue
    c = X[T].mean(1); k = np.round(c / 6).astype(int); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.reshape(-1)
    for i in np.argsort(-np.bincount(inv))[:60]:
        z = inv == i; V = X[T[z]].reshape(-1, 3)
        if "PORTES" in noeud or V[:, 0].max() > 16: print("   %4d tri  x %.1f %.1f  y %.1f %.1f  a %.1f %.1f" % (z.sum(), V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
