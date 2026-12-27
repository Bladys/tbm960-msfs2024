import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
g = "COMPAS_HAUT"; L = T.LOC[g]
def coupe(v, pts, X):
    V = T.Vue(v); return np.array([V.rayon(g, u, w, X(None) if False else x, L) for (u, w), x in zip(pts, X)])
# cote gauche de l'avion (X > 0), photo de cote : flanc presque droit
V = T.Vue("ndnrym"); ph = [(400, 433), (440, 429), (480, 425.5), (500, 423), (520, 421), (540, 420.5), (560, 419), (570, 416), (580, 413), (590, 410), (600, 409), (610, 409.5), (620, 413), (630, 430), (640, 455), (645, 470)]
re = [(400, 428), (440, 425), (480, 421.5), (500, 419.5), (520, 416.5), (540, 412), (560, 406.5), (580, 402), (600, 397), (617, 394.5), (630, 398), (633, 410), (636, 440), (640, 460), (650, 475)]
bel_p = [(400, 403), (440, 399), (480, 395), (500, 394), (540, 389), (560, 386), (580, 383), (600, 381)]; bel_r = [(400, 401), (440, 399), (480, 396.5), (500, 395), (540, 390.5), (560, 387), (580, 383.5), (600, 380), (620, 377.5)]
fx = lambda s: float(np.interp(s, [1.47, 3.8, 4.6], [1.885, 1.09, .86]))
def iter_(V, p, d=0.0):
    x = 1.7
    for _ in range(30): q = V.rayon(g, *p, x - d, L); x = fx(q[1])
    return q
for n, P, d in (("photo dessous", ph, .06), ("rendu dessous", re, .06), ("photo ceinture", bel_p, -.02), ("rendu ceinture", bel_r, -.02)): print(n, [(round(float(q[1]), 2), round(float(q[2]), 3)) for q in (iter_(V, p, d) for p in P)])
# photo de face, cote droit de l'avion (X < 0) : flanc en diagonale x + s = 3.49
V = T.Vue("6prd11_f"); ph = [(228, 540), (240, 548), (260, 553), (280, 556), (300, 559)]; re = [(232, 524), (240, 531), (250, 537), (260, 542), (270, 546), (280, 550), (290, 554), (300, 557), (320, 561)]
def diag(V, p, d):
    A, B_ = V.rayon(g, *p, -1.0, L), V.rayon(g, *p, -2.0, L); D = B_ - A; f = lambda P: -P[0] + P[1] - (3.49 - d * 1.414); t = -f(A) / (f(B_) - f(A)); return A + t * D
for n, P, d in (("face photo dessous", ph, .06), ("face rendu dessous", re, .06), ("face photo ceinture", [(240, 507), (260, 510), (280, 513), (300, 517), (340, 526)], -.02), ("face rendu ceinture", [(240, 506), (260, 511), (280, 514), (300, 517), (340, 524)], -.02)): print(n, [tuple(round(float(a), 3) for a in diag(V, p, d)) for p in P])
