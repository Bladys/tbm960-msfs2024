# -*- coding: utf-8 -*-
"""Vue du pilote sous tension : pages du lot des ecrans posees sur les vitres par leur depliage, voyants allumes. python sous_tension.py"""
import sys
import numpy as np
from PIL import Image
import vue as V, etats as E
T = "H:/TBM 980/TBM 960/TBM projet tempo/ecran/travail/"; PO = np.array([12.6, 22.3, -142.5])
lit = lambda f: (np.asarray(Image.open(f).convert("RGB")).astype(float) / 255) ** 2.2
PAGES = {"TBM960_ECRAN_G": lit(T + "sans_serveur_pfd.png"), "TBM960_ECRAN_C": lit(T + "sans_serveur_mfd.png"), "TBM960_ECRAN_D": lit(T + "sans_serveur_pfd.png")}
ANC = V.eclaire


def eclaire(D, X, K, poste=True):
    I, al = ANC(D, X, K, poste); M = np.concatenate(D.M); UV = np.vstack(D.UV).reshape(-1, 3, 2); t = X[..., 0].astype(np.int64)
    for k, m in enumerate(D.mj):
        if m["name"] not in PAGES: continue
        q = (t >= 0) & (M[np.maximum(t, 0)] == k)
        if not q.any(): continue
        u, v = X[..., 1][q], X[..., 2][q]; w = np.c_[1 - u - v, u, v]; b = np.einsum("pk,pkc->pc", w, UV[t[q]]); P = PAGES[m["name"]]; h, l = P.shape[:2]; I[q] = I[q] * .15 + 1.3 * P[np.clip((b[:, 1] * h).astype(int), 0, h - 1), np.clip((b[:, 0] * l).astype(int), 0, l - 1)]
    return I, al


if __name__ == "__main__":
    V.eclaire = eclaire; etat = dict(POSTE_SOURCE=50, POSTE_GENERATRICE=50, POSTE_NAV=100, POSTE_ECLATS=100, POSTE_FREIN_PARC=100, POSTE_AUX_BP=100, POSTE_AP_TRIMS=100, POSTE_CAPOT_MOTEUR=100, POSTE_MODE_MOTEUR=100)
    vert = {m: 1.6 for m in E.K.LAMPE}; eteint = dict(vert, TBM960_POSTE_LAMPE_ROUGE_CLAIRE=0, TBM960_POSTE_LAMPE_TRAIN=0)
    for nom, sans, oeil, vise, g, lu, L, H in (("r1_sous_tension.jpg", (), PO, V.direction(PO, -5.4, -6.7), .62, eteint, 1600, 1000), ("r2_voyants_train.jpg", ("POSTE_COLONNE_VOLANT_G",), PO, (10.5, 8, -113.5), .16, vert, 900, 600), ("r3_plafond_lampes.jpg", ("POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_MAN"), (-3.5, 22, -141), (-3.5, 31.2, -131.5), .28, vert, 1200, 700)):
        D = E.poste(sans=sans if nom.startswith("r3") else tuple(sans) + ("POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON"), **etat); D.lueur.update(lu); V.rend(D, oeil, vise, g, L, H, "st", fichier=nom); print(nom, flush=True)
