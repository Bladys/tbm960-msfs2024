# -*- coding: utf-8 -*-
"""Grand calage : cinq photos (D, E, A, B, F), appareils etalons + points libres"""
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from scipy.spatial.transform import Rotation as R
from duo import proj, rayon, sur_plan, tri, S0
from duo2 import modele, T
from faisceau import STRUCT, charge
CAM = "DEABF"; FOC = dict(D=None, E=4293., A=4551., B=15929., F=3360.)
def lire():
    O = charge(); P3 = json.load(open("pts3.json")); Q = json.load(open("pts2.json")); P3["mu_cbg"].pop("D", 0)
    for k, d in dict(pl_s1b=4.8, pl_s2b=2.6, pl_s3b=2.6, pl_s4b=1.5, pl_s5b=1.5).items(): P3[k]["D"][1] += d
    for k, d in Q.items():
        if "F" in d: O.append((k, "F", np.array(d["F"]), 1.))
    from mire import lu
    for k, c, u, v in (("G1_tbg", "b1", 859, 594), ("G1_tbd", "b2", 592, 617), ("G2_tbg", "b2", 724, 620)): O.append((k, "B", lu(c, u, v)[1], 4.))
    for k, u, v in (("GMC0", 440, 310), ("GMC1", 945, 317), ("GMC2", 943, 392), ("GMC3", 440, 400)): O.append((k, "F", lu("m2", u, v)[1], 2.5))
    SIG = dict(D=1.5, E=2.5, A=1.8, B=5., F=1.5); lib = sorted(P3); L = []
    for k in lib:
        for im, q in P3[k].items():
            f = 2.5 if k.startswith(("pl_s", "py_a", "py_pl", "py_v", "py_gf", "im_", "py_sel", "hs_visg")) else 1.; L.append((k, im, np.array(q), SIG[im] * f))
    return O, lib, L
class Sys:
    def __init__(s, cams="DEABF"):
        s.O, s.lib, s.L = lire(); s.cams = cams; s.tot = [o for o in s.O + s.L if o[1] in cams]; vu = {}
        for o in s.L:
            if o[1] in cams: vu.setdefault(o[0], []).append(o[1])
        s.lib = [k for k in s.lib if len(vu.get(k, [])) >= 2]; ok = set(s.lib); s.tot = [o for o in s.tot if not (o[0] in s_noms(s.L) and o[0] not in ok)]
        s.im = np.array([o[1] for o in s.tot]); s.q = np.array([o[2] for o in s.tot]); s.sg = np.array([o[3] for o in s.tot]); s.nom = [o[0] for o in s.tot]; s.ns = len(cams) * 11; s.nt = s.ns + sum(n for _, n in STRUCT); s.ind = {k: i for i, k in enumerate(s.lib)}
    def dep(s, v):
        w, i = {}, 0
        for k in s.cams: w[k] = v[i:i + 11]; i += 11
        for k, n in STRUCT: w[k] = v[i:i + n].reshape(-1, 2) if k in ("t", "th") else v[i:i + n]; i += n
        w["X"] = v[i:].reshape(-1, 3); return w
    def pts(s, w): return np.array([w["X"][s.ind[n]] if n in s.ind else modele(n, w) for n in s.nom])
    def res(s, v, brut=False):
        w = s.dep(v); X = s.pts(w); r = np.zeros((len(X), 2))
        for k in s.cams: m = s.im == k; r[m] = proj(w[k], X[m]) - s.q[m]
        if brut: return r
        r = r / s.sg[:, None]; g, m, b, gm, gt = (w[k] for k in ("g", "m", "b", "gm", "gt"))
        pri = [g[2] / .03, g[3] / .03, g[4] / .05, g[5] / .05, g[8] / .1, m[3] / .01, b[2] / .05, (gm[4] - .015) / .015, (gt[5] - .015) / .015, gm[3] / .01, b[3], b[4]]
        for k in s.cams:
            c = w[k]
            if k == "D": pri += [(c[7] - 2500) / 60, (c[8] - 1666) / 60, c[9] / .1, c[10] / .05]
            if k == "E": pri += [(c[6] - 4293) / 60, (c[7] - 3360) / 25, (c[8] - 2240) / 25, c[9] / .03, c[10] / .02]
            if k == "A": pri += [(c[6] - 4551) / 800, c[9] / .04, c[10] / .03]
            if k == "B": pri += [(c[7] - 3000) / 600, (c[8] - 1687) / 600, c[9] / .05, c[10] / .001]
            if k == "F": pri += [(c[6] - 3360) / 60, (c[7] - 2240) / 25, (c[8] - 3360) / 25, c[9] / .03, c[10] / .02]
        return np.r_[np.arctan(r.ravel() / 3) * 3, pri]
    def creux(s, n):
        J = lil_matrix((n, s.nt + 3 * len(s.lib)), dtype=np.int8)
        for i, o in enumerate(s.tot):
            c = s.cams.index(o[1]) * 11; J[2 * i:2 * i + 2, c:c + 11] = 1
            if o[0] in s.ind: j = s.nt + 3 * s.ind[o[0]]; J[2 * i:2 * i + 2, j:j + 3] = 1
            else: J[2 * i:2 * i + 2, s.ns:s.nt] = 1
        J[2 * len(s.tot):, :s.nt] = 1; return J
def s_noms(L): return {o[0] for o in L}
def resection(P3D, q, sg, f0, c0, x0s, sf, sc):
    b = None
    for x0 in x0s:
        s = least_squares(lambda c: np.r_[np.arctan(((proj(c, P3D) - q) / sg[:, None]).ravel() / 5) * 5, (c[6] - f0) / sf, (c[7] - c0[0]) / sc, (c[8] - c0[1]) / sc, c[9] / .03, c[10] / .01], np.r_[x0, f0, c0, 0, 0], x_scale=[1, 1, 1, .01, .01, .01, 50, 50, 50, .02, .02], max_nfev=400)
        if b is None or s.cost < b.cost: b = s
    return b
if __name__ == "__main__":
    w0 = json.load(open("faisceau.json")); w = {k: np.array(v) for k, v in w0.items() if k != "sd"}; S = Sys("DEA")
    X = []
    for k in S.lib:
        d = {o[1]: o[2] for o in S.L if o[0] == k}; c = [im for im in "EDA" if im in d][:2]; X.append(tri(w[c[0]], d[c[0]], w[c[1]], d[c[1]])[0])
    v0 = np.concatenate([w[c] for c in "DEA"] + [w[k].ravel() for k, n in STRUCT] + [np.array(X).ravel()])
    def solve(S, v0, n=60):
        xs = np.r_[[1, 1, 1, .01, .01, .01, 30, 30, 30, .02, .02] * len(S.cams), [.1] * 9, [.1] * 12, [.1, .1, .1, .01], [.1] * 5, [.1, .1, .1, .01, .02], [.1, .1, .1, .1, .05, .02], [.1] * 8, [.1] * 3 * len(S.lib)]
        return least_squares(S.res, v0, x_scale=xs, jac_sparsity=S.creux(len(S.res(v0))), max_nfev=n, method="trf")
    s = solve(S, v0); w = S.dep(s.x); print("DEA cout %.1f" % s.cost, {c: float(np.sqrt((np.linalg.norm(S.res(s.x, True)[S.im == c], axis=1) ** 2).mean()).round(2)) for c in S.cams}); XX = {k: w["X"][i] for k, i in S.ind.items()}
    # resections de B et F
    T5 = Sys("DEABF"); w["X"] = None
    for c, f0, c0, x0s, sf, sc in (("B", 14000., (3000., 1700.), [np.r_[1, 28, -160, R.from_euler("x", p).as_rotvec()] for p in (.5, .7, .3)], 4000, 1500), ("F", 3360., (2240., 3360.), [np.r_[0, y, -220, 0, 0, 0] for y in (18, 24)], 60, 25)):
        sel = [o for o in T5.O + T5.L if o[1] == c and (o[0] in XX or not o[0] in s_noms(T5.L))]; P3 = np.array([XX[o[0]] if o[0] in XX else modele(o[0], w) for o in sel]); b = resection(P3, np.array([o[2] for o in sel]), np.array([o[3] for o in sel]), f0, c0, x0s, sf, sc); w[c] = b.x; e = np.linalg.norm(proj(b.x, P3) - np.array([o[2] for o in sel]), axis=1); print("resection", c, "sur", len(sel), "cout %.1f" % b.cost, b.x.round(3).tolist(), "rms %.1f" % np.sqrt((e ** 2).mean()))
    X = []
    for k in T5.lib:
        if k in XX: X.append(XX[k]); continue
        d = {o[1]: o[2] for o in T5.L if o[0] == k}; c = list(d)[:2]; X.append(tri(w[c[0]], d[c[0]], w[c[1]], d[c[1]])[0])
    v0 = np.concatenate([w[c] for c in "DEABF"] + [w[k].ravel() for k, n in STRUCT] + [np.array(X).ravel()]); s = solve(T5, v0, 120); w = T5.dep(s.x); r = T5.res(s.x, True); e = np.linalg.norm(r, axis=1)
    print("DEABF cout %.1f" % s.cost, {c: (float(np.sqrt((e[T5.im == c] ** 2).mean()).round(2)), int((T5.im == c).sum())) for c in T5.cams})
    J = s.jac.toarray() if hasattr(s.jac, "toarray") else s.jac; cov = np.linalg.pinv(J.T @ J) * max(1, 2 * s.cost / max(1, len(s.fun) - len(s.x))); sd = T5.dep(np.sqrt(np.diag(cov)))
    for k in list("DEABF") + [k for k, _ in STRUCT]: print(k, np.round(w[k], 3).tolist(), "\n     +/-", np.round(sd[k], 3).tolist())
    for i in np.argsort(-e / T5.sg)[:25]: print("  ecart", T5.im[i], T5.nom[i], r[i].round(1), "sigma", T5.sg[i])
    for k, i in T5.ind.items(): print("%-12s x %7.3f y %7.3f a %9.3f  +/- %.3f %.3f %.3f" % (k, *w["X"][i], *sd["X"][i]))
    json.dump({k: np.asarray(a).tolist() for k, a in w.items() if k != "X"} | {"pts": {k: w["X"][i].tolist() for k, i in T5.ind.items()}, "sdp": {k: sd["X"][i].tolist() for k, i in T5.ind.items()}, "sd": {k: np.asarray(a).tolist() for k, a in sd.items() if k != "X"}}, open("grand.json", "w"), indent=0)
