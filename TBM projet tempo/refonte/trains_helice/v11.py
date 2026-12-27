from outils_rendu import *
P = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.95), AILE_GAUCHE={}, FUSELAGE={})
S = net(charge(["FUSELAGE", "AILE_GAUCHE", "TRAIN_GAUCHE"], P))
B = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/"
im, Q, X = rend(S, regarde((.78, -.70, -2.45), (2.02, -.80, -4.02), .33), 1500, 1000, MOI + "travail/v11_b.png", soleil=(-.5, .6, .8)); noms(S, Q, .02)
im, Q, X = rend(S, regarde((3.75, -.62, -2.75), (2.10, -.78, -4.10), .34), 1500, 1000, MOI + "travail/v11_c.png", soleil=(.8, .7, .5)); noms(S, Q, .02)
cote(MOI + "travail/v11_b.png", B + "daher_trappe_basse_b.jpg", MOI + "cmp_principal_dedans.jpg", 760, ("NOUS (jambe gauche, 90 mm de chrome)", "Photo officielle Daher (version non precisee)"))
cote(MOI + "travail/v11_c.png", B + "daher_trappe_basse_c.jpg", MOI + "cmp_principal_dehors.jpg", 760, ("NOUS (livree Raystudio)", "Photo officielle Daher (version non precisee)"))
