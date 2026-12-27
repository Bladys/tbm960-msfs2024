import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
for y in (1.86, 2.1, 2.3):
    s = Q.s_avant(y)
    for e in (-1.35, -1.5, -1.65): q = au([s], e)[0]; P = K.point(q, float(Q.d_bride(s)))[0]; print("y", y, "s %.2f" % s, "e", e, "H", P.round(2), p330(P[None])[0].round(0))
print("vise (563, 905)"); print("CORDON", MV.CORDON[1], p330(MV.CORDON[1][None])[0].round(0), REL(MV.CORDON[1][None])[:5, 0].round(2))
rows = {}
for n, f, s, d in (("PP_PENE_AR", f_haut, 56.77, -2.19), ("PP_PENE_HAUT", f_haut, 78.2, -2.30), ("PP_PENE_AV", f_haut, 91.9, -2.30), ("PP_PENE_BAS", f_bas, 22.6, -1.28)):
    M = Q.sur_porte(f, s, d); p, m = M[:3, 3], M[:3, 2]; r = REL(p[None])[:, 0]; h = habit(np.array([s]))[0]; t = np.arange(0, 2.2, .01); g = p + t[:, None] * m; rr = REL(g); hs = np.array([habit(np.array([Q.LS[((rr[:2, i] - CF) ** 2).sum(1).argmin()]]))[0] for i in range(0, len(t), 5)]); ec = np.array([np.interp(-rr[2, 5 * i], -h_[:7, 1], h_[:7, 0]) for i, h_ in enumerate(hs)]); k = np.nonzero(rr[3, ::5] >= ec)[0]
    prof = np.arange(0, 1.6, .05); fi = f(p - prof[:, None] * m); X_ = M[:3, 0]
    coins = min(f(np.array([p - 1.2 * m + a * X_ + b * M[:3, 1]]))[0] for a in (-1, 1) for b in (-.2, .2)); print(n, "p", p.round(3).tolist(), "n", m.round(3).tolist(), "X", X_.round(3).tolist(), "e %.2f d %.2f" % (r[3], r[2]), "distance a l'habillage %.2f" % (t[5 * k[0]] if len(k) else -1), "px980", p980(p[None])[0].round(0), "fond: champ a 0.8/1.0/1.2/1.4 :", [round(float(np.interp(z, prof, fi)), 2) for z in (.8, 1.0, 1.2, 1.4)], "coins a 1.2 max", round(max(f(np.array([p - 1.2 * m + a * X_ + b * M[:3, 1]]))[0] for a in (-1, 1) for b in (-.2, .2)), 2))
