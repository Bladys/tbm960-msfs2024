# -*- coding: utf-8 -*-
"""Camera de la photo 07b calee sur la plaque (noms, tetes, filets), dans H ; puis lecture de la bande haute."""
import sys, math, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); import repere as R
from scipy.optimize import least_squares
PL = R.PLANS["disj_plaque"]; q = lambda x, y: np.array([300 + x / 3, 150 + y / 3])
PLIS = [(-21.75, -10.50, -116.35), (-22.55, -2.10, -115.35), (-23.46, -.64, -115.35), (-23.66, 1.30, -115.35)]
_v = np.array([PLIS[2][0] - PLIS[1][0], PLIS[2][1] - PLIS[1][1], 0.0]); _v /= np.linalg.norm(_v); BD = R.Plan("b", np.array([PLIS[1][0], PLIS[1][1], -119.4]) + _v * 27.2 / 25.4, _v, (_v[1], -_v[0], 0.0))
NOM = [(-1.8, 96.2, 80, 658), (16.5, 96.2, 224, 700), (34.5, 96.2, 374, 740), (52.1, 96.2, 529, 785), (69.3, 96.2, 682, 828), (86.9, 98.05, 843, 850), (25.5, 100, 315, 685), (60.7, 100, 613, 768), (16.5, 70.7, 210, 925), (34.5, 70.7, 357, 967), (-1.8, 72.55, 65, 868), (52.1, 72.55, 514, 992), (69.3, 72.55, 660, 1035)]
TET = [(-1.8, 87.5, 16, 778), (16.5, 87.5, 163, 823), (34.5, 87.5, 314, 864), (52.1, 87.5, 467, 907), (69.3, 87.5, 619, 950), (86.9, 87.5, 776, 1002), (16.5, 62, 147, 1054), (34.5, 62, 294, 1094)]
FIL = [(97.2, 104.3, 958, 830), (-8, 104.3, 80, 588)]
def rod(w): t = np.linalg.norm(w) + 1e-12; k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def proj(c, P): Q = (np.atleast_2d(P) - c[:3]) @ rod(c[3:6]).T; return np.stack([504 + c[6] * Q[:, 0] / Q[:, 2], 384 + c[6] * Q[:, 1] / Q[:, 2]], 1)
PN = np.array([PL.p(u, v, 0) for u, v, *_ in NOM]); ZN = np.array([q(x, y) for *_, x, y in NOM]); ZT = np.array([q(x, y) for *_, x, y in TET]); PF = np.array([PL.p(u, v, 0) for u, v, *_ in FIL]); ZF = np.array([q(x, y) for *_, x, y in FIL])
def res(p, f0):
    c = p[:7]; r = [(proj(c, PN) - ZN).ravel(), (proj(c, np.array([PL.p(u, v, p[7]) for u, v, *_ in TET])) - ZT).ravel(), (proj(c, PF) - ZF).ravel() * .5, [(p[6] - f0) / f0 * 1.0, (p[7] - 9.0) * .5]]; return np.concatenate(r)
def depart(d, cap, site, roulis, f):
    o = PL.p(40, 80); u, v, n = PL.axes(40, 80)[:3]; c, s = math.radians(cap), math.radians(site); D = n * math.cos(c) * math.cos(s) + u * math.sin(c) * math.cos(s) + v * math.sin(s); C = o + D * d / 25.4; z = -D; x = np.cross(-v, z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); r = math.radians(roulis); M = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]) @ M
    from scipy.spatial.transform import Rotation as Ro; return np.r_[C, Ro.from_matrix(M).as_rotvec(), f]
if __name__ == "__main__":
    best = None
    for f in (900, 1300):
        for cap in (-35, 0, 35):
            for site in (-35, 0, 35):
                for ro in (15,):
                    s = least_squares(res, np.r_[depart(400, cap, site, ro, f), 9.0], args=(1100,), loss="soft_l1", f_scale=2, max_nfev=120)
                    if best is None or s.cost < best.cost: best = s; print("cout %.2f" % s.cost, "f %.0f" % s.x[6], "tete %.1f" % s.x[7], (f, cap, site), flush=True)
    p = best.x; np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/cam07b.npy", p); r = res(p, 1100); print("ecarts noms", np.round(r[:26].reshape(-1, 2), 1).tolist()); print("tetes", np.round(r[26:42].reshape(-1, 2), 1).tolist(), "filet", np.round(r[42:46] * 2, 1)); print("camera uvn (plaque)", np.round(PL.uv(p[:3]), 0), "bande", np.round(BD.uv(p[:3]), 0), "H", p[:3].round(2))
