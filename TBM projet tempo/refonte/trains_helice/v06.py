from gros_plan import *
S = net(charge(["TRAIN", "CAPOT", "MOTEUR", "FUSELAGE"], FERME)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
(im, Q, X), C, u = gros_plan(S, (-.109, -.361, -1.975), .35, .30, "v06_puits_av_bout_12mm.png", rayon=.45); noms(C, Q, .01)
S = net(charge(["AILE_GAUCHE", "TRAIN_GAUCHE", "FUSELAGE"], FERME))
(im, Q, X), C, u = gros_plan(S, (.972, -.440, -4.234), .35, .30, "v06_puits_g_bout_13mm.png", rayon=.45); noms(C, Q, .01)
