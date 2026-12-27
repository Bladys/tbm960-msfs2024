# compare.py <sortie> <dossier1> <dossier2> ... : pare-brise au niveau 4 et portes ouvertes au niveau 3, un dossier par colonne ; premiere colonne = niveau 0
import sys, numpy as np
from gl import *; from rast import *
IN = .0254; M0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/'
F0 = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}; F0.update(GOUVERNE_DIRECTION=.5, GOUVERNE_PROFONDEUR=.5, COMPENSATEUR_DIRECTION=.5, COMPENSATEUR_PROFONDEUR=.5); O1 = dict(F0, PORTE_CABINE=1., PORTE_PILOTE=1.)
D = [d + '/' for d in sys.argv[2:]]; L = []
VV = [((0, 22, -118.), (.15, .55, .8), 75, 4, 0), ((0, 22, -118.), (.8, .3, .55), 75, 4, 0), ((0, 10, -180.), (1, .14, .12), 175, 3, 1), ((0, 10, -190.), (.75, .1, -.65), 150, 3, 1)]
for c, d, la, q, ouv in VV:
    c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d); f = 2.5 * la; C = cam((c + d * f) * IN, c * IN, np.degrees(2 * np.arctan(.5 * .62 * la / f)), 660, 410); li = []
    for m, l in [(M0, 0)] + [(m, q) for m in D]:
        pr = G('FUSELAGE', l, m).prims(O1 if ouv else F0, lambda n: not n.startswith('GPU_CABLE')) + G('CAPOT', min(l, 4), M0).prims({}); li.append(rendre(pr, C, tt=1024, near=.05, amb=.6)[0])
    L.append(np.concatenate(li, 1))
sauver(np.concatenate(L, 0), sys.argv[1])
