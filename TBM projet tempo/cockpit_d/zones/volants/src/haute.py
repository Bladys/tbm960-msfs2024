# -*- coding: utf-8 -*-
"""Forme haute de la peau du volant (numpy, sans Blender) : corps, cuir (grain, plis, couture centrale, deux surpiqures, pince), bague, deux coques avec leur ligne de joint.
Ecrit travail/haute.npz : une grille par piece et par corne (0 exterieure, 1 interieure), en mm, repere du demi-volant x > 0 ; fils : points des surpiqures."""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from corrige import *
from scipy.interpolate import make_interp_spline, PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import haute_cuir as HC
def surf(tt, th):
    """surface du tube a des t quelconques (le sens de la section se lit a t = 7)"""
    tt = np.asarray(tt, float); u = np.unique(np.r_[tt, 7.0]); return FV.surf(C, R, ex, u, th)[np.searchsorted(u, tt)]
def pas_t(t0, t1, pas, bords=(1, 1)):
    """rangs a pas constant (mm) entre t0 et t1, serres pres des bords"""
    tt = np.linspace(t0, t1, 600); P = surf(tt, np.radians([90., 180, 270, 0])).mean(1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]; f = np.array([0, .08, .16, .25, .35, .46, .6, .76, .95, 1.2, 1.5, 1.85]); m = np.linspace(2.2 if bords[0] else 0, L - (2.2 if bords[1] else 0), int((L - 4) / pas) + 1); q = np.unique(np.r_[f if bords[0] else [], m, L - f if bords[1] else []]); return np.interp(q, s, tt), q, L
def cadre_tube(tt, na):
    th = np.linspace(0, 2 * np.pi, na, endpoint=False); P = surf(tt, th); return P, normales_ouvertes(P), np.degrees(th)
def normales_ouvertes(P):
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); s = np.sign((n * (P - P.mean(1, keepdims=True))).sum(-1).mean()); return n * s
def arcs(P):
    """longueur d'arc le long de chaque anneau depuis l'angle 0, et tour complet"""
    d = np.linalg.norm(np.roll(P, -1, 1) - P, axis=-1); c = np.cumsum(d, 1); return np.concatenate([np.zeros((len(P), 1)), c[:, :-1]], 1), c[:, -1]
def bruit(rg, forme, sig):
    b = gaussian_filter(rg.standard_normal(forme), sig, mode=("nearest", "wrap")); return b / b.std()
def cuir(graine): return HC.cuir(graine, FV, (pas_t, cadre_tube, arcs, bruit), T_CUIR, T_BAG)
def arrondi_bord(d, r=.42, prof=.55): return -prof * np.clip(1 - d / r, 0, 1) ** 2
def tube_lisse(t0, t1, pas, na, bords, S=None, dec=0.0):
    tt, s, L = pas_t(t0, t1, pas, bords); P, N, th = cadre_tube(tt, na); h = np.full(P.shape[:2], dec)
    if bords[0]: h += arrondi_bord(s)[:, None]
    if bords[1]: h += arrondi_bord(L - s)[:, None]
    if S is not None:                                       # raccord au champ de la tete, progressif
        Q = S.proj(P, 3); w = sst((tt - (t1 - .55)) / .55)[:, None, None]; P = P * (1 - w) + Q * w
    return P + h[..., None] * N
def coque(P, S, k=11):
    """panneau de la tete, dense, bord arrondi sur la ligne de joint"""
    m, n = P.shape[:2]; f = np.array([0, .012, .025, .04, .058, .08, .105, .135, .17, .22, .28, .36, .46, .58, .72, .86]); g = lambda q: np.unique(np.r_[f, np.linspace(1, q - 2, (q - 3) * k + 1), q - 1 - f]); a, b = g(m), g(n); Q = make_interp_spline(np.arange(n), make_interp_spline(np.arange(m), P, k=3, axis=0)(a), k=3, axis=1)(b); B = Q.copy(); In = Q[1:-1, 1:-1]; Q[1:-1, 1:-1] = S.proj(In, 5, 1.0); v, gr = S.val(Q); N = gr / np.maximum(np.linalg.norm(gr, axis=-1, keepdims=True), 1e-9)
    d = np.minimum.reduce([np.linalg.norm(Q - Q[:1], axis=-1), np.linalg.norm(Q - Q[-1:], axis=-1), np.linalg.norm(Q - Q[:, :1], axis=-1), np.linalg.norm(Q - Q[:, -1:], axis=-1)]); return Q + arrondi_bord(d)[..., None] * N, N
if __name__ == "__main__":
    t0 = time.time(); S = Surface(np.load(V + "travail/champ_tete.npz")["f"].astype(float)); z = np.load(V + "travail/grille_bas.npz"); O = {}
    for c in (0, 1): O["cuir%d" % c], O["fils%d" % c], inf = cuir(11 + c); print("cuir", c, O["cuir%d" % c].shape, inf, "points", O["fils%d" % c].shape, "%.0f s" % (time.time() - t0), flush=True)
    O["corps"] = tube_lisse(0, T_CUIR, .9, 260, (0, 1)); O["bague"] = tube_lisse(T_BAG, T_COQ, .5, 260, (1, 1), S, .12); O["pil"], _ = coque(z["pil"].astype(float), S); O["nez"], _ = coque(z["nez"].astype(float), S); print({k: v.shape for k, v in O.items()}, "%.0f s" % (time.time() - t0)); np.savez_compressed(V + "travail/haute_neuf.npz", **{k: v.astype(np.float32) for k, v in O.items()}); import os; os.replace(V + "travail/haute_neuf.npz", V + "travail/haute.npz")
