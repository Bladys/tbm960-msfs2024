# -*- coding: utf-8 -*-
"""Bord arriere du dessous des goussets : arete claire lue sur A et B, portee sur le contour |X| = f(Y) (repere de la fonderie) ; puis meme chose en cotes K."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
GK = np.array(((13.0, 23.45, 23.80, 24.06, 24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35, 26.46), (1.87, 1.87, 1.885, 1.935, 2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72, 5.40)))
reel = lambda y: 21.79 + (y - 21.95) / .94; coteK = lambda y: 21.95 + (y - 21.79) * .94
GR = (np.r_[13.0, reel(GK[0][1:])], GK[1])
def porte(k, m, s):
    c, d = S.rayon(k, m); t0 = (s * 7 - c[0]) / d[0]; t1 = (s * 1.5 - c[0]) / d[0]; L = np.linspace(t0, t1, 4000); P = c + d * L[:, None]; e = s * P[:, 0] - np.interp(P[:, 1], *GR); R = []
    for i in np.nonzero(e[:-1] * e[1:] <= 0)[0]: R.append(P[i] + (P[i + 1] - P[i]) * e[i] / (e[i] - e[i + 1] + 1e-12))
    return R
def table(t, k, q, s, L):
    print(t)
    for p in L:
        R = porte(k, brut(q, *p), s); print("  ", p, " | ".join("X %.2f Y %.2f Z %.2f (Yk %.2f)" % (*P, coteK(P[1])) for P in R[:2]))
a, b = "A:-2.6,25.4,.1:1500:90", "B:2.6,25.4,.1:1500:-90"
table("A : silhouette avant", "A", a, -1, [(880,215), (800,300), (700,408), (600,515), (540,590), (505,650), (495,700), (495,780)])
table("A : arete fine (arriere de la bande)", "A", a, -1, [(800,235), (700,345), (600,455), (500,565), (470,605), (430,650), (400,700), (385,760), (380,790)])
table("A : milieu du grand reflet", "A", a, -1, [(690,300), (600,400), (500,520), (450,580), (410,650), (390,720)])
table("B : silhouette avant", "B", b, 1, [(50,220), (150,325), (250,425), (350,520), (430,600), (490,660), (510,720), (512,800)])
table("B : eclats le long de l'arete", "B", b, 1, [(245,365), (320,432), (430,585), (475,655), (505,672)])
table("B : limite blanc / gris", "B", b, 1, [(360,300), (400,380), (470,480), (560,600), (620,690), (630,760)])
