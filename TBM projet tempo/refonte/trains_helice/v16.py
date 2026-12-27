from outils_rendu import *
S = net(charge(["CAPOT", "TRAIN"], FERME)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
im, Q, X = rend(S, regarde((-1.25, -.85, -1.35), (0, -.80, -1.30), .30), 1200, 950, MOI + "travail/v16_droite.png", soleil=(-.8, .5, .4)); noms(S, Q, .03)
im, Q, X = rend(S, regarde((-.55, -.80, -1.38), (0, -.80, -1.285), .16), 1200, 950, MOI + "travail/v16_droite_pres.png", soleil=(-.8, .5, .4))
im, Q, X = rend(S, regarde((.55, -.80, -1.38), (0, -.80, -1.285), .16), 1200, 950, MOI + "travail/v16_gauche_pres.png", soleil=(.8, .5, .4))
for k, s in enumerate(S):
    if s["dec"] or "ETIQ" in s["mat"].upper(): print(s["noeud"], s["mat"], len(s["V"]), s["V"].reshape(-1, 3).min(0).round(3), s["V"].reshape(-1, 3).max(0).round(3))
