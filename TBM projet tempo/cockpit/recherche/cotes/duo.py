# -*- coding: utf-8 -*-
"""Calage commun des deux photos : D (de face, F-WWRJ) et E (oblique, F-HAHF, focale 23 mm).
Etalons : trous du MD302 5.22 x 2.09 in (plan Mid-Continent 6420302), pas des touches commun aux trois ecrans.
Repere H : x>0 a gauche, y en haut, a vers le nez. Jauge : centre de l'ecran du milieu en x=0, y=13.50 ; plan des ecrans a=-113.26 (valeurs du modele)."""
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
S0 = np.diag([-1., -1., 1.])
def proj(c, P):
    """c = Cx Cy Ca w1 w2 w3 f cx cy k1 k2"""
    P = np.atleast_2d(np.asarray(P, float)); M = R.from_rotvec(c[3:6]).as_matrix() @ S0; Q = (P - c[:3]) @ M.T; X, Y = Q[:, 0] / Q[:, 2], Q[:, 1] / Q[:, 2]; r2 = X * X + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2
    return np.stack([c[7] + c[6] * X * g, c[8] + c[6] * Y * g], 1)
def rayon(c, uv):
    uv = np.atleast_2d(np.asarray(uv, float)); X = (uv[:, 0] - c[7]) / c[6]; Y = (uv[:, 1] - c[8]) / c[6]; x, y = X.copy(), Y.copy()
    for _ in range(25): r2 = x * x + y * y; g = 1 + c[9] * r2 + c[10] * r2 * r2; x, y = X / g, Y / g
    M = R.from_rotvec(c[3:6]).as_matrix() @ S0; d = np.stack([x, y, np.ones(len(x))], 1) @ M; return d / np.linalg.norm(d, axis=1)[:, None]
def sur_plan(c, uv, p0, n):
    d = rayon(c, uv); p0 = np.asarray(p0, float); n = np.asarray(n, float); k = ((p0 - c[:3]) @ n) / (d @ n); return c[:3] + d * k[:, None]
def tri(cD, uD, cE, uE):
    """intersection de deux rayons ; rend le point et l'ecart des deux rayons (in)"""
    d1, d2 = rayon(cD, uD)[0], rayon(cE, uE)[0]; o1, o2 = np.asarray(cD[:3]), np.asarray(cE[:3]); A = np.stack([d1, -d2], 1); s = np.linalg.lstsq(A, o2 - o1, rcond=None)[0]; p1, p2 = o1 + s[0] * d1, o2 + s[1] * d2; return (p1 + p2) / 2, float(np.linalg.norm(p1 - p2))
if __name__ == "__main__":
    P = json.load(open("pts1.json"))
    P["mdhg"] = dict(D=[1815.2, 1417.3], E=[2329.6, 431.3]); P["mdhd"] = dict(D=[2118.4, 1418.2], E=[2809.6, 703.75]); P["mdbg"] = dict(D=[1814.3, 1538.6], E=[2325.0, 722.5]); P["mdbd"] = dict(D=[2118.6, 1539.1], E=[2807.1, 957.9])
    for k in ("L_thg", "L_tbg", "L_vhg"): P[k].pop("E")   # centres douteux (vis dans le trou, reflet)
    keys = [(u, i) for u in "LMR" for i in range(1, 13)]
    # inconnues : camD(11) camE(11) xL xR dyL dyR daL daR pas yk da_trous ; trous hg hd bg bd vhg vbd (x,y) ; MD : xc yc ac rot
    c0D = np.array([0.5, 19., -145., 0.03, 0., 0., 1830., 2500., 1666., 0., 0.]); 
    yaw, pit = np.radians(52), np.radians(20)
    def cam_E0(yaw, pit, C):
        z = np.array([-np.sin(yaw) * np.cos(pit), -np.sin(pit), np.cos(yaw) * np.cos(pit)]); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); x = x if x[0] < 0 else -x; y = np.cross(z, x); M = np.stack([x, y, z]); 
        if np.linalg.det(M) < 0: pass
        return np.r_[C, R.from_matrix(M @ S0).as_rotvec(), 4293., 3360., 2240., 0., 0.]
    noms_t = ["thg", "thd", "tbg", "tbd", "vhg", "vbd"]
    t0 = np.array([[5.3, 3.65], [-5.3, 3.65], [5.35, -4.1], [-5.25, -4.1], [5.65, 3.3], [-5.5, -3.75]])
    g0 = np.r_[12.4, -12.4, 0, 0, 0, 0, .83, -3.83, .0]
    m0 = np.array([9.3, 19.2, -113.3, 0.])
    def dep(v): return v[:11], v[11:22], v[22:31], v[31:43].reshape(6, 2), v[43:47]
    def pt(nom, g, t, m):
        if nom.startswith("md"):
            sx = 2.61 if nom[3] == "g" else -2.61; sy = 1.045 if nom[2] == "h" else -1.045; c, s = np.cos(m[3]), np.sin(m[3]); return [m[0] + sx * c - sy * s, m[1] + sx * s + sy * c, m[2]]
        u, r = nom.split("_"); x, dy, da = dict(L=(g[0], g[2], g[4]), M=(0, 0, 0), R=(g[1], g[3], g[5]))[u]
        if r[0] == "t" and r[1:].isdigit(): k = int(r[1:]); return [x + (6.5 - k) * g[6], 13.5 + dy + g[7], -113.26 + da]
        i = noms_t.index(r); return [x + t[i, 0], 13.5 + dy + t[i, 1], -113.26 + da + (g[8] if r[0] == "t" else 0)]
    OBS = [(n, im, np.array(q)) for n, d in P.items() if n[:2] in ("L_", "M_", "R_", "md") for im, q in d.items()]
    def res(v, brut=False):
        cD, cE, g, t, m = dep(v); out = []
        for im, c in (("D", cD), ("E", cE)):
            sel = [(n, q) for n, i, q in OBS if i == im]; pr = proj(c, [pt(n, g, t, m) for n, _ in sel]); out.append(((pr - np.array([q for _, q in sel])) / (1. if im == "D" else 1.5)))
        r = np.concatenate(out)
        if brut: return r
        pri = [(g[2]) / .05, (g[3]) / .05, g[4] / .08, g[5] / .08, g[8] / .1, (cD[7] - 2500) / 60, (cD[8] - 1666) / 60, cD[9] / .1, cD[10] / .05, (cE[6] - 4293) / 60, (cE[7] - 3360) / 25, (cE[8] - 2240) / 25, cE[9] / .03, cE[10] / .02, m[3] / .01, (t[0, 0] + t[1, 0]) / .02 * 0, (sum(t[:4, 0])) / .4 * .01]
        return np.r_[np.arctan(r.ravel() / 3) * 3, pri]
    best = None
    for yaw in (40, 50, 60):
        for C in ([20, 24, -135], [24, 22, -130], [16, 26, -140]):
            v0 = np.r_[c0D, cam_E0(np.radians(yaw), np.radians(20), C), g0, t0.ravel(), m0]
            s = least_squares(res, v0, x_scale=np.r_[[1, 1, 1, .01, .01, .01, 30, 30, 30, .02, .02] * 2, [.1] * 9, [.1] * 12, [.1, .1, .1, .01]], max_nfev=400)
            print("yaw", yaw, C, "cout %.1f" % s.cost)
            if best is None or s.cost < best.cost: best = s
    v = best.x; cD, cE, g, t, m = dep(v); r = res(v, True); nD = sum(1 for o in OBS if o[1] == "D"); print("rms D %.2f px, E %.2f px" % (np.sqrt((r[:nD] ** 2).sum(1).mean()), 1.5 * np.sqrt((r[nD:] ** 2).sum(1).mean())))
    print("D", np.round(cD, 4)); print("E", np.round(cE, 4)); print("ecrans xL %.3f xR %.3f dy %.3f %.3f da %.3f %.3f pas %.4f y touches %.3f retrait trous %.3f" % tuple(g)); print("trous", dict(zip(noms_t, t.round(3).tolist()))); print("MD302 centre", m.round(3))
    J = best.jac; cov = np.linalg.pinv(J.T @ J) * (2 * best.cost / max(1, len(best.fun) - len(v))); sd = np.sqrt(np.diag(cov)); print("ecarts types D", sd[:11].round(4)); print("E", sd[11:22].round(4)); print("g", sd[22:31].round(4)); print("t", sd[31:43].round(3)); print("m", sd[43:].round(4))
    i = 0
    for im in "DE":
        for n, j, q in [o for o in OBS if o[1] == im]:
            e = r[i] * (1 if im == "D" else 1.5); i += 1
            if np.hypot(*e) > 1.6: print("  gros ecart", im, n, e.round(2))
    json.dump(dict(D=cD.tolist(), E=cE.tolist(), g=g.tolist(), trous=dict(zip(noms_t, t.tolist())), md=m.tolist()), open("duo.json", "w"), indent=0)
