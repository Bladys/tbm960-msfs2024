# -*- coding: utf-8 -*-
"""outils : camera d'une photo -> projection de points H, rayon d'un pixel, intersection avec la peau ; trace de points sur une copie reduite de la photo (dossier d'essais)"""
import sys, os, json, math
FD = os.environ["FDW"]; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, FD); sys.path.insert(0, ICI)
import numpy as np, cotes_aile as G
REF = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
CAMS = json.load(open(ICI + "/cams.json"))
def cam(n): c = dict(CAMS[n]); c["R"] = np.array(c["R"]); c["pos"] = np.array(c["pos"]); return c
def proj(c, X): q = (np.asarray(X, float) - c["pos"]) @ c["R"].T; return np.stack([c["cx"] + c["f"] * q[..., 0] / q[..., 2], c["cy"] + c["f"] * q[..., 1] / q[..., 2]], -1)
def rayon(c, uv): uv = np.atleast_2d(uv).astype(float); d = np.stack([(uv[:, 0] - c["cx"]) / c["f"], (uv[:, 1] - c["cy"]) / c["f"], np.ones(len(uv))], 1) @ c["R"]; return d / np.linalg.norm(d, axis=1, keepdims=True)
def coupe(c, uv, F, t0, t1, n=4000):
    """premier point ou F(P) (distance signee, > 0 dehors) devient negatif le long du rayon"""
    r = []
    for d in rayon(c, uv):
        t = np.linspace(t0, t1, n); P = c["pos"] + t[:, None] * d; f = F(P); i = np.nonzero((f[:-1] > 0) & (f[1:] <= 0))[0]
        if not len(i): r.append([np.nan] * 3); continue
        i = i[0]; k = f[i] / (f[i] - f[i + 1]); r.append(P[i] + k * (P[i + 1] - P[i]))
    return np.array(r)
def dans_aile(P):
    x, y, a = P.T; ba = G.a_ba(x); h = G.y_haut(x, np.minimum(a, ba - 1e-4)); b = G.y_bas(x, np.minimum(a, ba - 1e-4)); f = np.maximum(y - h, b - y); return np.where(a > ba, np.maximum(a - ba, .001), f)
