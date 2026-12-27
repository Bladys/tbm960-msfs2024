# -*- coding: utf-8 -*-
"""Gros plans des petits equipements de cabine, avec leurs etiquettes (scene.py les montre, mon eclairage non)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cote_a_cote_outil import cote
O = MOI + "images/"; F = scene.charge(["FUSELAGE"], scene.FERME); F = [s for s in F if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
V = {"commande de teinte R3 et ecran de confort": ((-.20, .42, -5.18), (-.60, .36, -5.17), .42), "prise et accoudoir, siege arriere droit": ((-.12, .22, -5.62), (-.57, .02, -5.74), .30), "interrupteur de siege chauffant": ((.10, -.05, -5.32), (.15, -.185, -5.10), .26), "porte-gobelet gauche, bouton CLOSE DOOR": ((.12, .35, -4.95), (.58, .22, -4.90), .42), "bouches d'air, trappe a masques": ((-.02, .25, -5.35), (-.22, .78, -5.48), .42), "table, pochette": ((-.05, .20, -5.20), (-.56, .02, -5.24), .55)}
L = []
for t, (o, v, g) in V.items(): im, Q, X = scene.rend(F, regarde(o, v, g), 620, 460, O + "tmp_eq.png", soleil=(.35, .8, .45)); L.append((t, Image.open(O + "tmp_eq.png").convert("RGB")))
cote(L[:3], O + "equipements_1.png", 460); cote(L[3:], O + "equipements_2.png", 460)
