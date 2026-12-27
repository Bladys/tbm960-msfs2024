# -*- coding: utf-8 -*-
"""Modele de pale du jeu, ecrit avec les cles de engines.cfg, puis choix des cles pour cinq pales : poussee a l'arret realiste, vol inchange."""
import numpy as np, itertools
from scipy.optimize import least_squares, brentq
kt = 1.68781; R = 7.583 / 2; RHO0 = .0023769
def forces(V, np_, be, rho=RHO0, pales=5, AR=4.5, pente=3.1, cd0=.01, e=.5, ks=1.69, pw=2.0, delta=1.5, thr=1.02):
    r = .655 * R; U = np_ * np.pi / 30 * r; W2 = U * U + V * V; ph = np.arctan2(V, U); al = np.radians(be + delta + .76) - ph
    st = 1 / (1 + np.abs(ks * al) ** pw); cl = pente * np.sin(al) * np.cos(al) * st; cd = 1.14 * cd0 + 1.048 * cl * cl / (np.pi * AR * e) + 2.735 * np.sin(al) ** 2 * (1 - st); q = .5 * rho * W2 * pales * R * R / AR * .7875
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * thr, q * r * (cl * np.sin(ph) + cd * np.cos(ph)), np.degrees(al)
def pousse(V, Q, np_=1925, rho=RHO0, bmin=0.1, **k):
    """le regulateur cherche le calage qui absorbe le couple Q"""
    f = lambda b: forces(V, np_, b, rho, **k)[1] - Q; bs = np.linspace(bmin, 60, 121); y = np.array([f(b) for b in bs]); i = np.where((y[:-1] < 0) & (y[1:] >= 0))[0]
    b = brentq(f, bs[i[0]], bs[i[0] + 1]) if len(i) else bmin; T, q, al = forces(V, np_, b, rho, **k); return T, b, al
BASE = dict(pales=4, AR=3.6)
if __name__ == "__main__":
    P = np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/points.npy"); ok = (P[:, 6] > 5) & (P[:, 2] > 1700); P = P[ok][::9]; rho = P[:, 8] * 3386.39 / (287.05 * (P[:, 7] + 273.15)) / 515.379
    T, Q, _ = forces(P[:, 1] * kt, P[:, 2], P[:, 6], rho, **BASE); print("controle du modele en cles : poussee %.0f lb, couple %.0f (biais %.0f, %.0f) sur %d points" % ((T - P[:, 5]).std(), (Q - P[:, 4]).std(), (T - P[:, 5]).mean(), (Q - P[:, 4]).mean(), len(P)))
    C = 24.42
    # (V kt, couple %, poussee visee, poids)
    B = [(0, 15, 760, 1.2), (0, 37, 1590, 1.2), (0, 69, 2330, 1.2), (0, 100, 2830, 1.5), (40, 100, 2600, 1), (60, 100, 2420, 1), (80, 100, 2230, 1)]
    for v, c in ((113, 100), (125, 100), (142, 100), (182, 100), (209, 100), (234, 100), (104, 45), (104, 54), (135, 28), (135, 57), (183, 43), (183, 35), (260, 100)): B.append((v, c, pousse(v * kt, c * C, **BASE)[0], 2.0))
    noms = ["AR", "cd0", "e", "ks", "pw", "thr"]
    def mk(x): return dict(zip(noms, x))
    def res(x): return [(pousse(v * kt, c * C, **mk(x))[0] - t) / 40 * w for v, c, t, w in B]
    best = None
    for AR, ks, pw in itertools.product((4.5, 5.5), (2.6, 3.4), (3, 6)):
        try: s = least_squares(res, [AR, .012, .5, ks, pw, 1.02], bounds=([3.5, .004, .15, 1.2, 1.5, .9], [7.5, .05, 1.5, 6, 12, 1.25]), diff_step=.01, max_nfev=60)
        except Exception as ex: print(ex); continue
        if best is None or s.cost < best.cost: best = s
        print("depart", AR, ks, pw, "->", " ".join("%s %.3f" % z for z in mk(s.x).items()), " cout %.1f" % s.cost)
    k = mk(best.x); print("CHOIX", k)
    for v, c, t, w in B: a, b = pousse(v * kt, c * C, **k), pousse(v * kt, c * C, **BASE); print("V %3d kt couple %3d %% : visee %5.0f  nouvelle %5.0f (pas %4.1f, incidence %4.1f)   actuelle %5.0f (pas %4.1f)" % (v, c, t, a[0], a[1], a[2], b[0], b[1]))
