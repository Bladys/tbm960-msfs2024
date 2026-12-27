# -*- coding: utf-8 -*-
"""ajustement groupe no 2 : comme calage.py, avec les limons decrits par une ligne brisee C - K - E commune (E different a l'avant et a l'arriere) et leurs bords releves sur trois photos"""
import numpy as np, calage as C
from scipy.optimize import least_squares
from calage import projv, rx, pose
W = C.W
G0 = dict(H0=(0., 0.), C=(3.9, -.1), K=(5.4, -3.2), P1=(8.25, -8.13), P2=(13.62, -17.3), B1=(13.25, -9.3), B2=(18.6, -19.2), N1t=(13.36, -8.95), N1b=(13.36, -9.8), R1=(5.93, -8.94), N2t=(22.7, -18.8), N2b=(22.9, -19.55), R2=(13.9, -18.85))
S0 = dict(Wfo=8.04, Wfi=7.1, Wt=6.5, Wt2=6.5, Wp1=5.7, Wp2=6.3, Wb=7.1, Wbolt=7.8, Wh1=9.4, Wh2=8.5, alpha=50., sav=16., sar=17.)
KG, KS = list(G0), list(S0); nG, nS = len(KG), len(KS)
OB = [o for o in C.OB if o[1] in KG or o[1] in ("Eav", "Ear")]
n2 = dict(AVE=[(1190.7, 3969), (1157.6, 4080.5), (1148.9, 4115.4), (1096.6, 4233.9), (1060, 4315.8), (983.7, 4491.7), (926.2, 4627.6)],
          AVI=[(1201.2, 4080.5), (1185.5, 4118.8), (1134.9, 4233.9), (1082.7, 4360.4), (1065.7, 4395.9)],
          ARE=[(1888.4, 4012), (1865.6, 4138.7), (1833, 4276.3), (1798.6, 4420), (1787.8, 4472.2), (1748.3, 4598.4), (1712.5, 4681.2), (1673, 4801.7)],
          ARI=[(1843.8, 4003), (1833, 4077.2), (1818.5, 4146), (1787.7, 4283.5), (1753.3, 4420), (1744.5, 4461), (1722.7, 4545.7), (1686.1, 4636), (1663.5, 4700), (1620.2, 4824.3)])
ho = dict(AVE=[(367.4, 450.4), (380.4, 488.5), (398.9, 536.3)], ARE=[(780, 557.3)], ARI=[(709.5, 461.8), (728.9, 507.3), (753.9, 566.4)])
dh = dict(AVE=[(352.5, 382.5), (382.5, 440), (400, 470), (413.8, 492.5), (450, 565)], ARI=[(628.6, 362.1), (647.1, 412.1), (674.3, 459.3), (740, 573.6)], ARE=[(651.4, 359.3), (668.6, 413.6), (695.7, 459.3), (730, 516.4), (752.9, 557.9)])
SIG = dict(n2=3.0, ho=2.5, dh=2.5)
def cam(c, P):
    R = rx("z", c[5]) @ rx("x", c[4]) @ rx("y", c[3]); X = (np.asarray(P, float) - c[:3]) @ R.T; return np.stack([1920 + c[6] * X[..., 0] / X[..., 2], 2880 + c[6] * X[..., 1] / X[..., 2]], -1)
def decode(q):
    G = {k: q[2 * i:2 * i + 2] for i, k in enumerate(KG)}; s = {k: q[2 * nG + i] for i, k in enumerate(KS)}; r = q[2 * nG + nS:]
    t = np.radians(s["alpha"]); d = np.array([np.cos(t), -np.sin(t)]); G["Eav"], G["Ear"] = G["K"] + d * s["sav"], G["K"] + d * s["sar"]; return G, s, r[:7], r[7:13], r[13:19]
def vue(v, P, c, ph, pd):
    if v == "n2": return cam(c, P)
    R, o = pose(ph if v == "ho" else pd); return projv("ho_escalier" if v == "ho" else "dh_escalier", np.asarray(P, float) @ R.T + o)
def dist(pt, L):
    A, B = L[:-1], L[1:]; d = B - A; t = np.clip(((pt - A) * d).sum(1) / (d * d).sum(1), 0, 1); e = pt - A - t[:, None] * d; i = np.argmin(np.hypot(*e.T)); s = d[i] / np.hypot(*d[i]); return e[i][0] * s[1] - e[i][1] * s[0]
def bords(q):
    G, s, c, ph, pd = decode(q); out = []
    for v, O in (("n2", n2), ("ho", ho), ("dh", dh)):
        for k, L in O.items():
            W_ = (1 if k[:2] == "AR" else -1) * (s["Wfo"] if k[2] == "E" else s["Wfi"]); E = G["Ear"] if k[:2] == "AR" else G["Eav"]
            P = np.array([[*G["C"], -W_], [*G["K"], -W_], [*E, -W_]]); T = np.linspace(0, 1, 9)[:, None]; P = np.concatenate([P[0] + (P[1] - P[0]) * T, (P[1] + (P[2] - P[1]) * T)[1:]]); M = vue(v, P, c, ph, pd); out += [(v, k, dist(np.array(p), M)) for p in L]
    return out
U = np.array([o[3:5] for o in OB]); S = np.array([(o[6] if len(o) > 6 else o[5], o[5]) for o in OB])
def modele(q):
    G, s, c, ph, pd = decode(q); return np.array([vue(v, np.array([*G[n], -(s[w[1:]] * (1 if w[0] == "+" else -1))]), c, ph, pd) for v, n, w, *_ in OB])
def res(q):
    G, w, c, ph, pd = decode(q); e = ((modele(q) - U) / S).ravel(); b = np.array([x / SIG[v] for v, k, x in bords(q)])
    pr = [G["H0"][0] / .01, G["H0"][1] / .01, (c[6] - 5280) / 40, (G["N1t"][1] - G["R1"][1]) / .06, (G["N2t"][1] - G["R2"][1]) / .06, (ph[0] - 20.) / 2, (pd[0] - 20.) / 2, (ph[1] + 16.3) / .6, (pd[1] + 16.3) / .6, ph[4] / 1.5, pd[4] / 1.5, ph[5] / 1.5, pd[5] / 1.5,
          (w["Wfo"] - w["Wfi"] - 1.05) / .15, (w["Wh1"] - w["Wfo"] - 1.2) / .4, (w["Wh2"] - w["Wfo"] - .4) / .25, (ph[0] - pd[0]) / .15, (ph[1] - pd[1]) / .15, (ph[2] - pd[2]) / .15, (ph[3] - pd[3]) / .3, (ph[4] - pd[4]) / .3,
          (np.hypot(*(G["P1"] - G["P2"])) - np.hypot(*(G["B1"] - G["B2"]))) / .1, ((G["B1"] - G["P1"]) - (G["B2"] - G["P2"]))[0] / .1, ((G["B1"] - G["P1"]) - (G["B2"] - G["P2"]))[1] / .1]
    return np.concatenate([e, b, pr])
if __name__ == "__main__":
    q1 = np.load("calage.npy"); _, _, c, ph, pd = C.decode(q1); q0 = np.concatenate([np.array(list(G0.values())).ravel(), list(S0.values()), c, ph, pd])
    r = least_squares(res, q0, loss="soft_l1", x_scale=np.maximum(np.abs(q0), .1), max_nfev=3000); q = r.x; G, s, c, ph, pd = decode(q); np.save("calage2.npy", q); print("cout", round(r.cost, 1))
    for k, p in G.items(): print("%-4s u %6.2f v %6.2f" % (k, *p))
    print({k: round(float(v), 2) for k, v in s.items()}); print("camera", np.round(c, 3)); print("ho", np.round(ph, 2), "\ndh", np.round(pd, 2))
    for o, p in zip(OB, modele(q)): print("%s %-4s %-6s %+6.1f %+6.1f" % (o[0], o[1], o[2], p[0] - o[3], p[1] - o[4]), end=" | ")
    print(); 
    for v in ("n2", "ho", "dh"): print(v, {k: [round(float(x), 1) for a, b, x in bords(q) if a == v and b == k] for k in ("AVE", "AVI", "ARE", "ARI")})
