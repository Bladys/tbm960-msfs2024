import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"); sys.dont_write_bytecode = True
from releve_h import *
import essai, bandeau as BA, ecrans as EC
B, E = "bandeau", "ecran"; zs = np.arange(-7, 9.01, .5)
def dit(n, *a, **k): print("  %-26s %s" % (n, mesure(*a, zs=zs, **k)), flush=True)
p3 = ("EA", "ED", "EV", "VA")
print("-- niveau de la tole : micro (ancienne place), etiquette, coins de l'ouverture du GMC, vis MD302")
dit("micro", B, -141.5, 22.4, 16, 14, paires=("EA", "ED", "DA")); dit("etiquette HOMESAFE", B, -69.8, 34.0, 60, 12, paires=("EA", "ED")); dit("plaque F-HAHF", B, 83.4, 34, 36, 10, paires=("EA",))
print("-- MD302 : cellule, vis, bord haut des fenetres"); u0, v0 = BA.MD[0], BA.MD[1]
dit("cellule MD", B, u0, v0 + 22.6, 12, 10, paires=("EA", "EN", "NA")); [dit("vis %d %d" % (a, b), B, u0 + a * 66.3, v0 + b * 26.55, 11, 11) for a in (-1, 1) for b in (-1, 1)]
print("-- GMC : trous de vis de la platine")
for x, y, q in BA.TROUS_GMC: dit("trou platine", B, x, y, 9, 9)
print("-- traits verticaux"); [dit("trait %.0f" % -x, B, -x, -2, 9, 30) for x in (49.9, 30.3, -5.9, -113.7)]
print("-- vis des ecrans")
for x, y in EC.VIS_GDU: dit("vis ecran g", E, -EC.CX + x, y, 11, 11); dit("vis ecran c", E, x, y, 11, 11)
