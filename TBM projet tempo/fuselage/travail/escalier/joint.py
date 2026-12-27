# -*- coding: utf-8 -*-
"""marchepied : ajustement commun du 960 releve (F-HAHF, photo 651) et deplie (N960DH), cameras calees dans H. Repere du montant haut : X dehors (etat releve), Y vers P2 ; profil bas donne par rapport a P1, meme repere, etat releve."""
import json, sys, numpy as np
from scipy.optimize import least_squares
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
C = json.load(open(W + "/fuselage/src/photos_fus.json", encoding="utf8"))["cameras"]
def pj(ph, x, y, a):
    c = C[ph]; Y = np.array(c["R"]) @ (np.array([x, y, a]) - np.array(c["pos"])); u, v = Y[0]/Y[2], Y[1]/Y[2]; k = 1 + c["k1"]*(u*u + v*v); return np.array([c["w"]/2 + c["f"]*u*k, c["h"]/2 + c["f"]*v*k])
rot = lambda t: np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
# releves : (ligne, y px, x px)
ST = dict(HGg=[(1190,1533.5),(1210,1532.3),(1220,1532),(1230,1531.5),(1240,1531),(1250,1530.5),(1260,1530.3)], HGd=[(1190,1538),(1210,1536.7),(1220,1536.3),(1230,1536),(1240,1535.5),(1250,1535),(1260,1534.5)],
          HDg=[(1190,1566),(1210,1565.5),(1220,1565),(1230,1564.7),(1240,1564.3),(1250,1563.7),(1260,1563)], HDd=[(1190,1570.3),(1210,1569),(1220,1569.3),(1230,1569),(1240,1568.5),(1250,1568),(1260,1567.3)],
          BGd=[(1210,1530.3),(1220,1530),(1230,1529.7)], BDd=[(1210,1574),(1220,1573.7),(1230,1573),(1240,1572),(1250,1570.7),(1257,1569.3)])
DE = dict(HGg=[(1430,1704.5),(1440,1703.5),(1450,1702),(1460,1701),(1470,1700),(1480,1699),(1490,1698.5)], HGd=[(1430,1709),(1440,1708),(1450,1706.5),(1460,1705.5),(1470,1704),(1480,1702.5),(1490,1701.5)],
          HDg=[(1430,1737.5),(1440,1736.3),(1450,1734.5),(1460,1733),(1470,1731.5),(1480,1730.7)], HDd=[(1430,1742),(1440,1740.7),(1450,1739.5),(1460,1737.8),(1470,1736),(1480,1735)],
          BDg=[(1504,1735.7),(1510,1737.8),(1515,1739.2),(1520,1740.5),(1530,1741.3),(1540,1742.5),(1550,1743.5),(1560,1744.8)], BDd=[(1504,1740.7),(1510,1742.5),(1515,1744),(1520,1745)],
          BGg=[(1520,1699.5),(1530,1700.5),(1540,1702),(1550,1704),(1560,1706.5)], BGd=[(1510,1701),(1520,1703.5),(1530,1705),(1540,1707),(1550,1708.5),(1560,1710.5)])
NOMS = ["aM","E1","E2","xs","ys","ls","xd","yd","ld","p","q","c2","b2","b3","bend","L3","h","R","xo"]
X0 = np.array([-121.2, 4.13, 5.35, 21.5, 0., -8.5, 24.2, -20.7, 12.5, .61, -1.51, 1.06, 2.4, 17., 4.9, 5.2, .75, 40., .5])
SIG = np.array([1., .15, .15, 2., .3, 6, 2., .5, 6, .04, .04, .15, 3, 3, .35, .5, .06, 15, .08])
e1, e2 = .555, .5
def profil(d):                                                    # face interieure du montant bas (rel P1, etat releve) et face exterieure
    s = lambda t: np.array([-np.sin(np.radians(t)), -np.cos(np.radians(t))]); n = lambda t: np.array([np.cos(np.radians(t)), -np.sin(np.radians(t))])
    A = np.array([-d["c2"], -1.2]); B = A + s(d["b2"]) * (d["bend"] - 1.2) / np.cos(np.radians(d["b2"])); Cc = B + s(d["b3"]) * d["L3"]; m = n((d["b2"]+d["b3"])/2) / np.cos(np.radians((d["b3"]-d["b2"])/2))
    return np.array([A, B, Cc]), np.array([A + n(d["b2"])*d["h"], B + m*d["h"], Cc + n(d["b3"])*d["h"]])
def cadre(d, dep):                                                # repere du montant haut -> H : (R, origine)
    return (rot(np.radians(180 - d["ld"])), np.array([d["xd"], d["yd"]])) if dep else (rot(np.radians(d["ls"])), np.array([d["xs"], d["ys"]]))
def ecart(ph, P, a, obs):                                          # polyligne P (H, x y) dans le plan a : ecart horizontal en pixels
    U = np.array([pj(ph, *q, a) for q in P]); o = np.argsort(U[:,1]); U = U[o]; r = []
    for y, x in obs:
        i = min(max(np.searchsorted(U[:,1], y) - 1, 0), len(U) - 2); t = (y - U[i,1])/(U[i+1,1]-U[i,1]); r.append(U[i,0] + t*(U[i+1,0]-U[i,0]) - x)
    return np.array(r)
def lignes(d):
    out = {}; p1 = np.array([d["p"], d["q"]]); I, X = profil(d)
    R, o = cadre(d, False); H = lambda Q: np.array([R @ np.asarray(q) + o for q in Q]); face = H([(d["xo"], -1.8), (d["xo"], -10.)]); low = H([p1 + q for q in X])
    for n, P, a in (("HGg", face, d["E1"]/2+e1/2), ("HGd", face, d["E1"]/2-e1/2), ("HDg", face, -d["E1"]/2+e1/2), ("HDd", face, -d["E1"]/2-e1/2), ("BGd", low, d["E2"]/2-e2/2), ("BDd", low, -d["E2"]/2-e2/2)): out["s"+n] = ecart("fhahf651", P, d["aM"]+a, ST[n])
    R, o = cadre(d, True); face = H([(-.37, .2), (-.37, -9.5)]) if False else np.array([R @ np.array(q) + o for q in [(-.37, .2), (-.37, -9.5)]])
    Rb = rot(np.radians(d["R"])); P1 = R @ p1 + o; low = np.array([Rb @ q + P1 for q in X])
    for n, P, a in (("HGg", face, d["E1"]/2+e1/2), ("HGd", face, d["E1"]/2-e1/2), ("HDg", face, -d["E1"]/2+e1/2), ("HDd", face, -d["E1"]/2-e1/2), ("BGg", low, d["E2"]/2+e2/2), ("BGd", low, d["E2"]/2-e2/2), ("BDg", low, -d["E2"]/2+e2/2), ("BDd", low, -d["E2"]/2-e2/2)): out["d"+n] = ecart("n960dh", P, d["aM"]+a, DE[n])
    # points : axes P2, P1, barre, barreau
    Rs, os_ = cadre(d, False); u = pj("fhahf651", *os_, d["aM"]+2.92); v = pj("fhahf651", *os_, d["aM"]-2.92); w = pj("fhahf651", *(Rs @ p1 + os_), d["aM"]+2.9); w2 = pj("fhahf651", *(Rs @ p1 + os_), d["aM"]-2.9)
    out["sP2"] = np.array([u[0]-1528.3, u[1]-1180.2, v[0]-1574.2, v[1]-1181.5]); out["sP1"] = np.array([w[1]-1193., w2[1]-1194.])
    out["dP2"] = np.array([pj("n960dh", *o, d["aM"]-2.92)[1]-1504.3])
    M = (I[2]+X[2])/2; t = pj("n960dh", *(Rb @ M + P1), d["aM"]); out["dBarreau"] = np.array([t[1]-1567.6, (t[0]-1729.75)])
    return out
def res(q, pin=None):
    d = dict(zip(NOMS, q)); L = lignes(d); r = np.concatenate([L[k]/.7 for k in L] + [(q - X0)/SIG])
    if pin is not None: r = np.r_[r, (pin_dist(d) - pin)/.02]
    return r
def pin_dist(d):
    """distance (positive = dehors du montant) de l'axe P2 deplie a la face interieure du montant bas, et cote le long de la face"""
    R, o = cadre(d, True); P1 = R @ np.array([d["p"], d["q"]]) + o; Rb = rot(np.radians(d["R"])); I, X = profil(d); q = Rb.T @ (o - P1); s = np.array([-np.sin(np.radians(d["b2"])), -np.cos(np.radians(d["b2"]))]); n = np.array([np.cos(np.radians(d["b2"])), -np.sin(np.radians(d["b2"]))])
    return -float((q - I[0]) @ n)
if __name__ == "__main__":
    for pin in (None, .10, 0.):
        r = least_squares(res, X0, args=(pin,), loss="soft_l1", max_nfev=400); d = dict(zip(NOMS, r.x)); print("== axe P2 contre la face :", pin, "cout %.1f" % r.cost); print("  ".join("%s=%.3f" % kv for kv in d.items())); print("   distance axe-face %.3f" % pin_dist(d))
        for k, v in lignes(d).items(): print("   %-9s" % k, np.round(v, 1))
        np.save("joint_%s.npy" % pin, r.x)
