# -*- coding: utf-8 -*-
"""Projette les contours de pieces du modele sur D ou E"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
from duo import proj
from mire import arr
w = json.load(open("duo2.json")); Z = np.load("interieur.npz", allow_pickle=False)
def bords(nom, ang=35):
    V = Z[nom + "|v"].astype(float); I = Z[nom + "|i"].reshape(-1, 3); q = np.round(V, 3); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); I = inv[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    n = np.cross(u[I[:, 1]] - u[I[:, 0]], u[I[:, 2]] - u[I[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; E = {}
    for t, f in enumerate(I):
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): E.setdefault((min(a, b), max(a, b)), []).append(t)
    S = [k for k, t in E.items() if len(t) == 1 or (len(t) == 2 and abs(n[t[0]] @ n[t[1]]) < np.cos(np.radians(ang)))]
    return u, np.array(S)
def dessine(im, noms, ech, sortie, cad=None):
    A = Image.fromarray(arr(im)); c = np.array(w[im]); W, H = A.size; A = A.resize((int(W * ech), int(H * ech)), Image.LANCZOS); d = ImageDraw.Draw(A); M = None
    from scipy.spatial.transform import Rotation as R
    from duo import S0
    M = R.from_rotvec(c[3:6]).as_matrix() @ S0
    for nom, coul in noms:
        u, S = bords(nom); z = ((u - c[:3]) @ M.T)[:, 2]; p = proj(c, u) * ech; Q = (u - c[:3]) @ M.T; r = np.hypot(Q[:, 0], Q[:, 1]) / np.maximum(z, 1e-6); ok = (z > 2) & (r < 1.6)
        for a, b in S:
            if ok[a] and ok[b]: d.line((*p[a], *p[b]), fill=coul)
    if cad: A = A.crop([int(x * ech) for x in cad])
    A.save(sortie); print(sortie, A.size)
if __name__ == "__main__":
    L = [("VITRE_PB_G", "red"), ("VITRE_PB_D", "red"), ("VITRE_PILOTE", "lime"), ("VITRE_DROITE", "lime"), ("CABINE_CADRES_ECRANS", "yellow"), ("CABINE_CASQUETTE", "cyan"), ("CABINE_PLANCHE", "orange"), ("CABINE_PYLONE", "magenta"), ("CABINE_DISJONCTEURS", "lime")]
    L = [x for x in L if x[0] + "|v" in Z.files]; print([x[0] for x in L])
    dessine("D", L, .31, "z/inc_D.png"); dessine("E", L + [("PP_CADRE", "red")] if "PP_CADRE|v" in Z.files else L, .23, "z/inc_E.png")
