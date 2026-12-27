# -*- coding: utf-8 -*-
"""Formule de pale recalee (voir refit.py)."""
import numpy as np
kt = 1.68781; R = 7.583 / 2; A = np.pi * R * R
def pale(p, V, n, be, rh, c, forme="", delta=1.5, pente=3.1, rat=.659):
    r = p[0] * rat * R; U = n * np.pi / 30 * r; W2 = U * U + V * V; ph = np.arctan2(V, U); al = np.radians(be + delta + p[5]) - ph
    st = 1 / (1 + np.abs(c["ks"] * al) ** c["pw"]); cl0 = pente * np.sin(al) * np.cos(al); cl = cl0 * st
    ci = cl * cl / (np.pi * c["AR"] * .5) * (c["e"] / .5) ** p[6]
    if "0" in forme: ci = cl0 * cl0 * (st if "s" in forme else 1) / (np.pi * c["AR"] * .5) * (c["e"] / .5) ** p[6]
    cd = p[2] * c["cd0"] + p[3] * ci + p[4] * np.sin(al) ** 2 * (1 - st); q = .5 * rh * W2 * c["pales"] * R * R / c["AR"] * p[1]
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * c["thr"], q * r * (cl * np.sin(ph) + cd * np.cos(ph)), np.degrees(al)
