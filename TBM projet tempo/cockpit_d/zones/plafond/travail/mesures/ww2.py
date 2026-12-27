# -*- coding: utf-8 -*-
"""Photo ww : camera projective calee sur la plaque (places sures de 07a) et sur la bande ; les u des noms de gauche de la bande sont libres. Coordonnees de la bande BN."""
import numpy as np, math
from scipy.optimize import least_squares
a = math.radians(37.0 - 5.45); W2 = lambda x, y: (x * 1696 / 1493 - 60, y * 1696 / 1493 - 680)
def pl(u, v, n=0): d = 114.5 - v; return (u, -18.65 - d * math.cos(a) + n * math.sin(a), -d * math.sin(a) + n * math.cos(a))
uf = lambda v: -85.6 - .0906 * v
A = [pl(uf(104.8), 104.8) + W2(150, 978), pl(-55.8, 97.7) + W2(460, 1035), pl(-37.8, 97.7) + W2(590, 1037), pl(-1.8, 97.7) + W2(852, 1045), pl(uf(78.9), 78.9) + W2(296, 1115), pl(uf(53.4), 53.4) + W2(425, 1260), pl(-55.8, 86.9, 10.6) + W2(440, 1150), pl(-37.8, 86.9, 10.6) + W2(565, 1160), pl(-19.8, 86.9, 10.6) + W2(690, 1165), pl(-1.8, 86.9, 10.6) + W2(826, 1170), pl(-1.8, 72.3) + W2(700, 1200)][:10]
A += [(29.4, -9.8, 0, 1075, 283), (42.5, 16.2, 0, 1194, 11), (42.5, -16.0, 0, 1204, 340), (29.4, 3.3, 10.6, 972, 157), (56.4, 3.3, 10.6, 1222, 152), (47.4, -9.8, 0, 1238, 280)]
F = [(-9.8, 0, 450, 283), (-9.8, 0, 645, 283), (-9.8, 0, 850, 283)]; TF = [(3.3, 10.6, 352, 166), (3.3, 10.6, 545, 162), (3.3, 10.6, 755, 161)]
L = [(16.3, 300, 42), (16.3, 700, 27), (16.3, 1100, 13), (-16.1, 100, 341), (-16.1, 500, 341), (-16.1, 900, 343)]
def pj(p, X): M = np.r_[p, 1.0].reshape(3, 4); q = np.c_[X, np.ones(len(X))] @ M.T; return q[:, :2] / q[:, 2:]
AX = np.array([q[:3] for q in A], float); AZ = np.array([q[3:] for q in A], float)
def res(v):
    p = v[:11]; ul, u3 = v[11:17], v[17:20]; r = [(pj(p, AX) - AZ).ravel()]
    r.append((pj(p, np.array([(u, q[0], 0) for u, q in zip(ul, L)])) - np.array([q[1:] for q in L])).ravel()); r.append((pj(p, np.array([(u, q[0], 0) for u, q in zip(u3, F)])) - np.array([q[2:] for q in F])).ravel()); r.append((pj(p, np.array([(u, q[0], q[1]) for u, q in zip(u3, TF)])) - np.array([q[2:] for q in TF])).ravel()); return np.concatenate(r)
best = None
for k in (8.0, 7.0):
    x0 = np.r_[k, 0, -9, 850, 0, -9, -1, 200, 0, 0, 0, -70, -20, 30, -90, -45, 8, -51, -25, 2]; s = least_squares(res, x0, x_scale=np.r_[1, 1, 1, 100, 1, 1, 1, 100, .001, .001, .001, np.ones(9) * 10], loss="soft_l1", f_scale=3, max_nfev=2000)
    if best is None or s.cost < best.cost: best = s
s = best; p = s.x[:11]; r = res(s.x); print("cout %.1f" % s.cost); print("ecarts points", np.round(r[:2 * len(A)].reshape(-1, 2), 1).tolist()); print("noms de gauche de la bande u", s.x[17:20].round(1))
def inv(x, y, n):
    f = lambda q: (pj(p, np.array([[q[0], q[1], n]]))[0] - (x, y)); return least_squares(f, [-70, 0]).x.round(1).tolist()
for k, (x, y) in dict(NORM=(80, 270), TIE=(195, 283), EMER=(318, 265), sep1=(355, 200), sep1_bas=(357, 330), gauche_haut=(37, 207), gauche_bas=(50, 338), point_g=(114, 243), point_d=(271, 238), emer_g=(290, 283), emer_d=(347, 250), BUS1=(745, 58), bandeau_bas=(500, 92), garde_face_bas_d=(140, 200), garde_face_haut_d=(140, 60), garde_cote_bas_d=(220, 193), garde_cote_haut_d=(215, 68), point_blanc=(262, 48), point_2=(290, 125), trait=(305, 130), APs_g=(365, 283), APs_d=(532, 283)).items(): print("  %-18s n0 %s  n4 %s  n8 %s n12 %s n18 %s" % (k, inv(x, y, 0), inv(x, y, 4), inv(x, y, 8), inv(x, y, 12), inv(x, y, 18)))
