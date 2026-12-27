"""Camera de la photo F-HAHF (disj_haf.jpg 1000 x 1200) calee sur la plaque et la bande ; puis lecture de la garde d'ESS BUS TIE."""
import sys, numpy as np, math
from scipy.optimize import least_squares
al = math.radians(37.0 - 5.45)
def bp(u, v, n): return np.array([u, 114.5 + (v + 18.65) * math.cos(al) + n * math.sin(al), -(v + 18.65) * math.sin(al) + n * math.cos(al)])
def rod(r):
    t = np.linalg.norm(r); k = r / (t + 1e-12); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def cam(p, X): Q = (np.atleast_2d(X) - p[:3]) @ rod(p[3:6]).T; return np.stack([p[7] + p[6] * Q[:, 0] / Q[:, 2], p[8] + p[6] * Q[:, 1] / Q[:, 2]], 1)
pl = lambda u, v: np.array([u, v, 0.0])
PT = [("pl haut d", pl(100.2, 104.8), (608, 500)), ("pl r1 d", pl(100.2, 78.9), (600, 583)), ("m1 r2", pl(42.65, 53.4), (415, 626)), ("m1 r3", pl(42.65, 28.1), (408.6, 704)), ("d r3", pl(100.2, 28.1), (583, 742)), ("e r7", pl(24.0, -73.6), (318.75, 1007.5)), ("e ba", pl(24.0, -106.0), (305, 1098.75)),
      ("b haut d", bp(101.5, 16.4, 0), (635, 378)), ("b bas d", bp(101.5, -16.1, 0), (612.4, 460)), ("S2 bas", bp(42.5, -15.4, 0), (444.4, 423)), ("S2 haut", bp(42.5, 9.4, 0), (460, 367)), ("S1 bas", bp(-57.6, -15.4, 0), (161, 367)), ("S1 haut", bp(-57.6, 16.1, 0), (179.4, 301)), ("b bas g", bp(-94.1, -16.1, 0), (42, 351))]
T_ = lambda u, v: np.array([u, v, 10.6])
PT += [("t1c%d" % k, T_(u, 87.0), z) for k, u, z in ((7, 34.2, (392, 519)), (8, 52.2, (446, 530)), (9, 70.2, (501, 540)), (10, 88.2, (556, 550)))] + [("t2c%d" % k, T_(u, 61.6), z) for k, u, z in ((7, 34.2, (383, 596)), (8, 52.2, (436.6, 609)), (9, 70.2, (491, 622)), (10, 88.2, (547, 632)))] + [("t3c7", T_(34.2, 36.2), (375, 677)), ("t3c10", T_(88.2, 36.2), (540, 714))]
PT = [p for p in PT if not p[0].startswith("S1")]
X = np.array([p[1] for p in PT]); Z = np.array([p[2] for p in PT], float)
def res(p, f=None): return (cam(p, X) - Z).ravel()
best = None
if __name__ == "__main__":
    rng = np.random.default_rng(0); L = []
    for f in (1500, 2500, 4000, 7000):
        for k in range(30):
            # vue vers la plaque : axe z de la camera vers -n ; x image = u, y image = -v
            r0 = np.array([math.pi, 0, 0]) + rng.normal(0, .5, 3); s = 3.3; d = f / s; p0 = np.r_[[0, 60, d], r0, f, 330, 640]; p0[:2] += rng.normal(0, 150, 2)
            g = lambda q: np.r_[cam(np.r_[q[:6], f, q[6:8]], X).ravel() - Z.ravel(), (q[6:8] - [500, 600]) / 2000]
            try: s_ = least_squares(g, np.r_[p0[:6], 330, 640], x_scale=np.r_[100, 100, 100, .3, .3, .3, 100, 100], max_nfev=300, loss='soft_l1', f_scale=2.0)
            except Exception: continue
            q = s_.x; Q = (X - q[:3]) @ rod(q[3:6]).T
            if Q[:, 2].min() > 0 and q[2] > 0: L.append((s_.cost, f, np.r_[q[:6], f, q[6:8]]))
        c = min((l for l in L if l[1] == f), key=lambda l: l[0]); e = cam(c[2], X) - Z; print("f", f, "ecart type %.2f px" % math.sqrt((e ** 2).sum() / len(X) / 2), c[2].round(2).tolist()); np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/haf_%d.npy" % f, c[2])
    for (n, _, z), d in zip(PT, e): print("   %-10s %s" % (n, d.round(1)))
