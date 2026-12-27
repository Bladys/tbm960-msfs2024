from rendu import *
S = Scene(["FUSELAGE", "AILE_GAUCHE"], FERME, livree=None, q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
o, v = (1.75, .15, -2.35), (.655, -.36, -3.24)
for m in ("jeu", "zebre", "maille"):
    im, Q, Z = rend(S, regarde(o, v, .15), 900, 700, W + "pli_%s.png" % m, soleil=(.45, .8, .35), mode=m, relief=True, ombres=m == "jeu", ss=2 if m == "jeu" else 1)
planche([W + "pli_%s.png" % m for m in ("jeu", "zebre", "maille")], W + "pli_karman.png", 500, titres=["NOUS", "RAYURES DE REFLET", "MAILLAGE"], col=3)
