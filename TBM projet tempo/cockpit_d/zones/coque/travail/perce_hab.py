# -*- coding: utf-8 -*-
"""perce_hab.py : des yeux, ou voit-on l'habillage de la porte a travers la garniture qui doit le couvrir ? grille de points sur l'habillage (rang x place)"""
import numpy as np, sys; sys.dont_write_bytecode = True
from noyau import sad, peau
import porte; from croise import coque
P = np.load("porte_coin.npz"); tri = lambda n: P[n + "|v"][P[n + "|t"]]; L = porte.Levre(); C = {k: t for k, t in coque("b").items()}; G = tri("PP_GARNITURE_HAUT")
E = np.concatenate([np.asarray(t) for k, t in C.items() if k[1] in ("entourage_porte", "pb_M", "casquette")]); H = tri("PP_HABILLAGE_CLAIR")
def hit(T, o, d):
    a = T[:, 0]; e1, e2 = T[:, 1] - a, T[:, 2] - a; h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(abs(det) < 1e-12, 1e-12, det); s = o - a; u = (s * h).sum(1) / det; q = np.cross(s, e1); v = (q @ d) / det; t = (e2 * q).sum(1) / det; g = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-3); return t[g].min() if g.any() else 1e9
U = np.linspace(.24, 1.0, 153); X = peau(*porte.B_PP(U, 0).T, 0); R = np.arange(3.2, 8.7, .25)
for nom, o in (("photo", (12.76, 21.94, -142.34)), ("oeil", (11.4, 25.2, -135)), ("droite", (3, 23, -131)), ("avant", (12, 24, -128))):
    o = np.array(o, float); D = []; n = 0
    for r in R:
        W = peau(*L.coque(X, r, 0)[0].T)
        for u, w in zip(U, W):
            d = w - o; l = np.linalg.norm(d); d /= l; tg, th, te = hit(G, o, d), hit(H, o, d), hit(E, o, d)
            if th < min(tg, te) and th < l + .3: n += 1; D.append((round(float(u), 3), round(float(r), 2), round((min(te, tg, 9 + th) - th) * 25.4, 2)))
    print(nom, n, "points ou l'habillage passe devant, sur", len(U) * len(R)); T_ = [(float(a), float(b), float(c)) for a, b, c in D if c < 200]; T_.sort(key=lambda z: -z[2]); print("    traverse :", len(T_), T_[:10]); Q = [d for d in D if d[2] > 200]; print("    decouvert : U", sorted({round(float(d[0]), 2) for d in Q}), "rang max", max([float(d[1]) for d in Q], default=0))
