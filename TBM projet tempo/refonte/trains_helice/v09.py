from gros_plan import *
S = net(charge(["TRAIN", "CAPOT", "MOTEUR", "FUSELAGE"], FERME)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
(im, Q, X), C, u = gros_plan(S, (-.145, -.325, -1.935), .35, .30, "travail/v09_a.png", rayon=.30); noms(C, Q, .02)
(im, Q, X), C, u = gros_plan(S, (.385, -.295, -1.835), .45, .30, "travail/v09_b.png", rayon=.35); noms(C, Q, .02)
(im, Q, X), C, u = gros_plan(S, (.085, -.491, -1.252), .35, .30, "travail/v09_c.png", rayon=.30); noms(C, Q, .02)
