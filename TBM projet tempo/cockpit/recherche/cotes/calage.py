# -*- coding: utf-8 -*-
"""Cale les six vues de synthese du manuel (fig. 7.3.3 a 7.3.8) sur un meme tableau de bord fait de plans. Unites : pouces, repere H."""
import json, sys, numpy as np
from scipy.optimize import least_squares
from bord import *
T = json.load(open("touches.json")); IM = ["632", "644", "628", "640", "636", "648"]
AD = -113.26; YD = 13.50
def rod(w):
    t = np.linalg.norm(w) + 1e-12; k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
S0 = np.diag([-1., -1., 1.])
def proj(c, P):
    """c = [Cx Cy Ca, w1 w2 w3, f, cx, cy]"""
    Q = (np.atleast_2d(P) - c[:3]) @ (rod(c[3:6]) @ S0).T; return np.stack([c[7] + c[6] * Q[:, 0] / Q[:, 2], c[8] + c[6] * Q[:, 1] / Q[:, 2]], 1)
def rayon(c, uv):
    uv = np.atleast_2d(uv); d = np.stack([(uv[:, 0] - c[7]) / c[6], (uv[:, 1] - c[8]) / c[6], np.ones(len(uv))], 1); return d @ (rod(c[3:6]) @ S0)
def sur_plan(c, uv, p0, n):
    d = rayon(c, uv); k = ((np.asarray(p0) - c[:3]) @ n) / (d @ n); return c[:3] + d * k[:, None]
COINS = {"636": {"R": [("hg", 29.8, 199.6), ("hd", 320., 196.), ("bd", 331.5, 395.8)]}, "648": {"R": [("hg", 53.3, 172.8)]}, "628": {"L": [("hg", 403., 252.9), ("bg", 388., 456.5)]}, "640": {"L": [("hg", 400., 285.2)]}, "632": {"L": [("hd", 72.7, 259.8), ("bd", 81.7, 479.9)]}, "644": {"L": [("hd", 79.7, 261.3)], "R": [("hg", 549.9, 261.7)]}}
def q(n, *s): return [ligne(n, *x)[:2] for x in s]
LIG = {("632", "GMC"): q("632", ((170, 174.4), (488, 174.4)), ((501.2, 184), (499.5, 216)), ((172, 229.2), (470, 229.2)), ((158.4, 184), (158.6, 210))),
       ("644", "GMC"): q("644", ((180, 174.5), (505, 174.5)), ((515., 184), (513.5, 218)), ((178, 229.5), (500, 229.6)), ((170.4, 184), (170.6, 214))),
       ("632", "GTC1"): q("632", ((185, 513.3), (300, 513.3)), ((394.2, 535), (393.2, 625)), ((180, 650.3), (260, 650.3)), ((172.5, 530), (168.9, 635))),
       ("632", "GTC2"): q("632", ((410, 512.6), (600, 512.6)), ((614.6, 535), (620, 625)), ((410, 650.4), (590, 650.4)), ((395.5, 540), (395.5, 635))),
       ("644", "GTC1"): q("644", ((186, 519.6), (390, 519.6)), ((406.5, 535), (407.3, 645)), ((185, 661.1), (395, 660.6)), ((178.2, 535), (177.4, 645))),
       ("644", "GTC2"): q("644", ((416, 519.6), (620, 519.6)), ((639.5, 570), (643.5, 640)), ((420, 661.5), (632, 661.6)), ((408.8, 535), (411.3, 645)))}
NOMS = ["Lw", "Lh", "pas", "xs0", "ys", "XL", "XR", "YL", "YR", "aGMC", "tGMC", "xGMC", "yGMC", "aGTC", "tGTC", "xG1", "xG2", "yGTC", "ech"]
W0 = np.array([10.28, 6.43, .80, 0., -3.8, 12.8, -12.8, 13.5, 13.5, -114., 0., -.645, 19.05, -114.2, .42, .6, -7., 6.62, 1.])
C0 = {"632": [0, 24, -155, 0, 0, 0, 1280, 325, 466], "644": [0, 24, -155, 0, 0, 0, 1280, 325, 466], "628": [9, 26, -150, 0, 0, 0, 900, 325, 466], "640": [9, 26, -150, 0, 0, 0, 900, 325, 466], "636": [-9, 26, -150, 0, 0, 0, 900, 325, 466], "648": [-9, 26, -150, 0, 0, 0, 900, 325, 466]}
def gdu(w, e): return {"L": (w[5], w[7]), "M": (0., YD), "R": (w[6], w[8])}[e]
def touche(w, e, k): x, y = gdu(w, e); return [x - (w[3] + (k - 6.5) * w[2]), y + w[4], AD]
def coin(w, e, c): x, y = gdu(w, e); return [x + (w[0] / 2 if "g" in c else -w[0] / 2), y + (w[1] / 2 if "h" in c else -w[1] / 2), AD]
def rect(w, o):
    if o == "GMC": X, Y, A, t, (l, h) = w[11], w[12], w[9], w[10], (10.64, 1.70)
    else: X, Y, A, t, (l, h) = (w[15] if o == "GTC1" else w[16]), w[17], w[13], w[14], (7.38, 4.47)
    l *= w[18]; h *= w[18]; ey = np.array([0, np.cos(t), np.sin(t)]); ex = np.array([1., 0, 0]); c = np.array([X, Y, A]); return [c + ex * l / 2 + ey * h / 2, c - ex * l / 2 + ey * h / 2, c - ex * l / 2 - ey * h / 2, c + ex * l / 2 - ey * h / 2]
def residus(p, det=False):
    w = p[:19]; cam = {n: p[19 + 9 * i:28 + 9 * i] for i, n in enumerate(IM)}; R = []; D = []
    for n in IM:
        c = cam[n]; ks = [k for k in T if k.startswith(n)]; P = np.array([touche(w, k.split("_")[1], int(k.split("_")[2])) for k in ks]); m = np.array([T[k] for k in ks]); r = (proj(c, P) - m); R += list((r / .4).ravel()); D += [(k, *x) for k, x in zip(ks, r)]
        for e in COINS[n]:
            P = np.array([coin(w, e, x[0]) for x in COINS[n][e]]); m = np.array([x[1:] for x in COINS[n][e]]); r = proj(c, P) - m; R += list((r / .8).ravel()); D += [("%s_%s_%s" % (n, e, x[0]), *y) for x, y in zip(COINS[n][e], r)]
        for (nn, o), L in LIG.items():
            if nn != n: continue
            q_ = proj(c, np.array(rect(w, o)))
            for i, (a, b) in enumerate(L):
                u = (b - a) / np.linalg.norm(b - a); nv = np.array([-u[1], u[0]]); r = [(q_[i] - a) @ nv, (q_[(i + 1) % 4] - a) @ nv]; R += [x / .8 for x in r]; D.append(("%s_%s_cote%d" % (n, o, i), *r))
        R += [(c[7] - 325) / 60, (c[8] - 466) / 60]
    R += [(w[0] - 10.28) / .5, (w[1] - 6.43) / .5, (w[18] - 1) / .0005, w[10] / .3]
    return D if det else np.array(R)
if __name__ == "__main__":
    p = np.concatenate([W0] + [np.array(C0[n], float) for n in IM]); s = np.concatenate([np.array([1, 1, .1, .1, .1, 1, 1, 1, 1, 1, .1, 1, 1, 1, .1, 1, 1, 1, .01])] + [np.array([5, 5, 5, .1, .1, .1, 200, 50, 50])] * 6)
    # premiere passe : chaque camera seule, objet fixe
    for i, n in enumerate(IM):
        def f(c, i=i):
            z = p.copy(); z[19 + 9 * i:28 + 9 * i] = c; D = [d for d in residus(z, True) if d[0].startswith(n)]; return np.concatenate([np.array(d[1:]) for d in D] + [[(c[6] - C0[n][6]) / 100, (c[7] - 325) / 20, (c[8] - 466) / 20]])
        r = least_squares(f, p[19 + 9 * i:28 + 9 * i], x_scale=s[19:28], loss="soft_l1", max_nfev=200); p[19 + 9 * i:28 + 9 * i] = r.x; print(n, "cout", round(r.cost, 1), r.x.round(3))
    r = least_squares(residus, p, x_scale=s, loss="soft_l1", max_nfev=400); p = r.x; print("cout", r.cost, r.message)
    for a, b in zip(NOMS, p[:19]): print("%6s %.4f" % (a, b))
    for i, n in enumerate(IM): print(n, p[19 + 9 * i:28 + 9 * i].round(4).tolist())
    J = r.jac; cov = np.linalg.pinv(J.T @ J); print("sigma objet", dict(zip(NOMS, np.sqrt(np.diag(cov))[:19].round(4))))
    D = residus(p, True)
    for d in D:
        if max(abs(x) for x in d[1:]) > 1.0: print("fort", d[0], [round(float(x), 2) for x in d[1:]])
    v = np.concatenate([np.array(d[1:]) for d in D]); print("rms px", np.sqrt((v ** 2).mean()).round(3), "mediane", np.median(np.abs(v)).round(3)); json.dump(p.tolist(), open("calage.json", "w"))
