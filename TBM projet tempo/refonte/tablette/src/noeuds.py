# -*- coding: utf-8 -*-
"""Noeuds, boites, matieres d'un modele glTF : python noeuds.py <module> <lod> [filtre]"""
import os, sys, json
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "poste", "outils")]
import numpy as np
from gltf_np import Modele
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "projet", "model")
m = Modele(os.path.join(R, "%s_LOD%s.gltf" % (sys.argv[1], sys.argv[2]))); fil = sys.argv[3].upper() if len(sys.argv) > 3 else ""
W = m.mondes(); B = {}
for nom, cle, mat, X, I in m.morceaux(): B.setdefault(cle[0], []).append((mat.get("name"), len(I), X.min(0), X.max(0)))
for i, n in enumerate(m.N):
    c = "/".join(m.ancetres(i)[::-1])
    if fil and fil not in c.upper(): continue
    print("%3d %s | t %s" % (i, c, np.round(W[i][:3, 3], 4).tolist()), "" if i not in B else "")
    for a in B.get(i, []): print("        %-34s %6d tri  %s .. %s" % (a[0], a[1], np.round(a[2], 3).tolist(), np.round(a[3], 3).tolist()))
print("animations", [(a["name"], [(m.N[c["target"]["node"]]["name"], c["target"]["path"]) for c in a["channels"]][:6]) for a in m.j.get("animations", [])])
