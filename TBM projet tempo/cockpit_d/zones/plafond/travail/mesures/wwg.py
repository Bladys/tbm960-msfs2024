"""F-WWRJ : photo entiere 5000 x 3333, recadrage a l'echelle 2 en (3652, 2652). Camera calee sur la plaque et la bande ensemble ; lecture de la garde."""
import sys, math, numpy as np
MD = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"; sys.path.insert(0, MD)
from wwd import *
al = math.radians(37.0 - 5.45)
def bp(u, v, n): return np.array([u, 114.5 + (v + 18.65) * math.cos(al) + n * math.sin(al), -(v + 18.65) * math.sin(al) + n * math.cos(al)])
PP = np.array([(2500 - 3652) * 2.0, (1666.5 - 2652) * 2.0]); Y = lambda q, X: (lambda Q: PP + q[6] * (Q[:, :2] / Q[:, 2:]) * (1 + q[7] * ((Q[:, :2] / Q[:, 2:]) ** 2).sum(1)[:, None]))((np.atleast_2d(X) - q[:3]) @ rod(q[3:6]).T)
BQ = [("tAP", bp(-45.5, 3.8, 10.6), z1(660, 305)), ("tFLAPS", bp(-20.4, 3.6, 10.6), z1(865, 505)), ("tAIL", bp(4.5, 3.6, 10.6), z1(1085, 730)), ("tRUD", bp(29.3, 3.6, 10.6), z1(1320, 965)), ("tLDG", bp(56.0, 3.4, 10.6), z2(590, 775)), ("nAP", bp(-45.6, -9.4, 0), z1(640, 530)), ("nFLAPS", bp(-20.6, -9.4, 0), z1(845, 740)), ("nAIL", bp(4.4, -9.4, 0), z1(1060, 970)), ("nRUD", bp(29.4, -9.4, 0), z2(305, 755)), ("nLDG", bp(56.4, -9.4, 0), z2(575, 1030))]
XX = np.vstack([X, [b[1] for b in BQ]]); ZZ = np.vstack([Z, [b[2] for b in BQ]])
def cale():
    best = None; from scipy.spatial.transform import Rotation as Ro
    w = np.load(MD + "wwf_3300.npy")
    for f in (5000, 7000, 9000, 12000):
        for cap in (-60, -40, -20, 0, 20):
            for ro in (-60, -40, -20, 0, 20, 40):
                c, s = math.radians(cap), math.radians(30); D = np.array([math.sin(c) * math.cos(s), math.sin(s), math.cos(c) * math.cos(s)]); C = np.array([0, 40, 0]) + D * f / 4.5; z = -D; x = np.cross(-np.array([0, 1, 0]), z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); r = math.radians(ro); M = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]) @ M
                # vise : le centre de l'image est hors du recadrage ; on part d'une rotation qui met la plaque au bon endroit
                g = lambda q: np.r_[(Y(q, XX) - ZZ).ravel(), q[7] / .1]
                try: s_ = least_squares(g, np.r_[C, Ro.from_matrix(M).as_rotvec(), f, 0.0], loss="soft_l1", f_scale=2, max_nfev=150, x_scale=np.r_[100, 100, 100, .2, .2, .2, 1000, .1])
                except Exception: continue
                if ((XX - s_.x[:3]) @ rod(s_.x[3:6]).T)[:, 2].min() > 0 and s_.x[2] > 0 and (best is None or s_.cost < best.cost): best = s_
    return best
if __name__ == "__main__":
    s = cale(); q = s.x; e = Y(q, XX) - ZZ; print("cout %.1f ecart type %.2f px (image doublee) f %.0f k %.3f" % (s.cost, e.std(), q[6], q[7]), "camera", q[:3].round(0)); print("plaque", e[:len(X)].std().round(2), " bande", [(b[0], d.round(1).tolist()) for b, d in zip(BQ, e[len(X):])]); np.save(MD + "wwg.npy", q)
    def lire(z, n): return least_squares(lambda x: Y(q, bp(x[0], x[1], n))[0] - z, [-40, 0]).x.round(1).tolist()
    for k, z in dict(coin_bas_g=(160, 155), haut_g_ligne=(290, 8), NORM=(265, 115), ESSBUSTIE=(370, 255), TIE_deb=(272, 165), TIE_fin=(468, 348), EMER=(518, 365), sep_haut=(735, 235), sep_bas=(503, 465), point_g=(330, 128), point_d=(498, 290), point_haut=(693, 100), bas_ligne_m=(700, 700), haut_ligne_m=(1000, 350)).items(): print("   %-14s %s" % (k, lire(z1(*z), 0)))
    r3 = lambda x, y: np.array([300 + x / 8, y / 8])                                                                         # zoom r_ww3
    for k, z in dict(arete_dessus_bas=(540, 240), arete_dessus_haut=(830, 5), bord_g_dessus=(245, 5), bout_bas_1=(740, 470), bout_bas_2=(870, 435), bout_bas_3=(905, 350), bout_droite=(1130, 120), pt_blanc=(1145, 515), trait_bas=(1110, 650), trait_haut=(1275, 490)).items(): print("   garde %-18s" % k, " ".join("n%d %s" % (n, lire(r3(*z), n)) for n in (0, 5, 10, 15, 20, 25, 30, 35)))
