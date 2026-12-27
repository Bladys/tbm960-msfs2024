# -*- coding: utf-8 -*-
"""recalage rapide de la camera de t980_pilote_z (9 parametres) : contour exterieur, ligne noire de la glace, points tries par ho et dh (poids faible), silhouette de la garniture contenue dans la baie"""
import types, sys, time
src = open("faisceau.py", encoding="utf8").read().split("X0 = []")[0]; exec(src)
from relief_test import REL, au, K as KK, V0, T as TT, TOUR
v0 = np.load("faisceau.npy"); X = v0[11:].reshape(-1, 3); np.set_printoptions(precision=2, suppress=True)
# points tries par ho et dh seuls (sans t980)
XT, NT = [], []
for n in NOMS:
    h, d, t = PTS[n]
    if h and d and t: P, e = croise(*ligne("ho", h, -117.25), *ligne("dh", d, -119.75)); XT.append(P); NT.append(t); print("%-10s ho x dh %s ecart %.2f   d %5.2f e %5.2f" % (n, P.round(2), e, REL(P[None])[2][0], REL(P[None])[3][0]))
XT, NT = np.array(XT), np.array(NT, float)
KV = TT.serre(F.dans(KK, "vitre_pilote", -.20), .3, .3); PV = KK.point(KV, -.33)
VIT = (np.array([(650, 335), (700, 440), (760, 555), (820, 675), (880, 795), (940, 910), (1000, 1025), (1040, 1090)], float) / 2.2 + (20, 10))
SIL = np.array([(520, 85), (600, 82), (700, 95), (800, 118), (870, 145), (905, 185), (930, 240), (965, 370), (1000, 460), (1050, 580), (1100, 700), (1150, 830), (1190, 940)], float) / 2.2 + (20, 10)
SIB = np.array([(1372, 400), (1385, 640), (1390, 860), (1387, 1060), (1360, 1320), (1330, 1355), (1250, 1345)], float) / 2.4 + (40, 560)
S_ = np.arange(0, TOUR, .5); EL = -.80
def poly(e, d): return KK.point(au(S_, e)[0], d)
GH = [poly(EL, d) for d in (-2.6, -3.0, -3.4)]; GB = [poly(EL + .1, d) for d in (-4.4, -4.9, -5.4)]
def res3(p, det=False):
    a = dpoly(LIP, cam(p, PL)) / 28; b = dpoly(VIT, cam(p, PV)) / 28; c = np.linalg.norm(cam(p, XT) - NT, axis=1) / 28; d = np.min([dpoly(SIL, cam(p, g)) for g in GH], 0) / 28; e = np.min([dpoly(SIB, cam(p, g)) for g in GB], 0) / 28
    if det: return a, b, c, d, e
    return np.r_[a / .10, b / .10, (cam(p, XT) - NT).ravel() / 28 / .5, d / .2, e / .25, (p[7] - 432) / 1500, (p[8] - 752) / 1500]
print("avant :", *[v.round(2) for v in res3(v0[:9], True)], sep="\n  ")
best = None
for k in (1.0, .75, .55, 1.4):
    p = v0[:9].copy(); c = np.array([24., 8., -131.]); p[3:6] = c + (p[3:6] - c) * k; p[6] *= k
    for da in (0, .12, -.12):
        q = p.copy(); w = p[3:6] - c; co, si = np.cos(da), np.sin(da); q[3:6] = c + np.array([w[0] * co - w[2] * si, w[1], w[0] * si + w[2] * co]); Rm = RR.from_rotvec(p[:3]).as_matrix(); q[:3] = RR.from_matrix(Rm @ np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]]).T.T).as_rotvec()
        t = time.time(); s = least_squares(res3, q, loss="soft_l1", x_scale=np.r_[np.full(3, .01), np.full(3, 2.), 100, 30, 30], max_nfev=150)
        if best is None or s.cost < best.cost: best = s; print(k, da, "cout", round(s.cost, 2), s.x.round(3), "%.0f s" % (time.time() - t), flush=True)
np.save("faisceau2.npy", best.x); print("apres :", *[v.round(2) for v in res3(best.x, True)], sep="\n  ")
