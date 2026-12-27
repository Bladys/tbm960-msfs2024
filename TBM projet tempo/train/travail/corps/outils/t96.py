# -*- coding: utf-8 -*-
"""Faisceau a sept photos avec les symetries sures : dessous de la jupe dans un seul plan Y, coins du pave de niveau et symetriques, boulons d'arret de meme hauteur. Ecrit ref/sept_sym.json."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, cale_fonderie as C, pose960 as O, t93 as T
from scipy.optimize import least_squares
np.set_printoptions(precision=2, suppress=True)
def res(x, det=False, sy=1.0):
    r = T.res(x, det)
    if det: return r
    (f, cams, pts, ray), c, pv = T.lit(x); e = []; g = lambda a, i: pts[a][i]
    m = np.mean([g(n, 1) for n in ("CLO", "CLI", "CRO", "CRI")]); e += [(g(n, 1) - m) / .03 for n in ("CLO", "CLI", "CRO", "CRI")]; e += [(pv["hg"][1] - pv["hd"][1]) / .03, (pv["bg"][1] - pv["bd"][1]) / .03, (pv["hg"][0] + pv["hd"][0]) / .06, (pv["bg"][0] + pv["bd"][0]) / .06]
    e += [(g("BLF", 1) - g("BRF", 1)) / .06, (g("BLF", 0) + g("BRF", 0)) / .10]; return np.r_[r, np.array(e) * sy]
if __name__ == "__main__":
    P0 = dict(C.P); x7 = np.array(json.load(open(O.TR + "/travail/corps/ref/cam_aopa_corps.json"))["x"])
    for nom, L in (("sym", {}), ("sym_libre", {"LE": (.4, 9, 9), "RE": (.4, 9, 9)})):
        for n, s in L.items(): C.P[n] = (P0[n][0], s)
        x0 = np.r_[C.depart(), x7, np.array(list(T.PV0.values())).ravel()]; s = least_squares(res, x0, loss="soft_l1", x_scale="jac", max_nfev=600); (f, cams, pts, ray), c, pv = T.lit(s.x); C.P.update(P0)
        print("==", nom, "cout %.1f" % s.cost, "f %.0f / %.0f" % (f, c[6]), "camera 960", c[3:6], "tourillon", (pts["LE"] + pts["RE"])[1:] / 2, "axe", (pts["OD"] + pts["OG"])[1:] / 2, "nervure", pts["N1D"][1:], pts["N2D"][1:], "jupe", pts["CLO"], pts["CRO"], "boulons", pts["BLF"], pts["BRF"], pts["BLR"], pts["BRR"]); print("   pave", {n: p.tolist() for n, p in pv.items()})
        for k in C.PH: print("  ", k, "C", cams[k][1], {n: tuple(np.round(C.proj(f, cams[k], pts[n])[0] - (u, v), 1).tolist()) for kk, n, u, v, s_ in C.OBS if kk == k})
        print("   ", {n: np.round(np.atleast_1d(e), 1).tolist() for n, e in T.res(s.x, True).items()})
        json.dump(dict(f=f, cams={k: dict(R=cams[k][0].tolist(), C=cams[k][1].tolist()) for k in C.PH}, aopa=c.tolist(), pts={n: pts[n].tolist() for n in C.PN}), open(O.TR + "/travail/corps/ref/sept_%s.json" % nom, "w"))
