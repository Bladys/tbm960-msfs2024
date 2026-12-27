import sys, numpy as np
from gl import *; from rast import *
F = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}; F.update(GOUVERNE_DIRECTION=.5, GOUVERNE_PROFONDEUR=.5, COMPENSATEUR_DIRECTION=.5, COMPENSATEUR_PROFONDEUR=.5)
M = [x + "/" for x in sys.argv[2:]]; L = []
for o, c, f in (((9, 2.0, -3), (0, .35, -4.2), 26), ((-9, 2.2, -8), (0, .8, -8.0), 28)):
    for m, l in [(M[0], 0)] + [(m, 2) for m in M]: L.append(rendre(G('FUSELAGE', l, m).prims(F, lambda n: not n.startswith('GPU_CABLE')), cam(o, c, f, 1100, 560))[0])
n = len(M) + 1; sauver(np.concatenate([np.concatenate(L[i:i + n], 1) for i in range(0, len(L), n)], 0), sys.argv[1])
