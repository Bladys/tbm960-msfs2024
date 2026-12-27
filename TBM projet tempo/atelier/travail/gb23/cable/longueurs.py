# -*- coding: utf-8 -*-
"""Longueur dehors a chaque etat : celle qui met le point bas a la hauteur voulue ; croissante."""
from etats import *
VV = np.r_[0, .02, .04, .06, .08, .1, .12, .15, .2, .25, .3, .35, .4, .45, .5, .55, .6, .65, .7, .74, .78, .82, .86, .9, .95, 1]
HB = np.interp(VV, [0, .06, .12, .2, .3, .5, .72, .82, 1], [264, 268, 285, 270, 245, 215, 200, 196, 191.5])      # hauteur voulue de l'axe au point bas, mm
if __name__ == "__main__":
    X = None; L = 28.0; R = []
    for v, hb in zip(VV, HB):
        b = bouts(v); d = np.linalg.norm(b[0] - b[2]); f = {}
        def bas(L):
            global X; Y, h, e = solve(*b, L, X); f[L] = (Y, h, e); return Y[:, 1].min() * 25.4 - hb
        a, fa = L, bas(L); c = L + (.6 if fa > 0 else -.6); fc = bas(c)
        for _ in range(8):
            if abs(fc) < .5: break
            n = c - fc * (c - a) / (fc - fa) if abs(fc - fa) > 1e-6 else c + .5; n = float(np.clip(n, c - 8, c + 8)); a, fa = c, fc; c, fc = n, bas(n)
        L = c; X, h, e = f[L]; r = rayon(X, h); R.append((v, L, X[:, 1].min() * 25.4, r.min() * 25.4, X[int(np.argmin(r)) + 1, 2] * 25.4, e, X[:, 2].max() * 25.4)); print("cable %.2f  L %.2f  point bas %.0f  rayon min %.0f (a %.0f)  ecart %.3f  a max %.0f" % R[-1], flush=True)
    np.save(T + "longueurs.npy", np.array(R))
