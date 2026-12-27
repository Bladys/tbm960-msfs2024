from rendu import *
S = Scene(["FUSELAGE", "AILE_GAUCHE"], FERME, livree="RAYSTUDIO_N530VX", q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
o, v = (1.55, .05, -2.5), (.64, -.37, -3.25)
for m in ("jeu", "zebre", "maille"): rend(S, regarde(o, v, .055), 900, 700, W + "pli2_%s.png" % m, soleil=(.45, .8, .35), mode=m, relief=True, ombres=m == "jeu", ss=2 if m == "jeu" else 1)
planche([W + "pli2_%s.png" % m for m in ("jeu", "zebre", "maille")], W + "pli2.png", 500, titres=["NOUS (livree Raystudio)", "RAYURES DE REFLET", "MAILLAGE"], col=3)
