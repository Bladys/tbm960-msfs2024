# -*- coding: utf-8 -*-
"""Mouvement du verrou de la porte gauche : la palette bascule, le haut vers l'extérieur, pendant que la commande « porte » va de 0 à 0,12 ; son crochet se dégage alors de la gâche et la porte peut se lever.
Axe [E] : horizontal, au bas de la cuvette, 6,35 mm derrière la face du flanc. Hauteurs en millimètres vrais."""
import cotes_gpu as G

AXE_Z, AXE_D, ANGLE = 818.0, 6.35, 40.0                                           # hauteur vraie de l'axe ; profondeur derrière la face du flanc ; basculement en degrés [E]
AVANT, ARRIERE = (tuple(float(c) / 25.4 for c in (G.DEMI - AXE_D, AXE_Z, -s)) for s in G.LOQUET["s"])
GROUPES = {"LOQUET": dict(anim="porte", parent="PORTE", origine=AVANT)}


def pose(M, e): return {"LOQUET": M["PORTE"] @ G.matrice(AVANT, ARRIERE, ANGLE * G.lisse(e["porte"], 0, .12))}
