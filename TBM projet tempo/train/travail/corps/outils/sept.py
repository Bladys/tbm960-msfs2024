# -*- coding: utf-8 -*-
"""Cameras du faisceau a sept photos (fonderie F R A B T D + face du 960 'P') et outils de lecture : rayon, projection, intersection d'un rayon avec une silhouette relevee sur une autre photo."""
import json, os, numpy as np
from scipy.spatial.transform import Rotation as Rot
REF = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/"
def charge(nom="tourillons_a_K"):
    J = json.load(open(REF + "sept_%s.json" % nom)); C = {k: (np.array(c["R"]), np.array(c["C"]), J["f"], (640, 480)) for k, c in J["cams"].items()}; a = np.array(J["aopa"]); C["P"] = (Rot.from_rotvec(a[:3]).as_matrix(), a[3:6], a[6], (4043 / 2, 6061 / 2)); return C
CAMS = charge()
def rayon(v, m):
    R, C, f, c = CAMS[v]; d = R.T @ np.array([(m[0] - c[0]) / f, (m[1] - c[1]) / f, 1.0]); return C, d / np.linalg.norm(d)
def proj(v, P):
    R, C, f, c = CAMS[v]; q = (np.atleast_2d(np.array(P, float)) - C) @ R.T; return np.stack([c[0] + f * q[:, 0] / q[:, 2], c[1] + f * q[:, 1] / q[:, 2]], 1)
def sur(v, m, axe, val): C, d = rayon(v, m); i = "XYZ".index(axe); return C + d * (val - C[i]) / d[i]
def cyl(v, m, r):
    c, d = rayon(v, m); a = d[0] ** 2 + d[2] ** 2; b = c[0] * d[0] + c[2] * d[2]; D = b * b - a * (c[0] ** 2 + c[2] ** 2 - r * r); return c + d * (-b - np.sqrt(D)) / a if D > 0 else np.full(3, np.nan)
def ecart(L, p):
    """distance signee du point image p a la ligne brisee L (positive a droite du sens de parcours) et abscisse"""
    L = np.array(L, float); a, b = L[:-1], L[1:]; t = b - a; n = np.linalg.norm(t, axis=1, keepdims=True); t = t / n; s = np.clip(((p - a) * t).sum(1), 0, n[:, 0]); q = a + t * s[:, None]; d = np.linalg.norm(p - q, axis=1); i = d.argmin(); v = p - a[i]; return d[i] * np.sign(t[i][0] * v[1] - t[i][1] * v[0]), i
def coupe(v, m, w, L, lo, hi, n=600):
    """points du rayon (v,m) entre les parametres d'axe donnes qui se projettent sur la silhouette L de la photo w ; lo, hi = (axe, valeur)"""
    A, B = sur(v, m, *lo), sur(v, m, *hi); T = np.linspace(0, 1, n); P = A + (B - A) * T[:, None]; q = proj(w, P); e = np.array([ecart(L, p)[0] for p in q]); R = []
    for i in range(n - 1):
        if e[i] * e[i + 1] < 0 and abs(e[i]) < 30: s = e[i] / (e[i] - e[i + 1]); R.append(P[i] + (P[i + 1] - P[i]) * s)
    return R
