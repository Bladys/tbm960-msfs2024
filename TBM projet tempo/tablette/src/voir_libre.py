# -*- coding: utf-8 -*-
"""Images de la tablette seule sur fond clair, pour comparer avec celles de l'archive. python voir_libre.py <dossier model> <prefixe> [lod]"""
import sys, os, numpy as np, geo as G, rend as R, vue as V, json, pose as P, fabrique_tablette as FT
from PIL import Image
d, pre = sys.argv[1], sys.argv[2]; lod = int(sys.argv[3]) if len(sys.argv) > 3 else 0; pl = json.load(open(os.path.join(d, "..", "..", sys.argv[4]) if len(sys.argv) > 4 else "place.json")); M, info = P.pose(pl["centre"], pl["cap"], pl["tangage"], pl["contact"], pl["normale"], pl["ligne"]); A, C = info["A"], info["C"]
D = V.Poste(); R.ajoute_tablette(D, d, None, lod, sans=("TAB_LOGEMENT",)); D.lueur = {"TBM960_ECRAN_T": 0.}
def im(o, v, g, f, L=1300, H=860): o, v = np.array(o), np.array(v); X, _ = V.rend(D, (C + A @ o) / .0254, (C + A @ v) / .0254, g, L, H, "tl"); Image.fromarray(X).save("../travail/%s_%s.jpg" % (pre, f), quality=90)
m = A.T @ ((info["J1"] + info["J2"]) / 2 - C); im((-.42, -.60, .10), m * .5, .27, "face"); im((.42, .62, .16), m * .7, .30, "dos"); im(m + np.array([.05, .30, .12]), m, .28, "bras"); im((-.05, .26, .05), (0, .02, 0), .42, "berceau")
