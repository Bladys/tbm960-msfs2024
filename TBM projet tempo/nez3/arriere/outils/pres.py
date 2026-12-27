"""pres.py : vecteurs les plus courts entre la gaine A/B et les tubes voisins"""
import sys
A_ = open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils/apercu.py', encoding='utf-8').read(); exec(compile(A_[:A_.index('import finitions as FI')], 'faux', 'exec'))
import numpy as np, pieces_alentour as P
TT = P._struts(1); H = np.array(P.souple(TT["haut"], .2)); i = np.argmin(np.abs(-3.85 - H[:, 2] - 65.7))
for s in (64.7, 65.2, 65.7, 66.2, 66.7, 67.2): i = np.argmin(np.abs(-3.85 - H[:, 2] - s)); print('bras haut s %.1f : %s' % (s, H[i, :2].round(2)))
print('R_BRAS', P.R_BRAS)
from cam import proj, rayon
norme = lambda v: np.array(v) / np.linalg.norm(v)
def mini(X, Y):
    X, Y = np.array(P.souple(X, .1)), np.array(P.souple(Y, .1)); D = np.linalg.norm(X[:, None] - Y[None], axis=2); i, j = np.unravel_index(np.argmin(D), D.shape); return X[i], Y[j], D[i, j]
V = P.V
A = [V(15.55, 12.30, 70.9), V(15.60, 12.32, 68.85), V(15.77, 12.18, 66.90), V(15.93, 11.98, 66.20), V(16.15, 11.45, 65.72), V(16.60, 10.70, 65.58), V(17.60, 9.70, 65.62), V(18.75, 8.35, 65.92), V(20.6, 5.9, 66.45), V(21.72, 4.0, 66.95), V(22.0, 2.6, 67.10), V(22.0, 1.4, 67.12)]
B = [V(17.15, 10.38, 70.9), V(17.10, 10.42, 69.0), V(16.85, 10.42, 67.75), V(16.45, 10.32, 67.15), V(16.25, 9.92, 66.98), V(16.75, 9.25, 67.05), V(17.75, 8.62, 67.02), V(18.85, 7.70, 67.15), V(20.3, 5.72, 67.48), V(21.15, 3.80, 67.85), V(21.30, 2.4, 67.95), V(21.30, 1.4, 67.95)]
L = [V(*q) for q in [(16.2, 2.02, 56.9), (16.2, 3.4, 56.9), (16.42, 4.9, 57.05), (17.0, 6.05, 57.7), (17.75, 7.03, 59.6), (18.2, 7.95, 61.5), (18.65, 8.62, 63.0), (18.20, 9.05, 64.4), (17.2, 9.3, 66.0), (17.2, 9.3, 70.9)]]
pp = lambda p: '(%.2f, %.2f, s %.2f)' % (p[0], p[1], -3.85 - p[2])
for n, X in (('A', A), ('B', B)):
    for m, Y in (('haut', TT["haut"]), ("bas", TT["bas"]), ('inox', L)):
        a, b, d = mini(X, Y); print(n, m, pp(a), pp(b), 'd %.2f' % d, 'fuite', norme(a - b).round(2) if d > 0 else '')
C, d = None, None
for q in (V(17.6, 9.7, 65.62), V(18.75, 8.35, 65.92), V(17.0, 9.3, 67.0)):
    uv = proj('877', np.array([q]))[0, :2]; o, dd = rayon('877', uv) if True else (0, 0); print(pp(q), uv.round(0), 'rayon 877', np.array(dd).round(2))
