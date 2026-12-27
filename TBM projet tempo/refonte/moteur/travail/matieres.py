# -*- coding: utf-8 -*-
"""Valeurs actuelles de nos matieres : couleur (sRGB), rugosite, metal, moyennees sur les faces de chaque fini du code."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import pickle
Z = pickle.load(open(TR + "rattache.pkl", "rb")); G = pickle.load(open(TR + "sources.pkl", "rb")); fin = np.array(sum([list(G[n]["fin"]) for n in Z["nom"]], []), object); L = charge_pbr(["MOTEUR"], {}); vu = {}; D = {}
for s in L:
    j = vu.get(s["noeud"], 0); vu[s["noeud"]] = j + 1; r = Z["r"][s["noeud"]][j]
    if not s["alb"] or not s["orm"]: continue
    uv = s["UV"].mean(1); a, o = tex(s["alb"], uv), tex(s["orm"], uv); ar = r["aire"]
    for i in np.nonzero(r["src"] >= 0)[0]: q = D.setdefault(fin[r["src"][i]], [0, 0, 0]); q[0] += ar[i]; q[1] = q[1] + ar[i] * lin(a[i][:3]); q[2] = q[2] + ar[i] * o[i][1:3]
E = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
for f, (a, c, o) in sorted(D.items(), key=lambda e: -e[1][0])[:46]: print("%-24s aire %7.0f in2  couleur %s  rugosite %.2f  metal %.2f" % (f, a / IN ** 2 if a < 100 else a, tuple(int(round(float(v) * 255)) for v in E(np.asarray(c) / a)), o[0] / a, o[1] / a))
