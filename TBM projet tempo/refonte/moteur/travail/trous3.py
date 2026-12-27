# -*- coding: utf-8 -*-
"""Meme calcul que trous2, tache par tache, pour les rayons qui ne passent pas par le puits du train (|x| > 6,2 ou s < 41)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import scene
from scipy import ndimage as N
for c, az, el, d, v in ((-1, 0, 55, 42, V(-8, -4, 50)), (1, 0, 55, 42, V(8, -4, 50)), (-1, 35, 32, 44, V(-9, -3, 46)), (1, 35, 32, 44, V(9, -3, 46))):
    S = ensemble(3.33 if c > 0 else 0, 0 if c > 0 else 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); tri = np.concatenate([s["V"] for s in S]); x, e = np.radians(az), np.radians(el); o = v + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN; H, L = 675, 900; X = scene.lance(tri, regarde(o, v, .60), L, H, "tt"); t = X[..., 0].astype(int); lab, k = N.label(t < 0); bord = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    a = (v - o) / np.linalg.norm(v - o); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); u = np.cross(r, a)
    for q in range(1, k + 1):
        i, j = np.nonzero(lab == q)
        if q in bord or len(i) < 8: continue
        D = a + ((2 * (j + .5) / L - 1) * .60 * L / H)[:, None] * r + ((1 - 2 * (i + .5) / H) * .60)[:, None] * u; P = []
        for y in (-17.0, -20.5): g = (y * IN - o[1]) / D[:, 1]; w = np.median((o + D * g[:, None]) / IN, axis=0); P.append((round(float(w[0]), 1), round(float(-3.85 - w[2]), 1)))
        dehors = abs(P[1][0]) > 6.2 or P[1][1] < 41; print("cote", c, "el", el, "tache %4d px au pixel (%d,%d)" % (len(i), np.median(j), np.median(i)), "a y -17 : (x, s) =", P[0], " a y -20,5 :", P[1], "<-- hors du puits" if dehors else "", flush=True)
