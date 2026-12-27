"""Le cote droit est-il le miroir du gauche ? distance de chaque sommet droit (x change de signe) au plus proche sommet gauche, par piece."""
from composantes import composantes
import numpy as np
from scipy.spatial import cKDTree
def compare(g, d, filtre=lambda c: True):
    G = [c for c in composantes(g) if filtre(c)]; D = [c for c in composantes(d) if filtre(c)]; t = cKDTree(np.concatenate([c["V"] for c in G])); n = sum(len(c["T"]) for c in D); print("==", g, sum(len(c["T"]) for c in G), "/", d, n, "triangles ;", len(G), "/", len(D), "pieces"); R = []
    for c in D: e = t.query(c["V"] * (-1, 1, 1))[0].max(); R.append((e, len(c["T"]), c["noeud"], c["V"].mean(0).round(3).tolist()))
    R.sort(key=lambda r: -r[0]); k = [r for r in R if r[0] > 2e-4]; print("   pieces decalees de plus de 0,2 mm :", len(k), "soit", sum(r[1] for r in k), "triangles")
    for r in k[:14]: print("   %7.2f mm  %5d tri  %s  %s" % (1e3 * r[0], r[1], r[2], r[3]))
compare("TRAIN_GAUCHE", "TRAIN_DROIT"); compare("AILE_GAUCHE", "AILE_DROITE", lambda c: c["mat"].endswith("TRAIN_PRINCIPAL"))
