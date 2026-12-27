# -*- coding: utf-8 -*-
"""Ou sont, sur l'avion, les zones claires non metalliques d'une texture : par noeud, surface, position et sens de la normale."""
import sys
import numpy as np
from PIL import Image
import avion as A, rendu as R
from uvmap import remplit
mod = dict(AILE=("TBM960_AILE_GAUCHE",), VOILURE=("TBM960_AILE_GAUCHE", "TBM960_TRAIN_GAUCHE"), FUSELAGE_AR=("TBM960_FUSELAGE",), FUSELAGE_AV=("TBM960_FUSELAGE",), EMPENNAGE=("TBM960_FUSELAGE",), OUVRANTS=("TBM960_FUSELAGE",), CAPOT=("TBM960_CAPOT",))
n = 2048
for t in sys.argv[1:]:
    L = A.complet(modules=mod[t], garde=lambda a, b, c, d: c == "TBM960_" + t); C = remplit(L.UV, n); a = np.asarray(Image.open(R.NOIR + "/TBM960_%s_ALBD.png" % t).convert("RGB").resize((n, n), Image.NEAREST)).astype(int); c = np.asarray(Image.open(R.NOIR + "/TBM960_%s_COMP.png" % t).convert("RGB").resize((n, n), Image.NEAREST)).astype(int); l = a.mean(2); s = a.max(2) - a.min(2)
    b = (C >= 0) & (l > 150) & (s < 20) & (c[..., 2] < 60); T = C[b]; P = L.P[T].mean(1); N = L.N[T].mean(1); g = L.g[T]; e1, e2 = L.P[:, 1] - L.P[:, 0], L.P[:, 2] - L.P[:, 0]; print("==", t, "clairs non metal : %.1f %% des texels remplis" % (100 * b.sum() / (C >= 0).sum()))
    cel = np.floor(P / 12).astype(int); d = {}
    for k in np.unique(g):
        m = g == k; q = P[m]; nn = N[m]; print("  %-26s %7d texels  x %7.1f %7.1f  y %6.1f %6.1f  a %7.1f %7.1f  vers le haut %3.0f %%, bas %3.0f %%, avant %3.0f %%, arriere %3.0f %%, dehors %3.0f %%, dedans %3.0f %%  gris med %d rug med %d" % (L.groupes[k]["noeud"], m.sum(), q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max(), 100 * (nn[:, 1] > .5).mean(), 100 * (nn[:, 1] < -.5).mean(), 100 * (nn[:, 2] > .7).mean(), 100 * (nn[:, 2] < -.7).mean(), 100 * (nn[:, 0] * np.sign(q[:, 0]) > .7).mean(), 100 * (nn[:, 0] * np.sign(q[:, 0]) < -.7).mean(), np.median(l[b][m]), np.median(c[..., 1][b][m])))
