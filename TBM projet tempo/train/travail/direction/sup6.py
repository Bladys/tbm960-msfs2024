"""sup6.py <nom,...> [npz] [k] [f] : calage general (cercles, points, silhouettes de cylindres) puis superposition en trois bandes."""
from trace import *
import sup5
from sup5 import cercle3, trois
from geo_np import repere_np, M4
t2h = np.asarray(K.T2H, float)
def tr(M, p): return (M @ np.r_[np.asarray(p, float), 1])[:3]
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
UYv = np.array([0, 1.0, 0])
# --- reperes locaux des pieces (T pour ce qui entoure la jambe, H pour le relais et le tube)
def en_T(p): return H2T[:3, :3] @ np.asarray(p, float) + H2T[:3, 3]
Av, Bb = np.array(K.BIELLE_DIR_AV, float), np.array(K.RELAIS_B, float); u = nrm(Bb - Av); LB = np.linalg.norm(Bb - Av); ya = np.array(K.dt(0, 1, 0), float); ya = ya - (ya @ u) * u; yb = UYv - u[1] * u
M1, M2 = repere_np(Av, u, ya), repere_np(Bb, -u, yb)
Ah, Bh = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); d_ = nrm(Bh - Ah); up = UYv - d_[1] * d_; MT = repere_np(Ah, d_, up); LT = np.linalg.norm(Bh - Ah); NT = repere_np(Bh, -d_, up)
YL, zb = K.DIR_LIAISON["y"], K.DIR_ARBRE["z"] + K.DIR_LIAISON["bras"]; fx, fy, fz = K.AMORT["fixe"]; YBr = getattr(K, "Y_BRIDE", K.Y_SOMMET) + .012
xa, za, (y0a, y1a), ra = K.DIR_ARBRE["x"], K.DIR_ARBRE["z"], K.DIR_ARBRE["y"], K.DIR_ARBRE["r"]
CAL = {
 "liaison": dict(photo="steer4_00", noms=["DIR_BIELLE_LIAISON"], repere="T", vues=[(0, 1, .25), (0, 1, -.25)], cadre=(0, 300, 950, 400), pts=[((7.2, YL + .42, zb), (37.7, 358.3)), ((-7.2, YL + .42, zb), (904.8, 358))], cercles=[], sils=[((0, YL, zb), (1, 0, 0), .32, 1, 335, 371)], k=2),
 "liaison2": dict(photo="steer3_21", noms=["DIR_BIELLE_LIAISON"], repere="T", vues=[(0, 1, .25), (0, 1, -.25)], cadre=(0, 300, 950, 400), pts=[((7.2, YL + .42, zb), (40.5, 361)), ((-7.2, YL + .42, zb), (904.6, 361.5))], cercles=[], sils=[((0, YL, zb), (1, 0, 0), .32, 1, 326, 364)], k=2),
 "bielle": dict(photo="steer3_20", noms=["DIR_BIELLE"], repere="H", vues=[tuple(M1[:3, 1] + .3 * M1[:3, 0]), tuple(M1[:3, 1] - .3 * M1[:3, 0]), tuple(-M1[:3, 1] + .3 * M1[:3, 0]), tuple(-M1[:3, 1] - .3 * M1[:3, 0])], cadre=(50, 10, 870, 700), cercles=[], sils=[],
      pts=[(tr(M2, (.28, 0, 0)), (829.8, 638.9)), (tr(M2, (-.38, 0, 0)), (806.6, 669.5)), (tr(M2, (0, 0, 1.0)), (782.7, 614.4)), (tr(M1, (0, 0, 1.0)), (127.9, 81)), (tr(M1, (0, 0, 0)), (98, 55))], k=1.7),
 "tube": dict(photo="steer4_01", noms=["DIR_TUBE_RESSORT"], repere="H", vues=[tuple(MT[:3, 0]), tuple(-MT[:3, 0])], cadre=(110, 20, 850, 700), cercles=[], sils=[], pts=[(tr(NT, (.5, 0, 0)), (137.4, 45.8)), (tr(NT, (-.5, 0, 0)), (137.4, 45.8)), (tr(MT, (.4, 0, 0)), (814.5, 665.8)), (tr(MT, (-.4, 0, 0)), (814.5, 665.8))], larg=[(tr(MT, (0, 0, 8.27)), MT[:3, 2], .86, 52.9), (tr(NT, (0, 0, 3.0)), NT[:3, 2], .675, 34.3)], k=1.9),
 "fourche": dict(photo="steer4_11", noms=["DIR_TUBE_RESSORT"], repere="H", vues=[tuple(NT[:3, 0]), tuple(-NT[:3, 0])], cadre=(80, 200, 950, 470), pts=[], face=[(tr(NT, (0, 0, 2.544)), NT[:3, 2], .675, (580, 343))], cercles=[(tr(NT, (.47, 0, 0)), NT[:3, 0], .18, (155, 212, 322, 377))], sils=[(tr(NT, (0, 0, 2.6)), NT[:3, 2], .675, 1, 238.8, 434.4), (tr(NT, (0, 0, 5.0)), NT[:3, 2], .675, 1, 238.8, 434.4)], k=1.6),
 "arbre": dict(photo="steer4_20", noms=["DIR_ARBRE_G"], repere="T", vues=[(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)], cadre=(30, 260, 920, 390), cercles=[], pts=[], face=[((xa, y0a, za), (0, 1, 0), ra, (49, 328)), ((xa, y0a + 1.91, za), (0, 1, 0), ra, (305, 326)), ((xa, y0a + 4.53, za), (0, 1, 0), ra, (660, 324)), ((xa, y1a, za), (0, 1, 0), ra, (904, 321))], sils=[((xa, y0a + .3, za), (0, 1, 0), ra, 1, 287, 371), ((xa, y1a - .3, za), (0, 1, 0), ra, 1, 283, 357)], k=2),
 "socle": dict(photo="shimmy_10", noms=["DIR_SHIMMY_SOCLE"], repere="T", vues=[(.5, .35, 1), (-.5, .35, 1), (.5, .35, -1), (-.5, .35, -1)], cadre=(220, 80, 740, 580), pts=[((fx - .79, YBr + .28, fz + .21), (308, 480))], cercles=[((fx + .65, YBr + .28, fz + .61), (0, 1, 0), .10, (624.6, 684, 467, 492)), ((fx, fy + .425, fz), (0, 1, 0), .215, (426.5, 524.5, 91, None))], sils=[((fx, YBr + .60, fz), (0, 1, 0), .265, 0, 414, 535.6), ((fx, fy + .05, fz), (0, 1, 0), .21, 0, 426.5, 522.5)], k=1.6),
 "socle2": dict(photo="shimmy_11", noms=["DIR_SHIMMY_SOCLE"], repere="T", vues=[(.5, .35, 1), (-.5, .35, 1), (.5, .35, -1), (-.5, .35, -1)], cadre=(230, 80, 770, 610), pts=[((fx - .79, YBr + .28, fz + .21), (675, 492))], cercles=[((fx + .23, YBr + .28, fz - .79), (0, 1, 0), .10, (289, 356, 479, 506)), ((fx, fy + .425, fz), (0, 1, 0), .215, (448, 551, 91, None))], sils=[((fx, YBr + .60, fz), (0, 1, 0), .265, 0, 432, 558.4), ((fx, fy + .05, fz), (0, 1, 0), .21, 0, 447.7, 549)], k=1.6),
}
YH = K.DIR_CAME["y"][1] + .20; yo = K.DIR_BAGUE["y"]
CAL["doigt"] = dict(photo="shimmy_00", noms=["DIR_SHIMMY_DOIGT"], repere="T", vues=[(0, 1, 0), (.5, 1, 0), (-.5, 1, 0), (0, 1, .5), (0, 1, -.5)], cadre=(280, 130, 670, 610), sils=[], pts=[], cercles=[((-1.351, YH, 1.090), (0, 1, 0), .195, (325, 407, 307, 374)), ((-1.751, YH, .689), (0, 1, 0), .195, (413, 501, 211, 288)), ((-1.28, K.AMORT["mobile"][1] + .345, .23), (0, 1, 0), .165, (551, 641, 532, None))], k=1.6)
CAL["bague"] = dict(photo="caps_00", noms=["DIR_BAGUE_TETE"], repere="T", vues=[(0, 1, 0)], cadre=(170, 30, 810, 660), sils=[], cercles=[((0, yo[1] - .012, 0), (0, 1, 0), 2.09, (195, 784, 46, 634)), ((0, yo[1] - .012, 0), (0, 1, 0), 1.36, (304, 673, 156, 525))], pts=[((-1.751, yo[1] - .02, .689), (473, 80)), ((-1.351, yo[1] - .02, 1.090), (401, 114)), ((.253, yo[1] - .02, -1.708), (694, 444)), ((1.695, yo[1] - .02, .271), (376, 544))], k=1.4)
def caler(c, f=F):
    def res(q):
        T = []; C = centre(q)
        for ce, n, r, cad in c["cercles"]:
            p = proj(cercle3(ce, n, r), q, f); v = (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()); T += [a - b for a, b in zip(v, cad) if b is not None]
        for p3, p2 in c["pts"]: T += list(proj(np.array([p3], float), q, f)[0] - np.array(p2, float))
        for ce, d, r, i, a, b in c["sils"]:
            ce = np.asarray(ce, float); d = nrm(d); v = ce - C; n = nrm(np.cross(d, v)); L2 = v - (v @ d) * d; di = np.linalg.norm(L2); w = L2 / di; s = r / di; P = [ce - w * r * s + e * n * r * np.sqrt(max(0, 1 - s * s)) for e in (1, -1)]; t = sorted(proj(np.array(P), q, f)[:, i]); T += [t[0] - a, t[1] - b]
        for ce, d, r, larg in c.get("larg", []):
            ce = np.asarray(ce, float); d = nrm(d); v = ce - C; n = nrm(np.cross(d, v)); L2 = v - (v @ d) * d; di = np.linalg.norm(L2); w = L2 / di; s = r / di; p = proj(np.array([ce - w * r * s + e * n * r * np.sqrt(max(0, 1 - s * s)) for e in (1, -1)]), q, f); T.append(np.linalg.norm(p[0] - p[1]) - larg)
        for ce, d, r, p2 in c.get("face", []):                                 # point de la generatrice la plus proche de la camera
            ce = np.asarray(ce, float); d = nrm(d); v = ce - C; L2 = v - (v @ d) * d; T += list(proj(np.array([ce - r * L2 / np.linalg.norm(L2)]), q, f)[0] - np.array(p2, float))
        return np.array(T, float)
    C3 = np.array([x[0] for x in c["cercles"]] + [x[0] for x in c["pts"]] + [x[0] for x in c["sils"]] + [x[0] for x in c.get("larg", [])] + [x[0] for x in c.get("face", [])], float); m = C3.mean(0); L = []
    for vue in c["vues"]:
        for r in range(0, 360, 30):
            q = np.array(depart(vue, 10, r), float); q[3:6] -= Ro.from_rotvec(q[:3]).apply(m)
            try: s = least_squares(res, q, loss="soft_l1", f_scale=3, max_nfev=300)
            except Exception: continue
            z = Ro.from_rotvec(s.x[:3]).apply(C3)[:, 2] + s.x[5]
            if (z > .5).all(): L.append((s.cost, s.x))
    L.sort(key=lambda a: a[0]); U = []
    for a, x in L:
        if all(np.linalg.norm(centre(x) - centre(y)) > .3 for _, y in U): U.append((a, x))
    return U, res
if __name__ == "__main__":
    f = sys.argv[2] if len(sys.argv) > 2 else "tout.npz"; kk = float(sys.argv[3]) if len(sys.argv) > 3 else 0; num = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    for n in sys.argv[1].split(","):
        c = CAL[n]; U, res = caler(c)
        for a, x in U[:4]: print(n, "cout %.1f" % a, "camera", np.round(centre(x), 2), "ecarts", np.round(res(x), 1).tolist())
        q = U[num][1]; np.savez(D + "pose_" + n + ".npz", q=q); print(trois(c["photo"], charge(f, c["noms"], c["repere"]), q, "s6_" + n + ".jpg", kk or c["k"], c["cadre"]))
