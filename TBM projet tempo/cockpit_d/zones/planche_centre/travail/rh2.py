import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"); sys.dont_write_bytecode = True
from releve_h import *
import essai, bandeau as BA, ecrans as EC
B, E = "bandeau", "ecran"; zs = np.arange(-7, 8.01, .5)
def dit(n, *a, **k): print("  %-22s %s" % (n, mesure(*a, zs=zs, **k)), flush=True)
print("-- textes de la platine"); X, V = BA.X_, BA.V_
for n, x, y, l, h in (("HDG", 3.94, 19.30, 10, 5), ("CRS1", 2.45, 19.30, 13, 5), ("ALT SEL", -.71, 19.29, 20, 5)): dit(n, B, X(x), V(y), l, h)
print("-- ecrans : triangles des touches, GARMIN")
for i in (0, 5, 11): dit("triangle G %d" % (i + 1), E, -EC.CX + EC.XT[i], EC.YT, 9, 7)
for i in (0, 11): dit("triangle C %d" % (i + 1), E, EC.XT[i], EC.YT, 9, 7)
dit("GARMIN gauche", E, -EC.CX, 102.9, 26, 6); dit("GARMIN centre", E, 0, 102.9, 26, 6)
print("-- alarmes, cellule d'ecran")
for c, u, v in BA.MW: dit("texte " + c, B, u, v, 16, 9)
for x, y, r in EC.CELL_GDU: dit("cellule ecran g", E, -EC.CX + x, y, 9, 9); dit("cellule ecran c", E, x, y, 9, 9)
