# -*- coding: utf-8 -*-
"""Lisere rouge des ailettes de bout d'aile : bande enroulee autour du bord d'attaque, qui nait en pointe juste apres le phare, s'elargit au coude et file jusqu'au bout.
Definition : points de la peau a moins de demi(s) pouces de la courbe du bord d'attaque (s : abscisse le long de cette courbe). Bord net et regulier, memes textures pour les deux ailes."""
import numpy as np
import avion as A, decor as D, uvmap as U

X0 = 243.; ROUGE = D.lin(D.ROUGE).astype(np.float32)


def coupe(P, o, b):
    """intersection des triangles avec le plan passant par o (x, y) et contenant l'axe a et la direction b : points (t le long de b, a)"""
    n = np.array([-b[1], b[0]]); h = (P[:, :, 0] - o[0]) * n[0] + (P[:, :, 1] - o[1]) * n[1]; S = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        m = h[:, i] * h[:, j] < 0; f = (h[m, i] / (h[m, i] - h[m, j]))[:, None]; q = P[m, i] * (1 - f) + P[m, j] * f; S.append(np.c_[(q[:, 0] - o[0]) * b[0] + (q[:, 1] - o[1]) * b[1], q[:, 2]])
    return np.concatenate(S)


def lisse(q, k):
    """moyenne glissante a bouts fixes"""
    q = q.copy()
    for _ in range(k): q[1:-1] = .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]
    return q


def bord_attaque(P, n=90):
    """courbe 3D du bord d'attaque de l'ailette gauche, de l'aile (x = X0) jusqu'au bout"""
    haut = P[:, :, 1].max(); Q = np.array([239.5, haut - 1.]); B = []
    for th in np.radians(np.linspace(-88, -1, n)):
        b = np.array([np.cos(th), np.sin(th)]); c = coupe(P, Q, b); c = c[(c[:, 0] > 1.) & (c[:, 0] < 40)]
        if len(c): i = np.argmax(c[:, 1]); B.append([Q[0] + b[0] * c[i, 0], Q[1] + b[1] * c[i, 0], c[i, 1]])
    B = np.array(B)
    B = B[B[:, 0] > 244.6]; n = len(B)                                                      # avant : le verre du phare trouble la coupe
    for tour in range(4):
        B = lisse(B, 6); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; s = np.linspace(0, L[-1], n); B = np.stack([np.interp(s, L, B[:, k]) for k in range(3)], 1); N = []
        for i in range(n):
            t = B[min(i + 1, n - 1), :2] - B[max(i - 1, 0), :2]; t /= np.linalg.norm(t); b = np.array([t[1], -t[0]]); c = coupe(P, B[i, :2], b); c = c[np.abs(c[:, 0]) < 3.]
            if len(c): j = np.argmax(c[:, 1]); N.append([B[i, 0] + b[0] * c[j, 0], B[i, 1] + b[1] * c[j, 0], c[j, 1]])
        B = np.array(N); n = len(B)
    return lisse(B, 4)


def demi(s, S):
    """demi-largeur de la bande sur la peau (pouces) a l'abscisse s ; S : longueur totale"""
    f = D.monotone((0, 1.5, 3.5, 6.5, 10.0, 14.0, 19.0, 26.0, S - .2), (0, .22, .55, .98, 1.26, 1.32, 1.10, .84, .60)); return np.where((s > 0) & (s <= S + 5), f(np.clip(s, 0, S - .2)), 0)


def peint(a, c, L, sur=4, marge=20, bavard=True):
    """a : ALBD AILE (4096) modifie sur place"""
    n = a.shape[0]; G = [i for i, g in enumerate(L.groupes) if g["alb"] == "TBM960_AILE_ALBD.png"]; m = np.isin(L.g, G); P, UV = L.P[m], L.UV[m]; import peintre
    z = P[:, :, 0].max(1) > X0 - 6; B = bord_attaque(P[z].astype(float)); B = B[B[:, 0] > X0]; i0 = np.argmax(B[:, 0] > DEBUT); B = B[i0:]; Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; S = Ls[-1]; C = U.remplit(UV, n); M, ok = peintre.affines(P, UV)
    lo, hi = P.min(1), P.max(1); d = np.full(len(P), 1e9)
    for q in B[::2]: d = np.minimum(d, np.linalg.norm(np.clip(q, lo, hi) - q, axis=1))
    bon = ok & (d < 2.6); E = peintre.etend_vite(C, marge, bon); yy, xx = np.nonzero((E >= 0) & bon[np.maximum(E, 0)]); o = (np.arange(sur) + .5) / sur; du, dv = [q.ravel() / n for q in np.meshgrid(o, o)]; tot = 0; LINa = D.lin(np.arange(256)).astype(np.float32); A0, V = B[:-1], np.diff(B, axis=0); vv = (V ** 2).sum(1)
    for k in range(0, len(yy), 4000):
        y, x = yy[k:k + 4000], xx[k:k + 4000]; t = M[E[y, x]]; u, v = x[:, None] / n + du, y[:, None] / n + dv; p = (u[..., None] * t[:, None, 0] + v[..., None] * t[:, None, 1] + t[:, None, 2]).reshape(-1, 3); w = np.clip(((p[:, None] - A0) * V).sum(2) / vv, 0, 1); e = np.linalg.norm(p[:, None] - (A0 + w[..., None] * V), axis=2); j = e.argmin(1); s = Ls[j] + w[np.arange(len(p)), j] * np.sqrt(vv[j]); co = p[:, :2] - (A0[j, :2] + w[np.arange(len(p)), j][:, None] * V[j, :2]); cote = co[:, 0] * V[j, 1] - co[:, 1] * V[j, 0] > 0; r = (e[np.arange(len(p)), j] < demi(s, S) * np.where(cote, 1.55, 1.0)).reshape(len(y), -1).mean(1).astype(np.float32)[:, None]
        g = r[:, 0] > 0; q = LINa[a[y[g], x[g]]] * (1 - r[g]) + ROUGE * r[g]; a[y[g], x[g]] = np.round(np.where(q <= .0031308, q * 12.92, 1.055 * np.power(np.maximum(q, 1e-9), 1 / 2.4) - .055) * 255).astype(np.uint8); tot += int(g.sum())
    if not tot: A.alerte("ailette : aucun texel rouge pose, a regarder")
    if bavard and tot:
        q = np.linalg.norm(M[E[yy, xx]][:, 0], axis=1); print("   ailette : bord d'attaque de (%.1f, %.1f, %.1f) a (%.1f, %.1f, %.1f), %.1f po ; %d texels rouges, finesse %.1f texels/po" % (*B[0], *B[-1], S, tot, n / np.median(q)))
    return B, Ls


DEBUT = 245.1
if __name__ == "__main__":
    L = A.complet(modules=("TBM960_AILE_GAUCHE",), garde=lambda a, b, c, d: d == "TBM960_AILE_ALBD.png"); z = L.P[:, :, 0].max(1) > X0 - 6; print("triangles du bout d'aile", z.sum(), "x max %.1f y max %.1f" % (L.P[z][..., 0].max(), L.P[z][..., 1].max())); B = bord_attaque(L.P[z].astype(float)); print(len(B)); print(np.round(B[::5], 2))
