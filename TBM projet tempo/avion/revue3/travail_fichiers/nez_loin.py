# capot, helice et train aux niveaux 0, 3 et 4, de trois cotes. usage : nez_loin.py <model> <sortie>
import sys, numpy as np
from gl import *; from rast import *
m = sys.argv[1] + "/"; L = []
P = dict(TRAIN_AVANT=.80, PROPELLER_PITCH=70 / 360.)
for o, c, f in (((3.0, -.1, 5.0), (0, -.25, -.3), 34), ((1.6, -1.2, 4.6), (0, -.45, -.2), 30), ((-5.0, .1, -.9), (0, -.35, -1.2), 34)):
    l_ = []
    for q in (0, 3, 4):
        pr = []
        for nom in ('CAPOT', 'HELICE', 'TRAIN'):
            pr += G(nom, q, m).prims(P, lambda n: not n.startswith(('PROP_ROTATION', 'CONE_OMBRE', 'ROUE_FLOUE')))
        l_.append(rendre(pr, cam(o, c, f, 760, 620))[0])
    L.append(np.concatenate(l_, 1))
sauver(np.concatenate(L, 0), sys.argv[2])
