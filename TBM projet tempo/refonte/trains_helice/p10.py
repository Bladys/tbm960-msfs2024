from pbr import *
from outils_rendu import FERME
import sys
P = "H:/TBM 980/TBM 960/TBM projet tempo/train/photos/"
S = charge_pbr(["FUSELAGE", "CAPOT", "MOTEUR", "TRAIN"], FERME)
im, Q, mc, ma, F = rp(S, regarde((.06, -.86, -2.40), (-.03, -.50, -1.62), .62), 1200, 760, MOI + "p10_puits_derriere.png", soleil=(-.2, .25, -.9), ombre=False); moyennes(Q, mc, ma, F, .006)
im, Q, mc, ma, F = rp(S, regarde((.03, -.80, -2.10), (-.05, -.46, -1.50), .36), 1200, 760, MOI + "p10_puits_derriere_pres.png", soleil=(-.2, .25, -.9), ombre=False); moyennes(Q, mc, ma, F, .006)
