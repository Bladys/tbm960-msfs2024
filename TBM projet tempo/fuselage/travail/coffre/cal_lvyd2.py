# meme calage, porte du modele (contour F, decale en a pour coller a la vue de profil) sans correction de largeur : sert a situer l'interieur
from camera import *
V = [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)]
C = T.arrondi(V, [2.4, 2.2, 2.7, 2.7], .3); C = T.serre(C, .5, .5); P = S.flanc(C[:, 1], C[:, 0], 1); y, a = P[:, 1], P[:, 2]
ymil = (y < 4.8) & (y > -10.5); am = a.mean(); L = P[ymil & (a > am)]; Rr = P[ymil & (a < am)]; Hh = P[(y > 7.5) & (a < -79.5) & (a > -87.5)]; B = P[(y < -13.4) & (a < -79) & (a > -87.5)]
lig = [((840, 225), (844.5, 400), L), ((1024.3, 220), (1038.6, 400), Rr), ((875, 190.6), (990, 187.5), Hh), ((870, 430), (1010, 430.3), B)]
JOINT = np.array([capot(69.3, t) for t in np.linspace(-22.5, 12, 80)]); cJ = np.array([(813, 215), (815, 270), (816, 330), (816.5, 371), (816.5, 400), (817, 440), (816, 455), (814, 500), (812, 540), (809, 575)], float)


def res(q, det=False):
    c = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720); r = []
    for (p, s, Q) in lig: p, s = np.array(p, float), np.array(s, float); n = np.array([-(s - p)[1], (s - p)[0]]) / np.linalg.norm(s - p); r.append((c.proj(Q) - p) @ n / np.sqrt(len(Q)) * 4)
    m = c.proj(JOINT); o = np.argsort(m[:, 1]); r.append((np.interp(cJ[:, 1], m[o, 1], m[o, 0]) - cJ[:, 0]) * .25); r.append([(q[0] - 1150) / 300]); return r if det else np.concatenate(r)


best = None
for f0 in (850., 1050., 1300.):
    for p in ([160., -40., -45.], [120., -50., -30.], [110., -30., -80.]):
        s = least_squares(res, np.r_[f0, regard(np.array(p), (25, -5, -55)), p], x_scale=np.r_[1000, .1, .1, .1, 50, 50, 50], max_nfev=3000)
        if best is None or s.cost < best.cost: best = s
q = best.x; c = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720); print("cout %.2f f %.0f pos %s" % (best.cost, c.f, np.round(c.pos, 1)))
for n, r in zip(("g", "d", "haut", "bas", "joint"), res(q, True)): print("  %-6s max %.2f" % (n, np.abs(r).max()), np.round(r[::6], 2))
c.sauve("LVYd")
