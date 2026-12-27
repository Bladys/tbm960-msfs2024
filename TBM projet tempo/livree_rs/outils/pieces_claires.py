# -*- coding: utf-8 -*-
"""Pieces claires encore visibles de l'exterieur, livree posee : composantes connexes (sommets communs) dont des pixels vus sont clairs (max > 150). Douze vues orthographiques."""
import os
import numpy as np, avion as A, rendu as R
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
L = A.complet(garde=A.dehors); S = R.Scene(L, nom="clair"); W, H = 1900, 1100
q = np.round(L.P.reshape(-1, 3) / .002).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); par = np.arange(inv.max() + 1)
for _ in range(300):                                                                          # soudure des sommets confondus, puis propagation du plus petit numero
    m = np.minimum(np.minimum(par[inv[:, 0]], par[inv[:, 1]]), par[inv[:, 2]]); old = par.copy()
    for k in range(3): np.minimum.at(par, inv[:, k], m)
    par = par[par]
    if (par == old).all(): break
comp = par[inv[:, 0]]; IM, vu = {}, {}
def image(nom):
    if nom not in IM: f = R.SORTIE + "/" + nom; f = f if os.path.exists(f) else R.TEX + "/" + nom; IM[nom] = np.asarray(Image.open(f).convert("RGB")).max(2)
    return IM[nom]
Y, Z, c = (0, 1, 0), (0, 0, 1), np.array([0, 14., -188.])
for v, haut in (((1, 0, 0), Y), ((-1, 0, 0), Y), ((0, 0, 1), Y), ((0, 0, -1), Y), ((0, 1, 0), Z), ((0, -1, 0), Z), ((.7, -.5, .5), Y), ((-.7, -.5, .5), Y), ((.7, -.5, -.5), Y), ((-.7, -.5, -.5), Y), ((.7, .5, .5), Y), ((-.7, .5, -.5), Y)):
    d = np.array(v, float); d /= np.linalg.norm(d); tri, u, w, _ = S.lance(R.cam(c + d * 900, c, -160., haut), W, H); yy, xx = np.nonzero(tri >= 0); t = tri[yy, xx]; uu, ww = u[yy, xx], w[yy, xx]; uv = L.UV[t]; p = uv[:, 0] * (1 - uu - ww)[:, None] + uv[:, 1] * uu[:, None] + uv[:, 2] * ww[:, None]; g = L.g[t]
    for i in np.unique(g):
        G = L.groupes[i]
        if not G["alb"]: continue
        z = g == i; im = image(G["alb"]); k = im.shape[0]; e = np.floor((p[z] % 1) * k).astype(int) % k; cl = im[e[:, 1], e[:, 0]] > 150
        for co, nb in zip(*np.unique(comp[t[z]][cl], return_counts=True)): vu[(co, i)] = max(vu.get((co, i), 0), int(nb))
S.ferme()
for v, (co, i) in sorted([(v, k) for k, v in vu.items() if v >= 12], reverse=True)[:70]:
    P = L.P[(comp == co) & (L.g == i)]; G = L.groupes[i]; print("%5d px  %-20s %-22s x %7.1f..%7.1f  y %6.1f..%6.1f  a %7.1f..%7.1f  %d tri" % (v, G["noeud"], G["mat"], P[..., 0].min(), P[..., 0].max(), P[..., 1].min(), P[..., 1].max(), P[..., 2].min(), P[..., 2].max(), len(P)))
