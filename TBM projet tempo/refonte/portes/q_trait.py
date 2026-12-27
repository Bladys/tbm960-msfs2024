# -*- coding: utf-8 -*-
"""Trait clair le long du renfoncement de l'escalier (vue 930_9) : jour, reflet ou face claire ?"""
import json
from pointe import *
J = json.load(open(ICI + "cameras.json"))["930_9_porte_cabine_bord_bas_et_carenage.png"]; K = np.array(J["cam"], np.float32); L, H = J["taille"]; W = 2400; h = round(W * H / L)
S = charge(["FUSELAGE", "COCKPIT"]); im, Q = rend(S, K, W, h, None, soleil=(.8, .5, .2), force=1.2, sur=1)
b = (60, 640, 1240, 1500); im.crop(b).save(ICI + "z_trait.png")
G = np.asarray(im.convert("L")).astype(int)
op = [k for k, s in enumerate(S) if not (s["dec"] or s["verre"])]
def clairs(nom, x0, y0, x1, y1, seuil):
    P = [(x, y) for y in range(y0, y1, 3) for x in range(x0, x1, 3) if G[y, x] > seuil]; print(nom, len(P), "pixels clairs"); pointe(S, K, W, h, P[:: max(1, len(P) // 8)][:9], nom)
clairs("bord haut du renfoncement", 200, 720, 1160, 880, 110)
clairs("coin du renfoncement", 440, 1300, 640, 1420, 110)
