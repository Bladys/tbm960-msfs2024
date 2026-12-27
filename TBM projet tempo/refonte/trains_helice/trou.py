# -*- coding: utf-8 -*-
"""montre un trou releve par vus_lots : python trou.py quoi etat vue noeud -> image de ce que voit le joueur, et a droite la meme avec en magenta les pixels ou la premiere face est vue de dos"""
from vus import *
quoi, etat, iv, motif = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.
for nom, S, K in scenes(quoi):
    if nom != etat: continue
    k = K[iv].copy(); tri = np.concatenate([s["V"] for s in S]); pc = np.concatenate([np.full(len(s["V"]), i) for i, s in enumerate(S)]); L, H = 900, 700
    Y = lance2(tri, k, L, H, 1); q = Y[..., 0].astype(int); v = q >= 0; N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); de = np.zeros((H, L), bool); de[v] = (N[q[v]] * (tri[q[v], 0] - k[:3])).sum(1) > 0; bon = np.array([motif in s["noeud"] for s in S]); de &= np.where(v, bon[pc[np.maximum(q, 0)]], False); menage()
    y, x = np.nonzero(de); print("pixels", len(x), "centre", x.mean().round(), y.mean().round()); 
    if zoom > 1:                                                                    # recentre sur le trou
        g = k[9]; a = k[3:6]; r = k[6:9]; h = np.cross(r, a); d = a + r * ((np.median(x) + .5) / L * 2 - 1) * g * L / H - h * ((np.median(y) + .5) / H * 2 - 1) * g if np.dot(h, (0, 1, 0)) > 0 else a + r * ((np.median(x) + .5) / L * 2 - 1) * g * L / H + h * ((np.median(y) + .5) / H * 2 - 1) * g; k = regarde(k[:3], k[:3] + d, g / zoom); 
        Y = lance2(tri, k, L, H, 1); q = Y[..., 0].astype(int); v = q >= 0; de = np.zeros((H, L), bool); de[v] = (N[q[v]] * (tri[q[v], 0] - k[:3])).sum(1) > 0; de &= np.where(v, bon[pc[np.maximum(q, 0)]], False); menage()
    im, Q, X = rend(S, k, L, H, None, soleil=(.4, .4, .6)); noms(S, Q, .02); A = np.asarray(im).copy(); B = A.copy(); B[de] = (255, 0, 255); Image.fromarray(np.concatenate([A, B], 1)).save(MOI + "travail/trou_%s_%s_%d_%s.png" % (quoi, etat.replace(" ", "_"), iv, motif))
