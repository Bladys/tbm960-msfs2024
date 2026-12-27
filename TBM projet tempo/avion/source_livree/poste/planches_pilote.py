# -*- coding: utf-8 -*-
"""Planches contact vues de l'oeil du pilote (12.6, 22.3, -142.5) : chaque commande a chaque butee. python planches_pilote.py [a b c d]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import vue as V, etats as E, croise as X
PO = np.array([12.6, 22.3, -142.5]); LAMPES = ("POSTE_ALLUMAGE_AUTO", "POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_AUTO", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON"); VOL = ("POSTE_COLONNE_VOLANT_G",)
P0 = X.pieces(dict(E.REPOS)); L, H = 330, 250; POL = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 12)


def cadre(noeuds, marge):
    P = np.concatenate([P0[n] for n in noeuds]).reshape(-1, 3); c = (P.min(0) + P.max(0)) / 2; r = np.linalg.norm(P - c, axis=1).max(); return c, float(np.clip(marge * r / np.linalg.norm(c - PO), .035, 1.0))


def v(titre, noeud, anim, pos, noms, marge=2.6, sans=(), cadre_=None, **e):
    c, g = cadre_ or cadre([noeud] if isinstance(noeud, str) else noeud, marge); return [("%s : %s" % (titre, n), c, g, dict(e, **{anim: p}), sans) for p, n in zip(pos, noms)]


OA, OI = (0, 100), ("OFF", "ON"); PI = ("repos", "enfonce"); R3 = (0, 50, 100)
A = v("TEST", "POSTE_TEST", "POSTE_TEST", OA, PI) + v("EXT LIGHTS", "POSTE_FEUX_EXT", "POSTE_FEUX_EXT", (0, 45, 100), ("OFF", "TAXI", "LDG")) + v("PULSE", "POSTE_PULSE", "POSTE_PULSE", OA, OI) + v("NAV", "POSTE_NAV", "POSTE_NAV", OA, OI) + v("STROBE", "POSTE_ECLATS", "POSTE_ECLATS", OA, OI) + v("PANEL", "POSTE_LUM_PANNEAU", "POSTE_LUM_PANNEAU", R3, ("0 %", "50 %", "100 %")) + v("CABIN", "POSTE_LUM_CABINE", "POSTE_LUM_CABINE", OA, OI) + v("ACCESS", "POSTE_LUM_ACCES", "POSTE_LUM_ACCES", OA, OI)
SG = ["POSTE_SOURCE", "POSTE_GENERATRICE"]
B = v("RESET MAIN", "POSTE_RESET_MAIN", "POSTE_RESET_MAIN", OA, PI) + v("RESET ST-BY", "POSTE_RESET_STBY", "POSTE_RESET_STBY", OA, PI) + v("Barre jaune", "POSTE_BARRE_SECOURS", "POSTE_BARRE_SECOURS", (100, 50, 0), ("levee", "a mi-course", "baissee"), 1.6) + v("SOURCE", SG, "POSTE_SOURCE", R3, ("OFF", "BATT", "GPU")) + v("GENERATOR", SG, "POSTE_GENERATRICE", R3, ("OFF", "MAIN", "ST-BY")) + v("Cache rouge", "POSTE_CAPOT_MOTEUR", "POSTE_CAPOT_MOTEUR", (0, 50, 100), ("ferme", "a mi-course", "ouvert"), 2.0) + v("ENGINE MODE", "POSTE_CAPOT_MOTEUR", "POSTE_MODE_MOTEUR", OA, ("OFF", "RUN"), 2.0, POSTE_CAPOT_MOTEUR=100)
B += v("IGNITION", "POSTE_ALLUMAGE", "POSTE_ALLUMAGE", OA, PI) + v("AUX BP", "POSTE_AUX_BP", "POSTE_AUX_BP", R3, ("OFF", "ON", "AUTO"), 3.4) + v("FUEL SEL", "POSTE_FUEL_SEL", "POSTE_FUEL_SEL", OA, PI) + v("SHIFT", "POSTE_SHIFT", "POSTE_SHIFT", OA, PI) + v("STARTER", "POSTE_DEMARREUR", "POSTE_DEMARREUR", OA, ("OFF", "ON"), 3.4) + v("AP/TRIMS", "POSTE_AP_TRIMS", "POSTE_AP_TRIMS", R3, ("OFF", "AP OFF", "ON"), 3.4)
C = v("WARNING", "POSTE_ALARME", "POSTE_ALARME", OA, PI) + v("CAUTION", "POSTE_PRUDENCE", "POSTE_PRUDENCE", OA, PI) + v("Train", "POSTE_TRAIN", "POSTE_TRAIN", (0, 50, 100), ("DN", "a mi-course", "UP"), 2.4, VOL) + v("PARK BRAKE", "POSTE_FREIN_PARC", "POSTE_FREIN_PARC", (0, 50, 100), ("desserre", "a mi-course", "serre"), 2.4, VOL) + v("CHECK DOWN", "POSTE_CHECK_DOWN", "POSTE_CHECK_DOWN", OA, PI, 4, VOL) + v("LIGHT TEST", "POSTE_LIGHT_TEST", "POSTE_LIGHT_TEST", OA, PI, 4, VOL)
C += v("GND FEATHER", "POSTE_GND_FEATHER_GARDE", "POSTE_GND_FEATHER_GARDE", (0, 50, 100), ("cache ferme", "a mi-course", "cache ouvert")) + v("GND FEATHER", "POSTE_GND_FEATHER_GARDE", "POSTE_GND_FEATHER", (100,), ("bouton enfonce",), POSTE_GND_FEATHER_GARDE=100) + v("Gaz", "POSTE_GAZ", "POSTE_GAZ", (0, E.K.GAZ_IDLE, 100), ("REV (gachette levee)", "IDLE", "MAX"), 1.9) + v("Gachette", "POSTE_GAZ", "POSTE_GACHETTE", (100,), ("levee",), 1.9)
C += v("Volets", "POSTE_VOLETS", "POSTE_VOLETS", R3, ("UP", "TO", "LDG"), 2.6) + v("Selecteur", "POSTE_SELECTEUR", "POSTE_SELECTEUR", R3, ("L", "R", "OFF"), 1.8) + v("Molette profondeur", "POSTE_COMP_PROFONDEUR", "POSTE_COMP_PROFONDEUR", (0, 3, 6), ("0", "3 % (cabrer)", "6 %"), 1.5) + v("Ailerons", "POSTE_COMP_AILERONS", "POSTE_COMP_AILERONS", R3, ("L", "repos", "R"), 3)
W = ((12.4, 8.5, -118), .62); PE = ((11.4, -1.5, -104), .36); S = ((6.5, 29.5, -128), .75)
Dd = v("Manche", "POSTE_VOLANT_G", "POSTE_VOLANT_TANGAGE", R3, ("pousse", "neutre", "tire"), cadre_=W) + v("Volant", "POSTE_VOLANT_G", "POSTE_VOLANT_ROULIS", (0, 25, 75, 100), ("a gauche a fond", "a gauche", "a droite", "a droite a fond"), cadre_=W) + v("Volant masque", "POSTE_VOLANT_G", "POSTE_FREIN_PARC", (100,), ("frein de parc a portee",), cadre_=W, sans=VOL) + v("Manipulateur", "POSTE_TRIM_VOLANT_G", "POSTE_TRIM_VOLANT_G_X", OA, ("gauche", "droite"), 4) + v("Manipulateur", "POSTE_TRIM_VOLANT_G", "POSTE_TRIM_VOLANT_G_Y", OA, ("0 %", "100 %"), 4)
Dd += v("Palonnier", "", "POSTE_PALONNIER", R3, ("a gauche", "neutre", "a droite"), cadre_=PE, sans=VOL) + v("Freins", "", "POSTE_FREIN_G", (100,), ("gauche",), cadre_=PE, sans=VOL) + v("Freins", "", "POSTE_FREIN_D", (100,), ("les deux",), cadre_=PE, sans=VOL, POSTE_FREIN_G=100) + v("Pare-soleil", "", "POSTE_PARE_SOLEIL_G", R3, ("releve", "a mi-course", "abaisse"), cadre_=S)
PL = {"a": (A, 6, "q1_plafond_gauche.jpg"), "b": (B, 6, "q2_plafond_droit.jpg"), "c": (C, 6, "q3_planche_pylone.jpg"), "d": (Dd, 6, "q4_volants_palonniers.jpg")}


def rend(liste, col, fichier):
    I = Image.new("RGB", (col * L, -(-len(liste) // col) * H))
    for i, (t, c, g, e, sans) in enumerate(liste):
        if e.get("POSTE_GAZ") == 0: e = dict(e, POSTE_GACHETTE=100)
        im = Image.fromarray(V.rend(E.poste(**e, sans=LAMPES + tuple(sans)), PO, c, g, L, H, "pp")[0]); d = ImageDraw.Draw(im); d.rectangle((0, 0, L, 17), fill=(0, 0, 0)); d.text((4, 1), t, fill=(255, 255, 255), font=POL); I.paste(im, (i % col * L, i // col * H))
    I.save(V.IMG + "/" + fichier, quality=90); print(fichier, len(liste), "vues", I.size, flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or PL: rend(*PL[k])
