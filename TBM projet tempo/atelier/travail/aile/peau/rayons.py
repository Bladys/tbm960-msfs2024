"""outils : rayon d'un pixel d'une photo calee, intersection avec la peau, avec un plan x = x0 ou a = a0"""
import sys, numpy as np; sys.dont_write_bytecode = True
TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/"
sys.path[:0] = [TR + "peau", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import cotes_aile as G, superpose as S
from scipy.optimize import least_squares, brentq
def rayon(p, o, uv, X0=(140, 0, -155)):
    """direction unitaire du rayon qui passe par le pixel uv"""
    d0 = np.array(X0, float) - o; d0 /= np.linalg.norm(d0); e1 = np.cross(d0, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, d0); D = np.linalg.norm(np.array(X0) - o)
    f = lambda q: (p((o + D * (d0 + q[0] * e1 + q[1] * e2))[None])[0] - np.array(uv, float)); r = least_squares(f, [0, 0], x_scale=.01, xtol=1e-14, ftol=1e-14, gtol=1e-14); d = d0 + r.x[0] * e1 + r.x[1] * e2; return d / np.linalg.norm(d)
def sur_peau(o, d, face="h", h=0.0, t0=50, t1=1500):
    """premier point ou le rayon descend sous la peau (d'extrados), a la hauteur h"""
    t = np.linspace(t0, t1, 6000); P = o + t[:, None] * d; ok = (P[:, 0] > 29.6) & (P[:, 0] < 239) ; am, an = G.a_ba(P[:, 0]), G.a_bf(P[:, 0]); ok &= (P[:, 2] < am - .01) & (P[:, 2] > an + .01); y = np.full(len(t), np.nan)
    f = G.y_haut if face == "h" else G.y_bas
    if ok.any(): y[ok] = f(P[ok, 0], P[ok, 2]) + h
    s = P[:, 1] - y; s = s if face == "h" else -s
    k = np.nonzero((s[:-1] > 0) & (s[1:] <= 0))[0]
    if not len(k): return None
    g = lambda q: (o + q * d)[1] - float(f((o + q * d)[0], (o + q * d)[2])) - h; q = brentq(g, t[k[0]], t[k[0] + 1]); return o + q * d
def plan(o, d, k, v): t = (v - o[k]) / d[k]; return o + t * d
