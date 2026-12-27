import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
R = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results" + "\\"
im = Image.open(R + "image-c8a8c629c1d6b0780f668946ab3aca8bf7b1633f650fd572ce33afe8d602d5bc.webp").convert("RGB"); im.save(ICI + "930_8_porte_cabine_dedans.png")
q = sys.argv[1]
if q == "cabine":
    S = [s for s in charge(["FUSELAGE"], OUVERT) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
    im, Q, X = rend(S, regarde((.35, .05, -5.75), (1.02, 1.05, -5.52), .62), 1500, 850, ICI + "n8_porte_cabine_dedans.png", soleil=(.2, -.5, .3)); noms(S, Q, .003)
else:
    S = charge(["CAPOT", "MOTEUR", "FUSELAGE"], dict(CAPOT=dict(CAPOT_PORTE_G=3.33)))
    S = [s for s in S if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
    im, Q, X = rend(S, regarde((1.75, .95, -1.0), (.25, .12, -1.42), .42), 1500, 1000, ICI + "n6_moteur_gauche.png", soleil=(.6, .7, .3)); noms(S, Q, .003)
