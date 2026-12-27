from pbr import *
A = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.07))
S = charge_pbr(["TRAIN_GAUCHE"], A)
im, Q, mc, ma, F = rp(S, regarde((2.06, -1.05, -3.45), (2.03, -1.16, -4.05), .30), 1200, 950, MOI + "p14_frein.png", soleil=(.2, .7, .7)); moyennes(Q, mc, ma, F, .01)
# valeurs brutes de matiere sur la jante : occlusion, rugosite, metal, couleur, par rayon autour de l'essieu
v = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"].startswith("ROUE_G")]); b0, b1 = v.min(0), v.max(0); c = (b0 + b1) / 2; print("roue", b0.round(3), b1.round(3), "centre", c.round(3))
