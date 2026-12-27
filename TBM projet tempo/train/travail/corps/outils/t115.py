# -*- coding: utf-8 -*-
"""Arete haute de la paroi arriere : silhouette de T croisee avec le filet clair de A (droite), de B et de R (gauche)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
td, tg = "T:-2.7,27.0,.1:1100:0", "T:2.7,27.0,.1:1100:0"; TD = [(240,705), (300,645), (350,595), (400,545), (450,498), (500,452), (550,404), (600,355), (650,307), (700,258), (740,215), (760,195), (800,140)]; TG = [(750,745), (700,680), (650,612), (600,545), (550,475), (500,405), (450,330), (400,255), (350,180), (300,95), (250,20)]
def croise(kt, qt, PT, ka, qa, PA, lo=24.0, hi=30.0):
    L = [np.array(brut(qa, *p)) for p in PA]
    for p in PT:
        R = S.coupe(kt, brut(qt, *p), ka, L, ("Y", hi), ("Y", lo)); print("  ", p, " | ".join("X %.2f Y %.2f Z %.2f" % tuple(q) for q in R))
aa, ra, bb, rb = "A:-2.2,28.2,.2:900:90", "R:-2.2,28.0,-.2:900:90", "B:2.2,28.2,.2:900:-90", "R:2.2,28.0,-.2:900:90"
print("droite : T x filet fin de A"); croise("T", td, TD, "A", aa, [(150,540), (122,505), (130,480), (200,440), (300,418), (400,398), (480,384), (560,376), (620,376), (690,382)])
print("droite : T x bande epaisse de A"); croise("T", td, TD, "A", aa, [(80,420), (110,385), (250,365), (440,325), (600,255), (700,200), (880,165)])
print("droite : T x diagonale de R"); croise("T", td, TD, "R", ra, [(320,450), (360,510), (420,570), (480,612)])
print("droite : T x silhouette de R"); croise("T", td, TD, "R", ra, [(0,460), (150,505), (250,560), (400,640), (460,690), (490,730), (500,800)])
print("gauche : T x limite haute de B (blanc/fond, tablette)"); croise("T", tg, TG, "B", bb, [(0,245), (200,300), (400,350), (600,385), (800,420), (1000,430)])
print("gauche : T x limite basse du blanc de B"); croise("T", tg, TG, "B", bb, [(420,760), (440,660), (500,600), (600,560), (750,545), (1000,540)])
print("gauche : T x filet haut de R"); croise("T", tg, TG, "R", rb, [(430,560), (550,570), (700,575), (850,590)])
print("gauche : T x silhouette de R"); croise("T", tg, TG, "R", rb, [(380,670), (500,648), (650,655), (780,670), (1000,735)])
