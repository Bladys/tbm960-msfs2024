# -*- coding: utf-8 -*-
"""Images du poste depuis une camera du jeu, avec ou sans la tablette. Sert aussi de module : avion(tablette=...), image(D, camera, fichier)."""
import os, sys
import numpy as np
import geo as G
import scene as S; S.TRAVAIL = G.TRAV              # fichiers temporaires dans tablette/travail
import vue as V, etats as E, cameras as C, photo as F
from PIL import Image
IMG = os.path.join(G.ICI, "..", "images"); SOR = os.path.join(G.ICI, "..", "sortie")
CAM = {"PILOTE_VFR": ((0, 0, 0), (-6.7, -5.4), .35), "PILOTE_IFR": ((0, -.030, .120), (-10, -2), .35), "PILOTE_ATTERRISSAGE": ((0, .045, .060), (-7, 0), .35), "REGARD_GAUCHE": ((0, 0, 0), (0, -90), .35), "REGARD_GAUCHE_AVANT": ((0, 0, 0), (0, -60), .35), "COPILOTE": ((.640, 0, 0), (-6.7, 5.4), .35)}


def avion(tablette=None, temps=None, lod=0, fus=0, dossier_fus=None, etat=None, ailes=True, sans=()):
    D = V.Poste(); e = dict(E.REPOS if etat is None else etat)
    D.ajoute("TBM960_FUSELAGE", fus, sans=("ISSUE_BAIE_MESH",), dossier=dossier_fus or G.MOD); D.ajoute("TBM960_POSTE", 0, E.temps(e, 0), sans=("POSTE_ALLUMAGE_AUTO", "POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_AUTO", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON", "PANEL_COLLISION", "POSTE_MASQUE_VOLANT_G", "POSTE_MASQUE_VOLANT_D") + tuple(sans), dossier=G.MOD); D.ajoute("TBM960_CAPOT", 1); D.ajoute("TBM960_HELICE", 2)
    if ailes: D.ajoute("TBM960_AILE_GAUCHE", 2)
    if tablette: ajoute_tablette(D, tablette, temps, lod)
    D.lueur = {k: 0. for k in ("TBM960_POSTE_LAMPE_ROUGE", "TBM960_POSTE_LAMPE_AMBRE", "TBM960_POSTE_LAMPE_VERTE", "TBM960_POSTE_LAMPE_BLEUE", "TBM960_POSTE_LAMPE_ROUGE_CLAIRE", "TBM960_POSTE_LAMPE_TRAIN")}; D.lueur.update({"TBM960_ECRAN_" + c: 0. for c in "GCDT"}); return D


def ajoute_tablette(D, dossier, temps=None, lod=0, sans=(), base=None):
    t = os.path.join(dossier, "..", "texture")
    if os.path.isdir(t):
        for f in os.listdir(t):
            if f.endswith(".png"): x = Image.open(os.path.join(t, f)); F._T[f] = np.asarray(x.convert("RGBA") if "A" in x.getbands() else x.convert("RGB"))
    D.ajoute("TBM960_TABLETTE", lod, temps, sans=("TAB_ZONE_PINCE_H", "TAB_ZONE_PINCE_B", "TAB_ZONE_LOGEMENT", "TAB_ZONE_BOUTON") + tuple(sans), dossier=dossier, base=base)


def image(D, cam, fichier=None, L=1600, H=900, gain=1.0):
    (x, y, z), (tan, cap), zoom = CAM[cam] if isinstance(cam, str) else cam; o = (G.OEIL + np.array([-x, y, z])) / .0254; g = np.tan(np.arctan(zoom * 3.3125) / 2); P, X = V.rend(D, o, V.direction(o, cap, tan), g, L, H, "tb%d" % os.getpid(), gain=gain)
    if fichier: Image.fromarray(P).save(os.path.join(IMG, fichier), quality=90)
    return P, X


if __name__ == "__main__":
    D = avion()
    for c in ("PILOTE_VFR", "REGARD_GAUCHE_AVANT", "PILOTE_ATTERRISSAGE", "PILOTE_IFR"): image(D, c, "avant_%s.jpg" % c.lower())
