# -*- coding: utf-8 -*-
"""ajustement groupe : profil lateral (u, v) et largeurs de l'escalier + camera N2PD + pose sur F-HAHF et N960DH (cameras calees). Repere local : u vers l'exterieur, v haut, f = -w vers l'avant."""
import json, numpy as np
from scipy.optimize import least_squares
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
PH = json.load(open(W + "/fuselage/src/photos_fus.json", encoding="utf8"))
def projv(v, P):
    q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; X = (np.asarray(P, float) - np.array(c["pos"])) @ np.array(c["R"]).T; k = 1200 / q["w"]
    return np.stack([(c["w"] / 2 + c["f"] * X[..., 0] / X[..., 2] - q["x0"]) * k, (c["h"] / 2 + c["f"] * X[..., 1] / X[..., 2] - q["y0"]) * k], -1)
def rx(a, t):
    c, s = np.cos(t), np.sin(t); M = np.eye(3); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[a]; M[i, i] = c; M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
# geometrie : nom -> (u, v) de depart
G0 = dict(H0=(0., 0.), Eav=(17.1, -13.6), Ear=(17.4, -14.8), Cav=(5.05, .6), Car=(5.05, .6), P1=(10.3, -8.3), P2=(15.6, -16.8), B1=(14.6, -9.6), B2=(20.0, -18.9), N1t=(14.5, -9.4), N1b=(14.5, -10.4), R1=(8.6, -9.4), N2t=(23.8, -18.8), N2b=(23.8, -19.8), R2=(15.8, -18.8), O1=(7.1, -8.), O2=(13.4, -17.))
W0 = dict(Wfo=7.9, Wfi=6.7, Wt=6.55, Wt2=6.55, Wp1=6.2, Wp2=6.0, Wb=7.0, Wbolt=8.4, Wh1=8.8, Wh2=9.2, Wo=6.45)
KG, KW = list(G0), list(W0)
# observations : (photo, point, signe de w * largeur, x, y, sigma px)
OB = [   # x ou y suivi d'un sigma ; sx separe si le point n'est vu que sur une ligne
 ("n2", "Eav", "-Wfo", 876.5, 4766.8, 2), ("n2", "Ear", "+Wfi", 1594.0, 4936.4, 2), ("n2", "Ear", "+Wfo", 1638.1, 4943.5, 2),
 ("n2", "Cav", "-Wfo", 1204.9, 3911.7, 5), ("n2", "Cav", "-Wfi", 1247., 3904.3, 5), ("n2", "Car", "+Wfi", 1846.3, 3991., 5), ("n2", "Car", "+Wfo", 1889.9, 3993.4, 5),
 ("n2", "H0", "-Wh1", 1230., 3861., 4), ("n2", "H0", "+Wh2", 1984., 3953., 4),
 ("n2", "P1", "-Wp1", 1186.9, 4343.1, 2), ("n2", "P2", "-Wp2", 1015., 4866.5, 2), ("n2", "P2", "+Wp2", 1592.6, 4981.8, 2.5),
 ("n2", "O1", "-Wo", 1181., 4320., 3), ("n2", "O1", "+Wo", 1751., 4396.5, 3), ("n2", "O2", "-Wo", 1008.1, 4844.1, 3), ("n2", "O2", "+Wo", 1609.7, 4964.8, 3), ("n2", "P1", "+Wp1", 1743., 4417., 7),
 ("n2", "B1", "+Wb", 1655.1, 4562.7, 2), ("n2", "B2", "+Wb", 1515.1, 5201.1, 2),
 ("n2", "N1t", "-Wt", 1028.8, 4442.5, 2), ("n2", "N1t", "+Wt", 1621.8, 4544.3, 2), ("n2", "N1b", "-Wt", 1025.6, 4487., 4), ("n2", "N1b", "+Wt", 1621.8, 4586.9, 3),
 ("n2", "R1", "-Wt", 1207.8, 4346., 2.5), ("n2", "R1", "+Wt", 1728.4, 4433.5, 2.5, 400),
 ("n2", "N2t", "-Wt2", 747., 5126., 2), ("n2", "N2t", "+Wt2", 1384.1, 5271., 2), ("n2", "N2b", "-Wt2", 734., 5164.7, 4), ("n2", "N2b", "+Wt2", 1371., 5310.6, 4),
 ("n2", "R2", "-Wt2", 1001.5, 4945.4, 2.5, 15), ("n2", "R2", "+Wt2", 1560., 5070., 3, 400),
 ("ho", "Eav", "-Wfo", 417.7, 601.2, 3), ("ho", "Eav", "-Wfi", 442.3, 599.2, 3), ("ho", "Ear", "+Wfo", 793.5, 613.8, 5),
 ("ho", "N2t", "-Wt2", 539.6, 728., 3), ("ho", "N2t", "+Wt2", 860., 724.2, 3), ("ho", "N2b", "-Wt2", 539.6, 751.2, 3), ("ho", "N2b", "+Wt2", 860., 751., 3),
 ("ho", "R2", "-Wt2", 478., 708.8, 5, 400), ("ho", "R2", "+Wt2", 741.5, 708.8, 5), ("ho", "P2", "-Wbolt", 391.5, 664.6, 4), ("ho", "P2", "+Wp2", 733., 663.8, 4), ("ho", "B2", "-Wb", 469.6, 731., 4),
 ("dh", "N1t", "-Wt", 450.8, 430., 3), ("dh", "N1t", "+Wt", 721.2, 434.8, 3), ("dh", "N1b", "-Wt", 452., 457.2, 4), ("dh", "N1b", "+Wt", 721.2, 460., 4),
 ("dh", "N2t", "-Wt2", 614., 718.8, 3), ("dh", "N2t", "+Wt2", 882.8, 718.8, 3), ("dh", "N2b", "-Wt2", 614., 744., 4), ("dh", "N2b", "+Wt2", 882.8, 745.2, 4),
 ("dh", "R2", "-Wt2", 528., 706., 5, 400), ("dh", "R2", "+Wt2", 722., 704., 5), ("dh", "Eav", "-Wfo", 454., 590.8, 3), ("dh", "Eav", "-Wfi", 481.2, 590., 3), ("dh", "Ear", "+Wfo", 777.2, 611., 5),
 ("dh", "B1", "-Wb", 436., 439., 4), ("dh", "B2", "-Wb", 520.8, 727., 4)]
nG, nW = len(KG), len(KW)
def decode(q):
    G = {k: q[2 * i:2 * i + 2] for i, k in enumerate(KG)}; w = {k: q[2 * nG + i] for i, k in enumerate(KW)}; r = q[2 * nG + nW:]
    return G, w, r[:7], r[7:13], r[13:19]
def pose(p):
    """p = x, y, a de l'origine, lacet delta (deg : axe w tourne vers l'interieur a l'arriere), tangage longitudinal (deg), devers eps (deg : rotation autour de la charniere)"""
    d, t, e = np.radians(p[3:6]); eu = np.array([np.cos(d), 0, -np.sin(d)]); ef = np.array([np.sin(d), 0, np.cos(d)]); R = np.stack([eu, [0, 1, 0], ef], 1); return R @ rx("x", t) @ rx("z", e), np.array(p[:3])
def cam(c, P):
    R = rx("z", c[5]) @ rx("x", c[4]) @ rx("y", c[3]); X = (P - c[:3]) @ (np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.]]) @ R.T).T if False else (P - c[:3]) @ R.T; f = c[6]
    return np.array([1920 + f * X[0] / X[2], 2880 + f * X[1] / X[2]])
def modele(q):
    G, w, c, ph, pd = decode(q); out = []
    for v, n, s, *_ in OB:
        W_ = w[s[1:]] * (1 if s[0] == "+" else -1); P = np.array([G[n][0], G[n][1], -W_])
        if v == "n2": out.append(cam(c, P))
        else: R, o = pose(ph if v == "ho" else pd); out.append(projv("ho_escalier" if v == "ho" else "dh_escalier", R @ P + o))
    return np.array(out)
U = np.array([o[3:5] for o in OB]); S = np.array([(o[6] if len(o) > 6 else o[5], o[5]) for o in OB])
def res(q):
    G, w, c, ph, pd = decode(q); e = ((modele(q) - U) / S).ravel()
    pr = [G["H0"][0] / .01, G["H0"][1] / .01, (c[6] - 5280) / 40, (G["N1t"][1] - G["R1"][1]) / .06, (G["N2t"][1] - G["R2"][1]) / .06, (ph[0] - 20.0) / 2.0, (pd[0] - 20.0) / 2.0, (ph[1] + 16.3) / .6, (pd[1] + 16.3) / .6, ph[4] / 1.5, pd[4] / 1.5, ph[5] / 1.5, (w['Wh1'] - w['Wfo'] - 1.2) / .4, (w['Wh2'] - w['Wfo'] - .4) / .25, (ph[0]-pd[0]) / .15, (ph[1]-pd[1]) / .15, (ph[2]-pd[2]) / .15, (ph[3]-pd[3]) / .3, (ph[4]-pd[4]) / .3, pd[5] / 1.5, (w["Wfo"] - w["Wfi"] - 1.2) / .15,
          # parallelogramme
          (w["Wo"] - 6.45) / .15]
    return np.concatenate([e, pr])
def depart():
    # camera : a l'exterieur (u>0), en haut, a l'arriere (f<0), regarde vers l'interieur et l'avant
    pos = np.array([75., 60., -75.]); cib = np.array([12., -8., 0.]); z = (cib - pos) / np.linalg.norm(cib - pos); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
    return pos, np.stack([x, y, z])
def euler(R):
    # R = Rz(c) Rx(b) Ry(a)
    f = lambda e: (rx("z", e[2]) @ rx("x", e[1]) @ rx("y", e[0]) - R).ravel(); best = None
    for a in np.arange(-3, 3.2, 1.5):
        for b in (-2.5, -1, 0, 1, 2.5):
            r = least_squares(f, [a, b, 3.0]); best = r if best is None or r.cost < best.cost else best
    return best.x
if __name__ == "__main__":
    import sys
    pos, R = depart(); e = euler(R); print("euler", e)
    g = np.concatenate([np.array(list(G0.values())).ravel(), list(W0.values())]); best = None
    for d in ((75, 60, -75), (60, 60, -40), (90, 70, -50), (60, 50, -90)):
        pos = np.array(d, float); cib = np.array([12., -8., 0.]); z = (cib - pos) / np.linalg.norm(cib - pos); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x); e = euler(np.stack([x, y, z]))
        q0 = np.concatenate([g, pos, e, [5280.], [20.0, -16.3, -210.8, 8, 0, 0], [20.0, -16.3, -210.8, 8, 0, 0]])
        r = least_squares(res, q0, loss="soft_l1", x_scale=np.maximum(np.abs(q0), .1), max_nfev=2000); print(d, "cout", round(r.cost, 2)); best = r if best is None or r.cost < best.cost else best
    q = best.x; G, w, c, ph, pd = decode(q); np.save(W + "/fuselage/travail/escalier/calage3.npy", q)
    R, o = pose(ph)
    for k in KG:
        W_ = 6.55 if k[0] in "NRPB" else 7.5; print("%-4s u %6.2f v %6.2f   H av %s  ar %s" % (k, *G[k], np.round(R @ np.array([*G[k], W_]) + o, 2), np.round(R @ np.array([*G[k], -W_]) + o, 2)))
    print({k: round(float(v), 2) for k, v in w.items()}); print("camera", np.round(c, 3)); print("ho", np.round(ph, 2), "\ndh", np.round(pd, 2))
    m = modele(q)
    for o, p in zip(OB, m): print("%s %-4s %-6s ecart %+6.1f %+6.1f (sigma %.0f)" % (o[0], o[1], o[2], p[0] - o[3], p[1] - o[4], o[5]))
