"""voir.py <sortie.jpg> <vue> [champ] : ancien cadre et ancienne porte (0.7.0, inventaire de la zone coque) avec la coque livree, couleurs unies par piece"""
import json, sys
import numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/outils"]
import croquis as C
d = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/"; Z = np.load(d + "ext_mesh.npz"); L = []
COUL = {"PP_HABILLAGE_CLAIR": (.95, .55, .2), "PP_HABILLAGE_GRIS": (.8, .2, .2), "PP_CADRE": (.25, .25, .3), "PP_CADRE_JOINT": (.1, .1, .1), "PP_SEUIL": (.6, .6, .7), "PP_FERRURES_CADRE": (.9, .8, .2), "PP_GACHES": (.9, .8, .2), "PEAU": (.55, .75, .6)}
for k in Z.files:
    if not k.endswith("|v"): continue
    n = k[:-2]
    if not n.startswith(("PP_", "PEAU", "VITRE_PILOTE_C", "VITRE_PB_C", "VITRE_PB_M")): continue
    V = Z[k]; T = Z[n + "|t"]; c = next((v for p, v in COUL.items() if n.startswith(p)), (.75, .75, .8)); L.append((n, n, V[T], np.zeros((len(T), 3, 2), np.float32), None, np.array((*c, 1), np.float32), False, False, False))
if "coque" in sys.argv:
    M = C.charge(["COCKPIT"], set()); L += [(m[0], m[1], m[2], m[3], None, np.array((.3, .5, .95, 1) if m[0] == "COCKPIT_COQUE" else (.6, .6, .62, 1), np.float32), False, False, m[8]) for m in M if not m[0].startswith("POR_") and not m[6]]
A = [a for a in sys.argv[1:] if a != "coque"]; o, v = (np.array([float(x) for x in q.split(",")]) for q in A[1].split(":")); C.tire(L, o, v, float(A[2]) if len(A) > 2 else .62, 1120, 760, A[0], 14)
