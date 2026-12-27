import sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import numpy as np, assemble as AS, grains as GR, rendu as RE, repere as R
IM = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/nez_2512/"
Z, d = AS.reunit(["planche_cotes", "planche_centre", "plafond"]); AS.textes(Z)
for z, f in (("planche_cotes", ["planche", "planche_satin"]), ("planche_centre", ["planche"]), ("plafond", ["planche", "planche_satin"])): GR.pose(z, {"PANNEAU": f}, Z[z])
AS.habille(Z); RE.prepare("jour", 48)
RE.vise((0, 19.5, -114.6), IM + "g_centre.png", d=420, cap=0, site=8, champ=34)
RE.vise((10, 8, -114.6), IM + "g_gauche.png", d=380, cap=-10, site=16, champ=40)
RE.oeil(IM + "g_haut.png", cap=6, site=52, champ=44)
