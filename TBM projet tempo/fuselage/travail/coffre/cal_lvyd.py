# calage de LVYd (TBM 900, coffre et GPU ouverts) : porte relevee sur la vue de profil hf_av, couture avant du capot, joint capot/fuselage
from camera import *
import sys
sj = lambda y: 31.54 + .03 * y
hyp = sys.argv[1] if len(sys.argv) > 1 else "hf"
V = {"hf": [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], "F": F._PAN["soute"][2]}[hyp]
C = T.arrondi(V, [2.4, 2.2, 2.7, 2.7], .3); C = T.serre(C, .5, .5); P = S.flanc(C[:, 1], C[:, 0], 1); y, a = P[:, 1], P[:, 2]
ymil = (y < 4.8) & (y > -10.5); am = a.mean(); L = P[ymil & (a > am)]; Rr = P[ymil & (a < am)]; Hh = P[(y > 7.5) & (a < -79.5) & (a > -87.5)]; B = P[(y < -13.4) & (a < -79) & (a > -87.5)]
lig = [((840, 225), (844.5, 400), L), ((1024.3, 220), (1038.6, 400), Rr), ((875, 190.6), (990, 187.5), Hh), ((870, 430), (1010, 430.3), B)]
yc = np.linspace(-22.5, 12, 80); JOINT = np.array([capot(69.3, t) for t in yc]); AVANT = np.array([capot(sj(t), t) for t in yc if t < -6])
cJ = np.array([(813, 215), (815, 270), (816, 330), (816.5, 371), (816.5, 400), (817, 440), (816, 455), (814, 500), (812, 540), (809, 575)], float); cA = np.array([(385.5, 362), (384, 380), (383, 400), (382, 421), (382, 440), (382, 470), (383, 500), (386, 530), (389.5, 560)], float)
pts = [((377.5, 383.5), capot(sj(-8.03) - .5, -8.03)), ((389, 382.5), capot(sj(-8.03) + .5, -8.03)), ((376, 469), capot(sj(-15.28) - .5, -15.28)), ((387.5, 468), capot(sj(-15.28) + .5, -15.28)), ((382.5, 552), capot(sj(-21.3) - .5, -21.3)), ((395, 552), capot(sj(-21.3) + .5, -21.3))]
uv = np.array([q[0] for q in pts], float); X = np.array([q[1] for q in pts])


def res(q, detail=False):
    c = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720); r = [(c.proj(X) - uv).ravel() * .7]
    for (p, s, Q) in lig: p, s = np.array(p, float), np.array(s, float); n = np.array([-(s - p)[1], (s - p)[0]]) / np.linalg.norm(s - p); Q = Q + [q[7], 0, 0] * np.clip((Q[:, 1:2] + 14) / 22, 0, 1); r.append((c.proj(Q) - p) @ n / np.sqrt(len(Q)) * 3)
    for cr, Q in ((cJ, JOINT), (cA, AVANT)): m = c.proj(Q); o = np.argsort(m[:, 1]); r.append((np.interp(cr[:, 1], m[o, 1], m[o, 0]) - cr[:, 0]) * .7)
    r.append([q[7] * .5])
    return r if detail else np.concatenate(r)


best = None
for f0 in (850., 1050., 1300.):
    for p in ([160., -40., -45.], [120., -50., -30.], [110., -30., -80.]):
        s = least_squares(res, np.r_[f0, regard(np.array(p), (25, -5, -55)), p, 0.0], loss="soft_l1", x_scale=np.r_[1000, .1, .1, .1, 50, 50, 50, 1.0], max_nfev=3000)
        if best is None or s.cost < best.cost: best = s
q = best.x; c = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720); print(hyp, "cout %.1f f %.0f pos %s dx_haut %.2f" % (best.cost, c.f, np.round(c.pos, 1), q[7]))
for n, r in zip(("vis", "g", "d", "haut", "bas", "joint", "avant"), res(q, True)): print("  %-6s %s" % (n, np.round(r, 1)))
c.sauve("LVYd_" + hyp)
