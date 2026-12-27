# calage conjoint LVYd + LVY1 : contour de porte dans les deux, details interieurs communs
from camera import *
V = [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)]
C = T.arrondi(V, [2.4, 2.2, 2.7, 2.7], .15); C = T.serre(C, .25, .25); P = S.flanc(C[:, 1], C[:, 0], 1); Pf = np.r_[P, P[:1]]
def seg(p, q, n=8): return np.array(p, float) + np.linspace(0, 1, n)[:, None] * (np.array(q, float) - np.array(p, float))
M0 = np.r_[seg((840, 225), (844.5, 400)), seg((1024.3, 220), (1038.6, 400)), seg((875, 190.6), (990, 187.5)), seg((870, 430), (1010, 430.3))]
G = np.array([(442, 60), (437, 100), (435, 140), (434, 180), (435, 220), (436, 260), (437, 300), (440, 440), (443, 480), (446, 520), (449, 560), (452, 600), (454, 640), (458, 670), (464, 690), (480, 710), (982, 0), (1000, 15), (1010, 28), (1018, 42), (1023, 60), (1026, 80), (1027, 100), (1026, 120), (1024, 150), (1021, 180), (1019, 220), (1017, 260), (1014, 300), (992, 530), (977, 703)], float)
COM = {"poussoir": ((978, 192), (880, 5)), "tab_ar": ((976, 250), (946, 56)), "ouv2_av": ((908, 317.5), (858, 85)), "ouv2_ar": ((946, 317.5), (925, 85)), "ouv1_ar": ((863, 320), (765, 89)), "boite_hg": ((898, 344), (622, 477)), "boite_hd": ((1000, 342), (903, 505)), "boite_bg": ((900, 424), (617, 703)), "etiq_hg": ((919, 370), (670, 565)), "etiq_bd": ((955, 405.5), (755, 677)), "etiq_hd": ((949, 366.5), (752, 565))}
UA = np.array([v[0] for v in COM.values()], float); UB = np.array([v[1] for v in COM.values()], float); n = len(COM)


def ecart(c, M):
    m = c.proj(Pf); A, B = m[:-1], m[1:]; d = B - A; l = (d ** 2).sum(1) + 1e-9; t = np.clip(((M[:, None] - A) * d).sum(2) / l, 0, 1); w = M[:, None] - (A + t[..., None] * d); k = np.linalg.norm(w, axis=2).argmin(1); i = np.arange(len(M)); nn = np.stack([-d[k, 1], d[k, 0]], 1) / np.sqrt(l[k])[:, None]; return (w[i, k] * nn).sum(1)


def res(q, det=False):
    a, b = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720), Cam(np.r_[q[7], 0, q[8:14]], 1280, 720); X = q[14:].reshape(n, 3); r = [ecart(a, M0) * .8, ecart(b, G) * .45, (a.proj(X) - UA).ravel() * .8, (b.proj(X) - UB).ravel() * .4, [(q[0] - 1200) / 200, (q[7] - 1100) / 200]]; return r if det else np.concatenate([np.ravel(x) for x in r])


a, b = charge("LVYd"), charge("LVY1"); X0 = []
for u, v in COM.values():
    p, d = a.pos, a.rayon(u)[0]; s = (22 - p[0]) / d[0]; X0.append(p + s * d)
q0 = np.r_[a.p[0], a.p[2:], b.p[0], b.p[2:], np.ravel(X0)]
s = least_squares(res, q0, loss="soft_l1", f_scale=1.5, x_scale=np.r_[1000, .1, .1, .1, 50, 50, 50, 1000, .1, .1, .1, 30, 30, 30, np.full(3 * n, 10.)], max_nfev=6000)
q = s.x; a, b = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720), Cam(np.r_[q[7], 0, q[8:14]], 1280, 720); X = q[14:].reshape(n, 3); r = res(q, True)
print("cout %.1f | LVYd f %.0f pos %s | LVY1 f %.0f pos %s" % (s.cost, a.f, np.round(a.pos, 1), b.f, np.round(b.pos, 1))); print("contour LVYd max %.1f  LVY1 max %.1f" % (np.abs(r[0]).max() / .8, np.abs(r[1]).max() / .45)); print(np.round(r[1] / .45, 1))
for k, x, e, g in zip(COM, X, (a.proj(X) - UA), (b.proj(X) - UB)): print("  %-10s %s   LVYd %s  LVY1 %s" % (k, np.round(x, 1), np.round(e, 1), np.round(g, 1)))
a.sauve("LVYd_j"); b.sauve("LVY1_j")
