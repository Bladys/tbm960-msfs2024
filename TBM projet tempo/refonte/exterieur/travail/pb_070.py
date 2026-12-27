"""pb_070.py : pare-brise vu de l'avant, fuselage de la 0.7.0 (avion/projet) et fuselage de la copie d'essai du poste detaille : les borniers du degivrage y sont-ils ?"""
from vues import *
o, c, t, s = V["pb_avant"]; K = regarde((.75, 1.25, -1.75), (.08, .60, -2.85), .24)
for nom, dos in (("070", T + "avion/projet/model"), ("essai", None)):
    S = Scene(["FUSELAGE"] + ([] if dos else ["COCKPIT"]), FERME, livree="RAYSTUDIO_N530VX", q=2048, dossier=dos)
    rend(S, K, 1200, 800, W + "pb_%s.png" % nom, soleil=s); print(nom, len(S.P), flush=True)
