# -*- coding: utf-8 -*-
"""Places des boutons du volant : calcul d'ensemble sur 3 photos x 2 volants (corps rigide, miroir, roulis et enfoncement propres a chaque photo).
Repere local p : axes de H (x gauche, y haut, a nez), origine sur l'axe du tube a a = -120,0 ; pouces."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from mes import *
from scipy.optimize import least_squares
O = dict(Dge=("D", 1, 1240, 1870, 5), Dgi=("D", 1, 1880, 1870, 5), Ddi=("D", -1, 2960, 1870, 5), Dde=("D", -1, 3520, 1870, 5), Ege=("E", 1, 1860, 1270, 2.4), Egi=("E", 1, 2860, 1400, 2.4), Edi=("E", -1, 3860, 1880, 3.6), Ede=("E", -1, 4160, 1860, 3.4),
  Age=("A", 1, 1260, 1760, 4), Agi=("A", 1, 2140, 1800, 4), Adi=("A", -1, 3660, 1790, 4), Ade=("A", -1, 4510, 1820, 3.6), bDg=("D", 1, 1530, 2140, 5), bDd=("D", -1, 3210, 2140, 5), bEg=("E", 1, 2560, 2000, 2.8), bEd=("E", -1, 4200, 2220, 5), bAg=("A", 1, 1670, 2160, 3.8), bAd=("A", -1, 4030, 2200, 3.6))
def px(c, q): im, k, x0, y0, z = O[c]; q = np.atleast_2d(np.asarray(q, float)); return np.array([x0, y0]) + q / z
def ell(q):
    """centre d'une ellipse au mieux"""
    q = np.asarray(q, float); m = q.mean(0); s = q.std(); u = (q - m) / s; A = np.c_[u[:, 0] ** 2, u[:, 0] * u[:, 1], u[:, 1] ** 2, u[:, 0], u[:, 1]]; a, b, c, d, e = np.linalg.lstsq(A, np.ones(len(u)), rcond=None)[0]; x = np.linalg.solve([[2 * a, b], [b, 2 * c]], [-d, -e]); return x * s + m
PLAT = {  # contours des platines
 "disc": dict(Dge=[(125,575),(165,640),(265,677),(370,640),(437,520),(420,445),(330,402),(250,415),(160,500)], Dde=[(783,530),(800,460),(880,430),(980,445),(1060,510),(1092,590),(1060,660),(980,690),(880,670),(810,600)], Ege=[(468,470),(480,405),(530,362),(500,535),(560,600),(640,660),(720,692),(790,690),(845,655),(870,600)], Age=[(250,518),(330,520),(410,590),(420,650),(390,740),(320,810),(230,835),(140,805),(80,760)], Ade=[(835,610),(850,550),(910,505),(990,497),(1080,525),(1140,590),(1155,660),(1130,735),(1060,780),(990,785),(910,760),(850,700)]),
 "cws": dict(Dge=[(130,870),(160,800),(235,745),(330,722),(400,752),(418,805),(395,870),(330,930),(235,962),(160,935)], Dde=[(798,830),(820,770),(910,748),(1000,775),(1060,840),(1083,900),(1060,965),(990,990),(890,960),(820,895)], Ege=[(830,800),(845,760),(880,748),(950,762),(1020,800),(1090,860),(1140,920),(1157,980),(1130,1022),(1060,1015),(980,970),(900,900),(850,840)], Age=[(115,1010),(125,980),(180,930),(280,897),(370,925),(413,990),(405,1060),(370,1120)], Ade=[(812,940),(830,880),(890,848),(960,848),(1040,885),(1090,940),(1105,1010),(1080,1070),(1020,1100),(950,1100),(880,1065),(830,1005)]),
 "chk": dict(Dgi=[(155,370),(215,205),(270,187),(350,190),(420,240),(455,330),(432,400),(370,450),(290,465),(205,430)], Ddi=[(405,350),(420,270),(470,215),(545,198),(630,220),(690,285),(702,345),(680,420),(640,465),(570,485),(490,465),(425,410)], Egi=[(425,210),(413,290),(430,360),(470,420),(535,453),(590,440),(480,157),(530,170)], Agi=[(175,390),(190,310),(250,240),(330,217),(420,240),(480,310),(493,390),(470,460),(420,520),(340,540),(250,515),(195,460)], Adi=[(615,395),(640,310),(710,260),(800,243),(890,265),(950,340),(962,420),(940,490),(880,545),(800,570),(710,550),(640,490)]),
 "idt": dict(Dgi=[(490,540),(510,470),(560,420),(640,398),(730,420),(778,470),(787,540),(750,610),(700,655),(640,673),(560,655),(505,605)], Ddi=[(65,500),(90,440),(130,412),(190,403),(270,425),(330,480),(365,560),(340,630),(290,665),(230,675),(150,645),(85,570)], Agi=[(560,690),(575,600),(640,535),(730,513),(820,535),(880,600),(897,680),(870,760),(800,815),(720,835),(640,815),(580,760)], Adi=[(185,660),(200,580),(260,520),(340,500),(430,520),(505,580),(538,660),(525,740),(470,795),(385,820),(290,800),(215,740)]),
 "tim": dict(Dgi=[(368,870),(385,800),(440,740),(520,715),(600,740),(632,800),(615,870),(560,925),(470,950),(400,930)], Ddi=[(213,800),(240,745),(320,722),(400,750),(455,810),(475,870),(450,935),(370,965),(290,940),(230,870)], Egi=[(1045,640),(1060,612),(1100,610),(1160,630),(1220,680),(1260,740),(1262,785),(1230,803),(1170,785),(1110,740),(1060,690)], Agi=[(433,1050),(460,960),(520,905),(600,888),(680,915),(725,980),(728,1040),(700,1110),(640,1160),(570,1178),(490,1160),(445,1110)], Adi=[(333,1030),(350,960),(410,905),(490,885),(570,920),(620,985),(636,1060),(615,1130),(560,1175),(500,1180),(420,1155),(355,1090)])}
PTS = {  # points : (x, y, sigma en pixels d'origine)
 "disc_b": dict(Dge=(243,497,1), Dde=(975,522,1), Ege=(728,437,1.5), Age=(203,650,1), Ade=(1040,617,1)), "cws_b": dict(Dge=(262,828,3), Dde=(958,860,2), Ege=(1017,850,4), Age=(240,1025,2), Ade=(980,960,1.5), Ede=(1015,550,5)),
 "trim_b": dict(Dge=(660,322,1.5), Dde=(540,350,1.5), Ege=(1200,215,1.5), Age=(680,470,1.5), Ade=(593,417,1.5)),
 "chk_b": dict(Dgi=(265,322,1), Ddi=(587,338,1), Egi=(568,280,1.5), Agi=(307,390,1), Adi=(823,415,1), Edi=(740,295,5)), "idt_b": dict(Dgi=(625,490,1), Ddi=(227,500,1), Egi=(1074,395,1.5), Agi=(710,640,1), Adi=(380,625,1), Edi=(890,440,6)), "tim_b": dict(Dgi=(490,805,1.5), Ddi=(355,820,1.5), Egi=(1187,672,2), Agi=(567,1018,1.5), Adi=(503,1022,1.5), Edi=(1100,725,5)),
 "chk_v1": dict(Dgi=(400,335,1.5), Ddi=(453,333,1.5), Agi=(462,385,1.2), Adi=(668,403,1.2)), "chk_v2": dict(Dgi=(165,325,1.5), Ddi=(685,340,1.5), Agi=(195,377,1.2), Adi=(943,412,1.2), Egi=(447,290,2)),
 "idt_v1": dict(Dgi=(760,507,1.5), Ddi=(92,517,1.5), Agi=(868,667,1.2), Adi=(222,642,1.2)), "idt_v2": dict(Dgi=(508,515,1.5), Ddi=(330,522,1.5), Agi=(583,663,1.2), Adi=(512,655,1.2), Egi=(975,433,2)),
 "tim_v1": dict(Dgi=(607,817,1.5), Ddi=(232,828,1.5), Agi=(692,1033,1.2), Adi=(358,1025,1.2)), "tim_v2": dict(Dgi=(387,842,1.5), Ddi=(447,850,1.5), Agi=(458,1025,1.2), Adi=(607,1035,1.2)),
 "cws_v1": dict(Dde=(1042,853,1.5), Ade=(1082,970,1.2), Age=(130,1025,2), Ege=(878,868,2)), "cws_v2": dict(Dde=(823,870,1.5), Ade=(838,970,1.2), Age=(380,1053,2), Ege=(1105,892,2)),
 "disc_v1": dict(Ade=(1137,635,1.5), Age=(100,658,1.5), Ege=(545,480,2)), "disc_v2": dict(Ade=(877,628,1.5), Age=(372,672,2))}
LOG = {  # coins des lettres, non mis en miroir
 "T1": dict(bDg=(288,320), bDd=(312,340), bEg=(403,375), bAg=(288,322), bAd=(303,280)), "T2": dict(bDg=(273,357), bDd=(300,373), bEg=(401,413), bAg=(275,358), bAd=(290,315)), "T3": dict(bDg=(342,420), bDd=(372,437), bEg=(487,494), bAg=(346,430), bAd=(360,384)), "T4": dict(bDg=(383,420), bDd=(408,437), bEg=(524,490), bAg=(385,430), bAd=(396,384)),
 "B1": dict(bDg=(494,418), bDd=(525,438), bEg=(627,479), bAg=(508,437), bAd=(518,388)), "T5": dict(bDg=(522,320), bDd=(547,340), bEg=(620,353), bAg=(532,332), bAd=(541,290)), "M1": dict(bDg=(983,412), bDd=(1012,438), bEg=(1048,436), bAg=(1018,455), bAd=(1018,411), bEd=(500,435)), "M2": dict(bDg=(942,412), bDd=(972,438), bEg=(1015,437), bAg=(980,455), bAd=(982,409)),
 "M3": dict(bDg=(750,417), bDd=(778,437), bEg=(852,455), bAg=(775,446), bAd=(779,401)), "M4": dict(bDg=(846,413), bDd=(872,438), bEg=(934,447), bAg=(877,450), bAd=(880,404))}
OBS = []
for n, d in PLAT.items():
    for c, q in d.items(): OBS.append((n + "_p", c, px(c, ell(q))[0], {"D": 1.2, "E": 3., "A": 1.5}[O[c][0]], True))
for n, d in PTS.items():
    for c, q in d.items(): OBS.append((n, c, px(c, q[:2])[0], q[2], True))
for n, d in LOG.items():
    for c, q in d.items(): OBS.append((n, c, px(c, q)[0], 1.0 if O[c][0] != "E" else 1.5, False))
NOMS = sorted({o[0] for o in OBS}); IND = {n: i for i, n in enumerate(NOMS)}; IMS = "DEA"
def axe(sl): v = np.array([0, np.tan(sl), -1.]); return v / np.linalg.norm(v)
XC, YT, SL = 12.55, 7.53, np.radians(7.0)
def pose(p, cote, ph, s, sl, yt):
    """points locaux -> H ; cote +1 volant gauche, -1 droit ; ph roulis (rad, + : le haut va vers la gauche de l'avion, x+) ; s recul vers le pilote (in)"""
    v = axe(sl); M = Rot.from_rotvec(-ph * v).as_matrix(); c0 = np.array([cote * XC, yt + np.tan(sl) * 5.75, -120.0]); return c0 + s * v + np.atleast_2d(p) @ M.T
POSES = [(im, k) for im in IMS for k in (1, -1)]            # une pose par photo et par volant ; recul du volant gauche de D = 0
def dep(q): n = len(NOMS); return q[:3 * n].reshape(-1, 3), q[3 * n:3 * n + 6], np.r_[0, q[3 * n + 6:3 * n + 11]], q[3 * n + 11], q[3 * n + 12]
def res(q, brut=False):
    P, ph, s, sl, yt = dep(q); r = []
    for n, c, uv, sg, mir in OBS:
        im, k = O[c][:2]; i = POSES.index((im, k)); p = P[IND[n]] * ([k, 1, 1] if mir else [1, 1, 1]); e = pH(im, pose(p, k, ph[i], s[i], sl, yt))[0] - uv; r.append(e if brut else np.arctan(e / sg / 4) * 4)
    if brut: return np.array(r)
    b = P[[IND[k] for k in ("T3", "T4", "B1", "M1", "M2", "M3", "M4")]]; h = P[[IND[k] for k in ("T1", "T5")]]
    pri = [(b[:, 1] - b[:, 1].mean()) / .01, (h[:, 1] - h[:, 1].mean()) / .01]; L = P[[IND[k] for k in LOG]]; G = np.c_[L[:, :2], np.ones(len(L))]; f = np.linalg.lstsq(G, L[:, 2], rcond=None)[0]; pri += [(G @ f - L[:, 2]) / .01, [f[0] / .01]]     # lettres : ligne de base horizontale, dans un plan sans devers
    return np.concatenate([np.ravel(r)] + [np.ravel(x) for x in pri] + [[(sl - SL) / np.radians(.5), (yt - YT) / .04], [(ph[2 * i] - ph[2 * i + 1]) / .02 for i in range(3)], [(s[2 * i] - s[2 * i + 1]) / .15 for i in range(3)]])
if __name__ == "__main__":
    G = dict(disc=(5.4, 3.6, .1), cws=(5.2, 2.8, -.3), trim=(4.1, 4.2, .2), chk=(-3.8, 4.5, .9), idt=(-5.1, 4.3, 0), tim=(-4.8, 3.4, -.5)); P0 = np.array([G.get(n.split("_")[0], (0, .3, 0)) for n in NOMS], float)
    for n, u in zip(("T1", "T2", "T3", "T4", "B1", "T5", "M1", "M2", "M3", "M4"), (1.1, 1.1, .9, .8, .4, .4, -1.1, -1, -.4, -.7)): P0[IND[n]] = (u, .4 + .2 * (n in ("T1", "T5")), 0)
    s = least_squares(res, np.r_[P0.ravel(), np.zeros(11), SL, YT], x_scale=np.r_[np.full(P0.size, .1), [.05] * 6, [.1] * 5, .01, .02], max_nfev=300); P, ph, sh, sl, yt = dep(s.x); r = res(s.x, True); e = np.linalg.norm(r, axis=1)
    J = s.jac; cov = np.linalg.pinv(J.T @ J) * max(1, 2 * s.cost / (len(s.fun) - len(s.x))); sd = np.sqrt(np.diag(cov))
    print("cout %.1f ; pente %.2f deg ; y au trou %.3f" % (s.cost, np.degrees(sl), yt), {"%s%+d" % POSES[i]: ("roulis %.2f deg" % np.degrees(ph[i]), "recul %.2f in" % sh[i]) for i in range(6)}); print("rms px", {im: round(float(np.sqrt((e[[O[o[1]][0] == im for o in OBS]] ** 2).mean())), 2) for im in IMS})
    for n in NOMS: i = IND[n]; print("%-8s mm : x %7.1f y %7.1f a %7.1f  +/- %.1f %.1f %.1f | px" % (n, *(P[i] * 25.4), *(sd[3 * i:3 * i + 3] * 25.4)), {o[1]: np.round(r[j], 1).tolist() for j, o in enumerate(OBS) if o[0] == n})
    json.dump(dict(points={n: P[IND[n]].tolist() for n in NOMS}, sd={n: sd[3 * IND[n]:3 * IND[n] + 3].tolist() for n in NOMS}, roulis={"%s%+d" % k: v for k, v in zip(POSES, ph.tolist())}, recul={"%s%+d" % k: v for k, v in zip(POSES, sh.tolist())}, pente=float(sl), yt=float(yt)), open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/travail/faisceau_volant.json", "w"), indent=0)
