import sys, numpy as np
sys.path[:0] = [".", "../src"]
import surface_fuselage as S
from calque import calque, proj, rayon
from cab import rot, H
K = 1700 / 640
def px(L): return np.array(L, float) / K + [2040, 640]
AV = px([(182,690),(190,640),(205,590),(225,530),(262,450),(310,385),(370,325),(430,280)]); BAS = px([(600,245),(700,262),(800,282),(900,302),(1000,322),(1100,343),(1200,362),(1300,383),(1380,398)])
def ferme(P, A, B, phi, d=0.0):
    """pixels d'une porte ouverte de phi -> points sur la peau, porte fermee."""
    o, D = rayon("fhahf651", P); o2 = rot(o[None], A, B, phi)[0]; D2 = rot(D + A, A, B, phi) - A; out = []
    for v in D2:                                                    # intersection avec la peau, cote gauche, par balayage
        t = np.linspace(200, 700, 2001); X = o2 + v * t[:, None]; ok = (X[:, 2] < -150) & (X[:, 2] > -300); yc = S.YC(np.clip(X[:, 2], -300, -150)); r = np.hypot(X[:, 0], X[:, 1] - yc); th = np.arctan2(X[:, 0], X[:, 1] - yc); g = np.where(ok, r - S.rayon(np.abs(th), np.clip(X[:, 2], -300, -150)) - d, 9.0); k = np.nonzero((g[:-1] * g[1:] < 0) & ok[:-1])[0]
        out.append(X[k[0]] if len(k) else np.full(3, np.nan)); 
        if len(k) > 1: out[-1] = X[k[-1]] if X[k[-1], 0] > X[k[0], 0] else X[k[0]]
    return np.array(out)
for dA in (0.0,):
    A, B = np.array([13.0, 33.45, -196.0]), np.array([12.5, 31.55, -240.0])
    for phi in (101, 103, 105, 107, 109, 111):
        a, b = ferme(AV, A, B, phi), ferme(BAS, A, B, phi); print(phi, "avant a:", np.round(a[:, 2], 1), " y:", np.round(a[:, 1], 1)); print("     bas y:", np.round(b[:, 1], 1), " a:", np.round(b[:, 2], 1))
