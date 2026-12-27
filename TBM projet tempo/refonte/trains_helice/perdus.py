"""Triangles isoles (pieces de 1 a 3 triangles) : taille, place, distance a la piece voisine la plus proche."""
import sys
from composantes import composantes
import numpy as np
from scipy.spatial import cKDTree
for m, T in (("TRAIN", [None, dict(TRAIN_AVANT=0.)]), ("TRAIN_GAUCHE", [None, dict(AMORTISSEUR_PRINCIPAL_G=1.1), dict(TRAIN_PRINCIPAL_G=6.6667)]), ("TRAIN_DROIT", [None, dict(AMORTISSEUR_PRINCIPAL_D=1.1), dict(TRAIN_PRINCIPAL_D=6.6667)]), ("HELICE", [None]), ("CALES_AVANT", [None]), ("TABLETTE", [None])):
    for t in T:
        K = [c for c in composantes(m, t) if "ETIQ" not in c["mat"]]; P = [c for c in K if len(c["T"]) <= 3]; G = [c for c in K if len(c["T"]) > 3]; X = np.concatenate([c["V"] for c in G]); tr = cKDTree(X); R = []
        for c in P: d = tr.query(c["V"])[0]; R.append((float(d.max()), float(d.min()), len(c["T"]), c["noeud"], (1e3 * np.ptp(c["V"], axis=0)).round(1).tolist(), c["V"].mean(0).round(3).tolist(), c["mat"][7:]))
        R.sort(key=lambda r: -max(r[4])); print("==", m, t, "pieces de 1 a 3 triangles :", len(P))
        for r in R[:5]: print("   ecart max %.0f min %.1f mm, %d tri, %s taille %s centre %s %s" % (1e3 * r[0], 1e3 * r[1], *r[2:]))
