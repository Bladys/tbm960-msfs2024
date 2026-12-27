# -*- coding: utf-8 -*-
"""Cartes de cote orthographiques : pour chaque cote, triangle vu, profondeur |x| et normale, sans les ailes, l'helice ni le train (la peau du fuselage, du capot et de la derive).
Sert au placement du decor et au tri peau exterieure / interieur."""
import os, sys
import numpy as np
from PIL import Image
import avion as A, rendu as R

PPI = 8; A0, A1, Y0, Y1 = 26., -412., -36., 108.                                             # fenetre : a de 26 a -412, y de -36 a 108
W, H = int((A0 - A1) * PPI), int((Y1 - Y0) * PPI)


def garde(module, noeud, mat, alb): return A.dehors(module, noeud, mat, alb) and module in ("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_TRAIN") and not mat.startswith(("Registration", "TBM960_ROUE", "TBM960_TRAIN", "LIGHTS", "TBM960_GLACE_PHARE"))


def calcule():
    L = A.complet(garde=garde, modules=("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_TRAIN")); S = R.Scene(L, nom="carte"); out = {}
    for g, c in ((True, "g"), (False, "d")):
        K = R.ortho(g, ((Y0 + Y1) / 2, (A0 + A1) / 2), A0 - A1, W, H); tri, u, v, dist = S.lance(K, W, H); ok = tri >= 0; T = np.maximum(tri, 0).ravel(); n = np.empty((H * W, 3), np.float32)
        for a in range(0, H * W, 400000): q = slice(a, a + 400000); t = T[q]; uu, vv = u.ravel()[q], v.ravel()[q]; n[q] = np.einsum("pk,pkc->pc", np.c_[1 - uu - vv, uu, vv], L.N[t])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; x = (600. - dist) * (1 if g else -1); x[~ok] = 0; n = n.reshape(H, W, 3); n[~ok] = 0
        if c == "d": x, n, gr = x[:, ::-1], n[:, ::-1], np.where(ok, L.g[np.maximum(tri, 0)], -1)[:, ::-1]                      # meme sens que la gauche : nez a gauche de l'image
        else: gr = np.where(ok, L.g[np.maximum(tri, 0)], -1)
        out["x_" + c], out["n_" + c], out["g_" + c] = x.astype(np.float32), (n * 127).astype(np.int8), gr.astype(np.int16)
    S.ferme(); np.savez_compressed(A.TRAVAIL + "/carte.npz", noms=np.array(["%s|%s|%s" % (g["module"][7:], g["noeud"], g["mat"][7:]) for g in L.groupes]), **out)


def lit():
    Z = np.load(A.TRAVAIL + "/carte.npz"); return {k: Z[k] for k in Z.files}


def px(a, y, ppi=PPI): return (A0 - np.asarray(a, float)) * ppi, (Y1 - np.asarray(y, float)) * ppi


def gris(M, c):
    """image en gris : relief + limites de pieces"""
    n = M["n_" + c].astype(np.float32) / 127; s = 1 if c == "g" else -1; so = np.array([s * .7, .6, .35]); so /= np.linalg.norm(so); l = .35 + .65 * np.clip((n * so).sum(2), 0, 1); g = M["g_" + c]; I = np.where(g >= 0, 60 + 170 * l, 255); b = np.zeros(g.shape, bool); b[:-1] |= g[:-1] != g[1:]; b[:, :-1] |= g[:, :-1] != g[:, 1:]; x = M["x_" + c]; d = np.zeros(g.shape, bool); d[:-1] |= np.abs(x[:-1] - x[1:]) > .25; d[:, :-1] |= np.abs(x[:, :-1] - x[:, 1:]) > .25; I = np.repeat(I[..., None], 3, 2).astype(np.uint8); I[d] = (110, 110, 110); I[b] = (30, 60, 200); return I


if __name__ == "__main__":
    calcule(); M = lit()
    for c in "gd": Image.fromarray(gris(M, c)).save(A.TRAVAIL + "/gris_%s.png" % c)
    print(W, H)
