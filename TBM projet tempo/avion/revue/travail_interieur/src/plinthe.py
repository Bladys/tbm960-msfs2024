import sys, os, re
sys.dont_write_bytecode = True
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fus"); sys.path.insert(0, D)
import numpy as np, math
import tolerie as T, cotes_fuselage as F, surface_fuselage as S
src = open(os.path.join(D, "pieces_fus_cabine.py"), encoding="utf8").read(); L = src.split("\n")
ns = dict(np=np, T=T, F=F, S=S, math=math)
# constantes et petites fonctions pures dont depend le mur bas
def bloc(pat, n=1):
    i = next(k for k, l in enumerate(L) if re.match(pat, l)); return "\n".join(L[i:i + n])
for pat, n in ((r"_TX, _YX", 1), (r"def _peau_x", 5), (r"MUR_D\b", 1), (r"MUR_G\b", 1), (r"(def ipl|ipl =)", 3), (r"(def _fruit|_fruit =)", 3), (r"mur_d = ", 1), (r"mur_g = ", 1)):
    try: b = bloc(pat, n); exec(b, ns)
    except Exception as e: print("ECHEC", pat, repr(e), b[:200] if "b" in dir() else "")
mur_d, mur_g, _peau_x, YP = ns["mur_d"], ns["mur_g"], ns["_peau_x"], -15.6; yb = -9.45; AR = -243.85
def test(c, f, a0, a1, ys, d, nS, larg):
    g = lambda y, a: min(f(y, a) + .30, _peau_x(y, a, c, -1.9)) if larg else f(y, a)
    A = a0 + (a1 - a0) * np.linspace(0, 1, nS); G = np.array([[(g(y, a), y, a) for a in A] for y in ys]); m, n, _ = G.shape
    b = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]; W = G.reshape(-1, 3)[b] + [d, 0, 0]; ce = W.mean(0)
    # profondeur du dos (eventail vers le centre) le long de la ligne y milieu
    out = []
    for a in np.linspace(a0 - 1, a1 + 1, 25):
        for y in np.linspace(ys[0] + .3, ys[-1] - .3, 5):
            xf = np.interp(-a, -A, [np.interp(y, ys, G[:, j, 0]) for j in range(n)])
            for i in range(len(W)):
                p, q, r = W[i], ce, W[(i + 1) % len(W)]; M = np.array([[p[1] - r[1], q[1] - r[1]], [p[2] - r[2], q[2] - r[2]]]); det = np.linalg.det(M)
                if abs(det) < 1e-9: continue
                s = np.linalg.solve(M, [y - r[1], a - r[2]]); w3 = 1 - s.sum()
                if s.min() > -1e-6 and w3 > -1e-6: xb = s[0] * p[0] + s[1] * q[0] + w3 * r[0]; out.append((xf - xb, a, y, xf)); break
    out.sort(reverse=True); print("c", c, "a", a0, a1, "dos", d, ": le dos passe devant la face de %.2f po au plus (a %.0f, y %.1f, x face %.1f) ; part de la surface touchee %.0f %%" % (*out[0], 100 * np.mean([o[0] > 0 for o in out])))
test(-1, mur_d, -150.1, AR, (YP + .02, -11.6, yb + .02), .4, 6, True)
test(1, mur_g, -150.1, -195.24, (YP + .02, -11.6, yb + .02), .4, 6, True)
test(1, mur_g, -150.1, -195.24, (yb, 0, 5.8), .45, 5, False)
test(-1, mur_d, -150.1, -197.2, (yb, 0, 5.8), .45, 5, False)
