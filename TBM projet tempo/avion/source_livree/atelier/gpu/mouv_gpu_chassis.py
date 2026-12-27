# -*- coding: utf-8 -*-
"""Mouvements du module « chassis » du groupe de parc : les quatre roues, qui roulent sans glisser quand le chariot approche.

Hauteur d'un axe = rayon du pneu − 5 mm d'écrasement ; le pneu est dessiné rond, à ce rayon réduit : il touche le sol sans s'y enfoncer, et la distance roulée se compte sur ce même rayon.
Le chariot est à G.RECUL × approche devant sa place ; une roue qui avance (vers +a) tourne dans le sens positif autour de +x (le haut du pneu part vers l'avant)."""
import math
import numpy as np
import cotes_gpu as G

ECRASE = 5.0                                                                     # mm
R_AV, R_AR = G.ROUE_AV["r"] - ECRASE, G.ROUE_AR["r"] - ECRASE                    # rayon de roulement = hauteur de l'axe, mm


def axe(R, r, cote):
    """centre de la roue, en pouces (cote : +1 gauche, -1 droite)"""
    return np.array([cote * R["lat"], r, -R["s"]], float) / G.IN


CENTRES = {"ROUE_AV_G": axe(G.ROUE_AV, R_AV, 1), "ROUE_AV_D": axe(G.ROUE_AV, R_AV, -1), "ROUE_AR_G": axe(G.ROUE_AR, R_AR, 1), "ROUE_AR_D": axe(G.ROUE_AR, R_AR, -1)}
GROUPES = {n: dict(anim="approche", parent="CHARIOT", origine=tuple(float(v) for v in c)) for n, c in CENTRES.items()}


def tour(nom, e):
    """angle de la roue, degrés : distance / rayon"""
    return math.degrees(G.RECUL * e["approche"] / ((R_AV if "_AV_" in nom else R_AR) / G.IN))


def pose(M, e): return {n: M["CHARIOT"] @ G.matrice(c, c + np.array([1.0, 0, 0]), tour(n, e)) for n, c in CENTRES.items()}


if __name__ == "__main__":
    for v in (0, .3, .6, 1):
        P = pose({"CHARIOT": G.tra((0, 0, G.RECUL * v))}, dict(approche=v))
        for n, c in CENTRES.items():                                             # vitesse du point de contact au sol, par différence finie : nulle si la roue ne glisse pas
            d = 1e-5; q = c - np.array([0, c[1], 0]); m = P[n]; m2 = pose({"CHARIOT": G.tra((0, 0, G.RECUL * (v + d)))}, dict(approche=v + d))[n]; p = np.linalg.inv(m) @ np.r_[(m @ np.r_[c, 1])[:3] - [0, c[1], 0], 1]
            print("approche %.1f %s : centre a = %7.2f, tour %7.1f deg, glissement au contact %.5f in par in" % (v, n, (m @ np.r_[c, 1])[2], tour(n, dict(approche=v)), np.linalg.norm(((m2 - m) @ p)[:3]) / (G.RECUL * d)))
