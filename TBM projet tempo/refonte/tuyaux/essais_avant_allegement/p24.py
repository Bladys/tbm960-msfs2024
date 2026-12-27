import sys; sys.dont_write_bytecode = True
from atelier import *
sys.path.insert(0, MOI + "essais"); import neuf1 as N
from scipy.optimize import least_squares
INT = {"874": [(560,1204.3),(570,1212.5),(580,1227.5),(592.5,1240),(607.5,1246.3),(620,1243.8),(635,1230),(657.5,1210),(737.7,1093.3),(730,1123.3),(716.7,1150),(696.7,1171.7),(670,1200)],
       "876": [(519.5,1304.3),(532,1315),(539.5,1330),(552,1340),(562,1342),(574.5,1337.5),(594.5,1320),(614.5,1300)],
       "877": [(270,1352),(280,1364.5),(290,1379.5),(302.5,1385.8),(315,1385.8),(330,1378.3),(350,1359.5),(380,1332)],
       "906": [(829.5,1309.5),(839.5,1324.5),(854.5,1339.5),(874.5,1354.5),(889.5,1358.3),(904.5,1359),(919.5,1352),(942,1332),(967,1307),(1073.3,1140),(1072.7,1173.3),(1061.7,1206.7),(1047.3,1231.7),(1023.3,1256.7),(990,1288.3)]}
EXT = {"874": [(800,1100),(790,1146.7),(773.3,1183.3),(750,1210),(723.3,1236.7),(693.3,1263.3)],
       "877": [(503.2,1209.4),(498.8,1247.6),(487,1288.8),(472.4,1324.1),(454.7,1347.6),(425.3,1382.9),(395.9,1412.4)],
       "906": [(1156.7,1156.7),(1151.7,1190),(1140,1223.3),(1123.3,1250),(1093.3,1306.7),(1060,1338.3),(1026.7,1370),(993.3,1403.3)]}
BOUT = {"874": (535.8, 1221.8), "876": (495, 1320.5), "877": (242, 1366.5)}
Q = N._q2(); A0, A1 = H2S(np.array([N._l(Q, 0, -4.85, 0), N._l(Q, 0, -5.25, 0)]))
def axe(z, pas=.15):
    K1, K2, C = z[0:3], z[3:6], z[6:9]; R1, R2 = abs(z[9]), abs(z[10]); P = [A0]; pts = [A0, K1, K2, C]
    for i, R in ((1, R1), (2, R2)):
        a, b, c = pts[i-1], pts[i], pts[i+1]; u, v = norme(a - b), norme(c - b); an = math.acos(np.clip(u @ v, -1, 1)); d = min(R / math.tan(an / 2), .95 * np.linalg.norm(a - b), .95 * np.linalg.norm(c - b)); R = d * math.tan(an / 2); o = b + norme(u + v) * R / math.sin(an / 2); e0, e1 = norme(b + u * d - o), norme(b + v * d - o); w = math.acos(np.clip(e0 @ e1, -1, 1)); n = max(3, int(w * R / pas)); P += [o + R * (math.sin(w * (1 - t)) * e0 + math.sin(w * t) * e1) / math.sin(w) for t in np.linspace(0, 1, n + 1)]
    P.append(C); P = np.array(P); L = longueur(P); D = np.linspace(0, L[-1], int(L[-1] / pas) + 1); return np.array([np.interp(D, L, P[:, i]) for i in range(3)]).T
def bord(P, v, r, s):
    o = mire.oeil(v); T = norme_l(np.gradient(P, axis=0)); d = norme_l(P - o); n = norme_l(np.cross(T, d)); return pix(v, P + n * (r * s))[0]
norme_l = lambda A: A / np.linalg.norm(A, axis=1)[:, None]
def dist(q, L):
    b, sg = 1e9, 0
    a, c = L[:-1], L[1:]; u = c - a; t = np.clip(((q - a) * u).sum(1) / (u * u).sum(1), 0, 1); w = a + t[:, None] * u - q; e = np.linalg.norm(w, axis=1); k = int(e.argmin()); return float((u[k][0] * w[k][1] - u[k][1] * w[k][0]) / np.linalg.norm(u[k])) if e[k] > 0 else 0.0
PX = 400.0
def residus(z, r=.5, detail=False):
    P = axe(z); R = []; D = {}
    for s, M in ((1, INT), (-1, EXT)):
        for v, L in M.items():
            B = bord(P, v, r, s * S0); e = [dist(np.array(q, float), B) for q in L]; R += e; D[(v, "int" if s > 0 else "ext")] = np.round(e, 1).tolist()
    for v, q in BOUT.items(): e = (pix(v, P[-1:])[0][0] - np.array(q)); R += [.5 * e[0], .5 * e[1]]; D[(v, "bout")] = np.round(e, 1).tolist()
    R += [PX * (z[0] - 19.2), PX * (z[3] - 20.25), PX * (z[6] - 20.12)]                    # la profondeur est mal vue : on reste pres de l'ancien plan
    return D if detail else np.array(R)
S0 = 1
def plein(w): c = np.array(N._bas(w[6])); c = H2S(c[None])[0] if c[2] < 0 else c; c = c + np.array([0, w[9], 0]); return np.concatenate([w[:6], c, [w[7], w[8]]])
def res2(w, r=.5):
    e = residus(plein(w), r); k = len(e) - 3; g = np.array([12 * (w[0] - 19.2), 25 * (w[3] - 20.35), 60 * min(0, w[8] - 1.35), 25 * w[9]]); return np.concatenate([e[:k], g])
w0 = np.array([19.2, -3.97, 51.63, 20.35, -7.35, 48.7, 46.9, 2.8, 1.4, -.15]); s = least_squares(res2, w0, loss="soft_l1", f_scale=4); w = s.x; print("cout", round(s.cost, 1), w.round(2), "C", plein(w)[6:9].round(2))
for k, e in residus(plein(w), .5, True).items(): print("   ", k, e)
print("A0", A0.round(3), "A1", A1.round(3))
