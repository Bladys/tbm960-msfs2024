# -*- coding: utf-8 -*-
"""Antiderapant de l'emplanture gauche (AILE) : revetement brun sali dans Noir_Integral. Sur les images du proprietaire l'aile est uniformement noire : la bande devient noir neutre et garde sa rugosite d'origine (.92), donc son aspect mat.
Deux ilots, propres a l'aile gauche (x 29,8 a 47,0 ; a -144,0 a -132,7) : le dessus et sa tranche. [M] releves par la rugosite >= 200 de tout le reste de la texture."""
import numpy as np

BOITES, MATE = ((3031, 2068, 3431, 2348), (21, 2967, 1340, 2971)), 196                          # u0, v0, u1, v1 des deux ilots (texels de 4096), rugosite mini du revetement


def masque(a, c, marge=110):
    n = a.shape[0]; f = n // c.shape[0]; W = np.zeros((n, n), bool)
    for u0, v0, u1, v1 in BOITES:
        x0, x1, y0, y1 = max(u0 - marge, 0) // f * f, min(u1 + marge, n), max(v0 - marge, 0) // f * f, min(v1 + marge, n); q = np.repeat(np.repeat(c[y0 // f:-(-y1 // f), x0 // f:-(-x1 // f)], f, 0), f, 1)[:y1 - y0, :x1 - x0]; W[y0:y1, x0:x1] |= (q[..., 1] >= MATE) & (q[..., 2] < 32)
    r = a[..., 0].astype(np.int16) - a[..., 2]; D = W.copy(); D[1:] |= W[:-1]; D[:-1] |= W[1:]; E = D.copy(); E[:, 1:] |= D[:, :-1]; E[:, :-1] |= D[:, 1:]; F = E.copy(); F[2:] |= E[:-2]; F[:-2] |= E[2:]; F[:, 2:] |= E[:, :-2]; F[:, :-2] |= E[:, 2:]; return W | (F & (r > 3))                       # frange brune d'un ou deux texels au bord de la marge


def peint(a, c):
    W = masque(a, c); v = a[W].astype(float); h = v.max(1); t = 27. + np.clip((h - h.mean()) * .10, -3, 3); a[W] = np.clip(np.round(np.stack([t, t, t + .6], 1)), 0, 255).astype(np.uint8); print("   antiderapant : %d texels, couleur moyenne %s -> %s" % (W.sum(), v.mean(0).round(1), a[W].mean(0).round(1))); return int(W.sum())
