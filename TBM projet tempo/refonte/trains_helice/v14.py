from outils_rendu import *
B = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/"
P = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.95), AILE_GAUCHE={})
S = net(charge(["AILE_GAUCHE", "TRAIN_GAUCHE"], P))
im, Q, X = rend(S, regarde((1.02, -.95, -2.95), (1.96, -1.17, -4.06), .235), 1000, 1000, MOI + "travail/v14_roue.png", soleil=(-.6, .6, .7))
r = Image.open(B + "daher_trappe_basse_b.jpg").convert("RGB"); r.crop((700, 520, 1160, 980)).resize((1000, 1000), Image.LANCZOS).save(MOI + "travail/ref_b_roue.png")
cote(MOI + "travail/v14_roue.png", MOI + "travail/ref_b_roue.png", MOI + "cmp_roue_principale.jpg", 900, ("NOUS", "Photo officielle Daher, agrandie 2 fois (version non precisee)"))
r.crop((780, 280, 1120, 620)).resize((1000, 1000), Image.LANCZOS).save(MOI + "travail/ref_b_compas.png")
im, Q, X = rend(S, regarde((1.02, -.62, -2.80), (2.02, -.83, -4.02), .17), 1000, 1000, MOI + "travail/v14_compas.png", soleil=(-.6, .6, .7))
cote(MOI + "travail/v14_compas.png", MOI + "travail/ref_b_compas.png", MOI + "cmp_compas_principal.jpg", 900, ("NOUS", "Photo officielle Daher, agrandie 3 fois (version non precisee)"))
