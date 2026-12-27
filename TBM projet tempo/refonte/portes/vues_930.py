# -*- coding: utf-8 -*-
"""Nos portes sous les angles des images du 930. Usage : vues_930.py 8 9 4 2"""
import json, time
from rendu import *
J = json.load(open(ICI + "cameras.json")); R_ = T + "pause_2412/retour_2512/"
F = {"2": "930_2_porte_pilote_tranche_avant.png", "4": "930_4_porte_pilote_dedans_depuis_dehors.png", "8": "930_8_porte_cabine_dedans.png", "9": "930_9_porte_cabine_bord_bas_et_carenage.png"}
SO = {"2": (.8, .6, -.2), "4": (.8, .5, -.2), "8": (.5, .8, .2), "9": (.8, .5, .2)}
for q in sys.argv[1:]:
    t0 = time.time(); K = np.array(J[F[q]]["cam"], np.float32); L, H = J[F[q]]["taille"]; W = 1200 if L > H else (900 if q == "4" else 500); h = round(W * H / L)
    S = charge(["FUSELAGE", "COCKPIT", "TABLETTE", "CAPOT", "HELICE", "AILE_GAUCHE"])
    im, Q = rend(S, K, W, h, ICI + "nous_930_%s.png" % q, soleil=SO[q], force=1.2); print(q, (W, h), "%.0f s" % (time.time() - t0)); noms(S, Q, .004)
    cote(im, R_ + F[q], ICI + "cote_930_%s.png" % q, ("TBM 960 : nous (rendu)", "TBM 930 d'Asobo (meme angle)"), haut=min(h, H))
