# -*- coding: utf-8 -*-
"""plafond_mesures.py ($PY) : affleurement et jeu des bords du plafond avec porte et cabine, planchers derriere a -151,6, passages entre pieces voisines."""
import sys, json, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; sys.path[:0] = [T + "src", T + "src/poste/coque/src"]; sys.argv = sys.argv[:1]; sys.dont_write_bytecode = True
import plafond_forme as G; K = G.K; from scipy.spatial import cKDTree
z = np.load(G.W + "plafond.npz"); V, F = z["V"], z["F"]; q, e = K.vers_carte(V); er = e - G.relief(q)
NZ = np.load(T + "essai_montage/neuf.npz"); NK = json.loads(str(NZ["K"])); I = NZ["I"]; P = NZ["P"] / .0254
PT = K.point(np.concatenate([K.C(n).q[::3] for n in ('plafond_g', 'plafond_d', 'joint_plafond', 'pare_brise_g', 'pare_brise_d')])); AR = cKDTree(PT)
def aretes(X):      # points tous les 2 mm environ sur les aretes des triangles (les sommets seuls laissent des vides de 30 mm)
    t = np.linspace(0, 1, 16)[:, None, None, None]; Y = ((1 - t) * X[None] + t * np.roll(X, -1, 1)[None]).reshape(-1, 3); return Y[AR.query(Y, distance_upper_bound=.3)[0] < .3]
def pieces(t): return P[np.isin(I, [i for i, k in enumerate(NK) if t(k)])]
VO = dict(porte=pieces(lambda k: k["mat"] == "z_sable" and k["src"] == "porte"), cabine=pieces(lambda k: k["src"] == "cabine" and k["mat"].startswith("garniture")))
for n, c, amin, amax, qui in (("plafond_g", "plafond_g", -151, -122.6, "porte"), ("plafond_d", "plafond_d", -151, -122.6, "porte"), ("plafond_g cabine", "plafond_g", -170.5, -152.2, "cabine"), ("plafond_d cabine", "plafond_d", -170.5, -152.2, "cabine"), ("joint_plafond", "joint_plafond", -172, -170, "cabine"), ("pare_brise_g", "pare_brise_g", -127, -102.5, "porte"), ("pare_brise_d", "pare_brise_d", -127, -102.5, "porte")):
    C = K.C(c); R = {}
    for w, X in (("moi", aretes(V[np.r_[F[:, :3], F[F[:, 3] >= 0][:, [0, 2, 3]]]])), ("voisin", aretes(VO[qui]))):
        m = (X[:, 2] > amin - 1) & (X[:, 2] < amax + 1); X = X[m]; X = X[np.random.default_rng(1).permutation(len(X))[:12000]]; qq, ee = K.vers_carte(X); l, d = C.proche(qq); s = (np.abs(d) < 7) & (qq[:, 1] > amin) & (qq[:, 1] < amax); R[w] = (l[s], d[s], ee[s])
    if not len(R["voisin"][0]): print(n, "pas de voisin"); continue
    # bord roule : le point le plus proche de la courbe parmi ceux a moins de 0,3 mm de S
    s0 = np.sign(np.median(R["moi"][1])); L = np.linspace(max(r[0].min() for r in R.values()), min(r[0].max() for r in R.values()), 60); J, M = [], []
    for x in L:
        o = []
        for w, sg in (("moi", s0), ("voisin", -s0)):
            l, d, ee = R[w]; k = (np.abs(l - x) < 6) & (d * sg > 0); o.append((np.abs(d[k]).min(), ee[k & (np.abs(d) < 6)].max()) if k.any() else (np.nan, np.nan))
        J.append(o[0][0] + o[1][0]); M.append(o[0][1] - o[1][1])
    print("%-17s jeu mm median %.2f max %.2f | marche mm (moi - voisin) mediane %.2f max |%.2f|" % (n, np.nanmedian(J), np.nanmax(J), np.nanmedian(M), np.nanmax(np.abs(M))), "pire a", C.a(np.array([L[int(np.nanargmax(np.abs(M)))]]))[0].round(2), "marches > 0,1 mm :", int((np.abs(M) > .1).sum()), "/ 60")
av = np.load(T + "essai_montage/avant.npz"); O = np.load(T + "essai_montage/ote.npy"); me = json.loads(str(av["meta"])); A = av["P"] / .0254; no = np.empty(len(A), object)
for p in me: no[p["deb"]:p["deb"] + p["n"]] = p["module"] + "/" + p["noeud"]
def sol(x, a, X, nom):
    d = [((X[:, i, [0, 2]] - [x, a])) for i in range(3)]; c = [d[i][:, 0] * d[(i + 1) % 3][:, 1] - d[i][:, 1] * d[(i + 1) % 3][:, 0] for i in range(3)]; k = np.flatnonzero(((c[0] >= 0) & (c[1] >= 0) & (c[2] >= 0) | (c[0] <= 0) & (c[1] <= 0) & (c[2] <= 0)) & (X[:, :, 1].max(1) < -13)); return sorted({(round(float(X[i, :, 1].mean()), 1), nom[i]) for i in k}, reverse=True)[:3]
nn = np.array([NK[i]["src"] + "/" + NK[i]["nom"] for i in I], object); XX = np.concatenate([A[~O], P]); NN = np.r_[no[~O], nn]
for a in (-151.3, -151.9, -152.3, -152.6, -153): print("sol a", a, [sol(x, a, XX, NN)[:3] for x in (.1, 9.)])
