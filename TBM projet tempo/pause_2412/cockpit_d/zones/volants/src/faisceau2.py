# -*- coding: utf-8 -*-
"""Boutons du volant, second calcul : cinq photos (D, E, A calees sur la planche ; N et V, vues de pres du volant droit et du volant gauche, a camera libre)."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from faisceau_volant import *
import faisceau_volant as FA
V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; F0 = json.load(open(V + "travail/faisceau_volant.json"))
def ch(q, x0, y0, k, du=0, dv=0): q = np.atleast_2d(np.asarray(q, float)); return np.c_[x0 + (q[:, 0] - du) / k, y0 + (q[:, 1] - dv) / k]
Ni = lambda *q: ch(q, 15, 125, 4); Ne = lambda *q: ch(q, 805, 120, 1000 / 265, 1008); Nb = lambda *q: ch(q, 400, 470, 5); Ve = lambda *q: ch(q, 0, 15, 1000 / 270); Vi = lambda *q: ch(q, 865, 150, 1000 / 260, 1008); Vb = lambda *q: ch(q, 340, 430, 1500 / 310, 0, 708)
PLN = {"chk": Ni((613,270),(650,190),(770,138),(860,180),(905,240),(920,290),(905,350),(860,410),(790,440),(700,425),(645,370),(618,300)), "idt": Ni((45,560),(55,490),(110,420),(200,395),(290,415),(355,470),(380,540),(365,620),(310,675),(220,705),(130,685),(70,630)), "tim": Ni((133,920),(150,850),(210,790),(290,770),(370,795),(425,850),(437,920),(415,985),(360,1035),(280,1052),(200,1025),(150,970)),
       "disc": Ne((1675,560),(1690,500),(1740,445),(1820,425),(1900,445),(1965,505),(1980,570),(1960,640),(1900,690),(1830,705),(1750,680),(1695,620)), "cws": Ne((1632,870),(1650,810),(1700,770),(1760,758),(1830,775),(1885,830),(1902,900),(1880,970),(1820,1015),(1750,1010),(1680,970),(1640,910))}
PTN = {"chk_b": Ni((748,303)), "chk_v1": Ni((628,297)), "chk_v2": Ni((893,296)), "idt_b": Ni((182,521)), "idt_v1": Ni((69,539)), "idt_v2": Ni((350,545)), "tim_b": Ni((267,898)), "tim_v1": Ni((154,907)), "tim_v2": Ni((409,909)), "trim_b": Ne((1455,377)), "disc_b": Ne((1862,541)), "disc_v2": Ne((1712,557)), "disc_v1": Ne((1950,558)), "cws_b": Ne((1782,883)), "cws_v2": Ne((1656,887)), "cws_v1": Ne((1877,883)), "trim_r": Ne((1421,361))}
LGN = dict(zip(("T1","T2","T3","T4","T5","B1","M3","M4","M2","M1"), Nb((322,253),(311,290),(395,360),(440,360),(601,251),(577,360),(880,353),(995,353),(1108,351),(1155,350))))
PLV = {"cws": Ve((15,690),(30,630),(90,580),(170,562),(250,585),(298,640),(300,700),(260,755),(190,790),(110,800),(45,765)), "chk": Vi((1078,230),(1100,160),(1160,110),(1240,95),(1320,120),(1390,180),(1418,260),(1405,330),(1350,390),(1260,410),(1170,375),(1105,310)), "idt": Vi((1620,570),(1640,490),(1690,430),(1760,412),(1850,425),(1920,480),(1965,560),(1970,640),(1930,700),(1860,732),(1780,725),(1690,680),(1640,630)), "tim": Vi((1512,880),(1540,810),(1590,775),(1660,770),(1740,795),(1810,850),(1835,920),(1830,990),(1780,1045),(1700,1068),(1620,1045),(1550,970))}
PTV = {"disc_b": Ve((173,321)), "disc_v2": Ve((315,375)), "cws_b": Ve((137,663)), "cws_v1": Ve((42,652)), "cws_v2": Ve((268,703)), "trim_b": Ve((593,207)), "chk_b": Vi((1268,238)), "chk_v1": Vi((1393,270)), "chk_v2": Vi((1112,226)), "idt_b": Vi((1838,525)), "idt_v2": Vi((1660,535)), "idt_v1": Vi((1950,580)), "tim_b": Vi((1700,895)), "tim_v2": Vi((1543,893)), "tim_v1": Vi((1810,935)), "trim_r": Ve((649,221))}
LGV = dict(zip(("T1","T2","T3","T4","T5","B1","M3","M4","M2","M1"), Vb((295,937),(283,970),(350,1062),(400,1080),(583,990),(540,1108),(855,1172),(978,1195),(1093,1215),(1143,1224))))
# verification de l'orientation des vis : v1 = vis exterieure (loin du moyeu), v2 = vis interieure
PTS["trim_r"] = dict(Ade=((550 / 3.6 + 4510 - 4510) * 3.6, 410, 2), Dge=((1381.7 - 1240) * 5, (1935.6 - 1870) * 5, 6))
FA.OBS[:] = []
for n, d in PLAT.items():
    for c, q in d.items(): FA.OBS.append((n + "_p", c, px(c, ell(q))[0], {"D": 1.2, "E": 3., "A": 1.5}[O[c][0]] * (4 if c == "Dge" else 1), True))
for n, d in PTS.items():
    for c, q in d.items():
        if (n, c) in (("disc_v2", "Ade"), ("disc_v2", "Age")): continue
        FA.OBS.append((n, c, px(c, q[:2])[0], q[2] * (4 if c == "Dge" else 1), True))
for n, d in LOG.items():
    for c, q in d.items(): FA.OBS.append((n, c, px(c, q)[0], 1.0 if O[c][0] != "E" else 1.5, False))
FA.NOMS[:] = sorted({o[0] for o in FA.OBS} | set(PTN) | set(PTV)); FA.IND.clear(); FA.IND.update({n: i for i, n in enumerate(FA.NOMS)}); NN = len(FA.NOMS); BASE = 3 * NN + 13
def proj(P, c, w, h): X = Rot.from_rotvec(c[:3]).apply(P) + c[3:6]; x, y = X[:, 0] / X[:, 2], X[:, 1] / X[:, 2]; r2 = x * x + y * y; f = c[6] * 1000; return np.c_[w / 2 + f * x * (1 + c[7] * r2), h / 2 + f * y * (1 + c[7] * r2)]
EXT = []
for lib, (PL_, PT_, LG_, k) in dict(N=(PLN, PTN, LGN, -1), V=(PLV, PTV, LGV, 1)).items():
    idx, uv, sg, mir = [], [], [], []
    for n, q in PL_.items(): idx.append(FA.IND[n + "_p"]); uv.append(ell(q)); sg.append(.6); mir.append(True)
    for n, q in PT_.items(): idx.append(FA.IND[n]); uv.append(q[0]); sg.append(.8 if n[-1] == "b" else 1.0); mir.append(True)
    for n, q in LG_.items(): idx.append(FA.IND[n]); uv.append(q); sg.append(.6); mir.append(False)
    EXT.append((lib, np.array(idx), np.array(uv), np.array(sg), np.array([[k if m else 1, 1, 1] for m in mir], float)))
def res2(q, brut=False):
    a = FA.res(q[:BASE]); P = q[:3 * NN].reshape(-1, 3); r = [a]; b = {}
    for i, (lib, idx, uv, sg, mir) in enumerate(EXT): e = proj(P[idx] * mir * 25.4, q[BASE + 8 * i:BASE + 8 * i + 8], 1151 if lib == "N" else 1146, 647 if lib == "N" else 644) - uv; b[lib] = e; r.append(np.ravel(np.arctan(e / sg[:, None] / 4) * 4)); r.append([q[BASE + 8 * i + 7] / .1])
    # les vis de chaque platine sont symetriques autour de son centre
    for n in ("disc", "cws", "chk", "idt", "tim"): r.append((P[FA.IND[n + "_v1"]] + P[FA.IND[n + "_v2"]] - 2 * P[FA.IND[n + "_p"]]) / .06)
    return b if brut else np.concatenate([np.ravel(x) for x in r])
if __name__ == "__main__":
    P0 = np.array([F0["points"].get(n, F0["points"]["trim_b"]) for n in FA.NOMS]); im = [("D", 1), ("D", -1), ("E", 1), ("E", -1), ("A", 1), ("A", -1)]; g = lambda k: np.array([F0[k]["%s%+d" % c] for c in im])
    base = np.r_[P0.ravel(), g("roulis"), (g("recul") - g("recul")[0])[1:], F0["pente"], F0["yt"]]; cams = []
    for i, (lib, idx, uv, sg, mir) in enumerate(EXT):      # depart : camera a 60 cm, regard vers le nez ; x image = -x local, y image = -y
        X = P0[idx] * mir * 25.4; best = None
        for tilt in (0, -20, -40):
            R0 = Rot.from_matrix([[-1, 0, 0], [0, -1, 0], [0, 0, 1]]); Rt = Rot.from_euler("x", tilt, degrees=True) * R0; c0 = np.r_[Rt.as_rotvec(), 0, 60, 500, .9, 0]
            s = least_squares(lambda c: np.ravel(np.arctan((proj(X, c, 1151, 647) - uv) / 5) * 5), c0, x_scale=[.1, .1, .1, 30, 30, 60, .1, .1], max_nfev=400)
            if best is None or s.cost < best.cost: best = s
        print(lib, "camera de depart, cout", round(best.cost, 1), best.x.round(3)); cams.append(best.x)
    s = least_squares(res2, np.r_[base, np.concatenate(cams)], x_scale=np.r_[np.full(3 * NN, .1), [.05] * 6, [.1] * 5, .01, .02, np.tile([.1, .1, .1, 20, 20, 40, .1, .1], 2)], max_nfev=200); q = s.x; P, ph, sh, sl, yt = FA.dep(q[:BASE]); r = FA.res(q[:BASE], True); e = np.linalg.norm(r, axis=1); b = res2(q, True)
    J = s.jac; cov = np.linalg.pinv(J.T @ J) * max(1, 2 * s.cost / (len(s.fun) - len(s.x))); sd = np.sqrt(np.diag(cov))[:3 * NN].reshape(-1, 3)
    print("cout %.1f ; pente %.2f ; y au trou %.3f" % (s.cost, np.degrees(sl), yt), "rms px", {i: round(float(np.sqrt((e[[O[o[1]][0] == i and o[1] != "Dge" for o in FA.OBS]] ** 2).mean())), 2) for i in IMS}, {k: round(float(np.sqrt((v ** 2).sum(1).mean())), 2) for k, v in b.items()})
    print("focales, distorsion", q[BASE + 6:BASE + 8].round(3), q[BASE + 14:BASE + 16].round(3))
    for n, p, d in zip(FA.NOMS, P, sd): o = F0["points"].get(n); print("%-7s %s mm +/- %s   (premier calcul : deplacement %s)" % (n, (p * 25.4).round(1), (d * 25.4).round(1), None if o is None else ((p - np.array(o)) * 25.4).round(1)))
    json.dump(dict(points=dict(zip(FA.NOMS, P.tolist())), roulis={"%s%+d" % c: float(x) for c, x in zip(FA.POSES, ph)}, recul={"%s%+d" % c: float(x) for c, x in zip(FA.POSES, sh)}, pente=float(sl), yt=float(yt), camN=q[BASE:BASE + 8].tolist(), camV=q[BASE + 8:].tolist()), open(V + "travail/faisceau2.json", "w"))
