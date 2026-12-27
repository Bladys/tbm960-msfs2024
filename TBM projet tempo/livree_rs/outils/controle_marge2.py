# -*- coding: utf-8 -*-
"""Marge des ilots, controle direct : pour chaque texel vide a moins de 16 texels d'un ilot peint, couleur attendue (prolongement du triangle de bord le plus proche) contre couleur trouvee. Dit pourquoi les manquants manquent."""
import sys
import numpy as np, avion as A, rendu as R, uvmap as U, peintre as P, livree as V, noircir as Z
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
carte = P.K.lit()
for alb in (sys.argv[1:] or P.FLANCS):
    T, N, UV, g = P.triangles(alb); a, c = V.ouvre(alb), V.ouvre(alb.replace("ALBD", "COMP")); b = np.asarray(Image.open(R.SORTIE + "/" + alb)).astype(int); ok = V.satine(a, c); C = U.remplit(UV, 4096); M, bonM = P.affines(T, UV); cote = P.peau(T, N, carte) * bonM; bon = P.touche(T, cote); E = Z.etend(C, 16)
    m = (C < 0) & (E >= 0); m &= bon[np.maximum(E, 0)] & (cote[np.maximum(E, 0)] != 0); yy, xx = np.nonzero(m); t = E[yy, xx]; q = np.stack([(xx + .5) / 4096, (yy + .5) / 4096, np.ones(len(xx))], 1); p = np.einsum("ij,ijk->ik", q, M[t]); w, r = np.zeros(len(t), np.float32), np.zeros(len(t), np.float32)
    for s, k in ((1, "g"), (-1, "d")): z = cote[t] == s; w[z], r[z] = P.D.couverture(p[z, 2], p[z, 1], k)
    att = (w + r) > .9; v = b[yy, xx]; peint = v.max(1) > 120; o = ok[yy, xx]; print("%-28s marge attendue peinte %7d texels ; trouvee %7d (%.1f %%) ; manquants : %d parce que la base n'y est pas noire satinee, %d autre" % (alb, att.sum(), (att & peint).sum(), 100 * (att & peint).sum() / max(att.sum(), 1), (att & ~peint & ~o).sum(), (att & ~peint & o).sum()))
    z = att & ~peint & ~o
    if z.any(): u = a[yy[z], xx[z]].astype(int); cc = c[yy[z] // (4096 // c.shape[0]), xx[z] // (4096 // c.shape[0])].astype(int); print("      base a ces endroits : couleur mediane %s, rugosite %s, metal %s" % (np.median(u, 0), np.percentile(cc[:, 1], (5, 50, 95)), np.percentile(cc[:, 2], (5, 50, 95))))
