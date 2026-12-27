# -*- coding: utf-8 -*-
"""Dessine les contours du module (dans le plan des parois) sur les photos calees : verification des places. bl projette.py <dossier>  ->  proj_g11.jpg, proj_ehahf.jpg, proj_m3.jpg, proj_m4.jpg (Blender pour les surfaces, PIL absent : on ecrit un JSON que projette_dessin.py lit)"""
import sys, os, json
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src", "fuselage"); sys.path[:0] = [os.path.join(ICI, "v2"), ICI, SF]
import numpy as np
import pieces_fus_cabine_meubles as M
D = sys.argv[-1]; L = []
def mur(c, C, coul, nom, ferme=True):
    C = [tuple(map(float, p)) for p in C]; C = C + [C[0]] if ferme else C; P = []
    for (a0, y0), (a1, y1) in zip(C[:-1], C[1:]):
        for t in np.linspace(0, 1, 6)[:-1]: a, y = a0 + (a1 - a0) * t, y0 + (y1 - y0) * t; P.append((c * float(M.mur[c](y, a)), y, a))
    a, y = C[-1]; P.append((c * float(M.mur[c](y, a)), y, a)); L.append(dict(nom=nom, coul=coul, P=P))
A = lambda a0, a1, n=30: np.linspace(a0, a1, n)
for c in (1, -1):
    s = M.y_cg if c > 0 else M.y_cd; b0 = M.PORTE if c > 0 else M.AR
    mur(c, [(a, s(a)) for a in A(b0, M.AV)], (255, 60, 60), "couture", False); mur(c, [(a, M.y_haut(a)) for a in A(b0, M.AV)], (255, 160, 0), "haut", False); mur(c, [(a, M.Y_BAS) for a in A(b0, M.AV)], (255, 160, 0), "bas", False)
    mur(c, M.VIDE_AV, (0, 230, 255), "vide_av"); mur(c, M.LOGE_AR, (0, 160, 255), "loge_ar"); mur(c, M.LOGE_AV, (0, 160, 255), "loge_av")
mur(1, M.NICHE, (60, 255, 60), "niche"); mur(1, [(M.PORTE, -13), (M.PORTE, 9)], (255, 0, 255), "porte", False)
mur(-1, M.VIDE_AR, (0, 230, 255), "vide_ar"); mur(-1, M.BAIE_AR, (0, 160, 255), "baie_ar")
for a in (M.TAB0, M.TAB1): mur(-1, [(a, -7), (a, 9)], (255, 0, 255), "table", False)
for a in (M.P0, M.P1): mur(-1, [(a, -7), (a, -1)], (255, 255, 0), "pochette", False)
json.dump(L, open(os.path.join(D, "contours.json"), "w")); print("contours", len(L))
