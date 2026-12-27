# -*- coding: utf-8 -*-
"""Chiffres par module et par planche : triangles vus, pieces, ilots, morceaux ; largeur des faces le long des aretes de 42 a 50 degres."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from modules_essai import module
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "travail")
g = np.load(D + "/geo.npz"); P, C, Q, vu, noms = [g[k] for k in ("P", "C", "Q", "vu", "noms")]; I = json.load(open(D + "/inventaire.json", encoding="utf-8")); PI = I["pieces"]
mo = np.array([module(n, I) for n in noms]); at = np.array([PI[n]["props"]["atlas"] for n in noms])
for m in ("FUSELAGE", "EMPENNAGE", "PORTES", "CABINE"):
    print(m, "  ".join("%s:%d/%dp" % (a, int((vu & (mo[Q] == m) & (at[Q] == a)).sum()), int(((mo == m) & (at == a)).sum())) for a in sorted(set(at[mo == m]))))
for m in ("FUSELAGE", "EMPENNAGE", "PORTES", "CABINE"):
    print(m, "vitres :", [(n, PI[n]["vus"]) for n in noms[(mo == m) & (at == "V")]], "\n   lampes :", [(n, PI[n]["vus"]) for n in noms[(mo == m) & (at == "L")]], "\n   immat :", [(n, PI[n]["vus"]) for n in noms[(mo == m) & np.isin(at, list("IJ"))]])
print({k: (v["cle"], v.get("parent")) for k, v in I["noeuds"].items()})
