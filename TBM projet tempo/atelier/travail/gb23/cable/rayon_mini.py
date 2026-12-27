# -*- coding: utf-8 -*-
"""Rayon de courbure le plus petit de l'axe du cable, sur la peau deformee, hors du passe-cable, a chaque instant de la course."""
from commun_cable import *
import sys
import mouvement as K, mouv_gb23_cable as C
from peau import tube
P = tube(); m, n = P.shape[:2]; R = []
for v in np.linspace(0, 1, 201):
    c = K.deforme("CABLE", v, P.reshape(-1, 3)).reshape(m, n, 3).mean(1); ok = c[:, 2] < G.BOUCHE[2] - .3; c = c[ok]; l = np.linalg.norm(np.diff(c, axis=0), axis=1); k = np.r_[True, l > .05]; c = c[k]
    a, b, d = c[:-2], c[1:-1], c[2:]; u, w = b - a, d - b; s = np.linalg.norm(np.cross(u, w), axis=1) / 2; r = np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) * np.linalg.norm(d - a, axis=1) / np.maximum(4 * s, 1e-9); i = int(np.argmin(r)); R.append((r[i] * 25.4, v, np.round(b[i] * 25.4).astype(int).tolist()))
print("mini sur la course : %.0f mm a cable %.3f en %s" % min(R)); print({round(v, 2): round(r) for r, v, _ in R[::10]})
