# coupe du montant avant a hauteur de la tige basse : points du cadre et de la porte dans H, et recherche des attaches
import sys, os, json
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_porte_pilote as M, cotes_fuselage as F
s = M.s_y(-4.1, False); q, w, _ = M.au(np.array([s])); P = lambda e, d: M.K.point(q + e * w, np.array([float(d)]))[0]
h = M.habit(np.array([s]))[0]; R = dict(s=s, habit=h.tolist()); print("s", round(s, 2), "habillage (e, d)", np.round(h, 2).tolist())
R["arete"] = [P(e, d).tolist() for e, d in ((0, 0), (0, -.06), (.025, -1.23), (-.055, -1.30), (-.055, -1.50), (-.055, -1.68), (-.005, -1.67), (-.04, -2.1), (-.08, -2.2), (-.16, -2.45), (-.26, -2.75), (-.32, -3.05), (-.26, -3.30))]
R["tube"] = [P(-.37 + .315 * np.cos(a), float(M.d_tube(s)) + .305 * np.sin(a)).tolist() for a in np.linspace(-np.pi, np.pi, 25)]; R["aile"] = [P(e, float(M.d_bride(s))).tolist() for e in (-.60, -1.0, -1.4, -1.8)]
e = np.arange(.0, -3.0, -.01); ch = []
for d in np.arange(-1.9, -3.6, -.1):
    g = M.f_bas(M.K.point(q + e[:, None] * w, np.full(len(e), d)), 1); i = np.nonzero(g <= 0)[0]; ch.append((float(d), float(e[i[0]]) if len(i) else None, P(float(e[i[0]]), d).tolist() if len(i) else None))
R["chant"] = ch; print("chant de la porte (d, e, H) :"); [print("  %.1f" % d, None if v is None else round(v, 2), None if v is None else np.round(p, 2).tolist()) for d, v, p in ch]
for k in ("arete", "aile"): print(k, np.round(R[k], 2).tolist())
json.dump(R, open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/tige2.json", "w"))
