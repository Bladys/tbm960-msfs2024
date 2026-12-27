# -*- coding: utf-8 -*-
"""Ou sont les blancs brillants de Noir_Integral : par texture, noeud, matiere ; sens des normales et boite. Sert a choisir ce qui devient noir."""
import numpy as np
from PIL import Image
import avion as A, rendu as R, uvmap as U
Image.MAX_IMAGE_PIXELS = None
X = ("TBM960_AILE_ALBD.png", "TBM960_VOILURE_ALBD.png", "TBM960_EMPENNAGE_ALBD.png", "TBM960_OUVRANTS_ALBD.png", "TBM960_FUSELAGE_AV_ALBD.png", "TBM960_FUSELAGE_MI_ALBD.png", "TBM960_FUSELAGE_AR_ALBD.png", "TBM960_CAPOT_ALBD.png", "TBM960_MECANISME_AILE_ALBD.png")
L = A.complet(modules=("TBM960_CAPOT", *A.FUS, "TBM960_TRAIN", "TBM960_AILE_GAUCHE", "TBM960_TRAIN_GAUCHE"), garde=lambda a, b, c, d: d in X)
for alb in X:
    G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]
    if not G: print("==", alb, "absente"); continue
    m = np.isin(L.g, G); P, N, UV, g = L.P[m], L.N[m], L.UV[m], L.g[m]; n = 1024; C = U.remplit(UV, n); b = np.asarray(Image.open(R.NOIR + "/" + alb).convert("RGB").resize((n, n), Image.BOX)).astype(int); q = np.asarray(Image.open(R.NOIR + "/" + alb.replace("ALBD", "COMP")).convert("RGB").resize((n, n), Image.BOX)).astype(int); w = (b.min(2) > 185) & (b.max(2) - b.min(2) < 14) & (q[..., 2] < 32) & (C >= 0); t = C[w]; G_ = q[..., 1][w]; print("==", alb, w.sum())
    for i in np.unique(g[t]) if len(t) else []:
        z = g[t] == i; T = np.unique(t[z]); c = P[T].mean(1); nn = N[T].mean(1)
        for nom, h in (("dessus", nn[:, 1] > .3), ("dessous", nn[:, 1] < -.3), ("cote", np.abs(nn[:, 1]) <= .3)):
            k = np.isin(t[z], T[h]).sum()
            if k > 40: cc = c[h]; print("   %-26s %-8s %6d px  G %3d-%3d  x %.0f..%.0f y %.1f..%.1f a %.0f..%.0f" % (L.groupes[i]["noeud"], nom, k, *np.percentile(G_[z][np.isin(t[z], T[h])], (5, 95)), cc[:, 0].min(), cc[:, 0].max(), cc[:, 1].min(), cc[:, 1].max(), cc[:, 2].min(), cc[:, 2].max()))
