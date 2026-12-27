# -*- coding: utf-8 -*-
"""Pixels releves sur les photos -> points de la peau calee (t, angle, position mm locale). Ecusson -> plan du logo."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
import forme_volant as FV
from forme_volant import *
j = json.load(open(V + "travail/forme_volant.json")); C, R, ex = (np.array(j[k]) for k in ("C", "R", "ex")); X8 = np.array(j["x"])[8 * K:].reshape(-1, 3)
tt = np.r_[np.linspace(0, TF - 1, 561), TF - np.cos(np.linspace(0, np.pi / 2, 61))[1:]]; th = np.linspace(0, 2 * np.pi, 361)[:-1]; M = FV.surf(C, R, ex, tt, th)
CEN = None
def vue(im, k, sx):
    """projection 2D, profondeur et orientation de chaque point de la peau"""
    X = en_H(M * [sx * (k if im != "N" else 1), 1, 1], im, k).reshape(M.shape); q = pH2(im, X.reshape(-1, 3)).reshape(M.shape[0], M.shape[1], 2); du = np.roll(X, -1, 1) - np.roll(X, 1, 1); dv = np.gradient(X, axis=0); n = np.cross(du, dv); ce = X.mean(1, keepdims=True); s = np.sign((n * (X - ce)).sum(-1).mean()); n *= s; vu = (n * (CAMS[im] - X)).sum(-1) > 0; d = np.linalg.norm(X - CAMS[im], axis=-1); return q, vu, d
_c = {}
def rel(im, k, sx, px, corr=True):
    """pour chaque pixel : (t, angle deg, x, y, a) du point visible le plus proche ; ecart en px"""
    if (im, k, sx) not in _c: _c[im, k, sx] = vue(im, k, sx)
    q, vu, d = _c[im, k, sx]; out = []
    v = [i for i, (a, b) in enumerate(VUES) if (a, b) == (im, k)][0]; O_ = CT.get("%s%+d" % (im, k)); g = X8[v] if v < len(X8) else np.zeros(3)
    for p in np.atleast_2d(np.asarray(px, float)):
        if corr and O_ is not None and im != "N": c = O_[:, :2].mean(0); p = c + (p - c) * (1 + g[2] * .01) + g[:2]
        e = np.linalg.norm(q - p, axis=-1); e = np.where(vu, e, 1e9); m = e.min(); ok = e < max(m + .6, 1.2); i = np.where(ok, d, 1e9); a = np.unravel_index(i.argmin(), i.shape); out.append((tt[a[0]], np.degrees(th[a[1]]), *M[a], e[a]))
    return np.array(out)
def plan_logo():
    P = np.array([F["points"][n] for n in ("B1", "M1", "M2", "M3", "M4", "T1", "T2", "T3", "T4", "T5")]) * 25.4; c = P.mean(0); u, s, vt = np.linalg.svd(P - c); n = vt[2] * (-1 if vt[2][2] > 0 else 1); return c, n, s
def rayon(im, px, k=-1):
    """pixels d'une vue libre (N ou V) -> direction dans le repere local"""
    cam = np.array(F["cam" + im]); w, h = (1151, 647) if im == "N" else (1146, 644); u = (np.atleast_2d(px) - [w / 2, h / 2]) / (cam[6] * 1000); x = u.copy()
    for _ in range(20): x = u / (1 + cam[7] * (x ** 2).sum(1))[:, None]
    Rm = Rot.from_rotvec(cam[:3]).as_matrix(); o = -Rm.T @ cam[3:6]; d = np.c_[x, np.ones(len(x))] @ Rm; return o, d / np.linalg.norm(d, axis=1)[:, None]
def sur_plan(im, px, c, n): o, d = rayon(im, px); t = ((c - o) @ n) / (d @ n); return o + t[:, None] * d
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=170)
    L = {"bague haut E g ext": ("E", 1, 1, [(2104,1807),(2139,1771),(2196,1734),(2253,1717),(2303,1716),(2346,1723),(2374,1734)]), "bague bas E g ext": ("E", 1, 1, [(2114,1884),(2146,1850),(2196,1816),(2253,1791),(2303,1782),(2346,1786),(2389,1803)]),
         "bague haut D d ext": ("D", -1, 1, [(3672,2087),(3690,2083),(3715,2081),(3740,2081),(3758,2082)]), "bague bas D d ext": ("D", -1, 1, [(3662,2116),(3678,2110),(3703,2107),(3728,2105),(3764,2108)]),
         "bague haut A d ext": ("A", -1, 1, [(4694,2144),(4731,2145),(4776,2146),(4845,2149)]), "bague bas A d ext": ("A", -1, 1, [(4697,2179),(4776,2180),(4847,2182)]), "bague haut A d int": ("A", -1, -1, [(3697,2098),(3762,2100),(3828,2105)]), "bague bas A d int": ("A", -1, -1, [(3694,2133),(3762,2135),(3826,2140)]),
         "cuir/corps D g ext": ("D", 1, 1, [(1425,2240),(1410,2257),(1400,2270),(1395,2287),(1394,2307),(1399,2332)]), "cuir/corps E g int": ("E", 1, -1, [(3206,2189),(3228,2214),(3247,2248),(3256,2281),(3253,2320),(3242,2348),(3236,2367)]), "cuir/corps A d ext": ("A", -1, 1, [(4566,2343),(4576,2365),(4582,2394),(4584,2420),(4582,2446),(4581,2468),(4589,2484)]),
         "couture D d ext": ("D", -1, 1, [(3742,2109)]), "couture A d int": ("A", -1, -1, [(3758,2144)]), "pince int E g": ("E", 1, -1, [(3367,2164),(3411,2198)]), "pince A d ext": ("A", -1, 1, [(4689,2397),(4721,2438),(4760,2460)]), "pince D g int": ("D", 1, -1, [(1932,2275),(1952,2311)]),
         "joint coque E g ext": ("E", 1, 1, [(1940,1310),(1932,1327),(1929,1356),(1934,1384),(1940,1419),(1942,1445),(1963,1522),(1972,1568),(1989,1591),(2017,1608),(2035,1628),(2052,1659),(2075,1694),(2103,1728),(2132,1763)]),
         "joint coque E g int": ("E", 1, -1, [(2989,1429),(2969,1451),(2957,1470),(2951,1498),(2948,1529),(2951,1560),(2961,1582),(2981,1597),(2989,1619),(3000,1650),(3016,1676),(3043,1709),(3075,1736),(3102,1756),(3133,1765),(3176,1774),(3215,1777)]), "gachette E d int": ("E", -1, -1, [(3933,2070),(3920,2078),(3918,2092),(3924,2105),(3932,2112)]), "etiquette E d ext": ("E", -1, 1, [(4222,1958),(4230,1980)]), "COM2 E g int": ("E", 1, -1, [(2920,1555),(2945,1555),(2920,1610),(2945,1610)])}
    out = {}
    for n, (im, k, sx, p) in L.items(): r = rel(im, k, sx, p); out[n] = r.tolist(); print(n); print("   t", r[:, 0].round(2), "\n   angle", r[:, 1].round(0), "\n   x", r[:, 2].round(1), "y", r[:, 3].round(1), "a", r[:, 4].round(1), "ecart px", r[:, 5].max().round(1))
    c, n, s = plan_logo(); print("logo centre", c, "normale", n, "bascule %.1f deg" % np.degrees(np.arctan2(n[1], -n[2])), "ecart plan mm", s[2] / 3)
    RN = [(407,524),(409,512),(413,504),(420,497),(440,488),(460,482),(480,477.5),(510,474),(550,473),(600,475),(640,482),(670,491),(684,501),(691,514),(692,525),(686,540),(676,556),(660,570),(640,582),(610,591),(580,597),(550,599.5),(520,599),(490,594),(465,587),(445,578),(430,565),(418,547),(410,534)]
    GN = [(416.5,522),(418,512),(424,506),(440,499.5),(460,492),(490,485),(520,482),(552,481),(590,482),(630,488),(655,495),(673,504),(682,515),(683.5,525),(679,540),(669,554),(654,567),(635,577),(610,585),(580,590),(552,592),(520,590.5),(490,585),(462,579),(445,570),(432,558),(422,540)]
    for nom, q in (("rebord", RN), ("rainure", GN)):
        X = sur_plan("N", q, c, n); e2 = np.cross(n, [1, 0, 0]); e2 *= np.sign(e2[1]); e2 /= np.linalg.norm(e2); uv = np.c_[(X - c)[:, 0], (X - c) @ e2]; print(nom, "largeur %.1f hauteur %.1f centre %s" % (np.ptp(uv[:, 0]), np.ptp(uv[:, 1]), ((uv.max(0) + uv.min(0)) / 2).round(2))); print(uv.round(1).tolist()); out[nom] = uv.tolist()
    out["logo_c"], out["logo_n"] = c.tolist(), n.tolist(); json.dump(out, open(V + "travail/lignes.json", "w"))
    # la nappe se croise-t-elle ? signe des normales
    du = np.roll(M, -1, 1) - np.roll(M, 1, 1); dv = np.gradient(M, axis=0); nn = np.cross(du, dv); s = (nn * (M - M.mean(1, keepdims=True))).sum(-1); s *= np.sign(np.median(s)); b = s <= 0; print("points retournes", b.sum(), "sur", b.size, "t", np.unique(tt[np.nonzero(b)[0]].round(1)), "angles", np.unique(np.degrees(th[np.nonzero(b)[1]]).round(-1)))
