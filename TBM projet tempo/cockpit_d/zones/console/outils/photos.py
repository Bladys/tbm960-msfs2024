# -*- coding: utf-8 -*-
"""Cameras calees des cinq photos (T/cockpit/recherche/cotes) : passage H (pouces) <-> pixels. Lecture seule."""
import sys, os, json, numpy as np
from scipy.spatial.transform import Rotation as R
C = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/"
w = json.load(open(C + "grand2.json")); CAMS = {k: np.array(w[k]) for k in "DEABF"}
FIC = {"D": "dash.jpg", "E": "eb656.jpg", "A": "ao7.jpg", "B": "ao8.jpg", "F": "eb653.jpg"}
TH = -w["t"][0]; CT, ST = np.cos(TH), np.sin(TH); Y0, A0 = 13.5 + w["t"][4], -113.26 + w["t"][5]; S0 = np.diag([-1., -1., 1.])
def P2H(P):
    P = np.atleast_2d(np.asarray(P, float)); y, a = P[:, 1] - 13.5, P[:, 2] + 113.26; return np.stack([P[:, 0], Y0 + CT * y - ST * a, A0 + ST * y + CT * a], 1)
def H2P(X):
    X = np.atleast_2d(np.asarray(X, float)); y, a = X[:, 1] - Y0, X[:, 2] - A0; return np.stack([X[:, 0], 13.5 + CT * y + ST * a, -113.26 - ST * y + CT * a], 1)
def projc(c, P):
    P = np.atleast_2d(np.asarray(P, float)); M = R.from_rotvec(c[3:6]).as_matrix() @ S0; Q = (P - c[:3]) @ M.T; X, Y = Q[:, 0] / Q[:, 2], Q[:, 1] / Q[:, 2]; r2 = X * X + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2
    return np.stack([c[7] + c[6] * X * g, c[8] + c[6] * Y * g], 1)
def proj(im, X): return projc(CAMS[im], H2P(X))
def rayonP(c, uv):
    uv = np.atleast_2d(np.asarray(uv, float)); X = (uv[:, 0] - c[7]) / c[6]; Y = (uv[:, 1] - c[8]) / c[6]; x, y = X.copy(), Y.copy()
    for _ in range(25): r2 = x * x + y * y; g = 1 + c[9] * r2 + c[10] * r2 * r2; x, y = X / g, Y / g
    M = R.from_rotvec(c[3:6]).as_matrix() @ S0; d = np.stack([x, y, np.ones(len(x))], 1) @ M; return d / np.linalg.norm(d, axis=1)[:, None]
def rayon(im, uv):
    """origine et direction dans H"""
    c = CAMS[im]; d = rayonP(c, uv); o = P2H(c[:3])[0]; q = P2H(c[:3] + d); return o, q - o
def sur_plan(im, uv, p0, n):
    o, d = rayon(im, uv); p0 = np.asarray(p0, float); n = np.asarray(n, float); k = ((p0 - o) @ n) / (d @ n); return o + d * k[:, None]
def tri(im1, u1, im2, u2):
    o1, d1 = rayon(im1, [u1]); o2, d2 = rayon(im2, [u2]); d1, d2 = d1[0], d2[0]; A = np.stack([d1, -d2], 1); s = np.linalg.lstsq(A, o2 - o1, rcond=None)[0]; p1, p2 = o1 + s[0] * d1, o2 + s[1] * d2; return (p1 + p2) / 2, float(np.linalg.norm(p1 - p2)) * 25.4
if __name__ == "__main__":
    for k in "DEABF": print(k, "oeil dans H", P2H(CAMS[k][:3])[0].round(2), "f", CAMS[k][6].round(0))
    X = [[0, 2.23, -120.1], [4, 2.8, -116.8], [-4, 2.8, -116.8], [3.98, 4.2, -115.75], [-3.98, 4.2, -115.75], [.04, -2.77, -123.85], [1.48, 3.48, -116.28]]
    for k in "DEAB": print(k, proj(k, X).round(0).tolist())
