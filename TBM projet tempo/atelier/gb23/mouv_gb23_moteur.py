# -*- coding: utf-8 -*-
"""Mouvements du groupe diesel : tremblement du moteur sur ses plots (commande vibre, une période = deux tours de vilebrequin) et ventilateur du volant (commande ventilo, un tour)."""
import math
import numpy as np
import cotes_gb23 as G

AXE = (np.array([0.0, G.MOTEUR["h_axe"], 0.0]) / G.IN, np.array([0.0, G.MOTEUR["h_axe"], 100.0]) / G.IN)      # vilebrequin, dirigé vers l'avant
CENTRE = np.array([0.0, G.MOTEUR["h_pieds"] - 6.0, G.MOTEUR["a"]]) / G.IN         # milieu des quatre plots, sur la platine
AMPLITUDE = .30 / G.IN                                                            # 0,3 mm : débattement vertical des plots de 6 mm [E]
GROUPES = {"MOTEUR": dict(anim="vibre", parent="CHARIOT", origine=tuple(CENTRE)), "VENTILO": dict(anim="ventilo", parent="MOTEUR", origine=tuple(AXE[0]))}


def tremblement(v):
    """monocylindre : va-et-vient vertical (un allumage par période) et léger roulis à la fréquence double ; nul et sans à-coup à 0 et à 1"""
    t = 2 * math.pi * v; haut = AMPLITUDE * math.sin(t); roulis = .045 * math.sin(2 * t)      # degrés autour de l'axe du vilebrequin : 0,15 mm au bout du réservoir
    return G.tra((0.0, haut, 0.0)) @ G.matrice(CENTRE, CENTRE + np.array([0.0, 0.0, 1.0]), roulis)


def pose(M, e):
    A = M["CHARIOT"] @ tremblement(e["vibre"]); return {"MOTEUR": A, "VENTILO": A @ G.matrice(*AXE, -360.0 * e["ventilo"])}      # sens du 15 LD : inverse des aiguilles d'une montre vu de la prise de force, donc celui des aiguilles vu de l'avant ; c'est aussi le sens où la volute s'élargit sur le plan
