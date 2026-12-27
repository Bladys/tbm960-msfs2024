# -*- coding: utf-8 -*-
"""Lamages des vis de butee, epaule et boite, lus sur w90."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as Ry
from t71 import brut
qB, qA, qB2, qF = "B:2.4,15.0,1.7:420:-90", "A:-2.4,15.0,1.7:420:90", "B:2.5,16.2,.6:700:-90", "F:2.0,15.4,2.2:560:-90"
def plan(k, q, p, n, d):
    """Intersection du rayon avec le plan n.P = d."""
    a = np.asarray(Ry.sur_x(k, *brut(q, *p), 2.0)); b = np.asarray(Ry.sur_x(k, *brut(q, *p), 3.0)); n = np.asarray(n, float); t = (d - n @ a) / (n @ (b - a)); return a + t * (b - a)
sB, sA = .175, .123
nB = (1, 0, sB); dB = 2.285 + sB * 2.22; nA = (-1, 0, sA); dA = 2.27 + sA * 2.20
print("B lamage (plan du flanc gauche)")
for n, p in (("gauche", (150, 580)), ("droite", (400, 610)), ("haut", (260, 470)), ("bas", (300, 716)), ("bord av", (97, 500)), ("bord av bas", (105, 735)), ("dessus av", (170, 235)), ("dessus av fonce", (170, 165)), ("dessus ar", (780, 295)), ("bas milieu", (600, 838)), ("bas ar", (850, 875))): print("  %-16s" % n, np.round(plan("B", qB, p, nB, dB), 2))
print("A lamage (plan du flanc droit)")
for n, p in (("gauche", (676, 580)), ("droite", (950, 540)), ("haut", (830, 435)), ("bas", (800, 700)), ("bord av", (972, 450)), ("bas", (870, 705)), ("bas ar", (400, 795)), ("gris haut", (600, 300))): print("  %-16s" % n, np.round(plan("A", qA, p, nA, dA), 2))
print("B boite (plan X 2.62)")
for n, p in (("av bas", (375, 900)), ("av", (375, 430)), ("coin", (395, 345)), ("dessus av", (440, 298)), ("dessus", (560, 262)), ("dessus", (610, 243)), ("dessus ar", (840, 245)), ("dessus ar2", (1000, 352)), ("bandeau: ventre/longeron", (645, 100))): print("  %-16s" % n, np.round(np.asarray(Ry.sur_x("B", *brut(qB2, *p), 2.62)), 2))
print("B bas de la bande sombre", np.round(np.asarray(Ry.sur_x("B", *brut(qB, 945, 680), 2.60)), 2), np.round(np.asarray(Ry.sur_x("B", *brut(qB, 945, 300), 2.60)), 2), "bord av de la bande a X 2.45", np.round(np.asarray(Ry.sur_x("B", *brut(qB, 790, 330), 2.45)), 2), np.round(np.asarray(Ry.sur_x("B", *brut(qB, 850, 600), 2.52)), 2))
