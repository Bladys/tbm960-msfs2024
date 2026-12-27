# -*- coding: utf-8 -*-
"""Les 101 formes du cable (une par image de l'animation), longueur dehors croissante ; rangees dans formes101.pkl"""
from etats import *
from scipy.interpolate import PchipInterpolator
from concurrent.futures import ProcessPoolExecutor
R = np.load(T + "longueurs.npy"); LV = PchipInterpolator(R[:, 0], R[:, 1])


def suite(bornes):
    i0, i1 = bornes; X = None; out = []; v0 = i0 / 100
    for i in range(i0, i1 + 1):
        v = i / 100; L = float(LV(v))
        if X is None:                                                                # depart : la meme chose par etapes depuis une fleche moderee
            for q in np.linspace(.90, 1, 4) if v > .3 else (1.,): X, h, e = solve(*bouts(v), max(L * q, 1.004 * np.linalg.norm(bouts(v)[0] - DEP)) if v > .3 else L, X)
        X, h, e = solve(*bouts(v), L, X); out.append((v, L, h, X.copy(), e))
    return out


if __name__ == "__main__":
    import time; t = time.time()
    with ProcessPoolExecutor(4) as ex: S = sum(ex.map(suite, [(0, 25), (26, 50), (51, 75), (76, 100)]), [])
    pickle.dump(S, open(T + "formes101.pkl", "wb")); H = np.array([[v, L, X[:, 1].min() * 25.4, rayon(X, h).min() * 25.4, e] for v, L, h, X, e in S]); print("%.0f s ; ecart max %.4f ; rayon min %.0f mm a cable %.2f ; point bas min %.0f mm a %.2f" % (time.time() - t, H[:, 4].max(), H[:, 3].min(), H[H[:, 3].argmin(), 0], H[:, 2].min(), H[H[:, 2].argmin(), 0]))
    # continuite d'une image a la suivante, a meme distance de la fiche
    g = np.linspace(0, 27, 28); Q = np.array([[np.interp(g, h * np.arange(len(X)), X[:, k]) for k in range(3)] for v, L, h, X, e in S]).transpose(0, 2, 1); d = np.linalg.norm(np.diff(Q, axis=0), axis=2).max(1); dd = np.abs(np.diff(Q, 2, axis=0)).max((1, 2)); print("pas max entre images %.2f in ; saut max du pas %.3f in a cable %.2f" % (d.max(), dd.max(), (dd.argmax() + 1) / 100)); print("bas", np.round(H[::10, 2]), "L", np.round(H[::10, 1], 1))
