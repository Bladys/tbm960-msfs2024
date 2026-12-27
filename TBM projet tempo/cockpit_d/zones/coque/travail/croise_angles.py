# -*- coding: utf-8 -*-
"""croise_angles.py : ma coque contre les pieces mobiles de la porte pilote, a 0, 1, 2, 5 degres, a 0,5 et a 1"""
from levre_essai import *
import croise
FIXE = ("PP_CADRE", "PP_HABILLAGE", "PP_SEUIL", "PP_GACHES", "PP_FERRURES_CADRE", "PP_POCHES", "PP_BAGUE_PICOTS", "PP_BOSSAGES", "PP_CORDON", "PP_JOINT_TUBE")
K = croise.coque("b"); K = {k: v for k, v in K.items() if k[0].startswith("COQ_") or "CASQ" in k[0]}; print(sorted({k[0] for k in K}))
D = {n[:-2]: P[n][P[n[:-2] + "|t"]] for n in P.files if n.endswith("|v")}
croise.rapport(K, {n: t for n, t in D.items() if n.startswith(FIXE)}, "pieces fixes de la porte")
for nom, an in (("0", 0), ("1 deg", 1), ("2 deg", 2), ("5 deg", 5), ("0,5", abs(w) / 2), ("1", abs(w))):
    M = F.matrice(A, C, an * np.sign(w)); croise.rapport(K, {n: F.applique(M, t.reshape(-1, 3)).reshape(-1, 3, 3) for n, t in D.items() if not n.startswith(FIXE)}, "porte ouverte a " + nom)
