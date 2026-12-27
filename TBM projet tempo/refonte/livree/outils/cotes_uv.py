# -*- coding: utf-8 -*-
"""Chaque texture peinte : part des texels partages entre plusieurs endroits (gauche/droite ou autre), pour savoir si un texte peut y etre peint sans sortir ailleurs."""
import numpy as np
import avion as A
from uvmap import remplit
L = A.complet(modules=("TBM960_CAPOT", *A.FUS, "TBM960_TRAIN", "TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE", "TBM960_HELICE"), garde=A.dehors); alb = np.array([str(g["alb"]) for g in L.groupes]); n = 2048
for nom in ("TBM960_CAPOT_ALBD.png", "TBM960_FUSELAGE_AV_ALBD.png", "TBM960_FUSELAGE_MI_ALBD.png", "TBM960_FUSELAGE_AR_ALBD.png", "TBM960_EMPENNAGE_ALBD.png", "TBM960_OUVRANTS_ALBD.png", "TBM960_SOUTE_ALBD.png", "TBM960_AILE_ALBD.png", "TBM960_VOILURE_ALBD.png", "TBM960_HELICE_ALBD.png", "TBM960_ETIQUETTES_ALBD.png"):
    I = np.nonzero((alb == nom)[L.g])[0]
    if len(I) == 0: print(nom, "absent"); continue
    P = L.P[I]; ce = P.mean(1); U = L.UV[I]; hors = ((U < -1e-4) | (U > 1.0001)).any((1, 2)).mean(); r = dict(tot=0, loin=0, miroir=0)

    def sur(y, x, a, b):
        m = a >= 0; a, b = a[m], b[m]; d = np.linalg.norm(ce[a] - ce[b], axis=1); mi = np.linalg.norm(ce[a] * [-1, 1, 1] - ce[b], axis=1); taille = np.linalg.norm(P[a].max(1) - P[a].min(1), axis=1) + np.linalg.norm(P[b].max(1) - P[b].min(1), axis=1); f = d > np.maximum(2., taille); r["loin"] += int(f.sum()); r["miroir"] += int((f & (mi < np.maximum(2., taille))).sum()); r.setdefault("ex", []).extend([(tuple(np.round(ce[i], 0)), tuple(np.round(ce[j], 0))) for i, j in zip(a[f][:1], b[f][:1])])
    C = remplit(U, n, sur=sur); c = (C >= 0).sum(); print("%-34s %7d tri, hors page %.3f, rempli %.3f ; texels partages avec un autre endroit %7d (%.4f), dont miroir gauche/droite %7d" % (nom, len(I), hors, c / n / n, r["loin"], r["loin"] / max(c, 1), r["miroir"]), r.get("ex", [])[:4])
