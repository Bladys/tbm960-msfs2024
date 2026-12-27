"""Hypothese : le bras droit du levier en V (poche a marche droite) est le jumeau du 15000 et pointe vers l'avant ; l'autre bras monte vers la bielle de direction.
Repere : x = u (perpendiculaire), y = haut avion, z = vers la rotule du bras avant ; dessous du moyeu a y = 0. steer2_21 est vu de dessus, steer2_20 de dessous."""
from sup import *
import time, os
A = np.linspace(0, 2 * np.pi, 49)[:-1]; CA, SA = np.cos(A), np.sin(A)
def pj(P, R, t): C = P @ R.T + t; return np.stack([CX + F * C[:, 0] / C[:, 2], CY + F * C[:, 1] / C[:, 2]], 1)
N = ["H", "rb", "rr", "t", "c", "cA", "lA", "aA", "wL", "s"]; P0 = [1.0, .34, .45, .50, -.2, 2.0, 4.5, 120., .74, .10]; S0 = [.3, .05, .05, .2, .8, 1.5, .4, 4., .05, .10]
def res(v, brut=False):
    H, rb, rr, t, c, cA, lA, aA, w, s = v[24:]; a = np.radians(90 + aA); pA = (lA * np.cos(a), lA * np.sin(a)); q = [(Ro.from_rotvec(v[i:i + 3]).as_matrix(), v[i + 3:i + 6]) for i in (0, 6, 12, 18)]; o = (0, 0); f = (0, 4.5); T = []
    def ce(c_, r, y, k): p = pj(np.stack([c_[0] + r * CA, np.full(48, y), c_[1] + r * SA], 1), *q[k]); return p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()
    def e(c_, r, y, k, m, p=1.0): T.append((np.array(ce(c_, r, y, k)) - np.array(m)) * p)
    def loin(c_, r, y, k, m, p=1.0): g, d, h, b = ce(c_, r, y, k); T.append((np.array([(g + d) / 2, (h + b) / 2]) - np.array(m)) * p)
    def pt(P, k, m, p=1.0): T.append((pj(np.array([P], float), *q[k])[0] - np.array(m)) * p)
    # 15000 cote poche (dessus) puis cote lisse (dessous)
    e(o, rb, H, 0, (123.3, 221.8, 288.1, 394.4), .3); e(f, rr, c + t / 2, 0, (736.4, 863.5, 287.8, 408.8)); pt((0, c + t / 2 + s, 4.5), 0, (804.2, 349.8))
    for x, z, m in ((w, -.75, (65.9, 235.9)), (w, .76, (280.7, 236.7)), (-w, -.75, (66.4, 444.1)), (-w, .76, (280.7, 449.9))): pt((x, H, z), 0, m)
    e(o, rb, 0, 1, (148.4, 253.5, 309.2, 407.9), .7); e(f, rr, c - t / 2, 1, (751.8, 863.2, 318.9, 435.4)); pt((0, c - t / 2 - s, 4.5), 1, (813, 384.8)); loin(o, rb, H, 1, (205.9, 321.7), .7)
    for x, z, y, m in ((-w, -.75, 0, (78.7, 260.9)), (w, -.75, 0, (91, 457.1)), (-w, -.75, H, (95.9, 231)), (-w, .76, H, (299.5, 233))): pt((x, y, z), 1, m, .7)
    # levier en V : 2 = steer2_20, vu de dessous ; 3 = steer2_21, vu de dessus
    e(o, rb, 0, 2, (398, 462.9, 190.1, 257.4)); loin(o, rb, H, 2, (453.9, 230.4), .8); e(pA, rr, cA - t / 2, 2, (800.8, 881.9, 370.6, 446.4)); e(f, rr, c - t / 2, 2, (57.5, 133.9, 428.9, 512.3)); pt((pA[0], cA - t / 2 - s, pA[1]), 2, (841.5, 405.4)); pt((0, c - t / 2 - s, 4.5), 2, (92.6, 471.1))
    e(o, rb, H, 3, (475.6, 542.1, 198.7, 265.5)); loin(o, rb, 0, 3, (524.9, 234.7), .5); e(pA, rr, cA + t / 2, 3, (39, 129.2, 424.1, 507.7)); e(f, rr, c + t / 2, 3, (802.5, 886.1, 407.9, 486.8)); pt((pA[0], cA + t / 2 + s, pA[1]), 3, (79.5, 473.6)); pt((0, c + t / 2 + s, 4.5), 3, (846.7, 447.3))
    for P, k, m, q_ in (((w, H, -.75), 3, (487.8, 135.9), 1), ((w, H, .78), 3, (605.5, 213.5), 1), ((0, H, -.75), 3, (451, 193.4), 1), ((w, 0, -.75), 2, (440, 126), 1), ((w, H, -.75), 2, (468, 139), 1), ((.05, 0, -.75), 2, (482, 176), 1), ((.05, H, -.75), 2, (503.5, 186.5), 1)): pt(P, k, m, q_)
    r = np.concatenate(T); return r if brut else np.r_[r, (v[24:] - P0) / np.array(S0)]
def pose0(P3, P2):
    """Pose de depart : tous les departs, sur points approches."""
    best = None
    for k in range(2):
        r0 = Ro.random(random_state=k).as_rotvec(); s = least_squares(lambda p: (pj(P3, Ro.from_rotvec(p[:3]).as_matrix(), p[3:]) - P2).ravel() if True else 0, np.r_[r0, 0, 0, 11], max_nfev=60)
        if (best is None or s.cost < best.cost) and (P3 @ Ro.from_rotvec(s.x[:3]).as_matrix().T + s.x[3:])[:, 2].min() > 1: best = s
    return best.x, best.cost
if __name__ == "__main__":
    t0 = time.time(); a = np.radians(210); An = np.array([4.5 * np.cos(a), 1.7, 4.5 * np.sin(a)]); w = .73
    p0, c0 = pose0(np.array([[0, 1, 0], [0, 0, 4.5], [w, 1, -.75], [w, 1, .76], [-w, 1, -.75], [-w, 1, .76]]), np.array([[172.5, 341], [800, 348.3], [65.9, 235.9], [280.7, 236.7], [66.4, 444.1], [280.7, 449.9]]))
    p1, c1 = pose0(np.array([[0, 0, 0], [0, -.5, 4.5], [-w, 0, -.75], [w, 0, -.75], [-w, 1, -.75], [-w, 1, .76]]), np.array([[201, 358.5], [807.5, 377], [78.7, 260.9], [91, 457.1], [95.9, 231], [299.5, 233]]))
    p2, c2 = pose0(np.array([[0, 0, 0], An, [0, -.4, 4.5], [0, 1, 0]]), np.array([[430.5, 223.7], [841.4, 408.5], [95.7, 470.6], [453.9, 230.4]])); p3, c3 = pose0(np.array([[0, 1, 0], An, [0, 0, 4.5], [0, 0, 0]]), np.array([[508.9, 232], [84, 465.9], [844.3, 447.4], [524.9, 234.7]])); print("poses de depart", np.round([c0, c1, c2, c3], 1), "%.0f s" % (time.time() - t0))
    s = least_squares(res, (np.load(D + "leviers_bas4.npz")["v"] if os.path.exists(D + "leviers_bas4.npz") else np.r_[p0, p1, p2, p3, P0]), loss="soft_l1", f_scale=2, max_nfev=300, x_scale="jac"); print("cout %.1f" % s.cost, "%.0f s" % (time.time() - t0)); C = np.linalg.pinv(s.jac.T @ s.jac); sg = np.sqrt(np.diag(C))
    for i, n in enumerate(N): print("  %-4s %.3f +- %.3f" % (n, s.x[24 + i], sg[24 + i]))
    r = res(s.x, True); print("residu quadratique moyen %.2f px, max %.1f" % (np.sqrt((r ** 2).mean()), np.abs(r).max())); print(np.round(r, 1).tolist())
    for i in range(4): print("camera", i, np.round(centre(s.x[6 * i:6 * i + 6]), 2))
    np.savez(D + "leviers_bas5.npz", v=s.x, noms=N)
