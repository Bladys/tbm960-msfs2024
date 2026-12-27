# -*- coding: utf-8 -*-
"""jeux a plat, train rentre : portes / bord de l'ouverture / entre portes, dans la carte de la peau (sans image)"""
import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, bpy, cotes_aile as G, tolerie as T, pieces_aile_puits as m
np.set_printoptions(suppress=True, precision=2, linewidth=220)
uv = lambda P: np.asarray(G.uv(np.array(P)[:, 0], np.array(P)[:, 1], "b"), float); O = T.direct(uv(G.OUVERTURE_TRAIN)); CJ, CB = m.contour_jambe(), m.contour_basse()
R = T.decale(T.serre(O, 3., 3.), -.05)                                          # bord plie, .05 a l'interieur du trou
for n, C, D in (("porte de jambe", CJ, CB), ("porte basse", CB, CJ)):
    C = T.serre(C, .6, .6); d = T.distance(C, O); di = T.dedans(C, O); d = np.where(di, d, -d); r = T.distance(C, R); r = np.where(T.dedans(C, R), r, -r); dp = T.distance(C, D); dd = T.dedans(C, D); dp = np.where(dd, -dp, dp)
    x, a = -C[:, 0], C[:, 1]; print(n, len(C), "points ; jeu au bord du trou mini %.2f maxi %.2f" % (d.min(), d.max()))
    print("    x       a    trou  bordplie  autre_porte"); print(np.c_[x, a, d, r, dp][::max(1, len(C) // 70)])
