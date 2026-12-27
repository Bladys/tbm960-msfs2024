# -*- coding: utf-8 -*-
"""Sommets envoyes au jeu : un sommet est ecrit une fois de plus a chaque arete nette et a chaque couture de l'image. numpy seul.

Le module fuselage d'un bloc avait 1,01 sommet par triangle visible ; dont 0,10 pour les petites aretes a 45 degres (chanfreins, filets, facettes de tubes), 0,06 pour les autres aretes nettes, 0,85 pour les ilots de texture,
que seul un nouveau depliage, avec de plus grands ilots, ferait baisser. adoucit() reprend les premieres : l'arete entre deux facettes, dont une plus etroite que 6 mm, devient un arrondi de lumiere."""
import numpy as np
import reduction as RD


def grappes(C, N, tol=2e-3):
    """numero de normale de chaque coin (3 t) : meme sommet et meme normale a tol pres = meme numero. C (t, 3), N (t, 9)."""
    c = C.reshape(-1); n = np.asarray(N, float).reshape(-1, 3); g = np.full(len(c), -1, np.int64); reste = np.arange(len(c))
    while len(reste):
        s = c[reste]; o = np.argsort(s, kind="stable"); r = reste[o]; t = s[o]; deb = np.r_[True, t[1:] != t[:-1]]; chef = r[np.nonzero(deb)[0][np.cumsum(deb) - 1]]; pareil = np.abs(n[r] - n[chef]).max(1) < tol; g[r[pareil]] = chef[pareil]; reste = r[~pareil]
    return g


def adoucit(P, C, N, F, libre, angle=50.0, etroit=.006):
    """nouvelles normales des coins. F : polygone de chaque triangle (unique dans tout le modele) ; libre : triangles dont les normales peuvent changer."""
    X = P[C]; e1, e2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; w = np.cross(e1, e2); l = np.linalg.norm(w, axis=1); G = w / np.maximum(l, 1e-15)[:, None]; cote = np.stack([np.linalg.norm(X[:, (k + 1) % 3] - X[:, k], axis=1) for k in range(3)], 1); haut = l / np.maximum(cote.max(1), 1e-12); g = grappes(C, N); n = len(C)
    a = np.sort(np.stack([C[:, (0, 1)], C[:, (1, 2)], C[:, (2, 0)]], 1).reshape(-1, 2), 1); o = np.lexsort((a[:, 1], a[:, 0])); s = a[o]; pareil = (s[1:] == s[:-1]).all(1); seul = pareil & ~np.r_[False, pareil[:-1]] & ~np.r_[pareil[1:], False]; i, j = o[:-1][seul], o[1:][seul]; ti, tj = i // 3, j // 3      # aretes communes a deux triangles exactement
    ki, kj = i % 3, j % 3; ga, gb = g[3 * ti + ki], g[3 * ti + (ki + 1) % 3]; ha, hb = g[3 * tj + (kj + 1) % 3], g[3 * tj + kj]; tourne = C[ti, ki] == C[tj, kj]; ha, hb = np.where(tourne, hb, ha), np.where(tourne, ha, hb); nette = (ga != ha) | (gb != hb)
    ok = nette & libre[ti] & libre[tj] & (F[ti] != F[tj]) & ((G[ti] * G[tj]).sum(1) > np.cos(np.radians(angle))) & (np.minimum(haut[ti], haut[tj]) < etroit); L = np.r_[np.c_[ga[ok], ha[ok]], np.c_[gb[ok], hb[ok]]]; r = RD.reunis(3 * n, L)[g]
    u = [np.arccos(np.clip(((X[:, (k + 1) % 3] - X[:, k]) * (X[:, (k + 2) % 3] - X[:, k])).sum(1) / np.maximum(cote[:, k] * cote[:, (k + 2) % 3], 1e-15), -1, 1)) for k in range(3)]; p = (np.stack(u, 1) * l[:, None]).reshape(-1); n0 = np.asarray(N, float).reshape(-1, 3); S = np.stack([np.bincount(r, p * n0[:, k], 3 * n) for k in range(3)], 1)[r]; S /= np.maximum(np.linalg.norm(S, axis=1), 1e-15)[:, None]
    change = np.bincount(r, g != r, 3 * n)[r] > 0; change &= ((S * np.repeat(G, 3, 0)).sum(1) > np.cos(np.radians(65))) & ((S * n0).sum(1) > np.cos(np.radians(42))); return np.where(change[:, None], S, n0).reshape(-1, 9).astype(np.float32), int(ok.sum())


def unique(C, N, U, M):
    """(numero de sommet ecrit de chaque coin (t, 3), premier coin de chaque sommet) : un sommet par place, normale, image et matiere."""
    g = grappes(C, N); u = np.round(np.asarray(U, float).reshape(-1, 2) * 262144).astype(np.int64); _, i, k = np.unique(np.c_[C.reshape(-1), g, u, np.repeat(M, 3)], axis=0, return_index=True, return_inverse=True); return k.reshape(-1, 3), i
