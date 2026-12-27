# -*- coding: utf-8 -*-
"""Etats du poste pour les rendus et les controles : pourcentages par animation."""
import json, os
import numpy as np
import vue as V, commandes as K

S = K.DUREE / 100
DESSIN = {"POSTE_PULSE": 100, "POSTE_NAV": 100, "POSTE_ECLATS": 100, "POSTE_LUM_CABINE": 100, "POSTE_LUM_ACCES": 100, "POSTE_BARRE_SECOURS": 100, "POSTE_FREIN_PARC": 100, "POSTE_VOLANT_TANGAGE": 50, "POSTE_VOLANT_ROULIS": 50, "POSTE_PALONNIER": 50, "POSTE_COMP_AILERONS": 50, "POSTE_PARE_SOLEIL_G": 100, "POSTE_PARE_SOLEIL_D": 100, "POSTE_TRIM_VOLANT_G_X": 50, "POSTE_TRIM_VOLANT_D_X": 50}
REPOS = {"POSTE_BARRE_SECOURS": 100, "POSTE_FREIN_PARC": 100, "POSTE_VOLANT_TANGAGE": 50, "POSTE_VOLANT_ROULIS": 50, "POSTE_PALONNIER": 50, "POSTE_COMP_AILERONS": 50, "POSTE_COMP_PROFONDEUR": 50, "POSTE_GAZ": K.GAZ_IDLE, "POSTE_FEUX_EXT": 0, "POSTE_LUM_PANNEAU": 0, "POSTE_PARE_SOLEIL_G": 0, "POSTE_PARE_SOLEIL_D": 0, "POSTE_PULSE": 0, "POSTE_NAV": 0, "POSTE_ECLATS": 0, "POSTE_LUM_CABINE": 0, "POSTE_LUM_ACCES": 0, "POSTE_TRIM_VOLANT_G_X": 50, "POSTE_TRIM_VOLANT_D_X": 50}      # froid, au parking, barre levee


def temps(etat, niv=0):
    j = json.load(open(os.path.join(V.SORTIE_M, "TBM960_POSTE_LOD%d.gltf" % niv), encoding="utf-8")); A = {a["name"] for a in j.get("animations", [])}; return {a: p * S for a, p in etat.items() if a in A}


def poste(etat=None, niv=0, fuselage=True, sans=(), nf=None, **plus):
    D = V.Poste(); e = dict(REPOS if etat is None else etat); e.update(plus)
    if fuselage: D.ajoute("TBM960_FUSELAGE", niv if nf is None else nf, dossier=V.SORTIE_F)
    D.ajoute("TBM960_POSTE", niv, temps(e, niv), sans=sans, dossier=V.SORTIE_M); D.lueur = {m: 0. for m in K.LAMPE}; D.lueur.update({"TBM960_ECRAN_" + c: 0. for c in "GCD"}); return D
