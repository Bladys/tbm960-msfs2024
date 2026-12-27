# Cale la camera de la planche A en laissant libres la focale, la reduction des hauteurs k, la demi-largeur D de la caisse et la demi-largeur W du panneau noir. Points releves sur les agrandissements ref/A1.png et ref/A2.png
import numpy as np, sys, json
from scipy.optimize import least_squares
a1 = lambda x, y: (120 + x / 2.6, 170 + y / 2.6); a2 = lambda x, y: (560 + x / 2.3, 200 + y / 2.3)
# (nom, s, h, lat en unites de D ou W, pixel, poids)
P = [("porte bas av", 63, 896, "D", a1(880, 1012), 1), ("porte cassure", 60, 1251, "D", a1(880, 540), 1), ("porte haut av", 265, 1540, "D", a1(1022, 250), .7), ("porte bas ar", 1168, 896, "D", a2(640, 792), 1), ("porte marche", 1540, 1443, "D", a2(855, 253), .7), ("porte marche ar", 1618, 1443, "D", a2(908, 252), .7),
     ("loquet hg", 140, 1065, "D", a1(937, 810), 1), ("loquet hd", 229, 1065, "D", a1(1020, 808), 1), ("loquet bg", 140, 839, "D", a1(937, 1068), 1), ("loquet bd", 229, 839, "D", a1(1019, 1065), 1),
     ("ambre hg", 876, 661, "D", a2(400, 990), 1), ("ambre bd", 1008, 610, "D", a2(508, 1027), 1), ("grille hg", 1569, 1346, "D", a2(862, 340), .5), ("grille hd", 2018, 1346, "D", a2(1187, 335), 1), ("grille bd", 2018, 1114, "D", a2(1187, 537), 1),
     ("arete ar bas", 2032, 1085, "D", a2(1190, 568), 1), ("arete ar haut", 2032, 1486, "D", a2(1193, 218), .7), ("bande bas av", 52, 598, "D", a1(828, 1312), .7), ("bande haut av", 52, 681, "D", a1(818, 1222), .5),
     ("montant droit cassure", 52, 1251, "-D", a1(133, 552), 1), ("facade g cassure", 0, 1251, "W", a1(768, 537), 1), ("facade d cassure", 0, 1251, "-W", a1(160, 556), 1), ("facade g haut", 225, 1569, "W", a1(918, 240), .7), ("facade d haut", 225, 1569, "-W", a1(322, 262), .7)]
U = np.array([p[4] for p in P]); Wt = np.array([p[5] for p in P])
def pts(k, D, W):
    f = {"D": D, "-D": -D, "W": W, "-W": -W}; return np.array([(f[p[3]], 600 + k * (p[2] - 600), -p[1]) for p in P], float) / 25.4
def cam(q):
    az, el, ro, d, f, cx, cy, cz = q; z = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); x, y = np.cos(ro) * x + np.sin(ro) * y, -np.sin(ro) * x + np.cos(ro) * y; return z, x, y, np.array([cx, cy, cz]) + z * d, f
def proj(q, X): z, x, y, C, f = cam(q); D = X - C; w = -(D @ z); return np.stack([768 + f * (D @ x) / w, 512 - f * (D @ y) / w], 1)
def res(v, k=None, D=None): kk = v[8] if k is None else k; DD = v[9] * 25.4 if D is None else D; return np.r_[((proj(v[:8], pts(kk, DD, v[10] * 25.4)) - U) * Wt[:, None]).ravel(), (v[4] - 1800) / 3000]
def cale(k=None, D=None):
    best = None
    for az in (.5, .7, .9):
        for d in (120, 200, 320):
            r = least_squares(res, [az, .1, 0, d, 1500 * d / 120, 5, 38, -35, k or .9, (D or 440) / 25.4, (D or 440) * .85 / 25.4], x_scale=[.1, .1, .05, 50, 500, 10, 10, 10, .1, 2, 2], loss="soft_l1", f_scale=2, args=(k, D))
            if best is None or r.cost < best.cost: best = r
    return best
for k, D in ((None, None), (.805, None), (1.0, None), (None, 372), (.805, 372), (None, 440), (None, 480), (None, 520)):
    r = cale(k, D); v = r.x; e = proj(v[:8], pts(k or v[8], D or v[9] * 25.4, v[10] * 25.4)) - U; z, x, y, C, f = cam(v[:8])
    print("k %-5s D %-5s -> cout %6.1f  rms %.1f px | k %.3f D %.0f W %.0f | az %.1f el %.1f f %.0f px, camera %s mm" % (k, D, r.cost, np.sqrt((e ** 2).mean()), k or v[8], D or v[9] * 25.4, v[10] * 25.4, np.degrees(v[0]), np.degrees(v[1]), f, np.round(C * 25.4)))
    if k is None and D is None:
        for p, q in zip(P, e): print("     %-24s %6.1f %6.1f" % (p[0], *q))
        json.dump(dict(v=list(map(float, v))), open(sys.argv[1], "w"))
