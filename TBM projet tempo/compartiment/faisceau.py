"""cameras des quatre images de la video (compartiment moteur du vrai 960), sur mon capot + la porte de soute, puis points communs."""
import sys, os, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"]
import numpy as np, lignes as LI
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import cotes_fuselage as F
PC = LI.PC; A = LI.A; np.set_printoptions(precision=2, suppress=True, linewidth=180)
Z = lambda x0, y0, k: (lambda P: np.array([(x0 + x / k, y0 + y / k) for x, y in P]))
z854, z846, z934, z906 = Z(160, 60, 1.936), Z(200, 180, 2.111), Z(440, 300, 2.679), Z(300, 340, 2.374)
E = 3840 * 0 + .5833333 * 1172 / 1574                                   # pixels d'ecran par pixel de video
CX = {"854": (1920 - 1200) * E, "846": (1920 - 1900) * E, "934": (1920 - 1900) * E, "906": (1920 - 1500) * E}; CY = 1080 * E
AR = {"854": z854([(1450,65),(1385,98),(1330,145),(1280,205),(1235,270),(1205,335),(1180,410),(1163,480),(1152,560),(1145,640),(1138,740),(1135,850),(1136,960),(1138,1080),(1144,1200),(1150,1330),(1157,1480),(1165,1620)]),
      "846": z846([(1355,53),(1290,80),(1230,115),(1185,155),(1150,200),(1120,250),(1095,310),(1080,370),(1070,440),(1063,520),(1058,610),(1055,720),(1055,830),(1058,940),(1063,1050),(1070,1160),(1078,1260),(1086,1335),(1093,1420),(1102,1510),(1113,1600)]),
      "934": z934([(1077,100),(1020,135),(975,185),(945,230),(920,285),(905,330),(893,390),(882,470),(873,560),(867,660),(864,780),(863,900),(864,1020),(867,1140),(871,1250),(876,1330)])}
BAS = {"854": z854([(350,1415),(500,1490),(700,1567),(900,1637),(1080,1697)]), "846": z846([(50,1062),(200,1105),(400,1160),(600,1215),(800,1266),(1000,1316),(1086,1338)]),
       "934": z934([(60,1178),(200,1203),(400,1240),(600,1280),(800,1318),(873,1333)]), "906": z906([(380,1175),(600,1250),(800,1310),(1000,1370),(1150,1418)])}
AVT = {"854": z854([(575,520),(480,530),(400,548),(300,585),(200,640),(130,705),(75,780),(45,850),(33,920),(30,1000),(32,1080),(35,1135)]),
       "906": z906([(690,95),(600,108),(500,127),(400,155),(320,188),(250,230),(190,285),(140,345),(105,410),(78,480),(60,550),(50,630),(47,700),(47,770),(50,840)])}
SOU = {"854": z854([(1548,357),(1480,375),(1420,410),(1380,450),(1345,505),(1325,560),(1313,610),(1306,680),(1303,760),(1302,850),(1303,960),(1306,1080),(1308,1200),(1313,1300),(1320,1420),(1328,1550),(1337,1700)]),
       "846": z846([(1355,347),(1310,367),(1265,400),(1235,435),(1213,480),(1203,530),(1199,600),(1196,680),(1196,780),(1199,880),(1201,960),(1207,1080),(1214,1200),(1226,1340),(1240,1480),(1255,1600)]),
       "934": z934([(1077,455),(1045,480),(1030,510),(1022,545),(1018,600),(1016,700),(1015,820),(1016,930),(1018,1050),(1021,1200),(1026,1350),(1035,1500)])}
def pts(**k): return {n: (f(np.array([p]).reshape(-1, 2).tolist())[0]) for n, (f, p) in k.items()}
COM = {                                                               # points communs : nom -> {image: pixel}
 "event_bout": {"854": z854([(662,1105)])[0], "846": z846([(617,886)])[0], "934": z934([(328,885)])[0], "906": z906([(1367,968)])[0]},
 "event_pied": {"854": z854([(705,1097)])[0], "846": z846([(650,881)])[0], "934": z934([(362,885)])[0], "906": z906([(1425,958)])[0]},
 "boite_av_haut": {"854": z854([(583,985)])[0], "846": z846([(535,790)])[0], "934": z934([(224,783)])[0], "906": z906([(1197,768)])[0]},
 "bourrelet_haut": {"854": z854([(725,1050)])[0], "846": z846([(668,838)])[0], "934": z934([(382,840)])[0], "906": z906([(1455,893)])[0]},
 "pli_bas": {"854": z854([(728,1365)])[0], "846": z846([(678,1090)])[0], "934": z934([(387,1095)])[0], "906": z906([(1470,1310)])[0]},
 "fleche": {"854": z854([(1160,808)])[0], "846": z846([(1083,649)])[0], "934": z934([(896,675)])[0]},
 "charn_av": {"854": z854([(592,512)])[0], "846": z846([(381,362)])[0], "906": z906([(715,100)])[0]},
 "bielle_haut": {"854": z854([(505,775)])[0], "846": z846([(403,617)])[0], "906": z906([(880,478)])[0]},
 "tige_pressostat": {"854": z854([(677,705)])[0], "846": z846([(615,566)])[0], "906": z906([(1353,425)])[0]},
 "vanne_bas": {"854": z854([(550,990)])[0], "846": z846([(455,790)])[0], "906": z906([(970,765)])[0]},
 "coude_u": {"854": z854([(140,1025)])[0], "846": z846([(18,790)])[0], "906": z906([(207,730)])[0]},
 "boite_oils_coin": {"854": z854([(548,652)])[0], "846": z846([(437,512)])[0], "906": z906([(895,350)])[0]},
}
def dense(C, n=300):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, C[:, i]) for i in range(3)], 1)
def anneau(a, s, y0, y1=None):
    d = np.asarray(PC.demi(s)); return d
def ecart(P, C):
    a, b = C[:-1], C[1:]; d = b - a; l = (d ** 2).sum(1) + 1e-12; t = np.clip(((P[:, None] - a) * d).sum(2) / l, 0, 1); v = P[:, None] - (a + t[..., None] * d); r = np.linalg.norm(v, axis=2); j = r.argmin(1); return v[np.arange(len(P)), j]
k, C = F.contour("soute") if "soute" in F.NOMS else F.contour([n for n in F.NOMS if "outh" in n.lower() or "sout" in n.lower() or "coff" in n.lower()][0]); SOUTE = k.point(C, 0.0); SOUTE = np.vstack([SOUTE, SOUTE[:1]])
def section(s):
    d = np.asarray(PC.demi(s)); return d
IM = ["934", "846", "854", "906"]; NC = 7; NOM = list(COM)
SG = np.linspace(28.5, 33.5, 11); SEC = {round(float(s), 3): dense(np.c_[section(s), np.zeros(len(section(s)))], 260)[:, :2] for s in SG}
def anneau_av(s):
    s = float(np.clip(s, SG[0], SG[-1])); i = min(int((s - SG[0]) / (SG[1] - SG[0])), len(SG) - 2); w = (s - SG[i]) / (SG[i + 1] - SG[i]); d = SEC[round(float(SG[i]), 3)] * (1 - w) + SEC[round(float(SG[i + 1]), 3)] * w; return np.c_[d, A(s) - .03 * d[:, 1]]
AR3 = {}; 
for s in np.linspace(68.3, 70.8, 6): d = dense(np.c_[section(s), np.zeros(len(section(s)))], 260)[:, :2]; AR3[round(float(s), 3)] = d
SK = np.array(sorted(AR3))
def anneau_ar(s):
    s = float(np.clip(s, SK[0], SK[-1])); i = min(int((s - SK[0]) / (SK[1] - SK[0])), len(SK) - 2); w = (s - SK[i]) / (SK[i + 1] - SK[i]); d = AR3[SK[i]] * (1 - w) + AR3[SK[i + 1]] * w; return np.c_[d, np.full(len(d), A(s))]
SB = np.linspace(31, 70, 14); SDB = {i: np.asarray(PC.demi(s)) for i, s in enumerate(SB)}
def arete_bas(y0, y1, sar):
    """arete du bas de l'ouverture : y0 a s 31.5, y1 a s 69.3."""
    out = []
    for i, s in enumerate(SB):
        if s > sar + .2: break
        y = y0 + (y1 - y0) * (s - 31.5) / 37.8; d = SDB[i]; o = np.argsort(d[:, 1]); m = d[o]; m = m[np.r_[True, np.diff(m[:, 1]) > 1e-9]]; bas = m; out.append((np.interp(y, bas[:, 1], bas[:, 0]), y, A(s)))
    return np.array(out)
def proj(q, X, im):
    Xc = Rot.from_rotvec(q[:3]).as_matrix() @ (np.asarray(X, float) - q[3:6]).T; f = np.exp(q[6]); return np.stack([CX[im] + f * Xc[0] / Xc[2], CY + f * Xc[1] / Xc[2]], 1)
def regarde(C, V, f):
    z = np.asarray(V, float) - C; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x); return np.r_[Rot.from_matrix(np.stack([x, y, z])).as_rotvec(), C, np.log(f)]
# parametres de structure : sar, sav, y0, y1
ST0 = np.array([69.6, 31.8, -5.9, -6.9])
def residus(p, ims, detail=False, communs=True):
    st = p[:4]; cams = {im: p[4 + NC * i:4 + NC * (i + 1)] for i, im in enumerate(ims)}; X = p[4 + NC * len(ims):].reshape(-1, 3) if communs else None; R = {}
    ar = anneau_ar(st[0]); av = anneau_av(st[1]); ba = arete_bas(st[2], st[3], st[0])
    for im in ims:
        q = cams[im]
        if im in AR: R[im, "ar"] = ecart(AR[im], proj(q, ar, im))
        if im in SOU: R[im, "soute"] = ecart(SOU[im], proj(q, SOUTE, im))
        if im in AVT: R[im, "av"] = ecart(AVT[im], proj(q, av, im))
        R[im, "bas"] = ecart(BAS[im], proj(q, ba, im))
    if communs:
        for j, n in enumerate(NOM):
            for im in ims:
                if im in COM[n]: R[im, "p:" + n] = 1.0 * (proj(cams[im], X[j:j + 1], im) - COM[n][im])
    if detail: return R
    a = np.concatenate([v.ravel() for v in R.values()]); pr = [(st[0] - 69.6) / .5, (st[1] - 31.8) / 1.0] + [(cams[im][6] - np.log(1300)) / .25 for im in ims]; return np.r_[a, pr]
def bilan(R):
    for (im, n), v in R.items(): e = np.linalg.norm(v.reshape(-1, 2), axis=1); print("  ", im, "%-18s" % n, "rms %.2f max %.2f" % (np.sqrt((e ** 2).mean()), e.max()))
if __name__ == "__main__":
    best = {}
    for im in ("934", "846", "854"):
        b = None
        for cx in (70, 110, 150):
            for ca in (-95, -75, -60, -45):
                for f in (900, 1400):
                    q0 = regarde(np.array([cx, 8.0, ca]), np.array([22, 0, -62.0]), f); p0 = np.r_[ST0, q0]
                    try: s = least_squares(residus, p0, args=([im], False, False), loss="soft_l1", f_scale=1.5, max_nfev=80, x_scale=np.r_[.3, .3, .3, .3, .05, .05, .05, 5, 5, 5, .1])
                    except Exception as e: continue
                    if b is None or s.cost < b.cost: b = s
        best[im] = b; q = b.x[4:]; print(im, "cout %.1f" % b.cost, "structure", b.x[:4], "camera", q[3:6], "f %.0f" % np.exp(q[6])); bilan(residus(b.x, [im], True, False))
    np.savez(os.path.join(D, "cams1.npz"), **{im: b.x for im, b in best.items()})
