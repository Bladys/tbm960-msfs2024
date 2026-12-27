import pickle, collections, numpy as np
from gl import *; from rast import *
IN = .0254; A = pickle.load(open('n1.pkl', 'rb')); B = pickle.load(open('n4.pkl', 'rb'))
def v(P, c, d, la, rs, t):
    c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d); f = 2.5 * la; C = cam((c + d * f) * IN, c * IN, np.degrees(2 * np.arctan(.5 * .62 * la / f)), 660, 410)
    P = [p for p in P if not p['porteur']]; im, TRI, Z, Pi = rendre(P, C, tt=64, near=.05)
    for x0, y0, x1, y1 in rs:
        k = collections.Counter(P[Pi[t_]]['noeud'] if t_ >= 0 else 'CIEL' for t_ in TRI[y0:y1, x0:x1].ravel()); print(t, (x0, y0, x1, y1), k.most_common(7))
for P, t in ((A[1], 'LOD1'), (B[3], 'LOD3')):
    v(P, (0, 10, -180.), (1, .14, .12), 175, [(108, 230, 124, 262), (440, 312, 560, 322), (410, 125, 560, 134)], t)
    v(P, (0, 10, -190.), (.75, .1, -.65), 150, [(396, 215, 414, 260), (300, 345, 440, 370), (290, 200, 420, 212)], t)
