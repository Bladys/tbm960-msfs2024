from pbr import *
B = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/"
S = charge_pbr(["AILE_GAUCHE", "TRAIN_GAUCHE", "FUSELAGE"], dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.95)))
im, Q, mc, ma, F = rp(S, regarde((.78, -.70, -2.45), (2.02, -.80, -4.02), .33), 1500, 1000, MOI + "travail/p02_b.png", soleil=(-.5, .6, .8)); moyennes(Q, mc, ma, F, .006)
print("---- dehors"); im, Q, mc, ma, F = rp(S, regarde((3.75, -.62, -2.75), (2.10, -.78, -4.10), .34), 1500, 1000, MOI + "travail/p02_c.png", soleil=(.8, .7, .5)); moyennes(Q, mc, ma, F, .006)
cote(MOI + "travail/p02_b.png", B + "daher_trappe_basse_b.jpg", MOI + "cmp_principal_dedans.jpg", 760, ("NOUS (jambe gauche, 90 mm de chrome)", "Photo officielle Daher (version non precisee)"))
cote(MOI + "travail/p02_c.png", B + "daher_trappe_basse_c.jpg", MOI + "cmp_principal_dehors.jpg", 760, ("NOUS (livree Raystudio)", "Photo officielle Daher (version non precisee)"))
