from outils_rendu import *
RENTRE = dict(TRAIN=dict(TRAIN_AVANT=0.), TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667, AMORTISSEUR_PRINCIPAL_G=0.), TRAIN_DROIT=dict(TRAIN_PRINCIPAL_D=6.6667, AMORTISSEUR_PRINCIPAL_D=0.))
S = net(charge(["FUSELAGE", "CAPOT", "MOTEUR", "TRAIN", "AILE_GAUCHE", "TRAIN_GAUCHE", "AILE_DROITE", "TRAIN_DROIT"], RENTRE)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
im, Q, X = rend(S, regarde((.01, -6.2, -2.6), (0., -.5, -2.61), .42), 1300, 1000, MOI + "v05_dessous_rentre.png", soleil=(.3, -.8, .4)); noms(S, Q, .001)
im, Q, X = rend(S, regarde((.4, -2.6, -1.2), (0., -.60, -1.80), .36), 1300, 950, MOI + "v05_trappe_av_fermee.png", soleil=(.3, -.7, .6)); noms(S, Q, .001)
im, Q, X = rend(S, regarde((1.2, -2.6, -3.6), (1.50, -.52, -4.00), .30), 1300, 950, MOI + "v05_puits_g_rentre.png", soleil=(.3, -.7, .6)); noms(S, Q, .001)
