from vues import *
TT = {k: dict(v) for k, v in FERME.items()}; TT.setdefault("AILE_GAUCHE", {}).update(VOLET_G=11.33, AILERON_G=3.33); TT.setdefault("AILE_DROITE", {}).update(VOLET_D=11.33)
V3 = dict(sorti_ar=((3.6, .35, -7.2), (2.9, -.45, -4.7), .34, (.6, .7, -.3)), sorti_haut=((3.0, 1.0, -5.9), (2.6, -.35, -4.5), .34, (.6, .7, -.3)), sorti_bas=((3.9, -1.25, -5.4), (2.9, -.45, -4.5), .42, (.6, .3, -.3)), sorti_bout=((6.2, .1, -5.4), (4.7, -.2, -4.5), .30, (.6, .7, -.3)))
S = Scene(MOD, TT, livree=None if "blanc" in sys.argv else "RAYSTUDIO_N530VX", q=2048)
for n in sys.argv[1].split(","):
    o, v, g, so = V3[n]; im, Q, Z = rend(S, regarde(o, v, g), 1200, 800, W + "vo_%s%s.png" % (n, "_blanc" if "blanc" in sys.argv else ""), soleil=so, ombres=True, ss=2); print(n, round(time.time() - t0, 1), flush=True)
