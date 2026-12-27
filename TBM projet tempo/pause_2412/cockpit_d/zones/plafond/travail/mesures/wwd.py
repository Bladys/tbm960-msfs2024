# -*- coding: utf-8 -*-
"""Photo de l'autre avion (disj_ww 1800 x 1366) : camera calee sur la plaque ; puis bande haute triangulee avec 07b. Coordonnees de la plaque (u, v, n) mm."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures"); sys.argv = ["x"]
from forme07 import *
z1 = lambda x, y: np.array([230 + x / 3, y / 3]); z2 = lambda x, y: np.array([560 + x / 3, 150 + y / 3]); z3 = lambda x, y: np.array([140 + x / 3, 250 + y / 3])
UC = lambda k: 16.2 + 18.0 * (k - 5); VR = [87.0, 61.6, 36.2, 11.2, -14.4, -39.5, -65.0, -92.4]; DN = 10.75; uf = lambda v: -85.6 - .0906 * v; HT = 10.6
PT_ = [(uf(104.8), 104.8, 0, z1(125, 318)), (UC(1), VR[0] + DN, 0, z1(420, 765)), (UC(2), VR[0] + DN, 0, z1(570, 925)), (UC(4), VR[0] + DN, 0, z3(1140, 510)), (UC(5), VR[1] + DN, 0, z3(1235, 1035)), (UC(6), VR[1] + DN, 0, z3(1400, 1225)), (UC(0), VR[2] + DN, 0, z3(445, 520)), (UC(1), VR[2] + DN, 0, z3(585, 670)), (UC(4), VR[2] + DN, 0, z3(1015, 1195)), (UC(7), VR[0] + DN, 0, z2(380, 1350)), (UC(8), VR[0] + DN, 0, z2(560, 1550)), (UC(6), VR[0] + DN, 0, z2(200, 1165)), (UC(5), VR[0] + DN, 0, z2(35, 985))]
PT_ += [(UC(k), VR[0], HT, z) for k, z in ((0, z1(120, 725)), (1, z3(525, 130)), (2, z3(650, 290)), (3, z3(800, 450)), (4, z3(955, 620)), (5, z3(1115, 795)), (6, z3(1275, 985)), (7, z3(1445, 1175)))]
PT_ += [(UC(k), VR[1], HT, z) for k, z in ((0, z3(340, 303)), (1, z3(465, 460)), (2, z3(605, 625)), (3, z3(750, 800)), (4, z3(900, 970)), (5, z3(1050, 1155)), (6, z3(1215, 1335)))] + [(UC(k), VR[2], HT, z) for k, z in ((0, z3(270, 630)), (1, z3(410, 795)), (2, z3(540, 960)), (3, z3(685, 1135)), (4, z3(835, 1315)))] + [(UC(k), VR[3], HT, z) for k, z in ((0, z3(220, 955)), (1, z3(350, 1120)), (2, z3(485, 1290)))] + [(UC(0), VR[4], HT, z3(170, 1270))]
X = np.array([a[:3] for a in PT_], float); Z = np.array([a[3] for a in PT_])
def cam(p, X): Q = (np.atleast_2d(X) - p[:3]) @ rod(p[3:6]).T; return np.stack([p[7] + p[6] * Q[:, 0] / Q[:, 2], p[8] + p[6] * Q[:, 1] / Q[:, 2]], 1)
def ajuste(fl=None, hl=False):
    best = None; from scipy.spatial.transform import Rotation as Ro
    for cap in (-75, -60, -45):
        for ro in (-60, -40, -20, 20, 40):
            c, s = math.radians(cap), math.radians(40); D = np.array([math.sin(c) * math.cos(s), math.sin(s), math.cos(c) * math.cos(s)]); C = np.array([0, 40, 0]) + D * 700; z = -D; x = np.cross(-np.array([0, 1, 0]), z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); r = math.radians(ro); M = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]) @ M
            f = lambda q: np.r_[(cam(q, np.c_[X[:, :2], X[:, 2] * (q[9] / HT)]) - Z).ravel(), (q[7] - 900) / 400, (q[8] - 683) / 400, (q[9] - HT) / 2.0]
            s = least_squares(f, np.r_[C, Ro.from_matrix(M).as_rotvec(), 2500, 900, 683, HT], loss="soft_l1", f_scale=2, max_nfev=200, x_scale=np.r_[50, 50, 50, .1, .1, .1, 500, 200, 200, 1])
            if best is None or s.cost < best.cost: best = s
    return best, f
if __name__ == "__main__":
    s, f = ajuste(); p = s.x; r = f(p)[:2 * len(X)].reshape(-1, 2); print("cout %.1f ecart type %.1f px f %.0f centre %.0f %.0f tete %.1f" % (s.cost, r.std(), p[6], p[7], p[8], p[9]), "camera", p[:3].round(0)); print(np.round(r, 1).tolist()); np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/wwd.npy", p)
