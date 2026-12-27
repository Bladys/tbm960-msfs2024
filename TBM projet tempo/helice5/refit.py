# -*- coding: utf-8 -*-
"""Refait la formule de pale avec TOUTES les mesures : 4 pales sans CFD, 5 pales ks .9 sans CFD (H3), 4 pales avec CFD (F3), candidate K1 et J1 avec CFD. Cherche comment la cle prop_mod_lift_efficiency_cf agit."""
import sys, glob, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
import optimise2 as o
from points import lis, D
from optimise_cfd import XU, XR, XC, charge
from scipy.optimize import least_squares
kt = 1.68781; R = o.R; A = np.pi * R * R
rho = lambda Z: Z[:, 8] * 3386.39 / (287.05 * (Z[:, 7] + 273.15)) / 515.379
def moy(motif, pas=.5, nmin=1700):
    P = []
    for f in sorted(glob.glob(D + motif)):
        a = lis(f); t = a[:, 0]
        for x in np.arange(t[0] + 1, t[-1] - 1, pas):
            B = a[(t > x - .25) & (t < x + .25)]
            if len(B) < 4: continue
            s = B.std(0)
            if s[2] > 6 or s[4] > 25 or s[5] > 90 or s[6] > .4 or B[:, 2].mean() < nmin or B[:, 6].mean() < 5: continue
            P.append(B.mean(0))
    return np.array(P)
base, H3 = o.donnees()
K1 = moy("tenue_Rays_TBM_960_Complet_Sons_930_1750*.csv"); J1 = moy("tenue_Rays_Essai_J1_*.csv"); F3 = moy("tenue_Rays_Essai_F3_*.csv")
print("base", len(base), "H3", len(H3), "K1", len(K1), "J1", len(J1), "F3", len(F3))
J = [("base", base, dict(pales=4, AR=3.6, cd0=.01, e=.5, ks=1.69, pw=2., thr=1.02), 0, 1.), ("H3", H3, dict(pales=5, AR=4.5, cd0=.01, e=.5, ks=.9, pw=2., thr=1.02), 0, 1.), ("F3", F3, dict(pales=4, AR=3.6, cd0=.01, e=.5, ks=1.69, pw=2., thr=1.02), 1, 1.), ("K1", K1, dict(pales=5, AR=4.5, cd0=.0069, e=.70, ks=2., pw=4., thr=.971), 1, 4.), ("J1", J1, dict(pales=5, AR=4.5, cd0=.0087, e=.61, ks=3., pw=8., thr=.996), 1, 4.)]
def pale(p, V, n, be, rh, c, forme, delta=1.5, pente=3.1, rat=.659):
    r = p[0] * rat * R; U = n * np.pi / 30 * r; W2 = U * U + V * V; ph = np.arctan2(V, U); al = np.radians(be + delta + p[5]) - ph
    st = 1 / (1 + np.abs(c["ks"] * al) ** c["pw"]); cl0 = pente * np.sin(al) * np.cos(al); cl = cl0 * st
    ci = cl * cl / (np.pi * c["AR"] * .5) * (c["e"] / .5) ** p[6]
    if "0" in forme: ci = cl0 * cl0 * (st if "s" in forme else 1) / (np.pi * c["AR"] * .5) * (c["e"] / .5) ** p[6]
    cd = p[2] * c["cd0"] + p[3] * ci + p[4] * np.sin(al) ** 2 * (1 - st); q = .5 * rh * W2 * c["pales"] * R * R / c["AR"] * p[1]
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * c["thr"], q * r * (cl * np.sin(ph) + cd * np.cos(ph)), np.degrees(al)
def air(Z, cfd, p):
    V = Z[:, 1] * kt
    if not cfd: return V, 1.
    rh = rho(Z); vi = .5 * (-V + np.sqrt(V * V + 2 * np.maximum(Z[:, 5], 0) / (rh * A))) / kt; u = vi / (np.maximum(Z[:, 1], 0) + vi)
    return V + (np.interp(u, XU, XR) + charge(vi, u)) * vi * kt * p[7], np.interp(u, XU, XC)
def ecarts(p, forme, detail=False):
    L = []
    for nom, Z, c, cfd, w in J:
        V, cor = air(Z, cfd, p); t, q, al = pale(p, V, Z[:, 2], Z[:, 6], rho(Z), c, forme); t = t * cor
        L.append(w * np.concatenate([(t - Z[:, 5]) / 30, (q - Z[:, 4]) / 30]) * np.sqrt(60 / len(Z)))
        if detail: print("   %-4s poussee %+5.1f %% (dispersion %4.1f)  couple %+5.1f %% (%4.1f)  incidence %.1f a %.1f" % (nom, 100 * np.median(t / Z[:, 5] - 1), 100 * (t / Z[:, 5]).std(), 100 * np.median(q / Z[:, 4] - 1), 100 * (q / Z[:, 4]).std(), al.min(), al.max()))
    return np.concatenate(L)
for forme in ("", "0", "0s"):
    s = least_squares(ecarts, list(o.COEF) + [1., 1.], args=(forme,), loss="soft_l1"); print("forme '%s' cout %.1f" % (forme, s.cost), "rayon %.3f surface %.3f cd0 x%.2f induite x%.2f decrochage %.2f decalage %.2f ; exposant de l'efficacite %+.2f ; air CFD x%.2f" % tuple(s.x)); ecarts(s.x, forme, True); np.save("H:/TBM 980/TBM 960/TBM projet tempo/helice5/refit_%s.npy" % (forme or "n"), s.x)
