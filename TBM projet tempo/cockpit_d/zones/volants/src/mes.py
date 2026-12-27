# -*- coding: utf-8 -*-
"""Mesures sur les photos calees (cameras de cockpit/recherche/cotes/grand2.json, lues seulement). Repere P du calage <-> repere H du projet."""
import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
COT = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/"
S0 = np.diag([-1., -1., 1.])
w = json.load(open(COT + "grand2.json")); CAMP = {k: np.array(w[k]) for k in "DEABF"}
TH = -w["t"][0]; C, S = np.cos(TH), np.sin(TH); Y0, A0 = 13.5 + w["t"][4], -113.26 + w["t"][5]
def H(P):
    P = np.atleast_2d(np.asarray(P, float)); y, a = P[:, 1] - 13.5, P[:, 2] + 113.26; return np.stack([P[:, 0], Y0 + C * y - S * a, A0 + S * y + C * a], 1)
def Pinv(X):
    X = np.atleast_2d(np.asarray(X, float)); y, a = X[:, 1] - Y0, X[:, 2] - A0; return np.stack([X[:, 0], 13.5 + C * y + S * a, -113.26 - S * y + C * a], 1)
def proj(c, P):
    P = np.atleast_2d(np.asarray(P, float)); M = Rot.from_rotvec(c[3:6]).as_matrix() @ S0; Q = (P - c[:3]) @ M.T; X, Y = Q[:, 0] / Q[:, 2], Q[:, 1] / Q[:, 2]; r2 = X * X + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2
    return np.stack([c[7] + c[6] * X * g, c[8] + c[6] * Y * g], 1)
def rayon(c, uv):
    uv = np.atleast_2d(np.asarray(uv, float)); X = (uv[:, 0] - c[7]) / c[6]; Y = (uv[:, 1] - c[8]) / c[6]; x, y = X.copy(), Y.copy()
    for _ in range(40): r2 = x * x + y * y; g = 1 + c[9] * r2 + c[10] * r2 * r2; x, y = X / g, Y / g
    M = Rot.from_rotvec(c[3:6]).as_matrix() @ S0; d = np.stack([x, y, np.ones(len(x))], 1) @ M; return d / np.linalg.norm(d, axis=1)[:, None]
# --- tout dans H : une camera H = (centre H, matrice M_H, f, cx, cy, k1, k2)
RHP = np.array([[1, 0, 0], [0, C, -S], [0, S, C]])          # d_H = RHP @ d_P
def pH(im, X, cams=CAMP):
    """points H (pouces) -> pixels de la photo im"""
    return proj(cams[im], Pinv(X))
def rH(im, uv, cams=CAMP):
    """pixels -> centre et direction dans H"""
    c = cams[im]; return H(c[:3])[0], rayon(c, uv) @ RHP.T
PLANS = dict(ecran=(-113.18, .1078, 13.53), bandeau=(-113.99, .1078, 19.15), colonne=(-113.12, .1078, 13.52), bas=(-114.58, .4537, 6.83))
def plan(nom, h=0.):
    a0, k, y0 = PLANS[nom]; n = np.array([0, k, -1.]) / np.hypot(1, k); return np.array([0, y0, a0]) + h * n, n
def sur(im, uv, pl, h=0., cams=CAMP):
    """pixels -> points H sur un plan de tole (nom) ou (point, normale) ; h pouces vers le pilote"""
    p0, n = plan(pl, h) if isinstance(pl, str) else pl; o, d = rH(im, uv, cams); k = ((p0 - o) @ n) / (d @ n); return o + d * k[:, None]
def cercle(P2):
    """cercle au mieux dans un plan 2D : centre, rayon, residu rms"""
    P2 = np.asarray(P2, float); A = np.c_[2 * P2, np.ones(len(P2))]; b = (P2 ** 2).sum(1); s = np.linalg.lstsq(A, b, rcond=None)[0]; c = s[:2]; r = np.sqrt(s[2] + c @ c); e = np.linalg.norm(P2 - c, axis=1) - r; return c, r, np.sqrt((e ** 2).mean())
if __name__ == "__main__":
    print("inclinaison P/H %.2f deg" % np.degrees(TH))
    for k in CAMP: print(k, "centre H", H(CAMP[k][:3])[0].round(2), "f %.0f c %.0f %.0f k %.3f %.3f" % tuple(CAMP[k][6:]))
    X = np.array([[12.57, 8.62, -120.18]]); print({k: pH(k, X).round(0).tolist() for k in "DEA"})
