from pbr import *
R = "H:/TBM 980/TBM 960/TBM projet tempo/refs/train/video/"
S = charge_pbr(["TRAIN"]); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
for n in ("TRAIN_TOURNANT_MESH", "TRAIN_AMORT_TIGE", "TRAIN_LEVIER_GALET_G_MESH", "TRAIN_COMPAS_HAUT_MESH"):
    v = [s["V"].reshape(-1, 3) for s in S if s["noeud"] == n]
    if v: v = np.concatenate(v); print(n, v.min(0).round(3), v.max(0).round(3))
c = np.array((.03, -.835, -1.33))
im, Q, mc, ma, F = rp(S, regarde(c + np.array((.62, .06, .14)), c, .17), 1200, 900, MOI + "p13_collier_gauche.png", soleil=(.8, .7, .3)); moyennes(Q, mc, ma, F, .006)
cote(MOI + "p13_collier_gauche.png", R + "g1086.5_1850_960_440.jpg", MOI + "cmp_collier_gauche.jpg", 900, ("NOUS", "Vrai TBM 960 (video 2025, 18 min 06)"))
