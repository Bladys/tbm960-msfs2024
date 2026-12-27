# -*- coding: utf-8 -*-
"""Coupe d'une pedale dans le plan (hauteur, vers le nez) : le frein serre de 0 a 15 degres ne doit faire toucher ni les deux semelles, ni le bloc et la plaque ; donne le jeu le plus petit."""
import re, numpy as np, math
s = open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src/pedales.py", encoding="utf8").read(); g = {}
for n in ("HAUT_P", "DOS_HAUT", "BAS_P", "DOS_BAS"): g[n] = np.array(eval(re.search(r"^%s = (\[.*?\)\])" % n, s, re.M).group(1)), float)
H_, B_ = np.vstack([g["HAUT_P"], g["DOS_HAUT"][::-1]]), np.vstack([g["BAS_P"], g["DOS_BAS"][::-1]])
def pts(P, n=60): Q = np.roll(P, -1, 0); return np.vstack([P + (Q - P) * t for t in np.linspace(0, 1, n, endpoint=False)])
def dedans(P, q):
    x, y = q[:, 0], q[:, 1]; r = np.zeros(len(q), bool); Q = np.roll(P, -1, 0)
    for (a, b), (c, d) in zip(P, Q): k = ((b > y) != (d > y)); r ^= k & (x < (c - a) * (y - b) / np.where(d == b, 1e-9, d - b) + a)
    return r
for signe in (1, -1):
    L = []
    for t in range(0, 16): a = math.radians(t * signe); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); h = H_ @ R.T; p, b = pts(h), pts(B_); d = np.sqrt(((p[:, None] - b[None]) ** 2).sum(-1)); L.append((t, round(float(d.min()), 2), int(dedans(B_, p).sum() + dedans(h, b).sum())))
    print("sens", signe, "(angle, jeu mm, points dedans)", L)
