# -*- coding: utf-8 -*-
"""Ou est la plaquette du logement vide ? Triangles de la planche autour de son centre, et ce qu'il y a derriere."""
import numpy as np, geo as G, rend as R
import vue as V
from PIL import Image
np.set_printoptions(precision=4, suppress=True); c = np.array([-10.93, 19.50, -113.95]) * .0254; print("centre", c)
for lod in (0, 1, 2, 3, 4):
    for nom, mat, T in G.morceaux("TBM960_FUSELAGE", lod):
        m = T.mean(1); q = (np.abs(m[:, 0] - c[0]) < .125) & (np.abs(m[:, 1] - c[1]) < .045) & (m[:, 2] > c[2] - .02) & (m[:, 2] < c[2] + .02)
        if q.any(): n = np.cross(T[q][:, 1] - T[q][:, 0], T[q][:, 2] - T[q][:, 0]); a = np.linalg.norm(n, axis=1); f = n[:, 2] / (a + 1e-12) < -.9; print("LOD", lod, nom, mat, q.sum(), "triangles ; de face %d, aire %.0f cm2, z de %.4f a %.4f ; boite" % (f.sum(), a[f].sum() * 5e3, T[q][f][:, :, 2].min() if f.any() else 0, T[q][f][:, :, 2].max() if f.any() else 0), T[q].reshape(-1, 3).min(0), T[q].reshape(-1, 3).max(0))
D = R.avion(ailes=False); o = np.array([c[0] + .02, c[1] + .06, c[2] - .42]) / .0254; P, X = V.rend(D, o, c / .0254, .33, 1400, 800, "pl"); Image.fromarray(P).save(R.IMG + "/avant_plaquette.jpg", quality=90)
o = np.array([c[0] - .0, c[1] + .16, c[2] - .30]) / .0254; P, X = V.rend(D, o, (c + [0, .0, .08]) / .0254, .55, 1400, 800, "pl"); Image.fromarray(P).save(R.IMG + "/avant_plaquette_haut.jpg", quality=90)
