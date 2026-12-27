# -*- coding: utf-8 -*-
"""Ce que l'oeil du pilote voit : part visible de chaque cible, et premier sol visible au-dessus du nez.
python oeil.py            mesure les yeux de la liste YEUX ; python oeil.py image  rend aussi la vue de chaque oeil"""
import os, sys
import numpy as np
import vue as V, etats as E, cameras as C
from PIL import Image

YEUX = {"0.5.0 (avant)": ((11.4, 25.2, -135.2), 0, 0), "regle le 23/12 (retenu)": ((12.6, 22.3, -142.5), -5.4, -6.7), "atterrissage": ((12.6, 24.07, -140.14), 0, -7), "instruments": ((12.6, 21.12, -137.78), -2, -10), "place droite": ((-12.6, 22.3, -142.5), 5.4, -6.7)}
CIBLES = {"WARNING": ["POSTE_ALARME"], "CAUTION": ["POSTE_PRUDENCE"], "ecran gauche": ["TBM960_ECRAN_G"], "ecran central": ["TBM960_ECRAN_C"], "ecran droit": ["TBM960_ECRAN_D"], "vertes": ["POSTE_VERT_N", "POSTE_VERT_L", "POSTE_VERT_R"], "GEAR UNSAFE": ["POSTE_GEAR_UNSAFE"], "levier de train": ["POSTE_TRAIN"], "frein de parc": ["POSTE_FREIN_PARC"], "manette": ["POSTE_GAZ"], "volets": ["POSTE_VOLETS"], "molette": ["POSTE_COMP_PROFONDEUR"], "plafond ENGINE MODE": ["POSTE_CAPOT_MOTEUR"]}
SOL = lambda a: -54.0 + (a + 46.3) * -.005345


def avion(etat=None, ailes=True):
    D = E.poste(etat, sans=("POSTE_ALLUMAGE_AUTO", "POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_AUTO", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON", "PANEL_COLLISION")); D.ajoute("TBM960_CAPOT", 1); D.ajoute("TBM960_HELICE", 1)
    if ailes: D.ajoute("TBM960_AILE_GAUCHE", 2); D.ajoute("TBM960_AILE_DROITE", 2)
    return D


def part_visible(D, oeil, noms, L=900, H=600):
    """rapport entre les pixels de la cible vus dans l'avion et ceux de la cible seule (verres ignores : ils laissent voir)"""
    M = np.concatenate(D.M); ver = np.array([V.verre(m) or V.etiquette(m) for m in D.mj])[M]; de = np.zeros(len(M), bool); pos = 0
    for deb, k, mod, n, cle, nom, mat in D.T:
        if nom in noms: de[deb:deb + k] = True
    P = np.vstack(D.P)[de].reshape(-1, 3) / .0254; c = (P.min(0) + P.max(0)) / 2; d = np.linalg.norm(P - np.array(oeil), axis=1).min(); r = np.linalg.norm(P - c, axis=1).max(); g = min(1.2, 1.15 * r / max(d, r)); K = C.camera(np.array([oeil], float) * .0254, np.array([c]) * .0254, np.array([g]))
    seul = V.lance(D, de & ~ver, K, L, H, "os"); tout = V.lance(D, ~ver, K, L, H, "ot"); s = seul[..., 0] >= 0; vu = s & (tout[..., 0] >= 0) & de[np.maximum(tout[..., 0].astype(int), 0)]; v = c - np.array(oeil); return vu.sum() / max(1, s.sum()), np.degrees(np.arctan2(-v[0], v[2])), np.degrees(np.arctan2(v[1], np.hypot(v[0], v[2]))), np.degrees(2 * np.arctan(r / np.linalg.norm(v)))


def nez(D, oeil, sans_helice=True):
    """pour chaque cap, tangage le plus bas ou plus rien de l'avion ne cache le dehors, en partant de l'horizon"""
    M = np.concatenate(D.M); ver = np.array([V.verre(m) or V.etiquette(m) for m in D.mj])[M]; hel = np.zeros(len(M), bool)
    for deb, k, mod, n, cle, nom, mat in D.T:
        if mod == "TBM960_HELICE" and "CONE" not in nom: hel[deb:deb + k] = True
    L, H = 1200, 900; g = np.tan(np.radians(20)); K = C.camera(np.array([oeil], float) * .0254, np.array([V.direction(oeil, 0, 0)]) * .0254, np.array([g])); X = V.lance(D, ~ver & ~(hel if sans_helice else False), K, L, H, "on")[..., 0] >= 0; y = (1 - (np.arange(H) + .5) / H * 2) * g; x = ((np.arange(L) + .5) / L * 2 - 1) * g * L / H; R = {}
    for cap in (-15, -10, -5, -2.5, 0, 2.5, 5, 10):
        j = int(np.argmin(abs(np.degrees(np.arctan(x)) - cap))); i0 = int(np.argmin(abs(y))); col = X[:, j]; i = i0
        while i > 0 and col[i]: i -= 1                      # l'horizon est cache : remonter jusqu'au premier pixel libre
        if i == i0:
            while i < H - 1 and not col[i + 1]: i += 1
        R[cap] = np.degrees(np.arctan(y[i] * np.cos(np.radians(cap))))
    return R


if __name__ == "__main__":
    D = avion(); image = "image" in sys.argv[1:]
    for nom, (o, lacet, tang) in YEUX.items():
        o = np.array(o, float); print("==", nom, o, "cap %.1f tangage %.1f" % (lacet, tang)); l = []
        for c, n in CIBLES.items(): p, az, el, t = part_visible(D, o, n); l.append("%s %d %% (cap %+.0f, site %+.0f)" % (c, round(100 * p), az, el))
        print("   " + " ; ".join(l)); R = nez(D, o); h = o[1] - SOL(o[2]); print("   dehors visible jusqu'a :", " ; ".join("cap %+g : %.1f deg%s" % (k, v, " = sol a %.0f m" % (h * .0254 / np.tan(np.radians(-v + .0))) if v < -.2 else "") for k, v in R.items()))
        if image: V.rend(D, o, V.direction(o, lacet, tang), .62, 1600, 1000, "oe", fichier="oeil_%s.jpg" % nom.split()[0].replace(".", ""))
