# vues.py <pkl> <sortie.png> <vues> [niveaux] : colonnes niveau 0 (glTF d'essai) puis niveaux de l'essai rapide
import sys, pickle, numpy as np
from gl import *; from rast import *
IN = .0254; M0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/essai_exp/p3/model/'
F = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}; F.update(GOUVERNE_DIRECTION=.5, GOUVERNE_PROFONDEUR=.5, COMPENSATEUR_DIRECTION=.5, COMPENSATEUR_PROFONDEUR=.5)
V = dict(nez=((15, 2, -105.), (.8, .12, .45), 95, 0), bande=((26, 3, -171), (1, .12, .1), 44, 0), porte=((-10, 6, -205.), (1, .1, .05), 110, 1), nezd=((-15, 2, -105.), (-.8, .12, .45), 95, 0), flancg=((20, 4, -230.), (1, .12, .02), 330, 0), flancd=((-20, 4, -230.), (-1, .12, .02), 330, 0), queue=((0, 30, -350.), (.9, .2, -.3), 140, 0), queued=((0, 30, -350.), (-.9, .2, -.3), 140, 0), cabd=((0, 14, -190.), (-1, .1, 0), 120, 0), dessus=((0, 20, -190.), (.25, 1, .1), 200, 0), tour=((14, -10, -170), (.9, -.35, .1), 120, 0))
R = pickle.load(open(sys.argv[1], 'rb')); niv = [int(x) for x in sys.argv[4]] if len(sys.argv) > 4 else [1, 2, 3, 4]
g0 = G('FUSELAGE', 0, M0); L = []
for v in sys.argv[3].split(','):
    c, d, la, ouv = V[v]; c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d); f = 2.5 * la; h = (0, 1, 0) if v != 'dessus' else (1, 0, 0); li = []
    C = cam((c + d * f) * IN, c * IN, np.degrees(2 * np.arctan(.5 * .62 * la / f)), 700, 434, h)
    def anc(n):
        i = g0.idx[n]; r = [n]
        while i in g0.par: i = g0.par[i]; r.append(g0.N[i]['name'])
        return r
    li.append(rendre(g0.prims(F, lambda n: not n.startswith('GPU_CABLE') and not (ouv and ('PORTE_CABINE' in anc(n) or 'PORTE_PILOTE' in anc(n) or 'ESCALIER' in anc(n)))), C, tt=2048, near=.05, amb=.6)[0])
    for q in niv:
        P = [p for p in R[q] if not (ouv and p['noeud'].startswith(('PC_', 'PP_', 'ESC_', 'RAMPE', 'VERIN_CAB', 'VITRE_PILOTE', 'VITRE_HUBLOT_F3')))]
        li.append(rendre(P, C, tt=2048, near=.05, amb=.6)[0])
    L.append(np.concatenate(li, 1))
sauver(np.concatenate(L, 0), sys.argv[2])
