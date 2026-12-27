# -*- coding: utf-8 -*-
"""intersection directe : chaque point de bord releve est ramene dans le plan w du bord (largeurs fixees) -> (u, v), pour chaque photo"""
import numpy as np, calage as C, calage2 as D
q = np.load("calage.npy"); G, w, c, ph, pd = C.decode(q)
def rayon(v, pt):
    """origine et direction du rayon dans le repere local"""
    if v == "n2":
        R = C.rx("z", c[5]) @ C.rx("x", c[4]) @ C.rx("y", c[3]); d = np.array([(pt[0] - 1920) / c[6], (pt[1] - 2880) / c[6], 1.]) @ R; return c[:3], d
    vv = "ho_escalier" if v == "ho" else "dh_escalier"; Q = C.PH["vues"][vv]; K = C.PH["cameras"][Q["photo"]]; k = 1200 / Q["w"]; X = np.array([(pt[0] / k + Q["x0"] - K["w"] / 2) / K["f"], (pt[1] / k + Q["y0"] - K["h"] / 2) / K["f"], 1.]) @ np.array(K["R"])
    R, o = C.pose(ph if v == "ho" else pd); return (np.array(K["pos"]) - o) @ R, X @ R
def plan_w(v, pt, w_): o, d = rayon(v, pt); t = (-w_ - o[2]) / d[2]; return (o + t * d)[:2]
if __name__ == "__main__":
    for Wo, Wi in ((8.04, 7.10),):
        for v, O in (("n2", D.n2), ("ho", D.ho), ("dh", D.dh)):
            for k, L in O.items():
                W_ = (1 if k[:2] == "AR" else -1) * (Wo if k[2] == "E" else Wi); print(v, k, " ".join("(%.2f %.2f)" % tuple(plan_w(v, p, W_)) for p in L))
