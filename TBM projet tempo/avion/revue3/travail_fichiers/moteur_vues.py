# compartiment moteur dessine d'apres les fichiers exportes, porte gauche ouverte. usage : moteur_vues.py <sortie.png> <model> [<model> ...]
import sys, numpy as np
from gl import *; from rast import *
L = []
for m in sys.argv[2:]:
    m = m.rstrip("/\\") + "/"; l_ = []
    for o, c, f in (((3.2, .55, .2), (0, .02, -1.25), 26), ((-3.2, .5, -.2), (0, .0, -1.25), 26)):
        pr = []
        for nom in ('CAPOT', 'MOTEUR'):
            pr += G(nom, 0, m).prims(dict(CAPOT_PORTE_G=1., CAPOT_PORTE_D=1.), lambda n: not n.startswith(('MOTEUR_PUITS',)))
        l_.append(rendre(pr, cam(o, c, f, 1100, 760))[0])
    L.append(np.concatenate(l_, 1))
sauver(np.concatenate(L, 0), sys.argv[1])
