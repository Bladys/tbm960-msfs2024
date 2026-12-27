exec(open("camb2.py", encoding="utf-8").read().split("for n in (\"COMPAS_H_G\"")[0])
axe = np.array((0, 1., 0)); C0 = 165.1e-3
CH = lambda t: np.array((1.8801, -.7401, -4.0038)); ES = lambda s: np.array((1.937, -1.2976 + s, -4.0914)); CB = lambda s: np.array((1.8801, -1.0059 + s, -4.0038))
R0 = pts("ROUE_G_MESH", 0.); th = np.linspace(0, 2 * np.pi, 181)[:-1]
def jante(s): return np.c_[np.full(180, 1.8725), -1.2976 + s + .1235 * np.cos(th), -4.0914 + .1235 * np.sin(th)]
pneu0 = R0[np.hypot(R0[:, 1] + 1.2976, R0[:, 2] + 4.0914) > .150]; pneu0 = pneu0[::3]
def rot(w): a = np.linalg.norm(w) + 1e-12; k = w / a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def base(o, v): f = v - o; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); return np.stack([r, np.cross(r, f), f])
B0 = base(np.array((.55, -.75, -2.6)), np.array((1.95, -.95, -4.0)))
def proj(p, X): o, w, f = p[:3], p[3:6], np.exp(p[6]); Q = (np.atleast_2d(X) - o) @ (rot(w) @ B0).T; return np.c_[750 + f * Q[:, 0] / Q[:, 2], 500.5 - f * Q[:, 1] / Q[:, 2]]
OB = dict(ch=(847, 360), cb=(848, 502), j_haut=650, j_bas=875, j_g=753, j_d=858, axe_g=(797, 762), pn_g=728, pn_h=555, chrome_g=825.5, chrome_d=888)
# chrome : cylindre diametre 69 mm, axe vertical x=1.937 z=-4.0914 (axe de la jambe), entre fut et collier
def res(p, detail=False):
    s = p[7]; r = []; q = proj(p, CH(0))[0]; r += list(q - OB["ch"]); q = proj(p, CB(s))[0]; r += list(q - OB["cb"]); J = proj(p, jante(s)); r += [J[:, 1].min() - OB["j_haut"], J[:, 1].max() - OB["j_bas"], J[:, 0].min() - OB["j_g"], J[:, 0].max() - OB["j_d"]]
    Pn = proj(p, pneu0 + (0, s, 0)); r += [Pn[:, 0].min() - OB["pn_g"], Pn[:, 1].min() - OB["pn_h"]]
    a = np.c_[1.937 + .0345 * np.cos(th), np.full(180, -.80), -4.0914 + .0345 * np.sin(th)]; q = proj(p, a); r += [q[:, 0].min() - OB["chrome_g"], q[:, 0].max() - OB["chrome_d"]]
    return np.array(r)
best = None; import itertools
for o in ((.55, -.75, -2.6), (.2, -.7, -2.2), (1.0, -.8, -2.6), (-.4, -.7, -2.0), (.0, -.6, -3.0)):
    B0 = base(np.array(o), np.array((1.95, -.95, -4.0)))
    for f in (1100, 1800, 3000):
        lo = np.r_[-4, -1.3, -3.9, -1.2, -1.2, -1.2, np.log(700), 0]; hi = np.r_[1.8, .5, 4, 1.2, 1.2, 1.2, np.log(9000), .165]; p0 = np.r_[o, 0, 0, 0, np.log(f), .10]
        z = least_squares(res, p0, bounds=(lo, hi), x_scale=np.r_[.1, .1, .1, .05, .05, .05, .1, .02], max_nfev=400)
        if best is None or z.cost < best.cost: best, BB = z, B0
B0 = BB
p = best.x; print("cout", best.cost.round(2), "camera", p[:3].round(3), "focale px", np.exp(p[6]).round(0), "enfoncement mm", (1e3 * p[7]).round(1), "ecarts px", res(p).round(1))
s = p[7]; T = lambda n, X, ph: print("  %-34s calcule %s  photo %s  ecart %s" % (n, proj(p, X)[0].round(0), ph, (proj(p, X)[0] - ph).round(0)))
T("porte de jambe, coin bas arriere", (2.1593, -1.2224, -4.2159), (1142, 802)); T("porte de jambe, coin bas avant", (2.149, -1.2066, -3.8541), (1101, 778))
T("porte basse, coin bas arriere", (2.0943, -1.4301 + s, -4.313), (1077, 876)); 
#np.save("travail/camb.npy", p)
