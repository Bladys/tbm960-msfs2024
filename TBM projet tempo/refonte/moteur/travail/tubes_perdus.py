# -*- coding: utf-8 -*-
"""Quels tubes balayes par les scripts source manquent dans l'inventaire (numeros sautes) ? Leur fonction, leur ligne, leur taille."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
import sources as S, numpy as np, collections, io, contextlib
JOURNAL = {}; _m = S.marque_tube
def m(p, **k): q = _m(p, **k); t = q.tubes[0]; JOURNAL[t["no"]] = t; return q
S.marque_tube = m
D, E = S.tout()
VUS = {t["no"]: n for n, p in D.items() for t in getattr(p, "tubes", [])}
print("balayes", len(JOURNAL), "dans une piece", len(VUS), "non rejouees", E)
R = [n for n in sorted(JOURNAL) if n not in VUS]; print("perdus", R)
for n in R: t = JOURNAL[n]; L = np.linalg.norm(np.diff(t["P"], axis=0), axis=1).sum(); print(n, t["qui"][:2], "r %.3f cotes %d L %.1f fin %s" % (t["r"].max(), t["n"], L, t["fin"]))
c = collections.Counter(VUS.values()); print({k: v for k, v in c.items()})
