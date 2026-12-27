from pbr import *
R = "H:/TBM 980/TBM 960/TBM projet tempo/refs/train/video/"
S = charge_pbr(["CAPOT", "TRAIN", "FUSELAGE"]); so = (.7, .8, .1)
im, Q, mc, ma, F = rp(S, regarde((1.7, -.72, -1.02), (0., -.86, -1.20), .20), 1200, 960, MOI + "travail/p05_gauche.png", soleil=so); print("--- gauche"); moyennes(Q, mc, ma, F, .006)
im, Q, mc, ma, F = rp(S, regarde((1.05, -.62, -.15), (0., -.78, -1.22), .22), 1200, 960, MOI + "travail/p05_34.png", soleil=(.5, .7, .6)); print("--- 3/4"); moyennes(Q, mc, ma, F, .006)
im, Q, mc, ma, F = rp(S, regarde((1.5, -1.12, -1.0), (0., -1.18, -1.176), .19), 1200, 960, MOI + "travail/p05_roue.png", soleil=so); print("--- roue"); moyennes(Q, mc, ma, F, .006)
cote(MOI + "travail/p05_gauche.png", R + "t1086.5_1560_980_700.jpg", MOI + "cmp_avant_gauche.jpg", 900, ("NOUS", "Vrai TBM 960 de 2025 (video, 1086,5 s)"))
cote(MOI + "travail/p05_34.png", R + "t1096_3120_1290_640.jpg", MOI + "cmp_avant_34.jpg", 900, ("NOUS", "Vrai TBM 960 de 2025 (video, 1096 s)"))
cote(MOI + "travail/p05_roue.png", R + "g1088_1640_1690_586.jpg", MOI + "cmp_roue_avant.jpg", 900, ("NOUS", "Vrai TBM 960 de 2025 (video, 1088 s)"))
