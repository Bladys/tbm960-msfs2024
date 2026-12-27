from rendu import *
S = Scene(["FUSELAGE", "AILE_GAUCHE", "AILE_DROITE"], FERME, livree=None, q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
V = dict(ar_g=((1.35, -.35, -6.25), (.50, -.50, -5.70), .20), mil_g=((1.55, -1.15, -5.75), (.74, -.58, -5.02), .20), mil_d=((-1.55, -1.15, -5.75), (-.74, -.58, -5.02), .20), ar_d=((-1.35, -.35, -6.25), (-.50, -.50, -5.75), .20))
R = []
for n, (o, v, g) in V.items():
    for m in ("jeu", "zebre", "maille"): R.append(rend(S, regarde(o, v, g), 760, 520, None, soleil=(.45 if v[0] > 0 else -.45, .5, -.5), mode=m, relief=True, ombres=False, ss=2 if m == "jeu" else 1)[0])
    print(n, flush=True)
planche(R, W + "replis_ar.png", 420, titres=[n + " " + m for n in V for m in ("jeu", "zebre", "maille")], col=3)
