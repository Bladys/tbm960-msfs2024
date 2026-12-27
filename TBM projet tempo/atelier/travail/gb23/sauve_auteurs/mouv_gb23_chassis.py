# -*- coding: utf-8 -*-
"""Mouvements du module « chassis » : les trois roues tournent quand le chariot avance (commande `approche`). numpy seul, sans Blender.

Elles roulent sans glisser : le chariot recule vers l'avion de G.RECUL pouces ; chaque roue tourne de l'avance divisée par la hauteur de son axe (le pneu est dessiné rond à ce rayon et touche le sol)."""
import math
import numpy as np
import cotes_gb23 as G

CENTRES = {"ROUE_AR_G": G.pt(G.ROUE_AR["x"], G.H_AR, G.ROUE_AR["a"]), "ROUE_AR_D": G.pt(-G.ROUE_AR["x"], G.H_AR, G.ROUE_AR["a"]), "ROUE_AV": G.pt(G.ROUE_AV["x"], G.H_AV, G.ROUE_AV["a"])}      # centre de chaque roue, sur son axe (pouces)
RAYONS = {"ROUE_AR_G": G.H_AR / G.IN, "ROUE_AR_D": G.H_AR / G.IN, "ROUE_AV": G.H_AV / G.IN}
GROUPES = {n: dict(anim="approche", parent="CHARIOT", origine=tuple(float(v) for v in c)) for n, c in CENTRES.items()}


def tour(nom, e):
    """angle de la roue en degrés, positif autour de +x : le haut de la roue va vers +a quand le chariot va vers +a"""
    return math.degrees(G.RECUL * e["approche"] / RAYONS[nom])


def pose(M, e): return {n: M["CHARIOT"] @ G.matrice(c, c + np.array([1.0, 0, 0]), tour(n, e)) for n, c in CENTRES.items()}


if __name__ == "__main__":
    for t in (0, .02, .5, 1): print("approche %.2f :" % t, {n: round(tour(n, dict(approche=t)), 1) for n in CENTRES})
    e, d = dict(approche=.3), 1e-6      # vitesse du point de contact : nulle si la roue roule sans glisser
    for n, c in CENTRES.items():
        P = c - np.array([0, RAYONS[n], 0]); q = []
        for t in (0.0, d): A = pose({"CHARIOT": G.tra((0, 0, G.RECUL * t))}, dict(approche=t))[n]; q.append(G.applique(A, P))
        print("%-10s point de contact y = %.4f in ; glissement %.2e" % (n, P[1], np.linalg.norm(q[1] - q[0]) / (G.RECUL * d)))
