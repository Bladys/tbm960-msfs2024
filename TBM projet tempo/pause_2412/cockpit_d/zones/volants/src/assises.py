# -*- coding: utf-8 -*-
"""Hauteur de la peau sous chaque platine, sous l'ecusson, au fond du creux du doigt."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from corrige import *
from cotes import *
def rep(o, z, x=(-1, 0, 0)):
    z = np.asarray(z, float) / np.linalg.norm(z); x = np.asarray(x, float); x = x - (x @ z) * z; x /= np.linalg.norm(x); return np.asarray(o, float), x, np.cross(z, x), z
def hauteur(S, o, d, a=12., b=-16.):
    """premiere rencontre en descendant de a vers b le long de d ; nan si rien"""
    z = np.linspace(a, b, 141); P = o[:, None] + z[None, :, None] * d; q = uvh(P); ok = ((q > MIN) & (q < MAX)).all(-1); v, _ = S.val(P.reshape(-1, 3)); v = np.where(ok, v.reshape(P.shape[:2]), 9); k = (v < 0).argmax(1); return np.where((v < 0).any(1), z[k], np.nan)
if __name__ == "__main__":
    S = Surface(np.load(V + "travail/champ_tete.npz")["f"].astype(float)); th = np.radians(np.arange(0, 360, 45))
    for nom, (c, n, d) in dict(DISC=DISC, CWS=CWS, CHECK=CHECK, TRIM=TRIM).items():
        o, x, y, z = rep(c, n)
        for r in (0, 5, d / 2, d / 2 + 2, d / 2 + 5): P = o + r * (np.cos(th)[:, None] * x + np.sin(th)[:, None] * y); print("%-6s r %.1f : %s" % (nom, r, hauteur(S, P, z).round(1)))
    q = np.load(V + "travail/peau_base.npz"); D = q["P"].astype(float); td = q["td"]; o, x, y, z = rep(BADGE_C, BADGE_N); X = D[td < 4.2].reshape(-1, 3); X = np.vstack([X, X * [-1, 1, 1]]); L = (X - o) @ np.stack([x, y, z], 1); a = np.arctan2(L[:, 1] / 21.4, L[:, 0] / 45.3); rr = np.hypot(L[:, 0] / 45.3, L[:, 1] / 21.4)
    for k in (.0, .5, .9, 1.0, 1.08, 1.2, 1.4): print("ecusson x%.2f :" % k, [None if not (m := (np.abs(rr - k) < .05) & (np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < .25) & (L[:, 2] > -45)).any() else float(L[m, 2].max().round(1)) for t in th])
    for sx, y0 in ((1, 84), (1, 92), (1, 76)):
        for xx in (110, 115, 120, 125): P = np.array([[xx, y0, 90.]]); d = np.array([0, 0, 1.]); h = hauteur(S, np.array([[xx, y0, 0.]]), d, 90, 0); Q = np.array([[xx, y0, h[0]]]); v, g = S.val(Q); print("nez x %d y %d : a %.1f normale %s" % (xx, y0, h[0], (g[0] / np.linalg.norm(g[0])).round(2)))
