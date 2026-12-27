# -*- coding: utf-8 -*-
"""Peau du demi-volant (x > 0), en mm, repere local (x gauche, y haut, a nez). Forme calee sur les photos, puis creux du pouce, cuvette, sieges des platines, cuir, bague, rainures.
haut() : grille dense pour la forme haute ; bas() : grille reguliere de quadrangles pour la forme basse. Export : travail/peau.npz"""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
import numpy as np
from scipy.interpolate import RBFInterpolator, PchipInterpolator, LinearNDInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.spatial import cKDTree
import forme_volant as FV
V = FV.V; j = json.load(open(V + "travail/forme_volant.json")); C, R, ex = (np.array(j[k]) for k in ("C", "R", "ex")); TF = FV.TF; LI = json.load(open(V + "travail/lignes.json"))
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def nrm(elev, ext): e, x = np.radians(elev), np.radians(ext); return np.array([np.sin(x), np.sin(e) * np.cos(x), -np.cos(e) * np.cos(x)])
# platines, moyenne des deux cornes (x > 0) : centre, normale, diametre
PL = dict(disc=(np.array([133.35, 102.9, 1.0]), nrm(38.4, -4.0), 22.4), cws=(np.array([125.9, 84.35, -15.6]), nrm(43.4, -5.2), 19.6), chk=(np.array([101.15, 112.9, 25.65]), nrm(15.5, 1.0), 22.4), trim=(np.array([100.85, 113.2, 25.8]), nrm(13.5, 0.0), 30.0))
T_CUIR, T_BAG, T_COQ = 4.05, 8.97, 9.55          # bord bas du cuir, haut du cuir (bas de la bague), haut de la bague (bas de la coque)
c0, n0 = PL["chk"][0], PL["chk"][1]; e1 = unit(np.array([1., 0, 0]) - n0[0] * n0); e2 = np.cross(e1, n0); e2 *= np.sign(e2[1])
uvh = lambda P: np.stack([(P - c0) @ e1, (P - c0) @ e2, (P - c0) @ n0], -1)
sst = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))

# ------------------------------------------------------------------ grille dense de base, sans repli
ND, NA = 901, 480; td = np.r_[np.linspace(0, TF - 1, 801), TF - np.cos(np.linspace(0, np.pi / 2, 101))[1:]]; ad = np.linspace(0, 2 * np.pi, NA, endpoint=False)
def lisse(P, w, n):
    """relaxation locale (poids w) : enleve les replis sans toucher au reste"""
    for _ in range(n):
        L = (np.roll(P, 1, 1) + np.roll(P, -1, 1)) / 2; T = P.copy(); T[1:-1] = (P[2:] + P[:-2]) / 2; P = P + w[..., None] * (.5 * (L + T) - P)
    return P
def normales(P):
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); n[-1] = n[-2].mean(0); L = np.linalg.norm(n, axis=-1, keepdims=True); n = n / np.maximum(L, 1e-9); s = np.sign((n * (P - P.mean(1, keepdims=True))).sum(-1).mean()); return n * s
def base():
    P = FV.surf(C, R, ex, td, ad); A, T = np.meshgrid(np.degrees(ad), td); w = sst((T - 10.6) / .6) * sst((12.9 - T) / .7) * sst((A - 195) / 20) * sst((315 - A) / 20); w = np.maximum(w, .0)
    P = lisse(P, w, 900); w2 = .5 * sst((T - 9.7) / 1.) * sst((A - 185) / 15) * sst((345 - A) / 15); P = lisse(P, w2, 250)
    # dessus de la tete cote pilote : hauteur h(u, v) au-dessus du plan de la platine CHECK
    q = uvh(P); u, v, h = q[..., 0], q[..., 1], q[..., 2]; conf = (T > 9.6) & (T < 14.93) & (((A < 22) | (A > 340)) | ((A > 146) & (A < 188)) | ((T < 10.0) & (A < 188))); ii = np.nonzero(conf.ravel())[0]; ii = ii[::max(1, len(ii) // 900)]; S = np.c_[u.ravel()[ii], v.ravel()[ii]]; H = h.ravel()[ii]
    def siege(nom, r=9.0, m=8):
        c, n, _ = PL[nom]; a = unit(np.cross([0, 1, 0], n)); b = np.cross(n, a); return np.array([c + k * r * (np.cos(t) * a + np.sin(t) * b) - .3 * n for k in (0, .6, 1.) for t in np.linspace(0, 2 * np.pi, m, endpoint=False)])
    sd = np.concatenate([uvh(siege("disc", 11.5)), uvh(siege("cws", 10.0))])
    ctl = np.array([(0, -17.5, 5.2), (17.5, 0, 6.5), (12.5, -12.5, 7.5), (-12.5, -12.5, 5.0), (-17.5, 0, 3.4), (0, 17.0, 2.6), (12.2, 12.2, 4.2), (-12, 12, 2.2), (8, -25, 11.0), (11, -37.5, 21.5), (17, -23, 14.5), (23.5, -4.5, 12.0), (0, -27, 11.0), (1, -21, 7.8), (18, -36, 25.5), (5, -33, 17.0)], float)
    X = np.r_[S, sd[:, :2], ctl[:, :2]]; Y = np.r_[H, sd[:, 2], ctl[:, 2]]; sm = np.r_[np.full(len(S), 6.), np.full(len(sd), .05), np.full(len(ctl), 1.5)]; f = RBFInterpolator(X, Y, kernel="thin_plate_spline", smoothing=sm)
    m = (T > 9.6) & (A > 2) & (A < 176); w = sst((T - 9.62) / .75) * sst((A - 4) / 26) * sst((174 - A) / 30); w = np.where(T > 14.55, w * 1.0, w); hh = h.copy(); hh[m] = f(np.c_[u[m], v[m]]); P = P + (w * (hh - h))[..., None] * n0
    return P, T, A
def cuvette(P, N=None):
    """cuvette de la platine CHECK / trim et sieges plans des quatre platines"""
    q = uvh(P); r = np.hypot(q[..., 0], q[..., 1]); av = q[..., 2] > -14; w = sst((18.4 - r) / 3.4); P = P + (np.where(av, w * (-1.0 - q[..., 2]), 0))[..., None] * n0
    for nom, r1, r2 in (("disc", 11.6, 16.5), ("cws", 10.2, 14.0)):
        c, n, _ = PL[nom]; d = P - c; h = d @ n; r = np.linalg.norm(d - h[..., None] * n, axis=-1); w = sst((r2 - r) / (r2 - r1)) * (np.abs(h) < 9); P = P + (w * (-.35 - h))[..., None] * n
    return P
def ech(P, t, a):
    """echantillonne la grille dense aux parametres (t, angle en degres)"""
    i = np.interp(t, td, np.arange(ND)); k = (np.asarray(a) % 360) / 360 * NA; Q = np.concatenate([P[:, -4:], P, P[:, :5]], 1); return np.stack([map_coordinates(Q[..., c], [np.broadcast_to(i, k.shape), k + 4], order=1, mode="nearest") for c in range(3)], -1)
if __name__ == "__main__":
    import time; t0 = time.time(); P, T, A = base(); P = cuvette(P); N = normales(P); np.savez_compressed(V + "travail/peau_base.npz", P=P.astype(np.float32), N=N.astype(np.float32), td=td, ad=ad); print("base %.1f s" % (time.time() - t0))
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1); s = (N[1:-1] * np.gradient(N, axis=0)[1:-1]).sum(); print("repli :", ((normales(P) * (P - P.mean(1, keepdims=True))).sum(-1) < -.3 * np.linalg.norm(P - P.mean(1, keepdims=True), axis=-1)).sum())
