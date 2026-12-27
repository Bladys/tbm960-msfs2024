# -*- coding: utf-8 -*-
import numpy as np, itertools, sys, glob
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from scipy.optimize import least_squares, brentq
from points import lis, D
kt = 1.68781; R = 7.583 / 2; RHO0 = .0023769
COEF = [.655 / .659, .7875, 1.14, 1.048, 2.735, .76]
def forces(V, np_, be, rho=RHO0, pales=5, AR=4.5, pente=3.1, cd0=.01, e=.5, ks=1.69, pw=2.0, delta=1.5, thr=1.02, rat=.659, C=None):
    k = COEF if C is None else C; r = k[0] * rat * R; U = np_ * np.pi / 30 * r; W2 = U * U + V * V; ph = np.arctan2(V, U); al = np.radians(be + delta + k[5]) - ph
    st = 1 / (1 + np.abs(ks * al) ** pw); cl = pente * np.sin(al) * np.cos(al) * st; cd = k[2] * cd0 + k[3] * cl * cl / (np.pi * AR * e) + k[4] * np.sin(al) ** 2 * (1 - st); q = .5 * rho * W2 * pales * R * R / AR * k[1]
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * thr, q * r * (cl * np.sin(ph) + cd * np.cos(ph)), np.degrees(al)
def donnees():
    P = np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/points.npy"); P = P[(P[:, 6] > 5) & (P[:, 2] > 1700)]; P = P[~((P[:, 1] < 3) & (P[:, 4] < 1500) & (P[:, 5] < 1000))][::4]
    A = lis(sorted(glob.glob(D + "tenue_Rays_Essai_H3_*.csv"))[-1]); t = A[:, 0]; g = np.gradient(A[:, 2]) ; m = (A[:, 2] > 1850) & (A[:, 6] > 4); B = A[m][::20]
    return P, B
if __name__ == "__main__":
    P, B = donnees(); rh = lambda Z: Z[:, 8] * 3386.39 / (287.05 * (Z[:, 7] + 273.15)) / 515.379
    def r1(C):
        a, b, _ = forces(P[:, 1] * kt, P[:, 2], P[:, 6], rh(P), pales=4, AR=3.6, C=C); c, d, _ = forces(B[:, 1] * kt, B[:, 2], B[:, 6], rh(B), pales=5, AR=4.5, ks=.9, C=C)
        return np.concatenate([(a - P[:, 5]) / 30, (b - P[:, 4]) / 30, (c - B[:, 5]) / 30, (d - B[:, 4]) / 60])
    s = least_squares(r1, COEF, loss="soft_l1"); C = s.x; COEF[:] = list(C); a, b, _ = forces(P[:, 1] * kt, P[:, 2], P[:, 6], rh(P), pales=4, AR=3.6); c, d, _ = forces(B[:, 1] * kt, B[:, 2], B[:, 6], rh(B), pales=5, AR=4.5, ks=.9)
    print("coefficients", np.round(C, 4), "; base : poussee %.0f (biais %.0f), couple %.0f (biais %.0f) ; H3 : poussee %.0f (biais %.0f), couple %.0f" % ((a - P[:, 5]).std(), (a - P[:, 5]).mean(), (b - P[:, 4]).std(), (b - P[:, 4]).mean(), (c - B[:, 5]).std(), (c - B[:, 5]).mean(), (d - B[:, 4]).std()))
    np.save("H:/TBM 980/TBM 960/TBM projet tempo/helice5/coef.npy", C)
