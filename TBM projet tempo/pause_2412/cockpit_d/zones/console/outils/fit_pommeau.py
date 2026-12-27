# -*- coding: utf-8 -*-
"""Forme du pommeau : ajustee aux contours releves sur les photos E, B, D (et V, Z avec un poids faible). Ecrit pommeau.json.
Repere de la manette, en mm : x (gauche avion), t (tangentiel, + vers l'arriere), r (rayon depuis l'axe de rotation, le long de la tige)."""
import io, contextlib, json, os, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.interpolate import PchipInterpolator
from photos import *
import cales
MM = 25.4; YC, AC = -1.24, -120.03; ICI = os.path.dirname(os.path.abspath(__file__)) + "/"
def H(P, th):
    """repere manette (x, t, r) mm -> H pouces, manette a l'angle th (0 = vertical, + vers l'arriere)"""
    c, s = np.cos(np.radians(th)), np.sin(np.radians(th)); P = np.asarray(P, float); x, t, r = P[..., 0], P[..., 1], P[..., 2]; return np.stack([x / MM, YC + (r * c - t * s) / MM, AC - (r * s + t * c) / MM], -1)
E = [(128,500),(135,440),(150,380),(170,310),(200,240),(245,165),(300,105),(370,75),(440,68),(600,58),(740,54),(850,60),(920,72),(1000,100),(1100,150),(1200,210),(1300,290),(1400,410),(1470,500),(1515,590),(1540,680),(1540,760),(1510,850),(1470,920),(1410,965),(1330,995),(1230,1010),(1130,1015),(920,988),(800,968),(680,935),(600,910),(500,870),(400,825),(340,800),(270,760),(210,700),(165,630),(140,570)]
B = [(42,270),(50,210),(75,160),(120,115),(190,75),(280,50),(400,42),(540,42),(700,42),(900,45),(1050,52),(1200,68),(1300,85),(1400,125),(1470,180),(1510,240),(1535,320),(1543,420),(1540,520),(1520,620),(1480,710),(1410,780),(1330,830),(1250,870),(1170,895),(1040,928),(900,932),(700,925),(520,925),(440,888),(380,880),(290,855),(220,800),(180,740),(168,690)]
D = [(405,360),(415,290),(430,250),(470,200),(530,165),(580,152),(700,150),(900,150),(1000,155),(1080,175),(1150,215),(1200,280),(1222,350),(1228,430),(1222,510),(1205,580),(1170,650),(1120,700),(1050,740),(1000,790),(830,797),(700,792),(640,785),(600,755),(540,712),(490,660),(450,590),(425,500),(410,420)]
V = [(608,285),(612,250),(700,200),(790,175),(880,165),(960,165),(1020,180),(1060,210),(1085,250),(1100,310),(1100,370),(1092,440),(1075,490),(1040,520),(980,545),(900,575),(860,575),(800,560),(740,540),(690,500),(665,440),(625,350)]
Z = [(300,195),(390,185),(480,200),(580,225),(640,255),(690,300),(740,345),(775,390),(785,450),(760,500),(720,560),(670,620),(620,670),(560,710),(500,735),(420,745),(360,735),(290,700),(220,660),(180,600),(150,530),(143,450),(150,370),(175,310),(220,250)]
OBS = {"E": np.array(E) / 4 + (3690, 2540), "B": np.array(B) / 1.5 + (2430, 1040), "D": np.array(D) / 3.6 + (2300, 2360), "V": np.array(V) / 2.4 + (130, 0), "Z": np.array(Z) / 2.3 + (280, 150)}
FOC = {"E": 4189., "B": 11841., "D": 2207., "V": cales.CAL["V"][6], "Z": cales.CAL["Z"][6]}; POIDS = {"E": 1., "B": 1., "D": 1., "V": .25, "Z": .2}
def projette(n, X): return proj(n, X) if n in "EBD" else cales.proj2(n, X)
KS = np.array([0, .12, .3, .5, .7, .88, 1.])
def forme(p):
    """parametres -> fonctions de s (0 avant, 1 arriere)"""
    al, t0, r0, L = p[0], p[1], p[2], p[3]; WG, T, Bb, WD = (PchipInterpolator(KS, p[i:i + 7]) for i in (4, 11, 18, 28)); return al, t0, r0, L, WG, WD, T, Bb, p[25], p[26], p[27]
def bout(s, af, ar, e=2.3):
    """fermeture arrondie des deux bouts : 0 en s=0 et s=1, 1 au milieu ; af, ar : longueur relative des arrondis"""
    f = np.where(s < af, 1 - np.abs(1 - s / af) ** e, 1.); g = np.where(s > 1 - ar, 1 - np.abs(1 - (1 - s) / ar) ** e, 1.); return np.maximum(f, 0) ** (1 / e) * np.maximum(g, 0) ** (1 / e)
def surface(p, s, ph):
    """points (x, t, r) ; s le long du pommeau, ph angle de la section (0 = gauche, 90 = dessus)"""
    al, t0, r0, L, WG, WD, T, Bb, af, ar, ex = forme(p); c, sn = np.cos(ph), np.sin(ph); b = bout(s, af, ar); wm, w, h, k = (WG(s) - WD(s)) / 2, (WG(s) + WD(s)) / 2 * b, T(s) * b, Bb(s) * b; e = 2 / ex
    x = wm + w * np.sign(c) * np.abs(c) ** e; z = np.where(sn > 0, h, k) * np.sign(sn) * np.abs(sn) ** e; y = (s - .5) * L; ca, sa = np.cos(np.radians(al)), np.sin(np.radians(al)); return np.stack([x, t0 + y * ca + z * sa, r0 - y * sa + z * ca], -1)
_s = .5 - .5 * np.cos(np.linspace(0, np.pi, 33)); _p = np.linspace(0, 2 * np.pi, 48, endpoint=False); SS, PP = np.meshgrid(_s, _p, indexing="ij")
def dist(poly, q):
    """distance signee (+ dehors) des points q au polygone convexe poly (antihoraire)"""
    a = poly; b = np.roll(poly, -1, 0); d = b - a; l = np.maximum(np.linalg.norm(d, axis=1), 1e-9); n = np.stack([d[:, 1], -d[:, 0]], 1) / l[:, None]; sd = ((q[:, None] - a[None]) * n[None]).sum(2); t = np.clip(((q[:, None] - a[None]) * d[None]).sum(2) / l[None] ** 2, 0, 1); dd = np.linalg.norm(q[:, None] - (a[None] + t[..., None] * d[None]), axis=2).min(1); m = sd.max(1); return np.where(m > 0, dd, -dd)
def ecarts(v, noms="EBDVZ"):
    p = v[:35]; th = dict(E=v[35], D=v[36], B=v[37], V=v[38], Z=v[39]); G = surface(p, SS.ravel(), PP.ravel()); R = {}
    for n in noms:
        X = H(G, th[n]); u = projette(n, X); h = u[ConvexHull(u).vertices]; dm = np.linalg.norm(X.mean(0) - (EYES[n])); R[n] = dist(h, OBS[n]) / FOC[n] * dm * MM
    return R
EYES = {n: (rayon(n, [(100, 100)])[0] if n in "EBD" else cales.CAL[n][:3]) for n in "EBDVZ"}
def res(v):
    R = ecarts(v); r = np.concatenate([POIDS[n] * R[n] for n in R]); p = v[:35]; reg = []
    for i in (4, 11, 18, 28): k = p[i:i + 7]; reg.append(.25 * np.diff(k, 2) - .25 * -2.)
    return np.r_[r, np.concatenate(reg), .3 * (v[35] - 16.), .3 * (v[36] - 16.5), .4 * (p[25] - .35), .4 * (p[26] - .35), .4 * (p[27] - 2.4)]
v0 = np.r_[35., 2., 165., 78., [30, 32, 32, 30, 26, 20, 14], [12, 14, 16, 16, 15, 14, 12], [18, 19, 19, 17, 15, 13, 12], .35, .35, 2.4, [42, 46, 47, 46, 42, 36, 30], 16., 16.5, -5., 15., 0.]
if __name__ == "__main__":
    b = None
    for al in (20., 35., 50.):
        v = v0.copy(); v[0] = al; s = least_squares(res, v, x_scale=np.r_[5, 5, 5, 5, np.full(21, 3.), .1, .1, .3, np.full(7, 3.), 2, 2, 5, 5, 5], max_nfev=150, bounds=(np.r_[-10, -40, 130, 50, np.full(21, 2.), .12, .12, 1.8, np.full(7, 2.), 10, 10, -25, 0, -25], np.r_[80, 40, 200, 110, np.full(21, 60.), .6, .6, 4., np.full(7, 60.), 22, 22, 20, 25, 20])); print("al0 %.0f cout %.2f" % (al, s.cost)); b = s if b is None or s.cost < b.cost else b
    R = ecarts(b.x); print({n: (round(float(np.sqrt((r ** 2).mean())), 2), round(float(np.abs(r).max()), 2)) for n, r in R.items()}, "(mm : moyen quadratique, pire)"); p = b.x
    print("al %.1f t0 %.1f r0 %.1f L %.1f\nWG %s  WD %s\nT %s\nB %s\nfermetures %.2f %.2f exposant %.2f  angles E %.1f D %.1f B %.1f V %.1f Z %.1f" % (*p[:4], p[4:11].round(1), p[28:35].round(1), p[11:18].round(1), p[18:25].round(1), *p[25:28], *p[35:40])); json.dump(p.tolist(), open(ICI + "pommeau.json", "w"))
