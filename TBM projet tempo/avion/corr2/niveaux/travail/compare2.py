# compare2.py <pkl> <sortie> : memes vues que compare.py, niveau 0 puis essai (portes retirees)
import sys, pickle, numpy as np
from gl import *; from rast import *
s = open('compare.py', encoding='utf-8').read(); exec(s[s.index("F0 = {"):s.index("D = [")]); IN = .0254; R = pickle.load(open(sys.argv[1], 'rb')); M0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/'; exec(s[s.index("VV = ["):s.index("for c, d")]); L = []
g0 = G('FUSELAGE', 0, M0); cap = {q: G('CAPOT', q, M0).prims({}) for q in (0, 3, 4)}
for c, d, la, q, ouv in VV:
    c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d); f = 2.5 * la; C = cam((c + d * f) * IN, c * IN, np.degrees(2 * np.arctan(.5 * .62 * la / f)), 660, 410)
    L.append(np.concatenate([rendre(g0.prims(O1 if ouv else F0, lambda n: not n.startswith('GPU_CABLE')) + cap[0], C, tt=1024, near=.05, amb=.6)[0], rendre([p for p in R[q] if not (ouv and p['porteur'])] + cap[q], C, tt=1024, near=.05, amb=.6)[0]], 1))
sauver(np.concatenate([np.concatenate(L[:2], 0), np.concatenate(L[2:], 0)], 1), sys.argv[2])
