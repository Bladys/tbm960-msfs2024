# -*- coding: utf-8 -*-
"""Fente ou l'on voit l'appret vert de la coque : place et longueur (vue « prise »), puis recherche du meme defaut dans toutes les vues de cabine (peau du fuselage visible de l'interieur)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy import ndimage as nd
F = scene.charge(["FUSELAGE", "COCKPIT"], scene.FERME); F = [s for s in F if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]; tri = np.concatenate([s["V"] for s in F]); peau = {i for i, s in enumerate(F) if s["noeud"] == "FUSELAGE_MESH" and s["mat"] in ("TBM960_FUSELAGE_AR", "TBM960_FUSELAGE_AV", "TBM960_FUSELAGE")}
V = {"prise": ((-.12, .22, -5.62), (-.57, .02, -5.74), .30), "droite av": ((-.05, .25, -4.45), (-.6, .1, -4.45), .6), "droite milieu": ((-.0, .25, -5.2), (-.6, .15, -5.2), .6), "droite ar": ((0, .25, -5.8), (-.6, .15, -5.8), .6), "gauche av": ((0, .25, -4.45), (.6, .1, -4.45), .6), "gauche ar": ((0, .25, -5.9), (.6, .1, -5.95), .6), "plafond": ((0, 0, -5.0), (.001, .9, -5.0), .8), "sol": ((0, .55, -5.2), (0, -.4, -5.21), .7), "soute": ((0, .45, -5.95), (0, .0, -6.8), .8)}
for t, (o, v, g) in V.items():
    im, Q, X = scene.rend(F, regarde(o, v, g), 1240, 920, MOI + "images/tmp_eq.png", soleil=(.35, .8, .45)); m = np.isin(Q, list(peau)); l, n = nd.label(m, np.ones((3, 3))); s = nd.sum(m, l, range(1, n + 1)).astype(int) if n else []; print("==", t, "peau visible : %d px, %d taches" % (m.sum(), n))
    for i in np.argsort(-np.array(s))[:5] if n else []:
        ys, xs = np.nonzero(l == i + 1); T0 = X[ys, xs, 0].astype(int); u, w = X[ys, xs, 1], X[ys, xs, 2]; p = np.einsum("pk,pkc->pc", np.c_[1 - u - w, u, w], tri[T0]); print("     %5d px  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f  matiere %s" % (s[i], p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max(), {F[k]["mat"] for k in np.unique(Q[ys, xs])}))
