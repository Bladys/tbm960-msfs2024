"""Ajustement final du tube droit : N961PG, video (d1 d2 d4 e1), vue officielle ; l'axe, les hauteurs, la section et la coupe de sortie ensemble."""
import droit_fit as D
from droit_fit import *
from droit_sortie import bord, coupe
QE = np.load("face_cam.npy"); ME = np.array([(2019.6, 871.7), (1939.6, 881.9), (1861.1, 891.3), (1810, 1090.7), (1892.5, 1107.1), (1974.9, 1116.6)])
EX = dict(d1=(2068.5, 1355.1), d2=(1721.4, 1447.4), d4=(255.6, 1527.8)); EE = (1705.7, 997.3)
def r4(v, tout=False):
    p, ds = v[:9], v[9]; o = res3(p, True) if tout else None; r = res3(p); A = anneaux(axe(p, 35.5), *sect(p), pas=.8) * [-1, 1, 1]; C = coupe_peau(A)
    e1 = ecart_v([cam(QE, q)[0] for q in C], ME) / 30; B = bord(anneaux(axe(p, 35.5), *sect(p), pas=.8), coupe(ds)) * [-1, 1, 1]; ex = []
    for im in IM: P = cam(np.array(Q[im]), B)[0]; ex.append((P[:, 0].min() - EX[im][0]) / 31)
    P = cam(QE, B)[0]; ex.append((P[:, 0].min() - EE[0]) / 30)
    if tout: o["e1"] = e1.round(2).tolist(); o["sortie d1 d2 d4 e1"] = np.round(ex, 2).tolist(); o["levre pg px"] = float(proj("n961pg", B)[:, 0].max()); return o
    lev = (proj("n961pg", B)[:, 0].max() - 4866) / 14.65; lev = max(0.0, lev)                  # le tube poli est visible jusqu'a la housse (px 4878) sur N961PG
    return np.r_[r, e1 * .7, np.array(ex) * .8, ds * .3, lev * 2]
if __name__ == "__main__":
    v0 = np.r_[np.load("droit_fit.npy"), 0.0]; v0[3:5] = np.maximum(v0[3:5], 3.4); s = least_squares(r4, v0, loss="soft_l1", f_scale=.25, x_scale=[1, 1, .1, 1, 1, .3, .02, .05, .05, 1], max_nfev=60, bounds=([15, 10, 0, 3.2, 3.2, -2, -.2, .9, .8, -4], [28, 30, 1, 9, 9, 2, .2, 1.2, 1.2, 4])); v = s.x
    print("cout %.3f" % s.cost, v.round(3), "angle %.1f" % np.degrees(v[2]))
    for k, w in r4(v, True).items(): print(k, w)
    np.save("droit_fit3.npy", v); print("axe", [tuple(np.round(q, 2).tolist()) for q in axe(v[:9], 35.5)]); print("sect", [np.round(x, 3).tolist() for q in sect(v[:9]) for x in q]); print("coupe", [tuple(np.round(q, 2).tolist()) for q in coupe(v[9])])
