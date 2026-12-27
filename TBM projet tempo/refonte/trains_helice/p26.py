from pbr import *
A = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.1)); S = charge_pbr(["TRAIN_GAUCHE"], A)
im, Q, mc, ma, F = rp(S, regarde((1.62, -.78, -4.62), (2.107, -.833, -4.124), .22), 1200, 900, MOI + "p26_trou_porte_jambe.png", soleil=(-.6, .5, -.6))
S2 = [s for s in S if not s["noeud"].startswith("PORTE_JAMBE")]; S3 = []
for s in S2:
    if s["noeud"].startswith("COULISSE") and s["mat"].endswith("VOILURE"): continue
    S3.append(s)
im, Q, mc, ma, F = rp(S3, regarde((2.62, -1.05, -3.92), (2.05, -1.18, -4.09), .30), 1200, 950, MOI + "p26_frein_dehors.png", soleil=(.8, .5, .5), ombre=False); moyennes(Q, mc, ma, F, .01)
