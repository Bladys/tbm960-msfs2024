# -*- coding: utf-8 -*-
"""Tailles de pieces rondes ou petites, a partir de l'echelle locale des photos calees"""
from plans import *
def ech(cam, X):
    """pixels par pouce au point X (repere H), dans la direction horizontale et verticale"""
    P = Pinv(X)[0]; c = CAMS[cam]; a = proj(c, np.array([P])); return np.linalg.norm(proj(c, np.array([P + [1., 0, 0]])) - a), np.linalg.norm(proj(c, np.array([P + [0, 1., 0]])) - a)
for n, cam, X, k, (l, h) in (("bouche d'air droite, bague ext.", "D", (-22.40, 5.37, -118.53), 2., (332, 302)), ("bouche d'air droite, ouverture", "D", (-22.40, 5.37, -118.53), 2., (242, 225)), ("bouche d'air gauche, bague ext.", "D", (22.40, 5.37, -118.53), 2., (337, 304)), ("bouche d'air gauche, ouverture", "D", (22.40, 5.37, -118.53), 2., (250, 218)), ("bouche d'air gauche, buse", "D", (22.40, 5.37, -118.53), 2., (190, 165)),
    ("prise casque ronde", "E", (12.54, 2.52, -114.02), 1.8, (150, 150)), ("cadre USB", "E", (11.95, 3.2, -114.1), 1.8, (410, 135)), ("boule du levier de train", "E", (8.31, 6.02, -116.07), 2., (274, 274)), ("boule du levier de train", "A", (8.31, 6.02, -116.07), 1., (0, 0))):
    e = ech(cam, X); print("%-34s %s echelle %.1f x %.1f px/in : %.2f x %.2f in = %.0f x %.0f mm" % (n, cam, *e, l / k / e[0], h / k / e[1], 25.4 * l / k / e[0], 25.4 * h / k / e[1]))
