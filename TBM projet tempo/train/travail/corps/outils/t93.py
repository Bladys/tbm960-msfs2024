# -*- coding: utf-8 -*-
"""Faisceau a sept photos : les six de la fonderie + la face du 960, qui partagent axe chrome, trous de nervure et les quatre coins du pave a numeros. Tourillons libres ou tenus a la cote K."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, cale_fonderie as C, pose960 as O
from t91 import vers_photo
from t71 import brut
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
np.set_printoptions(precision=2, suppress=True); z, f1 = "28kemb:0,25.2,1.9:2.2", "F:0,24.9,1.9:760:-90"; N0 = len(C.depart())
PAV = {"hg": ((300, 430), (240, 457)), "hd": ((722, 418), (700, 540)), "bg": ((312, 668), (200, 740)), "bd": ((722, 662), (640, 880))}; PA = {n: np.array(vers_photo(z, *a)) for n, (a, b) in PAV.items()}; PF = {n: np.array(brut(f1, *b)) for n, (a, b) in PAV.items()}; PV0 = dict(hg=(-.72, 25.1, 1.76), hd=(.72, 25.1, 1.76), bg=(-.72, 24.1, 1.76), bd=(.72, 24.1, 1.76))
def lit(x): return C.lit(x[:N0]), x[N0:N0 + 7], dict(zip(PV0, x[N0 + 7:].reshape(4, 3)))
def res(x, det=False, bas=1.0, pav=1.0):
    (f, cams, pts, ray), c, pv = lit(x); r, D = list(C.res(x[:N0])), {}
    F3 = O.F3
    for n, (p, m, s) in O.BAS.items():
        if n in ("PHc", "VSd", "VSg"): continue
        e = O.proj(c, p)[0] - m; r += list(e / (s * 3) * bas); D[n] = e
    for n, q in (("N1", "N1D"), ("N2", "N2D")): e = O.proj(c, pts[q] - [.03, 0, 0])[0] - np.array(O.BOU[n]); r += list(e / 4); D[n] = e
    for u, vv in O.AXE:
        a, b = O.proj(c, [pts["OD"], pts["OG"]]); e = a[1] + (u - a[0]) * (b[1] - a[1]) / (b[0] - a[0]) - vv; r.append(e / 4); D["axe %.0f" % u] = e
    for n in PV0:
        e = O.proj(c, pv[n])[0] - PA[n]; r += list(e / 5 * pav); D["960 " + n] = e; e = C.proj(f, cams["F"], pv[n])[0] - PF[n]; r += list(e / 2.5 * pav); D["F " + n] = e; r.append((np.hypot(pv[n][0], pv[n][2]) - 1.90) / .04)
    r.append((c[6] - 4352) / 6000); return D if det else np.array(r)
if __name__ == "__main__":
    P0 = dict(C.P); x7 = np.array(json.load(open(O.TR + "/travail/corps/ref/cam_aopa_corps.json"))["x"])
    for nom, L, kw in (("tourillons a K", {}, {}), ("tourillons libres", {"LE": (.4, 9, 9), "RE": (.4, 9, 9)}, {}), ("libres, sans le bas", {"LE": (.4, 9, 9), "RE": (.4, 9, 9)}, dict(bas=0)), ("tout libre sauf N1/N2", {"LE": (.4, 9, 9), "RE": (.4, 9, 9), "OD": (.1, 9, 9), "OG": (.1, 9, 9)}, {}), ("K, pave non partage", {}, dict(pav=0))):
        for n, s in L.items(): C.P[n] = (P0[n][0], s)
        x0 = np.r_[C.depart(), x7, np.array(list(PV0.values())).ravel()]; s = least_squares(res, x0, loss="soft_l1", x_scale="jac", max_nfev=400, kwargs=kw); (f, cams, pts, ray), c, pv = lit(s.x); C.P.update(P0)
        print("== %-24s cout %.1f f %.0f / f960 %.0f camera %s" % (nom, s.cost, f, c[6], np.round(c[3:6], 2)), "tourillon", (pts["LE"] + pts["RE"])[1:] / 2, "axe", (pts["OD"] + pts["OG"])[1:] / 2, "N1", pts["N1D"][1:], "N2", pts["N2D"][1:])
        print("   pave", {n: np.round(p, 2).tolist() for n, p in pv.items()}); print("   ", {n: np.round(np.atleast_1d(e), 1).tolist() for n, e in res(s.x, True, **kw).items()})
        json.dump(dict(f=f, cams={k: dict(R=cams[k][0].tolist(), C=cams[k][1].tolist()) for k in C.PH}, aopa=c.tolist(), pts={n: pts[n].tolist() for n in C.PN}), open(O.TR + "/travail/corps/ref/sept_%s.json" % nom.replace(" ", "_").replace(",", "").replace("/", "-"), "w"))
