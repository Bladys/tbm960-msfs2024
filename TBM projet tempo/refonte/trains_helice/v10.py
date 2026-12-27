from gros_plan import *
S = net(charge(["TRAIN", "CAPOT", "MOTEUR", "FUSELAGE"], dict(CAPOT=dict(CAPOT_PORTE_G=3.33, CAPOT_PORTE_D=3.33)))); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
# capot ouvert : ce que voit une personne debout a gauche de l'avion
im, Q, X = rend(S, regarde((1.35, .25, -1.55), (.25, -.25, -1.75), .34), 1200, 900, MOI + "travail/v10_capot_ouvert_g.png", soleil=(.8, .6, .2)); noms(S, Q, .01)
im, Q, X = rend(S, regarde((.95, .02, -1.55), (.36, -.32, -1.80), .28), 1200, 900, MOI + "travail/v10_capot_ouvert_g_pres.png", soleil=(.8, .6, .2)); noms(S, Q, .01)
from composantes import composantes
for c in composantes("TRAIN"):
    m = c["V"].mean(0); t = c["V"].max(0) - c["V"].min(0)
    if c["noeud"].startswith("TRAIN_PUITS") and abs(m[0]) > .24 and len(c["T"]) > 20: print(len(c["T"]), "centre", m.round(3), "taille", t.round(3))
