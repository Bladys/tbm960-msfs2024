# -*- coding: utf-8 -*-
"""mes_tige.py : silhouette de la tige sur les vues redressees, comparee aux bords releves"""
import json, math, numpy as np, mobiles as MO
from cotes import *
C = json.load(open("../brouillon/cams.json")); TH = dict(Bpom=-11.65, Epom=16.45, J=15., V=15.75, Z=16.06, D=15.8)
def pj(n, P):
    c = C[n]; d = np.asarray(P, float) - c["o"]; x, y, z = (d @ np.array(c[k]) for k in "xyz"); return np.c_[c["cx"] + c["f"] * x / z, c["cy"] + c["f"] * y / z]
def H(P, th): return app(m_levier(th), np.asarray(P, float))
def silh(n, P, ys, th=None):
    q = pj(n, H(P, TH[n] if th is None else th)); o = []
    for y in ys:
        k = np.abs(q[:, 1] - y) < 2.5; o.append((y, round(float(q[k, 0].min()), 1), round(float(q[k, 0].max()), 1)) if k.any() else (y, None, None))
    return o
def tige_dense(demi, tc, larg, pente=.052, r0=RA - 2, r1=RA + 45):
    a = np.linspace(-np.pi / 2, np.pi / 2, 60); d = demi - larg; s = np.r_[np.c_[larg * np.sin(a[::-1]), d + larg * np.cos(a)], np.c_[-larg * np.sin(a[::-1]), -d - larg * np.cos(a)]]; R = np.linspace(r0, r1, 160); return np.concatenate([np.stack([s[:, 0], np.full(len(s), r), s[:, 1] + tc - pente * (r - RA)], 1) for r in R])
if __name__ == "__main__":
    print("RA", RA, "actuel", MO.TC, MO.DEMI, MO.LARG, [round(float(x), 1) for x in m_levier(0)[:3, 3]])
    ys = [381, 420, 460, 500, 540, 580, 620, 650]; ph_ar = lambda y: 537 + (y - 381) * (449 - 537) / (651 - 381); ph_av = lambda y: 248.5 + (y - 281) * (193.4 - 248.5) / (522 - 281)
    for nom, a in (("actuel", (MO.DEMI, MO.TC, MO.LARG)), ("recul -2", (MO.DEMI, MO.TC - 2, MO.LARG)), ("demi -1.8", (MO.DEMI - 1.8, MO.TC - 1.8, MO.LARG))):
        print(nom, [(y, x1, "photo %.0f" % ph_ar(y)) for y, x0, x1 in silh("Epom", tige_dense(*a), ys)])
        print("   avant", [(y, x0, "photo %.0f" % ph_av(y)) for y, x0, x1 in silh("Epom", tige_dense(*a), [290, 340, 400, 460, 500, 520])])
