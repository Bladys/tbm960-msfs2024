# calage de LVY1 (gros plan du coffre ouvert) sur le contour exterieur de la levre
from camera import *
V = [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)]
C = T.arrondi(V, [2.4, 2.2, 2.7, 2.7], .15); C = T.serre(C, .25, .25); P = S.flanc(C[:, 1], C[:, 0], 1)
G = np.array([(442, 60), (437, 100), (435, 140), (434, 180), (435, 220), (436, 260), (437, 300), (440, 440), (443, 480), (446, 520), (449, 560), (452, 600), (454, 640), (458, 670), (464, 690), (480, 710)], float)
D_ = np.array([(982, 0), (1000, 15), (1010, 28), (1018, 42), (1023, 60), (1026, 80), (1027, 100), (1026, 120), (1024, 150), (1021, 180), (1019, 220), (1017, 260), (1014, 300), (992, 530), (977, 703)], float)
M = np.r_[G, D_]; Pf = np.r_[P, P[:1]]


def res(q):
    c = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720); m = c.proj(Pf); A, B = m[:-1], m[1:]; d = B - A; l = (d ** 2).sum(1) + 1e-9; t = np.clip(((M[:, None] - A) * d).sum(2) / l, 0, 1); w = M[:, None] - (A + t[..., None] * d); k = np.linalg.norm(w, axis=2).argmin(1); i = np.arange(len(M)); n = np.stack([-d[k, 1], d[k, 0]], 1) / np.sqrt(l[k])[:, None]; r = (w[i, k] * n).sum(1); return np.r_[r, (q[0] - 1100) / 250]


best = None
for f0 in (900., 1200.):
    for p in ([58., -5., -83.], [58., 5., -80.], [58., -5., -78.], [52., 10., -83.]):
        s = least_squares(res, np.r_[f0, regard(np.array(p), (25, -3, -83.5)), p], loss="soft_l1", f_scale=2., x_scale=np.r_[1000, .1, .1, .1, 30, 30, 30], max_nfev=3000)
        if best is None or s.cost < best.cost: best = s
q = best.x; c = Cam(np.r_[q[0], 0, q[1:7]], 1280, 720); print("cout %.2f f %.0f pos %s" % (best.cost, c.f, np.round(c.pos, 1))); print(np.round(res(q), 1)); c.sauve("LVY1")
