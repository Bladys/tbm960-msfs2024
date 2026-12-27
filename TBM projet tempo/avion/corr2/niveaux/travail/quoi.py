# quoi.py <pkl> <vue> <niveau> x0,y0,x1,y1 ... : pieces visibles dans un rectangle de la vue (700x434)
import sys, pickle, collections, numpy as np
from gl import *; from rast import *
exec(open('vues.py', encoding='utf-8').read().split("R = pickle")[0].split("IN = .0254")[1].join(["IN = .0254", ""]))
R = pickle.load(open(sys.argv[1], 'rb')); v = sys.argv[2]; q = int(sys.argv[3]); c, d, la, ouv = V[v]; c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d); f = 2.5 * la
C = cam((c + d * f) * IN, c * IN, np.degrees(2 * np.arctan(.5 * .62 * la / f)), 700, 434)
P = [p for p in R[q] if not (ouv and p['noeud'].startswith(('PC_', 'PP_', 'ESC_', 'RAMPE', 'VERIN_CAB', 'VITRE_PILOTE', 'VITRE_HUBLOT_F3')))]
im, TRI, Z, Pi = rendre(P, C, tt=512, near=.05, amb=.6)
for r in sys.argv[4:]:
    x0, y0, x1, y1 = [int(float(x)) for x in r.split(',')]; T = TRI[y0:y1, x0:x1]; k = collections.Counter(P[Pi[t]]['noeud'] if t >= 0 else 'CIEL' for t in T.ravel()); print(r, k.most_common(12))
