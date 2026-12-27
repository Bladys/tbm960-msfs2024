import json
from fit_pommeau import *
from fit_pommeau import _s, _p
v = np.array(json.load(open(ICI + "pommeau.json"))); p = v[:35]; TH = dict(E=v[35], D=v[36], B=v[37], V=v[38], Z=v[39])
ns, nph = 97, 144; s_ = .5 - .5 * np.cos(np.linspace(0, np.pi, ns)); ph_ = np.linspace(0, 2 * np.pi, nph + 1); SG, PG = np.meshgrid(s_, ph_, indexing="ij"); XG = surface(p, SG.ravel(), PG.ravel()).reshape(ns, nph + 1, 3)
def perce(n, uv):
    """points de la surface vus aux pixels uv : (x,t,r), s, ph(deg), normale"""
    M = H(XG, TH[n]); o, d = (rayon(n, uv) if n in "EBD" else cales.rayon2(n, uv)); a = M[:-1, :-1].reshape(-1, 3); b = M[1:, :-1].reshape(-1, 3); c = M[1:, 1:].reshape(-1, 3); e = M[:-1, 1:].reshape(-1, 3); si = np.repeat(np.arange(ns - 1), nph); pi_ = np.tile(np.arange(nph), ns - 1); R = []
    for dd in d:
        best = None
        for (A, B_, C), k in (((a, b, c), 0), ((a, c, e), 1)):
            e1, e2 = B_ - A, C - A; pv = np.cross(dd, e2); det = (e1 * pv).sum(1); ok = np.abs(det) > 1e-14; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); tv = o - A; u = (tv * pv).sum(1) * inv; qv = np.cross(tv, e1); w = (qv @ dd) * inv; t = (e2 * qv).sum(1) * inv; m = ok & (u >= -1e-9) & (w >= -1e-9) & (u + w <= 1 + 1e-9) & (t > 1)
            if m.any():
                i = np.where(m)[0][t[m].argmin()]
                if best is None or t[i] < best[0]:
                    ss, pp = s_[si[i]], ph_[pi_[i]]; ds, dp = s_[si[i] + 1] - ss, ph_[1]; sv = ss + ds * (u[i] + w[i] if k == 0 else u[i]); pv_ = pp + dp * (w[i] if k == 0 else u[i] + w[i]); best = (t[i], sv, pv_)
        if best is None: R.append([np.nan] * 8); continue
        P = surface(p, np.array([best[1]]), np.array([best[2]]))[0]; h = 1e-3; ns_ = np.cross(surface(p, np.array([best[1] + h]), np.array([best[2]]))[0] - P, surface(p, np.array([best[1]]), np.array([best[2] + h]))[0] - P); ns_ /= np.linalg.norm(ns_); R.append([*P, best[1], np.degrees(best[2]), *ns_])
    return np.array(R)
if __name__ == "__main__":
    fB = lambda L: np.array(L, float) / 1.5 + (2430, 1040); fD = lambda L: np.array(L, float) / 3.6 + (2300, 2360); fE = lambda L: np.array(L, float) / 4 + (3690, 2540)
    gB = [(452,885),(440,820),(432,720),(425,620),(405,530),(370,450),(320,350),(280,250),(275,190),(300,130),(340,95),(400,75),(500,62),(650,58)]; dB = [(850,60),(1000,64),(1100,72),(1200,92),(1270,120),(1310,155),(1318,200),(1300,250),(1240,350),(1170,450),(1120,530),(1090,610),(1075,700),(1065,800),(1060,900)]
    gD = [(628,780),(625,700),(620,620),(590,520),(555,420),(530,330),(525,260),(545,210),(600,180),(700,170)]; dD = [(800,165),(950,175),(1040,190),(1085,220),(1105,270),(1100,340),(1080,420),(1040,520),(1010,620),(1000,700),(1000,788)]
    gE = [(550,95),(650,185),(750,270),(850,350),(950,425),(1050,500),(1150,585),(1220,670),(1255,750),(1245,850),(1210,925),(1150,980)]
    for n, L in (("couture B gauche", ("B", fB(gB))), ("couture B droite", ("B", fB(dB))), ("couture D gauche", ("D", fD(gD))), ("couture D droite", ("D", fD(dD))), ("couture E", ("E", fE(gE))), ("TO/GA bouton E", ("E", [(3770.5, 2672)])), ("bague TO/GA E", ("E", fE([(205, 520), (470, 560), (330, 340), (340, 705)])))):
        r = perce(*L); print(n); print("   x %s\n   t %s\n   r %s\n   s %s\n   ph %s" % tuple(r[:, i].round(2 if i == 3 else 1).tolist() for i in range(5))); 
        if "bouton" in n: print("   normale (x,t,r)", r[0, 5:].round(3))
