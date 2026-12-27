# -*- coding: utf-8 -*-
"""Mouvement du module karman : porte de service de l'oxygene, au bout du carenage droit. (numpy seul)
Charniere le long du bord haut (choix d'apres une photo : trait plus sombre sur ce bord, serrure ronde pres du bord bas [E]) ; angle 100 degres [E].
Le coin arriere gauche est dans le groupe PORTE_CABINE : il suit la porte de cabine, sans mouvement propre."""
import cotes_fuselage as F

# axe de la charniere, cote droit (x negatif), .035 po au-dessus de la face exterieure : pieces_fus_karman.py reprend ces nombres
A, B = (-26.394, -15.847, -201.110), (-25.703, -16.023, -206.314)
ANGLE = 100.0
GROUPES = {"KARMAN_PORTE_OXY": dict(anim="oxygene", parent="FUSELAGE", origine=(-26.048, -15.935, -203.712))}


def pose(M, e):
    c = F.chrono("oxygene", e["oxygene"]); return {"KARMAN_PORTE_OXY": F.matrice(A, B, ANGLE * c["porte"])}
