"""Ce qui touche la cloison : pour chaque piece du fichier de depart, les morceaux qui arrivent a s > 70,3, avec leur boite x, y."""
import numpy as np, sys
D = np.load(sys.argv[1], allow_pickle=True); K = sorted(D.files); A_S = -3.85
print(K[:6], len(K))
noms = sorted({k.rsplit("|", 1)[0] for k in K}) if "|" in K[0] else K
