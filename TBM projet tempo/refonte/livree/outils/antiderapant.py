# -*- coding: utf-8 -*-
"""Antiderapant de l'emplanture gauche (AILE) : revetement brun sali dans Noir_Integral. Sur les images du proprietaire l'aile est uniformement noire : la bande devient noir neutre et garde sa rugosite d'origine (.92), donc son aspect mat.
25/12/2026 : la bande se retrouve par sa place sur l'avion (boite en pouces) et sa rugosite, plus par des texels : la planche AILE est redecoupee par la refonte des ailes."""
import numpy as np
import avion as A, uvmap as U, noircir as Z

BOITE, MATE = ((28.5, 48.5), (-40., 20.), (-145.5, -131.)), 196                                # bande relevee : x 29,8 a 47,0, a -144,0 a -132,7 (dessus et tranche) ; rugosite mini du revetement


def masque(a, c, L, alb="TBM960_AILE_ALBD.png", marge=110):
    n = a.shape[0]; f = n // c.shape[0]; G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; m = np.isin(L.g, G); lo, hi = L.P[m].min(1), L.P[m].max(1); z = np.all([(hi[:, k] > BOITE[k][0]) & (lo[:, k] < BOITE[k][1]) for k in range(3)], 0)
    C = U.remplit(L.UV[m], n); K = Z.etend(C, 16); ch = z[np.maximum(K, 0)] & (K >= 0); del C, K; W = ch & np.repeat(np.repeat((c[..., 1] >= MATE) & (c[..., 2] < 32), f, 0), f, 1)
    r = a[..., 0].astype(np.int16) - a[..., 2]; F = Z.dilate(W, 3); return W | (F & (r > 3))      # frange brune d'un a trois texels au bord


def peint(a, c, L):
    W = masque(a, c, L)
    if not W.any(): A.alerte("antiderapant : aucun texel rugueux dans la boite, a regarder"); return 0
    v = a[W].astype(float); h = v.max(1); t = 27. + np.clip((h - h.mean()) * .10, -3, 3); a[W] = np.clip(np.round(np.stack([t, t, t + .6], 1)), 0, 255).astype(np.uint8); print("   antiderapant : %d texels, couleur moyenne %s -> %s" % (W.sum(), v.mean(0).round(1), a[W].mean(0).round(1))); return int(W.sum())
