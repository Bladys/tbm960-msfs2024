from outils_rendu import *
S = net(charge(["FUSELAGE", "CAPOT", "MOTEUR", "TRAIN"], FERME)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
# le puits vu de dessous, train sorti ; regard vers le haut, l'avant de l'avion en haut de l'image
def dessous(x, y, z, vx, vy, vz, champ, nom, sol):
    im, Q, X = rend(S, regarde((x, y, z), (vx, vy, vz), champ), 1300, 950, MOI + nom, soleil=sol); print("##", nom); noms(S, Q, .004)
dessous(.02, -1.45, -2.30, 0., -.45, -1.72, .52, "v04_puits_av_dessous.png", (.1, -.9, .3))
dessous(.25, -1.05, -.70, 0., -.50, -1.62, .30, "v04_puits_av_devant.png", (.3, -.5, .8))
dessous(-.10, -.95, -2.75, .0, -.44, -1.90, .42, "v04_puits_av_derriere.png", (.1, -.7, -.7))
