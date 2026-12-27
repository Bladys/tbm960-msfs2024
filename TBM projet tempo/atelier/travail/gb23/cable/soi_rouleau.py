"""Brins du rouleau du fond : ou ils se touchent, et de combien (axe des polygones dessines, rayon R28F). Sans Blender."""
from plis_rouleau import *
import re, ast
src = open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gb23/pieces_gb23_cable.py", encoding="utf-8").read()
f = src[src.index("def regulier("):src.index("def six_fendue(")].replace("return balaye(pt(np.r_[0.0, x, s[-1]] if droits else x), r, n, fin)", "return pt(np.r_[0.0, x, s[-1]] if droits else x)"); ns = dict(np=np, GAINE=""); exec(f, ns); PAS = float(re.search(r"PAS_FOND = 14, 14, 10, 10, 10\.0 / IN, ([\d.]+)", src).group(1))
B = {k: ns["regulier"](C.ROULEAU[k], 0, 0, PAS, droits=True) for k in ("rouleau_a", "rouleau_u", "rouleau_x")}; R = (C.R_CABLE - .02) * 25.4
def fin(P): P = P * 25.4; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.arange(0, d[-1], 2.0); return np.stack([np.interp(x, d, P[:, i]) for i in range(3)], 1), x
F = {k: fin(P) for k, P in B.items()}; L = []
for a in F:
    for b in F:
        if a > b: continue
        (P, s), (Q, t) = F[a], F[b]; D = np.linalg.norm(P[:, None] - Q[None], axis=2)
        if a == b: D[np.abs(s[:, None] - t[None]) < 90] = 99
        i, j = np.nonzero(D < 2 * R); print(a, b, "distance mini entre axes %.1f mm (diametre dessine %.1f)" % (D.min(), 2 * R), "; points sous le diametre", len(i))
        G_ = []
        for x, y in sorted(zip(i, j), key=lambda q: D[q[0], q[1]]):
            m = (P[x] + Q[y]) / 2
            if all(np.linalg.norm(m - g[0]) > 45 for g in G_): G_.append((m, 2 * R - D[x, y]))
        for m, p in G_[:8]: print("      enfonces de %.1f mm vers (x, h, a) %s" % (p, m.round().astype(int).tolist()))
for a, P in B.items(): print(a, len(P), "anneaux")
