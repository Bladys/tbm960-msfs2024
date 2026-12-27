# -*- coding: utf-8 -*-
"""Forme du volant calee sur les silhouettes de trois photos (deux volants). Un demi-volant = un tube balaye de x=0 (moyeu) au bout de la corne, l'autre en miroir.
Repere local en mm : x gauche, y haut, a nez, origine sur l'axe du tube a a=-120. Section = superellipse a quatre rayons (exterieur, interieur, pilote, nez)."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from faisceau_volant import *
from scipy.interpolate import CubicSpline
V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; F = json.load(open(V + "travail/faisceau2.json")); CT = {k: np.array(v) for k, v in json.load(open(V + "travail/contours.json")).items()}; PL = json.load(open(V + "travail/platines2.json"))
# stations de depart : t, centre (x,y,a), rayons (ext, int, pilote, nez), normale de reference (vers le pilote)
S0 = [  # e1 (ext) = cote exterieur/bas du tube en suivant le parcours ; e2 = cote pilote ; depart = premier calage
 (0, (0, -.5, 28), (32, 32, 32, 34), (0, 0, -1)), (1, (28, -1.5, 27), (31, 31, 30, 32), (0, 0, -1)), (2, (55, -8, 21), (26, 26, 25, 26), (0, 0, -1)), (3, (80, -15.5, 9), (20, 20, 20, 21), (0, 0, -1)), (4, (102, -19, -7), (17, 17, 17, 17.5), (0, 0, -1)),
 (5, (121, -12, -20), (16.5, 16.5, 16.5, 16.5), (0, 0, -1)), (6, (132.5, 4, -26), (16.5, 16.5, 16.5, 16.5), (0, 0, -1)), (7, (135.5, 24, -27), (16.5, 16.5, 16.5, 16.5), (0, .05, -1)), (8, (134, 43, -24.5), (16.5, 16.5, 16.5, 16.5), (0, .1, -1)), (9, (131, 59, -20), (16.5, 16.5, 16, 17), (0, .25, -1)),
 (10, (128.5, 72, -13), (17, 17, 16, 20), (0, .5, -1)), (11, (124, 82, -4), (22, 19, 16, 23), (0, .6, -1)), (12, (118, 91, 7), (27, 22, 17, 26), (0, .6, -1)), (13, (111, 100, 19), (28, 24, 18, 27), (0, .5, -1)), (14, (104, 109, 31), (27, 23, 19, 26), (0, .4, -1)), (15, (99, 117, 41), (24, 20, 19, 24), (0, .3, -1))]
T0 = np.array([float(s[0]) for s in S0]); TF = T0[-1]; C0 = np.array([s[1] for s in S0], float); R0 = np.array([s[2] for s in S0], float); N0 = np.array([s[3] for s in S0], float); K = len(S0)
NT, NA = 100, 40; TT = np.r_[np.linspace(0, TF - 1, 84), TF - np.cos(np.linspace(0, np.pi / 2, NT - 84 + 1))[1:] * 1.0]; TH = np.linspace(0, 2 * np.pi, NA, endpoint=False)
def interp(X, bc=True):
    """spline ; en t=0 symetrie (x impair, le reste pair) assuree par les bords"""
    return CubicSpline(T0, X, axis=0, bc_type=((1, np.zeros(X.shape[1])), (2, np.zeros(X.shape[1]))))
def surf(Cc, R, ex, tt=None, th=None):
    tt = TT if tt is None else tt; th = TH if th is None else th; dx = Cc.copy(); sx = CubicSpline(T0, dx[:, 0], bc_type=((2, 0.0), (2, 0.0))); sy = interp(dx[:, 1:]); ti = np.minimum(tt, TF); P = np.c_[sx(ti), sy(ti)]; D = np.c_[sx(ti, 1), sy(ti, 1)]; D /= np.linalg.norm(D, axis=1)[:, None]
    N = CubicSpline(T0, N0)(ti); N -= (N * D).sum(1)[:, None] * D; N /= np.linalg.norm(N, axis=1)[:, None]; E1 = np.cross(D, N); E1 *= -1 if (E1[np.searchsorted(tt, 7.0)] @ np.array([1, 0, 0])) < 0 else 1
    r = np.exp(interp(np.log(R))(ti)); n = CubicSpline(T0, ex)(ti); f = np.where(tt > TF - 1, np.sqrt(np.clip(1 - (tt - TF + 1) ** 2, 0, 1)), 1.0); f = np.maximum(f, 1e-3)
    c, s = np.cos(th), np.sin(th); p = (2 / n)[:, None]; u = np.sign(c) * np.abs(c)[None] ** p; v = np.sign(s) * np.abs(s)[None] ** p; ru = np.where(c >= 0, r[:, :1], r[:, 1:2]); rv = np.where(s >= 0, r[:, 2:3], r[:, 3:4])
    return P[:, None] + ((u * ru) * f[:, None])[..., None] * E1[:, None] + ((v * rv) * f[:, None])[..., None] * N[:, None]
CAMS = {im: rH(im, np.array([[2000., 2000.]]))[0] for im in IMS}
CAMS = {im: np.asarray(c, float).reshape(-1, 3)[0] for im, c in CAMS.items()}
CAMS["N"] = np.zeros(3); CN = np.array(F["camN"])
def pH2(im, X):
    if im != "N": return pH(im, X)
    x, y = X[:, 0] / X[:, 2], X[:, 1] / X[:, 2]; r2 = x * x + y * y; f = CN[6] * 1000; return np.c_[1151 / 2 + f * x * (1 + CN[7] * r2), 647 / 2 + f * y * (1 + CN[7] * r2)]
def en_H(p_mm, im, k):
    if im == "N": return Rot.from_rotvec(CN[:3]).apply(p_mm.reshape(-1, 3) * [k, 1, 1]) + CN[3:6]
    c = "%s%+d" % (im, k); return pose(p_mm.reshape(-1, 3) / 25.4, k, F["roulis"][c], F["recul"][c], F["pente"], F["yt"])
def silh(M, im, k):
    """points de silhouette (milieu d'arete) et normales 2D sortantes, pour les deux moities"""
    pts, nor = [], []
    for sx in (1, -1):
        X = en_H(M * [sx, 1, 1], im, k).reshape(M.shape); q = pH(im, X.reshape(-1, 3)).reshape(M.shape[0], M.shape[1], 2)
        a, b = X[:-1], X[1:]; a2, b2 = np.roll(a, -1, 1), np.roll(b, -1, 1); nn = np.cross(b2 - a, a2 - b); g = np.sign((nn * (CAMS[im] - (a + b2) / 2)).sum(-1))   # quads (NT-1, NA)
        # aretes le long de t (entre quad j-1 et j) et le long de th (entre quad i-1 et i)
        e1 = g != np.roll(g, 1, 1); i, j = np.nonzero(e1); A, B = q[i, j], q[i + 1, j]; Cq = (q[i, (j + 1) % M.shape[1]] + q[i, j - 1]) / 2
        e2 = g[1:] != g[:-1]; i2, j2 = np.nonzero(e2); A2, B2 = q[i2 + 1, j2], q[i2 + 1, (j2 + 1) % M.shape[1]]; C2 = (q[i2, j2] + q[np.minimum(i2 + 2, M.shape[0] - 1), j2]) / 2
        A, B, Cq = np.r_[A, A2], np.r_[B, B2], np.r_[Cq, C2]; t = B - A; L = np.linalg.norm(t, axis=1); ok = L > .3; A, B, Cq, t, L = A[ok], B[ok], Cq[ok], t[ok], L[ok]; n = np.c_[t[:, 1], -t[:, 0]] / L[:, None]; m = (A + B) / 2; sg = np.sign(((m - Cq) * n).sum(1)); sg[sg == 0] = 1; pts.append(np.c_[A, B]); nor.append(n * sg[:, None])
    return np.concatenate(pts), np.concatenate(nor)
VUES = [(im, k) for im in IMS for k in (1, -1)] + [("N", -1)]; PXMM = dict(D=2.73, E=4.6, A=3.95, N=3.5)
def dem(x): C = C0 + x[:3 * K].reshape(K, 3); C[0, 0] = 0; R = R0 * np.exp(x[3 * K:7 * K].reshape(K, 4)); ex = 2.3 + x[7 * K:8 * K]; return C, R, ex
def ecarts(M, cache=None):
    out = {}
    for im, k in VUES:
        O_ = CT["%s%+d" % (im, k)]; S, n = silh(M, im, k); q = O_[:, :2]; A, B = S[:, :2], S[:, 2:]; t = B - A; L2 = (t ** 2).sum(1); w = q[:, None] - A[None]; u = np.clip((w * t).sum(-1) / L2, 0, 1); d = w - u[..., None] * t; dist = np.linalg.norm(d, axis=-1); no = O_[:, 2:4]; cs = np.abs(no @ n.T); j = (dist + 25 * (1 - cs)).argmin(1); r = (d[np.arange(len(q)), j] * n[j]).sum(1); out[im, k] = r
    return out
def plats(M):
    """les platines affleurent la peau : distance signee du centre de platine (moins son epaisseur) a la surface"""
    r = []
    for nm, sx, ep in (("disc", 1, 1.0), ("cws", 1, 0.1), ("idt", -1, 1.0), ("tim", -1, 0.1)):
        c, n = np.array(PL[nm]["c"]) * [sx, 1, 1], np.array(PL[nm]["n"]) * [sx, 1, 1]; p = c - ep * n; X = M.reshape(-1, 3); w = X - p; h = w @ n; lat = np.linalg.norm(w - h[:, None] * n, axis=1); W = np.exp(-(lat / 6) ** 2) * (h > -12); r.append((W * h).sum() / W.sum())
        W2 = np.exp(-(lat / 8) ** 2) * (h > -12); W2 /= W2.sum(); u = np.cross(n, [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); r += [(W2 * (h - r[-1]) * (w @ u)).sum() / 25, (W2 * (h - r[-1]) * (w @ v)).sum() / 25]
    return np.array(r)
def res(x):
    C, R, ex = dem(x); M = surf(C, R, ex); e = ecarts(M); r = []
    for (im, k), v in e.items(): u = v / PXMM[im] / dict(D=.5, E=.6, A=.5)[im]; r.append(np.arctan(u / 4) * 4)
    d2 = np.diff(C, 2, axis=0) - np.diff(C0, 2, axis=0); lr = np.log(R); r += [plats(M) / .7, d2.ravel() / 5, np.diff(lr, 2, axis=0).ravel() / .12, (lr[:, 0] - lr[:, 1])[:11] / .06, (lr[4:10, 2] - lr[4:10, 3]) / .10, (ex - 2.3) / .25, np.diff(ex) / .2, x[:3 * K] / 40, np.diff(C[:, 2]) / 15]
    return np.concatenate(r)
if __name__ == "__main__":
    import time; x = np.zeros(8 * K); t0 = time.time(); print("depart", {k: (round(float(np.sqrt((v ** 2).mean())), 1)) for k, v in ecarts(surf(*dem(x))).items()}, flush=True)
    for it in range(3):
        s = least_squares(res, x, x_scale=np.r_[np.full(3 * K, 3.), np.full(4 * K, .1), np.full(K, .2)], max_nfev=[12, 12, 25][it], diff_step=np.r_[np.full(8 * K, 1e-3)] if 0 else None); x = s.x; e = ecarts(surf(*dem(x))); print("passe", it, "cout %.0f" % s.cost, {"%s%+d" % k: "%.1f px (mediane %.1f)" % (np.sqrt((v ** 2).mean()), np.median(np.abs(v))) for k, v in e.items()}, "%.0f s" % (time.time() - t0), flush=True)
        C, R, ex = dem(x); json.dump(dict(T=T0.tolist(), C=C.tolist(), R=R.tolist(), N=N0.tolist(), ex=ex.tolist(), x=x.tolist()), open(V + "travail/forme_volant.json", "w"))
    C, R, ex = dem(x)
    for i in range(K): print("t %4.1f centre %s rayons ext/int/pil/nez %s expo %.2f" % (T0[i], C[i].round(1), R[i].round(1), ex[i]))
    print("platines (ecart, pentes)", plats(surf(C, R, ex)).round(2))
