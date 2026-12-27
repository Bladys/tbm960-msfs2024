# -*- coding: utf-8 -*-
"""Peint le decor de cote (bandes, RAYSTUDIO, R, N530VX) dans les textures 4K : chaque texel recoit sa position 3D par la carte affine UV -> (x, y, a) de son triangle,
4 x 4 sous-echantillons, melange en lumiere lineaire, marge de MARGE texels par prolongement du triangle de bord. Peau exterieure seulement : ni interieur, ni chants."""
import os, sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R, carte as K, decor as D, uvmap as U

Image.MAX_IMAGE_PIXELS = None
FLANCS = ("TBM960_CAPOT_ALBD.png", "TBM960_FUSELAGE_AV_ALBD.png", "TBM960_FUSELAGE_AR_ALBD.png", "TBM960_EMPENNAGE_ALBD.png", "TBM960_OUVRANTS_ALBD.png")
MARGE, SUR, TOL, NX = 20, 4, .40, .10                                                        # marge (texels), sous-echantillons par cote, ecart de profondeur admis (po), composante laterale mini de la normale


def affines(P, UV):
    """par triangle : matrice (3, 3) qui donne (x, y, a) = (u, v, 1) @ M ; triangles degeneres : M nulle"""
    q = np.concatenate([UV.astype(np.float64), np.ones((len(UV), 3, 1))], 2); d = np.linalg.det(q); ok = np.abs(d) > 1e-14; M = np.zeros((len(UV), 3, 3)); M[ok] = np.linalg.solve(q[ok], P[ok].astype(np.float64)); return M, ok


def peau(P, N, carte):
    """cote de chaque triangle de peau exterieure : 1 gauche, -1 droite, 0 sinon. Normale tournee vers l'exterieur et profondeur egale a celle de la premiere surface vue de cote."""
    e = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-12; n = N.sum(1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; e *= np.where((e * n).sum(1) < 0, -1, 1)[:, None]; out = np.zeros(len(P), np.int8); B = np.array([[1, 1, 1], [2.2, .4, .4], [.4, 2.2, .4], [.4, .4, 2.2], [1.45, 1.45, .1], [.1, 1.45, 1.45], [1.45, .1, 1.45]]) / 3
    for s, c in ((1, "g"), (-1, "d")):
        I = np.nonzero((e[:, 0] * s > NX) & (n[:, 0] * s > 0) & (P[:, :, 0].mean(1) * s > 0))[0]; q = np.einsum("bk,tkc->tbc", B, P[I]); X = carte["x_" + c]; H, W = X.shape; px, py = K.px(q[..., 2], q[..., 1]); i, j = np.floor(px).astype(int), np.floor(py).astype(int); best = np.full(q.shape[:2], 1e9)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): ii, jj = np.clip(i + dx, 0, W - 1), np.clip(j + dy, 0, H - 1); best = np.minimum(best, np.abs(X[jj, ii] - q[..., 0]))
        out[I[(best < TOL).any(1)]] = s
    return out


def touche(P, cote):
    """triangles dont la vue de cote rencontre une boite du decor"""
    lo, hi = P.min(1), P.max(1); o = np.zeros((len(P), 2), bool)
    for k, c in enumerate("gd"):
        for a0, a1, y0, y1 in D.boites(c): o[:, k] |= (hi[:, 2] > a0) & (lo[:, 2] < a1) & (hi[:, 1] > y0) & (lo[:, 1] < y1)
    return np.where(cote > 0, o[:, 0], np.where(cote < 0, o[:, 1], False))


def couvre(P, N, UV, n, carte, bavard=""):
    """cartes (blanc, rouge) uint8 (n, n) du decor, et carte des numeros de triangle avec marge"""
    t0 = time.time(); C = U.remplit(UV, n); M, ok = affines(P, UV); cote = peau(P, N, carte) * ok; bon = touche(P, cote); E = etend_vite(C, MARGE, bon); B, Rr = np.zeros((n, n), np.uint8), np.zeros((n, n), np.uint8); o = (np.arange(SUR) + .5) / SUR; du, dv = [q.ravel() / n for q in np.meshgrid(o, o)]; np_ = 0
    for y0 in range(0, n, 128):
        e = E[y0:y0 + 128]; yy, xx = np.nonzero((e >= 0) & bon[np.maximum(e, 0)])
        for d in range(0, len(yy), 120000):
            y, x = yy[d:d + 120000], xx[d:d + 120000]; t = e[y, x]; m = M[t]; u, v = x[:, None] / n + du, (y[:, None] + y0) / n + dv
            pa, py, px = [u * m[:, 0, k][:, None] + v * m[:, 1, k][:, None] + m[:, 2, k][:, None] for k in (2, 1, 0)]; b, r = np.zeros(pa.shape, np.float32), np.zeros(pa.shape, np.float32)
            for s, c in ((1, "g"), (-1, "d")):
                z = cote[t] == s
                if z.any(): b[z], r[z] = D.couverture(pa[z], py[z], c, px[z])
            B[y0 + y, x] = np.round(b.mean(1) * 255); Rr[y0 + y, x] = np.round(r.mean(1) * 255); np_ += len(y)
    if bavard: print("%-32s %6d triangles, %6d touches, %8d texels examines, %7d peints, %.0f s" % (bavard, len(P), bon.sum(), np_, ((B > 0) | (Rr > 0)).sum(), time.time() - t0), flush=True)
    return B, Rr, C, E, cote, bon


def etend_vite(C, r, bon):
    """marge de r texels autour des ilots : distance au texel plein le plus proche (balayage par passes, limite aux lignes et colonnes utiles)"""
    ys, xs = np.nonzero((C >= 0) & bon[np.maximum(C, 0)])
    if len(ys) == 0: return C
    y0, y1, x0, x1 = max(ys.min() - r - 2, 0), min(ys.max() + r + 3, C.shape[0]), max(xs.min() - r - 2, 0), min(xs.max() + r + 3, C.shape[1]); E = C.copy(); S = E[y0:y1, x0:x1]
    for k in range(r):
        T = S.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if k % 2 else ()):
            a = S[max(-dy, 0):S.shape[0] - max(dy, 0), max(-dx, 0):S.shape[1] - max(dx, 0)]; b = T[max(dy, 0):T.shape[0] - max(-dy, 0), max(dx, 0):T.shape[1] - max(-dx, 0)]; m = (b < 0) & (a >= 0); b[m] = a[m]
        S[:] = T
    return E


_L = None


def lot():
    global _L
    if _L is None: _L = A.complet(modules=("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_TRAIN"), garde=lambda a, b, c, d: d in FLANCS)
    return _L


def triangles(alb):
    L = lot(); G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; m = np.isin(L.g, G); return L.P[m], L.N[m], L.UV[m], L.g[m]


if __name__ == "__main__":
    M = K.lit(); os.makedirs(A.TRAVAIL + "/couverture", exist_ok=True)
    for alb in (sys.argv[1:] or FLANCS):
        P, N, UV, g = triangles(alb); B, Rr, C, E, cote, bon = couvre(P, N, UV, 4096, M, alb); Image.fromarray(np.stack([B, Rr, np.where(C >= 0, 255, 0).astype(np.uint8)], 2)).save(A.TRAVAIL + "/couverture/" + alb, compress_level=3); np.save(A.TRAVAIL + "/couverture/" + alb[:-4] + "_bon.npy", np.where(E >= 0, bon[np.maximum(E, 0)], False)); del B, Rr, C, E
        noms = {}
        for i in np.unique(g[bon]): q = _L.groupes[i]; noms[q["noeud"]] = noms.get(q["noeud"], 0) + int((g[bon] == i).sum())
        print("   noeuds :", noms, flush=True)
