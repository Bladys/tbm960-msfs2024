import sys, os, math
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, "refonte/atelier/commun"); import chemin
import numpy as np, surface_aile as S
C = np.array([(240.0, 0), (241, .08), (242, .22), (243, .32), (244, .34), (245, .27), (246, .18), (247, .10), (248.5, .03), (250, 0)])
h = .25; q = np.arange(236, 256 + 1e-9, h); th = S._k(S._AN, q); n = len(q)
B = np.cumsum(np.r_[0, .5 * (th[1:] + th[:-1]) * h])      # hauteur du chemin mesuree le long de q (petits angles : ici seule la courbure compte)
def resout(lam, q0=240.0, q1=251.0, sig=.04):
    libre = (q > q0 + 1e-6) & (q < q1 - 1e-6); I = np.nonzero(libre)[0]; A, b = [], []
    for i in range(n - 3):
        r = np.zeros(n); r[i:i + 4] = (-1, 3, -3, 1); A.append(-r[I] * lam / h ** 3); b.append(-(r @ B) * lam / h ** 3)
    for x, y in C:
        r = np.zeros(n); j = int((x - q[0]) / h); t = (x - q[j]) / h; r[j] = 1 - t; r[min(j + 1, n - 1)] += t
        A.append(r[I] / sig); b.append(y / sig)
    s = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]; d = np.zeros(n); d[I] = s; return d
K = lambda d: np.diff(B - d, 2) / h ** 2
d0 = S.pchip(C[:, 0], C[:, 1])(np.clip(q, 240, 250))
for nom, d in (("mesure", d0), ("lam10", resout(10)), ("lam30", resout(30)), ("lam100", resout(100)), ("lam300", resout(300)), ("lam1000", resout(1000))):
    e = np.interp(C[:, 0], q, d) - C[:, 1]; k = K(d); print("%-8s ecart max %.3f in  courbure min %.3f max %.3f  sauts %.3f" % (nom, np.abs(e).max(), k[8:].min(), k.max(), np.abs(np.diff(k)).max()), " d:", np.round(np.interp(np.arange(240, 252), q, d), 3).tolist())
    print("      K:", np.round(np.interp(np.arange(239, 251.1, .5), q[1:-1], k), 3).tolist())
print("=== retenu")
for lam in (15, 20, 25):
    d = resout(lam); e = np.interp(C[:, 0], q, d) - C[:, 1]; k = K(d); print("lam", lam, "ecart max %.3f in" % np.abs(e).max(), "courbure min %.3f max %.3f" % (k[8:].min(), k.max())); g = np.arange(240, 251.1, .5); print("   ", ", ".join("(%g, %.4f)" % (a, b) for a, b in zip(g, np.interp(g, q, d))))
