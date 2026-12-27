import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
z = lambda u, v: (350 + u / 7, 250 + v / 7)
P = [((2.60, 16.95, -.75), z(170, 545)), ((2.60, 14.42, -.75), z(330, 1080)), ((.80, 17.95, -2.55), z(755, 310)), ((.80, 16.45, -2.55), z(858, 750)), ((-.86, 17.95, -2.55), z(1290, 235)), ((-.82, 16.45, -2.55), z(1430, 640)), ((.66, 18.17, -3.51), z(800, 262)), ((-.66, 18.17, -3.51), z(1290, 250)), ((0.6, 14.40, -2.28), z(850, 1212))]
A = np.array([p for p, _ in P]); B = np.array([q for _, q in P]); pp = np.array([800., -360.])
def proj(x, A):
    f = np.exp(x[0]); R = Ro.from_rotvec(x[1:4]).as_matrix(); q = (A - x[4:7]) @ R.T; return pp + f * q[:, :2] / q[:, 2:]
best = None
for D in (12, 18, 25, 35):
    for h in (-3, 3, 8):
        C = np.array([0, 17 + h, -D]); d = np.array([0, 17., 0]) - C; d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); x = -x if False else x; y = np.cross(d, x); R = np.stack([x, y, d]); 
        for f in (600, 1000, 1600):
            for s in (1, -1):
                R1 = np.stack([-s * x, -s * y, d]) if s == 1 else np.stack([x, y, d]);
                x0 = np.r_[np.log(f), Ro.from_matrix(R1).as_rotvec(), C]
                try: r = least_squares(lambda v: np.r_[(proj(v, A) - B).ravel(), .3 * (v[0] - np.log(1100))], x0, loss="soft_l1", f_scale=3)
                except Exception: continue
                if (best is None or r.cost < best.cost): best = r
x = best.x; print("cout", best.cost, "f", np.exp(x[0]), "camera", x[4:7].round(2)); print("residus", (proj(x, A) - B).round(1).tolist())
R = Ro.from_rotvec(x[1:4]).as_matrix()
def ray(u, v):
    d = R.T @ np.array([(u - pp[0]) / np.exp(x[0]), (v - pp[1]) / np.exp(x[0]), 1]); return x[4:7], d / np.linalg.norm(d)
def sur(q, ax, val):
    C, d = ray(*q); i = "XYZ".index(ax); return (C + d * (val - C[i]) / d[i]).round(2)
for n, q in dict(galet_g=(580, 1600), galet_d=(805, 1590), galet_h=(700, 1485), galet_b=(720, 1735), oeil_d=(1500, 1450), tete_boulon=(1350, 1450), tete_g=(1235, 1450), tete_dr=(1455, 1450), oeil_bas=(1300, 1650), poche_bas=(1310, 1335), poche_g=(1080, 1000), poche_dr=(1440, 1000), bras_g=(960, 850), bras_dr=(1460, 850)).items(): print("%-12s" % n, "Z-4.93", sur(z(*q), "Z", -4.93), "Z-5.0", sur(z(*q), "Z", -5.3), "Z-3.9", sur(z(*q), "Z", -3.9))
zz = lambda u, v: (350 + u / 7, 80 + v / 7)
for n, q in dict(pl_hg=(250, 295), pl_hd=(1120, 165), pl_bg=(405, 1085), pl_bd=(1255, 920), int_hg=(360, 375), int_bd=(1190, 850), fut_g=(190, 600), fut_d=(1310, 560)).items():
    C, d = ray(*zz(*q)); a = d[0] ** 2 + d[2] ** 2; b = 2 * (C[0] * d[0] + C[2] * d[2]); c = C[0] ** 2 + C[2] ** 2 - 1.82 ** 2; D = b * b - 4 * a * c; print(n, None if D < 0 else (C + d * (-b - D ** .5) / (2 * a)).round(2), "ecart mini a l'axe", round(float(abs(C[0] * d[2] - C[2] * d[0]) / a ** .5), 2))
np.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/cam_dk.npy", x)
