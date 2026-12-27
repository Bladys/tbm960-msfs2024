# trous et bosses de chaque niveau contre le niveau 0, vus de l'exterieur. usage : trous_niveaux.py <model> [niveaux]
import sys, numpy as np
from gl import *; from rast import *
F = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}; F.update(GOUVERNE_DIRECTION=.5, GOUVERNE_PROFONDEUR=.5, COMPENSATEUR_DIRECTION=.5, COMPENSATEUR_PROFONDEUR=.5)
V = dict(gauche=((14, 1.0, -5.5), (0, 0.4, -5.5), (0, 1, 0)), droite=((-14, 1.0, -5.5), (0, 0.4, -5.5), (0, 1, 0)), dessus=((0, 15, -5.5), (0, 0, -5.5), (1, 0, 0)), dessous=((0, -15, -5.5), (0, 0, -5.5), (1, 0, 0)), avant_g=((9, 5, 3), (0, 0.3, -5.5), (0, 1, 0)), arriere_d=((-9, 5, -15), (0, 0.4, -5.5), (0, 1, 0)))
M = sys.argv[1] + "/"; W_, H_ = 1500, 700; SANS = ('GPU_CABLE',)
def z(l, c): return rendre(G('FUSELAGE', l, M).prims(F, lambda n: not n.startswith(SANS)), c, tt=64)
for l in [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1234")]:
    for v, (o, c, h) in V.items():
        C = cam(o, c, 27, W_, H_, h); a, b = z(0, C), z(l, C); za, zb = a[2].reshape(H_, W_), b[2].reshape(H_, W_); px = (15 / C['foc']) ** 2 * 1e4
        fa = np.isfinite(za); trou = fa & (~np.isfinite(zb) | (zb > za + .10)); bosse = np.isfinite(zb) & (~fa | (zb < za - .02))
        from scipy import ndimage as nd
        def gros(m):
            e, n = nd.label(nd.binary_opening(m, np.ones((3, 3)))); 
            if not n: return 0, None
            s = nd.sum(m, e, range(1, n + 1)); k = int(np.argmax(s)); y, x = nd.center_of_mass(e == k + 1); zz = za[int(y), int(x)] if np.isfinite(za[int(y), int(x)]) else 15; w = C['o'] + zz * (C['f'] + C['r'] * (x - W_ / 2) / C['foc'] - C['u'] * (y - H_ / 2) / C['foc']); return s[k] * px, np.round(w / .0254).astype(int)
        t, b_ = gros(trou), gros(bosse); print("LOD%d %-9s trous %6.0f cm2 (plus grand %5.0f vers %s)   debords %6.0f cm2 (plus grand %5.0f vers %s)" % (l, v, trou.sum() * px, t[0], t[1], bosse.sum() * px, b_[0], b_[1]), flush=True)
