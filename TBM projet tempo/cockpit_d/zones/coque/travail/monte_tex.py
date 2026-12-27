# -*- coding: utf-8 -*-
"""monte_tex.py (Blender) : finitions definitives de la coque (teintes communes avec la cabine) et table des grains repetes."""
import os
from monte import *
import monte
def s_(l): return tuple(int(round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))) for x in l)
PAROI = os.environ.get("TBM_PAROI_BASSE", "claire").strip().lower()      # meme reglage que la cabine et les deux portes
BAS_ = (s_((.0212, .0262, .0319)), .46) if PAROI == "sombre" else (s_((.376, .309, .238)), .50)
N_ = [  # nom, sRVB, rugosite, metal, var. couleur, var. rugosite, usure, salete, libelle
 ("coque_ciel", (205, 193, 173), .58, 0, .02, .04, None, .08, "ciel commun (teinte du plafond et de la cabine)"),
 ("coque_creme", s_((.560, .535, .480)), .58, 0, .02, .04, None, .10, "garniture claire commune (cabine, habillage de la porte)"),
 ("coque_bas", BAS_[0], BAS_[1], 0, .03, .05, None, .16, "paroi basse gainee, reglage TBM_PAROI_BASSE = " + PAROI),
 ("coque_casquette", (28, 27, 30), .80, 0, .05, .05, ((52, 52, 54), .10), .14, "similicuir noir de la casquette"),
 ("coque_moquette", (84, 80, 74), .94, 0, .05, .02, None, .20, "moquette commune"),
 ("coque_noir_mat", (24, 24, 25), .78, 0, .04, .04, None, .12, "noir mat"),
 ("coque_noir_satin", (27, 27, 29), .42, 0, .05, .05, ((72, 72, 74), .16), .14, "plastique noir satine"),
 ("coque_joint", (27, 27, 28), .80, 0, .05, .04, None, .14, "joint de caoutchouc"),
 ("coque_collier", (210, 204, 190), .50, 0, .03, .04, None, .14, "collier peint creme"),
 ("coque_fil", (196, 184, 164), .70, 0, .05, .05, None, .10, "fil de couture beige"),
]
for n, c, r, m, vc, vr, us, sa, li in N_: MA.ajoute(n, c, r, m, vc, vr, us, sa, None, li); FIN[n] = n
GRAINS = dict(CUIR=["coque_bas"], CASQUETTE=["coque_casquette"], GARNITURE=["coque_creme"], CIEL=["coque_ciel"], MOQUETTE=["coque_moquette"])
def fin_(noeud, ile, f):
    if f == "creme":
        if noeud == "DIV_004_FIXE": return "coque_collier"
        return "coque_ciel" if noeud == "COQ_PLAFOND" and ile.startswith(("bloc_", "trou_")) else "coque_creme"
    if f in ("beige", "beige_ar"): return "coque_bas"
    if f == "moquette": return "coque_provisoire" if noeud.startswith("COQ_ARRIERE") else "coque_moquette"
    return dict(casquette="coque_casquette", noir_mat="coque_noir_mat", noir="coque_noir_satin", noir_satin="coque_noir_satin", joint="coque_joint", provisoire="coque_provisoire", couture="coque_fil").get(f, f)
def teintes(I):
    for n in I: n["fin"] = [fin_(n["noeud"], n["ile"].replace("_M", ""), f) for f in n["fin"]]
    return I
def densite(n):
    """poids des pixels : 1 pour tout ce qui porte un grain commun (meme echelle partout), plus pour les petites pieces, tres peu pour ce qu'on ne voit pas"""
    a = n["noeud"]
    if a.startswith("COQ_ARRIERE"): return .035
    if a == "COQ_CLOISON" or a == "COQ_PLANCHER" and n["ile"].startswith("rainure_") and "bout" not in n["ile"]: return .15
    if n["ile"].startswith(("bavette", "envers", "joue_")): return .30
    if any(f == "coque_moquette" for f in n["fin"]): return .5
    if any(f == "coque_ciel" for f in n["fin"]): return .75      # plafond uni : meme densite pour tout ce qui porte le grain du ciel
    if n["ile"].startswith("vis_"): return 2.0
    if n["ile"] == "bouteille": return 1.15
    if a.startswith(("DIV_", "DRO_", "SUP_", "GAU_")): return 1.7
    return 1.0
