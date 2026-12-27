from pbr import *
B = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/"
S = charge_pbr(["AILE_GAUCHE", "TRAIN_GAUCHE"], dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.95)))
im, Q, mc, ma, F = rp(S, regarde((1.02, -.95, -2.95), (1.96, -1.17, -4.06), .235), 1000, 1000, MOI + "travail/p03_roue.png", soleil=(-.6, .6, .7)); print("--- roue"); moyennes(Q, mc, ma, F, .01)
cote(MOI + "travail/p03_roue.png", MOI + "travail/ref_b_roue.png", MOI + "cmp_roue_principale.jpg", 900, ("NOUS", "Photo officielle Daher, agrandie 2 fois (version non precisee)"))
im, Q, mc, ma, F = rp(S, regarde((1.02, -.62, -2.80), (2.02, -.83, -4.02), .17), 1000, 1000, MOI + "travail/p03_compas.png", soleil=(-.6, .6, .7)); print("--- compas"); moyennes(Q, mc, ma, F, .01)
A = np.asarray(im); g = np.zeros((1000, 1000), bool)
im2, Q, mc, ma, F = rp(S, regarde((1.02, -.62, -2.80), (2.02, -.83, -4.02), .17), 1000, 1000, MOI + "travail/p03_compas_comp.png", quoi="comp")
cote(MOI + "travail/p03_compas.png", MOI + "travail/ref_b_compas.png", MOI + "cmp_compas_principal.jpg", 900, ("NOUS", "Photo officielle Daher, agrandie 3 fois (version non precisee)"))
