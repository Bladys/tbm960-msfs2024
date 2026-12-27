# -*- coding: utf-8 -*-
import runpy, sys, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/bouche.py")
import numpy as np
from scipy.optimize import least_squares
M, b = G["M"], G["b"]
RIM = {"865d": [(1267,507),(1254,541),(1244,575),(1236,605),(1231,638),(1232,665)], "877": [(1450,127),(1438,150),(1434,175),(1433.6,200),(1438,225)], "874": [(1622,137),(1608,157),(1602,180),(1604,205),(1613,228)], "876": [(1512,248),(1498,272),(1493,300),(1497,322),(1505,338)]}
def cercle(p):
    c = np.array([p[0], p[1], p[5]]); W = M.vraie(np.array([[p[0] + p[2] * (s - p[5]), p[1] + p[3] * (s - p[5]), s] for s in (p[5], p[5] + 4)])); d = W[1] - W[0]; d /= np.linalg.norm(d); e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); f = np.linspace(0, 2 * np.pi, 181); return W[0] + p[4] * (np.cos(f)[:, None] * e1 + np.sin(f)[:, None] * e2)
def ec(p, detail=False):
    q5 = np.array([p[0] + p[2] * (65.5 - p[5]), p[1] + p[3] * (65.5 - p[5]), p[2], p[3], p[4]]); r = [G["ecart"](q5, "tube")]; cc = cercle(p); D = {}
    for im, P in RIM.items():
        U = M.ecran(im, P); g = M.pj(M.Q[M.nom(im)], cc, M.nom(im)); e = np.array([np.min(np.linalg.norm(g - u, axis=1)) for u in U]); D[im] = e; r.append(e)
    if detail: return D, r[0]
    return np.concatenate(r + [np.array([(p[2] - .0) / .15, (p[3] - 0) / .1])])
best = None
for x in (20.5, 21.0, 21.5):
    s = least_squares(ec, [x, 10.6, .0, 0, .6, 65.7], loss="soft_l1", f_scale=2.0, x_scale=[1, 1, .1, .1, .1, 1]); best = s if best is None or s.cost < best.cost else best
p = best.x; J = best.jac; r = best.fun; cov = np.linalg.inv(J.T @ J) * (r @ r) / (len(r) - 6); print("bouche : centre x %.2f y %.2f s %.2f ; pente dx/ds %.3f dy/ds %.3f ; rayon %.3f" % (p[0], p[1], p[5], p[2], p[3], p[4]), "ecarts types", np.sqrt(np.diag(cov)).round(3)); D, e = ec(p, True); print({k: v.round(1).tolist() for k, v in D.items()}, np.sqrt((e ** 2).mean()).round(2))
c = np.array([b[0] + b[2] * (p[5] - 65.5), b[1] + b[3] * (p[5] - 65.5)]); print("bras a cette station : x %.2f y %.2f rayon %.2f ; ecart d'axes %.2f ; jour entre les deux tubes %.2f in ; vecteur bras -> tube %s" % (*c, b[4], np.hypot(*(p[:2] - c)), np.hypot(*(p[:2] - c)) - p[4] - b[4], (p[:2] - c).round(2)))
# meme chose si l'on impose la profondeur de notre tube (x 20,65) : le jour existe-t-il encore ?
for x0 in (20.4, 20.65, 20.9, 21.2):
    f = lambda q: ec(np.r_[x0, q]); s = least_squares(f, [10.6, .0, 0, .6, 65.7], loss="soft_l1", f_scale=2.0); q = np.r_[x0, s.x]; c = np.array([b[0] + b[2] * (q[5] - 65.5), b[1] + b[3] * (q[5] - 65.5)]); print("x impose %.2f : cout %.1f y %.2f s %.2f r %.3f jour %.2f" % (x0, s.cost, q[1], q[5], q[4], np.hypot(*(q[:2] - c)) - q[4] - b[4]))
# crochet : profondeur imposee par l'axe du tube : ou est le bout vert par rapport a la bouche ?
ax = lambda s: np.array([p[0] + p[2] * (s - p[5]), p[1] + p[3] * (s - p[5])])
for n in ("tige verte, sortie du futs", "coude, bas (entree de bouche)", "bout vert, sortie du tube", "bout vert, bas"):
    X, e = M.point(G["P"][n]); a = ax(X[2]); print("%-32s (%.2f, %.2f, s %.2f)  par rapport a l'axe du tube : lateral %+.2f, hauteur %+.2f, en arriere de la bouche %+.2f" % (n, *X, X[0] - a[0], X[1] - a[1], X[2] - p[5]))
np.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/bouche2.npy", p)
