from pbr import *
RENTRE = dict(TRAIN=dict(TRAIN_AVANT=0.), TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667), TRAIN_DROIT=dict(TRAIN_PRINCIPAL_D=6.6667))
S = charge_pbr(["CAPOT", "FUSELAGE", "TRAIN", "AILE_GAUCHE", "TRAIN_GAUCHE", "AILE_DROITE", "TRAIN_DROIT"], RENTRE)
im, Q, mc, ma, F = rp(S, regarde((.9, -1.55, -.55), (0., -.42, -1.75), .42), 1200, 900, MOI + "p06_trappe_av_fermee.png", soleil=(.6, -.25, .5)); print("--- trappe avant fermee"); moyennes(Q, mc, ma, F, .004)
im, Q, mc, ma, F = rp(S, regarde((1.45, -2.6, -3.0), (1.35, -.4, -4.0), .45), 1200, 900, MOI + "p06_portes_principales_fermees.png", soleil=(.6, -.35, .5)); print("--- train principal rentre"); moyennes(Q, mc, ma, F, .004)
