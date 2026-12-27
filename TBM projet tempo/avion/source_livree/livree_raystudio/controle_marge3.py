# -*- coding: utf-8 -*-
"""Marge des ilots, test juste : chaque texel de marge (16 texels autour) contre le texel d'ilot le plus proche, sur les textures livrees ; temoin : la meme mesure sur Noir_Integral. Puis effet sur les niveaux reduits : marge reelle contre marge ideale (= couleur du texel d'ilot le plus proche)."""
import sys
import numpy as np, avion as A, rendu as R, uvmap as U, peintre as P, noircir as Z
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
L = P.lot(); N = 4096
for alb in (sys.argv[1:] or P.FLANCS):
    G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; C = U.remplit(L.UV[np.isin(L.g, G)], N) >= 0; I = Z.etend(np.where(C, np.arange(N * N, dtype=np.int32).reshape(N, N), -1).astype(np.int32), 16); m = ~C & (I >= 0); yy, xx = np.nonzero(m); q = I[yy, xx]; vy, vx = q // N, q % N; out = [alb]; T = {}
    for nom, d in (("temoin", R.NOIR), ("livree", R.SORTIE)):
        a = np.asarray(Image.open(d + "/" + alb).convert("RGB")); T[nom] = a; e = np.abs(a[yy, xx].astype(np.int16) - a[vy, vx].astype(np.int16)).max(1); out.append("%s : ecart > 40 sur %6d de %d texels de marge (%.2f %%)" % (nom, (e > 40).sum(), len(e), 100 * (e > 40).mean()))
        if nom == "livree": grave = e > 40; la = a[vy, vx].max(1) > 120; ici = a[yy, xx].max(1) > 120; out.append("   dont bord d'ilot peint et marge sombre %d ; bord sombre et marge peinte %d" % ((grave & la & ~ici).sum(), (grave & ~la & ici).sum()))
    a = T["livree"]; dec = np.abs(a.astype(np.int16) - T["temoin"].astype(np.int16)).max(2) > 40; ideal = a.copy(); ideal[yy, xx] = a[vy, vx]
    for k in (4, 8, 16):
        n = N // k; r = lambda x: x.reshape(n, k, n, k, -1).astype(np.float32).mean((1, 3)); c = r(C)[..., 0]; b = (c > .15) & (c < .85) & (r(dec & C)[..., 0] > .02)
        if not b.any(): continue
        e = np.abs(r(a)[b] - r(ideal)[b]).max(1); out.append("   blocs de %2d (%5d) : reel contre ideal, mediane %.1f, p95 %.1f, max %.1f" % (k, b.sum(), np.median(e), np.percentile(e, 95), e.max()))
    print("\n".join(out), flush=True); np.save(A.TRAVAIL + "/marge_%s.npy" % alb[7:-9], np.stack([yy[grave], xx[grave], vy[grave], vx[grave]], 1).astype(np.int32))
