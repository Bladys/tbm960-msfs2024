"""pour plusieurs caméras de F-HEGM : place de l'anneau du radome, bout du boudin 3G, pied du mastic"""
from cale import *
C = json.load(open(U_ + "cams.json"))["hegm"]; NOIR = np.array([(848, 215), (700, 420), (560, 640), (470, 840), (400, 1040), (380, 1190), (395, 1300), (440, 1390), (540, 1490), (610, 1540), (685, 1583)]) / 2.5 + [3340, 1280]; PIED = np.array([(605, 240), (455, 480), (375, 620), (300, 800), (250, 950), (215, 1100), (205, 1230)]) / 2.5 + [3340, 1280]
def q_de(R, pos, f, cx, cy): return np.r_[Ro.from_matrix(np.asarray(R) @ R0.T).as_rotvec(), pos, math.log(f), cx - 2880, cy - 1920]
CAM = {"peau": np.r_[0, 0, 0, p0, math.log(f0), 0, 0], "équipement": q_de(C["R"], C["pos"], C["f"], C["cx"], C["cy"]), "équipement décalée": q_de(C["R"], np.array(C["pos"]) + (0, .02, -.47), C["f"], C["cx"], C["cy"])}
def sur(q, px, x0=184, h=.02):
    B = None; o = q[3:6]
    for v in (-6, -5, -4, -3, -2, -1, 0, 1, 2, 3):
        r = least_squares(lambda w: proj(q, G.PEAU.point(np.array([[-w[0], w[1]]]), h))[0] - px, [x0, v], x_scale=[1, .5]); n = G.PEAU.normale(np.array([[-r.x[0], r.x[1]]]))[0]; X = G.PEAU.point(np.array([[-r.x[0], r.x[1]]]))[0]
        if float((o - X) @ n) > 0 and (B is None or r.cost < B[0] - 1e-6): B = (r.cost, r.x, X)
    return B
def bilan(nom, q):
    print("=====", nom, "pos", q[3:6], "f %.0f" % math.exp(q[6])); xb = [139.97, 185.72]
    f = lambda w: np.r_[q[:9], 139.97, 185.72, w]
    s = least_squares(lambda w: np.r_[(res(f(w), True)[2]).ravel() / 3, res(f(w), True)[3] / 3 * .6, (w[5] - 5.86) / .03, (w[3] - math.radians(2.3)) / math.radians(1)], [178., -4.26, -129.35, math.radians(2.3), math.radians(7.5), 5.86], x_scale=[1, .3, .5, .02, .05, .05]); w = s.x; e = res(f(w), True)
    print("  anneau du radome : x %.2f y %.2f a %.2f cabré %.2f roulis %.2f r %.3f" % (*w[:3], *np.degrees(w[3:5]), w[5]), "rms px vis hautes %.1f, vis radome %.1f, silhouette %.1f" % tuple(math.sqrt(np.mean(z ** 2)) for z in (e[0], e[2], e[3])))
    b = [sur(q, p) for p in NOIR]; print("  bout du boudin : x", np.array([z[1][0] for z in b]), "\n                   v", np.array([z[1][1] for z in b]), "résidus", np.array([math.sqrt(2 * z[0]) for z in b]).round(1))
    b = [sur(q, p) for p in PIED]; print("  pied du mastic : x", np.array([z[1][0] for z in b]), "\n                   v", np.array([z[1][1] for z in b]))
    return w
if __name__ == "__main__":
    print("bords du boudin modèle : v à x 184 :", float(G.uv(184., float(G.BOUDIN_H(184.)), "h")[0, 1]), float(G.uv(184., float(G.BOUDIN_B(184.)), "b")[0, 1]), " à x 188", float(G.uv(188., float(G.BOUDIN_H(188.)), "h")[0, 1]))
    for n, q in CAM.items(): bilan(n, q)
    # calage commun, anneau tenu à x 178 +-.25, a -129,35 +-.2, y libre (vue de face AOPA, EBACE vu de côté)
    for sx, sa in ((.25, .2), (.6, .5)):
        def r2(q): return np.r_[res(q), (q[11] - 178) / sx, (q[13] + 129.35) / sa]
        B = None
        for f1 in (13500, 15004, 16840):
            d = p0 - np.array([185, -4, -132.]); q1 = np.r_[0, 0, 0, np.array([185, -4, -132.]) + d * f1 / f0, math.log(f1), 0, 0, 139.97, 185.72, 178.0, -4.26, -129.35, math.radians(2.3), math.radians(7.5), 5.86]; s = least_squares(r2, q1, x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 20, 20, 1, 1, .5, .3, .3, .02, .05, .05], loss="soft_l1", f_scale=2, max_nfev=2000)
            if B is None or s.cost < B[0]: B = (s.cost, s.x)
        q = B[1]; e = res(q, True); print("commun sx %.2f sa %.2f : coût %.1f" % (sx, sa, B[0]), "| anneau x %.2f y %.2f a %.2f cabré %.2f roulis %.2f r %.3f" % (*q[11:14], *np.degrees(q[14:16]), q[16]), "xb", q[9:11], "| rms px : vis h %.1f vis b %.1f radome %.1f silhouette %.1f" % tuple(math.sqrt(np.mean(np.asarray(z) ** 2)) for z in e)); bilan("commun", q[:9]); np.save(U_ + "cale_%d.npy" % (100 * sx), q)
