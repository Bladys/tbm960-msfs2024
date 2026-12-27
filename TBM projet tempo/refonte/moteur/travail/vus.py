# -*- coding: utf-8 -*-
"""Combien de pixels montre chaque triangle, portes ouvertes : 60 points de vue (30 par cote), a 1,0-1,6 m, en 1600 x 1200. vus.py <debut> <fin>"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import scene
def vues():
    L = []
    for c in (1, -1):
        for az in (-65, -40, -20, 0, 20, 40, 65):
            for el, d in ((-14, 52), (8, 42), (28, 48), (52, 58)): L.append((c, az, el, d))
        L += [(c, 0, 0, 30), (c, 30, 20, 30)]
    return L
def cam(c, az, el, d):
    x, e = np.radians(az), np.radians(el); v = V(c * 9, 2.0, 52 - 7 * np.sin(x)); return v + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN, v
if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2]); S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); tri = np.concatenate([s["V"] for s in S]); W = vues()
    for i in range(a, min(b, len(W))):
        o, v = cam(*W[i]); X = scene.lance(tri, regarde(o, v, .55), 1600, 1200, "u%d" % i); t = X[..., 0].astype(int).ravel(); n = np.bincount(t[t >= 0], minlength=len(tri)); k = np.nonzero(n)[0]; np.savez(TR + "vus_%02d.npz" % i, k=k, n=n[k]); print(i, W[i], len(k), "triangles vus", flush=True)
