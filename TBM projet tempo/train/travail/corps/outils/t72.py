# -*- coding: utf-8 -*-
"""Appariements B/F et A/F sur le ventre avant ; silhouettes ramenees au rayon autour de l'axe."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qB, qF = "B:1.2,16.4,1.8:720:-90", "F:1.2,16.4,1.8:720:-90"; qA, qG = "A:-.4,15.6,2.4:560:90", "F:-.4,15.6,2.4:560:-90"
def essai(t, q1, q2, L):
    print(t)
    for n, a, b in L:
        p, e = Ry.proche(q1[0], brut(q1, *a), q2[0], brut(q2, *b)); print("  %-34s %-22s ecart %.2f  r %.2f  theta %.0f" % (n, np.round(p, 2), e, np.hypot(p[0], p[2]), np.degrees(np.arctan2(p[0], p[2]))))
essai("B / F (theta + a gauche)", qB, qF, [("grande tache haut", (500, 487), (435, 490)), ("grande tache milieu", (500, 565), (445, 575)), ("grande tache bas", (500, 640), (440, 660)), ("b2-f3", (585, 470), (625, 430)), ("b2-f1", (585, 470), (580, 332)), ("b1-f2", (605, 315), (685, 265)), ("b1-f1", (605, 315), (580, 332)), ("b1'-f1", (537, 345), (580, 332)), ("b4-f4", (735, 290), (775, 195)), ("b4-f2", (735, 290), (685, 265)), ("b4bas-f3", (768, 345), (625, 430)), ("b4blanc-f3", (790, 440), (640, 400))])
essai("A / F bas de nervure", qA, qG, [("tache gauche", (505, 545), (375, 380)), ("tache gauche bas", (505, 550), (440, 440)), ("tache gauche haut", (495, 520), (400, 385)), ("eclat noir", (500, 460), (555, 255)), ("trait", (510, 720), (155, 410))])
print("silhouettes : distance de l'axe et hauteur")
def sil(q, L):
    for n, a in L:
        C, d = Ry.rayon(q[0], *brut(q, *a)); dh = np.array([d[0], d[2]]); Ch = np.array([C[0], C[2]]); s = -(Ch @ dh) / (dh @ dh); p = C + s * d; print("  %-22s r %.2f  Y %.2f  theta %.0f" % (n, np.hypot(p[0], p[2]), p[1], np.degrees(np.arctan2(p[0], p[2]))))
sil(qA, [("avant A", (548, 560)), ("avant A", (575, 610)), ("avant A", (585, 660)), ("avant A", (592, 720)), ("avant A", (592, 800)), ("avant A", (592, 860))])
sil(qB, [("avant B", (390, 560)), ("avant B", (385, 650)), ("avant B", (375, 700)), ("avant B", (350, 760)), ("avant B", (335, 850)), ("avant B", (332, 950))])
sil(qF, [("flanc gauche F", (820, 0)), ("flanc gauche F", (833, 80)), ("flanc gauche F", (836, 200)), ("flanc gauche F", (850, 280)), ("boite haut", (930, 315)), ("boite", (946, 400)), ("boite", (940, 520)), ("boite", (905, 680)), ("boite", (870, 850)), ("boite", (835, 990))])
