# limite clair/fonce : ecart entre la version sauvee (passe3_1530) et l'actuelle, par abscisse
import sys, importlib.util, numpy as np
sys.path[:0] = ["refonte/porte6/src", "refonte/avion/src/fuselage"]
import types, os
def ch(f, n): m = types.ModuleType(n); m.__file__ = os.path.abspath("refonte/porte6/src/peau.py"); sys.modules[n] = m; exec(compile(open(f, encoding="utf8").read(), f, "exec"), m.__dict__); return m
A = ch("refonte/retours_copie8/sauve/passe3_1530/peau.py", "peau_av"); B = ch("refonte/porte6/src/peau.py", "peau_ap")
a = np.arange(-262, -95.9, .1); d = (np.ravel(B._y_ceinture(a)) - np.ravel(A._y_ceinture(a))) * 25.4
k = np.abs(d) > .1; print("zone changee (plus de 0,1 mm) : a de %.1f a %.1f" % (a[k].min(), a[k].max()) if k.any() else "rien")
for x in (-262, -200, -160, -151.6, -150, -146, -145, -142, -140, -135, -130, -124.7, -118, -116.6, -114.4, -112, -110, -100, -96): print("a %7.1f  ecart %+6.2f mm" % (x, np.interp(x, a, d)))
