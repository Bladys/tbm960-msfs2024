from pbr import *
from PIL import Image
D = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_puits/images/"
cote(MOI + "p14_frein.png", D + "retrofit_trappe_basse_4.png", MOI + "cmp_frein.jpg", 900, ("NOUS (jambe gauche)", "Photo officielle Daher (jambe droite, version non precisee)"))
S = charge_pbr(["AILE_GAUCHE", "TRAIN_GAUCHE", "FUSELAGE", "CARENAGE"] if False else ["AILE_GAUCHE", "TRAIN_GAUCHE", "FUSELAGE"], dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.0)))
im, Q, mc, ma, F = rp(S, regarde((1.35, -1.55, -3.55), (1.25, -.42, -3.98), .50), 1200, 900, MOI + "p16_puits_gauche.png", soleil=(.2, -.8, .5), ombre=False); moyennes(Q, mc, ma, F, .006)
im, Q, mc, ma, F = rp(S, regarde((1.05, -1.0, -3.75), (1.12, -.40, -4.02), .55), 1200, 900, MOI + "p16_puits_gauche_pres.png", soleil=(.2, -.8, .5), ombre=False); moyennes(Q, mc, ma, F, .006)
print(Image.open(D + "N850BN_TBM850_dessous_2014.jpg").size, Image.open(D + "OEEKZ_TBM960_dessous.jpg").size, Image.open(D + "avweb_lEra7_maxres3_verins.jpg").size)
