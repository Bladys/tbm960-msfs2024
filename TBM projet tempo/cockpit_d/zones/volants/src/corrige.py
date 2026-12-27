# -*- coding: utf-8 -*-
"""Corrige le champ de la tete pour que chaque rayon de contour releve sur les photos soit tangent a la surface (min du champ le long du rayon = 0).
Deplacement lisse (RBF) ajoute au champ, par passes. Ecrit travail/champ_tete.npz (f) ; tete2 relache ensuite la grille."""
import sys, time, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from tete2 import *
from mes import rH
F2_ = json.load(open(V + "travail/faisceau2.json")); X8 = np.array(j["x"])[8 * FV.K:].reshape(-1, 3); CT = {k: np.array(v) for k, v in json.load(open(V + "travail/contours.json")).items()}
def cadre_vue(im, k, sx):
    """o, matrice B : point H (pouces) -> repere corne mm"""
    E = np.vstack([np.zeros(3), np.eye(3) * 100.]) * [sx, 1, 1]; X = np.array(FV.en_H(E, im, k)); A = (X[1:] - X[0]).T / 100.; return X[0], np.linalg.inv(A)
def rayons(im, k, sx, px):
    b, B = cadre_vue(im, k, sx)
    if im == "N": c = CN_; u = (np.atleast_2d(px) - [1151 / 2, 647 / 2]) / (c[6] * 1000); x = u.copy(); [x.__setitem__(slice(None), u / (1 + c[7] * (x ** 2).sum(1))[:, None]) for _ in range(20)]; o = np.zeros(3); d = np.c_[x, np.ones(len(x))]
    else: o, d = rH(im, np.atleast_2d(px))
    o2 = B @ (np.asarray(o).ravel()[:3] - b); d2 = d @ B.T; return o2, d2 / np.linalg.norm(d2, axis=1)[:, None]
CN_ = np.array(F2_["camN"])
def corr_px(im, k, p):
    v = [i for i, (a, b) in enumerate(FV.VUES) if (a, b) == (im, k)][0]; g = X8[v] if v < len(X8) else np.zeros(3); O_ = CT["%s%+d" % (im, k)]
    if im == "N": return p
    c = O_[:, :2].mean(0); return c + (p - c) * (1 + g[2] * .01) + g[:2]
MIN, MAX = np.array([gu[0], gv[0], gh[0]]) + 2, np.array([gu[-1], gv[-1], gh[-1]]) - 2
def plus_pres(S, o, d):
    """min du champ le long de chaque rayon, dans la boite du champ"""
    ce = c0 + 0 * n0 - 10 * n0; s0 = ((ce - o) * d).sum(-1); s = np.arange(-90, 90.1, .75); P = o + (s0[:, None] + s)[..., None] * d[:, None]; q = uvh(P); ok = ((q > MIN) & (q < MAX)).all(-1); v, _ = S.val(P); v = np.where(ok, v, 99.); i = v.argmin(1); r = np.arange(len(d)); return v[r, i], P[r, i]
def touche(S, im, k, sx, px):
    """pixels -> premier point touche sur la surface (repere corne, mm) ; nan si le rayon passe a cote"""
    o, d = rayons(im, k, sx, corr_px(im, k, np.array(px, float))); s0 = ((c0 - 10 * n0 - o) * d).sum(-1); s_ = np.arange(-90, 90.1, .4); P = o + (s0[:, None] + s_)[..., None] * d[:, None]; q = uvh(P); ok = ((q > MIN) & (q < MAX)).all(-1); v, _ = S.val(P); v = np.where(ok, v, 9.); X = np.full((len(d), 3), np.nan)
    for i in range(len(d)):
        j_ = np.nonzero(v[i] < 0)[0]
        if len(j_) and j_[0] > 0: a, b = v[i, j_[0] - 1], v[i, j_[0]]; X[i] = o + (s0[i] + s_[j_[0] - 1] + .4 * a / (a - b)) * d[i]
    return X
JOINT = {1: ("E", 1, 1, [(1940,1310),(1932,1327),(1929,1356),(1934,1384),(1940,1419),(1942,1445),(1952,1484),(1963,1522),(1972,1568),(1989,1591),(2017,1608),(2035,1628),(2052,1659),(2075,1694),(2103,1728),(2132,1763)]), -1: ("E", 1, -1, [(2989,1431),(2969,1451),(2957,1470),(2951,1498),(2948,1529),(2951,1560),(2961,1582),(2981,1597),(2989,1619),(3000,1650),(3016,1676),(3043,1709),(3075,1736),(3102,1756),(3133,1765),(3176,1774),(3215,1779)])}
# contours relus a la main, cote nez (pixels de la photo E)
NEUF = [("E", -1, 1, [(3940,1903.5),(3930,1907),(3920,1910),(3912,1913),(3905,1916.5),(3898,1921),(3890,1927),(3886,1932),(3882,1938),(3877,1945),(3874,1953),(3872.5,1962),(3873,1972),(3874.5,1982),(3877,1992),(3879,2001),(3882,2009),(3886,2016),(3892,2023),(3899,2029),(3905,2032.5),(3915,2036.5),(3923,2040),(3928,2046),(3931,2055),(3932.5,2065),(3936,2085),(3940,2098),(3944,2108),(3948,2116),(3953,2123),(3958,2131),(3963,2138),(3971,2144),(3980,2149),(3992,2152),(4000,2154),(4023,2155)]),
        ("E", -1, -1, [(4262,1875),(4240,1879),(4222,1883),(4205,1888),(4195,1893),(4186,1900),(4180,1908),(4176,1920),(4174,1935),(4174,1950),(4175,1963),(4177,1975),(4182,1982),(4190,1990),(4200,1998),(4210,2005),(4217,2011),(4221,2017),(4223,2030),(4229,2040),(4236,2048),(4241,2055),(4249,2061),(4260,2065),(4275,2067),(4290,2067.5),(4310,2068)]),
        ("E", 1, -1, [(3047,1431),(3016,1423),(2996,1426),(2965,1435),(2934,1455),(2906,1476),(2889,1500),(2880,1529),(2876,1560),(2880,1595),(2889,1622),(2903,1638),(2926,1656),(2940,1674),(2950,1698),(2958,1722),(2969,1743),(2985,1763),(3004,1773),(3028,1776),(3067,1778),(3102,1789),(3141,1799)]),
        ("E", 1, 1, [(2150,1297),(2069,1297),(2012,1300),(1972,1307),(1945,1318),(1920,1333),(1897,1346),(1878,1366),(1868,1390),(1866,1412),(1870,1440),(1880,1465),(1892,1490),(1903,1520),(1911,1560),(1917,1610),(1928,1660),(1944,1700),(1968,1735),(1995,1760),(2030,1777),(2060,1786)])]
def obs():
    L = []
    from contours_N import EXT_, INT_; from affine import resample
    for sx, P in ((1, EXT_), (-1, INT_)): q = resample(np.asarray(P, float), 6)[:, :2]; L.append(("N", -1, sx, q, q, 0))
    for im, k in FV.VUES:
        if im == "N": continue
        O_ = CT["%s%+d" % (im, k)][:, :2]
        for sx in (1, -1): L.append((im, k, sx, O_, corr_px(im, k, O_), 0))
    for im, k, sx, p in NEUF: L.append((im, k, sx, np.array(p, float), corr_px(im, k, np.array(p, float)), 1))
    return L
def noyau(A, B, L): d2 = ((A[:, None] - B[None]) ** 2).sum(-1); r = np.sqrt(3 * d2) / L; return (1 + r) * np.exp(-r)
def zeros():
    """points ou la surface est deja bonne : sieges des platines, bas de la coque (raccord a la bague)"""
    L = []
    for nom, r in (("disc", 10.5), ("cws", 9.0)):
        c, n, _ = PL[nom]; a = unit(np.cross([0, 1, 0], n)); b = np.cross(n, a); L += [c + q * r * (np.cos(t) * a + np.sin(t) * b) for q in (0, .6, 1.) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    c, n, _ = PL["chk"]; a, b = e1, e2; L += [c + q * 13 * (np.cos(t) * a + np.sin(t) * b) for q in (0, .6, 1.) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)]; return np.array(L)
def corrige(f0, passes=4, L=24., s0=3.5, br=1.1, dit=True):
    """f0 : champ sans la cuvette. Le deplacement total G est recalcule a chaque passe (lisse, sans accumuler le bruit des releves)."""
    O_ = [(im, k, sx, nf) + rayons(im, k, sx, p) for im, k, sx, p0, p, nf in obs()]; Z = zeros(); gg = [np.arange(g[0], g[-1] + 3.2, 3.2) for g in (gu, gv, gh)]; GG = np.stack(np.meshgrid(*gg, indexing="ij"), -1).reshape(-1, 3); XG = c0 + GG[:, :1] * e1 + GG[:, 1:2] * e2 + GG[:, 2:3] * n0; fin = np.stack(np.meshgrid(*[(g - q[0]) / 3.2 for g, q in zip((gu, gv, gh), gg)], indexing="ij"), 0); bord = sst((GG[:, 1] + 58) / 10); fe = lambda P: sst((uvh(P)[..., 1] + 58) / 10); G = lambda P: np.zeros(len(P)); f = creuse(f0); al = None
    for it in range(passes + 1):
        S = Surface(f.astype(np.float32)); X, r, w = [], [], []
        for im, k, sx, nf, o, d in O_:
            v, P = plus_pres(S, o, d); m = (np.abs(v) < 8) & (uvh(P)[:, 1] > -54); X.append(P[m]); r.append(v[m]); w.append(np.full(m.sum(), 1.0 if nf else 1.4))
        X, r, w = np.vstack(X), np.concatenate(r), np.concatenate(w)
        if dit: print("passe %d : %d points, rms %.2f mm, median %.2f, 90%% sous %.2f" % (it, len(r), np.sqrt((r ** 2).mean()), np.median(np.abs(r)), np.percentile(np.abs(r), 90)), flush=True)
        if it == passes: break
        C_ = np.vstack([X, Z]); y = np.r_[r + G(X), np.zeros(len(Z))]; K = noyau(C_, C_, L) * s0 ** 2; b0 = np.r_[br * w * 1.6, np.full(len(Z), .3)]; sg = b0.copy()
        for _ in range(5): al = np.linalg.solve(K + np.diag(sg ** 2), y); e = y - K @ al; sg = b0 * np.sqrt(np.maximum(1, np.abs(e) / 1.0))
        G = (lambda C1, a1: lambda P: noyau(P, C1, L) @ a1 * s0 ** 2 * fe(P))(C_, al); g = np.concatenate([noyau(XG[i:i + 6000], C_, L) @ al * s0 ** 2 for i in range(0, len(XG), 6000)]) * bord; f = creuse(f0 - map_coordinates(g.reshape([len(q) for q in gg]), fin, order=3, mode="nearest"))
    return f.astype(np.float32)
XG_v = lambda G: G[:, 1]
def peau(S):
    from scipy.interpolate import RegularGridInterpolator
    tg = np.r_[np.linspace(0, 9.6, 97), np.linspace(9.6, 14, 45)[1:], 15 - np.cos(np.linspace(0, np.pi / 2, 12))[1:]]; ag = np.linspace(0, 2 * np.pi, 96, endpoint=False); P = FV.surf(C, R, ex, tg, ag); w = sst((tg - 9.55) / .5); P = relache(P, S, w, 260); np.savez(V + "travail/grille_tete.npz", P=P, tg=tg, ag=ag)
    Q = np.concatenate([P[:, -3:], P, P[:, :4]], 1); a = np.r_[ag[-3:] - 2 * np.pi, ag, ag[:4] + 2 * np.pi]; k = np.arange(len(tg), dtype=float); ki = np.interp(td, tg, k); I = RegularGridInterpolator((k, a), Q, method="cubic"); D = np.stack(np.meshgrid(ki, ad, indexing="ij"), -1).reshape(-1, 2); Pd = I(D).reshape(len(td), len(ad), 3); base_ = FV.surf(C, R, ex, td, ad); wd = sst((td - 9.55) / .5)[:, None, None]; Pd = np.where(td[:, None, None] <= 9.55, base_, Pd); Pd = Pd + np.minimum(wd * 5, 1) * (S.proj(Pd, 4) - Pd); N = normales(Pd)
    v, g = S.val(Pd); gn = g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-6); N = np.where(td[:, None, None] > 10.0, gn, N); np.savez_compressed(V + "travail/peau_neuve.npz", P=Pd.astype(np.float32), N=N.astype(np.float32), td=td, ad=ad); os.replace(V + "travail/peau_neuve.npz", V + "travail/peau_base.npz"); return np.abs(v[td > 10.2]).max()
import os
if __name__ == "__main__":
    np.set_printoptions(precision=1, suppress=True, linewidth=200); t0 = time.time(); f0, Hg = champ(False); f = corrige(f0.astype(float)); np.savez_compressed(V + "travail/champ_tete.npz", f=f, Hg=Hg); S = Surface(f); print("champ corrige, %.0f s" % (time.time() - t0), flush=True)
    for im, k, sx, p0, p, nf in obs():
        o, d = rayons(im, k, sx, p); r, X = plus_pres(S, o, d); m = np.abs(r) < 12; q = uvh(X); m &= q[..., 1] > -54
        if m.sum(): print("%s%+d corne %+d %s : %d points, rms %.2f, median %.2f, max %.1f" % (im, k, sx, "relu" if nf else "", m.sum(), np.sqrt((r[m] ** 2).mean()), np.median(r[m]), np.abs(r[m]).max()))
    if "peau" in sys.argv: print("grille : ecart max %.2f mm, %.0f s" % (peau(S), time.time() - t0))
