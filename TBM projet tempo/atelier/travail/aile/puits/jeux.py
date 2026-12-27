# -*- coding: utf-8 -*-
"""jeu des portes fermees : distance du contour des portes au bord de l'ouverture de la peau, dans la carte (u, a)"""
import sys, importlib.util, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, cotes_aile as G, tolerie as T
sp = importlib.util.spec_from_file_location("essai_puits", W + "travail/aile/puits/essai_puits.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
np.set_printoptions(suppress=True, precision=2, linewidth=200)
uv = lambda P: np.asarray(G.uv(np.array(P)[:, 0], np.array(P)[:, 1], "b"), float); O = uv(G.OUVERTURE_TRAIN); CJ, CB = m.contour_jambe(), m.contour_basse()
print("JEU_PORTE", G.JEU_PORTE, "ouverture", len(O), "points ; porte de jambe", len(CJ), "; basse", len(CB))
for n, C, D in (("jambe", CJ, CB), ("basse", CB, CJ)):
    d = T.distance(C, O); dp = T.distance(C, D); pass
    print(n); print(np.c_[-C[:, 0], C[:, 1], d, dp][:: max(1, len(C) // 46)])
print("points de G.PORTE_JAMBE"); print(np.array(G.PORTE_JAMBE)); print("ouverture"); print(np.array(G.OUVERTURE_TRAIN)[::2])
