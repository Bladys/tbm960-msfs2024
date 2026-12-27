# final.py <vue|tous> : vues finales de l'export d'essai : avant (revue3, ce que le controle a vu) et apres (p3)
import sys, numpy as np
from gl import *; from rast import *
s = open('compare.py', encoding='utf-8').read(); IN = .0254; exec(s[s.index("F0 = {"):s.index("D = [")])
S = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/'; A = S + 'revue3/projet/model/'; N = S + 'essai_exp/p3/model/'
def vue(m, l, c, d, la, w, h, ouv, lc=None, t=2048):
    c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d); f = 2.5 * la; C = cam((c + d * f) * IN, c * IN, np.degrees(2 * np.arctan(.5 * h / w * la / f)), w, h)
    pr = G('FUSELAGE', l, m).prims(O1 if ouv else F0, lambda n: not n.startswith('GPU_CABLE')) + (G('CAPOT', min(l, 4), A).prims({}) if lc is None else []); return rendre(pr, C, tt=t, near=.05, amb=.6)[0]
q = sys.argv[1]
if q == 'rouge': sauver(np.concatenate([np.concatenate([vue(m, l, (15, 2, -105.), (.8, .12, .45), 95, 700, 434, 0) for l in (0, 3, 4)], 1) for m in (A, N)], 0), 'preuve_rouge_avant_apres.png')
if q == 'bande': sauver(np.concatenate([np.concatenate([vue(m, l, (26, 3, -171.), (1, .12, .1), 44, 700, 420, 0, t=4096) for l in (0, 1, 2)], 1) for m in (A, N)], 0), 'preuve_bande_avant_apres.png')
if q == 'portes': sauver(np.concatenate([np.concatenate([vue(m, l, (0, 10, -180.), (1, .14, .12), 175, 700, 434, 1) for l in (0, 3)] + [vue(m, 3, (0, 10, -190.), (.75, .1, -.65), 150, 700, 434, 1)], 1) for m in (A, N)], 0), 'preuve_portes_avant_apres.png')
if q == 'droite': sauver(np.concatenate([np.concatenate([vue(m, l, (-20, 6, -215.), (-1, .1, .15), 300, 700, 300, 0) for l in (0, 3, 4)], 1) for m in (A, N)], 0), 'preuve_droite_avant_apres.png')
if q == 'pb': sauver(np.concatenate([np.concatenate([vue(m, l, (0, 22, -118.), (.3, .5, .8), 75, 620, 420, 0) for l in (0, 2, 3, 4)], 1) for m in (A, N)], 0), 'preuve_parebrise_avant_apres.png')
