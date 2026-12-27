# -*- coding: utf-8 -*-
"""Ou passent les rayons qui traversent le compartiment : point ou ils sortent du ventre (y = -20,5 in), compare a l'ouverture du puits du train."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import scene
from scipy import ndimage as N
for c, az, el, d, v in ((1, 35, 32, 44, V(9, -3, 46)), (1, 0, 55, 42, V(8, -4, 50)), (1, 0, 10, 46, V(9, 0, 50)), (-1, 35, 32, 44, V(-9, -3, 46)), (-1, 0, 55, 42, V(-8, -4, 50)), (-1, 0, 10, 46, V(-9, 0, 50))):
    S = ensemble(3.33 if c > 0 else 0, 0 if c > 0 else 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); tri = np.concatenate([s["V"] for s in S]); x, e = np.radians(az), np.radians(el); o = v + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN; H, L = 675, 900; X = scene.lance(tri, regarde(o, v, .60), L, H, "tt"); t = X[..., 0].astype(int); lab, k = N.label(t < 0); bord = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); m = (t < 0) & ~np.isin(lab, list(bord)); i, j = np.nonzero(m)
    a = (v - o) / np.linalg.norm(v - o); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); u = np.cross(r, a); D = a + ((2 * (j + .5) / L - 1) * .60 * L / H)[:, None] * r + ((1 - 2 * (i + .5) / H) * .60)[:, None] * u; g = (-20.5 * IN - o[1]) / D[:, 1]; P = (o + D * g[:, None]) / IN; b = g > 0; s = -3.85 - P[:, 2]; print("cote", c, "az", az, "el", el, "pixels", len(i), "vers le bas", int(b.sum()), "sortie au ventre : x de %.1f a %.1f, s de %.1f a %.1f (mediane x %.1f s %.1f)" % (P[b, 0].min(), P[b, 0].max(), s[b].min(), s[b].max(), np.median(P[b, 0]), np.median(s[b])) if b.any() else "", flush=True)
