# planche des niveaux 0 a 4 du fuselage a la taille ou chacun s'affiche, puis agrandis. usage : niveaux_vues.py <model> <sortie> [autre model]
import sys, numpy as np
from gl import *; from rast import *
F = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}; F.update(GOUVERNE_DIRECTION=.5, GOUVERNE_PROFONDEUR=.5, COMPENSATEUR_DIRECTION=.5, COMPENSATEUR_PROFONDEUR=.5)
V = {'ga': ((5.8, 1.4, 0.2), (0, 0.1, -5.3), 58), 'dr': ((-6.5, 1.6, -11.5), (0, 0.4, -5.6), 58), 'haut': ((-1.0, 9, -6.2), (0, 0, -6.0), 58), 'bas': ((1.2, -8.5, -5.6), (0, 0, -5.9), 58)}
M = [x + "/" for x in sys.argv[1:2] + sys.argv[3:]]; L = []
for v, (o, c, f) in V.items():
    for m in M:
        ligne = []
        for l in (0, 2, 3, 4):
            haut = (0, 1, 0) if v in ('ga', 'dr') else (1, 0, 0); C = cam(o, c, f * .62, 900, 420, haut); ligne.append(rendre(G('FUSELAGE', l, m).prims(F, lambda n: not n.startswith('GPU_CABLE')), C)[0])
        L.append(np.concatenate(ligne, 1))
sauver(np.concatenate(L, 0), sys.argv[2])
