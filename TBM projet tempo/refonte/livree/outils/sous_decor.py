# -*- coding: utf-8 -*-
"""Que recouvre le decor dans les textures de Noir_Integral ? Familles (albedo, rugosite, metal, AO) des texels couverts, par noeud."""
import os
import numpy as np
from PIL import Image
import avion as A, rendu as R, peintre as P, uvmap as U
for alb in P.FLANCS:
    if not os.path.exists(A.TRAVAIL + "/couverture/" + alb): continue
    c = np.asarray(Image.open(A.TRAVAIL + "/couverture/" + alb)); m = (c[..., 0].astype(int) + c[..., 1] > 0) & (c[..., 2] > 0); b = np.asarray(Image.open(R.NOIR + "/" + alb).convert("RGB")); q = Image.open(R.NOIR + "/" + alb.replace("ALBD", "COMP")).convert("RGB"); f = 4096 // q.size[0]; q = np.asarray(q); yy, xx = np.nonzero(m); bb = b[yy, xx].astype(int); qq = q[yy // f, xx // f].astype(int); l = bb.max(1)
    T = P.triangles(alb); C = U.remplit(T[2], 4096); g = T[3][C[yy, xx]]; print("==", alb, len(yy), "texels ; COMP x%d" % f)
    for nom, z in (("noir satine", (l < 45) & (l > 20) & (qq[:, 2] < 40) & (qq[:, 1] > 60) & (qq[:, 1] < 100)), ("noir autre rugosite", (l < 45) & (qq[:, 2] < 40) & ~((qq[:, 1] > 60) & (qq[:, 1] < 100))), ("metal", qq[:, 2] >= 40), ("clair ou colore non metal", (l >= 45) & (qq[:, 2] < 40)), ("tres noir", l <= 20)):
        if z.sum() == 0: continue
        noms = {}
        for i in np.unique(g[z]): n = P._L.groupes[i]["noeud"]; noms[n] = noms.get(n, 0) + int((g[z] == i).sum())
        print("   %-26s %7d  albedo med %s  G med %d (%d-%d)  B med %d  AO med %d (mini %d)  %s" % (nom, z.sum(), np.median(bb[z], 0).astype(int), np.median(qq[z, 1]), *np.percentile(qq[z, 1], (2, 98)), np.median(qq[z, 2]), np.median(qq[z, 0]), qq[z, 0].min(), noms))
