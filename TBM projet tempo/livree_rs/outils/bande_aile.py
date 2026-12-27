# -*- coding: utf-8 -*-
"""Bande antiderapante de l'aile gauche : ou est-elle dans la texture, et qu'en reste-t-il apres noircissement ?"""
import numpy as np
from PIL import Image
import avion as A, rendu as R, uvmap as U, peintre as P
alb = "TBM960_AILE_ALBD.png"; L = A.complet(modules=("TBM960_AILE_GAUCHE",), garde=lambda a, b, c, d: d == alb); print({(g["noeud"], g["mat"], g["n"]) for g in L.groupes})
a, b = np.asarray(Image.open(R.NOIR + "/" + alb)), np.asarray(Image.open(R.SORTIE + "/" + alb)); ca, cb = np.asarray(Image.open(R.NOIR + "/" + alb.replace("ALBD", "COMP"))), np.asarray(Image.open(R.SORTIE + "/" + alb.replace("ALBD", "COMP"))); n = a.shape[0]
C = U.remplit(L.UV, n); M, ok = P.affines(L.P, L.UV); nz = L.N.mean(1)[:, 1]
yy, xx = np.nonzero(C >= 0); t = C[yy, xx]; k = nz[t] > .3; yy, xx, t = yy[k], xx[k], t[k]; q = np.stack([(xx + .5) / n, (yy + .5) / n, np.ones(len(xx))], 1); p = np.einsum("ij,ijk->ik", q, M[t]); z = (p[:, 0] > 26) & (p[:, 0] < 52) & (p[:, 2] < -127) & (p[:, 2] > -150); yy, xx, p = yy[z], xx[z], p[z]
print("texels de la zone", len(yy), "u", xx.min(), xx.max(), "v", yy.min(), yy.max()); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
A0, B0 = a[y0:y1, x0:x1], b[y0:y1, x0:x1]; k = 640 / max(A0.shape[:2]); s = (int(A0.shape[1] * k), int(A0.shape[0] * k)); f = n // ca.shape[0]
g = lambda X: np.stack([X[y0 // f:y1 // f, x0 // f:x1 // f, 1]] * 3, -1)
o = Image.new("RGB", (s[0] * 2 + 10, s[1] * 2 + 10), (255, 0, 255))
for i, X in enumerate((A0, B0, g(ca), g(cb))): o.paste(Image.fromarray(X).resize(s, Image.LANCZOS), ((i % 2) * (s[0] + 10), (i // 2) * (s[1] + 10)))
o.save(A.TRAVAIL + "/bande.png"); print(o.size)
v = a[yy, xx].astype(int); h = v.max(1); brun = (h > 50) & (h < 186); print("couleurs de base hors blanc et noir : %d texels, moyenne %s, max-min moyen %.1f" % (brun.sum(), v[brun].mean(0).round(1) if brun.any() else "-", (v[brun].max(1) - v[brun].min(1)).mean() if brun.any() else 0)); 
if brun.any(): print("   zone x %.1f..%.1f a %.1f..%.1f" % (p[brun, 0].min(), p[brun, 0].max(), p[brun, 2].min(), p[brun, 2].max()), "rugosite base", np.percentile(ca[yy[brun] // f, xx[brun] // f, 1], (5, 50, 95)), "metal", np.percentile(ca[yy[brun] // f, xx[brun] // f, 2], (5, 50, 95)))
hist = np.bincount(h // 10, minlength=26); print("histogramme du max (par 10) :", hist)
