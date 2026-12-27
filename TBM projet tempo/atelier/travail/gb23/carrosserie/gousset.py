# -*- coding: utf-8 -*-
"""courbe du bord du gousset : plus basse hauteur où la tôle ET son profil en U gardent le jeu voulu au coude du tube avant"""
import sys, math, numpy as np
sys.path.insert(0, sys.argv[1]); exec(open(sys.argv[1] + "/coude.py", encoding="utf-8").read().split("O = np.array([603.0, 92.0])")[0])
d = lambda P: np.linalg.norm(D - np.asarray(P, float), axis=1).min() - 14.0
H, I = np.array([218, 275, 410.]), np.array([55.2, 275, 532.5]); e = unit(I - H); n = np.array([e[2], 0, -e[0]]); n = n if n[0] > 0 else -n      # n : vers l'extérieur
def h_mini(s, jeu):      # bord de tôle seul
    q = H + e * s; return min(h for h in np.arange(246, 300, .05) if min(d((q[0], h, q[2])), d((q[0] - 1.5 * n[0], h, q[2] - 1.5 * n[2]))) >= jeu)
S = np.array([0, 3, 6.5, 11, 16, 22, 29, 38, 48.0]); C = np.array([h_mini(s, 2.9) for s in S]); print("s", S); print("h mini a 2,9 mm", np.round(C, 2))
sec = [(3.4, 1.3), (3.4, -2.8), (-.8, -2.8), (-1.6, -1.9), (-1.6, .5), (-.8, 1.3)]
def jeu_profil(S, C):
    P = np.stack([S, C], 1); r = []
    for i in range(len(P)):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); g = np.array([-t[1], t[0]])      # g : vers la tôle (haut)
        r.append(min(d(H + e * (P[i] + g * a)[0] + np.array([0, (P[i] + g * a)[1] - 275, 0]) + n * b) for a, b in sec))
    return r
print("jeu du profil en U au tube", np.round(jeu_profil(S, C), 2))
O = np.array([603.0, 92.0]); print("rayon du bord depuis la charniere", [round(float(np.hypot(603 - h, (H + e * s)[2] - 92)), 1) for s, h in zip(S, C)])
