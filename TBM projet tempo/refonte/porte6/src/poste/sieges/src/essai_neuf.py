# -*- coding: utf-8 -*-
"""essai_neuf.py : mailles de cuir de l'assise et du dossier seules : fermeture, triangles, normales, rangs."""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, siege as SG
from mailles import Noeud
for nom, f in (("assise", SG.assise), ("dossier", SG.dossier)):
    t0 = time.time(); c, ts, P, B = f(); n = Noeud(nom); print(nom, "rangs", len(ts), np.round(ts, 1).tolist())
    for p in P: n.panneau(p)
    for b in B: n.bouchon(*b)
    n.fini(); o = n.controle()[0]; print("%.1f s" % (time.time() - t0)); v = n.d["v"]
    for e in o[:60]: print("   ouverte", v[e[0]].round(1), v[e[1]].round(1))
