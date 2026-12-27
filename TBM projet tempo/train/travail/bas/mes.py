# -*- coding: utf-8 -*-
"""Mesures sur les photos calees : projection de points T vers l'image, et retour image -> plan du repere T (piece dans son etat statique)."""
import sys, json, os
sys.dont_write_bytecode = True
TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train"
sys.path.insert(0, TR + "/src")
import numpy as np
import cotes_train as K
CAMS = json.load(open(TR + "/cameras.json")); VUES = json.load(open(TR + "/vues.json"))
_M = {}


def mat(photo, groupe):
    c = CAMS[photo]; k = photo
    if k not in _M: _M[k] = K.etat(1.0, c.get("compression", 0.), c.get("braquage", 0.), 0.)
    return _M[k][groupe]


def proj(vue, P, groupe="TOURNANT"):
    """points T (n,3) -> pixels de la vue (1172 x 938)"""
    q = VUES[vue]; c = CAMS[q["photo"]]; M = mat(q["photo"], groupe) @ K.T2H; P = np.atleast_2d(np.asarray(P, float)); H = P @ M[:3, :3].T + M[:3, 3]; X = H @ np.array(c["R"]).T + np.array(c["t"])
    u = c["c"][0] + c["f"] * X[:, 0] / X[:, 2]; v = c["c"][1] + c["f"] * X[:, 1] / X[:, 2]; s = 1172 / q["w"]; return np.stack([(u - q["x0"]) * s, (v - q["y0"]) * s], 1)


def rayon(vue, px, groupe="TOURNANT"):
    q = VUES[vue]; c = CAMS[q["photo"]]; s = 1172 / q["w"]; u, v = px[0] / s + q["x0"], px[1] / s + q["y0"]; R, t = np.array(c["R"]), np.array(c["t"]); d = R.T @ np.array([(u - c["c"][0]) / c["f"], (v - c["c"][1]) / c["f"], 1.0]); o = -R.T @ t
    I = np.linalg.inv(mat(q["photo"], groupe) @ K.T2H); return I[:3, :3] @ o + I[:3, 3], I[:3, :3] @ d


def plan(vue, px, axe, val, groupe="TOURNANT"):
    """intersection du rayon avec le plan axe = val (axe : 0 X, 1 Y, 2 Z) du repere T statique du groupe ; axe peut aussi etre (point, normale)."""
    o, d = rayon(vue, px, groupe)
    if isinstance(axe, (tuple, list)):
        p, n = np.asarray(axe[0], float), np.asarray(axe[1], float); k = ((p - o) @ n) / (d @ n)
    else: k = (val - o[axe]) / d[axe]
    return o + k * d


def cam(vue, groupe="TOURNANT"): return rayon(vue, (586, 469), groupe)[0]


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for v in ("6prd11", "q49cpv", "ia07gt", "lksn93", "ydy4d3", "gar_bas"):
        print(v, "camera dans T", cam(v))
        for n, p, g in (("pivot haut", K.COMPAS_HAUT_T, "COMPAS_HAUT"), ("genou", K.COMPAS_GENOU_T, "COMPAS_HAUT"), ("genou", K.COMPAS_GENOU_T, "COMPAS_BAS"), ("pivot bas", K.COMPAS_BAS_T, "COULISSANT"), ("essieu", K.AXE, "COULISSANT")):
            print("   ", n, p, proj(v, [p], g)[0])
