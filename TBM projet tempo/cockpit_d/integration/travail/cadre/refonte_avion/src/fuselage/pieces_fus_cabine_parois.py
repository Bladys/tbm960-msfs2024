# -*- coding: utf-8 -*-
"""Module `cabine_parois` : Garnitures hautes, plafond, arche de soute, bouches d'air, liseuses, plafonniers, trappes d'oxygene (groupe FUSELAGE, planche C).
Point de depart de la refonte du 25/12/2026 : les pieces de la 0.7.0, prises dans pieces_fus_cabine.py (lecture seule). A remplacer une a une par les nouvelles ; garder les noms que d'autres fichiers citent."""
import pieces_fus_cabine as CA

DECORS, LIGNES, FEUX = [], [], []


def pieces():
    return CA.part(CA.PAROIS, "C", (DECORS, LIGNES, FEUX))
