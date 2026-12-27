# -*- coding: utf-8 -*-
"""Mesures des trappes par les cameras calees : projection et retro-projection."""
import sys, json, math
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"
sys.path.insert(0, W + "src")
import numpy as np, cotes_train as K
np.set_printoptions(precision=2, suppress=True)
CAM = json.load(open(W + "cameras.json")); VUES = json.load(open(W + "vues.json"))


def cam(v):
    q = VUES[v]; c = CAM[q["photo"]]; return np.array(c["R"]), np.array(c["t"]), c["f"], np.array(c["c"]), np.array([q["x0"], q["y0"]]), q["w"]


def proj(v, P):
    R, t, f, c, o, w = cam(v); X = np.asarray(P, float).reshape(-1, 3) @ R.T + t; q = c + f * X[:, :2] / X[:, 2:]; return (q - o) / w * 1172


def rayon(v, p):
    R, t, f, c, o, w = cam(v); q = np.asarray(p, float) / 1172 * w + o; d = np.r_[(q - c) / f, 1.0]; O = -R.T @ t; D = R.T @ d; return O, D / np.linalg.norm(D)


def ferme(c, u, v, a): return np.array([c * (K.x_charniere(a) - u), K.y_ventre(a) + v, a])


def ouvre(c, u, v, a, deg=None): return K._pt(K.m_porte(c, K.ouverture(c) if deg is None else deg), ferme(c, u, v, a))


def coupe_v(vue, p, c, v, deg=None):
    """(u, a) du point de la nappe v = cst de la porte ouverte, vu au pixel p."""
    O, D = rayon(vue, p); M = np.linalg.inv(K.m_porte(c, K.ouverture(c) if deg is None else deg)); o, d = K._pt(M, O), M[:3, :3] @ D
    t = 0.0
    lo, hi = 1.0, 400.0; f = lambda t: (o + t * d)[1] - K.y_ventre((o + t * d)[2]) - v
    ts = np.linspace(lo, hi, 4000); F = np.array([f(x) if -200 < (o + x * d)[2] < -30 else np.nan for x in ts]); k = np.where(np.sign(F[:-1]) * np.sign(F[1:]) < 0)[0]
    if not len(k): return None
    a_, b_ = ts[k[0]], ts[k[0] + 1]
    for _ in range(40):
        m = (a_ + b_) / 2
        a_, b_ = (m, b_) if (f(m) > 0) == (f(a_) > 0) else (a_, m)
    P = o + a_ * d; return np.array([K.x_charniere(P[2]) - c * P[0], P[2]])


def coupe_a(vue, p, c, a, deg=None):
    """(u, v) du point du plan a = cst (porte ouverte), vu au pixel p."""
    O, D = rayon(vue, p); M = np.linalg.inv(K.m_porte(c, K.ouverture(c) if deg is None else deg)); o, d = K._pt(M, O), M[:3, :3] @ D; t = (a - o[2]) / d[2]; P = o + t * d; return np.array([K.x_charniere(a) - c * P[0], P[1] - K.y_ventre(a)])
