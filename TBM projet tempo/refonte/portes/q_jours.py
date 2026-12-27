# -*- coding: utf-8 -*-
"""Longueur des jours du cadre pilote : bande de 1 a 7 cm derriere le bord de l'ouverture, vue de 9 points a l'exterieur. Un jour = le regard traverse la bande et ne touche rien a moins de 6 cm derriere.
Compare le modele d'avant l'integration (avion/projet) et celui d'aujourd'hui."""
import rendu
from cale_vrai import *
from rendu import _couche
S0 = charge(["FUSELAGE"], {}); V = np.concatenate([s["V"] for s in S0 if s["noeud"] == "PORTE_PILOTE_MESH" and s["mat"] == "TBM960_OUVRANTS"]).astype(float); del S0
a_ = np.concatenate([V[:, 0], V[:, 1], V[:, 2]]); b_ = np.concatenate([V[:, 1], V[:, 2], V[:, 0]]); l_ = np.linalg.norm(b_ - a_, axis=1); V = np.concatenate([a_] + [a_[l_ > .004 * k] + (b_ - a_)[l_ > .004 * k] * (.004 * k / l_[l_ > .004 * k])[:, None] for k in range(1, 120)])
c = (V.min(0) + V.max(0)) / 2; q = V - c; th = np.arctan2(q[:, 1], q[:, 2]); r = np.hypot(q[:, 1], q[:, 2]); B = []
for t in np.linspace(-np.pi, np.pi, 361)[:-1]:
    d = np.abs((th - t + np.pi) % (2 * np.pi) - np.pi) < .02
    if d.any(): k = np.flatnonzero(d)[np.argmax(r[d])]; B.append(V[k])
B = np.array(B); seg = np.linalg.norm(np.roll(B, -1, 0) - B, axis=1); s_ = np.r_[0, np.cumsum(seg)]; per = seg.sum(); st = np.arange(0, per, .01); BB = np.r_[B, B[:1]]; P = np.stack([np.interp(st, s_, BB[:, k]) for k in range(3)], 1)
u = np.c_[P[:, 0], P[:, 1] + .05, np.zeros(len(P))]; u /= -np.linalg.norm(u, axis=1)[:, None]; pr = np.arange(.010, .071, .005); G = P[:, None] + pr[None, :, None] * u[:, None]
vues = [((1.30, .15, -3.45), (.6, .12, -2.93)), ((1.3, .15, -3.1), (.6, .15, -3.72)), ((1.2, -.05, -3.4), (.56, .5, -3.2)), ((1.4, .55, -3.3), (.6, -.2, -3.3)), ((1.5, .3, -3.9), (.6, .2, -3.1)), ((1.5, .3, -2.7), (.6, .2, -3.5)), ((1.1, .1, -3.3), (.55, .7, -3.45)), ((1.6, .5, -3.3), (.6, .3, -3.3)), ((1.2, .4, -3.6), (.6, .3, -2.95))]
P0 = rendu.P; R = {}
for nom, p, mod in (("avant", T + "avion/projet/", ["FUSELAGE"]), ("aujourdhui", P0, ["FUSELAGE", "COCKPIT"])):
    rendu.P = p; S = [s for s in charge(mod) if not s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE", "CABLE_PP", "MP_", "TAB_")) and not s["dec"] and not s["verre"]]; W, H = 1100, 1100; M = np.zeros((len(vues), len(P), len(pr)), int)
    for v, (o, w) in enumerate(vues):
        K = vers(o, w, champ=.95); tri, pc, ou, X, ok, T0 = _couche(S, K, W, H, "j"); wb = np.c_[1 - X[..., 1][ok] - X[..., 2][ok], X[..., 1][ok], X[..., 2][ok]]; pt = np.einsum("pk,pkc->pc", wb, tri[T0]); D = np.full(X.shape[:2], 1e3); D[ok] = np.linalg.norm(pt - np.array(o), axis=1)
        g = G.reshape(-1, 3); px = projette(K, g, W, H); di = np.linalg.norm(g - np.array(o), axis=1); dev = ((g - np.array(o)) @ np.array(K[3:6], float)) > .05; xi, yi = np.round(px[:, 0]).astype(int), np.round(px[:, 1]).astype(int); dans = dev & (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H); e = np.full(len(g), np.nan); e[dans] = D[yi[dans], xi[dans]] - di[dans]
        m = np.where(np.isnan(e), 0, np.where(e > .06, 2, np.where(e < -.02, 0, 1))); M[v] = m.reshape(len(P), len(pr))      # 0 cache, 1 ferme, 2 jour
    R[nom] = M; j = (M == 2); print("%-10s stations avec au moins un jour : %d sur %d ; points : %d jours, %d fermes" % (nom, j.any((0, 2)).sum(), len(P), j.sum(), (M == 1).sum()))
rendu.P = P0; neuf = (R["aujourdhui"] == 2) & (R["avant"] == 1); n1 = neuf.any(0); L = n1.sum(1) * .5; st_ = L >= 1.0      # au moins 1 cm de haut
print("jours crees par l'integration (au moins 1 cm de large) : %.2f m sur %.2f m de tour" % (st_.sum() * .01, per))
k = 0
while k < len(P):
    if st_[k]:
        j = k
        while j + 1 < len(P) and st_[j + 1:j + 4].any(): j += 1
        if j - k >= 3: print("   %3d cm de long, large de %.1f cm en moyenne (max %.1f), de (%.2f %.2f %.2f) a (%.2f %.2f %.2f)" % (j - k + 1, L[k:j + 1].mean(), L[k:j + 1].max(), *P[k], *P[j]))
        k = j + 1
    else: k += 1
np.savez(ICI + "jours.npz", P=P, n1=n1, L=L)
