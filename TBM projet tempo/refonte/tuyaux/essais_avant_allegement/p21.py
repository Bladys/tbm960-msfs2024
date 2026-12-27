import sys; sys.dont_write_bytecode = True
from atelier import *
# anneau le plus en avant de la gaine de l'alternateur : centre dans cinq vues
A = {"874": (176, 624), "876": (159.7, 758.7), "873": (156.7, 449), "854": (486, 1079), "906": (165, 632)}
def pres(R, w=None):
    M, b = np.zeros((3, 3)), np.zeros(3); r = []
    for v, q in R.items(): o, d = rayon(v, np.array(q, float)); d = norme(np.asarray(d, float)); P = np.eye(3) - np.outer(d, d); M += P; b += P @ np.asarray(o, float); r.append((v, np.asarray(o, float), d))
    X = np.linalg.solve(M, b); return X, [(v, round(float(np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (X - o))), 2)) for v, o, d in r]
print("anneau avant", *pres(A))
for k in A: print("  sans", k, pres({a: b for a, b in A.items() if a != k})[0].round(2))
import itertools
L = {"874": [(314.7, 656), (353, 667.7), (419.7, 689.3), (453, 699.3)], "876": [(328.7, 805), (395.7, 828.3)], "873": [(311, 505.3), (377.7, 532)], "906": [(413, 671), (530.6, 706.5)]}
from scipy.optimize import least_squares
def ecart(v, p):
    q = pix(v, np.array([p]))[0][0]; a, b = np.array(L[v][0], float), np.array(L[v][-1], float); u = norme(b - a); n = np.array((-u[1], u[0])); return float((q - a) @ n)
for s in (32, 33, 34, 35, 36, 37):
    f = lambda z: [ecart(v, (z[0], z[1], s)) for v in L]; r = least_squares(f, (15, 2)); print("s", s, r.x.round(2), "restes px", np.round(r.fun, 1), "position px", {v: pix(v, np.array([[*r.x, s]]))[0][0].round().tolist() for v in L})
for v in A:
    o, d = rayon(v, np.array(A[v], float)); print(v, "oeil", np.round(o, 1))
