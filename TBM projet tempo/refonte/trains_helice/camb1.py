from composantes import composantes
from outils_rendu import *
from gltf_np import Modele
P = "H:/TBM 980/TBM 960/TBM projet tempo/avion/paquet/PackageSources/SimObjects/Airplanes/"
for t in (0., .95, 1.10, 1.667):
    K = composantes("TRAIN_GAUCHE", dict(AMORTISSEUR_PRINCIPAL_G=t)) if t is not None else composantes("TRAIN_GAUCHE")
    r = [c for c in K if c["noeud"].startswith("ROUE_G")]; v = np.concatenate([c["V"] for c in r]); print("t", t, "roue", v.min(0).round(4), v.max(0).round(4))
    if t == 1.10:
        for c in K:
            if c["noeud"].startswith(("COMPAS_H", "COMPAS_B")) and np.ptp(c["V"][:, 0]) > .03: print(c["noeud"], len(c["T"]), c["V"].min(0).round(4), c["V"].max(0).round(4))
