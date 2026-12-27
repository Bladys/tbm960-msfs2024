"""Suite : bords lointains des alesages (donnent l'inclinaison), epaisseur de bout commune."""
from sup import *
import time
A = np.linspace(0, 2 * np.pi, 49)[:-1]; CA, SA = np.cos(A), np.sin(A)
def pj(P, R, t, f=F): C = P @ R.T + t; return np.stack([CX + f * C[:, 0] / C[:, 2], CY + f * C[:, 1] / C[:, 2]], 1)
N = ["H", "rb", "rr", "t", "c15", "cf", "c2", "l2", "a2", "wL", "s"]; P0 = [1.28, .32, .45, .40, .50, .50, 1.05, 4.35, 120., .74, .10]; S0 = [.04, .03, .05, .2, .8, .8, .8, .15, 4., .05, .10]
def res(v, brut=False):
    H, rb, rr, t, c15, cf, c2_, l2, a2, w, s = v[24:35]; a = np.radians(90 + a2); c2 = (l2 * np.cos(a), l2 * np.sin(a)); q = [(Ro.from_rotvec(v[i:i + 3]).as_matrix(), v[i + 3:i + 6], v[35 + i // 6] * 1000) for i in (0, 6, 12, 18)]; o = (0, 0); f = (0, 4.5); T = []
    def ce(c, r, y, k): p = pj(np.stack([c[0] + r * CA, np.full(48, y), c[1] + r * SA], 1), *q[k]); return p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()
    def e(c, r, y, k, m, p=1.0): T.append((np.array(ce(c, r, y, k)) - np.array(m)) * p)
    def loin(c, r, y, k, m, p=1.0): g, d, h, b = ce(c, r, y, k); T.append((np.array([(g + d) / 2, (h + b) / 2]) - np.array(m)) * p)
    def pt(P, k, m, p=1.0): T.append((pj(np.array([P], float), *q[k])[0] - np.array(m)) * p)
    e(o, rb, H, 0, (123.3, 221.8, 288.1, 394.4), .3); e(f, rr, c15 + t / 2, 0, (736.4, 863.5, 287.8, 408.8)); pt((0, c15 + t / 2 + s, 4.5), 0, (804.2, 349.8))
    for x, z, m in ((w, -.75, (65.9, 235.9)), (w, .76, (280.7, 236.7)), (-w, -.75, (66.4, 444.1)), (-w, .76, (280.7, 449.9))): pt((x, H, z), 0, m)
    e(o, rb, 0, 1, (148.4, 253.5, 309.2, 407.9), .7); e(f, rr, c15 - t / 2, 1, (751.8, 863.2, 318.9, 435.4)); pt((0, c15 - t / 2 - s, 4.5), 1, (813, 384.8)); loin(o, rb, H, 1, (205.9, 321.7), .7)
    for x, z, y, m in ((-w, -.75, 0, (78.7, 260.9)), (w, -.75, 0, (91, 457.1)), (-w, -.75, H, (95.9, 231)), (-w, .76, H, (299.5, 233))): pt((x, y, z), 1, m, .7)
    e(o, rb, H, 2, (398, 462.9, 190.1, 257.4)); loin(o, rb, 0, 2, (453.9, 230.4), .8); e(f, rr, cf + t / 2, 2, (800.8, 881.9, 370.6, 446.4)); e(c2, rr, c2_ + t / 2, 2, (57.5, 133.9, 428.9, 512.3)); pt((0, cf + t / 2 + s, 4.5), 2, (841.5, 405.4)); pt((c2[0], c2_ + t / 2 + s, c2[1]), 2, (92.6, 471.1))
    e(o, rb, 0, 3, (475.6, 542.1, 198.7, 265.5)); loin(o, rb, H, 3, (524.9, 234.7), .5); e(f, rr, cf - t / 2, 3, (39, 129.2, 424.1, 507.7)); e(c2, rr, c2_ - t / 2, 3, (802.5, 886.1, 407.9, 486.8)); pt((0, cf - t / 2 - s, 4.5), 3, (79.5, 473.6)); pt((c2[0], c2_ - t / 2 - s, c2[1]), 3, (846.7, 447.3))
    r = np.concatenate(T); return r if brut else np.r_[r, (v[24:35] - P0) / np.array(S0), (v[35:39] - FP) / FS]
FP, FS = 1.035, .35
if __name__ == "__main__":
    z = np.load(D + "leviers_bas.npz")["v"]; best = None; t0 = time.time()
    for k, (a, b, c) in enumerate(((.5, .5, 1.05), (-.3, -.3, .6), (.0, -1., 1.0))):
        f0 = (1.035, 1.37, .75)[k]; v0 = np.r_[z[:24], P0, [f0] * 4]; v0[[5, 11, 17, 23]] *= f0 / 1.035; v0[24 + 4:24 + 7] = (a, b, c); s = least_squares(res, v0, loss="soft_l1", f_scale=2, max_nfev=80, x_scale="jac"); print(k, "cout %.1f" % s.cost, np.round(s.x[24:], 3).tolist(), "%.0f s" % (time.time() - t0), flush=True)
        if best is None or s.cost < best.cost: best = s
    s = best; C = np.linalg.pinv(s.jac.T @ s.jac); sg = np.sqrt(np.diag(C))
    for i, n in enumerate(N): print("  %-4s %.3f +- %.3f" % (n, s.x[24 + i], sg[24 + i]))
    r = res(s.x, True); print("residu quadratique moyen %.2f px, max %.1f" % (np.sqrt((r ** 2).mean()), np.abs(r).max())); print(np.round(r, 1).tolist())
    for i in range(4): print("camera", i, "f %.0f" % (1000 * s.x[35 + i]), np.round(centre(s.x[6 * i:6 * i + 6]), 2))
    np.savez(D + "leviers_bas3.npz", v=s.x, noms=N)
