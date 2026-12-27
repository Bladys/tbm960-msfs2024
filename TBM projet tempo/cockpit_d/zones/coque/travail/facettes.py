# -*- coding: utf-8 -*-
"""facettes.py [n=24] [json=...] : mesure du socle (facettes_jeu) sur la coque en travail, mais avec les normales de normales.py (par eventail), celles de la livraison."""
import sys; sys.path.insert(0, "../../../socle")
import numpy as np, lu, facettes_jeu, normales as NO
def coins(V, T, seuil=62.0, pas=4e-5):
    X = V[T]; G = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ar = np.linalg.norm(G, axis=1); U = G / np.maximum(ar, 1e-18)[:, None]; a = np.roll(X, -1, 1) - X; b = np.roll(X, 1, 1) - X; an = np.arccos(np.clip((a * b).sum(2) / np.maximum(np.linalg.norm(a, axis=2) * np.linalg.norm(b, axis=2), 1e-18), -1, 1)).ravel()
    _, r = np.unique(np.round(X.reshape(-1, 3) / pas).astype(np.int64), axis=0, return_inverse=True); C = NO.eventails(r.ravel(), np.repeat(np.arange(len(T)), 3), an, ar, U, np.broadcast_to(np.asarray(seuil, float), (len(T),))); l = np.linalg.norm(C, axis=1); return np.where((l > 1e-15)[:, None], C / np.maximum(l, 1e-15)[:, None], np.repeat(U, 3, 0)).reshape(-1, 3, 3)
if __name__ == "__main__":
    e = ([float(a[6:]) for a in sys.argv if a.startswith("ecart=")] or [.0012])[0]; m0 = facettes_jeu.mesure; facettes_jeu.mesure = lambda P, S, im=None, seuil=3.0: m0(P, S, im, seuil, ecart=e)
    lu.normales = coins; n = int(([a[2:] for a in sys.argv if a.startswith("n=")] or [24])[0]); P = lu.avec_coque(lu.charge()); R = facettes_jeu.tout(P, ("coque",), "non")
    for z, r in R.items():
        print({k: v for k, v in r.items() if not isinstance(v, list)})
        for k, v in r.items():
            if isinstance(v, list):
                print(k); [print("  ", x) for x in v[:n]]
