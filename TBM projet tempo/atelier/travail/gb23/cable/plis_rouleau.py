# -*- coding: utf-8 -*-
"""Pli de chaque anneau des brins du rouleau et du cable alternatif, avec la regle de pieces_gb23_cable.brin (recopiee ici sans Blender)."""
from commun_cable import *
import mouv_gb23_cable as C, math
def norme(a): return a / np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]
def ks(P, ang=16.0, lmax=3.4, droits=False, fleche=None):
    P = np.asarray(P, float); T = norme(np.diff(P, axis=0)); t = np.r_[0, np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))), 0]; f = set(); m = len(P) - 1
    if droits: f = {next((i for i in range(1, m) if t[i] > .8), 0), next((i for i in range(m - 1, 0, -1) if t[i] > .8), 0)}
    k = [0]; cum = dl = 0.0
    for i in range(1, m):
        cum += t[i]; dl += np.linalg.norm(P[i] - P[i - 1])
        if i in f or cum >= (ang(P[i]) if callable(ang) else ang) or dl >= lmax or (fleche and dl * math.radians(cum) / 8 >= fleche): k.append(i); cum = dl = 0.0
    if np.linalg.norm(P[-1] - P[k[-1]]) < .45 and len(k) > 1: k.pop()
    return P[k + [m]], T
if __name__ == "__main__":
    for k, o in (("arche_1", dict(ang=11.5, droits=True)), ("arche_2", dict(ang=11.5, droits=True)), ("rouleau_a", dict(ang=22, droits=True, fleche=.06)), ("rouleau_u", dict(ang=22, droits=True, fleche=.06)), ("rouleau_x", dict(ang=22, droits=True, fleche=.06))):
        Q, T = ks(C.ROULEAU[k], **o); t = norme(np.diff(Q, axis=0)); p = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))); print(k, len(C.ROULEAU[k]), "points ->", len(Q), "anneaux ; plis", np.round(p, 1).tolist(), "; pas mm", np.round(np.linalg.norm(np.diff(Q, axis=0), axis=1) * 25.4).astype(int).tolist())
