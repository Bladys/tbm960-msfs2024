from composantes import composantes
import numpy as np
from scipy.spatial import cKDTree
for t in (None, dict(AMORTISSEUR_PRINCIPAL_D=1.1), dict(TRAIN_PRINCIPAL_D=3.3), dict(TRAIN_PRINCIPAL_D=6.6667)):
    K = composantes("TRAIN_DROIT", t); H = [c for c in K if "FLEXIBLE_FREIN" in c["noeud"]]; A = np.concatenate([c["V"] for c in K if len(c["T"]) > 3]); tr = cKDTree(A); print("==", t, [(len(c["T"])) for c in H])
    for c in H:
        if len(c["T"]) <= 3: print("   ", len(c["T"]), "tri sommets", c["V"].round(4).tolist(), "taille mm", (1e3 * np.ptp(c["V"], axis=0)).round(2).tolist(), "distance au reste %.0f mm" % (1e3 * tr.query(c["V"])[0].min()))
W = composantes("AILE_DROITE"); B = np.concatenate([c["V"] for c in W]); 
c = [c for c in composantes("TRAIN_DROIT") if "FLEXIBLE_FREIN" in c["noeud"] and len(c["T"]) <= 3]
for q in c: print("distance a l'aile droite", (1e3 * cKDTree(B).query(q["V"])[0].min()).round(1), "mm")
K = [c for c in composantes("TRAIN_GAUCHE") if "FLEXIBLE_FREIN" in c["noeud"]]; print("gauche", [(len(c["T"]), c["V"].mean(0).round(3).tolist()) for c in K])
