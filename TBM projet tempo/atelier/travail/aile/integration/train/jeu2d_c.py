# -*- coding: utf-8 -*-
"""jeux a plat, train rentre : portes / bord de l'ouverture / entre portes, dans la carte de la peau (sans image)"""
import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, bpy, cotes_aile as G, tolerie as T, pieces_aile_puits as m
np.set_printoptions(suppress=True, precision=2, linewidth=220)
uv = lambda P: np.asarray(G.uv(np.array(P)[:, 0], np.array(P)[:, 1], "b"), float); O = T.direct(uv(G.OUVERTURE_TRAIN)); CJ, CB = m.contour_jambe(), m.contour_basse()
P_ = np.array(G.OUVERTURE_TRAIN, float); e0, e1 = P_ - np.roll(P_, 1, 0), np.roll(P_, -1, 0) - P_; l0, l1 = np.linalg.norm(e0, axis=1), np.linalg.norm(e1, axis=1); t = np.tan(np.arccos(np.clip((e0 * e1).sum(1) / l0 / l1, -1, 1)) / 2); sa = np.sign(T.aire(P_)) * (e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0]) > 0; r_ = np.where((P_[:, 0] > 52) & sa, np.minimum(2.0, .42 * np.minimum(l0, l1) / np.maximum(t, 1e-3)) + G.JEU_PORTE, 0)
R = T.decale(T.serre(T.direct(uv(T.arrondi(P_, r_.tolist(), .4))), 3., 3.), -.05)                                          # bord plie, .05 a l'interieur du trou
for n, C, D in (("porte de jambe", CJ, CB), ("porte basse", CB, CJ)):
    C = T.serre(C, .6, .6); d = T.distance(C, O); di = T.dedans(C, O); d = np.where(di, d, -d); r = T.distance(C, R); r = np.where(T.dedans(C, R), r, -r); dp = T.distance(C, D); dd = T.dedans(C, D); dp = np.where(dd, -dp, dp)
    x, a = -C[:, 0], C[:, 1]; q = ((x > 36.8) & (x < 50.3)) if n == 'porte basse' else (x > 50.9); print(n, 'anneau : mini %.3f mediane %.3f maxi %.3f, au-dela de .12 :' % (r[q].min(), np.median(r[q]), r[q].max()), [(round(float(u), 1), round(float(-v), 1), round(float(w), 2)) for u, v, w in zip(x[q], a[q], r[q]) if w > .12][:14]); print(n, len(C), "points ; jeu au bord du trou mini %.2f maxi %.2f" % (d.min(), d.max()))
    print("    x       a    trou  bordplie  autre_porte"); print(np.c_[x, a, d, r, dp][::max(1, len(C) // 70)])
