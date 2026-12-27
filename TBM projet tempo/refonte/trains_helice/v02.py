from outils_rendu import *
S = net(charge(["FUSELAGE", "CAPOT", "TRAIN"], FERME)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
soleil = (.7, .8, .1)
# meme vue que la video 1086,5 s : cote gauche, legerement devant
im, Q, X = rend(S, regarde((1.7, -.72, -1.02), (0., -.86, -1.20), .20), 1200, 960, MOI + "v02_avant_gauche.png", soleil=soleil); noms(S, Q, .003)
# meme vue que la video 1096 s : trois quarts avant gauche
im, Q, X = rend(S, regarde((1.05, -.62, -.15), (0., -.78, -1.22), .22), 1200, 960, MOI + "v02_avant_34.png", soleil=(.5, .7, .6)); noms(S, Q, .003)
# roue de gauche
im, Q, X = rend(S, regarde((1.5, -1.12, -1.0), (0., -1.18, -1.176), .19), 1200, 960, MOI + "v02_roue_gauche.png", soleil=soleil); noms(S, Q, .003)
